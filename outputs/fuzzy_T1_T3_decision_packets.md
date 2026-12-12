# Fuzzy-link decision packets — T1–T3 women-first materiality tiers (9 links)

## Purpose and status

- These 9 packets are the **women-first materiality tiers (T1–T3)** the author should adjudicate first: T1 = 2 links, T2 = 1 link, T3 = 6 links (verified from `experiments/results/fuzzy_evidence_all440.csv`).
- **No decisions have been made in this file.** No packet below contains an accept/reject decision, and no recommendation for or against any link is made anywhere in this file. Every packet ends with blanks only.
- **Decisions are the author's.** For each packet, the author (named reviewer) must record the decision, evidence reference, reviewer name, and UTC timestamp themselves. This file is a reading packet only; writing in it has no effect on the analysis.
- **System of record:** `experiments/results/entity_resolution_adjudication_template.csv`. A decision counts only when entered in that template (see workflow below).
- Sources extracted programmatically (no hand transcription): `experiments/results/fuzzy_evidence_all440.csv` (440 rows), `experiments/results/entity_resolution_prioritized_queue.csv` (materiality/rank order; T1–T3 subset cross-checked against the evidence CSV), and `experiments/results/fuzzy_evidence_dossiers.md` (dossier blocks used for the evidence references).
- Field values below are the raw CSV values for the linked rows. `CAPABILITY`, `LARGE_CAP`, `FEMALE`, and `WINNER` record what is at stake if a link is decided (materiality), not evidence that the two rows are the same person — the same caution stated at the head of the dossiers file.

## Workflow — exactly as implemented in `experiments/apply_entity_resolution_adjudication.py`

1. Open `experiments/results/entity_resolution_adjudication_template.csv` and find the row for the packet's `review_id` / (`PARL_ROW_ID`, `MYNETA_ROW_ID`) pair (the script keys on `PARL_ROW_ID` + `MYNETA_ROW_ID` and errors on duplicate pairs).
2. In that row only, set `decision` to `accept` or `reject` (or leave it blank while still pending; the script strips whitespace and lower-cases the value, and raises `ValueError: Invalid decisions [...]; use accept, reject, or blank` for anything else), and fill `evidence_reference`, `reviewer`, `reviewed_at_utc`, and `notes` for the same row. Do not record the decision in this packets file, in the dossiers file, or in the evidence/prioritized-queue CSVs.
3. From the repository root, run the apply script with the project virtualenv interpreter:

   ```bash
   /tmp/regen-venv/bin/python experiments/apply_entity_resolution_adjudication.py
   ```

   The script header states it "accepts only explicit `accept` decisions, reports pending/invalid records, and writes a non-main sensitivity result" (the exact-match main analysis is separate and unchanged). It reads the template and `experiments/results/fuzzy_match_sensitivity_links.csv`, writes `entity_resolution_adjudication_status.json` and `fuzzy_match_adjudicated_links.csv`, and writes `fuzzy_match_adjudicated_summary.csv` in `experiments/results/` (its `OUTPUT_DIR`).
4. Release gate (optional flag, per the script's `--help`: "fail unless every review row has an accept/reject decision"):

   ```bash
   /tmp/regen-venv/bin/python experiments/apply_entity_resolution_adjudication.py --require-complete
   ```

   With `--require-complete` the script raises `RuntimeError` if any fuzzy links remain pending. Note the gate covers **every** row of the template (all 440 links), so completing only these 9 packets will not by itself satisfy `--require-complete` while other links remain blank.

## Packets (9)

## Packet 1 of 9 — Rank 1 — Tier T1 — review_id 25 (2004, SASARAM)

- Review ID (`review_id`): `25`
- Tier: `T1`  |  Rank (prioritized queue): `1`
- Link keys for the adjudication template: `PARL_ROW_ID` = `11485`  |  `MYNETA_ROW_ID` = `1718`

### Parliament side

- Name (`parliament_name`): `MIRA KUMAR`
- Party (`parliament_party`): `INC`
- Year (`YEAR`): `2004`
- Constituency (`PC`): `SASARAM`
- Sex (`SEX`): `F`
- Age (`AGE`, parliament side only): `57.0`
- Votes (`VOTES`): `416673`
- Vote share (`VOTE_SHARE`): `59.75794099255953`

### MyNeta side

- Name (`myneta_name`): `MEIRA KUMAR`
- Party (`myneta_party`): `INC`
- Year (`YEAR`): `2004`
- Constituency (`myneta_Constituency`): `Sasaram`
- Education (`Education`): `Post Graduate`
- Education number (`EDU_NUM`): `4.0`
- Total assets (`Total Assets`): `28956730`
- Total liabilities (`Total Liabilities`): `3600000`
- Log assets (`LOG_ASSETS`): `17.18131323927613`
- Criminal cases (`Criminal Cases`): `0`
- Has criminal (`HAS_CRIMINAL`): `0`

### Capability and materiality

- Capability (`CAPABILITY`): `24.461249725705507`
- Large capability flag (`LARGE_CAP`): `1`
- Female (`FEMALE`): `1`  |  Winner (`WINNER`): `1`
- Materiality reason (tier T1): female + winner + large \|CAPABILITY\| — tier counts in the full 440-link queue: T1 = 2, T2 = 1, T3 = 6 (dossier coverage table; CSV rows for this packet: FEMALE=1, WINNER=1, LARGE_CAP=1, CAPABILITY=24.461249725705507).

### Evidence references (dossier block)

- Source file: `experiments/results/fuzzy_evidence_dossiers.md`
- Dossier block heading: `### Rank 1 — Tier T1 — review_id 25 (2004, SASARAM)`
- One-line evidence: rank 1 T1 review_id=25 2004 SASARAM: parliament 'MIRA KUMAR' (INC) vs MyNeta 'MEIRA KUMAR' (INC); match=0.9571 name=0.9524 party=1.0000; exact_fail=name_variant; priority=P3; FEMALE=1 WINNER=1 CAPABILITY=24.46pp LARGE_CAP=1
- Stakes context (not evidence of identity): woman (SEX=F), winner in this constituency-year, large |CAPABILITY| (>= 10 pp) (CAPABILITY 24.46 pp, LARGE_CAP=1). Exact clean-key merge failed because: `name_variant` (name cleaned: 'MIRA KUMAR' vs 'MEIRA KUMAR'; party cleaned: 'INC' vs 'INC'; constituency cleaned: 'SASARAM' vs 'SASARAM').
- Exact-fail reason (`exact_fail_reason`, CSV): `name_variant`  |  Match scores (CSV): match_score=`0.9571428571428572`, name_score=`0.9523809523809524`, party_score=`1.0`, review_priority=`P3`
- CSV rows: `experiments/results/fuzzy_evidence_all440.csv` and `experiments/results/entity_resolution_prioritized_queue.csv`, review_id `25` (rank `1`, tier `T1`).

Decision (accept/reject): ___ | Evidence reference: ___ | Reviewer: ___ | UTC timestamp: ___ | Notes: ___

## Packet 2 of 9 — Rank 2 — Tier T1 — review_id 2 (2004, AKBARPUR)

- Review ID (`review_id`): `2`
- Tier: `T1`  |  Rank (prioritized queue): `2`
- Link keys for the adjudication template: `PARL_ROW_ID` = `154`  |  `MYNETA_ROW_ID` = `1699`

### Parliament side

- Name (`parliament_name`): `MAYA WATI`
- Party (`parliament_party`): `BSP`
- Year (`YEAR`): `2004`
- Constituency (`PC`): `AKBARPUR`
- Sex (`SEX`): `F`
- Age (`AGE`, parliament side only): `48.0`
- Votes (`VOTES`): `325019`
- Vote share (`VOTE_SHARE`): `43.828380791076256`

### MyNeta side

- Name (`myneta_name`): `MAYAWATI`
- Party (`myneta_party`): `BSP`
- Year (`YEAR`): `2004`
- Constituency (`myneta_Constituency`): `Akbarpur`
- Education (`Education`): `Graduate Professional`
- Education number (`EDU_NUM`): `3.5`
- Total assets (`Total Assets`): `113544000`
- Total liabilities (`Total Liabilities`): `0`
- Log assets (`LOG_ASSETS`): `18.547700993768387`
- Criminal cases (`Criminal Cases`): `1`
- Has criminal (`HAS_CRIMINAL`): `1`

### Capability and materiality

- Capability (`CAPABILITY`): `19.692553411500064`
- Large capability flag (`LARGE_CAP`): `1`
- Female (`FEMALE`): `1`  |  Winner (`WINNER`): `1`
- Materiality reason (tier T1): female + winner + large \|CAPABILITY\| — tier counts in the full 440-link queue: T1 = 2, T2 = 1, T3 = 6 (dossier coverage table; CSV rows for this packet: FEMALE=1, WINNER=1, LARGE_CAP=1, CAPABILITY=19.692553411500064).

### Evidence references (dossier block)

- Source file: `experiments/results/fuzzy_evidence_dossiers.md`
- Dossier block heading: `### Rank 2 — Tier T1 — review_id 2 (2004, AKBARPUR)`
- One-line evidence: rank 2 T1 review_id=2 2004 AKBARPUR: parliament 'MAYA WATI' (BSP) vs MyNeta 'MAYAWATI' (BSP); match=0.9471 name=0.9412 party=1.0000; exact_fail=name_variant; priority=P4; FEMALE=1 WINNER=1 CAPABILITY=19.69pp LARGE_CAP=1
- Stakes context (not evidence of identity): woman (SEX=F), winner in this constituency-year, large |CAPABILITY| (>= 10 pp) (CAPABILITY 19.69 pp, LARGE_CAP=1). Exact clean-key merge failed because: `name_variant` (name cleaned: 'MAYA WATI' vs 'MAYAWATI'; party cleaned: 'BSP' vs 'BSP'; constituency cleaned: 'AKBARPUR' vs 'AKBARPUR').
- Exact-fail reason (`exact_fail_reason`, CSV): `name_variant`  |  Match scores (CSV): match_score=`0.9470588235294116`, name_score=`0.9411764705882352`, party_score=`1.0`, review_priority=`P4`
- CSV rows: `experiments/results/fuzzy_evidence_all440.csv` and `experiments/results/entity_resolution_prioritized_queue.csv`, review_id `2` (rank `2`, tier `T1`).

Decision (accept/reject): ___ | Evidence reference: ___ | Reviewer: ___ | UTC timestamp: ___ | Notes: ___

## Packet 3 of 9 — Rank 3 — Tier T2 — review_id 24 (2004, SAHARSA)

- Review ID (`review_id`): `24`
- Tier: `T2`  |  Rank (prioritized queue): `3`
- Link keys for the adjudication template: `PARL_ROW_ID` = `11202`  |  `MYNETA_ROW_ID` = `2471`

### Parliament side

- Name (`parliament_name`): `RANJEET RANJAN`
- Party (`parliament_party`): `LJP`
- Year (`YEAR`): `2004`
- Constituency (`PC`): `SAHARSA`
- Sex (`SEX`): `F`
- Age (`AGE`, parliament side only): `31.0`
- Votes (`VOTES`): `350426`
- Vote share (`VOTE_SHARE`): `47.46518935905077`

### MyNeta side

- Name (`myneta_name`): `RANJEET RANJAN`
- Party (`myneta_party`): `LJNSP`
- Year (`YEAR`): `2004`
- Constituency (`myneta_Constituency`): `Saharsa`
- Education (`Education`): `12th Pass`
- Education number (`EDU_NUM`): `2.0`
- Total assets (`Total Assets`): `2549000`
- Total liabilities (`Total Liabilities`): `0`
- Log assets (`LOG_ASSETS`): `14.751212075668885`
- Criminal cases (`Criminal Cases`): `0`
- Has criminal (`HAS_CRIMINAL`): `0`

### Capability and materiality

- Capability (`CAPABILITY`): `6.801860437948392`
- Large capability flag (`LARGE_CAP`): `0`
- Female (`FEMALE`): `1`  |  Winner (`WINNER`): `1`
- Materiality reason (tier T2): female + winner + small \|CAPABILITY\| — tier counts in the full 440-link queue: T1 = 2, T2 = 1, T3 = 6 (dossier coverage table; CSV rows for this packet: FEMALE=1, WINNER=1, LARGE_CAP=0, CAPABILITY=6.801860437948392).

### Evidence references (dossier block)

- Source file: `experiments/results/fuzzy_evidence_dossiers.md`
- Dossier block heading: `### Rank 3 — Tier T2 — review_id 24 (2004, SAHARSA)`
- One-line evidence: rank 3 T2 review_id=24 2004 SAHARSA: parliament 'RANJEET RANJAN' (LJP) vs MyNeta 'RANJEET RANJAN' (LJNSP); match=0.9750 name=1.0000 party=0.7500; exact_fail=party_variant; priority=P2; FEMALE=1 WINNER=1 CAPABILITY=6.80pp LARGE_CAP=0
- Stakes context (not evidence of identity): woman (SEX=F), winner in this constituency-year, small |CAPABILITY| (< 10 pp) (CAPABILITY 6.80 pp, LARGE_CAP=0). Exact clean-key merge failed because: `party_variant` (name cleaned: 'RANJEET RANJAN' vs 'RANJEET RANJAN'; party cleaned: 'LJP' vs 'LJNSP'; constituency cleaned: 'SAHARSA' vs 'SAHARSA').
- Exact-fail reason (`exact_fail_reason`, CSV): `party_variant`  |  Match scores (CSV): match_score=`0.975`, name_score=`1.0`, party_score=`0.75`, review_priority=`P2`
- CSV rows: `experiments/results/fuzzy_evidence_all440.csv` and `experiments/results/entity_resolution_prioritized_queue.csv`, review_id `24` (rank `3`, tier `T2`).

Decision (accept/reject): ___ | Evidence reference: ___ | Reviewer: ___ | UTC timestamp: ___ | Notes: ___

## Packet 4 of 9 — Rank 4 — Tier T3 — review_id 284 (2009, MACHILIPATNAM)

- Review ID (`review_id`): `284`
- Tier: `T3`  |  Rank (prioritized queue): `4`
- Link keys for the adjudication template: `PARL_ROW_ID` = `7816`  |  `MYNETA_ROW_ID` = `4364`

### Parliament side

- Name (`parliament_name`): `BHOGADI RAMA DEVI`
- Party (`parliament_party`): `BJP`
- Year (`YEAR`): `2009`
- Constituency (`PC`): `MACHILIPATNAM`
- Sex (`SEX`): `F`
- Age (`AGE`, parliament side only): `56.0`
- Votes (`VOTES`): `10721`
- Vote share (`VOTE_SHARE`): `1.0250452957008522`

### MyNeta side

- Name (`myneta_name`): `Bhogadi Ramadevi`
- Party (`myneta_party`): `BJP`
- Year (`YEAR`): `2009`
- Constituency (`myneta_Constituency`): `Machilipatnam`
- Education (`Education`): `Not Given`
- Education number (`EDU_NUM`): `(blank in CSV)`
- Total assets (`Total Assets`): `1986000`
- Total liabilities (`Total Liabilities`): `70000`
- Log assets (`LOG_ASSETS`): `14.5016336271118`
- Criminal cases (`Criminal Cases`): `0`
- Has criminal (`HAS_CRIMINAL`): `0`

### Capability and materiality

- Capability (`CAPABILITY`): `-36.34441617331068`
- Large capability flag (`LARGE_CAP`): `1`
- Female (`FEMALE`): `1`  |  Winner (`WINNER`): `0`
- Materiality reason (tier T3): female + non-winner + large \|CAPABILITY\| — tier counts in the full 440-link queue: T1 = 2, T2 = 1, T3 = 6 (dossier coverage table; CSV rows for this packet: FEMALE=1, WINNER=0, LARGE_CAP=1, CAPABILITY=-36.34441617331068).

### Evidence references (dossier block)

- Source file: `experiments/results/fuzzy_evidence_dossiers.md`
- Dossier block heading: `### Rank 4 — Tier T3 — review_id 284 (2009, MACHILIPATNAM)`
- One-line evidence: rank 4 T3 review_id=284 2009 MACHILIPATNAM: parliament 'BHOGADI RAMA DEVI' (BJP) vs MyNeta 'Bhogadi Ramadevi' (BJP); match=0.9727 name=0.9697 party=1.0000; exact_fail=name_variant; priority=P2; FEMALE=1 WINNER=0 CAPABILITY=-36.34pp LARGE_CAP=1
- Stakes context (not evidence of identity): woman (SEX=F), non-winner, large |CAPABILITY| (>= 10 pp) (CAPABILITY -36.34 pp, LARGE_CAP=1). Exact clean-key merge failed because: `name_variant` (name cleaned: 'BHOGADI RAMA DEVI' vs 'BHOGADI RAMADEVI'; party cleaned: 'BJP' vs 'BJP'; constituency cleaned: 'MACHILIPATNAM' vs 'MACHILIPATNAM').
- Exact-fail reason (`exact_fail_reason`, CSV): `name_variant`  |  Match scores (CSV): match_score=`0.9727272727272728`, name_score=`0.9696969696969696`, party_score=`1.0`, review_priority=`P2`
- CSV rows: `experiments/results/fuzzy_evidence_all440.csv` and `experiments/results/entity_resolution_prioritized_queue.csv`, review_id `284` (rank `4`, tier `T3`).

Decision (accept/reject): ___ | Evidence reference: ___ | Reviewer: ___ | UTC timestamp: ___ | Notes: ___

## Packet 5 of 9 — Rank 5 — Tier T3 — review_id 117 (2009, BOLANGIR)

- Review ID (`review_id`): `117`
- Tier: `T3`  |  Rank (prioritized queue): `5`
- Link keys for the adjudication template: `PARL_ROW_ID` = `2470`  |  `MYNETA_ROW_ID` = `9286`

### Parliament side

- Name (`parliament_name`): `SANGEETA KUMARI SINGH DEO`
- Party (`parliament_party`): `BJP`
- Year (`YEAR`): `2009`
- Constituency (`PC`): `BOLANGIR`
- Sex (`SEX`): `F`
- Age (`AGE`, parliament side only): `47.0`
- Votes (`VOTES`): `191739`
- Vote share (`VOTE_SHARE`): `18.946129629593035`

### MyNeta side

- Name (`myneta_name`): `SANGEETA KUMARI SINGDEO`
- Party (`myneta_party`): `BJP`
- Year (`YEAR`): `2009`
- Constituency (`myneta_Constituency`): `Bolangir`
- Education (`Education`): `Graduate`
- Education number (`EDU_NUM`): `3.0`
- Total assets (`Total Assets`): `45688804`
- Total liabilities (`Total Liabilities`): `4925000`
- Log assets (`LOG_ASSETS`): `17.63736385867783`
- Criminal cases (`Criminal Cases`): `3`
- Has criminal (`HAS_CRIMINAL`): `1`

### Capability and materiality

- Capability (`CAPABILITY`): `-25.38689525583733`
- Large capability flag (`LARGE_CAP`): `1`
- Female (`FEMALE`): `1`  |  Winner (`WINNER`): `0`
- Materiality reason (tier T3): female + non-winner + large \|CAPABILITY\| — tier counts in the full 440-link queue: T1 = 2, T2 = 1, T3 = 6 (dossier coverage table; CSV rows for this packet: FEMALE=1, WINNER=0, LARGE_CAP=1, CAPABILITY=-25.38689525583733).

### Evidence references (dossier block)

- Source file: `experiments/results/fuzzy_evidence_dossiers.md`
- Dossier block heading: `### Rank 5 — Tier T3 — review_id 117 (2009, BOLANGIR)`
- One-line evidence: rank 5 T3 review_id=117 2009 BOLANGIR: parliament 'SANGEETA KUMARI SINGH DEO' (BJP) vs MyNeta 'SANGEETA KUMARI SINGDEO' (BJP); match=0.9625 name=0.9583 party=1.0000; exact_fail=name_variant; priority=P3; FEMALE=1 WINNER=0 CAPABILITY=-25.39pp LARGE_CAP=1
- Stakes context (not evidence of identity): woman (SEX=F), non-winner, large |CAPABILITY| (>= 10 pp) (CAPABILITY -25.39 pp, LARGE_CAP=1). Exact clean-key merge failed because: `name_variant` (name cleaned: 'SANGEETA KUMARI SINGH DEO' vs 'SANGEETA KUMARI SINGDEO'; party cleaned: 'BJP' vs 'BJP'; constituency cleaned: 'BOLANGIR' vs 'BOLANGIR').
- Exact-fail reason (`exact_fail_reason`, CSV): `name_variant`  |  Match scores (CSV): match_score=`0.9625`, name_score=`0.9583333333333334`, party_score=`1.0`, review_priority=`P3`
- CSV rows: `experiments/results/fuzzy_evidence_all440.csv` and `experiments/results/entity_resolution_prioritized_queue.csv`, review_id `117` (rank `5`, tier `T3`).

Decision (accept/reject): ___ | Evidence reference: ___ | Reviewer: ___ | UTC timestamp: ___ | Notes: ___

## Packet 6 of 9 — Rank 6 — Tier T3 — review_id 411 (2009, SIWAN)

- Review ID (`review_id`): `411`
- Tier: `T3`  |  Rank (prioritized queue): `6`
- Link keys for the adjudication template: `PARL_ROW_ID` = `12066`  |  `MYNETA_ROW_ID` = `5733`

### Parliament side

- Name (`parliament_name`): `HENA SHAHAB`
- Party (`parliament_party`): `RJD`
- Year (`YEAR`): `2009`
- Constituency (`PC`): `SIWAN`
- Sex (`SEX`): `F`
- Age (`AGE`, parliament side only): `36.0`
- Votes (`VOTES`): `172764`
- Vote share (`VOTE_SHARE`): `26.914053371968038`

### MyNeta side

- Name (`myneta_name`): `HenaShahab`
- Party (`myneta_party`): `RJD`
- Year (`YEAR`): `2009`
- Constituency (`myneta_Constituency`): `Siwan`
- Education (`Education`): `Graduate`
- Education number (`EDU_NUM`): `3.0`
- Total assets (`Total Assets`): `20219931`
- Total liabilities (`Total Liabilities`): `293000`
- Log assets (`LOG_ASSETS`): `16.82217940854402`
- Criminal cases (`Criminal Cases`): `1`
- Has criminal (`HAS_CRIMINAL`): `1`

### Capability and materiality

- Capability (`CAPABILITY`): `-22.88776578232442`
- Large capability flag (`LARGE_CAP`): `1`
- Female (`FEMALE`): `1`  |  Winner (`WINNER`): `0`
- Materiality reason (tier T3): female + non-winner + large \|CAPABILITY\| — tier counts in the full 440-link queue: T1 = 2, T2 = 1, T3 = 6 (dossier coverage table; CSV rows for this packet: FEMALE=1, WINNER=0, LARGE_CAP=1, CAPABILITY=-22.88776578232442).

### Evidence references (dossier block)

- Source file: `experiments/results/fuzzy_evidence_dossiers.md`
- Dossier block heading: `### Rank 6 — Tier T3 — review_id 411 (2009, SIWAN)`
- One-line evidence: rank 6 T3 review_id=411 2009 SIWAN: parliament 'HENA SHAHAB' (RJD) vs MyNeta 'HenaShahab' (RJD); match=0.9571 name=0.9524 party=1.0000; exact_fail=name_variant; priority=P3; FEMALE=1 WINNER=0 CAPABILITY=-22.89pp LARGE_CAP=1
- Stakes context (not evidence of identity): woman (SEX=F), non-winner, large |CAPABILITY| (>= 10 pp) (CAPABILITY -22.89 pp, LARGE_CAP=1). Exact clean-key merge failed because: `name_variant` (name cleaned: 'HENA SHAHAB' vs 'HENASHAHAB'; party cleaned: 'RJD' vs 'RJD'; constituency cleaned: 'SIWAN' vs 'SIWAN').
- Exact-fail reason (`exact_fail_reason`, CSV): `name_variant`  |  Match scores (CSV): match_score=`0.9571428571428572`, name_score=`0.9523809523809524`, party_score=`1.0`, review_priority=`P3`
- CSV rows: `experiments/results/fuzzy_evidence_all440.csv` and `experiments/results/entity_resolution_prioritized_queue.csv`, review_id `411` (rank `6`, tier `T3`).

Decision (accept/reject): ___ | Evidence reference: ___ | Reviewer: ___ | UTC timestamp: ___ | Notes: ___

## Packet 7 of 9 — Rank 7 — Tier T3 — review_id 221 (2009, JAMSHEDPUR)

- Review ID (`review_id`): `221`
- Tier: `T3`  |  Rank (prioritized queue): `7`
- Link keys for the adjudication template: `PARL_ROW_ID` = `5925`  |  `MYNETA_ROW_ID` = `10135`

### Parliament side

- Name (`parliament_name`): `SUMAN MAHATO`
- Party (`parliament_party`): `JMM`
- Year (`YEAR`): `2009`
- Constituency (`PC`): `JAMSHEDPUR`
- Sex (`SEX`): `F`
- Age (`AGE`, parliament side only): `44.0`
- Votes (`VOTES`): `199957`
- Vote share (`VOTE_SHARE`): `28.339862352034107`

### MyNeta side

- Name (`myneta_name`): `SUMAN MAHTO`
- Party (`myneta_party`): `JMM`
- Year (`YEAR`): `2009`
- Constituency (`myneta_Constituency`): `Jamshedpur`
- Education (`Education`): `12th Pass`
- Education number (`EDU_NUM`): `2.0`
- Total assets (`Total Assets`): `4973320`
- Total liabilities (`Total Liabilities`): `111414`
- Log assets (`LOG_ASSETS`): `15.419598384175943`
- Criminal cases (`Criminal Cases`): `3`
- Has criminal (`HAS_CRIMINAL`): `1`

### Capability and materiality

- Capability (`CAPABILITY`): `-22.6641697450556`
- Large capability flag (`LARGE_CAP`): `1`
- Female (`FEMALE`): `1`  |  Winner (`WINNER`): `0`
- Materiality reason (tier T3): female + non-winner + large \|CAPABILITY\| — tier counts in the full 440-link queue: T1 = 2, T2 = 1, T3 = 6 (dossier coverage table; CSV rows for this packet: FEMALE=1, WINNER=0, LARGE_CAP=1, CAPABILITY=-22.6641697450556).

### Evidence references (dossier block)

- Source file: `experiments/results/fuzzy_evidence_dossiers.md`
- Dossier block heading: `### Rank 7 — Tier T3 — review_id 221 (2009, JAMSHEDPUR)`
- One-line evidence: rank 7 T3 review_id=221 2009 JAMSHEDPUR: parliament 'SUMAN MAHATO' (JMM) vs MyNeta 'SUMAN MAHTO' (JMM); match=0.9609 name=0.9565 party=1.0000; exact_fail=name_variant; priority=P3; FEMALE=1 WINNER=0 CAPABILITY=-22.66pp LARGE_CAP=1
- Stakes context (not evidence of identity): woman (SEX=F), non-winner, large |CAPABILITY| (>= 10 pp) (CAPABILITY -22.66 pp, LARGE_CAP=1). Exact clean-key merge failed because: `name_variant` (name cleaned: 'SUMAN MAHATO' vs 'SUMAN MAHTO'; party cleaned: 'JMM' vs 'JMM'; constituency cleaned: 'JAMSHEDPUR' vs 'JAMSHEDPUR').
- Exact-fail reason (`exact_fail_reason`, CSV): `name_variant`  |  Match scores (CSV): match_score=`0.9608695652173912`, name_score=`0.9565217391304348`, party_score=`1.0`, review_priority=`P3`
- CSV rows: `experiments/results/fuzzy_evidence_all440.csv` and `experiments/results/entity_resolution_prioritized_queue.csv`, review_id `221` (rank `7`, tier `T3`).

Decision (accept/reject): ___ | Evidence reference: ___ | Reviewer: ___ | UTC timestamp: ___ | Notes: ___

## Packet 8 of 9 — Rank 8 — Tier T3 — review_id 165 (2009, FATEHPUR SIKRI)

- Review ID (`review_id`): `165`
- Tier: `T3`  |  Rank (prioritized queue): `8`
- Link keys for the adjudication template: `PARL_ROW_ID` = `4328`  |  `MYNETA_ROW_ID` = `9517`

### Parliament side

- Name (`parliament_name`): `SEEMA UPADHYAY`
- Party (`parliament_party`): `BSP`
- Year (`YEAR`): `2009`
- Constituency (`PC`): `FATEHPUR SIKRI`
- Sex (`SEX`): `F`
- Age (`AGE`, parliament side only): `44.0`
- Votes (`VOTES`): `209466`
- Vote share (`VOTE_SHARE`): `15.088090574931554`

### MyNeta side

- Name (`myneta_name`): `SEEMA UPADHAYAY`
- Party (`myneta_party`): `BSP`
- Year (`YEAR`): `2009`
- Constituency (`myneta_Constituency`): `Fatehpur Sikri`
- Education (`Education`): `Graduate`
- Education number (`EDU_NUM`): `3.0`
- Total assets (`Total Assets`): `26545096`
- Total liabilities (`Total Liabilities`): `1595708`
- Log assets (`LOG_ASSETS`): `17.094355618165395`
- Criminal cases (`Criminal Cases`): `0`
- Has criminal (`HAS_CRIMINAL`): `0`

### Capability and materiality

- Capability (`CAPABILITY`): `-17.193007276060847`
- Large capability flag (`LARGE_CAP`): `1`
- Female (`FEMALE`): `1`  |  Winner (`WINNER`): `0`
- Materiality reason (tier T3): female + non-winner + large \|CAPABILITY\| — tier counts in the full 440-link queue: T1 = 2, T2 = 1, T3 = 6 (dossier coverage table; CSV rows for this packet: FEMALE=1, WINNER=0, LARGE_CAP=1, CAPABILITY=-17.193007276060847).

### Evidence references (dossier block)

- Source file: `experiments/results/fuzzy_evidence_dossiers.md`
- Dossier block heading: `### Rank 8 — Tier T3 — review_id 165 (2009, FATEHPUR SIKRI)`
- One-line evidence: rank 8 T3 review_id=165 2009 FATEHPUR SIKRI: parliament 'SEEMA UPADHYAY' (BSP) vs MyNeta 'SEEMA UPADHAYAY' (BSP); match=0.9690 name=0.9655 party=1.0000; exact_fail=name_variant; priority=P3; FEMALE=1 WINNER=0 CAPABILITY=-17.19pp LARGE_CAP=1
- Stakes context (not evidence of identity): woman (SEX=F), non-winner, large |CAPABILITY| (>= 10 pp) (CAPABILITY -17.19 pp, LARGE_CAP=1). Exact clean-key merge failed because: `name_variant` (name cleaned: 'SEEMA UPADHYAY' vs 'SEEMA UPADHAYAY'; party cleaned: 'BSP' vs 'BSP'; constituency cleaned: 'FATEHPUR SIKRI' vs 'FATEHPUR SIKRI').
- Exact-fail reason (`exact_fail_reason`, CSV): `name_variant`  |  Match scores (CSV): match_score=`0.9689655172413794`, name_score=`0.9655172413793104`, party_score=`1.0`, review_priority=`P3`
- CSV rows: `experiments/results/fuzzy_evidence_all440.csv` and `experiments/results/entity_resolution_prioritized_queue.csv`, review_id `165` (rank `8`, tier `T3`).

Decision (accept/reject): ___ | Evidence reference: ___ | Reviewer: ___ | UTC timestamp: ___ | Notes: ___

## Packet 9 of 9 — Rank 9 — Tier T3 — review_id 319 (2009, NAGAUR)

- Review ID (`review_id`): `319`
- Tier: `T3`  |  Rank (prioritized queue): `9`
- Link keys for the adjudication template: `PARL_ROW_ID` = `9144`  |  `MYNETA_ROW_ID` = `4425`

### Parliament side

- Name (`parliament_name`): `BINDU CHAUDHARY`
- Party (`parliament_party`): `BJP`
- Year (`YEAR`): `2009`
- Constituency (`PC`): `NAGAUR`
- Sex (`SEX`): `F`
- Age (`AGE`, parliament side only): `45.0`
- Votes (`VOTES`): `178124`
- Vote share (`VOTE_SHARE`): `29.20644914810971`

### MyNeta side

- Name (`myneta_name`): `BINDU CHOUDHARY`
- Party (`myneta_party`): `BJP`
- Year (`YEAR`): `2009`
- Constituency (`myneta_Constituency`): `Nagaur`
- Education (`Education`): `Post Graduate`
- Education number (`EDU_NUM`): `4.0`
- Total assets (`Total Assets`): `7420682`
- Total liabilities (`Total Liabilities`): `589076`
- Log assets (`LOG_ASSETS`): `15.819781659424878`
- Criminal cases (`Criminal Cases`): `0`
- Has criminal (`HAS_CRIMINAL`): `0`

### Capability and materiality

- Capability (`CAPABILITY`): `-15.871947167793952`
- Large capability flag (`LARGE_CAP`): `1`
- Female (`FEMALE`): `1`  |  Winner (`WINNER`): `0`
- Materiality reason (tier T3): female + non-winner + large \|CAPABILITY\| — tier counts in the full 440-link queue: T1 = 2, T2 = 1, T3 = 6 (dossier coverage table; CSV rows for this packet: FEMALE=1, WINNER=0, LARGE_CAP=1, CAPABILITY=-15.871947167793952).

### Evidence references (dossier block)

- Source file: `experiments/results/fuzzy_evidence_dossiers.md`
- Dossier block heading: `### Rank 9 — Tier T3 — review_id 319 (2009, NAGAUR)`
- One-line evidence: rank 9 T3 review_id=319 2009 NAGAUR: parliament 'BINDU CHAUDHARY' (BJP) vs MyNeta 'BINDU CHOUDHARY' (BJP); match=0.9400 name=0.9333 party=1.0000; exact_fail=name_variant; priority=P4; FEMALE=1 WINNER=0 CAPABILITY=-15.87pp LARGE_CAP=1
- Stakes context (not evidence of identity): woman (SEX=F), non-winner, large |CAPABILITY| (>= 10 pp) (CAPABILITY -15.87 pp, LARGE_CAP=1). Exact clean-key merge failed because: `name_variant` (name cleaned: 'BINDU CHAUDHARY' vs 'BINDU CHOUDHARY'; party cleaned: 'BJP' vs 'BJP'; constituency cleaned: 'NAGAUR' vs 'NAGAUR').
- Exact-fail reason (`exact_fail_reason`, CSV): `name_variant`  |  Match scores (CSV): match_score=`0.94`, name_score=`0.9333333333333332`, party_score=`1.0`, review_priority=`P4`
- CSV rows: `experiments/results/fuzzy_evidence_all440.csv` and `experiments/results/entity_resolution_prioritized_queue.csv`, review_id `319` (rank `9`, tier `T3`).

Decision (accept/reject): ___ | Evidence reference: ___ | Reviewer: ___ | UTC timestamp: ___ | Notes: ___

