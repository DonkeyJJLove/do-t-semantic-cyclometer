# DO-T. Cykl 16

RAPORT.md przedstawia trzy kolejno zamrożone eksperymenty, odtworzenie wcześniejszych 30/139 fałszywych alarmów oraz oddzielne wyniki lokalizacji PS1/PS2 i detekcji przecieku. PROTOKOL.md, PROTOKOL_B.md i PROTOKOL_C.md utrwalają reguły każdego etapu przed jego losowaniem. Wyniki A są w results, B w results_B, C w results_C. Historyczne modele bazowe znajdują się w models.

## Uruchomienie

Python 3.12. Pliki joblib należy ładować wyłącznie z zaufanego pakietu w odpowiednich wersjach bibliotek. Dane: Helwig, Pignanelli, Schütze, *Condition monitoring of hydraulic systems*, UCI, [DOI 10.24432/C5CW21](https://doi.org/10.24432/C5CW21), CC BY 4.0. Każde uruchomienie sprawdza SHA-256 oryginalnego archiwum. Podaj nową ścieżkę --out i użyj ziarna z odpowiedniego pliku receipt.json do odtworzenia identycznych perturbacji. Bez ziarna powstanie inny ślepy przydział na tych samych fizycznych cyklach.

```bash
python -m pip install -r requirements.txt
curl -fL 'https://archive.ics.uci.edu/static/public/447/condition+monitoring+of+hydraulic+systems.zip' -o hydraulic.zip
python run.py --archive hydraulic.zip --out replay_A --replay-seed 17690121806082700858
python run_b.py --archive hydraulic.zip --out replay_B --replay-seed 14606469717466936602
python run_c.py --archive hydraulic.zip --out replay_C --replay-seed 6994014136104963020
python infer.py --early example_early.json --late example_late.json
```

B i C podczas porównania wczytują zamrożone modele poprzedników z podanych wyżej katalogów results oraz results_B w rozpakowanym pakiecie. Każdy etap odtwarza własne uczenie. W C zmiana stanu pompy jest oceniana po 12 s. Dla podejrzenia rozkalibrowania model żąda osobnego okna z sekund 12–24. Jeśli wywołujący nie podał jeszcze wymaganego okna, CLI zwraca pending_at_12s. Model nie otrzymuje opisu zaburzenia, okresu jego występowania, numeru cyklu lub klucza. Nazwa FS1early identyfikuje kanał FS1 na interfejsie, również w osobnym pliku późnego okna; czas wynika z wyboru pliku.

## Dowody

predictions.csv.gz obejmuje decyzje zapisane przed połączeniem z prawdą. key.csv.gz przechowuje ukryte przypisania ujawnione po ocenie. Łączenie po presentation. „?” oznacza alarm bez rozstrzygnięcia i w pełni obciąża FPR przy braku ingerencji w ciśnienia. Oba rodzaje przeoczenia (brak alarmu oraz alarm bez przypisania) obciążają dokładność wskazania konkretnego czujnika. healthy_gauge oznacza brak dodatkowego błędu wskazania; pompa może w tym samym czasie mieć rzeczywisty przeciek.

W wynikach etapu C late_window_requested pokazuje, które prezentacje wywołały pobranie dodatkowych próbek na ścieżce decyzyjnej. Pola signal i diagnostic zachowują sygnały pierwszego okna; decyzja alarm/source ma charakter końcowy. Próbki drugiego okna są przekazywane w osobnym komunikacie dopiero na żądanie i wyłącznie dla zamówionych wierszy. Pełne nagranie było dostępne stronie oceniającej. Sprawdzenie hashy i rozdzielenie procesu odczytu od procesu badanego służy audytowi eksperymentu, bez stawiania osobnej granicy uprawnień systemowych.

scores.json, panels.csv, groups.csv, strata.csv i confusion.csv pozwalają sprawdzić wprost FPR i FNR, wyniki na poszczególnych nastawach, zakres amplitud, rodzaje błędu oraz błędne wskazania czujnika. Parametry progów znajdują się w freeze.json. W panelach aux_PS3 i aux_FS1early prawdą jest zaburzenie wyłącznie dodatkowego świadka; do interpretacji użyj confusion.csv, bo alarm PS1 lub PS2 jest wtedy błędnym przypisaniem. W panelu second_only źródło kalibracji zmienia się dopiero po możliwości wcześniejszego zakończenia decyzji. Przy pierwszym uruchomieniu B sprawdzono również umiejscowienie kwantyzacji pomiarów. Doprowadzenie jej do identycznej kolejności jak w C15 pozostawiło wszystkie etykiety, decyzje i atrybucje bez zmian; wyniki w pakiecie pochodzą ze zgodnej implementacji.

W odtwarzaniu etapu A skrajne prawdopodobieństwa 0/1 z archiwalnego detektora mogą spowodować ostrzeżenie o logarytmie zera przy porównaniu znaku w kontrolnej ścieżce. Właściwą decyzję tej głowy podejmuje bezpośrednio próg na prawdopodobieństwie. Wszystkie wydane etykiety oraz zapisane pola numeryczne są sprawdzane w audycie.
