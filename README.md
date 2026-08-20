# ??? GitHelp — AI-Driven Technical Debt Analyzer

> A professional code quality and security analysis platform powered by **Google Gemini AI** and advanced static analysis.

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://share.streamlit.io)
[![Python](https://img.shields.io/badge/Python-3.10%2B-blue)](https://python.org)
[![Gemini AI](https://img.shields.io/badge/AI-Google%20Gemini-orange)](https://aistudio.google.com)

---

## ? Features

- ?? **Deep Static Analysis** — Scans Python, JavaScript, TypeScript, Java, C/C++, Go, PHP, Ruby, and more
- ?? **AI-Powered Code Audit** — Uses Google Gemini AI to review individual files for code quality, potential issues, and technical debt
- ?? **Risk Heatmap** — Interactive treemap visualizing risk distribution across your codebase
- ?? **Complexity vs. Risk Scatter Plot** — Correlates cyclomatic complexity with risk scores
- ?? **File Type Distribution** — Pie chart breakdown of languages in your repo
- ?? **Top 10 High-Risk Files** — Ranked table with risk scores, complexity, commits, and LOC
- ?? **PDF Report Export** — Downloadable audit report with full analysis summary
- ?? **Scan History** — Sidebar history of recent scans with quick-delete support

---

## ??? Tech Stack

| Layer | Technology |
|---|---|
| UI Framework | [Streamlit](https://streamlit.io) |
| AI Model | [Google Gemini 3.6 Flash](https://aistudio.google.com) via `google-genai` |
| Complexity Analysis | [Radon](https://radon.readthedocs.io) (Python CC), keyword heuristics (other langs) |
| Visualizations | [Plotly](https://plotly.com/python/) |
| Git Integration | [GitPython](https://gitpython.readthedocs.io) |
| Network Graphs | [NetworkX](https://networkx.org) + [PyVis](https://pyvis.readthedocs.io) |
| PDF Generation | [FPDF](https://py-fpdf.readthedocs.io) |
| History Storage | SQLite |

---

## ?? Local Setup

### 1. Clone this repo
```bash
git clone https://github.com/your-username/CodeAuditor.git
cd CodeAuditor
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Get a free Gemini API key
1. Go to [aistudio.google.com/apikey](https://aistudio.google.com/apikey)
2. Click **"Create API key"** ? **"Create API key in new project"**
3. Copy the generated key

### 4. Configure your API key
Create the file `.streamlit/secrets.toml`:
```toml
GEMINI_API_KEY = "your-gemini-api-key-here"
```
> ?? This file is gitignored — your key will never be pushed to GitHub.

### 5. Run the app
```bash
streamlit run app.py
```

Open [http://localhost:8501](http://localhost:8501) in your browser.

---

## ?? Deploy to Streamlit Community Cloud (Free)

1. Push this project to a **public GitHub repository**
2. Go to [share.streamlit.io](https://share.streamlit.io) and sign in with GitHub
3. Click **"New app"** ? select your repo ? set main file to `app.py`
4. Click **"Advanced settings"** ? **"Secrets"** and add:
   ```toml
   GEMINI_API_KEY = "your-gemini-api-key-here"
   ```
5. Click **Deploy** ??

> ?? The free tier supports 1 public app. The Gemini API free tier allows **1,500 requests/day** — no credit card required.

---

## ?? How to Use

1. Enter a **public GitHub repository URL** in the sidebar (e.g. `https://github.com/user/repo`)
2. Click **?? Start Analysis** — the app will clone and scan the repo
3. Explore the **Security Dashboard**, **Risk Heatmap**, and **Complexity charts**
4. Select any file from the dropdown under **AI-Powered Code Auditor**
5. Click **?? Generate AI Insights** for a detailed Gemini-powered code review
6. Download the full **PDF Report** for sharing

---

## ?? Supported File Types

`.py` `.js` `.jsx` `.ts` `.tsx` `.html` `.java` `.cpp` `.c` `.cs` `.go` `.php` `.rb`

---

## ?? Risk Score Formula

```
Risk = min(
    (Complexity/20 × 40) +
    (Commits/100  × 30) +
    (LOC/2000     × 30),
    100
)
```

Files scoring **> 50** are flagged as Critical Alerts.

---

## ?? Notes

- **Scan history** is stored in a local SQLite `history.db` file. On Streamlit Community Cloud, this resets on redeploy (ephemeral filesystem).
- Only **public** GitHub repositories can be cloned without authentication.
- The AI audit analyzes the first **4,000 characters** of each file to stay within API token limits.

---

## ?? License

MIT License — feel free to use, modify, and distribute.
