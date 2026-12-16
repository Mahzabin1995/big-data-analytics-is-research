"""Manual coding intake, agreement and triangulation; no fabricated full-text reviews."""
import csv
from collections import defaultdict,Counter
from itertools import combinations
from .corpus import CATEGORIES,clean

CODE_FIELDS=("record_id","coder","sector","method","theme","data_source",
             "objective","theoretical_basis","reported_results","evidence_locator")
DIMENSIONS=tuple(CATEGORIES)

def read_codes(path):
    with open(path,encoding="utf-8-sig",newline="") as f:
        reader=csv.DictReader(f)
        if set(CODE_FIELDS)-set(reader.fieldnames or []):
            raise ValueError("Incomplete qualitative coding schema")
        return [{k:clean(r.get(k,"")) for k in CODE_FIELDS} for r in reader]

def kappa(a,b):
    if len(a)!=len(b) or not a: raise ValueError("Aligned nonempty pairs required")
    n=len(a); pa=sum(x==y for x,y in zip(a,b))/n
    ca,cb=Counter(a),Counter(b)
    pe=sum(ca[k]*cb[k] for k in set(ca)|set(cb))/n**2
    return {"n":n,"observed_agreement":pa,"cohen_kappa":(pa-pe)/(1-pe) if pe<1 else None}

def analyze_codes(rows,allowed_ids):
    by=defaultdict(dict)
    for r in rows:
        rid,who=r["record_id"],r["coder"]
        if rid not in allowed_ids or not who: raise ValueError("Coding outside candidate set or missing coder")
        if who in by[rid]: raise ValueError("Duplicate coding by reviewer")
        if not r["evidence_locator"]: raise ValueError("Evidence locator required")
        for d in DIMENSIONS:
            if r[d] not in CATEGORIES[d]: raise ValueError(f"Invalid qualitative code {d}")
        by[rid][who]=r
    reviewers=sorted({who for d in by.values() for who in d})
    agreements=[]
    for a,b in combinations(reviewers,2):
        paired=[d for d in by.values() if a in d and b in d]
        for dim in DIMENSIONS:
            # Treat unknown as uncertainty rather than agreement.
            pairs=[(d[a][dim],d[b][dim]) for d in paired if "unknown" not in (d[a][dim],d[b][dim])]
            agreements.append({"coder_a":a,"coder_b":b,"dimension":dim,
                **(kappa(*zip(*pairs)) if pairs else {"n":0,"observed_agreement":None,"cohen_kappa":None})})
    consensus=[]
    for rid,d in sorted(by.items()):
        for dim in DIMENSIONS:
            vals={r[dim] for r in d.values()}
            status="consensus" if len(d)>=2 and len(vals)==1 and "unknown" not in vals else "needs_review"
            consensus.append({"record_id":rid,"dimension":dim,"reviewers":len(d),
                              "status":status,"agreed_code":next(iter(vals)) if status=="consensus" else ""})
    return agreements,consensus

def triangulate(records,consensus):
    lookup={r.record_id:r for r in records}
    rows=[]
    for c in consensus:
        if c["status"]=="consensus":
            original=getattr(lookup[c["record_id"]],c["dimension"])
            rows.append({**c,"metadata_code":original,"comparison":
                "unclassified" if original=="unknown" else "match" if original==c["agreed_code"] else "review_discrepancy"})
    return rows
