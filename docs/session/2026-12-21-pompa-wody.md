# Pompa wody – 2026-12-21

Commit: `bd9d43e6b1fc6c9f27133bb810fd34e557b6ae0a`. Wcześniejsza wersja pozostaje w historii Git.

## Wzorzec
BMW 11 51 7 509 985, wersja z kompozytowym wirnikiem Saleri.
- [Katalog BMW 330Ci 2001](https://bmwfans.info/parts-catalog/E46-Coupe/Europe/330Ci-M54/L-N/2001/browse/engine/waterpump_thermostat/) — O-ring 68 × 5 i cztery nakrętki mocujące M6.
- [LPR WP0215](https://www.lprgroup.it/en/products/water-pumps/wp0215) — wirnik zamiennika Ø74 mm, cztery otwory gwintowane M6.
- [Saleri: strona wirnika](https://www.car-parts24.com/media/image/product/73191/lg/saleri-sil-water-pump-for-bmw-m50-m52-m54-motoren~2.jpg)
- [Strona piasty](https://www.urotuning.com/cdn/shop/products/11517509985-SAL_1024x1024.jpg?v=1643320485)
- [Widok boczny](https://www.bimmerworld.com/core/media/media.nl?c=3750282&h=zi3J_Smc-GdI4ydMP6D_LsFS-tzASxJSUckxQ8AykhYnSXml&id=283086)

## Zmiany
Żebrowany korpus z kołnierzem, cztery otwory montażowe i dwa gwintowane otwory demontażowe, O-ring, czterootworowa piasta, gwintowana końcówka wałka oraz zamknięty wirnik z siedmioma łopatkami. Przeniesiono uproszczoną geometrię wałka z koła pasowego do pompy, bez zmiany osi osprzętu i rozstawu śrub koła. Wymiary poza podanymi źródłowymi pozostają szacunkowe; średnica wirnika pochodzi z katalogu kompatybilnego zamiennika, nie z fizycznego pomiaru Saleri.

## Testy
JS składnia OK; 105 elementów; poprawne współrzędne i indeksy trójkątów; render w trzech rzutach działa; 9780 wierzchołków i 19364 trójkątów pompy. Zmiany ograniczone do pompy i koła pasowego. Odczyt po zapisie identyczny z przygotowanym plikiem. Nie zweryfikowano rzeczywistego spasowania ani obsługi w przeglądarce.

Następny element: koło pasowe pompy wody, potem sprzęgło wiskotyczne i wentylator.