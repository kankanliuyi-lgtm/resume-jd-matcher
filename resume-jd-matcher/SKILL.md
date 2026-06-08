---
name: resume-jd-matcher
description: Compare a resume against a target job description and produce practical fit reports, rewrite suggestions, and interview-risk questions. Use when a user asks to optimize a resume for a JD, check resume-job fit, identify missing keywords, improve resume bullets, prepare interview questions from resume claims, or audit an internship, campus recruiting, career-switching, or job-search resume. Support text and Markdown inputs in the MVP; do not fabricate experience, companies, metrics, awards, skills, or credentials.
---

# Resume JD Matcher

Audit first, then suggest. Treat the resume as factual source material and the JD as the target. Never invent experience or numbers.

## Workflow

1. Ask for or locate two inputs: the resume text/Markdown and the target JD text/Markdown.
2. If the user provides PDF/DOCX, extract text first using available document tooling, then keep the extracted text as the script input.
3. Run `scripts/resume_jd_matcher.py` to generate Markdown reports.
4. Review the reports and summarize the top 3-5 changes the user should make first.
5. When rewriting bullets, keep placeholders for unknown facts instead of inventing data.
6. Remind the user to verify every claim before sending the resume.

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
- `rewrite-suggestions.md`: weak bullets, rewrite templates, and missing evidence prompts.
- `interview-risk-questions.md`: likely interview follow-up questions and evidence checklist.

## Safety Rules

- Do not fabricate companies, projects, tools, metrics, awards, degrees, dates, or responsibilities.
- Do not promise interview callbacks, ATS success, or hiring outcomes.
- Mark unknown details as placeholders for the user to fill.
- Prefer "needs evidence" over confident rewriting when the resume lacks proof.
- Keep sensitive personal details out of summaries unless necessary for the user's requested output.
- Treat the score as a heuristic review signal, not an objective hiring decision.

## Scope

The MVP handles text and Markdown. It uses a zero-dependency Python script with a small keyword bank and heuristic bullet analysis. It is best for early resume review, JD matching, rewrite direction, and interview preparation.

It does not render DOCX, parse PDF directly, design visual resumes, or verify the truth of resume claims.
