# Atlas M54 — głowica CAD i gładkie zaokrąglenia

Rafał zgłosił widoczne wielokąty na przewodach, kołnierzach i zaokrąglonych narożnikach. Polecił przenieść głowicę do CAD jak blok. Bazowa rewizja: 9cdc30500371f98f69e02c25da7c6855f7d02020.

## Głowica

- CadQuery 2.7.0 / Open CASCADE: pojedynczy aluminiowy odlew, 24 stalowe gniazda zaworowe (analityczne stożki i cylindry), 24 prowadnice jako oddzielne bryły. Sześć komór pentroof, dwanaście owalnych otworów kolektorów rozgałęzionych loftami do dwóch zaworów na cylinder, sześć studzienek świec, 14 otworów śrub głowicy, zaokrąglone obrzeża odlewu i otwarta galeria wałków z ciągłą ścianą boczną.
- Współrzędne zgodne z dotychczasowym atlasem: Y decku 214, Y wałków 320, pitch 91 mm, przód +Z. Zachowany model bloku. Listwy łożyskowania dalej są oddzielnymi częściami w starej geometrii.
- TIS B30: powierzchnie gniazd Ø32,4/30 mm; kąt 45°, nominalna szerokość 1,65 mm, https://workshop-manuals.com/bmw/3_series_e46/325i_m54_tour/3_technical_data/11__engine_%28m54%29/12__cylinder_head_with_cover/2_td__cylinder_head_with_valve_seat_cover_m54_b_30/ . Referencje ETK 00012824/00156777 zgodnie z poprzednią rekonstrukcją. Rysunki katalogowe nie dają tolerancji odlewu, ścieżek płaszcza wodnego ani wszystkich wymiarów.
- Kontury, lokalizacja niezwymiarowanych otworów, kanały i profile są odtworzeniem atlasowym, nie fabrycznym CAD ani dokumentacją naprawczą. Pełnego płaszcza wodnego i pasowania wszystkich elementów rozrządu nie zweryfikowano.

## Zaokrąglenia pozostałych części

- Nie były CAD i wciąż nie są: adaptacyjna liczba segmentów okręgu w zależności od promienia (zadana strzałka łuku 0,035 mm, limit 128 segmentów, jawne 6/8-kąty zachowane), gęstsze próbkowanie krzywych osi przewodów oraz analityczne normalne powierzchni obrotowych i rury eliptycznej. Zaokrąglona płyta ma rzeczywiste ćwiartki okręgu i zaokrąglenia brzegów zamiast ściętych ośmiokątów. Lofty i normalne wygładzono. Granica 0,035 mm jest celem rozdzielczości, nie gwarancją dla każdego starego profilu i nie jest tolerancją OEM.
- 103 inne części otrzymały więcej trójkątów; maksymalna różnica AABB innych części względem poprzedniej siatki wyniosła 6,565 mm (ze względu na odmienne przybliżenie i zmianę narożników, nie pomiar rzeczywistego detalu). Identyfikatory, rozmieszczenie grup, informacje i współrzędne bazowe bez zmian. Nie oznacza to sprawdzenia kolizji złożenia.
- WebGL2 nadal używa normalnych per wierzchołek i buforów indeksowanych. Tryb High Poly SDF pozostaje dla dwóch starych listew i głowicy tylko przy braku assetu CAD. Gdy CAD dostępny, przycisk STEP przełącza się na aktywną część; głowica i blok nie wymagają dodatkowego High Poly.

## Regeneracja

```bash
python cad/head_m54.py
python cad/mesh_head.py
node tests/cad/test-head-packed.cjs
node tests/cad/test-cad.cjs
```

Skrypty wymagają CadQuery 2.7.0, numpy i Node 20+. STEP w `assets/M54B30-head.step.zip`. Surowy STEP i niepakowana siatka są robocze, nie commitowane. Trzy pliki `head-cad-data-0.js` do `head-cad-data-2.js` i loader `head-cad-packed.js` tworzą jeden bezstratny asset obsługujący file://. Nie usuwać części danych osobno. Po `git fetch` / `git pull --ff-only` otwórz index.html → DEV → Głowica cylindrów.

## Weryfikacja

- OCCT: 1 poprawny połączony odlew (1979 powierzchni, 6 404 613 mm³), 24 poprawne gniazda, 24 poprawne prowadnice. Reimport STEP potwierdził 49 poprawnych brył.
- 7 grup testów objętościowych: 0 mm³ niepożądanej objętości (kolizje gniazd/panew prowadnic z odlewem, otwory pod śruby i świece, gardziele zaworów, otwory prowadnic i otwarcie kolektorów). Raport `assets/head-validation.json`. Nie jest to dowód dokładności fabrycznej, kompletności kanałów ani pasowania całego złożenia.
- Meshing OCCT: 688 512 wierzchołków, 1 030 712 trójkątów. 0,015 mm liniowo, 0,085 rad kątowo; pozycje kwantyzowane 0,01 mm. Kandydat 0,04 rad miał prawie 3 mln trójkątów i ~22 MB assetu: świadomie użyto umiarkowanej teselacji z zachowaniem normalnych CAD i tej samej odchyłki liniowej. Finalne dane podzielone na trzy części po ~2,36 MB; pack test potwierdził zgodność czterech buforów. ZIP bez błędów.
- GLSL ES 3.00: kompilacja, linkowanie oraz osiem renderów głowicy, w tym 450% zbliżenie, Mesa GLES 3.2 llvmpipe; dodatkowe sześć renderów starej i nowej geometrii przewodu dolotowego, termostatu i pokrywy: [głowica](../cad/head-review.jpg), [przed i po](../cad/rounding-review.jpg).
- Node: 111/111 części pojedynczo wyrenderowane, identyfikatory i podstawowe dane zachowane, blok CAD i listwy niezmienione. Testy DEV, wyszukiwanie, nawigacja, izolacja, High Poly listew, buforowanie, wybór i CPU fallback zaliczone (WebGL2 API mock; rzeczywisty shader testowany osobno).
- Liczba trójkątów pełnego katalogu: 2 044 712 → 3 816 702. Nie zmierzono FPS w przeglądarce ani na RTX 3060 Rafała. Na słabszym GPU wzrost gęstości może obniżyć wydajność; następny krok jeśli potrzebny: LOD CAD i ograniczenie geometrii podczas interakcji. 
