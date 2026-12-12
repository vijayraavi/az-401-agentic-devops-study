# Day 19 | Sat 12 Dec 2026 (IST): Final revision, exam logistics and 30-question rapid fire

- [lesson.md](lesson.md): final-day guide.
  - **Concepts:** what the exam is (study guide re-checked, unchanged), domain-weight map, final-day review strategy, one-screen recap of all five domains, test-centre logistics (ID, arrival, check-in, breaks, Microsoft Learn in the exam, beta results, reschedule rules) with sources, time management, question-type tactics, trap decision tree, "what changed lately" box (GitHub and Azure DevOps changelogs, 20 Nov–11 Dec 2026).
  - Mermaid diagrams (5): domain-weight map, final-day review plan, exam-day timeline, question tactics, trap decision tree.
  - **Labs 0, A–C (+ optional D), all ₹0 and read-only:**
    - 0: toolchain and sign-in check, scratch folder.
    - A: Azure DevOps: list pipelines and runs (optional single re-run), inspect service connections (WIF vs secret, issuer/subject), environment checks by REST, branch policies on `main`.
    - B: GitHub (`gh api`): OIDC subject customization, rulesets and effective rules on `main`, environments, default `GITHUB_TOKEN` permissions and secret-scanning status.
    - C: KQL on the free demo workspace: failure rate with `sum(ItemCount)`, weighted p95 with `percentilew`, failing dependencies.
    - D (optional): list leftover `rg-az401*` resource groups, **list only**.
- [cheatsheet.md](cheatsheet.md): one-page night-before sheet (all domains + exam day).
- [practice-questions.md](practice-questions.md): final 30-question rapid fire (11 Pipelines, 5 Processes, 5 Security, 5 Instrumentation, 4 Source control; correct letters A 8 · B 7 · C 7 · D 8). **Q1–Q5 are the five practice questions of the day.**
- [infographic.png](infographic.png): exam-day plan, domain weights and top traps (regenerate with `python3 make_infographic.py`).

**Validation (12 Dec 2026):**
- Mermaid ×5 rendered with `mmdc`; PowerShell parser (17 blocks) and `bash -n` (24 blocks) pass.
- GitHub reads in Lab B and the three KQL queries in Lab C were run read-only. The `az`-based steps (Labs 0, A, D) were not run on the authoring machine.
- Documentation links in the Day 19 files returned HTTP 200 (API endpoints and placeholders excluded).
- Nothing was created in Azure, Azure DevOps or GitHub while writing this.

See [../PLAN.md](../PLAN.md) and the [AZ-401 study guide](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/az-401).
