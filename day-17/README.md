# Day 17 | Thu 10 Dec 2026 (IST): Revision (Pipelines 35–40% re-drill, instrumentation KQL top-up, weak-area review)

- [lesson.md](lesson.md): concepts and labs.
  - **Concepts (revision):**
    - Azure Pipelines vs GitHub Actions side by side (hierarchy, order, conditions, compute, reuse, gates, secretless sign-in) and when to pick each, including the hybrid GitHub repo + Azure Pipelines GitHub App.
    - Agents and runners decision tree: Microsoft-hosted, self-hosted (v5 agent), **Managed DevOps Pools**, GitHub standard/larger/self-hosted runners, plus traps.
    - Trigger rules side by side; expression timing (`${{ }}` / `$[ ]` / `$( )`); **output-variable syntax** including runOnce deployment jobs; template vs `extends` vs reusable workflow vs composite action.
    - Environments, approvals and checks (check order, timeouts, plan limits, exclusive lock vs `concurrency`).
    - Deployment strategy decision tree, slot facts, deployment-job hooks, ordering, hotfix and resiliency; IaC (what-if, deployment stacks, lint gate, AVM); pipeline health, cost and retention; GitHub Agentic Workflows recap.
    - **KQL top-up:** health per operation, `bin` trends, `make-series` anomalies, joins, `next()`, sampling-aware `sum(ItemCount)` / `percentilew`, natural language options.
    - **Weak-area sweep** (one trap per line across Boards, metrics, MCP, branching/rulesets, migration, Git recovery, packages, WIF/OIDC, tokens, Key Vault, GHAS/GHAzDO, Defender) and what changed recently (Sprints 282/283, Actions log secret scanning GA).
  - Mermaid diagrams: revision map, agent/runner decision tree, checks flow (ADO vs GitHub), deployment-strategy decision tree, KQL decision map, lab overview.
  - **Labs 0, A–D (all ₹0):**
    - 0: `rg-az401-day17` + deployer identity `id-az401-d17` with Contributor on the RG only.
    - A: Azure DevOps **WIF** service connection → environments `az401-d17-dev` / `az401-d17-prod` (**Approval** check) → `az401-day17-cicd` (Build → stage template ×2 → runOnce deployment jobs with Bicep what-if + deploy → output variable → smoke job) → **Preview API** shows compile-time removal of prod → approve → second run without prod.
    - B: GitHub `az401-lab-app` → environments `day17-dev` / `day17-prod` (**required reviewer**, branch rule, env vars) → two **OIDC** environment-subject credentials → `day17-cicd` calls the **reusable** `day17-deploy` twice → approve through the REST API.
    - C: seven **KQL drills** on the public demo workspace (pipeline failure rate and p95, flaky/recovery with `next()`, sampling-aware request health, trends, anomalies, request ↔ exception join, dependency p95) from PowerShell or bash.
    - D: **GitHub Agentic Workflow** "pipeline doctor" compiled with `gh aw compile --strict` (compile only).
  - User-run cleanup (Lab A and B pieces first, then `rg-az401-day17`), exam-trap rapid review and validation notes.
- [cheatsheet.md](cheatsheet.md): one-page summary
- [infographic.png](infographic.png): visual summary (regenerate with `python3 make_infographic.py`)
- [practice-questions.md](practice-questions.md): 5 exam-style questions with answers

**Validation (10 Dec 2026):**
- Mermaid ×6 rendered with `mmdc`.
- `actionlint` + `shellcheck`, PowerShell parser and `bash -n` all pass on the lesson code.
- `bicep lint`/`build` OK and `gh aw compile --strict` OK.
- K1–K7 ran on the demo workspace.
- Links: 164/165 returned HTTP 200; `aka.ms/LADemo` needs a portal sign-in.
- Labs were not run end to end: nothing was created in Azure, Azure DevOps or GitHub while writing this.
