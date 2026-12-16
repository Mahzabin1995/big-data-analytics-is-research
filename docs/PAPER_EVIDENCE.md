# Paper evidence and reproducibility audit

Arafat, Y., Akula, D. K., Mohammed, Y. S., Haque, G. M. M., Rahman, M. B., & Syed, A. (2025). Big Data Analytics in Information Systems Research: Current Landscape and Future Prospects Focus: Data science, cloud platforms, real-time analytics in IS. The American Journal of Engineering and Technology, 7(8), 177–201. Published 18 August 2025, per PDF masthead. DOI https://doi.org/10.37547/tajet/Volume07Issue08-16 . Publisher PDF https://theamericanjournals.com/index.php/tajet/article/download/6545/6033/8629 ; mirror https://inlibrary.uz/index.php/tajet/article/view/134915 .

| Paper section / figure | Reported methodology or finding | Companion / boundary |
|---|---|---|
| §3 pp.181–183, Fig. 2 | 3,284 initial, 1,136 retained, 60 high-impact coded | corpus.py screening/duplicate audit; qualitative.py; actual corpus absent |
| §3 | Scopus, WoS, IEEE Xplore, SpringerLink, ScienceDirect | normalized CSV + OpenAlex alternative local JSONL |
| §3 | VOSviewer and R bibliometrix for citation, coauthor and keyword analysis | analysis.py local counts/edges/connected components; not VOSviewer algorithm equivalence |
| §3 | NVivo coding: objective, methods, data sources, theory, domains, findings | manual reviewer coding template + agreement/consensus/triangulation |
| §4 | Data science, cloud platforms, real-time analytics, event-driven systems | independent stream_demo.py SQLite simulation, not cloud-scale benchmark |
| §5 Fig.3 | Six methodological categories | coded method distribution and chart |
| §6–7 Fig. 4 | Future themes: XAI, federated learning, edge, quantum, governance | keyword longitudinal table + optional loglinear model; not historical quantitative forecast |
| §8 pp.191–193, Fig.5 | Sector, themes, annual counts, collaboration, tools, data source | reported aggregate ledger and generated local results separately |
| §9–10 | Standardized maturity metrics, broader data, longitudinal, ethics, cross-region research | limitations and future work; no causal claims |

## Paper-reported numerical findings (not recomputed)

**Screening:** 3,284 identified, 1,136 retained (34.59% of initial), 60 high-impact articles (5.28% of retained) coded. Paper reports 46 articles in 2013, 212 in 2023 and 17.8% CAGR for 2013–2024. Complete annual series or actual 2024 count unavailable. From the two given endpoints **2013–2023** CAGR = (212/46)^(1/10)-1 = 16.51%, a different period; reported 2013–2024 17.8% cannot be independently checked. Do not invent intermediate counts. Paper also says coverage through mid-2024.

**Sectors (Fig.5):** healthcare 24.7%; finance 21.1%; retail 14.3%; manufacturing 10.2%; logistics 9.8%; government/public 7.6%; others 12.3%.

**Methods (Fig.3):** machine learning 33.5%; traditional statistics 21.3%; hybrid 18.9%; case studies 12.4%; simulation 8.6%; experimental 5.3%. Hybrid value visible on Figure 3, page 185.

**Primary themes (§8):** data-driven decisions 32.6%; predictive analytics 28.4%; real-time IS 15.2%; cybersecurity/integration/ethical management and remaining areas 23.8%. Four co-word clusters focus on organizational decisions, data architecture, predictive/prescriptive analytics, ethics/governance; Figure 1 maps five broad conceptual areas.

**Data sources in empirical studies:** secondary 54.2%; proprietary/enterprise 31.7%; streaming/sensors 9.4%; synthetic 4.7%. Exact empirical denominator absent, so do not use 1,136 to invent exact counts.

**Journals and citations:** Information Systems Frontiers 6.9%; Journal of Big Data 6.4%; Decision Support Systems 5.2%; MIS Quarterly 4.7%; Information & Management 4.3%; combined 27.5%. MIS Quarterly mean citations 38.1, DSS 34.5; citation snapshot unknown.

**Collaboration:** mean authors/article 2.3 (2013) to 3.6 (2023); multi-institution 41.8%; cross-country 17.6%; US 26.2%, China 18.4%, UK 11.5%, Germany 6.9%, India 6.1%; country counting protocol unspecified. US mean citations 31.2, UK 28.9, Germany 25.4. New companion uses full counting and known-record denominators, possibly different.

**Tools:** Python 34.2%, R 29.6%, MATLAB 10.7%, explicit cloud services 17.5%. XAI counts 3 (2013–2017), 49 (2018–2023); 26 federated learning mentions since 2022. Not yearly series. Quantum analytics is a research direction, not executed quantum model result.

**Cross-sector details:** paper reports 62% healthcare articles focused on predictive diagnostics/real-time monitoring, 33% in finance in contrast, where trading/fraud are central; 71% manufacturing/supply-chain articles mentioned real-time decision functionality. Exact coding denominators unavailable. These are not measured causal impacts.

## Availability and limitations

No original exports, IDs, query syntax/search dates, deduplication decisions, citation snapshot, VOSviewer settings, R script, NVivo codes, interrater agreement, full annual series or training data supplied. No author-level contribution statement found. Author order and affiliation documented, individual software/architecture/writing roles not specified. Use new locally sourced exports and label independent comparison. No supervised training/test set in reported review.

## Source links

- Primary paper: DOI and publisher PDF above; metadata independently verified.
- Scopus: https://www.scopus.com/ ; Web of Science: https://www.webofscience.com/ ; IEEE Xplore: https://ieeexplore.ieee.org/ ; SpringerLink: https://link.springer.com/ ; ScienceDirect: https://www.sciencedirect.com/ . Access and rights vary.
- Bibliometrix https://www.bibliometrix.org/vignettes/Data-Importing-and-Converting.html ; VOSviewer https://www.vosviewer.com/ ; NVivo https://lumivero.com/products/nvivo/ (paper tools, not runtime requirements).
- OpenAlex alternative metadata https://openalex.org/ ; snapshot https://help.openalex.org/access/snapshot/ ; work attributes https://help.openalex.org/data/works/attributes/ . Use limited local subset, not full global snapshot. Citation counts change with snapshot.
- Crossref alternative https://www.crossref.org/documentation/retrieve-metadata/rest-api/ . Connected preparation only; normalize local exports manually. No API client.
