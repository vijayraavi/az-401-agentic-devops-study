# Day 15 (Tue 8 Dec 2026): Instrumentation for Azure DevOps and GitHub: flow and recovery dashboards, Azure Monitor / Log Analytics integration (Logs Ingestion API, data collection rules, audit streaming), GitHub Projects insights and Actions metrics, and alerts for failed pipelines and workflows

**Domain 5: Implement an instrumentation strategy (15–20%)**
Study-guide bullets covered today ([source](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/az-401)):
- *Configure monitoring for Azure DevOps and GitHub platforms*
  - Design dashboards, including flow of work, cycle time, time to recovery, and lead time
  - Configure Azure Monitor and Log Analytics to integrate with Azure DevOps and GitHub
  - Configure monitoring in GitHub, including enabling GitHub insights and creating and configuring charts
  - Configure alerts for events in Azure Pipelines and GitHub Actions

Tomorrow (Day 16) covers the rest of the domain: Azure SRE Agent, Azure Copilot observability agent, Application Insights distributed tracing, Copilot agent logs and the KQL / natural-language deep dive ([PLAN.md](../PLAN.md)). Today stays on the **DevOps platform itself**: how work and pipelines are measured, where that telemetry lands in Azure Monitor, and who gets told when a pipeline breaks. Day 2 already built the flow widgets (Lead Time, Cycle Time, CFD, Velocity) and the OData queries, and Day 11 looked at pipeline health reports. Today reuses those ideas and wires them into Azure Monitor.

Time box: about 3 h 15 min (45 min concepts, about 2 h 10 min labs, 20 min cheat sheet + questions).
Lab assets reused: the Entra-backed Azure DevOps organization and project **`az401-lab`** (Day 1) with its Azure Repos repo `az401-lab`, the free Microsoft-hosted parallel job (Day 6), the workload identity federation pattern from Day 12, your GitHub account `vijayraavi` with GitHub CLI, and your MCT Azure subscription. Today's labs create **new, throwaway** resources: resource group `rg-az401-day15` (workspace, data collection rule, managed identity, action group, alert rule), branch `day15-instrumentation` and pipeline `az401-day15-telemetry` in Azure DevOps, and a new **public** repo `vijayraavi/az401-day15-monitoring` plus a user project on GitHub.

> **Cost today (you run everything yourself; nothing was created, changed or deleted in your Azure subscription, Azure DevOps org or GitHub account while this lesson was written).**
> - **Log Analytics ingestion: ₹0 in practice.** Analytics Logs ingestion includes the **first 5 GB per billing account per month free** ([Azure Monitor pricing](https://azure.microsoft.com/en-us/pricing/details/monitor/)); after that the Central India retail price is **₹299.17 per GB** (Azure Retail Prices API, read 8 Dec 2026, [retail prices API](https://learn.microsoft.com/en-us/rest/api/cost-management/retail-prices/azure-retail-prices)). The labs send a few dozen rows (kilobytes). Analytics Logs include 31 days of retention at no extra cost ([cost logs](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/cost-logs)). Lab 0 also sets a **daily cap** as a safety net ([daily cap](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/daily-cap)).
> - **Log search alert rule: ≈ ₹46 per month** if left running. Rules are billed by evaluation frequency; the 15-minute meter is ₹46.45 per rule per month in Central India (retail API, read 8 Dec 2026; about ₹1.50 per day, best-effort proration), versus ₹139.36 at 5 minutes and ₹278.73 at 1 minute. Disabled rules aren't charged ([Azure Monitor pricing](https://azure.microsoft.com/en-us/pricing/details/monitor/)).
> - **Action group email: ₹0.** The first 1,000 emails per month are free (retail API meter *Emails*, read 8 Dec 2026).
> - **Managed identity, data collection rule, custom table: ₹0.** Managed identities have no extra cost ([managed identities](https://learn.microsoft.com/en-us/entra/identity/managed-identities-azure-resources/overview)); log processing in the Azure Monitor pipeline is included in Analytics Logs ingestion ([Azure Monitor pricing](https://azure.microsoft.com/en-us/pricing/details/monitor/)).
> - **Azure Monitor dashboards with Grafana: ₹0** ("no cost and no configuration", [Grafana options](https://learn.microsoft.com/en-us/azure/azure-monitor/visualize/visualize-grafana-overview)).
> - **Azure DevOps and GitHub: ₹0.** The free Microsoft-hosted parallel job (Day 6) runs the pipeline; standard GitHub-hosted runners are free in public repositories ([Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions)); environments are available for public repos on GitHub Free ([manage environments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)).
>
> Expected total: **about ₹2** for one day with the alert rule enabled; **₹0** if you disable the rule when you finish. Your ₹8,000 monthly limit isn't at risk.

> **Note on the exam.** The study guide says most questions cover GA features, with preview features possible if commonly used ([study guide](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/az-401)). Azure DevOps **auditing** (and therefore audit streaming) is still labelled **public preview** ([audit streaming](https://learn.microsoft.com/en-us/azure/devops/organizations/audit/auditing-streaming?view=azure-devops)). Schemaless ingestion for the Logs Ingestion API is **preview** ([Logs Ingestion API](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/logs-ingestion-api-overview)). Everything else used today is GA.

---

## 1. Concepts

### 1.1 Today's skills on one map

```mermaid
flowchart LR
    R["Day 15<br/>Instrumentation"]:::root
    R --> D["DASHBOARDS<br/>flow · cycle time · lead time<br/>time to recovery"]:::dash
    R --> ADO["AZURE DEVOPS<br/>widgets · Analytics · pipeline reports<br/>notifications · service hooks · audit stream"]:::ado
    R --> GH["GITHUB<br/>Projects insights charts<br/>Actions usage/performance metrics<br/>notifications · webhooks"]:::gh
    R --> AM["AZURE MONITOR<br/>Log Analytics workspace<br/>Logs Ingestion API + DCR"]:::mon
    R --> AL["ALERTS<br/>log search alert rule<br/>action group (email)"]:::alert
    R --> AG["AGENTS / MCP<br/>Azure MCP Server logs query<br/>GitHub MCP actions toolset"]:::agent
    classDef root fill:#2d3436,stroke:#fdcb6e,stroke-width:3px,color:#ffffff
    classDef dash fill:#6c5ce7,stroke:#3d2f9e,color:#ffffff
    classDef ado fill:#0078d4,stroke:#004e8c,color:#ffffff
    classDef gh fill:#24292f,stroke:#8b949e,color:#ffffff
    classDef mon fill:#00b894,stroke:#006b56,color:#ffffff
    classDef alert fill:#d63031,stroke:#7f1d1d,color:#ffffff
    classDef agent fill:#00cec9,stroke:#008080,color:#2d3436
```

### 1.2 Designing dashboards: which metric answers which question

The exam bullet names four things a dashboard must show. Each one has a **native** home on each platform, and a **central** home in Azure Monitor when you want one view across both.

| Metric | Definition (source) | Azure DevOps native | GitHub native | Central (Azure Monitor) |
|---|---|---|---|---|
| **Flow of work** | How items move through states; WIP and bottlenecks ([CFD](https://learn.microsoft.com/en-us/azure/devops/report/dashboards/cumulative-flow?view=azure-devops)) | **Cumulative Flow Diagram** widget (Team) | Projects **insights**: current chart by Status; historical chart with X-axis **Time** ([about insights](https://docs.github.com/en/issues/planning-and-tracking-with-projects/viewing-insights-from-your-project/about-insights-for-projects)) | Not needed; keep work flow in Boards/Projects |
| **Cycle time** | First time an item enters an **In Progress** state → reaches **Completed** ([lead/cycle time](https://learn.microsoft.com/en-us/azure/devops/report/dashboards/cycle-time-and-lead-time?view=azure-devops)) | **Cycle Time (Analytics)** widget | No built-in widget; approximate with historical charts, or compute from issue timestamps | Optional |
| **Lead time** | Item **created** → **Completed** ([lead/cycle time](https://learn.microsoft.com/en-us/azure/devops/report/dashboards/cycle-time-and-lead-time?view=azure-devops)). DORA's *change lead time* is commit → running in production ([DORA metrics](https://dora.dev/guides/dora-metrics/)) | **Lead Time (Analytics)** widget; pipeline runs for change lead time | Burn-up chart in Projects insights; Actions run timestamps | Pipeline/workflow run records |
| **Time to recovery** | DORA now calls it **failed deployment recovery time** (replaced MTTR) ([DORA metrics](https://dora.dev/guides/dora-metrics/)) | Lead Time widget filtered to **Bug** with **field criteria** (for example Priority = 1 for incidents) ([lead/cycle time](https://learn.microsoft.com/en-us/azure/devops/report/dashboards/cycle-time-and-lead-time?view=azure-devops)); **Build History** widget | Actions **Performance Metrics** (failure rate, run time) ([Actions metrics](https://docs.github.com/en/actions/concepts/metrics)) | KQL over run records: failed run → next successful run (Lab C) |

Design rules you can apply in any scenario question:
1. **Pick the widget by its start event.** Cycle time starts at the first *In Progress* state, lead time at *creation*. Reactivated items keep the first start and the final completion ([lead/cycle time](https://learn.microsoft.com/en-us/azure/devops/report/dashboards/cycle-time-and-lead-time?view=azure-devops)).
2. **Team vs project dashboards.** Team dashboards are owned by team admins and edited by team members; project dashboards control editors explicitly. Every project gets a default team dashboard called **Overview**, and there's a limit of **500 dashboards per project** ([dashboards](https://learn.microsoft.com/en-us/azure/devops/report/dashboards/dashboards?view=azure-devops)).
3. **Widgets show only what the viewer may see.** Query-based widgets respect area-path permissions of the signed-in user, and the Analytics widgets need Boards and Analytics enabled ([dashboards](https://learn.microsoft.com/en-us/azure/devops/report/dashboards/dashboards?view=azure-devops)).
4. **Pipeline health has its own reports.** Each pipeline's **Analytics** tab gives *Pipeline pass rate* (with top failing tasks), *Pipeline duration* and *Test failures*, defaulting to 14 days with date and branch filters ([pipeline reports](https://learn.microsoft.com/en-us/azure/devops/pipelines/reports/pipelinereport?view=azure-devops)). The **Build History** and **Test Results Trend (Advanced)** widgets put that on a dashboard ([widget catalog](https://learn.microsoft.com/en-us/azure/devops/report/dashboards/widget-catalog?view=azure-devops)).
5. **Go central only when you need cross-platform views, long retention, KQL or alerting.** That's what Azure Monitor adds (sections 1.4–1.6).

### 1.3 Azure DevOps monitoring building blocks

| Block | What it gives you | Key facts | Source |
|---|---|---|---|
| **Dashboards + widgets** | Team/project views | Widget categories: Analytics, Build, Project, Release, Team(s), User. Boards widgets: Burndown, Burnup, CFD, Cycle Time, Lead Time, Sprint Burndown, Velocity, Query Tile/Results. Pipelines: Build History, Deployment status, Release Pipeline Overview, Requirements quality. Test: Test Results Trend (Advanced) | [widget catalog](https://learn.microsoft.com/en-us/azure/devops/report/dashboards/widget-catalog?view=azure-devops) |
| **Dashboards REST API** | Automate dashboards | `POST https://dev.azure.com/{org}/{project}/{team}/_apis/dashboard/dashboards?api-version=7.1-preview.3`; widgets via `…/dashboards/{id}/widgets?api-version=7.1-preview.2`; widget type catalog `…/_apis/dashboard/widgettypes?$scope=project_Team` | [Dashboards - Create](https://learn.microsoft.com/en-us/rest/api/azure/devops/dashboard/dashboards/create?view=azure-devops-rest-7.1), [Widgets - Create](https://learn.microsoft.com/en-us/rest/api/azure/devops/dashboard/widgets/create?view=azure-devops-rest-7.1), [Widget Types](https://learn.microsoft.com/en-us/rest/api/azure/devops/dashboard/widget-types/get-widget-types?view=azure-devops-rest-7.1) |
| **Analytics (OData, Power BI)** | Custom reporting | Day 2 (flow) and Day 11 (pipeline health) | [what is Analytics](https://learn.microsoft.com/en-us/azure/devops/report/powerbi/what-is-analytics?view=azure-devops) |
| **Notifications** | Email to people/teams | Team/project subscription templates include **Build completes**, **Build fails**, *Run stage waiting for approval*, *Deployment completes* | [about notifications](https://learn.microsoft.com/en-us/azure/devops/organizations/notifications/about-notifications?view=azure-devops) |
| **Service hooks** | Push events to other services | Pipeline events: `ms.vss-pipelines.run-state-changed-event` (filters `pipelineId`, `runStateId`, `runResultId` = Canceled/Failed/Succeeded), `ms.vss-pipelines.stage-state-changed-event`, approval events; classic `build.complete` | [service hook events](https://learn.microsoft.com/en-us/azure/devops/service-hooks/events?view=azure-devops), Day 3 |
| **Audit streaming** (preview) | Org audit events to a SIEM | Targets: **Splunk**, **Azure Monitor Logs** (table **`AzureDevOpsAuditing`**), **Azure Event Grid**; Entra-backed orgs only; batches every 30 minutes or less; two streams per target type; needs PCA or *Manage audit streams* + *View audit log*; the in-product audit log keeps 90 days | [audit streaming](https://learn.microsoft.com/en-us/azure/devops/organizations/audit/auditing-streaming?view=azure-devops) |
| **Checks: Query Azure Monitor alerts** | Use monitoring as a deployment gate | Dynamic check on an environment/resource; succeeds only if no alert rules are active when evaluated; re-evaluates on an interval until timeout | [approvals and checks](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops) |

### 1.4 GitHub monitoring building blocks

| Block | What it gives you | Key facts | Source |
|---|---|---|---|
| **Projects insights** | Charts over project items | **Current charts** (group by any field; Y-axis can sum/average/min/max a **number** field) and **historical charts** (set **X-axis = Time**; default **Burn up**: Open / Completed / Not planned / Closed PRs). Charts are saved with filters and visible to anyone who can view the project. Archived or deleted items aren't tracked | [about insights](https://docs.github.com/en/issues/planning-and-tracking-with-projects/viewing-insights-from-your-project/about-insights-for-projects), [creating charts](https://docs.github.com/en/issues/planning-and-tracking-with-projects/viewing-insights-from-your-project/creating-charts), [configuring charts](https://docs.github.com/en/issues/planning-and-tracking-with-projects/viewing-insights-from-your-project/configuring-charts) |
| **Repository Insights** | Pulse, contributors, traffic, dependency graph, network | Pulse defaults to 7 days; private-repo graphs need Pro/Team/Enterprise | [Pulse](https://docs.github.com/en/repositories/viewing-activity-and-data-for-your-repository/viewing-a-summary-of-repository-activity), [repository graphs](https://docs.github.com/en/repositories/viewing-activity-and-data-for-your-repository/about-repository-graphs) |
| **Actions usage + performance metrics** | Minutes; run time, queue time, failure rate | Org and repo **Insights → Actions Usage/Performance Metrics**; tabs Workflows, Jobs, Repositories, Runtime OS, Runner type; periods up to *Last year* or a custom 100-day range; UTC days; CSV export. Org-level access = owners or the custom role permission **View organization Actions metrics**; repo-level = base repository role | [about metrics](https://docs.github.com/en/actions/concepts/metrics), [view metrics](https://docs.github.com/en/actions/how-tos/administer/view-metrics) |
| **Notifications** | Personal alerts for runs you triggered | Settings → Notifications → System → Actions: On GitHub / Email, **Only notify for failed workflows**; scheduled-workflow notifications go to the user who last changed the cron | [manage Actions notifications](https://docs.github.com/en/subscriptions-and-notifications/how-tos/managing-github-actions-notifications), [workflow run notifications](https://docs.github.com/en/actions/concepts/workflows-and-actions/notifications-for-workflow-runs) |
| **Webhooks / `workflow_run`** | Push run events | Webhook events `workflow_run` and `workflow_job`; the **`workflow_run` trigger** runs a privileged follow-up workflow when another one is requested/in progress/completed, only from the **default branch**, max **3 levels** of chaining | [webhook events](https://docs.github.com/en/webhooks/webhook-events-and-payloads), [events that trigger workflows](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows) |
| **Audit log streaming** (Enterprise) | Enterprise audit + Git events | Enterprise owners; targets include **Azure Blob Storage** and **Azure Event Hubs** (plus S3, Datadog, GCS, Splunk); Copilot agent session events (preview) | [stream the audit log](https://docs.github.com/en/enterprise-cloud@latest/admin/monitoring-activity-in-your-enterprise/reviewing-audit-logs-for-your-enterprise/streaming-the-audit-log-for-your-enterprise) |

"Enabling GitHub insights" in practice means: give people access (project visibility, repository role, or the **View organization Actions metrics** custom-role permission) and create the charts you want. There's no separate switch for Projects insights ([about insights](https://docs.github.com/en/issues/planning-and-tracking-with-projects/viewing-insights-from-your-project/about-insights-for-projects), [about metrics](https://docs.github.com/en/actions/concepts/metrics)).

### 1.5 Azure Monitor and Log Analytics: the integration patterns

```mermaid
flowchart LR
    subgraph SRC["Sources"]
      AP["Azure Pipelines run<br/>AzureCLI@2 + WIF"]:::ado
      GA["GitHub Actions run<br/>workflow_run + OIDC"]:::gh
      AU["ADO audit stream<br/>(preview)"]:::ado
      GE["GitHub Enterprise<br/>audit stream"]:::gh
    end
    AP -->|"Logs Ingestion API<br/>Bearer token (monitor.azure.com)"| DCR
    GA -->|"Logs Ingestion API"| DCR
    DCR["Data collection rule<br/>kind: Direct<br/>stream + transformKql"]:::dcr --> T["DevOpsRuns_CL<br/>custom table"]:::law
    AU -->|"Azure Monitor Logs target"| T2["AzureDevOpsAuditing"]:::law
    GE -->|"Event Hubs / Blob"| EH["Event Hubs → your pipeline"]:::other
    T --> Q["KQL · Grafana dashboards<br/>workbooks"]:::viz
    T --> AR["Log search alert rule"]:::alert --> AGR["Action group<br/>email / webhook / Logic App"]:::alert
    classDef ado fill:#0078d4,stroke:#004e8c,color:#ffffff
    classDef gh fill:#24292f,stroke:#8b949e,color:#ffffff
    classDef dcr fill:#fdcb6e,stroke:#b7791f,color:#2d3436
    classDef law fill:#00b894,stroke:#006b56,color:#ffffff
    classDef viz fill:#6c5ce7,stroke:#3d2f9e,color:#ffffff
    classDef alert fill:#d63031,stroke:#7f1d1d,color:#ffffff
    classDef other fill:#636e72,stroke:#2d3436,color:#ffffff
```

**Log Analytics workspace.** The data store for Azure Monitor Logs. Each workspace is billed separately; tables have a plan (**Analytics**, **Basic**, **Auxiliary**) ([workspace overview](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/log-analytics-workspace-overview), [cost logs](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/cost-logs)). A **daily cap** stops billable collection for Analytics/Basic tables for the rest of the day once reached; that also blinds your alerts, so treat it as a safety net, not a budget tool ([daily cap](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/daily-cap)). In the CLI, `--quota` is the cap in GB (minimum 0.023, default −1 = unlimited) and `--retention-time` defaults to 30 days ([az monitor log-analytics workspace](https://learn.microsoft.com/en-us/cli/azure/monitor/log-analytics/workspace?view=azure-cli-latest)). A deleted workspace stays soft-deleted (recoverable) for **14 days**; `--force` deletes it permanently ([delete workspace](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/delete-workspace)).

**Logs Ingestion API (the modern way to push custom data).** You need four things ([Logs Ingestion API](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/logs-ingestion-api-overview)):
1. A **table** that already exists: a custom table must end in **`_CL`**; reserved column names include `TenantId`, `Type`, `Title`, `id`, `_ResourceId`. Create it with `az monitor log-analytics workspace table create … --plan Analytics --columns TimeGenerated=datetime …` ([create a custom table](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/create-custom-table)).
2. A **data collection rule (DCR)** with `streamDeclarations` (incoming shape), `destinations` (workspace), and `dataFlows` (`streams` → `outputStream: Custom-<table>_CL`, plus `transformKql`, where `source` means "pass through"). Same region as the workspace ([Logs Ingestion API](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/logs-ingestion-api-overview)). Transformations support a subset of KQL, including `extend`, `case`, `tolower`, `in` ([transformation KQL](https://learn.microsoft.com/en-us/azure/azure-monitor/data-collection/data-collection-transformations-kql)).
3. An **endpoint**: a DCR created with **`"kind": "Direct"`** gets its own **`properties.endpoints.logsIngestion`** URL (since 31 Mar 2024). You need a separate **data collection endpoint (DCE)** only for **Private Link** or older DCRs without the endpoint ([Logs Ingestion API](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/logs-ingestion-api-overview), [DCE overview](https://learn.microsoft.com/en-us/azure/azure-monitor/data-collection/data-collection-endpoint-overview), [DCR structure](https://learn.microsoft.com/en-us/azure/azure-monitor/data-collection/data-collection-rule-structure)).
4. An **identity with `Monitoring Metrics Publisher` on the DCR**, getting an Entra token for **`https://monitor.azure.com`**. Microsoft recommends a managed identity on Azure compute and **workload identity federation** outside Azure ([Logs Ingestion API](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/logs-ingestion-api-overview)), which is exactly what Azure Pipelines (WIF service connection) and GitHub Actions (OIDC) give you.

The call: `POST {endpoint}/dataCollectionRules/{dcrImmutableId}/streams/{streamName}?api-version=2023-01-01` with a JSON **array**; success is **HTTP 204** ([Upload](https://learn.microsoft.com/en-us/rest/api/ingestion/upload/upload?view=rest-ingestion-2023-01-01)). The API enforces TLS 1.2+ since 1 Mar 2026 ([Logs Ingestion API](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/logs-ingestion-api-overview)). It replaces the legacy **HTTP Data Collector API** (workspace-key auth) ([DCR overview](https://learn.microsoft.com/en-us/azure/azure-monitor/data-collection/data-collection-rule-overview)).

**Other integrations to recognise:**
- **Azure DevOps audit stream → Azure Monitor Logs** (`AzureDevOpsAuditing`), or Event Grid / Splunk ([audit streaming](https://learn.microsoft.com/en-us/azure/devops/organizations/audit/auditing-streaming?view=azure-devops)).
- **GitHub Enterprise audit log streaming → Azure Event Hubs or Blob Storage** ([stream the audit log](https://docs.github.com/en/enterprise-cloud@latest/admin/monitoring-activity-in-your-enterprise/reviewing-audit-logs-for-your-enterprise/streaming-the-audit-log-for-your-enterprise)).
- **Azure Monitor → Azure Pipelines**: the *Query Azure Monitor alerts* check blocks a stage while alerts are active ([approvals and checks](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops)).
- **Visualise**: **Azure Monitor dashboards with Grafana** (GA, in the portal, no cost; data sources include Azure Monitor Logs) or Azure Managed Grafana when you need Grafana alerts, reports or external data sources ([Grafana options](https://learn.microsoft.com/en-us/azure/azure-monitor/visualize/visualize-grafana-overview), [use Grafana dashboards](https://learn.microsoft.com/en-us/azure/azure-monitor/visualize/visualize-use-grafana-dashboards)).

### 1.6 Alerts for Azure Pipelines and GitHub Actions: pick the right channel

```mermaid
flowchart TB
    E["Pipeline / workflow run fails"]:::evt
    E --> P1["Personal<br/>ADO: personal notification<br/>GitHub: Only notify for failed workflows"]:::pers
    E --> P2["Team, one platform<br/>ADO: team/project subscription 'Build fails'<br/>ADO service hook run-state-changed (Failed)<br/>GitHub: workflow_run / workflow_job webhook"]:::team
    E --> P3["Central, both platforms<br/>run record → DevOpsRuns_CL<br/>log search alert → action group"]:::central
    classDef evt fill:#2d3436,stroke:#fdcb6e,stroke-width:2px,color:#ffffff
    classDef pers fill:#74b9ff,stroke:#0984e3,color:#2d3436
    classDef team fill:#fdcb6e,stroke:#b7791f,color:#2d3436
    classDef central fill:#d63031,stroke:#7f1d1d,color:#ffffff
```

- **Azure DevOps native**: notification subscriptions (email; *Build fails* template at team/project level) and service hooks (`ms.vss-pipelines.run-state-changed-event` filtered to `runResultId = Failed`, or `stage-state-changed` for one stage) ([about notifications](https://learn.microsoft.com/en-us/azure/devops/organizations/notifications/about-notifications?view=azure-devops), [service hook events](https://learn.microsoft.com/en-us/azure/devops/service-hooks/events?view=azure-devops)).
- **GitHub native**: personal notifications only for runs **you triggered** (or scheduled workflows you own), optionally failures only; for teams, use the `workflow_run` / `workflow_job` webhooks ([workflow run notifications](https://docs.github.com/en/actions/concepts/workflows-and-actions/notifications-for-workflow-runs), [webhook events](https://docs.github.com/en/webhooks/webhook-events-and-payloads)).
- **Azure Monitor**: a **log search alert rule** runs a KQL query on a schedule against the workspace; billing is per rule by **evaluation frequency** (plus extra time series if you split by dimensions). Alerts call an **action group** (email, SMS, voice, push, webhook, Logic App, Function, Event Hub, ITSM, Automation runbook) ([alert types](https://learn.microsoft.com/en-us/azure/azure-monitor/alerts/alerts-types), [action groups](https://learn.microsoft.com/en-us/azure/azure-monitor/alerts/action-groups), [az monitor action-group](https://learn.microsoft.com/en-us/cli/azure/monitor/action-group?view=azure-cli-latest)). CLI: `az monitor scheduled-query create --scopes <workspace id> --condition "count 'Failures' > 0" --condition-query Failures="<KQL>" --evaluation-frequency 15m --window-size 15m --action-groups <id>` ([az monitor scheduled-query](https://learn.microsoft.com/en-us/cli/azure/monitor/scheduled-query?view=azure-cli-latest)).

### 1.7 Agents and MCP for instrumentation (light touch; Day 16 goes deep)

- **Azure MCP Server** has Azure Monitor tools to query Analytics tables in a Log Analytics workspace and even upload records through a DCR ("Query an Analytics table in my Log Analytics workspace") ([Azure MCP Server README](https://github.com/microsoft/mcp/blob/main/servers/Azure.Mcp.Server/README.md)).
- **GitHub MCP Server** `actions` toolset (`actions_list`, `actions_get`, `get_job_logs`) and the `workflow-failure-triage` skill let Copilot diagnose failed runs ([github-mcp-server README](https://github.com/github/github-mcp-server)).
- **Azure DevOps MCP Server** is suggested in the dashboards docs for AI-assisted reporting and stand-up summaries ([dashboards](https://learn.microsoft.com/en-us/azure/devops/report/dashboards/dashboards?view=azure-devops), Day 3).

### 1.8 Scenario → tool (exam shortcuts)

| Scenario | Pick | Source |
|---|---|---|
| Time from **starting** work to done | **Cycle Time** widget | [lead/cycle time](https://learn.microsoft.com/en-us/azure/devops/report/dashboards/cycle-time-and-lead-time?view=azure-devops) |
| Time from **request** (creation) to done | **Lead Time** widget | [lead/cycle time](https://learn.microsoft.com/en-us/azure/devops/report/dashboards/cycle-time-and-lead-time?view=azure-devops) |
| See WIP growth and bottlenecks per board column | **Cumulative Flow Diagram** | [CFD](https://learn.microsoft.com/en-us/azure/devops/report/dashboards/cumulative-flow?view=azure-devops) |
| Which task fails most in a pipeline | Pipeline **Analytics** tab → *Pipeline pass rate* → top failing tasks | [pipeline reports](https://learn.microsoft.com/en-us/azure/devops/pipelines/reports/pipelinereport?view=azure-devops) |
| GitHub burn-up over time | Projects insights, **X-axis = Time** | [about insights](https://docs.github.com/en/issues/planning-and-tracking-with-projects/viewing-insights-from-your-project/about-insights-for-projects) |
| Story points per assignee in a GitHub project | Current chart, X-axis Assignees, **Y-axis = Sum of** a number field | [configuring charts](https://docs.github.com/en/issues/planning-and-tracking-with-projects/viewing-insights-from-your-project/configuring-charts) |
| Let a non-owner see org Actions failure rates | Custom org role with **View organization Actions metrics** | [about metrics](https://docs.github.com/en/actions/concepts/metrics) |
| Push pipeline/workflow results to Log Analytics without secrets | **Logs Ingestion API** + Direct **DCR** + **Monitoring Metrics Publisher** for a WIF/OIDC identity | [Logs Ingestion API](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/logs-ingestion-api-overview) |
| Ingest through **Private Link** | Add a **DCE** | [DCE overview](https://learn.microsoft.com/en-us/azure/azure-monitor/data-collection/data-collection-endpoint-overview) |
| Keep Azure DevOps audit events > 90 days and alert on them | **Audit stream → Azure Monitor Logs** (`AzureDevOpsAuditing`) | [audit streaming](https://learn.microsoft.com/en-us/azure/devops/organizations/audit/auditing-streaming?view=azure-devops) |
| Email the on-call list when any ADO or GitHub run fails | **Log search alert** on the shared table + **action group** (email) | [alert types](https://learn.microsoft.com/en-us/azure/azure-monitor/alerts/alerts-types) |
| Block a production stage while an Azure Monitor alert is firing | Environment check **Query Azure Monitor alerts** | [approvals and checks](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops) |

### 1.9 What changed recently (teach current features only)

| When (IST) | Change | Source |
|---|---|---|
| 1 Apr 2024 (31 Mar UTC) | DCRs with `kind: Direct` get built-in `logsIngestion` endpoints; DCE no longer required for the Logs Ingestion API | [Logs Ingestion API](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/logs-ingestion-api-overview) |
| 1 Mar 2026 | Logs Ingestion API enforces TLS 1.2+ | [Logs Ingestion API](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/logs-ingestion-api-overview) |
| Mar 2026 (Sprint 271) | Azure Pipelines **Stages** view with deployment history per stage; stage `group` property | [Sprint 271](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/sprint-271-update) |
| May 2026 | Azure Monitor dashboards with Grafana GA across Public, Government and China clouds | [Message center AZ561564](https://mc.merill.net/message/AZ561564), [Grafana options](https://learn.microsoft.com/en-us/azure/azure-monitor/visualize/visualize-grafana-overview) |
| 31 Jul 2026 (GitHub CLI v2.97.0) | `gh project item-edit --field <name> --value <value>` (no more node IDs) | [GitHub CLI releases](https://github.com/cli/cli/releases) |
| Preview in docs updated 19 Nov 2026 | Schemaless ingestion (preview) for the Logs Ingestion API (DCR API 2025-05-11+) | [Logs Ingestion API](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/logs-ingestion-api-overview) |
| 2026 (preview) | GitHub Enterprise: stream Copilot agent session events with the audit log | [stream the audit log](https://docs.github.com/en/enterprise-cloud@latest/admin/monitoring-activity-in-your-enterprise/reviewing-audit-logs-for-your-enterprise/streaming-the-audit-log-for-your-enterprise) |

---

## 2. Hands-on labs (about 2 h 10 min, ≈ ₹2)

| Lab | What you build | Where | Cost |
|---|---|---|---|
| 0 | Resource group → **Log Analytics workspace** (30-day retention, daily cap) → custom table **`DevOpsRuns_CL`** → **Direct DCR** with a normalising transformation → user-assigned managed identity with **Monitoring Metrics Publisher** on the DCR → a test record sent from your shell and queried back | Azure | ₹0 |
| A | Azure DevOps: incident Bug + stories for flow data → **"DevOps health" team dashboard** (REST + widgets) → **WIF service connection** to the identity → YAML pipeline that posts every run (pass or fail) to Log Analytics → native **Build fails** notification and a **run-state-changed** service hook | Azure DevOps + Azure | ₹0 |
| B | GitHub: new public repo → **user project** with a Points field → **insights charts** (current + historical burn-up) → environment + OIDC federated credential → `Day 15 CI` workflow and a **`workflow_run` telemetry workflow** that posts every run to the same table → failure notifications and **Actions metrics** | GitHub + Azure | ₹0 |
| C | Azure Monitor: **action group** (email) → **log search alert** for failed runs from both platforms → recovery/failure-rate KQL → **Azure Monitor dashboards with Grafana** → optional ADO **audit stream** and MCP prompts | Azure (+ ADO) | ≈ ₹2/day while the alert rule is enabled |

**Recommended order:** 0 → A → B → C. Lab C's alert only fires on failures that arrive **after** you create it, so Step C3 re-runs one failing pipeline and one failing workflow.

```mermaid
flowchart LR
    subgraph L0["Lab 0 · Azure (shared)"]
      W["law-az401-d15<br/>DevOpsRuns_CL"]:::law
      D["dcr-az401-d15-runs<br/>kind: Direct"]:::dcr
      I["id-az401-d15<br/>Monitoring Metrics Publisher"]:::id
    end
    subgraph LA["Lab A · Azure DevOps"]
      A1["DevOps health dashboard"]:::ado --> A2["WIF service connection"]:::ado --> A3["az401-day15-telemetry<br/>pipeline"]:::ado --> A4["Build fails notification<br/>+ service hook"]:::ado
    end
    subgraph LB["Lab B · GitHub"]
      B1["Project + insights charts"]:::gh --> B2["environment + OIDC FIC"]:::gh --> B3["Day 15 CI → Day 15 telemetry<br/>(workflow_run)"]:::gh --> B4["notifications + Actions metrics"]:::gh
    end
    subgraph LC["Lab C · Azure Monitor"]
      C1["action group (email)"]:::alert --> C2["log search alert<br/>Result == failed"]:::alert --> C3["KQL + Grafana dashboard"]:::viz
    end
    A3 -->|"Logs Ingestion API"| D
    B3 -->|"Logs Ingestion API"| D
    D --> W --> C2
    I -. federated credentials .-> A2
    I -. federated credentials .-> B2
    classDef law fill:#00b894,stroke:#006b56,color:#ffffff
    classDef dcr fill:#fdcb6e,stroke:#b7791f,color:#2d3436
    classDef id fill:#a29bfe,stroke:#6c5ce7,color:#2d3436
    classDef ado fill:#0078d4,stroke:#004e8c,color:#ffffff
    classDef gh fill:#24292f,stroke:#8b949e,color:#ffffff
    classDef alert fill:#d63031,stroke:#7f1d1d,color:#ffffff
    classDef viz fill:#6c5ce7,stroke:#3d2f9e,color:#ffffff
```

---

### Lab 0: Azure telemetry backbone: Log Analytics workspace, custom table, Direct DCR and an ingestion identity (25 min, ₹0)

#### Lab 0 prerequisites

**Accounts and plans**

| Item | Needed for |
|---|---|
| Your MCT Azure subscription (₹8,000 monthly spending limit is fine; nothing today needs billing beyond it) | All Azure resources |
| Microsoft Entra tenant that also backs your Azure DevOps org (Day 1) | Same sign-in for Labs A and C |

**Tools and minimum versions**

| Tool | Minimum | Why |
|---|---|---|
| PowerShell | 7.4 (Windows; 7.7.0 is current) | `pwsh` commands, `ConvertTo-Json -AsArray` |
| Azure CLI | 2.92.0 (2.94.1 is current) | `az monitor log-analytics …`, `az rest`, role assignments. `az monitor log-analytics query` and `az monitor scheduled-query` are **extensions** that install on first use ([az monitor log-analytics](https://learn.microsoft.com/en-us/cli/azure/monitor/log-analytics?view=azure-cli-latest), [az monitor scheduled-query](https://learn.microsoft.com/en-us/cli/azure/monitor/scheduled-query?view=azure-cli-latest)) |
| jq (bash only) | 1.6+ | Build JSON safely in bash |

Sources: [Azure CLI releases](https://github.com/Azure/azure-cli/releases), [PowerShell releases](https://github.com/PowerShell/PowerShell/releases).

**Required roles and permissions**

| Where | Role | Why |
|---|---|---|
| Subscription (or the new resource group) | **Contributor** | Create the workspace, table, DCR, identity |
| Same scope | **Owner**, **User Access Administrator** or **Role Based Access Control Administrator** | Assign **Monitoring Metrics Publisher** on the DCR and **Reader** on the resource group ([Logs Ingestion API](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/logs-ingestion-api-overview)) |
| Resource providers | `Microsoft.OperationalInsights`, `Microsoft.Insights`, `Microsoft.ManagedIdentity` registered | Workspace, DCR/alerts, identity (the verify block checks them) |

**Sign-in and defaults**
- `az login` into the tenant that backs your Azure DevOps org, then `az account set --subscription "<MCT subscription>"` if you have more than one.
- Region **Central India** for everything: the DCR **must** be in the same region as the workspace ([Logs Ingestion API](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/logs-ingestion-api-overview)).

**Environment variables (Lab 0; Labs A–C reuse them, so keep the same terminal or re-run the first block)**

| PowerShell / bash | Value |
|---|---|
| `$env:WORK` / `WORK` | `~/az401-day15` (work folder) |
| `$env:LOC` / `LOC` | `centralindia` |
| `$env:RG` / `RG` | `rg-az401-day15` |
| `$env:LAW` / `LAW` | `law-az401-d15` |
| `$env:TABLE` / `TABLE` | `DevOpsRuns_CL` |
| `$env:STREAM` / `STREAM` | `Custom-DevOpsRuns` (DCR input stream) |
| `$env:DCR` / `DCR` | `dcr-az401-d15-runs` |
| `$env:UAMI` / `UAMI` | `id-az401-d15` |
| Set by the steps | `SUB_ID`, `SUB_NAME`, `TENANT_ID`, `ME_ID`, `LAW_ID`, `LAW_CUSTOMER_ID`, `DCR_ID`, `DCR_IMMUTABLE_ID`, `DCR_ENDPOINT`, `CLIENT_ID`, `PRINCIPAL_ID` |

**Earlier labs this depends on:** none for Lab 0 (Day 12's WIF/OIDC knowledge helps in Labs A and B).

**Verify prerequisites**

**PowerShell**
```powershell
# Lab 0 variables (work folder, region and resource names); New-Item creates the folder if missing.
$env:WORK = "$HOME/az401-day15"; $env:LOC = "centralindia"; $env:RG = "rg-az401-day15"; $env:LAW = "law-az401-d15"; $env:TABLE = "DevOpsRuns_CL"; $env:STREAM = "Custom-DevOpsRuns"; $env:DCR = "dcr-az401-d15-runs"; $env:UAMI = "id-az401-d15"; New-Item -ItemType Directory -Force $env:WORK | Out-Null
# Tool versions: expect PowerShell 7.4+ and azure-cli 2.92+.
$PSVersionTable.PSVersion.ToString(); az version --query '"azure-cli"' -o tsv
# Signed-in account, tenant and subscription the CLI will use.
az account show --query "{user:user.name, tenant:tenantId, subscription:name}" -o table
# Resource providers: each should say Registered (register with: az provider register -n <namespace>).
foreach ($ns in "Microsoft.OperationalInsights","Microsoft.Insights","Microsoft.ManagedIdentity") { "{0}: {1}" -f $ns, (az provider show -n $ns --query registrationState -o tsv) }
# The resource group name must be free (expect: false).
az group exists --name $env:RG
```

**Ubuntu (bash)**
```bash
# Lab 0 variables (work folder, region and resource names); mkdir -p creates the folder if missing.
export WORK="$HOME/az401-day15" LOC=centralindia RG=rg-az401-day15 LAW=law-az401-d15 TABLE=DevOpsRuns_CL STREAM=Custom-DevOpsRuns DCR=dcr-az401-d15-runs UAMI=id-az401-d15; mkdir -p "$WORK"
# Tool versions: expect azure-cli 2.92+ and jq 1.6+.
az version --query '"azure-cli"' -o tsv; jq --version
# Signed-in account, tenant and subscription the CLI will use.
az account show --query "{user:user.name, tenant:tenantId, subscription:name}" -o table
# Resource providers: each should say Registered (register with: az provider register -n <namespace>).
for ns in Microsoft.OperationalInsights Microsoft.Insights Microsoft.ManagedIdentity; do echo "$ns: $(az provider show -n $ns --query registrationState -o tsv)"; done
# The resource group name must be free (expect: false).
az group exists --name "$RG"
```

**Expected result:** versions at or above the minimums, your MCT subscription, three `Registered` lines and `false`.

---

#### Step 0.1: Capture IDs and create the resource group (2 min)

**Goal:** IDs in variables and an empty, tagged resource group in Central India.
**Why:** *Configure Azure Monitor and Log Analytics to integrate with Azure DevOps and GitHub*: one resource group holds everything today, so cleanup is a single delete ([az group](https://learn.microsoft.com/en-us/cli/azure/group?view=azure-cli-latest)).

**PowerShell**
```powershell
# Subscription, subscription name and tenant IDs for later steps (service connection, OIDC, role scopes).
$env:SUB_ID = az account show --query id -o tsv; $env:SUB_NAME = az account show --query name -o tsv; $env:TENANT_ID = az account show --query tenantId -o tsv
# Your own Entra object ID, so you can send a test record in Step 0.6.
$env:ME_ID = az ad signed-in-user show --query id -o tsv
# Create the lab resource group with tags that say what it is and when to delete it.
az group create --name $env:RG --location $env:LOC --tags purpose=az401-day15 deleteAfter=2026-12-13 --query "{name:name, state:properties.provisioningState}" -o table
```

**Ubuntu (bash)**
```bash
# Subscription, subscription name and tenant IDs for later steps (service connection, OIDC, role scopes).
export SUB_ID=$(az account show --query id -o tsv) SUB_NAME=$(az account show --query name -o tsv) TENANT_ID=$(az account show --query tenantId -o tsv)
# Your own Entra object ID, so you can send a test record in Step 0.6.
export ME_ID=$(az ad signed-in-user show --query id -o tsv)
# Create the lab resource group with tags that say what it is and when to delete it.
az group create --name "$RG" --location "$LOC" --tags purpose=az401-day15 deleteAfter=2026-12-13 --query "{name:name, state:properties.provisioningState}" -o table
```

**Expected result:** `rg-az401-day15  Succeeded`.
**Portal path:** **Resource groups → rg-az401-day15 → Tags**.
**Common errors:** `AuthorizationFailed`: you're in the wrong subscription (`az account set --subscription <id>`). `az ad signed-in-user show` fails when signed in as a service principal; sign in as yourself.

#### Step 0.2: Create the Log Analytics workspace with a daily cap (3 min)

**Goal:** workspace `law-az401-d15`, pay-as-you-go (`PerGB2018`), 30-day retention, **0.05 GB/day cap**.
**Why:** *Configure Azure Monitor and Log Analytics*: the workspace is the store for every log query and log alert. A cap protects your spending limit, but once reached it stops collection (and alerting) until the next day ([workspace overview](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/log-analytics-workspace-overview), [daily cap](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/daily-cap)).

**PowerShell**
```powershell
# Create the workspace: PerGB2018 = pay-as-you-go; --retention-time in days; --quota = daily cap in GB (minimum 0.023).
az monitor log-analytics workspace create --resource-group $env:RG --workspace-name $env:LAW --location $env:LOC --sku PerGB2018 --retention-time 30 --quota 0.05 --query "{name:name, sku:sku.name, retention:retentionInDays, capGB:workspaceCapping.dailyQuotaGb}" -o table
# Keep the ARM resource ID (for the DCR and alert scopes) and the customer ID (workspace GUID, used by log queries).
$env:LAW_ID = az monitor log-analytics workspace show -g $env:RG -n $env:LAW --query id -o tsv; $env:LAW_CUSTOMER_ID = az monitor log-analytics workspace show -g $env:RG -n $env:LAW --query customerId -o tsv
```

**Ubuntu (bash)**
```bash
# Create the workspace: PerGB2018 = pay-as-you-go; --retention-time in days; --quota = daily cap in GB (minimum 0.023).
az monitor log-analytics workspace create --resource-group "$RG" --workspace-name "$LAW" --location "$LOC" --sku PerGB2018 --retention-time 30 --quota 0.05 --query "{name:name, sku:sku.name, retention:retentionInDays, capGB:workspaceCapping.dailyQuotaGb}" -o table
# Keep the ARM resource ID (for the DCR and alert scopes) and the customer ID (workspace GUID, used by log queries).
export LAW_ID=$(az monitor log-analytics workspace show -g "$RG" -n "$LAW" --query id -o tsv) LAW_CUSTOMER_ID=$(az monitor log-analytics workspace show -g "$RG" -n "$LAW" --query customerId -o tsv)
```

**Expected result:** `law-az401-d15  PerGB2018  30  0.05` ([az monitor log-analytics workspace](https://learn.microsoft.com/en-us/cli/azure/monitor/log-analytics/workspace?view=azure-cli-latest)).
**Portal path:** **Log Analytics workspaces → law-az401-d15 → Settings → Usage and estimated costs → Daily cap**.
**Common errors:** a name conflict with a workspace you deleted recently: soft-deleted workspaces keep the name for 14 days ([delete workspace](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/delete-workspace)); use `law-az401-d15b`.

#### Step 0.3: Create the custom table `DevOpsRuns_CL` (2 min)

**Goal:** an Analytics-plan table with one row per pipeline/workflow run.
**Why:** the Logs Ingestion API only writes to tables that **already exist**; custom tables need the `_CL` suffix ([Logs Ingestion API](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/logs-ingestion-api-overview), [create a custom table](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/create-custom-table)).

**PowerShell**
```powershell
# Analytics plan (full KQL + alerts); TimeGenerated is mandatory; the rest describe one run on either platform.
az monitor log-analytics workspace table create --resource-group $env:RG --workspace-name $env:LAW --name $env:TABLE --plan Analytics --columns TimeGenerated=datetime Source=string Project=string Pipeline=string RunId=string RunNumber=string Branch=string Result=string DurationSec=int Url=string Actor=string CommitSha=string --query "{name:name, plan:plan, columns:length(schema.columns)}" -o table
```

**Ubuntu (bash)**
```bash
# Analytics plan (full KQL + alerts); TimeGenerated is mandatory; the rest describe one run on either platform.
az monitor log-analytics workspace table create --resource-group "$RG" --workspace-name "$LAW" --name "$TABLE" --plan Analytics --columns TimeGenerated=datetime Source=string Project=string Pipeline=string RunId=string RunNumber=string Branch=string Result=string DurationSec=int Url=string Actor=string CommitSha=string --query "{name:name, plan:plan, columns:length(schema.columns)}" -o table
```

**Expected result:** `DevOpsRuns_CL  Analytics  12` ([az monitor log-analytics workspace table](https://learn.microsoft.com/en-us/cli/azure/monitor/log-analytics/workspace/table?view=azure-cli-latest)).
**Portal path:** **law-az401-d15 → Settings → Tables → DevOpsRuns_CL** (type *Custom table*, plan *Analytics*).
**Common errors:** column names must start with a letter (≤ 45 characters) and avoid reserved names such as `Type` or `TenantId` ([Logs Ingestion API](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/logs-ingestion-api-overview)).

#### Step 0.4: Create the Direct DCR with a normalising transformation (5 min)

**Goal:** DCR `dcr-az401-d15-runs` (`kind: Direct`) whose input stream `Custom-DevOpsRuns` lands in `DevOpsRuns_CL`, with `Result` normalised to `failed` / `succeeded` / other.
**Why:** *Configure Azure Monitor … to integrate with Azure DevOps and GitHub*: Azure Pipelines reports `Failed`/`Succeeded` (`Agent.JobStatus`) while GitHub reports `failure`/`success` (`conclusion`). The **transformation** fixes that once, centrally, so every query and alert uses one vocabulary ([predefined variables](https://learn.microsoft.com/en-us/azure/devops/pipelines/build/variables?view=azure-devops), [REST: workflow runs](https://docs.github.com/en/rest/actions/workflow-runs), [transformation KQL](https://learn.microsoft.com/en-us/azure/azure-monitor/data-collection/data-collection-transformations-kql)). `kind: Direct` gives the DCR its own ingestion endpoint, so you don't need a DCE ([DCR structure](https://learn.microsoft.com/en-us/azure/azure-monitor/data-collection/data-collection-rule-structure)). The body goes to the **Data Collection Rules - Create** REST operation ([DCR create](https://learn.microsoft.com/en-us/rest/api/monitor/data-collection-rules/create?view=rest-monitor-2024-03-11)).

**PowerShell**
```powershell
# DCR body: Direct kind, input stream columns, workspace destination, transformKql that normalises Result, output to the custom table.
@"
{
  "location": "$($env:LOC)",
  "kind": "Direct",
  "properties": {
    "description": "AZ-401 Day 15: Azure Pipelines and GitHub Actions run records",
    "streamDeclarations": {
      "$($env:STREAM)": {
        "columns": [
          { "name": "TimeGenerated", "type": "datetime" }, { "name": "Source", "type": "string" },
          { "name": "Project", "type": "string" }, { "name": "Pipeline", "type": "string" },
          { "name": "RunId", "type": "string" }, { "name": "RunNumber", "type": "string" },
          { "name": "Branch", "type": "string" }, { "name": "Result", "type": "string" },
          { "name": "DurationSec", "type": "int" }, { "name": "Url", "type": "string" },
          { "name": "Actor", "type": "string" }, { "name": "CommitSha", "type": "string" }
        ]
      }
    },
    "destinations": { "logAnalytics": [ { "workspaceResourceId": "$($env:LAW_ID)", "name": "law" } ] },
    "dataFlows": [
      {
        "streams": [ "$($env:STREAM)" ],
        "destinations": [ "law" ],
        "transformKql": "source | extend Result = case(tolower(Result) in ('failed', 'failure', 'timed_out'), 'failed', tolower(Result) in ('succeeded', 'success'), 'succeeded', tolower(Result))",
        "outputStream": "Custom-$($env:TABLE)"
      }
    ]
  }
}
"@ | Set-Content "$env:WORK/dcr.json" -Encoding utf8NoBOM
# PUT the DCR through ARM (api-version 2024-03-11 returns the endpoints block).
az rest --method put --url "https://management.azure.com/subscriptions/$($env:SUB_ID)/resourceGroups/$($env:RG)/providers/Microsoft.Insights/dataCollectionRules/$($env:DCR)?api-version=2024-03-11" --body "@$env:WORK/dcr.json" --query "{kind:kind, state:properties.provisioningState}" -o table
# Read back the resource ID, immutable ID and logs ingestion endpoint; you need all three later.
$dcrJson = az rest --method get --url "https://management.azure.com/subscriptions/$($env:SUB_ID)/resourceGroups/$($env:RG)/providers/Microsoft.Insights/dataCollectionRules/$($env:DCR)?api-version=2024-03-11" | ConvertFrom-Json
# Save them and print them.
$env:DCR_ID = $dcrJson.id; $env:DCR_IMMUTABLE_ID = $dcrJson.properties.immutableId; $env:DCR_ENDPOINT = $dcrJson.properties.endpoints.logsIngestion; "DCR_IMMUTABLE_ID=$env:DCR_IMMUTABLE_ID`nDCR_ENDPOINT=$env:DCR_ENDPOINT"
```

**Ubuntu (bash)**
```bash
# DCR body: Direct kind, input stream columns, workspace destination, transformKql that normalises Result, output to the custom table.
cat > "$WORK/dcr.json" <<JSON
{
  "location": "$LOC",
  "kind": "Direct",
  "properties": {
    "description": "AZ-401 Day 15: Azure Pipelines and GitHub Actions run records",
    "streamDeclarations": {
      "$STREAM": {
        "columns": [
          { "name": "TimeGenerated", "type": "datetime" }, { "name": "Source", "type": "string" },
          { "name": "Project", "type": "string" }, { "name": "Pipeline", "type": "string" },
          { "name": "RunId", "type": "string" }, { "name": "RunNumber", "type": "string" },
          { "name": "Branch", "type": "string" }, { "name": "Result", "type": "string" },
          { "name": "DurationSec", "type": "int" }, { "name": "Url", "type": "string" },
          { "name": "Actor", "type": "string" }, { "name": "CommitSha", "type": "string" }
        ]
      }
    },
    "destinations": { "logAnalytics": [ { "workspaceResourceId": "$LAW_ID", "name": "law" } ] },
    "dataFlows": [
      {
        "streams": [ "$STREAM" ],
        "destinations": [ "law" ],
        "transformKql": "source | extend Result = case(tolower(Result) in ('failed', 'failure', 'timed_out'), 'failed', tolower(Result) in ('succeeded', 'success'), 'succeeded', tolower(Result))",
        "outputStream": "Custom-$TABLE"
      }
    ]
  }
}
JSON
# PUT the DCR through ARM (api-version 2024-03-11 returns the endpoints block).
az rest --method put --url "https://management.azure.com/subscriptions/$SUB_ID/resourceGroups/$RG/providers/Microsoft.Insights/dataCollectionRules/$DCR?api-version=2024-03-11" --body "@$WORK/dcr.json" --query "{kind:kind, state:properties.provisioningState}" -o table
# Read back the resource ID, immutable ID and logs ingestion endpoint; you need all three later.
DCR_JSON=$(az rest --method get --url "https://management.azure.com/subscriptions/$SUB_ID/resourceGroups/$RG/providers/Microsoft.Insights/dataCollectionRules/$DCR?api-version=2024-03-11")
# Save them and print them.
export DCR_ID=$(jq -r .id <<<"$DCR_JSON") DCR_IMMUTABLE_ID=$(jq -r .properties.immutableId <<<"$DCR_JSON") DCR_ENDPOINT=$(jq -r .properties.endpoints.logsIngestion <<<"$DCR_JSON"); echo "DCR_IMMUTABLE_ID=$DCR_IMMUTABLE_ID"; echo "DCR_ENDPOINT=$DCR_ENDPOINT"
```

**Expected result:** `Direct  Succeeded`, then `DCR_IMMUTABLE_ID=dcr-<32 hex>` and `DCR_ENDPOINT=https://dcr-az401-d15-runs-xxxx.centralindia-1.ingest.monitor.azure.com` (exact host varies) ([DCR get](https://learn.microsoft.com/en-us/rest/api/monitor/data-collection-rules/get?view=rest-monitor-2024-03-11)).
**Portal path:** **Monitor → Settings → Data Collection Rules → dcr-az401-d15-runs → Overview** (*Immutable Id*; *JSON View* with API version 2024-03-11 shows `endpoints.logsIngestion`).
**Common errors:**
- `InvalidPayload` mentioning the output stream: the table from Step 0.3 is missing or its columns don't match the stream ([Logs Ingestion API](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/logs-ingestion-api-overview)).
- Empty `DCR_ENDPOINT`: the DCR was created without `"kind": "Direct"` (endpoints can't be added later; recreate it) ([DCR structure](https://learn.microsoft.com/en-us/azure/azure-monitor/data-collection/data-collection-rule-structure)).
- Location mismatch error: DCR and workspace must share a region.

#### Step 0.5: Create the ingestion identity and grant least privilege (4 min)

**Goal:** user-assigned managed identity `id-az401-d15` with **Monitoring Metrics Publisher on the DCR only** and **Reader on the resource group**; you also get Monitoring Metrics Publisher on the DCR for the test.
**Why:** the caller of the Logs Ingestion API needs **Monitoring Metrics Publisher** on the DCR ([Logs Ingestion API](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/logs-ingestion-api-overview)). Reader on the resource group lets the Azure CLI login in the pipeline/workflow find the subscription, as on Day 12 (Reader can't change anything). Labs A and B add **federated credentials** to this identity, so no secret exists anywhere ([UAMI trust](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation-create-trust-user-assigned-managed-identity)).

**PowerShell**
```powershell
# Create the identity in the lab group; keep its client ID (for the service connection and azure/login).
$env:CLIENT_ID = az identity create --name $env:UAMI --resource-group $env:RG --location $env:LOC --query clientId -o tsv
# Its service principal object ID for role assignments.
$env:PRINCIPAL_ID = az identity show --name $env:UAMI --resource-group $env:RG --query principalId -o tsv
# Monitoring Metrics Publisher on the DCR only (lets the identity send data through this rule, nothing else).
az role assignment create --assignee-object-id $env:PRINCIPAL_ID --assignee-principal-type ServicePrincipal --role "Monitoring Metrics Publisher" --scope $env:DCR_ID --query "{role:roleDefinitionName, scope:scope}" -o table
# Reader on the lab resource group (lets az login see the subscription; can't modify anything).
az role assignment create --assignee-object-id $env:PRINCIPAL_ID --assignee-principal-type ServicePrincipal --role Reader --scope "/subscriptions/$($env:SUB_ID)/resourceGroups/$($env:RG)" --query "{role:roleDefinitionName}" -o table
# You, for the manual test in Step 0.6 (remove it in cleanup if you like).
az role assignment create --assignee-object-id $env:ME_ID --assignee-principal-type User --role "Monitoring Metrics Publisher" --scope $env:DCR_ID --query "{role:roleDefinitionName}" -o table
```

**Ubuntu (bash)**
```bash
# Create the identity in the lab group; keep its client ID (for the service connection and azure/login).
export CLIENT_ID=$(az identity create --name "$UAMI" --resource-group "$RG" --location "$LOC" --query clientId -o tsv)
# Its service principal object ID for role assignments.
export PRINCIPAL_ID=$(az identity show --name "$UAMI" --resource-group "$RG" --query principalId -o tsv)
# Monitoring Metrics Publisher on the DCR only (lets the identity send data through this rule, nothing else).
az role assignment create --assignee-object-id "$PRINCIPAL_ID" --assignee-principal-type ServicePrincipal --role "Monitoring Metrics Publisher" --scope "$DCR_ID" --query "{role:roleDefinitionName, scope:scope}" -o table
# Reader on the lab resource group (lets az login see the subscription; can't modify anything).
az role assignment create --assignee-object-id "$PRINCIPAL_ID" --assignee-principal-type ServicePrincipal --role Reader --scope "/subscriptions/$SUB_ID/resourceGroups/$RG" --query "{role:roleDefinitionName}" -o table
# You, for the manual test in Step 0.6 (remove it in cleanup if you like).
az role assignment create --assignee-object-id "$ME_ID" --assignee-principal-type User --role "Monitoring Metrics Publisher" --scope "$DCR_ID" --query "{role:roleDefinitionName}" -o table
```

**Expected result:** three rows: `Monitoring Metrics Publisher  /subscriptions/…/dataCollectionRules/dcr-az401-d15-runs`, `Reader`, `Monitoring Metrics Publisher` ([az role assignment](https://learn.microsoft.com/en-us/cli/azure/role/assignment?view=azure-cli-latest), [az identity](https://learn.microsoft.com/en-us/cli/azure/identity?view=azure-cli-latest)).
**Portal path:** **Data Collection Rules → dcr-az401-d15-runs → Access control (IAM) → Role assignments**.
**Common errors:** `PrincipalNotFound` right after creating the identity: Entra replication lag; wait 30 seconds and rerun (the `--assignee-principal-type` flag already avoids most of these). `AuthorizationFailed` on role assignment: you need Owner / User Access Administrator / RBAC Administrator.

#### Step 0.6: Send a test record and query it back (5 min, includes waiting)

**Goal:** one `Source = Manual` row in `DevOpsRuns_CL`, with `Result` normalised from `Success` to `succeeded`.
**Why:** proves the endpoint, DCR, role and transformation work before you wire up two CI systems. `az rest --resource https://monitor.azure.com` gets the right token audience automatically ([Logs Ingestion API](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/logs-ingestion-api-overview), [az rest](https://learn.microsoft.com/en-us/cli/azure/reference-index?view=azure-cli-latest#az-rest)).

**PowerShell**
```powershell
# One-element JSON array (the API always takes an array); Result "Success" tests the transformation.
@(@{ TimeGenerated = (Get-Date).ToUniversalTime().ToString("o"); Source = "Manual"; Project = "lab0"; Pipeline = "smoke-test"; RunId = "0"; RunNumber = "0"; Branch = "none"; Result = "Success"; DurationSec = 1; Url = ""; Actor = $env:USERNAME; CommitSha = "" }) | ConvertTo-Json -AsArray | Set-Content "$env:WORK/test-run.json" -Encoding utf8NoBOM
# POST to the DCR endpoint + immutable ID + stream; token audience https://monitor.azure.com; no output = HTTP 204 = accepted.
az rest --method post --url "$($env:DCR_ENDPOINT)/dataCollectionRules/$($env:DCR_IMMUTABLE_ID)/streams/$($env:STREAM)?api-version=2023-01-01" --resource "https://monitor.azure.com" --headers "Content-Type=application/json" --body "@$env:WORK/test-run.json"
# After a few minutes, query the table by workspace GUID (installs the log-analytics extension on first use).
az monitor log-analytics query --workspace $env:LAW_CUSTOMER_ID --analytics-query "DevOpsRuns_CL | project TimeGenerated, Source, Pipeline, Result | take 10" -o table
```

**Ubuntu (bash)**
```bash
# One-element JSON array (the API always takes an array); Result "Success" tests the transformation.
jq -n --arg t "$(date -u +%Y-%m-%dT%H:%M:%SZ)" --arg a "$USER" '[{TimeGenerated:$t, Source:"Manual", Project:"lab0", Pipeline:"smoke-test", RunId:"0", RunNumber:"0", Branch:"none", Result:"Success", DurationSec:1, Url:"", Actor:$a, CommitSha:""}]' > "$WORK/test-run.json"
# POST to the DCR endpoint + immutable ID + stream; token audience https://monitor.azure.com; no output = HTTP 204 = accepted.
az rest --method post --url "$DCR_ENDPOINT/dataCollectionRules/$DCR_IMMUTABLE_ID/streams/$STREAM?api-version=2023-01-01" --resource "https://monitor.azure.com" --headers "Content-Type=application/json" --body "@$WORK/test-run.json"
# After a few minutes, query the table by workspace GUID (installs the log-analytics extension on first use).
az monitor log-analytics query --workspace "$LAW_CUSTOMER_ID" --analytics-query "DevOpsRuns_CL | project TimeGenerated, Source, Pipeline, Result | take 10" -o table
```

**Expected result:** the POST prints nothing (HTTP **204**, [Upload](https://learn.microsoft.com/en-us/rest/api/ingestion/upload/upload?view=rest-ingestion-2023-01-01)). The query first returns nothing (the first rows in a new table can take several minutes), then one row: `Manual  smoke-test  succeeded` (lower case: the transformation ran) ([az monitor log-analytics query](https://learn.microsoft.com/en-us/cli/azure/monitor/log-analytics?view=azure-cli-latest)).
**Portal path:** **law-az401-d15 → Logs** → run `DevOpsRuns_CL | take 10` (KQL mode).
**Common errors:**
- `403 Forbidden` / `AuthorizationFailed`: the role assignment from Step 0.5 hasn't propagated yet; wait a few minutes and retry.
- `400` *stream not found*: the stream name must be exactly `Custom-DevOpsRuns` (the DCR stream, **not** the table name).
- Query returns nothing after 15 minutes: check the DCR's **Monitoring → Metrics** (logs ingestion requests/errors) and that `TimeGenerated` is a valid ISO 8601 UTC time.

#### Verify Lab 0

**PowerShell**
```powershell
# Workspace, table, DCR kind and the identity's two role assignments in one go.
az monitor log-analytics workspace table show -g $env:RG --workspace-name $env:LAW -n $env:TABLE --query "{table:name, plan:plan}" -o table
# DCR kind and endpoint.
az rest --method get --url "https://management.azure.com$($env:DCR_ID)?api-version=2024-03-11" --query "{kind:kind, endpoint:properties.endpoints.logsIngestion}" -o table
# Role assignments held by the identity.
az role assignment list --assignee $env:PRINCIPAL_ID --all --query "[].{role:roleDefinitionName, scope:scope}" -o table
```

**Ubuntu (bash)**
```bash
# Workspace, table, DCR kind and the identity's two role assignments in one go.
az monitor log-analytics workspace table show -g "$RG" --workspace-name "$LAW" -n "$TABLE" --query "{table:name, plan:plan}" -o table
# DCR kind and endpoint.
az rest --method get --url "https://management.azure.com$DCR_ID?api-version=2024-03-11" --query "{kind:kind, endpoint:properties.endpoints.logsIngestion}" -o table
# Role assignments held by the identity.
az role assignment list --assignee "$PRINCIPAL_ID" --all --query "[].{role:roleDefinitionName, scope:scope}" -o table
```

**Expected result:** `DevOpsRuns_CL  Analytics`; `Direct  https://…ingest.monitor.azure.com`; `Monitoring Metrics Publisher` (DCR) and `Reader` (resource group). Keep this terminal open: Labs A–C use the same variables.

---

### Lab A: Azure DevOps: DevOps health dashboard, pipeline telemetry to Log Analytics over WIF, and native failure alerts (45 min, ₹0)

#### Lab A prerequisites

**Accounts and plans**

| Item | Needed for |
|---|---|
| Entra-backed Azure DevOps org with project **`az401-lab`** (Agile process) and Azure Repos repo `az401-lab` (Day 1) | Work items, dashboard, pipeline |
| The free Microsoft-hosted parallel job (Day 6) | Pipeline runs |
| Your user with **Basic** access, member of **`az401-lab Team`** | Analytics widgets, team dashboard ([lead/cycle time](https://learn.microsoft.com/en-us/azure/devops/report/dashboards/cycle-time-and-lead-time?view=azure-devops)) |
| Lab 0 finished in this terminal (`DCR_ENDPOINT`, `DCR_IMMUTABLE_ID`, `CLIENT_ID`, …) | Telemetry target and identity |

**Tools and minimum versions**

| Tool | Minimum | Why |
|---|---|---|
| Azure CLI + `azure-devops` extension | 2.92.0+ (needed by the current `azure-devops` extension, see Day 12) | `az boards`, `az pipelines`, `az devops service-endpoint`, `az rest --resource` for Azure DevOps REST ([az pipelines](https://learn.microsoft.com/en-us/cli/azure/pipelines?view=azure-cli-latest), [az boards](https://learn.microsoft.com/en-us/cli/azure/boards?view=azure-cli-latest)) |
| Git with Git Credential Manager | 2.40+ | Push the YAML to Azure Repos |
| VS Code (`code`) | any | Edit the YAML |

**Required roles and permissions**

| Where | Role / permission | Why |
|---|---|---|
| Project `az401-lab` | **Project Administrators** (or Endpoint Creator + pipeline create rights) | Service connection, pipeline, pipeline permissions, project notification subscriptions |
| Team `az401-lab Team` | Member (team admin or project admin to edit a team dashboard) | Add/configure widgets ([dashboards](https://learn.microsoft.com/en-us/azure/devops/report/dashboards/dashboards?view=azure-devops)) |
| Organization | **Analytics** enabled, **Azure Boards** on | Analytics widgets ([lead/cycle time](https://learn.microsoft.com/en-us/azure/devops/report/dashboards/cycle-time-and-lead-time?view=azure-devops)) |
| Azure | Owner/User Access Administrator not needed again (roles were assigned in Lab 0) | — |

**Sign-in and defaults**
- Same `az login` as Lab 0; `az devops configure --defaults organization=https://dev.azure.com/<org> project=az401-lab` (verify block). Azure DevOps REST calls use **`az rest --resource 499b84ac-1321-427f-aa17-267ca6975798`**, which gets a Microsoft Entra token for Azure DevOps, so no PAT is needed ([Entra tokens with CLI](https://learn.microsoft.com/en-us/azure/devops/cli/entra-tokens?view=azure-devops), [az rest](https://learn.microsoft.com/en-us/cli/azure/reference-index?view=azure-cli-latest#az-rest)).

**Environment variables (Lab A)**

| PowerShell / bash | Value |
|---|---|
| `$env:ORG` / `ORG` | your Azure DevOps org name |
| `$env:PROJ` / `PROJ` | `az401-lab` |
| `$env:TEAM` / `TEAM` | `az401-lab Team` (default team) |
| `$env:BRANCH` / `BRANCH` | `day15-instrumentation` |
| `$env:PIPE` / `PIPE` | `az401-day15-telemetry` |
| `$env:SC` / `SC` | `sc-az401-d15-telemetry` |
| Set by the steps | `PROJ_ID`, `STORY1`, `STORY2`, `BUG_ID`, `DASH_ID`, `SC_ID`, `WIF_ISSUER`, `WIF_SUBJECT`, `PIPE_ID`, `RUN_OK`, `RUN_FAIL` |

**Earlier labs this depends on:** Day 1 (org, project, repo), Day 2 (flow widgets, for comparison), Day 6 (hosted job), Day 9 (YAML parameters), Day 12 (WIF service connection automation), Lab 0.

**Verify prerequisites**

**PowerShell**
```powershell
# Lab A variables. Replace <org> with your Azure DevOps org name.
$env:ORG = "<org>"; $env:PROJ = "az401-lab"; $env:TEAM = "az401-lab Team"; $env:BRANCH = "day15-instrumentation"; $env:PIPE = "az401-day15-telemetry"; $env:SC = "sc-az401-d15-telemetry"
# Install or upgrade the Azure DevOps extension, then pin org and project defaults.
az extension add --name azure-devops --upgrade --only-show-errors; az devops configure --defaults organization="https://dev.azure.com/$env:ORG" project=$env:PROJ
# Project exists; keep its ID for the service connection.
$env:PROJ_ID = az devops project show --project $env:PROJ --query id -o tsv; "PROJ_ID=$env:PROJ_ID"
# The default team exists and you're a member (your name should be listed).
az devops team list-member --team $env:TEAM --query "[].identity.displayName" -o tsv
# Lab 0 values are still in this shell (both should print non-empty values).
"DCR_ENDPOINT=$env:DCR_ENDPOINT  CLIENT_ID=$env:CLIENT_ID"
# Names are free: no pipeline and no service connection with today's names (expect two empty lines).
az pipelines list --query "[?name=='$($env:PIPE)'].id" -o tsv; az devops service-endpoint list --query "[?name=='$($env:SC)'].id" -o tsv
```

**Ubuntu (bash)**
```bash
# Lab A variables. Replace <org> with your Azure DevOps org name.
export ORG="<org>" PROJ=az401-lab TEAM="az401-lab Team" BRANCH=day15-instrumentation PIPE=az401-day15-telemetry SC=sc-az401-d15-telemetry
# Install or upgrade the Azure DevOps extension, then pin org and project defaults.
az extension add --name azure-devops --upgrade --only-show-errors; az devops configure --defaults organization="https://dev.azure.com/$ORG" project="$PROJ"
# Project exists; keep its ID for the service connection.
export PROJ_ID=$(az devops project show --project "$PROJ" --query id -o tsv); echo "PROJ_ID=$PROJ_ID"
# The default team exists and you're a member (your name should be listed).
az devops team list-member --team "$TEAM" --query "[].identity.displayName" -o tsv
# Lab 0 values are still in this shell (both should print non-empty values).
echo "DCR_ENDPOINT=$DCR_ENDPOINT  CLIENT_ID=$CLIENT_ID"
# Names are free: no pipeline and no service connection with today's names (expect two empty lines).
az pipelines list --query "[?name=='$PIPE'].id" -o tsv; az devops service-endpoint list --query "[?name=='$SC'].id" -o tsv
```

**Expected result:** a project GUID, your display name, both Lab 0 values, and two empty lines.

---

#### Step A1: Create flow and incident data (5 min)

**Goal:** two user stories (Active → Closed) and one **priority-1 Bug tagged `incident`** (Active → Resolved → Closed).
**Why:** *Design dashboards, including flow of work, cycle time, time to recovery, and lead time*: Cycle Time and Lead Time widgets chart only **completed** items, and a priority-1 incident bug's lead time is a simple **time-to-recovery** proxy (DORA's *failed deployment recovery time* measures the same idea for deployments) you can filter with the widget's **field criteria** ([lead/cycle time](https://learn.microsoft.com/en-us/azure/devops/report/dashboards/cycle-time-and-lead-time?view=azure-devops), [DORA metrics](https://dora.dev/guides/dora-metrics/)).

**PowerShell**
```powershell
# Two stories: create (New), move to Active (cycle time starts), keep their IDs.
$env:STORY1 = az boards work-item create --type "User Story" --title "Day 15: add run telemetry" --query id -o tsv; $env:STORY2 = az boards work-item create --type "User Story" --title "Day 15: failure alert" --query id -o tsv
# Activate both stories (-o none hides the JSON).
foreach ($id in $env:STORY1, $env:STORY2) { az boards work-item update --id $id --state Active -o none }
# Incident bug: priority 1 and tag "incident" so a widget can filter on it.
$env:BUG_ID = az boards work-item create --type Bug --title "Incident: checkout returns 500" --fields "Microsoft.VSTS.Common.Priority=1" "System.Tags=incident" --query id -o tsv
# Bug workflow in Agile: Active -> Resolved -> Closed (recovery happens at Closed).
foreach ($s in "Active", "Resolved", "Closed") { az boards work-item update --id $env:BUG_ID --state $s -o none }
# Close both stories so they appear in the Lead/Cycle Time widgets.
foreach ($id in $env:STORY1, $env:STORY2) { az boards work-item update --id $id --state Closed -o none }; "STORY1=$env:STORY1 STORY2=$env:STORY2 BUG_ID=$env:BUG_ID"
```

**Ubuntu (bash)**
```bash
# Two stories: create (New), move to Active (cycle time starts), keep their IDs.
export STORY1=$(az boards work-item create --type "User Story" --title "Day 15: add run telemetry" --query id -o tsv) STORY2=$(az boards work-item create --type "User Story" --title "Day 15: failure alert" --query id -o tsv)
# Activate both stories (-o none hides the JSON).
for id in "$STORY1" "$STORY2"; do az boards work-item update --id "$id" --state Active -o none; done
# Incident bug: priority 1 and tag "incident" so a widget can filter on it.
export BUG_ID=$(az boards work-item create --type Bug --title "Incident: checkout returns 500" --fields "Microsoft.VSTS.Common.Priority=1" "System.Tags=incident" --query id -o tsv)
# Bug workflow in Agile: Active -> Resolved -> Closed (recovery happens at Closed).
for s in Active Resolved Closed; do az boards work-item update --id "$BUG_ID" --state "$s" -o none; done
# Close both stories so they appear in the Lead/Cycle Time widgets.
for id in "$STORY1" "$STORY2"; do az boards work-item update --id "$id" --state Closed -o none; done; echo "STORY1=$STORY1 STORY2=$STORY2 BUG_ID=$BUG_ID"
```

**Expected result:** `STORY1=… STORY2=… BUG_ID=…` (three numbers). **Boards → Work items** shows them Closed ([az boards work-item](https://learn.microsoft.com/en-us/cli/azure/boards/work-item?view=azure-cli-latest)).
**Common errors:** `TF401320`/invalid state: the project isn't Agile (states differ in Scrum/Basic). Same-day items show 0 days in the widgets; that's expected ([lead/cycle time](https://learn.microsoft.com/en-us/azure/devops/report/dashboards/cycle-time-and-lead-time?view=azure-devops)). Analytics can lag a few minutes behind.

#### Step A2: Create the "DevOps health" team dashboard with the REST API (3 min)

**Goal:** an empty team dashboard `DevOps health (Day 15)` for `az401-lab Team`, created by code.
**Why:** *Design dashboards*: dashboards can be automated with the **Dashboards REST API** (team-scoped when the URL includes `{team}`), so every team can get the same layout ([Dashboards - Create](https://learn.microsoft.com/en-us/rest/api/azure/devops/dashboard/dashboards/create?view=azure-devops-rest-7.1), [dashboards](https://learn.microsoft.com/en-us/azure/devops/report/dashboards/dashboards?view=azure-devops)).

**PowerShell**
```powershell
# Request body: name and description (widgets are added in Step A6 once the pipeline has data).
@{ name = "DevOps health (Day 15)"; description = "Flow, cycle/lead time, incident recovery and pipeline health" } | ConvertTo-Json | Set-Content "$env:WORK/dashboard.json" -Encoding utf8NoBOM
# URL-encode the team name (it contains a space).
$teamEnc = [uri]::EscapeDataString($env:TEAM)
# POST the dashboard with an Entra token for Azure DevOps; keep its ID.
$env:DASH_ID = az rest --method post --url "https://dev.azure.com/$($env:ORG)/$($env:PROJ)/$teamEnc/_apis/dashboard/dashboards?api-version=7.1-preview.3" --resource 499b84ac-1321-427f-aa17-267ca6975798 --headers "Content-Type=application/json" --body "@$env:WORK/dashboard.json" --query id -o tsv; "DASH_ID=$env:DASH_ID"
```

**Ubuntu (bash)**
```bash
# Request body: name and description (widgets are added in Step A6 once the pipeline has data).
jq -n '{name:"DevOps health (Day 15)", description:"Flow, cycle/lead time, incident recovery and pipeline health"}' > "$WORK/dashboard.json"
# URL-encode the team name (it contains a space).
TEAM_ENC=$(jq -rn --arg t "$TEAM" '$t|@uri')
# POST the dashboard with an Entra token for Azure DevOps; keep its ID.
export DASH_ID=$(az rest --method post --url "https://dev.azure.com/$ORG/$PROJ/$TEAM_ENC/_apis/dashboard/dashboards?api-version=7.1-preview.3" --resource 499b84ac-1321-427f-aa17-267ca6975798 --headers "Content-Type=application/json" --body "@$WORK/dashboard.json" --query id -o tsv); echo "DASH_ID=$DASH_ID"
```

**Expected result:** `DASH_ID=<guid>`. **Overview → Dashboards** lists *DevOps health (Day 15)* under `az401-lab Team`.
**Portal alternative:** **Overview → Dashboards → New Dashboard** → name, **Team dashboard**, team `az401-lab Team` → **Create** ([dashboards](https://learn.microsoft.com/en-us/azure/devops/report/dashboards/dashboards?view=azure-devops)).
**Common errors:** `401`: `az login` is in a tenant that doesn't back the org. `403`: you aren't a team admin/project admin.

#### Step A3: Create the WIF service connection to the Day 15 identity (5 min)

**Goal:** service connection `sc-az401-d15-telemetry` (`WorkloadIdentityFederation`, `creationMode: Manual`) pointing at `id-az401-d15`, plus the matching federated credential.
**Why:** the Logs Ingestion API wants a token from an identity with Monitoring Metrics Publisher; **workload identity federation** gives the pipeline that token with **no secret** ([Logs Ingestion API](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/logs-ingestion-api-overview), [automate WIF](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/automate-service-connections?view=azure-devops)). Same pattern as Day 12, condensed.

**PowerShell**
```powershell
# Service connection body: AzureRM + WIF + Manual creation, the identity's client ID, one project reference, not shared.
@{ data = @{ subscriptionId = $env:SUB_ID; subscriptionName = $env:SUB_NAME; environment = "AzureCloud"; scopeLevel = "Subscription"; creationMode = "Manual" }; name = $env:SC; type = "AzureRM"; url = "https://management.azure.com/"; authorization = @{ scheme = "WorkloadIdentityFederation"; parameters = @{ tenantid = $env:TENANT_ID; serviceprincipalid = $env:CLIENT_ID } }; isShared = $false; isReady = $true; serviceEndpointProjectReferences = @(@{ projectReference = @{ id = $env:PROJ_ID; name = $env:PROJ }; name = $env:SC; description = "Day 15 telemetry (Monitoring Metrics Publisher on the DCR only)" }) } | ConvertTo-Json -Depth 6 | Set-Content "$env:WORK/sc.json" -Encoding utf8NoBOM
# Create it and keep ID, issuer and subject.
$out = az devops service-endpoint create --service-endpoint-configuration "$env:WORK/sc.json" -o json | ConvertFrom-Json; $env:SC_ID = $out.id; $env:WIF_ISSUER = $out.authorization.parameters.workloadIdentityFederationIssuer; $env:WIF_SUBJECT = $out.authorization.parameters.workloadIdentityFederationSubject
# Federated credential on the identity that trusts exactly this connection.
az identity federated-credential create --name "fic-$env:SC" --identity-name $env:UAMI --resource-group $env:RG --issuer $env:WIF_ISSUER --subject $env:WIF_SUBJECT --audiences api://AzureADTokenExchange --query "{name:name, subject:subject}" -o table
```

**Ubuntu (bash)**
```bash
# Service connection body: AzureRM + WIF + Manual creation, the identity's client ID, one project reference, not shared.
jq -n --arg sub "$SUB_ID" --arg subn "$SUB_NAME" --arg sc "$SC" --arg ten "$TENANT_ID" --arg cid "$CLIENT_ID" --arg pid "$PROJ_ID" --arg proj "$PROJ" '{data:{subscriptionId:$sub, subscriptionName:$subn, environment:"AzureCloud", scopeLevel:"Subscription", creationMode:"Manual"}, name:$sc, type:"AzureRM", url:"https://management.azure.com/", authorization:{scheme:"WorkloadIdentityFederation", parameters:{tenantid:$ten, serviceprincipalid:$cid}}, isShared:false, isReady:true, serviceEndpointProjectReferences:[{projectReference:{id:$pid, name:$proj}, name:$sc, description:"Day 15 telemetry (Monitoring Metrics Publisher on the DCR only)"}]}' > "$WORK/sc.json"
# Create it and keep ID, issuer and subject.
OUT=$(az devops service-endpoint create --service-endpoint-configuration "$WORK/sc.json" -o json); export SC_ID=$(jq -r .id <<<"$OUT") WIF_ISSUER=$(jq -r .authorization.parameters.workloadIdentityFederationIssuer <<<"$OUT") WIF_SUBJECT=$(jq -r .authorization.parameters.workloadIdentityFederationSubject <<<"$OUT")
# Federated credential on the identity that trusts exactly this connection.
az identity federated-credential create --name "fic-$SC" --identity-name "$UAMI" --resource-group "$RG" --issuer "$WIF_ISSUER" --subject "$WIF_SUBJECT" --audiences api://AzureADTokenExchange --query "{name:name, subject:subject}" -o table
```

**Expected result:** a row `fic-sc-az401-d15-telemetry` with the subject Azure DevOps generated for the connection (always read it from `workloadIdentityFederationSubject`, never type it) ([automate WIF](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/automate-service-connections?view=azure-devops), [az identity federated-credential](https://learn.microsoft.com/en-us/cli/azure/identity/federated-credential?view=azure-cli-latest)).
**Portal path:** **Project settings → Service connections → sc-az401-d15-telemetry** (*Workload identity federation*). **Managed Identities → id-az401-d15 → Federated credentials**.
**Common errors:** empty issuer/subject: read them with `az devops service-endpoint show --id <SC_ID> --query authorization.parameters`.

#### Step A4: Add the telemetry pipeline YAML on a branch (5 min)

**Goal:** `day15/azure-pipelines.yml` on branch `day15-instrumentation` of the `az401-lab` repo.
**Why:** *Configure Azure Monitor and Log Analytics to integrate with Azure DevOps*: a final step with **`condition: always()`** runs even after a failure and reads **`Agent.JobStatus`** (`Succeeded`, `SucceededWithIssues`, `Failed`, `Canceled`), so every run lands in Log Analytics ([predefined variables](https://learn.microsoft.com/en-us/azure/devops/pipelines/build/variables?view=azure-devops), [conditions](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/conditions?view=azure-devops)). The `fail` runtime parameter inserts a failing step with a compile-time `${{ if }}` ([runtime parameters](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/runtime-parameters?view=azure-devops)). `AzureCLI@2` signs in through the WIF connection, and `az rest --resource https://monitor.azure.com` gets the ingestion token ([AzureCLI@2](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/azure-cli-v2?view=azure-pipelines)). `jq` ships on Microsoft-hosted Ubuntu images ([Ubuntu 24.04 image](https://github.com/actions/runner-images/blob/main/images/ubuntu/Ubuntu2404-Readme.md)).

**PowerShell**
```powershell
# Clone the Day 1 repo into the work folder (Git Credential Manager signs you in) and create the lab branch.
Set-Location $env:WORK; git clone "https://dev.azure.com/$env:ORG/$env:PROJ/_git/az401-lab" ado; Set-Location ado; git switch -c $env:BRANCH
# Create the folder and open the YAML file in VS Code; paste the YAML below and save.
New-Item -ItemType Directory -Force day15 | Out-Null; code day15/azure-pipelines.yml
```

**Ubuntu (bash)**
```bash
# Clone the Day 1 repo into the work folder (Git Credential Manager signs you in) and create the lab branch.
cd "$WORK" && git clone "https://dev.azure.com/$ORG/$PROJ/_git/az401-lab" ado && cd ado && git switch -c "$BRANCH"
# Create the folder and open the YAML file in VS Code; paste the YAML below and save.
mkdir -p day15 && code day15/azure-pipelines.yml
```

```yaml
# Day 15: send one record per run (pass or fail) to Log Analytics through the Logs Ingestion API.
# Manual runs only: no CI or PR trigger.
trigger: none
pr: none

parameters:
# Tick "Simulate a failing build" (or pass fail=true) to produce a failed run for the dashboards and alert.
- name: fail
  displayName: Simulate a failing build
  type: boolean
  default: false
# Template expression, resolved at compile time, so the service connection is authorized correctly.
- name: serviceConnection
  displayName: Service connection (WIF to id-az401-d15)
  type: string
  default: sc-az401-d15-telemetry

# Microsoft-hosted Ubuntu agent (free parallel job, Day 6).
pool:
  vmImage: ubuntu-latest

steps:
# No source needed for this demo; saves time.
- checkout: none

# Record the start time as a pipeline variable (later steps see it as $RUNSTART).
- bash: echo "##vso[task.setvariable variable=RunStart]$(date -u +%Y-%m-%dT%H:%M:%SZ)"
  displayName: Record start time

# Stand-in for your real build and tests.
- bash: echo "Compiling and testing..."
  displayName: Build and test

# Inserted only when fail=true: logs an error and fails the job.
- ${{ if eq(parameters.fail, true) }}:
  - bash: |
      echo "##vso[task.logissue type=error]Simulated build failure (fail=true)"
      exit 1
    displayName: Simulated failure

# Always runs (also after a failure): builds the run record and POSTs it to the DCR endpoint.
- task: AzureCLI@2
  displayName: Send run record to Log Analytics
  condition: always()
  inputs:
    azureSubscription: ${{ parameters.serviceConnection }}
    scriptType: bash
    scriptLocation: inlineScript
    inlineScript: |
      set -euo pipefail
      END=$(date -u +%Y-%m-%dT%H:%M:%SZ)
      DUR=$(( $(date -u -d "$END" +%s) - $(date -u -d "$RUNSTART" +%s) ))
      # AGENT_JOBSTATUS is Succeeded / SucceededWithIssues / Failed / Canceled; the DCR normalises it.
      jq -n --arg t "$END" --arg proj "$SYSTEM_TEAMPROJECT" --arg pipe "$BUILD_DEFINITIONNAME" \
        --arg id "$BUILD_BUILDID" --arg num "$BUILD_BUILDNUMBER" --arg br "$BUILD_SOURCEBRANCHNAME" \
        --arg res "$AGENT_JOBSTATUS" --argjson dur "$DUR" \
        --arg url "${SYSTEM_COLLECTIONURI}${SYSTEM_TEAMPROJECT}/_build/results?buildId=${BUILD_BUILDID}" \
        --arg actor "$BUILD_REQUESTEDFOR" --arg sha "$BUILD_SOURCEVERSION" \
        '[{TimeGenerated:$t, Source:"AzureDevOps", Project:$proj, Pipeline:$pipe, RunId:$id, RunNumber:$num, Branch:$br, Result:$res, DurationSec:$dur, Url:$url, Actor:$actor, CommitSha:$sha}]' > run.json
      cat run.json
      # DCR_ENDPOINT, DCR_IMMUTABLE_ID and STREAM are pipeline variables (Step A5); HTTP 204 = accepted.
      az rest --method post \
        --url "$DCR_ENDPOINT/dataCollectionRules/$DCR_IMMUTABLE_ID/streams/$STREAM?api-version=2023-01-01" \
        --resource https://monitor.azure.com --headers Content-Type=application/json --body @run.json
      echo "Sent: $AGENT_JOBSTATUS after ${DUR}s"
```

**PowerShell**
```powershell
# Commit the pipeline and push the new branch to Azure Repos.
git add day15; git commit -m "Day 15: pipeline run telemetry to Log Analytics"; git push -u origin $env:BRANCH
```

**Ubuntu (bash)**
```bash
# Commit the pipeline and push the new branch to Azure Repos.
git add day15 && git commit -m "Day 15: pipeline run telemetry to Log Analytics" && git push -u origin "$BRANCH"
```

**Expected result:** branch `day15-instrumentation` in **Repos → Branches**; nothing runs (`trigger: none`).
**Common errors:** push rejected by a Day 4 policy: you're on `main`; run `git switch -c day15-instrumentation` first. YAML errors appear only when you create the pipeline in Step A5; paste exactly (two-space indents).

#### Step A5: Create, authorize and run the pipeline twice (10 min incl. runs)

**Goal:** pipeline `az401-day15-telemetry` with three variables, authorized on the service connection only, one **succeeded** and one **failed** run, both visible in `DevOpsRuns_CL`.
**Why:** *Configure Azure Monitor and Log Analytics to integrate with Azure DevOps*; per-pipeline authorization (not "all pipelines") keeps the connection least-privileged ([Pipeline Permissions - Update](https://learn.microsoft.com/en-us/rest/api/azure/devops/approvalsandchecks/pipeline-permissions/update-pipeline-permisions-for-resource?view=azure-devops-rest-7.1), [az pipelines variable](https://learn.microsoft.com/en-us/cli/azure/pipelines/variable?view=azure-cli-latest)).

**PowerShell**
```powershell
# Create the pipeline from the YAML on the branch without running it; keep its ID.
$env:PIPE_ID = az pipelines create --name $env:PIPE --repository az401-lab --repository-type tfsgit --branch $env:BRANCH --yml-path day15/azure-pipelines.yml --skip-first-run true --query id -o tsv
# Three non-secret pipeline variables the script reads as environment variables.
az pipelines variable create --pipeline-id $env:PIPE_ID --name DCR_ENDPOINT --value $env:DCR_ENDPOINT -o none; az pipelines variable create --pipeline-id $env:PIPE_ID --name DCR_IMMUTABLE_ID --value $env:DCR_IMMUTABLE_ID -o none; az pipelines variable create --pipeline-id $env:PIPE_ID --name STREAM --value $env:STREAM -o none
# Authorize only this pipeline on the service connection (body in a file avoids JSON quoting issues).
@{ pipelines = @(@{ id = [int]$env:PIPE_ID; authorized = $true }) } | ConvertTo-Json -Depth 3 | Set-Content "$env:WORK/permit.json" -Encoding utf8NoBOM
# PATCH Pipeline Permissions for resource type "endpoint" with an Entra token for Azure DevOps.
az rest --method patch --url "https://dev.azure.com/$($env:ORG)/$($env:PROJ)/_apis/pipelines/pipelinepermissions/endpoint/$($env:SC_ID)?api-version=7.1-preview.1" --resource 499b84ac-1321-427f-aa17-267ca6975798 --headers "Content-Type=application/json" --body "@$env:WORK/permit.json" --query "pipelines[].{id:id, authorized:authorized}" -o table
# Run 1 (passes), then run 2 with fail=true; keep both run IDs.
$env:RUN_OK = az pipelines run --id $env:PIPE_ID --branch $env:BRANCH --query id -o tsv; $env:RUN_FAIL = az pipelines run --id $env:PIPE_ID --branch $env:BRANCH --parameters fail=true --query id -o tsv
# After 2-4 minutes, check both results: expect succeeded and failed.
foreach ($r in $env:RUN_OK, $env:RUN_FAIL) { az pipelines runs show --id $r --query "{id:id, status:status, result:result}" -o table }
```

**Ubuntu (bash)**
```bash
# Create the pipeline from the YAML on the branch without running it; keep its ID.
export PIPE_ID=$(az pipelines create --name "$PIPE" --repository az401-lab --repository-type tfsgit --branch "$BRANCH" --yml-path day15/azure-pipelines.yml --skip-first-run true --query id -o tsv)
# Three non-secret pipeline variables the script reads as environment variables.
az pipelines variable create --pipeline-id "$PIPE_ID" --name DCR_ENDPOINT --value "$DCR_ENDPOINT" -o none; az pipelines variable create --pipeline-id "$PIPE_ID" --name DCR_IMMUTABLE_ID --value "$DCR_IMMUTABLE_ID" -o none; az pipelines variable create --pipeline-id "$PIPE_ID" --name STREAM --value "$STREAM" -o none
# Authorize only this pipeline on the service connection (body in a file avoids JSON quoting issues).
jq -n --argjson id "$PIPE_ID" '{pipelines:[{id:$id, authorized:true}]}' > "$WORK/permit.json"
# PATCH Pipeline Permissions for resource type "endpoint" with an Entra token for Azure DevOps.
az rest --method patch --url "https://dev.azure.com/$ORG/$PROJ/_apis/pipelines/pipelinepermissions/endpoint/$SC_ID?api-version=7.1-preview.1" --resource 499b84ac-1321-427f-aa17-267ca6975798 --headers "Content-Type=application/json" --body "@$WORK/permit.json" --query "pipelines[].{id:id, authorized:authorized}" -o table
# Run 1 (passes), then run 2 with fail=true; keep both run IDs.
export RUN_OK=$(az pipelines run --id "$PIPE_ID" --branch "$BRANCH" --query id -o tsv) RUN_FAIL=$(az pipelines run --id "$PIPE_ID" --branch "$BRANCH" --parameters fail=true --query id -o tsv)
# After 2-4 minutes, check both results: expect succeeded and failed.
for r in "$RUN_OK" "$RUN_FAIL"; do az pipelines runs show --id "$r" --query "{id:id, status:status, result:result}" -o table; done
```

**Expected result:** the PATCH lists your pipeline ID with `True`; then `completed  succeeded` and `completed  failed`. In the failed run, the **Send run record to Log Analytics** step is still green and prints `Sent: Failed after …s`.
Then check that both records arrived (ingestion can take a few minutes the first time):

**PowerShell**
```powershell
# Query the custom table for the Azure DevOps rows (expect succeeded and failed).
az monitor log-analytics query --workspace $env:LAW_CUSTOMER_ID --analytics-query "DevOpsRuns_CL | where Source == 'AzureDevOps' | project TimeGenerated, RunNumber, Result, DurationSec" -o table
```

**Ubuntu (bash)**
```bash
# Query the custom table for the Azure DevOps rows (expect succeeded and failed).
az monitor log-analytics query --workspace "$LAW_CUSTOMER_ID" --analytics-query "DevOpsRuns_CL | where Source == 'AzureDevOps' | project TimeGenerated, RunNumber, Result, DurationSec" -o table
```

**Portal path:** **Pipelines → az401-day15-telemetry → Runs**; **Analytics** tab shows *Pipeline pass rate* 50% and *Pipeline duration* ([pipeline reports](https://learn.microsoft.com/en-us/azure/devops/pipelines/reports/pipelinereport?view=azure-devops)).
**Common errors:**
- *"This pipeline needs permission to access a resource"*: the PATCH used the wrong ID; select **View → Permit** once.
- `AADSTS700213 … No matching federated identity record`: FIC issuer/subject don't match Step A3 ([troubleshoot WIF](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/troubleshoot-workload-identity?view=azure-devops)).
- `No subscriptions found`: the Reader assignment from Lab 0 hasn't propagated; rerun later.
- `403` from the POST: Monitoring Metrics Publisher missing on the **DCR** (not the workspace) for the identity.
- `--parameters fail=true` ignored: runtime parameter names are case-sensitive; check the YAML says `fail`.

#### Step A6: Add the widgets (portal, 8 min)

**Goal:** five widgets on *DevOps health (Day 15)*: Build History, Cycle Time, Lead Time (incidents), Cumulative Flow Diagram, Markdown.
**Why:** *Design dashboards, including flow of work, cycle time, time to recovery, and lead time* ([widget catalog](https://learn.microsoft.com/en-us/azure/devops/report/dashboards/widget-catalog?view=azure-devops), [lead/cycle time](https://learn.microsoft.com/en-us/azure/devops/report/dashboards/cycle-time-and-lead-time?view=azure-devops), [CFD](https://learn.microsoft.com/en-us/azure/devops/report/dashboards/cumulative-flow?view=azure-devops)).

1. **Overview → Dashboards → DevOps health (Day 15) → Edit → Add widget** (the catalog opens on the right).
2. **Build History** → *Configure* → pipeline **az401-day15-telemetry**, branch *All* → *Save*. Green and red bars = the two runs.
3. **Cycle Time** → *Configure*: Team `az401-lab Team`, Work items **Stories**, *Rolling period* 30 days → *Save*.
4. **Lead Time** → *Configure*: title **Incident recovery (P1 bug lead time)**, Work items **Bug**, **Field criteria**: *Priority* = *1* → *Save*. This is your time-to-recovery proxy.
5. **Cumulative Flow Diagram** → Team `az401-lab Team`, backlog *Stories*, rolling 14 days → *Save*.
6. **Markdown** → paste the text below (replace the two links later in Lab C) → *Save*:
   ```text
   ### Central view (Azure Monitor)
   - Run records: Log Analytics workspace law-az401-d15, table DevOpsRuns_CL
   - Alert: alert-az401-d15-pipeline-failed (Lab C)
   ```
7. **Done editing**. Optional: dashboard **Settings → Auto-refresh** ([dashboards](https://learn.microsoft.com/en-us/azure/devops/report/dashboards/dashboards?view=azure-devops)).

Then confirm the widget list by API (this also shows each widget's `contributionId`, which you'd use to create widgets by code with **Widgets - Create**):

**PowerShell**
```powershell
# Read the dashboard (team-scoped URL) and list widget names and contribution IDs.
az rest --method get --url "https://dev.azure.com/$($env:ORG)/$($env:PROJ)/$([uri]::EscapeDataString($env:TEAM))/_apis/dashboard/dashboards/$($env:DASH_ID)?api-version=7.1-preview.3" --resource 499b84ac-1321-427f-aa17-267ca6975798 --query "widgets[].{name:name, contribution:contributionId}" -o table
```

**Ubuntu (bash)**
```bash
# Read the dashboard (team-scoped URL) and list widget names and contribution IDs.
az rest --method get --url "https://dev.azure.com/$ORG/$PROJ/$(jq -rn --arg t "$TEAM" '$t|@uri')/_apis/dashboard/dashboards/$DASH_ID?api-version=7.1-preview.3" --resource 499b84ac-1321-427f-aa17-267ca6975798 --query "widgets[].{name:name, contribution:contributionId}" -o table
```

**Expected result:** five rows (names as you titled them) with contribution IDs such as `ms.vss-dashboards-web.Microsoft.VisualStudioOnline.Dashboards.…` (exact IDs come from the response, not from this lesson) ([Widgets - Create](https://learn.microsoft.com/en-us/rest/api/azure/devops/dashboard/widgets/create?view=azure-devops-rest-7.1)).
**Common errors:** Cycle/Lead Time can't select *Bug*: only work item types **added to a backlog** can be chosen ([lead/cycle time](https://learn.microsoft.com/en-us/azure/devops/report/dashboards/cycle-time-and-lead-time?view=azure-devops)); turn on **Team settings → Working with bugs → Bugs are managed with requirements** ([show bugs on backlogs](https://learn.microsoft.com/en-us/azure/devops/organizations/settings/show-bugs-on-backlog?view=azure-devops)). Empty Analytics widgets: Analytics lags a few minutes.

#### Step A7: Native Azure DevOps failure alerts: notification subscription and service hook (portal, 6 min)

**Goal:** an email to the team whenever a build fails, and (optional) a service hook that fires on failed runs of this pipeline.
**Why:** *Configure alerts for events in Azure Pipelines*: notifications are the built-in email route; service hooks push the same event to other systems ([about notifications](https://learn.microsoft.com/en-us/azure/devops/organizations/notifications/about-notifications?view=azure-devops), [manage team notifications](https://learn.microsoft.com/en-us/azure/devops/organizations/notifications/manage-team-group-global-organization-notifications?view=azure-devops), [service hook events](https://learn.microsoft.com/en-us/azure/devops/service-hooks/events?view=azure-devops)).

1. **Project settings → Notifications → New subscription → Build → A build fails → Next**. Deliver to **Members of az401-lab Team** (or a custom address such as a distribution list). Filter: *Definition name* = `az401-day15-telemetry` → **Finish**.
2. (Optional, needs an HTTPS receiver such as the Day 3 one) **Project settings → Service hooks → + Create subscription → Web Hooks → Next**. Trigger **Run state changed**, Pipeline `az401-day15-telemetry`, Run state *Completed*, Run result **Failed** → URL of your receiver → **Test** → **Finish**. Event ID: `ms.vss-pipelines.run-state-changed-event`.
3. Queue one more failing run so you get the email (Lab C re-uses this pattern):

**PowerShell**
```powershell
# One more failed run: triggers the "A build fails" email (and the service hook, if created).
az pipelines run --id $env:PIPE_ID --branch $env:BRANCH --parameters fail=true --query "{id:id, state:status}" -o table
```

**Ubuntu (bash)**
```bash
# One more failed run: triggers the "A build fails" email (and the service hook, if created).
az pipelines run --id "$PIPE_ID" --branch "$BRANCH" --parameters fail=true --query "{id:id, state:status}" -o table
```

**Expected result:** a **Build failed** email for `az401-day15-telemetry` within a few minutes; the service hook's **History** shows a delivery with `"result": "failed"`.
**Common errors:** no email: you're the one who queued the run and your personal settings opted out of this subscription, or the filter name is misspelt. The service hook *Test* fails: the receiver URL isn't reachable from the internet.

#### Verify Lab A

**PowerShell**
```powershell
# Pipeline runs and results for the lab pipeline (expect at least one succeeded and two failed).
az pipelines runs list --pipeline-ids $env:PIPE_ID --query "[].{id:id, result:result, finished:finishTime}" -o table
# Rows that reached Log Analytics from Azure DevOps.
az monitor log-analytics query --workspace $env:LAW_CUSTOMER_ID --analytics-query "DevOpsRuns_CL | where Source == 'AzureDevOps' | summarize Runs=count() by Result" -o table
```

**Ubuntu (bash)**
```bash
# Pipeline runs and results for the lab pipeline (expect at least one succeeded and two failed).
az pipelines runs list --pipeline-ids "$PIPE_ID" --query "[].{id:id, result:result, finished:finishTime}" -o table
# Rows that reached Log Analytics from Azure DevOps.
az monitor log-analytics query --workspace "$LAW_CUSTOMER_ID" --analytics-query "DevOpsRuns_CL | where Source == 'AzureDevOps' | summarize Runs=count() by Result" -o table
```

**Expected result:** `succeeded 1`, `failed 2` (or more), matching the runs list; the dashboard shows the Build History bars, cycle/lead time dots and the incident widget.

#### Cleanup Lab A (documentation only: you run it when you're done; nothing was deleted for you)

Each command removes only what Lab A created. Run Lab C's alert test (Step C3) **before** this, because it re-runs this pipeline.

**PowerShell**
```powershell
# Delete the lab pipeline (its runs go with it).
az pipelines delete --id $env:PIPE_ID --yes
# Delete the service connection (the identity itself goes with the resource group in the Lab 0 cleanup).
az devops service-endpoint delete --id $env:SC_ID --yes
# Delete the remote lab branch (main is untouched).
Set-Location "$env:WORK/ado"; git switch main; git push origin --delete $env:BRANCH
# Delete the dashboard by ID (team-scoped URL).
az rest --method delete --url "https://dev.azure.com/$($env:ORG)/$($env:PROJ)/$([uri]::EscapeDataString($env:TEAM))/_apis/dashboard/dashboards/$($env:DASH_ID)?api-version=7.1-preview.3" --resource 499b84ac-1321-427f-aa17-267ca6975798
# Optional: send the three lab work items to the Recycle Bin (restorable).
foreach ($id in $env:STORY1, $env:STORY2, $env:BUG_ID) { az boards work-item delete --id $id --yes -o none }
```

**Ubuntu (bash)**
```bash
# Delete the lab pipeline (its runs go with it).
az pipelines delete --id "$PIPE_ID" --yes
# Delete the service connection (the identity itself goes with the resource group in the Lab 0 cleanup).
az devops service-endpoint delete --id "$SC_ID" --yes
# Delete the remote lab branch (main is untouched).
cd "$WORK/ado" && git switch main && git push origin --delete "$BRANCH"
# Delete the dashboard by ID (team-scoped URL).
az rest --method delete --url "https://dev.azure.com/$ORG/$PROJ/$(jq -rn --arg t "$TEAM" '$t|@uri')/_apis/dashboard/dashboards/$DASH_ID?api-version=7.1-preview.3" --resource 499b84ac-1321-427f-aa17-267ca6975798
# Optional: send the three lab work items to the Recycle Bin (restorable).
for id in "$STORY1" "$STORY2" "$BUG_ID"; do az boards work-item delete --id "$id" --yes -o none; done
```

Then in the portal: **Project settings → Notifications** → delete the *A build fails* subscription you added; **Project settings → Service hooks** → delete the *Run state changed* subscription (if created).

#### Low-cost notes (Lab A)
- Each run takes well under a minute of the free Microsoft-hosted job ([Azure DevOps pricing](https://azure.microsoft.com/en-us/pricing/details/devops/azure-devops-services/)); each record is under 1 KB of ingestion (inside the 5 GB free monthly allowance).
- Dashboards, notifications and service hooks have no charge.

---

### Lab B: GitHub: Projects insights charts, workflow telemetry to the same Log Analytics table over OIDC, failure notifications and Actions metrics (40 min, ₹0)

#### Lab B prerequisites

**Accounts and plans**

| Item | Needed for |
|---|---|
| GitHub account `vijayraavi` on **GitHub Free** (public repo: standard hosted runners and environments are free) | Repo, project, workflows ([Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions), [environments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)) |
| Lab 0 finished in this terminal (`CLIENT_ID`, `TENANT_ID`, `SUB_ID`, `DCR_ENDPOINT`, `DCR_IMMUTABLE_ID`, `UAMI`, `RG`) | Identity and ingestion target |

**Tools and minimum versions**

| Tool | Minimum | Why |
|---|---|---|
| GitHub CLI `gh` | **2.97.0** (31 Jul 2026; editing project fields **by name** with `--field/--value`); v2.106.1 is current | `gh repo`, `gh issue`, `gh project`, `gh variable`, `gh workflow`, `gh run` ([gh project item-edit](https://cli.github.com/manual/gh_project_item-edit), [releases](https://github.com/cli/cli/releases)) |
| Azure CLI | 2.92.0 | Federated credential on the identity |
| Git | 2.40+ | Push the workflows |

**Token scopes and roles**

| Where | Needed | Why |
|---|---|---|
| `gh` token | `repo`, `workflow`, **`project`** | Create repo, push workflow files, user projects. `gh auth refresh -s project` adds the project scope ([gh project](https://cli.github.com/manual/gh_project)) |
| New repo | Owner (admin) | Environments, variables |
| Actions metrics | Base repository role is enough for **repository** metrics | ([view Actions metrics](https://docs.github.com/en/actions/how-tos/administer/view-metrics)) |
| Azure | Nothing new: the federated credential is added by you as owner of `id-az401-d15` (Lab 0) | — |

**Environment variables (Lab B)**

| PowerShell / bash | Value |
|---|---|
| `$env:GH_REPO` / `GH_REPO` | `vijayraavi/az401-day15-monitoring` (new, public) |
| `$env:GH_ENV` / `GH_ENV` | `day15-telemetry` |
| Set by the steps | `PROJ_NO`, `I1`, `I2`, `I3`, `PREFIX` |

**Earlier labs this depends on:** Day 11 (Actions metrics, first look), Day 12 (GitHub OIDC with the immutable subject), Lab 0. A **new** repo is used because `az401-lab-app` has the Day 10 ruleset that requires `AB#` in every PR.

**Verify prerequisites**

**PowerShell**
```powershell
# Lab B variables.
$env:GH_REPO = "vijayraavi/az401-day15-monitoring"; $env:GH_ENV = "day15-telemetry"
# gh version (expect 2.97.0 or later) and token scopes (expect repo, workflow, project).
gh --version; gh auth status
# Add the project scope if it's missing (opens a browser/device-code sign-in).
gh auth refresh -s project,workflow
# Repo name is free: expect "Could not resolve to a Repository".
gh repo view $env:GH_REPO --json name 2>&1 | Select-Object -First 1
# Lab 0 values are still set (all non-empty).
"CLIENT_ID=$env:CLIENT_ID TENANT_ID=$env:TENANT_ID SUB_ID=$env:SUB_ID DCR_IMMUTABLE_ID=$env:DCR_IMMUTABLE_ID"
```

**Ubuntu (bash)**
```bash
# Lab B variables.
export GH_REPO=vijayraavi/az401-day15-monitoring GH_ENV=day15-telemetry
# gh version (expect 2.97.0 or later) and token scopes (expect repo, workflow, project).
gh --version; gh auth status
# Add the project scope if it's missing (opens a browser/device-code sign-in).
gh auth refresh -s project,workflow
# Repo name is free: expect "Could not resolve to a Repository".
gh repo view "$GH_REPO" --json name 2>&1 | head -1
# Lab 0 values are still set (all non-empty).
echo "CLIENT_ID=$CLIENT_ID TENANT_ID=$TENANT_ID SUB_ID=$SUB_ID DCR_IMMUTABLE_ID=$DCR_IMMUTABLE_ID"
```

**Expected result:** gh 2.97.0+, scopes include `project`, the repo doesn't exist yet, four non-empty values.

---

#### Step B1: Create the public repo and three issues (3 min)

**Goal:** `vijayraavi/az401-day15-monitoring` with a README and three issues (two `enhancement`, one `bug`).
**Why:** issues are the items your **project insights** chart (current and historical) will count ([about insights](https://docs.github.com/en/issues/planning-and-tracking-with-projects/viewing-insights-from-your-project/about-insights-for-projects)).

**PowerShell**
```powershell
# Public repo with a README (main branch) so Actions minutes are free.
gh repo create $env:GH_REPO --public --add-readme --description "AZ-401 Day 15: instrumentation lab"
# Three issues; gh prints each issue URL, which we keep for the project steps.
$env:I1 = gh issue create --repo $env:GH_REPO --title "Send workflow runs to Log Analytics" --body "Day 15 lab" --label enhancement; $env:I2 = gh issue create --repo $env:GH_REPO --title "Alert on failed runs" --body "Day 15 lab" --label enhancement; $env:I3 = gh issue create --repo $env:GH_REPO --title "Flaky test in CI" --body "Day 15 lab" --label bug
# Show the three URLs.
$env:I1; $env:I2; $env:I3
```

**Ubuntu (bash)**
```bash
# Public repo with a README (main branch) so Actions minutes are free.
gh repo create "$GH_REPO" --public --add-readme --description "AZ-401 Day 15: instrumentation lab"
# Three issues; gh prints each issue URL, which we keep for the project steps.
export I1=$(gh issue create --repo "$GH_REPO" --title "Send workflow runs to Log Analytics" --body "Day 15 lab" --label enhancement) I2=$(gh issue create --repo "$GH_REPO" --title "Alert on failed runs" --body "Day 15 lab" --label enhancement) I3=$(gh issue create --repo "$GH_REPO" --title "Flaky test in CI" --body "Day 15 lab" --label bug)
# Show the three URLs.
printf '%s\n' "$I1" "$I2" "$I3"
```

**Expected result:** three URLs ending `/issues/1`, `/issues/2`, `/issues/3` ([gh issue create](https://cli.github.com/manual/gh_issue_create)).
**Common errors:** `could not add label: 'bug' not found`: new repos get the default labels; if you removed them, create them with `gh label create bug --repo <repo>` (*works in both*).

#### Step B2: Create a user project with a Points field and populate it (5 min)

**Goal:** project **"AZ-401 Day 15 flow"** linked to the repo, with a number field **Points**, the three issues added, and Status/Points set.
**Why:** *Design and implement GitHub Insights charts*: insights read **project fields**; the **Y-axis** can sum/average a **number field**, and **Status** drives flow ([configure charts](https://docs.github.com/en/issues/planning-and-tracking-with-projects/viewing-insights-from-your-project/configuring-charts), [gh project field-create](https://cli.github.com/manual/gh_project_field-create)).

**PowerShell**
```powershell
# Create the user project and keep its number.
$env:PROJ_NO = gh project create --owner "@me" --title "AZ-401 Day 15 flow" --format json --jq .number; "PROJ_NO=$env:PROJ_NO"
# Link it to the repo (it then shows on the repo's Projects tab) and add a NUMBER field.
gh project link $env:PROJ_NO --owner "@me" --repo $env:GH_REPO; gh project field-create $env:PROJ_NO --owner "@me" --name Points --data-type NUMBER
# Add the three issues to the project.
foreach ($u in $env:I1, $env:I2, $env:I3) { gh project item-add $env:PROJ_NO --owner "@me" --url $u }
# Status by name (one field per call for issues): Done, In Progress, Todo.
gh project item-edit $env:PROJ_NO --owner "@me" --url $env:I1 --field Status --value "Done"; gh project item-edit $env:PROJ_NO --owner "@me" --url $env:I2 --field Status --value "In Progress"; gh project item-edit $env:PROJ_NO --owner "@me" --url $env:I3 --field Status --value "Todo"
# Points (number field): 3, 5, 2.
gh project item-edit $env:PROJ_NO --owner "@me" --url $env:I1 --field Points --value 3; gh project item-edit $env:PROJ_NO --owner "@me" --url $env:I2 --field Points --value 5; gh project item-edit $env:PROJ_NO --owner "@me" --url $env:I3 --field Points --value 2
# Close issue 1 as completed so the historical chart shows a "Completed" item.
gh issue close $env:I1 --reason completed
```

**Ubuntu (bash)**
```bash
# Create the user project and keep its number.
export PROJ_NO=$(gh project create --owner "@me" --title "AZ-401 Day 15 flow" --format json --jq .number); echo "PROJ_NO=$PROJ_NO"
# Link it to the repo (it then shows on the repo's Projects tab) and add a NUMBER field.
gh project link "$PROJ_NO" --owner "@me" --repo "$GH_REPO"; gh project field-create "$PROJ_NO" --owner "@me" --name Points --data-type NUMBER
# Add the three issues to the project.
for u in "$I1" "$I2" "$I3"; do gh project item-add "$PROJ_NO" --owner "@me" --url "$u"; done
# Status by name (one field per call for issues): Done, In Progress, Todo.
gh project item-edit "$PROJ_NO" --owner "@me" --url "$I1" --field Status --value "Done"; gh project item-edit "$PROJ_NO" --owner "@me" --url "$I2" --field Status --value "In Progress"; gh project item-edit "$PROJ_NO" --owner "@me" --url "$I3" --field Status --value "Todo"
# Points (number field): 3, 5, 2.
gh project item-edit "$PROJ_NO" --owner "@me" --url "$I1" --field Points --value 3; gh project item-edit "$PROJ_NO" --owner "@me" --url "$I2" --field Points --value 5; gh project item-edit "$PROJ_NO" --owner "@me" --url "$I3" --field Points --value 2
# Close issue 1 as completed so the historical chart shows a "Completed" item.
gh issue close "$I1" --reason completed
```

**Expected result:** each command prints the item or field it changed; *Verify Lab B* lists the 3 items with Status and Points ([gh project item-edit](https://cli.github.com/manual/gh_project_item-edit), [gh project link](https://cli.github.com/manual/gh_project_link)).
**Portal path:** **github.com/vijayraavi → Projects → AZ-401 Day 15 flow**.
**Common errors:** `your token has not been granted the required scopes`: run `gh auth refresh -s project`. `unknown flag: --field`: gh older than 2.97.0. `could not find option "In Progress"`: the default Status options are `Todo`, `In Progress`, `Done`; check with `gh project field-list $PROJ_NO --owner @me`.

#### Step B3: Build two insights charts (portal, 5 min)

**Goal:** a **current** chart "Points by status" and the **historical** "Burn up".
**Why:** *Design and implement GitHub Insights charts*: current charts show the project *now* (X-axis, Group by, Y-axis aggregation); historical charts set the **X-axis to Time** and track Open / Completed / Not planned over time. Insights don't track **archived or deleted** items ([about insights](https://docs.github.com/en/issues/planning-and-tracking-with-projects/viewing-insights-from-your-project/about-insights-for-projects), [create charts](https://docs.github.com/en/issues/planning-and-tracking-with-projects/viewing-insights-from-your-project/creating-charts)).

1. Open the project → top-right **Insights** (graph icon) → left menu **New chart** → rename it **Points by status**.
2. **Configure** → **Layout**: *Stacked column* → **X-axis**: *Status* → **Group by**: *Labels* → **Y-axis**: *Sum of* → *Points* → **Save changes**. Expect Done = 3 (enhancement), In Progress = 5 (enhancement), Todo = 2 (bug).
3. Optional filter above the chart: `label:bug` → the chart shows only Todo = 2 → clear the filter → **Save changes**.
4. Left menu **Burn up** (default historical chart, X-axis *Time*): one *Completed* item and two *Open* items for today.
5. Back in **Configure**, set any chart's **X-axis** to *Time* and notice the chart becomes historical (Group by isn't offered) ([configure charts](https://docs.github.com/en/issues/planning-and-tracking-with-projects/viewing-insights-from-your-project/configuring-charts)).

**Common errors:** *Y-axis* shows only *Count of items*: the Points field wasn't created (Step B2). Charts are visible to **anyone who can view the project**, so keep private data out of public projects ([about insights](https://docs.github.com/en/issues/planning-and-tracking-with-projects/viewing-insights-from-your-project/about-insights-for-projects)).

#### Step B4: Environment, variables and the OIDC federated credential (5 min)

**Goal:** environment `day15-telemetry` (deployments from `main` only), five environment variables, and a federated credential on `id-az401-d15` for the repo's **immutable** subject.
**Why:** *Configure Azure Monitor to integrate with GitHub*: the telemetry job signs in with **OIDC**, so no secret exists; tying the subject to an **environment** limits which jobs can get a token ([OIDC in Azure](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-azure), [OIDC reference](https://docs.github.com/en/actions/reference/security/oidc)). Same pattern as Day 12.

**PowerShell**
```powershell
# Environment with a custom deployment-branch policy, then allow only main.
gh api -X PUT "repos/$env:GH_REPO/environments/$env:GH_ENV" -F "deployment_branch_policy[protected_branches]=false" -F "deployment_branch_policy[custom_branch_policies]=true" --jq '{name, deployment_branch_policy}'; gh api -X POST "repos/$env:GH_REPO/environments/$env:GH_ENV/deployment-branch-policies" -f name=main -f type=branch --jq '{name, type}'
# Environment variables (IDs and endpoints, not secrets).
gh variable set AZURE_CLIENT_ID --env $env:GH_ENV --body $env:CLIENT_ID --repo $env:GH_REPO; gh variable set AZURE_TENANT_ID --env $env:GH_ENV --body $env:TENANT_ID --repo $env:GH_REPO; gh variable set AZURE_SUBSCRIPTION_ID --env $env:GH_ENV --body $env:SUB_ID --repo $env:GH_REPO
# The two ingestion values from Lab 0.
gh variable set DCR_ENDPOINT --env $env:GH_ENV --body $env:DCR_ENDPOINT --repo $env:GH_REPO; gh variable set DCR_IMMUTABLE_ID --env $env:GH_ENV --body $env:DCR_IMMUTABLE_ID --repo $env:GH_REPO
# Read the repo's immutable subject prefix and build the environment subject.
$env:PREFIX = gh api "repos/$env:GH_REPO/actions/oidc/customization/sub" --jq .sub_claim_prefix; $subject = "$($env:PREFIX):environment:$($env:GH_ENV)"; $subject
# Federated credential on the Day 15 identity for that exact subject.
az identity federated-credential create --name fic-gh-day15 --identity-name $env:UAMI --resource-group $env:RG --issuer https://token.actions.githubusercontent.com --subject $subject --audiences api://AzureADTokenExchange --query "{name:name, subject:subject}" -o table
```

**Ubuntu (bash)**
```bash
# Environment with a custom deployment-branch policy, then allow only main.
gh api -X PUT "repos/$GH_REPO/environments/$GH_ENV" -F "deployment_branch_policy[protected_branches]=false" -F "deployment_branch_policy[custom_branch_policies]=true" --jq '{name, deployment_branch_policy}'; gh api -X POST "repos/$GH_REPO/environments/$GH_ENV/deployment-branch-policies" -f name=main -f type=branch --jq '{name, type}'
# Environment variables (IDs and endpoints, not secrets).
gh variable set AZURE_CLIENT_ID --env "$GH_ENV" --body "$CLIENT_ID" --repo "$GH_REPO"; gh variable set AZURE_TENANT_ID --env "$GH_ENV" --body "$TENANT_ID" --repo "$GH_REPO"; gh variable set AZURE_SUBSCRIPTION_ID --env "$GH_ENV" --body "$SUB_ID" --repo "$GH_REPO"
# The two ingestion values from Lab 0.
gh variable set DCR_ENDPOINT --env "$GH_ENV" --body "$DCR_ENDPOINT" --repo "$GH_REPO"; gh variable set DCR_IMMUTABLE_ID --env "$GH_ENV" --body "$DCR_IMMUTABLE_ID" --repo "$GH_REPO"
# Read the repo's immutable subject prefix and build the environment subject.
export PREFIX=$(gh api "repos/$GH_REPO/actions/oidc/customization/sub" --jq .sub_claim_prefix); SUBJECT="$PREFIX:environment:$GH_ENV"; echo "$SUBJECT"
# Federated credential on the Day 15 identity for that exact subject.
az identity federated-credential create --name fic-gh-day15 --identity-name "$UAMI" --resource-group "$RG" --issuer https://token.actions.githubusercontent.com --subject "$SUBJECT" --audiences api://AzureADTokenExchange --query "{name:name, subject:subject}" -o table
```

**Expected result:** `{"name":"day15-telemetry", …}`, `{"name":"main","type":"branch"}`, and a subject like `repo:vijayraavi@<owner id>/az401-day15-monitoring@<repo id>:environment:day15-telemetry` ([REST: OIDC](https://docs.github.com/en/rest/actions/oidc), [REST: environments](https://docs.github.com/en/rest/deployments/environments), [gh variable set](https://cli.github.com/manual/gh_variable_set)).
**Portal path:** repo **Settings → Environments → day15-telemetry** (variables listed); Azure **Managed Identities → id-az401-d15 → Federated credentials** (now two).
**Common errors:** empty `sub_claim_prefix`: build it from `gh api repos/<repo> --jq '.owner.id, .id'` as on Day 12. A typo in the subject only shows later as `AADSTS700213` in the workflow.

#### Step B5: Add the CI workflow and the `workflow_run` telemetry workflow (8 min incl. runs)

**Goal:** `Day 15 CI` (manual, can be told to fail) and `Day 15 telemetry`, which runs **after every CI run completes** and posts one record to `DevOpsRuns_CL`.
**Why:** *Configure Azure Monitor and Log Analytics to integrate with GitHub*: `workflow_run` with `types: [completed]` fires for success **and** failure, so the CI workflow stays untouched and never needs Azure access. It triggers only from the workflow file on the **default branch**, and chains at most three levels deep ([events: workflow_run](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#workflow_run)). Event fields (branch name, actor) are attacker-controllable text, so they're passed through **`env:`**, never inlined into the script ([secure use](https://docs.github.com/en/actions/reference/security/secure-use)). `azure/login@v3` does the OIDC sign-in ([azure/login](https://github.com/Azure/login)).

**PowerShell**
```powershell
# Clone the new repo into the work folder and create the workflows folder.
Set-Location $env:WORK; gh repo clone $env:GH_REPO gh-day15; Set-Location gh-day15; New-Item -ItemType Directory -Force .github/workflows | Out-Null
# Open both files in VS Code; paste the two YAML blocks below and save.
code .github/workflows/day15-ci.yml .github/workflows/day15-telemetry.yml
```

**Ubuntu (bash)**
```bash
# Clone the new repo into the work folder and create the workflows folder.
cd "$WORK" && gh repo clone "$GH_REPO" gh-day15 && cd gh-day15 && mkdir -p .github/workflows
# Open both files in VS Code; paste the two YAML blocks below and save.
code .github/workflows/day15-ci.yml .github/workflows/day15-telemetry.yml
```

`.github/workflows/day15-ci.yml`
```yaml
# Day 15 CI: a stand-in build you can force to fail.
name: Day 15 CI

on:
  workflow_dispatch:
    inputs:
      fail:
        description: Simulate a failing build
        type: boolean
        default: false

# Least privilege: this workflow only needs to read the repo.
permissions:
  contents: read

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - name: Build and test
        run: echo "Compiling and testing..."
      # Runs only when fail=true: writes an error annotation and fails the job.
      - name: Simulated failure
        if: ${{ inputs.fail }}
        run: |
          echo "::error::Simulated build failure (fail=true)"
          exit 1
```

`.github/workflows/day15-telemetry.yml`
```yaml
# Day 15 telemetry: after every "Day 15 CI" run, send one record to Log Analytics.
name: Day 15 telemetry

on:
  workflow_run:
    workflows: ["Day 15 CI"]
    types: [completed]

permissions:
  contents: read

jobs:
  send:
    runs-on: ubuntu-latest
    # The environment's variables and the OIDC subject (repo...:environment:day15-telemetry).
    environment: day15-telemetry
    permissions:
      id-token: write
      contents: read
    steps:
      # OIDC sign-in to the Day 15 managed identity (no secret).
      - uses: azure/login@v3
        with:
          client-id: ${{ vars.AZURE_CLIENT_ID }}
          tenant-id: ${{ vars.AZURE_TENANT_ID }}
          subscription-id: ${{ vars.AZURE_SUBSCRIPTION_ID }}
      # No checkout: this privileged workflow never runs code from the triggering run.
      - name: Send run record to Log Analytics
        env:
          WF_NAME: ${{ github.event.workflow_run.name }}
          RUN_ID: ${{ github.event.workflow_run.id }}
          RUN_NUMBER: ${{ github.event.workflow_run.run_number }}
          RUN_ATTEMPT: ${{ github.event.workflow_run.run_attempt }}
          BRANCH: ${{ github.event.workflow_run.head_branch }}
          CONCLUSION: ${{ github.event.workflow_run.conclusion }}
          STARTED: ${{ github.event.workflow_run.run_started_at }}
          UPDATED: ${{ github.event.workflow_run.updated_at }}
          RUN_URL: ${{ github.event.workflow_run.html_url }}
          ACTOR: ${{ github.event.workflow_run.triggering_actor.login }}
          SHA: ${{ github.event.workflow_run.head_sha }}
          DCR_ENDPOINT: ${{ vars.DCR_ENDPOINT }}
          DCR_IMMUTABLE_ID: ${{ vars.DCR_IMMUTABLE_ID }}
        run: |
          set -euo pipefail
          # Duration in seconds between run start and last update (ISO 8601 UTC timestamps).
          DUR=$(jq -rn --arg s "$STARTED" --arg e "$UPDATED" '($e|fromdateiso8601) - ($s|fromdateiso8601)')
          # CONCLUSION is success / failure / cancelled / timed_out ...; the DCR normalises it.
          jq -n --arg t "$UPDATED" --arg proj "$GITHUB_REPOSITORY" --arg pipe "$WF_NAME" \
            --arg id "$RUN_ID" --arg num "$RUN_NUMBER.$RUN_ATTEMPT" --arg br "$BRANCH" \
            --arg res "$CONCLUSION" --argjson dur "$DUR" --arg url "$RUN_URL" \
            --arg actor "$ACTOR" --arg sha "$SHA" \
            '[{TimeGenerated:$t, Source:"GitHub", Project:$proj, Pipeline:$pipe, RunId:$id, RunNumber:$num, Branch:$br, Result:$res, DurationSec:$dur, Url:$url, Actor:$actor, CommitSha:$sha}]' > run.json
          cat run.json
          # HTTP 204 = accepted by the Logs Ingestion API.
          az rest --method post \
            --url "$DCR_ENDPOINT/dataCollectionRules/$DCR_IMMUTABLE_ID/streams/Custom-DevOpsRuns?api-version=2023-01-01" \
            --resource https://monitor.azure.com --headers Content-Type=application/json --body @run.json
          echo "Sent: $WF_NAME #$RUN_NUMBER -> $CONCLUSION (${DUR}s)"
```

**PowerShell**
```powershell
# Commit both workflows to main (no ruleset on this new repo) and push.
git add .github; git commit -m "Day 15: CI + workflow_run telemetry to Log Analytics"; git push origin main
# Run CI once passing and once failing; each completion triggers Day 15 telemetry.
gh workflow run day15-ci.yml --repo $env:GH_REPO -f fail=false; Start-Sleep 5; gh workflow run day15-ci.yml --repo $env:GH_REPO -f fail=true
# After about 2 minutes: list runs of both workflows (expect CI success + failure, telemetry success x2).
gh run list --repo $env:GH_REPO --limit 6 --json workflowName,conclusion,event,createdAt --jq '.[] | [.workflowName, .event, .conclusion] | @tsv'
```

**Ubuntu (bash)**
```bash
# Commit both workflows to main (no ruleset on this new repo) and push.
git add .github && git commit -m "Day 15: CI + workflow_run telemetry to Log Analytics" && git push origin main
# Run CI once passing and once failing; each completion triggers Day 15 telemetry.
gh workflow run day15-ci.yml --repo "$GH_REPO" -f fail=false; sleep 5; gh workflow run day15-ci.yml --repo "$GH_REPO" -f fail=true
# After about 2 minutes: list runs of both workflows (expect CI success + failure, telemetry success x2).
gh run list --repo "$GH_REPO" --limit 6 --json workflowName,conclusion,event,createdAt --jq '.[] | [.workflowName, .event, .conclusion] | @tsv'
```

**Expected result:** `Day 15 CI  workflow_dispatch  success`, `Day 15 CI  workflow_dispatch  failure`, and two `Day 15 telemetry  workflow_run  success` rows ([gh workflow run](https://cli.github.com/manual/gh_workflow_run), [gh run list](https://cli.github.com/manual/gh_run_list)). In Log Analytics, two `Source == "GitHub"` rows: `succeeded` and `failed` (the DCR transformation turned `success`/`failure` into the same values Azure DevOps uses).
**Common errors:**
- Telemetry never starts: the file isn't on the **default branch**, or `workflows:` doesn't match the CI `name:` exactly.
- `AADSTS700213`: the federated credential subject doesn't match; compare it with `PREFIX` from Step B4.
- `Login failed … No subscriptions found`: the identity's Reader role (Lab 0) hasn't propagated yet; re-run the telemetry run from the Actions tab.
- `jq: error … fromdateiso8601`: a timestamp with fractional seconds; GitHub sends `YYYY-MM-DDTHH:MM:SSZ`, so check `STARTED` in the log.

#### Step B6: Failure notifications, failed-run list and Actions metrics (5 min)

**Goal:** email only for failed workflow runs you trigger; a CLI list of failures; the repo's Actions Performance Metrics.
**Why:** *Configure alerts for events in GitHub Actions*: personal notifications cover runs **you triggered** and can be limited to failures; scheduled-workflow notifications go to whoever last changed the cron. For a team-wide alert, use the central Azure Monitor alert in Lab C ([notifications for workflow runs](https://docs.github.com/en/actions/concepts/workflows-and-actions/notifications-for-workflow-runs), [configure notifications](https://docs.github.com/en/account-and-profile/managing-subscriptions-and-notifications-on-github/setting-up-notifications/configuring-notifications)). Actions metrics show failure rate and duration per workflow ([view Actions metrics](https://docs.github.com/en/actions/how-tos/administer/view-metrics)).

1. **github.com → profile picture → Settings → Notifications → System → Actions** → tick **Email** (and/or Web) → **Only notify for failed workflows** → save.
2. Run one more failing CI run (command below): you get a failure email for *Day 15 CI*.
3. Repo → **Insights → Actions Performance Metrics** → **Workflows** tab → *Day 15 CI* shows failure rate and average run time; period *Current week*; data uses **UTC days**; download CSV with the download icon ([view Actions metrics](https://docs.github.com/en/actions/how-tos/administer/view-metrics)).

**PowerShell**
```powershell
# One more failing run (sends the failure email and a third GitHub row to Log Analytics).
gh workflow run day15-ci.yml --repo $env:GH_REPO -f fail=true
# List only failed runs of this repo.
gh run list --repo $env:GH_REPO --status failure --json workflowName,url,createdAt --jq '.[] | [.workflowName, .createdAt, .url] | @tsv'
```

**Ubuntu (bash)**
```bash
# One more failing run (sends the failure email and a third GitHub row to Log Analytics).
gh workflow run day15-ci.yml --repo "$GH_REPO" -f fail=true
# List only failed runs of this repo.
gh run list --repo "$GH_REPO" --status failure --json workflowName,url,createdAt --jq '.[] | [.workflowName, .createdAt, .url] | @tsv'
```

**Expected result:** two (then more) failed `Day 15 CI` rows; times are UTC (`Z`), so add 5:30 for IST.
**Common errors:** no email: the setting is per **user**, and only for runs that user triggered;

#### Verify Lab B

**PowerShell**
```powershell
# Project items with Status and Points (expect 3 items).
gh project item-list $env:PROJ_NO --owner "@me" --format json --jq '.items[] | [.title, .status, .points] | @tsv'
# GitHub rows in Log Analytics by result (expect succeeded 1, failed 2).
az monitor log-analytics query --workspace $env:LAW_CUSTOMER_ID --analytics-query "DevOpsRuns_CL | where Source == 'GitHub' | summarize Runs=count() by Result" -o table
```

**Ubuntu (bash)**
```bash
# Project items with Status and Points (expect 3 items).
gh project item-list "$PROJ_NO" --owner "@me" --format json --jq '.items[] | [.title, .status, .points] | @tsv'
# GitHub rows in Log Analytics by result (expect succeeded 1, failed 2).
az monitor log-analytics query --workspace "$LAW_CUSTOMER_ID" --analytics-query "DevOpsRuns_CL | where Source == 'GitHub' | summarize Runs=count() by Result" -o table
```

**Expected result:** three items; `succeeded 1`, `failed 2`. If `points` prints empty, run the first command once without `--jq` to see the key names `gh` uses.

#### Cleanup Lab B (documentation only: you run it when you're done)

Run Lab C Step C3 first (it triggers one more failing CI run).

**PowerShell**
```powershell
# Delete the user project (charts go with it).
gh project delete $env:PROJ_NO --owner "@me"
# Delete the lab repo (needs the delete_repo scope: gh auth refresh -s delete_repo).
gh repo delete $env:GH_REPO --yes
# Remove the GitHub federated credential from the identity (or let the Lab 0 resource-group cleanup remove the identity).
az identity federated-credential delete --name fic-gh-day15 --identity-name $env:UAMI --resource-group $env:RG --yes
```

**Ubuntu (bash)**
```bash
# Delete the user project (charts go with it).
gh project delete "$PROJ_NO" --owner "@me"
# Delete the lab repo (needs the delete_repo scope: gh auth refresh -s delete_repo).
gh repo delete "$GH_REPO" --yes
# Remove the GitHub federated credential from the identity (or let the Lab 0 resource-group cleanup remove the identity).
az identity federated-credential delete --name fic-gh-day15 --identity-name "$UAMI" --resource-group "$RG" --yes
```

Then, if you prefer emails for every run again: **Settings → Notifications → System → Actions** → untick *Only notify for failed workflows*.

#### Low-cost notes (Lab B)
- Standard GitHub-hosted runners are free for **public** repos; each run here takes seconds ([Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions)).
- Projects, insights charts, notifications and Actions metrics have no charge.

---

### Lab C: Azure Monitor: one failure alert for both platforms, recovery and failure-rate KQL, a Grafana dashboard, and (optional) the Azure DevOps audit stream (35 min, ≈ ₹2 per day while the rule is enabled)

#### Lab C prerequisites

**Accounts, roles and data**

| Item | Needed for |
|---|---|
| Labs 0, A and B done: `DevOpsRuns_CL` has rows from **both** `AzureDevOps` and `GitHub` | Alert and queries |
| **Monitoring Contributor** (or Contributor/Owner) on `rg-az401-day15`; you're Owner from Lab 0 | Action group, alert rule, Grafana dashboard ([alert permissions](https://learn.microsoft.com/en-us/azure/azure-monitor/alerts/alerts-create-log-alert-rule)) |
| Mailbox you can read (default below: `vijay.r57@outlook.com`) | Alert email |
| Optional C6: **Project Collection Administrator** (or *Manage audit streams* + *View audit log*) in an **Entra-backed** org, and auditing turned on in **Organization settings → Policies** | Audit stream ([audit streaming](https://learn.microsoft.com/en-us/azure/devops/organizations/audit/auditing-streaming?view=azure-devops)) |

**Tools:** Azure CLI 2.92.0+ (the `scheduled-query` and `log-analytics` commands install as **extensions** on first use) ([az monitor scheduled-query](https://learn.microsoft.com/en-us/cli/azure/monitor/scheduled-query?view=azure-cli-latest), [az monitor log-analytics query](https://learn.microsoft.com/en-us/cli/azure/monitor/log-analytics?view=azure-cli-latest)); `az`, `gh` signed in as in Labs A and B.

**Environment variables (Lab C)**

| PowerShell / bash | Value |
|---|---|
| `$env:AG` / `AG` | `ag-az401-d15` |
| `$env:ALERT` / `ALERT` | `alert-az401-d15-pipeline-failed` |
| `$env:ALERT_EMAIL` / `ALERT_EMAIL` | `vijay.r57@outlook.com` (change if you like) |
| Set by the steps | `AG_ID` |

**Verify prerequisites**

**PowerShell**
```powershell
# Lab C variables.
$env:AG = "ag-az401-d15"; $env:ALERT = "alert-az401-d15-pipeline-failed"; $env:ALERT_EMAIL = "vijay.r57@outlook.com"
# Allow extensions to install without a prompt (scheduled-query, log-analytics).
az config set extension.use_dynamic_install=yes_without_prompt
# Rows per platform and result in the shared table (expect AzureDevOps and GitHub rows).
az monitor log-analytics query --workspace $env:LAW_CUSTOMER_ID --analytics-query "DevOpsRuns_CL | summarize Runs=count() by Source, Result" -o table
# Names are free in the resource group (expect two empty lines).
az monitor action-group list -g $env:RG --query "[?name=='$($env:AG)'].id" -o tsv; az monitor scheduled-query list -g $env:RG --query "[?name=='$($env:ALERT)'].id" -o tsv
```

**Ubuntu (bash)**
```bash
# Lab C variables.
export AG=ag-az401-d15 ALERT=alert-az401-d15-pipeline-failed ALERT_EMAIL=vijay.r57@outlook.com
# Allow extensions to install without a prompt (scheduled-query, log-analytics).
az config set extension.use_dynamic_install=yes_without_prompt
# Rows per platform and result in the shared table (expect AzureDevOps and GitHub rows).
az monitor log-analytics query --workspace "$LAW_CUSTOMER_ID" --analytics-query "DevOpsRuns_CL | summarize Runs=count() by Source, Result" -o table
# Names are free in the resource group (expect two empty lines).
az monitor action-group list -g "$RG" --query "[?name=='$AG'].id" -o tsv; az monitor scheduled-query list -g "$RG" --query "[?name=='$ALERT'].id" -o tsv
```

**Expected result:** rows such as `AzureDevOps failed 2`, `AzureDevOps succeeded 1`, `GitHub failed 2`, `GitHub succeeded 1`, then two empty lines.

---

#### Step C1: Create the action group (2 min)

**Goal:** action group `ag-az401-d15` with one email receiver.
**Why:** *Configure alerts for events in Azure Pipelines and GitHub Actions*: alert rules don't notify anyone by themselves; they call an **action group** (email, SMS, webhook, Logic App, Function, ITSM …) ([action groups](https://learn.microsoft.com/en-us/azure/azure-monitor/alerts/action-groups), [az monitor action-group create](https://learn.microsoft.com/en-us/cli/azure/monitor/action-group?view=azure-cli-latest#az-monitor-action-group-create)).

**PowerShell**
```powershell
# Action group with one email receiver (short name max 12 characters); keep its ID.
$env:AG_ID = az monitor action-group create -g $env:RG -n $env:AG --short-name az401d15 --action email devops-oncall $env:ALERT_EMAIL --query id -o tsv; "AG_ID=$env:AG_ID"
```

**Ubuntu (bash)**
```bash
# Action group with one email receiver (short name max 12 characters); keep its ID.
export AG_ID=$(az monitor action-group create -g "$RG" -n "$AG" --short-name az401d15 --action email devops-oncall "$ALERT_EMAIL" --query id -o tsv); echo "AG_ID=$AG_ID"
```

**Expected result:** `AG_ID=/subscriptions/…/actionGroups/ag-az401-d15`; the receiver gets a confirmation that it was added to the action group (a **new** email address first gets a one-time passcode validation request) ([action groups](https://learn.microsoft.com/en-us/azure/azure-monitor/alerts/action-groups)).
**Portal path:** **Monitor → Alerts → Action groups → ag-az401-d15** → *Test action group* sends a sample email.
**Common errors:** `short name … too long`: 12 characters max.

#### Step C2: Create one log search alert for failed runs from both platforms (3 min)

**Goal:** `alert-az401-d15-pipeline-failed`: every **15 minutes**, count `Result == "failed"` rows in the last 15 minutes; fire (severity 2) when the count is above 0.
**Why:** one rule on the **shared table** covers Azure Pipelines **and** GitHub Actions and notifies a group, not just the person who queued the run. A 15-minute frequency is the cheapest meter that's still useful (₹46.45 per rule per month in Central India, read 8 Dec 2026) ([log search alerts](https://learn.microsoft.com/en-us/azure/azure-monitor/alerts/alerts-types#log-alerts), [create a log search alert](https://learn.microsoft.com/en-us/azure/azure-monitor/alerts/alerts-create-log-alert-rule), [Azure Monitor pricing](https://azure.microsoft.com/en-us/pricing/details/monitor/)).

**PowerShell**
```powershell
# Log search alert on the workspace: count failed runs every 15 min over a 15-min window, email via the action group.
az monitor scheduled-query create -g $env:RG -n $env:ALERT --scopes $env:LAW_ID --condition "count 'Failures' > 0" --condition-query Failures="DevOpsRuns_CL | where Result == 'failed'" --evaluation-frequency 15m --window-size 15m --severity 2 --action-groups $env:AG_ID --description "Any failed Azure Pipelines run or GitHub Actions workflow (Day 15)" --query "{name:name, enabled:enabled, frequency:evaluationFrequency}" -o table
```

**Ubuntu (bash)**
```bash
# Log search alert on the workspace: count failed runs every 15 min over a 15-min window, email via the action group.
az monitor scheduled-query create -g "$RG" -n "$ALERT" --scopes "$LAW_ID" --condition "count 'Failures' > 0" --condition-query Failures="DevOpsRuns_CL | where Result == 'failed'" --evaluation-frequency 15m --window-size 15m --severity 2 --action-groups "$AG_ID" --description "Any failed Azure Pipelines run or GitHub Actions workflow (Day 15)" --query "{name:name, enabled:enabled, frequency:evaluationFrequency}" -o table
```

**Expected result:** `alert-az401-d15-pipeline-failed  True  PT15M`.
**Portal path:** **Monitor → Alerts → Alert rules → alert-az401-d15-pipeline-failed** (Condition shows the KQL; *Actions* shows `ag-az401-d15`).
**Common errors:** `Failed to resolve table or column`: the query is validated on creation; the table must exist (Lab 0). `unrecognized arguments`: old extension; run `az extension update --name scheduled-query`.

#### Step C3: Fire the alert from both platforms, then recover (5 min + up to 30 min wait)

**Goal:** one new failing run on each platform (the rule only sees rows that arrive after it exists), then one passing run on each so you can measure recovery.
**Why:** proves the end-to-end path: run → Logs Ingestion API → table → alert → action group email.

**PowerShell**
```powershell
# Fail once on each platform.
az pipelines run --id $env:PIPE_ID --branch $env:BRANCH --parameters fail=true -o none; gh workflow run day15-ci.yml --repo $env:GH_REPO -f fail=true
# Wait about 5 minutes, then recover once on each platform (these are the "fix" runs).
Start-Sleep 300; az pipelines run --id $env:PIPE_ID --branch $env:BRANCH -o none; gh workflow run day15-ci.yml --repo $env:GH_REPO -f fail=false
# Fired alerts for this rule (repeat after the next 15-minute evaluation if it's still empty).
az rest --method get --url "https://management.azure.com/subscriptions/$($env:SUB_ID)/providers/Microsoft.AlertsManagement/alerts?api-version=2019-03-01&timeRange=1d" --query "value[?contains(properties.essentials.alertRule, '$($env:ALERT)')].{name:name, severity:properties.essentials.severity, state:properties.essentials.monitorCondition, fired:properties.essentials.startDateTime}" -o table
```

**Ubuntu (bash)**
```bash
# Fail once on each platform.
az pipelines run --id "$PIPE_ID" --branch "$BRANCH" --parameters fail=true -o none; gh workflow run day15-ci.yml --repo "$GH_REPO" -f fail=true
# Wait about 5 minutes, then recover once on each platform (these are the "fix" runs).
sleep 300; az pipelines run --id "$PIPE_ID" --branch "$BRANCH" -o none; gh workflow run day15-ci.yml --repo "$GH_REPO" -f fail=false
# Fired alerts for this rule (repeat after the next 15-minute evaluation if it's still empty).
az rest --method get --url "https://management.azure.com/subscriptions/$SUB_ID/providers/Microsoft.AlertsManagement/alerts?api-version=2019-03-01&timeRange=1d" --query "value[?contains(properties.essentials.alertRule, '$ALERT')].{name:name, severity:properties.essentials.severity, state:properties.essentials.monitorCondition, fired:properties.essentials.startDateTime}" -o table
```

**Expected result:** within about 15–30 minutes (ingestion latency plus the 15-minute schedule), a row `alert-az401-d15-pipeline-failed  Sev2  Fired  …Z` (UTC, add 5:30 for IST) and an **Azure Monitor alert** email. Because the condition counts all failures in the window, both platforms' failures usually land in **one** alert ([alert types](https://learn.microsoft.com/en-us/azure/azure-monitor/alerts/alerts-types), [Alerts Management REST](https://learn.microsoft.com/en-us/rest/api/alerts-management/alerts/alerts/get-all?view=rest-alerts-management-alerts-2019-03-01)).
**Portal path:** **Monitor → Alerts** (filter *Alert rule* = the rule) → open the alert → *View query results*.
**Common errors:** no alert after 30 minutes: check the rows arrived (`DevOpsRuns_CL | where TimeGenerated > ago(30m)`), and that `TimeGenerated` in the record is the **current** UTC time; rows with old timestamps fall outside the 15-minute window. The daily cap (Lab 0) stops ingestion **and therefore alerts** when hit ([daily cap](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/daily-cap)).

#### Step C4: Failure rate, duration and time to recover with KQL (5 min)

**Goal:** three saved KQL files: failure rate and average duration per pipeline/workflow, runs per hour by result, and **mean time to recover** (failed run → next succeeded run of the same pipeline).
**Why:** *Design dashboards, including … time to recovery*: the same table gives one cross-platform view; `next()` works on a **serialized** (sorted) row set ([Kusto next()](https://learn.microsoft.com/en-us/kusto/query/next-function), [Kusto serialize](https://learn.microsoft.com/en-us/kusto/query/serialize-operator)). This is a **build** recovery proxy; DORA's *failed deployment recovery time* measures production deployments ([DORA metrics](https://dora.dev/guides/dora-metrics/)). Day 16 goes deeper into KQL.

Save these three files in your work folder (`~/az401-day15`), for example with `code "$WORK/q-health.kql"` (bash) or `code "$env:WORK/q-health.kql"` (PowerShell):

`q-health.kql`
```kusto
// Failure rate and average duration per platform and pipeline/workflow, last 7 days.
DevOpsRuns_CL
| where TimeGenerated > ago(7d)
| summarize Runs = count(), Failed = countif(Result == "failed"), AvgSec = avg(DurationSec) by Source, Pipeline
| extend FailureRatePct = round(100.0 * Failed / Runs, 1)
| order by FailureRatePct desc
```

`q-hourly.kql`
```kusto
// Runs per hour by result (use as a stacked column in Grafana or Logs).
DevOpsRuns_CL
| where TimeGenerated > ago(1d)
| summarize Runs = count() by bin(TimeGenerated, 1h), Result
```

`q-recovery.kql`
```kusto
// Time to recover: minutes from a failed run to the next succeeded run of the same pipeline/workflow.
DevOpsRuns_CL
| where TimeGenerated > ago(7d) and Result in ("failed", "succeeded")
| sort by Source asc, Pipeline asc, TimeGenerated asc
| extend NextResult = next(Result), NextTime = next(TimeGenerated), NextSource = next(Source), NextPipeline = next(Pipeline)
| where Result == "failed" and NextResult == "succeeded" and Source == NextSource and Pipeline == NextPipeline
| summarize Recoveries = count(), MeanMinutesToRecover = round(avg(datetime_diff("second", NextTime, TimeGenerated)) / 60.0, 1) by Source, Pipeline
```

**PowerShell**
```powershell
# Run each saved query (Azure CLI reads an argument from a file with the @ prefix).
foreach ($q in "q-health", "q-hourly", "q-recovery") { "== $q"; az monitor log-analytics query --workspace $env:LAW_CUSTOMER_ID --analytics-query "@$env:WORK/$q.kql" -o table }
```

**Ubuntu (bash)**
```bash
# Run each saved query (Azure CLI reads an argument from a file with the @ prefix).
for q in q-health q-hourly q-recovery; do echo "== $q"; az monitor log-analytics query --workspace "$LAW_CUSTOMER_ID" --analytics-query "@$WORK/$q.kql" -o table; done
```

**Expected result:** `q-health` shows `az401-day15-telemetry` and `Day 15 CI` with failure rates around 50–75 %; `q-recovery` shows one recovery per platform (from the Step C3 runs), measured from the **last** failure before the fix ([az monitor log-analytics query](https://learn.microsoft.com/en-us/cli/azure/monitor/log-analytics?view=azure-cli-latest#az-monitor-log-analytics-query), [Azure CLI troubleshooting: @file values](https://learn.microsoft.com/en-us/cli/azure/use-azure-cli-successfully-troubleshooting?view=azure-cli-latest)).
**Portal path:** **Log Analytics workspaces → law-az401-d15 → Logs** → paste a query → *Run* (KQL mode).
**Common errors:** `q-recovery` empty: no succeeded run came **after** a failure yet (Step C3 second half). `datetime_diff` returns a long; dividing by `60.0` keeps decimals.

#### Step C5: Azure Monitor dashboard with Grafana (portal, 7 min)

**Goal:** a Grafana dashboard *DevOps health (Day 15)* with three panels from the Step C4 queries.
**Why:** *Design dashboards*: **Azure Monitor dashboards with Grafana** run in the Azure portal at **no cost and with no setup**, support **Azure Monitor Logs (KQL)**, and are saved as Azure resources with Azure RBAC; they don't support Grafana alerts, so alerting stays in Azure Monitor (Step C2) ([Grafana options](https://learn.microsoft.com/en-us/azure/azure-monitor/visualize/visualize-grafana-overview)).

1. **Azure portal → Monitor → Dashboards with Grafana → New → New dashboard → Add visualization**.
2. Data source **Azure Monitor** → service **Logs** → resource **law-az401-d15** → paste `q-health.kql` → visualization **Table** → title *Pipeline health (7 days)*.
3. **Add → Visualization** → Logs → paste `q-hourly.kql` → visualization **Time series** (or *Bar chart*) → title *Runs per hour by result*.
4. **Add → Visualization** → Logs → paste `q-recovery.kql` → visualization **Stat**, field *MeanMinutesToRecover* → title *Mean time to recover (min)*.
5. **Save dashboard** → name *DevOps health (Day 15)* → resource group **rg-az401-day15**, region **Central India** (so the Lab 0 cleanup removes it with the group).
6. Optional: add the Grafana dashboard's URL to the Markdown widget on the Azure DevOps dashboard (Step A6) so both views link to each other.

**Common errors:** *No data*: the time picker (top right) is narrower than the query's `ago()`; set it to *Last 7 days*. Panel shows raw JSON: switch the query's *Format as* to **Table**.

#### Step C6 (optional, preview): Stream Azure DevOps audit events into the same workspace (portal, 5 min)

**Goal:** an Azure DevOps **audit stream** to **Azure Monitor Logs** so audit events (for example policy or permission changes) land in the `AzureDevOpsAuditing` table, where you can keep them beyond the 90-day in-product audit log and alert on them.
**Why:** *Configure Azure Monitor and Log Analytics to integrate with Azure DevOps*: the native integration for **organization activity** (not pipeline results) ([audit streaming](https://learn.microsoft.com/en-us/azure/devops/organizations/audit/auditing-streaming?view=azure-devops), [access audit log](https://learn.microsoft.com/en-us/azure/devops/organizations/audit/azure-devops-auditing?view=azure-devops)).

1. If **Organization settings → Auditing** is missing: **Organization settings → Policies** (under *Security*) → **Log Audit Events** → **On** (a PCA must do this; auditing is off by default) ([access audit log](https://learn.microsoft.com/en-us/azure/devops/organizations/audit/azure-devops-auditing?view=azure-devops)).
2. **Organization settings → Auditing → Streams → New stream → Azure Monitor Logs**.
3. Paste the **workspace resource ID** (`LAW_ID`; print it with `"$env:LAW_ID"` in PowerShell or `echo "$LAW_ID"` in bash) and your **Tenant ID** (`TENANT_ID`) → **Sign in to Azure** with your account (it has access to the workspace) → **Set up**.
4. Make an auditable change (for example, edit the description of service connection `sc-az401-d15-telemetry`) and, after up to 30 minutes, run in **Logs**: `AzureDevOpsAuditing | where TimeGenerated > ago(1h) | take 10`.

**Notes:** at most **two streams per target type**; events flow within **half an hour or less**; this costs only ingestion (inside the free 5 GB for a lab org) ([audit streaming](https://learn.microsoft.com/en-us/azure/devops/organizations/audit/auditing-streaming?view=azure-devops)). For GitHub, **audit log streaming** (Azure Blob Storage, Azure Event Hubs, Amazon S3, Datadog, Google Cloud Storage, Splunk) is an **Enterprise Cloud** feature, so it isn't available on GitHub Free ([stream the audit log](https://docs.github.com/en/enterprise-cloud@latest/admin/monitoring-activity-in-your-enterprise/reviewing-audit-logs-for-your-enterprise/streaming-the-audit-log-for-your-enterprise)).

#### Step C7 (optional): Ask an agent about the telemetry (MCP, 3 min)

**Goal:** query the same data in natural language from VS Code (GitHub Copilot agent mode) or Cursor.
**Why:** the exam includes agent-assisted operations; the **Azure MCP Server** can query Log Analytics tables, and the **GitHub MCP Server** `actions` toolset lists runs and fetches job logs ([Azure MCP Server](https://github.com/microsoft/mcp/blob/main/servers/Azure.Mcp.Server/README.md), [GitHub MCP Server](https://github.com/github/github-mcp-server)).

Prompts to try (read-only):
- *"Using Azure MCP, query the DevOpsRuns_CL table in Log Analytics workspace law-az401-d15 (resource group rg-az401-day15) and give me failure rate per Source and Pipeline for the last 24 hours."*
- *"Using the GitHub MCP server, list failed runs of the Day 15 CI workflow in vijayraavi/az401-day15-monitoring and summarise the error from the latest job log."*

Check that the agent's numbers match `q-health.kql`; agents can get the time range wrong, so always compare with the query.

#### Verify Lab C

**PowerShell**
```powershell
# Alert rule enabled with the action group attached.
az monitor scheduled-query show -g $env:RG -n $env:ALERT --query "{enabled:enabled, frequency:evaluationFrequency, actionGroups:actions.actionGroups}" -o json
# Failure count the rule would see right now (last 15 minutes).
az monitor log-analytics query --workspace $env:LAW_CUSTOMER_ID --analytics-query "DevOpsRuns_CL | where TimeGenerated > ago(15m) and Result == 'failed' | count" -o table
```

**Ubuntu (bash)**
```bash
# Alert rule enabled with the action group attached.
az monitor scheduled-query show -g "$RG" -n "$ALERT" --query "{enabled:enabled, frequency:evaluationFrequency, actionGroups:actions.actionGroups}" -o json
# Failure count the rule would see right now (last 15 minutes).
az monitor log-analytics query --workspace "$LAW_CUSTOMER_ID" --analytics-query "DevOpsRuns_CL | where TimeGenerated > ago(15m) and Result == 'failed' | count" -o table
```

**Expected result:** `enabled: true`, `PT15M`, the action group ID; plus the alert email from Step C3 in your inbox and the Grafana dashboard with three panels.

#### Cleanup Lab C (documentation only: you run it when you're done)

**PowerShell**
```powershell
# Stop the only paid item first: disable the rule (disabled rules aren't billed) ...
az monitor scheduled-query update -g $env:RG -n $env:ALERT --disabled true -o none
# ... or delete the rule and the action group outright.
az monitor scheduled-query delete -g $env:RG -n $env:ALERT --yes; az monitor action-group delete -g $env:RG -n $env:AG
```

**Ubuntu (bash)**
```bash
# Stop the only paid item first: disable the rule (disabled rules aren't billed) ...
az monitor scheduled-query update -g "$RG" -n "$ALERT" --disabled true -o none
# ... or delete the rule and the action group outright.
az monitor scheduled-query delete -g "$RG" -n "$ALERT" --yes; az monitor action-group delete -g "$RG" -n "$AG"
```

Portal-only items: **Organization settings → Auditing → Streams** → delete the Day 15 stream (if created in C6); the Grafana dashboard is removed with the resource group below (or delete it under **Monitor → Dashboards with Grafana**).

#### Cleanup Lab 0 (do this last; documentation only: you run it)

Do Labs A, B and C cleanup first. This removes the workspace, table, DCR, identity (with its federated credentials), action group, alert rule and Grafana dashboard in one go.

**PowerShell**
```powershell
# Remove your own test role assignment on the DCR (avoids an orphaned assignment).
az role assignment delete --assignee $env:ME_ID --role "Monitoring Metrics Publisher" --scope $env:DCR_ID
# Optional: delete the workspace permanently (skips the 14-day soft-delete, so the name is reusable at once).
az monitor log-analytics workspace delete -g $env:RG --workspace-name $env:LAW --force true --yes
# Delete the whole resource group (runs in the background).
az group delete -n $env:RG --yes --no-wait
# Remove the local lab folder (clones, JSON and KQL files).
Set-Location ~; Remove-Item -Recurse -Force $env:WORK
```

**Ubuntu (bash)**
```bash
# Remove your own test role assignment on the DCR (avoids an orphaned assignment).
az role assignment delete --assignee "$ME_ID" --role "Monitoring Metrics Publisher" --scope "$DCR_ID"
# Optional: delete the workspace permanently (skips the 14-day soft-delete, so the name is reusable at once).
az monitor log-analytics workspace delete -g "$RG" --workspace-name "$LAW" --force true --yes
# Delete the whole resource group (runs in the background).
az group delete -n "$RG" --yes --no-wait
# Remove the local lab folder (clones, JSON and KQL files).
cd ~ && rm -rf "$WORK"
```

**Expected result:** `az group exists -n rg-az401-day15` (*works in both*) prints `false` after a few minutes. Without `--force`, a deleted workspace stays **soft-deleted for 14 days** and can be recovered ([delete a workspace](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/delete-workspace)).

#### Low-cost notes (Lab C and the whole day)
- The **alert rule is the only meter that isn't free**: ≈ ₹1.50 per day at 15 minutes; disable or delete it as soon as you've seen the email ([Azure Monitor pricing](https://azure.microsoft.com/en-us/pricing/details/monitor/)).
- Never pick a 1-minute frequency for lab rules (₹278.73 per rule per month vs ₹46.45 at 15 minutes, Central India, read 8 Dec 2026).
- Ingestion stays inside the **5 GB per billing account per month** free allowance; the **daily cap** from Lab 0 is a safety net, but remember it also stops alerts when hit ([daily cap](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/daily-cap)).
- Azure Monitor dashboards with Grafana, action-group email (first 1,000 per month), managed identities and federated credentials cost nothing ([Grafana options](https://learn.microsoft.com/en-us/azure/azure-monitor/visualize/visualize-grafana-overview), [managed identities](https://learn.microsoft.com/en-us/entra/identity/managed-identities-azure-resources/overview)).

---

## 3. Exam traps

| Trap | Correct answer | Source |
|---|---|---|
| "Lead time and cycle time are the same" | **Lead time** = created → completed; **cycle time** = first *In Progress* → completed | [lead/cycle time](https://learn.microsoft.com/en-us/azure/devops/report/dashboards/cycle-time-and-lead-time?view=azure-devops) |
| Lead/Cycle Time widget can chart any work item type | Only types **added to a backlog**; filter further with **Field criteria** | [lead/cycle time](https://learn.microsoft.com/en-us/azure/devops/report/dashboards/cycle-time-and-lead-time?view=azure-devops) |
| Use the HTTP Data Collector API with the workspace key to send pipeline results | Use the **Logs Ingestion API** + **DCR** with an Entra identity (Monitoring Metrics Publisher **on the DCR**); the Data Collector API is legacy | [Logs Ingestion API](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/logs-ingestion-api-overview) |
| "A DCE is always required" | Not for **Direct** DCRs (built-in endpoint); a DCE is needed for **Private Link** | [DCE overview](https://learn.microsoft.com/en-us/azure/azure-monitor/data-collection/data-collection-endpoint-overview) |
| Post records to the **table** name | Post to the DCR **stream** (`Custom-…`); the DCR maps it to the `_CL` table | [Logs Ingestion API](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/logs-ingestion-api-overview) |
| Use diagnostic settings to send Azure DevOps audit logs to Log Analytics | Azure DevOps isn't an Azure resource: use an **audit stream** (preview) → `AzureDevOpsAuditing` | [audit streaming](https://learn.microsoft.com/en-us/azure/devops/organizations/audit/auditing-streaming?view=azure-devops) |
| GitHub personal Actions notifications alert the whole team | They cover only runs **you triggered**; team alerting needs webhooks (`workflow_run`/`workflow_job`) or a central Azure Monitor alert | [workflow run notifications](https://docs.github.com/en/actions/concepts/workflows-and-actions/notifications-for-workflow-runs) |
| A `workflow_run` workflow on a feature branch will fire | It triggers only if the workflow file is on the **default branch** | [events: workflow_run](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#workflow_run) |
| Group by works on historical GitHub charts | Historical charts (X-axis **Time**) don't offer Group by; current charts do | [configuring charts](https://docs.github.com/en/issues/planning-and-tracking-with-projects/viewing-insights-from-your-project/configuring-charts) |
| Archived project items still count in insights | Insights **don't track archived or deleted** items | [about insights](https://docs.github.com/en/issues/planning-and-tracking-with-projects/viewing-insights-from-your-project/about-insights-for-projects) |
| Lower alert frequency = more reliable, same price | Log search alerts are **priced by frequency**; 1 minute costs about 6× 15 minutes | [Azure Monitor pricing](https://azure.microsoft.com/en-us/pricing/details/monitor/) |
| A daily cap protects cost with no side effects | Hitting the cap **stops collection**, so alerts on that data stop too | [daily cap](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/daily-cap) |
| Grafana dashboards in the portal can alert | Azure Monitor dashboards with Grafana **don't support Grafana alerts**; use Azure Monitor alert rules | [Grafana options](https://learn.microsoft.com/en-us/azure/azure-monitor/visualize/visualize-grafana-overview) |

## 4. Key takeaways

1. **Measure flow in Boards** (Lead Time, Cycle Time, CFD) and **pipeline health in the pipeline Analytics tab**; a filtered Lead Time widget on incident bugs is a quick time-to-recovery view.
2. **One table for both platforms**: Azure Pipelines (`condition: always()` + `Agent.JobStatus`) and GitHub Actions (`workflow_run` completed) post to the **Logs Ingestion API** through a **Direct DCR**, signed in with **WIF/OIDC**; the DCR transformation normalises results.
3. **Least privilege**: the identity has only **Monitoring Metrics Publisher on the DCR** (plus Reader for the CLI sign-in); no workspace keys, no secrets.
4. **Native alerts are personal; Azure Monitor alerts are central**: ADO notifications/service hooks and GitHub notifications/webhooks for platform events, one **log search alert + action group** for "any failed run anywhere".
5. **GitHub Projects insights**: current charts (X-axis, Group by, Y-axis sum of a number field) vs **historical** (X-axis Time, burn-up); **Actions metrics** for workflow failure rate and duration.
6. **Audit** goes through **audit streams** (Azure DevOps, preview) and **audit log streaming** (GitHub Enterprise Cloud), not diagnostic settings.
7. **Cost**: ingestion inside 5 GB free, a **15-minute** rule at ≈ ₹46 per month, Grafana dashboards free; disable the rule after the lab.

## Sources

Every source below was read on Tue 8 Dec 2026 (IST).

**Study guide and plan:** [AZ-401 study guide](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/az-401)

**Azure DevOps (Microsoft Learn):** [audit streaming](https://learn.microsoft.com/en-us/azure/devops/organizations/audit/auditing-streaming?view=azure-devops) · [CFD](https://learn.microsoft.com/en-us/azure/devops/report/dashboards/cumulative-flow?view=azure-devops) · [lead/cycle time](https://learn.microsoft.com/en-us/azure/devops/report/dashboards/cycle-time-and-lead-time?view=azure-devops) · [dashboards](https://learn.microsoft.com/en-us/azure/devops/report/dashboards/dashboards?view=azure-devops) · [pipeline reports](https://learn.microsoft.com/en-us/azure/devops/pipelines/reports/pipelinereport?view=azure-devops) · [widget catalog](https://learn.microsoft.com/en-us/azure/devops/report/dashboards/widget-catalog?view=azure-devops) · [Dashboards - Create](https://learn.microsoft.com/en-us/rest/api/azure/devops/dashboard/dashboards/create?view=azure-devops-rest-7.1) · [Widgets - Create](https://learn.microsoft.com/en-us/rest/api/azure/devops/dashboard/widgets/create?view=azure-devops-rest-7.1) · [Widget Types](https://learn.microsoft.com/en-us/rest/api/azure/devops/dashboard/widget-types/get-widget-types?view=azure-devops-rest-7.1) · [what is Analytics](https://learn.microsoft.com/en-us/azure/devops/report/powerbi/what-is-analytics?view=azure-devops) · [about notifications](https://learn.microsoft.com/en-us/azure/devops/organizations/notifications/about-notifications?view=azure-devops) · [service hook events](https://learn.microsoft.com/en-us/azure/devops/service-hooks/events?view=azure-devops) · [approvals and checks](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops) · [predefined variables](https://learn.microsoft.com/en-us/azure/devops/pipelines/build/variables?view=azure-devops) · [Entra tokens with CLI](https://learn.microsoft.com/en-us/azure/devops/cli/entra-tokens?view=azure-devops) · [automate WIF](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/automate-service-connections?view=azure-devops) · [conditions](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/conditions?view=azure-devops) · [runtime parameters](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/runtime-parameters?view=azure-devops) · [AzureCLI@2](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/azure-cli-v2?view=azure-pipelines) · [Pipeline Permissions - Update](https://learn.microsoft.com/en-us/rest/api/azure/devops/approvalsandchecks/pipeline-permissions/update-pipeline-permisions-for-resource?view=azure-devops-rest-7.1) · [troubleshoot WIF](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/troubleshoot-workload-identity?view=azure-devops) · [show bugs on backlogs](https://learn.microsoft.com/en-us/azure/devops/organizations/settings/show-bugs-on-backlog?view=azure-devops) · [manage team notifications](https://learn.microsoft.com/en-us/azure/devops/organizations/notifications/manage-team-group-global-organization-notifications?view=azure-devops) · [access audit log](https://learn.microsoft.com/en-us/azure/devops/organizations/audit/azure-devops-auditing?view=azure-devops)

**Azure Monitor and Log Analytics (Microsoft Learn):** [cost logs](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/cost-logs) · [daily cap](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/daily-cap) · [Grafana options](https://learn.microsoft.com/en-us/azure/azure-monitor/visualize/visualize-grafana-overview) · [Logs Ingestion API](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/logs-ingestion-api-overview) · [workspace overview](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/log-analytics-workspace-overview) · [delete workspace](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/delete-workspace) · [create a custom table](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/create-custom-table) · [transformation KQL](https://learn.microsoft.com/en-us/azure/azure-monitor/data-collection/data-collection-transformations-kql) · [DCE overview](https://learn.microsoft.com/en-us/azure/azure-monitor/data-collection/data-collection-endpoint-overview) · [DCR structure](https://learn.microsoft.com/en-us/azure/azure-monitor/data-collection/data-collection-rule-structure) · [DCR overview](https://learn.microsoft.com/en-us/azure/azure-monitor/data-collection/data-collection-rule-overview) · [use Grafana dashboards](https://learn.microsoft.com/en-us/azure/azure-monitor/visualize/visualize-use-grafana-dashboards) · [alert types](https://learn.microsoft.com/en-us/azure/azure-monitor/alerts/alerts-types) · [action groups](https://learn.microsoft.com/en-us/azure/azure-monitor/alerts/action-groups) · [alert permissions](https://learn.microsoft.com/en-us/azure/azure-monitor/alerts/alerts-create-log-alert-rule) · [log search alerts](https://learn.microsoft.com/en-us/azure/azure-monitor/alerts/alerts-types#log-alerts) · [Alerts Management REST](https://learn.microsoft.com/en-us/rest/api/alerts-management/alerts/alerts/get-all?view=rest-alerts-management-alerts-2019-03-01)

**Azure CLI, Entra and Kusto (Microsoft Learn):** [managed identities](https://learn.microsoft.com/en-us/entra/identity/managed-identities-azure-resources/overview) · [az monitor log-analytics workspace](https://learn.microsoft.com/en-us/cli/azure/monitor/log-analytics/workspace?view=azure-cli-latest) · [Upload](https://learn.microsoft.com/en-us/rest/api/ingestion/upload/upload?view=rest-ingestion-2023-01-01) · [az monitor action-group](https://learn.microsoft.com/en-us/cli/azure/monitor/action-group?view=azure-cli-latest) · [az monitor scheduled-query](https://learn.microsoft.com/en-us/cli/azure/monitor/scheduled-query?view=azure-cli-latest) · [az monitor log-analytics](https://learn.microsoft.com/en-us/cli/azure/monitor/log-analytics?view=azure-cli-latest) · [az group](https://learn.microsoft.com/en-us/cli/azure/group?view=azure-cli-latest) · [az monitor log-analytics workspace table](https://learn.microsoft.com/en-us/cli/azure/monitor/log-analytics/workspace/table?view=azure-cli-latest) · [DCR create](https://learn.microsoft.com/en-us/rest/api/monitor/data-collection-rules/create?view=rest-monitor-2024-03-11) · [DCR get](https://learn.microsoft.com/en-us/rest/api/monitor/data-collection-rules/get?view=rest-monitor-2024-03-11) · [UAMI trust](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation-create-trust-user-assigned-managed-identity) · [az role assignment](https://learn.microsoft.com/en-us/cli/azure/role/assignment?view=azure-cli-latest) · [az identity](https://learn.microsoft.com/en-us/cli/azure/identity?view=azure-cli-latest) · [az rest](https://learn.microsoft.com/en-us/cli/azure/reference-index?view=azure-cli-latest#az-rest) · [az pipelines](https://learn.microsoft.com/en-us/cli/azure/pipelines?view=azure-cli-latest) · [az boards](https://learn.microsoft.com/en-us/cli/azure/boards?view=azure-cli-latest) · [az boards work-item](https://learn.microsoft.com/en-us/cli/azure/boards/work-item?view=azure-cli-latest) · [az identity federated-credential](https://learn.microsoft.com/en-us/cli/azure/identity/federated-credential?view=azure-cli-latest) · [az pipelines variable](https://learn.microsoft.com/en-us/cli/azure/pipelines/variable?view=azure-cli-latest) · [az monitor action-group create](https://learn.microsoft.com/en-us/cli/azure/monitor/action-group?view=azure-cli-latest#az-monitor-action-group-create) · [Kusto next()](https://learn.microsoft.com/en-us/kusto/query/next-function) · [Kusto serialize](https://learn.microsoft.com/en-us/kusto/query/serialize-operator) · [az monitor log-analytics query](https://learn.microsoft.com/en-us/cli/azure/monitor/log-analytics?view=azure-cli-latest#az-monitor-log-analytics-query) · [Azure CLI troubleshooting: @file values](https://learn.microsoft.com/en-us/cli/azure/use-azure-cli-successfully-troubleshooting?view=azure-cli-latest)

**GitHub Docs and GitHub CLI:** [Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions) · [manage environments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments) · [about insights](https://docs.github.com/en/issues/planning-and-tracking-with-projects/viewing-insights-from-your-project/about-insights-for-projects) · [Actions metrics](https://docs.github.com/en/actions/concepts/metrics) · [creating charts](https://docs.github.com/en/issues/planning-and-tracking-with-projects/viewing-insights-from-your-project/creating-charts) · [configuring charts](https://docs.github.com/en/issues/planning-and-tracking-with-projects/viewing-insights-from-your-project/configuring-charts) · [Pulse](https://docs.github.com/en/repositories/viewing-activity-and-data-for-your-repository/viewing-a-summary-of-repository-activity) · [repository graphs](https://docs.github.com/en/repositories/viewing-activity-and-data-for-your-repository/about-repository-graphs) · [view metrics](https://docs.github.com/en/actions/how-tos/administer/view-metrics) · [manage Actions notifications](https://docs.github.com/en/subscriptions-and-notifications/how-tos/managing-github-actions-notifications) · [workflow run notifications](https://docs.github.com/en/actions/concepts/workflows-and-actions/notifications-for-workflow-runs) · [webhook events](https://docs.github.com/en/webhooks/webhook-events-and-payloads) · [events that trigger workflows](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows) · [stream the audit log](https://docs.github.com/en/enterprise-cloud@latest/admin/monitoring-activity-in-your-enterprise/reviewing-audit-logs-for-your-enterprise/streaming-the-audit-log-for-your-enterprise) · [REST: workflow runs](https://docs.github.com/en/rest/actions/workflow-runs) · [OIDC in Azure](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-azure) · [OIDC reference](https://docs.github.com/en/actions/reference/security/oidc) · [REST: OIDC](https://docs.github.com/en/rest/actions/oidc) · [REST: environments](https://docs.github.com/en/rest/deployments/environments) · [events: workflow_run](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#workflow_run) · [secure use](https://docs.github.com/en/actions/reference/security/secure-use) · [configure notifications](https://docs.github.com/en/account-and-profile/managing-subscriptions-and-notifications-on-github/setting-up-notifications/configuring-notifications)

**Pricing:** [Azure Monitor pricing](https://azure.microsoft.com/en-us/pricing/details/monitor/) · [retail prices API](https://learn.microsoft.com/en-us/rest/api/cost-management/retail-prices/azure-retail-prices) · [Azure DevOps pricing](https://azure.microsoft.com/en-us/pricing/details/devops/azure-devops-services/)

**Changelogs, releases and repos:** [Azure MCP Server README](https://github.com/microsoft/mcp/blob/main/servers/Azure.Mcp.Server/README.md) · [github-mcp-server README](https://github.com/github/github-mcp-server) · [Sprint 271](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/sprint-271-update) · [Message center AZ561564](https://mc.merill.net/message/AZ561564) · [GitHub CLI releases](https://github.com/cli/cli/releases) · [Azure CLI releases](https://github.com/Azure/azure-cli/releases) · [PowerShell releases](https://github.com/PowerShell/PowerShell/releases) · [Ubuntu 24.04 image](https://github.com/actions/runner-images/blob/main/images/ubuntu/Ubuntu2404-Readme.md) · [gh project item-edit](https://cli.github.com/manual/gh_project_item-edit) · [gh project](https://cli.github.com/manual/gh_project) · [gh issue create](https://cli.github.com/manual/gh_issue_create) · [gh project field-create](https://cli.github.com/manual/gh_project_field-create) · [gh project link](https://cli.github.com/manual/gh_project_link) · [gh variable set](https://cli.github.com/manual/gh_variable_set) · [azure/login](https://github.com/Azure/login) · [gh workflow run](https://cli.github.com/manual/gh_workflow_run) · [gh run list](https://cli.github.com/manual/gh_run_list)

**Other:** [DORA metrics](https://dora.dev/guides/dora-metrics/)
