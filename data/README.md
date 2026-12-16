# Local research data

The paper's exact 1,136-record corpus and 60 coded records were not supplied. Do not fabricate them. Use an authorized metadata export from the named databases or a separately documented OpenAlex subset. Record query, search date, export date, retrieval count, source, version, legal restrictions, metadata coverage and citation snapshot date. Raw exports and full-text PDFs remain local; the two header-only templates are safe to share. Do not publish licensed metadata, coder notes or copyrighted full text without permission.

## Canonical records template

Use records_template.csv. Source-prefixed unique record_id required (e.g. SCOPUS-123). Fields: source, title, year, normalized DOI (blank unavailable), journal, doc_type (journal_article qualifies), peer_reviewed/full_text/relevant (yes/no/unknown), citations (nonnegative count, blank unknown), semicolon-delimited authors/institutions/countries/keywords/references/tools, and sector/method/theme/data_source codes. Optional codes default unknown. Use stable author/institution IDs when available, not only names. Citation counts are from a stated snapshot; avoid adding cross-database counts. Use consistent country codes. Do not treat indexing, open access or abstract presence as evidence of peer review/full-text access/relevance.

Eligibility fields require real human review; unknown stays pending. Different DOI with same normalized title/year stays separate; ambiguous DOI-less records need adjudication. Conflicting screening/coding fields in duplicate groups fail closed. Inspect duplicate audit before interpretation. DOI/title-year deduplication is not a comprehensive fuzzy identity resolution system.

## Coding template

Use qualitative_candidates.csv to select and document a high-impact sample; use coding_template.csv for two or more actual reviewers. record_id must match canonical shortlist; coder identifies actual reviewer (pseudonymous IDs acceptable). Sector/method/theme/data_source use same codes as corpus. Add objective, theoretical basis, reported results and evidence location (page/section). No invented evidence; actual readers review full text. Paired agreement flags unresolved codes; retain adjudication history. The paper's CC BY 4.0 article license does not license subscription metadata, full texts or newly written code.
