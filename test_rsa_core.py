"""
test_rsa_core.py - Testy jednostkowe dla modułów encoding.py oraz rsa_core.py
Autorzy: Oleksandr Rutyna, Wojciech Miazek
"""

import secrets
import unittest
from encoding import i2osp, os2ip
from rsa_core import (
    decrypt_bytes,
    encrypt_bytes,
    generate_keypair,
    rsadp_crt,
    rsadp_standard,
    rsaep,
)


class TestEncodingAndRSACore(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Generujemy klucz 1024-bitowy raz dla całej klasy testowej, aby testy wykonywały się błyskawicznie
        cls.pub, cls.priv = generate_keypair(key_bits=1024, e=65537)

    def test_os2ip_and_i2osp_big_endian(self):
        """Sprawdzenie zgodności konwersji z kolejnością bajtów big-endian (RFC 8017)."""
        self.assertEqual(os2ip(b"\x00"), 0)
        self.assertEqual(os2ip(b"\x01\x00"), 256)
        self.assertEqual(os2ip(b"\x01\x02\x03"), 0x010203)

        self.assertEqual(i2osp(0, 4), b"\x00\x00\x00\x00")
        self.assertEqual(i2osp(258, 4), b"\x00\x00\x01\x02")

        with self.assertRaises(ValueError):
            i2osp(256, 1)  # 256 nie mieści się w 1 bajcie (max 255)
        with self.assertRaises(ValueError):
            i2osp(-1, 2)

    def test_crt_parameters_mathematical_validity(self):
        """Sprawdzenie poprawności wyznaczonych parametrów CRT względem klucza prywatnego d."""
        self.assertEqual(self.priv.n, self.priv.p * self.priv.q)
        self.assertEqual(self.priv.dp, self.priv.d % (self.priv.p - 1))
        self.assertEqual(self.priv.dq, self.priv.d % (self.priv.q - 1))
        self.assertEqual((self.priv.q * self.priv.qinv) % self.priv.p, 1)

    def test_boundary_condition_m_ge_n_rejected(self):
        """Weryfikacja odrzucania wiadomości niespełniających warunku 0 <= m < n."""
        # Przypadek 1: m == n
        with self.assertRaises(ValueError):
            rsaep(self.pub, self.pub.n)

        # Przypadek 2: m > n
        with self.assertRaises(ValueError):
            rsaep(self.pub, self.pub.n + 12345)

        # Przypadek 3: m < 0
        with self.assertRaises(ValueError):
            rsaep(self.pub, -1)

        # Przypadek 4: ciąg k bajtów o wartości >= n (np. same bajty 0xFF)
        oversized_bytes = b"\xff" * self.pub.byte_length
        with self.assertRaises(ValueError):
            encrypt_bytes(self.pub, oversized_bytes)

    def test_round_trip_standard_and_crt(self):
        """Pełny cykl szyfrowania i deszyfrowania (klasycznego oraz CRT) dla tekstu i bloków binarnych."""
        # 1. Wiadomość tekstowa UTF-8
        message = "Kryptografia RSA — weryfikacja round-trip PKCS#1 oraz CRT!".encode("utf-8")
        ciphertext = encrypt_bytes(self.pub, message)
        self.assertEqual(len(ciphertext), self.pub.byte_length)

        decrypted_std = decrypt_bytes(self.priv, ciphertext, use_crt=False)
        decrypted_crt = decrypt_bytes(self.priv, ciphertext, use_crt=True)
        self.assertEqual(decrypted_std, message)
        self.assertEqual(decrypted_crt, message)

        # 2. Maksymalny bezpieczny blok binarny (k - 1 bajtów) z wymuszonym bajtem zerowym na początku
        block_len = self.pub.byte_length - 1
        binary_block = b"\x00" + secrets.token_bytes(block_len - 1)
        ct_bin = encrypt_bytes(self.pub, binary_block)
        pt_bin = decrypt_bytes(self.priv, ct_bin, use_crt=True, output_len=block_len)
        self.assertEqual(pt_bin, binary_block)

    def test_edge_values_zero_and_n_minus_one(self):
        """Sprawdzenie wartości granicznych m = 0 oraz m = n - 1."""
        for m in (0, 1, self.pub.n - 1):
            c = rsaep(self.pub, m)
            self.assertEqual(rsadp_standard(self.priv, c), m)
            self.assertEqual(rsadp_crt(self.priv, c), m)


if __name__ == "__main__":
    unittest.main(verbosity=2)