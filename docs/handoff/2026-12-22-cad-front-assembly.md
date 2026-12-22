# Atlas M54 — złożenie przednie i kompletny tor dolotowy

Rewizja bazowa: 30b1a1f3c7f0cc003862e416e0ec65bcd48c387f. Poprzedni index i wszystkie assety pozostają w historii Git. Zmiana dotyczy 15 istniejących pozycji katalogu: głowica, uszczelka głowicy, obudowa rozrządu, oba łańcuchy, VANOS, wlot pod maską, dolna obudowa filtra, wkład filtra, pokrywa filtra, MAF, dwa kolanka dolotu (jedna pozycja DEV), przepustnica, ICV, DISA, kolektor.

## Referencje i ograniczenia

- BMW ETK E46 330Ci M54: grupa 13, obudowa filtra powietrza, przepływomierz, oddzielne dwa kolanka dolotowe (z odnogą do ICV); grupa 11, kolektor dolotowy, VANOS i obudowa rozrządu. Diagramy i katalog: https://www.realoem.com/bmw/enUS/select
- BMW TIS M54: demontaż zespołu double VANOS oraz głowicy, współpracujące powierzchnie komory łańcucha.
- Wykorzystano topologię zespołu z katalogu i istniejące układy odniesienia atlasu. To niezależna rekonstrukcja CAD; nie dysponujemy fabrycznym STEP ani zwymiarowanymi rysunkami produkcyjnymi. Geometria otworów, promienie, obrys odlewów, pozycja w komorze silnikowej, szczegóły elektrozaworów, przekroje kanałów oraz podziałka łańcucha są szacowane. Nie wykonano pomiaru wymiarowego oryginalnego silnika ani pełnej analizy kolizji z wyposażeniem auta.

## Co zmieniono

- Zintegrowana górna komora łańcucha w odlewie głowicy, poprawiona uszczelka z otwartym oknem rozrządu i dolna obudowa z wnęką odpowiadającą obu obwiedniom łańcuchów. Zamknięta przednia ściana komory zasłania wcześniej widoczne od przodu ogniwa. VANOS: odlew z dwoma wydrążonymi komorami nastawników, kołnierz, dwa tłoki, pokrywy, śruby i dwa elektrozawory, lokalne wybranie zapewniające prześwit przy króćcu chłodziwa. Łańcuchy: 94 + 48 indywidualnie odtworzonych ogniw, płytek, sworzni i rolek; 4 koła. Przebieg po stycznych do kół, model statyczny; przybliżony pitch 8,9 mm.
- Wlot spod maski jako wydrążony kanał z przewężeniem, dolny airbox i osobna pokrywa z żebrami, wymienny wkład papierowy z harmonijką, przepływomierz z przewężeniem i gniazdem elektrycznym, dwa wydrążone kolanka z opaskami i odnogą biegu jałowego, ICV, przepustnica z ruchomym elementem modelowanym w pozycji otwartej, DISA i dodatkowy otwór ICV w kolektorze.
- Prawdziwe bryłowe STEP, siatki wygenerowane z OCCT, normalne z powierzchni. WebGL2 używa teselacji z lokalną bazą kwantyzacji 0,01 mm. Brak podmiany pozostałych 96 geometrii. Liczba pozycji DEV nadal 111; ZIP STEP dostępny dla każdej przebudowanej pozycji.

## Odtworzenie

CadQuery 2.7.0, numpy, scipy, Node 20+. Pobierz z rewizji bazowej ZIP trzech bazowych STEP i rozpakuj do assets/ pod nazwami M54B30-head-base.step, M54B30-timing-base.step, M54B30-intake-base.step. Następnie:

```bash
python cad/front_chain.py
python cad/mesh_front.py head timing
python cad/m54_intake_idle_port.py
python cad/m54_chain_links.py
python cad/m54_air_vanos.py
python cad/check_front_assembly.py
node tests/cad/test-front-packed.cjs
node tests/cad/test-cad.cjs
```

Pliki STEP bez zip i surowe siatki są generowane lokalnie tylko na czas prac. Nie commitować surowych danych. Weryfikacja bezstratności wymaga surowych siatek, czyli najpierw uruchomienia generatorów. Należy trzymać skrypty packed razem ze wskazanymi w index fragmentami data. Poprzednie head-validation, timing-validation i intake-validation dotyczą ich odpowiednich wcześniejszych rewizji, najnowsza kontrola złożenia: assets/front-assembly-checks.json.

## Wynik końcowy

- Reimport 15 STEP: wszystkie bryły poprawne (w tym 49 w głowicy, 2 w obudowie, 572 w zespole łańcuchów, 21 w VANOS). Weryfikacja ZIP.
- 0 mm³ przecięcia w trzech parach głównych odlewów: głowica–obudowa, głowica–VANOS, obudowa–VANOS. 0 mm³ przecięcia sprawdzanych obwiedni łańcuchów z odlewami; 8 dodatnich prób materiałowych ściany przedniej. Próby objętościowe ośmiu przekrojów połączeń dolotu: 0 mm³ przeszkód w wybranych rdzeniach, z wyłączeniem ruchomego motylka przepustnicy i jego osi. To lokalne próby połączeń, nie kinematyka, CFD ani kompleksowa kontrola kolizji.
- 15/15 pakowanych siatek zgodnych bitowo we wszystkich czterech buforach i metadanych. 96/96 pozostałych siatek identycznych z bazą. 111/111 części wyrenderowanych w teście DEV. Test GPU mock obejmuje upload/rysowanie/cache/fallback; renderer GLSL ES 3.00 wykonany na Mesa GLES 3.2 llvmpipe z rzeczywistymi buforami atlasu (9 widoków złożenia przodu, dolotu i VANOS-u). 4 669 527 → 5 504 758 trójkątów. Wydajność na RTX 3060 nie została zmierzona.
- Podglądy: [przód i VANOS](../cad/front-review.jpg), [kompletny dolot](../cad/intake-system-review.jpg). Kadry generowane z modelu atlasu, nie z fotografii oryginału.
