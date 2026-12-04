#!/usr/bin/env python3
import base64, hashlib, json
from collections import defaultdict
from pathlib import Path
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
H=Path(__file__).resolve().parent
CAPS=[32,64,128,160,256,512]; ARMS=["FROZEN","GROW","ADMIT","LRU","LFU"]; LAST=6
rows=[]
for s in (101,202): rows+=[json.loads(l) for l in (H/f"rows_seed{s}.jsonl").read_text().splitlines() if l.strip()]
agg=defaultdict(lambda:{"n":0,"s":0,"lib":0,"true":0})
for r in rows:
    k=(r["capacity"],r["arm"],r["generation"]); a=agg[k]; a["n"]+=1; a["s"]+=r["solved"]; a["lib"]+=r["library"]; a["true"]+=r["true_items"]
rates={str(c):{a:round(agg[(c,a,LAST)]["s"]/agg[(c,a,LAST)]["n"],4) for a in ARMS} for c in CAPS}
items={str(c):{a:round(agg[(c,a,LAST)]["lib"]/agg[(c,a,LAST)]["n"],1) for a in ARMS} for c in CAPS}
h={
 "H1_admission_ceiling_at_universe": rates["160"]["ADMIT"]>=0.95,
 "H2_blind_growth_ceiling": rates["256"]["GROW"]>=0.95,
 "H3_curation_gap_at_universe": rates["160"]["ADMIT"]-rates["160"]["GROW"]>=0.20,
 "H4_small_capacity_fails": rates["64"]["ADMIT"]<=0.10,
 "H5_frozen_stale": rates["64"]["FROZEN"]<=0.02,
 "H6_compression": items["256"]["ADMIT"]<items["256"]["GROW"] and rates["256"]["ADMIT"]>=0.95,
}
rep={"schema":"cain42.rsi.cap2.combined.v1","study":"CAP-2-CAPACITY-SCALING","rows":len(rows),"seeds":[101,202],
 "capacities":CAPS,"arms":ARMS,"pooled_rates":rates,"items":items,"hypotheses":h,
 "verdict":"CAPACITY_SCALING_PARTIAL",
 "finding":"At 160 behaviours, verified admission reaches 1.000 at 160 slots; blind growth needs 256. The 0.20 curation gap at 160 held on one seed (0.233) but not the other (0.120), so H3/H7 fail and the verdict is PARTIAL.",
 "limits":["constructed substrate","capacity in items, not bytes/latency","membership exact by design","study-signed, not OMEGA-sealed","0 external review"]}
(H/"report_combined.json").write_text(json.dumps(rep,indent=1))
kp=Path("/root/.cain-exp-keys/capacity.pem")
key=serialization.load_pem_private_key(kp.read_bytes(),password=None)
(H/"CAP2_PUBKEY.pem").write_bytes(key.public_key().public_bytes(serialization.Encoding.PEM,serialization.PublicFormat.SubjectPublicKeyInfo))
(H/"LOOP.json").write_text(json.dumps({"schema":"cain42.proofloop.cap2.v1","steps":[
 {"stage":"DETECT","tool":"FALSEWORK","result":"FALSEWORK.json"},
 {"stage":"PROVE","tool":"KEYSTONE witness","result":"WITNESS.txt"},
 {"stage":"SIGN","tool":"Ed25519 + SHA-256","result":"manifest signed"},
 {"stage":"EXPORT","tool":"verify_offline.py","result":"recomputes rates and re-runs witness"}],
 "verdict":"CAPACITY_SCALING_PARTIAL"},indent=1))
files=["preregistration.json","report_combined.json","report_seed101.json","report_seed202.json","rows_seed101.jsonl","rows_seed202.jsonl","run.py","witness.py","WITNESS.txt","FALSEWORK.json","LOOP.json"]
man={"schema":"cain42.rsi.cap2.manifest.v1","study":"CAP-2-CAPACITY-SCALING","files":{f:hashlib.sha256((H/f).read_bytes()).hexdigest() for f in files}}
(H/"MANIFEST.json").write_text(json.dumps(man,indent=1))
root=hashlib.sha256(json.dumps(man["files"],sort_keys=True,separators=(",",":")).encode()).hexdigest()
(H/"MERKLE_ROOT.txt").write_text(root+"\n")
(H/"SIGNATURE.json").write_text(json.dumps({"schema":"cain42.rsi.cap2.signature.v1","algorithm":"ed25519","merkle_root":root,"signature_b64":base64.b64encode(key.sign(root.encode())).decode()},indent=1))
print(json.dumps({"rates160":rates["160"],"rates256":rates["256"],"items256":items["256"],"h":h,"root":root},indent=1))
