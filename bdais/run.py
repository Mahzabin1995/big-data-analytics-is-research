"""Complete local workflow. No requests, no cloud, no hidden API calls."""
import argparse
import json
from pathlib import Path
from collections import Counter
import platform
from .corpus import (FIELDS,read_csv,write_csv,checksum,deduplicate,screen,candidates)
from .fixture import synthetic
from .analysis import (counts,annual,cagr,collaboration,journal_impact,graph,components,
                       keyword_trends,crosstab)
from .qualitative import read_codes,analyze_codes,triangulate
from .forecast import forecast
from .stream_demo import events,process
from .adapters import convert

def dump(path,obj):
    Path(path).write_text(json.dumps(obj,indent=2,allow_nan=False)+"\n",encoding="utf-8")

def main(argv=None):
    cli=argparse.ArgumentParser(description=__doc__)
    sub=cli.add_subparsers(dest="command",required=True)
    c=sub.add_parser("convert-openalex")
    c.add_argument("--jsonl",required=True,type=Path); c.add_argument("--output",required=True,type=Path)
    r=sub.add_parser("analyze")
    src=r.add_mutually_exclusive_group(required=True)
    src.add_argument("--synthetic",action="store_true"); src.add_argument("--csv",type=Path)
    r.add_argument("--output",required=True,type=Path); r.add_argument("--seed",type=int,default=42)
    r.add_argument("--start",type=int,default=2013); r.add_argument("--end",type=int,default=2024)
    r.add_argument("--candidate-count",type=int,default=60); r.add_argument("--min-edge",type=int,default=2)
    r.add_argument("--coded",type=Path); r.add_argument("--last-complete-year",type=int)
    r.add_argument("--citation-as-of",help="Document citation count snapshot date for real inputs")
    s=sub.add_parser("stream-demo"); s.add_argument("--output",required=True,type=Path)
    s.add_argument("--seed",type=int,default=42); s.add_argument("--events",type=int,default=120)
    a=cli.parse_args(argv)
    if a.command=="convert-openalex": convert(a.jsonl,a.output); return
    if a.command=="stream-demo":
        a.output.mkdir(parents=True,exist_ok=False)
        rows=process(events(a.events,a.seed),a.output/"local_events.sqlite")
        write_csv(a.output/"event_windows.csv",rows)
        dump(a.output/"manifest.json",{"status":"SYNTHETIC event demonstration","events":a.events,"seed":a.seed})
        return
    if a.start>a.end or not 1<=a.candidate_count or not 1<=a.min_edge:
        raise ValueError("Invalid analysis parameters")
    if a.last_complete_year is not None and not a.start<=a.last_complete_year<=a.end:
        raise ValueError("Completion year outside period")
    if not a.synthetic and not a.citation_as_of:
        raise ValueError("Real input requires citation snapshot date (or explicit 'unknown')")
    records=synthetic(seed=a.seed) if a.synthetic else read_csv(a.csv)
    unique,dup=deduplicate(records)
    included,review=screen(unique,a.start,a.end)
    shortlist=candidates(included,a.candidate_count)
    a.output.mkdir(parents=True,exist_ok=False); out=a.output
    status="SYNTHETIC software fixture" if a.synthetic else "LOCAL metadata analysis: not historical replication"
    summary={"status":status,"raw_records":len(records),"canonical":len(unique),
             "included":len(included),"candidate_shortlist":len(shortlist),
             "screen_counts":dict(Counter(x["status"] for x in review)),
             "duplicate_counts":dict(Counter(x["status"] for x in dup)),
             "sha256":None if a.synthetic else checksum(a.csv),"seed":a.seed,
             "start":a.start,"end":a.end,"citation_as_of":a.citation_as_of,
             "python":platform.python_version(),"min_edge":a.min_edge}
    dump(out/"manifest.json",summary)
    write_csv(out/"dedup_audit.csv",dup,["record_id","canonical_id","status"])
    write_csv(out/"screen_audit.csv",review,["record_id","status"])
    write_csv(out/"included_local.csv",[r.row() for r in included],FIELDS)
    write_csv(out/"qualitative_candidates.csv",[r.row() for r in shortlist],FIELDS)
    if not included:
        dump(out/"complete.json",{"status":"screening_only_no_included_records"})
        return
    for field in ("sector","method","theme","data_source","tools","journal","countries","keywords","authors"):
        write_csv(out/f"{field}_counts.csv",counts(included,field),["category","articles","percent_of_all"])
    known_sources=[r for r in included if r.data_source not in ("unknown","not_applicable")]
    write_csv(out/"known_empirical_source_counts.csv",counts(known_sources,"data_source"),
              ["category","articles","percent_of_all"])
    dump(out/"source_denominator.json",{"included":len(included),"known_empirical_proxy":len(known_sources),
        "note":"Denominator is records manually assigned an applicable known source; not a historical empirical denominator."})
    yearly=annual(included,a.start,a.end)
    write_csv(out/"annual.csv",yearly)
    dump(out/"cagr.json",{"start":a.start,"end":a.end,
        "cagr_fraction":cagr(yearly[0]["articles"],yearly[-1]["articles"],a.end-a.start),
        "warning":"Do not interpret unless both endpoints are complete and comparable"})
    dump(out/"collaboration.json",collaboration(included))
    write_csv(out/"journal_impact.csv",journal_impact(included))
    write_csv(out/"keyword_trends.csv",keyword_trends(included,a.start,a.end),
              ["year","keyword","articles","share_pct"])
    write_csv(out/"sector_method.csv",crosstab(included,"sector","method"))
    for field in ("keywords","authors","institutions","countries","references"):
        nd,ed=graph(included,field,a.min_edge)
        write_csv(out/f"{field}_nodes.csv",nd,["node","articles"])
        write_csv(out/f"{field}_edges.csv",ed,["source","target","weight","cosine","association_strength"])
        if field=="keywords":
            write_csv(out/"keyword_components.csv",components(nd,ed),["component","node","size"])
            from .plots import keyword_network
            keyword_network(nd,ed,out/"keyword_network.png",status)
    from .plots import overview
    overview(yearly,counts(included,"sector"),counts(included,"method"),out/"overview.png",status)
    if a.coded:
        coding=read_codes(a.coded)
        agr,cons=analyze_codes(coding,{r.record_id for r in shortlist})
        write_csv(out/"coder_agreement.csv",agr,["coder_a","coder_b","dimension","n","observed_agreement","cohen_kappa"])
        write_csv(out/"coding_consensus.csv",cons,["record_id","dimension","reviewers","status","agreed_code"])
        write_csv(out/"triangulation.csv",triangulate(included,cons),
            ["record_id","dimension","reviewers","status","agreed_code","metadata_code","comparison"])
    if a.last_complete_year is not None:
        dump(out/"exploratory_forecast.json",forecast(yearly,a.last_complete_year))
    dump(out/"complete.json",{"status":"completed","qualitative_codes_supplied":bool(a.coded)})
    print(f"Completed local analysis: {out}")
if __name__=="__main__": main()
