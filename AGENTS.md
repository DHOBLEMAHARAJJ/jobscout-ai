---
framework_version: 1.0.0
---

# Agent Guidelines: AI Job Search

This workspace is structured to manage job search activities, scraper tools, CVs, cover letters, and interview preparation.

## Thin-Pointer Design (Single Source of Truth)

To prevent duplication and configuration drift across different AI agent frameworks (Claude Code, Google Antigravity, Codex, Cursor, Gemini CLI, etc.), this workspace uses a unified thin-pointer design. All agent runtimes should load the canonical specifications and candidate profiles from the files and directories below:

1. **Personal Candidate Profile:**
   - The candidate profile, contact details, education, and target preferences are defined in [CLAUDE.md](CLAUDE.md) and the individual profile methodology files under [.claude/skills/job-application-assistant/](.claude/skills/job-application-assistant/) (specifically `01-*.md` etc.).
2. **Canonical Workflow Specifications:**
   - The step-by-step instructions and triggers for tasks (setup, scrape, rank, apply, upskill, interview) are defined in the [.claude/](.claude/) directory (specifically under `.claude/skills/` and `.claude/commands/`).
   - Do not duplicate these rules or specifications. Treat `.claude/` files as the single source of truth.
3. **Portal Search Skills:**
   - Job-portal search CLIs live under [.agents/skills/](.agents/skills/) in the portable Agent Skills format (with a `SKILL.md` per portal). Codex and Antigravity discover these automatically; the `/scrape` workflow in [.claude/skills/job-scraper/](.claude/skills/job-scraper/) orchestrates them.

## Using this workspace with any agent (not just Claude Code)

This framework is **agent-agnostic**. The slash-commands below are conventional labels, but the actual logic is plain Markdown you can follow with any coding agent - Claude Code, opencode, Codex, Gemini CLI, Cursor, Antigravity, or a CLI driven by hand. There is nothing here that only Claude Code can run: the portal tools are Bun CLIs and the posting fetch is a plain Python script. To run a workflow with a different agent:

- **Setup** -> read this file and `CLAUDE.md`, then follow `.claude/commands/setup.md`. The profile lives in `CLAUDE.md` + `.claude/skills/job-application-assistant/01..07`.
- **Search** -> the portal CLIs run standalone: `bun run .agents/skills/linkedin-search/cli/src/cli.ts search -l "<place>" -q "<role>"` (see `search-queries.md` for a full query set). Feed results back to your agent.
- **Apply** -> fetch the posting with `python tools/fetch_posting.py <URL> --out documents/postings/<name>.md`, then have your agent follow `.claude/commands/apply.md` end to end (evaluate, draft `.tex` in `cv/` and `cover_letters/`, compile with `lualatex`/`xelatex`, verify with `python tools/verify_pdf.py`).
- **Rank / Interview / Outcome** -> follow `.claude/commands/rank.md`, `.claude/commands/interview.md`, `.claude/commands/outcome.md`.

Do not re-implement the rules inline - read and follow the `.claude/` files as the single source of truth, exactly as this file's Thin-Pointer section states.
