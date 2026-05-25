#!/usr/bin/env python3
import os, csv, re
from collections import Counter

OUT_DIR   = "evidence"
INPUT_CSV = "ciphertexts.csv"
LETTERS   = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
TO_N = {c:i for i,c in enumerate(LETTERS)}
TO_C = {i:c for i,c in enumerate(LETTERS)}
VALID_A   = [1,3,5,7,9,11,15,17,19,21,23,25]

ENGLISH_PCT = {
    'A':8.17,'B':1.49,'C':2.78,'D':4.25,'E':12.70,'F':2.23,'G':2.02,'H':6.09,'I':6.97,'J':0.15,
    'K':0.77,'L':4.03,'M':2.41,'N':6.75,'O':7.51,'P':1.93,'Q':0.10,'R':5.99,'S':6.33,'T':9.06,
    'U':2.76,'V':0.98,'W':2.36,'X':0.15,'Y':1.97,'Z':0.07
}
ENGLISH = {k: v/100.0 for k, v in ENGLISH_PCT.items()}

def norm(s): return re.sub(r'[^A-Z]', '', (s or '').upper())

def modinv(a, m=26):
    a %= m
    for x in range(1, m):
        if (a*x) % m == 1: return x
    return None

def decrypt_affine(ct, a, b):
    ia = modinv(a,26)
    if ia is None: return ""
    out=[]
    for ch in norm(ct):
        p = (ia * ((TO_N[ch]-b) % 26)) % 26
        out.append(TO_C[p])
    return "".join(out)

def chi2_vs_english(text):
    s = norm(text); N = len(s)
    if N == 0: return float('inf')
    cnt = Counter(s); chi2 = 0.0
    for ch in LETTERS:
        exp = N * ENGLISH[ch]; obs = cnt.get(ch, 0)
        if exp > 1e-12:
            chi2 += (obs - exp)**2 / exp
    return chi2

def top_k_keys_for(ct, k=3):
    cand=[]
    for a in VALID_A:
        for b in range(26):
            pt = decrypt_affine(ct, a, b)
            x2 = chi2_vs_english(pt)
            cand.append((x2,a,b,pt))
    cand.sort(key=lambda t: t[0])
    return cand[:k]

def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(INPUT_CSV, newline="") as f:
        rows = list(csv.DictReader(f))

    # CSV of top-3 candidates per row
    with open(os.path.join(OUT_DIR, "bonus_universal.csv"), "w", newline="") as cf, \
         open(os.path.join(OUT_DIR, "bonus_universal.txt"), "w") as tf:
        cw = csv.writer(cf)
        cw.writerow(["row","rank","a","b","chi2","preview"])
        for i, r in enumerate(rows, start=1):
            ct = r.get("ciphertext","") or ""
            best = top_k_keys_for(ct, k=3)
            for rank,(x2,a,b,pt) in enumerate(best, start=1):
                cw.writerow([i,rank,a,b,f"{x2:.3f}",pt[:120]])
            # full plaintext for the best key
            if best:
                x2,a,b,pt = best[0]
                tf.write(f"[row {i}] a={a} b={b} chi2={x2:.3f}\n{pt}\n\n")

    print("[OK] Bonus universal solver wrote:")
    print("  evidence/bonus_universal.csv  (top-3 keys per row)")
    print("  evidence/bonus_universal.txt  (best plaintext per row)")

if __name__ == "__main__":
    main()
