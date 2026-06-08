---
name: resume-jd-matcher
description: Compare a resume against a target job description and produce transparent fit scoring, a positioning-gap report, tailored rewrite suggestions, a fact-safe resume draft, and interview-risk questions. Use when a user asks to optimize a resume for a JD, check resume-job fit, identify missing keywords, improve resume bullets, prepare interview questions from resume claims, or audit an internship, campus recruiting, career-switching, or job-search resume. Supports TXT, Markdown, DOCX, and text-based PDF inputs; do not fabricate experience, companies, metrics, awards, skills, or credentials.
---

# Resume JD Matcher

Audit first, then suggest. Treat the resume as factual source material and the JD as the target. Never invent experience or numbers.

## Workflow

1. Ask for or locate two inputs: the resume and target JD in TXT, Markdown, DOCX, or text-based PDF.
2. Run the script directly. PDF input uses the optional `pypdf` package; scanned PDFs still require OCR.
3. Run `scripts/resume_jd_matcher.py` to generate Markdown reports.
4. Review `positioning-report.md` before rewriting individual bullets.
5. Summarize the top 3-5 changes the user should make first.
6. When rewriting bullets, keep placeholders for unknown facts instead of inventing data.
7. Remind the user to verify every claim before sending the resume.

## Command

```bash
python3 scripts/resume_jd_matcher.py \
  --resume path/to/resume.md \
  --jd path/to/job-description.md \
  --output-dir outputs/resume-review
```

Optional custom keyword categories:

```bash
python3 scripts/resume_jd_matcher.py \
  --resume path/to/resume.md \
  --jd path/to/job-description.md \
  --keywords references/custom-keywords-example.json \
  --output-dir outputs/resume-review
```

Resolve script paths relative to this Skill folder when invoking from another working directory.

## Outputs

- `jd-match-score.md`: overall fit score, covered keywords, missing JD keywords, and priority read.
- `positioning-report.md`: current resume persona, target-job persona, and the evidence gap between them.
- `rewrite-suggestions.md`: weak bullets, context-aware rewrite directions, and missing evidence prompts.
- `optimized-resume-draft.md`: a target-JD resume draft with placeholders for facts that require user confirmation.
- `interview-risk-questions.md`: likely interview follow-up questions and evidence checklist.

## Safety Rules

- Do not fabricate companies, projects, tools, metrics, awards, degrees, dates, or responsibilities.
- Do not promise interview callbacks, ATS success, or hiring outcomes.
- Mark unknown details as placeholders for the user to fill.
- Prefer "needs evidence" over confident rewriting when the resume lacks proof.
- Keep sensitive personal details out of summaries unless necessary for the user's requested output.
- Treat the score as a heuristic review signal, not an objective hiring decision.

## Scope

The script handles TXT, Markdown, and DOCX with the Python standard library. Text-based PDF parsing is supported when `pypdf` is installed. It uses a small keyword bank and transparent heuristic scoring, so the score is a review signal rather than a hiring prediction.

It does not OCR scanned PDFs, design visual resumes, preserve DOCX layout, verify the truth of claims, or guarantee ATS/interview outcomes.
