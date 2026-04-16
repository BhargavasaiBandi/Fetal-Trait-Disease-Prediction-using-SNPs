"""
pages/dashboard.py — Page 1: Research Dashboard
"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import streamlit as st
import streamlit.components.v1 as components

from database.db_manager import get_patient_count, get_prediction_count, get_risk_distribution
from models.train_model  import (
    train_all_models, models_exist, load_metrics,
    load_data_source_info, get_snp_panel,
)
from utils.charts import apex_bar, apex_pie, apex_grouped_bar


def _div():
    st.markdown('<hr style="border:none;border-top:1.5px solid #eef4f4;margin:20px 0;"/>', unsafe_allow_html=True)


def _section(title):
    st.markdown(
        f'<div style="display:flex;align-items:center;gap:10px;margin:4px 0 14px;">'
        f'<div style="width:4px;height:22px;background:linear-gradient(180deg,#f5a623,#e8921a);'
        f'border-radius:4px;flex-shrink:0;"></div>'
        f'<div style="font-size:15px;font-weight:700;color:#006060;">{title}</div>'
        f'</div>',
        unsafe_allow_html=True)


def show_dashboard():
    # Auto-train on first run
    if not models_exist():
        st.markdown(
            '<div style="background:linear-gradient(135deg,#f0fdf8,#e8f8f2);'
            'border:1.5px solid #b8e8d8;border-radius:14px;'
            'padding:22px 26px;margin-bottom:18px;">'
            '<b style="color:#006060;font-size:16px;">⚙️ First-Time Setup</b>'
            '<div style="color:#444;font-size:13.5px;margin-top:6px;">'
            'Training ML models on synthetic GWAS dataset. This happens only once.</div></div>',
            unsafe_allow_html=True)
        with st.spinner("Training Random Forest + Extra Trees / XGBoost..."):
            train_all_models()
        st.rerun()

    rid   = st.session_state.researcher_id
    rname = st.session_state.researcher_name

    # ── Page Header ───────────────────────────────────────
    hc1, hc2 = st.columns([4, 1])
    with hc1:
        st.markdown(
            '<h1 style="margin:0 0 2px;">📊 Research Dashboard</h1>'
            '<p style="color:#888;font-size:13px;margin:0;">Overview of research activity and ML model performance</p>',
            unsafe_allow_html=True)
    with hc2:
        st.markdown(
            f'<div style="text-align:right;padding-top:8px;">'
            f'<div style="font-size:13px;font-weight:700;color:#333;">{rname}</div>'
            f'<div style="font-size:11.5px;color:#008080;font-weight:600;">{rid}</div>'
            f'</div>', unsafe_allow_html=True)

    _div()

    # ── KPI Cards ─────────────────────────────────────────
    total_p = get_patient_count(rid)
    total_r = get_prediction_count(rid)
    trained = "✅ Ready" if models_exist() else "⚠️ Not Trained"

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("🧑‍⚕️ Total Patients",    total_p)
    m2.metric("🔬 Predictions Made",    total_r)
    m3.metric("🧬 Target SNP Markers",  10)
    m4.metric("🤖 Models Status",       trained)

    _div()

    # ── Charts + SNP Panel row ────────────────────────────
    dist = get_risk_distribution(rid)
    ch1, ch2 = st.columns([1, 1], gap="large")

    with ch1:
        _section("📊 Risk Distribution")
        if any(dist.values()):
            lo = dist.get("Low", 0); mo = dist.get("Moderate", 0); hi = dist.get("High", 0)
            components.html(apex_bar(
                categories  = ["Low Risk", "Moderate", "High Risk"],
                data        = [lo, mo, hi],
                series_name = "Patients",
                colors      = ["#4ecdc4", "#f5a623", "#ef9a9a"],
                title       = "",
                height      = 240,
            ), height=255)
        else:
            st.markdown(
                '<div style="background:linear-gradient(135deg,#f8fffe,#f0fcfc);'
                'border:1.5px dashed #c0dede;border-radius:14px;'
                'padding:40px 20px;text-align:center;margin-bottom:4px;">'
                '<div style="font-size:32px;margin-bottom:10px;">📊</div>'
                '<div style="color:#888;font-size:14px;font-weight:600;">No prediction records yet.</div>'
                '<div style="color:#aaa;font-size:12.5px;margin-top:4px;">'
                'Register patients and run predictions to see the distribution.</div></div>',
                unsafe_allow_html=True)

        st.markdown("<br/>", unsafe_allow_html=True)
        _section("🥧 Risk Proportion")
        if any(dist.values()):
            lo = dist.get("Low", 0); mo = dist.get("Moderate", 0); hi = dist.get("High", 0)
            total_dist = lo + mo + hi
            if total_dist > 0:
                components.html(apex_pie(
                    labels = ["Low Risk", "Moderate", "High Risk"],
                    values = [lo, mo, hi],
                    colors = ["#4ecdc4", "#f5a623", "#ef9a9a"],
                    title  = "",
                    height = 240,
                ), height=255)
        else:
            st.markdown(
                '<div style="background:linear-gradient(135deg,#f8fffe,#f0fcfc);'
                'border:1.5px dashed #c0dede;border-radius:14px;'
                'padding:40px 20px;text-align:center;">'
                '<div style="font-size:32px;">🥧</div>'
                '<div style="color:#888;font-size:14px;margin-top:8px;">No data yet.</div></div>',
                unsafe_allow_html=True)

    with ch2:
        _section("🧬 Target SNP Panel")
        snp_df = get_snp_panel()
        st.dataframe(snp_df, height=380, hide_index=True, use_container_width=True)

    _div()

    # ── Train Button ──────────────────────────────────────
    _section("🚀 ML Model Training")
    st.markdown(
        '<p style="color:#666;font-size:13.5px;margin-bottom:14px;">'
        'Train or retrain Random Forest + XGBoost/Extra Trees on the synthetic GWAS dataset. '
        'Models auto-train on first load.</p>',
        unsafe_allow_html=True)


    if st.button("🚀  Train / Retrain ML Models", key="train_btn", use_container_width=True):
        prog = st.progress(0, text="Initializing...")
        msgs = []
        warning_msg = None

        def cb(msg):
            msgs.append(msg)
            prog.progress(min(len(msgs) * 12, 100), text=msg)

        with st.spinner("Training models..."):
            try:
                metrics = train_all_models(progress_callback=cb)
                prog.progress(100, text="Complete!")
                # Show XGBoost warning if present
                if not metrics.get("xgboost_installed", True):
                    warning_msg = metrics.get("xgboost_warning", "")
                st.success("✅ Models trained and saved successfully!")
                if warning_msg:
                    st.warning(warning_msg)
                st.rerun()
            except Exception as e:
                st.error(f"Training error: {e}")

    _div()

    # ── Model Performance ─────────────────────────────────
    if models_exist():
        _section("🤖 Model Performance Summary")
        mets = load_metrics()

        # Show XGBoost warning if present
        if not mets.get("xgboost_installed", True):
            warning_msg = mets.get("xgboost_warning", "")
            if warning_msg:
                st.warning(warning_msg)

        for mkey, default_label, accent in [
            ("rf",           "🌲 Random Forest",          "#008080"),
            ("xgb_fallback", "🌳 XGBoost / Extra Trees",  "#f5a623"),
        ]:
            m = mets.get(mkey, {})
            if not m:
                continue
            name = m.get("name", default_label)

            st.markdown(
                f'<div style="background:linear-gradient(90deg,#f8fdfd,#f0fafa);'
                f'border-radius:12px;padding:12px 18px;border-left:3px solid {accent};margin-bottom:12px;">'
                f'<span style="font-weight:700;color:#006060;font-size:14px;">'
                f'{default_label} — {name}</span>'
                f'</div>',
                unsafe_allow_html=True)

            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Accuracy",  f"{m.get('accuracy',0)*100:.1f}%")
            c2.metric("Precision", f"{m.get('precision',0)*100:.1f}%")
            c3.metric("Recall",    f"{m.get('recall',0)*100:.1f}%")
            c4.metric("ROC-AUC",   f"{m.get('roc_auc',0):.4f}")
            st.markdown("<br/>", unsafe_allow_html=True)

        ds    = load_data_source_info()
        dist2 = ds.get("distribution", {})
        # Make synthetic/real data usage explicit
        st.info(
            f"📁 **Training Source:** {ds.get('source','—')}  |  "
            f"**Total Samples:** {ds.get('n_samples',0)}  |  "
            f"**Low:** {dist2.get('low_risk',0)}  "
            f"**Moderate:** {dist2.get('moderate_risk',0)}  "
            f"**High:** {dist2.get('high_risk',0)}"
        )
