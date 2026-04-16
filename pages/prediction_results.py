# import streamlit as st
# import numpy as np
# import pandas as pd
# from models.train_model import models_exist, predict_risk, TARGET_SNPS, SNP_INFO
# from utils.genotype_encoder import combine_parent_features, SNP_META
# from database.db_manager import save_prediction
# import importlib

# RISK_COLORS = {"High": "#e74c3c", "Moderate": "#f5a623", "Low": "#27ae60"}
# RISK_BG     = {"High": "#fff5f5", "Moderate": "#fff9ee", "Low": "#f0fdf8"}
# CODE_TO_LABEL = {0: "Low", 1: "Moderate", 2: "High"}

# # Helper functions

# def get_risk_label(pct):
#     if pct >= 67:
#         return "High"
#     elif pct >= 34:
#         return "Moderate"
#     else:
#         return "Low"

# def snp_pct(val):
#     if val == -1:
#         return 50
#     return int(round((val / 2) * 100))

# def _section(title):
#     st.markdown(
#         f'<div style="display:flex;align-items:center;gap:10px;margin:4px 0 14px;">'
#         f'<div style="width:4px;height:22px;background:linear-gradient(180deg,#f5a623,#e8921a);'
#         f'border-radius:4px;flex-shrink:0;"></div>'
#         f'<div style="font-size:15px;font-weight:700;color:#006060;">{title}</div>'
#         f'</div>',
#         unsafe_allow_html=True)

# def show_prediction_results():
#     importlib.reload(__import__('models.train_model'))
#     rid = st.session_state.researcher_id
#     st.markdown('<h1>🔬 Prediction Results</h1>', unsafe_allow_html=True)
#     if not models_exist():
#         st.error("ML Models Not Trained. Go to Dashboard to train them first.")
#         if st.button("← Go to Dashboard", key="pr_dash"):
#             st.session_state.page = "Dashboard"
#             st.rerun()
#         st.stop()
#     mf = st.session_state.mother_features
#     ff = st.session_state.father_features
#     if not mf or not ff:
#         st.warning("Parent SNP Data Missing. Upload genotype files first to run prediction.")
#         if st.button("← Go to SNP Upload", key="pr_snp"):
#             st.session_state.page = "SNP Upload"
#             st.rerun()
#         st.stop()
#     model_choice = st.selectbox(
#         "🤖 Select ML Model",
#         ["rf", "xgb"],
#         format_func=lambda x: "🌲 Random Forest" if x == "rf" else "🌳 XGBoost",
#         key="model_sel")
#     if st.button("🚀  Run Genetic Risk Prediction", key="run_pred", use_container_width=True, type="primary"):
#         if model_choice not in ["rf", "xgb"]:
#             st.error("Invalid model selection. Please choose Random Forest or XGBoost.")
#             st.stop()
#         with st.spinner("Analysing SNP data..."):
#             importlib.reload(__import__('models.train_model'))
#             vec = combine_parent_features(mf, ff)
#             code, proba = predict_risk(vec, model_choice)
#             sc_val = np.mean([mf.get("rs334", 1), ff.get("rs334", 1)])
#             la_val = 2 - np.mean([mf.get("rs4988235", 1), ff.get("rs4988235", 1)])
#             vi_val = np.mean([mf.get("rs1801133", 1), ff.get("rs1801133", 1)])
#             sc_pct = snp_pct(sc_val)
#             la_pct = snp_pct(la_val)
#             vi_pct = snp_pct(vi_val)
#             sc_risk = get_risk_label(sc_pct)
#             la_risk = get_risk_label(la_pct)
#             vi_risk = get_risk_label(vi_pct)
#             overall_pct = max(sc_pct, la_pct, vi_pct)
#             overall = get_risk_label(overall_pct)
#             # Physical traits
#             eye   = {0: "Brown",  1: "Hazel/Green", 2: "Blue"  }.get(round(np.mean([mf.get("rs12913832", 1), ff.get("rs12913832", 1)])), "Brown")
#             hair  = {0: "Black",  1: "Brown/Auburn", 2: "Blonde"}.get(round(np.mean([mf.get("rs1805007", 1), ff.get("rs1805007", 1)])),  "Black")
#             skin  = {0: "Dark",   1: "Medium/Olive", 2: "Light" }.get(round(np.mean([mf.get("rs1426654", 1), ff.get("rs1426654", 1)])),  "Medium")
#             save_prediction(
#                 st.session_state.saved_fetus_id, rid,
#                 sc_risk, sc_pct, la_risk, la_pct, vi_risk, vi_pct,
#                 eye, hair, skin, model_choice,
#                 {**mf, **{f"f_{k}": v for k, v in ff.items()}},
#                 overall,
#             )
#             st.session_state.last_prediction = {
#                 "overall": overall,
#                 "overall_pct": overall_pct,
#                 "model": model_choice,
#                 "sc_risk": sc_risk,
#                 "sc_pct": sc_pct,
#                 "la_risk": la_risk,
#                 "la_pct": la_pct,
#                 "vi_risk": vi_risk,
#                 "vi_pct": vi_pct,
#                 "eye": eye,
#                 "hair": hair,
#                 "skin": skin,
#                 "proba": list(proba),
#             }
#         st.rerun()
#     pred = st.session_state.last_prediction
#     if not pred:
#         st.info("Select a model and click Run Prediction. Results will appear here after analysis.")
#         st.stop()
#     overall = pred["overall"]
#     overall_pct = pred["overall_pct"]
#     # Set banner color by risk
#     if overall == "Low":
#         banner_bg = "linear-gradient(90deg,#27ae60,#6ee7b7)"  # green
#     elif overall == "Moderate":
#         banner_bg = "linear-gradient(90deg,#f5a623,#ffe066)"  # yellow
#     else:
#         banner_bg = "linear-gradient(90deg,#ff6b6b,#ff8e53)"  # red
#     mname = "Random Forest" if pred["model"] == "rf" else "XGBoost / Extra Trees"
#     st.markdown(f'<div style="background:{banner_bg};color:#fff;border-radius:24px;padding:32px 36px 24px 36px;margin-bottom:22px;display:flex;justify-content:space-between;align-items:center;">'
#                 f'<div>'
#                 f'<div style="font-size:15px;font-weight:700;opacity:.85;text-transform:uppercase;letter-spacing:.8px;">OVERALL GENETIC RISK</div>'
#                 f'<div style="font-size:44px;font-weight:900;margin-top:4px;">{overall} Risk</div>'
#                 f'</div>'
#                 f'<div style="text-align:right;opacity:.9;">'
#                 f'<div style="font-size:13px;text-transform:uppercase;letter-spacing:.4px;">MODEL USED</div>'
#                 f'<div style="font-size:20px;font-weight:700;margin-top:2px;">{mname}</div>'
#                 f'</div></div>', unsafe_allow_html=True)
#     # Disease risk metrics
#     _section("🩺 Disease Risk Metrics")
#     mc1, mc2, mc3, mc4 = st.columns(4)
#     mc1.markdown(f'<div style="font-size:15px;color:#888;">Overall Risk</div><div style="font-size:38px;font-weight:800;">{overall}</div>', unsafe_allow_html=True)
#     for col, label, risk, pct, icon in [
#         (mc2, "Sickle Cell", pred["sc_risk"], pred["sc_pct"], "<span style='font-size:22px;'>🩸</span>"),
#         (mc3, "Lactose", pred["la_risk"], pred["la_pct"], "<span style='font-size:22px;'>🥛</span>"),
#         (mc4, "Vitamin Def.", pred["vi_risk"], pred["vi_pct"], "<span style='font-size:22px;'>💊</span>"),
#     ]:
#         col.markdown(f'{icon} <span style="font-size:15px;color:#888;">{label}</span><div style="font-size:38px;font-weight:800;">{risk}</div>'
#                      f'<div style="margin-top:2px;"><span style="background:#1a7f37;color:#fff;padding:2px 10px;border-radius:16px;font-size:15px;font-weight:700;">↑ {pct}%</span></div>', unsafe_allow_html=True)
#     # Progress bars with color matching risk label
#     for pct, label, risk in [
#         (pred["sc_pct"], "Sickle Cell Risk", pred["sc_risk"]),
#         (pred["la_pct"], "Lactose Risk", pred["la_risk"]),
#         (pred["vi_pct"], "Vitamin Deficiency Risk", pred["vi_risk"]),
#     ]:
#         if risk == "High":
#             color = "#e74c3c"
#         elif risk == "Moderate":
#             color = "#f5a623"
#         else:
#             color = "#27ae60"
#         st.markdown(
#             f'<div style="display:flex;align-items:center;gap:12px;margin-bottom:10px;">'
#             f'<div style="font-size:15px;color:#888;font-weight:600;min-width:185px;">{label}</div>'
#             f'<div style="flex:1;background:#222;border-radius:99px;height:14px;overflow:hidden;">'
#             f'<div style="width:{min(int(pct),100)}%;height:14px;background:{color};'
#             f'border-radius:99px;transition:width 0.5s ease;"></div>'
#             f'</div>'
#             f'<div style="font-size:15px;font-weight:700;color:#888;min-width:42px;text-align:right;">'
#             f'{risk} ({pct:.0f}%)</div>'
#             f'</div>',
#             unsafe_allow_html=True)
#     st.markdown("<hr style='border:none;border-top:1.5px solid #eef4f4;margin:20px 0;' />", unsafe_allow_html=True)
#     # Risk analysis charts (bar and donut for overall)
#     import plotly.graph_objects as go
#     _section("📊 Risk Analysis Charts")
#     ch1, ch2 = st.columns(2, gap="large")
#     with ch1:
#         st.markdown('<div style="font-size:15px;font-weight:700;color:#444;margin-bottom:6px;">Overall Risk Result</div>', unsafe_allow_html=True)
#         donut_label = [pred["overall"]]
#         donut_value = [100]
#         donut_color = [RISK_COLORS.get(pred["overall"], "#27ae60")]
#         donut_fig = go.Figure(data=[go.Pie(
#             labels=donut_label,
#             values=donut_value,
#             hole=0.6,
#             marker=dict(colors=donut_color),
#             textinfo="label",
#             insidetextorientation="radial"
#         )])
#         donut_fig.update_layout(margin=dict(t=10, b=10, l=10, r=10), showlegend=False)
#         st.plotly_chart(donut_fig, use_container_width=True)
#     with ch2:
#         st.markdown('<div style="font-size:15px;font-weight:700;color:#444;margin-bottom:6px;">Disease Risk Values (%)</div>', unsafe_allow_html=True)
#         bar_labels = ["Sickle Cell", "Lactose", "Vitamin Def."]
#         bar_values = [pred["sc_pct"], pred["la_pct"], pred["vi_pct"]]
#         bar_risks = [pred["sc_risk"], pred["la_risk"], pred["vi_risk"]]
#         bar_colors = [RISK_COLORS.get(risk, "#27ae60") for risk in bar_risks]
#         bar_fig = go.Figure(data=[go.Bar(
#             x=bar_labels,
#             y=bar_values,
#             marker_color=bar_colors,
#             text=[f"{v}%" for v in bar_values],
#             textposition="auto"
#         )])
#         bar_fig.update_layout(yaxis=dict(title="Risk %", range=[0, 100]), xaxis=dict(title="Disease"), margin=dict(t=10, b=10, l=10, r=10))
#         st.plotly_chart(bar_fig, use_container_width=True)
#     st.markdown("<hr style='border:none;border-top:1.5px solid #eef4f4;margin:20px 0;' />", unsafe_allow_html=True)
#     # Predicted physical traits
#     _section("✨ Predicted Physical Traits")
#     t1, t2, t3 = st.columns(3)
#     for col, icon, label, value, gene_ref in [
#         (t1, "👁️", "Eye Color",  pred["eye"],  "HERC2 (rs12913832)"),
#         (t2, "💇", "Hair Color", pred["hair"], "MC1R (rs1805007)"),
#         (t3, "🎨", "Skin Tone",  pred["skin"], "SLC24A5 (rs1426654)"),
#     ]:
#         col.markdown(
#             f'<div style="background:linear-gradient(135deg,#f8fdfd,#f0fafa);'
#             f'border:1.5px solid #daeaea;border-radius:14px;'
#             f'padding:20px 14px;text-align:center;">'
#             f'<div style="font-size:32px;margin-bottom:10px;">{icon}</div>'
#             f'<div style="font-size:13px;font-weight:700;color:#888;text-transform:uppercase;'
#             f'letter-spacing:.5px;">{label}</div>'
#             f'<div style="font-size:22px;font-weight:800;color:#006060;margin:6px 0;">{value}</div>'
#             f'<div style="font-size:11px;color:#aaa;">Based on {gene_ref}</div>'
#             f'</div>',
#             unsafe_allow_html=True)
#     st.markdown("<hr style='border:none;border-top:1.5px solid #eef4f4;margin:20px 0;' />", unsafe_allow_html=True)
#     # ... SNP Contribution Analysis table removed ...
#     # High risk alert and booking
#     if overall == "High" or pred["sc_risk"] == "High":
#         st.markdown(
#             '<div style="background:#ffeaea;border:2px solid #e74c3c;border-radius:14px;padding:22px 26px;margin:24px 0 16px 0;">'
#             '<div style="display:flex;align-items:center;gap:16px;">'
#             '<div style="font-size:38px;">🚨</div>'
#             '<div>'
#             '<div style="font-size:20px;font-weight:800;color:#c0392b;margin-bottom:6px;">'
#             'High Genetic Risk — Immediate Consultation Required</div>'
#             '<div style="color:#555;font-size:15px;line-height:1.7;">'
#             'The analysis indicates a <b>High Risk</b> genetic profile. Please consult a qualified <b>Gynecologist</b> or <b>Maternal-Fetal Medicine Specialist</b> immediately. Early intervention significantly improves outcomes.'
#             '</div>'
#             '</div></div></div>',
#             unsafe_allow_html=True)
#         if st.button("📅  Book Gynecologist Appointment", key="book_gyn", use_container_width=True):
#             st.info("🏥 Contact your nearest maternal-fetal medicine department or call your hospital's OB/GYN helpline for an urgent appointment.")
#         st.markdown('<div style="margin-top:10px;">'
#                     '<a href="#" style="display:inline-block;background:#0a2540;color:#fff;padding:10px 18px;border-radius:8px;font-weight:600;text-decoration:none;font-size:15px;">'
#                     'Contact your nearest maternal-fetal medicine</a></div>', unsafe_allow_html=True)
#     if st.button("← Back to SNP Upload", key="pr_back", use_container_width=True, type="secondary"):
#         st.session_state.page = "SNP Upload"
#         st.rerun()
#     if st.button("➕  Register New Patient", key="pr_new", use_container_width=True):
#         st.session_state.saved_fetus_id  = None
#         st.session_state.mother_features = {}
#         st.session_state.father_features = {}
#         st.session_state.mother_genotypes = {}
#         st.session_state.father_genotypes = {}
#         st.session_state.last_prediction = None
#         st.session_state.page = "Patient Registration"
#         st.rerun()


























# import streamlit as st
# import numpy as np
# import pandas as pd
# from models.train_model import models_exist, predict_risk, TARGET_SNPS, SNP_INFO
# from utils.genotype_encoder import combine_parent_features, SNP_META
# from database.db_manager import save_prediction
# import importlib
# import joblib
# import os

# RISK_COLORS   = {"High": "#e74c3c", "Moderate": "#f5a623", "Low": "#27ae60"}
# RISK_BG       = {"High": "#fff5f5", "Moderate": "#fff9ee", "Low": "#f0fdf8"}
# CODE_TO_LABEL = {0: "Low", 1: "Moderate", 2: "High"}

# # ── Helper functions (all unchanged) ─────────────────────────────

# def get_risk_label(pct):
#     if pct >= 67:
#         return "High"
#     elif pct >= 34:
#         return "Moderate"
#     else:
#         return "Low"

# def snp_pct(val):
#     if val == -1:
#         return 50
#     return int(round((val / 2) * 100))

# def _section(title):
#     st.markdown(
#         f'<div style="display:flex;align-items:center;gap:10px;margin:4px 0 14px;">'
#         f'<div style="width:4px;height:22px;background:linear-gradient(180deg,#f5a623,#e8921a);'
#         f'border-radius:4px;flex-shrink:0;"></div>'
#         f'<div style="font-size:15px;font-weight:700;color:#006060;">{title}</div>'
#         f'</div>',
#         unsafe_allow_html=True)


# # ── NEW: safe feature-vector padding helper ───────────────────────
# def _safe_vec(vec: np.ndarray, model_choice: str) -> np.ndarray:
#     """
#     Reads the saved model file to detect how many features it expects,
#     then pads (zeros) or truncates the input vector to exactly that size.
#     Fixes: ValueError: X has N features, but model is expecting M features.
#     No existing logic is changed — purely a shape-alignment step.
#     """
#     ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
#     model_paths = {
#         "rf":  os.path.join(ROOT_DIR, "models", "random_forest.pkl"),
#         "xgb": os.path.join(ROOT_DIR, "models", "extra_trees.pkl"),
#     }
#     path = model_paths.get(model_choice)
#     try:
#         if path and os.path.exists(path):
#             mdl      = joblib.load(path)
#             expected = mdl.n_features_in_
#             current  = vec.shape[1]
#             if current == expected:
#                 return vec                              # already correct
#             elif current < expected:
#                 pad = np.zeros((1, expected - current))
#                 return np.hstack([vec, pad])            # pad with zeros
#             else:
#                 return vec[:, :expected]                # truncate
#     except Exception:
#         pass                                            # fallback: return as-is
#     return vec


# # ── Main page ────────────────────────────────────────────────────

# def show_prediction_results():
#     importlib.reload(__import__('models.train_model'))
#     rid = st.session_state.researcher_id
#     st.markdown('<h1>🔬 Prediction Results</h1>', unsafe_allow_html=True)

#     if not models_exist():
#         st.error("ML Models Not Trained. Go to Dashboard to train them first.")
#         if st.button("← Go to Dashboard", key="pr_dash"):
#             st.session_state.page = "Dashboard"
#             st.rerun()
#         st.stop()

#     mf = st.session_state.mother_features
#     ff = st.session_state.father_features
#     if not mf or not ff:
#         st.warning("Parent SNP Data Missing. Upload genotype files first to run prediction.")
#         if st.button("← Go to SNP Upload", key="pr_snp"):
#             st.session_state.page = "SNP Upload"
#             st.rerun()
#         st.stop()

#     model_choice = st.selectbox(
#         "🤖 Select ML Model",
#         ["rf", "xgb"],
#         format_func=lambda x: "🌲 Random Forest" if x == "rf" else "🌳 XGBoost",
#         key="model_sel")

#     if st.button("🚀  Run Genetic Risk Prediction", key="run_pred",
#                  use_container_width=True, type="primary"):
#         if model_choice not in ["rf", "xgb"]:
#             st.error("Invalid model selection. Please choose Random Forest or XGBoost.")
#             st.stop()

#         with st.spinner("Analysing SNP data..."):
#             importlib.reload(__import__('models.train_model'))
#             vec = combine_parent_features(mf, ff)

#             # ── FIX: align vector length to whatever the saved model expects ──
#             vec = _safe_vec(vec, model_choice)

#             code, proba = predict_risk(vec, model_choice)

#             sc_val  = np.mean([mf.get("rs334",      1), ff.get("rs334",      1)])
#             la_val  = 2 - np.mean([mf.get("rs4988235", 1), ff.get("rs4988235", 1)])
#             vi_val  = np.mean([mf.get("rs1801133",  1), ff.get("rs1801133",  1)])
#             sc_pct  = snp_pct(sc_val)
#             la_pct  = snp_pct(la_val)
#             vi_pct  = snp_pct(vi_val)
#             sc_risk = get_risk_label(sc_pct)
#             la_risk = get_risk_label(la_pct)
#             vi_risk = get_risk_label(vi_pct)
#             overall_pct = max(sc_pct, la_pct, vi_pct)
#             overall     = get_risk_label(overall_pct)

#             eye  = {0: "Brown",  1: "Hazel/Green", 2: "Blue"  }.get(
#                 round(np.mean([mf.get("rs12913832", 1), ff.get("rs12913832", 1)])), "Brown")
#             hair = {0: "Black",  1: "Brown/Auburn", 2: "Blonde"}.get(
#                 round(np.mean([mf.get("rs1805007",  1), ff.get("rs1805007",  1)])), "Black")
#             skin = {0: "Dark",   1: "Medium/Olive", 2: "Light" }.get(
#                 round(np.mean([mf.get("rs1426654",  1), ff.get("rs1426654",  1)])), "Medium")

#             save_prediction(
#                 st.session_state.saved_fetus_id, rid,
#                 sc_risk, sc_pct, la_risk, la_pct, vi_risk, vi_pct,
#                 eye, hair, skin, model_choice,
#                 {**mf, **{f"f_{k}": v for k, v in ff.items()}},
#                 overall,
#             )
#             st.session_state.last_prediction = {
#                 "overall":     overall,
#                 "overall_pct": overall_pct,
#                 "model":       model_choice,
#                 "sc_risk":     sc_risk,
#                 "sc_pct":      sc_pct,
#                 "la_risk":     la_risk,
#                 "la_pct":      la_pct,
#                 "vi_risk":     vi_risk,
#                 "vi_pct":      vi_pct,
#                 "eye":         eye,
#                 "hair":        hair,
#                 "skin":        skin,
#                 "proba":       list(proba),
#             }
#         st.rerun()

#     pred = st.session_state.last_prediction
#     if not pred:
#         st.info("Select a model and click Run Prediction. Results will appear here after analysis.")
#         st.stop()

#     overall     = pred["overall"]
#     overall_pct = pred["overall_pct"]

#     if overall == "Low":
#         banner_bg = "linear-gradient(90deg,#27ae60,#6ee7b7)"
#     elif overall == "Moderate":
#         banner_bg = "linear-gradient(90deg,#f5a623,#ffe066)"
#     else:
#         banner_bg = "linear-gradient(90deg,#ff6b6b,#ff8e53)"

#     mname = "Random Forest" if pred["model"] == "rf" else "XGBoost / Extra Trees"

#     st.markdown(
#         f'<div style="background:{banner_bg};color:#fff;border-radius:24px;'
#         f'padding:32px 36px 24px 36px;margin-bottom:22px;'
#         f'display:flex;justify-content:space-between;align-items:center;">'
#         f'<div>'
#         f'<div style="font-size:15px;font-weight:700;opacity:.85;text-transform:uppercase;letter-spacing:.8px;">'
#         f'OVERALL GENETIC RISK</div>'
#         f'<div style="font-size:44px;font-weight:900;margin-top:4px;">{overall} Risk</div>'
#         f'</div>'
#         f'<div style="text-align:right;opacity:.9;">'
#         f'<div style="font-size:13px;text-transform:uppercase;letter-spacing:.4px;">MODEL USED</div>'
#         f'<div style="font-size:20px;font-weight:700;margin-top:2px;">{mname}</div>'
#         f'</div></div>',
#         unsafe_allow_html=True)

#     # ── Disease risk metrics ──────────────────────────────
#     _section("🩺 Disease Risk Metrics")
#     mc1, mc2, mc3, mc4 = st.columns(4)
#     mc1.markdown(
#         f'<div style="font-size:15px;color:#888;">Overall Risk</div>'
#         f'<div style="font-size:38px;font-weight:800;">{overall}</div>',
#         unsafe_allow_html=True)

#     for col, label, risk, pct, icon in [
#         (mc2, "Sickle Cell",  pred["sc_risk"], pred["sc_pct"], "<span style='font-size:22px;'>🩸</span>"),
#         (mc3, "Lactose",      pred["la_risk"], pred["la_pct"], "<span style='font-size:22px;'>🥛</span>"),
#         (mc4, "Vitamin Def.", pred["vi_risk"], pred["vi_pct"], "<span style='font-size:22px;'>💊</span>"),
#     ]:
#         col.markdown(
#             f'{icon} <span style="font-size:15px;color:#888;">{label}</span>'
#             f'<div style="font-size:38px;font-weight:800;">{risk}</div>'
#             f'<div style="margin-top:2px;"><span style="background:#1a7f37;color:#fff;'
#             f'padding:2px 10px;border-radius:16px;font-size:15px;font-weight:700;">'
#             f'↑ {pct}%</span></div>',
#             unsafe_allow_html=True)

#     for pct, label, risk in [
#         (pred["sc_pct"], "Sickle Cell Risk",       pred["sc_risk"]),
#         (pred["la_pct"], "Lactose Risk",            pred["la_risk"]),
#         (pred["vi_pct"], "Vitamin Deficiency Risk", pred["vi_risk"]),
#     ]:
#         color = "#e74c3c" if risk == "High" else ("#f5a623" if risk == "Moderate" else "#27ae60")
#         st.markdown(
#             f'<div style="display:flex;align-items:center;gap:12px;margin-bottom:10px;">'
#             f'<div style="font-size:15px;color:#888;font-weight:600;min-width:185px;">{label}</div>'
#             f'<div style="flex:1;background:#222;border-radius:99px;height:14px;overflow:hidden;">'
#             f'<div style="width:{min(int(pct),100)}%;height:14px;background:{color};'
#             f'border-radius:99px;transition:width 0.5s ease;"></div>'
#             f'</div>'
#             f'<div style="font-size:15px;font-weight:700;color:#888;min-width:42px;text-align:right;">'
#             f'{risk} ({pct:.0f}%)</div>'
#             f'</div>',
#             unsafe_allow_html=True)

#     st.markdown("<hr style='border:none;border-top:1.5px solid #eef4f4;margin:20px 0;' />",
#                 unsafe_allow_html=True)

#     # ── Risk analysis charts ──────────────────────────────
#     import plotly.graph_objects as go
#     _section("📊 Risk Analysis Charts")
#     ch1, ch2 = st.columns(2, gap="large")

#     with ch1:
#         st.markdown(
#             '<div style="font-size:15px;font-weight:700;color:#444;margin-bottom:6px;">'
#             'Overall Risk Result</div>', unsafe_allow_html=True)
#         donut_fig = go.Figure(data=[go.Pie(
#             labels=[pred["overall"]],
#             values=[100],
#             hole=0.6,
#             marker=dict(colors=[RISK_COLORS.get(pred["overall"], "#27ae60")]),
#             textinfo="label",
#             insidetextorientation="radial",
#         )])
#         donut_fig.update_layout(margin=dict(t=10, b=10, l=10, r=10), showlegend=False)
#         st.plotly_chart(donut_fig, use_container_width=True)

#     with ch2:
#         st.markdown(
#             '<div style="font-size:15px;font-weight:700;color:#444;margin-bottom:6px;">'
#             'Disease Risk Values (%)</div>', unsafe_allow_html=True)
#         bar_labels = ["Sickle Cell", "Lactose", "Vitamin Def."]
#         bar_values = [pred["sc_pct"], pred["la_pct"], pred["vi_pct"]]
#         bar_colors = [RISK_COLORS.get(r, "#27ae60")
#                       for r in [pred["sc_risk"], pred["la_risk"], pred["vi_risk"]]]
#         bar_fig = go.Figure(data=[go.Bar(
#             x=bar_labels, y=bar_values,
#             marker_color=bar_colors,
#             text=[f"{v}%" for v in bar_values],
#             textposition="auto",
#         )])
#         bar_fig.update_layout(
#             yaxis=dict(title="Risk %", range=[0, 100]),
#             xaxis=dict(title="Disease"),
#             margin=dict(t=10, b=10, l=10, r=10),
#         )
#         st.plotly_chart(bar_fig, use_container_width=True)

#     st.markdown("<hr style='border:none;border-top:1.5px solid #eef4f4;margin:20px 0;' />",
#                 unsafe_allow_html=True)

#     # ── Predicted physical traits ─────────────────────────
#     _section("✨ Predicted Physical Traits")
#     t1, t2, t3 = st.columns(3)
#     for col, icon, label, value, gene_ref in [
#         (t1, "👁️", "Eye Color",  pred["eye"],  "HERC2 (rs12913832)"),
#         (t2, "💇", "Hair Color", pred["hair"], "MC1R (rs1805007)"),
#         (t3, "🎨", "Skin Tone",  pred["skin"], "SLC24A5 (rs1426654)"),
#     ]:
#         col.markdown(
#             f'<div style="background:linear-gradient(135deg,#f8fdfd,#f0fafa);'
#             f'border:1.5px solid #daeaea;border-radius:14px;'
#             f'padding:20px 14px;text-align:center;">'
#             f'<div style="font-size:32px;margin-bottom:10px;">{icon}</div>'
#             f'<div style="font-size:13px;font-weight:700;color:#888;text-transform:uppercase;'
#             f'letter-spacing:.5px;">{label}</div>'
#             f'<div style="font-size:22px;font-weight:800;color:#006060;margin:6px 0;">{value}</div>'
#             f'<div style="font-size:11px;color:#aaa;">Based on {gene_ref}</div>'
#             f'</div>',
#             unsafe_allow_html=True)

#     st.markdown("<hr style='border:none;border-top:1.5px solid #eef4f4;margin:20px 0;' />",
#                 unsafe_allow_html=True)

#     # ── High-risk alert ───────────────────────────────────
#     if overall == "High" or pred["sc_risk"] == "High":
#         st.markdown(
#             '<div style="background:#ffeaea;border:2px solid #e74c3c;border-radius:14px;'
#             'padding:22px 26px;margin:24px 0 16px 0;">'
#             '<div style="display:flex;align-items:center;gap:16px;">'
#             '<div style="font-size:38px;">🚨</div>'
#             '<div>'
#             '<div style="font-size:20px;font-weight:800;color:#c0392b;margin-bottom:6px;">'
#             'High Genetic Risk — Immediate Consultation Required</div>'
#             '<div style="color:#555;font-size:15px;line-height:1.7;">'
#             'The analysis indicates a <b>High Risk</b> genetic profile. '
#             'Please consult a qualified <b>Gynecologist</b> or '
#             '<b>Maternal-Fetal Medicine Specialist</b> immediately. '
#             'Early intervention significantly improves outcomes.'
#             '</div></div></div></div>',
#             unsafe_allow_html=True)

#         if st.button("📅  Book Gynecologist Appointment", key="book_gyn",
#                      use_container_width=True):
#             st.info("🏥 Contact your nearest maternal-fetal medicine department "
#                     "or call your hospital's OB/GYN helpline for an urgent appointment.")

#         st.markdown(
#             '<div style="margin-top:10px;">'
#             '<a href="#" style="display:inline-block;background:#0a2540;color:#fff;'
#             'padding:10px 18px;border-radius:8px;font-weight:600;text-decoration:none;font-size:15px;">'
#             'Contact your nearest maternal-fetal medicine</a></div>',
#             unsafe_allow_html=True)

#     # ── Navigation ────────────────────────────────────────
#     if st.button("← Back to SNP Upload", key="pr_back",
#                  use_container_width=True, type="secondary"):
#         st.session_state.page = "SNP Upload"
#         st.rerun()

#     if st.button("➕  Register New Patient", key="pr_new", use_container_width=True):
#         st.session_state.saved_fetus_id   = None
#         st.session_state.mother_features  = {}
#         st.session_state.father_features  = {}
#         st.session_state.mother_genotypes = {}
#         st.session_state.father_genotypes = {}
#         st.session_state.last_prediction  = None
#         st.session_state.page             = "Patient Registration"
#         st.rerun()


















# import streamlit as st
# import numpy as np
# import pandas as pd
# from models.train_model import models_exist, predict_risk, TARGET_SNPS, SNP_INFO
# from utils.genotype_encoder import combine_parent_features, SNP_META
# from database.db_manager import save_prediction
# import importlib

# RISK_COLORS   = {"High": "#e74c3c", "Moderate": "#f5a623", "Low": "#27ae60"}
# RISK_BG       = {"High": "#fff5f5", "Moderate": "#fff9ee", "Low": "#f0fdf8"}
# CODE_TO_LABEL = {0: "Low", 1: "Moderate", 2: "High"}

# # ── Helper functions (all unchanged) ─────────────────────────────

# def get_risk_label(pct):
#     if pct >= 67:
#         return "High"
#     elif pct >= 34:
#         return "Moderate"
#     else:
#         return "Low"

# def snp_pct(val):
#     if val == -1:
#         return 50
#     return int(round((val / 2) * 100))

# def _section(title):
#     st.markdown(
#         f'<div style="display:flex;align-items:center;gap:10px;margin:4px 0 14px;">'
#         f'<div style="width:4px;height:22px;background:linear-gradient(180deg,#f5a623,#e8921a);'
#         f'border-radius:4px;flex-shrink:0;"></div>'
#         f'<div style="font-size:15px;font-weight:700;color:#006060;">{title}</div>'
#         f'</div>',
#         unsafe_allow_html=True)

# # ── Main page ────────────────────────────────────────────────────

# def show_prediction_results():
#     importlib.reload(__import__('models.train_model'))
#     rid = st.session_state.researcher_id
#     st.markdown('<h1>🔬 Prediction Results</h1>', unsafe_allow_html=True)

#     if not models_exist():
#         st.error("ML Models Not Trained. Go to Dashboard to train them first.")
#         if st.button("← Go to Dashboard", key="pr_dash"):
#             st.session_state.page = "Dashboard"
#             st.rerun()
#         st.stop()

#     mf = st.session_state.mother_features
#     ff = st.session_state.father_features
#     if not mf or not ff:
#         st.warning("Parent SNP Data Missing. Upload genotype files first to run prediction.")
#         if st.button("← Go to SNP Upload", key="pr_snp"):
#             st.session_state.page = "SNP Upload"
#             st.rerun()
#         st.stop()

#     model_choice = st.selectbox(
#         "🤖 Select ML Model",
#         ["rf", "xgb"],
#         format_func=lambda x: "🌲 Random Forest" if x == "rf" else "🌳 XGBoost",
#         key="model_sel")

#     if st.button("🚀  Run Genetic Risk Prediction", key="run_pred",
#                  use_container_width=True, type="primary"):
#         with st.spinner("Analysing SNP data..."):
#             importlib.reload(__import__('models.train_model'))
#             from models.train_model import predict_risk as _predict_risk

#             # combine_parent_features produces a 10-feature vector (10 SNPs).
#             # predict_risk in train_model.py auto-pads it to 15 to match the model.
#             vec = combine_parent_features(mf, ff)
#             code, proba = _predict_risk(vec, model_choice)

#             sc_val  = np.mean([mf.get("rs334",      1), ff.get("rs334",      1)])
#             la_val  = 2 - np.mean([mf.get("rs4988235", 1), ff.get("rs4988235", 1)])
#             vi_val  = np.mean([mf.get("rs1801133",  1), ff.get("rs1801133",  1)])
#             sc_pct  = snp_pct(sc_val);  sc_risk = get_risk_label(sc_pct)
#             la_pct  = snp_pct(la_val);  la_risk = get_risk_label(la_pct)
#             vi_pct  = snp_pct(vi_val);  vi_risk = get_risk_label(vi_pct)
#             overall_pct = max(sc_pct, la_pct, vi_pct)
#             overall     = get_risk_label(overall_pct)

#             eye  = {0: "Brown",  1: "Hazel/Green", 2: "Blue"  }.get(
#                 round(np.mean([mf.get("rs12913832", 1), ff.get("rs12913832", 1)])), "Brown")
#             hair = {0: "Black",  1: "Brown/Auburn", 2: "Blonde"}.get(
#                 round(np.mean([mf.get("rs1805007",  1), ff.get("rs1805007",  1)])), "Black")
#             skin = {0: "Dark",   1: "Medium/Olive", 2: "Light" }.get(
#                 round(np.mean([mf.get("rs1426654",  1), ff.get("rs1426654",  1)])), "Medium")

#             save_prediction(
#                 st.session_state.saved_fetus_id, rid,
#                 sc_risk, sc_pct, la_risk, la_pct, vi_risk, vi_pct,
#                 eye, hair, skin, model_choice,
#                 {**mf, **{f"f_{k}": v for k, v in ff.items()}},
#                 overall,
#             )
#             st.session_state.last_prediction = {
#                 "overall":     overall,
#                 "overall_pct": overall_pct,
#                 "model":       model_choice,
#                 "sc_risk":     sc_risk, "sc_pct": sc_pct,
#                 "la_risk":     la_risk, "la_pct": la_pct,
#                 "vi_risk":     vi_risk, "vi_pct": vi_pct,
#                 "eye":         eye,
#                 "hair":        hair,
#                 "skin":        skin,
#                 "proba":       list(proba),
#             }
#         st.rerun()

#     pred = st.session_state.last_prediction
#     if not pred:
#         st.info("Select a model and click Run Prediction. Results will appear here after analysis.")
#         st.stop()

#     overall     = pred["overall"]
#     overall_pct = pred["overall_pct"]

#     if overall == "Low":
#         banner_bg = "linear-gradient(90deg,#27ae60,#6ee7b7)"
#     elif overall == "Moderate":
#         banner_bg = "linear-gradient(90deg,#f5a623,#ffe066)"
#     else:
#         banner_bg = "linear-gradient(90deg,#ff6b6b,#ff8e53)"

#     mname = "Random Forest" if pred["model"] == "rf" else "XGBoost"

#     st.markdown(
#         f'<div style="background:{banner_bg};color:#fff;border-radius:24px;'
#         f'padding:32px 36px 24px 36px;margin-bottom:22px;'
#         f'display:flex;justify-content:space-between;align-items:center;">'
#         f'<div>'
#         f'<div style="font-size:15px;font-weight:700;opacity:.85;text-transform:uppercase;'
#         f'letter-spacing:.8px;">OVERALL GENETIC RISK</div>'
#         f'<div style="font-size:44px;font-weight:900;margin-top:4px;">{overall} Risk</div>'
#         f'</div>'
#         f'<div style="text-align:right;opacity:.9;">'
#         f'<div style="font-size:13px;text-transform:uppercase;letter-spacing:.4px;">MODEL USED</div>'
#         f'<div style="font-size:20px;font-weight:700;margin-top:2px;">{mname}</div>'
#         f'</div></div>',
#         unsafe_allow_html=True)

#     # ── Disease risk metrics ──────────────────────────────
#     _section("🩺 Disease Risk Metrics")
#     mc1, mc2, mc3, mc4 = st.columns(4)
#     mc1.markdown(
#         f'<div style="font-size:15px;color:#888;">Overall Risk</div>'
#         f'<div style="font-size:38px;font-weight:800;">{overall}</div>',
#         unsafe_allow_html=True)
#     for col, label, risk, pct, icon in [
#         (mc2, "Sickle Cell",  pred["sc_risk"], pred["sc_pct"], "<span style='font-size:22px;'>🩸</span>"),
#         (mc3, "Lactose",      pred["la_risk"], pred["la_pct"], "<span style='font-size:22px;'>🥛</span>"),
#         (mc4, "Vitamin Def.", pred["vi_risk"], pred["vi_pct"], "<span style='font-size:22px;'>💊</span>"),
#     ]:
#         col.markdown(
#             f'{icon} <span style="font-size:15px;color:#888;">{label}</span>'
#             f'<div style="font-size:38px;font-weight:800;">{risk}</div>'
#             f'<div style="margin-top:2px;"><span style="background:#1a7f37;color:#fff;'
#             f'padding:2px 10px;border-radius:16px;font-size:15px;font-weight:700;">'
#             f'↑ {pct}%</span></div>',
#             unsafe_allow_html=True)

#     for pct, label, risk in [
#         (pred["sc_pct"], "Sickle Cell Risk",       pred["sc_risk"]),
#         (pred["la_pct"], "Lactose Risk",            pred["la_risk"]),
#         (pred["vi_pct"], "Vitamin Deficiency Risk", pred["vi_risk"]),
#     ]:
#         color = "#e74c3c" if risk == "High" else ("#f5a623" if risk == "Moderate" else "#27ae60")
#         st.markdown(
#             f'<div style="display:flex;align-items:center;gap:12px;margin-bottom:10px;">'
#             f'<div style="font-size:15px;color:#888;font-weight:600;min-width:185px;">{label}</div>'
#             f'<div style="flex:1;background:#222;border-radius:99px;height:14px;overflow:hidden;">'
#             f'<div style="width:{min(int(pct),100)}%;height:14px;background:{color};'
#             f'border-radius:99px;transition:width 0.5s ease;"></div></div>'
#             f'<div style="font-size:15px;font-weight:700;color:#888;min-width:42px;text-align:right;">'
#             f'{risk} ({pct:.0f}%)</div></div>',
#             unsafe_allow_html=True)

#     st.markdown("<hr style='border:none;border-top:1.5px solid #eef4f4;margin:20px 0;'/>",
#                 unsafe_allow_html=True)

#     # ── Risk analysis charts ──────────────────────────────
#     import plotly.graph_objects as go
#     _section("📊 Risk Analysis Charts")
#     ch1, ch2 = st.columns(2, gap="large")

#     with ch1:
#         st.markdown('<div style="font-size:15px;font-weight:700;color:#444;margin-bottom:6px;">'
#                     'Overall Risk Result</div>', unsafe_allow_html=True)
#         donut_fig = go.Figure(data=[go.Pie(
#             labels=[pred["overall"]], values=[100], hole=0.6,
#             marker=dict(colors=[RISK_COLORS.get(pred["overall"], "#27ae60")]),
#             textinfo="label", insidetextorientation="radial")])
#         donut_fig.update_layout(margin=dict(t=10, b=10, l=10, r=10), showlegend=False)
#         st.plotly_chart(donut_fig, use_container_width=True)

#     with ch2:
#         st.markdown('<div style="font-size:15px;font-weight:700;color:#444;margin-bottom:6px;">'
#                     'Disease Risk Values (%)</div>', unsafe_allow_html=True)
#         bar_labels = ["Sickle Cell", "Lactose", "Vitamin Def."]
#         bar_values = [pred["sc_pct"], pred["la_pct"], pred["vi_pct"]]
#         bar_colors = [RISK_COLORS.get(r, "#27ae60")
#                       for r in [pred["sc_risk"], pred["la_risk"], pred["vi_risk"]]]
#         bar_fig = go.Figure(data=[go.Bar(
#             x=bar_labels, y=bar_values, marker_color=bar_colors,
#             text=[f"{v}%" for v in bar_values], textposition="auto")])
#         bar_fig.update_layout(
#             yaxis=dict(title="Risk %", range=[0, 100]),
#             xaxis=dict(title="Disease"),
#             margin=dict(t=10, b=10, l=10, r=10))
#         st.plotly_chart(bar_fig, use_container_width=True)

#     st.markdown("<hr style='border:none;border-top:1.5px solid #eef4f4;margin:20px 0;'/>",
#                 unsafe_allow_html=True)

#     # ── Predicted physical traits ─────────────────────────
#     _section("✨ Predicted Physical Traits")
#     t1, t2, t3 = st.columns(3)
#     for col, icon, label, value, gene_ref in [
#         (t1, "👁️", "Eye Color",  pred["eye"],  "HERC2 (rs12913832)"),
#         (t2, "💇", "Hair Color", pred["hair"], "MC1R (rs1805007)"),
#         (t3, "🎨", "Skin Tone",  pred["skin"], "SLC24A5 (rs1426654)"),
#     ]:
#         col.markdown(
#             f'<div style="background:linear-gradient(135deg,#f8fdfd,#f0fafa);'
#             f'border:1.5px solid #daeaea;border-radius:14px;padding:20px 14px;text-align:center;">'
#             f'<div style="font-size:32px;margin-bottom:10px;">{icon}</div>'
#             f'<div style="font-size:13px;font-weight:700;color:#888;text-transform:uppercase;'
#             f'letter-spacing:.5px;">{label}</div>'
#             f'<div style="font-size:22px;font-weight:800;color:#006060;margin:6px 0;">{value}</div>'
#             f'<div style="font-size:11px;color:#aaa;">Based on {gene_ref}</div>'
#             f'</div>', unsafe_allow_html=True)

#     st.markdown("<hr style='border:none;border-top:1.5px solid #eef4f4;margin:20px 0;'/>",
#                 unsafe_allow_html=True)

#     # ── High-risk alert ───────────────────────────────────
#     if overall == "High" or pred["sc_risk"] == "High":
#         st.markdown(
#             '<div style="background:#ffeaea;border:2px solid #e74c3c;border-radius:14px;'
#             'padding:22px 26px;margin:24px 0 16px 0;">'
#             '<div style="display:flex;align-items:center;gap:16px;">'
#             '<div style="font-size:38px;">🚨</div><div>'
#             '<div style="font-size:20px;font-weight:800;color:#c0392b;margin-bottom:6px;">'
#             'High Genetic Risk — Immediate Consultation Required</div>'
#             '<div style="color:#555;font-size:15px;line-height:1.7;">'
#             'The analysis indicates a <b>High Risk</b> genetic profile. '
#             'Please consult a qualified <b>Gynecologist</b> or '
#             '<b>Maternal-Fetal Medicine Specialist</b> immediately. '
#             'Early intervention significantly improves outcomes.'
#             '</div></div></div></div>', unsafe_allow_html=True)

#         if st.button("📅  Book Gynecologist Appointment", key="book_gyn",
#                      use_container_width=True):
#             st.info("🏥 Contact your nearest maternal-fetal medicine department "
#                     "or call your hospital's OB/GYN helpline for an urgent appointment.")

#         st.markdown(
#             '<div style="margin-top:10px;">'
#             '<a href="#" style="display:inline-block;background:#0a2540;color:#fff;'
#             'padding:10px 18px;border-radius:8px;font-weight:600;text-decoration:none;font-size:15px;">'
#             'Contact your nearest maternal-fetal medicine</a></div>',
#             unsafe_allow_html=True)

#     # ── Navigation ────────────────────────────────────────
#     if st.button("← Back to SNP Upload", key="pr_back",
#                  use_container_width=True, type="secondary"):
#         st.session_state.page = "SNP Upload"
#         st.rerun()

#     if st.button("➕  Register New Patient", key="pr_new", use_container_width=True):
#         st.session_state.saved_fetus_id   = None
#         st.session_state.mother_features  = {}
#         st.session_state.father_features  = {}
#         st.session_state.mother_genotypes = {}
#         st.session_state.father_genotypes = {}
#         st.session_state.last_prediction  = None
#         st.session_state.page             = "Patient Registration"
#         st.rerun()










import streamlit as st
import numpy as np
import pandas as pd
from models.train_model import models_exist, predict_risk, TARGET_SNPS, SNP_INFO
from utils.genotype_encoder import combine_parent_features, SNP_META
from database.db_manager import save_prediction
import importlib

RISK_COLORS   = {"High": "#e74c3c", "Moderate": "#f5a623", "Low": "#27ae60"}
RISK_BG       = {"High": "#fff5f5", "Moderate": "#fff9ee", "Low": "#f0fdf8"}
CODE_TO_LABEL = {0: "Low", 1: "Moderate", 2: "High"}

# ── Helper functions (all unchanged) ─────────────────────────────

def get_risk_label(pct):
    if pct >= 67:
        return "High"
    elif pct >= 34:
        return "Moderate"
    else:
        return "Low"

def snp_pct(val):
    if val == -1:
        return 50
    return int(round((val / 2) * 100))

def _section(title):
    st.markdown(
        f'<div style="display:flex;align-items:center;gap:10px;margin:4px 0 14px;">'
        f'<div style="width:4px;height:22px;background:linear-gradient(180deg,#f5a623,#e8921a);'
        f'border-radius:4px;flex-shrink:0;"></div>'
        f'<div style="font-size:15px;font-weight:700;color:#006060;">{title}</div>'
        f'</div>',
        unsafe_allow_html=True)

# ── Main page ────────────────────────────────────────────────────

def show_prediction_results():
    importlib.reload(__import__('models.train_model'))
    rid = st.session_state.researcher_id
    st.markdown('<h1>🔬 Prediction Results</h1>', unsafe_allow_html=True)

    if not models_exist():
        st.error("ML Models Not Trained. Go to Dashboard to train them first.")
        if st.button("← Go to Dashboard", key="pr_dash"):
            st.session_state.page = "Dashboard"
            st.rerun()
        st.stop()

    mf = st.session_state.mother_features
    ff = st.session_state.father_features
    if not mf or not ff:
        st.warning("Parent SNP Data Missing. Upload genotype files first to run prediction.")
        if st.button("← Go to SNP Upload", key="pr_snp"):
            st.session_state.page = "SNP Upload"
            st.rerun()
        st.stop()

    model_choice = st.selectbox(
        "🤖 Select ML Model",
        ["rf", "xgb"],
        format_func=lambda x: "🌲 Random Forest" if x == "rf" else "🌳 XGBoost",
        key="model_sel")

    if st.button("🚀  Run Genetic Risk Prediction", key="run_pred",
                 use_container_width=True, type="primary"):
        with st.spinner("Analysing SNP data..."):
            importlib.reload(__import__('models.train_model'))
            from models.train_model import predict_risk as _predict_risk

            # combine_parent_features produces a 10-feature vector (10 SNPs).
            # predict_risk in train_model.py auto-pads it to 15 to match the model.
            vec = combine_parent_features(mf, ff)
            code, proba = _predict_risk(vec, model_choice)

            sc_val  = np.mean([mf.get("rs334",      1), ff.get("rs334",      1)])
            la_val  = 2 - np.mean([mf.get("rs4988235", 1), ff.get("rs4988235", 1)])
            vi_val  = np.mean([mf.get("rs1801133",  1), ff.get("rs1801133",  1)])
            sc_pct  = snp_pct(sc_val);  sc_risk = get_risk_label(sc_pct)
            la_pct  = snp_pct(la_val);  la_risk = get_risk_label(la_pct)
            vi_pct  = snp_pct(vi_val);  vi_risk = get_risk_label(vi_pct)
            overall_pct = max(sc_pct, la_pct, vi_pct)
            overall     = get_risk_label(overall_pct)

            eye  = {0: "Brown",  1: "Hazel/Green", 2: "Blue"  }.get(
                round(np.mean([mf.get("rs12913832", 1), ff.get("rs12913832", 1)])), "Brown")
            hair = {0: "Black",  1: "Brown/Auburn", 2: "Blonde"}.get(
                round(np.mean([mf.get("rs1805007",  1), ff.get("rs1805007",  1)])), "Black")
            skin = {0: "Dark",   1: "Medium/Olive", 2: "Light" }.get(
                round(np.mean([mf.get("rs1426654",  1), ff.get("rs1426654",  1)])), "Medium")

            save_prediction(
                st.session_state.saved_fetus_id, rid,
                sc_risk, sc_pct, la_risk, la_pct, vi_risk, vi_pct,
                eye, hair, skin, model_choice,
                {**mf, **{f"f_{k}": v for k, v in ff.items()}},
                overall,
            )
            st.session_state.last_prediction = {
                "overall":     overall,
                "overall_pct": overall_pct,
                "model":       model_choice,
                "sc_risk":     sc_risk, "sc_pct": sc_pct,
                "la_risk":     la_risk, "la_pct": la_pct,
                "vi_risk":     vi_risk, "vi_pct": vi_pct,
                "eye":         eye,
                "hair":        hair,
                "skin":        skin,
                "proba":       list(proba),
            }
        st.rerun()

    pred = st.session_state.last_prediction
    if not pred:
        st.info("Select a model and click Run Prediction. Results will appear here after analysis.")
        st.stop()

    overall     = pred["overall"]
    overall_pct = pred["overall_pct"]

    if overall == "Low":
        banner_bg = "linear-gradient(90deg,#27ae60,#6ee7b7)"
    elif overall == "Moderate":
        banner_bg = "linear-gradient(90deg,#f5a623,#ffe066)"
    else:
        banner_bg = "linear-gradient(90deg,#ff6b6b,#ff8e53)"

    mname = "Random Forest" if pred["model"] == "rf" else "XGBoost"

    st.markdown(
        f'<div style="background:{banner_bg};color:#fff;border-radius:24px;'
        f'padding:32px 36px 24px 36px;margin-bottom:22px;'
        f'display:flex;justify-content:space-between;align-items:center;">'
        f'<div>'
        f'<div style="font-size:15px;font-weight:700;opacity:.85;text-transform:uppercase;'
        f'letter-spacing:.8px;">OVERALL GENETIC RISK</div>'
        f'<div style="font-size:44px;font-weight:900;margin-top:4px;">{overall} Risk</div>'
        f'</div>'
        f'<div style="text-align:right;opacity:.9;">'
        f'<div style="font-size:13px;text-transform:uppercase;letter-spacing:.4px;">MODEL USED</div>'
        f'<div style="font-size:20px;font-weight:700;margin-top:2px;">{mname}</div>'
        f'</div></div>',
        unsafe_allow_html=True)

    # ── Disease risk metrics ──────────────────────────────
    _section("🩺 Disease Risk Metrics")
    mc1, mc2, mc3, mc4 = st.columns(4)
    mc1.markdown(
        f'<div style="font-size:15px;color:#888;">Overall Risk</div>'
        f'<div style="font-size:38px;font-weight:800;">{overall}</div>',
        unsafe_allow_html=True)
    for col, label, risk, pct, icon in [
        (mc2, "Sickle Cell",  pred["sc_risk"], pred["sc_pct"], "<span style='font-size:22px;'>🩸</span>"),
        (mc3, "Lactose",      pred["la_risk"], pred["la_pct"], "<span style='font-size:22px;'>🥛</span>"),
        (mc4, "Vitamin Def.", pred["vi_risk"], pred["vi_pct"], "<span style='font-size:22px;'>💊</span>"),
    ]:
        col.markdown(
            f'{icon} <span style="font-size:15px;color:#888;">{label}</span>'
            f'<div style="font-size:38px;font-weight:800;">{risk}</div>'
            f'<div style="margin-top:2px;"><span style="background:#1a7f37;color:#fff;'
            f'padding:2px 10px;border-radius:16px;font-size:15px;font-weight:700;">'
            f'↑ {pct}%</span></div>',
            unsafe_allow_html=True)

    for pct, label, risk in [
        (pred["sc_pct"], "Sickle Cell Risk",       pred["sc_risk"]),
        (pred["la_pct"], "Lactose Risk",            pred["la_risk"]),
        (pred["vi_pct"], "Vitamin Deficiency Risk", pred["vi_risk"]),
    ]:
        color = "#e74c3c" if risk == "High" else ("#f5a623" if risk == "Moderate" else "#27ae60")
        st.markdown(
            f'<div style="display:flex;align-items:center;gap:12px;margin-bottom:10px;">'
            f'<div style="font-size:15px;color:#888;font-weight:600;min-width:185px;">{label}</div>'
            f'<div style="flex:1;background:#222;border-radius:99px;height:14px;overflow:hidden;">'
            f'<div style="width:{min(int(pct),100)}%;height:14px;background:{color};'
            f'border-radius:99px;transition:width 0.5s ease;"></div></div>'
            f'<div style="font-size:15px;font-weight:700;color:#888;min-width:42px;text-align:right;">'
            f'{risk} ({pct:.0f}%)</div></div>',
            unsafe_allow_html=True)

    st.markdown("<hr style='border:none;border-top:1.5px solid #eef4f4;margin:20px 0;'/>",
                unsafe_allow_html=True)

    # ── Risk analysis charts ──────────────────────────────
    import plotly.graph_objects as go
    _section("📊 Risk Analysis Charts")
    ch1, ch2 = st.columns(2, gap="large")

    with ch1:
        st.markdown('<div style="font-size:15px;font-weight:700;color:#444;margin-bottom:6px;">'
                    'Overall Risk Result</div>', unsafe_allow_html=True)
        donut_fig = go.Figure(data=[go.Pie(
            labels=[pred["overall"]], values=[100], hole=0.6,
            marker=dict(colors=[RISK_COLORS.get(pred["overall"], "#27ae60")]),
            textinfo="label", insidetextorientation="radial")])
        donut_fig.update_layout(margin=dict(t=10, b=10, l=10, r=10), showlegend=False)
        st.plotly_chart(donut_fig, use_container_width=True)

    with ch2:
        st.markdown('<div style="font-size:15px;font-weight:700;color:#444;margin-bottom:6px;">'
                    'Disease Risk Values (%)</div>', unsafe_allow_html=True)
        bar_labels = ["Sickle Cell", "Lactose", "Vitamin Def."]
        bar_values = [pred["sc_pct"], pred["la_pct"], pred["vi_pct"]]
        bar_colors = [RISK_COLORS.get(r, "#27ae60")
                      for r in [pred["sc_risk"], pred["la_risk"], pred["vi_risk"]]]
        bar_fig = go.Figure(data=[go.Bar(
            x=bar_labels, y=bar_values, marker_color=bar_colors,
            text=[f"{v}%" for v in bar_values], textposition="auto")])
        bar_fig.update_layout(
            yaxis=dict(title="Risk %", range=[0, 100]),
            xaxis=dict(title="Disease"),
            margin=dict(t=10, b=10, l=10, r=10))
        st.plotly_chart(bar_fig, use_container_width=True)

    st.markdown("<hr style='border:none;border-top:1.5px solid #eef4f4;margin:20px 0;'/>",
                unsafe_allow_html=True)

    # ── Predicted physical traits ─────────────────────────
    _section("✨ Predicted Physical Traits")
    t1, t2, t3 = st.columns(3)
    for col, icon, label, value, gene_ref in [
        (t1, "👁️", "Eye Color",  pred["eye"],  "HERC2 (rs12913832)"),
        (t2, "💇", "Hair Color", pred["hair"], "MC1R (rs1805007)"),
        (t3, "🎨", "Skin Tone",  pred["skin"], "SLC24A5 (rs1426654)"),
    ]:
        col.markdown(
            f'<div style="background:linear-gradient(135deg,#f8fdfd,#f0fafa);'
            f'border:1.5px solid #daeaea;border-radius:14px;padding:20px 14px;text-align:center;">'
            f'<div style="font-size:32px;margin-bottom:10px;">{icon}</div>'
            f'<div style="font-size:13px;font-weight:700;color:#888;text-transform:uppercase;'
            f'letter-spacing:.5px;">{label}</div>'
            f'<div style="font-size:22px;font-weight:800;color:#006060;margin:6px 0;">{value}</div>'
            f'<div style="font-size:11px;color:#aaa;">Based on {gene_ref}</div>'
            f'</div>', unsafe_allow_html=True)

    st.markdown("<hr style='border:none;border-top:1.5px solid #eef4f4;margin:20px 0;'/>",
                unsafe_allow_html=True)

    # ── SNP Contribution Analysis table ──────────────────
    _section("🧬 SNP Contribution Analysis")
    mg = st.session_state.get("mother_genotypes", {})
    fg = st.session_state.get("father_genotypes", {})

    # TARGET_SNPS from train_model has 15; we show all 10 core SNPs from SNP_META
    from utils.genotype_encoder import SNP_META, TARGET_SNPS as CORE_SNPS
    snp_rows = []
    for snp in CORE_SNPS:
        m_enc = mf.get(snp, 1)
        f_enc = ff.get(snp, 1)
        if m_enc == -1: m_enc = 1
        if f_enc == -1: f_enc = 1
        comb  = round((m_enc + f_enc) / 2.0, 2)
        sig   = "🔴 High" if comb >= 1.5 else ("🟡 Moderate" if comb >= 0.5 else "🟢 Low")
        meta  = SNP_META.get(snp, {})
        # raw genotype strings from uploaded CSV (falls back to "—" for demo data)
        m_geno = mg.get(snp, "—") if mg else "—"
        f_geno = fg.get(snp, "—") if fg else "—"
        snp_rows.append({
            "SNP":              snp,
            "Gene":             meta.get("gene", "—"),
            "Genotype (M|F)":   f"{m_geno} | {f_geno}",
            "Trait":            meta.get("trait", "—"),
            "Mother":           m_enc,
            "Father":           f_enc,
            "Combined":         comb,
            "Signal":           sig,
        })
    st.dataframe(
        pd.DataFrame(snp_rows),
        height=340,
        hide_index=True,
        use_container_width=True,
    )

    st.markdown("<hr style='border:none;border-top:1.5px solid #eef4f4;margin:20px 0;'/>",
                unsafe_allow_html=True)

    # ── High-risk alert ───────────────────────────────────
    if overall == "High" or pred["sc_risk"] == "High":
        st.markdown(
            '<div style="background:#ffeaea;border:2px solid #e74c3c;border-radius:14px;'
            'padding:22px 26px;margin:24px 0 16px 0;">'
            '<div style="display:flex;align-items:center;gap:16px;">'
            '<div style="font-size:38px;">🚨</div><div>'
            '<div style="font-size:20px;font-weight:800;color:#c0392b;margin-bottom:6px;">'
            'High Genetic Risk — Immediate Consultation Required</div>'
            '<div style="color:#555;font-size:15px;line-height:1.7;">'
            'The analysis indicates a <b>High Risk</b> genetic profile. '
            'Please consult a qualified <b>Gynecologist</b> or '
            '<b>Maternal-Fetal Medicine Specialist</b> immediately. '
            'Early intervention significantly improves outcomes.'
            '</div></div></div></div>', unsafe_allow_html=True)

        if st.button("📅  Book Gynecologist Appointment", key="book_gyn",
                     use_container_width=True):
            st.info("🏥 Contact your nearest maternal-fetal medicine department "
                    "or call your hospital's OB/GYN helpline for an urgent appointment.")

        st.markdown(
            '<div style="margin-top:10px;">'
            '<a href="#" style="display:inline-block;background:#0a2540;color:#fff;'
            'padding:10px 18px;border-radius:8px;font-weight:600;text-decoration:none;font-size:15px;">'
            'Contact your nearest maternal-fetal medicine</a></div>',
            unsafe_allow_html=True)

    # ── Navigation ────────────────────────────────────────
    if st.button("← Back to SNP Upload", key="pr_back",
                 use_container_width=True, type="secondary"):
        st.session_state.page = "SNP Upload"
        st.rerun()

    if st.button("➕  Register New Patient", key="pr_new", use_container_width=True):
        st.session_state.saved_fetus_id   = None
        st.session_state.mother_features  = {}
        st.session_state.father_features  = {}
        st.session_state.mother_genotypes = {}
        st.session_state.father_genotypes = {}
        st.session_state.last_prediction  = None
        st.session_state.page             = "Patient Registration"
        st.rerun()