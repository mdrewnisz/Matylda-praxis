# ADR 0006: Sześć ról recenzenta DARKROOM z Lab a jeden kontrakt Praxis

Status: **przyjęty** (29.11.2026, decyzja Michała; zaproponowany 27.11.2026). Masterplan: D-06 („zachowanie sześciu ról Darkroom”).

## Problem

Lab uruchamia sześć wyspecjalizowanych recenzentów (`darkroom/reviewers.py`: skeptic, drift, failure, reduction, boundary i assumption).
Praxis ma jeden prompt `DARKROOM_SYSTEM` (`adapters/review_json.py`) z polem `hidden_assumptions`. Role drift, reduction, boundary i failure
nie są w nim nazwane. Może to oznaczać ubytek jakości krytyki. [WNIOSKOWANIE]

## Opcje

1. **Sześć ról w Praxis** jako sześć wywołań `HostileReviewer` i agregacja z regułą „fail closed”. Koszt: 6× wywołania, schemat agregacji.
2. **Jeden kontrakt, rozszerzony prompt** o cztery brakujące perspektywy. Koszt: mały; ryzyko rozmycia uwagi.
3. **Bez zmian**, dopóki pomiar nie pokaże ubytku.

## Test falsyfikujący (do zrobienia przed decyzją)

Zestaw z podrzuconymi wadami: narracyjny dryf, nieuprawniona redukcja, przekroczenie zakresu, powtórzenie znanej porażki, ukryte założenie.
Po 10 artefaktów na wadę, zamrożony przed pomiarem. Miara: odsetek wykrytych wad i fałszywych alarmów, kontrakt Praxis kontra 6 ról Lab,
ten sam model. Opcja 3 upada, jeśli 6 ról wykrywa istotnie więcej wad (dolna granica 95% CI różnicy > 0) przy porównywalnych fałszywych alarmach.

## Rekomendacja

**Opcja 3 + test.** To pomiar, nie budowa: zgodnie z regułą ochronną Masterplanu („najpierw wynik, potem framework”).
Test wymaga wywołań modelu, więc potrzebna jest zgoda na koszt i wybór modelu.

## Decyzja

PRZYJĘTA opcja 3 (29.11.2026, Michał): bez zmian w kontrakcie Praxis. Test z podrzuconymi wadami ODŁOŻONY (wymaga kosztu wywołań modelu); wrócić, gdy pojawi się sygnał ubytku jakości krytyki albo zgoda na koszt.
