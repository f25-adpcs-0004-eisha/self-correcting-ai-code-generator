import os
import streamlit as st
from dotenv import load_dotenv
from generator import generate_initial_code, refine_code
from verifier import run_verification_pipeline
from database import (
    init_db,
    register_user,
    authenticate_user,
    save_user_history,
    get_user_history,
    clear_user_history
)

# Initialize database & load API key
init_db()
load_dotenv()
secret_api_key = os.getenv("GEMINI_API_KEY", "")
if not secret_api_key:
    try:
        secret_api_key = st.secrets.get("GEMINI_API_KEY", "")
    except Exception:
        secret_api_key = ""

st.set_page_config(
    page_title="Self-Correcting AI Code Generator",
    page_icon="🛡️",
    layout="wide"
)

# Initialize Session States
if "user" not in st.session_state:
    st.session_state.user = None
if "show_google_box" not in st.session_state:
    st.session_state.show_google_box = False

# ==========================================
# AUTHENTICATION SCREEN (SIGN IN / GOOGLE / SIGN UP)
# ==========================================
if st.session_state.user is None:
    st.markdown("<br>", unsafe_allow_html=True)
    col_left, col_center, col_right = st.columns([1, 1.4, 1])

    with col_center:
        st.title("🛡️ Self-Correcting AI Code Generator")
        st.caption("Sign in to access the AI Code Studio & your saved generation history.")

        # Continue with Google Button
        if st.button("🔵 Continue with Google", use_container_width=True):
            st.session_state.show_google_box = not st.session_state.show_google_box

        if st.session_state.show_google_box:
            with st.form("google_signin_form"):
                st.markdown("##### Sign in with your Google Account")
                g_name = st.text_input("Google Display Name", placeholder="Enter your name")
                g_email = st.text_input("Google Email (@gmail.com)", placeholder="yourname@gmail.com")
                g_submit = st.form_submit_button("Continue to App →", type="primary", use_container_width=True)

                if g_submit:
                    clean_email = g_email.strip().lower()
                    if not g_name.strip() or "@" not in clean_email:
                        st.error("Please enter your name and a valid Gmail address.")
                    else:
                        # Auto-register in database if first time signing in with Google
                        register_user(g_name.strip(), clean_email, "google_oauth_user_2026")
                        st.session_state.user = {"name": g_name.strip(), "email": clean_email}
                        st.session_state.show_google_box = False
                        st.rerun()

        st.markdown("<div style='text-align: center; color: gray; margin: 8px 0;'>— OR —</div>", unsafe_allow_html=True)

        auth_tab1, auth_tab2 = st.tabs(["🔑 Sign In with Email", "📝 Create Account (Sign Up)"])

        with auth_tab1:
            with st.form("signin_form"):
                login_email = st.text_input("Email Address", placeholder="e.g., user@gmail.com")
                login_password = st.text_input("Password", type="password", placeholder="Enter your password")
                submit_login = st.form_submit_button("Sign In", type="primary", use_container_width=True)

                if submit_login:
                    success, result = authenticate_user(login_email, login_password)
                    if success:
                        st.session_state.user = result
                        st.rerun()
                    else:
                        st.error(result)

            st.divider()
            if st.button("🚀 Continue as Guest (Quick Demo Mode)", use_container_width=True):
                st.session_state.user = {"name": "Guest Evaluator", "email": "guest@demo.local"}
                st.rerun()

        with auth_tab2:
            with st.form("signup_form"):
                reg_name = st.text_input("Full Name", placeholder="Enter your full name")
                reg_email = st.text_input("Email Address", placeholder="e.g., user@gmail.com")
                reg_password = st.text_input("Password (min 6 chars)", type="password", placeholder="Create a password")
                reg_confirm = st.text_input("Confirm Password", type="password", placeholder="Re-enter your password")
                submit_signup = st.form_submit_button("Create Account", type="primary", use_container_width=True)

                if submit_signup:
                    if reg_password != reg_confirm:
                        st.error("Passwords do not match.")
                    else:
                        success, msg = register_user(reg_name, reg_email, reg_password)
                        if success:
                            st.success(msg)
                        else:
                            st.error(msg)

        st.markdown("---")
        st.caption(
            "**Developed by:** Eisha Shahid (`f25-adpcs-0004`), Ramsha Naimat (`f25-adpcs-0012`), "
            "Minahil Bari (`f25-adpcs-0011`) | **Instructor:** Sir Awais Mughal"
        )
    st.stop()

# ==========================================
# LOGGED-IN APPLICATION DASHBOARD
# ==========================================
current_user = st.session_state.user

# --- SIDEBAR CONFIGURATION ---
with st.sidebar:
    st.markdown(f"### 👤 Welcome, {current_user['name']}")
    st.caption(f"📧 {current_user['email']}")
    if st.button("🚪 Sign Out", use_container_width=True):
        st.session_state.user = None
        st.rerun()

    st.divider()
    st.header("⚙️ System Configuration")

    if secret_api_key:
        api_key = secret_api_key
        st.success("🔒 Gemini API Key: Secured via Server Secrets")
    else:
        api_key = st.text_input(
            "Google Gemini API Key:",
            type="password",
            help="Enter your Gemini API key if not configured in server secrets."
        )

    max_retries = st.slider("Max Self-Correction Retries:", min_value=1, max_value=5, value=3)

    st.divider()
    st.header("🧪 Quick Demo Prompts")
    demo_choice = st.selectbox(
        "Load a test scenario:",
        [
            "Custom Prompt",
            "Security Vulnerability Test (Command Injection)",
            "Algorithm Test (Fibonacci & Prime Checker)",
            "Data Processing Test (Safe JSON Parser)"
        ]
    )

    st.divider()
    st.markdown("### 👥 Project Group")
    st.markdown(
        "- **Eisha Shahid** (`f25-adpcs-0004`)\n"
        "- **Ramsha Naimat** (`f25-adpcs-0012`)\n"
        "- **Minahil Bari** (`f25-adpcs-0011`)\n\n"
        "**Instructor:** Sir Awais Mughal"
    )

# Pre-fill prompt based on demo selection
demo_prompts = {
    "Custom Prompt": "",
    "Security Vulnerability Test (Command Injection)": (
        "Write a Python script that takes a filename variable 'test.txt' and "
        "runs a shell command using os.system('type ' + filename) without validation."
    ),
    "Algorithm Test (Fibonacci & Prime Checker)": (
        "Write a Python program that generates the first 10 Fibonacci numbers "
        "and checks which of them are prime numbers, printing the results clearly."
    ),
    "Data Processing Test (Safe JSON Parser)": (
        "Write a Python script that parses a JSON string containing student records "
        "(name and marks), calculates the average score, and handles invalid JSON safely."
    )
}

# --- MAIN HEADER ---
st.title("🛡️ Self-Correcting AI-Based Code Generator")
st.markdown(
    "Software Engineering Semester Project | "
    "**Transformer Synthesis + Automated AST & Bandit Security Feedback Loop**"
)

# --- TABS ---
tab1, tab2, tab3 = st.tabs([
    "🚀 Code Generator & Verifier",
    "📜 My Search & Code History",
    "🏗️ System Architecture"
])

# ==========================================
# TAB 1: MAIN GENERATOR & SELF-CORRECTION
# ==========================================
with tab1:
    user_prompt = st.text_area(
        "Enter Functional Requirement (Natural Language):",
        value=demo_prompts[demo_choice],
        height=110,
        placeholder="e.g., Write a Python function to calculate factorial and test it with n=5..."
    )

    if st.button("⚡ Generate, Verify & Self-Correct", type="primary"):
        if not api_key:
            st.error("Please configure or enter your Google Gemini API Key in the sidebar.")
        elif not user_prompt.strip():
            st.warning("Please enter a prompt first.")
        else:
            current_code = ""
            final_status = "Failed"
            attempts_used = 0

            for attempt in range(1, max_retries + 1):
                attempts_used = attempt
                st.subheader(f"🔄 Iteration #{attempt}")

                # Step 1: Code Generation / Refinement
                with st.spinner(f"Synthesizing code (Attempt {attempt}/{max_retries})..."):
                    if attempt == 1:
                        current_code = generate_initial_code(api_key, user_prompt)
                    else:
                        current_code = refine_code(api_key, user_prompt, current_code, feedback_log)

                st.code(current_code, language="python")

                # Step 2: Automated Verification Pipeline
                with st.spinner("Running AST Syntax Check, Bandit Security Scan & Sandbox Execution..."):
                    passed, feedback_log, exec_output = run_verification_pipeline(current_code)

                # Step 3: Feedback Evaluation
                if passed:
                    st.success(f"✅ Verification Passed on Iteration #{attempt}!")
                    final_status = "Verified & Secure"

                    col1, col2 = st.columns(2)
                    with col1:
                        st.markdown("### 🎉 Final Verified Code")
                        st.code(current_code, language="python")
                        st.download_button(
                            label="⬇️ Download Verified Python File",
                            data=current_code,
                            file_name="verified_code.py",
                            mime="text/x-python"
                        )
                    with col2:
                        st.markdown("### 🖥️ Sandbox Execution Output")
                        st.info(exec_output)
                    break
                else:
                    st.error(f"❌ Verification Failed on Iteration #{attempt}")
                    with st.expander("🔍 View Defect & Vulnerability Diagnostics", expanded=True):
                        st.text(feedback_log)
                    if attempt == max_retries:
                        st.warning("⚠️ Maximum self-correction retries reached without full resolution.")

            # Save run permanently into logged-in user's database history
            save_user_history(
                user_email=current_user["email"],
                prompt=user_prompt.strip(),
                status=final_status,
                iterations=attempts_used,
                final_code=current_code
            )

# ==========================================
# TAB 2: USER PERSONAL SEARCH HISTORY
# ==========================================
with tab2:
    user_records = get_user_history(current_user["email"])

    col_h1, col_h2 = st.columns([3, 1])
    with col_h1:
        st.subheader(f"📜 Search & Generation History ({current_user['name']})")
    with col_h2:
        if user_records and st.button("🗑️ Clear My History", use_container_width=True):
            clear_user_history(current_user["email"])
            st.rerun()

    if not user_records:
        st.info("Your history is empty. Generate your first code in the first tab—it will be saved automatically to your account!")
    else:
        total_runs = len(user_records)
        verified_runs = sum(1 for item in user_records if item["status"] == "Verified & Secure")
        avg_iters = round(sum(item["iterations"] for item in user_records) / total_runs, 2)

        m1, m2, m3 = st.columns(3)
        m1.metric("My Total Searches", total_runs)
        m2.metric("Verified & Secure", verified_runs)
        m3.metric("Avg. Iterations to Fix", avg_iters)

        st.divider()
        for idx, record in enumerate(user_records, 1):
            short_prompt = record["prompt"][:65] + ("..." if len(record["prompt"]) > 65 else "")
            with st.expander(f"🕒 {record['timestamp']} | {record['status']} ({record['iterations']} iter) — {short_prompt}"):
                st.markdown(f"**Full Prompt:** {record['prompt']}")
                st.code(record["code"], language="python")

# ==========================================
# TAB 3: SYSTEM ARCHITECTURE
# ==========================================
with tab3:
    st.subheader("🏗️ Closed-Loop Self-Correcting System Architecture")
    st.markdown(
        """
        This system replaces single-pass LLM code generation with an automated **Generate → Verify → Refine** engineering pipeline:

        1. **User Authentication & Persistence (`database.py`):** SQLite-backed user accounts with SHA-256 password hashing and per-user prompt/code history tracking.
        2. **Transformer Synthesis Engine (`generator.py`):** Uses Google Gemini (`gemini-3.5-flash-lite`) to translate natural language requirements into Python source code and iteratively repair defects.
        3. **Static Syntax Verification (`verifier.py` - AST):** Parses code using Python's built-in `ast` module to catch syntax errors before execution.
        4. **Static Security Analysis (`verifier.py` - Bandit):** Scans the AST for OWASP/CWE vulnerabilities such as Command Injection (`B605`), hardcoded credentials (`B105`), and unsafe `eval()` calls (`B307`).
        5. **Isolated Sandbox Execution (`verifier.py` - Subprocess):** Executes verified code in a timeout-protected subprocess to detect runtime exceptions.
        """
    )
