# Cykl 15. Czy cyklometr potrafi zakwestionować własne odniesienie?

**Werdykt dla pojedynczej zmiany wzmocnienia: PS1 i PS2 udało się rozróżnić.** W głównej ślepej próbie model wskazał właściwy czujnik w 266/280 zmienionych cykli (95,0%). W pozostałych 14 wykrył sprzeczność i wstrzymał się od wskazania źródła. Nie zamienił PS1 z PS2 ani razu. Przy jednoczesnym przecieku rozpoznał czujnik w 84/84 cyklach, a pełną diagnozę czujnika i pompy podał w 71/84 (84,5%). Model nie przeszedł całej ustalonej bramki rozwojowej.

## Co się zmieniło w algorytmie

W cyklu 14 PS2 służył jako odniesienie i brakowało hipotezy jego awarii. Cykl 15 traktuje oba ciśnienia symetrycznie jako potencjalne źródła błędu. Ze zsynchronizowanych pomiarów mocy, drgań, przepływu i temperatury oraz z kształtu własnego przebiegu przewiduje spodziewany poziom dla każdego z ciśnień. Osobno przewiduje relację obu ciśnień z ich znormalizowanych kształtów. Kiedy wskazania się rozchodzą, sprawdza, czy pojedyncza poprawka PS1 lub pojedyncza poprawka PS2 wyjaśni jednocześnie wszystkie trzy zaobserwowane rozbieżności. Wielkość tej poprawki wyznacza sam. Bada również wspólną zmianę oraz sytuację, w której żadne wyjaśnienie nie pasuje dostatecznie dobrze. W ostatnich dwóch przypadkach może zgłosić alarm bez przypisania winy.

Wykorzystano 1207 oryginalnych cykli do uczenia i 180 do ustalenia progów. Nie używano przykładów z zasymulowanym rozkalibrowaniem podczas tych dwóch etapów. Przed wylosowaniem testu zamrożono model i reguły. Oddzielny proces predykcyjny otrzymał wyłącznie sześć okien pomiarowych z pierwszych 12 sekund. Nie otrzymał stanu pompy, znaku zmiany, jej wielkości, nazwy zmienionego czujnika, czystego bliźniaka ani numeru cyklu. Nazwy kanałów definiowały wejście pomiarowe, bez informacji o wiarygodności danego odczytu. Klucz połączono z predykcjami po ich zapisaniu. Zmiana kolejności i wielkości partii nie zmieniła żadnego wyniku liczbowego.

## Wynik główny na 419 cyklach pokazanych po jednym razie

| Ukryta zmiana | Brak alarmu | Wskazał PS1 | Wskazał PS2 | Alarm bez lokalizacji |
|---|---:|---:|---:|---:|
| Żadne ciśnienie (139) | 109 | 0 | 2 | 28 |
| PS1 (140) | 0 | 131 | 0 | 9 |
| PS2 (140) | 0 | 0 | 135 | 5 |

Tabela dotyczy lokalizacji błędu czujnika bez względu na stan pompy. Dla wszystkich rzeczywiście zmienionych kanałów alarm zadziałał. Pokrycie jednoznaczną lokalizacją wśród zmienionych zapisów wyniosło 95,0%. W 139 zapisach bez dodatkowej zmiany kalibracji model podniósł 30 fałszywych alarmów (21,58%). W dwóch bezpodstawnie wskazał PS2, w 28 odpowiedział „nierozstrzygnięte”. Odpowiedź bez rozstrzygnięcia nie jest trafną diagnozą normy. W obu nastawach wystąpiły fałszywe alarmy. W 29 z 30 przypadków próg przekroczyła siła co najmniej jednej hipotezy, a w jednym jedyną przesłanką było niedomknięcie relacji.

| Stan czujnika i pompy | Trafna ocena czujnika | Trafna pełna diagnoza |
|---|---:|---:|
| Bez dodatkowego błędu czujnika, pompa bez przecieku | 77/97 | 76/97 (78,4%) |
| Bez dodatkowego błędu czujnika, pompa z przeciekiem | 32/42 | 30/42 (71,4%) |
| Błąd PS1 bez przecieku | 89/98 | 89/98 (90,8%) |
| Błąd PS1 i przeciek | 42/42 | 35/42 (83,3%) |
| Błąd PS2 bez przecieku | 93/98 | 91/98 (92,9%) |
| Błąd PS2 i przeciek | 42/42 | 36/42 (85,7%) |

Sam detektor przecieku osiągnął 108/126 trafień przy 3 fałszywych alarmach na 293 cykle bez przecieku. FNR wyniósł 14,29%, a FPR 1,02%. Wśród 18 przeoczeń było 16 słabych i 2 silne przecieki. W głównej próbie pełny stan czujnika i pompy rozpoznano w 357/419 cykli (85,2%). Dla zakwalifikowanych, poprawnie zlokalizowanych zmian średni bezwzględny błąd estymacji wzmocnienia wyniósł 0,075 punktu procentowego. Ta ostatnia miara warunkowa obejmuje wyłącznie przypadki, w których model poprawnie wskazał kanał.

## Porównanie z wcześniejszym odniesieniem

Dla dokładnie tego samego testu PS2 co w cyklu 14 użyto ±5% na wszystkich 419 jednostkach, otrzymując 838 prezentacji. Zamrożony poprzedni model odtworzył wynik: wskazał PS1 809 razy i inne źródło 29 razy. Nowy cyklometr wskazał rzeczywisty PS2 w 802/838 przypadków (95,7%), w 36 zgłosił nierozstrzygniętą sprzeczność. Analogicznie dla PS1 uzyskał 790/838 trafień oraz 48 odmów; wcześniejszy model wskazywał PS1 w 838/838. Nowa funkcja rozpoznawania błędu PS2 ma zatem również mierzalny koszt w diagnostyce PS1.

W głównej próbie usunięcie bezpośredniego sprawdzania relacji PS1–PS2, przy zachowaniu obu przewidywanych poziomów ciśnienia, dało 367/419 pełnych trafień wobec 357/419 pełnego cyklometru. Przy współwystępowaniu błędu i przecieku uproszczenie uzyskało 81/84 poprawnych atrybucji i 68/84 pełnych diagnoz wobec odpowiednio 84/84 i 71/84 dla cyklometru. Uproszczony wariant również potrafi rozpoznać błędne odniesienie. Dodatkowa relacja poprawiła wynik dla współwystępowania w tej realizacji i obniżyła wynik całościowy. Sam iloraz ciśnień pozwalał wykryć sprzeczność, lecz jego zmiana pasuje zarówno do zmiany licznika, jak i zmiany mianownika. Kontrola ilorazowa zgodnie z definicją nie przypisywała jej jednemu źródłu.

## Powtarzane próby i granica lokalizacji

Na tych samych cyklach powtórzono oba znaki w trzech pasmach wielkości (1–3%, 3–7%, 7–12%). Dla każdej jednostki w osobnych prezentacjach stosowano identyczną liczbę jako zmianę wzmocnienia PS1 i PS2. Wśród cykli z przeciekiem było po 756 prezentacji na czujnik. Dla każdego z nich cyklometr poprawnie zlokalizował zmianę w 744/756 (98,4%) i podał pełną diagnozę w 642/756 (84,9%). Wynik 84/84 dla źródła w głównej próbie nie oznacza zatem doskonałej lokalizacji przy każdej dopuszczalnej prezentacji przecieku. Panele powtarzane zawierają nadal tylko 419 różnych jednostek fizycznych.

Przy przesunięciu zera czujnika o ±5% średniego wskazania w oknie cyklometr wykrył sprzeczność we wszystkich 1676 prezentacjach, ale ani razu nie przypisał jej jednoznacznie do PS1 ani PS2. Hipotezy korekty dotyczą zmiany wzmocnienia. Oddzielne próby dwóch jednocześnie rozkalibrowanych ciśnień, wspólnie i przeciwnie, również dały wyłącznie „nierozstrzygnięte” (po 838/838). Gdy ingerencja dotyczyła wyłącznie pomocniczego czujnika mocy EPS1, wszystkie 838 prób dało alarm bez niesłusznego obciążenia PS1 lub PS2. Ten test potwierdza wstrzymanie błędnego przypisania w określonym przypadku. Model nie identyfikuje w ten sposób EPS1.

## Decyzja

Próg dla fałszywych alarmów ciśnienia wynosił 3%, a wynik 21,58%. Dla przeoczeń przecieku dopuszczono 10%, a wynik wyniósł 14,29%. Wymaganych 90% pełnych trafień nie osiągnięto w czterech z sześciu stanów głównych. Wynik rozwojowy pozostaje poniżej progu kwalifikacji. Zbiorów CERTIFICATION ani FINAL nie otwierano.

Wyniki odnoszą się do dwóch znanych nastaw jednego stanowiska. Etykiety przecieku pochodzą z rzeczywistego eksperymentu hydraulicznego. Zaburzenia czujników zasymulowano numerycznie po zamrożeniu modelu. Równoczesność oznacza współwystępowanie w tym samym oknie. Z etykiety cyklu nie wynika chwila powstania przecieku ani dokładność metrologiczna pierwotnych odczytów.

Źródło danych: Helwig, Pignanelli, Schütze. *Condition monitoring of hydraulic systems*. [UCI, DOI 10.24432/C5CW21](https://doi.org/10.24432/C5CW21).
