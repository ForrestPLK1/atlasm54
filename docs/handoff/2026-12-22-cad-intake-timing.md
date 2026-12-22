# Atlas M54 — kolektor dolotowy i dolna obudowa rozrządu w CAD

Rewizja bazowa: b77873af32a9f8635cd7be2d7628456cf287c42b. Kopia index.html sprzed zmiany zachowana lokalnie jako index-before-20261222-2153.html; poprzednia rewizja pozostaje w historii Git. Wymieniono tylko geometrię części `dolot` i `dekiel`, z zachowaniem identyfikatorów i grup. Obie mają STEP oraz stałą teselację B-Rep w WebGL2; stary model służy wyłącznie jako awaryjny fallback.

## Referencje

- BMW ETK, E46 330Ci M54, kolektor 11617525753; rysunek zespołu: https://www.realoem.com/bmw/images/diag_2yrb.jpg — sześć kanałów, osprzęt DISA i przepustnica, dziewięć nakrętek AM7.
- BMW ETK, dolna obudowa 11141436720; rysunek zespołu: https://www.realoem.com/bmw/images/diag_jjd.jpg — uszczelniacz 48×65×10, czternaście śrub M6 (10×32 i 4×62), dwa kołki Ø5.
- Rysunki katalogowe przedstawiają topologię, lecz nie są zwymiarowaną dokumentacją produkcyjną. Atlasowa pozycja kołnierzy, promienie i przebieg kanałów są niezależną rekonstrukcją. Nie mamy fabrycznego STEP ani skanu metrologicznego.

## Model

- Układ współrzędnych: X w stronę dolotu, Y pion, Z w stronę rozrządu, pitch 91 mm. Kołnierz dolotu X=98 i Y=264 zgodny z głowicą istniejącego atlasu. Dziewięć otworów M7 odtwarza wybrane pozycje studzienek głowicy, nie zweryfikowany wzór OEM. Kanały eliptyczne po loftach, wewnętrzna komora, otwory kołnierza i sześć gniazd wtryskiwaczy, podział odlewu i kołnierze pod DISA oraz przepustnicę. Grubości ścian ok. 4–5 mm są założeniem. Szczegóły wnętrza rezonatora, wszystkie drobne króćce i rzeczywisty kształt odlewu nadal wymagają dokumentacji i pomiarów.
- Obudowa aluminiowa i osobny pierścień uszczelniający. Z=293 przy bloku, Y=210 przy decku; otwór pompy współosiowy z przyjętym otworem w bloku; tylna otwarta wnęka łańcucha, 14 przelotowych otworów M6, dwa otwory kołków, żebra z promieniami na górnych krawędziach i promienie obrysu odlewu. Śruby nie są osobnymi elementami w tej rewizji, położenie otworów i kontur są szacowane. Stary czop wału modelu nie obejmuje jeszcze piasty koła pasowego Ø48; styk z uszczelniaczem wymaga przyszłej korekty. Położenie termostatu i pełnego układu rozrządu nie zostało zweryfikowane na złożeniu.
- Teselacja OCCT, normalne z analitycznych powierzchni/UV, 0,015 mm (obudowa), 0,025 mm (dolot) odchyłki liniowej meshera, kwantyzacja 0,01 mm. Aby dane położone poza ±327,67 mm nie przepełniały Int16, nowe assety mają lokalny origin dekodowany do globalnego układu; starsze nadal domyślnie używają [0,0,0].

## Odtworzenie

```bash
python cad/m54_intake_timing.py
python cad/mesh_intake_timing.py
node tests/cad/test-intake-timing-packed.cjs
node tests/cad/test-cad.cjs
```

CadQuery 2.7.0, numpy, Node 20+. STEP w zip, surowe STEP i nieskompresowane siatki są plikami roboczymi, nie commitowanymi. Loadery i pliki data należy trzymać razem. Otwórz index.html → DEV → Kolektor dolotowy / Przednia obudowa rozrządu → STEP części.

## Wynik testów

- Obudowa: poprawny odlew, 353 powierzchnie, 1 056 813 mm³, osobny poprawny uszczelniacz. Reimport STEP potwierdził 2 poprawne bryły. Pięć grup prób objętościowych: 0 mm³ niepożądanej objętości (gniazdo uszczelniacza, otwór wału, pompy, 14 śrub i wnęka łańcucha). Siatka: 105 271 wierzchołków / 152 721 trójkątów, 1,17 MB pakowanych danych. [Render](../cad/timing-review.jpg).
- Dolot: poprawna pojedyncza bryła, 444 powierzchnie, 2 597 948 mm³. Reimport STEP: 1 poprawna bryła. Próby objętościowe: 0 mm³ resztkowej objętości w sześciu portach, dziewięciu otworach M7, wlocie przepustnicy, otworze DISA i sześciu kanałach. Każdy rdzeń kanału i wnętrze komory mają wspólną objętość 83 938–87 046 mm³. Nie jest to analiza CFD ani sprawdzenie fabrycznej geometrii. Siatka: 453 201 wierzchołków / 837 468 trójkątów, 9,93 MB w 5 fragmentach. [Render](../cad/intake-review.jpg).
- Oba ZIP poprawne; oba pakowane assety porównane bezstratnie z surowymi czterema buforami i metadanymi. Weryfikacja poprawności dekodowania origin.
- Node: 109 pozostałych części dokładnie niezmienionych (bufory xyz, tri, mat, normal), 111/111 indywidualnie wyrenderowanych. DEV, wyszukiwanie, nawigacja, przyciski STEP, High Poly listew, buforowanie, tryby złożenia oraz CPU fallback zaliczone (WebGL2 mock).
- Rzeczywiste rendery GLSL ES 3.00 pod Mesa GLES 3.2 llvmpipe: 9 widoków każdej nowej części, w tym 450% zbliżenie. Liczba trójkątów katalogu 3 816 702 → 4 669 527. Nie mierzono FPS na RTX 3060 ani nie dokonano pełnego sprawdzenia kolizji złożenia.
