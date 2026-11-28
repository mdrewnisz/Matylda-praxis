# ADR 0005: Pierwszy konkretny `BenchmarkProvider` = twardy weryfikator

Status: **proponowany** (27.11.2026), czeka na decyzję Michała. Masterplan: D-06 („adapter Validation Lab”).

## Problem

Praxis ma port `BenchmarkProvider` i jedynie adapter ogólny `CallableBenchmarkProvider`. Pierwszym konkretnym adapterem miał być według inwentarza
`validation_lab.py` z Lab: claim → interpreter → werdykt.

## Fakty [KOD]

- `validation_lab.py` uruchamia kod wygenerowany przez LLM. Izolacja sieci działa tylko w `sandbox-exec` na macOS; na innych systemach jest to
  zwykły podproces. Dostęp do systemu plików nie jest w pełni izolowany. Moduł mierzy poziom 1 (odtwarzalność i brak awarii), nie poprawność.
- Sandboxing nie należy do Praxis (Konstytucja, „Product Boundary”).
- Rdzeń Matyldy (`matylda-lab/rdzen`, rozdz. 0 Masterplanu) ma już twardy, deterministyczny weryfikator. Sprawdza implikację A ⇒ B na skończonym
  świecie magm i zwraca kontrprzykład albo brak kontrprzykładu w zakresie. Prototyp zapisuje seedy do Praxis (`HypothesisRecord`, stan SEED), a
  werdykt weryfikatora odkłada obok, bez zmiany stanu.

## Opcje

1. **Adapter z `validation_lab`.** Koszt: przeniesienie sandboxa (poza granicą produktu) i ryzyko bezpieczeństwa na nie-macOS.
2. **Adapter z weryfikatora rdzenia** (`matylda_rdzen` → `CallableBenchmarkProvider`, kontrakt: `baseline` = heurystyka/los przy równym budżecie,
   `sources` = świat i hash uniwersum, `existing_solution_search` = wynik wynikania z wiedzy, `result` = werdykt z zakresem). Koszt: mały, bez
   wykonywania obcego kodu.
3. **Oba**, najpierw 2.

## Test falsyfikujący

Opcja 2 jest błędna, jeśli kontraktu `BenchmarkDraft` nie da się wypełnić werdyktem rdzenia bez utraty informacji o zakresie
(`NIEOBALONA_W_ZAKRESIE` ≠ prawda). Sprawdzenie: test konformności na 5 seedach z prototypu, w którym werdykt z zakresem przechodzi przez
`HostileReviewer` bez dopowiedzeń.

## Rekomendacja

**Opcja 2**, jako cienki adapter po stronie rdzenia (poza pakietem `matylda_praxis`, zgodnie z ADR 0001: integracje są adapterami).
`validation_lab` zostaje w Lab do czasu przenośnej izolacji.

## Decyzja

OCZEKUJE.
