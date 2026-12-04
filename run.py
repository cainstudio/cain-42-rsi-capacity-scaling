#!/usr/bin/env python3
import argparse, json, random, time
from pathlib import Path
N=64
PRIMS=[tuple(((a*x+b)%N) for x in range(N)) for a,b in
       [(1,1),(3,1),(5,3),(7,5),(9,7),(11,9),(13,11),(15,13),(1,5),(3,7),(5,9),(7,11),(9,13),(11,15),(13,1),(15,3)]]
IDENT=tuple(range(N))
def comp(a,b): return tuple(a[b[x]] for x in range(N))
def uniq_pairs():
    seen={}
    for i in range(len(PRIMS)):
        for j in range(len(PRIMS)):
            if i==j: continue
            t=comp(PRIMS[j],PRIMS[i])
            if t==IDENT or t in seen: continue
            seen[t]={"table":t,"uses":0,"age":0}
    return list(seen.values())
UNIVERSE=160; BASE=12; GENS=7; CAPS=[32,64,128,160,256,512]; ARMS=["FROZEN","GROW","ADMIT","LRU","LFU"]
def slots(lib,probe):
    have={x["table"] for x in lib}
    return sum(sum(1 for c in t if c in have) for t in probe)
def add(lib,item,cap,clock):
    if any(x["table"]==item["table"] for x in lib): return
    item=dict(item); item["age"]=clock; lib.append(item)
    if len(lib)>cap:
        lib.remove(min(lib,key=lambda x:(x["uses"],x["age"])))
def run_seed(seed,tasks=300,out=None):
    rng=random.Random(seed); pool=uniq_pairs(); rng.shuffle(pool)
    universe=pool[:UNIVERSE]; base=[dict(x) for x in universe[:BASE]]
    new=universe[BASE:]; distract=[x for x in pool[UNIVERSE:]]
    probe=[tuple(universe[rng.randrange(UNIVERSE)]["table"] for _ in range(4)) for _ in range(512)]
    rows=[]; t0=time.time(); libs={}; clock={}; ni={}
    for cap in CAPS:
        for arm in ARMS:
            libs[(cap,arm)]=[dict(x) for x in base]; clock[(cap,arm)]=0; ni[(cap,arm)]=0
    for gen in range(GENS):
        if gen>=1:
            for cap in CAPS:
                for arm in ARMS:
                    lib=libs[(cap,arm)]; props=[]
                    for _ in range(25):
                        if ni[(cap,arm)]<len(new): props.append(dict(new[ni[(cap,arm)]])); ni[(cap,arm)]+=1
                    for _ in range(12): props.append(dict(distract[rng.randrange(len(distract))]))
                    rng.shuffle(props)
                    for it in props:
                        clock[(cap,arm)]+=1
                        if arm in ("GROW","LRU","LFU"): add(lib,it,cap,clock[(cap,arm)])
                        elif arm=="ADMIT":
                            before=slots(lib,probe); gain=slots(lib+[dict(it)],probe)-before
                            if gain>=1: add(lib,it,cap,clock[(cap,arm)])
        for cap in CAPS:
            for arm in ARMS:
                lib=libs[(cap,arm)]; have={x["table"] for x in lib}; ut={u["table"] for u in universe}
                for tid in range(tasks):
                    if gen==0: ch=[rng.choice(base)["table"]]
                    else: ch=[universe[rng.randrange(UNIVERSE)]["table"] for _ in range(4)]
                    ok=all(c in have for c in ch)
                    rows.append({"seed":seed,"capacity":cap,"arm":arm,"generation":gen,"task_id":tid,"solved":ok,
                                 "library":len(lib),"true_items":sum(1 for x in lib if x["table"] in ut)})
                    if ok:
                        for x in lib:
                            if x["table"] in ch: x["uses"]+=1
    rep=summarise(rows,seed,time.time()-t0)
    if out:
        Path(out).write_text("\n".join(json.dumps(r) for r in rows)+"\n")
        Path(out).with_name("report.json").write_text(json.dumps(rep,indent=1))
    return rows,rep
def summarise(rows,seed,secs):
    from collections import defaultdict
    agg=defaultdict(lambda:{"n":0,"s":0,"lib":0,"true":0})
    for r in rows:
        k=(r["capacity"],r["arm"],r["generation"]); a=agg[k]; a["n"]+=1; a["s"]+=r["solved"]; a["lib"]+=r["library"]; a["true"]+=r["true_items"]
    last=GENS-1
    rates={str(c):{a:round(agg[(c,a,last)]["s"]/agg[(c,a,last)]["n"],4) for a in ARMS} for c in CAPS}
    items={str(c):{a:round(agg[(c,a,last)]["lib"]/agg[(c,a,last)]["n"],1) for a in ARMS} for c in CAPS}
    h={
     "H1_admission_ceiling_at_universe": rates["160"]["ADMIT"]>=0.95,
     "H2_blind_growth_ceiling": rates["256"]["GROW"]>=0.95,
     "H3_curation_gap_at_universe": rates["160"]["ADMIT"]-rates["160"]["GROW"]>=0.20,
     "H4_small_capacity_fails": rates["64"]["ADMIT"]<=0.10,
     "H5_frozen_stale": rates["64"]["FROZEN"]<=0.02,
     "H6_compression": items["256"]["ADMIT"]<items["256"]["GROW"] and rates["256"]["ADMIT"]>=0.95,
    }
    return {"schema":"cain42.rsi.cap2.report.v1","seed":seed,"seconds":round(secs,2),"rows":len(rows),
            "rates":rates,"items":items,"hypotheses":h}
if __name__=="__main__":
    ap=argparse.ArgumentParser(); ap.add_argument("--seed",type=int,default=101); ap.add_argument("--tasks",type=int,default=300); ap.add_argument("--out",default=None)
    a=ap.parse_args(); _,rep=run_seed(a.seed,a.tasks,a.out); print(json.dumps(rep,indent=1))
