# Day 15 | Tue 8 Dec 2026 (IST): Instrumentation (flow, cycle time, lead time and time-to-recovery dashboards, Azure Monitor / Log Analytics integration with Azure DevOps and GitHub, GitHub Projects insights and Actions metrics, alerts for failed pipelines and workflows)

- [lesson.md](lesson.md): concepts and labs.
  - **Concepts:**
    - Dashboards: Lead Time vs Cycle Time vs CFD, field criteria for an incident-recovery (P1 bug) view, team vs project dashboards and the Dashboards REST API, the pipeline Analytics tab.
    - Azure Monitor integration: custom `_CL` table → **Direct DCR** (no DCE unless Private Link) with `transformKql` → **Logs Ingestion API** (Monitoring Metrics Publisher on the DCR, WIF/OIDC, no secrets); Azure DevOps **audit streams** (`AzureDevOpsAuditing`, preview); GitHub Enterprise audit log streaming.
    - GitHub: Projects insights **current** (X-axis, Group by, Y-axis sum of a number field) vs **historical** (X-axis Time, Burn up) charts; Actions Usage/Performance Metrics and who can see them; `gh project item-edit --field/--value` (gh 2.97.0+).
    - Alerts: ADO notification subscriptions and `run-state-changed` service hooks, GitHub failed-workflow notifications and `workflow_run`/`workflow_job` webhooks, central **log search alert + action group**, pricing by evaluation frequency, daily cap side effects, Azure Monitor dashboards with Grafana (free, GA).
    - Agents and MCP (Azure MCP Server Log Analytics tools, GitHub MCP `actions` toolset), scenario → tool table, recent changes table.
  - Mermaid diagrams.
  - **Labs 0, A–C:**
    - 0 (₹0): `rg-az401-day15` → Log Analytics workspace (30-day retention, daily cap) → `DevOpsRuns_CL` → Direct DCR with result normalization → managed identity with Monitoring Metrics Publisher → test record from your shell.
    - A (₹0): Azure DevOps flow + incident work items → **DevOps health** team dashboard (REST + Build History, Cycle Time, P1 Lead Time, CFD, Markdown) → WIF service connection → `az401-day15-telemetry` pipeline posting every run (`condition: always()`, `Agent.JobStatus`) → *A build fails* notification + run-state-changed service hook.
    - B (₹0): public repo `vijayraavi/az401-day15-monitoring` → user project with Points field → current and historical insights charts → environment + OIDC federated credential → `Day 15 CI` + `workflow_run` telemetry workflow → failed-workflow notifications and Actions Performance Metrics.
    - C (≈ ₹1.50/day while the rule is enabled): action group (email) → one 15-minute log search alert for failed runs from both platforms → failure-rate, hourly and time-to-recover KQL → Azure Monitor dashboard with Grafana → optional ADO audit stream and MCP prompts.
  - User-run cleanup (disable/delete the alert rule first; pipeline, service connection, branch, dashboard, subscriptions, project, repo, federated credentials, then `rg-az401-day15` with optional workspace `--force`) and cost notes.
- [cheatsheet.md](cheatsheet.md): one-page summary
- [infographic.png](infographic.png): visual summary (regenerate with `python3 make_infographic.py`)
- [practice-questions.md](practice-questions.md): 5 exam-style questions with answers
