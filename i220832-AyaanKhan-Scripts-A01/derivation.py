# #!/usr/bin/env python3
# import os, csv, re
# from collections import Counter, defaultdict

# OUT_DIR   = "evidence"
# INPUT_CSV = "ciphertexts.csv"
# LETTERS   = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
# TO_N = {c:i for i,c in enumerate(LETTERS)}
# TO_C = {i:c for i,c in enumerate(LETTERS)}
# VALID_A = [1,3,5,7,9,11,15,17,19,21,23,25]

# ENGLISH_PCT = {
#     'A':8.17,'B':1.49,'C':2.78,'D':4.25,'E':12.70,'F':2.23,'G':2.02,'H':6.09,'I':6.97,'J':0.15,
#     'K':0.77,'L':4.03,'M':2.41,'N':6.75,'O':7.51,'P':1.93,'Q':0.10,'R':5.99,'S':6.33,'T':9.06,
#     'U':2.76,'V':0.98,'W':2.36,'X':0.15,'Y':1.97,'Z':0.07
# }
# ENGLISH = {k: v/100.0 for k, v in ENGLISH_PCT.items()}

# def norm(s: str) -> str:
#     return re.sub(r'[^A-Z]', '', (s or '').upper())

# def modinv(a, m=26):
#     a %= m
#     for x in range(1, m):
#         if (a * x) % m == 1:
#             return x
#     return None

# def decrypt_affine(ct: str, a: int, b: int) -> str:
#     ia = modinv(a, 26)
#     if ia is None: return ""
#     out = []
#     for ch in norm(ct):
#         p = (ia * ((TO_N[ch] - b) % 26)) % 26
#         out.append(TO_C[p])
#     return "".join(out)

# def chi2_vs_english(text: str) -> float:
#     s = norm(text); N = len(s)
#     if N == 0: return float('inf')
#     cnt = Counter(s); chi2 = 0.0
#     for ch in LETTERS:
#         exp = N * ENGLISH[ch]
#         obs = cnt.get(ch, 0)
#         if exp > 1e-12:
#             chi2 += (obs - exp) ** 2 / exp
#     return chi2

# def top_letters(s: str, k=3):
#     s = norm(s); cnt = Counter(s)
#     return [ch for ch,_ in cnt.most_common(k)]

# def candidate_from_mapping(C1, P1, C2, P2):
#     # C ≡ aP + b (mod 26)
#     p1, p2 = TO_N[P1], TO_N[P2]
#     c1, c2 = TO_N[C1], TO_N[C2]
#     dP = (p1 - p2) % 26
#     inv = modinv(dP, 26)
#     lines = []
#     lines.append(f"  Use pairs: {C1}->{P1}, {C2}->{P2}")
#     lines.append(f"    (C1-C2)={(c1-c2)%26}, (P1-P2)={(p1-p2)%26}, inv(P1-P2)={inv if inv is not None else 'None'}")
#     if inv is None:
#         lines.append("    No inverse; discard.")
#         return None, None, "\n".join(lines)
#     a = ((c1 - c2) % 26) * inv % 26
#     b = (c1 - a * p1) % 26
#     lines.append(f"    a = (({c1}-{c2})*inv({dP})) mod 26 = {a}")
#     lines.append(f"    b = {c1} - {a}*{p1} mod 26 = {b}")
#     if a not in VALID_A:
#         lines.append(f"    gcd(a,26)!=1 (a={a}); discard.")
#         return None, None, "\n".join(lines)
#     return a, b, "\n".join(lines)

# def derive_key_for_group(label, rows):
#     agg = "".join(norm(r.get("ciphertext","")) for r in rows)
#     N = len(agg)
#     narr = [f"=== Mood: {label if label else '(none)'} ===", f"Samples={len(rows)}, Aggregate N={N}"]
#     ctop = top_letters(agg, 3)
#     narr.append(f"Top ciphertext letters: {', '.join(ctop) if ctop else '(insufficient)'}")
#     EN_COMMON = ['E','T','A','O']
#     candidates = []
#     details = []
#     if len(ctop) >= 2:
#         cpairs = [(ctop[i], ctop[j]) for i in range(len(ctop)) for j in range(len(ctop)) if i!=j]
#         epairs = [(EN_COMMON[i], EN_COMMON[j]) for i in range(len(EN_COMMON)) for j in range(len(EN_COMMON)) if i!=j]
#         for C1,C2 in cpairs:
#             for P1,P2 in epairs:
#                 a,b,ex = candidate_from_mapping(C1,P1,C2,P2)
#                 if a is None:
#                     details.append(ex)
#                     continue
#                 chi2 = chi2_vs_english(decrypt_affine(agg, a, b))
#                 candidates.append((chi2,a,b,f"{C1}->{P1}, {C2}->{P2}", ex))
#     candidates.sort(key=lambda x: x[0])
#     brute_best = (float('inf'), None, None)
#     for a in VALID_A:
#         for b in range(26):
#             chi2 = chi2_vs_english(decrypt_affine(agg, a, b))
#             if chi2 < brute_best[0]:
#                 brute_best = (chi2, a, b)
#     if candidates and candidates[0][0] <= brute_best[0]:
#         chosen = (candidates[0][1], candidates[0][2], candidates[0][0], "Al-Kindi")
#     else:
#         chosen = (brute_best[1], brute_best[2], brute_best[0], "Brute-force")
#     narr.append("\n-- Candidate testing (Al-Kindi) --")
#     if candidates:
#         for i,(sc,a,b,mapinfo,ex) in enumerate(candidates[:8], start=1):
#             narr.append(f"[{i}] {mapinfo}  ->  a={a}, b={b}, chi2={sc:.3f}")
#             narr.append(ex)
#     else:
#         narr.append("(no valid Al-Kindi candidates)")
#     narr.append("\n-- Brute-force best --")
#     narr.append(f"a={brute_best[1]}, b={brute_best[2]}, chi2={brute_best[0]:.3f}")
#     narr.append("\n== Selected key ==")
#     narr.append(f"a={chosen[0]}, b={chosen[1]} (from {chosen[3]}); justification: minimal chi-square after decryption.")
#     return {"a": chosen[0], "b": chosen[1], "chi2": chosen[2], "top": "".join(ctop), "narr": "\n".join(narr)}

# def main():
#     os.makedirs(OUT_DIR, exist_ok=True)
#     with open(INPUT_CSV, newline="") as f:
#         rdr = csv.DictReader(f)
#         rows = list(rdr)
#     has_mood = rows and ("mood" in rows[0])
#     groups = defaultdict(list)
#     for r in rows:
#         key = (r.get("mood","") if has_mood else "")
#         groups[key].append(r)
#     mood_keys = {}
#     narratives = []
#     for mood in sorted(groups.keys(), key=lambda x: (x=="", x)):
#         res = derive_key_for_group(mood, groups[mood])
#         mood_keys[mood] = res
#         narratives.append(res["narr"])
#     with open(os.path.join(OUT_DIR, "mood_keys.csv"), "w", newline="") as f:
#         w = csv.writer(f); w.writerow(["mood","a","b","chi2_after_decrypt","agg_top_letters"])
#         for mood,res in mood_keys.items():
#             w.writerow([mood, res["a"], res["b"], f"{res['chi2']:.3f}", res["top"]])
#     with open(os.path.join(OUT_DIR, "mood_key_derivation.txt"), "w") as fp:
#         fp.write("\n\n".join(narratives) + "\n")
#     print("[OK] Wrote evidence/mood_keys.csv and evidence/mood_key_derivation.txt.")

# if __name__ == "__main__":
#     main()


#!/usr/bin/env python3
import os, csv, re
from collections import Counter, defaultdict

OUT_DIR   = "evidence"
INPUT_CSV = "ciphertexts.csv"
LETTERS   = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
TO_N = {c:i for i,c in enumerate(LETTERS)}
TO_C = {i:c for i,c in enumerate(LETTERS)}
VALID_A = [1,3,5,7,9,11,15,17,19,21,23,25]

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

def top_letters(s, k=3):
    s = norm(s); cnt = Counter(s)
    return [ch for ch,_ in cnt.most_common(k)]

def candidate_from_mapping(C1, P1, C2, P2):
    p1, p2 = TO_N[P1], TO_N[P2]
    c1, c2 = TO_N[C1], TO_N[C2]
    dP = (p1 - p2) % 26
    inv = modinv(dP, 26)
    lines = []
    lines.append(f"  Use pairs: {C1}->{P1}, {C2}->{P2}")
    lines.append(f"    (C1-C2)={(c1-c2)%26}, (P1-P2)={(p1-p2)%26}, inv(P1-P2)={inv if inv is not None else 'None'}")
    if inv is None:
        lines.append("    No inverse; discard.")
        return None, None, "\n".join(lines)
    a = ((c1 - c2) % 26) * inv % 26
    b = (c1 - a * p1) % 26
    lines.append(f"    a = (({c1}-{c2})*inv({dP})) mod 26 = {a}")
    lines.append(f"    b = {c1} - {a}*{p1} mod 26 = {b}")
    if a not in VALID_A:
        lines.append(f"    gcd(a,26)!=1 (a={a}); discard.")
        return None, None, "\n".join(lines)
    return a, b, "\n".join(lines)

def derive_for_group(label, rows):
    agg = "".join(norm(r.get("ciphertext","")) for r in rows)
    N = len(agg)
    narr = [f"=== Mood: {label if label else '(none)'} ===", f"Samples={len(rows)}, Aggregate N={N}"]
    ctop = top_letters(agg, 3)
    narr.append(f"Top ciphertext letters: {', '.join(ctop) if ctop else '(insufficient)'}")
    EN_COMMON = ['E','T','A','O']
    candidates = []
    details = []
    if len(ctop) >= 2:
        cpairs = [(ctop[i], ctop[j]) for i in range(len(ctop)) for j in range(len(ctop)) if i!=j]
        epairs = [(EN_COMMON[i], EN_COMMON[j]) for i in range(len(EN_COMMON)) for j in range(len(EN_COMMON)) if i!=j]
        for C1,C2 in cpairs:
            for P1,P2 in epairs:
                a,b,ex = candidate_from_mapping(C1,P1,C2,P2)
                if a is None:
                    details.append(ex); continue
                chi2 = chi2_vs_english(decrypt_affine(agg, a, b))
                candidates.append((chi2,a,b,f"{C1}->{P1}, {C2}->{P2}", ex))
    candidates.sort(key=lambda x: x[0])
    brute_best = (float('inf'), None, None)
    for a in VALID_A:
        for b in range(26):
            chi2 = chi2_vs_english(decrypt_affine(agg, a, b))
            if chi2 < brute_best[0]:
                brute_best = (chi2, a, b)
    if candidates and candidates[0][0] <= brute_best[0]:
        chosen = (candidates[0][1], candidates[0][2], candidates[0][0], "Al-Kindi")
    else:
        chosen = (brute_best[1], brute_best[2], brute_best[0], "Brute-force")
    narr.append("\n-- Candidate testing (Al-Kindi) --")
    if candidates:
        for i,(sc,a,b,mapinfo,ex) in enumerate(candidates[:8], start=1):
            narr.append(f"[{i}] {mapinfo}  ->  a={a}, b={b}, chi2={sc:.3f}")
            narr.append(ex)
    else:
        narr.append("(no valid Al-Kindi candidates)")
    narr.append("\n-- Brute-force best --")
    narr.append(f"a={brute_best[1]}, b={brute_best[2]}, chi2={brute_best[0]:.3f}")
    narr.append("\n== Selected key ==")
    narr.append(f"a={chosen[0]}, b={chosen[1]} (from {chosen[3]}); justification: minimal chi-square after decryption.")
    return {"a": chosen[0], "b": chosen[1], "chi2": chosen[2], "top": "".join(ctop), "narr": "\n".join(narr)}

def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(INPUT_CSV, newline="") as f:
        rows = list(csv.DictReader(f))
    # detect real moods
    has_mood = any((r.get("mood","") or "").strip() for r in rows)
    # build groups
    groups = defaultdict(list)
    if has_mood:
        for r in rows:
            groups[(r.get("mood","") or "").strip()].append(r)
    else:
        # fallback: treat each row as its own group (row_1, row_2, ...)
        for i, r in enumerate(rows, start=1):
            r["_row_id"] = str(i)
            groups[f"row_{i}"].append(r)

    # derive key per group
    group_keys = {}
    narratives = []
    for label in sorted(groups.keys(), key=lambda x: (x=="", x)):
        res = derive_for_group(label, groups[label])
        group_keys[label] = (res["a"], res["b"])
        narratives.append(res["narr"])

    # write narrative
    with open(os.path.join(OUT_DIR, "mood_key_derivation.txt"), "w") as fp:
        fp.write("\n\n".join(narratives) + "\n")

    # write mood_keys.csv if moods exist
    if has_mood:
        with open(os.path.join(OUT_DIR, "mood_keys.csv"), "w", newline="") as f:
            w = csv.writer(f); w.writerow(["mood","a","b"])
            for m,(a,b) in group_keys.items():
                w.writerow([m,a,b])

    # always write row_keys.csv (maps each row to its group's chosen key)
    with open(os.path.join(OUT_DIR, "row_keys.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["id","a","b"])
        if has_mood:
            for i, r in enumerate(rows, start=1):
                label = (r.get("mood","") or "").strip()
                a,b = group_keys[label]
                w.writerow([i,a,b])
        else:
            for i, r in enumerate(rows, start=1):
                label = f"row_{i}"
                a,b = group_keys[label]
                w.writerow([i,a,b])

    # clusters (which rows share the same key)
    clusters = defaultdict(list)
    with open(os.path.join(OUT_DIR, "row_keys.csv"), newline="") as f:
        for row in csv.DictReader(f):
            clusters[(int(row["a"]), int(row["b"]))].append(int(row["id"]))
    with open(os.path.join(OUT_DIR, "key_clusters.txt"), "w") as g:
        for (a,b), idxs in sorted(clusters.items(), key=lambda x: (-len(x[1]), x[0])):
            g.write(f"(a={a}, b={b})  rows: {', '.join(map(str, idxs))}\n")

    print("[OK] Wrote:")
    if has_mood:
        print("  evidence/mood_keys.csv")
    print("  evidence/row_keys.csv")
    print("  evidence/mood_key_derivation.txt")
    print("  evidence/key_clusters.txt")

if __name__ == "__main__":
    main()
