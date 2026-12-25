<a id="readme-top"></a>

<p align="right"><a href="README.md">English</a> | <b>Polski</b></p>

<img src="docs/banner.png" alt="Baner z tytułem i wykresem klientów sklepu w czterech kolorach, 761 najlepszych na niebiesko" width="100%">

[![CI](https://img.shields.io/github/actions/workflow/status/kkkaxia/data-mining-labs/ci.yml?style=for-the-badge&label=testy&color=1e2648)](https://github.com/kkkaxia/data-mining-labs/actions/workflows/ci.yml)
![Python 3.11+](https://img.shields.io/badge/python-3.11+-1e2648?style=for-the-badge)
![PostgreSQL 17](https://img.shields.io/badge/postgresql-17-1e2648?style=for-the-badge)
[![Licencja: MIT](https://img.shields.io/badge/licencja-MIT-b5470f?style=for-the-badge)](LICENSE)

# Laboratoria z eksploracji danych

Pięć laboratoriów w ośmiu częściach: czyszczenie danych, grupowanie, składowe główne, reguły koszykowe i ładowanie do bazy. W prawdziwych danych nie ma klucza
odpowiedzi, dlatego każda metoda jest najpierw porównana ze znaną odpowiedzią. Czyszczenie, grupy klientów, reguły koszykowe i ładowanie działają potem na dwóch latach
sprzedaży sklepu internetowego, czyli na 1 067 371 wierszach.

Główny wynik: k-means dzieli klientów na cztery grupy, które powtarzają się na losowych połowach danych. Dla danych z 1 czerwca 2011 są stabilniejsze niż 40 gładkich chmur o rozkładzie normalnym, ale 20 z 40
chmur z takimi samymi wartościami w każdej kolumnie jest równie stabilnych. Sama stabilność nie dowodzi więc, że te grupy istnieją.

[Laboratoria](#laboratoria) | [Klienci](#klienci-czy-te-grupy-istnieją) | [Znalezione błędy](#błędy-znalezione-przy-przepisywaniu) | [Uruchomienie](#uruchomienie) | [Struktura](#struktura)

## Laboratoria

Opisy laboratoriów są po angielsku.

<table>
<tr>
<td width="50%"><a href="labs/01_transactions/README.md"><img src="docs/cards/01_transactions.jpg" alt="Dwa słupki: przychód z grudnia 2010 po złączeniu arkuszy i przy każdym wierszu liczonym raz" width="100%"></a><br><b><a href="labs/01_transactions/README.md">1. Transakcje</a></b><br>Dni od 1 do 9 grudnia 2010 są w obu arkuszach pliku. Po złączeniu arkuszy przychód z tego miesiąca jest zawyżony o 50%.</td>
<td width="50%"><a href="labs/02_missing_values/README.md"><img src="docs/cards/02_missing_values.jpg" alt="Dwie linie: korelacja słabnie po wstawieniu mediany, a po uzupełnieniu z podobnych domów się nie zmienia" width="100%"></a><br><b><a href="labs/02_missing_values/README.md">2. Braki w danych</a></b><br>Gdy brakuje 40% wartości, wstawienie mediany zmienia korelację z -0,67 na -0,50.</td>
</tr>
<tr>
<td><a href="labs/02_autocorrelation/README.md"><img src="docs/cards/02_autocorrelation.jpg" alt="Symulowana cena z pięciu lat" width="100%"></a><br><b><a href="labs/02_autocorrelation/README.md">2. Autokorelacja</a></b><br>Cena, która zmienia się czysto losowo, i tak ma autokorelację 0,997 z dnia na dzień.</td>
<td><a href="labs/03_clustering/README.md"><img src="docs/cards/03_clustering.jpg" alt="Dwa półksiężyce podzielone źle przez k-means i dobrze przez DBSCAN" width="100%"></a><br><b><a href="labs/03_clustering/README.md">3. k-means i DBSCAN</a></b><br>DBSCAN bezbłędnie rozdziela dwa półksiężyce, gdy eps wybrano na podstawie znanej odpowiedzi. Bez niej nawet poprawiona miara zawodzi w 5 zbiorach z 20.</td>
</tr>
<tr>
<td><a href="labs/03_customers/README.md"><img src="docs/cards/03_customers.jpg" alt="Klienci sklepu jako punkty w czterech kolorach" width="100%"></a><br><b><a href="labs/03_customers/README.md">3. Grupy klientów</a></b><br>761 z 4893 klientów odpowiada za 68% tego, co wszyscy razem wydają w następnych sześciu miesiącach.</td>
<td><a href="labs/04_pca/README.md"><img src="docs/cards/04_pca.jpg" alt="Chmura punktów z dwiema osiami znalezionymi przez PCA" width="100%"></a><br><b><a href="labs/04_pca/README.md">4. Składowe główne</a></b><br>Oś ustawiona pod kątem 40 stopni PCA znajduje pod kątem 39,7. Obrót chmury zmienia udziały wariancji tylko po standaryzacji.</td>
</tr>
<tr>
<td><a href="labs/04_basket_rules/README.md"><img src="docs/cards/04_basket_rules.jpg" alt="Słupki: im wyższa początkowa ufność reguł, tym więcej z nich działa rok później" width="100%"></a><br><b><a href="labs/04_basket_rules/README.md">4. Reguły koszykowe</a></b><br>Własna implementacja Apriori. Z 293 reguł z pierwszego roku 209 zachowuje w drugim ufność 0,5, a 164 także wsparcie 1%.</td>
<td><a href="labs/07_etl/README.md"><img src="docs/cards/07_etl.jpg" alt="Odrzucono 1125 z 1125 uszkodzonych wierszy; dwa słupki: pierwsze ładowanie dodaje 512 103 wiersze, drugie żadnego" width="100%"></a><br><b><a href="labs/07_etl/README.md">7. Ładowanie do PostgreSQL</a></b><br>Wszystkie 1125 wierszy uszkodzonych na dziewięć znanych sposobów odrzucono z właściwym powodem. Drugie uruchomienie niczego nie dodaje.</td>
</tr>
</table>

Laboratoriów 5, 6 i 8 tu nie ma.

## Klienci: czy te grupy istnieją?

k-means kończy działanie na dowolnych danych i zawsze zwraca jakieś grupy. Dla punktów z laboratorium 3 prawdziwy podział jest znany: w obu przypadkach suma kwadratów
przestaje maleć, ale dobrze podzielone są tylko okrągłe grupy.

<img src="docs/kmeans.gif" alt="Animacja k-means. Przy trzech okrągłych grupach algorytm zatrzymuje się w kroku 5, a skorygowany indeks Randa wynosi 0,99. Przy dwóch półksiężycach zatrzymuje się w kroku 6 z wynikiem 0,52, a 55 z 400 punktów trafia do złej grupy" width="100%">

Prawdziwego podziału klientów sklepu nikt nie zna. Każdego klienta opisują trzy liczby: ile dni minęło od ostatniego zakupu, ile ma faktur i ile wydał. k-means tworzy cztery grupy, które łatwo nazwać, od stałych
dużych odbiorców po osoby, które najczęściej kupiły raz.

<img src="labs/03_customers/figure.png" alt="Po lewej cztery grupy klientów, po prawej stabilność podziału na dwie do ośmiu grup dla klientów i dla dwóch rodzajów chmur" width="100%">

Na losowych połowach klientów wychodzą prawie te same grupy: skorygowany indeks Randa wynosi 0,95. Ten sam test wykonano na dwóch rodzajach
chmur, po 40 każdego:

- **Jedna chmura o rozkładzie normalnym**, z taką samą kowariancją, ma średnio 0,88, a tak stabilnych jak klienci jest 0 z 40.
- **Chmury z takimi samymi wartościami w każdej kolumnie** i taką samą korelacją mają średnio 0,94, a co najmniej tak samo stabilnych jest 20 z 40. W pojedynczych
  kolumnach są skupiska, na przykład 31% klientów ma dokładnie jedną fakturę, i dla tej daty to wystarcza, żeby wyjaśnić wynik.

Odpowiedź zależy też od daty. Dla czterech wcześniejszych dat co najmniej tak samo stabilnych jest od 1 do 17 chmur normalnych i od 2 do 28 chmur z takimi samymi
kolumnami. Grupy są wygodnym opisem, ale to nie dowód, że istnieją cztery rodzaje klientów.

Grupy porównano też ze zwykłą listą klientów, którzy wydali najwięcej. Dla każdej z pięciu dat lista obejmowała od 2,5 do 3,5 punktu procentowego więcej późniejszego przychodu,
a w najlepszej grupie było o 5 do 6 punktów więcej klientów, którzy wrócili. Szczegóły są na [stronie laboratorium](labs/03_customers/README.md), a
[notatnik](notebooks/tour.ipynb) pokazuje całość krok po kroku.

## Błędy znalezione przy przepisywaniu

| Lab | Błąd w pierwszej wersji | Skutek i dane, na których go zmierzono | Teraz |
|---|---|---|---|
| 1 | oba arkusze złączone bez sprawdzenia | 22 523 wiersze policzone dwa razy (Online Retail II) | powtórzone dni są brane raz |
| 1 | daty sortowane jako tekst | historia klienta zaczyna się w 2011 roku, przed 2009 (Online Retail II) | prawdziwe daty |
| 2 | braki uzupełnione medianą przed liczeniem korelacji | z 0,96 zrobiło się 0,83 (domy w Melbourne, tabela z zajęć) | cztery sposoby porównane ze znaną odpowiedzią |
| 3 | jeden losowy start k-means | suma kwadratów 113,7, a przy 50 startach 103,8 (200 klientów, 8 grup, tabela z zajęć) | kilka startów |
| 3 | silhouette liczone bez szumu | najlepszy wynik tam, gdzie odrzucono 77 z 200 punktów (ta sama tabela) | szum liczy się jako 0 |
| 4 | we wniosku jest 11 zbiorów częstych | wydruk nad nim pokazuje 12 (dziesięć paragonów) | liczba sprawdzona ręcznie w teście |

Tabel z zajęć nie ma w repozytorium ze względu na licencje. Sposób pomiaru pokazuje [`labs/class_data.py`](labs/class_data.py).

## Uruchomienie

```bash
git clone https://github.com/kkkaxia/data-mining-labs.git
cd data-mining-labs
python3 -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
python labs/03_customers/run.py
```

Każda część ma własny skrypt `run.py`, który zapisuje obok siebie `figure.png` i `results.json`. Animację rysuje `python labs/03_clustering/animate.py`. Laboratoria 1, 4 (reguły) i 7 raz pobierają Online Retail II (45 MB)
i sprawdzają jego SHA-256. Laboratorium 7 potrzebuje też PostgreSQL: `docker compose up -d --wait` uruchamia go na porcie 55432.

Testy: `pytest`. Uruchamiają laboratoria od nowa i porównują liczby z zapisanymi. Testy na całym Online Retail II są pomijane, dopóki plik nie zostanie pobrany.
CI go nie pobiera, więc nie sprawdza liczb z laboratoriów 1 i 4 (reguły) ani ze sklepu w laboratorium 7. Testy ładowania są pomijane, gdy PostgreSQL nie działa.

## Struktura

```text
labs/              osobny folder na każdą część: opis, skrypt, rysunek, liczby
notebooks/         tour.ipynb, grupy klientów krok po kroku
src/dmlabs/
  sales.py         czyszczenie transakcji
  customers.py     czas od zakupu, częstość, kwota (RFM)
  clusters.py      k-means, DBSCAN, stabilność, skorygowany indeks Randa
  pca.py, missing.py, series.py
  rules.py         Apriori i reguły asocjacyjne
  etl.py, sql/     ładowanie do PostgreSQL, kontrola danych w SQL
  synthetic.py     dane z ustaloną odpowiedzią
data/              małe otwarte zbiory, źródła i licencje
tests/             przykłady policzone ręcznie, porównania z scikit-learn i mlxtend
```

## Ograniczenia

- Grupy klientów pochodzą z jednego sklepu, w którym kupuje wielu hurtowników. Test stabilności może przeoczyć grupy, które mocno na siebie zachodzą.
- Powtórzone wiersze faktury są usuwane, choć część z nich to być może dwie takie same sztuki zeskanowane osobno. Dają 0,3% przychodu.
- Kontrola przed ładowaniem ogląda każdy wiersz osobno, więc przepuszcza cenę, w której zginął przecinek, i datę z zamienionym dniem i miesiącem.

## O projekcie

Zadania z przedmiotu Data Mining na Politechnice Lubelskiej, semestr zimowy 2026/2027. Pierwsze notatniki z laboratoriów 1-4 są
w [historii repozytorium](https://github.com/kkkaxia/data-mining-labs/commits/main), kod został przepisany w grudniu 2026. Część o ładowaniu danych (laboratorium 7)
powstała wtedy od początku. Zbiory danych i ich licencje opisuje [`data/README.md`](data/README.md).

Kontakt: [mail@kkkaxia.com](mailto:mail@kkkaxia.com), [LinkedIn](https://www.linkedin.com/in/kateryna-zinchuk-951a0134a)

<p align="right">(<a href="#readme-top">do góry</a>)</p>
