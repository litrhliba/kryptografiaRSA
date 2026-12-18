# Kryptografia RSA — Plan prezentacji śródokresowej

### 1. Test Millera-Rabina vs. AKS oraz liczby Carmichaela (Etap 2)
* **Test Millera-Rabina ($k = 64$):** Rozkład $n - 1 = d \cdot 2^s$ i badanie nietrywialnych pierwiastków jedynki modulo $n$ dla losowych świadków z modułu `secrets` ogranicza błąd jednostronny do poziomu $\le 4^{-64} = 2^{-128}$.
* **Liczby Carmichaela ($561, 1105, 1729$):** Złożone liczby pseudopierwsze spełniające kongruencję $a^{n-1} \equiv 1 \pmod n$, które oszukują naiwny test Fermata, ale są odrzucane przez test Millera-Rabina.
* **Miller-Rabin vs. AKS:** Deterministyczny test AKS gwarantuje 100% pewności w czasie wielomianowym $O(b^6 \log^k b)$ na pierścieniu wielomianów $\mathbb{Z}_n[x]/(x^r - 1)$, lecz w praktyce jest o wiele rzędów wielkości wolniejszy od Millera-Rabina o złożoności $O(k \cdot b^3)$.

### 2. Asymetria wykładników i przyspieszenie CRT (Etap 3)
* **Asymetria szyfrowania i deszyfrowania:** Wykładnik publiczny $e = 65537 = 2^{16} + 1$ wymaga zaledwie 16 podniesień do kwadratu i 1 mnożenia, podczas gdy pełny wykładnik prywatny $d \approx n$ wymaga tysięcy operacji mnożenia modulo $n$.
* **Algorytm Garnera (CRT):** Wykorzystanie prekomputowanych wartości $d_p = d \bmod (p - 1)$, $d_q = d \bmod (q - 1)$ oraz $q_{\text{inv}} = q^{-1} \bmod p$ pozwala zastąpić jedno potęgowanie modulo $n$ dwoma potęgowaniami modulo $p$ i modulo $q$.
* **Teoretyczny zysk $\sim 4\times$:** Przy sześciennej złożoności potęgowania modularnego wykonanie dwóch operacji na liczbach o połowie mniejszej długości bitowej redukuje koszt obliczeń do $2 \cdot (b/2)^3 = \frac{1}{4}b^3$.

### 3. Demo na żywo — weryfikacja poprawności (Etap 2 i 3)
* **Porównanie testu Millera-Rabina z algorytmem AKS:** Moduł `primes.py` z folderu `Etap_1`
* **Asymetria wykładników, CRT i metoda Garnera:** Moduł `demo_e_vs_d.py`
