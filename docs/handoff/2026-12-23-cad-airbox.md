# Atlas M54B30 · 23 grudnia 2026 · Dolot E46 330Ci

Punktem wyjścia jest commit 9223d50b5697559894998065f84e760f4dd051e4 na main. Zachowano wszystkie 111 identyfikatorów. Geometria 104 pozostałych części przeszła porównanie z wersją bazową.

## Zakres i źródła

- Zmieniono siedem części CAD. Są to kanał z osobnym kolankiem, dół obudowy, pokrywa, wkład filtra, MAF, gumy dolotu i zawór biegu jałowego.
- Układ i kontur odtworzono ze zdjęcia użytkownika oraz [schematu BMW 13_0906](https://www.realoem.com/bmw/fr/showparts?diagId=13_0906&id=BN51-EUR-04-2001-E46-BMW-330Ci). Wymiary wkładu 243 × 178 × 58 mm pochodzą z [katalogu MANN-FILTER](https://www.mann-filter.com/pl-pl/katalog/wyniki-wyszukiwania/produkty.html/c25114_mann-filter.html).
- Gabaryty obudowy, przekroje kanałów, rozmieszczenie mocowań, liczba fałd i piktogram są przybliżone. Skan Altrous z kolektorem turbo i miską E34 oznaczono NoAI. Jego siatki ani obrazów nie użyto do generowania geometrii.
- [Widok komory](../cad/komora.jpg) pokazuje wybrane podzespoły. [Złożenie dolotu](../cad/dolot.jpg) i [widok rozstrzelony](../cad/filtr.jpg) pochodzą z rozkodowanych siatek atlasu, z osobnego renderera OpenGL. Widok rozstrzelony ma przesuniętą pokrywę, MAF i wkład.

## Odtwarzanie i testy

Uruchom w katalogu głównym z CadQuery i Node.js.

```sh
python cad/m54_air_vanos.py kanal airbox klapafil wkladpow maf guma icv
python cad/check_airbox.py
python cad/check_front_assembly.py
node tests/cad/test-cad.cjs
```

- Źródła w cad/m54_airbox.py używają milimetrów w układzie komory. Generator stosuje pojedynczy obrót o −30° wokół Z. Przy kontroli układu komory odwróć ten obrót. Zmiany położenia obudowy wymagają wspólnych punktów PORT, MA, MB i MID.
- Oba testy CAD czytają bezpośrednio archiwa STEP. Po zmianie geometrii nie należy polegać na wcześniej rozpakowanych plikach. Osiem prób drożności i testy w check_airbox.py przeszły. Po korekcie sprawdzono między innymi wlot i kolanko, obudowę i wkład, MAF i pokrywę, odnogę ICV i kołnierz przepustnicy oraz ICV i kolektor. Dla osprzętu komory wykorzystano uproszczone obrysy reflektora, pasa, chłodnicy, osłony wentylatora, zbiorniczka wspomagania i górnego przewodu chłodnicy. Kontrola dotyczy wymienionych par i przekrojów. Nie stanowi certyfikacji OEM ani badania szczelności.
- Dla siedmiu regenerowanych części porównano bajty pozycji, normalnych, indeksów i materiałów z plikami przed kompresją. Pełny test test-front-packed.cjs wymaga również surowych siatek ośmiu pozostałych części przedniego zespołu. Pliki guma-cad-data-0.js i guma-cad-data-1.js muszą być załadowane przed guma-cad-packed.js.
- Test JS potwierdził 111 części i 5 550 802 trójkąty. Sprawdził tryb DEV, wybór i izolację części oraz obsługę WebGL2 na atrapie API z celowo wymuszonym przełączeniem na CPU. Wydajność na komputerze użytkownika pozostaje do sprawdzenia.

## Kolejny etap

Porównać obrys pokryw silnika i kolektora z widokiem od przodu. Przed zmianami potwierdzić aktualny stan main. Zachować punkty styku z DISA, przepustnicą i zaworem biegu jałowego. Po zmianach powtórzyć próby złożenia i porównać kadry z tej samej kamery.
