# """
# pages/model_comparison.py — Page 6: Model Performance Comparison
# Charts: Grouped Bar + Pie only (radar removed per requirements).
# """
# import os, sys
# ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# sys.path.insert(0, ROOT)

# import streamlit as st
# import streamlit.components.v1 as components
# import pandas as pd

# from models.train_model import models_exist, load_metrics, load_data_source_info, TARGET_SNPS
# from utils.charts       import apex_grouped_bar, apex_bar, apex_pie


# def _div():
#     st.markdown('<hr style="border:none;border-top:1.5px solid #eef4f4;margin:20px 0;"/>', unsafe_allow_html=True)


# def _section(title):
#     st.markdown(
#         f'<div style="display:flex;align-items:center;gap:10px;margin:4px 0 14px;">'
#         f'<div style="width:4px;height:22px;background:linear-gradient(180deg,#f5a623,#e8921a);'
#         f'border-radius:4px;flex-shrink:0;"></div>'
#         f'<div style="font-size:15px;font-weight:700;color:#006060;">{title}</div></div>',
#         unsafe_allow_html=True)


# def show_model_comparison():
#     st.markdown(
#         '<h1 style="margin:0 0 2px;">🤖 Model Comparison</h1>'
#         '<p style="color:#888;font-size:13px;margin:0 0 18px;">'
#         'Side-by-side performance analytics for trained ML models</p>',
#         unsafe_allow_html=True)

#     if not models_exist():
#         st.markdown(
#             '<div style="background:#fff5f5;border:1.5px solid #e74c3c;border-radius:14px;'
#             'padding:22px 26px;text-align:center;margin-bottom:18px;">'
#             '<div style="font-size:32px;margin-bottom:10px;">⚠️</div>'
#             '<b style="color:#c0392b;font-size:16px;">Models Not Trained</b>'
#             '<div style="color:#555;font-size:13.5px;margin-top:6px;">'
#             'Go to Dashboard and click "Train / Retrain ML Models".</div></div>',
#             unsafe_allow_html=True)
#         if st.button("← Go to Dashboard", key="mc_dash"):
#             st.session_state.page = "Dashboard"
#             st.rerun()
#         st.stop()

#     mets    = load_metrics()
#     rf_m    = mets.get("rf", {})
#     xgb_m   = mets.get("xgb", {})
#     xgb_name = xgb_m.get("name", "XGBoost")

#     METRIC_KEYS = ["accuracy", "precision", "recall", "roc_auc", "cv_mean"]
#     METRIC_LBLS = ["Accuracy", "Precision", "Recall", "ROC-AUC", "CV Mean"]

#     # ── Scorecards ────────────────────────────────────────
#     _section("📊 Model Performance Scorecards")
#     for m, default_label, accent in [
#         (rf_m, "🌲 Random Forest",      "#008080"),
#         (xgb_m, f"🌳 {xgb_name}",      "#f5a623"),
#     ]:
#         if not m:
#             continue
#         name = m.get("name", default_label)
#         st.markdown(
#             f'<div style="background:linear-gradient(90deg,#f8fdfd,#f0fafa);'
#             f'border-radius:13px;padding:14px 20px 10px;margin-bottom:12px;'
#             f'border-left:4px solid {accent};">'
#             f'<div style="font-size:14px;font-weight:700;color:#005858;">'
#             f'{default_label} — {name}</div>'
#             f'</div>',
#             unsafe_allow_html=True)

#         c1, c2, c3, c4, c5 = st.columns(5)
#         c1.metric("Accuracy",     f"{m.get('accuracy',  0)*100:.1f}%")
#         c2.metric("Precision",    f"{m.get('precision', 0)*100:.1f}%")
#         c3.metric("Recall",       f"{m.get('recall',    0)*100:.1f}%")
#         c4.metric("ROC-AUC",      f"{m.get('roc_auc',  0):.4f}")
#         c5.metric("CV Mean ± Std",
#                   f"{m.get('cv_mean',0)*100:.1f}%",
#                   f"±{m.get('cv_std',0)*100:.1f}%")
#         st.markdown("<br/>", unsafe_allow_html=True)

#     # ── Grouped bar — all metrics ─────────────────────────
#     _section("📈 Metrics Comparison (Grouped Bar)")
#     rf_vals = [round(rf_m.get(k, 0), 4) for k in METRIC_KEYS]
#     xgb_vals = [round(xgb_m.get(k, 0), 4) for k in METRIC_KEYS]

#     components.html(apex_grouped_bar(
#         categories  = METRIC_LBLS,
#         series_list = [
#             {"name": "Random Forest", "data": rf_vals, "color": "#008080"},
#             {"name": xgb_name,         "data": xgb_vals, "color": "#f5a623"},
#         ],
#         title  = "",
#         height = 300,
#     ), height=315)
#     _div()

#     # ── Pie — accuracy comparison ─────────────────────────
#     _section("🥧 Accuracy Comparison")
#     pie_col, _ = st.columns([1, 1])
#     with pie_col:
#         components.html(apex_pie(
#             labels = ["Random Forest", xgb_name],
#             values = [round(rf_m.get("accuracy", 0) * 100, 1),
#                       round(xgb_m.get("accuracy", 0) * 100, 1)],
#             colors = ["#008080", "#f5a623"],
#             title  = "",
#             height = 260,
#         ), height=275)

#     _div()

#     # ... Metrics Comparison (Grouped Bar) section removed ...

#     # ── Confusion Matrices ────────────────────────────────
#     _section("🔲 Confusion Matrices")
#     LABELS = ["Low Risk", "Moderate", "High Risk"]
#     cm1, cm2 = st.columns(2, gap="large")

#     with cm1:
#         st.markdown(
#             '<div style="font-size:14px;font-weight:700;color:#006060;margin-bottom:8px;">'
#             '🌲 Random Forest</div>',
#             unsafe_allow_html=True)
#         st.dataframe(
#             pd.DataFrame(rf_m.get("confusion_matrix", [[0]*3]*3),
#                          index=LABELS, columns=LABELS),
#             use_container_width=True)

#     with cm2:
#         st.markdown(
#             '<div style="font-size:14px;font-weight:700;color:#c47c0a;margin-bottom:8px;">'
#             '🌳 XGBoost</div>',
#             unsafe_allow_html=True)
#         st.dataframe(
#             pd.DataFrame(xgb_m.get("confusion_matrix", [[0]*3]*3),
#                          index=LABELS, columns=LABELS),
#             use_container_width=True)

#     _div()

#     # ── Feature Importance ────────────────────────────────
#     _section("🔍 Feature Importance per SNP")
#     fi1, fi2 = st.columns(2, gap="large")

#     with fi1:
#         st.markdown(
#             '<div style="font-size:14px;font-weight:700;color:#006060;margin-bottom:8px;">'
#             '🌲 Random Forest</div>',
#             unsafe_allow_html=True)
#         fi_rf = rf_m.get("feature_importance", [0]*10)
#         df_rf = pd.DataFrame({
#             "SNP": TARGET_SNPS,
#             "Importance": fi_rf
#         })
#         st.dataframe(df_rf, use_container_width=True)

#     with fi2:
#         st.markdown(
#             '<div style="font-size:14px;font-weight:700;color:#c47c0a;margin-bottom:8px;">'
#             '🌳 XGBoost</div>',
#             unsafe_allow_html=True)
#         fi_xgb = xgb_m.get("feature_importance", [0]*10)
#         df_xgb = pd.DataFrame({
#             "SNP": TARGET_SNPS,
#             "Importance": fi_xgb
#         })
#         st.dataframe(df_xgb, use_container_width=True)

#     _div()

#     # ── Dataset info ──────────────────────────────────────
#     ds   = load_data_source_info()
#     dist = ds.get("distribution", {})
#     st.info(
#         f"📁 **Training Source:** {ds.get('source','—')}  "
#         f"| **Total Samples:** {ds.get('n_samples',0)}  \n"
#         f"**Low Risk:** {dist.get('low_risk',0)}  "
#         f"| **Moderate:** {dist.get('moderate_risk',0)}  "
#         f"| **High Risk:** {dist.get('high_risk',0)}  "
#         f"| **SNP Markers:** {', '.join(TARGET_SNPS)}"
#     )

"""
pages/model_comparison.py — Page 6: Model Performance Comparison
Charts: Grouped Bar + Pie only (radar removed per requirements).
"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import streamlit as st
import streamlit.components.v1 as components
import pandas as pd

from models.train_model import models_exist, load_metrics, load_data_source_info, TARGET_SNPS
from utils.charts       import apex_grouped_bar, apex_bar, apex_pie


def _div():
    st.markdown('<hr style="border:none;border-top:1.5px solid #eef4f4;margin:20px 0;"/>', unsafe_allow_html=True)


def _section(title):
    st.markdown(
        f'<div style="display:flex;align-items:center;gap:10px;margin:4px 0 14px;">'
        f'<div style="width:4px;height:22px;background:linear-gradient(180deg,#f5a623,#e8921a);'
        f'border-radius:4px;flex-shrink:0;"></div>'
        f'<div style="font-size:15px;font-weight:700;color:#006060;">{title}</div></div>',
        unsafe_allow_html=True)


def _safe_fi(fi_raw: list, n: int) -> list:
    """
    Safely align a feature-importance list to exactly n entries.
    - If fi_raw is longer  → truncate to n
    - If fi_raw is shorter → pad with 0.0
    - If fi_raw is empty   → return [0.0] * n
    No existing logic is changed; this is a pure safety helper.
    """
    fi = list(fi_raw) if fi_raw else []
    if len(fi) >= n:
        return fi[:n]
    return fi + [0.0] * (n - len(fi))


def show_model_comparison():
    st.markdown(
        '<h1 style="margin:0 0 2px;">🤖 Model Comparison</h1>'
        '<p style="color:#888;font-size:13px;margin:0 0 18px;">'
        'Side-by-side performance analytics for trained ML models</p>',
        unsafe_allow_html=True)

    if not models_exist():
        st.markdown(
            '<div style="background:#fff5f5;border:1.5px solid #e74c3c;border-radius:14px;'
            'padding:22px 26px;text-align:center;margin-bottom:18px;">'
            '<div style="font-size:32px;margin-bottom:10px;">⚠️</div>'
            '<b style="color:#c0392b;font-size:16px;">Models Not Trained</b>'
            '<div style="color:#555;font-size:13.5px;margin-top:6px;">'
            'Go to Dashboard and click "Train / Retrain ML Models".</div></div>',
            unsafe_allow_html=True)
        if st.button("← Go to Dashboard", key="mc_dash"):
            st.session_state.page = "Dashboard"
            st.rerun()
        st.stop()

    mets    = load_metrics()
    rf_m    = mets.get("rf", {})
    xgb_m   = mets.get("xgb", {})
    xgb_name = xgb_m.get("name", "XGBoost")

    METRIC_KEYS = ["accuracy", "precision", "recall", "roc_auc", "cv_mean"]
    METRIC_LBLS = ["Accuracy", "Precision", "Recall", "ROC-AUC", "CV Mean"]

    n_snps = len(TARGET_SNPS)   # always 10

    # ── Scorecards ────────────────────────────────────────
    _section("📊 Model Performance Scorecards")
    for m, default_label, accent in [
        (rf_m,  "🌲 Random Forest", "#008080"),
        (xgb_m, f"🌳 {xgb_name}",   "#f5a623"),
    ]:
        if not m:
            continue
        name = m.get("name", default_label)
        st.markdown(
            f'<div style="background:linear-gradient(90deg,#f8fdfd,#f0fafa);'
            f'border-radius:13px;padding:14px 20px 10px;margin-bottom:12px;'
            f'border-left:4px solid {accent};">'
            f'<div style="font-size:14px;font-weight:700;color:#005858;">'
            f'{default_label} — {name}</div>'
            f'</div>',
            unsafe_allow_html=True)

        c1, c2, c3, c4, c5 = st.columns(5)
        c1.metric("Accuracy",      f"{m.get('accuracy',  0)*100:.1f}%")
        c2.metric("Precision",     f"{m.get('precision', 0)*100:.1f}%")
        c3.metric("Recall",        f"{m.get('recall',    0)*100:.1f}%")
        c4.metric("ROC-AUC",       f"{m.get('roc_auc',  0):.4f}")
        c5.metric("CV Mean ± Std",
                  f"{m.get('cv_mean', 0)*100:.1f}%",
                  f"±{m.get('cv_std', 0)*100:.1f}%")
        st.markdown("<br/>", unsafe_allow_html=True)

    # ── Grouped bar — all metrics (native Streamlit chart) ──────────
    _section("📈 Metrics Comparison (Grouped Bar)")
    rf_vals  = [round(rf_m.get(k,  0) * 100, 2) for k in METRIC_KEYS]
    xgb_vals = [round(xgb_m.get(k, 0) * 100, 2) for k in METRIC_KEYS]

    chart_df = pd.DataFrame(
        {
            "Random Forest": rf_vals,
            xgb_name:        xgb_vals,
        },
        index=METRIC_LBLS,
    )
    st.bar_chart(chart_df, height=340, use_container_width=True)
    st.caption("Values shown as percentages (%). ROC-AUC multiplied ×100 for scale consistency.")
    _div()

    # ── Pie — accuracy comparison ─────────────────────────
    _section("🥧 Accuracy Comparison")
    pie_col, _ = st.columns([1, 1])
    with pie_col:
        components.html(apex_pie(
            labels = ["Random Forest", xgb_name],
            values = [round(rf_m.get("accuracy",  0) * 100, 1),
                      round(xgb_m.get("accuracy", 0) * 100, 1)],
            colors = ["#008080", "#f5a623"],
            title  = "",
            height = 260,
        ), height=275)

    _div()
    
    # ── Feature Importance ────────────────────────────────
    # FIX: use _safe_fi() so the list always matches len(TARGET_SNPS)
    _section("🔍 Feature Importance per SNP")
    fi1, fi2 = st.columns(2, gap="large")

    with fi1:
        st.markdown(
            '<div style="font-size:14px;font-weight:700;color:#006060;margin-bottom:8px;">'
            '🌲 Random Forest</div>',
            unsafe_allow_html=True)
        fi_rf  = _safe_fi(rf_m.get("feature_importance", []), n_snps)
        df_rf  = pd.DataFrame({"SNP": TARGET_SNPS, "Importance": fi_rf})
        st.dataframe(df_rf, use_container_width=True, hide_index=True)

    with fi2:
        st.markdown(
            '<div style="font-size:14px;font-weight:700;color:#c47c0a;margin-bottom:8px;">'
            '🌳 XGBoost</div>',
            unsafe_allow_html=True)
        fi_xgb = _safe_fi(xgb_m.get("feature_importance", []), n_snps)
        df_xgb = pd.DataFrame({"SNP": TARGET_SNPS, "Importance": fi_xgb})
        st.dataframe(df_xgb, use_container_width=True, hide_index=True)

    _div()

    # ── Dataset info ──────────────────────────────────────
    ds   = load_data_source_info()
    dist = ds.get("distribution", {})
    st.info(
        f"📁 **Training Source:** {ds.get('source','—')}  "
        f"| **Total Samples:** {ds.get('n_samples',0)}  \n"
        f"**Low Risk:** {dist.get('low_risk',0)}  "
        f"| **Moderate:** {dist.get('moderate_risk',0)}  "
        f"| **High Risk:** {dist.get('high_risk',0)}  "
        f"| **SNP Markers:** {', '.join(TARGET_SNPS)}"
    )