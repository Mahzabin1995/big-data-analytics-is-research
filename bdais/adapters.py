"""Convert an already downloaded OpenAlex JSON Lines file to review-pending rows.
No web requests, no API credentials, no assumption of peer review.
"""
from pathlib import Path
import gzip
import json
from .corpus import FIELDS, from_row,write_csv

def safe_list(seq): return seq if isinstance(seq,list) else []
def join(items): return ";".join(sorted({str(x).replace(";"," ") for x in items if x}))
def openalex_row(w):
    authors=safe_list(w.get("authorships"))
    inst=[i for a in authors for i in safe_list(a.get("institutions"))]
    source=((w.get("primary_location") or {}).get("source") or {})
    # OpenAlex article + journal still requires human verification of peer review.
    kind="journal_article" if w.get("type")=="article" and source.get("type")=="journal" else str(w.get("type") or "unknown")
    return dict(record_id=str(w.get("id") or ""),source="OpenAlex",
        title=w.get("title") or w.get("display_name") or "",year=w.get("publication_year"),
        doi=w.get("doi") or "",journal=source.get("display_name") or "",doc_type=kind,
        peer_reviewed="unknown",full_text="unknown",relevant="unknown",
        citations="" if w.get("cited_by_count") is None else w["cited_by_count"],
        authors=join((a.get("author") or {}).get("id") or (a.get("author") or {}).get("display_name") for a in authors),
        institutions=join(i.get("id") or i.get("display_name") for i in inst),
        countries=join([i.get("country_code") for i in inst]+[c for a in authors for c in safe_list(a.get("countries"))]),
        keywords=join(k.get("display_name") for k in safe_list(w.get("keywords"))),
        references=join(safe_list(w.get("referenced_works"))))

def convert(path,out):
    """Stream subset exports. Any invalid row aborts conversion atomically."""
    path=Path(path); out=Path(out)
    if out.exists(): raise FileExistsError(out)
    opener=gzip.open if path.suffix==".gz" else open
    def rows():
        with opener(path,"rt",encoding="utf-8") as f:
            for i,line in enumerate(f,1):
                if not line.strip(): continue
                try: yield from_row(openalex_row(json.loads(line))).row()
                except (ValueError,TypeError,AttributeError) as e:
                    raise ValueError(f"OpenAlex JSONL line {i}: {e}") from e
    # write to temporary sibling then replace after full validation.
    import tempfile
    with tempfile.NamedTemporaryFile(dir=out.parent,delete=False) as f: tmp=Path(f.name)
    try:
        import csv
        with tmp.open("w",encoding="utf-8",newline="") as f:
            writer=csv.DictWriter(f,fieldnames=FIELDS); writer.writeheader()
            for r in rows():
                writer.writerow({k:("'"+v if isinstance(v,str) and v.startswith(("=","+","-","@","\t","\r")) else v)
                                 for k,v in r.items()})
        tmp.rename(out)
    finally: tmp.unlink(missing_ok=True)
