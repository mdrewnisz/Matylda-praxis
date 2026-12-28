"""ADR 0008: a TEST decision is reopened only by a checked proof or counterexample."""

from __future__ import annotations

import hashlib
import json
from dataclasses import replace

import pytest

from matylda_praxis.adapters.codec import record_from_json, record_to_json
from matylda_praxis.adapters.sqlite import SQLiteArtifactRepository
from matylda_praxis.api import ReferenceAPI
from matylda_praxis.application import ReferenceApplication
from matylda_praxis.cli import main
from matylda_praxis.domain.models import ApprovalEvidence, CertificateEvidence
from matylda_praxis.domain.types import CertificateOutcome, DecisionType
from matylda_praxis.protocol.errors import ProtocolViolation
from matylda_praxis.protocol.lifecycle import decide, resume, run_preflight

APPROVAL = ApprovalEvidence("human", "test")


class Verifier:
    """Accepts exactly the texts "proof" and "counterexample"."""

    def verify(self, request):
        outcome = {
            "proof": CertificateOutcome.PROVED,
            "counterexample": CertificateOutcome.REFUTED,
        }.get(request.certificate)
        if outcome is None:
            return None
        return CertificateEvidence(
            "test-verifier", outcome, request.claim, "All samples. " + request.scope,
            hashlib.sha256(request.certificate.encode()).hexdigest(),
        )


@pytest.fixture()
def tested(reviewed_factory):
    record, _, _ = reviewed_factory()
    return decide(record, DecisionType.TEST, "Needs a proof.", APPROVAL)[0]


@pytest.fixture()
def evidence(tested):
    return CertificateEvidence(
        "v", CertificateOutcome.PROVED, tested.artifact.claim, "All samples.", "a" * 64,
    )


def stored(tmp_path, record, verifier=None):
    path = tmp_path / "praxis.db"
    repository = SQLiteArtifactRepository(path)
    repository.save(record, expected_revision=None)
    return path, ReferenceApplication(repository, verifier)


def test_words_alone_do_not_reopen_a_test(tested):
    with pytest.raises(ProtocolViolation, match="verified proof or counterexample"):
        resume(tested, "Trust me, it is proved.")


@pytest.mark.parametrize("change", [
    {"claim": "Another claim."},
    {"scope": " "},
    {"verifier_id": ""},
    {"outcome": "PROVED?"},
    {"certificate_sha256": "abc"},
])
def test_malformed_or_foreign_evidence_is_refused(tested, evidence, change):
    with pytest.raises(ProtocolViolation):
        resume(tested, "Proof.", certificate=replace(evidence, **change))


def test_publish_is_final_and_wait_needs_no_certificate(reviewed_factory, evidence):
    record, _, _ = reviewed_factory()
    published, _ = decide(record, DecisionType.PUBLISH, "Done.", APPROVAL, publication_target="catalog")
    with pytest.raises(ProtocolViolation, match="Only WAIT, REJECT or TEST"):
        resume(published, "More.", certificate=evidence)
    waiting, _ = decide(
        record, DecisionType.WAIT, "Wait.", APPROVAL,
        reentry_condition="Data.", review_date="2027-01-01",
    )
    assert resume(waiting, "Data arrived.").parent_id == waiting.id
    with pytest.raises(ProtocolViolation, match="only after TEST"):
        resume(waiting, "Data arrived.", certificate=evidence)


@pytest.mark.parametrize(("certificate", "field"), [
    ("proof", "evidence_for"),
    ("counterexample", "evidence_against"),
])
def test_verified_certificate_opens_one_linked_run(tmp_path, tested, certificate, field):
    _, app = stored(tmp_path, tested, Verifier())
    child = app.resume(tested.id, {"new_basis": "Settled.", "certificate": certificate})
    assert child.parent_id == tested.id and child.disposition is None
    assert child.artifact.scope.startswith("All samples.")
    assert getattr(child.artifact, field)[-1] == "Settled."
    assert child.events[0].payload["certificate"]["verifier_id"] == "test-verifier"
    assert record_from_json(record_to_json(child)) == child
    assert app.get(tested.id) == tested
    assert run_preflight(child, app.list())[1].passed
    with pytest.raises(ProtocolViolation, match="already has a linked run"):
        app.resume(tested.id, {"new_basis": "Again.", "certificate": certificate})


def test_rejected_or_missing_certificate_creates_nothing(tmp_path, tested):
    _, app = stored(tmp_path, tested, Verifier())
    with pytest.raises(ProtocolViolation, match="did not accept"):
        app.resume(tested.id, {"new_basis": "Proof.", "certificate": "nonsense"})
    with pytest.raises(ValueError, match="certificate is required"):
        app.resume(tested.id, {"new_basis": "Proof."})
    assert app.list() == (tested,)


def test_cli_and_http_refuse_without_a_verifier(tmp_path, tested, capsys):
    path, app = stored(tmp_path, tested)
    payload = {"new_basis": "Proof.", "certificate": "proof"}
    source = tmp_path / "resume.json"
    source.write_text(json.dumps(payload), encoding="utf-8")
    assert main(["--db", str(path), "resume", tested.id, "--input", str(source)]) == 2
    assert "certificate verifier" in capsys.readouterr().err
    status, body = ReferenceAPI(app).dispatch("POST", f"/hypotheses/{tested.id}/resume", payload)
    assert status >= 400 and "certificate verifier" in json.dumps(body)
    assert app.list() == (tested,)
