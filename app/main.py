import streamlit as st
import os
import sys
from dotenv import load_dotenv

# Setup paths
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.append(BASE_DIR)

load_dotenv(os.path.join(BASE_DIR, ".env"))
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD")

# Import our modules
from db.database import init_db
from core.services import DocumentService
from core.analytics import AnalyticsService

# Session State (remember user actions)
if "selected_doc" not in st.session_state:
    st.session_state.selected_doc = None
if "current_page" not in st.session_state:
    st.session_state.current_page = 0
if "search_results" not in st.session_state:
    st.session_state.search_results = []
if "reader_mode" not in st.session_state:
    st.session_state.reader_mode = False
if "show_reset" not in st.session_state:
    st.session_state.show_reset = False

# Initialize
init_db()
service = DocumentService()
analytics = AnalyticsService()

st.set_page_config(page_title="DocManager", layout="wide")
st.title("🗂️ Smart PDF Document Manager")
st.divider()

# ====================== ADMIN CONTROLS ======================
st.subheader("⚙️ Admin Controls")
if st.button("🧹 Clean Database"):
    st.session_state.show_reset = True

if st.session_state.show_reset:
    password_input = st.text_input("Enter Admin Password", type="password")
    if st.button("Confirm Reset"):
        if password_input == ADMIN_PASSWORD:
            import shutil
            
            # Delete database
            db_file = os.path.join("data", "documents.db")
            if os.path.exists(db_file):
                os.remove(db_file)
            
            # Delete storage folders
            shutil.rmtree("storage/pdfs", ignore_errors=True)
            shutil.rmtree("storage/thumbnails", ignore_errors=True)
            
            os.makedirs("storage/pdfs", exist_ok=True)
            os.makedirs("storage/thumbnails", exist_ok=True)
            
            st.success("✅ System reset successfully. Restart the app.")
            st.session_state.show_reset = False
            st.rerun()
        else:
            st.error("❌ Incorrect password")
            st.session_state.show_reset = False
            st.rerun()

# ====================== TABS ======================
tabs = st.tabs(["Upload", "Search & View", "Analytics"])

# ====================== UPLOAD TAB ======================
with tabs[0]:
    st.header("Upload PDF")
    uploaded_file = st.file_uploader("Choose a PDF file", type=["pdf"])
    tags = st.text_input("Tags (comma separated)", placeholder="math, lecture, notes")
    description = st.text_area("Description")
    lecture_date = st.date_input("Lecture Date (optional)", value=None)

    if st.button("Upload Document"):
        if uploaded_file:
            analytics.record_app_visit("upload_click")
            service.upload_document(uploaded_file, tags, description, lecture_date)
            st.success(f"✅ {uploaded_file.name} uploaded successfully!")
            st.rerun()
        else:
            st.error("Please upload a PDF file")

# ====================== SEARCH & VIEW TAB ======================
with tabs[1]:
    st.header("Search & View Documents")

    col1, col2 = st.columns(2)
    with col1:
        search_tag = st.text_input("Search by Tag")
    with col2:
        search_date = st.date_input("Search by Lecture Date", value=None)

    if st.button("Search"):
        analytics.record_app_visit("search_click")
        st.session_state.search_results = service.search_documents(
            tag=search_tag if search_tag else None,
            date=str(search_date) if search_date else None
        )

    results = st.session_state.search_results

    if results and not st.session_state.reader_mode:
        st.subheader(f"Found {len(results)} document(s)")
        for doc in results:
            col1, col2 = st.columns([1, 4])
            with col1:
                if doc.thumbnail_path and os.path.exists(doc.thumbnail_path):
                    st.image(doc.thumbnail_path, width=120)
            with col2:
                st.write(f"**{doc.name}**")
                st.write(f"**Tags:** {doc.tags}")
                st.write(f"**Description:** {doc.description}")
                st.write(f"**Lecture Date:** {doc.lecture_date}")
                st.write(f"**Total Pages:** {doc.total_pages}")

                if st.button("📖 Open Reader", key=f"open_{doc.id}"):
                    analytics.record_app_visit("open_document")
                    st.session_state.selected_doc = doc
                    st.session_state.current_page = 0
                    st.session_state.reader_mode = True
                    st.rerun()

    # Reader Mode
    if st.session_state.reader_mode and st.session_state.selected_doc:
        doc = st.session_state.selected_doc
        st.subheader(f"📖 Reading: {doc.name}")

        folder_name = os.path.basename(doc.path).replace(".pdf", "")
        image_dir = os.path.join("storage", "pdfs", folder_name)

        if os.path.exists(image_dir):
            images = sorted([f for f in os.listdir(image_dir) if f.endswith(".png")])
            total_pages = doc.total_pages
            current_page = st.session_state.current_page

            col1, col2, col3 = st.columns([1, 2, 1])
            with col1:
                if st.button("⬅ Previous") and current_page > 0:
                    st.session_state.current_page -= 1
                    st.rerun()
            with col3:
                if st.button("Next ➡") and current_page < total_pages - 1:
                    st.session_state.current_page += 1
                    st.rerun()

            img_path = os.path.join(image_dir, images[current_page])
            st.image(img_path, use_column_width=True)

            analytics.record_page_visit(doc.id, current_page)

            unique_pages = analytics.get_unique_pages_viewed(doc.id)
            progress = (unique_pages / total_pages) * 100 if total_pages else 0
            st.progress(progress / 100)
            st.write(f"**Progress:** {progress:.1f}% ({unique_pages}/{total_pages} pages)")

        if st.button("Close Reader"):
            st.session_state.reader_mode = False
            st.rerun()

# ====================== ANALYTICS TAB ======================
with tabs[2]:
    st.header("Analytics Dashboard")

    if st.button("Reset Analytics"):
        analytics.reset_analytics()
        st.success("Analytics reset")
        st.rerun()

    st.subheader("App Usage")
    app_data = analytics.get_app_visits()
    import pandas as pd
    df = pd.DataFrame(app_data, columns=["Event", "Count"])
    if not df.empty:
        st.bar_chart(df.set_index("Event"))
    else:
        st.info("No activity yet.")

    st.subheader("Document Reading Progress")
    docs = service.get_all_documents()
    data = []
    for doc in docs:
        unique = analytics.get_unique_pages_viewed(doc.id)
        progress = (unique / doc.total_pages) * 100 if doc.total_pages else 0
        data.append({
            "Document": doc.name,
            "Pages Read": unique,
            "Total Pages": doc.total_pages,
            "Progress (%)": round(progress, 1)
        })

    if data:
        st.dataframe(pd.DataFrame(data))
    else:
        st.info("No documents yet.")