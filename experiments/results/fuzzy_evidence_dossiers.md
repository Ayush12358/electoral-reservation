# Fuzzy-link evidence dossiers (440 links) — human adjudication pack

## Reviewer instructions (read first)

- **No decisions have been made.** This pack contains evidence only. No agent accepted or rejected any link, and no `decision` column is filled here.
- **Write decisions only in `entity_resolution_adjudication_template.csv`** (`decision`, `evidence_reference`, `reviewer`, `reviewed_at_utc`, `notes`). Do not edit this dossier file, `fuzzy_evidence_all440.csv`, or the prioritized queue when recording a decision.
- **Aim: under 1 minute per link.** Work in rank order (lowest rank first). Detailed dossiers below cover T1–T4 (the 28 women-linked links); T5–T8 are in `fuzzy_evidence_all440.csv` only (counts below).
- **How to decide:** accept only if the parliament row and the MyNeta affidavit row are the same person contesting the same election (same YEAR and constituency). Name variants are usually spelling / spacing / transliteration differences (honorifics such as SHRI/SMTI/DR are already stripped by `clean_key`); party variants are usually abbreviations or aliases. Reject if the names point to different people, if the party/constituency/year do not line up, or if you cannot tell — and say which in `notes`.
- **Scores are aids, not verdicts.** `match_score`/`name_score`/`party_score` and `review_priority` (P1–P4) come from the fuzzy-matching queue; a high score does not decide the link. `WINNER`/`CAPABILITY`/`LARGE_CAP` record what is at stake if the link is accepted (female/winner/large-|CAPABILITY| links can move results), not evidence that the rows are the same person.
- **`exact_fail_reason`** says why the clean-key exact merge (`experiments/electoral_pipeline.py:exact_merge`, keys NAME_CLEAN=CANDIDATE_CLEAN, PC_CLEAN=CONSTITUENCY_CLEAN, PARTY_CLEAN (both sides), YEAR) failed: `name_variant` (cleaned names differ, cleaned parties equal), `party_variant` (cleaned parties differ, cleaned names equal), or `both`. All 440 links share YEAR and cleaned constituency, so only these three cases occur.
- **Field notes:** parliament-side fields (`SEX`, `AGE`, `VOTES`, `VOTE_SHARE`, …) come from `merge_audit_exact.csv` via `PARL_ROW_ID`. MyNeta-side fields use the actual `load_myneta()` column names (`Education`, `Total Assets`, `Total Liabilities`, `Criminal Cases`, plus derived `EDU_NUM`, `LOG_ASSETS`, `HAS_CRIMINAL`). **MyNeta has no age column** — `AGE` in this pack is the parliament-side age.

## Coverage

| Tier | Meaning | Links | Dossier detail |
|---|---|---|---|
| T1 | female + winner + large \|CAPABILITY\| | 2 | below |
| T2 | female + winner + small \|CAPABILITY\| | 1 | below |
| T3 | female + non-winner + large \|CAPABILITY\| | 6 | below |
| T4 | female + non-winner + small \|CAPABILITY\| | 19 | below |
| T5 | male + winner + large \|CAPABILITY\| | 14 | CSV only |
| T6 | male + winner + small \|CAPABILITY\| | 24 | CSV only |
| T7 | male + non-winner + large \|CAPABILITY\| | 45 | CSV only |
| T8 | male + non-winner + small \|CAPABILITY\| | 329 | CSV only |

T5–T8 total **412 links** appear only in `fuzzy_evidence_all440.csv` (one row per link, rank order). T1–T4 total **28 women-linked links** get detailed blocks below.

Exact-fail reasons across all 440 links: `name_variant` = 403, `party_variant` = 37, `both` = 0.

## Detailed dossiers — T1–T4 (28 women-linked links)

### Rank 1 — Tier T1 — review_id 25 (2004, SASARAM)

One-line evidence: rank 1 T1 review_id=25 2004 SASARAM: parliament 'MIRA KUMAR' (INC) vs MyNeta 'MEIRA KUMAR' (INC); match=0.9571 name=0.9524 party=1.0000; exact_fail=name_variant; priority=P3; FEMALE=1 WINNER=1 CAPABILITY=24.46pp LARGE_CAP=1

Stakes context (not evidence of identity): woman (SEX=F), winner in this constituency-year, large |CAPABILITY| (>= 10 pp) (CAPABILITY 24.46 pp, LARGE_CAP=1). Exact clean-key merge failed because: `name_variant` (name cleaned: 'MIRA KUMAR' vs 'MEIRA KUMAR'; party cleaned: 'INC' vs 'INC'; constituency cleaned: 'SASARAM' vs 'SASARAM').

| Field | Parliament (merge_audit_exact.csv) | MyNeta (load_myneta row) |
|---|---|---|
| Name (raw) | MIRA KUMAR | MEIRA KUMAR |
| Party (raw) | INC | INC |
| Name (clean_key) | MIRA KUMAR | MEIRA KUMAR |
| Party (clean_key) | INC | INC |
| Constituency | SASARAM (clean: SASARAM) | Sasaram (clean: SASARAM) |
| Year | 2004 | 2004 |
| Sex / Female | SEX=F, FEMALE=1 | — (not in MyNeta) |
| Age | 57.0 | — (MyNeta has no age column) |
| State / Category | BIHAR / SC | — |
| Votes / vote share | 416673 / 59.76% (total votes 697268) | — |
| Winner | WINNER=1 | — |
| Coalition | UPA | — |
| Capability context | CAPABILITY=24.46 pp, EXPECTED_VOTE_SHARE=35.30%, LARGE_CAP=1 | — |
| Education | — | Post Graduate (EDU_NUM=4.0) |
| Assets | — | Total Assets=28956730, Total Liabilities=3600000, LOG_ASSETS=17.1813 |
| Criminal cases | — | Criminal Cases=0, HAS_CRIMINAL=0 |
| Affidavit trace | — | Sno=1719, ID=826 |
| Match scores | match_score=0.9571, name_score=0.9524, party_score=1.0000, review_priority=P3 | exact_fail_reason=`name_variant` |

### Rank 2 — Tier T1 — review_id 2 (2004, AKBARPUR)

One-line evidence: rank 2 T1 review_id=2 2004 AKBARPUR: parliament 'MAYA WATI' (BSP) vs MyNeta 'MAYAWATI' (BSP); match=0.9471 name=0.9412 party=1.0000; exact_fail=name_variant; priority=P4; FEMALE=1 WINNER=1 CAPABILITY=19.69pp LARGE_CAP=1

Stakes context (not evidence of identity): woman (SEX=F), winner in this constituency-year, large |CAPABILITY| (>= 10 pp) (CAPABILITY 19.69 pp, LARGE_CAP=1). Exact clean-key merge failed because: `name_variant` (name cleaned: 'MAYA WATI' vs 'MAYAWATI'; party cleaned: 'BSP' vs 'BSP'; constituency cleaned: 'AKBARPUR' vs 'AKBARPUR').

| Field | Parliament (merge_audit_exact.csv) | MyNeta (load_myneta row) |
|---|---|---|
| Name (raw) | MAYA WATI | MAYAWATI |
| Party (raw) | BSP | BSP |
| Name (clean_key) | MAYA WATI | MAYAWATI |
| Party (clean_key) | BSP | BSP |
| Constituency | AKBARPUR (clean: AKBARPUR) | Akbarpur (clean: AKBARPUR) |
| Year | 2004 | 2004 |
| Sex / Female | SEX=F, FEMALE=1 | — (not in MyNeta) |
| Age | 48.0 | — (MyNeta has no age column) |
| State / Category | UTTAR PRADESH / SC | — |
| Votes / vote share | 325019 / 43.83% (total votes 741572) | — |
| Winner | WINNER=1 | — |
| Coalition | — (missing) | — |
| Capability context | CAPABILITY=19.69 pp, EXPECTED_VOTE_SHARE=24.14%, LARGE_CAP=1 | — |
| Education | — | Graduate Professional (EDU_NUM=3.5) |
| Assets | — | Total Assets=113544000, Total Liabilities=0, LOG_ASSETS=18.5477 |
| Criminal cases | — | Criminal Cases=1, HAS_CRIMINAL=1 |
| Affidavit trace | — | Sno=1700, ID=3905 |
| Match scores | match_score=0.9471, name_score=0.9412, party_score=1.0000, review_priority=P4 | exact_fail_reason=`name_variant` |

### Rank 3 — Tier T2 — review_id 24 (2004, SAHARSA)

One-line evidence: rank 3 T2 review_id=24 2004 SAHARSA: parliament 'RANJEET RANJAN' (LJP) vs MyNeta 'RANJEET RANJAN' (LJNSP); match=0.9750 name=1.0000 party=0.7500; exact_fail=party_variant; priority=P2; FEMALE=1 WINNER=1 CAPABILITY=6.80pp LARGE_CAP=0

Stakes context (not evidence of identity): woman (SEX=F), winner in this constituency-year, small |CAPABILITY| (< 10 pp) (CAPABILITY 6.80 pp, LARGE_CAP=0). Exact clean-key merge failed because: `party_variant` (name cleaned: 'RANJEET RANJAN' vs 'RANJEET RANJAN'; party cleaned: 'LJP' vs 'LJNSP'; constituency cleaned: 'SAHARSA' vs 'SAHARSA').

| Field | Parliament (merge_audit_exact.csv) | MyNeta (load_myneta row) |
|---|---|---|
| Name (raw) | RANJEET RANJAN | RANJEET RANJAN |
| Party (raw) | LJP | LJNSP |
| Name (clean_key) | RANJEET RANJAN | RANJEET RANJAN |
| Party (clean_key) | LJP | LJNSP |
| Constituency | SAHARSA (clean: SAHARSA) | Saharsa (clean: SAHARSA) |
| Year | 2004 | 2004 |
| Sex / Female | SEX=F, FEMALE=1 | — (not in MyNeta) |
| Age | 31.0 | — (MyNeta has no age column) |
| State / Category | BIHAR / GEN | — |
| Votes / vote share | 350426 / 47.47% (total votes 738280) | — |
| Winner | WINNER=1 | — |
| Coalition | — (missing) | — |
| Capability context | CAPABILITY=6.80 pp, EXPECTED_VOTE_SHARE=40.66%, LARGE_CAP=0 | — |
| Education | — | 12th Pass (EDU_NUM=2.0) |
| Assets | — | Total Assets=2549000, Total Liabilities=0, LOG_ASSETS=14.7512 |
| Criminal cases | — | Criminal Cases=0, HAS_CRIMINAL=0 |
| Affidavit trace | — | Sno=2472, ID=803 |
| Match scores | match_score=0.9750, name_score=1.0000, party_score=0.7500, review_priority=P2 | exact_fail_reason=`party_variant` |

### Rank 4 — Tier T3 — review_id 284 (2009, MACHILIPATNAM)

One-line evidence: rank 4 T3 review_id=284 2009 MACHILIPATNAM: parliament 'BHOGADI RAMA DEVI' (BJP) vs MyNeta 'Bhogadi Ramadevi' (BJP); match=0.9727 name=0.9697 party=1.0000; exact_fail=name_variant; priority=P2; FEMALE=1 WINNER=0 CAPABILITY=-36.34pp LARGE_CAP=1

Stakes context (not evidence of identity): woman (SEX=F), non-winner, large |CAPABILITY| (>= 10 pp) (CAPABILITY -36.34 pp, LARGE_CAP=1). Exact clean-key merge failed because: `name_variant` (name cleaned: 'BHOGADI RAMA DEVI' vs 'BHOGADI RAMADEVI'; party cleaned: 'BJP' vs 'BJP'; constituency cleaned: 'MACHILIPATNAM' vs 'MACHILIPATNAM').

| Field | Parliament (merge_audit_exact.csv) | MyNeta (load_myneta row) |
|---|---|---|
| Name (raw) | BHOGADI RAMA DEVI | Bhogadi Ramadevi |
| Party (raw) | BJP | BJP |
| Name (clean_key) | BHOGADI RAMA DEVI | BHOGADI RAMADEVI |
| Party (clean_key) | BJP | BJP |
| Constituency | MACHILIPATNAM (clean: MACHILIPATNAM) | Machilipatnam (clean: MACHILIPATNAM) |
| Year | 2009 | 2009 |
| Sex / Female | SEX=F, FEMALE=1 | — (not in MyNeta) |
| Age | 56.0 | — (MyNeta has no age column) |
| State / Category | ANDHRA PRADESH / GEN | — |
| Votes / vote share | 10721 / 1.03% (total votes 1045905) | — |
| Winner | WINNER=0 | — |
| Coalition | NDA | — |
| Capability context | CAPABILITY=-36.34 pp, EXPECTED_VOTE_SHARE=37.37%, LARGE_CAP=1 | — |
| Education | — | Not Given (EDU_NUM=— (missing)) |
| Assets | — | Total Assets=1986000, Total Liabilities=70000, LOG_ASSETS=14.5016 |
| Criminal cases | — | Criminal Cases=0, HAS_CRIMINAL=0 |
| Affidavit trace | — | Sno=1104, ID=2484 |
| Match scores | match_score=0.9727, name_score=0.9697, party_score=1.0000, review_priority=P2 | exact_fail_reason=`name_variant` |

### Rank 5 — Tier T3 — review_id 117 (2009, BOLANGIR)

One-line evidence: rank 5 T3 review_id=117 2009 BOLANGIR: parliament 'SANGEETA KUMARI SINGH DEO' (BJP) vs MyNeta 'SANGEETA KUMARI SINGDEO' (BJP); match=0.9625 name=0.9583 party=1.0000; exact_fail=name_variant; priority=P3; FEMALE=1 WINNER=0 CAPABILITY=-25.39pp LARGE_CAP=1

Stakes context (not evidence of identity): woman (SEX=F), non-winner, large |CAPABILITY| (>= 10 pp) (CAPABILITY -25.39 pp, LARGE_CAP=1). Exact clean-key merge failed because: `name_variant` (name cleaned: 'SANGEETA KUMARI SINGH DEO' vs 'SANGEETA KUMARI SINGDEO'; party cleaned: 'BJP' vs 'BJP'; constituency cleaned: 'BOLANGIR' vs 'BOLANGIR').

| Field | Parliament (merge_audit_exact.csv) | MyNeta (load_myneta row) |
|---|---|---|
| Name (raw) | SANGEETA KUMARI SINGH DEO | SANGEETA KUMARI SINGDEO |
| Party (raw) | BJP | BJP |
| Name (clean_key) | SANGEETA KUMARI SINGH DEO | SANGEETA KUMARI SINGDEO |
| Party (clean_key) | BJP | BJP |
| Constituency | BOLANGIR (clean: BOLANGIR) | Bolangir (clean: BOLANGIR) |
| Year | 2009 | 2009 |
| Sex / Female | SEX=F, FEMALE=1 | — (not in MyNeta) |
| Age | 47.0 | — (MyNeta has no age column) |
| State / Category | ODISHA / GEN | — |
| Votes / vote share | 191739 / 18.95% (total votes 1012022) | — |
| Winner | WINNER=0 | — |
| Coalition | NDA | — |
| Capability context | CAPABILITY=-25.39 pp, EXPECTED_VOTE_SHARE=44.33%, LARGE_CAP=1 | — |
| Education | — | Graduate (EDU_NUM=3.0) |
| Assets | — | Total Assets=45688804, Total Liabilities=4925000, LOG_ASSETS=17.6374 |
| Criminal cases | — | Criminal Cases=3, HAS_CRIMINAL=1 |
| Affidavit trace | — | Sno=6026, ID=296 |
| Match scores | match_score=0.9625, name_score=0.9583, party_score=1.0000, review_priority=P3 | exact_fail_reason=`name_variant` |

### Rank 6 — Tier T3 — review_id 411 (2009, SIWAN)

One-line evidence: rank 6 T3 review_id=411 2009 SIWAN: parliament 'HENA SHAHAB' (RJD) vs MyNeta 'HenaShahab' (RJD); match=0.9571 name=0.9524 party=1.0000; exact_fail=name_variant; priority=P3; FEMALE=1 WINNER=0 CAPABILITY=-22.89pp LARGE_CAP=1

Stakes context (not evidence of identity): woman (SEX=F), non-winner, large |CAPABILITY| (>= 10 pp) (CAPABILITY -22.89 pp, LARGE_CAP=1). Exact clean-key merge failed because: `name_variant` (name cleaned: 'HENA SHAHAB' vs 'HENASHAHAB'; party cleaned: 'RJD' vs 'RJD'; constituency cleaned: 'SIWAN' vs 'SIWAN').

| Field | Parliament (merge_audit_exact.csv) | MyNeta (load_myneta row) |
|---|---|---|
| Name (raw) | HENA SHAHAB | HenaShahab |
| Party (raw) | RJD | RJD |
| Name (clean_key) | HENA SHAHAB | HENASHAHAB |
| Party (clean_key) | RJD | RJD |
| Constituency | SIWAN (clean: SIWAN) | Siwan (clean: SIWAN) |
| Year | 2009 | 2009 |
| Sex / Female | SEX=F, FEMALE=1 | — (not in MyNeta) |
| Age | 36.0 | — (MyNeta has no age column) |
| State / Category | BIHAR / GEN | — |
| Votes / vote share | 172764 / 26.91% (total votes 641910) | — |
| Winner | WINNER=0 | — |
| Coalition | Fourth Front | — |
| Capability context | CAPABILITY=-22.89 pp, EXPECTED_VOTE_SHARE=49.80%, LARGE_CAP=1 | — |
| Education | — | Graduate (EDU_NUM=3.0) |
| Assets | — | Total Assets=20219931, Total Liabilities=293000, LOG_ASSETS=16.8222 |
| Criminal cases | — | Criminal Cases=1, HAS_CRIMINAL=1 |
| Affidavit trace | — | Sno=2473, ID=885 |
| Match scores | match_score=0.9571, name_score=0.9524, party_score=1.0000, review_priority=P3 | exact_fail_reason=`name_variant` |

### Rank 7 — Tier T3 — review_id 221 (2009, JAMSHEDPUR)

One-line evidence: rank 7 T3 review_id=221 2009 JAMSHEDPUR: parliament 'SUMAN MAHATO' (JMM) vs MyNeta 'SUMAN MAHTO' (JMM); match=0.9609 name=0.9565 party=1.0000; exact_fail=name_variant; priority=P3; FEMALE=1 WINNER=0 CAPABILITY=-22.66pp LARGE_CAP=1

Stakes context (not evidence of identity): woman (SEX=F), non-winner, large |CAPABILITY| (>= 10 pp) (CAPABILITY -22.66 pp, LARGE_CAP=1). Exact clean-key merge failed because: `name_variant` (name cleaned: 'SUMAN MAHATO' vs 'SUMAN MAHTO'; party cleaned: 'JMM' vs 'JMM'; constituency cleaned: 'JAMSHEDPUR' vs 'JAMSHEDPUR').

| Field | Parliament (merge_audit_exact.csv) | MyNeta (load_myneta row) |
|---|---|---|
| Name (raw) | SUMAN MAHATO | SUMAN MAHTO |
| Party (raw) | JMM | JMM |
| Name (clean_key) | SUMAN MAHATO | SUMAN MAHTO |
| Party (clean_key) | JMM | JMM |
| Constituency | JAMSHEDPUR (clean: JAMSHEDPUR) | Jamshedpur (clean: JAMSHEDPUR) |
| Year | 2009 | 2009 |
| Sex / Female | SEX=F, FEMALE=1 | — (not in MyNeta) |
| Age | 44.0 | — (MyNeta has no age column) |
| State / Category | JHARKHAND / GEN | — |
| Votes / vote share | 199957 / 28.34% (total votes 705568) | — |
| Winner | WINNER=0 | — |
| Coalition | UPA | — |
| Capability context | CAPABILITY=-22.66 pp, EXPECTED_VOTE_SHARE=51.00%, LARGE_CAP=1 | — |
| Education | — | 12th Pass (EDU_NUM=2.0) |
| Assets | — | Total Assets=4973320, Total Liabilities=111414, LOG_ASSETS=15.4196 |
| Criminal cases | — | Criminal Cases=3, HAS_CRIMINAL=1 |
| Affidavit trace | — | Sno=6875, ID=4292 |
| Match scores | match_score=0.9609, name_score=0.9565, party_score=1.0000, review_priority=P3 | exact_fail_reason=`name_variant` |

### Rank 8 — Tier T3 — review_id 165 (2009, FATEHPUR SIKRI)

One-line evidence: rank 8 T3 review_id=165 2009 FATEHPUR SIKRI: parliament 'SEEMA UPADHYAY' (BSP) vs MyNeta 'SEEMA UPADHAYAY' (BSP); match=0.9690 name=0.9655 party=1.0000; exact_fail=name_variant; priority=P3; FEMALE=1 WINNER=0 CAPABILITY=-17.19pp LARGE_CAP=1

Stakes context (not evidence of identity): woman (SEX=F), non-winner, large |CAPABILITY| (>= 10 pp) (CAPABILITY -17.19 pp, LARGE_CAP=1). Exact clean-key merge failed because: `name_variant` (name cleaned: 'SEEMA UPADHYAY' vs 'SEEMA UPADHAYAY'; party cleaned: 'BSP' vs 'BSP'; constituency cleaned: 'FATEHPUR SIKRI' vs 'FATEHPUR SIKRI').

| Field | Parliament (merge_audit_exact.csv) | MyNeta (load_myneta row) |
|---|---|---|
| Name (raw) | SEEMA UPADHYAY | SEEMA UPADHAYAY |
| Party (raw) | BSP | BSP |
| Name (clean_key) | SEEMA UPADHYAY | SEEMA UPADHAYAY |
| Party (clean_key) | BSP | BSP |
| Constituency | FATEHPUR SIKRI (clean: FATEHPUR SIKRI) | Fatehpur Sikri (clean: FATEHPUR SIKRI) |
| Year | 2009 | 2009 |
| Sex / Female | SEX=F, FEMALE=1 | — (not in MyNeta) |
| Age | 44.0 | — (MyNeta has no age column) |
| State / Category | UTTAR PRADESH / GEN | — |
| Votes / vote share | 209466 / 15.09% (total votes 1388287) | — |
| Winner | WINNER=0 | — |
| Coalition | Third Front | — |
| Capability context | CAPABILITY=-17.19 pp, EXPECTED_VOTE_SHARE=32.28%, LARGE_CAP=1 | — |
| Education | — | Graduate (EDU_NUM=3.0) |
| Assets | — | Total Assets=26545096, Total Liabilities=1595708, LOG_ASSETS=17.0944 |
| Criminal cases | — | Criminal Cases=0, HAS_CRIMINAL=0 |
| Affidavit trace | — | Sno=6257, ID=7174 |
| Match scores | match_score=0.9690, name_score=0.9655, party_score=1.0000, review_priority=P3 | exact_fail_reason=`name_variant` |

### Rank 9 — Tier T3 — review_id 319 (2009, NAGAUR)

One-line evidence: rank 9 T3 review_id=319 2009 NAGAUR: parliament 'BINDU CHAUDHARY' (BJP) vs MyNeta 'BINDU CHOUDHARY' (BJP); match=0.9400 name=0.9333 party=1.0000; exact_fail=name_variant; priority=P4; FEMALE=1 WINNER=0 CAPABILITY=-15.87pp LARGE_CAP=1

Stakes context (not evidence of identity): woman (SEX=F), non-winner, large |CAPABILITY| (>= 10 pp) (CAPABILITY -15.87 pp, LARGE_CAP=1). Exact clean-key merge failed because: `name_variant` (name cleaned: 'BINDU CHAUDHARY' vs 'BINDU CHOUDHARY'; party cleaned: 'BJP' vs 'BJP'; constituency cleaned: 'NAGAUR' vs 'NAGAUR').

| Field | Parliament (merge_audit_exact.csv) | MyNeta (load_myneta row) |
|---|---|---|
| Name (raw) | BINDU CHAUDHARY | BINDU CHOUDHARY |
| Party (raw) | BJP | BJP |
| Name (clean_key) | BINDU CHAUDHARY | BINDU CHOUDHARY |
| Party (clean_key) | BJP | BJP |
| Constituency | NAGAUR (clean: NAGAUR) | Nagaur (clean: NAGAUR) |
| Year | 2009 | 2009 |
| Sex / Female | SEX=F, FEMALE=1 | — (not in MyNeta) |
| Age | 45.0 | — (MyNeta has no age column) |
| State / Category | RAJASTHAN / GEN | — |
| Votes / vote share | 178124 / 29.21% (total votes 609879) | — |
| Winner | WINNER=0 | — |
| Coalition | NDA | — |
| Capability context | CAPABILITY=-15.87 pp, EXPECTED_VOTE_SHARE=45.08%, LARGE_CAP=1 | — |
| Education | — | Post Graduate (EDU_NUM=4.0) |
| Assets | — | Total Assets=7420682, Total Liabilities=589076, LOG_ASSETS=15.8198 |
| Criminal cases | — | Criminal Cases=0, HAS_CRIMINAL=0 |
| Affidavit trace | — | Sno=1165, ID=4639 |
| Match scores | match_score=0.9400, name_score=0.9333, party_score=1.0000, review_priority=P4 | exact_fail_reason=`name_variant` |

### Rank 10 — Tier T4 — review_id 385 (2009, SATARA)

One-line evidence: rank 10 T4 review_id=385 2009 SATARA: parliament 'ALANKRITA ABHIJIT AWADE-BICHUKALE' (IND) vs MyNeta 'ALNKRITA ABHIJIT AWADE-BICHUKALE' (IND); match=0.9862 name=0.9846 party=1.0000; exact_fail=name_variant; priority=P1; FEMALE=1 WINNER=0 CAPABILITY=-7.71pp LARGE_CAP=0

Stakes context (not evidence of identity): woman (SEX=F), non-winner, small |CAPABILITY| (< 10 pp) (CAPABILITY -7.71 pp, LARGE_CAP=0). Exact clean-key merge failed because: `name_variant` (name cleaned: 'ALANKRITA ABHIJIT AWADE BICHUKALE' vs 'ALNKRITA ABHIJIT AWADE BICHUKALE'; party cleaned: 'IND' vs 'IND'; constituency cleaned: 'SATARA' vs 'SATARA').

| Field | Parliament (merge_audit_exact.csv) | MyNeta (load_myneta row) |
|---|---|---|
| Name (raw) | ALANKRITA ABHIJIT AWADE-BICHUKALE | ALNKRITA ABHIJIT AWADE-BICHUKALE |
| Party (raw) | IND | IND |
| Name (clean_key) | ALANKRITA ABHIJIT AWADE BICHUKALE | ALNKRITA ABHIJIT AWADE BICHUKALE |
| Party (clean_key) | IND | IND |
| Constituency | SATARA (clean: SATARA) | Satara (clean: SATARA) |
| Year | 2009 | 2009 |
| Sex / Female | SEX=F, FEMALE=1 | — (not in MyNeta) |
| Age | 29.0 | — (MyNeta has no age column) |
| State / Category | MAHARASHTRA / SC | — |
| Votes / vote share | 12662 / 1.55% (total votes 816646) | — |
| Winner | WINNER=0 | — |
| Coalition | — (missing) | — |
| Capability context | CAPABILITY=-7.71 pp, EXPECTED_VOTE_SHARE=9.26%, LARGE_CAP=0 | — |
| Education | — | Post Graduate (EDU_NUM=4.0) |
| Assets | — | Total Assets=25500, Total Liabilities=0, LOG_ASSETS=10.1465 |
| Criminal cases | — | Criminal Cases=0, HAS_CRIMINAL=0 |
| Affidavit trace | — | Sno=297, ID=3781 |
| Match scores | match_score=0.9862, name_score=0.9846, party_score=1.0000, review_priority=P1 | exact_fail_reason=`name_variant` |

### Rank 11 — Tier T4 — review_id 38 (2009, AMRELI)

One-line evidence: rank 11 T4 review_id=38 2009 AMRELI: parliament 'NILABEN VIRJIBHAI THUMMAR' (INC) vs MyNeta 'NILABEN VIRJIBHAI THUMAR' (INC); match=0.9816 name=0.9796 party=1.0000; exact_fail=name_variant; priority=P1; FEMALE=1 WINNER=0 CAPABILITY=-6.29pp LARGE_CAP=0

Stakes context (not evidence of identity): woman (SEX=F), non-winner, small |CAPABILITY| (< 10 pp) (CAPABILITY -6.29 pp, LARGE_CAP=0). Exact clean-key merge failed because: `name_variant` (name cleaned: 'NILABEN VIRJIBHAI THUMMAR' vs 'NILABEN VIRJIBHAI THUMAR'; party cleaned: 'INC' vs 'INC'; constituency cleaned: 'AMRELI' vs 'AMRELI').

| Field | Parliament (merge_audit_exact.csv) | MyNeta (load_myneta row) |
|---|---|---|
| Name (raw) | NILABEN VIRJIBHAI THUMMAR | NILABEN VIRJIBHAI THUMAR |
| Party (raw) | INC | INC |
| Name (clean_key) | NILABEN VIRJIBHAI THUMMAR | NILABEN VIRJIBHAI THUMAR |
| Party (clean_key) | INC | INC |
| Constituency | AMRELI (clean: AMRELI) | Amreli (clean: AMRELI) |
| Year | 2009 | 2009 |
| Sex / Female | SEX=F, FEMALE=1 | — (not in MyNeta) |
| Age | 48.0 | — (MyNeta has no age column) |
| State / Category | GUJARAT / GEN | — |
| Votes / vote share | 210349 / 40.10% (total votes 524621) | — |
| Winner | WINNER=0 | — |
| Coalition | UPA | — |
| Capability context | CAPABILITY=-6.29 pp, EXPECTED_VOTE_SHARE=46.39%, LARGE_CAP=0 | — |
| Education | — | Graduate (EDU_NUM=3.0) |
| Assets | — | Total Assets=12655811, Total Liabilities=38218, LOG_ASSETS=16.3536 |
| Criminal cases | — | Criminal Cases=0, HAS_CRIMINAL=0 |
| Affidavit trace | — | Sno=4506, ID=2586 |
| Match scores | match_score=0.9816, name_score=0.9796, party_score=1.0000, review_priority=P1 | exact_fail_reason=`name_variant` |

### Rank 12 — Tier T4 — review_id 347 (2009, NORTH WEST DELHI)

One-line evidence: rank 12 T4 review_id=347 2009 NORTH WEST DELHI: parliament 'MEERA KANWARIA' (BJP) vs MyNeta 'MEERA KANWARIYA' (BJP); match=0.9690 name=0.9655 party=1.0000; exact_fail=name_variant; priority=P3; FEMALE=1 WINNER=0 CAPABILITY=-5.61pp LARGE_CAP=0

Stakes context (not evidence of identity): woman (SEX=F), non-winner, small |CAPABILITY| (< 10 pp) (CAPABILITY -5.61 pp, LARGE_CAP=0). Exact clean-key merge failed because: `name_variant` (name cleaned: 'MEERA KANWARIA' vs 'MEERA KANWARIYA'; party cleaned: 'BJP' vs 'BJP'; constituency cleaned: 'NORTH WEST DELHI' vs 'NORTH WEST DELHI').

| Field | Parliament (merge_audit_exact.csv) | MyNeta (load_myneta row) |
|---|---|---|
| Name (raw) | MEERA KANWARIA | MEERA KANWARIYA |
| Party (raw) | BJP | BJP |
| Name (clean_key) | MEERA KANWARIA | MEERA KANWARIYA |
| Party (clean_key) | BJP | BJP |
| Constituency | NORTH WEST DELHI (clean: NORTH WEST DELHI) | North West Delhi (clean: NORTH WEST DELHI) |
| Year | 2009 | 2009 |
| Sex / Female | SEX=F, FEMALE=1 | — (not in MyNeta) |
| Age | 59.0 | — (MyNeta has no age column) |
| State / Category | NCT OF DELHI / SC | — |
| Votes / vote share | 302971 / 35.33% (total votes 857543) | — |
| Winner | WINNER=0 | — |
| Coalition | NDA | — |
| Capability context | CAPABILITY=-5.61 pp, EXPECTED_VOTE_SHARE=40.94%, LARGE_CAP=0 | — |
| Education | — | Post Graduate (EDU_NUM=4.0) |
| Assets | — | Total Assets=7304016, Total Liabilities=0, LOG_ASSETS=15.8039 |
| Criminal cases | — | Criminal Cases=3, HAS_CRIMINAL=1 |
| Affidavit trace | — | Sno=3981, ID=7618 |
| Match scores | match_score=0.9690, name_score=0.9655, party_score=1.0000, review_priority=P3 | exact_fail_reason=`name_variant` |

### Rank 13 — Tier T4 — review_id 156 (2009, DHULE)

One-line evidence: rank 13 T4 review_id=156 2009 DHULE: parliament 'KAVAYATRI-SONKANYA SAU. THAKUR RAJANI BHAGWAN' (BBM) vs MyNeta 'KAVAYATRI-SONKANYA THAKUR RAJANI BAGWAN' (BBM); match=0.9458 name=0.9398 party=1.0000; exact_fail=name_variant; priority=P4; FEMALE=1 WINNER=0 CAPABILITY=-3.41pp LARGE_CAP=0

Stakes context (not evidence of identity): woman (SEX=F), non-winner, small |CAPABILITY| (< 10 pp) (CAPABILITY -3.41 pp, LARGE_CAP=0). Exact clean-key merge failed because: `name_variant` (name cleaned: 'KAVAYATRI SONKANYA SAU THAKUR RAJANI BHAGWAN' vs 'KAVAYATRI SONKANYA THAKUR RAJANI BAGWAN'; party cleaned: 'BBM' vs 'BBM'; constituency cleaned: 'DHULE' vs 'DHULE').

| Field | Parliament (merge_audit_exact.csv) | MyNeta (load_myneta row) |
|---|---|---|
| Name (raw) | KAVAYATRI-SONKANYA SAU. THAKUR RAJANI BHAGWAN | KAVAYATRI-SONKANYA THAKUR RAJANI BAGWAN |
| Party (raw) | BBM | BBM |
| Name (clean_key) | KAVAYATRI SONKANYA SAU THAKUR RAJANI BHAGWAN | KAVAYATRI SONKANYA THAKUR RAJANI BAGWAN |
| Party (clean_key) | BBM | BBM |
| Constituency | DHULE (clean: DHULE) | Dhule (clean: DHULE) |
| Year | 2009 | 2009 |
| Sex / Female | SEX=F, FEMALE=1 | — (not in MyNeta) |
| Age | 49.0 | — (MyNeta has no age column) |
| State / Category | MAHARASHTRA / GEN | — |
| Votes / vote share | 1721 / 0.26% (total votes 669906) | — |
| Winner | WINNER=0 | — |
| Coalition | — (missing) | — |
| Capability context | CAPABILITY=-3.41 pp, EXPECTED_VOTE_SHARE=3.67%, LARGE_CAP=0 | — |
| Education | — | Doctorate (EDU_NUM=5.0) |
| Assets | — | Total Assets=2730000, Total Liabilities=31446, LOG_ASSETS=14.8198 |
| Criminal cases | — | Criminal Cases=0, HAS_CRIMINAL=0 |
| Affidavit trace | — | Sno=3172, ID=3447 |
| Match scores | match_score=0.9458, name_score=0.9398, party_score=1.0000, review_priority=P4 | exact_fail_reason=`name_variant` |

### Rank 14 — Tier T4 — review_id 360 (2009, RAIPUR)

One-line evidence: rank 14 T4 review_id=360 2009 RAIPUR: parliament 'VIDHYADEVI SAHU' (BSP) vs MyNeta 'Vidyadevi Sahu' (BSP); match=0.9690 name=0.9655 party=1.0000; exact_fail=name_variant; priority=P3; FEMALE=1 WINNER=0 CAPABILITY=-2.41pp LARGE_CAP=0

Stakes context (not evidence of identity): woman (SEX=F), non-winner, small |CAPABILITY| (< 10 pp) (CAPABILITY -2.41 pp, LARGE_CAP=0). Exact clean-key merge failed because: `name_variant` (name cleaned: 'VIDHYADEVI SAHU' vs 'VIDYADEVI SAHU'; party cleaned: 'BSP' vs 'BSP'; constituency cleaned: 'RAIPUR' vs 'RAIPUR').

| Field | Parliament (merge_audit_exact.csv) | MyNeta (load_myneta row) |
|---|---|---|
| Name (raw) | VIDHYADEVI SAHU | Vidyadevi Sahu |
| Party (raw) | BSP | BSP |
| Name (clean_key) | VIDHYADEVI SAHU | VIDYADEVI SAHU |
| Party (clean_key) | BSP | BSP |
| Constituency | RAIPUR (clean: RAIPUR) | Raipur (clean: RAIPUR) |
| Year | 2009 | 2009 |
| Sex / Female | SEX=F, FEMALE=1 | — (not in MyNeta) |
| Age | 54.0 | — (MyNeta has no age column) |
| State / Category | CHHATTISGARH / GEN | — |
| Votes / vote share | 16853 / 2.27% (total votes 741861) | — |
| Winner | WINNER=0 | — |
| Coalition | Third Front | — |
| Capability context | CAPABILITY=-2.41 pp, EXPECTED_VOTE_SHARE=4.68%, LARGE_CAP=0 | — |
| Education | — | Post Graduate (EDU_NUM=4.0) |
| Assets | — | Total Assets=229901, Total Liabilities=118124, LOG_ASSETS=12.3454 |
| Criminal cases | — | Criminal Cases=0, HAS_CRIMINAL=0 |
| Affidavit trace | — | Sno=7411, ID=127 |
| Match scores | match_score=0.9690, name_score=0.9655, party_score=1.0000, review_priority=P3 | exact_fail_reason=`name_variant` |

### Rank 15 — Tier T4 — review_id 261 (2009, KOPPAL)

One-line evidence: rank 15 T4 review_id=261 2009 KOPPAL: parliament 'GOUSIABEGUM' (IND) vs MyNeta 'GOUSIA BEGUM' (IND); match=0.9609 name=0.9565 party=1.0000; exact_fail=name_variant; priority=P3; FEMALE=1 WINNER=0 CAPABILITY=-2.25pp LARGE_CAP=0

Stakes context (not evidence of identity): woman (SEX=F), non-winner, small |CAPABILITY| (< 10 pp) (CAPABILITY -2.25 pp, LARGE_CAP=0). Exact clean-key merge failed because: `name_variant` (name cleaned: 'GOUSIABEGUM' vs 'GOUSIA BEGUM'; party cleaned: 'IND' vs 'IND'; constituency cleaned: 'KOPPAL' vs 'KOPPAL').

| Field | Parliament (merge_audit_exact.csv) | MyNeta (load_myneta row) |
|---|---|---|
| Name (raw) | GOUSIABEGUM | GOUSIA BEGUM |
| Party (raw) | IND | IND |
| Name (clean_key) | GOUSIABEGUM | GOUSIA BEGUM |
| Party (clean_key) | IND | IND |
| Constituency | KOPPAL (clean: KOPPAL) | Koppal (clean: KOPPAL) |
| Year | 2009 | 2009 |
| Sex / Female | SEX=F, FEMALE=1 | — (not in MyNeta) |
| Age | 31.0 | — (MyNeta has no age column) |
| State / Category | KARNATAKA / GEN | — |
| Votes / vote share | 3005 / 0.40% (total votes 754684) | — |
| Winner | WINNER=0 | — |
| Coalition | — (missing) | — |
| Capability context | CAPABILITY=-2.25 pp, EXPECTED_VOTE_SHARE=2.65%, LARGE_CAP=0 | — |
| Education | — | 10th Pass (EDU_NUM=1.5) |
| Assets | — | Total Assets=75000, Total Liabilities=0, LOG_ASSETS=11.2253 |
| Criminal cases | — | Criminal Cases=0, HAS_CRIMINAL=0 |
| Affidavit trace | — | Sno=2245, ID=7814 |
| Match scores | match_score=0.9609, name_score=0.9565, party_score=1.0000, review_priority=P3 | exact_fail_reason=`name_variant` |

### Rank 16 — Tier T4 — review_id 263 (2009, KORBA)

One-line evidence: rank 16 T4 review_id=263 2009 KORBA: parliament 'VIJAY LAXMI SHARMA' (BSP) vs MyNeta 'Viay Laxmi Sharma' (BSP); match=0.9743 name=0.9714 party=1.0000; exact_fail=name_variant; priority=P2; FEMALE=1 WINNER=0 CAPABILITY=-2.23pp LARGE_CAP=0

Stakes context (not evidence of identity): woman (SEX=F), non-winner, small |CAPABILITY| (< 10 pp) (CAPABILITY -2.23 pp, LARGE_CAP=0). Exact clean-key merge failed because: `name_variant` (name cleaned: 'VIJAY LAXMI SHARMA' vs 'VIAY LAXMI SHARMA'; party cleaned: 'BSP' vs 'BSP'; constituency cleaned: 'KORBA' vs 'KORBA').

| Field | Parliament (merge_audit_exact.csv) | MyNeta (load_myneta row) |
|---|---|---|
| Name (raw) | VIJAY LAXMI SHARMA | Viay Laxmi Sharma |
| Party (raw) | BSP | BSP |
| Name (clean_key) | VIJAY LAXMI SHARMA | VIAY LAXMI SHARMA |
| Party (clean_key) | BSP | BSP |
| Constituency | KORBA (clean: KORBA) | Korba (clean: KORBA) |
| Year | 2009 | 2009 |
| Sex / Female | SEX=F, FEMALE=1 | — (not in MyNeta) |
| Age | 41.0 | — (MyNeta has no age column) |
| State / Category | CHHATTISGARH / GEN | — |
| Votes / vote share | 17865 / 2.40% (total votes 745612) | — |
| Winner | WINNER=0 | — |
| Coalition | Third Front | — |
| Capability context | CAPABILITY=-2.23 pp, EXPECTED_VOTE_SHARE=4.63%, LARGE_CAP=0 | — |
| Education | — | Post Graduate (EDU_NUM=4.0) |
| Assets | — | Total Assets=245900, Total Liabilities=0, LOG_ASSETS=12.4127 |
| Criminal cases | — | Criminal Cases=0, HAS_CRIMINAL=0 |
| Affidavit trace | — | Sno=7404, ID=86 |
| Match scores | match_score=0.9743, name_score=0.9714, party_score=1.0000, review_priority=P2 | exact_fail_reason=`name_variant` |

### Rank 17 — Tier T4 — review_id 429 (2009, UDAIPUR)

One-line evidence: rank 17 T4 review_id=429 2009 UDAIPUR: parliament 'SHAKUNTALA DHANKA' (SP) vs MyNeta 'SHAKUNTLA DHANKA' (SP); match=0.9727 name=0.9697 party=1.0000; exact_fail=name_variant; priority=P2; FEMALE=1 WINNER=0 CAPABILITY=1.86pp LARGE_CAP=0

Stakes context (not evidence of identity): woman (SEX=F), non-winner, small |CAPABILITY| (< 10 pp) (CAPABILITY 1.86 pp, LARGE_CAP=0). Exact clean-key merge failed because: `name_variant` (name cleaned: 'SHAKUNTALA DHANKA' vs 'SHAKUNTLA DHANKA'; party cleaned: 'SP' vs 'SP'; constituency cleaned: 'UDAIPUR' vs 'UDAIPUR').

| Field | Parliament (merge_audit_exact.csv) | MyNeta (load_myneta row) |
|---|---|---|
| Name (raw) | SHAKUNTALA DHANKA | SHAKUNTLA DHANKA |
| Party (raw) | SP | SP |
| Name (clean_key) | SHAKUNTALA DHANKA | SHAKUNTLA DHANKA |
| Party (clean_key) | SP | SP |
| Constituency | UDAIPUR (clean: UDAIPUR) | Udaipur (clean: UDAIPUR) |
| Year | 2009 | 2009 |
| Sex / Female | SEX=F, FEMALE=1 | — (not in MyNeta) |
| Age | 40.0 | — (MyNeta has no age column) |
| State / Category | RAJASTHAN / ST | — |
| Votes / vote share | 20441 / 2.70% (total votes 758240) | — |
| Winner | WINNER=0 | — |
| Coalition | Fourth Front | — |
| Capability context | CAPABILITY=1.86 pp, EXPECTED_VOTE_SHARE=0.84%, LARGE_CAP=0 | — |
| Education | — | 10th Pass (EDU_NUM=1.5) |
| Assets | — | Total Assets=314500, Total Liabilities=0, LOG_ASSETS=12.6587 |
| Criminal cases | — | Criminal Cases=0, HAS_CRIMINAL=0 |
| Affidavit trace | — | Sno=6357, ID=5867 |
| Match scores | match_score=0.9727, name_score=0.9697, party_score=1.0000, review_priority=P2 | exact_fail_reason=`name_variant` |

### Rank 18 — Tier T4 — review_id 63 (2009, BALASORE)

One-line evidence: rank 18 T4 review_id=63 2009 BALASORE: parliament 'SHRADHANJALI PRADHAN' (BSP) vs MyNeta 'Sradhanjali Pradhan' (BSP); match=0.9769 name=0.9744 party=1.0000; exact_fail=name_variant; priority=P2; FEMALE=1 WINNER=0 CAPABILITY=-1.46pp LARGE_CAP=0

Stakes context (not evidence of identity): woman (SEX=F), non-winner, small |CAPABILITY| (< 10 pp) (CAPABILITY -1.46 pp, LARGE_CAP=0). Exact clean-key merge failed because: `name_variant` (name cleaned: 'SHRADHANJALI PRADHAN' vs 'SRADHANJALI PRADHAN'; party cleaned: 'BSP' vs 'BSP'; constituency cleaned: 'BALASORE' vs 'BALASORE').

| Field | Parliament (merge_audit_exact.csv) | MyNeta (load_myneta row) |
|---|---|---|
| Name (raw) | SHRADHANJALI PRADHAN | Sradhanjali Pradhan |
| Party (raw) | BSP | BSP |
| Name (clean_key) | SHRADHANJALI PRADHAN | SRADHANJALI PRADHAN |
| Party (clean_key) | BSP | BSP |
| Constituency | BALASORE (clean: BALASORE) | Balasore (clean: BALASORE) |
| Year | 2009 | 2009 |
| Sex / Female | SEX=F, FEMALE=1 | — (not in MyNeta) |
| Age | 40.0 | — (MyNeta has no age column) |
| State / Category | ODISHA / GEN | — |
| Votes / vote share | 6980 / 0.78% (total votes 892262) | — |
| Winner | WINNER=0 | — |
| Coalition | Third Front | — |
| Capability context | CAPABILITY=-1.46 pp, EXPECTED_VOTE_SHARE=2.24%, LARGE_CAP=0 | — |
| Education | — | Graduate (EDU_NUM=3.0) |
| Assets | — | Total Assets=1041723, Total Liabilities=0, LOG_ASSETS=13.8564 |
| Criminal cases | — | Criminal Cases=2, HAS_CRIMINAL=1 |
| Affidavit trace | — | Sno=6715, ID=2282 |
| Match scores | match_score=0.9769, name_score=0.9744, party_score=1.0000, review_priority=P2 | exact_fail_reason=`name_variant` |

### Rank 19 — Tier T4 — review_id 29 (2009, ANDAMAN & NICOBAR ISLANDS)

One-line evidence: rank 19 T4 review_id=29 2009 ANDAMAN & NICOBAR ISLANDS: parliament 'SMTI. R. S. UMA BHARATTHY' (NCP) vs MyNeta 'Smti. R. S. Uma Bharathy' (NCP); match=0.9791 name=0.9767 party=1.0000; exact_fail=name_variant; priority=P2; FEMALE=1 WINNER=0 CAPABILITY=1.22pp LARGE_CAP=0

Stakes context (not evidence of identity): woman (SEX=F), non-winner, small |CAPABILITY| (< 10 pp) (CAPABILITY 1.22 pp, LARGE_CAP=0). Exact clean-key merge failed because: `name_variant` (name cleaned: 'SMTI R S UMA BHARATTHY' vs 'SMTI R S UMA BHARATHY'; party cleaned: 'NCP' vs 'NCP'; constituency cleaned: 'ANDAMAN NICOBAR ISLANDS' vs 'ANDAMAN NICOBAR ISLANDS').

| Field | Parliament (merge_audit_exact.csv) | MyNeta (load_myneta row) |
|---|---|---|
| Name (raw) | SMTI. R. S. UMA BHARATTHY | Smti. R. S. Uma Bharathy |
| Party (raw) | NCP | NCP |
| Name (clean_key) | SMTI R S UMA BHARATTHY | SMTI R S UMA BHARATHY |
| Party (clean_key) | NCP | NCP |
| Constituency | ANDAMAN & NICOBAR ISLANDS (clean: ANDAMAN NICOBAR ISLANDS) | Andaman & Nicobar Islands (clean: ANDAMAN NICOBAR ISLANDS) |
| Year | 2009 | 2009 |
| Sex / Female | SEX=F, FEMALE=1 | — (not in MyNeta) |
| Age | 44.0 | — (MyNeta has no age column) |
| State / Category | ANDAMAN & NICOBAR ISLANDS / GEN | — |
| Votes / vote share | 4696 / 2.76% (total votes 170103) | — |
| Winner | WINNER=0 | — |
| Coalition | UPA | — |
| Capability context | CAPABILITY=1.22 pp, EXPECTED_VOTE_SHARE=1.54%, LARGE_CAP=0 | — |
| Education | — | Graduate (EDU_NUM=3.0) |
| Assets | — | Total Assets=73000, Total Liabilities=0, LOG_ASSETS=11.1982 |
| Criminal cases | — | Criminal Cases=1, HAS_CRIMINAL=1 |
| Affidavit trace | — | Sno=6681, ID=317 |
| Match scores | match_score=0.9791, name_score=0.9767, party_score=1.0000, review_priority=P2 | exact_fail_reason=`name_variant` |

### Rank 20 — Tier T4 — review_id 162 (2009, FARRUKHABAD)

One-line evidence: rank 20 T4 review_id=162 2009 FARRUKHABAD: parliament 'MITHLESH KUMARI' (BJP) vs MyNeta 'MITHALESH KUMARI' (BJP); match=0.9710 name=0.9677 party=1.0000; exact_fail=name_variant; priority=P2; FEMALE=1 WINNER=0 CAPABILITY=-1.15pp LARGE_CAP=0

Stakes context (not evidence of identity): woman (SEX=F), non-winner, small |CAPABILITY| (< 10 pp) (CAPABILITY -1.15 pp, LARGE_CAP=0). Exact clean-key merge failed because: `name_variant` (name cleaned: 'MITHLESH KUMARI' vs 'MITHALESH KUMARI'; party cleaned: 'BJP' vs 'BJP'; constituency cleaned: 'FARRUKHABAD' vs 'FARRUKHABAD').

| Field | Parliament (merge_audit_exact.csv) | MyNeta (load_myneta row) |
|---|---|---|
| Name (raw) | MITHLESH KUMARI | MITHALESH KUMARI |
| Party (raw) | BJP | BJP |
| Name (clean_key) | MITHLESH KUMARI | MITHALESH KUMARI |
| Party (clean_key) | BJP | BJP |
| Constituency | FARRUKHABAD (clean: FARRUKHABAD) | Farrukhabad (clean: FARRUKHABAD) |
| Year | 2009 | 2009 |
| Sex / Female | SEX=F, FEMALE=1 | — (not in MyNeta) |
| Age | 54.0 | — (MyNeta has no age column) |
| State / Category | UTTAR PRADESH / GEN | — |
| Votes / vote share | 117951 / 19.30% (total votes 611015) | — |
| Winner | WINNER=0 | — |
| Coalition | NDA | — |
| Capability context | CAPABILITY=-1.15 pp, EXPECTED_VOTE_SHARE=20.46%, LARGE_CAP=0 | — |
| Education | — | Post Graduate (EDU_NUM=4.0) |
| Assets | — | Total Assets=104018017, Total Liabilities=0, LOG_ASSETS=18.4601 |
| Criminal cases | — | Criminal Cases=0, HAS_CRIMINAL=0 |
| Affidavit trace | — | Sno=4028, ID=7256 |
| Match scores | match_score=0.9710, name_score=0.9677, party_score=1.0000, review_priority=P2 | exact_fail_reason=`name_variant` |

### Rank 21 — Tier T4 — review_id 264 (2009, KORBA)

One-line evidence: rank 21 T4 review_id=264 2009 KORBA: parliament 'CHAITI DEVI MAHANT' (CSP) vs MyNeta 'Chaitidevi Mahant' (CSP); match=0.9743 name=0.9714 party=1.0000; exact_fail=name_variant; priority=P2; FEMALE=1 WINNER=0 CAPABILITY=-1.13pp LARGE_CAP=0

Stakes context (not evidence of identity): woman (SEX=F), non-winner, small |CAPABILITY| (< 10 pp) (CAPABILITY -1.13 pp, LARGE_CAP=0). Exact clean-key merge failed because: `name_variant` (name cleaned: 'CHAITI DEVI MAHANT' vs 'CHAITIDEVI MAHANT'; party cleaned: 'CSP' vs 'CSP'; constituency cleaned: 'KORBA' vs 'KORBA').

| Field | Parliament (merge_audit_exact.csv) | MyNeta (load_myneta row) |
|---|---|---|
| Name (raw) | CHAITI DEVI MAHANT | Chaitidevi Mahant |
| Party (raw) | CSP | CSP |
| Name (clean_key) | CHAITI DEVI MAHANT | CHAITIDEVI MAHANT |
| Party (clean_key) | CSP | CSP |
| Constituency | KORBA (clean: KORBA) | Korba (clean: KORBA) |
| Year | 2009 | 2009 |
| Sex / Female | SEX=F, FEMALE=1 | — (not in MyNeta) |
| Age | 49.0 | — (MyNeta has no age column) |
| State / Category | CHHATTISGARH / GEN | — |
| Votes / vote share | 1611 / 0.22% (total votes 745612) | — |
| Winner | WINNER=0 | — |
| Coalition | — (missing) | — |
| Capability context | CAPABILITY=-1.13 pp, EXPECTED_VOTE_SHARE=1.34%, LARGE_CAP=0 | — |
| Education | — | Literate (EDU_NUM=0.5) |
| Assets | — | Total Assets=136000, Total Liabilities=0, LOG_ASSETS=11.8204 |
| Criminal cases | — | Criminal Cases=0, HAS_CRIMINAL=0 |
| Affidavit trace | — | Sno=1263, ID=590 |
| Match scores | match_score=0.9743, name_score=0.9714, party_score=1.0000, review_priority=P2 | exact_fail_reason=`name_variant` |

### Rank 22 — Tier T4 — review_id 55 (2009, AURANGABAD)

One-line evidence: rank 22 T4 review_id=55 2009 AURANGABAD: parliament 'ARCHNA CHANDRA' (BSP) vs MyNeta 'Archana Chandra' (BSP); match=0.9690 name=0.9655 party=1.0000; exact_fail=name_variant; priority=P3; FEMALE=1 WINNER=0 CAPABILITY=1.05pp LARGE_CAP=0

Stakes context (not evidence of identity): woman (SEX=F), non-winner, small |CAPABILITY| (< 10 pp) (CAPABILITY 1.05 pp, LARGE_CAP=0). Exact clean-key merge failed because: `name_variant` (name cleaned: 'ARCHNA CHANDRA' vs 'ARCHANA CHANDRA'; party cleaned: 'BSP' vs 'BSP'; constituency cleaned: 'AURANGABAD' vs 'AURANGABAD').

| Field | Parliament (merge_audit_exact.csv) | MyNeta (load_myneta row) |
|---|---|---|
| Name (raw) | ARCHNA CHANDRA | Archana Chandra |
| Party (raw) | BSP | BSP |
| Name (clean_key) | ARCHNA CHANDRA | ARCHANA CHANDRA |
| Party (clean_key) | BSP | BSP |
| Constituency | AURANGABAD (clean: AURANGABAD) | Aurangabad (clean: AURANGABAD) |
| Year | 2009 | 2009 |
| Sex / Female | SEX=F, FEMALE=1 | — (not in MyNeta) |
| Age | 32.0 | — (MyNeta has no age column) |
| State / Category | BIHAR / GEN | — |
| Votes / vote share | 45173 / 3.40% (total votes 1329456) | — |
| Winner | WINNER=0 | — |
| Coalition | Third Front | — |
| Capability context | CAPABILITY=1.05 pp, EXPECTED_VOTE_SHARE=2.35%, LARGE_CAP=0 | — |
| Education | — | Not Given (EDU_NUM=— (missing)) |
| Assets | — | Total Assets=3484585, Total Liabilities=0, LOG_ASSETS=15.0639 |
| Criminal cases | — | Criminal Cases=0, HAS_CRIMINAL=0 |
| Affidavit trace | — | Sno=507, ID=916 |
| Match scores | match_score=0.9690, name_score=0.9655, party_score=1.0000, review_priority=P3 | exact_fail_reason=`name_variant` |

### Rank 23 — Tier T4 — review_id 415 (2009, SRINAGAR)

One-line evidence: rank 23 T4 review_id=415 2009 SRINAGAR: parliament 'MEHBOOBA SHADAB' (IND) vs MyNeta 'MEHBOOBA SHAHDAB' (IND); match=0.9710 name=0.9677 party=1.0000; exact_fail=name_variant; priority=P2; FEMALE=1 WINNER=0 CAPABILITY=-0.60pp LARGE_CAP=0

Stakes context (not evidence of identity): woman (SEX=F), non-winner, small |CAPABILITY| (< 10 pp) (CAPABILITY -0.60 pp, LARGE_CAP=0). Exact clean-key merge failed because: `name_variant` (name cleaned: 'MEHBOOBA SHADAB' vs 'MEHBOOBA SHAHDAB'; party cleaned: 'IND' vs 'IND'; constituency cleaned: 'SRINAGAR' vs 'SRINAGAR').

| Field | Parliament (merge_audit_exact.csv) | MyNeta (load_myneta row) |
|---|---|---|
| Name (raw) | MEHBOOBA SHADAB | MEHBOOBA SHAHDAB |
| Party (raw) | IND | IND |
| Name (clean_key) | MEHBOOBA SHADAB | MEHBOOBA SHAHDAB |
| Party (clean_key) | IND | IND |
| Constituency | SRINAGAR (clean: SRINAGAR) | Srinagar (clean: SRINAGAR) |
| Year | 2009 | 2009 |
| Sex / Female | SEX=F, FEMALE=1 | — (not in MyNeta) |
| Age | 45.0 | — (MyNeta has no age column) |
| State / Category | JAMMU & KASHMIR / GEN | — |
| Votes / vote share | 2004 / 0.71% (total votes 282761) | — |
| Winner | WINNER=0 | — |
| Coalition | — (missing) | — |
| Capability context | CAPABILITY=-0.60 pp, EXPECTED_VOTE_SHARE=1.31%, LARGE_CAP=0 | — |
| Education | — | Graduate (EDU_NUM=3.0) |
| Assets | — | Total Assets=85000, Total Liabilities=0, LOG_ASSETS=11.3504 |
| Criminal cases | — | Criminal Cases=0, HAS_CRIMINAL=0 |
| Affidavit trace | — | Sno=3991, ID=6772 |
| Match scores | match_score=0.9710, name_score=0.9677, party_score=1.0000, review_priority=P2 | exact_fail_reason=`name_variant` |

### Rank 24 — Tier T4 — review_id 42 (2009, ANAND)

One-line evidence: rank 24 T4 review_id=42 2009 ANAND: parliament 'LEELABEN RAVJIBHAI PARMAR' (IND) vs MyNeta 'LILABEN RAVJIBHAI PARMAR' (IND); match=0.9449 name=0.9388 party=1.0000; exact_fail=name_variant; priority=P4; FEMALE=1 WINNER=0 CAPABILITY=-0.47pp LARGE_CAP=0

Stakes context (not evidence of identity): woman (SEX=F), non-winner, small |CAPABILITY| (< 10 pp) (CAPABILITY -0.47 pp, LARGE_CAP=0). Exact clean-key merge failed because: `name_variant` (name cleaned: 'LEELABEN RAVJIBHAI PARMAR' vs 'LILABEN RAVJIBHAI PARMAR'; party cleaned: 'IND' vs 'IND'; constituency cleaned: 'ANAND' vs 'ANAND').

| Field | Parliament (merge_audit_exact.csv) | MyNeta (load_myneta row) |
|---|---|---|
| Name (raw) | LEELABEN RAVJIBHAI PARMAR | LILABEN RAVJIBHAI PARMAR |
| Party (raw) | IND | IND |
| Name (clean_key) | LEELABEN RAVJIBHAI PARMAR | LILABEN RAVJIBHAI PARMAR |
| Party (clean_key) | IND | IND |
| Constituency | ANAND (clean: ANAND) | Anand (clean: ANAND) |
| Year | 2009 | 2009 |
| Sex / Female | SEX=F, FEMALE=1 | — (not in MyNeta) |
| Age | 48.0 | — (MyNeta has no age column) |
| State / Category | GUJARAT / GEN | — |
| Votes / vote share | 5426 / 0.80% (total votes 676083) | — |
| Winner | WINNER=0 | — |
| Coalition | — (missing) | — |
| Capability context | CAPABILITY=-0.47 pp, EXPECTED_VOTE_SHARE=1.27%, LARGE_CAP=0 | — |
| Education | — | Graduate Professional (EDU_NUM=3.5) |
| Assets | — | Total Assets=540000, Total Liabilities=0, LOG_ASSETS=13.1993 |
| Criminal cases | — | Criminal Cases=0, HAS_CRIMINAL=0 |
| Affidavit trace | — | Sno=3540, ID=2602 |
| Match scores | match_score=0.9449, name_score=0.9388, party_score=1.0000, review_priority=P4 | exact_fail_reason=`name_variant` |

### Rank 25 — Tier T4 — review_id 323 (2009, NALANDA)

One-line evidence: rank 25 T4 review_id=323 2009 NALANDA: parliament 'SHASHI YADAV' (CPI(ML)(L)) vs MyNeta 'SASHI YADAV' (CPI(ML)(L)); match=0.9609 name=0.9565 party=1.0000; exact_fail=name_variant; priority=P3; FEMALE=1 WINNER=0 CAPABILITY=-0.46pp LARGE_CAP=0

Stakes context (not evidence of identity): woman (SEX=F), non-winner, small |CAPABILITY| (< 10 pp) (CAPABILITY -0.46 pp, LARGE_CAP=0). Exact clean-key merge failed because: `name_variant` (name cleaned: 'SHASHI YADAV' vs 'SASHI YADAV'; party cleaned: 'CPI ML L' vs 'CPI ML L'; constituency cleaned: 'NALANDA' vs 'NALANDA').

| Field | Parliament (merge_audit_exact.csv) | MyNeta (load_myneta row) |
|---|---|---|
| Name (raw) | SHASHI YADAV | SASHI YADAV |
| Party (raw) | CPI(ML)(L) | CPI(ML)(L) |
| Name (clean_key) | SHASHI YADAV | SASHI YADAV |
| Party (clean_key) | CPI ML L | CPI ML L |
| Constituency | NALANDA (clean: NALANDA) | Nalanda (clean: NALANDA) |
| Year | 2009 | 2009 |
| Sex / Female | SEX=F, FEMALE=1 | — (not in MyNeta) |
| Age | 35.0 | — (MyNeta has no age column) |
| State / Category | BIHAR / GEN | — |
| Votes / vote share | 9514 / 1.67% (total votes 568219) | — |
| Winner | WINNER=0 | — |
| Coalition | — (missing) | — |
| Capability context | CAPABILITY=-0.46 pp, EXPECTED_VOTE_SHARE=2.14%, LARGE_CAP=0 | — |
| Education | — | 12th Pass (EDU_NUM=2.0) |
| Assets | — | Total Assets=7500, Total Liabilities=0, LOG_ASSETS=8.9228 |
| Criminal cases | — | Criminal Cases=1, HAS_CRIMINAL=1 |
| Affidavit trace | — | Sno=6152, ID=6482 |
| Match scores | match_score=0.9609, name_score=0.9565, party_score=1.0000, review_priority=P3 | exact_fail_reason=`name_variant` |

### Rank 26 — Tier T4 — review_id 343 (2009, NAWADA)

One-line evidence: rank 26 T4 review_id=343 2009 NAWADA: parliament 'CHANCHALA DEVI' (IND) vs MyNeta 'ChanchalaDevi' (IND); match=0.9667 name=0.9630 party=1.0000; exact_fail=name_variant; priority=P3; FEMALE=1 WINNER=0 CAPABILITY=0.35pp LARGE_CAP=0

Stakes context (not evidence of identity): woman (SEX=F), non-winner, small |CAPABILITY| (< 10 pp) (CAPABILITY 0.35 pp, LARGE_CAP=0). Exact clean-key merge failed because: `name_variant` (name cleaned: 'CHANCHALA DEVI' vs 'CHANCHALADEVI'; party cleaned: 'IND' vs 'IND'; constituency cleaned: 'NAWADA' vs 'NAWADA').

| Field | Parliament (merge_audit_exact.csv) | MyNeta (load_myneta row) |
|---|---|---|
| Name (raw) | CHANCHALA DEVI | ChanchalaDevi |
| Party (raw) | IND | IND |
| Name (clean_key) | CHANCHALA DEVI | CHANCHALADEVI |
| Party (clean_key) | IND | IND |
| Constituency | NAWADA (clean: NAWADA) | Nawada (clean: NAWADA) |
| Year | 2009 | 2009 |
| Sex / Female | SEX=F, FEMALE=1 | — (not in MyNeta) |
| Age | 33.0 | — (MyNeta has no age column) |
| State / Category | BIHAR / SC | — |
| Votes / vote share | 6442 / 1.11% (total votes 581583) | — |
| Winner | WINNER=0 | — |
| Coalition | — (missing) | — |
| Capability context | CAPABILITY=0.35 pp, EXPECTED_VOTE_SHARE=0.76%, LARGE_CAP=0 | — |
| Education | — | Literate (EDU_NUM=0.5) |
| Assets | — | Total Assets=110050, Total Liabilities=0, LOG_ASSETS=11.6087 |
| Criminal cases | — | Criminal Cases=0, HAS_CRIMINAL=0 |
| Affidavit trace | — | Sno=1278, ID=1325 |
| Match scores | match_score=0.9667, name_score=0.9630, party_score=1.0000, review_priority=P3 | exact_fail_reason=`name_variant` |

### Rank 27 — Tier T4 — review_id 204 (2009, JADAVPUR)

One-line evidence: rank 27 T4 review_id=204 2009 JADAVPUR: parliament 'SANDHYA MONDAL' (BSP) vs MyNeta 'SANDHAYA MONDAL' (BSP); match=0.9690 name=0.9655 party=1.0000; exact_fail=name_variant; priority=P3; FEMALE=1 WINNER=0 CAPABILITY=-0.25pp LARGE_CAP=0

Stakes context (not evidence of identity): woman (SEX=F), non-winner, small |CAPABILITY| (< 10 pp) (CAPABILITY -0.25 pp, LARGE_CAP=0). Exact clean-key merge failed because: `name_variant` (name cleaned: 'SANDHYA MONDAL' vs 'SANDHAYA MONDAL'; party cleaned: 'BSP' vs 'BSP'; constituency cleaned: 'JADAVPUR' vs 'JADAVPUR').

| Field | Parliament (merge_audit_exact.csv) | MyNeta (load_myneta row) |
|---|---|---|
| Name (raw) | SANDHYA MONDAL | SANDHAYA MONDAL |
| Party (raw) | BSP | BSP |
| Name (clean_key) | SANDHYA MONDAL | SANDHAYA MONDAL |
| Party (clean_key) | BSP | BSP |
| Constituency | JADAVPUR (clean: JADAVPUR) | Jadavpur (clean: JADAVPUR) |
| Year | 2009 | 2009 |
| Sex / Female | SEX=F, FEMALE=1 | — (not in MyNeta) |
| Age | 54.0 | — (MyNeta has no age column) |
| State / Category | WEST BENGAL / SC | — |
| Votes / vote share | 4609 / 0.42% (total votes 1084833) | — |
| Winner | WINNER=0 | — |
| Coalition | Third Front | — |
| Capability context | CAPABILITY=-0.25 pp, EXPECTED_VOTE_SHARE=0.67%, LARGE_CAP=0 | — |
| Education | — | Graduate (EDU_NUM=3.0) |
| Assets | — | Total Assets=3740000, Total Liabilities=0, LOG_ASSETS=15.1346 |
| Criminal cases | — | Criminal Cases=0, HAS_CRIMINAL=0 |
| Affidavit trace | — | Sno=6019, ID=8188 |
| Match scores | match_score=0.9690, name_score=0.9655, party_score=1.0000, review_priority=P3 | exact_fail_reason=`name_variant` |

### Rank 28 — Tier T4 — review_id 332 (2009, NANDED)

One-line evidence: rank 28 T4 review_id=332 2009 NANDED: parliament 'TIWARI RAMA BHAGIRAT' (RSPS) vs MyNeta 'TIWARI RAMA BHAGIRAT' (RSP); match=0.9857 name=1.0000 party=0.8571; exact_fail=party_variant; priority=P1; FEMALE=1 WINNER=0 CAPABILITY=-0.19pp LARGE_CAP=0

Stakes context (not evidence of identity): woman (SEX=F), non-winner, small |CAPABILITY| (< 10 pp) (CAPABILITY -0.19 pp, LARGE_CAP=0). Exact clean-key merge failed because: `party_variant` (name cleaned: 'TIWARI RAMA BHAGIRAT' vs 'TIWARI RAMA BHAGIRAT'; party cleaned: 'RSPS' vs 'RSP'; constituency cleaned: 'NANDED' vs 'NANDED').

| Field | Parliament (merge_audit_exact.csv) | MyNeta (load_myneta row) |
|---|---|---|
| Name (raw) | TIWARI RAMA BHAGIRAT | TIWARI RAMA BHAGIRAT |
| Party (raw) | RSPS | RSP |
| Name (clean_key) | TIWARI RAMA BHAGIRAT | TIWARI RAMA BHAGIRAT |
| Party (clean_key) | RSPS | RSP |
| Constituency | NANDED (clean: NANDED) | Nanded (clean: NANDED) |
| Year | 2009 | 2009 |
| Sex / Female | SEX=F, FEMALE=1 | — (not in MyNeta) |
| Age | 40.0 | — (MyNeta has no age column) |
| State / Category | MAHARASHTRA / GEN | — |
| Votes / vote share | 2056 / 0.27% (total votes 774590) | — |
| Winner | WINNER=0 | — |
| Coalition | — (missing) | — |
| Capability context | CAPABILITY=-0.19 pp, EXPECTED_VOTE_SHARE=0.46%, LARGE_CAP=0 | — |
| Education | — | Literate (EDU_NUM=0.5) |
| Assets | — | Total Assets=145000, Total Liabilities=0, LOG_ASSETS=11.8845 |
| Criminal cases | — | Criminal Cases=0, HAS_CRIMINAL=0 |
| Affidavit trace | — | Sno=7206, ID=8 |
| Match scores | match_score=0.9857, name_score=1.0000, party_score=0.8571, review_priority=P1 | exact_fail_reason=`party_variant` |

## T5–T8 (CSV only)

T5: 14 links; T6: 24 links; T7: 45 links; T8: 329 links — 412 links in total, in `fuzzy_evidence_all440.csv` in rank order, with the same columns (both source rows' fields, scores, and `exact_fail_reason`).

## Provenance

- Script: `experiments/fuzzy_evidence_dossiers.py` (run with `/tmp/regen-venv/bin/python`).
- Output CSV: `experiments/results/fuzzy_evidence_all440.csv` (168282 bytes, sha256 `e5d8d27e55563669d742125b4b7afdac99e92067d63e4af4ca68bf072ad2f374`), 440 rows in rank order.
- Definitions: tiers and `LARGE_CAP` (|CAPABILITY| >= 10 pp) as in `experiments/fuzzy_link_prioritization.py`; exact-fail reason derived by comparing `clean_key` outputs (parliament `NAME_CLEAN`/`PARTY_CLEAN` vs MyNeta `CANDIDATE_CLEAN`/`PARTY_CLEAN`; YEAR and cleaned constituency asserted equal for all 440).
- Environment: {'python': '3.14.4', 'platform': 'Linux aarch64', 'packages': {'numpy': '2.5.1', 'pandas': '3.0.3', 'scipy': '1.18.0', 'statsmodels': '0.14.6', 'sklearn': '1.9.0', 'patsy': '1.0.2'}}

Sources:

- prioritized queue: `experiments/results/entity_resolution_prioritized_queue.csv`, rows 440, sha256 `19820d7895e5d29d50edd8776571953cf646acdfd40407560ea0d47b0d4bd4cf`
- adjudication template: `experiments/results/entity_resolution_adjudication_template.csv`, rows 440, sha256 `525c50cfda5d7b8973b30d3bf101a97eb61c299718e3714dd1e1724f5fbacace`
- merge audit (exact): `experiments/results/merge_audit_exact.csv`, rows 11844, sha256 `7d288536b7cc0ca1c6e569f21d5467cbc0dc401dda3c179aa0df61ecad8d20dd`
- MyNeta loaded (2004+2009): combined `data/raw/myneta_2004.csv` + `data/raw/myneta_2009.csv`, rows 10940 (experiments/electoral_pipeline.load_myneta())
