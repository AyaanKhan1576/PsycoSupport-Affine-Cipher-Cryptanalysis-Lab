#!/usr/bin/env python3
import os, csv, re, math
from collections import Counter

# ---------- config (keep it simple) ----------
INPUT_CSV = "ciphertexts.csv"        # change only if your file has a different name
OUT_DIR   = "evidence"               # outputs will be written here
LETTERS   = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

# Typical English frequencies (percent -> probability)
ENGLISH_PCT = {
    'A':8.17,'B':1.49,'C':2.78,'D':4.25,'E':12.70,'F':2.23,'G':2.02,'H':6.09,'I':6.97,'J':0.15,
    'K':0.77,'L':4.03,'M':2.41,'N':6.75,'O':7.51,'P':1.93,'Q':0.10,'R':5.99,'S':6.33,'T':9.06,
    'U':2.76,'V':0.98,'W':2.36,'X':0.15,'Y':1.97,'Z':0.07
}
ENGLISH = {k: v/100.0 for k, v in ENGLISH_PCT.items()}
ENGLISH_VEC = [ENGLISH[ch] for ch in LETTERS]

# Use a non-GUI backend so this works in WSL/servers
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# ---------- helpers ----------
def normalize_text(s: str) -> str:
    return re.sub(r'[^A-Z]', '', (s or '').upper())

def counts_and_freqs(s: str):
    s = normalize_text(s)
    N = len(s)
    cnt = Counter(s)
    rel = [(cnt.get(ch, 0)/N) if N else 0.0 for ch in LETTERS]
    return N, cnt, rel

def chi_square_stat(N: int, counts: Counter) -> float:
    if N <= 0: return 0.0
    stat = 0.0
    for ch in LETTERS:
        exp = N * ENGLISH[ch]
        obs = counts.get(ch, 0)
        if exp > 1e-12:
            stat += (obs - exp) ** 2 / exp
    return stat

def index_of_coincidence(N: int, counts: Counter) -> float:
    if N <= 1: return 0.0
    num = sum(n*(n-1) for n in counts.values())
    den = N*(N-1)
    return num/den

def write_csv(path, header, rows):
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)

# ---------- main ----------
def main():
    os.makedirs(OUT_DIR, exist_ok=True)

    # Load ciphertexts
    with open(INPUT_CSV, newline="") as f:
        rdr = csv.DictReader(f)
        rows = list(rdr)

    # Save English reference (for report)
    write_csv(os.path.join(OUT_DIR, "english_reference.csv"),
              ["letter","relfreq"], [(ch, ENGLISH[ch]) for ch in LETTERS])

    long_table = []   # per-cipher, per-letter rows
    summary    = []   # one row per ciphertext
    pretty     = []   # human-readable summary

    # Per-cipher processing
    for i, row in enumerate(rows, start=1):
        ct = row.get("ciphertext", "") or ""
        N, cnt, rel = counts_and_freqs(ct)
        if N == 0:
            continue

        # counts table rows
        for j, ch in enumerate(LETTERS):
            long_table.append([i, ch, cnt.get(ch, 0), rel[j]])

        # metrics
        chi2 = chi_square_stat(N, cnt)
        ic   = index_of_coincidence(N, cnt)
        top  = sorted(((ch, cnt.get(ch,0)) for ch in LETTERS),
                      key=lambda t: t[1], reverse=True)[:10]
        top_str = " ".join(f"{ch}:{n}" for ch,n in top if n>0)

        summary.append([i, N, round(chi2,3), round(ic,5), top_str])

        # plot: bar (cipher relfreq) + line (English)
        fig = plt.figure(figsize=(10,4))
        plt.bar(list(LETTERS), rel, label="Ciphertext")
        plt.plot(list(LETTERS), ENGLISH_VEC, marker='o', label="English")
        plt.title(f"Relative Frequencies — Cipher {i} (N={N})")
        plt.xlabel("Letter"); plt.ylabel("Relative frequency")
        plt.legend()
        plt.tight_layout()
        plt.savefig(os.path.join(OUT_DIR, f"freq_cipher_{i}.png"))
        plt.close(fig)

        # pretty text
        pretty.append(f"=== Cipher {i} ===")
        pretty.append(f"N = {N}")
        pretty.append(f"Top letters: {top_str}")
        pretty.append(f"Chi-square vs English: {chi2:.3f}  (lower ≈ closer to English)")
        pretty.append(f"Index of Coincidence: {ic:.5f}  (~0.066 monoalphabetic, ~0.038 random)")
        pretty.append("")

    # write per-cipher outputs
    write_csv(os.path.join(OUT_DIR, "freq_tables.csv"),
              ["cipher_id","letter","count","relfreq"], long_table)
    write_csv(os.path.join(OUT_DIR, "freq_summary.csv"),
              ["cipher_id","N","chi_square","index_of_coincidence","top10"], summary)
    with open(os.path.join(OUT_DIR, "frequency_report.txt"), "w") as fp:
        fp.write("\n".join(pretty))

    # aggregate across all ciphertexts
    all_text = "".join(normalize_text(r.get("ciphertext","") or "") for r in rows)
    N_all, cnt_all, rel_all = counts_and_freqs(all_text)
    chi2_all = chi_square_stat(N_all, cnt_all)
    ic_all   = index_of_coincidence(N_all, cnt_all)

    # aggregate plot
    fig = plt.figure(figsize=(10,4))
    plt.bar(list(LETTERS), rel_all, label="All ciphertexts")
    plt.plot(list(LETTERS), ENGLISH_VEC, marker='o', label="English")
    plt.title(f"Aggregate Relative Frequencies — All Ciphertexts (N={N_all})")
    plt.xlabel("Letter"); plt.ylabel("Relative frequency")
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "freq_all.png"))
    plt.close(fig)

    with open(os.path.join(OUT_DIR, "frequency_report.txt"), "a") as fp:
        fp.write("=== Aggregate over all ciphertexts ===\n")
        fp.write(f"N_all = {N_all}\n")
        fp.write(f"Chi-square vs English: {chi2_all:.3f}\n")
        fp.write(f"Index of Coincidence: {ic_all:.5f}\n")

    print("[OK] Frequency analysis complete.")
    print(f"Saved to '{OUT_DIR}/': freq_tables.csv, freq_summary.csv, english_reference.csv,")
    print(f"frequency_report.txt, freq_cipher_<id>.png, freq_all.png")

if __name__ == "__main__":
    main()
