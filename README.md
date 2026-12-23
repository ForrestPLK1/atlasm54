# Atlas M54B30

Interaktywny atlas 3D BMW E46 330Ci Coupé (01/2001, Europa, automat). Niezależny projekt poglądowy, nieoficjalny i niebędący dokumentacją serwisową BMW.

## Uruchomienie

Rozpakuj cały katalog. Otwórz `index.html` w nowoczesnej przeglądarce z obsługą DecompressionStream. Plik korzysta z sąsiedniego folderu `assets`. Serwer jest opcjonalny.

Kliknij **E46 + M54**, żeby zobaczyć silnik w skorupie. Kolejne kliknięcie **Goła skorupa** ukryje silnik i belkę. Wróć przyciskiem **Pod maską**. Widok komory zachowuje wcześniejsze, uproszczone elementy nadwozia.

[![E46 330Ci z silnikiem w atlasie](docs/cad/e46-whole.jpg)](docs/cad/e46-whole.jpg)

[Goła skorupa](docs/cad/e46-side.jpg) · [Tył](docs/cad/e46-rear.jpg) · [Komora](docs/cad/e46-fit.jpg) · [Rysunki, galerie i skany](docs/cad/E46-referencje.md) · [Eksport i testy](docs/handoff/2026-12-23-e46-skorupa.md)

## Kod i CAD

Atlas łączy geometrię proceduralną z siatkami CAD. Korzysta z WebGL2 i ma awaryjny renderer CPU. Skorupa i belka są osobnymi elementami atlasu. Eksport `python3 cad/e46_assembly.py eksport` tworzy dwa pliki STEP z nazwanymi częściami, w milimetrach i w pionowym układzie samochodu. Wymaga CadQuery, NumPy i SciPy. Pliki STEP w katalogu `assets` są zapisane w układzie silnika przed obrotem o 30°.

W eksporcie STEP silnik ma 16 zespołów CAD, uproszczoną miskę z kołnierzem oraz mocowania. Atlas dodatkowo pokazuje elementy proceduralne, m.in. pokrywy, wentylator i układ wydechowy.

## Cel dalszych prac

- Weryfikacja kształtów i położeń względem zdjęć oraz pomiarów rzeczywistego E46 330Ci.
- Rozdzielenie geometrii, renderera i interfejsu na moduły.
- Weryfikacja kolejnych podzespołów i brakujących połączeń; ewentualny eksport siatki OBJ/GLB.

## Obsługa i dokumentacja techniczna

**330Ci Coupé · 01/2001 · Europa · automat** Stoisz przed autem. Chłodnica jest na dole ekranu, a podszybie u góry. Kliknij część lub wybierz ją z indeksu. Użyj **Zbliż część**, aby zobaczyć, co znajduje się obok niej.

**Zakres modelu.** 113 części i zespołów w 19 widokach, wliczając DEV. Podstawą rekonstrukcji są katalogi części i dokumentacja M54. Kształty odlewów, położenie osi, mocowania i przebieg przewodów pozostają przybliżone. Brakuje m.in. pełnej wiązki i części drobnych złączy. Model nie został sprawdzony na konkretnym egzemplarzu.

## Jak odnaleźć części

**Dwa termostaty.** W widoku **Pod maską** wybierz **Termostat z obudową**. Znajdziesz go na przodzie silnika pod VANOS-em. Osobny **Termostat chłodnicy oleju automatu** jest u podstawy zbiornika wyrównawczego. W widoku **Chłodzenie i ATF** zobaczysz oba bez nadwozia. Pomarańczowe kreskowanie oznacza zasłonięte powierzchnie. **Odsłoń** ukrywa kolejną warstwę, a **Pokaż ukryte** przywraca części.

**Dwa wentylatory.** W widoku **Pod maską** wybierz z indeksu **Wentylator elektryczny klimatyzacji**. Znajdziesz go przed skraplaczem. Drugi wentylator, ze sprzęgłem wiskotycznym, jest między chłodnicą a pompą wody. W widoku **Przód** zaznacz i odznacz **Wentylator wiskotyczny**, żeby odsłonić koło pompy i paski.

**Paski i rolki.** W tym widoku widać oba paski od strony chłodnicy. Krótszy napędza sprężarkę klimatyzacji. Dłuższy łączy wał, alternator i pompy wody oraz wspomagania. Długości torów dobrano do katalogowych oznaczeń **6PK × 1538** i **5PK × 863**. W modelu przyjęto hydrauliczny napinacz paska głównego. Wariant napinacza w aucie wymaga sprawdzenia.

**Dolot i filtry.** Wybierz **Droga powietrza**. Od wlotu nad chłodnicą przejdź do filtra, przepływomierza i przepustnicy. Żeby zajrzeć do obudowy, kliknij górną pokrywę filtra i wybierz **Ukryj część**. Tak samo obejrzysz wkłady filtrów oleju i kabinowego w widoku **Pod maską**.

**Od środka.** W widoku **Cykl pracy** wybierz cylinder i przesuń suwak kąta wału. Tłoki 1 i 6, 2 i 5 oraz 3 i 4 poruszają się parami. Gdy w jednym cylindrze pary zaczyna się suw pracy, w drugim zaczyna się suw ssania.

**Obracanie i powiększanie.** Przeciągnij, by obrócić model. Powiększaj kółkiem myszy, dwoma palcami lub przyciskami − i +. Po przybliżeniu przesuń model prawym przyciskiem myszy albo dwoma palcami. Wyłącz **Perspektywę**, żeby porównać położenie części w rzucie równoległym. **Od nowa** przywraca początkowy widok komory.

## Porównaj z rzeczywistym silnikiem

[Zdjęcie komory silnika 330Ci Coupé z 2001 r.](https://uploads.builtforbackroads.com/uploads/2022/08/2022.08.29-BMW-330CI-2001_18.jpg) · [Przód silnika i paski osprzętu](https://bmwrepairguide.com/bmw-e46-serpentine-belt-replacement/) · [Galeria M54B30 po wyjęciu z auta](https://globalparts.es/en/engines/7506890-1/bmw-e46-330i-330ci-m54-complete-engine-306s3-m54b30-231hp-95k-miles-warranty)

Zdjęcia przedstawiają inne egzemplarze. Na pierwszym widać dodatkową rozpórkę kielichów. Silnik z galerii pochodzi z auta z kierownicą po prawej stronie. W atlasie przyjęto układ europejski z kierownicą po lewej.

## Dane silnika

| Parametr | Wartość |
| --- | --- |
| Układ | Benzynowy R6, 24 zawory, dwa wałki rozrządu, podwójny VANOS |
| Pojemność | 2979 cm³ |
| Średnica cylindra × skok tłoka | 84 × 89,6 mm |
| Stopień sprężania | 10,2 ∶ 1 |
| Moc maksymalna | 170 kW (231 KM) przy 5900 obr./min |
| Maksymalny moment | 300 Nm przy 3500 obr./min |
| Kolejność zapłonu | 1–5–3–6–2–4, co 120° obrotu wału |

**Orientacja i ruch.** W komorze i na widokach zewnętrznych oś cylindrów jest pochylona o 30°. We wnętrzu, animacji i widoku rozstrzelonym cylindry ustawiono pionowo dla czytelności. Animacja dzieli cztery suwy na równe odcinki po 180°. Widok rozstrzelony pokazuje położenie zespołów, a kolejność rozbiórki i wymiary montażowe należy sprawdzić w instrukcji serwisowej.

## Dokumentacja

[BMW Group Classic · 330Ci Coupé](https://www.bmwgroup-classic.com/en/models/bmw-classics/product-description-page.ad-1002-1.bmw-330ci-coupe-e46.html) · [Dane M54 B30 z BMW TIS](https://workshop-manuals.com/bmw/x_series_e83/x3_3.0i_m54_offrd/3_technical_data/11__engine_%28m54%29/0__engine_general/1_td__engine_in_general_m54_b_30/) · [Dane sześciocylindrowych E46](https://www.bmwman.ru/en/3er/E46_g/power/engine-6/tehnicheskie-dannye)

[BMW · materiały szkoleniowe M54 i MS43, PDF](https://bmwtuning.co/wp-content/uploads/2023/08/BMW-M54-Training-Doc.pdf) · [RealOEM · rysunki części E46 330Ci, Europa, styczeń 2001](https://www.realoem.com/bmw/enUS/partgrp?id=BN51-EUR-01-2001-E46-BMW-330Ci)

[BMW · wentylatory w E46 z automatem, PDF](https://bmwrepairguide.com/sib/170102.pdf) · [RealOEM · wentylator elektryczny](https://www.realoem.com/bmw/enUS/showparts?diagId=64_0920&id=BN51-EUR-01-2001-E46-BMW-330Ci) · [Wirnik wentylatora wiskotycznego](https://www.turnermotorsport.com/p-394048-fan-blade/) · [Pochylenie silnika w E46](https://www.anderssonsteelspeed.se/en/produkter/motorfaste-bmw-e36-e46-ford-barra-en-translation/)

[BMW TIS · zawory M54 B30](https://workshop-manuals.com/bmw/3_series_e36/z3_m54_roadst/3_technical_data/11__engine_%28m54%29/34__valves_with_springs/2_td__valves_with_springs_m54_b_30/) · [Tłok MAHLE](https://octanedistribution.com/tecdoc.part.number.cfm?brandid=287&carid=0&engine=m54-b30-306s3&partnumber=0831300) · [Koło pompy wody VAICO](https://www.schmiedmann.com/en/11511436590V-vaico-beltpulleywaterpump) · [Koło pasowe wału do 09/2002](https://www.mecatechnic.com/en-GB/p/damper-pulley-for-bmw-e46-up-to-09-02_BC35964)

[Napęd pompy wody i alternatora](https://bmwfans.info/parts-catalog/E46-Coupe/Europe/330Ci-M54/sep2001/browse/engine/belt_drive_water_pump_alternator_2/) · [Napęd sprężarki klimatyzacji](https://bmwfans.info/parts-catalog/E46-Coupe/Europe/330Ci-M54/sep2001/browse/engine/belt_drive_climate_compressor/) · [Koło wspomagania](https://www.realoem.com/bmw/enUS/partxref?q=32421740858&series=E46) · [Termostat wymiennika ATF](https://www.bimmerworld.com/Cooling/Expansion-Tanks/Transmission-Thermostat-Mounted-in-Expansion-Tank-for-E46-X3-X5-Z4-BMW-17111437362.html)

Wymiary wkładów według MANN-FILTER · [Powietrza C 25 114/1](https://www.mann-filter.com/uk-en/catalogue/search-results/product.html/c25114/1_mann-filter.html) · [Oleju HU 925/4 x](https://www.mann-filter.com/us-en/catalog/search-results/product.suffix.html/hu925/4x_mann-filter.html) · [Kabinowy CUK 6724](https://www.mann-filter.com/pl-pl/katalog/wyniki-wyszukiwania/produkty.html/cuk6724_mann-filter.html)
