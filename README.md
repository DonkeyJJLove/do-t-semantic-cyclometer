# DO-T · Cyklometr semantyczny

Czy obserwator potrafi wykryć przeciek, wskazać rozkalibrowany czujnik ciśnienia i zdecydować, kiedy potrzebuje drugiego pomiaru? To repozytorium zawiera kod działającego obserwatora, historię badań, predykcje jednostkowe, ujawnione klucze i procedurę odtworzenia z trzech niezależnych źródeł pomiarów.

**Na stanowisku hydraulicznym UCI wariant 16C obniżył końcowe fałszywe alarmy z 30/139 do 0/139 w porównaniu parami. W ślepym przydziale rozpoznał czujnik i towarzyszący mu przeciek w 84/84 przypadkach. Na niezależnej sieci wodnej przeniesiony mechanizm uzyskał 6/16 fałszywych alarmów i tylko 2/20 trafnych diagnoz błędu czujnika z przeciekiem.** Granica 3% ma potwierdzenie na próbie rozwojowej UCI. Zewnętrzny wynik obala tezę o zachowaniu tej skuteczności przez badaną adaptację między stanowiskami.

| Źródło i próba | Co pochodzi z fizycznego doświadczenia | Co sprawdzono | Wynik |
|---|---|---|---|
| UCI 447, 419 cykli DEVELOPMENT, 2 nastawy | Ciśnienie, przepływ, moc, drgania, temperatura i etykieta stanu pompy | Zamrożony C16C, ślepy błąd wzmocnienia 1–12%, PS1/PS2 i przeciek | 0/140 fałszywych alarmów ciśnienia, 276/279 trafnych lokalizacji, 42/42 PS1 z przeciekiem i 42/42 PS2 z przeciekiem |
| Teksas, 40 konfiguracji, 2 topologie | Dwa dynamiczne ciśnienia, dwa akcelerometry i fizyczne usterki przewodu | Ponowne uczenie na jednej topologii, test na drugiej, oryginalna reguła potwierdzenia, ślepy błąd ±5% lub ±10% | 6/16 fałszywych alarmów, 3/24 trafne lokalizacje, 2/10 P1 z przeciekiem i 0/10 P2 z przeciekiem |
| Żylina, 10 profili, 5 gazów | Przebiegi ciśnienia dwóch fizycznych kapilar o różnych długościach | Czy kierunek różnicy spadku ciśnienia utrzyma się w obu oknach 450 s | 5/5 zgodnych par. Ten arkusz pozwala sprawdzić wyłącznie kierunek skutku |

Kalibrację PS1/P1 i PS2/P2 zmieniono cyfrowo na rzeczywistych nagraniach. Dowód działania dla fizycznie rozkalibrowanego przetwornika wymaga próby ze wzorcem. Test między topologiami korzysta z osobnych wag i kanałów. W oryginalnym UCI zarówno brak alarmu, jak i koszt drugiego pomiaru można sprawdzić na poziomie pojedynczego cyklu. 136 z 419 decyzji ciśnieniowych zakończyło się po 12 s, pozostałe 283 po 24 s.

## Wspólna metodyka projektowania obserwowalności

[Inżynieria predykcyjnej obserwowalności](https://github.com/DonkeyJJLove/writeups/tree/master/badania/predictive-observability) jest wspólną metodyką dla AI Observability Cyclometer, DO-T Log Observatory i DO-T Semantic Cyclometer. Prowadzi od pytań operacyjnych i brakujących rozróżnień, przez dobór pomiarów i budowę metastruktury, do porównania jakości oraz całkowitego kosztu obserwacji.

Rolą tego repozytorium jest badanie relacji między pomiarami fizycznymi: rozpoznawania błędu czujnika, diagnozowania przecieku i warunkowego pozyskiwania drugiego okna pomiarowego. Doświadczenia dostarczają przykładów rozróżniania zmiany stanu instalacji od zmiany właściwości instrumentu oraz sprawdzania, czy reguła obserwacji zachowuje jakość po przeniesieniu na inne stanowisko.

Wspólna metodyka wyznacza dalszy proces projektowania. Wyniki UCI, Teksasu i Żyliny zachowują odrębne zadania i granice interpretacji opisane w [łańcuchu dowodowym](docs/dowod.md). Własne zastosowanie rozpoczyna [protokół badania stanowiska](docs/badanie-wlasne.md), a wymagania porównania zewnętrznego opisuje [protokół opublikowany przed oceną](docs/protokol-zewnetrzny.md).

**Powrót sygnału a powrót sprawności.** W [przykładzie MOON ŁOŚ 16.0.3 DEV](https://github.com/DonkeyJJLove/writeups/blob/6aa64144911dbd9f4137e67bf0a5edaaf8ccc875/badania/predictive-observability/MOON-LOS-16.0.3-DEV.md) trzy kolejne pełne odczyty z odstępami do 90 sekund potwierdzają wznowienie obserwacji. W eksperymencie z czujnikiem ciśnienia seria ponownie dostępnych próbek wciąż może zawierać ten sam błąd kalibracji. Aby go ocenić, porównaj pomiar z niezależnym odniesieniem. Długość serii i dopuszczalne odstępy ustal dla badanego przyrządu. Próg z dzienników Windows obowiązuje wyłącznie w tamtym przykładzie.

W [MOON ŁOŚ 16.0.10 DEV](https://github.com/DonkeyJJLove/moon-los/blob/0dcddd6aef9314f5cd8d6b7719ba2f0c307c00c5/R27-RELEASE-16.0.10-DEV.md) zmiana generacji obserwatora unieważnia ramkę rekonstrukcji. W ćwiczeniu z czujnikiem sprawdź ten warunek po ponownej kalibracji, nawet jeżeli odczyt liczbowy się powtórzył.

## Odtworzenie

```bash
git clone https://github.com/DonkeyJJLove/do-t-semantic-cyclometer.git
cd do-t-semantic-cyclometer
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python verify.py
python reproduce.py --cache data --out runs/pierwszy
```

Audyt zapisanych wyników trwa kilka sekund i nie wymaga pobierania danych. Pełny przebieg pobiera archiwa, sprawdza ich SHA-256, uczy modele, losuje przydziały ze wskazanymi ziarnami, wydaje decyzje, otwiera klucze i porównuje wynik. Przygotuj co najmniej 4 GB wolnego miejsca. [Samodzielna reprodukcja, jedno wejście i protokół własnego stanowiska](docs/badanie-wlasne.md)

## Materiał badawczy

- [Łańcuch dowodowy i interpretacja cykli 9–16](docs/dowod.md)
- [Cykl 16 wraz z historycznymi alternatywami A, B i niepowodzeniami](cycle16/RAPORT.md)
- [Protokoły, kod i rejestry cykli poprzedzających](history)
- [Protokół zewnętrzny opublikowany przed oceną](https://github.com/DonkeyJJLove/do-t-semantic-cyclometer/commit/48114fbfb41276c9ca5404815c87ccfdf1f3fc21)
- [Pokwitowanie pełnej reprodukcji z publicznego klonu](evidence/reprodukcja-publiczna.json)
- [Indeks dowodów](evidence/index.json) · [rejestr źródeł i sum](external/inputs.json) · [atrybucja i cytowanie](docs/zrodla.md)
- [Katalog badawczy Meta-BOM / Meta-SBOM](https://github.com/DonkeyJJLove/writeups/tree/master/badania/meta-bom)

**English abstract.** DO-T uses relationships between measurements to attribute a pressure-sensor gain error and diagnose leakage. A second acquisition window is requested only when the initial pressure decision needs confirmation. Archived UCI trials support this design on one development bench. A preregistered adaptation to an independent water network failed its 3% false-alarm target under cross-topology testing. Another experiment verified persistence of pressure-drop ordering across five gas pairs. Code, sealed predictions, scoring keys and failed trials are available for inspection and replay.

## R20 i obserwowalność przez człowieka

Wyniki R20 dotyczą planowania obserwacji w syntetycznych rodzinach; nie zmieniają wyników pomiarów fizycznych tego repozytorium i nie dowodzą transferu przyczynowego między domenami. Nowy kierunek wymaga wyemitowania zrozumiałego śladu pracy algorytmu: odczytanych dowodów, luk, pozostałych hipotez, uzasadnienia kolejnego pomiaru i potwierdzonego skutku. Zrozumiałość operatora nie została jeszcze zmierzona. [R20: wynik kwalifikacji i granice dowodu](https://github.com/DonkeyJJLove/writeups/blob/master/badania/predictive-observability/R20-wyniki-i-koncepcja-kontroli-czlowieka.md).
