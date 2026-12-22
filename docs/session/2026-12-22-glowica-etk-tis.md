# M54B30 – głowica, rewizja ETK/TIS – 2026-12-22

## Zakres
- Commit modelu: f7c08503f1ad58244b9fe7ba78e8b68876f3e50b
- `index.html`: zastąpiono uproszczoną bryłę `glowica` otwartym odlewem; dodano 6 komór spalania, 24 gniazda zaworowe i prowadnice, 6 studzienek świec, porty kolektorów, punkty mocowania, otwory i wnękę rozrządu.
- Oddzielne listwy łożyskowania `loze_dolot` i `loze_wydech` (każda: 7 dolnych podpór wałka i 12 otworów popychaczy); widok `Głowica z łożami` oraz oddzielny wybór w DEV.
- Zachowano pozostałe 108 siatek istniejących części; liczba pozycji 109 → 111.
- Zachowano dotychczasowe płaszczyzny montażu, rozstaw oraz osie wałków, aby nie zmieniać sąsiednich części.

## Dokumentacja źródłowa
- [ETK E46 330Ci M54, Cylinder Head, rys. 00012824](https://www.estore-central.com/bmw-parts-catalog/E46-330Ci-M54/Coupe/Engine/Cylinder-Head/)
- [ETK Cylinder Head Attached Parts, rys. 00156777](https://www.estore-central.com/bmw-parts-catalog/E46-330Ci-M54/Coupe/Engine/Cylinder-Head-Attached-Parts/)
- [ETK E46 330Ci M54, 2001](https://bmwfans.info/parts-catalog/E46-Coupe/Europe/330Ci-M54/L-N/2001/browse/engine/cylinder_head/)
- [RealOEM, rys. 11_9925](https://www.realoem.com/bmw/enUS/showparts?diagId=11_9925&id=BW51-EUR-08_2002_E46_BMW_330Ci)
- [BMW TIS – cylinder head with cover](https://workshop-manuals.com/bmw/3_series_e46/330ci_m54_conver/3_technical_data/11__engine_(m54)/12__cylinder_head_with_cover/1_td__cylinder_head_with_cover_m54/)
- [BMW TIS – valve seats M54B30](https://workshop-manuals.com/bmw/3_series_e46/330ci_m54_conver/3_technical_data/11__engine_(m54)/12__cylinder_head_with_cover/2_td__cylinder_head_with_valve_seat_cover_m54_b_30/)
- [BMW M54 training – przekroje](https://bmwtuning.co/wp-content/uploads/2023/08/BMW-M54-Training-Doc.pdf#page=35), [M52TU/M54 training](https://e28goodies.com/wp-content/uploads/2016/11/m52tu-m54.pdf#page=15).

## Wymiarowanie i ograniczenia
Nominalne średnice zewnętrzne powierzchni przylgni zaworów w modelu: dolot 32,4 mm, wydech 30,0 mm; przylgnia 45° o szerokości 1,65 mm, nominalny otwór prowadnicy 6 mm. Dane TIS dla wysokości 140 mm pozostają do skoordynowania z rzeczywistymi płaszczyznami pomiarowymi i z osprzętem istniejącego modelu: aktualna geometria zachowuje wcześniejsze punkty mocowania. Obrys odlewu, przekroje i wewnętrzny przebieg kanałów są rekonstrukcją wizualną na podstawie rysunków, nie pełnym modelem pomiarowym ani CAD do obróbki. Osobne górne pokrywy podpór wałków, płaszcz wodny, dokładny układ olejowy, uszczelka i śruby mocujące wymagają dalszego dopracowania.

## Weryfikacja
- Node: składnia całego skryptu; skończone współrzędne siatek, prawidłowe indeksy trójkątów i materiały; porównanie siatek z wcześniejszą rewizją (zmiana wyłącznie głowicy i dodanie dwóch części).
- Renderer programu: 8 ujęć porównawczych (góra, dół, boki, złożenie, rozrząd i pojedyncze łoże). Głowica: 284152 trójkąty. Każde łoże: 71572 trójkąty.
- Test DEV na symulowanym DOM: 111/111 indywidualnie wyrenderowanych pozycji; wyszukiwarka, filtrowanie, poprzedni/następny, brak wyników, reset kamery, Escape, widok łożysk wału, widok głowicy z łożami, izolowanie części. Nie przeprowadzono pełnego interaktywnego testu w przeglądarce.
- Aktualizacja lokalnego repozytorium: `git fetch`, następnie `git pull --ff-only` po sprawdzeniu lokalnego stanu.

## Następny etap
Dopasować wysokość i dokładny profil odlewu do zwymiarowanego przekroju, osobne pokrywy łożysk, geometrię VANOS i pokrywy głowicy; następnie poprawić dopasowanie uszczelki i śrub głowicy.
