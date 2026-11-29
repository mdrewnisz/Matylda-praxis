# ADR 0007: Przepływ zapisów Lab → Praxis i miejsce eksploratora

Status: **przyjęty** (29.11.2026, decyzja Michała; zaproponowany 27.11.2026). Masterplan: D-06 („przepływ zapisów Lab→Praxis”), kierunek „Praxis rdzeniem, Lab klientem”.

## Problem

Nie ma ustalonej reguły, kto i co zapisuje do Praxis. Lab ma własne pokoje: NoGo, Positive, Forget, eksplorator gałęzi. Rdzeń zapisuje już seedy
przez `SQLiteArtifactRepository`.

## Opcje

1. **Jedna droga zapisu**: wszystko, co zmienia stan wiedzy, przechodzi przez `protocol/service.py` (przejścia cyklu życia). Lab i rdzeń są wyłącznie
   klientami. Pokoje Lab zostają w Lab i **czytają** negatywną pamięć Praxis (`MemoryUpdate`, powody negatywne).
2. **Dwie drogi**: Lab zapisuje też bezpośrednio do SQLite Praxis. Szybciej, ale omija niezależny od dostawcy zestaw testów konformności (niezmiennik 10).

## Test falsyfikujący

Opcja 1 jest niewystarczająca, jeśli którykolwiek zapis Lab potrzebny w praktyce nie ma odpowiednika w przejściach protokołu. Sprawdzenie: lista zapisów
pokojów Lab zmapowana na przejścia Praxis. Każdy brak trafia do osobnego ADR, a nie do bocznej furtki.

## Rekomendacja

**Opcja 1.** Eksplorator (NoGo / Positive / branch / Forget) zostaje w Lab. Rdzeń zapisuje tylko seedy (stan SEED, „seed jest tani i nie wymaga
recenzji”, niezmiennik 1), a decyzje podejmuje wyłącznie człowiek (niezmiennik 8).

## Decyzja

PRZYJĘTA opcja 1 (29.11.2026, Michał): jedna droga zapisu przez protokół Praxis; Lab i rdzeń są klientami, pokoje Lab czytają negatywną pamięć Praxis, rdzeń zapisuje tylko seedy, decyzje podejmuje człowiek.

## Dopisek (29.11.2026, decyzja Michała): automatyczne prowadzenie przez operatora i filtr przed seedem
Kontekst: pierwszy pełny cykl rdzeń → Praxis (matylda-lab PR #19, `rdzen/matylda_rdzen/cykl_praxis.py`). Niezależna recenzja wskazała, że reguła
„rdzeń zapisuje tylko seedy” nie określa, kto przesuwa seed dalej.
Decyzja (opcja „tak, ale z filtrem przed seedem”):
1. **Operator może automatycznie prowadzić seed** SEED → INCUBATOR → EXPLORATION → WORKING → preflight → benchmark → recenzja,
   wyłącznie funkcjami protokołu (`lifecycle.advance`, `run_preflight`, `PraxisService.benchmark` / `.review`) z `expected_revision`.
   To osobna komenda operatora (`prowadz`), nie część rdzenia. Jedna droga zapisu zostaje bez zmian.
2. **Automat kończy przed `decide`.** Decyzję (REJECT / WAIT / TEST / PUBLISH) zapisuje wyłącznie człowiek przez `HumanApproval` (niezmiennik 8).
   Automat może tylko proponować decyzję.
3. **Filtr przed seedem po stronie rdzenia.** Rdzeń nie zapisuje seedów, które już obalił w czuwaniu, które są w negatywnej pamięci Praxis albo
   duplikują tezę czekającą w magazynie. Odfiltrowane zapisuje z powodem we własnym artefakcie (`przebudzenie.json`), a nie w Praxis.
Test falsyfikujący dopisku: dopisek jest błędny, jeśli automat zapisze stan wiedzy bez człowieka (DecisionMemo bez `HumanApproval`) albo jeśli
filtr pominie tezę, której człowiek nie widział ani w tym rekordzie, ani w rekordzie, który ona duplikuje, a której nie obalono ani nie odrzucono. Sprawdzenie: testy `tests/test_cykl_praxis.py` w matylda-lab.
