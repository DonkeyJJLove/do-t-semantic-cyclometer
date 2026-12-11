# Jak powtórzyć badanie we własnym laboratorium

## Reprodukcja tych samych liczb

Potrzebne są Git, curl i Python 3.12. Środowiskiem referencyjnym był Python 3.12.16 na Linux x86-64. Przeznacz co najmniej 4 GB wolnego miejsca na kod, dane, archiwa oraz wyniki. Z katalogu głównego:

```bash
git clone https://github.com/DonkeyJJLove/do-t-semantic-cyclometer.git
cd do-t-semantic-cyclometer
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python verify.py
python reproduce.py --cache data --out runs/reprodukcja
```

W PowerShell aktywacja środowiska to `.venv\Scripts\Activate.ps1`. Każdy przebieg wymaga nowego katalogu wyjściowego. Dla samej hydrauliki użyj `--scope uci`, dla dwóch niezależnych stanowisk `--scope external`. Archiwa pobierane są ze źródeł autorów. Można je pobrać osobno i umieścić w pamięci podręcznej pod nazwami podanymi w [rejestrze wejść](../external/inputs.json). Sprawdzenie SHA-256 jest obowiązkową częścią programu. Pierwsze pobranie danych z Teksasu obejmuje około 1,08 GB, z których badanie wykorzystuje archiwa dwóch rodzajów czujników.

`verify.py` działa bez bibliotek naukowych i bez pobierania danych. Sprawdza manifest, przelicza główne liczniki UCI z decyzji jednostkowych oraz porównuje predykcje i klucze z Teksasu z wynikami według panelu i topologii. `reproduce.py` odtwarza trening poszczególnych etapów i decyzje z surowych sygnałów. Dla UCI porównuje również zapisane modele, rejestry jednostkowe po dekompresji i tabele. Czas procesora, nazwa katalogu i znacznik czasu kompresji mogą się różnić. Historyczne modele bazowe dla A/B/C są w drzewie wydania. Ich wcześniejsze uczenie opisują archiwa cykli. Pliki joblib wczytuj z wersji, której sumy właśnie sprawdziłeś.

## Jednostkowa decyzja i świeże losowanie

```bash
python cycle16/infer.py --early cycle16/example_early.json
python cycle16/infer.py --early cycle16/example_early.json --late cycle16/example_late.json
python cycle16/run_c.py --archive data/hydraulic.zip --out runs/nowe-losowanie
```

Pierwsze wywołanie dla załączonego przykładu zwraca `pending_at_12s`. Drugie wskazuje przeciek, PS2 i końcowy alarm w 24. sekundzie. Model przyjmuje wyłącznie próbki. Plik późny podaje się na żądanie. Nowe losowanie bez `--replay-seed` zapisuje ziarno w pokwitowaniu i generuje nowe przypisania na tych samych fizycznych cyklach.

## Niezależny eksperyment z prawdziwym błędem wzorcowania

1. Wybierz odrębne stanowisko o znanej konfiguracji. Przed pozyskaniem etykiet zapisz schemat połączeń, jednostki, częstotliwości, rozdzielczość i synchronizację. Zachowaj identyfikatory instalacji, dni i nastaw wyłącznie do podziału i oceny. Zamroź kod, kryteria, zbiór treningowy, procedurę kalibracji, regułę drugiego odczytu i plan obliczania przedziałów.
2. Operator uprawniony do pracy na stanowisku dokumentuje niezależny wzorzec PS1 i PS2 oraz niezależną metodę pomiaru przecieku. Do oceny użyj świadectw przed i po próbie oraz znaczników czasu. Oddziel brak ingerencji, błąd PS1 i błąd PS2, każdy przy szczelnym układzie i przy przecieku. Uwzględnij też krótkie błędy i uszkodzenie świadka. Kopie jednego nagrania z innym mnożnikiem licz jako jedną jednostkę fizyczną.
3. Oddziel role. Osoba kontrolująca próbę przechowuje tabelę prawdy oraz losowy przydział. Obserwator otrzymuje anonimowy sygnał pierwszego okna i, dopiero na żądanie, sygnał następnego. Wyklucz z wejść nazwy plików, identyfikatory, wskazanie uszkodzonego urządzenia i parametry ingerencji. Rejestruj faktyczny koszt odczytu, żądania, odroczenia i czasy decyzji.
4. Zamknij plik decyzji i opublikuj jego hash przed otwarciem klucza. Łącz decyzje z prawdą po losowym ID. Brak przypisania czujnika obciąża dokładność lokalizacji. Alarm bez przypisania po stronie kontroli obciąża FPR. Rozstrzygnięcie łączne wymaga prawidłowej lokalizacji i stanu przecieku w tej samej próbie.
5. Raportuj liczniki osobno dla stanowiska, topologii, urządzenia, amplitudy, długości zakłócenia oraz typu przecieku. Porównaj z prostą regułą bazową i z decyzją po pierwszym oknie. Podaj niepewność adekwatną do niezależnych stanowisk lub dni. Do nominalnej jednostronnej górnej granicy 95% poniżej 3% przy zerze fałszywych alarmów potrzeba przynajmniej 99 niezależnych kontroli. Korelacje między cyklami wymagają osobnego projektu. Opublikuj też części niezaliczone i opisz, które hipotezy można nadal sprawdzić.

Dla wejścia hydraulicznego kolejność i długości kanałów określa [interfejs predykcji](../cycle16/infer.py). Przy innych czujnikach najpierw opublikuj mapowanie i ustal zakres ponownego uczenia. Modyfikacja po obejrzeniu wyników wymaga nowej próby na osobnym materiale.
