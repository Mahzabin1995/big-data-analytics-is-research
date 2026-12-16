"""Fully invented test corpus, not derived from the article or real papers."""
import random
from .corpus import from_row,CATEGORIES

def synthetic(n=180,seed=42):
    if n<24: raise ValueError("Need at least 24 synthetic records")
    rng=random.Random(seed); rows=[]
    sectors=sorted(CATEGORIES["sector"]-{"unknown"})
    methods=sorted(CATEGORIES["method"]-{"unknown"})
    themes=sorted(CATEGORIES["theme"]-{"unknown"})
    sources=sorted(CATEGORIES["data_source"]-{"unknown","not_applicable"})
    for i in range(n):
        year=2013+i%12
        theme=themes[i%len(themes)]
        keys=["big data analytics","information systems",theme.replace("_"," ")]
        if year>=2020: keys += ["explainable ai" if i%2 else "federated learning"]
        if i%3==0: keys += ["cloud computing","real time analytics"]
        r=dict(record_id=f"synthetic-{i:04}",source="SYNTHETIC",title=f"Invented BDA study {i}",
            year=year,doi="",journal=f"Artificial Outlet {i%7}",doc_type="journal_article",
            peer_reviewed="yes",full_text="yes",relevant="yes",
            citations=rng.randint(0,70),authors=f"artificial-author-{i%23};artificial-author-{(i+1)%23}",
            institutions=f"artificial-inst-{i%6};artificial-inst-{(i+1)%6}",
            countries="xx;yy" if i%4==0 else "xx",keywords=";".join(keys),
            references=f"fake-ref-{i%8};fake-ref-{(i+1)%8}",
            sector=sectors[i%len(sectors)],method=methods[i%len(methods)],theme=theme,
            data_source=sources[i%len(sources)],tools=["python","r","matlab","cloud"][i%4])
        if i%17==0: r["relevant"]="no"
        elif i%19==0: r["full_text"]="unknown"
        elif i%13==0: r["doc_type"]="conference"
        rows.append(from_row(r))
    # exact duplicate records from another synthetic export
    for i in range(min(5,n)):
        row=rows[i].row(); row["record_id"]=f"zz-copy-{i}"; row["source"]="SYNTHETIC duplicate"
        rows.append(from_row(row))
    return rows
