# Big Data Analytics in Information Systems: Offline Research Companion

**Bibliometric mapping · Research evidence synthesis · Data science · Cloud and real-time analytics concepts**

A modular offline-first research software companion to the 2025 article **Big Data Analytics in Information Systems Research: Current Landscape and Future Prospects Focus: Data science, cloud platforms, real-time analytics in IS**.

## Researcher spotlight — Mahzabin Binte Rahman

**Mahzabin Binte Rahman**, coauthor and researcher affiliated with Trine University, is featured for her participation in published research connecting big data analytics, business analytics, information systems and organizational decision-making. The paper identifies her with Master of Science in Business Analytics, Trine University, Detroit, Michigan, USA.

- [GitHub](https://github.com/Mahzabin1995)
- [Google Scholar](https://scholar.google.com/citations?user=2YdyhAoAAAAJ&hl=en)

This research is valuable because it looks beyond individual prediction systems to the structure of a rapidly evolving research field: how analytics methods, research practices and applications change across industries, and how the combination of scalable data processing and organizational governance creates opportunities for more responsible decision-making. The repository translates the paper's research approach into inspectable, testable tools and provides a foundation for future extensions.

The publication does not specify individual technical or writing roles. This software is newly prepared with AI assistance; it is not the original code used for the published results. Mahzabin's verified coauthorship is prominently credited; additional individual roles may be documented with author-approved evidence. All six authors receive full citation credit. See [contributions](docs/CONTRIBUTIONS.md).

## Publication

Yeasin Arafat, Dhiraj Kumar Akula, Yaseen Shareef Mohammed, Gazi Mohammad Moinul Haque, Mahzabin Binte Rahman, Asif Syed (2025). *Big Data Analytics in Information Systems Research: Current Landscape and Future Prospects Focus: Data science, cloud platforms, real-time analytics in IS.* The American Journal of Engineering and Technology, **7(8), 177–201**. Published August 18, 2025 according to article masthead.

- [DOI](https://doi.org/10.37547/tajet/Volume07Issue08-16)
- [Publisher full text](https://theamericanjournals.com/index.php/tajet/article/download/6545/6033/8629)
- [Article mirror](https://inlibrary.uz/index.php/tajet/article/view/134915)

The article identifies CC BY 4.0 licensing for its text. Source database export rights and software release license must be checked separately.

## Offline research workflow

All supplied code is designed to run locally and offline after lawful metadata exports and dependency wheels have been prepared. Screening, bibliometric statistics, network construction, qualitative agreement, exploratory forecasting, chart generation and the separate real-time demonstration do not invoke cloud services, remote APIs or external inference. The synthetic end-to-end workflows and tests were executed locally. The original paper's historical analysis environment is not known to be offline. Online collection is a separate optional preparatory step.

## What is implemented

- Local CSV ingestion and optional OpenAlex JSONL/gzip conversion, explicit record provenance, SHA-256 input manifest.
- DOI normalization, exact title/year fallback reconciliation, duplicate ambiguity and conflicting-review detection.
- Year/document type/peer-review/full-text/relevance screening with auditable exclusion or pending reasons.
- Descriptive publication trends, mean authors, journal impact, country/institution collaboration, sectors, research methods, themes, tools, data sources.
- Keyword co-occurrence, coauthor, institution, country and cited-reference co-occurrence network exports.
- Connected graph components and keyword growth by year; full counting with explicit denominators.
- High-citation shortlist for manual coding, coder agreement and consensus flags, triangulation of metadata and qualitative coding.
- Optional exploratory annual publication count model using chronological held-out years and a naive comparison.
- Local SQLite event-time aggregation demonstration of stream analytics (separate synthetic extension).
- Offline tests, plots, template files, codebook and evidence map.

## Dataset: research literature, not patient or transaction training data

Paper §3 and Figure 2 describe literature collected from Scopus, Web of Science, IEEE Xplore, SpringerLink and ScienceDirect, 2013–2024. Initial retrieval: **3,284**, screened bibliometric corpus: **1,136**, high-impact qualitative sample: **60**. The exact exported article identifiers and qualitative annotations were not distributed with the supplied PDF. No original machine-learning training/test dataset or neural architecture is present; this is a mixed-method literature analysis. Do not fabricate records or equate a synthetic demo with the study's corpus.

| Source | Link | Purpose |
|---|---|---|
| Scopus | https://www.scopus.com/ | Paper-reported bibliographic metadata |
| Web of Science | https://www.webofscience.com/ | Paper-reported citation records |
| IEEE Xplore | https://ieeexplore.ieee.org/ | Paper-reported technology literature |
| SpringerLink | https://link.springer.com/ | Paper-reported research literature |
| ScienceDirect | https://www.sciencedirect.com/ | Paper-reported research literature |
| OpenAlex | https://openalex.org/ | Optional independent open-metadata comparison |
| Crossref | https://www.crossref.org/documentation/retrieve-metadata/rest-api/ | Optional bibliographic metadata preparation |

Original tools reported: VOSviewer and R bibliometrix for bibliometric work and NVivo for qualitative coding. The new Python implementation does not claim algorithmic equivalence to those programs. [Bibliometrix export documentation](https://www.bibliometrix.org/vignettes/Data-Importing-and-Converting.html), [OpenAlex local snapshot](https://help.openalex.org/access/snapshot/), and [OpenAlex work attributes](https://help.openalex.org/data/works/attributes/) describe source-specific metadata. For the OpenAlex extension, obtain a limited local JSONL subset, not the multi-terabyte global dataset. For proprietary databases, obey subscription and redistribution rules and check permissions.

### Input schema

| Fields | Meaning |
|---|---|
| record_id, source | Stable source-prefixed unique record ID and provenance |
| title, year, doi, journal, doc_type | Bibliographic metadata, DOI optional, journal article eligibility |
| peer_reviewed, full_text, relevant | Human-reviewed yes/no/unknown; unknown stays pending |
| citations | Nonnegative known snapshot count; blank is missing |
| authors, institutions, countries | Semicolon-separated stable identifiers or consistent labels |
| keywords, references | Semicolon-separated keywords and cited work identifiers |
| sector, method, theme, data_source | Controlled manual primary codes |
| tools | Semicolon-separated software/technology labels |

Use data/records_template.csv; see [codebook](docs/CODEBOOK.md) and [data notes](data/README.md). Novel query patterns, conversion mapping, aliases and screening criteria must be logged. Use honest missingness rather than imputing verification. Citation data must have a documented retrieval date. Metadata scopes and counting rules may differ across databases and time.

## Research architecture

Paper design: corpus building → bibliometric analysis → qualitative thematic synthesis and triangulation (not a deep neural architecture). The following diagram describes the companion's executable workflow.

```mermaid
flowchart TD
 A[Authorized local metadata exports] --> B[Canonical input schema]
 B --> C[DOI and title-year reconciliation]
 C --> D[Human-reviewed eligibility screening]
 D --> E[Included bibliometric corpus]
 D --> F[Pending and excluded audit]
 E --> G[Publication, journal, sector and methodology summaries]
 E --> H[Keyword and collaboration networks]
 E --> I[High-citation candidate selection]
 I --> J[Independent manual coding]
 J --> K[Paired agreement and consensus]
 G --> L[Triangulation and local artifacts]
 H --> L
 K --> L
 G --> M[Optional chronological trend model]
```

### Methods and assumptions

1. Record matching: normalized DOI first, exact normalized title/year fallback only when identity is unambiguous. Differing DOIs not merged, ambiguous DOI-less rows flagged. Duplicate fields with conflicting known review/coding decisions raise errors. Select a deterministic representative with complementary nonconflicting manual labels, never sum database citation counts.
2. Screen by period, journal research type and three documented eligibility flags. No automated guess of peer review. The original paper mentions full-text availability; pending items are excluded from included corpus.
3. Article counts: each included record counted once for primary labels. For multi-valued keywords, tools, authors, countries and institutions, full counting applies; sums may exceed article count. Collaboration denominator is records with known fields. Empirical data-source breakdown uses explicitly known/applicable source codes; the paper's exact empirical denominator is unknown.
4. Networks: each paper contributes one unweighted occurrence to each unique term/author pair. Raw co-occurrence weight w, cosine w/sqrt(f_i*f_j) and association strength w/(f_i*f_j). Minimum edge count defaults to 2. Connected components of retained edges are graph components, not automatically named latent themes. Co-citation-style links require actual cited-reference IDs; missing reference lists produce empty outputs, not zeros as evidence.
5. Qualitative shortlist: top known citation counts, tie by record ID, up to 60, for actual human review. The paper used citedness, journal impact and relevance/disproportionate selection; exact weights unknown. Our shortlist is explicitly an alternative. Reviewers use real full texts and record objective, method, sources, theory, field, reported results and evidence location. Cohen's kappa = (p_o-p_e)/(1-p_e) for paired known labels; unresolved classifications flagged rather than silently adjudicated. Concordance with metadata is recorded.
6. Optional trend model: ordinary least squares on log(1+annual count), held out last two complete chronological years, compare MAE against constant last-training-year count, refit all complete years and forecast three years only as exploratory extension. No use of future years in held-out evaluation. Set last complete year explicitly after checking source completeness; empty year counts may be missing coverage, not true zero. No trend estimate is guaranteed, no uncertainty interval supplied. The original study did thematic forecasting, not this particular regression.
7. Optional real-time extension: synthetic events from three illustrative sectors, SQLite event ID deduplication, event-time 60-second buckets, average-value alert threshold 70, parameterized queries, local persistence. Supports idempotent replay and out-of-order events. No Kafka/Flink deployment, throughput or latency benchmark, or real alerts. Paper discusses cloud tools (AWS, Azure, GCP), Kafka, Flink, Airflow, Kubernetes, edge, XAI, federated and quantum analytics; it does not implement them. This small demo illustrates the underlying event aggregation concept.

## Paper-reported research findings

Reported by article, not generated by the companion.

| Sector (Fig. 5) | Share |
|---|---:|
| Healthcare | 24.7% |
| Finance | 21.1% |
| Retail | 14.3% |
| Manufacturing | 10.2% |
| Logistics | 9.8% |
| Government/public | 7.6% |
| Other | 12.3% |

| Research methodology (Fig. 3) | Share |
|---|---:|
| Machine learning | 33.5% |
| Traditional statistics | 21.3% |
| Hybrid | 18.9% |
| Case study | 12.4% |
| Simulation | 8.6% |
| Experimental | 5.3% |

| Empirical data source | Share |
|---|---:|
| Secondary | 54.2% |
| Proprietary/enterprise | 31.7% |
| Streaming/sensor | 9.4% |
| Synthetic | 4.7% |

The article reports 46 publications in 2013 and 212 in 2023; 17.8% CAGR over 2013–2024 (full 2024 count not provided, cannot independently verify). From only 2013/2023 endpoints, 10-year CAGR is 16.51%. Keep those periods distinct. It also reports 32.6% data-driven decisions, 28.4% predictive analytics, 15.2% real-time IS and 23.8% other. Multi-institution collaboration 41.8%, cross-country 17.6%; Python 34.2%, R 29.6%, MATLAB 10.7%, explicit cloud 17.5%. XAI counts 3 in 2013–2017 vs 49 in 2018–2023, and 26 federated learning mentions since 2022. They are coarsely aggregated observations, not a full time series. Check [paper evidence map](docs/PAPER_EVIDENCE.md) and configs/paper-reported.json for the separately stored ledger.

## Offline installation and commands

Python 3.10–3.12 recommended. Matplotlib is the sole non-standard-library runtime dependency. Create approved wheelhouse on a compatible connected machine, then copy to offline computer. No runtime source downloads.

```bash
# Connected dependency preparation only
python -m pip download -r requirements.txt -d wheelhouse
# Offline installation
python -m venv .venv
source .venv/bin/activate
# Windows alternative: .venv\Scripts\activate
python -m pip install --no-index --find-links=wheelhouse -r requirements.txt
python -m unittest discover -s tests -v
# No original data required; every row invented for testing
python -m bdais.run analyze --synthetic --output runs/synthetic --last-complete-year 2024
python -m bdais.run stream-demo --output runs/stream-demo
# Optional independent local OpenAlex JSONL conversion; rows remain pending review
python -m bdais.run convert-openalex --jsonl data/local_subset.jsonl.gz --output data/openalex_pending.csv
# After actual review, export canonical CSV. Provide retrieval snapshot date.
python -m bdais.run analyze --csv data/reviewed_records.csv --citation-as-of YYYY-MM-DD --output runs/local
# After actual reviewer coding of canonical shortlist (rerun with new output directory)
python -m bdais.run analyze --csv data/reviewed_records.csv --citation-as-of YYYY-MM-DD --coded data/coded.csv --output runs/local-coded
# Add --last-complete-year 2023 only if coverage through 2023 is verified.
```

For a reproducible run retain exact source exports privately, hashes, search/collection dates, screening/coding decisions and versions. Output directories must not already exist. Review duplicate and pending statuses first. An all-pending converted corpus intentionally generates screening-only artifacts; do not bypass human verification.

## Outputs

| Output | Purpose |
|---|---|
| manifest.json, dedup_audit.csv, screen_audit.csv | provenance, counts, screening audit |
| included_local.csv, qualitative_candidates.csv | local-only included and reviewer shortlist records |
| annual.csv, cagr.json, collaboration.json | longitudinal and collaboration measures |
| *_counts.csv, journal_impact.csv, source_denominator.json | article distributions with known citation/source denominators |
| *_nodes.csv, *_edges.csv, keyword_components.csv | transparent graph tables |
| keyword_trends.csv, sector_method.csv | temporal keyword distribution, cross-sector methods |
| overview.png, keyword_network.png | locally generated charts |
| coder_agreement.csv, coding_consensus.csv, triangulation.csv | conditional on actual codes supplied |
| exploratory_forecast.json | optional count model, time holdout and naive MAE |
| event_windows.csv, local_events.sqlite | separate synthetic real-time illustration |
| complete.json | actual completed or screening-only status |

## Verified execution and limitations

Preparation ran 14 unit/integration tests; an independent re-run found one real Windows bug (SQLite handle never closed), now fixed, giving 15 passing tests and 93% measured branch coverage (see docs/VERIFICATION.md). The original preparation run had synthetic bibliometric workflow (185 input, 180 unique, 147 included, 60 shortlisted) and local synthetic event demo. No original corpus, qualitative annotations, VOSviewer project, bibliometrix script or citation snapshot provided. No paper results independently reproduced. No ML training was required in the original study. Coverage percentage not measured. See docs/VERIFICATION.md.

Potential limits: exact original search and corpus unknown; duplicate title heuristics, author-name ambiguities, absent affiliation/citation/keyword metadata, time-window completeness, source and language bias, citation-age bias, human coding reliability, nested/cross-disciplinary study categories, restricted proprietary data, no causal design, no external validity of synthetic scenarios. Study conclusions concern research patterns, not measured economic benefits or production-scale systems. Future work can extend to audited identity resolution, original licensed exports, standardized maturity assessment, temporal and cross-region study, full-text coding and validated scalable streaming benchmark.

## Citation and responsible publication

Cite the article using CITATION.cff and acknowledge data providers. Preserve all coauthors and clearly state code provenance. The actual software license must be authorized before release. Do not commit raw research metadata, reviewer notes, full text, API keys, SQLite files or run artifacts. This is not an official Trine University project or authenticated original research artifact.
