# Cykl 16. Fałszywe alarmy poniżej 3% przy rozpoznawaniu PS1, PS2 i przecieku

**W świeżej ślepej próbie wariant potwierdzający 16C osiągnął 0/140 końcowych fałszywych alarmów ciśnienia.** Wykrył 279/279 trwałych zaburzeń wzmocnienia od 1% do 12%. Prawidłowo wskazał konkretny czujnik w 276 przypadkach (98,9%), trzy razy zgłosił alarm bez przypisania źródła i ani razu nie zamienił PS1 z PS2. We wszystkich **84/84** cyklach ze współwystępującym przeciekiem podał poprawną pełną diagnozę. Na dokładnych zapisach próby cyklu 15 końcowe fałszywe alarmy spadły z **30/139 (21,58%) do 0/139**.

## Co kosztowała poprawa

Wariant 16C wykorzystuje oprócz wejść cyklu 15 trzeci pomiar ciśnienia PS3 i pomiar przepływu FS1. Oddzielny detektor przecieku otrzymuje dodatkowe kanały, lecz nie otrzymuje odczytów podejrzanych PS1/PS2. W 12. sekundzie podaje stan pompy. Dla ciśnienia reguła pierwszego okna szuka zgodnego sygnału z przewidywanego poziomu każdego czujnika, dodatkowego ciśnienia i przepływu oraz relacji PS1–PS2. Wstępne podejrzenie uruchamia fizycznie odrębną w czasie obserwację. Dopiero zgodność z kolejną fazą pracy stanowi podstawę końcowego alarmu.

Po 12 s 16C zamówił drugi odcinek nagrania w 283/419 cykli. Obejmowały one wszystkie 279 cykli z zaburzeniem i 4/140 cykli bez rozkalibrowania. Te cztery wstępne podejrzenia zostały cofnięte. Jeżeli operator dostawałby powiadomienie już przy żądaniu drugiego pomiaru, jego FPR dla tej próby wyniósłby 4/140 = 2,86%. Na historycznej próbie analogiczny wczesny wskaźnik wyniósł 6/139 = 4,32%. Wynik 0% dotyczy końcowych powiadomień. Przez 136/419 cykli decyzja o ciśnieniu była gotowa po 12 s, przez 283/419 po 24 s, średnio po 20,11 s. Są to czasy dostępności sygnałów w nagraniu, a nie zmierzony czas reakcji instalacji produkcyjnej.

## Od pierwszej poprawki do potwierdzenia

Etapy były zaplanowane i zamrożone kolejno. Powód przejścia między nimi wynikał z poprzedniego pomiaru. Każdy otrzymał własne ziarno po zamrożeniu. Wyniki na różnych głównych przydziałach nie są bezpośrednio sparowane; wspólne porównanie zapewnia próba historyczna, powtórzona bez zmiany fizycznych cykli i mnożników.

| Model | Najpóźniejszy odczyt | Fałszywe alarmy na wspólnej próbie C15 | Właściwy czujnik i przeciek na tej samej próbie | Fałszywe alarmy na własnej świeżej próbie |
|---|---:|---:|---:|---:|
| C15 | 12 s | 30/139 | 71/84 | 30/139 w cyklu 15 |
| 16A, potwierdzenie przez dwie relacje w jednym oknie | 12 s | 0/139 | 64/84 | 0/140 |
| 16B, dodatkowe PS3 i FS1 | 12 s | 6/139 | 84/84 | 5/140 |
| 16C, dodatkowa obserwacja na żądanie | 24 s | 0/139 | 84/84 | 0/140 |

Pierwszy wariant spełnił cel swoistości, ale na własnej głównej próbie pominął 50/279 zaburzeń. Drugi wykrył wszystkie 279 i rozpoznał wszystkie współwystępujące przecieki, przy 5/140 fałszywych alarmów (3,57%). To nie spełniało limitu. Trzeci zachował tę samą wczesną regułę B i ten sam detektor przecieku. Dołożył niezależnie dopasowane odwzorowania z przedziału 12–24 s oraz warunek zgodności kierunku utrzymującego się zaburzenia. Wyniku C nie należy przypisywać samej zmianie progu w algorytmie działającym w 12. sekundzie.

## Wynik nowej głównej próby 16C

| Stan rzeczywisty | Liczba cykli | Trafna ocena czujnika | Trafna pełna diagnoza czujnika i pompy |
|---|---:|---:|---:|
| Bez dodatkowego błędu czujnika, bez przecieku | 98 | 98 | 97 |
| Bez dodatkowego błędu czujnika, z przeciekiem | 42 | 42 | 42 |
| Błąd PS1 bez przecieku | 98 | 95 | 94 |
| Błąd PS1 i przeciek | 42 | 42 | 42 |
| Błąd PS2 bez przecieku | 97 | 97 | 96 |
| Błąd PS2 i przeciek | 42 | 42 | 42 |

Spośród 126 przypadków przecieku wykryto 126. Sam detektor pompy zgłosił trzy fałszywe przecieki na 293 cykle bez przecieku (FPR 1,02%). To osobny wynik od 0/140 dla alarmu ciśnieniowego. Wszystkie trzy nierozstrzygnięte atrybucje policzono jako nietrafienia. Pełny stan rozpoznano w 413/419 cykli (98,57%); najniższa trafność wśród sześciu stanów wyniosła 94/98 (95,92%). W obu nastawach końcowych fałszywych alarmów ciśnienia było zero: 0/110 i 0/30.

Zaobserwowany FPR wyniósł 0%. Dokładna jednostronna górna granica 95% dla 0/140 to 2,12%, pod warunkiem niezależnych prób Bernoulliego o tym samym prawdopodobieństwie błędu. Założenie to nie zostało dowiedzione dla cykli jednej maszyny. Dla mniejszej nastawy wynik 0/30 daje analogiczną granicę 9,50%. Zatem osiągnięto ustalone progi punktowe na wspólnej próbie rozwojowej, bez podstaw do deklarowania populacyjnego limitu dla każdej nastawy lub drugiej instalacji.

## Gdzie wynik się kończy

Na osobnym panelu wszystkie 419 pierwotnych cykli bez dodatkowej zmiany kalibracji dały zero końcowych alarmów ciśnieniowych. Na dopasowanym panelu powtarzanych amplitud i znaków wystąpiły 3 przeoczenia na 5028 prezentacji trwałego zaburzenia. Żaden przypadek nie skończył się wskazaniem przeciwnego czujnika. W podgrupie ze współwystępującym przeciekiem pełna diagnoza była poprawna w 754/756 prezentacji PS1 i 756/756 prezentacji PS2. Są to powtórzenia na tych samych fizycznych cyklach, a nie nowe niezależne obiekty.

**Kosztem jest słaba wykrywalność krótkiego błędu.** Gdy zmiana ±5% obejmowała wyłącznie pierwsze okno, końcowy alarm wystąpił w 91/1676 prezentacji, a źródło rozpoznano w 31/1676. Przy zmianie wyłącznie w drugim oknie alarm wystąpił w 44/1676 prezentacji, a źródło rozpoznano w 11/1676. W tym drugim eksperymencie większość przypadków miała już zakończoną obserwację. W osobnym teście amplitud 0,1–1% pominięto 1966/3352 prezentacji. Pełny wynik dla trwałych zmian 1–12% nie obejmuje tych klas zdarzeń.

Przy jednoczesnych jednakowych albo przeciwnych zmianach obu ciśnień model w każdym z dwóch paneli zgłosił po 838/838 alarmów bez wskazania pojedynczego źródła. Gdy zakłócano wyłącznie nowy kanał pomocniczy, model nie był zaprojektowany do rozpoznania jego awarii: w panelu samego PS3 zgłosił 3/838 niespecyficzne alarmy, a w panelu samego FS1 22/838. W obu panelach pozostałe prezentacje kończył bez alarmu ciśnieniowego. Odporność na dowolną awarię kanału pomocniczego pozostaje otwarta.

## Zaślepienie i status

Do modelowania wykorzystano 1207 cykli TRAIN, a do kalibracji progów także 180 cykli TUNE. Źródłem metryk głównych jest 419 cykli DEVELOPMENT z dwóch innych nastaw, używanych w dotychczasowym programie badawczym. Modele widziały podczas predykcji wyłącznie odpowiednie próbki pomiarów. Kanał zaburzony, znak i wielkość zmiany, czysty bliźniak, stopień przecieku i klucz pozostały po stronie oceniającej. W C późne okno przesyłano do procesu predykcyjnego wyłącznie po zgłoszeniu zapotrzebowania. Klucze łączono z werdyktami po zapisie predykcji. Próba A/B pomogła ustalić kierunek dalszych badań; ponowne wykorzystanie DEVELOPMENT ogranicza niezależność końcowego sprawdzenia. Żadnej zmiany progów C nie wykonano po jego ocenie. Pierwsze profile walidacyjne B i C nie są tym samym przydziałem, ich identyczne odpowiedniki zachowano w panelach historycznych.

Przecieki mają rzeczywiste cykliczne etykiety źródłowe. Rozkalibrowanie zasymulowano przez zmianę wskazań z zachowaniem rozdzielczości zapisu. Brak ingerencji oznacza oryginalny zapis, bez niezależnej ekspertyzy metrologicznej czujnika. Rezerwy CERTIFICATION i FINAL pozostały zamknięte. To pozytywny wynik rozwojowy pod kątem żądanego limitu końcowych alarmów i pełnej diagnozy przy trwałym rozkalibrowaniu.

Źródło danych: N. Helwig, E. Pignanelli, A. Schütze. *Condition monitoring of hydraulic systems*. [UCI, DOI 10.24432/C5CW21](https://doi.org/10.24432/C5CW21).
