# Termostat – sesja 2026-12-21

## Punkt odniesienia
MAHLE/BEHR TM 13 97, odpowiednik BMW 11 53 7 509 227, nominalnie 97°C.
Oglądnięte fotografie: czoło obudowy, tył ze sprężyną oraz rzut wymiarowy z góry i z boku.
- [Czoło – Car-Parts24](https://www.car-parts24.com/media/image/product/472/lg/mahle-behr-thermostat-mit-gehaeuse-kuehlung-97c-fuer-bmw-ab-baujahr-081998-6-zyl-benzin-m52-m54~2.jpg)
- [Widok od strony montażowej – ECS Tuning](https://c1552172.ssl.cf0.rackcdn.com/144891_x800.jpg)
- [Wymiary – Retromotion](https://retromotion.com/img/600/744/resize/custom/c6d8df7647e9e1f45c69e93dfcccea26933a6dac69ce9f56127d79970f01c8f1.jpg)
- [Katalog MAHLE/BEHR i zastosowania, ECS](https://www.ecstuning.com/b-mahle_behr-parts/thermostat-with-housing/11537509227~ber/)

## Zmiana
Commit modelu: `ad53af8f3eb28809fdd445a0c9a278b613768457`. Poprzedni model zachowany w historii Git.
- Nowa asymetryczna obudowa z dwoma otwartymi króćcami, kołnierzem, czterema otworami montażowymi i metalowymi tulejkami, uszczelką, złączem grzałki oraz zaworem ze sprężyną od tyłu.
- Jednostki modelu: mm. Wymiary z rysunku: Ø38,5 obu króćców; Ø43 talerza; projekcja zaworu za płaszczyznę montażową 37,7.
- Pozostałe wymiary, kąty, przebieg krzywych, położenie otworów i lokalizacja w komorze są przybliżeniami ze zdjęć, nie pomiarami.
- Zaktualizowano początek dwóch przewodów, aby odpowiadały nowym króćcom. Nie zmieniano pozostałego osprzętu. Uproszczony przewód elektryczny usunięto z samego modelu termostatu; pełna wiązka pozostaje do odtworzenia.

## Weryfikacja
- Kompilacja składni JS: OK. 105/105 elementów, wszystkie współrzędne skończone, indeksy trójkątów prawidłowe.
- Zmieniła się geometria dokładnie trzech elementów: termostatu i obu sąsiednich przewodów; pozostałe 102 bez zmian.
- Termostat: 8 962 wierzchołki i 17 676 trójkątów; render przodu i tyłu przez renderer atlasu działa.
- W widoku chłodzenia przed chłodnicą termostat jest przesłonięty – potwierdzono poprawne zaznaczenie zasłoniętej części oraz render od tyłu.
- Zapisany `index.html` odczytano i porównano znak w znak – zgodność pełna.
- Nie wykonano testu przeglądarkowej interakcji ani pomiarów fizycznej części.

## Następny krok
Porównanie z własnym termostatem MAHLE (zdjęcia prostopadłe z miarką lub pomiary suwmiarką), weryfikacja rozstawu czterech otworów, kątów króćców, grubości kołnierza i punktów mocowania na silniku. Dopiero po tym uznajemy część za geometrycznie zweryfikowaną.
