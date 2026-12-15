"""w1-w3-cpc.csv의 출원인·CPC 분포를 계산한다."""

from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

import pandas as pd

CSV = Path("/mnt/e/patent-tod/05_data/agri/w1-w3-cpc.csv")
OUT = Path("/mnt/e/patent-tod/05_data/agri/w1-w3-cpc/distribution.json")
DETAIL_CSV = Path("/mnt/e/patent-tod/05_data/agri/weeding-patents-detail-2004-2026-simplefamily.csv")
WIDE_CN = Path("/mnt/e/patent-tod/05_data/agri/cn-weeding-patents-2004-2026-simplefamily.csv")
WIDE_EX = Path("/mnt/e/patent-tod/05_data/agri/not-cn-weeding-patents-2004-2026-simplefamily.csv")

CPC_SPLIT = re.compile(r";;")
CORE = ("A01B39", "A01M21/02", "A01B1/16")
W2_CLASS = ("A01B13/02", "A01B13", "A01B49")
HOE = ("A01B1/06", "A01B1/08", "A01B1/10")

AGROCHEM = {
    "DOW AGROSCIENCES",
    "DOW GLOBAL TECHNOLOGIES",
    "CORTEVA AGRISCIENCE",
    "SYNGENTA",
    "SYNGENTA CROP PROTECTION",
    "SYNGENTA PARTICIPATIONS",
    "SUMITOMO CHEMICAL",
    "BAYER CROPSCIENCE",
    "BAYER INTELLECTUAL PROPERTY",
    "MONSANTO TECHNOLOGY",
    "MONSANTO",
    "BASF",
    "BASF SE",
    "ADAMA MAKHTESHIM",
    "FMC",
    "FMC CORP",
    "NIPPON SODA",
    "ISHIHARA SANGYO",
    "KUMIAI CHEMICAL",
    "KUMIAI CHEMICAL INDUSTRY",
    "NIHON NOHYAKU",
    "UPL",
    "UPL LTD",
    "NUTRICHEM",
    "JIANGSU YANGNONG",
    "ZHEJIANG CHEM",
}

DEVICE_HINT = (
    "KUBOTA", "YANMAR", "ISEKI", "CLAAS", "AMAZONEN", "AMAZONE", "KVERNELAND",
    "LEMKEN", "HORSCH", "JOHN DEERE", "DEERE", "CNH", "CASE IH", "KUHN",
    "MASCHIO", "NAIO", "ECO ROBOTIX", "FARMDR", "SAMSUNG", "ZOOMLION",
)


def split_cpc(raw: str) -> list[str]:
    if not isinstance(raw, str) or not raw.strip():
        return []
    seen = []
    for part in CPC_SPLIT.split(raw):
        code = part.strip().replace(" ", "")
        if code and code not in seen:
            seen.append(code)
    return seen


def main_group(code: str) -> str:
    # A01B39/18 -> A01B39, A01N43/40 -> A01N43, A01B1/16 -> A01B1
    m = re.match(r"^([A-HY]\d{2}[A-Z]\d+)", code)
    return m.group(1) if m else code


def subclass(code: str) -> str:
    m = re.match(r"^([A-HY]\d{2}[A-Z])", code)
    return m.group(1) if m else code


def first_applicant(raw: str) -> str:
    if not isinstance(raw, str) or not raw.strip():
        return "(없음)"
    return raw.split(";;")[0].strip() or "(없음)"


def all_applicants(raw: str) -> list[str]:
    if not isinstance(raw, str) or not raw.strip():
        return []
    return [p.strip() for p in raw.split(";;") if p.strip()]


def has_prefix(codes: list[str], prefix: str) -> bool:
    return any(c.startswith(prefix) for c in codes)


def load_ids(path: Path, col: str = "Lens ID") -> set[str]:
    if not path.exists():
        return set()
    df = pd.read_csv(path, usecols=[col], low_memory=False)
    return set(df[col].astype(str))


def family_ids(df: pd.DataFrame) -> set[str]:
    ids: set[str] = set()
    for raw in df["Simple Family Members"].fillna("").astype(str):
        for part in raw.split(";;"):
            pid = part.strip()
            if pid:
                ids.add(pid)
    ids.update(df["Lens ID"].astype(str))
    return ids


def classify_bucket(codes: list[str], title: str, abstract: str) -> str:
    a01n = has_prefix(codes, "A01N")
    a01m7 = has_prefix(codes, "A01M7") or has_prefix(codes, "A01C")
    core = any(has_prefix(codes, p) for p in CORE)
    a01b = has_prefix(codes, "A01B")
    a01m21 = has_prefix(codes, "A01M21")
    vision = any(has_prefix(codes, p) for p in ("G06V", "G06T", "G06K", "G06N", "G05B", "G05D"))
    robot = has_prefix(codes, "B25J") or has_prefix(codes, "B64C") or has_prefix(codes, "B64U")
    harvest = has_prefix(codes, "A01D")
    text = f"{title} {abstract}".lower()
    weed_word = any(w in text for w in ("weed", "weeder", "weeding", "hoe", "hoeing"))
    if a01n and not core and not a01m21 and not a01b:
        return "A01N 조성물·제제, 핵심 제초 분류 없음"
    if a01n:
        return "A01N이 있고 토양·기계 분류도 있음"
    if core:
        return "핵심 제초 분류 A01B39 / A01M21/02 / A01B1/16"
    if a01b or a01m21:
        return "토양·기계 제초 분류, 핵심 세 칸은 아님"
    if robot or vision:
        return "로봇·비전·제어, 제초 분류 약함"
    if harvest:
        return "수확 A01D"
    if weed_word:
        return "단어만, 제초 분류 없음"
    return "기타"


def main() -> None:
    df = pd.read_csv(CSV, low_memory=False)
    n = len(df)
    df["first_app"] = df["Applicants"].map(first_applicant)
    df["cpc_list"] = df["CPC Classifications"].map(split_cpc)
    df["mg"] = df["cpc_list"].map(lambda xs: sorted({main_group(c) for c in xs}))
    df["sc"] = df["cpc_list"].map(lambda xs: sorted({subclass(c) for c in xs}))
    df["bucket"] = [
        classify_bucket(codes, str(t or ""), str(a or ""))
        for codes, t, a in zip(df["cpc_list"], df["Title"], df["Abstract"])
    ]

    first_counts = df["first_app"].value_counts()
    all_app_counts: Counter[str] = Counter()
    for raw in df["Applicants"]:
        all_app_counts.update(all_applicants(raw) or ["(없음)"])

    mg_counts: Counter[str] = Counter()
    sc_counts: Counter[str] = Counter()
    for mgs, scs in zip(df["mg"], df["sc"]):
        mg_counts.update(mgs)
        sc_counts.update(scs)

    # presence flags
    flags = {
        "A01N": int(df["cpc_list"].map(lambda xs: has_prefix(xs, "A01N")).sum()),
        "A01B": int(df["cpc_list"].map(lambda xs: has_prefix(xs, "A01B")).sum()),
        "A01B39": int(df["cpc_list"].map(lambda xs: has_prefix(xs, "A01B39")).sum()),
        "A01M21": int(df["cpc_list"].map(lambda xs: has_prefix(xs, "A01M21")).sum()),
        "A01M21/02": int(df["cpc_list"].map(lambda xs: has_prefix(xs, "A01M21/02")).sum()),
        "A01B1/16": int(df["cpc_list"].map(lambda xs: has_prefix(xs, "A01B1/16")).sum()),
        "A01B1/06": int(df["cpc_list"].map(lambda xs: has_prefix(xs, "A01B1/06")).sum()),
        "A01B13/02": int(df["cpc_list"].map(lambda xs: has_prefix(xs, "A01B13/02")).sum()),
        "A01B13": int(df["cpc_list"].map(lambda xs: has_prefix(xs, "A01B13")).sum()),
        "A01B49": int(df["cpc_list"].map(lambda xs: has_prefix(xs, "A01B49")).sum()),
        "A01D": int(df["cpc_list"].map(lambda xs: has_prefix(xs, "A01D")).sum()),
        "A01M": int(df["cpc_list"].map(lambda xs: has_prefix(xs, "A01M")).sum()),
        "A01C": int(df["cpc_list"].map(lambda xs: has_prefix(xs, "A01C")).sum()),
        "A01M7": int(df["cpc_list"].map(lambda xs: has_prefix(xs, "A01M7")).sum()),
        "G06V": int(df["cpc_list"].map(lambda xs: has_prefix(xs, "G06V")).sum()),
        "G06N": int(df["cpc_list"].map(lambda xs: has_prefix(xs, "G06N")).sum()),
        "G06T": int(df["cpc_list"].map(lambda xs: has_prefix(xs, "G06T")).sum()),
        "B25J": int(df["cpc_list"].map(lambda xs: has_prefix(xs, "B25J")).sum()),
        "B64U": int(df["cpc_list"].map(lambda xs: has_prefix(xs, "B64U")).sum()),
        "core_any": int(df["cpc_list"].map(lambda xs: any(has_prefix(xs, p) for p in CORE)).sum()),
        "A01N_only_no_core": int(df["cpc_list"].map(
            lambda xs: has_prefix(xs, "A01N") and not any(has_prefix(xs, p) for p in CORE)
        ).sum()),
        "A01N_and_no_A01B_A01M21": int(df["cpc_list"].map(
            lambda xs: has_prefix(xs, "A01N") and not has_prefix(xs, "A01B") and not has_prefix(xs, "A01M21")
        ).sum()),
        "no_A01N_no_A01B_no_A01M21": int(df["cpc_list"].map(
            lambda xs: not has_prefix(xs, "A01N") and not has_prefix(xs, "A01B") and not has_prefix(xs, "A01M21")
        ).sum()),
    }

    bucket_counts = df["bucket"].value_counts().to_dict()

    # heatmap: top first applicants x top main groups
    top_apps = first_counts.head(18).index.tolist()
    top_mgs = [k for k, _ in mg_counts.most_common(16)]
    heat = []
    for app in top_apps:
        sub = df[df["first_app"] == app]
        row = {"applicant": app, "n": int(len(sub)), "jurisdiction_cn": int((sub["Jurisdiction"] == "CN").sum())}
        for mg in top_mgs:
            row[mg] = int(sub["mg"].map(lambda xs, mg=mg: mg in xs).sum())
        heat.append(row)

    # applicant × bucket
    app_bucket = []
    for app in top_apps:
        sub = df[df["first_app"] == app]
        rec = {"applicant": app, "n": int(len(sub))}
        rec.update({b: int((sub["bucket"] == b).sum()) for b in bucket_counts})
        rec["A01N"] = int(sub["cpc_list"].map(lambda xs: has_prefix(xs, "A01N")).sum())
        rec["core"] = int(sub["cpc_list"].map(lambda xs: any(has_prefix(xs, p) for p in CORE)).sum())
        rec["CN"] = int((sub["Jurisdiction"] == "CN").sum())
        app_bucket.append(rec)

    # jurisdiction
    jur = df["Jurisdiction"].value_counts().to_dict()
    doc_type = df["Document Type"].value_counts().to_dict()

    # overlap with already mapped detail set and wide set, by family members
    this_fam = family_ids(df)
    this_ids = set(df["Lens ID"].astype(str))
    detail = load_ids(DETAIL_CSV)
    wide = load_ids(WIDE_CN) | load_ids(WIDE_EX)
    overlap = {
        "detail_lens_in_cpc_file": len(detail & this_ids),
        "detail_lens_total": len(detail),
        "wide_lens_in_cpc_file": len(wide & this_ids),
        "wide_lens_total": len(wide),
        "cpc_families_touching_detail_family": int(df["Simple Family Members"].fillna("").map(
            lambda s: bool(set(p.strip() for p in str(s).split(";;") if p.strip()) & detail)
            or False
        ).sum()),
    }
    # better family overlap: any member of this family appears as Lens ID in detail/wide
    detail_fam = set()
    if DETAIL_CSV.exists():
        ddf = pd.read_csv(DETAIL_CSV, usecols=["Lens ID", "Simple Family Members"], low_memory=False)
        detail_fam = family_ids(ddf)
    wide_fam = set()
    for p in (WIDE_CN, WIDE_EX):
        if p.exists():
            wdf = pd.read_csv(p, usecols=["Lens ID", "Simple Family Members"], low_memory=False)
            wide_fam |= family_ids(wdf)

    def touches(row_members, lens_id, other: set[str]) -> bool:
        mem = {p.strip() for p in str(row_members or "").split(";;") if p.strip()}
        mem.add(str(lens_id))
        return bool(mem & other)

    cpc_touch_detail = int(sum(touches(m, i, detail_fam) for m, i in zip(df["Simple Family Members"], df["Lens ID"])))
    cpc_touch_wide = int(sum(touches(m, i, wide_fam) for m, i in zip(df["Simple Family Members"], df["Lens ID"])))
    overlap.update({
        "cpc_families_touch_detail": cpc_touch_detail,
        "cpc_families_touch_wide": cpc_touch_wide,
        "cpc_families_outside_wide": n - cpc_touch_wide,
        "cpc_families_outside_detail": n - cpc_touch_detail,
    })

    # screen candidates
    chemical_like = df["bucket"].isin([
        "A01N 조성물·제제, 핵심 제초 분류 없음",
    ])
    device_like = ~chemical_like
    # more conservative screen: A01N and no mechanical/soil/vision weeding class
    chem_strict = df["cpc_list"].map(
        lambda xs: has_prefix(xs, "A01N")
        and not has_prefix(xs, "A01B")
        and not has_prefix(xs, "A01M21")
        and not has_prefix(xs, "A01M7")
        and not any(has_prefix(xs, p) for p in ("G06V", "G06N", "B25J", "B64U", "G05D"))
    )

    # title/abstract keyword flags for W2/W3
    ta = (df["Title"].fillna("") + " " + df["Abstract"].fillna("")).str.lower()
    w2_words = ["ridg", "furrow", "hilling", "earth-up", "earth up", "earthing up", "banking up", "bury", "burial"]
    w3_words = ["inter-row", "intra-row", "in-row", "interplant", "inter-plant", "intra-plant",
                "between plant", "between crop", "selective weeding", "crop row"]
    w2_hit = ta.map(lambda s: any(w in s for w in w2_words))
    w3_hit = ta.map(lambda s: any(w in s for w in w3_words))

    # first applicant concentration
    top10 = int(first_counts.head(10).sum())
    top20 = int(first_counts.head(20).sum())
    unique_first = int(first_counts.shape[0])

    # Chinese univ/agri academy vs company
    cn_mask = df["Jurisdiction"] == "CN"
    first_cn = df.loc[cn_mask, "first_app"]
    univ = first_cn.str.contains(r"UNIVERSITY|COLLEGE|ACADEMY|INSTITUTE|UNIV\b", case=False, regex=True)
    company_like = first_cn.str.contains(
        r"CO LTD|CO\.,|COMPANY|CORP|LIMITED|GMBH|INC\b|LLC|AG\b|BV\b|KABUSHIKI",
        case=False, regex=True,
    )

    out = {
        "n": n,
        "unique_first_applicants": unique_first,
        "top10_first_share": top10,
        "top20_first_share": top20,
        "jurisdiction": jur,
        "document_type": doc_type,
        "flags": flags,
        "buckets": bucket_counts,
        "top_first_applicants": [{"name": k, "n": int(v), "share": round(100 * v / n, 2)} for k, v in first_counts.head(30).items()],
        "top_any_applicants": [{"name": k, "n": int(v)} for k, v in all_app_counts.most_common(30)],
        "top_main_groups": [{"code": k, "n": int(v), "share": round(100 * v / n, 2)} for k, v in mg_counts.most_common(30)],
        "top_subclasses": [{"code": k, "n": int(v), "share": round(100 * v / n, 2)} for k, v in sc_counts.most_common(25)],
        "heatmap_apps": top_apps,
        "heatmap_mgs": top_mgs,
        "heatmap": heat,
        "app_bucket": app_bucket,
        "overlap": overlap,
        "screen": {
            "chemical_bucket": int(chemical_like.sum()),
            "not_chemical_bucket": int(device_like.sum()),
            "chem_strict_A01N_no_machine": int(chem_strict.sum()),
            "keep_if_drop_chem_strict": int((~chem_strict).sum()),
        },
        "keywords": {
            "w2_title_abstract": int(w2_hit.sum()),
            "w3_title_abstract": int(w3_hit.sum()),
            "w2_or_w3": int((w2_hit | w3_hit).sum()),
        },
        "cn": {
            "n": int(cn_mask.sum()),
            "univ_institute_first": int(univ.sum()),
            "company_like_first": int(company_like.sum()),
        },
        "empty_applicants": int((df["first_app"] == "(없음)").sum()),
        "cpc_empty": int(df["cpc_list"].map(len).eq(0).sum()),
    }
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({
        "n": n,
        "flags": flags,
        "buckets": bucket_counts,
        "overlap": overlap,
        "screen": out["screen"],
        "keywords": out["keywords"],
        "top_first": out["top_first_applicants"][:15],
        "top_mg": out["top_main_groups"][:15],
        "top_sc": out["top_subclasses"][:12],
        "cn": out["cn"],
        "unique_first": unique_first,
        "top10": top10,
        "top20": top20,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
