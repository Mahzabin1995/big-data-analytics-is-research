"""Local metadata schema, deterministic duplicate reconciliation and review screening."""
from dataclasses import dataclass, asdict
from pathlib import Path
import csv
import re
import hashlib
import unicodedata
from collections import defaultdict, Counter

FIELDS=("record_id","source","title","year","doi","journal","doc_type",
        "peer_reviewed","full_text","relevant","citations","authors","institutions",
        "countries","keywords","references","sector","method","theme","data_source","tools")
REQUIRED=FIELDS[:10]
TRI={"yes","no","unknown"}
CATEGORIES={
 "sector":{"healthcare","finance","retail","manufacturing","logistics","government_public","other","unknown"},
 "method":{"machine_learning","traditional_statistics","hybrid","case_study","simulation","experimental","other","unknown"},
 "theme":{"data_driven_decisions","predictive_analytics","real_time_is","other","unknown"},
 "data_source":{"secondary","proprietary","real_time","synthetic","not_applicable","unknown"},
}

def clean(s):
    return " ".join(unicodedata.normalize("NFKC",str("" if s is None else s)).split())

def norm(s):
    return " ".join(re.findall(r"\w+",clean(s).casefold()))

def doi_normalize(s):
    d=clean(s).lower()
    for prefix in ("https://doi.org/","http://doi.org/","https://dx.doi.org/","doi:"):
        if d.startswith(prefix): d=d[len(prefix):].strip()
    if d and not re.fullmatch(r"10\.\d{4,9}/\S+",d):
        raise ValueError(f"Malformed DOI: {d}")
    return d

def tokens(s,lower=True):
    vals={clean(t).casefold() if lower else clean(t) for t in str(s or "").split(";") if clean(t)}
    if len(vals)>500: raise ValueError("More than 500 list values in a record: split/review manually")
    return tuple(sorted(vals))

def tri(s):
    v=clean(s).lower() or "unknown"
    if v not in TRI: raise ValueError(f"Use yes/no/unknown, not {s}")
    return v

@dataclass(frozen=True)
class Record:
    record_id:str; source:str; title:str; year:int; doi:str; journal:str; doc_type:str
    peer_reviewed:str; full_text:str; relevant:str
    citations:int|None
    authors:tuple[str,...]; institutions:tuple[str,...]; countries:tuple[str,...]
    keywords:tuple[str,...]; references:tuple[str,...]
    sector:str; method:str; theme:str; data_source:str; tools:tuple[str,...]

    def row(self):
        return {k:";".join(v) if isinstance(v,tuple) else "" if v is None else v
                for k,v in asdict(self).items()}

def from_row(row):
    r={k:clean(row.get(k,"")) for k in FIELDS}
    if not all(r[k] for k in ("record_id","source","title","year","doc_type")):
        raise ValueError("record_id, source, title, year, doc_type required")
    year=int(r["year"])
    if not 1800<=year<=2100: raise ValueError("Impossible publication year")
    citations=int(r["citations"]) if r["citations"] else None
    if citations is not None and citations<0: raise ValueError("Negative citations")
    cats={}
    for k,allowed in CATEGORIES.items():
        cats[k]=r[k].lower() or "unknown"
        if cats[k] not in allowed: raise ValueError(f"Unknown {k} code: {cats[k]}")
    return Record(r["record_id"],r["source"],r["title"],year,doi_normalize(r["doi"]),
        r["journal"] or "unknown",r["doc_type"].lower(),tri(r["peer_reviewed"]),
        tri(r["full_text"]),tri(r["relevant"]),citations,tokens(r["authors"]),
        tokens(r["institutions"]),tokens(r["countries"]),tokens(r["keywords"]),
        tokens(r["references"]),cats["sector"],cats["method"],cats["theme"],
        cats["data_source"],tokens(r["tools"]))

def read_csv(path):
    with Path(path).open(encoding="utf-8-sig",newline="") as f:
        reader=csv.DictReader(f)
        if not reader.fieldnames or len(reader.fieldnames)!=len(set(reader.fieldnames)):
            raise ValueError("Missing or duplicate CSV headers")
        if set(REQUIRED)-set(reader.fieldnames):
            raise ValueError(f"Missing fields: {sorted(set(REQUIRED)-set(reader.fieldnames))}")
        out=[]
        for i,row in enumerate(reader,start=2):
            try: out.append(from_row(row))
            except (ValueError,TypeError) as e: raise ValueError(f"{path}, row {i}: {e}") from e
    return out

def write_csv(path,rows,fields=None):
    rows=list(rows)
    if fields is None:
        if not rows: raise ValueError("Explicit fields needed for empty table")
        fields=list(rows[0])
    with Path(path).open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader()
        for row in rows:
            # Defuse spreadsheet formulas if exported to spreadsheet software.
            w.writerow({k:("'"+v if isinstance(v,str) and v.startswith(("=","+","-","@","\t","\r")) else v)
                        for k,v in row.items()})

def checksum(path):
    h=hashlib.sha256()
    with Path(path).open("rb") as f:
        for b in iter(lambda:f.read(1024*1024),b""): h.update(b)
    return h.hexdigest()

def deduplicate(records):
    """Use DOI; fallback exact normalized title/year only when unambiguous.
    Keep one row, never sum database citation counts. Conflicting known manual
    screening/coding or metadata must be adjudicated upstream.
    """
    if len({r.record_id for r in records})!=len(records):
        raise ValueError("record_id must be unique across exports; prefix by source")
    possible=defaultdict(set)
    for r in records:
        if r.doi: possible[(norm(r.title),r.year)].add(r.doi)
    groups=defaultdict(list); audit=[]
    for r in records:
        k=(norm(r.title),r.year)
        if not r.doi and len(possible[k])>1:
            audit.append({"record_id":r.record_id,"canonical_id":"","status":"ambiguous_title_multiple_dois"})
            continue
        implied=next(iter(possible[k]),"") if len(possible[k])==1 else ""
        key=("doi",r.doi or implied) if r.doi or implied else ("title_year",*k)
        groups[key].append(r)
    canonical=[]
    for group in groups.values():
        if len({(norm(r.title),r.year) for r in group})>1:
            raise ValueError("Duplicate DOI has conflicting title/year; adjudicate explicitly")
        for name in ("peer_reviewed","full_text","relevant","sector","method","theme","data_source","doc_type"):
            vals={getattr(r,name) for r in group}-{ "unknown" }
            if len(vals)>1: raise ValueError(f"Conflicting {name} in duplicate group {group[0].record_id}")
        # Prefer documented inclusion/coding; choose deterministic tie by id.
        def score(r):
            return (-sum(getattr(r,k)!="unknown" for k in ("peer_reviewed","full_text","relevant",
                      "sector","method","theme","data_source")), -int(bool(r.doi)),
                      -int(r.citations is not None),r.record_id)
        chosen=min(group,key=score)
        # Complement nonconflicting known manual fields; never merge citation counts.
        from dataclasses import replace
        updates={}
        for name in ("peer_reviewed","full_text","relevant","sector","method","theme","data_source"):
            known={getattr(r,name) for r in group}-{"unknown"}
            if known: updates[name]=next(iter(known))
        known_doi={r.doi for r in group if r.doi}
        if known_doi: updates["doi"]=next(iter(known_doi))
        chosen=replace(chosen,**updates)
        canonical.append(chosen)
        for r in group:
            audit.append({"record_id":r.record_id,"canonical_id":chosen.record_id,
                          "status":"retained" if r.record_id==chosen.record_id else "duplicate"})
    return sorted(canonical,key=lambda r:r.record_id),sorted(audit,key=lambda r:r["record_id"])

def screen(records,start=2013,end=2024):
    if start>end: raise ValueError("Reversed year range")
    selected=[]; audit=[]
    for r in records:
        if not start<=r.year<=end: reason="outside_year_range"
        elif r.doc_type!="journal_article": reason="not_journal_article"
        elif "no" in (r.peer_reviewed,r.full_text,r.relevant):
            reason=next(k+"_no" for k in ("peer_reviewed","full_text","relevant") if getattr(r,k)=="no")
        elif "unknown" in (r.peer_reviewed,r.full_text,r.relevant): reason="pending_human_review"
        else: reason="included"; selected.append(r)
        audit.append({"record_id":r.record_id,"status":reason})
    return selected,audit

def candidates(records,n=60):
    """Rank by known citations only, then stable ID. Not original stratified selection."""
    if n<1: raise ValueError("Candidate count must be positive")
    return sorted([r for r in records if r.citations is not None],
                  key=lambda r:(-r.citations,r.record_id))[:n]
