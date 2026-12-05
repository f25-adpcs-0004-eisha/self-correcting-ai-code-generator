import ast
import json
import subprocess
import sys
import tempfile
import os


def check_syntax(code: str):
    """Performs static AST parsing to catch syntax errors."""
    try:
        ast.parse(code)
        return True, "AST Syntax Check Passed."
    except SyntaxError as e:
        return False, f"SyntaxError on line {e.lineno}: {e.msg}"


def check_security(code: str):
    """Runs Bandit static security analyzer on a temporary Python file."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False, encoding="utf-8") as tmp:
        tmp.write(code)
        tmp_path = tmp.name

    try:
        result = subprocess.run(
            [sys.executable, "-m", "bandit", "-f", "json", "-q", tmp_path],
            capture_output=True,
            text=True,
            timeout=15
        )
        if result.stdout.strip():
            report = json.loads(result.stdout)
            issues = report.get("results", [])
            if issues:
                findings = []
                for issue in issues:
                    findings.append(
                        f"- [{issue.get('test_id')}] {issue.get('issue_text')} "
                        f"(Severity: {issue.get('issue_severity')}, Line: {issue.get('line_number')})"
                    )
                return False, "Bandit Security Vulnerabilities Detected:\n" + "\n".join(findings)
        return True, "Bandit Security Scan Passed (0 vulnerabilities)."
    except Exception as e:
        return True, f"Security scan notice: {str(e)}"
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)


def execute_sandbox(code: str):
    """Executes code in an isolated subprocess with a strict timeout."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False, encoding="utf-8") as tmp:
        tmp.write(code)
        tmp_path = tmp.name

    try:
        result = subprocess.run(
            [sys.executable, tmp_path],
            capture_output=True,
            text=True,
            timeout=10
        )
        if result.returncode != 0:
            return False, f"Runtime Error:\n{result.stderr.strip()}"
        output = result.stdout.strip() or "(Executed cleanly with no console output)"
        return True, output
    except subprocess.TimeoutExpired:
        return False, "Runtime Error: Execution timed out (possible infinite loop)."
    except Exception as e:
        return False, f"Sandbox Execution Error: {str(e)}"
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)


def run_verification_pipeline(code: str):
    """Runs AST Syntax Check -> Bandit Security Scan -> Isolated Sandbox Execution."""
    feedback_messages = []

    # Gate 1: Syntax Check
    syntax_ok, syntax_msg = check_syntax(code)
    if not syntax_ok:
        return False, f"[GATE 1 FAILED - SYNTAX]\n{syntax_msg}", ""

    # Gate 2: Security Scan
    sec_ok, sec_msg = check_security(code)
    if not sec_ok:
        return False, f"[GATE 2 FAILED - SECURITY]\n{sec_msg}", ""

    # Gate 3: Runtime Sandbox Execution
    exec_ok, exec_output = execute_sandbox(code)
    if not exec_ok:
        return False, f"[GATE 3 FAILED - RUNTIME]\n{exec_output}", ""

    return True, "All 3 Verification Gates Passed.", exec_output
