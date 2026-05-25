# #!/usr/bin/env python3
# import os, csv, re

# OUT_DIR = "evidence"
# INPUT_CSV = "ciphertexts.csv"
# KEYS_CSV = os.path.join(OUT_DIR, "mood_keys.csv")
# LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
# TO_N = {c:i for i,c in enumerate(LETTERS)}
# TO_C = {i:c for i,c in enumerate(LETTERS)}

# def norm(s): return re.sub(r'[^A-Z]', '', (s or '').upper())

# def modinv(a, m=26):
#     a %= m
#     for x in range(1, m):
#         if (a*x) % m == 1: return x
#     return None

# def decrypt_affine(ct, a, b):
#     ia = modinv(a,26)
#     if ia is None: return ""
#     out=[]
#     for ch in norm(ct):
#         p = (ia * ((TO_N[ch]-b) % 26)) % 26
#         out.append(TO_C[p])
#     return "".join(out)

# def load_mood_keys(path):
#     keys={}
#     if not os.path.exists(path): return keys
#     with open(path, newline="") as f:
#         r=csv.DictReader(f)
#         for row in r:
#             mood = (row.get("mood","") or "").strip()
#             a = row.get("a"); b = row.get("b")
#             if a is None or b is None: continue
#             try:
#                 keys[mood]=(int(a), int(b))
#             except: pass
#     return keys

# def main():
#     os.makedirs(OUT_DIR, exist_ok=True)
#     keys = load_mood_keys(KEYS_CSV)

#     with open(INPUT_CSV, newline="") as f:
#         rows = list(csv.DictReader(f))

#     dec_ok = 0
#     first3 = []
#     with open(os.path.join(OUT_DIR, "decryptions.txt"), "w") as out:
#         for i,row in enumerate(rows, start=1):
#             ct   = row.get("ciphertext","") or ""
#             mood = (row.get("mood","") or "").strip()
#             user = row.get("username","") or ""
#             if mood in keys:
#                 a,b = keys[mood]
#                 pt  = decrypt_affine(ct, a, b)
#                 out.write(f"[row {i}] mood={mood} a={a} b={b} user={user}\n{pt}\n\n")
#                 if dec_ok < 3:
#                     first3.append((i,mood,a,b,user,pt))
#                 dec_ok += 1
#             else:
#                 out.write(f"[row {i}] mood={mood} NO KEY\n\n")

#     with open(os.path.join(OUT_DIR, "decryptions_first3.txt"), "w") as g:
#         for i,mood,a,b,user,pt in first3:
#             g.write(f"[row {i}] mood={mood} a={a} b={b} user={user}\n{pt}\n\n")

#     print(f"[OK] Decrypted {dec_ok} rows using evidence/mood_keys.csv")
#     print(f"     -> evidence/decryptions.txt")
#     print(f"     -> evidence/decryptions_first3.txt")

# if __name__ == "__main__":
#     main()


#!/usr/bin/env python3
# Task 4: decrypt using recovered keys.
# Inputs : ciphertexts.csv, evidence/mood_keys.csv (if moods exist) or evidence/row_keys.csv
# Outputs: evidence/decryptions.txt, evidence/decryptions_first3.txt

import os, csv, re

OUT_DIR   = "evidence"
INPUT_CSV = "ciphertexts.csv"
MOOD_KEYS = os.path.join(OUT_DIR, "mood_keys.csv")
ROW_KEYS  = os.path.join(OUT_DIR, "row_keys.csv")
LETTERS   = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
TO_N = {c:i for i,c in enumerate(LETTERS)}
TO_C = {i:c for i,c in enumerate(LETTERS)}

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

def load_mood_keys(path):
    keys={}
    if not os.path.exists(path): return keys
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            m = (row.get("mood","") or "").strip()
            try: keys[m]=(int(row["a"]),int(row["b"]))
            except: pass
    return keys

def load_row_keys(path):
    keys={}
    if not os.path.exists(path): return keys
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            try: keys[int(row["id"])]=(int(row["a"]),int(row["b"]))
            except: pass
    return keys

def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(INPUT_CSV, newline="") as f:
        rows = list(csv.DictReader(f))

    has_mood_vals = any((r.get("mood","") or "").strip() for r in rows)
    mood_keys = load_mood_keys(MOOD_KEYS) if has_mood_vals else {}
    row_keys  = load_row_keys(ROW_KEYS)

    dec_ok = 0
    first3 = []
    with open(os.path.join(OUT_DIR, "decryptions.txt"), "w") as out:
        for i, r in enumerate(rows, start=1):
            ct   = r.get("ciphertext","") or ""
            mood = (r.get("mood","") or "").strip()
            user = r.get("username","") or ""
            if has_mood_vals and mood in mood_keys:
                a,b = mood_keys[mood]
            elif i in row_keys:
                a,b = row_keys[i]
            else:
                out.write(f"[row {i}] NO KEY\n\n")
                continue
            pt = decrypt_affine(ct, a, b)
            out.write(f"[row {i}] a={a} b={b} mood={mood} user={user}\n{pt}\n\n")
            if dec_ok < 3:
                first3.append((i,a,b,mood,user,pt))
            dec_ok += 1

    with open(os.path.join(OUT_DIR, "decryptions_first3.txt"), "w") as g:
        for i,a,b,mood,user,pt in first3:
            g.write(f"[row {i}] a={a} b={b} mood={mood} user={user}\n{pt}\n\n")

    print(f"[OK] Decrypted {dec_ok} rows → evidence/decryptions.txt")
    print("     Saved first three to evidence/decryptions_first3.txt")

if __name__ == "__main__":
    main()
