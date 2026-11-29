# ADR 0004: Otwarte sprzeczności (`darkroom/tension` z Lab)

Status: **przyjęty** (29.11.2026, decyzja Michała; zaproponowany 27.11.2026). Masterplan: D-06, D-11.

## Problem

Lab przechowuje „napięcia” (`src/matylda_lite/darkroom/tension.py`): trwałe, celowo nierozwiązywane konflikty poznawcze. Mają 6 typów
(`conceptual_conflict`, `unresolved_critique`, `hallucination_pattern`, `drift_signature`, `boundary_violation`, `contradiction`).
Wpływają na kolejne generacje (tłumią nadmierną pewność, wyzwalają dodatkową recenzję). Praxis ma negatywną pamięć, ale nie ma typu „sprzeczność otwarta”.

## Fakty [KOD]

- Napięcia czytają `sleeping_matylda/sync.py`, `focus_engine.py`, `consolidation.py` i `darkroom/pipeline.py`. Są więc częścią pętli kontekstu Lab
  (wstrzykiwanie do promptu, `to_context_string`), a nie protokołu decyzji.
- Część typów (`hallucination_pattern`, `drift_signature`) dotyczy zachowania modelu, a nie stanu wiedzy o hipotezie.

## Opcje

1. **Typ w Praxis**: `OpenContradiction` jako rekord powiązany z dwiema wersjami artefaktów albo z artefaktem i dowodem; zamykany tylko przez decyzję.
   Koszt: nowy typ, cykl życia i testy.
2. **Zostaje w Lab** jako mechanizm kontekstu. Praxis wyraża sprzeczność już dziś: `HostileReview` z `REVISE` + deflacja albo powód negatywny
   `CONTRADICTED`.
3. **Częściowo**: do Praxis tylko `contradiction` i `unresolved_critique` (stan wiedzy), reszta zostaje w Lab (stan modelu).

## Test falsyfikujący

Opcja 1 lub 3 jest uzasadniona, gdy w rzeczywistym przebiegu dwie zaakceptowane wersje lub dowody wzajemnie się wykluczają, a Praxis musi albo jedną
odrzucić, albo milczy. Jeśli `CONTRADICTED` + deflacja wystarcza w każdym zaobserwowanym przypadku, ADR jest zbędny.

## Rekomendacja

**Opcja 2 teraz.** Zgodnie z „Change Rule” nie ma obserwowanej porażki. Opcję 3 trzymać jako kandydata, bo pasuje do etapu „Deflacja → Aktualizacja”.

## Decyzja

PRZYJĘTA opcja 2 (29.11.2026, Michał): `tension` zostaje w Lab jako mechanizm kontekstu; sprzeczność w Praxis = `HostileReview` REVISE + deflacja albo `CONTRADICTED`. Opcja 3 pozostaje kandydatem do czasu obserwowanej porażki.
