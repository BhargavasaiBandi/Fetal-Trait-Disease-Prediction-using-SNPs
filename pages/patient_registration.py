"""
pages/patient_registration.py — Page 2: Patient Registration
"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from datetime import datetime
import streamlit as st
from database.db_manager import save_patient


def generate_fetus_id():
    return "FETUS" + datetime.now().strftime("%Y%m%d%H%M%S")


def _divider():
    st.markdown('<hr style="border:none;border-top:1.5px solid #eef4f4;margin:20px 0;"/>', unsafe_allow_html=True)


def _section(title, subtitle=""):
    sub = f'<div style="font-size:12px;color:#888;margin-top:2px;">{subtitle}</div>' if subtitle else ""
    st.markdown(
        f'<div style="display:flex;align-items:flex-start;gap:10px;margin:4px 0 16px;">'
        f'<div style="width:4px;min-height:22px;background:linear-gradient(180deg,#f5a623,#e8921a);'
        f'border-radius:4px;flex-shrink:0;margin-top:2px;"></div>'
        f'<div><div style="font-size:15px;font-weight:700;color:#006060;">{title}</div>{sub}</div>'
        f'</div>',
        unsafe_allow_html=True)


def show_patient_registration():
    rid   = st.session_state.researcher_id
    rname = st.session_state.researcher_name

    # ── Page Header ──────────────────────────────────
    st.markdown(
        '<h1 style="margin:0 0 4px;">📋 Patient Registration</h1>'
        '<p style="color:#888;font-size:13.5px;margin:0 0 20px;">'
        'Register a new fetal genetic analysis case. Fields marked * are required.</p>',
        unsafe_allow_html=True)

    # ── Auto Gene ID ─────────────────────────────────
    st.markdown(
        '<div style="background:linear-gradient(135deg,#f0fdf8,#e8f8f2);'
        'border:1.5px solid #c8e8e0;border-radius:14px;padding:16px 20px;margin-bottom:20px;">'
        '<div style="font-size:11.5px;font-weight:700;color:#006060;letter-spacing:0.6px;'
        'text-transform:uppercase;margin-bottom:10px;">🆔 Auto-Generated Case Gene ID</div>',
        unsafe_allow_html=True)

    fid = st.session_state.reg_fetus_id
    id_col, btn_col = st.columns([6, 1])
    with id_col:
        st.code(fid, language=None)
    with btn_col:
        st.markdown("<br/>", unsafe_allow_html=True)
        if st.button("🔄", help="Regenerate Gene ID", key="regen_id"):
            st.session_state.reg_fetus_id = generate_fetus_id()
            st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)

    # ── Researcher info (read-only) ───────────────────
    rc1, rc2 = st.columns(2)
    rc1.text_input("Researcher Name", value=rname, disabled=True, key="disp_rname")
    rc2.text_input("Researcher ID",   value=rid,   disabled=True, key="disp_rid")

    _divider()

    # ═══════════════════════════════
    # FATHER SECTION
    # ═══════════════════════════════
    st.markdown(
        '<div style="background:linear-gradient(90deg,#e8f8f8,#f0fbfb);border-radius:14px;'
        'padding:18px 22px 14px;margin-bottom:18px;border-left:4px solid #008080;">'
        '<div style="font-size:16px;font-weight:700;color:#005858;">👨 Father Information</div>'
        '<div style="font-size:12.5px;color:#667;margin-top:3px;">'
        'Paternal genetic background and known conditions</div>'
        '</div>',
        unsafe_allow_html=True)

    fa1, fa2 = st.columns(2)
    f_name = fa1.text_input("Father Full Name *", key="f_name", placeholder="e.g. John Doe")
    f_age  = fa2.number_input("Father Age *", min_value=18, max_value=80, value=32, key="f_age")

    st.markdown(
        '<div style="font-size:12px;font-weight:700;color:#555;text-transform:uppercase;'
        'letter-spacing:0.5px;margin:12px 0 8px;">Known Conditions (Father)</div>',
        unsafe_allow_html=True)
    fc1, fc2, fc3 = st.columns(3)
    f_sc = fc1.checkbox("🩸 Sickle Cell Disease", key="f_sc")
    f_la = fc2.checkbox("🥛 Lactose Intolerance",  key="f_la")
    f_vi = fc3.checkbox("💊 Vitamin Deficiency",    key="f_vi")

    _divider()

    # ═══════════════════════════════
    # MOTHER SECTION
    # ═══════════════════════════════
    st.markdown(
        '<div style="background:linear-gradient(90deg,#fff9ee,#fffbf2);border-radius:14px;'
        'padding:18px 22px 14px;margin-bottom:18px;border-left:4px solid #f5a623;">'
        '<div style="font-size:16px;font-weight:700;color:#c47c0a;">👩 Mother Information</div>'
        '<div style="font-size:12.5px;color:#667;margin-top:3px;">'
        'Maternal genetic background and pregnancy details</div>'
        '</div>',
        unsafe_allow_html=True)

    ma1, ma2 = st.columns(2)
    m_name = ma1.text_input("Mother Full Name *", key="m_name", placeholder="e.g. Jane Doe")
    m_age  = ma2.number_input("Mother Age *", min_value=15, max_value=55, value=28, key="m_age")

    preg = st.slider(
        "Pregnancy Week *", min_value=1, max_value=42, value=12,
        key="preg_week",
        help="Current gestational week (1–42)")

    # Pregnancy week visual indicator
    trimester = "1st Trimester (Weeks 1–12)" if preg <= 12 else (
                "2nd Trimester (Weeks 13–26)" if preg <= 26 else
                "3rd Trimester (Weeks 27–42)")
    t_color = "#27ae60" if preg <= 12 else ("#f5a623" if preg <= 26 else "#e74c3c")
    st.markdown(
        f'<div style="display:inline-block;background:{t_color}22;color:{t_color};'
        f'border:1px solid {t_color}44;border-radius:20px;padding:3px 12px;'
        f'font-size:12px;font-weight:700;margin-bottom:10px;">'
        f'📅 Week {preg} — {trimester}</div>',
        unsafe_allow_html=True)

    st.markdown(
        '<div style="font-size:12px;font-weight:700;color:#555;text-transform:uppercase;'
        'letter-spacing:0.5px;margin:10px 0 8px;">Known Conditions (Mother)</div>',
        unsafe_allow_html=True)
    mc1, mc2, mc3 = st.columns(3)
    m_sc = mc1.checkbox("🩸 Sickle Cell Disease", key="m_sc")
    m_la = mc2.checkbox("🥛 Lactose Intolerance",  key="m_la")
    m_vi = mc3.checkbox("💊 Vitamin Deficiency",    key="m_vi")

    _divider()

    # ── Save Button ───────────────────────────────────
    if st.button("💾  Save & Continue to SNP Upload →", key="save_patient_btn",
                 use_container_width=True, type="primary"):
        if not f_name.strip():
            st.error("⚠️ Father's full name is required.")
        elif not m_name.strip():
            st.error("⚠️ Mother's full name is required.")
        else:
            fid = st.session_state.reg_fetus_id
            save_patient(
                fetus_id       = fid,
                researcher_id  = rid,
                father_name    = f_name.strip(),
                mother_name    = m_name.strip(),
                mother_age     = int(m_age),
                father_age     = int(f_age),
                pregnancy_week = int(preg),
                sickle_father  = f_sc,
                sickle_mother  = m_sc,
                lactose        = f_la or m_la,
                vitamin        = f_vi or m_vi,
                known_snp      = False,
            )
            st.session_state.saved_fetus_id  = fid
            st.session_state.mother_features = {}
            st.session_state.father_features = {}
            st.session_state.last_prediction = None
            st.session_state.last_proba      = None
            st.session_state.reg_fetus_id    = generate_fetus_id()
            st.session_state.page            = "SNP Upload"
            st.success(f"✅ Patient registered! Gene ID: **{fid}**")
            st.rerun()
