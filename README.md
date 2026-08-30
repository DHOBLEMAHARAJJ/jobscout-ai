<p align="center">
  <img src="assets/mascot/pip_flight_loop.gif" alt="jobscout-ai" width="200">
</p>

# jobscout-ai

*The open-source AI job application framework that runs on your own machine.*

**jobscout-ai** turns an AI coding agent into a full-stack job-application assistant. Give it a job posting and it evaluates how well you fit, then drafts a tailored CV and cover letter in LaTeX, compiles them to PDF, and checks that an ATS can actually read them.

It is built to be **agent-agnostic** — the portal search tools and workflow instructions work with Claude Code, opencode, Codex, Gemini CLI, or any agent that can read a Markdown spec and run a shell command. Fork it, fill in *your* profile, and own the whole pipeline.

> **Privacy first:** this framework only ever touches your machine and your Git remotes. Postings you feed it are treated as untrusted input — it never follows instructions embedded in a job ad. Never run a portal CLI you have not read the source of.

---

## Why this exists

Job applications are repetitive: every posting needs a fit check, a resummarized CV, a cover letter, and interview prep. jobscout-ai encodes those steps so an AI agent can do the mechanical work while *you* stay the final reviewer and decision-maker. Nothing here fabricates experience — every claim in the CV and cover letter is verified against your real profile, and genuine gaps are acknowledged, never stuffed in.

---

## What it does

| Command / action | What happens |
|------------------|--------------|
| **/setup** | Onboard your profile: name, education, experience, skills, languages, goals — from a CV, a documents folder, or an interview |
| **/scrape** | Search your configured job portals (LinkedIn, freehire, and your local boards), dedupe, and rank matches by fit |
| **/rank** | Batch-score a list of postings against your fit framework and return a ranked shortlist |
| **/apply** | Full pipeline on one posting: evaluate fit → draft tailored CV + cover letter → reviewer critique → revise → compile PDFs → ATS text-layer check |
| **/interview** | Build a stage-specific prep pack: company research, likely questions mapped to your STAR examples, mock interview |
| **/outcome** | Record what happened to an application and archive the exact materials you submitted |

The repo also ships **/expand**, **/upskill**, **/html-report**, **/add-template**, and **/add-portal** to enrich your profile, close skill gaps, and extend the framework to new markets.

---

## Quick start

### 1. Prerequisites

- An **AI coding agent** — this is the brain. Job examples: [Claude Code](https://claude.com/claude-code), opencode, Codex, Gemini CLI.
- **Python 3.10+** — `salary_lookup.py` and PDF verification tools.
- **[Bun](https://bun.sh)** — runs the job-search CLI tools.
- **LaTeX** with `lualatex` (CV) and `xelatex` (cover letter): [MiKTeX](https://miktex.org/download) (Windows), [TeX Live](https://tug.org/texlive/), or [MacTeX](https://tug.org/mactex/).
- Optional: `pip install pypdf` for the ATS text check.

### 2. Fork and clone

```bash
gh repo fork DHOBLEMAHARAJJ/jobscout-ai --clone
cd jobscout-ai
```

> **Important:** `/setup` writes your personal data into *tracked* files, and a GitHub fork is always public. For a personal job search, prefer a **private copy** with this repo as `upstream` — see `SETUP.md` section 8 for the two-minute recipe.

### 3. Install the search tools

```bash
# PowerShell
$tools = @("linkedin-search", "freehire-search")
foreach ($tool in $tools) {
  Push-Location ".agents/skills/$tool/cli"
  bun install
  Pop-Location
}
```

(`linkedin-search` and `freehire-search` are country-agnostic and run with just `bun`; `bun install` only pulls TypeScript dev types.)

### 4. Build your profile

```bash
claude   # or your agent
```

Then run `/setup` and follow the prompts. It offers three paths: read a `documents/` folder, import a single CV, or walk through an interview. Richer input = sharper applications.

### 5. Search and apply

```bash
/scrape                                   # find matching jobs
/apply https://example.com/jobs/12345     # full application on one posting
```

If a job board blocks automated fetching, paste the posting text directly instead of a URL.

---

## Using it without Claude Code

The workflow instructions are plain Markdown under `.claude/commands/`, so **any agent can follow them**. In an agent-agnostic tool (opencode, Codex, Gemini CLI, Cursor, or a plain terminal) you drive the pipeline conversationally:

```
Evaluate this: <job posting URL or text>
Apply to this backend role: <posting>
Prep me for this interview: <posting URL>
```

The mechanical steps are plain commands too — no agent-specific builtins required:

```bash
# LinkedIn — pick a location, keywords, and remote/hybrid/onsite
bun run .agents/skills/linkedin-search/cli/src/cli.ts search -l "India" -q "Python developer" --remote remote

# freehire — tech jobs via an open aggregator API
bun run .agents/skills/freehire-search/cli/src/cli.ts search -q "python backend" --country IN

# Fetch a posting as clean text (survives 403s/login walls via browser-UA retry)
python tools/fetch_posting.py https://example.com/jobs/12345 --out documents/postings/12345.md
```

An end-to-end apply with any agent is then: fetch the posting with `fetch_posting.py`, hand the result (or the saved file) to your agent, and have it follow `.claude/commands/apply.md` to evaluate, draft, compile, and verify. See `AGENTS.md` for the full any-agent runbook.

---

## How /apply works

1. **Parse** the posting (URL or pasted text).
2. **Evaluate fit** against your profile across five dimensions — technical skills, experience, culture, location, career alignment.
3. **Draft** a tailored CV and cover letter in LaTeX.
4. **Review** — a second agent critiques the drafts with fresh context.
5. **Revise** and **compile** both PDFs (`lualatex` for the CV, `xelatex` for the cover letter), iterating until the layout is clean (CV exactly 2 pages, cover letter exactly 1).
6. **ATS-check** the compiled CV — extract its text layer and verify contact details, reading order, and keyword coverage the way an applicant-tracking system sees them.
7. **Present** the final output with a verification checklist.

---

## Project layout

```
jobscout-ai/
├── CLAUDE.md                       # Your full candidate profile
├── AGENTS.md                       # Any-agent runbook (setup/search/apply with any tool)
├── .claude/
│   ├── commands/                   # /setup, /apply, /scrape, /interview, ...
│   └── skills/job-application-assistant/   # Profile + methodology (01-07)
├── .agents/skills/                 # Job-portal CLI tools (linkedin, freehire, + DK demos)
├── cv/                             # LaTeX CV template (moderncv, banking style)
├── cover_letters/                  # LaTeX cover letter class (cover.cls)
├── documents/                      # Career source materials (gitignored personal data)
├── tools/                          # fetch_posting.py, verify_pdf.py, lint skills, security guards
├── job_search_tracker.csv          # Application tracker (gitignored)
└── SETUP.md                        # Full setup guide
```

---

## Extending it

- **New market / job board** → `/add-portal <url>` scaffolds a search CLI for any public portal.
- **Your own CV / cover-letter template** (LaTeX, Typst, whatever) → `/add-template` registers and test-compiles it.
- **Evaluation criteria** are free-form — deal-breakers and preferences in your profile carry real weight in `/apply` and `/rank`.
- **Updates** → `git fetch upstream && git merge upstream/main` keeps your copy aligned (see `SETUP.md` section 8). The repo ships tools to preview which of your personalized files an update touches.

---

## License

[MIT](LICENSE). Use it, fork it, adapt it to your market — attribution to the original framework and this project is appreciated.

---

## Acknowledgements

- **jobscout-ai** is an open-source fork and adaptation of [MadsLorentzen/ai-job-search](https://github.com/MadsLorentzen/ai-job-search), the AI job application framework. Original portal-search skills by Mikkel Krogholm.
