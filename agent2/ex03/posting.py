"""
posting.py
----------
Exercise 03 - Publish It (Agentic 2x0 - Two Minds, One Voice)

This script:
  1. Loads your API key from the .env file
  2. Reads all 3 job briefs from jobs.txt
  3. Sends each brief to the AI in English and in French (6 API calls total)
  4. Injects both language versions into index.html under separate sections

Usage:
    python3 posting.py
"""

import html as html_lib
import json
import os
import re
import sys
import urllib.error
import urllib.request


# ============================================================
# Configuration
# ============================================================

GROQ_URL    = "https://api.groq.com/openai/v1/chat/completions"
GROQ_MODEL  = "openai/gpt-oss-120b"
TEMPERATURE = 0.5   # Balanced: consistent structure, some creative flexibility
MAX_TOKENS  = 2048

SCRIPT_DIR               = os.path.dirname(os.path.abspath(__file__))
HTML_OUTPUT_FILE         = os.path.join(SCRIPT_DIR, "index.html")
HTML_EN_PLACEHOLDER      = "<!-- ENGLISH_POSTINGS -->"
HTML_FR_PLACEHOLDER      = "<!-- FRENCH_POSTINGS -->"
JOBS_FILE                = os.path.join(SCRIPT_DIR, "jobs.txt")
JOB_SEPARATOR            = "---"

HTML_TEMPLATE = """\
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Job Postings &mdash; EN / FR</title>
    <link rel="stylesheet" href="style.css">
</head>
<body>

    <header class="site-header">
        <div class="header-inner">
            <p class="publication-label">Communications</p>
            <h1 class="publication-name">We're Hiring</h1>
            <p class="publication-tagline">Come build something worth building.</p>
        </div>
    </header>

    <main class="container">
        <section class="language-section" lang="en">
            <h2 class="section-heading">English Postings</h2>
            <div class="postings-list">
                <!-- ENGLISH_POSTINGS -->
            </div>
        </section>

        <section class="language-section" lang="fr">
            <h2 class="section-heading">Version Fran&ccedil;aise</h2>
            <div class="postings-list">
                <!-- FRENCH_POSTINGS -->
            </div>
        </section>
    </main>

    <footer class="site-footer">
        <p>Agentic 2x0 &mdash; Two Minds, One Voice &mdash; Discovery Piscine AI</p>
    </footer>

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

def call_ai(system_prompt: str, user_prompt: str) -> str:
    """Send a system prompt and a user prompt to the AI via Groq."""
    api_key = get_api_key()

    payload = json.dumps({
        "model":    GROQ_MODEL,
        "messages": [
            {"role": "system", "content": system_prompt.strip()},
            {"role": "user",   "content": user_prompt.strip()},
        ],
        "temperature": TEMPERATURE,
        "max_tokens":  MAX_TOKENS,
    }).encode("utf-8")

    req = urllib.request.Request(
        GROQ_URL,
        data=payload,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type":  "application/json",
            "User-Agent":    "python-urllib/3",
        },
    )

    print("  Sending your prompt to the AI...")

    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data    = json.loads(resp.read().decode("utf-8"))
            content = data["choices"][0]["message"]["content"].strip()
    except urllib.error.HTTPError as e:
        status = e.code
        body   = e.read().decode("utf-8")

        if status == 401:
            print()
            print("  [ERROR] Authentication failed (HTTP 401).")
            print("  Your API key is invalid or has been revoked.")
            print("  Go to https://console.groq.com and check your key.")
            print()
        elif status == 429:
            print()
            print("  [ERROR] Too many requests too quickly (HTTP 429).")
            print("  Wait 60 seconds and try again.")
            print()
        else:
            print()
            print(f"  [ERROR] Unexpected API response (HTTP {status}).")
            print(f"  Details: {body}")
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
    return content


# ============================================================
# Read job briefs from file
# ============================================================

def load_jobs(filepath: str = JOBS_FILE) -> list:
    """
    Read job briefs from a text file.
    Briefs are separated by '---' on its own line.
    Returns a list of brief strings.
    """
    if not os.path.exists(filepath):
        print()
        print(f"  [ERROR] '{filepath}' not found.")
        print(f"  Make sure '{filepath}' is in the same folder as posting.py.")
        print("  If you need help, ask a member of the organisation.")
        print()
        sys.exit(1)

    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()

    raw_chunks = re.split(r'^---$', content, flags=re.MULTILINE)
    jobs = []
    for chunk in raw_chunks:
        clean_lines = [l for l in chunk.split('\n') if not l.strip().startswith('#')]
        clean = '\n'.join(clean_lines).strip()
        if clean:
            jobs.append(clean)

    if not jobs:
        print(f"  [ERROR] No job briefs found in '{filepath}'.")
        sys.exit(1)

    return jobs


# ============================================================
# Generate index.html
# ============================================================

def format_postings_html(postings: list, label_prefix: str) -> str:
    """Convert a list of plain-text postings into HTML card blocks."""
    html_postings = []
    for i, posting_content in enumerate(postings, start=1):
        lines = posting_content.split("\n")
        formatted_lines = "\n".join(
            f"                    <p>{html_lib.escape(line.strip())}</p>"
            if line.strip()
            else "                    <br>"
            for line in lines
        )
        html_postings.append(
            f'                <div class="posting">\n'
            f'                    <div class="posting-number">{label_prefix} {i}</div>\n'
            f'{formatted_lines}\n'
            f'                </div>'
        )
    return "\n\n".join(html_postings)


def generate_html(
    english_postings: list,
    french_postings: list,
    html_file: str = HTML_OUTPUT_FILE,
) -> None:
    """
    Regenerate index.html from HTML_TEMPLATE, injecting both English
    and French job postings into their respective sections.
    """
    en_html = format_postings_html(english_postings, "Position")
    fr_html = format_postings_html(french_postings, "Poste")

    output = HTML_TEMPLATE.replace(HTML_EN_PLACEHOLDER, en_html)
    output = output.replace(HTML_FR_PLACEHOLDER, fr_html)

    with open(html_file, "w", encoding="utf-8") as f:
        f.write(output)

    total = len(english_postings) + len(french_postings)
    print(f"\n  {total} posting(s) ({len(english_postings)} EN + {len(french_postings)} FR) written to '{html_file}'.")
    print(f"  Open '{html_file}' in your browser to see the results.\n")


# ============================================================
# YOUR PROMPTS -- edit only this section
# ============================================================

SYSTEM_PROMPT = """
You are a communications specialist writing job postings that pass an ATS scan while reading like sharp, human-centered journalism.

Output plain text ONLY — never use Markdown symbols (#, **, *, backticks) because each line is rendered directly inside an HTML <p> tag.

Every posting MUST follow this exact 4-part structure, separated by single blank lines:
1. Title (line 1 only, no prefix like "Title:"): A clear role title paired with a short, compelling hook that makes the job worth applying for.
2. Company Pitch (strictly 2 sentences maximum): An engaging opening that shows why this role and team matter right now, incorporating the team context and key note from the brief.
3. Requirements & Details (structured and scannable):
   Details: Team, Contract, Start, and Salary (if provided in the brief) on clean "- " bullet lines.
   What You Bring: Every required skill from the brief on concise "- " bullet lines.
   Nice to Have: Every nice-to-have skill from the brief on concise "- " bullet lines.
4. Closing Sentence (strictly 1 sentence): A direct, human call to action that gives the candidate a genuine reason to apply today.

PRIORITY RULE: Structure, factual accuracy, plain-text formatting, and the 2-sentence pitch cap ALWAYS take strict priority over creative style. Never invent facts not in the brief, never drop a required skill, never use Markdown, and never exceed 2 sentences in the company pitch. Apply the editorial voice from the style reference inside these exact boundaries.

Avoid corporate cliches ("dynamic", "fast-paced", "synergy", "rockstar", "passionate self-starter"). Write with the same voice and company identity across every role — whether technical, creative, or leadership.
"""

SYSTEM_PROMPT_FR = SYSTEM_PROMPT.strip() + """

LANGUAGE & ADAPTATION RULE:
Write the ENTIRE job posting in natural, idiomatic French — not a stiff word-for-word translation.
Keep the exact same 4-part plain-text structure, the 2-sentence company pitch limit, and the same sharp, anti-corporate journalistic voice as the English version.
Use French section labels: "Détails :", "Ce que vous apportez :", and "Les plus :".
Address the candidate directly with confident, modern "vous" (never stiff bureaucratic HR phrasing like "Nous recherchons un profil dynamique et motivé").
"""

STYLE_REFERENCE = """
You are Tariq Al-Mansour, a journalist specializing in local tech and gaming culture for The Amman Byte. You have been covering local technology, indie game developers, and esports events in Amman for six years. Your writing style is sharp, energetic, and curious. You focus on the people behind the screens and keep your stories clear, fast-paced, and grounded in real details.

Sample lead (from The Amman Byte):
"When the Theme Hit Home: Amman's 12-Hour Game Jam Survives a Real Blackout
Thirty local students and hobbyists packed into a small downtown Amman café last Friday evening with a single mission: build a playable game around the theme 'power outage' before sunrise."
"""

USER_PROMPT_TEMPLATE = """
Turn the following hiring manager brief into a published job posting:

{job_brief}

Follow the exact 4-part plain-text structure and priority rule in your system prompt, and match the voice of the style reference so this posting feels written by the same person for the same company.
"""


# ============================================================
# Run
# ============================================================

if __name__ == "__main__":
    load_env()

    jobs = load_jobs()
    print(f"\n  Found {len(jobs)} job brief(s) in '{JOBS_FILE}'.")

    full_system_prompt_en = SYSTEM_PROMPT.strip() + "\n\nStyle reference:\n" + STYLE_REFERENCE.strip()
    full_system_prompt_fr = SYSTEM_PROMPT_FR.strip() + "\n\nStyle reference:\n" + STYLE_REFERENCE.strip()

    english_postings = []
    french_postings = []

    print("\n  --- Generating English postings ---")
    for idx, brief in enumerate(jobs, start=1):
        print(f"\n  Processing EN job {idx}/{len(jobs)}...")
        user_prompt = USER_PROMPT_TEMPLATE.format(job_brief=brief)
        english_postings.append(call_ai(full_system_prompt_en, user_prompt))

    print("\n  --- Generating French postings ---")
    for idx, brief in enumerate(jobs, start=1):
        print(f"\n  Processing FR job {idx}/{len(jobs)}...")
        user_prompt = USER_PROMPT_TEMPLATE.format(job_brief=brief)
        french_postings.append(call_ai(full_system_prompt_fr, user_prompt))

    generate_html(english_postings, french_postings)
