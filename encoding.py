"""
encoding.py - Prymitywy konwersji bajtowej zgodne ze standardem PKCS#1 (RFC 8017, sekcja 4)
Autorzy: Oleksandr Rutyna, Wojciech Miazek
"""


def os2ip(octet_string: bytes | bytearray) -> int:
    """
    OS2IP (Octet String to Integer Primitive, RFC 8017 Section 4.2).
    Konwertuje ciąg bajtów w formacie big-endian na nieujemną liczbę całkowitą.
    """
    if not isinstance(octet_string, (bytes, bytearray)):
        raise TypeError("Argument octet_string musi być typu bytes lub bytearray.")
    return int.from_bytes(octet_string, byteorder="big", signed=False)


def i2osp(x: int, x_len: int) -> bytes:
    """
    I2OSP (Integer to Octet String Primitive, RFC 8017 Section 4.1).
    Konwertuje nieujemną liczbę całkowitą `x` na ciąg bajtów o dokładnej długości `x_len` (big-endian).
    Zgłasza ValueError, jeśli x < 0 lub x >= 256^x_len.
    """
    if not isinstance(x, int) or isinstance(x, bool):
        raise TypeError("Argument x musi być liczbą całkowitą (int).")
    if x < 0:
        raise ValueError("Liczba całkowita x nie może być ujemna.")
    if x_len <= 0:
        raise ValueError("Docelowa długość w bajtach x_len musi być dodatnia.")
    if x >= 256**x_len:
        raise ValueError("integer too large")

    return x.to_bytes(x_len, byteorder="big", signed=False)