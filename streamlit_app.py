import streamlit as st
import requests
import pandas as pd
import time
from datetime import datetime

# Configuration
API_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="ExamPrep Bot",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Styling
st.markdown("""
<style>
    .main {
        background-color: #f5f7f9;
    }
    .stButton>button {
        width: 100%;
        border-radius: 5px;
        height: 3em;
        background-color: #4CAF50;
        color: white;
    }
    .stTextInput>div>div>input {
        border-radius: 5px;
    }
</style>
""", unsafe_allow_html=True)

# Session State Initialization
if "token" not in st.session_state:
    st.session_state.token = None
if "user" not in st.session_state:
    st.session_state.user = None
if "cache_key" not in st.session_state:
    st.session_state.cache_key = 0

def refresh_data():
    st.session_state.cache_key += 1
    # Selective clearing or relying on cache_key is better
    fetch_books.clear()
    fetch_chapters.clear()
    fetch_stats.clear()
    fetch_history.clear()

def login(email, password):
    try:
        response = requests.post(f"{API_URL}/auth/login", json={"email": email, "password": password})
        if response.status_code == 200:
            st.session_state.token = response.json()["access_token"]
            user_response = requests.get(f"{API_URL}/auth/me", headers={"Authorization": f"Bearer {st.session_state.token}"})
            st.session_state.user = user_response.json()
            st.success("Logged in successfully!")
            st.rerun()
        else:
            st.error("Invalid credentials")
    except Exception as e:
        st.error(f"Error connecting to backend: {e}")

def register(email, full_name, password):
    try:
        response = requests.post(f"{API_URL}/auth/register", json={
            "email": email,
            "full_name": full_name,
            "password": password
        })
        if response.status_code == 201:
            st.success("Registration successful! Please login.")
        else:
            st.error(f"Registration failed: {response.text}")
    except Exception as e:
        st.error(f"Error: {e}")

def check_session(response):
    if response.status_code == 401:
        st.error("Session expired or invalid. Redirecting to login...")
        st.session_state.token = None
        st.session_state.user = None
        # Use a flag to avoid multiple reruns in the same cycle
        st.session_state.rerun_queued = True
        return False
    return True

@st.cache_data(ttl=600)
def fetch_books(token, cache_key):
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.get(f"{API_URL}/books/", headers=headers)
    if not check_session(resp): return []
    return resp.json() if resp.status_code == 200 else []

@st.cache_data(ttl=600)
def fetch_chapters(token, book_id, cache_key):
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.get(f"{API_URL}/books/{book_id}/chapters", headers=headers)
    if not check_session(resp): return []
    return resp.json() if resp.status_code == 200 else []

@st.cache_data(ttl=300)
def fetch_stats(token, cache_key):
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.get(f"{API_URL}/mcqs/stats", headers=headers)
    if not check_session(resp): return None
    return resp.json() if resp.status_code == 200 else None

@st.cache_data(ttl=300)
def fetch_history(token, cache_key):
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.get(f"{API_URL}/mcqs/history", headers=headers)
    if not check_session(resp): return []
    return resp.json() if resp.status_code == 200 else []

# Sidebar Navigation
with st.sidebar:
    st.title("🎓 ExamPrep Bot")
    if st.session_state.token and st.session_state.user and isinstance(st.session_state.user, dict):
        user_name = st.session_state.user.get('full_name', 'User')
        st.write(f"Logged in as: **{user_name}**")
        st.divider()
        menu = st.radio("Menu", [" Upload Books", "📖 Study Room"])
        if st.button("Sign Out"):
            st.session_state.token = None
            st.session_state.user = None
            if "quiz_mcqs" in st.session_state:
                del st.session_state.quiz_mcqs
            st.rerun()
    else:
        st.write("Welcome! Please sign in to start your preparation.")

# Main Content
if not st.session_state.token:
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        tab1, tab2 = st.tabs(["Sign In", "Create Account"])
        with tab1:
            with st.form("login_form"):
                email = st.text_input("Email")
                password = st.text_input("Password", type="password")
                if st.form_submit_button("Sign In"):
                    login(email, password)
        with tab2:
            with st.form("register_form"):
                reg_full_name = st.text_input("Full Name")
                reg_email = st.text_input("Email Address")
                reg_password = st.text_input("Password", type="password")
                if st.form_submit_button("Create Account"):
                    register(reg_email, reg_full_name, reg_password)
else:
    # Check if a rerun was queued by a fetcher during background data retrieval
    if "rerun_queued" in st.session_state and st.session_state.rerun_queued:
        st.session_state.rerun_queued = False
        st.rerun()

    headers = {"Authorization": f"Bearer {st.session_state.token}"}
    
    if " Upload Books" in menu:
        st.title("📚 Manage Your Library")
        with st.expander("Upload New PDF", expanded=True):
            with st.form("upload_form"):
                uploaded_file = st.file_uploader("Select PDF file", type="pdf")
                if st.form_submit_button("Upload and Process"):
                    if not uploaded_file:
                        st.warning("Please select a file.")
                    else:
                        # Heartbeat / Session Check
                        try:
                            test_resp = requests.get(f"{API_URL}/auth/me", headers=headers, timeout=5)
                            if test_resp.status_code == 401:
                                st.error("Session expired. Redirecting to login...")
                                st.session_state.token = None
                                st.session_state.user = None
                                time.sleep(2)
                                st.rerun()
                            elif test_resp.status_code != 200:
                                st.error(f"Server error (Status {test_resp.status_code}). Please try again later.")
                                st.stop()
                        except requests.exceptions.ConnectionError:
                            st.error("Cannot connect to server. Is the backend running? (Try: uvicorn app.main:app)")
                            st.stop()
                        except Exception as conn_err:
                            st.error(f"Unexpected connection error: {conn_err}")
                            st.stop()
                            
                        with st.spinner("Uploading and analyzing PDF... (Large files may take a moment)"):
                            try:
                                files = {"file": (uploaded_file.name, uploaded_file.getvalue(), "application/pdf")}
                                # Increased timeout for large file transfer
                                response = requests.post(f"{API_URL}/books/upload", files=files, headers=headers, timeout=300)
                                if response.status_code == 201:
                                    st.success(f"Successfully started processing '{uploaded_file.name}'! You can find it in the Study Room shortly.")
                                    refresh_data()
                                    time.sleep(2)
                                    st.rerun()
                                elif response.status_code == 401:
                                    st.error("Session expired or invalid (Server rejected token). Resetting login...")
                                    st.session_state.token = None
                                    st.session_state.user = None
                                    time.sleep(2)
                                    st.rerun()
                                else:
                                    st.error(f"Upload failed (Status {response.status_code}): {response.text}")
                            except requests.exceptions.ConnectionError:
                                st.error("Connection lost! The server might have restarted. Please try again in 10 seconds.")
                            except Exception as e:
                                st.error(f"Unexpected error during upload: {e}")

    elif "📖 Study Room" in menu:
        st.title("📑 Study Room")
        books = fetch_books(st.session_state.token, st.session_state.cache_key)
        if not books:
            st.info("Your library is empty. Go to 'Upload Books' to add study materials.")
        else:
            book_titles = {b['id']: b['title'] for b in books}
            selected_book_id = st.selectbox("Choose a Book", options=list(book_titles.keys()), format_func=lambda x: book_titles[x])
            
            # Fetch chapters for selected book
            chapters = fetch_chapters(st.session_state.token, selected_book_id, st.session_state.cache_key)
            if chapters:
                chapter_titles = {c['id']: f"Chapter {c['chapter_number']}: {c['title']}" for c in chapters}
                selected_chapter_id = st.selectbox("Select Chapter", options=list(chapter_titles.keys()), format_func=lambda x: chapter_titles[x])
                    
                st.divider()
                
                tab_sum, tab_mcq = st.tabs(["📝 Summary", "✍️ Practice Quiz"])
                
                with tab_sum:
                    lang_summary = st.radio("Summary Language", ["English", "Hindi"], horizontal=True)
                    if st.button("Generate AI Summary"):
                        with st.spinner(f"Synthesizing chapter content in {lang_summary}..."):
                            resp = requests.post(f"{API_URL}/summaries/generate", json={
                                "chapter_id": selected_chapter_id,
                                "language": lang_summary.lower()
                            }, headers=headers)
                            if resp.status_code == 201:
                                st.markdown(resp.json()['content'])
                            else:
                                st.error("Could not generate summary.")

                with tab_mcq:
                    if "quiz_mcqs" not in st.session_state:
                        lang_mcq = st.radio("Quiz Language", ["English", "Hindi"], horizontal=True)
                        mcq_count = st.slider("Number of Questions", 10, 20, 10)
                        if st.button("Start Practice Session"):
                            with st.spinner(f"Crafting {mcq_count} MCQs in {lang_mcq}..."):
                                resp = requests.post(f"{API_URL}/mcqs/generate", json={
                                    "chapter_id": selected_chapter_id, 
                                    "count": mcq_count,
                                    "language": lang_mcq.lower()
                                }, headers=headers)
                                if resp.status_code == 201:
                                    st.session_state.quiz_mcqs = resp.json()
                                    st.session_state.quiz_idx = 0
                                    st.session_state.quiz_results = []
                                    st.session_state.last_result = None
                                    st.rerun()
                    
                    if "quiz_mcqs" in st.session_state and st.session_state.quiz_mcqs:
                        idx = st.session_state.quiz_idx
                        if idx < len(st.session_state.quiz_mcqs):
                            mcq = st.session_state.quiz_mcqs[idx]
                            st.write(f"**Question {idx+1}:** {mcq['question']}")
                            
                            # Show options
                            choice = st.radio("Choose an answer:", mcq['options'], key=f"q_{mcq['id']}_{idx}")
                            
                            # Show previous result if any
                            if "last_result" in st.session_state and st.session_state.last_result:
                                res = st.session_state.last_result
                                if res['is_correct']:
                                    st.success("🎉 Correct!")
                                else:
                                    st.error(f"❌ Incorrect. Correct answer: {res['correct_answer']}")
                                if res.get('explanation'):
                                    st.info(f"**Explanation:** {res['explanation']}")
                                
                                if st.button("Next Question ➡️"):
                                    st.session_state.quiz_idx += 1
                                    st.session_state.last_result = None
                                    st.rerun()
                            else:
                                if st.button("Submit Choice", type="primary"):
                                    selected_index = mcq['options'].index(choice)
                                    selected_letter = chr(65 + selected_index)
                                    
                                    attempt_resp = requests.post(f"{API_URL}/mcqs/attempt", json={
                                        "mcq_id": mcq['id'],
                                        "selected_answer": selected_letter
                                    }, headers=headers)
                                    
                                    if attempt_resp.status_code == 201:
                                        result = attempt_resp.json()
                                        st.session_state.last_result = {
                                            "is_correct": result['is_correct'],
                                            "correct_answer": mcq['correct_answer'],
                                            "explanation": mcq['explanation']
                                        }
                                        # Track results for the final summary
                                        st.session_state.quiz_results.append({
                                            "question": mcq['question'],
                                            "is_correct": result['is_correct'],
                                            "user_choice": choice,
                                            "correct_answer_text": mcq['options'][ord(mcq['correct_answer']) - 65],
                                            "explanation": mcq['explanation']
                                        })
                                        st.rerun()
                        else:
                            st.balloons()
                            st.header("🏁 Quiz Results")
                            correct_count = sum(1 for r in st.session_state.quiz_results if r['is_correct'])
                            total_count = len(st.session_state.quiz_results)
                            st.metric("Your Score", f"{correct_count} / {total_count}", f"{int((correct_count/total_count)*100)}%")
                            
                            mistakes = [r for r in st.session_state.quiz_results if not r['is_correct']]
                            if mistakes:
                                with st.expander("📝 Review Your Mistakes", expanded=True):
                                    for i, m in enumerate(mistakes):
                                        st.markdown(f"**{i+1}. {m['question']}**")
                                        st.markdown(f"- ❌ Your Answer: {m['user_choice']}")
                                        st.markdown(f"- ✅ Correct Answer: {m['correct_answer_text']}")
                                        if m.get('explanation'):
                                            st.info(f"*Why?* {m['explanation']}")
                                        st.divider()
                            else:
                                st.success("Perfect score! You're ready for the exam! 🌟")

                            if st.button("Start New Quiz"):
                                del st.session_state.quiz_mcqs
                                if "last_result" in st.session_state:
                                    del st.session_state.last_result
                                if "quiz_results" in st.session_state:
                                    del st.session_state.quiz_results
                                st.rerun()
            else:
                st.info("📖 Still reading your book... (AI is detecting chapters and creating index). Please refresh in a minute.")
                if st.button("🔄 Check for Chapters Now"):
                    refresh_data()
                    st.rerun()

    else:
        # Avoid getting stuck if an invalid menu item is selected or a stale refresh happens
        st.session_state.token = None 
        st.rerun()
