"""
benchmark_stage3.py - Wielokrotny mikrobenchmark asymetrii e vs. d, zysku CRT oraz pamięci RAM
Autorzy: Oleksandr Rutyna, Wojciech Miazek
"""

import csv
import gc
import math
import secrets
import statistics
import time
import tracemalloc
from encoding import i2osp, os2ip
from rsa_core import (
    decrypt_bytes,
    encrypt_bytes,
    generate_keypair,
    rsadp_crt,
    rsadp_standard,
    rsaep,
)

WARMUP_RUNS = 3
BENCHMARK_RUNS = 30
T_CRITICAL_95 = {15: 2.144787, 20: 2.093024, 30: 2.045230}


def compute_ci(samples: list[float]) -> tuple[float, float, float]:
    """Zwraca krotkę (średnia, odchylenie_standardowe, margines_błędu_95_CI)."""
    n = len(samples)
    mean_val = statistics.mean(samples)
    sd = statistics.stdev(samples)
    t_crit = T_CRITICAL_95.get(n, 2.045230)
    me = t_crit * (sd / math.sqrt(n))
    return mean_val, sd, me


def measure_series(func, args_list: list[tuple]) -> list[float]:
    for args in args_list[:WARMUP_RUNS]:
        func(*args)
    gc.collect()
    times = []
    for args in args_list:
        t0 = time.perf_counter()
        func(*args)
        times.append((time.perf_counter() - t0) * 1000.0)
    return times


def measure_peak_ram_kb(func, args: tuple) -> float:
    """Mierzy szczytową alokację pamięci RAM w KB w izolowanym przebiegu."""
    gc.collect()
    tracemalloc.start()
    func(*args)
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return peak / 1024.0


def run_stage3_benchmark():
    print("=" * 94)
    print(f" ETAP 3: MICROBENCHMARK SZYFROWANIA (e=65537), DESZYFROWANIA (d), CRT ORAZ RAM (N = {BENCHMARK_RUNS})")
    print("=" * 94)

    cpu_csv_rows = []
    ram_csv_rows = []

    for key_bits in (2048, 4096):
        print(f"\nGenerowanie klucza RSA-{key_bits} do pomiarów...", end="", flush=True)
        pub, priv = generate_keypair(key_bits=key_bits, e=65537)
        print(" gotowe.")

        block_len = pub.byte_length - 1
        messages_bytes = [secrets.token_bytes(block_len) for _ in range(BENCHMARK_RUNS)]
        messages_int = [os2ip(msg) for msg in messages_bytes]
        ciphertexts_int = [rsaep(pub, m) for m in messages_int]
        ciphertexts_bytes = [i2osp(c, pub.byte_length) for c in ciphertexts_int]

        # 1. Pomiary czasu CPU (N prób)
        t_enc = measure_series(rsaep, [(pub, m) for m in messages_int])
        t_dec_std = measure_series(rsadp_standard, [(priv, c) for c in ciphertexts_int])
        t_dec_crt = measure_series(rsadp_crt, [(priv, c) for c in ciphertexts_int])
        t_full_crt = measure_series(
            decrypt_bytes, [(priv, ct, True, block_len) for ct in ciphertexts_bytes]
        )

        # 2. Izolowane pomiary szczytowej alokacji RAM (pełne operacje z konwersją bajtową)
        ram_enc = measure_peak_ram_kb(encrypt_bytes, (pub, messages_bytes[0]))
        ram_dec_std = measure_peak_ram_kb(decrypt_bytes, (priv, ciphertexts_bytes[0], False, block_len))
        ram_dec_crt = measure_peak_ram_kb(decrypt_bytes, (priv, ciphertexts_bytes[0], True, block_len))

        m_enc, sd_enc, me_enc = compute_ci(t_enc)
        m_std, sd_std, me_std = compute_ci(t_dec_std)
        m_crt, sd_crt, me_crt = compute_ci(t_dec_crt)
        m_full, _, me_full = compute_ci(t_full_crt)

        asymmetry = m_std / m_enc
        crt_speedup = m_std / m_crt

        print(f"--- Wyniki dla klucza RSA-{key_bits} (N = {BENCHMARK_RUNS} prób) ---")
        print(f" Szyfrowanie (RSAEP, e=65537)    : {m_enc:7.4f} ms ± {me_enc:6.4f} ms (SD: {sd_enc:6.4f}) | RAM: {ram_enc:5.2f} KB")
        print(f" Deszyfrowanie klasyczne (d)     : {m_std:7.2f} ms ± {me_std:6.2f} ms (SD: {sd_std:6.2f}) | RAM: {ram_dec_std:5.2f} KB")
        print(f" Deszyfrowanie CRT (Garner)      : {m_crt:7.2f} ms ± {me_crt:6.2f} ms (SD: {sd_crt:6.2f}) | RAM: {ram_dec_crt:5.2f} KB")
        print(f" Pełny decrypt_bytes (OS2IP+CRT) : {m_full:7.2f} ms ± {me_full:6.2f} ms")
        print(f" -> Asymetria (Dec_std / Enc)    : {asymmetry:6.1f}x wolniejsze deszyfrowanie klasyczne")
        print(f" -> Przyspieszenie CRT           : {crt_speedup:6.2f}x szybciej względem klasycznego RSADP")

        for i in range(BENCHMARK_RUNS):
            cpu_csv_rows.append([
                i + 1,
                key_bits,
                f"{t_enc[i]:.6f}".replace(".", ","),
                f"{t_dec_std[i]:.4f}".replace(".", ","),
                f"{t_dec_crt[i]:.4f}".replace(".", ","),
                f"{t_full_crt[i]:.4f}".replace(".", ","),
            ])

        ram_csv_rows.append([
            key_bits,
            f"{ram_enc:.2f}".replace(".", ","),
            f"{ram_dec_std:.2f}".replace(".", ","),
            f"{ram_dec_crt:.2f}".replace(".", ","),
        ])

    with open("benchmark_stage3_results.csv", mode="w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f, delimiter=";")
        writer.writerow([
            "Proba", "Klucz_RSA_bity", "Enc_RSAEP_ms",
            "Dec_Klasyczne_ms", "Dec_CRT_ms", "Full_Decrypt_CRT_ms",
        ])
        writer.writerows(cpu_csv_rows)

    with open("benchmark_stage3_ram.csv", mode="w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f, delimiter=";")
        writer.writerow([
            "Klucz_RSA_bity", "RAM_Enc_KB", "RAM_Dec_Klasyczne_KB", "RAM_Dec_CRT_KB",
        ])
        writer.writerows(ram_csv_rows)

    print("\nZapisano pliki: benchmark_stage3_results.csv oraz benchmark_stage3_ram.csv")


if __name__ == "__main__":
    run_stage3_benchmark()