"""Second convergent validation: does electoral CAPABILITY predict committee appointment?

Pre-specification (written BEFORE modelling; fixed):

Among source-election WINNERS, capability (party-normalized vote-share residual,
``CAPABILITY`` from the future-performance validation dataset) should positively
predict appointment to a parliamentary committee during the term following the
source election (the Lok Sabha to which the winner was elected). Committee
posts are a distinct construct from cabinet appointment: they reward
parliamentary standing/specialization and are allocated by party leadership,
not by the executive. The female coefficient is reported alongside capability
in every model.

Outcomes (per winner, within their source term):
  any_member   : any committee spell with status Member or Chairperson in term
  n_committees : number of distinct committees (committeeCode) in term
  chairperson  : any committee spell with status Chairperson in term

Terms: Lok Sabha 15 (2009), 16 (2014), 17 (2019). Excluded, with reasons
recorded in the manifest: 14 (2004: the Sansad API returns only 7 sparse
committee records) and 18 (2024: outside/incomplete relative to the
2004-2019 validation panel).

Data sources (Digital Sansad API; downloaded to ``data/raw/`` on demand by
this script when the caches are missing, like
``convergent_validation.ensure_sources``):
  committees : https://sansad.in/api_ls/committee/committeesMembers?loksabha={15,16,17}
               &status={Member,Chairperson}&locale=en&page=N&size=100
               (paginated on ``_metadata.totalPages``)
               -> data/raw/committee_members_sansad.json (combined raw cache)
  directory  : https://sansad.in/api_ls/member?loksabha={term}&size=100&page=N
               &sitting=0&locale=en  (fields mpsno, partySname/partyFname,
               constName, stateName; committee ``memberId`` keys to ``mpsno``)
               -> data/raw/sansad_member_directory.json

Winner pool: mirrors ``convergent_validation.py`` -- rows of
``experiments/results/tcpd_future_performance_validation_dataset.csv``
(pid, Year, FEMALE, CAPABILITY) restricted to source-term winners
(GE Position == 1 on pid + Year in
``data/TCPD_GE_All_States_2026-7-26.csv.gz``; any row counts if a pid+Year
contested several seats), then restricted to Years 2009/2014/2019.

Join (roster -> directory -> GE winners):
  1. Committee records are enriched with constituency/party from the member
     directory of the same term via memberId == mpsno.
  2. Sansad ``memberName`` has the form ``Surname, Title Firstname``; it is
     normalised to the TCPD Candidate uppercase form by reversing the surname
     segment after the comma, stripping titles (Shri/Dr./Smt./Kumari etc.,
     following ``electoral_pipeline.clean_key`` conventions) and punctuation.
  3. A directory-enriched roster person-term is matched to GE winner rows on
     normalised name + constituency + election year (term -> 2009/2014/2019).
     Party (directory partySname vs GE Party, falling back to partyFname) is
     used only as a tiebreak when the name+constituency+year key yields
     >= 2 distinct pids. Matches still spanning >= 2 distinct pids after the
     party tiebreak are ambiguous: dropped and counted (mirrors the cabinet
     master-enrichment ambiguous rule in ``convergent_validation.py``).

Reported diagnostics: directory coverage per term, roster->directory match
rate, GE-winner join rate overall and for women, ambiguous drops. If female
committee matches < 10 or the winner join rate < 50%, outputs are still
produced and the manifest verdict is ``INFEASIBLE-AS-SPECIFIED`` with the
numbers; the specification is not silently widened.

Models (winners only, mirroring ``convergent_validation.fit_models``,
statsmodels Logit/OLS with HC1 robust SEs):
  logit any_member   ~ capability + female + year FE (2009 reference)
  OLS   n_committees ~ capability + female + year FE
  logit chairperson  ~ same regressors, only if events >= 20
                       (otherwise chairperson counts only are reported)
Reported per model: capability and female coefficients with SE, 95% CI, p,
odds ratios (logit), n and events.

Outputs (experiments/results/): committee_validation_dataset.csv (one row per
winner), committee_validation_summary.csv, committee_validation_manifest.json
(environment_info() + source URLs/bytes/sha256/record counts + definitions +
match rates + headline models + feasibility verdict).
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
import time
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np
import pandas as pd
import statsmodels.api as sm

from electoral_pipeline import clean_key, drop_redundant_columns, environment_info

ROOT = Path(__file__).resolve().parent.parent
COMMITTEE_CACHE = ROOT / "data/raw/committee_members_sansad.json"
DIRECTORY_CACHE = ROOT / "data/raw/sansad_member_directory.json"
COMMITTEE_URL = ("https://sansad.in/api_ls/committee/committeesMembers"
                 "?loksabha={term}&status={status}&locale=en&page={page}&size=100")
DIRECTORY_URL = ("https://sansad.in/api_ls/member?loksabha={term}"
                 "&size=100&page={page}&sitting=0&locale=en")
VALIDATION_PATH = ROOT / "experiments/results/tcpd_future_performance_validation_dataset.csv"
GE_PATH = ROOT / "data/TCPD_GE_All_States_2026-7-26.csv.gz"
OUT_DIR = ROOT / "experiments/results"
UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126.0 Safari/537.36")

LS_TO_YEAR = {15: 2009, 16: 2014, 17: 2019}
YEAR_TO_LS = {v: k for k, v in LS_TO_YEAR.items()}
TERMS = sorted(LS_TO_YEAR)

# Title tokens stripped from names on both sides of the join (superset of
# clean_key's, adding the pre-specified Kumari and courtesy titles).
TITLE_TOKENS = {"SHRI", "SMT", "DR", "PROF", "ADV", "CAPT", "LT", "COL",
                "KUMARI", "KUM", "MISS", "MR", "MRS", "MS", "PT", "BLACK"}


def sha256_bytes(blob: bytes) -> str:
    return hashlib.sha256(blob).hexdigest()


def sha256_and_bytes(path: Path) -> tuple[str, int]:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest(), path.stat().st_size


def fetch_json(url: str) -> tuple[dict, bytes]:
    """GET JSON with a browser-like UA; retry once. Returns (payload, raw bytes)."""
    last_exc: Exception | None = None
    for attempt in (1, 2):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA,
                                                       "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=60) as resp:  # noqa: S310 - fixed API host
                raw = resp.read()
            return json.loads(raw.decode("utf-8")), raw
        except Exception as exc:  # noqa: BLE001 - retry once, then surface
            last_exc = exc
            if attempt == 1:
                time.sleep(2)
    raise RuntimeError(f"Failed to fetch {url} after one retry: {last_exc}") from last_exc


def fetch_paginated(url_template: str, record_key: str, meta_key: str) -> tuple[list[dict], list[dict]]:
    """Fetch all pages of one endpoint slice; return (records, per-request log entries)."""
    records: list[dict] = []
    log: list[dict] = []
    page = 1
    total_pages = None
    while total_pages is None or page <= total_pages:
        url = url_template.format(page=page)
        payload, raw = fetch_json(url)
        meta = payload.get(meta_key, {}) or {}
        total_pages = int(meta.get("totalPages") or 1)
        page_records = payload.get(record_key, []) or []
        records.extend(page_records)
        log.append({"url": url, "page": page,
                    "total_pages": total_pages, "records": int(len(page_records)),
                    "bytes": len(raw), "sha256": sha256_bytes(raw),
                    "total_elements": meta.get("totalElements")})
        page += 1
    return records, log


def ensure_sources() -> tuple[dict, dict]:
    """Load the Sansad raw caches, fetching and caching them when missing."""
    caches: dict[str, dict] = {}
    # Committees (combined cache across terms/statuses).
    if COMMITTEE_CACHE.exists():
        caches["committees"] = json.loads(COMMITTEE_CACHE.read_bytes().decode("utf-8"))
    else:
        all_records: list[dict] = []
        requests: list[dict] = []
        for term in TERMS:
            for status in ("Member", "Chairperson"):
                recs, log = fetch_paginated(
                    COMMITTEE_URL.format(term=term, status=status, page="{page}"),
                    "records", "_metadata")
                for r in recs:
                    r = dict(r)
                    r["_ls_term"] = term
                    r["_status_query"] = status
                    all_records.append(r)
                requests.extend(log)
        caches["committees"] = {"records": all_records, "requests": requests}
        COMMITTEE_CACHE.parent.mkdir(parents=True, exist_ok=True)
        COMMITTEE_CACHE.write_text(json.dumps(caches["committees"], ensure_ascii=False),
                                   encoding="utf-8")
    # Member directory (combined cache across terms).
    if DIRECTORY_CACHE.exists():
        caches["directory"] = json.loads(DIRECTORY_CACHE.read_bytes().decode("utf-8"))
    else:
        all_records = []
        requests = []
        for term in TERMS:
            recs, log = fetch_paginated(
                DIRECTORY_URL.format(term=term, page="{page}"),
                "membersDtoList", "metaDatasDto")
            for r in recs:
                r = dict(r)
                r["_ls_term"] = term
                all_records.append(r)
            requests.extend(log)
        caches["directory"] = {"records": all_records, "requests": requests}
        DIRECTORY_CACHE.parent.mkdir(parents=True, exist_ok=True)
        DIRECTORY_CACHE.write_text(json.dumps(caches["directory"], ensure_ascii=False),
                                   encoding="utf-8")
    return caches["committees"], caches["directory"]


def strip_titles(key: str) -> str:
    return " ".join(t for t in key.split() if t not in TITLE_TOKENS)


def name_key(value: object) -> str:
    """clean_key plus title-token stripping (incl. Kumari), both join sides."""
    return strip_titles(clean_key(value))


def sansad_name_key(raw_name: object) -> str:
    """'Surname, Title Firstname' -> TCPD form: given-names first, surname last.

    The segment before the first comma is the surname; tokens after the comma
    (minus titles) precede it. Without a comma the cleaned name is used as-is.
    """
    if pd.isna(raw_name):
        return ""
    text = str(raw_name).strip()
    if "," in text:
        surname, rest = text.split(",", 1)
        tokens = re.findall(r"[A-Za-z0-9]+", rest) + re.findall(r"[A-Za-z0-9]+", surname)
        return strip_titles(clean_key(" ".join(tokens)))
    return name_key(text)


def load_ge_winners() -> tuple[pd.DataFrame, dict]:
    """GE winner rows (Position==1) keyed for the roster join; audit counts returned."""
    ge = pd.read_csv(GE_PATH, low_memory=False,
                     usecols=["pid", "Year", "Position", "Candidate",
                              "Constituency_Name", "Party"])
    ge = ge[ge["Year"].isin(list(LS_TO_YEAR.values()))].copy()
    ge["pid"] = ge["pid"].astype(str)
    winners = ge[pd.to_numeric(ge["Position"], errors="coerce") == 1].copy()
    winners["NAME_K"] = winners["Candidate"].map(name_key)
    winners["CONST_K"] = winners["Constituency_Name"].map(name_key)
    winners["PARTY_K"] = winners["Party"].map(name_key)
    winners = winners[winners["NAME_K"].ne("") & winners["CONST_K"].ne("")]
    return winners, {"ge_rows_terms": int(len(ge)), "ge_winner_rows_terms": int(len(winners))}


def build_roster(committees: dict, directory: dict) -> tuple[pd.DataFrame, dict]:
    """Collapse committee records to person-terms enriched from the directory."""
    records = pd.DataFrame(committees["records"])
    dir_records = pd.DataFrame(directory["records"])

    # Directory: one row per (term, mpsno) -- first occurrence wins, duplicates counted.
    dir_records["mpsno_str"] = dir_records["mpsno"].astype(str).str.strip()
    dir_records["_ls_term"] = pd.to_numeric(dir_records["_ls_term"], errors="coerce").astype(int)
    dir_dupes = int(dir_records.duplicated(subset=["_ls_term", "mpsno_str"]).sum())
    directory_dedup = dir_records.drop_duplicates(subset=["_ls_term", "mpsno_str"], keep="first")
    directory_coverage = {
        str(int(term)): {
            "directory_records": int((dir_records["_ls_term"] == term).sum()),
            "directory_unique_mpsno": int(directory_dedup.loc[directory_dedup["_ls_term"] == term, "mpsno_str"].nunique()),
        } for term in TERMS
    }
    dir_lookup = {
        (int(r["_ls_term"]), str(r["mpsno_str"])): r
        for _, r in directory_dedup.iterrows()
    }

    records["_ls_term"] = pd.to_numeric(records["_ls_term"], errors="coerce").astype(int)
    records["memberId_str"] = records["memberId"].astype(str).str.strip()
    records["status_clean"] = records["status"].astype(str).str.strip()
    records["NAME_K"] = records["memberName"].map(sansad_name_key)
    records["YEAR"] = records["_ls_term"].map(LS_TO_YEAR)
    records["committee_key"] = records["committeeCode"].where(
        records["committeeCode"].notna(), records["committeeName"]).astype(str)

    def first_real(values: pd.Series) -> str:
        for v in values:
            s = "" if pd.isna(v) else str(v).strip()
            if s:
                return s
        return ""

    grouped = records.groupby(["_ls_term", "memberId_str"], sort=True)
    roster = grouped.agg(
        member_name=("memberName", first_real),
        year=("YEAR", "first"),
        name_k=("NAME_K", lambda s: first_real(s)),
        n_records=("status_clean", "size"),
        n_committees=("committee_key", "nunique"),
        is_chairperson=("status_clean", lambda s: int(s.str.lower().eq("chairperson").any())),
    ).reset_index()
    roster = roster.rename(columns={"_ls_term": "ls_term"})
    roster["directory_matched"] = [
        (int(t), m) in dir_lookup for t, m in zip(roster["ls_term"], roster["memberId_str"])
    ]
    roster["const_name"] = ""
    roster["party_sname"] = ""
    roster["party_fname"] = ""
    roster["state_name"] = ""
    for i, r in enumerate(roster.itertuples(index=False)):
        d = dir_lookup.get((int(r.ls_term), str(r.memberId_str)))
        if d is not None:
            roster.iat[i, roster.columns.get_loc("const_name")] = "" if pd.isna(d.constName) else str(d.constName)
            roster.iat[i, roster.columns.get_loc("party_sname")] = "" if pd.isna(d.partySname) else str(d.partySname)
            roster.iat[i, roster.columns.get_loc("party_fname")] = "" if pd.isna(d.partyFname) else str(d.partyFname)
            roster.iat[i, roster.columns.get_loc("state_name")] = "" if pd.isna(d.stateName) else str(d.stateName)
    roster["CONST_K"] = roster["const_name"].map(name_key)
    roster["PARTY_S_K"] = roster["party_sname"].map(name_key)
    roster["PARTY_F_K"] = roster["party_fname"].map(name_key)

    for term in TERMS:
        sub = roster[roster["ls_term"] == term]
        directory_coverage[str(term)].update({
            "roster_person_terms": int(len(sub)),
            "roster_records": int((records["_ls_term"] == term).sum()),
            "roster_directory_matched_person_terms": int(sub["directory_matched"].sum()),
            "roster_directory_match_rate": float(sub["directory_matched"].mean()) if len(sub) else float("nan"),
        })
    house_by_term = {
        str(int(term)): {str(h).strip(): int(n) for h, n in
                         grp.groupby(grp["house"].astype(str).str.strip()).size().items()}
        for term, grp in records.groupby(records["_ls_term"])
    }
    stats = {
        "committee_records_by_house_term": house_by_term,
        "committee_records_total": int(len(records)),
        "roster_person_terms_total": int(len(roster)),
        "roster_directory_matched_person_terms": int(roster["directory_matched"].sum()),
        "directory_duplicate_mpsno_rows_dropped": dir_dupes,
        "directory_coverage_by_term": directory_coverage,
    }
    return roster, stats


def match_roster_to_winners(roster: pd.DataFrame, winners_ge: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Match directory-enriched roster person-terms to GE winners.

    Key: normalised name + constituency + year. Party tiebreak when >= 2
    distinct pids. Still-ambiguous person-terms are dropped and counted.
    Returns one row per matched (pid, year) with committee outcomes.
    """
    eligible = roster[roster["directory_matched"]
                      & roster["name_k"].ne("") & roster["CONST_K"].ne("")].copy()
    # Index GE winners by (name, const, year) -> distinct pids (+ rows).
    ge_index: dict[tuple[str, str, int], pd.DataFrame] = {}
    for key, grp in winners_ge.groupby(["NAME_K", "CONST_K", "Year"], sort=False):
        ge_index[(str(key[0]), str(key[1]), int(key[2]))] = grp

    matched_rows: list[dict] = []
    n_no_directory = int((~roster["directory_matched"]).sum())
    n_no_key = int((roster["directory_matched"]
                    & (roster["name_k"].eq("") | roster["CONST_K"].eq(""))).sum())
    n_unmatched = 0
    n_ambiguous_dropped = 0
    n_party_tiebreak_rescued = 0
    ambiguous_pids: set[tuple[str, int]] = set()
    for r in eligible.itertuples(index=False):
        grp = ge_index.get((str(r.name_k), str(r.CONST_K), int(r.year)))
        if grp is None or len(grp) == 0:
            n_unmatched += 1
            continue
        pids = set(grp["pid"].astype(str))
        tiebreak = 0
        if len(pids) > 1:
            party_hits = grp[grp["PARTY_K"].isin({str(r.PARTY_S_K), str(r.PARTY_F_K)}) - {""}]
            party_pids = set(party_hits["pid"].astype(str)) if len(party_hits) else set()
            if len(party_pids) == 1:
                pids = party_pids
                tiebreak = 1
                n_party_tiebreak_rescued += 1
                grp = party_hits
            else:
                n_ambiguous_dropped += 1
                ambiguous_pids |= {(p, int(r.year)) for p in pids}
                continue
        pid = next(iter(pids))
        ge_row = grp.iloc[0]
        matched_rows.append({
            "pid": pid, "year": int(r.year), "ls_term": int(r.ls_term),
            "memberId": str(r.memberId_str), "member_name_sansad": str(r.member_name),
            "name_key": str(r.name_k), "constituency_sansad": str(r.const_name),
            "party_directory_sname": str(r.party_sname), "party_directory_fname": str(r.party_fname),
            "candidate_ge": str(ge_row["Candidate"]), "party_ge": str(ge_row["Party"]),
            "party_tiebreak_used": int(tiebreak),
            "n_committee_records": int(r.n_records),
            "n_committees": int(r.n_committees),
            "is_chairperson": int(r.is_chairperson),
        })
    matched = pd.DataFrame(matched_rows)
    # A pid+year could in principle appear via two roster person-terms
    # (e.g. duplicate memberIds); keep the richest record deterministically.
    if len(matched):
        matched = (matched.sort_values(["pid", "year", "memberId"])
                   .drop_duplicates(subset=["pid", "year"], keep="first")
                   .reset_index(drop=True))
    stats = {
        "roster_person_terms_without_directory": n_no_directory,
        "roster_person_terms_directory_but_no_name_or_const_key": n_no_key,
        "roster_person_terms_unmatched_to_ge_winners": int(n_unmatched),
        "roster_person_terms_ambiguous_dropped": int(n_ambiguous_dropped),
        "roster_person_terms_party_tiebreak_rescued": int(n_party_tiebreak_rescued),
        "roster_matched_person_terms": int(len(matched)),
        "ambiguous_candidate_pid_years": sorted(f"{p}:{y}" for p, y in ambiguous_pids),
        "n_ambiguous_candidate_pid_years": int(len(ambiguous_pids)),
    }
    return matched, stats


def fit_models(sample: pd.DataFrame, chair_events: int) -> tuple[pd.DataFrame, dict]:
    """Logit any_member, OLS n_committees, logit chairperson (events>=20)."""
    rows: list[dict] = []
    headline: dict = {}
    year_dummies = pd.get_dummies(sample["year"].astype(int), prefix="YEAR",
                                  drop_first=True, dtype=float)
    base = pd.concat([sample[["capability", "female"]].astype(float).reset_index(drop=True),
                      year_dummies.reset_index(drop=True)], axis=1)

    specs = [("any_member", "logit"), ("n_committees", "ols"),
             ("chairperson", "logit" if chair_events >= 20 else "counts_only")]
    for outcome, model_name in specs:
        y = sample[outcome].astype(float).reset_index(drop=True)
        n_events = int((y > 0).sum()) if outcome != "n_committees" else int((y > 0).sum())
        female_events = int(sample.loc[sample["female"] == 1, outcome].gt(0).sum()) \
            if outcome != "n_committees" else int(sample.loc[sample["female"] == 1, outcome].sum())
        entry: dict = {"n": int(len(sample)), "events_gt0": n_events,
                       "female_events": female_events,
                       "model_run": model_name != "counts_only"}
        if model_name == "counts_only":
            entry["counts_only_reason"] = "chairperson events < 20; counts only per pre-specification"
            headline[outcome] = entry
            continue
        x_frame = drop_redundant_columns(base.copy(), keep=["capability"])
        x = sm.add_constant(x_frame, has_constant="add")
        fit = sm.Logit(y, x).fit(cov_type="HC1", disp=0) if model_name == "logit" \
            else sm.OLS(y, x).fit(cov_type="HC1")
        for term in x.columns:
            coef, se, p = float(fit.params[term]), float(fit.bse[term]), float(fit.pvalues[term])
            rows.append({
                "outcome": outcome, "model": model_name, "term": term,
                "coef": coef, "se": se, "p_value": p,
                "coef_ci_lo": coef - 1.959964 * se, "coef_ci_hi": coef + 1.959964 * se,
                "odds_ratio": float(np.exp(coef)) if model_name == "logit" else np.nan,
                "or_ci_lo": float(np.exp(coef - 1.959964 * se)) if model_name == "logit" else np.nan,
                "or_ci_hi": float(np.exp(coef + 1.959964 * se)) if model_name == "logit" else np.nan,
                "n": int(len(sample)), "events": n_events, "female_events": female_events,
            })
        for focus in ("capability", "female"):
            if focus in fit.params:
                entry[focus] = {
                    "coef": float(fit.params[focus]), "se": float(fit.bse[focus]),
                    "p_value": float(fit.pvalues[focus]),
                    "coef_ci_lo": float(fit.params[focus] - 1.959964 * fit.bse[focus]),
                    "coef_ci_hi": float(fit.params[focus] + 1.959964 * fit.bse[focus]),
                    "odds_ratio": float(np.exp(fit.params[focus])) if model_name == "logit" else None,
                    "or_ci_lo": float(np.exp(fit.params[focus] - 1.959964 * fit.bse[focus])) if model_name == "logit" else None,
                    "or_ci_hi": float(np.exp(fit.params[focus] + 1.959964 * fit.bse[focus])) if model_name == "logit" else None,
                }
        headline[outcome] = entry
    return pd.DataFrame(rows), headline


def main() -> None:
    for path in (VALIDATION_PATH, GE_PATH):
        if not path.exists():
            raise FileNotFoundError(f"Missing input {path}")
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    committees_cache, directory_cache = ensure_sources()
    validation = pd.read_csv(VALIDATION_PATH, low_memory=False)
    ge_winners, ge_stats = load_ge_winners()

    # Winner pool: validation rows in 2009/2014/2019 with GE Position==1 on pid+Year.
    ge_by_pid_year = ge_winners.groupby([ge_winners["pid"].astype(str),
                                         ge_winners["Year"].astype(int)], sort=False).size() \
        .rename("n_ge_winner_rows").reset_index()
    winner_keys = {(str(r.pid), int(r.Year)) for r in ge_by_pid_year.itertuples(index=False)}
    val = validation.copy()
    val["pid"] = val["pid"].astype(str)
    val = val[val["Year"].isin(list(YEAR_TO_LS))].copy()
    val["is_winner"] = [(p, int(y)) in winner_keys for p, y in zip(val["pid"], val["Year"])]
    winners = val[val["is_winner"]].copy()
    # One row per winner pid+year (validation is already at that grain; guard anyway).
    winners = winners.drop_duplicates(subset=["pid", "Year"], keep="first")

    roster, roster_stats = build_roster(committees_cache, directory_cache)
    matched, match_stats = match_roster_to_winners(roster, ge_winners)

    data = pd.DataFrame({
        "pid": winners["pid"].astype(str).values,
        "year": winners["Year"].astype(int).values,
        "ls_term": winners["Year"].map(YEAR_TO_LS).astype(int).values,
        "female": winners["FEMALE"].astype(int).values,
        "capability": pd.to_numeric(winners["CAPABILITY"], errors="coerce").values,
    })
    match_idx = {(str(r.pid), int(r.year)): r for r in matched.itertuples(index=False)} \
        if len(matched) else {}
    ambiguous_set = set()
    for item in match_stats["ambiguous_candidate_pid_years"]:
        p, y = item.rsplit(":", 1)
        ambiguous_set.add((p, int(y)))
    def mget(row, field, default=""):
        m = match_idx.get((row["pid"], int(row["year"])))
        return getattr(m, field) if m is not None and hasattr(m, field) else default

    data["committee_matched"] = [(p, int(y)) in match_idx for p, y in zip(data["pid"], data["year"])]
    data["any_member"] = data["committee_matched"].astype(int)
    data["n_committees"] = [int(mget(r, "n_committees", 0)) if r["committee_matched"] else 0
                            for _, r in data.iterrows()]
    data["chairperson"] = [int(mget(r, "is_chairperson", 0)) if r["committee_matched"] else 0
                           for _, r in data.iterrows()]
    data["directory_matched"] = data["committee_matched"]
    data["ambiguous_candidate"] = [(p, int(y)) in ambiguous_set
                                   for p, y in zip(data["pid"], data["year"])]
    data["matched_member_id"] = [mget(r, "memberId", "") for _, r in data.iterrows()]
    data["member_name_sansad"] = [mget(r, "member_name_sansad", "") for _, r in data.iterrows()]
    data["candidate_ge"] = [mget(r, "candidate_ge", "") for _, r in data.iterrows()]
    data["constituency_sansad"] = [mget(r, "constituency_sansad", "") for _, r in data.iterrows()]
    data["party_directory"] = [mget(r, "party_directory_sname", "") for _, r in data.iterrows()]
    data["party_ge"] = [mget(r, "party_ge", "") for _, r in data.iterrows()]
    data["party_tiebreak_used"] = [int(mget(r, "party_tiebreak_used", 0)) if r["committee_matched"] else 0
                                   for _, r in data.iterrows()]
    data["n_committee_records"] = [int(mget(r, "n_committee_records", 0)) if r["committee_matched"] else 0
                                   for _, r in data.iterrows()]

    modelled = data[data["capability"].notna()].copy()
    chair_events = int(modelled["chairperson"].sum())
    summary, headline = fit_models(modelled, chair_events)

    female_winners = data[data["female"] == 1]
    female_matches = int(female_winners["any_member"].sum())
    winner_join_rate = float(data["committee_matched"].mean()) if len(data) else float("nan")
    female_join_rate = float(female_winners["committee_matched"].mean()) \
        if len(female_winners) else float("nan")
    infeasible = bool(female_matches < 10 or winner_join_rate < 0.50)
    verdict = "INFEASIBLE-AS-SPECIFIED" if infeasible else "FEASIBLE-AS-SPECIFIED"

    data.to_csv(OUT_DIR / "committee_validation_dataset.csv", index=False)
    summary.to_csv(OUT_DIR / "committee_validation_summary.csv", index=False)

    def cache_source(path: Path, cache: dict, kind: str) -> dict:
        sha, nbytes = sha256_and_bytes(path)
        return {
            "kind": kind, "path": str(path.relative_to(ROOT)),
            "bytes": int(nbytes), "sha256": sha,
            "records": int(len(cache.get("records", []))),
            "requests": cache.get("requests", []),
        }

    sources = [
        cache_source(COMMITTEE_CACHE, committees_cache, "committee_members"),
        cache_source(DIRECTORY_CACHE, directory_cache, "member_directory"),
        {"kind": "validation_dataset", "path": str(VALIDATION_PATH.relative_to(ROOT)),
         "bytes": int(VALIDATION_PATH.stat().st_size),
         "sha256": sha256_and_bytes(VALIDATION_PATH)[0],
         "rows": int(len(validation))},
        {"kind": "tcpd_ge", "path": str(GE_PATH.relative_to(ROOT)),
         "bytes": int(GE_PATH.stat().st_size),
         "sha256": sha256_and_bytes(GE_PATH)[0], **ge_stats},
    ]
    by_year_female = (data.groupby(["year", "female"], sort=True)
                      .agg(n_winners=("pid", "size"),
                           n_committee_matched=("committee_matched", "sum"),
                           n_any_member=("any_member", "sum"),
                           n_chairperson=("chairperson", "sum"),
                           total_committees=("n_committees", "sum"))
                      .reset_index())
    by_year_female["join_rate"] = by_year_female["n_committee_matched"] / by_year_female["n_winners"]

    match_rates = {
        "winner_rows_by_year": {str(int(k)): int(v) for k, v in data["year"].value_counts().sort_index().items()},
        "winner_rows": int(len(data)),
        "winner_unique_pids": int(data["pid"].nunique()),
        "winner_join_rate_overall": winner_join_rate,
        "female_winners": int(len(female_winners)),
        "female_committee_matches": female_matches,
        "female_winner_join_rate": female_join_rate,
        "ambiguous_candidate_winners": int(data["ambiguous_candidate"].sum()),
        "any_member_events": int(data["any_member"].sum()),
        "chairperson_events": chair_events,
        "committee_matched": int(data["committee_matched"].sum()),
        **roster_stats, **match_stats,
    }
    manifest = {
        "environment": environment_info(),
        "sources": sources,
        "definitions": {
            "pre_specification": ("Among source-election winners, capability positively predicts "
                                  "committee appointment in the source term; female coefficient "
                                  "reported alongside. Distinct construct from cabinet appointment."),
            "terms_included": {str(k): v for k, v in sorted(LS_TO_YEAR.items())},
            "terms_excluded": {
                "14 (2004)": "Sansad API returns only 7 committee records (sparse); excluded",
                "18 (2024)": "outside/incomplete relative to the 2004-2019 validation panel; excluded",
            },
            "term_17_2019_note": ("LS17 (2019) roster/directory are fetched and reported, but the "
                                  "validation dataset contains no 2019 source rows (CAPABILITY requires "
                                  "next-election performance and the panel ends in 2019), so no 2019 "
                                  "winners enter the models; effective winner terms are 2009 and 2014"),
            "outcomes": {
                "any_member": "any Member or Chairperson committee spell in source term",
                "n_committees": "distinct committeeCode values per winner in source term",
                "chairperson": "any Chairperson-status committee spell in source term",
            },
            "winner_rule": "validation pid+Year with GE Position==1 in 2009/2014/2019 (mirrors convergent_validation)",
            "capability": "CAPABILITY (party-normalized vote-share residual) from tcpd_future_performance_validation_dataset.csv",
            "join_rule": ("roster memberId -> directory mpsno (same term) for constituency/party; "
                          "sansad_name_key (comma-surname reversal, title stripping) + clean_key(constituency) "
                          "+ election year == GE winner name/const/year; party tiebreak only if >=2 distinct pids; "
                          "still-ambiguous dropped and counted"),
            "models": ("Logit HC1 any_member ~ capability + female + year FE (2009 ref); "
                       "OLS HC1 n_committees same regressors; Logit chairperson same regressors if events>=20 else counts only"),
            "feasibility_rule": "INFEASIBLE-AS-SPECIFIED if female committee matches < 10 or winner join rate < 50%",
        },
        "match_rates": match_rates,
        "selection_table_year_x_female": by_year_female.to_dict(orient="records"),
        "headline_winner_models": headline,
        "verdict": verdict,
        "feasibility": {
            "female_committee_matches": female_matches,
            "female_matches_below_10": bool(female_matches < 10),
            "winner_join_rate": winner_join_rate,
            "winner_join_rate_below_50pct": bool(winner_join_rate < 0.50),
        },
    }
    (OUT_DIR / "committee_validation_manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    print(json.dumps({"match_rates": match_rates, "headline": headline,
                      "verdict": verdict}, indent=2))
    print(f"winners_n={len(data)} modelled_n={len(modelled)} chair_events={chair_events}")
    print("Saved committee_validation outputs.")


if __name__ == "__main__":
    main()
