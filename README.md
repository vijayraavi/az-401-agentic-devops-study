# AZ-401 Agentic DevOps Study (Vijay Raavi)

Study notes for **Exam AZ-401: Designing and Implementing Microsoft Agentic DevOps Solutions (beta)**. It's the exam for **Microsoft Certified: Agentic DevOps Engineer Expert (beta)**.

- **Exam date:** Sunday **13 Dec 2026, 1:30 PM IST**
- **Study window:** Tue 24 Nov → Sat 12 Dec 2026 (19 days)
- **Passing score:** 700. Beta exams aren't scored right away. ([exam page](https://learn.microsoft.com/en-us/credentials/certifications/exams/az-401/))
- **Official learning paths / practice assessment:** not available yet for this beta ([exam page](https://learn.microsoft.com/en-us/credentials/certifications/exams/az-401/))
- **Preview features:** "Most questions cover features that are GA. The exam may contain questions on Preview features if those features are commonly used." ([study guide](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/az-401))
- **Detailed plan:** [PLAN.md](PLAN.md) (also copied below)

## Skills measured (official)

Source: [AZ-401 study guide, Microsoft Learn](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/az-401). Fetched 24 Nov 2026.

| # | Domain | Weight | Sub-skill groups (from the study guide) |
|---|---|---|---|
| 1 | Design and implement processes and communications | **15–20%** | Design traceability and flow of work. Design and implement success metrics for DevOps (AI-assisted queries). Configure collaboration and communication: docs with AI, requirements for agents/skills/loops, **Azure DevOps MCP server & GitHub MCP server**, webhooks, Boards↔GitHub via MCP |
| 2 | Design and implement a source control strategy | **10–15%** | Branching strategies for Azure DevOps and GitHub (trunk, feature, release, Git worktree, Git flow, GitHub flow; PR workflows; branch policies and protection rules, including for GitHub Copilot). Configure and manage repositories (permissions, tags, traceability, Git hooks, ADO→GitHub migration, recovering/removing data) |
| 3 | Design and implement build and release pipelines | **35–40%** | Package management (Azure Artifacts, GitHub Packages, feeds/views/upstreams, SemVer/CalVer). Testing strategy and quality/release gates with Copilot + MCP. Azure Pipelines and GitHub Actions (runners/agents, triggers, multi-stage, templates, environments/approvals, **GitHub Agentic Workflows**). Deployments (blue-green, canary, ring, feature flags, slots, hotfix, resiliency). IaC & config management. Maintaining pipelines (health, flaky tests, optimisation, retention) |
| 4 | Design and implement a security and compliance plan | **15–20%** | AuthN/AuthZ (service principals vs managed identities, GitHub Apps/`GITHUB_TOKEN`/PATs, **secretless auth**, service connections, permissions, ADO teams). Sensitive info (Key Vault, secure files, GitHub secrets, leakage prevention). Scanning (GHAS, GHAS for Azure DevOps, Defender for Cloud DevOps security) |
| 5 | Implement an instrumentation strategy | **15–20%** | Monitoring for Azure DevOps and GitHub (dashboards, Azure Monitor/Log Analytics, GitHub insights, alerts). Monitor Azure workloads with AI agents (**Azure Copilot Observability Agent, Azure SRE Agent**). Analyze metrics with AI agents (infra/app performance, App Insights distributed tracing, Copilot agent logs, KQL/natural-language queries) |

The full sub-skill bullets are in the study guide link above. Build & release pipelines is the largest domain, so it gets 6 of the 16 learning days.

## Current-feature sources used in lessons

| Topic | Source |
|---|---|
| Azure DevOps **remote** MCP Server (GA; `https://mcp.dev.azure.com/{org}`; Entra-backed orgs only) | https://learn.microsoft.com/en-us/azure/devops/mcp-server/remote-mcp-server?view=azure-devops, https://devblogs.microsoft.com/devops/azure-devops-remote-mcp-server-ga/ |
| GitHub remote MCP server (`https://api.githubcopilot.com/mcp/`, toolsets, read-only) | https://github.com/github/github-mcp-server/blob/main/docs/remote-server.md |
| Copilot agents (cloud agent, agent mode, CLI, Copilot app) | https://docs.github.com/en/copilot/concepts/agent-capabilities/about-agents/about-github-copilot-agents |
| GitHub Agentic Workflows (`gh aw`, Markdown → `.lock.yml`, safe-outputs) | https://github.com/github/gh-aw, https://github.github.com/gh-aw/setup/cli/, https://github.blog/changelog/2026-10-28-github-agentic-workflows-generally-available/ |
| Azure Boards ↔ GitHub (`AB#` links and state transitions) | https://learn.microsoft.com/en-us/azure/devops/boards/github/link-to-from-github?view=azure-devops |
| Workload identity federation service connections | https://learn.microsoft.com/en-us/azure/devops/pipelines/library/connect-to-azure?view=azure-devops |
| GitHub Actions OIDC to Azure (`azure/login@v3`, immutable subject claims) | https://learn.microsoft.com/en-us/azure/developer/github/connect-from-azure-openid-connect, https://docs.github.com/en/actions/reference/security/oidc |
| Bicep deployment stacks + stack what-if (`az stack`, `az stack-whatif`), Azure Verified Modules | https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deployment-stacks, https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deployment-stacks-what-if, https://learn.microsoft.com/en-us/community/content/azure-verified-modules |
| Pipeline retention (Azure Pipelines project-level + leases; GitHub Actions retention incl. runs/checks since 1 Oct 2026) | https://learn.microsoft.com/en-us/azure/devops/pipelines/policies/retention?view=azure-devops, https://github.blog/changelog/2026-07-17-actions-retention-will-cover-checks-workflow-runs-and-statuses/ |
| Azure SRE Agent (GA) | https://learn.microsoft.com/en-us/azure/sre-agent/overview |
| Microsoft Foundry | https://learn.microsoft.com/en-us/azure/ai-foundry/ |
| Automating WIF service connections (`az devops service-endpoint create`, `creationMode: Manual`, Entra issuer; Azure DevOps issuer retires 1 Jul 2027) | https://learn.microsoft.com/en-us/azure/devops/pipelines/release/automate-service-connections?view=azure-devops |
| GitHub App installation tokens (`actions/create-github-app-token@v3`) and `GITHUB_TOKEN` permissions | https://docs.github.com/en/apps/creating-github-apps/authenticating-with-a-github-app/generating-an-installation-access-token-for-a-github-app, https://github.com/actions/create-github-app-token, https://docs.github.com/en/actions/concepts/security/github_token |
| Azure DevOps PATs (global PAT retirement, policies) and Microsoft Entra tokens | https://learn.microsoft.com/en-us/azure/devops/organizations/accounts/use-personal-access-tokens-to-authenticate?view=azure-devops, https://learn.microsoft.com/en-us/azure/devops/organizations/accounts/manage-pats-with-policies-for-administrators?view=azure-devops, https://learn.microsoft.com/en-us/azure/devops/cli/entra-tokens?view=azure-devops |
| Azure Key Vault RBAC default (API 2026-02-01; older API versions retire 27 Feb 2027), soft delete | https://learn.microsoft.com/en-us/azure/key-vault/general/access-control-default, https://learn.microsoft.com/en-us/azure/key-vault/general/soft-delete-overview |
| Key Vault in Azure Pipelines (linked variable groups, `AzureKeyVault@2`), secret variables, secure files | https://learn.microsoft.com/en-us/azure/devops/pipelines/library/link-variable-groups-to-key-vaults?view=azure-devops, https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/azure-key-vault-v2?view=azure-pipelines, https://learn.microsoft.com/en-us/azure/devops/pipelines/process/set-secret-variables?view=azure-devops, https://learn.microsoft.com/en-us/azure/devops/pipelines/library/secure-files?view=azure-devops |
| GitHub Actions secrets and environments, Key Vault in Actions | https://docs.github.com/en/actions/reference/security/secrets, https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments, https://learn.microsoft.com/en-us/azure/developer/github/github-actions-key-vault |
| Copilot cloud agent secrets and variables (Agents secrets, since 8 May 2026) | https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/customize-cloud-agent/configure-secrets-and-variables, https://github.blog/changelog/2026-05-08-more-flexible-secrets-and-variables-for-copilot-cloud-agent/ |
| GitHub Advanced Security products (Secret Protection $19 / Code Security $30 per active committer; free features on public repos), push protection | https://docs.github.com/en/get-started/learning-about-github/about-github-advanced-security, https://github.com/security/plans, https://docs.github.com/en/code-security/concepts/secret-security/push-protection |
| CodeQL default setup, Copilot Autofix, SARIF upload (REST) | https://docs.github.com/en/code-security/how-tos/find-and-fix-code-vulnerabilities/configure-code-scanning/configuring-default-setup-for-code-scanning, https://docs.github.com/en/code-security/concepts/code-scanning/copilot-autofix-for-code-scanning, https://docs.github.com/en/rest/code-scanning/code-scanning |
| Dependabot alerts/security updates and the dependency review action (`actions/dependency-review-action@v5`) | https://docs.github.com/en/code-security/concepts/supply-chain-security/about-dependabot-security-updates, https://docs.github.com/en/code-security/how-tos/secure-your-supply-chain/manage-your-dependency-security/configuring-the-dependency-review-action, https://github.com/actions/dependency-review-action/releases |
| GitHub Advanced Security for Azure DevOps (enablement, active-committer billing, CodeQL default/advanced setup, dependency scanning, Publish task, PR status checks) | https://learn.microsoft.com/en-us/azure/devops/repos/security/configure-github-advanced-security-features?view=azure-devops, https://learn.microsoft.com/en-us/azure/devops/repos/security/github-advanced-security-billing?view=azure-devops, https://learn.microsoft.com/en-us/azure/devops/repos/security/github-advanced-security-code-scanning?view=azure-devops, https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/sprint-282-update |
| Defender for Cloud DevOps security connectors (Azure DevOps, GitHub; foundational vs Defender CSPM; `az security security-connector` preview) | https://learn.microsoft.com/en-us/azure/defender-for-cloud/devops-support, https://learn.microsoft.com/en-us/azure/defender-for-cloud/quickstart-onboard-devops, https://learn.microsoft.com/en-us/azure/defender-for-cloud/quickstart-onboard-github, https://learn.microsoft.com/en-us/cli/azure/security/security-connector |
| Secret scanning for AI agents (GitHub MCP server `run_secret_scanning`, Copilot cloud agent security validation) | https://docs.github.com/en/code-security/how-tos/use-ghas-with-ai-coding-agents/scan-for-secrets-with-github-mcp-server, https://docs.github.com/en/copilot/concepts/agents/cloud-agent/risks-and-mitigations |
| Azure DevOps flow dashboards (Lead Time / Cycle Time / CFD widgets, field criteria, Dashboards REST) and pipeline Analytics reports | https://learn.microsoft.com/en-us/azure/devops/report/dashboards/cycle-time-and-lead-time?view=azure-devops, https://learn.microsoft.com/en-us/rest/api/azure/devops/dashboard/dashboards/create?view=azure-devops-rest-7.1, https://learn.microsoft.com/en-us/azure/devops/pipelines/reports/pipelinereport?view=azure-devops |
| Logs Ingestion API with Direct data collection rules (no DCE; Monitoring Metrics Publisher on the DCR; TLS 1.2+ since 1 Mar 2026) | https://learn.microsoft.com/en-us/azure/azure-monitor/logs/logs-ingestion-api-overview, https://learn.microsoft.com/en-us/azure/azure-monitor/data-collection/data-collection-endpoint-overview |
| Azure DevOps audit streaming to Azure Monitor Logs (`AzureDevOpsAuditing`, preview) | https://learn.microsoft.com/en-us/azure/devops/organizations/audit/auditing-streaming?view=azure-devops |
| GitHub Projects insights (current vs historical charts) and Actions Usage/Performance Metrics | https://docs.github.com/en/issues/planning-and-tracking-with-projects/viewing-insights-from-your-project/about-insights-for-projects, https://docs.github.com/en/actions/how-tos/administer/view-metrics |
| Log search alerts, action groups and Azure Monitor pricing; Azure Monitor dashboards with Grafana (free) | https://learn.microsoft.com/en-us/azure/azure-monitor/alerts/alerts-types, https://learn.microsoft.com/en-us/azure/azure-monitor/alerts/action-groups, https://azure.microsoft.com/en-us/pricing/details/monitor/, https://learn.microsoft.com/en-us/azure/azure-monitor/visualize/visualize-grafana-overview |
| Alerts for pipeline/workflow events (ADO notifications and service hooks, GitHub workflow-run notifications, `workflow_run`) | https://learn.microsoft.com/en-us/azure/devops/service-hooks/events?view=azure-devops, https://docs.github.com/en/actions/concepts/workflows-and-actions/notifications-for-workflow-runs, https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#workflow_run |
| Azure SRE Agent setup, run modes (Review/Autonomous; response plans default to Autonomous), permissions, audit (`customEvents`), AAU pricing (always-on until delete; 30-day evaluation), `az sre` CLI (preview) | https://learn.microsoft.com/en-us/azure/sre-agent/create-and-set-up, https://learn.microsoft.com/en-us/azure/sre-agent/run-modes, https://learn.microsoft.com/en-us/azure/sre-agent/audit-agent-actions, https://learn.microsoft.com/en-us/azure/sre-agent/pricing-billing, https://learn.microsoft.com/en-us/azure/sre-agent/evaluate, https://learn.microsoft.com/en-us/azure/sre-agent/get-started-cli |
| Azure Copilot Observability Agent (GA; chat, deep investigations, AAC billing; agent resource and autonomous operations preview) and Azure Copilot monitoring prompts | https://learn.microsoft.com/en-us/azure/azure-monitor/aiops/observability-agent-overview, https://learn.microsoft.com/en-us/azure/azure-monitor/aiops/observability-agent-deep-investigations, https://learn.microsoft.com/en-us/azure/azure-monitor/aiops/observability-agent-billing, https://learn.microsoft.com/en-us/azure/azure-monitor/aiops/observability-agent-resource, https://learn.microsoft.com/en-us/azure/copilot/get-monitoring-information |
| Application Insights with the Microsoft OpenTelemetry Distro (`microsoft-opentelemetry`), cloud role name/instance, distributed trace correlation, Application map | https://learn.microsoft.com/en-us/azure/azure-monitor/app/opentelemetry-enable, https://learn.microsoft.com/en-us/azure/azure-monitor/app/opentelemetry-configuration, https://learn.microsoft.com/en-us/azure/azure-monitor/app/data-model-complete, https://learn.microsoft.com/en-us/azure/azure-monitor/app/app-map |
| GitHub Copilot cloud agent session logs (Agents tab, `gh agent-task` preview), hooks, agentic audit log events | https://docs.github.com/en/copilot/how-tos/copilot-on-github/use-copilot-agents/manage-and-track-agents, https://docs.github.com/en/copilot/how-tos/use-copilot-agents/cloud-agent/use-cloud-agent-from-cli, https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/customize-cloud-agent/use-hooks, https://docs.github.com/en/copilot/reference/enterprise-administrators/agentic-audit-log-events |
| Azure Pipelines Preview API (expand templates/`${{ }}` without running), environment deployment records, runOnce deployment-job output variables | https://learn.microsoft.com/en-us/rest/api/azure/devops/pipelines/preview/preview?view=azure-devops-rest-7.1, https://learn.microsoft.com/en-us/rest/api/azure/devops/distributedtask/environmentdeployment-records/list?view=azure-devops-rest-7.1, https://learn.microsoft.com/en-us/azure/devops/pipelines/process/deployment-jobs?view=azure-devops |
| GitHub reusable workflows (calling-job keys, permissions, outputs), review pending deployments REST, Actions limits (30-day approval wait) | https://docs.github.com/en/actions/reference/workflows-and-actions/reusable-workflows, https://docs.github.com/en/rest/actions/workflow-runs#review-pending-deployments-for-a-workflow-run, https://docs.github.com/en/actions/reference/limits |
| Log Analytics demo workspace API (`DEMO_WORKSPACE` / `DEMO_KEY`), sampling-aware KQL (`ItemCount`, `percentilew`) | https://learn.microsoft.com/en-us/azure/azure-monitor/logs/api/access-api, https://learn.microsoft.com/en-us/kusto/query/percentiles-aggregation-function?view=microsoft-fabric, https://learn.microsoft.com/en-us/azure/azure-monitor/app/opentelemetry-sampling |
| Azure DevOps Sprints 282/283 (Copilot Cowork plugin, Agentic Autofix preview, GitHub Copilot app integration preview, Copilot Code Reviews for Azure Repos GA); secret scanning for Actions workflow logs GA (8 Dec 2026) | https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/sprint-282-update, https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/sprint-283-update, https://github.blog/changelog/2026-12-08-secret-scanning-alerts-for-github-actions-workflow-logs/ |

## Repo layout

```
README.md          overview + full plan
PLAN.md            day-by-day plan with weighting rationale
day-01 … day-17/   lesson.md, cheatsheet.md, infographic.png, practice-questions.md
day-18 … day-19/   README.md placeholder (date + topic), filled in on the day
```

## Full 19-day plan

### How the days are weighted
16 learning days + 3 revision/mock days. Learning days are split by the midpoint of each domain's weight:

| Domain | Official weight | Midpoint | Learning days | Share of 16 |
|---|---|---|---|---|
| Processes & communications | 15–20% | 17.5% | 3 (D1–D3) | 19% |
| Source control strategy | 10–15% | 12.5% | 2 (D4–D5) | 12.5% |
| Build & release pipelines | 35–40% | 37.5% | 6 (D6–D11) | 37.5% |
| Security & compliance | 15–20% | 17.5% | 3 (D12–D14) | 19% |
| Instrumentation | 15–20% | 17.5% | 2 (D15–D16) + ½ of D17 | ~15% |

Daily rhythm (~2–3 h): 30 min concepts → 60–90 min hands-on lab (Azure DevOps **and** GitHub) → 20 min cheat sheet → 15 min 5 practice questions → cleanup.
Lab commands are provided for **Windows PowerShell** and **Ubuntu (bash)**. YAML and other file contents stay the same in both.
Rules: YAML pipelines only (no classic release), workload identity federation / OIDC (no stored client secrets), Copilot cloud/coding agent + MCP, GitHub Agentic Workflows, Microsoft Foundry where relevant. Keep Azure spend near zero and clean up every lab.

### Day-by-day

| Day | Date (IST) | Domain | Topic | Key hands-on |
|---|---|---|---|---|
| 01 | Tue 24 Nov | Processes | Orientation + flow of work & traceability (plan→build→deploy→operate, Azure Boards, Boards↔GitHub `AB#` links, notifications) | ADO project + work items via `az boards`, work-item-linking branch policy, GitHub repo with Boards app + Actions traceability gate |
| 02 | Wed 25 Nov | Processes | Success metrics (DORA, cycle/lead time, KPIs→metrics), Analytics/OData & AI-assisted queries; documenting with Copilot (wiki, README, CHANGELOG, LICENSE, CODEOWNERS, releases, Mermaid diagrams) | Cycle-time widgets, Analytics query, Copilot-generated CHANGELOG + CODEOWNERS |
| 03 | Thu 26 Nov | Processes | Agentic collaboration: requirements for agents/skills/loops (custom instructions, AGENTS.md, custom agents), Azure DevOps remote MCP server, GitHub MCP server, webhooks/service hooks, Boards↔GitHub via MCP | `mcp.json` with ADO + GitHub MCP, service hook → webhook |
| 04 | Fri 27 Nov | Source control | Branching strategies (trunk, feature, release, Git worktree, Git flow, GitHub flow); PR workflows; ADO branch policies vs GitHub rulesets/branch protection; rules for Copilot agent PRs | Branch policies (`az repos policy`), GitHub ruleset, Copilot-authored PR review flow |
| 05 | Sat 28 Nov | Source control | Repo permissions, tags, traceability (coverage, quality, deep links), Git hooks, ADO→GitHub migration (GitHub Enterprise Importer), recovering/removing data (reflog, revert, `git filter-repo`) | pre-commit hook, `gh ado2gh` dry run, purge a secret from history |
| 06 | Sun 29 Nov | Pipelines | Package management: Azure Artifacts feeds, views, upstream sources vs GitHub Packages; SemVer vs CalVer; pipeline artifact versioning | Feed + `@Release` view, publish npm package from YAML & Actions |
| 07 | Mon 30 Nov | Pipelines | Testing strategy & quality/release gates (unit, integration, load); test tasks, test results, code coverage with Copilot + MCP | PublishTestResults/coverage in YAML; Actions test report; Copilot-generated tests |
| 08 | Tue 1 Dec | Pipelines | Azure Pipelines vs GitHub Actions; agent/runner infra (Microsoft-hosted, self-hosted, Managed DevOps Pools, larger runners, cost/licences); Azure Pipelines ↔ GitHub repos; trigger rules | Pipeline on a GitHub repo, path/branch filters, scheduled triggers |
| 09 | Wed 2 Dec | Pipelines | Multi-stage YAML, `dependsOn`/conditions, matrix/parallelism, templates, variables & variable groups, environments with checks/approvals; YAML via Copilot; **GitHub Agentic Workflows** (`gh aw`) | Template-based 3-stage pipeline with environment approval; first agentic workflow |
| 10 | Thu 3 Dec | Pipelines | Deployment strategies (blue-green, canary, ring, progressive exposure, feature flags, A/B), dependency ordering, slots/swap, rolling, hotfix path, resiliency; containers/binaries/scripts/DB tasks | App Service S1 slot swap (F1/B1 have no slots; cleanup same day), container deploy via OIDC |
| 11 | Fri 4 Dec | Pipelines | IaC & config management (Bicep, what-if, deployment stacks); maintaining pipelines (failure rate, duration, flaky tests, cost/time optimisation, retention) | Bicep deploy from YAML + Actions, retention policy settings, pipeline analytics |
| 12 | Sat 5 Dec | Security | AuthN/AuthZ: service principal vs managed identity, **workload identity federation** service connections, GitHub OIDC, GitHub Apps vs `GITHUB_TOKEN` vs PATs, ADO permissions/access levels/teams | WIF service connection + Actions `azure/login` with OIDC |
| 13 | Sun 6 Dec | Security | Sensitive info: Key Vault in Pipelines & Actions, secrets/keys/certs, secure files, GitHub secrets/environments, leakage prevention | Key Vault (RBAC) → variable group & Actions, log masking demo |
| 14 | Mon 7 Dec | Security | Scanning: GitHub Advanced Security & GHAS for Azure DevOps (dependency, code, secret scanning, push protection), Defender for Cloud DevOps security connectors | Enable CodeQL/secret scanning on lab repo, Defender DevOps connector (free foundational CSPM) |
| 15 | Tue 8 Dec | Instrumentation | Dashboards (flow, cycle time, MTTR, lead time), Azure Monitor/Log Analytics integration with ADO & GitHub, GitHub Insights charts, alerts for pipelines/Actions | Log Analytics workspace (small, cleanup), Projects insights chart, pipeline failure alert |
| 16 | Wed 9 Dec | Instrumentation | AI agents for ops: Azure SRE Agent, Azure Copilot observability agent; App Insights distributed tracing; CPU/mem/disk/network analysis; Copilot agent logs; KQL & natural-language queries | KQL drills, SRE Agent walkthrough (docs/demo), Copilot session logs |
| 17 | Thu 10 Dec | Revision | Weak-area review + pipelines (35–40%) re-drill + instrumentation KQL top-up | Re-run hardest labs from notes |
| 18 | Fri 11 Dec | Mock | Two timed mock exams (case-study style), review every miss against the study guide bullet | Mock 1 & 2 + error log |
| 19 | Sat 12 Dec | Revision | Light review of all cheat sheets, exam logistics (ID, Pearson VUE check-in), early night | Final 30-question rapid fire |

Exam: **Sun 13 Dec 2026, 1:30 PM IST**. Passing score 700 (beta results are not immediate) — https://learn.microsoft.com/en-us/credentials/certifications/exams/az-401/
