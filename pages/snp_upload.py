# """
# pages/snp_upload.py — Page 3: SNP Data Upload
# """
# import os, sys
# ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# sys.path.insert(0, ROOT)

# import streamlit as st
# import pandas as pd
# import numpy as np

# from utils.genotype_encoder import (
#     parse_genotype_file, extract_snp_features,
#     build_display_table, build_combined_table,
#     encode_genotype, TARGET_SNPS, SNP_META,
# )


# def _divider():
#     st.markdown('<hr style="border:none;border-top:1.5px solid #eef4f4;margin:20px 0;"/>', unsafe_allow_html=True)


# def _section(title):
#     st.markdown(
#         f'<div style="display:flex;align-items:center;gap:10px;margin:4px 0 14px;">'
#         f'<div style="width:4px;height:22px;background:linear-gradient(180deg,#f5a623,#e8921a);'
#         f'border-radius:4px;flex-shrink:0;"></div>'
#         f'<div style="font-size:15px;font-weight:700;color:#006060;">{title}</div>'
#         f'</div>',
#         unsafe_allow_html=True)


# def _parse_and_store(file_obj, key: str):
#     """Parse uploaded file and store features in session_state[key]. Returns (ok, msg, feats)."""
#     try:
#         raw = file_obj.read()
#         if not raw:
#             return False, "Uploaded file is empty.", {}
#         df = parse_genotype_file(raw, file_obj.name)
#         if df.empty:
#             return False, "Could not parse file — check the format guide above.", {}
#         feats = extract_snp_features(df)
#         found = sum(1 for v in feats.values() if v != -1)
#         if found == 0:
#             return False, "No target SNPs matched in the file. Check rsid column.", {}
#         st.session_state[key] = feats
#         return True, f"{found}/10 target SNPs found.", feats
#     except Exception as e:
#         return False, f"Error: {e}", {}


# def _validation_panel(feats: dict, label: str, accent: str):
#     """Show a colour-coded validation summary for parsed features."""
#     found    = sum(1 for v in feats.values() if v != -1)
#     het      = sum(1 for v in feats.values() if v == 1)
#     hom_ref  = sum(1 for v in feats.values() if v == 0)
#     hom_alt  = sum(1 for v in feats.values() if v == 2)
#     missing  = sum(1 for v in feats.values() if v == -1)

#     st.markdown(
#         f'<div style="background:#f8fdfd;border:1.5px solid {accent}44;border-radius:12px;'
#         f'padding:12px 16px;margin-bottom:10px;">'
#         f'<div style="font-size:11.5px;font-weight:700;color:#555;text-transform:uppercase;'
#         f'letter-spacing:0.5px;margin-bottom:8px;">{label} — Parse Summary</div>'
#         f'<div style="display:flex;gap:16px;flex-wrap:wrap;font-size:13px;">'
#         f'<span style="color:#008080;font-weight:700;">✅ Found: {found}/10</span>'
#         f'<span style="color:#27ae60;">🟢 Hom-Ref: {hom_ref}</span>'
#         f'<span style="color:#f5a623;">🟡 Het: {het}</span>'
#         f'<span style="color:#e74c3c;">🔴 Hom-Alt: {hom_alt}</span>'
#         f'<span style="color:#999;">⬜ Missing: {missing}</span>'
#         f'</div></div>',
#         unsafe_allow_html=True)


# def show_snp_upload():
#     st.markdown(
#         '<h1 style="margin:0 0 4px;">🧬 SNP Data Upload</h1>'
#         '<p style="color:#888;font-size:13.5px;margin:0 0 20px;">'
#         'Upload parent genotype files to extract SNP features for prediction.</p>',
#         unsafe_allow_html=True)

#     fid = st.session_state.saved_fetus_id
#     if not fid:
#         st.markdown(
#             '<div style="background:#fff8ee;border:1.5px solid #f5a623;border-radius:14px;'
#             'padding:22px 26px;text-align:center;">'
#             '<div style="font-size:32px;margin-bottom:10px;">⚠️</div>'
#             '<div style="font-weight:700;color:#c47c0a;font-size:15px;">No Active Patient</div>'
#             '<div style="color:#666;font-size:13px;margin-top:4px;">'
#             'Please register a patient first.</div></div>',
#             unsafe_allow_html=True)
#         st.markdown("<br/>", unsafe_allow_html=True)
#         if st.button("← Go to Patient Registration", key="snp_goto_reg"):
#             st.session_state.page = "Patient Registration"
#             st.rerun()
#         st.stop()

#     # Active case banner
#     st.markdown(
#         f'<div style="background:linear-gradient(90deg,#f0fdf8,#e8f8f4);'
#         f'border:1.5px solid #c0e8de;border-radius:12px;padding:12px 18px;'
#         f'margin-bottom:18px;display:flex;align-items:center;gap:12px;">'
#         f'<div style="font-size:22px;">🆔</div>'
#         f'<div>'
#         f'<div style="font-size:11px;font-weight:700;color:#006060;'
#         f'text-transform:uppercase;letter-spacing:0.5px;">Active Case Gene ID</div>'
#         f'<div style="font-family:monospace;font-size:15px;font-weight:700;color:#005858;">{fid}</div>'
#         f'</div></div>',
#         unsafe_allow_html=True)

#     # ── Format guide ─────────────────────────────────
#     with st.expander("📄 File Format Guide — Click to expand", expanded=False):
#         st.markdown(
#             "**Accepted formats:** CSV, TXT (tab-separated), VCF  \n"
#             "**Required columns:** `rsid` (or `snpid`/`snp`), `genotype` (or `geno`/`gt`/`alleles`)")
#         st.code(
#             "rsid,chromosome,position,genotype\n"
#             "rs334,11,5227002,AG\n"
#             "rs4988235,2,136608646,CT\n"
#             "rs12913832,15,28365618,AA",
#             language="csv")
#         st.markdown(
#             "**Encoding:**  \n"
#             "- `AA / TT / CC / GG` → **0** (Homozygous Ref — Normal)  \n"
#             "- `AG / CT / AT / AC / …` → **1** (Heterozygous — Carrier)  \n"
#             "- Alt-alt pair → **2** (Homozygous Alt — Risk)  \n"
#             "- Also supports `A/G`, `A|G`, VCF `0/1`, `0|1` formats")

#     _divider()

#     # ── Demo Data ─────────────────────────────────────
#     _section("🎭 Quick Demo Data")
#     st.markdown(
#         '<p style="color:#666;font-size:13.5px;margin-bottom:12px;">'
#         'Fill both parents with synthetic demo genotypes to test the prediction pipeline.</p>',
#         unsafe_allow_html=True)

#     col_demo, col_reset, _ = st.columns([2, 2, 2])
#     with col_demo:
#         if st.button("🎭  Load Demo Data", key="demo_btn", use_container_width=True):
#             np.random.seed(42)
#             demo_m = {snp: int(np.random.choice([0, 1, 2])) for snp in TARGET_SNPS}
#             demo_f = {snp: int(np.random.choice([0, 1, 2])) for snp in TARGET_SNPS}
#             demo_m["rs334"]     = 1
#             demo_f["rs334"]     = 1
#             demo_m["rs4988235"] = 0
#             st.session_state.mother_features = demo_m
#             st.session_state.father_features = demo_f
#             st.session_state.last_prediction = None
#             st.success("✅ Demo data loaded for both parents.")
#             st.rerun()

#     with col_reset:
#         if st.button("🗑  Clear All & Re-upload", key="clear_all_btn",
#                      use_container_width=True):
#             st.session_state.mother_features = {}
#             st.session_state.father_features = {}
#             st.session_state.last_prediction = None
#             st.rerun()

#     _divider()

#     mf = st.session_state.mother_features
#     ff = st.session_state.father_features

#     # ── Upload panels ─────────────────────────────────
#     _section("📂 Upload Genotype Files")
#     col1, col2 = st.columns(2, gap="large")

#     # ── MOTHER ────────────────────────────────────────
#     with col1:
#         st.markdown(
#             '<div style="background:linear-gradient(90deg,#fff9ee,#fffbf2);border-radius:14px;'
#             'padding:14px 18px 10px;margin-bottom:14px;border-left:4px solid #f5a623;">'
#             '<div style="font-size:15px;font-weight:700;color:#c47c0a;">👩 Mother Genotype</div>'
#             '</div>',
#             unsafe_allow_html=True)

#         if mf:
#             found_m = sum(1 for v in mf.values() if v != -1)
#             st.markdown(
#                 f'<div style="background:#f0fdf8;border:1px solid #b8e8d8;border-radius:10px;'
#                 f'padding:10px 14px;margin-bottom:8px;display:flex;'
#                 f'justify-content:space-between;align-items:center;">'
#                 f'<span style="color:#006060;font-weight:700;font-size:13px;">'
#                 f'✅ Mother data loaded</span>'
#                 f'<span style="background:#008080;color:#fff;border-radius:20px;'
#                 f'padding:3px 12px;font-size:12px;font-weight:700;">'
#                 f'{found_m} / 10 SNPs</span></div>',
#                 unsafe_allow_html=True)

#             _validation_panel(mf, "Mother", "#f5a623")
#             tbl_m = build_display_table(mf)
#             st.dataframe(tbl_m, height=340, hide_index=True, use_container_width=True)

#             if st.button("🔄  Replace Mother File", key="replace_m",
#                          use_container_width=True):
#                 st.session_state.mother_features = {}
#                 st.session_state.last_prediction = None
#                 st.rerun()
#         else:
#             uf_m = st.file_uploader(
#                 "Upload Mother Genotype File",
#                 type=["csv", "txt", "vcf"],
#                 key="m_uploader",
#                 help="CSV, TSV, or VCF format")
#             if uf_m is not None:
#                 ok, msg, feats_m = _parse_and_store(uf_m, "mother_features")
#                 if ok:
#                     st.success(f"✅ Mother file parsed — {msg}")
#                     st.session_state.last_prediction = None
#                     st.rerun()
#                 else:
#                     st.error(f"❌ {msg}")

#     # ── FATHER ────────────────────────────────────────
#     with col2:
#         st.markdown(
#             '<div style="background:linear-gradient(90deg,#e8f8f8,#f0fbfb);border-radius:14px;'
#             'padding:14px 18px 10px;margin-bottom:14px;border-left:4px solid #008080;">'
#             '<div style="font-size:15px;font-weight:700;color:#005858;">👨 Father Genotype</div>'
#             '</div>',
#             unsafe_allow_html=True)

#         if ff:
#             found_f = sum(1 for v in ff.values() if v != -1)
#             st.markdown(
#                 f'<div style="background:#f0fdf8;border:1px solid #b8e8d8;border-radius:10px;'
#                 f'padding:10px 14px;margin-bottom:8px;display:flex;'
#                 f'justify-content:space-between;align-items:center;">'
#                 f'<span style="color:#006060;font-weight:700;font-size:13px;">'
#                 f'✅ Father data loaded</span>'
#                 f'<span style="background:#008080;color:#fff;border-radius:20px;'
#                 f'padding:3px 12px;font-size:12px;font-weight:700;">'
#                 f'{found_f} / 10 SNPs</span></div>',
#                 unsafe_allow_html=True)

#             _validation_panel(ff, "Father", "#008080")
#             tbl_f = build_display_table(ff)
#             st.dataframe(tbl_f, height=340, hide_index=True, use_container_width=True)

#             if st.button("🔄  Replace Father File", key="replace_f",
#                          use_container_width=True):
#                 st.session_state.father_features = {}
#                 st.session_state.last_prediction = None
#                 st.rerun()
#         else:
#             uf_f = st.file_uploader(
#                 "Upload Father Genotype File",
#                 type=["csv", "txt", "vcf"],
#                 key="f_uploader",
#                 help="CSV, TSV, or VCF format")
#             if uf_f is not None:
#                 ok, msg, feats_f = _parse_and_store(uf_f, "father_features")
#                 if ok:
#                     st.success(f"✅ Father file parsed — {msg}")
#                     st.session_state.last_prediction = None
#                     st.rerun()
#                 else:
#                     st.error(f"❌ {msg}")

#     # ── Both loaded — combined view ───────────────────
#     if mf and ff:
#         _divider()
#         _section("🔗 Combined SNP Feature Vector")
#         combined = build_combined_table(mf, ff)
#         st.dataframe(combined, height=340, hide_index=True, use_container_width=True)
#         st.markdown(
#             '<div style="background:#f8fdfd;border:1px solid #d0e8e8;border-radius:10px;'
#             'padding:10px 16px;margin-top:10px;font-size:13px;color:#555;">'
#             '📌 <b>Encoding:</b> 0 = Homozygous Reference &nbsp;·&nbsp; '
#             '1 = Heterozygous &nbsp;·&nbsp; 2 = Homozygous Alternate &nbsp;·&nbsp; '
#             '<b>Combined</b> = (Mother + Father) ÷ 2'
#             '</div>',
#             unsafe_allow_html=True)

#         _divider()
#         b1, b2 = st.columns(2)
#         with b1:
#             if st.button("← Back to Registration", key="snp_back",
#                          use_container_width=True, type="secondary"):
#                 st.session_state.page = "Patient Registration"
#                 st.rerun()
#         with b2:
#             if st.button("🔮  Run Prediction →", key="snp_predict",
#                          use_container_width=True, type="primary"):
#                 st.session_state.page = "Prediction Results"
#                 st.rerun()

#     elif mf or ff:
#         missing_side = "Father" if mf else "Mother"
#         st.markdown(
#             f'<div style="background:#f0f8ff;border:1.5px dashed #a0c0e0;border-radius:12px;'
#             f'padding:16px 20px;margin-top:12px;text-align:center;">'
#             f'<div style="color:#446;font-size:13.5px;">'
#             f'ℹ️ Please also upload the <b>{missing_side}</b> genotype file to proceed.'
#             f'</div></div>',
#             unsafe_allow_html=True)
"""
pages/snp_upload.py — Page 3: SNP Data Upload
"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import streamlit as st
import pandas as pd
import numpy as np

from utils.genotype_encoder import (
    parse_genotype_file, extract_snp_features,
    build_display_table, build_combined_table,
    encode_genotype, TARGET_SNPS, SNP_META,
    extract_snp_genotypes,          # ← NEW import (new function, nothing else changed)
)


def _divider():
    st.markdown('<hr style="border:none;border-top:1.5px solid #eef4f4;margin:20px 0;"/>', unsafe_allow_html=True)


def _section(title):
    st.markdown(
        f'<div style="display:flex;align-items:center;gap:10px;margin:4px 0 14px;">'
        f'<div style="width:4px;height:22px;background:linear-gradient(180deg,#f5a623,#e8921a);'
        f'border-radius:4px;flex-shrink:0;"></div>'
        f'<div style="font-size:15px;font-weight:700;color:#006060;">{title}</div>'
        f'</div>',
        unsafe_allow_html=True)


def _parse_and_store(file_obj, key: str):
    """Parse uploaded file and store features in session_state[key]. Returns (ok, msg, feats)."""
    try:
        raw = file_obj.read()
        if not raw:
            return False, "Uploaded file is empty.", {}
        df = parse_genotype_file(raw, file_obj.name)
        if df.empty:
            return False, "Could not parse file — check the format guide above.", {}
        feats = extract_snp_features(df)
        found = sum(1 for v in feats.values() if v != -1)
        if found == 0:
            return False, "No target SNPs matched in the file. Check rsid column.", {}
        st.session_state[key] = feats

        # ── NEW: also store raw genotype strings keyed as e.g. "mother_genotypes" ──
        geno_key = key.replace("_features", "_genotypes")
        st.session_state[geno_key] = extract_snp_genotypes(df)

        return True, f"{found}/10 target SNPs found.", feats
    except Exception as e:
        return False, f"Error: {e}", {}


def _validation_panel(feats: dict, label: str, accent: str):
    """Show a colour-coded validation summary for parsed features."""
    found    = sum(1 for v in feats.values() if v != -1)
    het      = sum(1 for v in feats.values() if v == 1)
    hom_ref  = sum(1 for v in feats.values() if v == 0)
    hom_alt  = sum(1 for v in feats.values() if v == 2)
    missing  = sum(1 for v in feats.values() if v == -1)

    st.markdown(
        f'<div style="background:#f8fdfd;border:1.5px solid {accent}44;border-radius:12px;'
        f'padding:12px 16px;margin-bottom:10px;">'
        f'<div style="font-size:11.5px;font-weight:700;color:#555;text-transform:uppercase;'
        f'letter-spacing:0.5px;margin-bottom:8px;">{label} — Parse Summary</div>'
        f'<div style="display:flex;gap:16px;flex-wrap:wrap;font-size:13px;">'
        f'<span style="color:#008080;font-weight:700;">✅ Found: {found}/10</span>'
        f'<span style="color:#27ae60;">🟢 Hom-Ref: {hom_ref}</span>'
        f'<span style="color:#f5a623;">🟡 Het: {het}</span>'
        f'<span style="color:#e74c3c;">🔴 Hom-Alt: {hom_alt}</span>'
        f'<span style="color:#999;">⬜ Missing: {missing}</span>'
        f'</div></div>',
        unsafe_allow_html=True)


def show_snp_upload():
    st.markdown(
        '<h1 style="margin:0 0 4px;">🧬 SNP Data Upload</h1>'
        '<p style="color:#888;font-size:13.5px;margin:0 0 20px;">'
        'Upload parent genotype files to extract SNP features for prediction.</p>',
        unsafe_allow_html=True)

    fid = st.session_state.saved_fetus_id
    if not fid:
        st.markdown(
            '<div style="background:#fff8ee;border:1.5px solid #f5a623;border-radius:14px;'
            'padding:22px 26px;text-align:center;">'
            '<div style="font-size:32px;margin-bottom:10px;">⚠️</div>'
            '<div style="font-weight:700;color:#c47c0a;font-size:15px;">No Active Patient</div>'
            '<div style="color:#666;font-size:13px;margin-top:4px;">'
            'Please register a patient first.</div></div>',
            unsafe_allow_html=True)
        st.markdown("<br/>", unsafe_allow_html=True)
        if st.button("← Go to Patient Registration", key="snp_goto_reg"):
            st.session_state.page = "Patient Registration"
            st.rerun()
        st.stop()

    # Active case banner
    st.markdown(
        f'<div style="background:linear-gradient(90deg,#f0fdf8,#e8f8f4);'
        f'border:1.5px solid #c0e8de;border-radius:12px;padding:12px 18px;'
        f'margin-bottom:18px;display:flex;align-items:center;gap:12px;">'
        f'<div style="font-size:22px;">🆔</div>'
        f'<div>'
        f'<div style="font-size:11px;font-weight:700;color:#006060;'
        f'text-transform:uppercase;letter-spacing:0.5px;">Active Case Gene ID</div>'
        f'<div style="font-family:monospace;font-size:15px;font-weight:700;color:#005858;">{fid}</div>'
        f'</div></div>',
        unsafe_allow_html=True)

    # ── Format guide ─────────────────────────────────
    with st.expander("📄 File Format Guide — Click to expand", expanded=False):
        st.markdown(
            "**Accepted formats:** CSV, TXT (tab-separated), VCF  \n"
            "**Required columns:** `rsid` (or `snpid`/`snp`), `genotype` (or `geno`/`gt`/`alleles`)")
        st.code(
            "rsid,chromosome,position,genotype\n"
            "rs334,11,5227002,AG\n"
            "rs4988235,2,136608646,CT\n"
            "rs12913832,15,28365618,AA",
            language="csv")
        st.markdown(
            "**Encoding:**  \n"
            "- `AA / TT / CC / GG` → **0** (Homozygous Ref — Normal)  \n"
            "- `AG / CT / AT / AC / …` → **1** (Heterozygous — Carrier)  \n"
            "- Alt-alt pair → **2** (Homozygous Alt — Risk)  \n"
            "- Also supports `A/G`, `A|G`, VCF `0/1`, `0|1` formats")

    _divider()

    # ── Demo Data ─────────────────────────────────────
    _section("🎭 Quick Demo Data")
    st.markdown(
        '<p style="color:#666;font-size:13.5px;margin-bottom:12px;">'
        'Fill both parents with synthetic demo genotypes to test the prediction pipeline.</p>',
        unsafe_allow_html=True)

    col_demo, col_reset, _ = st.columns([2, 2, 2])
    with col_demo:
        if st.button("🎭  Load Demo Data", key="demo_btn", use_container_width=True):
            np.random.seed(42)
            demo_m = {snp: int(np.random.choice([0, 1, 2])) for snp in TARGET_SNPS}
            demo_f = {snp: int(np.random.choice([0, 1, 2])) for snp in TARGET_SNPS}
            demo_m["rs334"]     = 1
            demo_f["rs334"]     = 1
            demo_m["rs4988235"] = 0
            st.session_state.mother_features  = demo_m
            st.session_state.father_features  = demo_f
            # Demo has no raw CSV, so clear any stale genotype stores
            st.session_state.mother_genotypes = {}
            st.session_state.father_genotypes = {}
            st.session_state.last_prediction  = None
            st.success("✅ Demo data loaded for both parents.")
            st.rerun()

    with col_reset:
        if st.button("🗑  Clear All & Re-upload", key="clear_all_btn",
                     use_container_width=True):
            st.session_state.mother_features  = {}
            st.session_state.father_features  = {}
            st.session_state.mother_genotypes = {}
            st.session_state.father_genotypes = {}
            st.session_state.last_prediction  = None
            st.rerun()

    _divider()

    mf = st.session_state.mother_features
    ff = st.session_state.father_features
    # ── NEW: retrieve stored raw genotype dicts (empty dict if not uploaded yet) ──
    mg = st.session_state.get("mother_genotypes", {})
    fg = st.session_state.get("father_genotypes", {})

    # ── Upload panels ─────────────────────────────────
    _section("📂 Upload Genotype Files")
    col1, col2 = st.columns(2, gap="large")

    # ── MOTHER ────────────────────────────────────────
    with col1:
        st.markdown(
            '<div style="background:linear-gradient(90deg,#fff9ee,#fffbf2);border-radius:14px;'
            'padding:14px 18px 10px;margin-bottom:14px;border-left:4px solid #f5a623;">'
            '<div style="font-size:15px;font-weight:700;color:#c47c0a;">👩 Mother Genotype</div>'
            '</div>',
            unsafe_allow_html=True)

        if mf:
            found_m = sum(1 for v in mf.values() if v != -1)
            st.markdown(
                f'<div style="background:#f0fdf8;border:1px solid #b8e8d8;border-radius:10px;'
                f'padding:10px 14px;margin-bottom:8px;display:flex;'
                f'justify-content:space-between;align-items:center;">'
                f'<span style="color:#006060;font-weight:700;font-size:13px;">'
                f'✅ Mother data loaded</span>'
                f'<span style="background:#008080;color:#fff;border-radius:20px;'
                f'padding:3px 12px;font-size:12px;font-weight:700;">'
                f'{found_m} / 10 SNPs</span></div>',
                unsafe_allow_html=True)

            _validation_panel(mf, "Mother", "#f5a623")
            # ── CHANGED: pass mg so Genotype column appears when CSV was uploaded ──
            tbl_m = build_display_table(mf, genotypes=mg if mg else None)
            st.dataframe(tbl_m, height=340, hide_index=True, use_container_width=True)

            if st.button("🔄  Replace Mother File", key="replace_m",
                         use_container_width=True):
                st.session_state.mother_features  = {}
                st.session_state.mother_genotypes = {}
                st.session_state.last_prediction  = None
                st.rerun()
        else:
            uf_m = st.file_uploader(
                "Upload Mother Genotype File",
                type=["csv", "txt", "vcf"],
                key="m_uploader",
                help="CSV, TSV, or VCF format")
            if uf_m is not None:
                ok, msg, feats_m = _parse_and_store(uf_m, "mother_features")
                if ok:
                    st.success(f"✅ Mother file parsed — {msg}")
                    st.session_state.last_prediction = None
                    st.rerun()
                else:
                    st.error(f"❌ {msg}")

    # ── FATHER ────────────────────────────────────────
    with col2:
        st.markdown(
            '<div style="background:linear-gradient(90deg,#e8f8f8,#f0fbfb);border-radius:14px;'
            'padding:14px 18px 10px;margin-bottom:14px;border-left:4px solid #008080;">'
            '<div style="font-size:15px;font-weight:700;color:#005858;">👨 Father Genotype</div>'
            '</div>',
            unsafe_allow_html=True)

        if ff:
            found_f = sum(1 for v in ff.values() if v != -1)
            st.markdown(
                f'<div style="background:#f0fdf8;border:1px solid #b8e8d8;border-radius:10px;'
                f'padding:10px 14px;margin-bottom:8px;display:flex;'
                f'justify-content:space-between;align-items:center;">'
                f'<span style="color:#006060;font-weight:700;font-size:13px;">'
                f'✅ Father data loaded</span>'
                f'<span style="background:#008080;color:#fff;border-radius:20px;'
                f'padding:3px 12px;font-size:12px;font-weight:700;">'
                f'{found_f} / 10 SNPs</span></div>',
                unsafe_allow_html=True)

            _validation_panel(ff, "Father", "#008080")
            # ── CHANGED: pass fg so Genotype column appears when CSV was uploaded ──
            tbl_f = build_display_table(ff, genotypes=fg if fg else None)
            st.dataframe(tbl_f, height=340, hide_index=True, use_container_width=True)

            if st.button("🔄  Replace Father File", key="replace_f",
                         use_container_width=True):
                st.session_state.father_features  = {}
                st.session_state.father_genotypes = {}
                st.session_state.last_prediction  = None
                st.rerun()
        else:
            uf_f = st.file_uploader(
                "Upload Father Genotype File",
                type=["csv", "txt", "vcf"],
                key="f_uploader",
                help="CSV, TSV, or VCF format")
            if uf_f is not None:
                ok, msg, feats_f = _parse_and_store(uf_f, "father_features")
                if ok:
                    st.success(f"✅ Father file parsed — {msg}")
                    st.session_state.last_prediction = None
                    st.rerun()
                else:
                    st.error(f"❌ {msg}")

    # ── Both loaded — combined view ───────────────────
    if mf and ff:
        _divider()
        _section("🔗 Combined SNP Feature Vector")
        # ── CHANGED: pass both genotype dicts so Genotype (M|F) column appears ──
        combined = build_combined_table(
            mf, ff,
            mother_genotypes=mg if mg else None,
            father_genotypes=fg if fg else None,
        )
        st.dataframe(combined, height=340, hide_index=True, use_container_width=True)
        st.markdown(
            '<div style="background:#f8fdfd;border:1px solid #d0e8e8;border-radius:10px;'
            'padding:10px 16px;margin-top:10px;font-size:13px;color:#555;">'
            '📌 <b>Encoding:</b> 0 = Homozygous Reference &nbsp;·&nbsp; '
            '1 = Heterozygous &nbsp;·&nbsp; 2 = Homozygous Alternate &nbsp;·&nbsp; '
            '<b>Combined</b> = (Mother + Father) ÷ 2'
            '</div>',
            unsafe_allow_html=True)

        _divider()
        b1, b2 = st.columns(2)
        with b1:
            if st.button("← Back to Registration", key="snp_back",
                         use_container_width=True, type="secondary"):
                st.session_state.page = "Patient Registration"
                st.rerun()
        with b2:
            if st.button("🔮  Run Prediction →", key="snp_predict",
                         use_container_width=True, type="primary"):
                st.session_state.page = "Prediction Results"
                st.rerun()

    elif mf or ff:
        missing_side = "Father" if mf else "Mother"
        st.markdown(
            f'<div style="background:#f0f8ff;border:1.5px dashed #a0c0e0;border-radius:12px;'
            f'padding:16px 20px;margin-top:12px;text-align:center;">'
            f'<div style="color:#446;font-size:13.5px;">'
            f'ℹ️ Please also upload the <b>{missing_side}</b> genotype file to proceed.'
            f'</div></div>',
            unsafe_allow_html=True)