# Atlas M54 — blok CAD, rewizja 2

Cel: dopracować odlew względem dokumentacji M54 i rysunku ETK; zachować współrzędne złożenia i działający WebGL2. To rekonstrukcja atlasowa, nie oryginalny plik BMW ani dokumentacja do produkcji.

## Zmiany konstrukcyjne

- Sześć suchych żeliwnych tulei Ø84 (średnica wewnętrzna nominalna) osadzonych w siamesowanych aluminiowych cylindrach odlewu; ciągły materiał po stronie zewnętrznej zamiast tulei bez podparcia.
- Siedem gniazd podpór wału (nominalne Ø65 wg dotychczasowego modelu). Pokrywy pozostają osobnymi częściami atlasu.
- Czternaście ślepych otworów śrub głowicy, z podparciem wieżami, stożkiem dna i fazą wejściową. Otwory odwzorowują geometrię nominalną pod gwint M10×1,5, bez modelowania zwoju. Długość otworów jest oszacowana.
- Dwa gniazda kołków ustalających, przejścia płynu na płaszczyźnie decku, korekta głębokości przednich wnęk.
- Mocowanie filtra oleju na sześć śrub M8; oddzielne płaszczyzny czujników spalania stukowego; otwór czujnika położenia wału, otwór korka spustowego chłodziwa między czwartym a piątym cylindrem.
- Zaokrąglone profile żeber i asymetryczne uszy oraz skośne wzmocnienia od strony skrzyni. Zmienione przypisanie materiałów obrobionych powierzchni w siatce, nie shader.
- Współrzędne X/Y/Z, Y decku 210 i podziałka 91 mm pozostają z poprzedniego atlasu. Nie są zweryfikowanymi wymiarami fabrycznymi. Nie zmieniano pozostałych 110 części.

## Dokumentacja odniesienia

- ETK 00047760, numer odlewu 11 11 7 502 918, połączenia i korki: https://www.estore-central.com/bmw-parts-catalog/E46-330Ci-M54/Coupe/Engine/Engine-Block/
- Rysunek przekrojowo-katalogowy: https://www.bmwman.ru/img/_blog/216301.jpg (kształt i topologia zewnętrzna, nie skala wymiarowa).
- Materiały BMW M54: https://bmwtuning.co/wp-content/uploads/2023/08/BMW-M54-Training-Doc.pdf
- RealOEM, konfiguracja E46 330Ci z 01/2001: https://www.realoem.com/bmw/enUS/partgrp?id=BN51-EUR-01-2001-E46-BMW-330Ci
- TIS, dane M54B30: https://workshop-manuals.com/bmw/x_series_e83/x3_3.0i_m54_offrd/3_technical_data/11__engine_%28m54%29/0__engine_general/1_td__engine_in_general_m54_b_30/

Średnica nominalna cylindra 84 mm, liczba cylindrów, suchy typ tulei, liczba podpór i mocowań są podstawą rekonstrukcji. Zewnętrzna średnica tulei 88 mm, współrzędne odlewów, promienie, głębokości, grubości ścian, profile kanałów oraz rzeczywista podziałka wymagają zwymiarowanego rysunku BMW lub skanu/pomiaru detalu. Nie należy traktować geometrii jako weryfikacji montażu ani instrukcji wykonania.

## Regeneracja i uruchomienie

Python + CadQuery 2.7.0 / OCP + numpy: `python cad/block_m54.py`. Walidacja B-Rep jest wymagana przed generowaniem teselacji. W repozytorium pozostaje skompresowany STEP z siedmioma bryłami i skompresowany asset siatki WebGL2. W świeżo zregenerowanym katalogu uruchom `node tests/cad/test-packed.cjs` dla porównania danych surowych i pakowanych.

Aktualizacja lokalna: `git fetch`, `git pull --ff-only`. Otwórz `index.html` → DEV → Blok silnika. Przy CAD B-Rep / STEP używany jest nowy asset.
Poprzednia wersja do porównania: e847d2b78faa2c954da36d92bd42087ac951aab5.

## Wyniki weryfikacji

- Prawidłowa, jedna spójna bryła odlewu: 2 542 powierzchnie, 6 758 838 mm³; 6 osobno poprawnych tulei, każda około 75 043 mm³. Ponowny import STEP: 7 brył.
- 10 grup testów objętościowych B-Rep w `cad/verify_block.py` — wszystkie z wynikiem 0 mm³ niepożądanej objętości (próg numeryczny 0,08 mm³). Pełny raport: `assets/block-validation.json`. Poprawiono na ich podstawie kolizje przedniej wnęki z gniazdem tulei, tylnej wnęki z wieżą śruby, wybrań front/rear z powierzchnią podpór i kieszeni filtra z otoczeniem śrub.
- Teselacja bezpośrednio z STEP: 503 068 wierzchołków, 593 198 trójkątów; zadana tolerancja liniowa 0,025 mm, kątowa 0,055 rad, pozycje kwantyzowane do 0,01 mm. Zadana tolerancja teselacji nie oznacza dokładności wymiarowej względem oryginału.
- GLSL ES 3.00: kompilacja, linkowanie i prawidłowy render rzeczywistej siatki w Mesa GLES 3.2 (llvmpipe), osiem ujęć, w tym 450% zbliżenie. Zdjęcia modelu: [przegląd](../cad/block-rev2-review.jpg), [przekroje STEP](../cad/block-rev2-sections.png).
- Node: 111/111 części wyrenderowanych izolowanych; wszystkie tablice geometrii pozostałych 110 części identyczne z wersją bazową. Menu DEV, High Poly, cache buforów WebGL2 i CPU fallback sprawdzone z mockiem API. Render rzeczywistego assetu sprawdzony niezależnie w Mesa.
- Kompresja bezstratna względem skwantyzowanych danych: dokładna zgodność czterech buforów, 3 526 927 B assetu. Archiwum STEP: 4 437 711 B, test ZIP pozytywny. Python: kompilacja skryptów bez błędów.
- Nie wykonano pomiaru oryginalnego odlewu, kontroli pasowania do wszystkich części złożenia, ani testu wydajności w Chrome na komputerze Rafała. Widoki katalogowe nie rozstrzygają wymiarów i wszystkich krzywizn; szczególnie zarys ścian i detale kołnierzy nadal wymagają metrologii.
