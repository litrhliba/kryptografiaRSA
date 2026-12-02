# Kryptografia RSA — Plan prezentacji śródokresowej

## Przegląd wybranych slajdów i etapów

| Slajd | Etap i moduł |  Temat slajdu | Kluczowy przekaz merytoryczny |
| :---: | :--- | :---: | :--- | 
| **Slajd 1** | **Etap 1** (`math_utils.py`) | Fundamenty numeryczne i pułapki dużych liczb | Iteracyjny algorytm Bézouta vs. limit stosu, potęgowanie binarne |
| **Slajd 2** | **Etap 2** (`primes.py`)  | Test Millera-Rabina vs. AKS oraz liczby Carmichaela | Ochrona przed pseudopierwszymi Fermata, złożoność AKS vs. metody probabilistyczne |
| **Slajd 3** | **Etap 3** (`rsa_core.py`) | Asymetria wykładników i przyspieszenie CRT | Koszt $e = 65537$ vs. $d$, algorytm Garnera oraz teoretyczny zysk $\sim 4\times$ |
| **Slajd 4** | **Etap 2 i 3** (`demo`) | Weryfikacja działania kodu na żywo | Odrzucenie liczby Carmichaela, strażnik $m < n$ oraz *round-trip* CRT |

---

## Rozwinięcie wybranych slajdów

### Slajd 1: Fundamenty numeryczne i pułapki dużych liczb (Etap 1)
* **Iteracyjna tożsamość Bézouta:** Wyznaczanie odwrotności modularnej $d \equiv e^{-1} \pmod{\varphi(n)}$ zaimplementowano iteracyjnie, aby uniknąć przekroczenia limitu stosu rekurencji CPythona przy liczbach 2048- i 4096-bitowych.
* **Potęgowanie modularne:**Algorytm binarny *Square-and-Multiply* o złożoności $O(\log e)$ zestawiony z wbudowanym `pow(b, e, m)` opartym na algorytmie okna ślizgowego (*Sliding Window*) w języku C.

### Slajd 2: Test Millera-Rabina vs. AKS oraz liczby Carmichaela (Etap 2)
* **Test Millera-Rabina ($k = 64$):** Rozkład $n - 1 = d \cdot 2^s$ i badanie nietrywialnych pierwiastków jedynki modulo $n$ dla losowych świadków z modułu `secrets` ogranicza błąd jednostronny do poziomu $\le 4^{-64} = 2^{-128}$.
* **Liczby Carmichaela ($561, 1105, 1729$):** Złożone liczby pseudopierwsze spełniające kongruencję $a^{n-1} \equiv 1 \pmod n$, które oszukują naiwny test Fermata, ale są odrzucane przez test Millera-Rabina.
* **Miller-Rabin vs. AKS:** Deterministyczny test AKS gwarantuje 100% pewności w czasie wielomianowym $O(b^6 \log^k b)$ na pierścieniu wielomianów $\mathbb{Z}_n[x]/(x^r - 1)$, lecz w praktyce jest o wiele rzędów wielkości wolniejszy od Millera-Rabina o złożoności $O(k \cdot b^3)$.

### Slajd 3: Asymetria wykładników i przyspieszenie CRT (Etap 3)
* **Asymetria szyfrowania i deszyfrowania:** Wykładnik publiczny $e = 65537 = 2^{16} + 1$ wymaga zaledwie 16 podniesień do kwadratu i 1 mnożenia, podczas gdy pełny wykładnik prywatny $d \approx n$ wymaga tysięcy operacji mnożenia modulo $n$.
* **Algorytm Garnera (CRT):** Wykorzystanie prekomputowanych wartości $d_p = d \bmod (p - 1)$, $d_q = d \bmod (q - 1)$ oraz $q_{\text{inv}} = q^{-1} \bmod p$ pozwala zastąpić jedno potęgowanie modulo $n$ dwoma potęgowaniami modulo $p$ i modulo $q$.
* **Teoretyczny zysk $\sim 4\times$:** Przy sześciennej złożoności potęgowania modularnego wykonanie dwóch operacji na liczbach o połowie mniejszej długości bitowej redukuje koszt obliczeń do $2 \cdot (b/2)^3 = \frac{1}{4}b^3$.

### Slajd 4: Demo na żywo — weryfikacja poprawności (Etap 2 i 3)
* **Odporność na pseudopierwsze:** Uruchomienie testu na liczbie Carmichaela `561` — pokazanie fałszywej akceptacji przez test Fermata i odrzucenia przez `is_probable_prime`.
* **Strażnik zakresu RFC 8017:** Próba zaszyfrowania wartości $m \ge n$ i przechwycenie wyjątku `ValueError`, chroniącego przed utratą informacji modulo $n$.
* **Pełny cykl *round-trip*:** Konwersja tekstu przez `OS2IP`, szyfrowanie `RSAEP`, zapis do bajtów `I2OSP` oraz porównanie wyniku deszyfrowania klasycznego (`RSADP`) z metodą CRT.
