# Kryptografia RSA — Implementacja i analiza wydajności (PKCS#1)

Projekt obejmuje implementację podręcznikowego kryptosystemu **RSA** od podstaw w czystym języku **Python (3.10+)** bez użycia zewnętrznych bibliotek kryptograficznych, połączoną z analizą statystyczną wydajności (wielokrotne próby z 95% przedziałami ufności rozkładu $t$-Studenta), profilowaniem pamięci RAM oraz badaniem podatności algebraicznych.

---

## Koncepcja i założenia projektowe

* **Zgodność ze standardem:** Implementacja prymitywów konwersji danych (`OS2IP`, `I2OSP`), reprezentacji klucza prywatnego CRT oraz operacji kryptograficznych (`RSAEP`, `RSADP`) zgodnie ze specyfikacją **PKCS#1 (RFC 8017)**.
* **Bezpieczne źródło entropii:** Wykorzystanie wyłącznie kryptograficznie bezpiecznego generatora liczb pseudolosowych z modułu standardowego `secrets` (`secrets.randbits()`, `secrets.randbelow()`).
* **Arytmetyka dowolnej precyzji:** Wykorzystanie natywnego typu `int` języka Python do obsługi liczb 2048- i 4096-bitowych (reprezentacja w 30-bitowych blokach *limbs*).
* **Metodyka pomiarowa:** Wielokrotne serie pomiarowe z rundami rozgrzewkowymi (*warm-up*), izolacją narzutu profilera pamięci (`tracemalloc`) od czystego czasu CPU (`time.perf_counter`) oraz estymacją przedziałów ufności.

### Architektura modułowa

| Moduł | Warstwa systemu | Zakres funkcjonalny i zaimplementowane algorytmy |
| :--- | :--- | :--- |
| `math_utils.py` | Fundamenty numeryczne | Klasyczny algorytm Euklidesa (`gcd`), iteracyjny rozszerzony algorytm Euklidesa (tożsamość Bézouta), odwrotność modularna, szybkie potęgowanie modularne metodą binarną (*Square-and-Multiply*) |
| `primes.py` | Generowanie i testy liczb pierwszych | Losowanie kandydatów z `secrets`, sito Eratostenesa ($p \le 2048$), probabilistyczny test Millera-Rabina ($k = 64$), weryfikacja na liczbach Carmichaela, referencyjny test AKS |
| `encoding.py` | Serializacja i konwersja danych | Prymitywy konwersji bajtowej `OS2IP` oraz `I2OSP` w formacie *big-endian* (RFC 8017, sekcja 4) |
| `rsa_core.py` | Operacje rdzenne kryptosystemu | Generowanie par kluczy z prekomputacją parametrów CRT, strażnik zakresu $0 \le m < n$, prymitywy `RSAEP` oraz `RSADP` (wariant klasyczny i algorytm Garnera) |

---

## Skład grupy

| Członek zespołu | Zakres odpowiedzialności |
| :--- | :--- |
| **Rutyna Oleksandr** | Programowanie, analiza problemów, arytmetyka modularna, algebra |
| **Miazek Wojciech** | Programowanie, analiza problemów, arytmetyka modularna, algebra |

---

## Harmonogram prac i kamienie milowe

### Przegląd etapów

| Etap | Termin | Moduły | Główny cel | Zakres pomiarów i profilowania | Status |
| :--- | :---: | :--- | :--- | :--- | :---: |
| **1** | **05.11** | `math_utils.py` | Fundamenty arytmetyczne RSA | Mikrobenchmark potęgowania, narzut CPU i RAM (`sys.getsizeof`, `tracemalloc`) | ✅ Zrealizowano |
| **2** | **19.11** | `primes.py` | Generowanie liczb pierwszych i testy pierwszości | Czas generowania (`ms/bit`), obciążenie jednowątkowego CPU, zestawienie Miller-Rabin vs. AKS | ✅ Zrealizowano |
| **3** | **03.12** | `encoding.py`<br>`rsa_core.py` | Serializacja PKCS#1, szyfrowanie, deszyfrowanie i CRT | Asymetria czasowa $e$ vs. $d$, zysk wydajnościowy CRT (~4x), alokacje pamięci | ✅ Zrealizowano |
| **4** | **17.12** | `rsa_core.py`<br>`tests/` | Analiza podatności kryptograficznych i optymalizacja | Weryfikacja ataku homomorficznego, całościowe profilowanie (`cProfile`, `tracemalloc`) | 📅 Planowany |

---

### Szczegółowy zakres prac

#### Etap 1: Fundamenty numeryczne i mikrobenchmarki (`05.11`)
- [x] Implementacja klasycznego algorytmu Euklidesa (`gcd`) oraz iteracyjnego rozszerzonego algorytmu Euklidesa — tożsamość Bézouta: $ax + by = \gcd(a, b)$.
- [x] Wyznaczanie odwrotności modularnej: $d \equiv e^{-1} \pmod{\varphi(n)}$.
- [x] Implementacja szybkiego potęgowania modularnego metodą binarną (*Square-and-Multiply*).
- [x] **Benchmarking:** Porównanie autorskiego potęgowania z wbudowaną funkcją `pow(b, e, m)` oraz pomiar zużycia pamięci (`tracemalloc`, `sys.getsizeof`) dla liczb 2048- i 4096-bitowych.

#### Etap 2: Generowanie liczb pierwszych i testy pierwszości (`19.11`)
- [x] Kryptograficznie bezpieczne losowanie kandydatów przy użyciu `secrets.randbits()` z wymuszeniem dokładnej długości bitowej ($\text{MSB} = 1$) oraz nieparzystości ($\text{LSB} = 1$).
- [x] Wstępna eliminacja liczb złożonych za pomocą sita małych liczb pierwszych ($p \le 2048$).
- [x] Implementacja probabilistycznego testu pierwszości Millera-Rabina: $k = 64$ rundy, prawdopodobieństwo błędu $\le 2^{-128}$.
- [x] Weryfikacja poprawności na zbiorze znanych liczb pierwszych oraz **liczbach Carmichaela** ($561, 1105, 1729$) jako przypadkach brzegowych.
- [x] Analiza porównawcza probabilistycznego algorytmu **Millera-Rabina** z deterministycznym algorytmem **AKS (Agrawal–Kayal–Saxena)**.
- [x] **Benchmarking:** Pomiar średniego czasu generowania w przeliczeniu na bit (`ms/bit`), analiza obciążenia jednowątkowego CPU podczas odrzucania kandydatów oraz zestawienie złożoności czasowej i pamięciowej Miller-Rabin vs. AKS.

#### Etap 3: Serializacja, szyfrowanie, deszyfrowanie i CRT (`03.12`)
- [x] Implementacja konwersji bajtowej zgodnej z RFC 8017 (`OS2IP` oraz `I2OSP` w formacie *big-endian*).
- [x] Egzekwowanie warunku brzegowego $0 \le m < n$ — odrzucanie wiadomości spełniających $m \ge n$ w celu uniknięcia utraty informacji modulo $n$.
- [x] Generowanie par kluczy z prekomputacją parametrów dla **Chińskiego Twierdzenia o Resztach (CRT)**:
  - wykładnik $d_p = d \bmod (p - 1)$,
  - wykładnik $d_q = d \bmod (q - 1)$,
  - współczynnik $q_{\text{inv}} = q^{-1} \bmod p$.
- [x] Weryfikacja pełnego cyklu *round-trip* (`encrypt` $\to$ `decrypt` klasyczne oraz `decrypt_crt` metodą Garnera).
- [x] **Benchmarking:** Pomiar asymetrii czasowej między szybkim szyfrowaniem ($e = 65537$) a deszyfrowaniem ($d$), weryfikacja przyspieszenia dzięki CRT (~4x) oraz analiza alokacji pamięci RAM.

#### Etap 4: Analiza bezpieczeństwa i profilowanie końcowe (`17.12`)
- [ ] Praktyczna demonstracja **ataku homomorficznego** na podręcznikowe RSA: $E(m_1) \cdot E(m_2) \equiv E(m_1 \cdot m_2) \pmod n$.
- [ ] Analiza porównawcza surowego RSA względem schematów dopełniania (paddingu PKCS#1 v1.5 / OAEP ze standardu RFC 8017).
- [ ] **Benchmarking:** Kompleksowe profilowanie całego potoku wykonania (generowanie kluczy $\to$ kodowanie $\to$ szyfrowanie $\to$ deszyfrowanie CRT) za pomocą `cProfile` oraz `tracemalloc`.

---

## Wyniki benchmarków i profilowania

### Etap 1: Algorytmy potęgowania modularnego i rozszerzony Euklides (`math_utils.py`)

<img width="3270" height="1486" alt="rsa_ci_zoom" src="https://github.com/user-attachments/assets/1ae5be97-35bf-410e-9180-72a33ba52852" />

<img width="3270" height="1486" alt="rsa_ci_zoom_4096" src="https://github.com/user-attachments/assets/eb9a1b60-d116-4153-991e-1d21e2920541" />

---

### Etap 2: Generowanie liczb pierwszych oraz porównanie Miller-Rabin vs. AKS (`primes.py`)

<img width="3869" height="1469" alt="rsa_stage2_mr_vs_aks" src="https://github.com/user-attachments/assets/1815400c-1a4b-46a7-aeee-2a3c7e40e06d" />

<img width="3871" height="1469" alt="rsa_stage2_generation" src="https://github.com/user-attachments/assets/df8f7f73-62b9-415c-aee9-d2b086905970" />

---

### Etap 3: Asymetria wykładników ($e$ vs. $d$), przyspieszenie CRT oraz alokacja RAM (`encoding.py`, `rsa_core.py`)

* **Asymetria szyfrowania i deszyfrowania:** Wykładnik publiczny $e = 65537 = 2^{16} + 1$ wymaga jedynie 16 podniesień do kwadratu i 1 mnożenia niezależnie od długości klucza, podczas gdy wykładnik prywatny $d \approx n$ ma pełną długość bitową modułu ($2048$ lub $4096$ bitów).
* **Optymalizacja CRT (algorytm Garnera):** Rozbicie potęgowania modulo $n$ na dwa niezależne potęgowania modulo $p$ i modulo $q$ (o połowie mniejszej długości bitowej $b/2$) redukuje złożoność teoretyczną z $O(b^3)$ do $2 \cdot O((b/2)^3) = \frac{1}{4} O(b^3)$ oraz zmniejsza szczytową alokację pamięci roboczej `tracemalloc` podczas deszyfrowania.

| Operacja / Prymityw | RSA-2048: Czas CPU (95% CI) | RSA-2048: Szczytowy RAM | RSA-4096: Czas CPU (95% CI) | RSA-4096: Szczytowy RAM |
| :--- | :---: | :---: | :---: | :---: |
| **Szyfrowanie (`RSAEP`, $e = 65537$)** | `... ± ... ms` | `... KB` | `... ± ... ms` | `... KB` |
| **Deszyfrowanie klasyczne (`RSADP`, $d$)** | `... ± ... ms` | `... KB` | `... ± ... ms` | `... KB` |
| **Deszyfrowanie CRT (algorytm Garnera)** | `... ± ... ms` | `... KB` | `... ± ... ms` | `... KB` |
| **Zysk wydajnościowy CRT** | **`...x` szybciej** | **`...%` mniej RAM** | **`...x` szybciej** | **`...%` mniej RAM** |

![Asymetria czasowa RSA i przyspieszenie CRT](assets/rsa_stage3_cpu.png)

![Szczytowa alokacja pamięci RAM w Etapie 3](assets/rsa_stage3_ram.png)
