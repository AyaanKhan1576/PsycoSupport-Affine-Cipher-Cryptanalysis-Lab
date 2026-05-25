#!/usr/bin/env python3
import re, json, base64, csv

def hex_to_text(h):
    try: return bytes.fromhex(h).decode('utf-8','ignore')
    except: return ""

def maybe_b64(s):
    if re.fullmatch(r'[A-Za-z0-9+/=]{16,}', s) and len(s)%4==0:
        try:
            b=base64.b64decode(s, validate=True)
            t=b.decode('utf-8','ignore')
            if t and sum(ch.isprintable() for ch in t)/len(t) > 0.9:
                return t
        except Exception:
            pass
    return s

rows=[]
with open('frames_hex.txt') as f:
    for line in f:
        parts=line.strip().split('\t')
        if len(parts)<2: continue
        frame, hexpay = parts[0], parts[-1]
        text = hex_to_text(hexpay)
        if not text: continue

        # Try JSON first (typical)
        found=False
        for m in re.finditer(r'\{.*?\}', text):
            try:
                obj=json.loads(m.group(0))
            except Exception:
                continue
            username=str(obj.get('username',''))
            mood=str(obj.get('mood',''))
            picked=False
            for key in ('suggestion','ciphertext','payload','msg','data'):
                val=obj.get(key)
                if isinstance(val,str) and len(val)>=8:
                    rows.append([frame,key,username,mood,maybe_b64(val)])
                    picked=True
                    found=True
            if not picked:
                # look for long A–Z strings inside any string values
                for v in obj.values():
                    if isinstance(v,str):
                        s=maybe_b64(v)
                        if re.search(r'[A-Za-z]{12,}', s):
                            rows.append([frame,'RAW',username,mood,s])
                            found=True

        # Fallback: search raw text for long A–Z runs
        if not found:
            for m in re.finditer(r'\b[A-Z]{12,}\b', text.upper()):
                rows.append([frame,'RAW','','',m.group(0)])

with open('ciphertexts.csv','w', newline='') as f:
    w=csv.writer(f)
    w.writerow(['id','frame','key','username','mood','ciphertext'])
    for i,row in enumerate(rows,1):
        w.writerow([i] + row)


