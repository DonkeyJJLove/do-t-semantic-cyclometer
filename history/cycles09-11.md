# DO-T. Kiedy można pominąć następny pomiar?

**11 grudnia 2026 r. · Cykle 9–11 · Wynik rozwojowy**

Działający algorytm zachował decyzję pełnej ścieżki po pominięciu części przyszłych pomiarów. Na stanowisku programowym wykonał o 23,73% mniej pomiarów przy identycznych 1200 decyzjach. Na rzeczywistych nagraniach hydraulicznych najtrafniejszy z badanych wariantów wykorzystywał trzy wczesne kanały i drzewa decyzyjne. Cyklometr wybrany na zbiorze strojenia wykrył wszystkie przecieki, ale ponad dwukrotnie przekroczył dopuszczalny udział fałszywych alarmów. Model HDFS z cyklu 7 zachowuje status kotwicy.

## Cykl 9 i 10. Pompa hydrauliczna

UCI 447 obejmuje 2205 cykli po 60 sekund z jednego stanowiska. Etykietę przecieku pompy przypisano każdemu cyklowi. Dwie wartości oznaczające słaby oraz silny przeciek połączono we wspólną klasę. W pierwszych 12 sekundach algorytm obserwował ciśnienie PS1, moc napędu EPS1 i drgania VS1. Opcjonalny pomiar D obejmował przepływ FS1 od 40. do 50. sekundy. Tym samym model mógł podejmować decyzję przed obserwacją skutku. W dokumentacji UCI przepływ pochodzi z osobnego przetwornika. Zależność wszystkich czujników od tego samego stanowiska ogranicza wnioskowanie o niezależności ich błędów.

TRAIN liczył 1207 cykli i osiem nastaw zaworu i akumulatora. TRAIN podzielono dalej na dopasowanie odwzorowań, głów klasyfikacyjnych oraz ocen metaobserwatora. TUNE obejmował 180 cykli z dwóch innych nastaw, a DEVELOPMENT 419 cykli z kolejnych dwóch. Pozostałe cztery nastawy przeznaczono na CERTIFICATION i FINAL. Dla tej rezerwy odczytano jedynie metadane do wyboru podziału, bez dekodowania pomiarów i oceny etykiet. Nastawy z różnych podziałów mogą pochodzić z pobliskich momentów pracy tej samej maszyny.

Porównano 31 konfiguracji w cyklu 9 i 11 różnych nowych konfiguracji w cyklu 10. Kontroler adaptacyjny i stała strategia kontrolna dostały po sześć ocen. Jedną konfigurację obie strategie wybrały wspólnie. Koszt porównano liczbą ocen i zapisano czas procesowania. Współdzielenie raz policzonego wyniku przyspieszyło wykonanie. Kandydat z najniższą stratą na TUNE pochodził ze stałej strategii. Obie strategie miały na TUNE kandydata z zerem błędów. Na DEVELOPMENT ich finaliści zgłosili odpowiednio 18 i 14 fałszywych alarmów. Wyniki nie uzasadniają przewagi stałej strategii poza TUNE. Hierarchię wymagań zachowano.

| Model na tych samych 419 cyklach | Fałszywe alarmy / 293 zdrowe | Przeoczenia / 126 przecieków | FPR | Odczyty D |
|---|---:|---:|---:|---:|
| Pojedyncze soczewki, średnia trzech ocen | 3 | 37 | 1,02% | 0 |
| Fuzja trzech skalarnych ocen | 14 | 3 | 4,78% | 0 |
| Prosta fuzja trzech wektorów | 1 | 0 | 0,34% | 0 |
| Drzewa ExtraTrees, trzy wczesne kanały | 0 | 0 | 0,00% | 0 |
| Prosta fuzja z ograniczoną poprawką D | 1 | 0 | 0,34% | 29 |
| Cyklometr ABC przed odczytem przepływu | 7 | 0 | 2,39% | 0 |
| Cyklometr ABCD, pełny odczyt | 18 | 0 | 6,14% | 419 |
| Cyklometr sekwencyjny wybrany na TUNE | 18 | 0 | 6,14% | 37 |

Wszystkie 18 fałszywych alarmów ostatniego wariantu wystąpiło przy nominalnych nastawach zaworu i akumulatora w pierwszej ćwiartce kalendarza stanowiska, przy nastawie chłodnicy 3% i oznaczeniu stanu potencjalnie niestabilnego. W tej grupie nastaw wynik wyniósł 18/263 zdrowych cykli, czyli 6,84% FPR. Druga nastawa miała 0/30 fałszywych alarmów. Ten rozkład ujawnia konkretną słabość mimo globalnej czułości 100%. Przesunięcie reprezentacji mocy o połowę treningowego odchylenia standardowego podniosło FPR do 68,94%. Analogiczne przesunięcie reprezentacji ciśnienia podniosło FNR do 41,27%. Były to sztuczne zaburzenia cech.

W prostej fuzji dodanie D poprawiło stratę logarytmiczną o 0,00542 bitu na cykl i nie zmieniło liczby błędów. Dodanie relacji cyklicznych przy tych samych czterech kanałach wprowadziło 17 nowych pomyłek i żadnej nie skorygowało. W odrębnym teście ABC wydały zgodny werdykt 275 razy. Jeden z tych werdyktów był błędny, a klasyfikator wykorzystujący sam przepływ rozstrzygnął ten przypadek poprawnie. Wzrost wartości konkretnego świadectwa i wzrost jakości całego klasyfikatora to tu dwa odrębnie zmierzone efekty.

Dla wybranego cyklometru wczesna ocena po uwzględnieniu przesunięcia progu miała 11 błędów. Późniejsza poprawka zmieniła dziewięć decyzji, naprawiając jedną i wprowadzając osiem błędów. Predyktor zmiany decyzji osiągnął AUROC 0,9764. Predyktor błędu osiągnął 0,9514 wobec 0,9528 dla prostego marginesu. Przy tak małej liczbie zmian trudno precyzyjnie oszacować przewagę. Ważny jest kierunek skutku: algorytm może trafnie przewidzieć, że pomiar zmieni decyzję, nawet gdy zmiana pogarsza trafność.

## Certyfikat pominięcia i czas

Algorytm ogranicza wpływ D na końcowy wynik. Jeżeli nawet największa dopuszczalna poprawka nie może przenieść wyniku przez próg, funkcja podejmuje decyzję przed zamówieniem D. Dowód odnosi się do każdego dopuszczalnego uzupełnienia w tej klasie modeli. Nie zależy od trafności klasyfikacji. W wariancie wybranym na TUNE skrócona ścieżka pominęła 382/419 opcjonalnych odczytów, w tym 256 przy braku przecieku i 126 przy przecieku. Wszystkie decyzje zgadzały się z pełną ścieżką. W prostym wariancie ograniczonej poprawki było to 390/419, przy jednym fałszywym alarmie.

Dla wybranego modelu p99 obliczenia cech i jednej decyzji wyniósł 1,79 ms. Dla prostego wariantu sekwencyjnego wyniósł 0,61 ms, a dla drzew 2,81 ms. Pomiar wykonano po rozgrzaniu na jednym procesie roboczym i obejmował przejście od surowych okien do decyzji. Przy zapisanym harmonogramie odczytu średni moment decyzji wyniósł 15,36 s wobec 50 s dla pełnego wariantu tego samego modelu. Drzewa kończyły po 12 s. Czasy harmonogramu odtworzono z danych. Bez dostępu do żywego stanowiska nie można ustalić rzeczywistej redukcji pracy jego czujników.

## Cykl 11. Aktywny pomiar funkcjonalny

Na osobnym stanowisku programowym obiektem był cyfrowy filtr z losowo dobraną częstotliwością graniczną i szumem pomiarowym. Stan zdefiniowano przez analityczną charakterystykę wzmocnienia przy 512 Hz. Trzy wczesne pobudzenia wykorzystywały inne częstotliwości. Czwarty eksperyment generował odpowiedź filtra na żądanie w trakcie działania. Parametry obiektu używane do wyznaczenia prawdy nie trafiały do klasyfikatora. Procedurę prostej fuzji z ograniczoną poprawką dopasowano do tej domeny i zamrożono przed wygenerowaniem 1200 jednostek testowych.

Ścieżka decyzyjna wykonała 3661 pomiarów wobec 4800 w pełnym przebiegu. Oznacza to 1139 pominiętych pobudzeń, 94,92% planowanych czwartych pomiarów i 23,73% wszystkich pomiarów. Niezależnie uruchomiony pełny audyt wymagał dodatkowych 4800 pobudzeń. Wynik oszczędności dotyczy ścieżki decyzyjnej. Cały eksperyment wraz z audytem wykonał 8461 pobudzeń testowych, poza uczeniem.

Na 710 filtrów spełniających specyfikację wystąpiło 12 fałszywych alarmów. Na 490 filtrów poniżej specyfikacji wystąpiło 7 przeoczeń. FPR wyniósł 1,69%, FNR 1,43%, a BER 1,56%. Pełna i skrócona ścieżka pomyliły się na tych samych 19 jednostkach. Przy warunkowym założeniu niezależności losowań generatora jednostronne górne granice 95% dla ryzyka rozbieżności wynoszą 0,421% oraz 0,610%, zależnie od klasy. To wyniki dla określonej rodziny programowo generowanych obiektów. Pełny przebieg był parowany z identycznym ziarnem dla tego samego obiektu. Nie jest niezależnym źródłem prawdy o tym obiekcie. Źródłem prawdy była charakterystyka analityczna.

## Decyzja o dalszym użyciu

Dla zamrożonego hydraulicznego cyklometru nie przeszły R01 (globalny FPR), R07 (wymogi lokalne) i R09 (odporność na zdefiniowane zaburzenie). R08, R12, R14 oraz R15 pozostają nierozstrzygnięte w domenie fizycznej. R10 zrealizowano dla opóźnień etykiety 0, 1, 10, 60 i 300 s w modelu bez uczenia online. Wymogi niezmienności rozstrzygnięcia rozpatrzono formalnie w granicach modelu. Pełny rejestr R01–R15 zawiera requirements.csv. Front Pareto utrzymuje cztery warianty drzewiaste o zerowym błędzie na DEVELOPMENT. Ich przewaga wymaga sprawdzenia na kolejnej niezależnej instalacji. Zbiorów CERTIFICATION i FINAL nie użyto do wyboru zwycięzcy.

Pobrano oryginalne archiwum HDFS TraceBench o wielkości 567 419 398 bajtów. Jego SHA-256 jest zgodny z metapromptem. Do weryfikacji integralności wykorzystano zamknięte archiwum, bez odczytu śladów. Dla cykli 7–8 przeliczono FPR, FNR i BER z raportowanych liczebności. Podana ścieżka oryginalnych artefaktów na MOON pozostawała poza udostępnionym odczytem, a w dostępnym katalogu projektu nie znaleziono odpowiadających kopii. Niezależne odtworzenie modeli 7–8 i porównanie czterech wskaźników na identycznych procesach pozostają otwarte. Rezerwa HDFS obejmująca według kontraktu 70 025 śladów pozostała zamknięta.

Pierwszy przebieg hydrauliczny obejmował 39 konfiguracji. Po nim skorygowano diagnostykę wczesnego błędu, aby uwzględniała przesunięcie progu. Rozdzielono dopasowanie soczewek skalarnych i głowy, dołożono kontrolę stałej wagi, kopii A i wyboru C/D oraz zachowano pierwotny kod i wyniki. Rozszerzony przebieg ponownie wykorzystał DEVELOPMENT, co ogranicza status tych porównań do badań rozwojowych. Zamrożony wybór, jego 18 fałszywych alarmów i liczba pominiętych odczytów pozostały takie same. Powtórzenie programu od początku odtworzyło decyzje wszystkich konfiguracji i liczby wykonanych pomiarów w badaniu aktywnym.

## Bibliografia

N. Helwig, E. Pignanelli, A. Schütze. *Condition monitoring of hydraulic systems*. UCI Machine Learning Repository, 2015. Dane CC BY 4.0. Przetworzenie obejmuje ekstrakcję okien, cechy i binarną etykietę przecieku. [DOI zestawu danych](https://doi.org/10.24432/C5CW21).

N. Helwig, E. Pignanelli, A. Schütze. *Condition Monitoring of a Complex Hydraulic System Using Multivariate Statistics*. IEEE I2MTC, 2015. [Opis publikacji](https://doi.org/10.1109/I2MTC.2015.7151267).

*Loghub. A Large Collection of System Log Datasets for AI-driven Log Analytics*. Archiwum HDFS_v3_TraceBench.zip. [Rekord Zenodo](https://zenodo.org/records/8196385).
