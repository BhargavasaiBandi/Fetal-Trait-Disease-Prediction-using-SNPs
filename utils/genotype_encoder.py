
# """
# utils/genotype_encoder.py — parse SNP files and encode genotypes
# SNP-aware encoding: each SNP knows its reference vs alternate allele,
# so GG for HERC2 (blue eyes) correctly encodes as 2, not 0.
# """
# import io
# import numpy as np
# import pandas as pd

# # ─────────────────────────────────────────────────
# # 10 TARGET SNPS
# # ─────────────────────────────────────────────────
# TARGET_SNPS = [
#     "rs334", "rs4988235", "rs12913832", "rs1805007", "rs1426654",
#     "rs9939609", "rs7412",  "rs429358",  "rs1801133", "rs662799",
# ]

# SNP_META = {
#     "rs334":      {"gene": "HBB",      "trait": "Sickle Cell Disease",  "category": "Disease"},
#     "rs4988235":  {"gene": "LCT",      "trait": "Lactose Tolerance",     "category": "Trait"},
#     "rs12913832": {"gene": "HERC2",    "trait": "Eye Color",             "category": "Trait"},
#     "rs1805007":  {"gene": "MC1R",     "trait": "Hair Color",            "category": "Trait"},
#     "rs1426654":  {"gene": "SLC24A5",  "trait": "Skin Pigmentation",     "category": "Trait"},
#     "rs9939609":  {"gene": "FTO",      "trait": "Obesity Risk",          "category": "Disease"},
#     "rs7412":     {"gene": "APOE",     "trait": "Alzheimer Risk",        "category": "Disease"},
#     "rs429358":   {"gene": "APOE",     "trait": "Alzheimer Risk",        "category": "Disease"},
#     "rs1801133":  {"gene": "MTHFR",    "trait": "Vitamin/Folate Def.",   "category": "Disease"},
#     "rs662799":   {"gene": "APOA5",    "trait": "Triglycerides",         "category": "Trait"},
# }

# # ── Per-SNP: which homozygous 2-letter pair = Homozygous ALTERNATE (value 2) ──
# # Biologically verified reference/alternate alleles for each SNP:
# #   rs334      HBB:     A=ref(normal),  T=alt(sickle cell)  → TT=2
# #   rs4988235  LCT:     C=ref(non-persistent), T=alt(tolerant) → TT=2
# #   rs12913832 HERC2:   A=ref(brown eye), G=alt(blue eye)   → GG=2
# #   rs1805007  MC1R:    C=ref(dark hair), T=alt(blonde/red) → TT=2
# #   rs1426654  SLC24A5: A=ref(dark skin), G=alt(light skin) → GG=2
# #   rs9939609  FTO:     T=ref(normal), A=alt(obesity risk)  → AA=2
# #   rs7412     APOE:    T=ref(e3/e4),  C=alt(e2)            → CC=2
# #   rs429358   APOE:    T=ref(e2/e3),  C=alt(e4 risk)       → CC=2
# #   rs1801133  MTHFR:   C=ref(normal), T=alt(folate risk)   → TT=2
# #   rs662799   APOA5:   T=ref(normal), G=alt(trig risk)     → GG=2
# SNP_HOM_ALT = {
#     "rs334":      "TT",
#     "rs4988235":  "TT",
#     "rs12913832": "GG",
#     "rs1805007":  "TT",
#     "rs1426654":  "GG",
#     "rs9939609":  "AA",
#     "rs7412":     "CC",
#     "rs429358":   "CC",
#     "rs1801133":  "TT",
#     "rs662799":   "GG",
# }

# # Heterozygous pairs (two different nucleotides) always → 1
# HETEROZYGOUS_PAIRS = {
#     "AG":1,"GA":1,"CT":1,"TC":1,"AT":1,"TA":1,
#     "AC":1,"CA":1,"CG":1,"GC":1,"GT":1,"TG":1,
# }

# # VCF numeric GT → encoded
# VCF_GT_MAP = {
#     "0/0":0,"0|0":0,
#     "0/1":1,"1/0":1,"0|1":1,"1|0":1,
#     "1/1":2,"1|1":2,
# }

# ENCODING_MEANING = {
#      0: "Homozygous Ref (Normal)",
#      1: "Heterozygous (Carrier)",
#      2: "Homozygous Alt (Risk/Trait)",
#     -1: "Unknown / Missing",
# }


# def encode_genotype(genotype: str, snp_id: str = "") -> int:
#     """
#     SNP-aware encode a genotype string → 0 / 1 / 2 / -1.

#     For same-letter pairs (AA, GG, TT, CC):
#       - Checks SNP_HOM_ALT to determine if it is the ALTERNATE (→2) or REFERENCE (→0)
#       - If snp_id not found, falls back to treating all same-pairs as 0

#     For heterozygous pairs (AG, CT, etc.) → always 1.
#     Supports: plain pairs (AG), slash/pipe (A/G, A|G), VCF numeric (0/1).
#     """
#     if genotype is None:
#         return -1

#     g = str(genotype).upper().strip().replace("\ufeff", "")

#     if not g or g in ("NA", "N/A", "NULL", "NONE", "--", "..", "."):
#         return -1

#     # VCF numeric GT (0/1, 1/1, 0/0)
#     if g in VCF_GT_MAP:
#         return VCF_GT_MAP[g]

#     # Slash / pipe separated alleles (A/G, A|G)
#     for sep_char in ("/", "|"):
#         if sep_char in g:
#             parts = g.split(sep_char)
#             if len(parts) == 2:
#                 a1, a2 = parts[0].strip(), parts[1].strip()
#                 combined = a1 + a2
#                 if combined in HETEROZYGOUS_PAIRS:
#                     return 1
#                 if a1 == a2:
#                     hom_alt = SNP_HOM_ALT.get(snp_id, "")
#                     return 2 if combined == hom_alt else 0
#             return -1

#     # Plain 2-character genotype (AG, CT, AA, GG ...)
#     if len(g) == 2:
#         if g in HETEROZYGOUS_PAIRS:
#             return 1
#         if g[0] == g[1]:
#             hom_alt = SNP_HOM_ALT.get(snp_id, "")
#             if hom_alt:
#                 return 2 if g == hom_alt else 0
#             # Fallback (no SNP context): all same-pair → 0
#             return 0
#         # Two different nucleotides not in het map
#         nucs = set("ACGT")
#         if g[0] in nucs and g[1] in nucs:
#             return 1
#         return -1

#     # Single nucleotide (hemizygous)
#     if len(g) == 1 and g in "ACGT":
#         return 0

#     return -1


# # ── Keep old generic encode_genotype signature for backward compat ──
# def _encode_generic(genotype: str) -> int:
#     """Legacy encoder without SNP context (used internally only)."""
#     return encode_genotype(genotype, snp_id="")


# def _detect_sep(line: str) -> str:
#     if "\t" in line:
#         return "\t"
#     return ","


# def _normalise_columns(df: pd.DataFrame) -> pd.DataFrame:
#     col_map = {}
#     for col in df.columns:
#         c = str(col).lower().strip().replace("\ufeff", "")
#         if c in ("rsid","snpid","snp_id","snp","id","name","rs_id","marker","#id"):
#             col_map[col] = "rsid"
#         elif c in ("chromosome","chrom","chr","chr_id","#chrom"):
#             col_map[col] = "chromosome"
#         elif c in ("position","pos","bp","base_pair"):
#             col_map[col] = "position"
#         elif c in ("genotype","geno","gt","alleles","allele","call"):
#             col_map[col] = "genotype"
#     return df.rename(columns=col_map)


# def parse_genotype_file(content: bytes, filename: str) -> pd.DataFrame:
#     """
#     Parse SNP genotype file (CSV / TSV / VCF).
#     Returns DataFrame with columns: rsid, chromosome, position, genotype.
#     Returns empty DataFrame on failure.
#     """
#     try:
#         # Decode (utf-8-sig strips BOM automatically)
#         try:
#             text = content.decode("utf-8-sig", errors="replace")
#         except Exception:
#             text = content.decode("latin-1", errors="replace")

#         text = text.replace("\r\n", "\n").replace("\r", "\n")
#         lines = text.splitlines()
#         if not lines:
#             return pd.DataFrame()

#         data_lines = []
#         for ln in lines:
#             stripped = ln.strip()
#             if not stripped:
#                 continue
#             if stripped.startswith("##"):
#                 continue
#             if stripped.startswith("#CHROM"):
#                 data_lines.append(stripped.lstrip("#"))
#                 continue
#             data_lines.append(stripped)

#         if not data_lines:
#             return pd.DataFrame()

#         sep    = _detect_sep(data_lines[0])
#         joined = "\n".join(data_lines)

#         try:
#             df = pd.read_csv(io.StringIO(joined), sep=sep, dtype=str, header=0)
#         except Exception:
#             return pd.DataFrame()

#         if df.empty or len(df.columns) < 2:
#             return pd.DataFrame()

#         df.columns = [str(c).strip().replace("\ufeff", "") for c in df.columns]
#         df = _normalise_columns(df)

#         if "rsid" not in df.columns or "genotype" not in df.columns:
#             cols = list(df.columns)
#             if len(cols) >= 2:
#                 rename = {}
#                 if "rsid"     not in df.columns: rename[cols[0]]  = "rsid"
#                 if "genotype" not in df.columns: rename[cols[-1]] = "genotype"
#                 df = df.rename(columns=rename)
#             else:
#                 return pd.DataFrame()

#         if "chromosome" not in df.columns: df["chromosome"] = ""
#         if "position"   not in df.columns: df["position"]   = ""

#         df["rsid"]     = df["rsid"].astype(str).str.strip().str.lower().str.replace("\ufeff","",regex=False)
#         df["genotype"] = df["genotype"].astype(str).str.strip().str.upper()

#         df = df[~df["rsid"].isin(["","nan","none"])].reset_index(drop=True)

#         return df[["rsid","chromosome","position","genotype"]]

#     except Exception as exc:
#         print(f"[genotype_encoder] parse error: {exc}")
#         return pd.DataFrame()


# def extract_snp_features(df: pd.DataFrame) -> dict:
#     """
#     Extract {rsid: encoded_value} for 10 target SNPs.
#     Uses SNP-aware encoding so GG for rs12913832 = 2 (blue eyes), not 0.
#     Missing SNP → -1.
#     """
#     features  = {}
#     rsid_col  = df["rsid"].str.lower().str.strip()
#     for snp in TARGET_SNPS:
#         match = df[rsid_col == snp.lower()]
#         if not match.empty:
#             g = str(match.iloc[0]["genotype"])
#             features[snp] = encode_genotype(g, snp_id=snp)   # SNP-aware!
#         else:
#             features[snp] = -1
#     return features


# def combine_parent_features(mother: dict, father: dict) -> "np.ndarray":
#     """Combine mother + father → model input vector (1×10)."""
#     vector = []
#     for snp in TARGET_SNPS:
#         m = mother.get(snp, 1)
#         f = father.get(snp, 1)
#         if m == -1: m = 1
#         if f == -1: f = 1
#         vector.append((m + f) / 2.0)
#     return np.array(vector, dtype=float).reshape(1, -1)


# def build_display_table(features: dict, parent_label: str = "Parent") -> pd.DataFrame:
#     rows = []
#     for snp in TARGET_SNPS:
#         val  = features.get(snp, -1)
#         meta = SNP_META[snp]
#         rows.append({
#             "SNP":     snp,
#             "Gene":    meta["gene"],
#             "Trait":   meta["trait"],
#             "Encoded": val if val != -1 else "?",
#             "Meaning": ENCODING_MEANING.get(val, "Unknown"),
#         })
#     return pd.DataFrame(rows)


# def build_combined_table(mother: dict, father: dict) -> pd.DataFrame:
#     rows = []
#     for snp in TARGET_SNPS:
#         m = mother.get(snp, -1)
#         f = father.get(snp, -1)
#         m_use = 1 if m == -1 else m
#         f_use = 1 if f == -1 else f
#         combined = (m_use + f_use) / 2.0
#         meta = SNP_META[snp]
#         rows.append({
#             "SNP":      snp,
#             "Gene":     meta["gene"],
#             "Trait":    meta["trait"],
#             "Mother":   m if m != -1 else "?",
#             "Father":   f if f != -1 else "?",
#             "Combined": round(combined, 2),
#         })
#     return pd.DataFrame(rows)







"""
utils/genotype_encoder.py — parse SNP files and encode genotypes
SNP-aware encoding: each SNP knows its reference vs alternate allele,
so GG for HERC2 (blue eyes) correctly encodes as 2, not 0.
"""
import io
import numpy as np
import pandas as pd

# ─────────────────────────────────────────────────
# 10 TARGET SNPS
# ─────────────────────────────────────────────────
TARGET_SNPS = [
    "rs334", "rs4988235", "rs12913832", "rs1805007", "rs1426654",
    "rs9939609", "rs7412",  "rs429358",  "rs1801133", "rs662799",
]

SNP_META = {
    "rs334":      {"gene": "HBB",      "trait": "Sickle Cell Disease",  "category": "Disease"},
    "rs4988235":  {"gene": "LCT",      "trait": "Lactose Tolerance",     "category": "Trait"},
    "rs12913832": {"gene": "HERC2",    "trait": "Eye Color",             "category": "Trait"},
    "rs1805007":  {"gene": "MC1R",     "trait": "Hair Color",            "category": "Trait"},
    "rs1426654":  {"gene": "SLC24A5",  "trait": "Skin Pigmentation",     "category": "Trait"},
    "rs9939609":  {"gene": "FTO",      "trait": "Obesity Risk",          "category": "Disease"},
    "rs7412":     {"gene": "APOE",     "trait": "Alzheimer Risk",        "category": "Disease"},
    "rs429358":   {"gene": "APOE",     "trait": "Alzheimer Risk",        "category": "Disease"},
    "rs1801133":  {"gene": "MTHFR",    "trait": "Vitamin/Folate Def.",   "category": "Disease"},
    "rs662799":   {"gene": "APOA5",    "trait": "Triglycerides",         "category": "Trait"},
}

# ── Per-SNP: which homozygous 2-letter pair = Homozygous ALTERNATE (value 2) ──
SNP_HOM_ALT = {
    "rs334":      "TT",
    "rs4988235":  "TT",
    "rs12913832": "GG",
    "rs1805007":  "TT",
    "rs1426654":  "GG",
    "rs9939609":  "AA",
    "rs7412":     "CC",
    "rs429358":   "CC",
    "rs1801133":  "TT",
    "rs662799":   "GG",
}

HETEROZYGOUS_PAIRS = {
    "AG":1,"GA":1,"CT":1,"TC":1,"AT":1,"TA":1,
    "AC":1,"CA":1,"CG":1,"GC":1,"GT":1,"TG":1,
}

VCF_GT_MAP = {
    "0/0":0,"0|0":0,
    "0/1":1,"1/0":1,"0|1":1,"1|0":1,
    "1/1":2,"1|1":2,
}

ENCODING_MEANING = {
     0: "Homozygous Ref (Normal)",
     1: "Heterozygous (Carrier)",
     2: "Homozygous Alt (Risk/Trait)",
    -1: "Unknown / Missing",
}


def encode_genotype(genotype: str, snp_id: str = "") -> int:
    """
    SNP-aware encode a genotype string → 0 / 1 / 2 / -1.
    (unchanged)
    """
    if genotype is None:
        return -1

    g = str(genotype).upper().strip().replace("\ufeff", "")

    if not g or g in ("NA", "N/A", "NULL", "NONE", "--", "..", "."):
        return -1

    if g in VCF_GT_MAP:
        return VCF_GT_MAP[g]

    for sep_char in ("/", "|"):
        if sep_char in g:
            parts = g.split(sep_char)
            if len(parts) == 2:
                a1, a2 = parts[0].strip(), parts[1].strip()
                combined = a1 + a2
                if combined in HETEROZYGOUS_PAIRS:
                    return 1
                if a1 == a2:
                    hom_alt = SNP_HOM_ALT.get(snp_id, "")
                    return 2 if combined == hom_alt else 0
            return -1

    if len(g) == 2:
        if g in HETEROZYGOUS_PAIRS:
            return 1
        if g[0] == g[1]:
            hom_alt = SNP_HOM_ALT.get(snp_id, "")
            if hom_alt:
                return 2 if g == hom_alt else 0
            return 0
        nucs = set("ACGT")
        if g[0] in nucs and g[1] in nucs:
            return 1
        return -1

    if len(g) == 1 and g in "ACGT":
        return 0

    return -1


def _encode_generic(genotype: str) -> int:
    """Legacy encoder without SNP context (used internally only)."""
    return encode_genotype(genotype, snp_id="")


def _detect_sep(line: str) -> str:
    if "\t" in line:
        return "\t"
    return ","


def _normalise_columns(df: pd.DataFrame) -> pd.DataFrame:
    col_map = {}
    for col in df.columns:
        c = str(col).lower().strip().replace("\ufeff", "")
        if c in ("rsid","snpid","snp_id","snp","id","name","rs_id","marker","#id"):
            col_map[col] = "rsid"
        elif c in ("chromosome","chrom","chr","chr_id","#chrom"):
            col_map[col] = "chromosome"
        elif c in ("position","pos","bp","base_pair"):
            col_map[col] = "position"
        elif c in ("genotype","geno","gt","alleles","allele","call"):
            col_map[col] = "genotype"
    return df.rename(columns=col_map)


def parse_genotype_file(content: bytes, filename: str) -> pd.DataFrame:
    """
    Parse SNP genotype file (CSV / TSV / VCF).
    Returns DataFrame with columns: rsid, chromosome, position, genotype.
    Returns empty DataFrame on failure.
    """
    try:
        try:
            text = content.decode("utf-8-sig", errors="replace")
        except Exception:
            text = content.decode("latin-1", errors="replace")

        text = text.replace("\r\n", "\n").replace("\r", "\n")
        lines = text.splitlines()
        if not lines:
            return pd.DataFrame()

        data_lines = []
        for ln in lines:
            stripped = ln.strip()
            if not stripped:
                continue
            if stripped.startswith("##"):
                continue
            if stripped.startswith("#CHROM"):
                data_lines.append(stripped.lstrip("#"))
                continue
            data_lines.append(stripped)

        if not data_lines:
            return pd.DataFrame()

        sep    = _detect_sep(data_lines[0])
        joined = "\n".join(data_lines)

        try:
            df = pd.read_csv(io.StringIO(joined), sep=sep, dtype=str, header=0)
        except Exception:
            return pd.DataFrame()

        if df.empty or len(df.columns) < 2:
            return pd.DataFrame()

        df.columns = [str(c).strip().replace("\ufeff", "") for c in df.columns]
        df = _normalise_columns(df)

        if "rsid" not in df.columns or "genotype" not in df.columns:
            cols = list(df.columns)
            if len(cols) >= 2:
                rename = {}
                if "rsid"     not in df.columns: rename[cols[0]]  = "rsid"
                if "genotype" not in df.columns: rename[cols[-1]] = "genotype"
                df = df.rename(columns=rename)
            else:
                return pd.DataFrame()

        if "chromosome" not in df.columns: df["chromosome"] = ""
        if "position"   not in df.columns: df["position"]   = ""

        df["rsid"]     = df["rsid"].astype(str).str.strip().str.lower().str.replace("\ufeff","",regex=False)
        df["genotype"] = df["genotype"].astype(str).str.strip().str.upper()

        df = df[~df["rsid"].isin(["","nan","none"])].reset_index(drop=True)

        return df[["rsid","chromosome","position","genotype"]]

    except Exception as exc:
        print(f"[genotype_encoder] parse error: {exc}")
        return pd.DataFrame()


def extract_snp_features(df: pd.DataFrame) -> dict:
    """
    Extract {rsid: encoded_value} for 10 target SNPs.
    Uses SNP-aware encoding so GG for rs12913832 = 2 (blue eyes), not 0.
    Missing SNP → -1.
    """
    features  = {}
    rsid_col  = df["rsid"].str.lower().str.strip()
    for snp in TARGET_SNPS:
        match = df[rsid_col == snp.lower()]
        if not match.empty:
            g = str(match.iloc[0]["genotype"])
            features[snp] = encode_genotype(g, snp_id=snp)
        else:
            features[snp] = -1
    return features


# ── NEW: extract raw genotype strings from the parsed DataFrame ──────────────
def extract_snp_genotypes(df: pd.DataFrame) -> dict:
    """
    Extract {rsid: raw_genotype_string} for 10 target SNPs directly from
    the parsed CSV DataFrame.  Missing SNP → "—".
    No existing functions are changed.
    """
    genotypes = {}
    rsid_col  = df["rsid"].str.lower().str.strip()
    for snp in TARGET_SNPS:
        match = df[rsid_col == snp.lower()]
        if not match.empty:
            genotypes[snp] = str(match.iloc[0]["genotype"]).upper().strip()
        else:
            genotypes[snp] = "—"
    return genotypes


def combine_parent_features(mother: dict, father: dict) -> "np.ndarray":
    """Combine mother + father → model input vector (1×10)."""
    vector = []
    for snp in TARGET_SNPS:
        m = mother.get(snp, 1)
        f = father.get(snp, 1)
        if m == -1: m = 1
        if f == -1: f = 1
        vector.append((m + f) / 2.0)
    return np.array(vector, dtype=float).reshape(1, -1)


def build_display_table(features: dict, parent_label: str = "Parent",
                        genotypes: dict = None) -> pd.DataFrame:
    """
    Build the per-parent display table.
    NOW accepts an optional `genotypes` dict {rsid: raw_string} and inserts
    a 'Genotype' column between 'Gene' and 'Trait' when provided.
    All existing callers that pass no genotypes= arg continue to work unchanged.
    """
    rows = []
    for snp in TARGET_SNPS:
        val  = features.get(snp, -1)
        meta = SNP_META[snp]
        row  = {
            "SNP":     snp,
            "Gene":    meta["gene"],
        }
        # ── Insert Genotype column between Gene and Trait ──
        if genotypes is not None:
            row["Genotype"] = genotypes.get(snp, "—")
        row["Trait"]   = meta["trait"]
        row["Encoded"] = val if val != -1 else "?"
        row["Meaning"] = ENCODING_MEANING.get(val, "Unknown")
        rows.append(row)
    return pd.DataFrame(rows)


def build_combined_table(mother: dict, father: dict,
                         mother_genotypes: dict = None,
                         father_genotypes: dict = None) -> pd.DataFrame:
    """
    Build the combined SNP feature vector table.
    NOW accepts optional mother_genotypes / father_genotypes dicts and inserts
    a 'Genotype (M|F)' column between 'Gene' and 'Trait' when provided.
    All existing callers continue to work unchanged.
    """
    rows = []
    for snp in TARGET_SNPS:
        m = mother.get(snp, -1)
        f = father.get(snp, -1)
        m_use = 1 if m == -1 else m
        f_use = 1 if f == -1 else f
        combined = (m_use + f_use) / 2.0
        meta = SNP_META[snp]
        row  = {
            "SNP":  snp,
            "Gene": meta["gene"],
        }
        # ── Insert Genotype column between Gene and Trait ──
        if mother_genotypes is not None or father_genotypes is not None:
            mg = (mother_genotypes or {}).get(snp, "—")
            fg = (father_genotypes or {}).get(snp, "—")
            row["Genotype (M|F)"] = f"{mg} | {fg}"
        row["Trait"]    = meta["trait"]
        row["Mother"]   = m if m != -1 else "?"
        row["Father"]   = f if f != -1 else "?"
        row["Combined"] = round(combined, 2)
        rows.append(row)
    return pd.DataFrame(rows)