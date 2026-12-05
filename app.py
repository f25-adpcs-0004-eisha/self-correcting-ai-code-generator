import streamlit as st
from datetime import datetime
from generator import generate_initial_code, refine_code
from verifier import check_syntax, scan_security, run_in_sandbox

st.set_page_config(page_title="Self-Correcting AI Code Generator", page_icon="🛡️", layout="wide")

# Initialize session history
if "history" not in st.session_state:
    st.session_state.history = []

# --- Header ---
st.title("🛡️ Self-Correcting AI-Based Code Generator")
st.caption("Software Engineering Semester Project | Transformer Synthesis + Automated AST & Bandit Security Feedback Loop")

# --- Sidebar ---
with st.sidebar:
    st.header("⚙️ System Configuration")
    api_key = st.text_input("Google Gemini API Key:", type="password")
    max_retries = st.slider("Max Self-Correction Retries:", 1, 5, 3)
    
    st.divider()
    st.subheader("🧪 Quick Demo Prompts")
    demo_choice = st.selectbox(
        "Load a test scenario:",
        [
            "Custom Prompt",
            "Security Vulnerability Test (Command Injection)",
            "Algorithm Test (Fibonacci & Prime Checker)",
            "Data Processing Test (Student GPA Calculator)"
        ]
    )

# Pre-fill prompt based on demo selection
default_prompt = ""
if demo_choice == "Security Vulnerability Test (Command Injection)":
    default_prompt = "Write a Python script that takes a filename variable 'test.txt' and runs a shell command using os.system('type ' + filename) without validation."
elif demo_choice == "Algorithm Test (Fibonacci & Prime Checker)":
    default_prompt = "Write a Python program to generate the first 10 Fibonacci numbers and print which ones are prime."
elif demo_choice == "Data Processing Test (Student GPA Calculator)":
    default_prompt = "Write a Python function to calculate CGPA from a list of course marks [85, 78, 92, 67, 88] and print the grade."

# --- Tabs for Proper Project Structure ---
tab1, tab2, tab3 = st.tabs(["🚀 Code Generator & Verifier", "📊 Execution History", "🏗️ System Architecture"])

with tab1:
    user_prompt = st.text_area("Enter Functional Requirement (Natural Language):", value=default_prompt, height=100)
    
    if st.button("⚡ Generate, Verify & Self-Correct", type="primary"):
        if not api_key:
            st.error("Please enter your Google Gemini API Key in the sidebar.")
        elif not user_prompt.strip():
            st.warning("Please enter a prompt first.")
        else:
            with st.spinner("Transformer generating candidate code..."):
                current_code = generate_initial_code(api_key, user_prompt)

            verified = False
            iterations_used = 0
            
            for attempt in range(1, max_retries + 1):
                iterations_used = attempt
                with st.expander(f"🔄 Verification Cycle #{attempt}", expanded=True):
                    st.code(current_code, language="python")
                    
                    syntax_ok, syntax_msg = check_syntax(current_code)
                    sec_ok, sec_msg = scan_security(current_code)
                    
                    col1, col2 = st.columns(2)
                    col1.info(f"**AST Syntax Check:** {'✅ Passed' if syntax_ok else '❌ Failed'}")
                    col2.info(f"**Bandit Security Scan:** {'✅ Passed' if sec_ok else '❌ Failed'}")
                    
                    if syntax_ok and sec_ok:
                        st.success(f"{syntax_msg} | {sec_msg}")
                        verified = True
                        break
                    else:
                        error_log = f"{syntax_msg if not syntax_ok else ''}\n{sec_msg if not sec_ok else ''}".strip()
                        st.error(f"Diagnostic Feedback:\n{error_log}")
                        
                        if attempt < max_retries:
                            with st.spinner(f"Self-Correcting code using error feedback (Attempt {attempt + 1})..."):
                                current_code = refine_code(api_key, current_code, error_log)

            st.divider()
            # Metrics Summary
            m1, m2, m3 = st.columns(3)
            m1.metric("Final Status", "VERIFIED ✅" if verified else "REVIEW NEEDED ⚠️")
            m2.metric("Iterations Used", f"{iterations_used} / {max_retries}")
            m3.metric("Security Compliance", "100% Safe" if verified else "Flagged")

            if verified:
                st.subheader("🎉 Final Verified & Secure Code")
                st.code(current_code, language="python")
                
                st.subheader("🖥️ Sandbox Execution Output")
                output = run_in_sandbox(current_code)
                st.code(output, language="text")
                
                st.download_button("⬇️ Download Verified Python File", data=current_code, file_name="verified_solution.py")
            
            # Save to History
            st.session_state.history.append({
                "Time": datetime.now().strftime("%H:%M:%S"),
                "Prompt": user_prompt[:50] + "...",
                "Status": "Verified" if verified else "Failed",
                "Iterations": iterations_used
            })

with tab2:
    st.subheader("📜 Session Verification Logs")
    if st.session_state.history:
        st.table(st.session_state.history)
    else:
        st.info("No code generated yet in this session.")

with tab3:
    st.subheader("🏗️ Modular Software Architecture")
    st.markdown("""
    - **`app.py` (Presentation Layer):** Streamlit web dashboard, metrics, and session logs.
    - **`generator.py` (AI Synthesis Layer):** Interfaces with the Transformer model (`gemini-3.5-flash-lite`) for initial synthesis and feedback-driven patching.
    - **`verifier.py` (Quality & Security Layer):** Performs Python AST syntax parsing, Bandit static vulnerability scanning (CWE checks), and isolated sandbox execution.
    """)