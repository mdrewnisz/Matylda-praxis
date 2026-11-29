# ADR 0005: Pierwszy konkretny `BenchmarkProvider` = twardy weryfikator

Status: **przyjęty** (29.11.2026, decyzja Michała; zaproponowany 27.11.2026). Masterplan: D-06 („adapter Validation Lab”).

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

## Wynik testu falsyfikującego (28.11.2026, matylda-lab `rdzen/matylda_rdzen/praxis_benchmark.py`, commit de9510f)

- **WYNIK (połowa wejściowa):** kontrakt `BenchmarkDraft` da się wypełnić werdyktem rdzenia bez utraty zakresu. Na 5 seedach z prototypu
  (wszystkie 4 kategorie pamięci czuwania) werdykt przechodzi przez `PraxisService.benchmark` → `BenchmarkResult` → `ReviewRequest`
  i odtwarza się z maszynowej linii wyniku; zakres (|W_H|, „nie jest dowód poza zakresem”, hash uniwersum i W_H) dociera do recenzenta.
  Niezależna kontrola na 300 losowych parach: werdykt zgodny z prawdą świata. Na wszystkich 43 seedach prototypu (łączna, rząd 3, ziarno
  deweloperskie 0) benchmark zgadza się z pamięcią czuwania; 3/3 seedy NIEROZSTRZYGNIĘTE okazały się OBALONE (obserwacja, nie wynik).
- **NIESPRAWDZONE:** czy prawdziwy `HostileReviewer` (model) przenosi zakres „bez dopowiedzeń”. Test używa atrapy recenzenta; wymaga
  wywołań modelu (koszt, wybór modelu), tak jak ADR 0006.
- Niezależna recenzja adaptera: OK z poprawkami (fałszywy opis zakresu dla 3T, przesadna linia bazowa); poprawki wprowadzone przed commitem.

## Rekomendacja

**Opcja 2**, jako cienki adapter po stronie rdzenia (poza pakietem `matylda_praxis`, zgodnie z ADR 0001: integracje są adapterami).
`validation_lab` zostaje w Lab do czasu przenośnej izolacji.

## Decyzja

PRZYJĘTA opcja 2 (29.11.2026, Michał): pierwszym konkretnym `BenchmarkProvider` jest weryfikator rdzenia jako cienki adapter po stronie rdzenia (matylda-lab `rdzen/matylda_rdzen/praxis_benchmark.py`). Test z prawdziwym recenzentem-modelem odłożony (koszt modelu); `validation_lab` zostaje w Lab.
