"""
tool_01.py — Study Note Distiller
---------------------------------
Turns messy raw study notes into a clean, structured plain-text study sheet
and injects the output into dashboard/index.html.
"""

import html
import json
import os
import re
import sys
import urllib.error
import urllib.request


# ============================================================
# Configuration
# ============================================================

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_MODELS_URL = "https://api.groq.com/openai/v1/models"
PREFERRED_MODELS = [
    "llama-3.3-70b-versatile",
    "llama-3.1-8b-instant",
    "openai/gpt-oss-20b",
    "openai/gpt-oss-120b",
]
TEMPERATURE = 0.3
MAX_TOKENS = 1500

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
HTML_OUTPUT_FILE = os.path.join(SCRIPT_DIR, "dashboard", "index.html")
TOOL_SECTION = "TOOL_01_OUTPUT"


# ============================================================
# Load .env
# ============================================================

def load_env() -> None:
    parent_dir = os.path.dirname(SCRIPT_DIR)
    candidates = [
        os.path.join(SCRIPT_DIR, ".env"),
        os.path.join(parent_dir, ".env"),
    ]

    filepath = None
    for candidate in candidates:
        if os.path.exists(candidate):
            filepath = candidate
            break

    if filepath is None:
        print()
        print("  [ERROR] .env file not found.")
        print("  Create a .env file with GROQ_API_KEY=your_key_here.")
        print()
        sys.exit(1)

    with open(filepath, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            os.environ[key.strip()] = value.strip()


# ============================================================
# Validate API key
# ============================================================

def get_api_key() -> str:
    key = os.environ.get("GROQ_API_KEY", "").strip()
    if not key or key == "your_key_here":
        print()
        print("  [ERROR] GROQ_API_KEY is missing or still set to the placeholder.")
        print("  Open .env and set your real Groq API key.")
        print("  Get a free key at: https://console.groq.com")
        print()
        sys.exit(1)
    return key


# ============================================================
# Call the AI
# ============================================================

def resolve_model(api_key: str) -> str:
    req = urllib.request.Request(
        GROQ_MODELS_URL,
        headers={
            "Authorization": f"Bearer {api_key}",
            "User-Agent": "python-urllib/3",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            available = {m["id"] for m in data.get("data", [])}
            for model in PREFERRED_MODELS:
                if model in available:
                    return model
    except (urllib.error.HTTPError, OSError, KeyError, ValueError):
        pass
    return PREFERRED_MODELS[0]


def call_ai(system_prompt: str, user_prompt: str) -> str:
    api_key = get_api_key()
    model = resolve_model(api_key)

    body = {
        "model": model,
        "messages": [
            {"role": "system", "content": system_prompt.strip()},
            {"role": "user", "content": user_prompt.strip()},
        ],
        "temperature": TEMPERATURE,
        "max_tokens": MAX_TOKENS,
    }
    if model.startswith("openai/gpt-oss"):
        body["reasoning_effort"] = "low"
    payload = json.dumps(body).encode("utf-8")

    req = urllib.request.Request(
        GROQ_URL,
        data=payload,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "User-Agent": "python-urllib/3",
        },
    )

    print()
    print("  Sending your notes to Study Note Distiller...")

    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            content = (data["choices"][0]["message"].get("content") or "").strip()
            if not content:
                print("\n  [ERROR] The AI returned an empty response. Please try again.\n")
                sys.exit(1)
    except urllib.error.HTTPError as e:
        status = e.code
        body = e.read().decode("utf-8")
        if status == 401:
            print("\n  [ERROR] Authentication failed (HTTP 401). Check GROQ_API_KEY in .env.\n")
        elif status == 429:
            print("\n  [ERROR] Rate limit reached (HTTP 429). Wait 60 seconds and retry.\n")
        else:
            print(f"\n  [ERROR] Unexpected API response (HTTP {status}): {body}\n")
        sys.exit(1)
    except OSError:
        print("\n  [ERROR] Could not connect to api.groq.com. Check your internet connection.\n")
        sys.exit(1)

    print("  Study sheet ready.")
    print()
    return content


# ============================================================
# Inject output into dashboard (re-runnable: keeps markers)
# ============================================================

SECTION_PREFIXES = ("TOPIC:", "KEY CONCEPTS:", "WATCH OUT:", "QUICK REVIEW QUESTION:")


def format_output_html(content: str) -> str:
    html_lines = []
    for raw_line in content.split("\n"):
        line = raw_line.strip()
        if not line:
            continue
        safe = html.escape(line)
        if any(line.startswith(prefix) for prefix in SECTION_PREFIXES):
            html_lines.append(f'        <p class="output-heading">{safe}</p>')
        elif line.startswith("- "):
            html_lines.append(f'        <p class="output-item">{safe}</p>')
        else:
            html_lines.append(f"        <p>{safe}</p>")
    return "\n".join(html_lines)


def resolve_dashboard_file() -> str:
    local_path = HTML_OUTPUT_FILE
    if os.path.exists(local_path):
        return local_path
    fallback_path = os.path.join(os.path.dirname(SCRIPT_DIR), "ex03", "dashboard", "index.html")
    if os.path.exists(fallback_path):
        return fallback_path
    return local_path


def inject_into_dashboard(content: str) -> None:
    start_tag = f"<!-- {TOOL_SECTION}_START -->"
    end_tag = f"<!-- {TOOL_SECTION}_END -->"
    target_file = resolve_dashboard_file()

    if not os.path.exists(target_file):
        print()
        print(f"  [ERROR] '{target_file}' not found.")
        print("  Make sure the dashboard/ folder is in the same folder as tool_01.py.")
        print()
        sys.exit(1)

    with open(target_file, "r", encoding="utf-8") as f:
        page_html = f.read()

    if start_tag not in page_html or end_tag not in page_html:
        print()
        print(f"  [ERROR] Markers '{start_tag}' / '{end_tag}' not found in {target_file}.")
        print()
        sys.exit(1)

    formatted = format_output_html(content)
    replacement = f"{start_tag}\n{formatted}\n        {end_tag}"
    new_html = re.sub(
        rf"{re.escape(start_tag)}.*?{re.escape(end_tag)}",
        lambda _: replacement,
        page_html,
        flags=re.DOTALL,
    )

    with open(target_file, "w", encoding="utf-8") as f:
        f.write(new_html)
    print(f"  Output injected into '{target_file}'.")


# ============================================================
# Prompts
# ============================================================

SYSTEM_PROMPT = """
You are Study Note Distiller, an assistant that converts raw, messy study notes into a concise, structured plain-text study sheet.

Always respond using these exact labeled sections in this exact order:
TOPIC: [Short clear title, max 8 words]
KEY CONCEPTS:
- [Concise core concept 1]
- [Concise core concept 2]
- [Concise core concept 3]
WATCH OUT:
- [Common mistake, pitfall, or edge case mentioned in the notes]
QUICK REVIEW QUESTION:
[One self-test question based strictly on the provided notes]

Strict rules:
1. Never invent facts, terms, definitions, or pitfalls that are not present in the input notes.
2. Output plain text only: no markdown bold (**), no headings (#), no backticks, and no code fences.
3. Keep KEY CONCEPTS strictly between 3 and 5 bullet points, one concise sentence per bullet.
4. If the input notes do not mention any pitfalls, caveats, or edge cases, write exactly:
   WATCH OUT: None noted in source material.
5. Keep the entire response under 180 words.
6. Always respond in the same language as the input.
7. Never add greetings, introductions, or closing sign-offs.
"""


# ============================================================
# Multi-line user input
# ============================================================

def get_multiline_input(prompt: str) -> str:
    print()
    print(f"  {prompt}")
    print("  (Press Enter twice when done, or Ctrl+Z / Ctrl+D on a new line.)")
    print()
    lines = []
    prev_empty = False
    while True:
        try:
            line = input()
            if line == "" and prev_empty:
                break
            prev_empty = (line == "")
            lines.append(line)
        except EOFError:
            break
    return "\n".join(lines).strip()


# ============================================================
# Run
# ============================================================

if __name__ == "__main__":
    load_env()

    user_notes = get_multiline_input("Paste or type your raw study notes:")
    if not user_notes:
        print("  [ERROR] No study notes provided. Please run again and enter your notes.")
        sys.exit(1)

    user_prompt = f"""
Distill the following raw study notes into a structured plain-text study sheet following all rules in your system instructions.

Raw notes:
{user_notes}
"""

    result = call_ai(SYSTEM_PROMPT, user_prompt)
    print(result)
    print()
    inject_into_dashboard(result)
