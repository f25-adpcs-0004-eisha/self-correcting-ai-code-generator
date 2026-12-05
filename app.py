import os
import streamlit as st
from dotenv import load_dotenv
from generator import generate_initial_code, refine_code
from verifier import run_verification_pipeline

# Load API key securely from local .env or Streamlit Cloud Secrets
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

# Initialize Session State for Execution History
if "history" not in st.session_state:
    st.session_state.history = []

# --- SIDEBAR CONFIGURATION ---
with st.sidebar:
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
    "📊 Execution History",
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
            final_output = ""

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
                    final_output = exec_output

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

            # Save run to session history
            st.session_state.history.append({
                "prompt": user_prompt[:60] + ("..." if len(user_prompt) > 60 else ""),
                "status": final_status,
                "iterations": attempts_used,
                "code": current_code
            })

# ==========================================
# TAB 2: EXECUTION HISTORY
# ==========================================
with tab2:
    st.subheader("📊 Session Verification Metrics")
    if not st.session_state.history:
        st.info("No code generation runs yet. Run a prompt in the first tab to see metrics here!")
    else:
        total_runs = len(st.session_state.history)
        verified_runs = sum(1 for item in st.session_state.history if item["status"] == "Verified & Secure")
        avg_iters = round(sum(item["iterations"] for item in st.session_state.history) / total_runs, 2)

        m1, m2, m3 = st.columns(3)
        m1.metric("Total Prompts Run", total_runs)
        m2.metric("Verified & Secure", verified_runs)
        m3.metric("Avg. Iterations to Fix", avg_iters)

        st.divider()
        for idx, record in enumerate(reversed(st.session_state.history), 1):
            with st.expander(f"Run #{total_runs - idx + 1} | {record['status']} ({record['iterations']} iteration(s)) — {record['prompt']}"):
                st.code(record["code"], language="python")

# ==========================================
# TAB 3: SYSTEM ARCHITECTURE
# ==========================================
with tab3:
    st.subheader("🏗️ Closed-Loop Self-Correcting System Architecture")
    st.markdown(
        """
        This system replaces single-pass LLM code generation with an automated **Generate → Verify → Refine** engineering pipeline:

        1. **Transformer Synthesis Engine (`generator.py`):** Uses Google Gemini (`gemini-3.5-flash-lite`) to translate natural language requirements into Python source code and iteratively repair defects using diagnostic feedback.
        2. **Static Syntax Verification (`verifier.py` - AST):** Parses code using Python's built-in `ast` module to catch syntax and structural errors before execution.
        3. **Static Security Analysis (`verifier.py` - Bandit):** Scans the AST for OWASP/CWE vulnerabilities such as Command Injection (`B605`), hardcoded credentials (`B105`), and unsafe `eval()` calls (`B307`).
        4. **Isolated Sandbox Execution (`verifier.py` - Subprocess):** Executes verified code in a timeout-protected subprocess to detect runtime exceptions (`ZeroDivisionError`, `TypeError`, etc.).
        5. **Iterative Feedback Controller (`app.py`):** Captures compiler, security, and runtime error traces and feeds them back to the LLM until all gates pass.
        """
    )
