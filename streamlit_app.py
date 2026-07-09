import streamlit as st
import requests
import os

# Set page configuration
st.set_page_config(
    page_title="Cloudflare Notes Vault",
    page_icon="📝",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom premium CSS styling injection
st.markdown("""
<style>
    /* Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;700&display=swap');
    
    /* Global Styles */
    html, body, [class*="css"] {
        font-family: 'Outfit', sans-serif;
    }
    
    /* Main container background */
    .stApp {
        background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 50%, #020617 100%);
        color: #f8fafc;
    }
    
    /* Title Gradient styling */
    .main-title {
        font-size: 3rem;
        font-weight: 700;
        background: linear-gradient(to right, #38bdf8, #818cf8, #c084fc);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 2rem;
        letter-spacing: -0.025em;
    }
    
    /* Subtitle styling */
    .sub-title {
        font-size: 1.25rem;
        color: #94a3b8;
        text-align: center;
        margin-top: -1.5rem;
        margin-bottom: 3rem;
    }
    
    /* Card layout for notes */
    .note-card {
        background: rgba(30, 41, 59, 0.45);
        backdrop-filter: blur(16px);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 16px;
        padding: 1.5rem;
        margin-bottom: 1.5rem;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        box-shadow: 0 4px 30px rgba(0, 0, 0, 0.2);
    }
    
    .note-card:hover {
        transform: translateY(-4px);
        border-color: rgba(129, 140, 248, 0.4);
        box-shadow: 0 10px 40px rgba(129, 140, 248, 0.15);
    }
    
    .note-title {
        font-size: 1.5rem;
        font-weight: 600;
        color: #f1f5f9;
        margin-bottom: 0.5rem;
        border-bottom: 1px solid rgba(255, 255, 255, 0.05);
        padding-bottom: 0.5rem;
    }
    
    .note-content {
        font-size: 1.05rem;
        color: #cbd5e1;
        line-height: 1.6;
        white-space: pre-wrap;
        margin-bottom: 1rem;
    }
    
    .note-meta {
        font-size: 0.85rem;
        color: #64748b;
        margin-top: 0.5rem;
    }
    
    /* Media elements in card */
    .media-container {
        border-radius: 12px;
        overflow: hidden;
        border: 1px solid rgba(255, 255, 255, 0.05);
        margin: 1rem 0;
    }
    
    /* Sidebar Styling */
    .css-163toqd, .stSidebar {
        background-color: #0b0f19 !important;
        border-right: 1px solid rgba(255, 255, 255, 0.05);
    }
    
    /* Form input styling overrides */
    div[data-baseweb="input"], div[data-baseweb="textarea"] {
        background-color: rgba(15, 23, 42, 0.6) !important;
        border: 1px solid rgba(255, 255, 255, 0.1) !important;
        border-radius: 8px !important;
        color: #f8fafc !important;
    }
    
    /* Submit button custom styling */
    .stButton>button {
        background: linear-gradient(135deg, #6366f1 0%, #4f46e5 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 8px !important;
        font-weight: 600 !important;
        padding: 0.5rem 1.5rem !important;
        transition: all 0.2s ease-in-out !important;
        box-shadow: 0 4px 12px rgba(99, 102, 241, 0.3) !important;
        width: 100% !important;
    }
    
    .stButton>button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 6px 18px rgba(99, 102, 241, 0.5) !important;
        background: linear-gradient(135deg, #818cf8 0%, #6366f1 100%) !important;
    }
    
    /* Delete button custom styling */
    .delete-btn button {
        background: rgba(239, 68, 68, 0.15) !important;
        color: #ef4444 !important;
        border: 1px solid rgba(239, 68, 68, 0.3) !important;
        border-radius: 8px !important;
        padding: 0.25rem 0.75rem !important;
        font-size: 0.85rem !important;
        width: auto !important;
    }
    
    .delete-btn button:hover {
        background: rgba(239, 68, 68, 1) !important;
        color: white !important;
        border: none !important;
    }
</style>
""", unsafe_allow_html=True)

# App Title & Subtitle
st.markdown('<div class="main-title">Cloudflare Notes Vault</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-title">Save and secure your thoughts on the edge with Cloudflare Workers, D1 SQLite, and R2 Object Storage</div>', unsafe_allow_html=True)

# Sidebar Configuration
st.sidebar.markdown("### ⚙️ Settings")
backend_url = st.sidebar.text_input("FastAPI Backend URL", value="http://localhost:8787").rstrip("/")

st.sidebar.markdown("---")
st.sidebar.markdown("### 📊 Storage Info")
st.sidebar.info("• **Database**: Cloudflare D1 SQLite\\n• **Media Storage**: Cloudflare R2 Bucket (`deepanshu`) in APAC")

# Initialize session state for refreshing
if 'refresh' not in st.session_state:
    st.session_state.refresh = False

# Layout: Two columns (Left: Add Note Form, Right: Notes list)
col_form, col_notes = st.columns([1, 1.8], gap="large")

# Add Note Form
with col_form:
    st.markdown("### ✍️ Create a Note")
    
    with st.container():
        # Styled container box for form
        note_title = st.text_input("Note Title", placeholder="Enter note title...")
        note_content = st.text_area("Note Content", placeholder="Write down your thoughts...", height=200)
        uploaded_file = st.file_uploader("Upload Media (Picture/Video)", type=["png", "jpg", "jpeg", "gif", "mp4", "mov", "avi", "webm"])
        
        submit_btn = st.button("Save Note to Cloudflare D1 & R2")
        
        if submit_btn:
            if not note_title or not note_content:
                st.error("⚠️ Note Title and Note Content are required!")
            else:
                with st.spinner("Saving note to the edge..."):
                    media_url = None
                    media_type = None
                    
                    # 1. Handle File Upload to R2 via API if exists
                    if uploaded_file is not None:
                        files = {"file": (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)}
                        try:
                            upload_res = requests.post(f"{backend_url}/upload", files=files)
                            if upload_res.status_code == 200:
                                upload_data = upload_res.json()
                                media_url = upload_data.get("filename")
                                media_type = upload_data.get("media_type")
                            else:
                                st.error(f"❌ Failed to upload media: {upload_res.text}")
                        except Exception as e:
                            st.error(f"❌ Connection error during media upload: {str(e)}")
                            
                    # 2. Save Note to D1 database
                    note_payload = {
                        "title": note_title,
                        "content": note_content,
                        "media_url": media_url,
                        "media_type": media_type
                    }
                    try:
                        note_res = requests.post(f"{backend_url}/notes", json=note_payload)
                        if note_res.status_code == 200:
                            st.success("🎉 Note saved successfully!")
                            st.session_state.refresh = not st.session_state.refresh
                            # Clear input values by triggering a rerun
                            st.rerun()
                        else:
                            st.error(f"❌ Failed to save note: {note_res.text}")
                    except Exception as e:
                        st.error(f"❌ Connection error during saving note: {str(e)}")

# Notes Feed
with col_notes:
    st.markdown("### 📁 Saved Notes")
    
    # Fetch notes from backend
    try:
        res = requests.get(f"{backend_url}/notes")
        if res.status_code == 200:
            notes = res.json()
            
            if not notes:
                st.info("💡 No notes saved yet. Create a note on the left to get started!")
            
            for idx, note in enumerate(notes):
                # Unique card container
                st.markdown(f"""
                <div class="note-card">
                    <div class="note-title">{note['title']}</div>
                    <div class="note-content">{note['content']}</div>
                    <div class="note-meta">🕒 Saved: {note['created_at']}</div>
                </div>
                """, unsafe_allow_html=True)
                
                # Check for media attachment
                if note.get("media_url"):
                    file_url = f"{backend_url}/files/{note['media_url']}"
                    
                    st.markdown('<div style="margin-top:-0.5rem; margin-bottom:1.5rem; padding-left:1.5rem;">', unsafe_allow_html=True)
                    if note["media_type"] == "image":
                        st.image(file_url, use_column_width=False, width=450)
                    elif note["media_type"] == "video":
                        st.video(file_url)
                    st.markdown('</div>', unsafe_allow_html=True)
                
                # Align delete button under the card
                col_del, _ = st.columns([1, 4])
                with col_del:
                    st.markdown('<div class="delete-btn">', unsafe_allow_html=True)
                    if st.button(f"🗑️ Delete", key=f"del_{note['id']}_{idx}"):
                        with st.spinner("Deleting..."):
                            try:
                                del_res = requests.delete(f"{backend_url}/notes/{note['id']}")
                                if del_res.status_code == 200:
                                    st.success("Note deleted!")
                                    st.session_state.refresh = not st.session_state.refresh
                                    st.rerun()
                                else:
                                    st.error("Failed to delete note.")
                            except Exception as e:
                                st.error(f"Connection error: {str(e)}")
                    st.markdown('</div>', unsafe_allow_html=True)
                
                st.markdown("<hr style='border:0; height:1px; background:rgba(255,255,255,0.05); margin-bottom:1.5rem;'/>", unsafe_allow_html=True)
        else:
            st.error(f"❌ Backend returned error code {res.status_code}")
    except Exception as e:
        st.warning(f"⏳ Waiting for backend to connect at {backend_url}...")
