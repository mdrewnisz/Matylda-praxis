# ADR 0008: Co dzieje się z tezą po decyzji TEST

Status: **przyjęta** (28.12.2026, decyzja Michała w wątku projektu: opcja 1, „Dowód otwiera drugą decyzję”). Kod Praxis jest w tym samym pull requeście.

## Problem

TEST znaczy „teza przeżyła sprawdzenie w zakresie, potrzebny dalszy test”. Protokół nie ma jednak miejsca na wynik tego testu:

- rekord przyjmuje jedną decyzję (`decide` odmawia drugiej);
- nowy powiązany przebieg można było zacząć tylko po WAIT lub REJECT (`lifecycle.resume`).

W magazynie próby jest 39 takich tez. Zostają w nim na zawsze jako „do sprawdzenia”, także gdy są już udowodnione.

## Fakty

WYNIK (28.12.2026, kopia magazynu próby, dowodnik i oba kontrolery z `matylda-lab/federacja`):

| Stan 39 tez po TEST | Liczba |
|---|---|
| Dowód dla wszystkich półgrup, przyjęty przez dwa niezależne kontrolery | 36 |
| Obalona: „unipotentna xx=yy ⇒ medialna”, półgrupa 10-elementowa | 1 |
| Poza zakresem dowodnika: „lewo-skracalna ⇒ ma lewy neutralny”, „quasigrupa ⇒ ma neutralny” | 2 |

WNIOSKOWANIE: dwie ostatnie też są prawdziwe. „Lewo-skracalna” znaczy tu, że każde a·x = b ma dokładnie jedno rozwiązanie. Niech a·e = a. Wtedy a(ex) = (ae)x = ax, więc ex = x dla każdego x. Dla quasigrupy tak samo powstaje prawy element neutralny f, a e = ef = f. Tego rozumowania nie sprawdził żaden program.

## Opcje

1. **Nowy powiązany przebieg po TEST.** `resume` przyjmuje także TEST, jeśli jest nowa podstawa (dowód albo kontrprzykład). Stary rekord i jego decyzja zostają bez zmian. Nowy przechodzi zwykłą drogę: preflight, benchmark, recenzja, decyzja człowieka.
2. **Wynik testu dopisany do tego samego rekordu.** Wymaga nowego typu danych, migracji i drugiej decyzji w rekordzie, czyli zmiany zasady „jeden przebieg, jedna decyzja”.
3. **Bez zmian w Praxis.** Dowody trzymać w osobnym wykazie. Praxis nadal pokazywałaby fałszywą tezę jako „do sprawdzenia”.

## Decyzja

**Opcja 1.** Zmiana protokołu ma dwie części:

1. `lifecycle.resume` przyjmuje także TEST.
2. Po TEST sam opis podstawy nie wystarcza. Przed zmianą `resume` sprawdzało tylko, czy napis jest niepusty, więc przez CLI albo HTTP dałoby się wrócić bez dowodu. Dlatego przejście po TEST wymaga certyfikatu (dowodu albo kontrprzykładu) i zgody kontrolera, sprawdzanej przed utworzeniem przebiegu. Bez podłączonego kontrolera Praxis odmawia. Dla WAIT i REJECT nic się nie zmienia.

Zasady nowego przebiegu:

| Nowa podstawa | Propozycja dla człowieka | Skutek |
|---|---|---|
| Kontrprzykład | REJECT / FALSIFIED | teza trafia do pamięci negatywnej i nie wraca |
| Dowód przyjęty przez dwa kontrolery | PUBLISH, cel „katalog twierdzeń Matyldy” | teza ma status udowodnionej w podanym zakresie |
| Brak rozstrzygnięcia | brak nowego przebiegu | teza czeka, kolejka człowieka nie rośnie |

- Nowy przebieg może założyć operator. **Decyzję nadal podejmuje wyłącznie człowiek** (ADR 0007).
- PUBLISH w tym miejscu oznacza wpis do wewnętrznego katalogu. Nie znaczy, że twierdzenie jest nowe. Większość z 36 to proste fakty o półgrupach.
- Dowód trafia do benchmarku jako certyfikat, który da się sprawdzić ponownie. Sam napis „udowodniona” nie wystarcza.
- Tezy z dowodem można zatwierdzać grupami po wspólnej przesłance, jak dziś TEST. 36 tez to 6 grup, a fałszywa to jedna osobna decyzja. Razem 7 decyzji, czyli mniej niż limit 10.

## Sprawdzone na kopii

Z samym warunkiem z punktu 1, bez kontroli certyfikatu z punktu 2, powiązane przebiegi powstały dla wszystkich 37 rozstrzygniętych tez i przeszły preflight. Drugi przebieg tej samej tezy został zatrzymany jako duplikat w 37 z 37 przypadków. Magazyn pozostał spójny. Nie sprawdzono dalszych etapów: benchmarku z certyfikatem, recenzji i decyzji, bo ich obsługa nie istnieje.

## Test falsyfikujący

Opcja 1 jest błędna, jeśli po wdrożeniu:

- powstanie nowy przebieg bez nowej podstawy albo z certyfikatem, którego kontroler nie przyjmuje;
- decyzja zapisze się bez człowieka;
- fałszywa teza wróci do kolejki mimo wpisu w pamięci negatywnej.

## Co trzeba zrobić po zgodzie

1. Praxis: warunek w `resume`, kontrola certyfikatu po TEST i testy kontraktu, także odmowy przez CLI i HTTP.
2. Rdzeń: polecenie, które bierze tezy po TEST, uruchamia dowodnik i oba kontrolery, a wynik wpisuje do benchmarku nowego przebiegu.
3. Lista w wątku i panel: grupa „udowodnione” obok grupy TEST.
4. Kot: reguły dla przebiegów z `parent_id` i dla PUBLISH, przed pierwszym użyciem w nocy.

Kolejność względem etapu C1: przygotowanie nie wymaga odbioru C1, użycie w nocnym cyklu wymaga.
