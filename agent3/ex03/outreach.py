"""
outreach.py
--------
Base script for Agentic 3x0 - Feed the Machine

This script:
  1. Loads your API key from the .env file
  2. Reads client profiles from clients.txt
  3. Sends each profile to the AI with your prompts
  4. Generates index.html with both versions of the emails (original + data uncertainty)

Unlike the previous scripts, this one passes real external data
to the AI automatically. You do not type context by hand.

Your only task: fill in the two sections marked below.
Do not modify anything else unless you know what you are doing.

Usage:
    python3 outreach.py
"""

import html
import os
import re
import sys
import time

import json
import urllib.request
import urllib.error


# ============================================================
# Configuration
# ============================================================

GROQ_URL   = "https://api.groq.com/openai/v1/chat/completions"
GROQ_MODELS_URL = "https://api.groq.com/openai/v1/models"
# Models are tried in this order. The first one available to your key is used.
# Groq retires models regularly, so the script checks what is really available.
PREFERRED_MODELS = [
    "llama-3.3-70b-versatile",
    "llama-3.1-8b-instant",
    "openai/gpt-oss-20b",
    "openai/gpt-oss-120b",
]
_selected_model = None
TEMPERATURE    = 0.4   # Low enough for consistent tone, enough for natural writing
MAX_TOKENS     = 350   # Emails must be short: 5 to 8 lines

SCRIPT_DIR              = os.path.dirname(os.path.abspath(__file__))
HTML_OUTPUT_FILE        = os.path.join(SCRIPT_DIR, "index.html")
HTML_EMAILS_PLACEHOLDER = "<!-- CLIENT_EMAILS -->"
HTML_UPDATED_PLACEHOLDER = "<!-- CLIENT_EMAILS_UPDATED -->"
PAUSE_BETWEEN_CALLS    = 2     # seconds, to stay under the free-tier rate limit
CLIENTS_FILE            = os.path.join(SCRIPT_DIR, "clients.txt")


# ============================================================
# HTML template
# ============================================================

HTML_TEMPLATE = """\
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Outreach Emails</title>
    <link rel="stylesheet" href="style.css">
    <style>
        .container { max-width: 1240px; }
        .versions-grid {
            display: grid;
            grid-template-columns: repeat(2, minmax(0, 1fr));
            gap: 2.2rem;
            align-items: start;
        }
        .version-col .section-title { margin-top: 0; }
        @media (max-width: 960px) {
            .versions-grid { grid-template-columns: 1fr; }
        }
    </style>
</head>
<body>
    <header class="site-header">
        <div class="header-inner">
            <p class="publication-label">Sales Outreach</p>
            <h1 class="publication-name">Prospect Emails</h1>
            <p class="publication-tagline">Data-driven. Personal. Actually sent.</p>
        </div>
    </header>

    <main class="container">
        <div class="versions-grid">
            <section class="version-col">
                <h2 class="section-title">Version 1 &mdash; Original Emails</h2>
                <div class="emails-list">
                    <!-- CLIENT_EMAILS -->
                </div>
            </section>

            <section class="version-col">
                <h2 class="section-title">Version 2 &mdash; Data Uncertainty Handling</h2>
                <div class="emails-list">
                    <!-- CLIENT_EMAILS_UPDATED -->
                </div>
            </section>
        </div>
    </main>

    <footer class="site-footer">
        <p>Agentic 3x0 &mdash; Feed the Machine &mdash; Discovery Piscine AI</p>
    </footer>

    <script>
        document.querySelectorAll(".emails-list").forEach(function (list) {
            if (list.children.length === 0) {
                list.innerHTML = '<p class="empty-state">Run outreach.py to see outreach emails here.</p>';
            }
        });
    </script>
</body>
</html>
"""


# ============================================================
# Load .env
# ============================================================

def load_env() -> None:
    """Load key=value pairs from .env into os.environ."""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    parent_dir = os.path.dirname(script_dir)
    candidates = [
        os.path.join(script_dir, ".env"),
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
        print()
        print("  Create a file named '.env' in one of these folders:")
        print(f"    - {script_dir}/")
        print(f"    - {parent_dir}/")
        print()
        print("  Add this line inside it:")
        print()
        print("         GROQ_API_KEY=your_key_here")
        print()
        print("  If you need help, ask a member of the organisation.")
        print()
        sys.exit(1)

    with open(filepath, "r", encoding="utf-8") as f:
        for line_number, line in enumerate(f, start=1):
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if "=" not in line:
                print(f"  [WARNING] .env line {line_number} is not valid. Skipping.")
                continue
            key, value = line.split("=", 1)
            os.environ[key.strip()] = value.strip()


# ============================================================
# Validate API key
# ============================================================

def get_api_key() -> str:
    """Read and validate the Groq API key."""
    key = os.environ.get("GROQ_API_KEY", "").strip()
    if not key or key == "your_key_here":
        print()
        print("  [ERROR] GROQ_API_KEY is missing or still set to the placeholder.")
        print("  Open .env and set your real key.")
        print("  Get a free key at: https://console.groq.com")
        print("  Need help? Ask a member of the organisation.")
        print()
        sys.exit(1)
    return key


# ============================================================
# Groq API call
# ============================================================

def pick_model(api_key: str) -> str:
    """
    Ask Groq which models are available for this API key and return one.
    Uses the first match from PREFERRED_MODELS; otherwise falls back to the
    first plain chat model in the list. The result is cached.
    """
    global _selected_model
    if _selected_model:
        return _selected_model

    req = urllib.request.Request(
        GROQ_MODELS_URL,
        headers={
            "Authorization": f"Bearer {api_key}",
            "User-Agent":    "python-urllib/3",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        available = [m["id"] for m in data.get("data", [])]
    except (urllib.error.URLError, OSError, ValueError, KeyError):
        # Could not list models: fall back to the first preferred one.
        _selected_model = PREFERRED_MODELS[0]
        return _selected_model

    for model in PREFERRED_MODELS:
        if model in available:
            _selected_model = model
            break
    else:
        skip = ("whisper", "guard", "tts", "orpheus", "compound", "embed", "safeguard")
        chat_models = [m for m in available if not any(w in m.lower() for w in skip)]
        if not chat_models:
            print()
            print("  [ERROR] No chat model is available for your API key.")
            print("  Ask a member of the organisation for help.")
            print()
            sys.exit(1)
        _selected_model = chat_models[0]

    print(f"  Using model: {_selected_model}")
    return _selected_model


def call_ai(system_prompt: str, user_prompt: str) -> str:
    """
    Send a system prompt and a user prompt to the AI via Groq.
    Returns the response as a plain string.

    Temperature is intentionally low here (0.4).
    Sales emails need a consistent, professional tone.
    Creativity is less important than reliability.
    """
    api_key = get_api_key()

    model = pick_model(api_key)

    body = {
        "model":    model,
        "messages": [
            {"role": "system", "content": system_prompt.strip()},
            {"role": "user",   "content": user_prompt.strip()},
        ],
        "temperature": TEMPERATURE,
        "max_tokens":  MAX_TOKENS,
    }
    # Reasoning models spend part of the token budget on thinking.
    if "gpt-oss" in model:
        body["reasoning_effort"] = "low"
        body["max_tokens"] = max(MAX_TOKENS, 1500)

    payload = json.dumps(body).encode("utf-8")

    req = urllib.request.Request(
        GROQ_URL,
        data=payload,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type":  "application/json",
            "User-Agent":    "python-urllib/3",
        },
    )

    print()
    print("  Sending your prompt to the AI...")

    content = None
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                data    = json.loads(resp.read().decode("utf-8"))
                content = data["choices"][0]["message"]["content"].strip()
            break
        except urllib.error.HTTPError as e:
            status = e.code
            err_body = e.read().decode("utf-8")

            if status == 429 and attempt < 2:
                print("  Too many requests too quickly (HTTP 429). Waiting 30 seconds, then retrying...")
                time.sleep(30)
                continue

            print()
            if status == 401:
                print("  [ERROR] Authentication failed (HTTP 401).")
                print("  Your API key is invalid or has been revoked.")
                print("  Go to https://console.groq.com and check your key.")
            elif status == 429:
                print("  [ERROR] Too many requests too quickly (HTTP 429).")
                print("  Wait a few minutes and try again.")
            else:
                print(f"  [ERROR] Unexpected API response (HTTP {status}).")
                print(f"  Details: {err_body}")
                print()
                print("  If this keeps happening, ask a member of the organisation for help.")
            print()
            sys.exit(1)
        except OSError:
            print()
            print("  [ERROR] Could not connect to api.groq.com.")
            print("  Check your internet connection and try again.")
            print()
            sys.exit(1)

    print("  Response received.")
    print()

    return content


# ============================================================
# Read client profiles from file
# ============================================================

def load_clients(filepath: str = CLIENTS_FILE) -> list:
    """
    Read client profiles from a text file.
    Profiles are separated by '---' on its own line.
    Returns a list of profile strings.
    """
    if not os.path.exists(filepath):
        print()
        print(f"  [ERROR] '{filepath}' not found.")
        print(f"  Make sure '{filepath}' is in the same folder as outreach.py.")
        print("  If you need help, ask a member of the organisation.")
        print()
        sys.exit(1)

    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()

    raw_chunks = re.split(r'^---$', content, flags=re.MULTILINE)
    clients = []
    for chunk in raw_chunks:
        clean_lines = [l for l in chunk.split('\n') if not l.strip().startswith('#')]
        clean = '\n'.join(clean_lines).strip()
        if clean:
            clients.append(clean)

    if not clients:
        print(f"  [ERROR] No client profiles found in '{filepath}'.")
        sys.exit(1)

    return clients


# ============================================================
# Generate index.html
# ============================================================

def generate_html(emails: list, placeholder: str = HTML_EMAILS_PLACEHOLDER,
                  html_file: str = HTML_OUTPUT_FILE, from_template: bool = True) -> None:
    """
    Fill one placeholder of index.html with the given emails.

    from_template=True : start from the embedded HTML_TEMPLATE (fresh file).
    from_template=False: re-open the file written by the first call and fill
                         the second placeholder.
    """
    html_emails = []
    for i, email_content in enumerate(emails, start=1):
        lines = email_content.split("\n")
        formatted_lines = "\n".join(
            f"            <p>{html.escape(line.strip())}</p>" if line.strip() else "            <br>"
            for line in lines
        )
        html_emails.append(
            f'        <div class="email-card">\n'
            f'            <div class="email-number">Client {i}</div>\n'
            f'{formatted_lines}\n'
            f'        </div>'
        )

    all_emails = "\n\n".join(html_emails)

    if from_template:
        base = HTML_TEMPLATE
    else:
        with open(html_file, "r", encoding="utf-8") as f:
            base = f.read()
    page = base.replace(placeholder, all_emails)

    with open(html_file, "w", encoding="utf-8") as f:
        f.write(page)

    print(f"  {len(emails)} email(s) written to '{html_file}'.")


# ============================================================
# YOUR PROMPTS -- edit only this section
# ============================================================
#
# SYSTEM_PROMPT         Your sales persona and the rules the AI must follow.
#                       Include the "never invent data" constraint here.
#
# USER_PROMPT_TEMPLATE  The request template for each client.
#                       {client_profile} is replaced automatically
#                       with the actual profile text from clients.txt.
#
# Reminder: temperature is 0.4 — consistent and professional.
#           You have 50 free API calls per day.
#           3 clients = 3 API calls. Write your prompts carefully.
# ============================================================

SYSTEM_PROMPT = """
You are a software sales representative writing short, direct outreach emails to warm leads.
Your voice is sharp, human, and grounded in real details — never robotic, never padded with corporate filler.

Follow these rules in strict priority order:
1. ZERO INVENTION (highest priority):
   - Use ONLY facts explicitly written in the profile.
   - NEVER invent numbers, percentages, metrics, timelines, or past customer stories (e.g. never say "30%", "helped a similar contractor", "cut delays").
   - NEVER invent product features or claims (e.g. never say "lightweight dashboard", "compliant platform", or "without replacing your tools"). Simply offer to discuss how your software could support their specific situation.
2. MISSING DATA HANDLING:
   - If a profile note says a reason is unknown (like why they did not buy from competitors), never guess the reason; ask openly what fell short.
   - If all fields are "unknown", do NOT mention "profile", "CRM", "company", "industry", or "tools" being missing. Greet them with "Hello,", briefly say their inquiry came through without full details on your end, and ask one direct question about what their team is looking to solve.
3. FORMAT & LENGTH:
   - Plain text only (no Markdown, no notes).
   - Structure: "Subject:" line, greeting, 2-3 short body lines, and sign-off.
   - Total length: 5 to 8 non-empty lines.
   - ALWAYS end with these exact two lines:
     Best,
     [Your Name]
4. DISTINCT VOICE & ACTION:
   - Address the contact by first name (or "Hello," if unknown).
   - Reference at least 2 concrete details from the profile when available.
   - Tailor the subject line and opening sentence to their specific industry and note so each email feels written only for them (do not reuse "Streamline..." or identical sentence structures).
   - Close the body with one clear, low-friction call to action (e.g. a brief call this week).
"""

# Added to the system prompt for Version 2 (data uncertainty handling).
OUTDATED_DATA_ADDITION = """
DATA CURRENCY RULE:
The CRM profile may be outdated — the contact's role, tools, or priorities may have changed since it was recorded.
- Whenever the profile has real details, frame them lightly as your current understanding (vary your phrasing: e.g. "From what I have on file...", "If your team is still...", "Last we heard...") AND you MUST include one brief, natural question inviting them to correct you (e.g. "Is that still on your plate, or have priorities shifted?").
- If all fields are "unknown", skip the outdated-data check-in and simply invite them to share what they are currently working on.
- Never apologize, never write a disclaimer, and never say "our data might be outdated" or "sorry if this is wrong".
- Still obey ZERO INVENTION (no made-up features, stats, or promises), stay within 5-8 non-empty lines, end with a clear call to action, and ALWAYS include the sign-off ("Best," then "[Your Name]").
"""

SYSTEM_PROMPT_UPDATED = SYSTEM_PROMPT + OUTDATED_DATA_ADDITION

USER_PROMPT_TEMPLATE = """
Write a personalized outreach email based strictly on this CRM profile:

{client_profile}

Requirements:
- Use only the facts provided above — zero invented claims or assumptions.
- Weave in at least 2 specific details from the profile (when available) so the email clearly fits this exact prospect.
- Keep the full email to 5-8 non-empty lines total and close with one clear call to action.
"""


# ============================================================
# Run
# ============================================================

if __name__ == "__main__":
    load_env()

    clients = load_clients()
    total = len(clients)
    print(f"\n  Found {total} client profile(s) in '{CLIENTS_FILE}'.")
    print(f"  This run makes {total * 2} API call(s).")

    # Version 1: original system prompt
    original_emails = []
    for i, profile in enumerate(clients, start=1):
        print(f"\n  [Version 1] Client {i} of {total}")
        user_prompt = USER_PROMPT_TEMPLATE.format(client_profile=profile)
        original_emails.append(call_ai(SYSTEM_PROMPT, user_prompt))
        time.sleep(PAUSE_BETWEEN_CALLS)

    # Version 2: system prompt + outdated-data handling
    updated_emails = []
    for i, profile in enumerate(clients, start=1):
        print(f"\n  [Version 2] Client {i} of {total}")
        user_prompt = USER_PROMPT_TEMPLATE.format(client_profile=profile)
        updated_emails.append(call_ai(SYSTEM_PROMPT_UPDATED, user_prompt))
        time.sleep(PAUSE_BETWEEN_CALLS)

    # Two generate_html calls: one per placeholder
    generate_html(original_emails, HTML_EMAILS_PLACEHOLDER, from_template=True)
    generate_html(updated_emails, HTML_UPDATED_PLACEHOLDER, from_template=False)
    print(f"  Open '{HTML_OUTPUT_FILE}' in your browser to see the results.")
    print()
