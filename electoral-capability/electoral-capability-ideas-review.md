# Electoral Capability — Internal Review (Idea Stage)

Slug: `electoral-capability` | Reviewed: `research/electoral-capability/electoral-capability-ideas.md` (I1–I12, 2026-09-18) + `PAPER.md`
Reviewer role: `research-revise` | Mode: diverge-only review — no rewriting, no killing, only critique + revision plan
Date: 2026-09-18

## Gate verdict

- **Fatal count: 3**
- **Verdict: REVISE-AND-CONTINUE (conditional).** Bank has genuine breadth; do not scrap. But do **not** advance to `research-question` until F1–F3 are closed — otherwise refinement will lock in an undefined construct, an unbounded population, and infeasible data promises.
- **Top 3 actions:** (1) pin construct + level of analysis; (2) pin population/scope; (3) feasibility-triage every "Data needed" line into public / negotiable / fantasy.
- **Suggested next step:** author revises idea bank per plan below (30–45 min), then route to `research-question` for ranking/killing. No new data collection yet.

---

## Findings (severity order)

### FATALS — block progression if unfixed

**F1. Construct is used before it is defined (circularity infects I2–I12).**
- Ref: `electoral-capability-ideas.md:9-10` (gloss), `I1:14-21`, and every subsequent Idea that assumes "capability" is measurable.
- Evidence: Gloss says "latent ability to convert candidacy into votes/seats under given rules, party, and demography" — that is outcome + context, not a separable candidate attribute. I1 correctly asks "one thing or many?" but I2–I12 proceed as if separable. Result: I2 (personal vs party), I5 (money as multiplier), I10 (notoriety) cannot be distinguished from party strength, wave, or seat demography under current gloss.
- Why fatal: without a candidate-vs-context boundary, every later hypothesis is unidentified. Any test will rediscover "strong parties in favorable seats win."
- Counter-evidence kept first-class: the null that "electoral capability" does not exist as a candidate-level trait — only party strength × seat demography × wave — is never stated. I1's "do expert/voter/outcome measures converge?" will likely answer *no*, which should kill or split the construct, not refine it.

**F2. Population / scope is indeterminate (India-general + highland/tribal + US/UK carpetbagging in one bank).**
- Ref: `I3:38` (anti-incumbency in India noted, then ignored), `I4:46` (urban vs rural), `I8:81` (UP/Bihar-type vs highland/tribal belts), `I9:90` (panchayat/ULB reservation vs open seats), elicitation gap `124-128`.
- Evidence: Seed is `PAPER.md:1` ("Assessing a candidate's Electoral Capabilty" [sic]) with no jurisdiction, office, or period. Ideas smuggle in at least four different populations: (a) India Lok Sabha/Assembly, (b) highland/tribal seats with clan structures, (c) ULB/panchayat reserved seats, (d) US/UK comparator. These have opposite regularities (e.g., incumbency advantage in US vs anti-incumbency in India — I3 flags it but designs nothing around it).
- Why fatal: scope determines sampling frame, data source (ECI vs ADR vs Form 20), and what counts as a finding. A bank spanning all four cannot be ranked in `research-question` — apples-to-oranges.
- Counter-evidence: highland/tribal clan voting (I8) may operate by entirely different mechanisms than urban-metropolitan tolerance of parachutes (I4); pooling them guarantees a null or artefactual average.

**F3. Load-bearing data are assumed accessible but are private / non-existent (feasibility illusion).**
- Ref: `I1:21` (party ticket-rationale interviews), `I6:66` (booth-committee rosters/volunteer counts), `I9:93` (ticket applicant pools), `I11:111` (aspirant shortlists + selector interviews), `I12:120` (campaign activity logs).
- Evidence: The most distinctive ideas (I6, I9, I11) depend on internal party documents that parties treat as confidential, plus rosters that are incomplete, non-standardized, or destroyed post-poll. No access path, MOU, RTI feasibility, or fallback (e.g., ECI Form 20 is public; booth rosters are not) is stated. At idea stage this is normal to *list*, but presenting them as parallel to public ADR/ECI data (I5:57, I10:102) misleads prioritization — the bank looks equally feasible throughout when ~1/3 is likely infeasible.
- Why fatal: `research-question` will rank on novelty, and the most novel (I11 reverse-engineering ticket allocation) is the least feasible. Without triage, the pipeline selects an unexecutable question.

### MAJORS — need new analysis or text before refinement

**M1. Ideas are non–mutually-exclusive; bank double-counts the same variance.**
- Ref: I2 vs I6 vs I12 (all personal-mobilization); I5 vs I10 (resources/illicit networks); I11 as meta-measure of I1–I10.
- Evidence: I11 ("ticket allocation as revealed measure") is not a parallel idea — it is a measurement strategy for all others. I12 (turnout expansion) is a mechanism inside I6 (booth machine). I5 and I10 both route through resource advantage. Ranking them as 12 peers will split votes across duplicates.
- Fix maps to A4.

**M2. Mechanism vs measurement vs normative claim are conflated.**
- Ref: I5 ("multiplier, not itself" — conceptual claim stated as finding), I10 ("is notoriety a capability?" — normative + empirical bundled), I8 (descriptive arithmetic + prescriptive ticket-balancing).
- Evidence: Bank never separates (a) what capability *is*, (b) how to *measure* it pre-election, (c) whether parties *should* use it. I10 risks normalizing criminality as "teflon capability" without an ethical boundary; I8 risks treating caste/religion as arithmetic inputs without an essentialism guardrail.
- Fix maps to A5, A6.

**M3. Falsifiability missing — no idea states what would disconfirm it.**
- Ref: all I1–I12; sharpest in I4 ("some outsiders win big while others rejected" — compatible with any outcome), I7 ("attention capability" — no threshold), I3 ("grow in office or lend visibility?" — no design that separates the two).
- Evidence: Classic kill (identification / overclaiming precursor). E.g., I3 proposes comparing incumbents vs predecessors in same seat — confounds candidate quality with incumbency treatment. I4 proposes local vs parachute "within same party wave" — wave is never operationalized.
- Fix maps to A5.

**M4. Identification threats are noted once, then dropped.**
- Ref: I2:29 (delimitation-forced moves — good), I3:38 (anti-incumbency — good), I12:118 (issues vs candidate — good). None carried into a design sketch.
- Evidence: The bank's best causal leverage (party-switchers, delimitation, rebels as in I11:109, pre/post reservation in I9:91) is listed as "populations/comparisons" but never as an identification strategy with assumptions (parallel trends, selection into switching/rebellion). Party-switchers are *selected* — the most capable defect when offered tickets — so naive fixed-effects overstate personal vote.
- Fix maps to A5.

**M5. Literature pointers are name-drops, not grounding; one empirical claim is uncited.**
- Ref: I1:20 ("electability in US primaries"), I6:65 ("GOTV experiments"), I10:101 ("Vaishnav/ADR work"), I9:87 ("women win at comparable rates when fielded").
- Evidence: I9's parity claim is broadly true in India/US under conditions but contingent on party, seat winnability, and incumbency — stated without source, qualifier, or scope. No EQUATOR-type reporting standard is applicable yet, but even at idea stage, empirical assertions need a citation or "to-verify" flag. Otherwise `research-lit` inherits myths.
- Fix maps to A7.

**M6. Level-of-analysis slippage (candidate vs party-machine vs constituency).**
- Ref: I6 (candidate's machine vs party's machine — title says candidate, mechanisms say party), I7 (candidate attention vs party IT cell), I8 (candidate coalition skill vs alliance arithmetic decided above candidate).
- Evidence: In cadre parties the booth machine travels with the party, not the person; attributing it to the candidate (I6) misattributes. Same for alliance arithmetic (I8) — decided by leadership, not candidate capability.
- Fix maps to A1.

**M7. Missing limitations / ethics section entirely.**
- Ref: whole file; EQUATOR check fails trivially at idea stage but the *habit* matters.
- Evidence: No discussion of: affidavit data errors (assets underreported, charges pending vs convicted), ecological inference from booth clusters (I8), dual-use (a "winnability score" used for exclusion of women/minorities), or defamation risk in scandal coding (I10). I9 and I10 are high-sensitivity and currently have zero safeguards.
- Fix maps to A6.

### MINORS — clarity / style (fix in one pass)

- **m1.** `PAPER.md:1` — "Capabilty" typo; seed title is the only anchor, fix it so error does not propagate into citations.
- **m2.** I3:35 "MPLAD/local-fund use" — jargon unexplained; expand on first use (MPLADS/MLALAD) and note data gaps.
- **m3.** I6:62 "panna-pramukh" — unexplained for non-India readers; one-line gloss needed.
- **m4.** Inconsistent data citations: I5:57 and I10:102 cite ADR/ECI (good); I4:48, I8:84 do not specify ECI statistical reports vs affidavits vs Census — standardize to source + unit + cycle.
- **m5.** Elicitation gap (124–128) asks 3 good re-aim questions but sets no deadline/owner; add "answer before question-refinement, else default to X" so pipeline does not stall.
- **m6.** No seeds/codes/data statement (correct at idea stage, but add one line: "no analysis run; no p-values; statcheck/CODECHECK n/a at this step" to close the reproducibility loop explicitly).

---

## Classic-kills checklist (idea-stage translation)

| Kill | Status | Note |
|---|---|---|
| Identification | 🔴 FAIL | Switcher/rebel/delimitation designs named but selection assumptions unstated (M4). No idea is currently identified. |
| p-hacking surface | 🟡 LATENT | I1–I12 each list 3–5 mechanisms × 3 populations × 2 comparisons = dozens of researcher DFs. Without pre-commit to one mechanism + one population, `research-design` will inherit a garden of forking paths. Flag now. |
| Overclaiming vs results | 🟢 N/A (no results) but precursor present | I5 title asserts ("multiplier, not itself") as fact; downgrade to question. |
| Lit misrepresentation | 🟡 RISK | Parity claim (I9), Vaishnav pointer (I10) uncited; verify in `research-lit`, do not carry forward as premises. |
| Missing limitations | 🔴 FAIL | No limitations/ethics (M7). |
| Reproducibility (seeds/code/data) | ⚪ N/A + note | Correctly no code yet; but data-access paths must be triaged (F3). CODECHECK/statcheck n/a — record that. |
| Reporting standard | 🟡 | No EQUATOR guideline fits idea-bank; closest habit: state assumptions (done well at 124–128) + limitations (missing). |
| Pre-submission review | ⚪ | Peer Community In n/a at idea stage; schedule after draft, not now. |

Counter-evidence ledger (must survive into `research-question`):
1. Wave/party dominance: candidate effects ~ small vs party × seat (threatens I2, I4, I6).
2. Indian anti-incumbency: incumbency ≠ accumulated capability (threatens I3).
3. Money loses routinely; expenditure caps + underreporting break I5 measurement.
4. Criminal-record outperformance is selection + weak rule-of-law artefact, not transferable skill (threatens I10 as "capability").
5. Gender parity conditional on winnable seats; selector gatekeeping means observed parity is collider bias (qualifies I9).
6. Turnout surge confounded with roll inflation/delimitation (threatens I12).

---

## Revision plan (ordered; every action maps to findings)

- **A1. Pin the construct in ≤5 lines (resolves F1, M6).** State: candidate-level vs party-level vs seat-level; trait vs resource vs network; pre-election observable vs post-hoc outcome. Add one sentence: "If expert, voter, and outcome measures do not converge (I1), the construct splits and the bank splits with it." No new data.
- **A2. Pin scope defaults (resolves F2).** Choose one primary population (recommend: India Assembly/Lok Sabha, 2–3 cycles) + one optional highland/tribal subsample as heterogeneity, not core. Move US/UK/panchayat comparators to "comparators, not sample." Owner answers the 3 elicitation questions (126–128) or accepts this default. No new analysis.
- **A3. Feasibility-triage every "Data needed" line (resolves F3).** Tag each: 🟢 public (ECI/ADR/Form 20/Census/Meta ad archive) / 🟡 negotiable (selector interviews, shortlists — needs access plan + fallback) / 🔴 fantasy (booth rosters, activity logs — replace with proxy or drop). I6, I9, I11 must gain a fallback data source. 20-min desk check only.
- **A4. De-duplicate into ~8 testable clusters (resolves M1).** Merge I6+I12 (mobilization, with turnout-expansion as mechanism); nest I11 as measurement strategy, not peer idea; separate I5↔I10 resource channels. Output a merge map, do not delete original I1–I12 text (diverge-only rule).
- **A5. Add one falsifier + one identification sketch per retained cluster (resolves M3, M4, p-hacking).** Format: "We would drop/ revise this if ___" + "best causal contrast is ___ (assumption ___)." Lean on already-named contrasts: switchers (selection-flagged), delimitation, rebels, reservation discontinuities. No estimation.
- **A6. Add Limitations + Ethics box (resolves M2, M7).** Cover: affidavit error, ecological inference (I8), essentialism guardrail (I8), criminality-normalization + defamation guardrail (I10), dual-use of winnability scores (I9/I11). 6–8 bullets.
- **A7. Citation hygiene pass (resolves M5, m1–m6).** Fix "Capabilty" in PAPER.md; gloss MPLADS/panna-pramukh; standardize data refs to source+unit+cycle; flag I9 parity claim as [to-verify in lit review]; add "no analysis run; statcheck/CODECHECK/PCI n/a" line. 15-min edit.

Each action maps to ≥1 finding; no orphan actions. Estimated total: 1–1.5 hrs. Do not proceed to estimation, coding, or fieldwork.

---

## What was good (keep)

- Genuine breadth without premature ranking; elicitation-gap honesty (124–128) is exactly the right habit.
- I2/I11 rebel-switcher contrasts and I9 reservation contrasts are the strongest identification seeds — protect them in A5.
- Public-data instincts (ADR/ECI/Form 20) in I5/I6/I10 are sound anchors for A3.

*Tools consulted: EQUATOR (reporting-habit check, no guideline directly applicable at idea stage); CODECHECK / statcheck / Peer Community In — explicitly n/a pre-analysis, recorded per reproducibility hygiene. No external verification run; critique is from internal evidence only.*
