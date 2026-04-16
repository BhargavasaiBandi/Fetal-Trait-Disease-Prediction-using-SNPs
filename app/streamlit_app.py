# """
# GenoScan — app/streamlit_app.py  (MAIN ENTRY POINT)
# Tech: Streamlit + SQLite + scikit-learn RF + XGBoost/ExtraTrees
# """
# import os, sys
# from datetime import datetime

# ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# sys.path.insert(0, ROOT)

# import streamlit as st
# from pages.dashboard            import show_dashboard
# from pages.patient_registration import show_patient_registration
# from pages.snp_upload           import show_snp_upload
# from pages.prediction_results   import show_prediction_results
# from pages.patient_history      import show_patient_history
# from pages.model_comparison     import show_model_comparison
# from database.db_manager        import init_database, validate_login, create_researcher

# st.set_page_config(
#     page_title="GenoScan – Genetic Research Platform",
#     page_icon="🧬",
#     layout="wide",
#     initial_sidebar_state="expanded",
# )

# init_database()

# # ── Session defaults ──────────────────────────────────────
# def _ss(k, v):
#     if k not in st.session_state:
#         st.session_state[k] = v

# def gen_fid():
#     return "FETUS" + datetime.now().strftime("%Y%m%d%H%M%S")

# _ss("logged_in",       False)
# _ss("researcher_id",   "")
# _ss("researcher_name", "")
# _ss("page",            "Dashboard")
# _ss("auth_mode",       "login")
# _ss("reg_fetus_id",    gen_fid())
# _ss("saved_fetus_id",  None)
# _ss("mother_features", {})
# _ss("father_features", {})
# _ss("last_prediction", None)
# _ss("last_proba",      None)

# # ═══════════════════════════════════════════════════════════════════
# # FONT AWESOME CDN
# # ═══════════════════════════════════════════════════════════════════
# FA = '<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.0/css/all.min.css"/>'

# # ═══════════════════════════════════════════════════════════════════
# # GLOBAL CSS  — applied to all authenticated pages
# # ═══════════════════════════════════════════════════════════════════
# GLOBAL_CSS = """
# <style>
# @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

# *, *::before, *::after {
#     font-family: 'Inter', sans-serif !important;
#     box-sizing: border-box;
# }
# html, body { margin: 0; padding: 0; background: #eef4f4 !important; }

# </style>
# """

# # ═══════════════════════════════════════════════════════════════════
# # AUTH PAGE CSS — login / signup only
# # ═══════════════════════════════════════════════════════════════════
# AUTH_CSS = """
# <style>
# @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&display=swap');
# *, *::before, *::after { font-family: 'Inter', sans-serif !important; }

# html, body { overflow: hidden !important; margin: 0; padding: 0; height: 100vh; }
# header[data-testid="stHeader"], footer { display: none !important; }

# [data-testid="stAppViewContainer"] {
#     background: linear-gradient(150deg, #00a8a8 0%, #007575 45%, #004d4d 80%, #003333 100%) !important;
#     min-height: 100vh !important;
#     overflow: hidden !important;
# }
# [data-testid="stSidebar"] { display: none !important; }

# [data-testid="stAppViewBlockContainer"] {
#     background: transparent !important;
#     box-shadow: none !important;
#     border-radius: 0 !important;
#     margin: 0 !important;
#     padding: 0 !important;
#     min-height: 100vh !important;
#     max-height: 100vh !important;
#     overflow: hidden !important;
#     display: flex !important;
#     align-items: center !important;
#     justify-content: center !important;
# }
# .block-container {
#     padding: 2rem 1rem !important;
#     max-width: 480px !important;
#     width: 480px !important;
#     margin: 0 auto !important;
# }

# /* White card */
# [data-testid="stForm"] {
#     background: #ffffff !important;
#     border-radius: 24px !important;
#     box-shadow: 0 32px 80px rgba(0,0,0,.30), 0 8px 24px rgba(0,0,0,.12) !important;
#     padding: 44px 48px 40px !important;
#     width: 100% !important;
#     max-width: 480px !important;
#     margin: 0 auto !important;
# }
# [data-testid="stForm"] label {
#     color: #555 !important;
#     font-size: 11.5px !important;
#     font-weight: 700 !important;
#     text-transform: uppercase !important;
#     letter-spacing: 0.65px !important;
# }
# [data-testid="stForm"] input {
#     border-radius: 10px !important;
#     border: 1.5px solid #d8e6e6 !important;
#     height: 48px !important;
#     font-size: 14px !important;
#     background: #fafefe !important;
#     color: #222 !important;
#     padding: 0 14px !important;
#     transition: border-color .18s, box-shadow .18s !important;
# }
# [data-testid="stForm"] input:focus {
#     border-color: #008080 !important;
#     box-shadow: 0 0 0 3px rgba(0,128,128,.12) !important;
#     outline: none !important;
# }

# /* Primary submit button */
# [data-testid="stForm"] .stFormSubmitButton:first-of-type > button {
#     width: 100% !important;
#     background: linear-gradient(135deg, #f5a623 0%, #e8931a 100%) !important;
#     color: #ffffff !important;
#     border: none !important;
#     border-radius: 12px !important;
#     height: 52px !important;
#     font-weight: 800 !important;
#     font-size: 15px !important;
#     letter-spacing: 0.3px !important;
#     box-shadow: 0 6px 24px rgba(245,166,35,.45) !important;
#     margin-top: 14px !important;
#     transition: all .2s !important;
#     cursor: pointer !important;
# }
# [data-testid="stForm"] .stFormSubmitButton:first-of-type > button:hover {
#     background: linear-gradient(135deg, #e09520 0%, #d08010 100%) !important;
#     box-shadow: 0 8px 28px rgba(245,166,35,.55) !important;
#     transform: translateY(-1px) !important;
# }

# /* Secondary button */
# [data-testid="stForm"] .stFormSubmitButton:nth-of-type(2) > button {
#     width: 100% !important;
#     background: transparent !important;
#     color: #008080 !important;
#     border: 1.5px solid #008080 !important;
#     border-radius: 12px !important;
#     height: 46px !important;
#     font-weight: 700 !important;
#     font-size: 13.5px !important;
#     box-shadow: none !important;
#     margin-top: 8px !important;
#     transition: all .18s !important;
#     cursor: pointer !important;
# }
# [data-testid="stForm"] .stFormSubmitButton:nth-of-type(2) > button:hover {
#     background: rgba(0,128,128,.07) !important;
#     border-color: #006868 !important;
# }

# /* Hint box below card */
# .auth-hint {
#     text-align: center;
#     margin-top: 20px;
#     background: rgba(255, 255, 255, 0.12);
#     border-radius: 12px;
#     padding: 12px 20px;
#     color: rgba(255, 255, 255, 0.88);
#     font-size: 13px;
#     font-weight: 500;
#     backdrop-filter: blur(4px);
#     border: 1px solid rgba(255,255,255,.18);
# }

# /* Decorative blobs */
# .auth-blob-1 {
#     position: fixed;
#     top: -80px; right: -80px;
#     width: 320px; height: 320px;
#     background: radial-gradient(circle, rgba(0,200,200,.18) 0%, transparent 70%);
#     border-radius: 50%;
#     pointer-events: none;
# }
# .auth-blob-2 {
#     position: fixed;
#     bottom: -100px; left: -100px;
#     width: 400px; height: 400px;
#     background: radial-gradient(circle, rgba(245,166,35,.12) 0%, transparent 70%);
#     border-radius: 50%;
#     pointer-events: none;
# }
# </style>
# """


# # ═══════════════════════════════════════════════════════════════════
# # LOGIN / SIGNUP FORM
# # ═══════════════════════════════════════════════════════════════════
# def show_auth():
#     st.markdown(AUTH_CSS, unsafe_allow_html=True)
#     st.markdown('<div class="auth-blob-1"></div><div class="auth-blob-2"></div>', unsafe_allow_html=True)
#     mode = st.session_state.auth_mode

#     with st.form("auth_form", clear_on_submit=False):
#         heading = "Sign In to GenoScan" if mode == "login" else "Create Researcher Account"
#         subhead  = "SNP Analysis &amp; Fetal Trait Prediction" if mode == "login" else "Register to access the platform"

#         st.markdown(
#             f'<div style="text-align:center;margin-bottom:28px;">'
#             f'<div style="font-size:52px;line-height:1.1;margin-bottom:8px;">🧬</div>'
#             f'<div style="color:#008080;font-size:20px;font-weight:800;margin-bottom:4px;">{heading}</div>'
#             f'<div style="color:#aaa;font-size:13px;">{subhead}</div>'
#             f'<div style="margin-top:18px;border-bottom:1.5px solid #f0f0f0;"></div>'
#             f'</div>',
#             unsafe_allow_html=True)

#         if mode == "login":
#             res_id   = st.text_input("Researcher ID",  placeholder="e.g. RES001, RES002, RES003")
#             password = st.text_input("Password",       type="password", placeholder="genomics123")

#             do_login  = st.form_submit_button("🔐  Sign In")
#             do_signup = st.form_submit_button("✨  Create New Account")

#             if do_login:
#                 if not res_id.strip():
#                     st.error("Please enter your Researcher ID.")
#                 else:
#                     row = validate_login(res_id.strip(), password)
#                     if row:
#                         st.session_state.logged_in       = True
#                         st.session_state.researcher_id   = row["id"]
#                         st.session_state.researcher_name = row.get("name") or row["id"]
#                         st.session_state.page            = "Dashboard"
#                         st.rerun()
#                     else:
#                         st.error("❌ Invalid credentials. Please check your Researcher ID and Password.")
#             elif do_signup:
#                 st.session_state.auth_mode = "signup"
#                 st.rerun()

#         else:
#             new_name  = st.text_input("Full Name *",        placeholder="Dr. Alice Smith")
#             new_email = st.text_input("Email Address *",    placeholder="alice@gmail.com")
#             new_pwd   = st.text_input("Choose Password *",  type="password", placeholder="Minimum 6 characters")
#             new_pwd2  = st.text_input("Confirm Password *", type="password", placeholder="Repeat your password")

#             do_reg  = st.form_submit_button("🚀  Register & Sign In")
#             do_back = st.form_submit_button("← Back to Sign In") 

#             if do_reg:
#                 if not all([new_name.strip(), new_email.strip(), new_pwd.strip(), new_pwd2.strip()]):
#                     st.error("❌ All fields are required.")
#                 elif new_pwd != new_pwd2:
#                     st.error("❌ Passwords do not match.")
#                 elif len(new_pwd) < 6:
#                     st.error("❌ Password must be at least 6 characters.")
#                 else:
#                     ok, msg = create_researcher(new_name, new_email, new_pwd)
#                     if ok:
#                         st.session_state.logged_in       = True
#                         st.session_state.researcher_id   = msg
#                         st.session_state.researcher_name = new_name.strip()
#                         st.session_state.page            = "Dashboard"
#                         st.rerun()
#                     else:
#                         st.error(f"❌ {msg}")
#             elif do_back:
#                 st.session_state.auth_mode = "login"
#                 st.rerun()

#     if mode == "login":
#         st.markdown(
#             '<div class="auth-hint">'
#             '🔑 Demo IDs: <b>RES001</b> / <b>RES002</b> / <b>RES003</b>'
#             ' &nbsp;·&nbsp; Password: <b>genomics123</b>'
#             '</div>',
#             unsafe_allow_html=True)


# # ═══════════════════════════════════════════════════════════════════
# # SIDEBAR
# # ═══════════════════════════════════════════════════════════════════
# NAV = [
#     ("Dashboard",            "📊"),
#     ("Patient Registration", "📋"),
#     ("SNP Upload",           "🧬"),
#     ("Prediction Results",   "🔬"),
#     ("Patient History",      "📂"),
#     ("Model Comparison",     "🤖"),
# ]


# def show_sidebar():
#     rid   = st.session_state.researcher_id
#     rname = st.session_state.researcher_name
#     page  = st.session_state.page

#     active_idx = next((i + 1 for i, (lbl, _) in enumerate(NAV) if lbl == page), None)
#     active_css = ""
#     if active_idx:
#         active_css = f"""
#         [data-testid="stSidebar"] .stButton:nth-of-type({active_idx}) > button {{
#             background: rgba(245, 166, 35, 0.92) !important;
#             color: #ffffff !important;
#             font-weight: 700 !important;
#             box-shadow: 0 2px 12px rgba(245, 166, 35, 0.40) !important;
#         }}
#         [data-testid="stSidebar"] .stButton:nth-of-type({active_idx}) > button:hover {{
#             background: rgba(245, 166, 35, 1.0) !important;
#         }}
#         """

#     st.markdown(f"<style>{active_css}</style>", unsafe_allow_html=True)

#     with st.sidebar:
#         # 1. Brand row
#         st.markdown(
#             '<div style="background:rgba(0,0,0,.22);padding:22px 16px 18px;text-align:center;">'
#             '<div style="font-size:38px;line-height:1.1;">🧬</div>'
#             '<div style="font-size:17px;font-weight:800;color:#fff;margin-top:8px;letter-spacing:0.2px;">'
#             'GenoScan</div>'
#             '<div style="font-size:10.5px;color:rgba(255,255,255,.50);margin-top:3px;letter-spacing:0.4px;">'
#             'SNP ANALYSIS PLATFORM</div>'
#             '</div>',
#             unsafe_allow_html=True)

#         # 2. Divider
#         st.markdown(
#             '<hr style="border:none;border-top:1px solid rgba(255,255,255,.12);margin:0;"/>',
#             unsafe_allow_html=True)

#         # 3. User card
#         initials = "".join(w[0].upper() for w in rname.split()[:2]) if rname else "R"
#         st.markdown(
#             f'<div style="background:linear-gradient(135deg,#f5a623,#e8921a);'
#             f'border-radius:13px;padding:12px 14px;margin:14px 10px 8px;">'
#             f'<div style="display:flex;align-items:center;gap:10px;">'
#             f'<div style="width:38px;height:38px;border-radius:50%;'
#             f'background:rgba(255,255,255,.28);display:flex;align-items:center;'
#             f'justify-content:center;font-weight:800;font-size:15px;color:#fff;flex-shrink:0;">'
#             f'{initials}</div>'
#             f'<div style="overflow:hidden;">'
#             f'<div style="font-weight:700;font-size:13px;color:#fff;'
#             f'white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">{rname}</div>'
#             f'<div style="font-size:10.5px;color:rgba(255,255,255,.82);">🪪 {rid}</div>'
#             f'</div></div></div>',
#             unsafe_allow_html=True)

#         # Nav section label
#         st.markdown(
#             '<div style="font-size:10px;color:rgba(255,255,255,.40);font-weight:700;'
#             'letter-spacing:1.4px;padding:8px 14px 4px;">NAVIGATION</div>',
#             unsafe_allow_html=True)

#         # 4. Nav buttons
#         for label, icon in NAV:
#             if st.button(f"{icon}  {label}", key=f"nav_{label}", use_container_width=True):
#                 if label in ("SNP Upload", "Prediction Results") and not st.session_state.saved_fetus_id:
#                     st.session_state.page = "Patient Registration"
#                 else:
#                     st.session_state.page = label
#                 st.rerun()

#         # 5. Divider
#         st.markdown(
#             '<hr style="border:none;border-top:1px solid rgba(255,255,255,.12);margin:10px 0 8px;"/>',
#             unsafe_allow_html=True)

#         # 6. Sign Out
#         st.markdown(
#             """<style>
#             [data-testid="stSidebar"] .stButton:last-of-type > button {
#                 background: rgba(255,255,255,.10) !important;
#                 color: rgba(255,255,255,.85) !important;
#                 border: 1px solid rgba(255,255,255,.25) !important;
#                 border-radius: 10px !important;
#                 font-size: 13.5px !important;
#                 font-weight: 600 !important;
#                 letter-spacing: 0.2px !important;
#                 box-shadow: none !important;
#             }
#             [data-testid="stSidebar"] .stButton:last-of-type > button:hover {
#                 background: rgba(255,255,255,.20) !important;
#             }
#             </style>""",
#             unsafe_allow_html=True)

#         if st.button("⏻   Sign Out", key="signout", use_container_width=True):
#             for key in ["logged_in","researcher_id","researcher_name","saved_fetus_id",
#                         "mother_features","father_features","last_prediction","last_proba"]:
#                 st.session_state[key] = False if key == "logged_in" else (
#                     {} if key in ("mother_features","father_features") else (
#                     None if key in ("saved_fetus_id","last_prediction","last_proba") else ""))
#             st.session_state.page      = "Dashboard"
#             st.session_state.auth_mode = "login"
#             st.rerun()

#         # Footer
#         st.markdown(
#             '<div style="position:absolute;bottom:12px;left:0;right:0;text-align:center;'
#             'color:rgba(255,255,255,.24);font-size:10px;letter-spacing:.3px;">'
#             'GenoScan v1.0 · Genetic Research</div>',
#             unsafe_allow_html=True)


# # ═══════════════════════════════════════════════════════════════════
# # MAIN ROUTING
# # ═══════════════════════════════════════════════════════════════════
# if not st.session_state.logged_in:
#     show_auth()
#     st.stop()

# st.markdown(FA + GLOBAL_CSS, unsafe_allow_html=True)
# show_sidebar()

# pg = st.session_state.page
# if   pg == "Dashboard":            show_dashboard()
# elif pg == "Patient Registration": show_patient_registration()
# elif pg == "SNP Upload":           show_snp_upload()
# elif pg == "Prediction Results":   show_prediction_results()
# elif pg == "Patient History":      show_patient_history()
# elif pg == "Model Comparison":     show_model_comparison()
# else:                              st.error(f"Unknown page: {pg}")





































#BEST OF BEST DOWN DOWN

# """
# GenoScan — app/streamlit_app.py  (MAIN ENTRY POINT)
# Tech: Streamlit + SQLite + scikit-learn RF + XGBoost/ExtraTrees
# """
# import os, sys
# from datetime import datetime

# ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# sys.path.insert(0, ROOT)

# import streamlit as st
# from pages.dashboard            import show_dashboard
# from pages.patient_registration import show_patient_registration
# from pages.snp_upload           import show_snp_upload
# from pages.prediction_results   import show_prediction_results
# from pages.patient_history      import show_patient_history
# from pages.model_comparison     import show_model_comparison
# from database.db_manager        import init_database, validate_login, create_researcher

# st.set_page_config(
#     page_title="GenoScan – Genetic Research Platform",
#     page_icon="🧬",
#     layout="wide",
#     initial_sidebar_state="expanded",
# )

# init_database()

# # ── Session defaults ──────────────────────────────────────
# def _ss(k, v):
#     if k not in st.session_state:
#         st.session_state[k] = v

# def gen_fid():
#     return "FETUS" + datetime.now().strftime("%Y%m%d%H%M%S")

# _ss("logged_in",            False)
# _ss("researcher_id",        "")
# _ss("researcher_name",      "")
# _ss("page",                 "Dashboard")
# _ss("auth_mode",            "login")
# _ss("reg_fetus_id",         gen_fid())
# _ss("saved_fetus_id",       None)
# _ss("mother_features",      {})
# _ss("father_features",      {})
# _ss("last_prediction",      None)
# _ss("last_proba",           None)
# # ── NEW: flag to show researcher-ID popup after registration ──
# _ss("show_new_res_id",      None)   # holds the new researcher ID string, or None

# # ═══════════════════════════════════════════════════════════════════
# # FONT AWESOME CDN
# # ═══════════════════════════════════════════════════════════════════
# FA = '<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.0/css/all.min.css"/>'

# # ═══════════════════════════════════════════════════════════════════
# # GLOBAL CSS  — applied to all authenticated pages
# # ═══════════════════════════════════════════════════════════════════
# GLOBAL_CSS = """
# <style>
# @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

# *, *::before, *::after {
#     font-family: 'Inter', sans-serif !important;
#     box-sizing: border-box;
# }
# html, body { margin: 0; padding: 0; background: #eef4f4 !important; }

# </style>
# """

# # ═══════════════════════════════════════════════════════════════════
# # AUTH PAGE CSS — login / signup only
# # ═══════════════════════════════════════════════════════════════════
# AUTH_CSS = """
# <style>
# @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&display=swap');
# *, *::before, *::after { font-family: 'Inter', sans-serif !important; }

# html, body { overflow: hidden !important; margin: 0; padding: 0; height: 100vh; }
# header[data-testid="stHeader"], footer { display: none !important; }

# [data-testid="stAppViewContainer"] {
#     background: linear-gradient(150deg, #00a8a8 0%, #007575 45%, #004d4d 80%, #003333 100%) !important;
#     min-height: 100vh !important;
#     overflow: hidden !important;
# }
# [data-testid="stSidebar"] { display: none !important; }

# [data-testid="stAppViewBlockContainer"] {
#     background: transparent !important;
#     box-shadow: none !important;
#     border-radius: 0 !important;
#     margin: 0 !important;
#     padding: 0 !important;
#     min-height: 100vh !important;
#     max-height: 100vh !important;
#     overflow: hidden !important;
#     display: flex !important;
#     align-items: center !important;
#     justify-content: center !important;
# }
# .block-container {
#     padding: 2rem 1rem !important;
#     max-width: 480px !important;
#     width: 480px !important;
#     margin: 0 auto !important;
# }

# /* White card */
# [data-testid="stForm"] {
#     background: #ffffff !important;
#     border-radius: 24px !important;
#     box-shadow: 0 32px 80px rgba(0,0,0,.30), 0 8px 24px rgba(0,0,0,.12) !important;
#     padding: 44px 48px 40px !important;
#     width: 100% !important;
#     max-width: 480px !important;
#     margin: 0 auto !important;
# }
# [data-testid="stForm"] label {
#     color: #555 !important;
#     font-size: 11.5px !important;
#     font-weight: 700 !important;
#     text-transform: uppercase !important;
#     letter-spacing: 0.65px !important;
# }
# [data-testid="stForm"] input {
#     border-radius: 10px !important;
#     border: 1.5px solid #d8e6e6 !important;
#     height: 48px !important;
#     font-size: 14px !important;
#     background: #fafefe !important;
#     color: #222 !important;
#     padding: 0 14px !important;
#     transition: border-color .18s, box-shadow .18s !important;
# }
# [data-testid="stForm"] input:focus {
#     border-color: #008080 !important;
#     box-shadow: 0 0 0 3px rgba(0,128,128,.12) !important;
#     outline: none !important;
# }

# /* Primary submit button */
# [data-testid="stForm"] .stFormSubmitButton:first-of-type > button {
#     width: 100% !important;
#     background: linear-gradient(135deg, #f5a623 0%, #e8931a 100%) !important;
#     color: #ffffff !important;
#     border: none !important;
#     border-radius: 12px !important;
#     height: 52px !important;
#     font-weight: 800 !important;
#     font-size: 15px !important;
#     letter-spacing: 0.3px !important;
#     box-shadow: 0 6px 24px rgba(245,166,35,.45) !important;
#     margin-top: 14px !important;
#     transition: all .2s !important;
#     cursor: pointer !important;
# }
# [data-testid="stForm"] .stFormSubmitButton:first-of-type > button:hover {
#     background: linear-gradient(135deg, #e09520 0%, #d08010 100%) !important;
#     box-shadow: 0 8px 28px rgba(245,166,35,.55) !important;
#     transform: translateY(-1px) !important;
# }

# /* Secondary button */
# [data-testid="stForm"] .stFormSubmitButton:nth-of-type(2) > button {
#     width: 100% !important;
#     background: transparent !important;
#     color: #008080 !important;
#     border: 1.5px solid #008080 !important;
#     border-radius: 12px !important;
#     height: 46px !important;
#     font-weight: 700 !important;
#     font-size: 13.5px !important;
#     box-shadow: none !important;
#     margin-top: 8px !important;
#     transition: all .18s !important;
#     cursor: pointer !important;
# }
# [data-testid="stForm"] .stFormSubmitButton:nth-of-type(2) > button:hover {
#     background: rgba(0,128,128,.07) !important;
#     border-color: #006868 !important;
# }

# /* Hint box below card */
# .auth-hint {
#     text-align: center;
#     margin-top: 20px;
#     background: rgba(255, 255, 255, 0.12);
#     border-radius: 12px;
#     padding: 12px 20px;
#     color: rgba(255, 255, 255, 0.88);
#     font-size: 13px;
#     font-weight: 500;
#     backdrop-filter: blur(4px);
#     border: 1px solid rgba(255,255,255,.18);
# }

# /* Decorative blobs */
# .auth-blob-1 {
#     position: fixed;
#     top: -80px; right: -80px;
#     width: 320px; height: 320px;
#     background: radial-gradient(circle, rgba(0,200,200,.18) 0%, transparent 70%);
#     border-radius: 50%;
#     pointer-events: none;
# }
# .auth-blob-2 {
#     position: fixed;
#     bottom: -100px; left: -100px;
#     width: 400px; height: 400px;
#     background: radial-gradient(circle, rgba(245,166,35,.12) 0%, transparent 70%);
#     border-radius: 50%;
#     pointer-events: none;
# }
# </style>
# """

# # ═══════════════════════════════════════════════════════════════════
# # NEW RESEARCHER ID POPUP CSS
# # ═══════════════════════════════════════════════════════════════════
# POPUP_CSS = """
# <style>
# .res-id-overlay {
#     position: fixed;
#     inset: 0;
#     background: rgba(0, 0, 0, 0.55);
#     backdrop-filter: blur(4px);
#     z-index: 99999;
#     display: flex;
#     align-items: center;
#     justify-content: center;
# }
# .res-id-card {
#     background: #ffffff;
#     border-radius: 24px;
#     box-shadow: 0 40px 100px rgba(0,0,0,0.35), 0 10px 30px rgba(0,0,0,0.15);
#     padding: 44px 48px 40px;
#     width: 100%;
#     max-width: 460px;
#     text-align: center;
#     animation: popIn 0.3s cubic-bezier(0.34, 1.56, 0.64, 1);
# }
# @keyframes popIn {
#     from { transform: scale(0.85); opacity: 0; }
#     to   { transform: scale(1.00); opacity: 1; }
# }
# .res-id-icon {
#     font-size: 52px;
#     line-height: 1.1;
#     margin-bottom: 10px;
# }
# .res-id-title {
#     font-size: 21px;
#     font-weight: 800;
#     color: #27ae60;
#     margin-bottom: 6px;
# }
# .res-id-subtitle {
#     font-size: 13.5px;
#     color: #888;
#     margin-bottom: 28px;
# }
# .res-id-badge-label {
#     font-size: 11px;
#     font-weight: 700;
#     text-transform: uppercase;
#     letter-spacing: 1px;
#     color: #aaa;
#     margin-bottom: 8px;
# }
# .res-id-badge {
#     display: inline-block;
#     background: linear-gradient(135deg, #f0fdf8, #e0f8f0);
#     border: 2.5px solid #27ae60;
#     border-radius: 14px;
#     padding: 16px 36px;
#     font-family: 'Courier New', monospace;
#     font-size: 28px;
#     font-weight: 800;
#     color: #1a8a4a;
#     letter-spacing: 3px;
#     margin-bottom: 20px;
#     box-shadow: 0 4px 20px rgba(39,174,96,0.18);
# }
# .res-id-warning {
#     background: linear-gradient(135deg, #fff8ee, #fff3e0);
#     border: 1.5px solid #f5a623;
#     border-radius: 12px;
#     padding: 13px 18px;
#     font-size: 13px;
#     color: #7a5200;
#     font-weight: 600;
#     margin-bottom: 28px;
#     display: flex;
#     align-items: center;
#     gap: 10px;
#     text-align: left;
# }
# </style>
# """


# # ═══════════════════════════════════════════════════════════════════
# # NEW: show researcher-ID popup (rendered before the main app)
# # ═══════════════════════════════════════════════════════════════════
# def _show_researcher_id_popup(new_id: str):
#     """
#     Renders a full-screen overlay popup showing the newly assigned
#     Researcher ID fetched from the database.  A single 'Got it' button
#     clears the flag and proceeds to the Dashboard.
#     No existing functionality is changed.
#     """
#     st.markdown(POPUP_CSS, unsafe_allow_html=True)
#     st.markdown(
#         f"""
#         <div class="res-id-overlay">
#           <div class="res-id-card">
#             <div class="res-id-icon">🎉</div>
#             <div class="res-id-title">Account Created Successfully!</div>
#             <p class="res-id-subtitle">Welcome to GenoScan. Your unique Researcher ID has been assigned.</p>

#                         Your Researcher ID
#                             {new_id}
#             Please save your Researcher ID. You will need it every time you sign in to GenoScan.
            
#           </div>
#         </div>
#         """,
#         unsafe_allow_html=True,
#     )

#     # The actual dismiss button (rendered below the overlay in DOM,
#     # but the overlay is position:fixed so it covers the page visually).
#     # We centre it with columns so it appears roughly in the card area.
#     _, mid, _ = st.columns([2, 2, 2])
#     with mid:
#         if st.button("✅  Got it — Go to Dashboard", key="dismiss_res_popup",
#                      use_container_width=True, type="primary"):
#             st.session_state.show_new_res_id = None   # clear the flag
#             st.rerun()


# # ═══════════════════════════════════════════════════════════════════
# # LOGIN / SIGNUP FORM
# # ═══════════════════════════════════════════════════════════════════
# def show_auth():
#     st.markdown(AUTH_CSS, unsafe_allow_html=True)
#     st.markdown('<div class="auth-blob-1"></div><div class="auth-blob-2"></div>', unsafe_allow_html=True)
#     mode = st.session_state.auth_mode

#     with st.form("auth_form", clear_on_submit=False):
#         heading = "Sign In to GenoScan" if mode == "login" else "Create Researcher Account"
#         subhead  = "SNP Analysis &amp; Fetal Trait Prediction" if mode == "login" else "Register to access the platform"

#         st.markdown(
#             f'<div style="text-align:center;margin-bottom:28px;">'
#             f'<div style="font-size:52px;line-height:1.1;margin-bottom:8px;">🧬</div>'
#             f'<div style="color:#008080;font-size:20px;font-weight:800;margin-bottom:4px;">{heading}</div>'
#             f'<div style="color:#aaa;font-size:13px;">{subhead}</div>'
#             f'<div style="margin-top:18px;border-bottom:1.5px solid #f0f0f0;"></div>'
#             f'</div>',
#             unsafe_allow_html=True)

#         if mode == "login":
#             res_id   = st.text_input("Researcher ID",  placeholder="e.g. RES001, RES002, RES003")
#             password = st.text_input("Password",       type="password", placeholder="genomics123")

#             do_login  = st.form_submit_button("🔐  Sign In")
#             do_signup = st.form_submit_button("✨  Create New Account")

#             if do_login:
#                 if not res_id.strip():
#                     st.error("Please enter your Researcher ID.")
#                 else:
#                     row = validate_login(res_id.strip(), password)
#                     if row:
#                         st.session_state.logged_in       = True
#                         st.session_state.researcher_id   = row["id"]
#                         st.session_state.researcher_name = row.get("name") or row["id"]
#                         st.session_state.page            = "Dashboard"
#                         st.rerun()
#                     else:
#                         st.error("❌ Invalid credentials. Please check your Researcher ID and Password.")
#             elif do_signup:
#                 st.session_state.auth_mode = "signup"
#                 st.rerun()

#         else:
#             new_name  = st.text_input("Full Name *",        placeholder="Dr. Alice Smith")
#             new_email = st.text_input("Email Address *",    placeholder="alice@gmail.com")
#             new_pwd   = st.text_input("Choose Password *",  type="password", placeholder="Minimum 6 characters")
#             new_pwd2  = st.text_input("Confirm Password *", type="password", placeholder="Repeat your password")

#             do_reg  = st.form_submit_button("🚀  Register & Sign In")
#             do_back = st.form_submit_button("← Back to Sign In")

#             if do_reg:
#                 if not all([new_name.strip(), new_email.strip(), new_pwd.strip(), new_pwd2.strip()]):
#                     st.error("❌ All fields are required.")
#                 elif new_pwd != new_pwd2:
#                     st.error("❌ Passwords do not match.")
#                 elif len(new_pwd) < 6:
#                     st.error("❌ Password must be at least 6 characters.")
#                 else:
#                     ok, msg = create_researcher(new_name, new_email, new_pwd)
#                     if ok:
#                         # ── NEW: store new ID in session so popup renders ──
#                         new_researcher_id = msg          # msg = the new RES00x id
#                         st.session_state.logged_in       = True
#                         st.session_state.researcher_id   = new_researcher_id
#                         st.session_state.researcher_name = new_name.strip()
#                         st.session_state.page            = "Dashboard"
#                         st.session_state.show_new_res_id = new_researcher_id  # ← trigger popup
#                         st.rerun()
#                     else:
#                         st.error(f"❌ {msg}")
#             elif do_back:
#                 st.session_state.auth_mode = "login"
#                 st.rerun()

#     if mode == "login":
#         st.markdown(
#             '<div class="auth-hint">'
#             '🔑 Demo IDs: <b>RES001</b> / <b>RES002</b> / <b>RES003</b>'
#             ' &nbsp;·&nbsp; Password: <b>genomics123</b>'
#             '</div>',
#             unsafe_allow_html=True)


# # ═══════════════════════════════════════════════════════════════════
# # SIDEBAR
# # ═══════════════════════════════════════════════════════════════════
# NAV = [
#     ("Dashboard",            "📊"),
#     ("Patient Registration", "📋"),
#     ("SNP Upload",           "🧬"),
#     ("Prediction Results",   "🔬"),
#     ("Patient History",      "📂"),
#     ("Model Comparison",     "🤖"),
# ]


# def show_sidebar():
#     rid   = st.session_state.researcher_id
#     rname = st.session_state.researcher_name
#     page  = st.session_state.page

#     active_idx = next((i + 1 for i, (lbl, _) in enumerate(NAV) if lbl == page), None)
#     active_css = ""
#     if active_idx:
#         active_css = f"""
#         [data-testid="stSidebar"] .stButton:nth-of-type({active_idx}) > button {{
#             background: rgba(245, 166, 35, 0.92) !important;
#             color: #ffffff !important;
#             font-weight: 700 !important;
#             box-shadow: 0 2px 12px rgba(245, 166, 35, 0.40) !important;
#         }}
#         [data-testid="stSidebar"] .stButton:nth-of-type({active_idx}) > button:hover {{
#             background: rgba(245, 166, 35, 1.0) !important;
#         }}
#         """

#     st.markdown(f"<style>{active_css}</style>", unsafe_allow_html=True)

#     with st.sidebar:
#         # 1. Brand row
#         st.markdown(
#             '<div style="background:rgba(0,0,0,.22);padding:22px 16px 18px;text-align:center;">'
#             '<div style="font-size:38px;line-height:1.1;">🧬</div>'
#             '<div style="font-size:17px;font-weight:800;color:#fff;margin-top:8px;letter-spacing:0.2px;">'
#             'GenoScan</div>'
#             '<div style="font-size:10.5px;color:rgba(255,255,255,.50);margin-top:3px;letter-spacing:0.4px;">'
#             'SNP ANALYSIS PLATFORM</div>'
#             '</div>',
#             unsafe_allow_html=True)

#         # 2. Divider
#         st.markdown(
#             '<hr style="border:none;border-top:1px solid rgba(255,255,255,.12);margin:0;"/>',
#             unsafe_allow_html=True)

#         # 3. User card
#         initials = "".join(w[0].upper() for w in rname.split()[:2]) if rname else "R"
#         st.markdown(
#             f'<div style="background:linear-gradient(135deg,#f5a623,#e8921a);'
#             f'border-radius:13px;padding:12px 14px;margin:14px 10px 8px;">'
#             f'<div style="display:flex;align-items:center;gap:10px;">'
#             f'<div style="width:38px;height:38px;border-radius:50%;'
#             f'background:rgba(255,255,255,.28);display:flex;align-items:center;'
#             f'justify-content:center;font-weight:800;font-size:15px;color:#fff;flex-shrink:0;">'
#             f'{initials}</div>'
#             f'<div style="overflow:hidden;">'
#             f'<div style="font-weight:700;font-size:13px;color:#fff;'
#             f'white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">{rname}</div>'
#             f'<div style="font-size:10.5px;color:rgba(255,255,255,.82);">🪪 {rid}</div>'
#             f'</div></div></div>',
#             unsafe_allow_html=True)

#         # Nav section label
#         st.markdown(
#             '<div style="font-size:10px;color:rgba(255,255,255,.40);font-weight:700;'
#             'letter-spacing:1.4px;padding:8px 14px 4px;">NAVIGATION</div>',
#             unsafe_allow_html=True)

#         # 4. Nav buttons
#         for label, icon in NAV:
#             if st.button(f"{icon}  {label}", key=f"nav_{label}", use_container_width=True):
#                 if label in ("SNP Upload", "Prediction Results") and not st.session_state.saved_fetus_id:
#                     st.session_state.page = "Patient Registration"
#                 else:
#                     st.session_state.page = label
#                 st.rerun()

#         # 5. Divider
#         st.markdown(
#             '<hr style="border:none;border-top:1px solid rgba(255,255,255,.12);margin:10px 0 8px;"/>',
#             unsafe_allow_html=True)

#         # 6. Sign Out
#         st.markdown(
#             """<style>
#             [data-testid="stSidebar"] .stButton:last-of-type > button {
#                 background: rgba(255,255,255,.10) !important;
#                 color: rgba(255,255,255,.85) !important;
#                 border: 1px solid rgba(255,255,255,.25) !important;
#                 border-radius: 10px !important;
#                 font-size: 13.5px !important;
#                 font-weight: 600 !important;
#                 letter-spacing: 0.2px !important;
#                 box-shadow: none !important;
#             }
#             [data-testid="stSidebar"] .stButton:last-of-type > button:hover {
#                 background: rgba(255,255,255,.20) !important;
#             }
#             </style>""",
#             unsafe_allow_html=True)

#         if st.button("⏻   Sign Out", key="signout", use_container_width=True):
#             for key in ["logged_in","researcher_id","researcher_name","saved_fetus_id",
#                         "mother_features","father_features","last_prediction","last_proba"]:
#                 st.session_state[key] = False if key == "logged_in" else (
#                     {} if key in ("mother_features","father_features") else (
#                     None if key in ("saved_fetus_id","last_prediction","last_proba") else ""))
#             st.session_state.page           = "Dashboard"
#             st.session_state.auth_mode      = "login"
#             st.session_state.show_new_res_id = None   # clear popup flag on sign-out
#             st.rerun()

#         # Footer
#         st.markdown(
#             '<div style="position:absolute;bottom:12px;left:0;right:0;text-align:center;'
#             'color:rgba(255,255,255,.24);font-size:10px;letter-spacing:.3px;">'
#             'GenoScan v1.0 · Genetic Research</div>',
#             unsafe_allow_html=True)


# # ═══════════════════════════════════════════════════════════════════
# # MAIN ROUTING
# # ═══════════════════════════════════════════════════════════════════
# if not st.session_state.logged_in:
#     show_auth()
#     st.stop()

# st.markdown(FA + GLOBAL_CSS, unsafe_allow_html=True)
# show_sidebar()

# # ── NEW: if a new account was just created, show the ID popup FIRST ──
# if st.session_state.get("show_new_res_id"):
#     _show_researcher_id_popup(st.session_state.show_new_res_id)
#     st.stop()   # don't render the page behind the overlay

# pg = st.session_state.page
# if   pg == "Dashboard":            show_dashboard()
# elif pg == "Patient Registration": show_patient_registration()
# elif pg == "SNP Upload":           show_snp_upload()
# elif pg == "Prediction Results":   show_prediction_results()
# elif pg == "Patient History":      show_patient_history()
# elif pg == "Model Comparison":     show_model_comparison()
# else:                              st.error(f"Unknown page: {pg}")


















"""
GenoTraits — app/streamlit_app.py  (MAIN ENTRY POINT)
Tech: Streamlit + SQLite + scikit-learn RF + XGBoost/ExtraTrees
"""
import os, sys
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import streamlit as st
from pages.dashboard            import show_dashboard
from pages.patient_registration import show_patient_registration
from pages.snp_upload           import show_snp_upload
from pages.prediction_results   import show_prediction_results
from pages.patient_history      import show_patient_history
from pages.model_comparison     import show_model_comparison
from database.db_manager        import init_database, validate_login, create_researcher

st.set_page_config(
    page_title="GenoTraits – Genetic Research Platform",
    page_icon="🧬",
    layout="wide",
    initial_sidebar_state="expanded",
)

init_database()

# ── Session defaults ──────────────────────────────────────
def _ss(k, v):
    if k not in st.session_state:
        st.session_state[k] = v

def gen_fid():
    return "FETUS" + datetime.now().strftime("%Y%m%d%H%M%S")

_ss("logged_in",            False)
_ss("researcher_id",        "")
_ss("researcher_name",      "")
_ss("page",                 "Dashboard")
_ss("auth_mode",            "login")
_ss("reg_fetus_id",         gen_fid())
_ss("saved_fetus_id",       None)
_ss("mother_features",      {})
_ss("father_features",      {})
_ss("last_prediction",      None)
_ss("last_proba",           None)
# ── NEW: flag to show researcher-ID popup after registration ──
_ss("show_new_res_id",      None)   # holds the new researcher ID string, or None

# ═══════════════════════════════════════════════════════════════════
# FONT AWESOME CDN
# ═══════════════════════════════════════════════════════════════════
FA = '<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.0/css/all.min.css"/>'

# ═══════════════════════════════════════════════════════════════════
# GLOBAL CSS  — applied to all authenticated pages
# ═══════════════════════════════════════════════════════════════════
GLOBAL_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

*, *::before, *::after {
    font-family: 'Inter', sans-serif !important;
    box-sizing: border-box;
}
html, body { margin: 0; padding: 0; background: #eef4f4 !important; }

</style>
"""

# ═══════════════════════════════════════════════════════════════════
# AUTH PAGE CSS — login / signup only
# ═══════════════════════════════════════════════════════════════════
AUTH_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&display=swap');
*, *::before, *::after { font-family: 'Inter', sans-serif !important; }

html, body { overflow: hidden !important; margin: 0; padding: 0; height: 100vh; }
header[data-testid="stHeader"], footer { display: none !important; }

[data-testid="stAppViewContainer"] {
    background: linear-gradient(150deg, #00a8a8 0%, #007575 45%, #004d4d 80%, #003333 100%) !important;
    min-height: 100vh !important;
    overflow: hidden !important;
}
[data-testid="stSidebar"] { display: none !important; }

[data-testid="stAppViewBlockContainer"] {
    background: transparent !important;
    box-shadow: none !important;
    border-radius: 0 !important;
    margin: 0 !important;
    padding: 0 !important;
    min-height: 100vh !important;
    max-height: 100vh !important;
    overflow: hidden !important;
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
}
.block-container {
    padding: 2rem 1rem !important;
    max-width: 480px !important;
    width: 480px !important;
    margin: 0 auto !important;
}

/* White card */
[data-testid="stForm"] {
    background: #ffffff !important;
    border-radius: 24px !important;
    box-shadow: 0 32px 80px rgba(0,0,0,.30), 0 8px 24px rgba(0,0,0,.12) !important;
    padding: 44px 48px 40px !important;
    width: 100% !important;
    max-width: 480px !important;
    margin: 0 auto !important;
}
[data-testid="stForm"] label {
    color: #555 !important;
    font-size: 11.5px !important;
    font-weight: 700 !important;
    text-transform: uppercase !important;
    letter-spacing: 0.65px !important;
}
[data-testid="stForm"] input {
    border-radius: 10px !important;
    border: 1.5px solid #d8e6e6 !important;
    height: 48px !important;
    font-size: 14px !important;
    background: #fafefe !important;
    color: #222 !important;
    padding: 0 14px !important;
    transition: border-color .18s, box-shadow .18s !important;
}
[data-testid="stForm"] input:focus {
    border-color: #008080 !important;
    box-shadow: 0 0 0 3px rgba(0,128,128,.12) !important;
    outline: none !important;
}

/* Primary submit button */
[data-testid="stForm"] .stFormSubmitButton:first-of-type > button {
    width: 100% !important;
    background: linear-gradient(135deg, #f5a623 0%, #e8931a 100%) !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 12px !important;
    height: 52px !important;
    font-weight: 800 !important;
    font-size: 15px !important;
    letter-spacing: 0.3px !important;
    box-shadow: 0 6px 24px rgba(245,166,35,.45) !important;
    margin-top: 14px !important;
    transition: all .2s !important;
    cursor: pointer !important;
}
[data-testid="stForm"] .stFormSubmitButton:first-of-type > button:hover {
    background: linear-gradient(135deg, #e09520 0%, #d08010 100%) !important;
    box-shadow: 0 8px 28px rgba(245,166,35,.55) !important;
    transform: translateY(-1px) !important;
}

/* Secondary button */
[data-testid="stForm"] .stFormSubmitButton:nth-of-type(2) > button {
    width: 100% !important;
    background: transparent !important;
    color: #008080 !important;
    border: 1.5px solid #008080 !important;
    border-radius: 12px !important;
    height: 46px !important;
    font-weight: 700 !important;
    font-size: 13.5px !important;
    box-shadow: none !important;
    margin-top: 8px !important;
    transition: all .18s !important;
    cursor: pointer !important;
}
[data-testid="stForm"] .stFormSubmitButton:nth-of-type(2) > button:hover {
    background: rgba(0,128,128,.07) !important;
    border-color: #006868 !important;
}

/* Hint box below card */
.auth-hint {
    text-align: center;
    margin-top: 20px;
    background: rgba(255, 255, 255, 0.12);
    border-radius: 12px;
    padding: 12px 20px;
    color: rgba(255, 255, 255, 0.88);
    font-size: 13px;
    font-weight: 500;
    backdrop-filter: blur(4px);
    border: 1px solid rgba(255,255,255,.18);
}

/* Decorative blobs */
.auth-blob-1 {
    position: fixed;
    top: -80px; right: -80px;
    width: 320px; height: 320px;
    background: radial-gradient(circle, rgba(0,200,200,.18) 0%, transparent 70%);
    border-radius: 50%;
    pointer-events: none;
}
.auth-blob-2 {
    position: fixed;
    bottom: -100px; left: -100px;
    width: 400px; height: 400px;
    background: radial-gradient(circle, rgba(245,166,35,.12) 0%, transparent 70%);
    border-radius: 50%;
    pointer-events: none;
}
</style>
"""

# ═══════════════════════════════════════════════════════════════════
# NEW: Researcher ID popup — pure Streamlit @st.dialog (native modal)
# st.dialog is Streamlit's built-in modal decorator (v1.32+).
# It renders a real modal with a built-in ✕ close button in the
# top-right corner automatically.  Both buttons clear the flag and
# rerun to show the Dashboard.  No HTML, no JS, no components needed.
# ═══════════════════════════════════════════════════════════════════

@st.dialog("🎉 Account Created Successfully!")
def _show_researcher_id_popup(new_id: str):
    """
    Native Streamlit modal dialog — shows the newly assigned Researcher ID.
    Streamlit automatically adds a ✕ close button to the top-right corner.
    Clicking ✕ or either button below dismisses the modal and shows Dashboard.
    No existing functionality is changed.
    """
    # ── Success header ──
    st.markdown(
        '<div style="text-align:center;padding:8px 0 4px;">'
        '<div style="font-size:48px;line-height:1.1;margin-bottom:10px;">🧬</div>'
        '<div style="font-size:14px;color:#555;margin-bottom:20px;">'
        'Welcome to GenoTraits. Your unique Researcher ID has been assigned.</div>'
        '</div>',
        unsafe_allow_html=True,
    )

    # ── Researcher ID badge ──
    st.markdown(
        '<div style="text-align:center;margin-bottom:6px;">'
        '<div style="font-size:11px;font-weight:700;text-transform:uppercase;'
        'letter-spacing:1px;color:#aaa;margin-bottom:10px;">Your Researcher ID</div>'
        f'<div style="display:inline-block;background:linear-gradient(135deg,#f0fdf8,#e0f8f0);'
        f'border:2.5px solid #27ae60;border-radius:14px;padding:14px 40px;'
        f'font-family:monospace;font-size:30px;font-weight:800;color:#1a8a4a;'
        f'letter-spacing:4px;box-shadow:0 4px 20px rgba(39,174,96,0.18);">'
        f'{new_id}</div>'
        '</div>',
        unsafe_allow_html=True,
    )

    st.markdown("<br/>", unsafe_allow_html=True)

    # ── Warning box ──
    st.warning(
        "⚠️ **Please save your Researcher ID.** "
        "You will need it every time you sign in to GenoTraits.",
        icon=None,
    )

    st.markdown("<br/>", unsafe_allow_html=True)

    # ── Action buttons ──
    col1, col2 = st.columns(2)
    with col1:
        if st.button("✅  Got it — Go to Dashboard",
                     key="popup_gotit", use_container_width=True, type="primary"):
            st.session_state.show_new_res_id = None
            st.rerun()
    with col2:
        if st.button("✕  Close",
                     key="popup_close", use_container_width=True):
            st.session_state.show_new_res_id = None
            st.rerun()


# ═══════════════════════════════════════════════════════════════════
# LOGIN / SIGNUP FORM
# ═══════════════════════════════════════════════════════════════════
def show_auth():
    st.markdown(AUTH_CSS, unsafe_allow_html=True)
    st.markdown('<div class="auth-blob-1"></div><div class="auth-blob-2"></div>', unsafe_allow_html=True)
    mode = st.session_state.auth_mode

    with st.form("auth_form", clear_on_submit=False):
        heading = "Sign In to GenoTraits" if mode == "login" else "Create Researcher Account"
        subhead  = "SNP Analysis &amp; Fetal Trait Prediction" if mode == "login" else "Register to access the platform"

        st.markdown(
            f'<div style="text-align:center;margin-bottom:28px;">'
            f'<div style="font-size:52px;line-height:1.1;margin-bottom:8px;">🧬</div>'
            f'<div style="color:#008080;font-size:20px;font-weight:800;margin-bottom:4px;">{heading}</div>'
            f'<div style="color:#aaa;font-size:13px;">{subhead}</div>'
            f'<div style="margin-top:18px;border-bottom:1.5px solid #f0f0f0;"></div>'
            f'</div>',
            unsafe_allow_html=True)

        if mode == "login":
            res_id   = st.text_input("Researcher ID",  placeholder="e.g. RES001, RES002, RES003")
            password = st.text_input("Password",       type="password", placeholder="genomics123")

            do_login  = st.form_submit_button("🔐  Sign In")
            do_signup = st.form_submit_button("✨  Create New Account")

            if do_login:
                if not res_id.strip():
                    st.error("Please enter your Researcher ID.")
                else:
                    row = validate_login(res_id.strip(), password)
                    if row:
                        st.session_state.logged_in       = True
                        st.session_state.researcher_id   = row["id"]
                        st.session_state.researcher_name = row.get("name") or row["id"]
                        st.session_state.page            = "Dashboard"
                        st.rerun()
                    else:
                        st.error("❌ Invalid credentials. Please check your Researcher ID and Password.")
            elif do_signup:
                st.session_state.auth_mode = "signup"
                st.rerun()

        else:
            new_name  = st.text_input("Full Name *",        placeholder="Dr. Alice Smith")
            new_email = st.text_input("Email Address *",    placeholder="alice@gmail.com")
            new_pwd   = st.text_input("Choose Password *",  type="password", placeholder="Minimum 6 characters")
            new_pwd2  = st.text_input("Confirm Password *", type="password", placeholder="Repeat your password")

            do_reg  = st.form_submit_button("🚀  Register & Sign In")
            do_back = st.form_submit_button("← Back to Sign In")

            if do_reg:
                if not all([new_name.strip(), new_email.strip(), new_pwd.strip(), new_pwd2.strip()]):
                    st.error("❌ All fields are required.")
                elif new_pwd != new_pwd2:
                    st.error("❌ Passwords do not match.")
                elif len(new_pwd) < 6:
                    st.error("❌ Password must be at least 6 characters.")
                else:
                    ok, msg = create_researcher(new_name, new_email, new_pwd)
                    if ok:
                        # ── NEW: store new ID in session so popup renders ──
                        new_researcher_id = msg          # msg = the new RES00x id
                        st.session_state.logged_in       = True
                        st.session_state.researcher_id   = new_researcher_id
                        st.session_state.researcher_name = new_name.strip()
                        st.session_state.page            = "Dashboard"
                        st.session_state.show_new_res_id = new_researcher_id  # ← trigger popup
                        st.rerun()
                    else:
                        st.error(f"❌ {msg}")
            elif do_back:
                st.session_state.auth_mode = "login"
                st.rerun()

    if mode == "login":
        st.markdown(
            '<div class="auth-hint">'
            '🔑 Demo IDs: <b>RES001</b> / <b>RES002</b> / <b>RES003</b>'
            ' &nbsp;·&nbsp; Password: <b>genomics123</b>'
            '</div>',
            unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════
# SIDEBAR
# ═══════════════════════════════════════════════════════════════════
NAV = [
    ("Dashboard",            "📊"),
    ("Patient Registration", "📋"),
    ("SNP Upload",           "🧬"),
    ("Prediction Results",   "🔬"),
    ("Patient History",      "📂"),
    ("Model Comparison",     "🤖"),
]


def show_sidebar():
    rid   = st.session_state.researcher_id
    rname = st.session_state.researcher_name
    page  = st.session_state.page

    active_idx = next((i + 1 for i, (lbl, _) in enumerate(NAV) if lbl == page), None)
    active_css = ""
    if active_idx:
        active_css = f"""
        [data-testid="stSidebar"] .stButton:nth-of-type({active_idx}) > button {{
            background: rgba(245, 166, 35, 0.92) !important;
            color: #ffffff !important;
            font-weight: 700 !important;
            box-shadow: 0 2px 12px rgba(245, 166, 35, 0.40) !important;
        }}
        [data-testid="stSidebar"] .stButton:nth-of-type({active_idx}) > button:hover {{
            background: rgba(245, 166, 35, 1.0) !important;
        }}
        """

    st.markdown(f"<style>{active_css}</style>", unsafe_allow_html=True)

    with st.sidebar:
        # 1. Brand row
        st.markdown(
            '<div style="background:rgba(0,0,0,.22);padding:22px 16px 18px;text-align:center;">'
            '<div style="font-size:38px;line-height:1.1;">🧬</div>'
            '<div style="font-size:17px;font-weight:800;color:#fff;margin-top:8px;letter-spacing:0.2px;">'
            'GenoTraits</div>'
            '<div style="font-size:10.5px;color:rgba(255,255,255,.50);margin-top:3px;letter-spacing:0.4px;">'
            'SNP ANALYSIS PLATFORM</div>'
            '</div>',
            unsafe_allow_html=True)

        # 2. Divider
        st.markdown(
            '<hr style="border:none;border-top:1px solid rgba(255,255,255,.12);margin:0;"/>',
            unsafe_allow_html=True)

        # 3. User card
        initials = "".join(w[0].upper() for w in rname.split()[:2]) if rname else "R"
        st.markdown(
            f'<div style="background:linear-gradient(135deg,#f5a623,#e8921a);'
            f'border-radius:13px;padding:12px 14px;margin:14px 10px 8px;">'
            f'<div style="display:flex;align-items:center;gap:10px;">'
            f'<div style="width:38px;height:38px;border-radius:50%;'
            f'background:rgba(255,255,255,.28);display:flex;align-items:center;'
            f'justify-content:center;font-weight:800;font-size:15px;color:#fff;flex-shrink:0;">'
            f'{initials}</div>'
            f'<div style="overflow:hidden;">'
            f'<div style="font-weight:700;font-size:13px;color:#fff;'
            f'white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">{rname}</div>'
            f'<div style="font-size:10.5px;color:rgba(255,255,255,.82);">🪪 {rid}</div>'
            f'</div></div></div>',
            unsafe_allow_html=True)

        # Nav section label
        st.markdown(
            '<div style="font-size:10px;color:rgba(255,255,255,.40);font-weight:700;'
            'letter-spacing:1.4px;padding:8px 14px 4px;">NAVIGATION</div>',
            unsafe_allow_html=True)

        # 4. Nav buttons
        for label, icon in NAV:
            if st.button(f"{icon}  {label}", key=f"nav_{label}", use_container_width=True):
                if label in ("SNP Upload", "Prediction Results") and not st.session_state.saved_fetus_id:
                    st.session_state.page = "Patient Registration"
                else:
                    st.session_state.page = label
                st.rerun()

        # 5. Divider
        st.markdown(
            '<hr style="border:none;border-top:1px solid rgba(255,255,255,.12);margin:10px 0 8px;"/>',
            unsafe_allow_html=True)

        # 6. Sign Out
        st.markdown(
            """<style>
            [data-testid="stSidebar"] .stButton:last-of-type > button {
                background: rgba(255,255,255,.10) !important;
                color: rgba(255,255,255,.85) !important;
                border: 1px solid rgba(255,255,255,.25) !important;
                border-radius: 10px !important;
                font-size: 13.5px !important;
                font-weight: 600 !important;
                letter-spacing: 0.2px !important;
                box-shadow: none !important;
            }
            [data-testid="stSidebar"] .stButton:last-of-type > button:hover {
                background: rgba(255,255,255,.20) !important;
            }
            </style>""",
            unsafe_allow_html=True)

        if st.button("⏻   Sign Out", key="signout", use_container_width=True):
            for key in ["logged_in","researcher_id","researcher_name","saved_fetus_id",
                        "mother_features","father_features","last_prediction","last_proba"]:
                st.session_state[key] = False if key == "logged_in" else (
                    {} if key in ("mother_features","father_features") else (
                    None if key in ("saved_fetus_id","last_prediction","last_proba") else ""))
            st.session_state.page           = "Dashboard"
            st.session_state.auth_mode      = "login"
            st.session_state.show_new_res_id = None   # clear popup flag on sign-out
            st.rerun()

        # Footer
        st.markdown(
            '<div style="position:absolute;bottom:12px;left:0;right:0;text-align:center;'
            'color:rgba(255,255,255,.24);font-size:10px;letter-spacing:.3px;">'
            'GenoTraits v1.0 · Genetic Research</div>',
            unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════
# MAIN ROUTING
# ═══════════════════════════════════════════════════════════════════
if not st.session_state.logged_in:
    show_auth()
    st.stop()

st.markdown(FA + GLOBAL_CSS, unsafe_allow_html=True)
show_sidebar()

# ── NEW: if a new account was just created, open the ID dialog modal ──
if st.session_state.get("show_new_res_id"):
    _show_researcher_id_popup(st.session_state.show_new_res_id)

pg = st.session_state.page
if   pg == "Dashboard":            show_dashboard()
elif pg == "Patient Registration": show_patient_registration()
elif pg == "SNP Upload":           show_snp_upload()
elif pg == "Prediction Results":   show_prediction_results()
elif pg == "Patient History":      show_patient_history()
elif pg == "Model Comparison":     show_model_comparison()
else:                              st.error(f"Unknown page: {pg}")
















