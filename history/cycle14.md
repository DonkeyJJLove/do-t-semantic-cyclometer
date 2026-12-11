# Cykl 14. Czy obserwator sam odróżnia przeciek od zmiany kalibracji?

**Werdykt: częściowo.** Po 12 sekundach pomiaru obserwator poprawnie nazwał oba zjawiska w 52 z 63 cykli, w których rzeczywistej etykiecie przecieku towarzyszyła ukryta zmiana wzmocnienia. Prawidłowo rozpoznał 352 z 419 pełnych stanów. Dla detekcji przecieku spełnił założone progi punktowe. Dla detekcji zmiany kalibracji przekroczył oba limity błędu. Decyzja dla całego eksperymentu: brak kwalifikacji.

## Co obserwator wiedział

Uczył się na 1207 oryginalnych cyklach z ośmiu nastaw. Znał treningowe etykiety przecieku. Do ustalenia progów kalibracyjnych wykorzystał 180 oryginalnych cykli z dwóch dalszych nastaw, bez etykiet pompy w obliczeniu progu. Nie dostał lekcji zawierającej celowo rozkalibrowany kanał. Model, kod oraz reguły oceny zamrożono przed wylosowaniem głównej próby. Podczas każdej predykcji otrzymywał wyłącznie zsynchronizowane pomiary. Wartość zaburzenia, jego znak, tożsamość uszkodzonego kanału, numer cyklu, etykiety i wersja pierwotna pozostały po stronie oceniającej. W głównej próbie każdy cykl pokazano raz. Powtórzenie tych samych wejść w zmienionej kolejności i przy innych rozmiarach partii dało identyczne decyzje i wyniki liczbowe.

Model wykorzystuje dwa źródła wiedzy o stanie: zmiany kształtu przebiegów oraz relacje z innymi czujnikami. Z pierwszych 12 sekund wyznacza prawdopodobieństwo przecieku i przewiduje spodziewany poziom ciśnienia PS1, mocy EPS1 oraz drgań VS1. Porównuje rzeczywisty poziom każdego sygnału z poziomem przewidywanym. W wariancie głównym ma dostęp do trzech dodatkowych czujników: drugiego pomiaru ciśnienia PS2, przepływu FS2 i temperatury TS1. Wszystkie dotyczą tej samej maszyny. Wartości estymowanego błędu kalibracji są wyjściem obliczonym z pomiarów.

W 209 spośród 419 cykli wprowadzono zmianę wzmocnienia w jednym z trzech nadzorowanych kanałów. Losowano wzmocnienie i osłabienie o 1–12%, w trzech wcześniej określonych pasmach. Dla pozostałych 210 cykli zachowano oryginalne odczyty z taką samą kwantyzacją. Pojęcie „oba” oznacza przeciek i zmienione wskazanie w tym samym oknie. Dane opisują stan przecieku na cykl i nie pozwalają wyznaczyć chwili jego powstania.

## Cztery prawdziwe stany i cztery możliwe odpowiedzi

| Prawda / odpowiedź modelu W12 | Norma | Tylko przeciek | Tylko kalibracja | Oba | Trafienie dokładne |
|---|---:|---:|---:|---:|---:|
| Norma | 135 | 3 | 9 | 0 | 135/147 = 91,8% |
| Tylko przeciek | 0 | 62 | 0 | 1 | 62/63 = 98,4% |
| Tylko kalibracja | 39 | 1 | 103 | 3 | 103/146 = 70,5% |
| Oba | 1 | 8 | 2 | 52 | 52/63 = 82,5% |

Wśród 11 niepełnych rozpoznań jednoczesnych zdarzeń w ośmiu model zgłosił tylko przeciek, w dwóch tylko kalibrację, a w jednym żadnego zjawiska. W przypadkach samego błędu kalibracji najczęstszą pomyłką było wskazanie normy (39 przypadków).

Niezależnie od drugiej etykiety rozpoznano 123/126 przecieków. Było 7 fałszywych alarmów na 293 cykle bez przecieku (FPR 2,39%) i 3 przeoczenia na 126 przecieków (FNR 2,38%). Kalibracja miała 160/209 wykryć, 10 fałszywych alarmów na 210 niezmienionych cykli (FPR 4,76%) i 49 przeoczeń na 209 zmian (FNR 23,44%). Spośród wszystkich 209 zmienionych cykli obserwator poprawnie wskazał również kanał i znak w 159 (76,1%). Średni błąd bezwzględny estymacji na rzeczywiście zmienionym kanale wyniósł 1,47 punktu procentowego. Znajomość prawdziwego kanału była wykorzystywana wyłącznie do wyliczenia tej ostatniej miary.

## Gdzie kończy się rozróżnialność

W głównej próbie model wykrył 72/72 zmiany ciśnienia PS1, 70/71 zmian mocy EPS1 oraz 18/66 zmian drgań VS1. Drgania odpowiadały za 48 z 49 przeoczonych zmian kalibracji. Dla mocy, która wcześniej po sztucznej zmianie o +5% wywoływała masowe fałszywe alarmy przecieku, w ślepej próbie uzyskano 22/23 poprawne rozpoznania przy współwystępowaniu obu zjawisk.

Każdy z 419 oryginalnych cykli sprawdzono także bez zaburzenia i w 18 wariantach wzmocnienia. Tych powtórzeń nie należy traktować jako niezależnych jednostek statystycznych. Dają porównanie czujników na tych samych warunkach fizycznych.

| Zmieniony czujnik w próbach sparowanych | Wykryte zmiany | Właściwy sensor wskazany alarmem | Poprawny pełny stan przy przecieku i zmianie |
|---|---:|---:|---:|
| PS1, ciśnienie | 2514/2514 | 2514/2514 | 738/756 = 97,6% |
| EPS1, moc | 2508/2514 | 2507/2514 | 738/756 = 97,6% |
| VS1, drgania | 696/2514 | 662/2514 | 235/756 = 31,1% |

Przy zmianach VS1 o 1–3% oba zjawiska rozpoznano zaledwie 7 razy na 252 prezentacje. W paśmie 3–7% było to 39/252, a w paśmie 7–12% już 189/252. Średni błąd estymacji wzmocnienia wynosił odpowiednio dla trzech nadzorowanych kanałów 0,04, 0,20 i 3,94 punktu procentowego. Dane wskazują słabszą zdolność przewidywania prawidłowego poziomu drgań w tej architekturze i przy tej rozdzielczości. Nie rozstrzygają, ile odpowiada za to próbkowanie, ile naturalna zmienność drgań i ile sam regresor.

## Co wniosły dodatkowe pomiary

| Dostępne dane | Oba stany poprawnie w głównej próbie | Dokładność czterech stanów |
|---|---:|---:|
| Tylko trzy nadzorowane czujniki, 12 s | 40/63 = 63,5% | 68,5% |
| Dodatkowe PS2, FS2, TS1, 12 s | 52/63 = 82,5% | 84,0% |
| Dodatkowo późniejszy przepływ FS1, 50 s | 55/63 = 87,3% | 85,2% |

W późniejszym wariancie pompa została sklasyfikowana prawidłowo w 419/419 cykli głównych, a 56/209 zmian kalibracji przeoczono. Późniejszy przepływ poprawił rozpoznanie pompy, ale nie usunął problemu wykrywania błędnego wskazania czujnika drgań.

## Próby poza głównym założeniem

Osobno sprawdzono przesunięcie zera czujnika. Dla sześciu oddzielnych przesunięć (trzy kanały, dwa znaki) model poprawnie rozpoznał oba zjawiska w 522/756 prezentacji (69,0%). Przesunięcie miało wartość ±5% średniego poziomu danego okna. Próg detekcji i modele były takie same.

W oddzielnej kontroli zmieniono wyłącznie referencyjny PS2 o ±5%, pozostawiając wszystkie trzy nadzorowane czujniki bez dodatkowej ingerencji. W 838/838 prezentacjach model W12 podniósł alarm przypisany jednemu z nadzorowanych czujników. Wskazał PS1 aż 809 razy, a EPS1 pozostałe 29. Zatem model wykrywa sprzeczność pomiarów, ale przy błędzie przyjętego odniesienia przypisuje ją niewłaściwemu źródłu. Architektura dopuszcza wskazanie tylko trzech nadzorowanych kanałów. Jej hipotezy diagnostyczne nie obejmują awarii samego PS2.

## Ograniczenia

Wykorzystano ponownie dwie nastawy rozwojowe jednego stanowiska. Nowy był ukryty przydział zaburzeń i zaślepiony przepływ danych, a nie fizyczne źródło testowe. Przecieki mają rzeczywiste etykiety eksperymentalne, a zmiany kalibracji wstrzyknięto numerycznie do nagrań. Oryginalny zapis traktowano jako odniesienie dla braku dodatkowej zmiany. Czas decyzji 12 s lub 50 s oznacza moment dostępności ostatniej próbki w nagraniu. Rezerwy CERTIFICATION i FINAL pozostały zamknięte.

Źródło: Helwig, Pignanelli, Schütze. *Condition monitoring of hydraulic systems*. [UCI, DOI 10.24432/C5CW21](https://doi.org/10.24432/C5CW21).
