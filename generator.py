import re
from google import genai

MODEL_NAME = "gemini-3.5-flash-lite"


def _clean_markdown(raw_text: str) -> str:
    """Removes Markdown code fences so pure Python code is returned."""
    if not raw_text:
        return ""
    cleaned = re.sub(r"^```(?:python)?\s*", "", raw_text.strip(), flags=re.IGNORECASE)
    cleaned = re.sub(r"\s*```$", "", cleaned.strip())
    return cleaned.strip()


def generate_initial_code(api_key: str, user_prompt: str) -> str:
    """Generates initial Python code from natural language requirements."""
    client = genai.Client(api_key=api_key)
    prompt = (
        "You are an expert Python developer. Write clean, complete, executable Python code "
        "that fulfills the following requirement. Output ONLY raw Python code without any "
        "markdown formatting, backticks, or explanations.\n\n"
        f"Requirement:\n{user_prompt}"
    )
    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt,
    )
    return _clean_markdown(response.text)


def refine_code(api_key: str, user_prompt: str, faulty_code: str, feedback_log: str) -> str:
    """Self-corrects defective or insecure Python code using automated verification diagnostics."""
    client = genai.Client(api_key=api_key)
    prompt = (
        "You are a senior Python security and software quality engineer. "
        "The following Python code failed automated verification checks.\n\n"
        f"Original Requirement:\n{user_prompt}\n\n"
        f"Faulty Code:\n{faulty_code}\n\n"
        f"Verification Diagnostics:\n{feedback_log}\n\n"
        "Fix all syntax, security (e.g., avoid os.system/shell=True/eval, use safe Python libraries "
        "like pathlib or open() instead), and runtime issues while still fulfilling the requirement. "
        "Ensure the script runs cleanly without crashing even if sample input files do not exist yet. "
        "Output ONLY raw Python code without markdown backticks or explanations."
    )
    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt,
    )
    return _clean_markdown(response.text)
