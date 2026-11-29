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
