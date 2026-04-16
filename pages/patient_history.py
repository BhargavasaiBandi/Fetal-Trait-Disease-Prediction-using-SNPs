# """
# pages/patient_history.py — Page 5: Patient History
# """
# import os, sys
# ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# sys.path.insert(0, ROOT)

# import streamlit as st
# import streamlit.components.v1 as components
# import pandas as pd

# from database.db_manager import get_patients
# from utils.charts        import apex_bar

# RISK_COLORS = {"High": "#e74c3c", "Moderate": "#f5a623", "Low": "#27ae60"}
# RISK_BG     = {"High": "#fff5f5", "Moderate": "#fff9ee", "Low": "#f0fdf8"}


# def _divider():
#     st.markdown('<hr style="border:none;border-top:1.5px solid #eef4f4;margin:20px 0;"/>', unsafe_allow_html=True)


# def _section(title):
#     st.markdown(
#         f'<div style="display:flex;align-items:center;gap:10px;margin:4px 0 14px;">'
#         f'<div style="width:4px;height:22px;background:linear-gradient(180deg,#f5a623,#e8921a);'
#         f'border-radius:4px;flex-shrink:0;"></div>'
#         f'<h3 style="margin:0;font-size:15px;font-weight:700;color:#006060;">{title}</h3>'
#         f'</div>',
#         unsafe_allow_html=True)


# def _risk_badge(risk_label):
#     if not risk_label:
#         return ('<span style="background:#f0f0f0;color:#999;border-radius:20px;'
#                 'padding:3px 10px;font-size:11px;font-weight:600;">No Data</span>')
#     color = RISK_COLORS.get(risk_label, "#888")
#     bg    = RISK_BG.get(risk_label, "#f0f0f0")
#     return (f'<span style="background:{bg};color:{color};border:1px solid {color}44;'
#             f'border-radius:20px;padding:3px 12px;font-size:11.5px;font-weight:700;">'
#             f'{risk_label} Risk</span>')


# def show_patient_history():
#     rid   = st.session_state.researcher_id
#     rname = st.session_state.researcher_name

#     # ── Page Header ──────────────────────────────────
#     st.markdown(
#         '<h1 style="margin:0 0 4px;">📂 Patient History</h1>',
#         unsafe_allow_html=True)
#     st.markdown(
#         f'<p style="color:#888;font-size:13.5px;margin:0 0 20px;">'
#         f'All cases for researcher '
#         f'<strong style="color:#006060;">{rname}</strong> '
#         f'<span style="background:#f0f8f8;color:#008080;border:1px solid #c0e0e0;'
#         f'border-radius:6px;padding:2px 8px;font-size:12px;">{rid}</span></p>',
#         unsafe_allow_html=True)

#     # ── Load data ────────────────────────────────────
#     patients = get_patients(rid)

#     # ── Search bar ───────────────────────────────────
#     search = st.text_input(
#         "🔍 Search",
#         "",
#         placeholder="Search by Gene ID, Mother or Father name...",
#         key="hist_search")
#     if search:
#         s = search.strip().lower()
#         patients = [
#             p for p in patients
#             if s in (p.get("fetus_id")    or "").lower()
#             or s in (p.get("mother_name") or "").lower()
#             or s in (p.get("father_name") or "").lower()
#         ]

#     # ── Summary metrics ──────────────────────────────
#     total  = len(patients)
#     low    = sum(1 for p in patients if p.get("overall_risk") == "Low")
#     mod    = sum(1 for p in patients if p.get("overall_risk") == "Moderate")
#     high   = sum(1 for p in patients if p.get("overall_risk") == "High")
#     nopred = sum(1 for p in patients if not p.get("overall_risk"))

#     c1, c2, c3, c4, c5 = st.columns(5)
#     c1.metric("📋 Total Cases",   total)
#     c2.metric("🟢 Low Risk",      low)
#     c3.metric("🟡 Moderate",      mod)
#     c4.metric("🔴 High Risk",     high)
#     c5.metric("⬜ No Prediction", nopred)

#     # ── Risk Distribution Chart ──────────────────────
#     if low + mod + high > 0:
#         _divider()
#         _section("📈 Risk Distribution")
#         chart_col, _ = st.columns([2, 1])
#         with chart_col:
#             components.html(apex_bar(
#                 categories  = ["Low Risk", "Moderate", "High Risk"],
#                 data        = [low, mod, high],
#                 series_name = "Patients",
#                 colors      = ["#4ecdc4", "#f5a623", "#ef9a9a"],
#                 title       = "",
#                 height      = 220,
#             ), height=235)

#     if not patients:
#         _divider()
#         st.markdown(
#             '<div style="background:linear-gradient(135deg,#f8fdfd,#f0fcfc);'
#             'border:1.5px dashed #c0dede;border-radius:14px;'
#             'padding:52px 20px;text-align:center;">'
#             '<div style="font-size:40px;">📭</div>'
#             '<div style="color:#888;font-size:15px;font-weight:600;margin-top:12px;">'
#             'No patient records found</div>'
#             '<div style="color:#aaa;font-size:13px;margin-top:4px;">'
#             'Register a patient and run a prediction to see records here.</div>'
#             '</div>',
#             unsafe_allow_html=True)
#         return

#     # ── Summary DataFrame ────────────────────────────
#     _divider()
#     _section("📊 All Records")

#     table_rows = []
#     for p in patients:
#         table_rows.append({
#             "Gene ID":      p.get("fetus_id",       "—"),
#             "Mother":       p.get("mother_name",    "—"),
#             "Father":       p.get("father_name",    "—"),
#             "Mother Age":   p.get("mother_age",     "—"),
#             "Preg. Week":   p.get("pregnancy_week", "—"),
#             "Sickle Risk":  p.get("sickle_cell_risk", "—"),
#             "Lactose Risk": p.get("lactose_risk",    "—"),
#             "Eye":          p.get("eye_color",       "—"),
#             "Hair":         p.get("hair_color",      "—"),
#             "Overall Risk": p.get("overall_risk",    "—"),
#             "Model":        p.get("best_model",      "—"),
#             "Date":         (p.get("created_at") or "")[:10],
#         })
#     st.dataframe(pd.DataFrame(table_rows), height=280,
#                  hide_index=True, use_container_width=True)

#     # ── Expandable record cards ──────────────────────
#     _divider()
#     _section("📁 Detailed Patient Records")

#     for p in patients[:25]:
#         fid     = p.get("fetus_id",    "—")
#         mname   = p.get("mother_name", "—")
#         fname   = p.get("father_name", "—")
#         overall = p.get("overall_risk")
#         rc      = RISK_COLORS.get(overall, "#bbb")

#         label = (f"🧬 {fid}  |  👩 {mname}  &  👨 {fname}"
#                  + (f"  —  {overall} Risk" if overall else "  —  No Prediction"))

#         with st.expander(label):
#             d1, d2, d3 = st.columns(3)

#             with d1:
#                 st.markdown(
#                     f'<div style="background:#f8fdfd;border:1px solid #e0eeee;'
#                     f'border-radius:10px;padding:14px;">'
#                     f'<div style="font-size:11px;font-weight:700;color:#666;text-transform:uppercase;'
#                     f'letter-spacing:0.5px;margin-bottom:8px;">Patient Details</div>'
#                     f'<div style="font-size:13.5px;color:#333;">'
#                     f'<b>Mother Age:</b> {p.get("mother_age","—")}</div>'
#                     f'<div style="font-size:13.5px;color:#333;margin-top:5px;">'
#                     f'<b>Pregnancy Week:</b> {p.get("pregnancy_week","—")}</div>'
#                     f'</div>',
#                     unsafe_allow_html=True)

#             with d2:
#                 sickle_f = "✅ Yes" if p.get("sickle_cell_father") else "No"
#                 sickle_m = "✅ Yes" if p.get("sickle_cell_mother") else "No"
#                 lactose  = "✅ Yes" if p.get("lactose_intolerance")  else "No"
#                 st.markdown(
#                     f'<div style="background:#f8fdfd;border:1px solid #e0eeee;'
#                     f'border-radius:10px;padding:14px;">'
#                     f'<div style="font-size:11px;font-weight:700;color:#666;text-transform:uppercase;'
#                     f'letter-spacing:0.5px;margin-bottom:8px;">Known Conditions</div>'
#                     f'<div style="font-size:13px;color:#333;">🩸 Sickle (Father): <b>{sickle_f}</b></div>'
#                     f'<div style="font-size:13px;color:#333;margin-top:4px;">'
#                     f'🩸 Sickle (Mother): <b>{sickle_m}</b></div>'
#                     f'<div style="font-size:13px;color:#333;margin-top:4px;">'
#                     f'🥛 Lactose: <b>{lactose}</b></div>'
#                     f'</div>',
#                     unsafe_allow_html=True)

#             with d3:
#                 vitamin = "✅ Yes" if p.get("vitamin_deficiency") else "No"
#                 st.markdown(
#                     f'<div style="background:#f8fdfd;border:1px solid #e0eeee;'
#                     f'border-radius:10px;padding:14px;">'
#                     f'<div style="font-size:11px;font-weight:700;color:#666;text-transform:uppercase;'
#                     f'letter-spacing:0.5px;margin-bottom:8px;">Other Flags</div>'
#                     f'<div style="font-size:13px;color:#333;">💊 Vitamin Def.: <b>{vitamin}</b></div>'
#                     f'</div>',
#                     unsafe_allow_html=True)

#             if overall:
#                 st.markdown(
#                     f'<div style="background:{RISK_BG.get(overall,"#f8f8f8")};'
#                     f'border-radius:12px;border-left:4px solid {rc};'
#                     f'padding:14px 20px;margin-top:12px;">'
#                     f'<div style="font-size:12px;font-weight:700;color:#555;text-transform:uppercase;'
#                     f'letter-spacing:0.5px;margin-bottom:8px;">Prediction Results</div>'
#                     f'<div style="display:flex;gap:20px;flex-wrap:wrap;font-size:13.5px;color:#333;">'
#                     f'<span><b>Overall:</b> <span style="color:{rc};font-weight:700;">{overall}</span></span>'
#                     f'<span><b>Sickle Cell:</b> {p.get("sickle_cell_risk","—")} '
#                     f'({p.get("sickle_cell_pct", 0):.0f}%)</span>'
#                     f'<span><b>Lactose:</b> {p.get("lactose_risk","—")} '
#                     f'({p.get("lactose_pct", 0):.0f}%)</span>'
#                     f'<span><b>Vitamin:</b> {p.get("vitamin_risk","—")}</span>'
#                     f'</div>'
#                     f'<div style="display:flex;gap:20px;flex-wrap:wrap;font-size:13.5px;'
#                     f'color:#333;margin-top:6px;">'
#                     f'<span>👁 <b>Eye:</b> {p.get("eye_color","—")}</span>'
#                     f'<span>💇 <b>Hair:</b> {p.get("hair_color","—")}</span>'
#                     f'<span>🎨 <b>Skin:</b> {p.get("skin_pigmentation","—")}</span>'
#                     f'<span>🤖 <b>Model:</b> {p.get("best_model","—")}</span>'
#                     f'</div></div>',
#                     unsafe_allow_html=True)

#                 if overall == "High":
#                     st.warning(
#                         "⚠️ **High Genetic Risk** — Consultation with a Gynecologist "
#                         "or Genetic Counsellor is strongly recommended.")
#             else:
#                 st.markdown(
#                     '<div style="color:#999;font-size:13px;font-style:italic;margin-top:10px;">'
#                     'ℹ️ No prediction has been run for this case yet.</div>',
#                     unsafe_allow_html=True)









"""
pages/patient_history.py — Page 5: Patient History
"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import streamlit as st
import streamlit.components.v1 as components
import pandas as pd

from database.db_manager import get_patients
from utils.charts        import apex_bar

RISK_COLORS = {"High": "#e74c3c", "Moderate": "#f5a623", "Low": "#27ae60"}
RISK_BG     = {"High": "#fff5f5", "Moderate": "#fff9ee", "Low": "#f0fdf8"}


def _divider():
    st.markdown('<hr style="border:none;border-top:1.5px solid #eef4f4;margin:20px 0;"/>', unsafe_allow_html=True)


def _section(title):
    st.markdown(
        f'<div style="display:flex;align-items:center;gap:10px;margin:4px 0 14px;">'
        f'<div style="width:4px;height:22px;background:linear-gradient(180deg,#f5a623,#e8921a);'
        f'border-radius:4px;flex-shrink:0;"></div>'
        f'<h3 style="margin:0;font-size:15px;font-weight:700;color:#006060;">{title}</h3>'
        f'</div>',
        unsafe_allow_html=True)


def _risk_badge(risk_label):
    if not risk_label:
        return ('<span style="background:#f0f0f0;color:#999;border-radius:20px;'
                'padding:3px 10px;font-size:11px;font-weight:600;">No Data</span>')
    color = RISK_COLORS.get(risk_label, "#888")
    bg    = RISK_BG.get(risk_label, "#f0f0f0")
    return (f'<span style="background:{bg};color:{color};border:1px solid {color}44;'
            f'border-radius:20px;padding:3px 12px;font-size:11.5px;font-weight:700;">'
            f'{risk_label} Risk</span>')


def show_patient_history():
    rid   = st.session_state.researcher_id
    rname = st.session_state.researcher_name

    # ── Page Header ──────────────────────────────────
    st.markdown('<h1 style="margin:0 0 4px;">📂 Patient History</h1>', unsafe_allow_html=True)
    st.markdown(
        f'<p style="color:#888;font-size:13.5px;margin:0 0 20px;">'
        f'All cases for researcher '
        f'<strong style="color:#006060;">{rname}</strong> '
        f'<span style="background:#f0f8f8;color:#008080;border:1px solid #c0e0e0;'
        f'border-radius:6px;padding:2px 8px;font-size:12px;">{rid}</span></p>',
        unsafe_allow_html=True)

    # ── Load data ────────────────────────────────────
    patients = get_patients(rid)

    # ── Search bar ───────────────────────────────────
    search = st.text_input(
        "🔍 Search", "",
        placeholder="Search by Gene ID, Mother or Father name...",
        key="hist_search")
    if search:
        s = search.strip().lower()
        patients = [
            p for p in patients
            if s in (p.get("fetus_id")    or "").lower()
            or s in (p.get("mother_name") or "").lower()
            or s in (p.get("father_name") or "").lower()
        ]

    # ── Summary metrics ──────────────────────────────
    total  = len(patients)
    low    = sum(1 for p in patients if p.get("overall_risk") == "Low")
    mod    = sum(1 for p in patients if p.get("overall_risk") == "Moderate")
    high   = sum(1 for p in patients if p.get("overall_risk") == "High")
    nopred = sum(1 for p in patients if not p.get("overall_risk"))

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("📋 Total Cases",   total)
    c2.metric("🟢 Low Risk",      low)
    c3.metric("🟡 Moderate",      mod)
    c4.metric("🔴 High Risk",     high)
    c5.metric("⬜ No Prediction", nopred)

    # ── Risk Distribution Chart ──────────────────────
    if low + mod + high > 0:
        _divider()
        _section("📈 Risk Distribution")
        chart_col, _ = st.columns([2, 1])
        with chart_col:
            components.html(apex_bar(
                categories  = ["Low Risk", "Moderate", "High Risk"],
                data        = [low, mod, high],
                series_name = "Patients",
                colors      = ["#4ecdc4", "#f5a623", "#ef9a9a"],
                title       = "",
                height      = 220,
            ), height=235)

    if not patients:
        _divider()
        st.markdown(
            '<div style="background:linear-gradient(135deg,#f8fdfd,#f0fcfc);'
            'border:1.5px dashed #c0dede;border-radius:14px;'
            'padding:52px 20px;text-align:center;">'
            '<div style="font-size:40px;">📭</div>'
            '<div style="color:#888;font-size:15px;font-weight:600;margin-top:12px;">'
            'No patient records found</div>'
            '<div style="color:#aaa;font-size:13px;margin-top:4px;">'
            'Register a patient and run a prediction to see records here.</div>'
            '</div>',
            unsafe_allow_html=True)
        return

    # ── Summary DataFrame ────────────────────────────
    _divider()
    _section("📊 All Records")

    table_rows = []
    for p in patients:
        table_rows.append({
            "Gene ID":      p.get("fetus_id",         "—"),
            "Mother":       p.get("mother_name",       "—"),
            "Father":       p.get("father_name",       "—"),
            "Mother Age":   p.get("mother_age",        "—"),
            "Preg. Week":   p.get("pregnancy_week",    "—"),
            "Sickle Risk":  p.get("sickle_cell_risk",  "—"),
            "Lactose Risk": p.get("lactose_risk",       "—"),
            "Eye":          p.get("eye_color",          "—"),
            "Hair":         p.get("hair_color",         "—"),
            "Overall Risk": p.get("overall_risk",       "—"),
            "Model":        p.get("best_model",         "—"),
            "Date":         (p.get("created_at") or "")[:10],
        })
    st.dataframe(pd.DataFrame(table_rows), height=280,
                 hide_index=True, use_container_width=True)

    # ── Detailed Patient Records ─────────────────────
    # FIX: st.expander causes "_arrow_up / _arrow_down" text to bleed into
    # labels — it is a known Streamlit internal widget bug.
    # Replaced entirely with st.checkbox which has NO such artifact and
    # provides the same show/hide toggle behaviour natively.
    _divider()
    _section("📁 Detailed Patient Records")

    for idx, p in enumerate(patients[:25]):
        fid     = p.get("fetus_id",    "—")
        mname   = p.get("mother_name", "—")
        fname   = p.get("father_name", "—")
        overall = p.get("overall_risk")
        rc      = RISK_COLORS.get(overall, "#bbb")

        risk_text  = f"{overall} Risk" if overall else "No Prediction"
        # checkbox label: plain ASCII only — no emoji, no special chars
        cb_label   = f"🧬 {fid}  |  👩 {mname} &  👨 {fname}  --  {risk_text}"

        # st.checkbox: renders a native toggle with zero arrow artifacts
        show = st.checkbox(cb_label, key=f"ph_cb_{idx}", value=False)

        if show:
            d1, d2, d3 = st.columns(3)

            with d1:
                st.markdown(
                    f'<div style="background:#f8fdfd;border:1px solid #e0eeee;'
                    f'border-radius:10px;padding:14px;">'
                    f'<div style="font-size:11px;font-weight:700;color:#666;'
                    f'text-transform:uppercase;letter-spacing:0.5px;margin-bottom:8px;">'
                    f'Patient Details</div>'
                    f'<div style="font-size:13.5px;color:#333;">'
                    f'<b>Mother Age:</b> {p.get("mother_age","—")}</div>'
                    f'<div style="font-size:13.5px;color:#333;margin-top:5px;">'
                    f'<b>Pregnancy Week:</b> {p.get("pregnancy_week","—")}</div>'
                    f'</div>',
                    unsafe_allow_html=True)

            with d2:
                sickle_f = "Yes" if p.get("sickle_cell_father") else "No"
                sickle_m = "Yes" if p.get("sickle_cell_mother") else "No"
                lactose  = "Yes" if p.get("lactose_intolerance") else "No"
                st.markdown(
                    f'<div style="background:#f8fdfd;border:1px solid #e0eeee;'
                    f'border-radius:10px;padding:14px;">'
                    f'<div style="font-size:11px;font-weight:700;color:#666;'
                    f'text-transform:uppercase;letter-spacing:0.5px;margin-bottom:8px;">'
                    f'Known Conditions</div>'
                    f'<div style="font-size:13px;color:#333;">'
                    f'Sickle (Father): <b>{sickle_f}</b></div>'
                    f'<div style="font-size:13px;color:#333;margin-top:4px;">'
                    f'Sickle (Mother): <b>{sickle_m}</b></div>'
                    f'<div style="font-size:13px;color:#333;margin-top:4px;">'
                    f'Lactose: <b>{lactose}</b></div>'
                    f'</div>',
                    unsafe_allow_html=True)

            with d3:
                vitamin = "Yes" if p.get("vitamin_deficiency") else "No"
                st.markdown(
                    f'<div style="background:#f8fdfd;border:1px solid #e0eeee;'
                    f'border-radius:10px;padding:14px;">'
                    f'<div style="font-size:11px;font-weight:700;color:#666;'
                    f'text-transform:uppercase;letter-spacing:0.5px;margin-bottom:8px;">'
                    f'Other Flags</div>'
                    f'<div style="font-size:13px;color:#333;">'
                    f'Vitamin Def.: <b>{vitamin}</b></div>'
                    f'</div>',
                    unsafe_allow_html=True)

            if overall:
                st.markdown(
                    f'<div style="background:{RISK_BG.get(overall,"#f8f8f8")};'
                    f'border-radius:12px;border-left:4px solid {rc};'
                    f'padding:14px 20px;margin-top:12px;">'
                    f'<div style="font-size:12px;font-weight:700;color:#555;'
                    f'text-transform:uppercase;letter-spacing:0.5px;margin-bottom:8px;">'
                    f'Prediction Results</div>'
                    f'<div style="display:flex;gap:20px;flex-wrap:wrap;'
                    f'font-size:13.5px;color:#333;">'
                    f'<span><b>Overall:</b> '
                    f'<span style="color:{rc};font-weight:700;">{overall}</span></span>'
                    f'<span><b>Sickle Cell:</b> {p.get("sickle_cell_risk","—")} '
                    f'({p.get("sickle_cell_pct",0):.0f}%)</span>'
                    f'<span><b>Lactose:</b> {p.get("lactose_risk","—")} '
                    f'({p.get("lactose_pct",0):.0f}%)</span>'
                    f'<span><b>Vitamin:</b> {p.get("vitamin_risk","—")}</span>'
                    f'</div>'
                    f'<div style="display:flex;gap:20px;flex-wrap:wrap;'
                    f'font-size:13.5px;color:#333;margin-top:6px;">'
                    f'<span>Eye: {p.get("eye_color","—")}</span>'
                    f'<span>Hair: {p.get("hair_color","—")}</span>'
                    f'<span>Skin: {p.get("skin_pigmentation","—")}</span>'
                    f'<span>Model: {p.get("best_model","—")}</span>'
                    f'</div></div>',
                    unsafe_allow_html=True)

                if overall == "High":
                    st.warning(
                        "High Genetic Risk — Consultation with a Gynecologist "
                        "or Genetic Counsellor is strongly recommended.")
            else:
                st.markdown(
                    '<div style="color:#999;font-size:13px;font-style:italic;margin-top:10px;">'
                    'No prediction has been run for this case yet.</div>',
                    unsafe_allow_html=True)

            st.markdown("<br/>", unsafe_allow_html=True)




#UPDATED CODE
