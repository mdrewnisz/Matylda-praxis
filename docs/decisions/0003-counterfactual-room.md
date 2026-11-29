# ADR 0003: Ocena decyzji po czasie (`counterfactual_room` z Lab)

Status: **przyjęty** (29.11.2026, decyzja Michała; zaproponowany 27.11.2026). Masterplan: D-06, D-11.

## Problem

Praxis kończy cykl na `DecisionMemo` i nie mierzy, czy decyzja okazała się trafna. Lab ma `src/matylda_lite/counterfactual_room.py`, który po
`counterfactual_evaluation_days` wraca do decyzji approve/dismiss i koryguje Positive Room. Robi to z ochroną przed pojedynczym sygnałem
(≥ 2 nowe wpisy i ≥ 1 nowa encja) i z ograniczoną siłą korekty.

## Fakty [KOD]

- Moduł ocenia znaleziska Lab typu `reflection_candidate` i `synthesis_opportunity` po **sygnale zastępczym**: liczbie nowych wpisów dziennika
  i encji. Nie ocenia prawdziwości twierdzenia. Sam `validation_lab.py` nazywa to „proxy signal”.
- Jest wywoływany z `sleeping_matylda/consolidation.py`, a stan trzyma w `data/counterfactual_room.json`. Jest więc związany z pamięcią
  konwersacyjną Lab, której Praxis nie posiada (Konstytucja, „Product Boundary”).

## Opcje

1. **Nowy etap Praxis „ocena po czasie”** (`DecisionOutcome`, odsyła do `DecisionMemo` i wersji artefaktu). Koszt: nowy typ, schemat SQLite,
   testy konformności. Konstytucja („Change Rule”) wymaga wcześniej powtarzalnej porażki w rzeczywistych przebiegach.
2. **Zostaje w Lab**, a Praxis udostępnia tylko odczyt `DecisionMemo` przez `ArtifactRepository`. Koszt bliski zera.
3. **Później**: wrócić, gdy rdzeń (pętla badacza) wygeneruje decyzje o rzeczywistych seedach. Wtedy trafność da się zmierzyć twardym weryfikatorem,
   a nie sygnałem zastępczym.

## Test falsyfikujący

Opcja 1 jest uzasadniona, jeśli w ≥ 2 rzeczywistych przebiegach protokołu decyzja TEST/PUBLISH okazała się błędna, a obecny model nie potrafi tego zapisać
inaczej niż nadpisaniem rekordu (naruszenie niezmiennika 7). Jeśli da się to zapisać jako nowa wersja artefaktu z deflacją, ADR jest zbędny.

## Rekomendacja

**Opcja 2 teraz, opcja 3 jako punkt powrotu.** Brakuje obserwowanej porażki wymaganej przez „Change Rule”, a moduł mierzy sygnał zastępczy, nie prawdę.
Rdzeń daje naturalne miejsce na ocenę po czasie z twardym weryfikatorem: werdykt weryfikatora obok rekordu SEED, zob. ADR 0005.

## Decyzja

PRZYJĘTA opcja 2 (29.11.2026, Michał): `counterfactual_room` zostaje w Lab; Praxis udostępnia tylko odczyt `DecisionMemo`. Punkt powrotu (opcja 3): decyzje rdzenia o rzeczywistych seedach z twardym weryfikatorem.
