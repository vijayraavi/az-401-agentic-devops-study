# Day 18 | Fri 11 Dec 2026 (IST): Mock day: two timed case-study mocks, error log and verify-the-miss labs

- [lesson.md](lesson.md): mock-day guide.
  - **Concepts:** domain weights → expected question counts (study guide re-fetched 11 Dec 2026), exam mechanics (100/120 min, breaks lock seen questions, in-exam Microsoft Learn, 700/1000, no guessing penalty, beta results delayed), case-study technique, timed-mock workflow, error-log triage loop (K/R/P/T root causes), Day 17 weak areas restated as verify-the-miss facts.
  - Mermaid diagrams: domain-weight map, case-study decision flow, timed-mock workflow, error-log triage loop, lab overview.
  - **Labs 0, A–C (all ₹0):**
    - 0: `rg-az401-day18` + `id-az401-d18` with Reader on the group only.
    - A: Azure DevOps **WIF** service connection created with `creationMode: Manual` → copy the generated issuer/subject into the FIC (byte-for-byte check) → authorize one pipeline by REST → green run (read OK, write blocked); then a required approver policy on `day18-target` proves **policies apply to the target branch** (PR evaluated, direct push `TF402455`).
    - B: GitHub `day18-prod` environment → subject built from `GET …/oidc/customization/sub` → one job **with** the environment signs in, one **without** fails with `AADSTS700213` on purpose; two rulesets (1 and 2 approvals) on `day18-target` → `GET /rules/branches/day18-target` shows **strictest wins**; optional `AB#` title-vs-description test.
    - C: KQL flaky-test (`make_set` / `set_has_element`), daily failure rate (`bin` / `countif`) and sampling-aware dependency failures on the demo workspace.
  - Cleanup that removes only what each lab created, exam-trap rapid review, validation notes.
- [mock-exam-1.md](mock-exam-1.md): 25 questions / 50 min, case study **Contoso Health** (Q1–Q7), answer key with study-guide bullet and source per answer.
- [mock-exam-2.md](mock-exam-2.md): 25 questions / 50 min, case study **Fabrikam Retail** (Q1–Q7), answer key with study-guide bullet and source per answer.
- [error-log.md](error-log.md): miss-log template (question, domain, bullet, root cause, fix link, re-drill lab, re-test) with three example rows and a domain tally.
- [cheatsheet.md](cheatsheet.md): last-48-hours high-yield facts across all five domains.
- [infographic.png](infographic.png): mock-day strategy, domain weights and top traps (regenerate with `python3 make_infographic.py`)
- [practice-questions.md](practice-questions.md): 5 exam-style questions with answers (weak-area re-test)

**Validation (11 Dec 2026):**
- Mermaid ×5 rendered with `mmdc`.
- `actionlint` + `shellcheck` pass on the workflow; the Azure Pipelines YAML parses and its script passes `shellcheck`; PowerShell parser (24 blocks) and `bash -n` (25 blocks) pass.
- KQL F1–F3 ran on the demo workspace; the ruleset JSON generators were run in PowerShell and bash.
- Read-only API checks on `az401-lab-app` (OIDC prefix, rulesets, environments).
- Links: all 113 public documentation links in the Day 18 files returned HTTP 200 on 11 Dec 2026. Not checked: API endpoints and placeholders (`api.githubcopilot.com/mcp/`, `mcp.dev.azure.com/{org}`, `api.loganalytics.azure.com`, `dev.azure.com/$ORG…`, `login.microsoftonline.com/<tenant>`), and the deliberately wrong distractor URL in Mock 1 Q9.
- Labs were not run end to end: nothing was created in Azure, Azure DevOps or GitHub while writing this.
