# Łańcuch dowodowy i interpretacja

## Pytanie badawcze

Czy relacje między niezależnie mierzonymi wielkościami i warunkowo zamówione drugie okno pozwalają odróżnić błąd wskazań PS1 od PS2, jednocześnie wykrywając rzeczywisty przeciek? Odmiennym pytaniem jest zachowanie decyzji po pominięciu pomiaru. Zgodność decyzji w dwóch wariantach algorytmu można badać nawet wtedy, gdy oba wydają błędny werdykt względem stanu fizycznego.

## Od hipotezy do rozliczenia

| Etap | Ślad umożliwiający sprawdzenie |
|---|---|
| 9–11. Kiedy pominąć następny pomiar | Protokół, konkurencyjne rodziny modeli, negatywne wyniki, replay i aktywna próba programowa. Stanowisko programowe wykonało o 23,73% mniej pomiarów przy identycznych 1200 decyzjach. [Raport](../history/cycles09-11.md) |
| 12–13. Weto i normalizacja | Porównanie klas błędów, kontrola kalibracji, eksperyment z mnożnikami i kod obu procedur. [Instrukcja](../history/cycles12-13.md) |
| 14. Oddzielenie błędu wskazania od przecieku | Klucz w rękach oceniającego, interfejs wyłącznie z pomiarami, kontrola ze świadkami. [Raport](../history/cycle14.md) |
| 15. Który czujnik się myli | Obie strony stanowią hipotezy, możliwe wstrzymanie atrybucji. 30 końcowych alarmów na 139 oryginalnych zapisów ciśnienia. [Raport](../history/cycle15.md) |
| 16A–C. Cena redukcji fałszywych alarmów | A gubi część usterek, B przekracza 3%, C dodaje niezależne czasowo okno. Próbę historyczną porównano parami. [Raport](../cycle16/RAPORT.md) |
| Transfer. Czy wynik utrzymuje się poza UCI | Dwa obce laboratoria, publiczny protokół przed wynikiem, macierze kontrolne i klucze. [Protokół](protokol-zewnetrzny.md) |

Archiwa w [history](../history) zawierają kod, protokoły i rejestry źródłowych cykli 9–15. W publicznej edycji pakietu 9–11 pominięto lokalne ścieżki techniczne w kontrakcie i zaktualizowano manifest dystrybucyjny. Historyczny hash kontraktu w pokwitowaniu nadal opisuje oryginalną wersję. Predykcje i pozostałe historyczne wyniki zachowują oryginalną treść. Dla cykli 7–8 dostępne są wcześniejsze liczebności i suma archiwum. Nie są odrębnym odtworzeniem w tej publikacji.

## Wynik UCI

Cztery pary nastaw obejmujące rezerwy CERTIFICATION i FINAL pozostały zamknięte zgodnie z kontraktem. TRAIN to 1207 cykli, TUNE to 180, DEVELOPMENT to 419 cykli w dwóch innych nastawach. Obserwator otrzymuje do 12. sekundy osiem kanałów. Osobna głowa przecieku pomija podejrzane PS1 i PS2. Potwierdzenie sprawdza następne 12 sekund dla wstępnych alarmów, z użyciem kierunku błędu indywidualnego ciśnienia i relacji obu ciśnień. Model dopuszcza alarm bez rozstrzygnięcia źródła.

Na wspólnym przydziale historycznym A/B/C dały kolejno 0, 6 i 0 fałszywych alarmów na 139 kontroli. W nowym przydziale C wynik wyniósł 0/140. Jednostronna nominalna górna granica 95% wynosi 2,12% przy założeniu niezależności kontroli. Ograniczenie do dwóch nastaw jednego stanowiska uniemożliwia przeniesienie tej granicy na populację instalacji. W UCI 126/126 przecieków wykryto, z trzema fałszywymi wskazaniami na 293 próby bez przecieku. Spośród 279 zaburzeń wskazań wykryto wszystkie, z trzema przypadkami bez wskazania konkretnego czujnika. 283/419 prezentacji wymagało drugiego okna. Krótki błąd ±5% tylko w pierwszym oknie zakończył się właściwą atrybucją w 31/1676 powtórzeń. Trwałe zaburzenia podstawowe miały zakres 1–12%. Oryginalny zapis kontrolny nie ma oddzielnego świadectwa wzorcowania.

## Wynik spoza stanowiska uczącego

Dla Teksasu niezależnością objęto pochodzenie urządzeń i danych względem UCI. W dwóch foldach rozłączono całe topologie w obrębie jednego stanowiska. Pierwsza głowa lokalizacji i głowa przecieku są adapterami, a potwierdzenie oraz jego uczenie wywołują oryginalny kod C16C. Dwa akcelerometry są fizycznymi świadkami. Nie wprowadzano do modelu numeru próby ani kanału uszkodzonego. Pojedyncza konfiguracja dostarcza cztery szeregi dobrane po scenariuszu i przedziale czasu. Nie zweryfikowano sprzętowej synchronizacji urządzeń.

| Topologia testowa | Fałszywy alarm ciśnienia | Trafna lokalizacja | Wykryte przecieki | Fałszywy przeciek | Pełna diagnoza |
|---|---:|---:|---:|---:|---:|
| Rozgałęziona BR | 0/8 | 0/12 | 8/16 | 1/4 | 5/20 |
| Pętlowa LO | 6/8 | 3/12 | 16/16 | 3/4 | 4/20 |
| Razem | 6/16 | 3/24 | 24/32 | 4/8 | 9/40 |

Pierwsze okno zażądało potwierdzenia 16/40 razy. Włączenie drugiego utrzymało na głównym panelu 6/16 fałszywych alarmów. Głowa przecieku poprawnie sklasyfikowała 28/40, przy 32/40 dla stałego wskazania przecieku w tym niezrównoważonym zbiorze. Na panelu sparowanym były 15/40 fałszywych alarmów i 55/320 poprawnych lokalizacji. Wszystkie 360 prezentacji sparowanych pochodzą z tych samych 40 konfiguracji. Warunki dla P1 i P2 z przeciekiem dały w głównej próbie odpowiednio 2/10 i 0/10. Próg 3% ani stabilna atrybucja nie przeniosły się na ten pomiar. Wynik pokazuje zależność od topologii. Sam eksperyment nie rozdziela wpływu czujników, dopasowania regresji i liczby scenariuszy treningowych.

W Żylinie krótsza kapilara wywoływała większy spadek ciśnienia u wszystkich pięciu gazów w obu kolejnych oknach. Przykładowo dla powietrza spadki na kapilarach 100/20 mm wyniosły 60/440 Pa w pierwszym oknie i 110/380 Pa w drugim. Autorzy opisują również stan referencyjny. W pobranym arkuszu znaleziono dziesięć kolumn ciśnień dla dwóch defektów, bez osobnej kolumny referencyjnej. Można tu powtórzyć test uporządkowania skutku. Nie można obliczyć FPR ani sprawdzić PS1/PS2.

## Co wiąże Meta-SBOM z eksperymentem

Ślad wiąże fizyczne źródło z wersją danych, przekształceniem, wersją obserwatora, żądaniem późnego pomiaru, decyzją i późniejszym rozliczeniem. Odtworzenie tego łańcucha pokazuje pochodzenie wyniku. Trafność mierzy się oddzielnie przez porównanie ze stanem ustalonym przez doświadczenie. Hash potwierdza zgodność bajtów. Sam nie certyfikuje fizycznej przyczyny. Plik [evidence/index.json](../evidence/index.json) wskazuje pokwitowania i mianowniki. Zewnętrzny wynik ujemny pozostaje częścią tej samej publikacji.
