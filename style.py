# ══════════════════════════════════════════════════════════════
#  style.py — أنماط CSS لواجهة Streamlit
# ══════════════════════════════════════════════════════════════

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Tajawal:wght@400;500;700&display=swap');
html, body, [class*="css"] {
    font-family: 'Tajawal', sans-serif; direction: rtl;
}
h1 { font-size: 2.2rem !important; font-weight: 700 !important; color: #1a1a2e !important; }
h2 { font-size: 1.6rem !important; font-weight: 600 !important; }

.ok-box  { background: linear-gradient(135deg,#d4edda,#c3e6cb); border: 2px solid #28a745;
           border-radius: 12px; padding: 20px; text-align: center; margin: 15px 0; }
.warn-box { background: linear-gradient(135deg,#fff3cd,#ffeeba); border: 2px solid #ffc107;
            border-radius: 12px; padding: 20px; text-align: center; margin: 15px 0; }
.err-box  { background: linear-gradient(135deg,#f8d7da,#f5c6cb); border: 2px solid #dc3545;
            border-radius: 12px; padding: 20px; text-align: center; margin: 15px 0; }

.card { background: white; border: 1px solid #e0e0e0; border-radius: 10px;
        padding: 15px; margin: 8px 0; box-shadow: 0 2px 8px rgba(0,0,0,0.08);
        transition: transform 0.2s; }
.card:hover { transform: translateY(-2px); box-shadow: 0 4px 12px rgba(0,0,0,0.15); }

.conn-ok   { border: 1px solid #4caf50; background: #f1f8e9; border-radius: 10px;
             padding: 15px; text-align: center; margin: 5px; }
.conn-fail { border: 1px solid #f44336; background: #ffebee; border-radius: 10px;
             padding: 15px; text-align: center; margin: 5px; }

.badge { display: inline-block; padding: 4px 12px; border-radius: 12px;
         font-size: 0.8rem; font-weight: bold; margin: 2px; }
.b-red    { background: #dc3545; color: white; }
.b-yellow { background: #ffc107; color: #333; }
.b-green  { background: #28a745; color: white; }
.b-blue   { background: #007bff; color: white; }

.metric { background: linear-gradient(135deg,#667eea,#764ba2); color: white;
          border-radius: 12px; padding: 20px; text-align: center; }
.metric h3 { color: white !important; margin: 0; }
.metric .val { font-size: 2rem; font-weight: 700; }

.log-entry { background: #f8f9fa; border-right: 4px solid #667eea;
             padding: 10px 15px; margin: 5px 0; border-radius: 6px;
             font-size: 0.9rem; }
.log-ok   { border-right-color: #28a745; }
.log-fail { border-right-color: #dc3545; }

.dataframe th { background-color: #1a1a2e !important; color: white !important;
                text-align: right !important; }
.dataframe td { text-align: right !important; }
</style>
"""


def apply():
    import streamlit as st
    st.markdown(CSS, unsafe_allow_html=True)
