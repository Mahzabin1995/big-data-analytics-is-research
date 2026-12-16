import unittest
import tempfile
from pathlib import Path
from dataclasses import replace
import csv
import json
from bdais.corpus import (from_row,doi_normalize,read_csv,write_csv,FIELDS,
                          deduplicate,screen,candidates,checksum)
from bdais.fixture import synthetic
from bdais.analysis import (counts,annual,cagr,graph,components,collaboration,
                            journal_impact,keyword_trends,crosstab)
from bdais.qualitative import kappa,analyze_codes,triangulate,CODE_FIELDS,read_codes
from bdais.forecast import forecast
from bdais.adapters import openalex_row,convert
from bdais.stream_demo import Event,process,events
from bdais.run import main

class CorpusTests(unittest.TestCase):
    def setUp(self): self.r=synthetic(24)[1]
    def test_schema_zero_citations(self):
        row=self.r.row(); row["citations"]=0
        self.assertEqual(from_row(row).citations,0)
        row["peer_reviewed"]="maybe"
        with self.assertRaises(ValueError): from_row(row)
        self.assertEqual(doi_normalize("HTTPS://DOI.ORG/10.1234/AbC"),"10.1234/abc")
        with self.assertRaises(ValueError): doi_normalize("random")
    def test_roundtrip(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"x.csv"; write_csv(p,[self.r.row()],FIELDS)
            self.assertEqual(read_csv(p),[self.r]); self.assertEqual(len(checksum(p)),64)
            p.write_text("title,year\nx,2020")
            with self.assertRaises(ValueError): read_csv(p)
    def test_dedup_doi_title(self):
        a=replace(self.r,record_id="a",doi="10.1234/a")
        b=replace(self.r,record_id="b",doi="",source="other")
        out,audit=deduplicate([a,b])
        self.assertEqual(len(out),1); self.assertEqual(out[0].doi,a.doi)
        self.assertEqual(sum(x["status"]=="duplicate" for x in audit),1)
    def test_dedup_conflict(self):
        a=replace(self.r,record_id="a",doi="10.1234/a")
        b=replace(a,record_id="b",relevant="no")
        with self.assertRaises(ValueError): deduplicate([a,b])
        with self.assertRaises(ValueError): deduplicate([a,a])
    def test_ambiguous_no_doi(self):
        a=replace(self.r,record_id="a",doi="10.1234/a")
        b=replace(a,record_id="b",doi="10.1234/b")
        c=replace(a,record_id="c",doi="")
        out,audit=deduplicate([a,b,c])
        self.assertEqual(len(out),2)
        self.assertEqual(audit[-1]["status"],"ambiguous_title_multiple_dois")
    def test_screen_and_rank(self):
        a=replace(self.r,record_id="a",citations=2)
        b=replace(a,record_id="b",citations=9)
        c=replace(a,record_id="c",full_text="unknown")
        d=replace(a,record_id="d",year=2012)
        selected,audit=screen([a,b,c,d])
        self.assertEqual([x.record_id for x in candidates(selected,1)],["b"])
        self.assertEqual([x["status"] for x in audit],["included","included","pending_human_review","outside_year_range"])

class AnalysisTests(unittest.TestCase):
    def test_graph(self):
        r=synthetic(24)[1]
        a=replace(r,keywords=("a","b")); b=replace(r,keywords=("a","b","c"))
        nd,ed=graph([a,b],"keywords",2)
        self.assertEqual(len(ed),1); self.assertEqual(ed[0]["weight"],2)
        self.assertAlmostEqual(ed[0]["cosine"],1)
        sizes={x["node"]:x["size"] for x in components(nd,ed)}
        self.assertEqual(sizes,{"a":2,"b":2,"c":1})
    def test_summaries(self):
        r=synthetic(24)[1]
        a=replace(r,year=2020,citations=0,authors=("a",),countries=())
        b=replace(r,year=2021,citations=10,authors=("a","b"),countries=("xx","yy"))
        self.assertEqual(sum(x["articles"] for x in counts([a,b],"sector")),2)
        self.assertEqual(annual([a,b],2020,2022)[-1]["articles"],0)
        self.assertAlmostEqual(cagr(46,212,10),.16508551507113034)
        self.assertEqual(collaboration([a,b])["countries"]["known_records"],1)
        self.assertEqual(journal_impact([a,b])[0]["mean_known_citations"],5)
        self.assertTrue(keyword_trends([a,b],2020,2021))
        self.assertEqual(sum(x["articles"] for x in crosstab([a,b],"sector","method")),2)
    def test_forecast_temporal(self):
        rows=[{"year":y,"articles":y-2000} for y in range(2013,2025)]
        out=forecast(rows,2023)
        self.assertEqual(out["training_years"][-1],2021)
        self.assertEqual(out["holdout"][-1]["year"],2023)
        self.assertEqual(out["projected"][0]["year"],2024)
        with self.assertRaises(ValueError): forecast(rows,2015)

class QualTests(unittest.TestCase):
    def test_codes(self):
        r=synthetic(24)[1]
        base=dict(record_id=r.record_id,sector=r.sector,method=r.method,theme=r.theme,
                  data_source=r.data_source,evidence_locator="SYNTHETIC evidence",
                  objective="",theoretical_basis="",reported_results="")
        a={**base,"coder":"a"}; b={**base,"coder":"b","theme":"other" if r.theme!="other" else "predictive_analytics"}
        agreement,cons=analyze_codes([a,b],{r.record_id})
        self.assertEqual(len(agreement),4); self.assertEqual(sum(x["status"]=="needs_review" for x in cons),1)
        self.assertEqual(len(triangulate([r],cons)),3)
        with self.assertRaises(ValueError): analyze_codes([a,a],{r.record_id})
        self.assertAlmostEqual(kappa(["a","b"],["a","b"])["cohen_kappa"],1)
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"codes.csv"; write_csv(p,[a,b],CODE_FIELDS)
            self.assertEqual(len(read_codes(p)),2)

class AdapterStreamTests(unittest.TestCase):
    def test_openalex(self):
        w={"id":"https://openalex.org/W1","title":"Fixture","publication_year":2021,
           "type":"article","cited_by_count":0,"primary_location":{"source":{"type":"journal","display_name":"Fake"}},
           "authorships":[{"author":{"id":"https://openalex.org/A1"},"institutions":[{"id":"I1","country_code":"XX"}]}]}
        r=from_row(openalex_row(w))
        self.assertEqual(r.peer_reviewed,"unknown"); self.assertEqual(r.citations,0)
        self.assertEqual(r.doc_type,"journal_article")
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"w.jsonl"; o=Path(d)/"out.csv"; p.write_text(json.dumps(w)+"\n")
            convert(p,o); self.assertEqual(read_csv(o),[r])
    def test_stream_idempotence_and_conflict(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"events.db"
            e=[Event("a",61,"retail",80),Event("b",2,"retail",10)]
            first=process(e,p); again=process(e[::-1],p)
            self.assertEqual(first,again); self.assertEqual(first[1]["window_start"],60)
            self.assertTrue(first[1]["illustrative_alert"])
            with self.assertRaises(ValueError): process([Event("a",61,"retail",10)],p)
    def test_stream_releases_database_file(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"events.db"
            process([Event("a",1,"retail",5)],p)
            p.unlink()  # raises PermissionError on Windows if the handle leaked
            with self.assertRaises(ValueError):
                process([Event("b",1,"retail",float("nan"))],p)
            p.unlink()
    def test_cli(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"demo"
            main(["analyze","--synthetic","--output",str(p),"--last-complete-year","2024"])
            m=json.loads((p/"manifest.json").read_text())
            self.assertEqual(m["raw_records"],185); self.assertEqual(m["included"],147)
            self.assertTrue((p/"overview.png").exists())
            self.assertEqual(json.loads((p/"complete.json").read_text())["status"],"completed")
            s=Path(d)/"stream"
            main(["stream-demo","--output",str(s),"--events","6"])
            with (s/"event_windows.csv").open() as f:
                self.assertEqual(sum(int(x["event_count"]) for x in csv.DictReader(f)),6)
            with self.assertRaises(FileExistsError):
                main(["analyze","--synthetic","--output",str(p)])
    def test_screening_only(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"input.csv"; out=Path(d)/"pending"
            r=replace(synthetic(24)[1],peer_reviewed="unknown")
            write_csv(p,[r.row()],FIELDS)
            main(["analyze","--csv",str(p),"--output",str(out),"--citation-as-of","unknown"])
            self.assertEqual(json.loads((out/"complete.json").read_text())["status"],"screening_only_no_included_records")
