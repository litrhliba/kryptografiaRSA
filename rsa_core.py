"""
rsa_core.py - Generowanie par kluczy RSA, prymitywy RSAEP/RSADP oraz deszyfrowanie CRT (RFC 8017)
Autorzy: Oleksandr Rutyna, Wojciech Miazek
"""

from dataclasses import dataclass
from encoding import i2osp, os2ip
from math_utils import mod_inverse
from primes import generate_rsa_prime_pair


@dataclass(frozen=True)
class RSAPublicKey:
    """Klucz publiczny RSA (n, e)."""
    n: int
    e: int

    @property
    def bit_length(self) -> int:
        return self.n.bit_length()

    @property
    def byte_length(self) -> int:
        """Długość modułu n w bajtach (oznaczana jako k w RFC 8017)."""
        return (self.bit_length + 7) // 8


@dataclass(frozen=True)
class RSAPrivateKey:
    """
    Klucz prywatny RSA w reprezentacji kwintupletu CRT (p, q, dp, dq, qinv)
    zgodnej z RFC 8017 Section 3.2, rozszerzony o (n, e, d) do testów porównawczych.
    """
    n: int
    e: int
    d: int
    p: int
    q: int
    dp: int
    dq: int
    qinv: int

    @property
    def bit_length(self) -> int:
        return self.n.bit_length()

    @property
    def byte_length(self) -> int:
        return (self.bit_length + 7) // 8


def generate_keypair(key_bits: int = 2048, e: int = 65537) -> tuple[RSAPublicKey, RSAPrivateKey]:
    """
    Generuje parę kluczy RSA wraz z prekomputacją parametrów dla Chińskiego Twierdzenia o Resztach:
      dp   = d mod (p - 1)
      dq   = d mod (q - 1)
      qinv = q^(-1) mod p
    """
    p, q = generate_rsa_prime_pair(key_bits=key_bits, e=e)
    n = p * q
    phi_n = (p - 1) * (q - 1)
    d = mod_inverse(e, phi_n)

    # Prekomputacja parametrów CRT
    dp = d % (p - 1)
    dq = d % (q - 1)
    qinv = mod_inverse(q, p)

    public_key = RSAPublicKey(n=n, e=e)
    private_key = RSAPrivateKey(n=n, e=e, d=d, p=p, q=q, dp=dp, dq=dq, qinv=qinv)
    return public_key, private_key


def rsaep(public_key: RSAPublicKey, m: int) -> int:
    """
    RSAEP (RSA Encryption Primitive, RFC 8017 Section 5.1.1).
    Egzekwuje warunek brzegowy 0 <= m < n, aby zapobiec utracie informacji modulo n.
    """
    if not (0 <= m < public_key.n):
        raise ValueError("message representative out of range")
    return pow(m, public_key.e, public_key.n)


def rsadp_standard(private_key: RSAPrivateKey, c: int) -> int:
    """
    RSADP wariant klasyczny (RFC 8017 Section 5.1.2): m = c^d mod n.
    """
    if not (0 <= c < private_key.n):
        raise ValueError("ciphertext representative out of range")
    return pow(c, private_key.d, private_key.n)


def rsadp_crt(private_key: RSAPrivateKey, c: int) -> int:
    """
    RSADP wariant zoptymalizowany Chińskim Twierdzeniem o Resztach (algorytm Garnera, RFC 8017 Section 5.1.2):
      m1 = c^dp mod p
      m2 = c^dq mod q
      h  = (qinv * (m1 - m2)) mod p
      m  = m2 + h * q
    """
    if not (0 <= c < private_key.n):
        raise ValueError("ciphertext representative out of range")

    m1 = pow(c % private_key.p, private_key.dp, private_key.p)
    m2 = pow(c % private_key.q, private_key.dq, private_key.q)
    h = (private_key.qinv * (m1 - m2)) % private_key.p
    return m2 + h * private_key.q


def encrypt_bytes(public_key: RSAPublicKey, message: bytes) -> bytes:
    """
    Szyfruje ciąg bajtów `message` za pomocą klucza publicznego i zwraca szyfrogram
    o stałej długości k = public_key.byte_length bajtów.
    """
    if len(message) == 0:
        raise ValueError("Wiadomość do zaszyfrowania nie może być pusta.")
    m = os2ip(message)
    c = rsaep(public_key, m)
    return i2osp(c, public_key.byte_length)


def decrypt_bytes(
    private_key: RSAPrivateKey,
    ciphertext: bytes,
    use_crt: bool = True,
    output_len: int | None = None,
) -> bytes:
    """
    Deszyfruje szyfrogram o długości k = private_key.byte_length bajtów.
    Parametr `use_crt=True` aktywuje szybkie deszyfrowanie CRT metodą Garnera.
    Parametr `output_len` pozwala wymusić dokładną długość wyjściowego bloku (np. z wiodącymi zerami).
    """
    k = private_key.byte_length
    if len(ciphertext) != k:
        raise ValueError(f"Nieprawidłowa długość szyfrogramu: oczekiwano {k} B, otrzymano {len(ciphertext)} B.")

    c = os2ip(ciphertext)
    m = rsadp_crt(private_key, c) if use_crt else rsadp_standard(private_key, c)

    target_len = output_len if output_len is not None else max(1, (m.bit_length() + 7) // 8)
    return i2osp(m, target_len)