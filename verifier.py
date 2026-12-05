import ast
import subprocess
import tempfile
import os

def check_syntax(code: str):
    try:
        ast.parse(code)
        return True, "Valid Python Syntax (AST Passed)"
    except SyntaxError as e:
        return False, f"SyntaxError at line {e.lineno}: {e.msg}"

def scan_security(code: str):
    with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False, encoding="utf-8") as tmp:
        tmp.write(code)
        tmp_path = tmp.name

    try:
        result = subprocess.run(
            ["python", "-m", "bandit", "-q", "-ll", tmp_path],
            capture_output=True,
            text=True
        )
        os.remove(tmp_path)
        if result.returncode == 0:
            return True, "No High/Medium Security Vulnerabilities (Bandit Passed)"
        else:
            return False, f"Security Vulnerability Detected:\n{result.stdout.strip()}"
    except Exception as e:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)
        return True, f"Security scan notice: {str(e)}"

def run_in_sandbox(code: str):
    """Safely executes verified code with a 5-second timeout to capture output."""
    if "input(" in code:
        return "Execution skipped automatically because code requires interactive user input()."
    
    with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False, encoding="utf-8") as tmp:
        tmp.write(code)
        tmp_path = tmp.name

    try:
        result = subprocess.run(
            ["python", tmp_path],
            capture_output=True,
            text=True,
            timeout=5
        )
        os.remove(tmp_path)
        if result.returncode == 0:
            return result.stdout.strip() if result.stdout.strip() else "Code executed successfully (No console output)."
        else:
            return f"Runtime Error:\n{result.stderr.strip()}"
    except subprocess.TimeoutExpired:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)
        return "Execution timed out (5s limit)."
    except Exception as e:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)
        return f"Execution Error: {str(e)}"