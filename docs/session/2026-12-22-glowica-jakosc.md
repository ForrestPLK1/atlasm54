# AtlasM54 — jakość głowicy w zbliżeniu — 2026-12-22

Commit modelu: e1c26c72d1f1b70aa7e5c6ee8495a0287d3d7b67.

## Problem
Użytkownik pokazał zbliżenie głowicy w DEV: schodki na otworze czołowym, trójkątne artefakty na płaszczyznach i komorach spalania. Dotychczasowa siatka 2,65 mm i 284 152 trójkąty nie była dowodem jakości powierzchni. Przyczyną były pozycje wierzchołków wyznaczone przez uśrednianie przecięć siatki, płaskie cieniowanie, uzależnienie materiału od osi krawędzi siatki i zbyt kontrastowe refleksy.

## Zmiana
- Głowica: siatka 1,65 mm, pozycje dual-contouring (regularyzowane rozwiązanie najmniejszych kwadratów QEF), projekcja gładkich powierzchni na pole odległości, dobór krótszej przekątnej. 730 764 trójkąty.
- Dwie listwy łożyskowania: siatka 1,35 mm; po 147 916 trójkątów.
- Przylgnie: 96 segmentów zamiast 40; prowadnice: 48 zamiast 20.
- Wektor normalny z gradientu pola i interpolowane oświetlenie w rastrze, ograniczona jaskrawość i łagodniejsze AO. Jednolity materiał odlewu usuwa osiowo zależne pasy. Nie zmieniano założeń wymiarowych ani pola geometrycznego odlewu.
- LOD: lżejsze siatki w szybkich klatkach podczas ruchu; pełna siatka po zatrzymaniu. W trybie izolowanej głowicy i widoku głowicy z łożami limit renderu statycznego do 2200 px szerokości zamiast 1430.
- 111 pozycji. Siatki 108 pozostałych części bez zmian; dodatkowe tablice normalnych i LOD dotyczą tylko tych trzech części.

## Testy
- Node: składnia, skończoność współrzędnych i normalnych, indeksy trójkątów, liczba materiałów, LOD; wyłącznie głowica i dwa łoża mają zmienione siatki.
- Renderer: pięć par ujęć przed/po (w tym 3× zoom); w oględzinach rzeczywistych renderów zredukowane fasety, schodkowanie, pasy i prześwietlenia. Przy największym zoomie nadal widoczne drobne nierówności siatki w małych otworach.
- Dodatkowe 4 widoki pełnej i szybkiej siatki: głowica z łożami, silnik, osobno łoże dolotowe i wydechowe.
- DEV ze symulowanym DOM: 111/111 części, wyszukiwanie, nawigacja, izolacja, specjalne widoki; PASS.
- Pomiar w środowisku testowym (Node, nie komputer użytkownika): inicjalizacja ~8,2 s vs ~3,4 s, głowica z łożami 307 ms pełna klatka w 1000×650 i 140 ms szybka 630×410; model silnika 684 ms / 228 ms. Rzeczywista responsywność w przeglądarce do sprawdzenia; nie testowano jej bezpośrednio.

## Dalsze kroki
Po aktualizacji lokalnej porównać otwór czołowy i komory spalania przy dużym powiększeniu; jeśli docelowa wydajność renderowania będzie niewystarczająca, przejść na sprzętowy renderer WebGL zamiast zwiększać nieograniczenie liczbę trójkątów. Kształt nadal jest rekonstrukcją wizualną z dokumentacji, nie taktylnym skanem ani pełnym zwymiarowanym CAD.
