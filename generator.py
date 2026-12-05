from google import genai

MODEL_NAME = "gemini-3.5-flash-lite"

def extract_python_code(response_text: str) -> str:
    if "```python" in response_text:
        return response_text.split("```python")[1].split("```")[0].strip()
    elif "```" in response_text:
        return response_text.split("```")[1].split("```")[0].strip()
    return response_text.strip()

def generate_initial_code(api_key: str, user_prompt: str) -> str:
    client = genai.Client(api_key=api_key)
    system_instruction = (
        "You are an expert Python developer. Write clean, runnable Python code "
        "for the given requirement. Return ONLY Python code inside a ```python ... ``` block."
    )
    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=f"{system_instruction}\n\nRequirement: {user_prompt}"
    )
    return extract_python_code(response.text)

def refine_code(api_key: str, buggy_code: str, error_log: str) -> str:
    client = genai.Client(api_key=api_key)
    fix_prompt = (
        f"The following Python code failed automated verification:\n\n```python\n{buggy_code}\n```\n\n"
        f"Diagnostic Error Log:\n{error_log}\n\n"
        f"Fix all syntax errors and security vulnerabilities. Return ONLY the corrected Python code inside a ```python ``` block."
    )
    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=fix_prompt
    )
    return extract_python_code(response.text)