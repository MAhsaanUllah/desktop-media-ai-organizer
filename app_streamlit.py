
import streamlit as st

# ─────────────────────────────────────────────
# Page Config (must be first Streamlit command)
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="Smart Media Organizer",
    page_icon="📂",
    layout="wide",
    initial_sidebar_state="expanded"
)

import os
from organizer import organize_folder
from classifier import ImageClassifier

# ─────────────────────────────────────────────
# Model Loading (Cached for speed)
# ─────────────────────────────────────────────
if hasattr(st, "cache_resource"):
    @st.cache_resource
    def get_classifier():
        return ImageClassifier()
else:
    def get_classifier():
        return ImageClassifier()

try:
    classifier = get_classifier()
except Exception:
    classifier = None

model_loaded = classifier is not None and classifier.model is not None



st.markdown("""
<style>
    .block-container { padding-top: 1.5rem; }
    div[data-testid="stMetric"] {
        background: #1e1e2e;
        border: 1px solid #444;
        border-radius: 10px;
        padding: 12px;
    }
    .stButton > button { border-radius: 8px; font-weight: 600; }
    .path-display {
        background: #1e1e2e;
        border: 1px solid #444;
        border-radius: 8px;
        padding: 10px 14px;
        font-family: monospace;
        font-size: 0.85rem;
        color: #a0c4ff;
        word-break: break-all;
        margin: 6px 0;
    }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# Sidebar
# ─────────────────────────────────────────────
with st.sidebar:
    st.title("⚙️ Settings")
    confidence_threshold = st.slider(
        "Confidence Threshold", 0.3, 0.9, 0.5, 0.05,
        help="Minimum confidence for a prediction to count."
    )
    st.markdown("---")
    st.markdown("### 🎓 Project Team")
    st.info("**Muhammad Ahsaan Ullah**\nID: F2024439013")
    st.info("**Rana Muhammad Irtaza Zaman**\nID: F2024439016")
    st.caption("Computer Vision Semester Project")

# ─────────────────────────────────────────────
# Header
# ─────────────────────────────────────────────
h1, h2 = st.columns([3, 1])
with h1:
    st.title("📂 Smart Desktop Media Organizer")
    st.caption("Automated AI-Powered File Management System")
with h2:
    if model_loaded:
        st.success("✅ System Online\nAI Engine Ready")
    else:
        st.error("❌ Model Offline")

st.divider()

# ─────────────────────────────────────────────
# Session State Init
# ─────────────────────────────────────────────
user_home = os.path.expanduser("~")

if "nav_path" not in st.session_state:
    st.session_state["nav_path"] = os.path.join(user_home, "Desktop")

# ─────────────────────────────────────────────
# Helper to set path
# ─────────────────────────────────────────────
def set_path(p):
    if os.path.isdir(p):
        st.session_state["nav_path"] = p

# ─────────────────────────────────────────────
# Layout
# ─────────────────────────────────────────────
col_left, col_right = st.columns([1, 2], gap="large")

with col_left:
    st.subheader("1️⃣ Select Folder")

    # ── Quick Access (4 buttons, each in own column) ──
    st.write("**Quick Access:**")
    qa1, qa2, qa3, qa4 = st.columns(4)

    with qa1:
        if st.button("🏠", key="qa_desktop", help="Desktop", use_container_width=True):
            set_path(os.path.join(user_home, "Desktop"))

    with qa2:
        if st.button("📄", key="qa_docs", help="Documents", use_container_width=True):
            set_path(os.path.join(user_home, "Documents"))

    with qa3:
        if st.button("⬇️", key="qa_dl", help="Downloads", use_container_width=True):
            set_path(os.path.join(user_home, "Downloads"))

    with qa4:
        if st.button("🖼️", key="qa_pic", help="Pictures", use_container_width=True):
            set_path(os.path.join(user_home, "Pictures"))

    # ── Navigation ──
    nav1, nav2 = st.columns(2)
    with nav1:
        if st.button("⬆️ Up", key="nav_up", use_container_width=True):
            parent = os.path.dirname(st.session_state["nav_path"])
            set_path(parent)
    with nav2:
        if st.button("🔄 Refresh", key="nav_refresh", use_container_width=True):
            pass  # rerun is automatic

    # ── Current Path Display (read-only, no conflict) ──
    current = st.session_state["nav_path"]
    if os.path.isdir(current):
        st.markdown(f'<div class="path-display">📂 {current}</div>', unsafe_allow_html=True)
    else:
        st.warning("⚠️ Invalid path.")
        current = os.path.join(user_home, "Desktop")
        st.session_state["nav_path"] = current

    # ── Manual Path Entry (uses a form to avoid conflict) ──
    with st.form(key="manual_path_form", clear_on_submit=False):
        manual = st.text_input("Or type path directly:", placeholder="e.g. C:\\Users\\reala\\Desktop")
        submitted = st.form_submit_button("➡️ Go")
        if submitted and manual:
            if os.path.isdir(manual):
                set_path(manual)
            else:
                st.error("Path does not exist.")

    # ── Subfolder Dropdown ──
    try:
        subdirs = sorted([
            d for d in os.listdir(current)
            if os.path.isdir(os.path.join(current, d))
            and not d.startswith(('.', '$'))
        ])

        if subdirs:
            def on_subfolder_select():
                sel = st.session_state["subfolder_dd"]
                if sel and not sel.startswith("—"):
                    set_path(os.path.join(current, sel))

            st.selectbox(
                "🗂️ Open Subfolder:",
                ["— Select —"] + subdirs,
                index=0,
                key="subfolder_dd",
                on_change=on_subfolder_select
            )
        else:
            st.caption("No subfolders found here.")

    except PermissionError:
        st.error("Access denied.")
    except Exception as e:
        st.error(f"Error: {e}")

    # ── Operations ──
    folder_path = st.session_state["nav_path"]
    st.divider()
    st.subheader("2️⃣ Operations")

    if os.path.isdir(folder_path):
        st.success(f"📌 **Selected:** `{os.path.basename(folder_path) or folder_path}`")
        scan_clicked = st.button("🔍 Scan (Preview)", type="primary", use_container_width=True, key="scan_btn")
        st.write("")
        organize_clicked = st.button("🚀 Organize Files", use_container_width=True, key="org_btn")
    else:
        st.info("Select a valid folder above to begin.")
        scan_clicked = False
        organize_clicked = False

# ─────────────────────────────────────────────
# Right: Dashboard
# ─────────────────────────────────────────────
with col_right:
    st.subheader("3️⃣ Live Dashboard")

    if not model_loaded:
        st.error("❌ AI Model not loaded. Cannot process files.")
        st.stop()

    folder_path = st.session_state["nav_path"]

    if not os.path.isdir(folder_path):
        st.info("👈 Select a folder on the left to see results here.")

    elif scan_clicked:
        with st.spinner(f"Scanning `{os.path.basename(folder_path)}`..."):
            res = organize_folder(folder_path, confidence_threshold, dry_run=True)

        if res['status'] == 'success':
            st.success(f"✅ Scan Complete — **{os.path.basename(folder_path)}**")
            c1, c2, c3 = st.columns(3)
            c1.metric("🖼️ Files Found", res['stats']['scanned'])
            c2.metric("✅ Matched", res['stats']['moved'])
            c3.metric("⏭️ Skipped", res['stats']['skipped'])
            if res.get('details'):
                st.write("##### 📊 Projected Category Distribution")
                st.bar_chart(res['details'])
            else:
                st.info("No matching images found in this folder.")
        else:
            st.error(f"❌ {res['message']}")

    elif organize_clicked:
        with st.spinner("🚀 Organizing files..."):
            res = organize_folder(folder_path, confidence_threshold, dry_run=False)

        if res['status'] == 'success':
            st.balloons()
            st.success("🎉 Organization Complete!")
            c1, c2, c3 = st.columns(3)
            c1.metric("📂 Scanned", res['stats']['scanned'])
            c2.metric("📦 Moved", res['stats']['moved'])
            c3.metric("⚠️ Errors", res['stats']['errors'])
            if res.get('history'):
                st.write("##### 📝 Activity Log")
                st.dataframe(res['history'], use_container_width=True)
        else:
            st.error(f"❌ {res['message']}")

    else:
        st.info("👈 Use **Scan** to preview changes, or **Organize** to sort files.")
