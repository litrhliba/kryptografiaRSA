import secrets
import time
from encoding import os2ip
from rsa_core import generate_keypair, rsadp_standard, rsaep


def format_binary_preview(val: int) -> str:
    b = f"{val:b}"
    if len(b) <= 24:
        padded = b.zfill(((len(b) + 3) // 4) * 4)
        return " ".join(padded[i : i + 4] for i in range(0, len(padded), 4)).lstrip("0")
    return f"{b[:4]} {b[4:8]} ... {b[-8:-4]} {b[-4:]}"


# 1. Pobranie prawdziwych wykładników e i d z modułu rsa_core.py
pub, priv = generate_keypair(key_bits=2048, e=65537)

print(f"{'Parametr':<12} | {'Zapis binarny':<25} | {'Bity':>5} | {'Jedynki':>7} | {'Operacje (S + M)'}")
print("-" * 78)

for label, exp in [("e = 65537", pub.e), ("d (2048 b)", priv.d)]:
    bits = exp.bit_length()
    ones = exp.bit_count()
    s_ops = bits - 1
    m_ops = ones - 1
    print(f"{label:<12} | {format_binary_preview(exp):<25} | {bits:>5} | {ones:>7} | {s_ops} + {m_ops} = {s_ops + m_ops}")

# 2. Pomiar rzeczywistej asymetrii czasu (rsaep vs rsadp_standard)
m = os2ip(secrets.token_bytes(pub.byte_length - 1))
c = rsaep(pub, m)

N = 30
t0 = time.perf_counter()
for _ in range(N):
    rsaep(pub, m)
t_enc = (time.perf_counter() - t0) / N * 1000.0

t0 = time.perf_counter()
for _ in range(N):
    rsadp_standard(priv, c)
t_dec = (time.perf_counter() - t0) / N * 1000.0

print("-" * 78)
print(f"Szyfrowanie (RSAEP): {t_enc:.4f} ms | Deszyfrowanie (RSADP): {t_dec:.2f} ms")
print(f"Wniosek: deszyfrowanie klasyczne jest ~{t_dec / t_enc:.0f}x wolniejsze.")
