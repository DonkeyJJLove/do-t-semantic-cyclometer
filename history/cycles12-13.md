# DO-T. Cykle 12–13. Weryfikacja późnej decyzji i odporność na zmianę kalibracji

W cyklu 12 poprawiliśmy cyklometr na znanej próbie 419 cykli. Przed zmianą decyzji algorytm sprawdza teraz, czy proponowaną korektę popiera również drzewiasty model wykorzystujący wyłącznie wczesne dane. Te modele współdzielą trzy źródła, więc ich głosy są statystycznie zależne. Przed odczytem przepływu reguła sprawdza zarówno stary certyfikat ograniczający zmianę decyzji, jak i zgodność werdyktów wczesnych. Kiedy dwa wcześniejsze werdykty są identyczne, nowa reguła veta uniemożliwia zmianę i można zakończyć wcześniej. Ta gwarancja dotyczy polityki z wetem.

| Wariant na oryginalnym zapisie | FP / 293 | FN / 126 | Odczyty D / 419 | Liczba napraw i szkód względem własnej wczesnej decyzji |
|---|---:|---:|---:|---|
| Drzewa ABC | 0 | 0 | 0 | 0 i 0 |
| Wczesny cyklometr | 11 | 0 | 0 | 0 i 0 |
| Poprzedni cyklometr sekwencyjny | 18 | 0 | 37 | 1 i 8 |
| Nowa reguła veta | 10 | 0 | 9 | 1 i 0 |
| Drzewo, rewizja przy rozbieżności, próg wybrany na TUNE 0,80 | 2 | 0 | 11 | 0 i 2 |
| Drzewo, rewizja przy rozbieżności, próg kontrolny 0,95 | 1 | 0 | 11 | 0 i 1 |

Weto obniżyło FPR z 6,14% do 3,41%, przy limicie 3%. Wszystkie dziesięć fałszywych alarmów nadal występowało w jednej nastawie (10/263 zdrowe cykle, 3,80%). Druga nastawa miała 0/30. Sprawdzono program w ścieżce pojedynczego pomiaru, faktyczną liczbę wywołań D w odtwarzaniu i zgodność każdej decyzji z pełnym wyliczeniem nowej reguły. Oba warianty dodatkowej adjudykacji miały regresje względem drzew wśród 17 warunków.

## Czułość na kalibrację

Zmiana wskazania mocy EPS1 o +5% we wszystkich próbkach jednego okna wywołała 290 fałszywych alarmów na 293 zdrowe cykle w pierwotnych drzewach. To zasymulowane zaburzenie pomiaru na nagraniu. Nie dowodzi wystąpienia takiego dryfu w rzeczywistym czujniku.

Cykl 13 porównał dwa sposoby radzenia sobie z tym zjawiskiem przy tym samym zbiorze treningowym. Model oparty na kształcie dzieli cechy danego kanału przez jego skalę w bieżącym oknie. Dodatnie stałe wzmocnienie mnoży zarówno licznik, jak i mianownik. Model uczony z perturbacjami zachowuje poziomy bezwzględne i widzi 27 kombinacji zmian skal trzech czujników w trakcie treningu. Wszystkie kopie jednego przypadku pozostają w tej samej grupie treningowej.

| Drzewa z cyklu 13 | Czysty zapis (FP, FN) | Wskazanie mocy +5% (FP, FN) |
|---|---|---|
| Dotychczasowy model | 0, 0 | 290, 0 |
| Normalizacja kształtu | 48, 42 | 48, 42 |
| Uczenie z perturbacjami | 14, 2 | 14, 0 |

Reguła wyboru oparta na najgorszym przekroczeniu progów na TUNE wybrała normalizację kształtu. Jej 90 błędów na niezmienionym DEVELOPMENT pokazuje, ile ten konkretny model traci po usunięciu informacji o poziomie pomiaru. Uczenie z perturbacjami zmniejszyło liczbę fałszywych alarmów po zmianie kalibracji EPS1 +5% do 14, ale na niezmienionym zapisie popełniło 16 błędów. Żaden kandydat nie spełnił wymaganej bramki rozwojowej.

W dodatkowej kontroli podano drzewom dokładny, znany z eksperymentu mnożnik kalibracji i skorygowano wskazanie przed ekstrakcją cech. Wszystkie 419 decyzji odpowiadało wynikowi pierwotnemu w każdej z 18 prób (trzy kanały, sześć wartości wzmocnienia). To kontrola z dostępem do prawdziwego mnożnika, bez estymowania go z obserwacji. Ilościowo wskazuje, co mogłaby wnieść niezależna informacja o kalibracji. Osobną niewiadomą jest to, z jaką dokładnością można ją uzyskać w działającej instalacji.

## Zakres i reprodukcja

Wykorzystano ponownie dotychczasowe TRAIN, TUNE i DEVELOPMENT z jednej instalacji UCI. Przy wtórnym wykorzystaniu DEVELOPMENT pomiary służą diagnozie rozwojowej. Próby po perturbacjach to warianty tych samych 419 jednostek. CERT, FINAL i wcześniejsza rezerwa HDFS pozostały zamknięte. Ten pakiet dokumentuje poprawę dwóch właściwości oraz niepowodzenie promocji modelu.

Python 3.11+ i wersje bibliotek z requirements.txt. Wejściem jest oryginalne archiwum UCI Condition monitoring of hydraulic systems, DOI 10.24432/C5CW21, licencja CC BY 4.0, N. Helwig, E. Pignanelli, A. Schütze. Adres pobrania i wymagany SHA-256 znajdują się w data_io.py. W modelach zachowano parametry z pakietu DO-T 9–11. Polecenia wymagają nowego katalogu dla każdego pełnego przebiegu.

```bash
python -m pip install -r requirements.txt
python run.py --archive /path/to/hydraulic.zip --out rerun12
python gain_experiment.py --archive /path/to/hydraulic.zip --out rerun13
python calibration_control.py --archive /path/to/hydraulic.zip --out control.csv
```

PROTOKOL.md i PROTOKOL_C13.md zawierają kryteria. Katalog results obejmuje próbę z wetem, results13 obejmuje normalizację i uczenie z perturbacjami. W plikach CSV są metryki globalne, grupowe i opóźnienia, a CSV.GZ zawierają predykcje jednostkowe. Wskaźniki czasowe dotyczą wyłącznie maszyny i warunków konkretnego pomiaru. Pliki decision.json rejestrują rozstrzygnięcia i regresje. Scenariusze offset w wynikach dodatkowych opisują stałe przesunięcie równe ±5% średniego poziomu treningowego. Pakiet zawiera kod wykonywalny, modele i ich sumy SHA-256.
