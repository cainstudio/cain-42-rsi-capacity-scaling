#!/usr/bin/env python3
import base64, hashlib, json, subprocess, sys
from collections import defaultdict
from pathlib import Path
from cryptography.hazmat.primitives import serialization
H=Path(__file__).resolve().parent
CAPS=[32,64,128,160,256,512]; ARMS=["FROZEN","GROW","ADMIT","LRU","LFU"]; LAST=6
def main():
    fails=[]
    man=json.loads((H/"MANIFEST.json").read_text())
    for f,h in man["files"].items():
        if not (H/f).exists(): fails.append("missing "+f)
        elif hashlib.sha256((H/f).read_bytes()).hexdigest()!=h: fails.append("hash "+f)
    root=hashlib.sha256(json.dumps(man["files"],sort_keys=True,separators=(",",":")).encode()).hexdigest()
    if (H/"MERKLE_ROOT.txt").read_text().strip()!=root: fails.append("merkle")
    pub=serialization.load_pem_public_key((H/"CAP2_PUBKEY.pem").read_bytes())
    sig=json.loads((H/"SIGNATURE.json").read_text())
    try: pub.verify(base64.b64decode(sig["signature_b64"]),root.encode())
    except Exception: fails.append("signature")
    rows=[]
    for s in (101,202): rows+=[json.loads(l) for l in (H/f"rows_seed{s}.jsonl").read_text().splitlines() if l.strip()]
    agg=defaultdict(lambda:{"n":0,"s":0})
    for r in rows:
        k=(r["capacity"],r["arm"],r["generation"]); agg[k]["n"]+=1; agg[k]["s"]+=r["solved"]
    rep=json.loads((H/"report_combined.json").read_text())
    for c in CAPS:
        for a in ARMS:
            v=round(agg[(c,a,LAST)]["s"]/agg[(c,a,LAST)]["n"],4)
            if abs(v-rep["pooled_rates"][str(c)][a])>1e-9: fails.append(f"rate {c} {a}")
    expect={"H1_admission_ceiling_at_universe":True,"H2_blind_growth_ceiling":True,
            "H3_curation_gap_at_universe":False,"H4_small_capacity_fails":True,
            "H5_frozen_stale":True,"H6_compression":True}
    if rep["hypotheses"]!=expect: fails.append("hypotheses")
    if rep["verdict"]!="CAPACITY_SCALING_PARTIAL": fails.append("verdict")
    w=subprocess.run([sys.executable,"witness.py"],cwd=H,capture_output=True,text=True,timeout=300)
    if w.returncode!=0: fails.append("witness")
    fw=json.loads((H/"FALSEWORK.json").read_text())
    if fw["grade"]!="REAL": fails.append("falsework")
    print(json.dumps({"rows":len(rows),"rates160":rep["pooled_rates"]["160"],"rates256":rep["pooled_rates"]["256"],
                      "items256":rep["items"]["256"],"hypotheses":rep["hypotheses"],"verdict":rep["verdict"],
                      "witness":w.returncode,"falsework":fw["grade"],"fails":fails},indent=1))
    print("PASS" if not fails else "FAIL")
    return 0 if not fails else 1
if __name__=="__main__": sys.exit(main())
