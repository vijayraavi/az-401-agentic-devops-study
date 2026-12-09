# Day 16 (Wed 9 Dec 2026): Instrumentation with AI agents: Azure SRE Agent, Azure Copilot Observability Agent, Application Insights distributed tracing, CPU/memory/disk/network analysis, GitHub Copilot agent logs, and KQL plus natural-language queries

**Domain 5: Implement an instrumentation strategy (15–20%)**
Study-guide bullets covered today, quoted as written ([source](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/az-401)):
- *Monitor Azure workloads by using AI agents*
  - Deploy and configure Azure Copilot Observability Agent
  - Deploy and configure Azure SRE Agent
  - Investigate and resolve issues raised by Azure SRE Agent
- *Analyze metrics from instrumentation by using AI agents*
  - Analyze infrastructure performance indicators, including CPU, memory, disk, and network
  - Analyze application performance by using telemetry and instrumentation data
  - Analyze distributed tracing by using Azure Monitor Application Insights
  - Configure and collection and management GitHub Copilot agent logs *(sic: this is the study guide's wording)*
  - Interrogate logs by using natural language queries or basic Kusto Query Language (KQL) queries

Day 15 covered the DevOps platform itself: dashboards, pipeline telemetry and alerts ([Day 15](../day-15/lesson.md)). Today covers the **workload** side. You'll instrument a small two-service app with OpenTelemetry, follow one request across services, and gate a pipeline on KQL. Then you'll let AI agents (Azure Copilot, the Observability Agent, the SRE Agent and the GitHub Copilot cloud agent) do some of the investigating, and you'll audit what they did.

Time box: about 3 h 30 min. That's 50 min of concepts, about 2 h 20 min of labs (Lab D is docs-first), and 20 min for the cheat sheet and questions.
Lab assets reused:
- The Entra-backed Azure DevOps organization and project **`az401-lab`** (Day 1) with its repo `az401-lab`.
- The free Microsoft-hosted parallel job (Day 6).
- The WIF/OIDC patterns from Days 12 and 15.
- Your GitHub account `vijayraavi` (Copilot Pro) with GitHub CLI.
- Your MCT Azure subscription.

Today's **new, throwaway** resources:
- Resource group `rg-az401-day16`, holding the workspace, Application Insights, the managed identity and the optional VM/agent.
- Branch `day16-instrumentation` and pipeline `az401-day16-trace-gate` in Azure DevOps.
- A new **public** repo `vijayraavi/az401-day16-tracing`.

> **Cost today (you run everything yourself; nothing was created, changed or deleted in your Azure subscription, Azure DevOps org or GitHub account while this lesson was written).**
> - **Application Insights + Log Analytics: ₹0 in practice.** Workspace-based Application Insights stores data in Log Analytics. The **first 5 GB per billing account per month** of Analytics Logs ingestion is free, and after that the Central India price is ₹299.17 per GB (Day 15 figures: [Azure Monitor pricing](https://azure.microsoft.com/en-us/pricing/details/monitor/), [retail prices API](https://learn.microsoft.com/en-us/rest/api/cost-management/retail-prices/azure-retail-prices)). Today's app sends a few hundred rows (well under 1 MB), and Lab 0 also sets a daily cap ([daily cap](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/daily-cap)).
> - **Azure Copilot chat (natural language → KQL): ₹0.** Azure Copilot capabilities are available at no extra cost; the **Observability Agent** is the exception ([Azure Copilot overview](https://learn.microsoft.com/en-us/azure/copilot/overview)).
> - **Azure Copilot Observability Agent (optional): pay per use in Azure Agent Credits (AAC).** The retail price is **₹0.9291 per AAC** (USD 0.01, *Global*; read from the retail prices API on 9 Dec 2026). Chat is "usually the lowest-cost pattern". A deep investigation is **capped at 500 AAC ≈ ₹465** according to the billing page; the deep-investigation page says 300 AAC ([billing](https://learn.microsoft.com/en-us/azure/azure-monitor/aiops/observability-agent-billing), [deep investigations](https://learn.microsoft.com/en-us/azure/azure-monitor/aiops/observability-agent-deep-investigations)). Autonomous correlation is in preview and isn't billed yet.
> - **Azure SRE Agent (Lab D, optional): the most expensive item.** It's billed in **Azure Agent Units (AAU)**. An **always-on** flow of **4 AAU per agent-hour** runs from creation until you **delete** the agent; stopping it doesn't stop this charge. On top of that, **active** flow is billed per million tokens ([pricing and billing](https://learn.microsoft.com/en-us/azure/sre-agent/pricing-billing)). The Central India retail price is **₹10.5916 per AAU** (USD 0.114; meter *SRE Agent Unit*, read 9 Dec 2026). That makes always-on ≈ **₹42.37 per hour ≈ ₹1,017 per day ≈ ₹30,900 per month**, which would break your ₹8,000 limit. New customers get **always-on waived for 30 days for up to 3 agents** ([evaluate](https://learn.microsoft.com/en-us/azure/sre-agent/evaluate)). That's why Lab D is **docs-first**, and the optional hands-on part deletes the agent the same day.
> - **Optional VM for host metrics (Lab C, Step C6): ≈ ₹1 per hour.** Standard_B2ats_v2 Linux is ₹0.5714 per hour and a Standard SSD E4 OS disk is ₹245.28 per month (≈ ₹0.34 per hour). Both are Central India retail prices read on 9 Dec 2026. No public IP is used.
> - **GitHub: ₹0 plus Copilot AI credits.** Standard GitHub-hosted runners are free in public repos ([Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions)). The Copilot cloud agent consumes **AI credits** from your Copilot Pro allowance of 1,000 base + 500 flex credits per month, where 1 credit = USD 0.01 ([individual Copilot billing](https://docs.github.com/en/copilot/concepts/billing-and-usage/individuals/billing)).
> - **Azure DevOps: ₹0** (the free hosted job from Day 6).
>
> Expected total: **≈ ₹0–₹5** without Lab D hands-on. With Lab D hands-on under the 30-day evaluation, it's roughly **₹150–₹500** of active AAU, depending on model and questions (see Lab D). Without the evaluation waiver, add ≈ ₹42 for each hour the agent exists.

> **Note on the exam.** The study guide says most questions cover GA features, with preview features possible if commonly used ([study guide](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/az-401)). Today's status, verified 9 Dec 2026:
> - **Azure SRE Agent** is **GA** (10 Mar 2026, [GA announcement](https://techcommunity.microsoft.com/blog/appsonazureblog/announcing-general-availability-for-the-azure-sre-agent/4500682)), but its `az sre` CLI extension is **preview** ([CLI quickstart](https://learn.microsoft.com/en-us/azure/sre-agent/get-started-cli)).
> - The **Azure Copilot Observability Agent** is **GA** (23 Jun 2026, [GA announcement](https://techcommunity.microsoft.com/blog/azureobservabilityblog/azure-copilot-observability-agent-is-generally-available-with-autonomous-operati/4528213)), but **autonomous operations**, the **Observability Agent resource** and **Azure Monitor issues** are **public preview** ([autonomous operations](https://learn.microsoft.com/en-us/azure/azure-monitor/aiops/observability-agent-autonomous-operations), [issues](https://learn.microsoft.com/en-us/azure/azure-monitor/aiops/issues-overview)).
> - **Azure Monitor traces** (trace analytics at scale) is **preview** ([traces overview](https://learn.microsoft.com/en-us/azure/azure-monitor/app/traces-overview)).
> - `gh agent-task` is **preview** ([cloud agent from CLI](https://docs.github.com/en/copilot/how-tos/use-copilot-agents/cloud-agent/use-cloud-agent-from-cli)).

---

## 1. Concepts

### 1.1 Today's skills on one map

```mermaid
flowchart LR
    R["Day 16<br/>AI agents for ops"]:::root
    R --> AG["AZURE AI OPS AGENTS<br/>Azure SRE Agent (GA)<br/>Copilot Observability Agent (GA)<br/>Azure Copilot chat (free)"]:::agent
    R --> TR["DISTRIBUTED TRACING<br/>OpenTelemetry → Application Insights<br/>operation_Id · ParentId · App map"]:::trace
    R --> INF["INFRA + APP PERFORMANCE<br/>CPU · memory · disk · network<br/>p95 · failure rate · anomalies"]:::perf
    R --> Q["QUERY<br/>KQL basics<br/>natural language → KQL"]:::kql
    R --> GH["GITHUB COPILOT AGENT LOGS<br/>session logs · Agents tab<br/>gh agent-task · hooks · audit log"]:::gh
    AG --> INF
    TR --> Q
    INF --> Q
    classDef root fill:#2d3436,stroke:#000000,color:#ffffff
    classDef agent fill:#e17055,stroke:#a04000,color:#ffffff
    classDef trace fill:#0984e3,stroke:#074f8a,color:#ffffff
    classDef perf fill:#00b894,stroke:#006b56,color:#ffffff
    classDef kql fill:#fdcb6e,stroke:#b7791f,color:#2d3436
    classDef gh fill:#24292f,stroke:#8b949e,color:#ffffff
```

### 1.2 Three Azure AI helpers for operations: which one does what?

| | **Azure Copilot (chat)** | **Azure Copilot Observability Agent** | **Azure SRE Agent** |
|---|---|---|---|
| Status | GA | GA. Autonomous operations, the agent resource and issues are preview | GA. The `az sre` CLI extension is preview |
| Where you use it | Copilot pane in the Azure portal | Azure Monitor: the **Observability Agent** button on Logs, **Investigate** on a fired alert, alert email, Activity log ([chat](https://learn.microsoft.com/en-us/azure/azure-monitor/aiops/observability-agent-chat), [overview](https://learn.microsoft.com/en-us/azure/azure-monitor/aiops/observability-agent-overview)) | Its own portal **sre.azure.com**, with connectors to GitHub, Azure DevOps, ServiceNow, PagerDuty, Teams and others ([overview](https://learn.microsoft.com/en-us/azure/sre-agent/overview)) |
| Resource to deploy | None | **None** for chat and deep investigations. An optional `Microsoft.Monitor/observabilityAgents` resource (preview) for autonomous operations ([agent resource](https://learn.microsoft.com/en-us/azure/azure-monitor/aiops/observability-agent-resource)) | **Yes**: the agent resource, plus a UAMI and a SAMI, and optionally new App Insights + Log Analytics ([create and set up](https://learn.microsoft.com/en-us/azure/sre-agent/create-and-set-up)) |
| Identity used for data | **Your** permissions | **Your** permissions for chat and investigations. The resource's managed identity for autonomous operations | The agent's **managed identity** (UAMI). On-behalf-of (OBO) is used when its own role is missing ([run modes](https://learn.microsoft.com/en-us/azure/sre-agent/run-modes)) |
| Typical job | "Show memory usage trend for my VM", generating example KQL ([monitoring info](https://learn.microsoft.com/en-us/azure/copilot/get-monitoring-information)) | Natural-language log exploration, six-stage **deep investigation** of an alert, issues ([deep investigations](https://learn.microsoft.com/en-us/azure/azure-monitor/aiops/observability-agent-deep-investigations)) | End-to-end incident response: picks up alerts, investigates code + logs + resources, mitigates (with approval), and opens GitHub/ADO work items and PRs |
| Billing | No extra cost | AAC per use (₹0.9291 per AAC) | AAU: always-on 4 AAU per hour + active tokens (₹10.5916 per AAU in Central India) |
| Regions | — | Australia East, Canada Central, Central US, East Asia, East US, South Central US, UK South, West Central US, West Europe ([overview](https://learn.microsoft.com/en-us/azure/azure-monitor/aiops/observability-agent-overview)) | Many, **including Central India and South India**. The region **can't be changed** after creation ([supported regions](https://learn.microsoft.com/en-us/azure/sre-agent/supported-regions)) |

**Exam shortcut:**
- "Ask a question about my logs in plain English, no deployment" → **Observability Agent chat** (or free Azure Copilot).
- "Root-cause this alert across app + infra" → **Observability Agent deep investigation**.
- "24×7 on-call agent that responds to incidents, runs fixes with approval and opens a GitHub issue/PR" → **Azure SRE Agent**.

### 1.3 Azure SRE Agent: deploy, configure, investigate and resolve

**Deploy** ([create and set up](https://learn.microsoft.com/en-us/azure/sre-agent/create-and-set-up)):
- **Role to create:** **Owner**, or **Contributor + User Access Administrator**, on the subscription or RG. To add Azure scopes, you need **Owner** or **User Access Administrator** on each scope.
- **Network:** `*.azuresre.ai` must be reachable from your browser.
- **Wizard fields:** Subscription, Resource group, Agent name, **Region**, **Model provider** (Azure OpenAI or Anthropic, depending on subscription and region), and **Application Insights** (Create new by default, or use an existing one).
- **Deployment creates:**
  - A **UAMI**, with both system- and user-assigned identities enabled on the agent. The UAMI is used for connectors and Azure RBAC.
  - An **SRE Agent Administrator** role assignment for you.
  - The agent resource.
  - App Insights + Log Analytics, but only if you chose *Create new*.
- **Infrastructure as code:** the CLI (`az sre`, preview, Azure CLI ≥ 2.75.0) and Bicep/Terraform templates in [microsoft/sre-agent](https://github.com/microsoft/sre-agent) ([CLI quickstart](https://learn.microsoft.com/en-us/azure/sre-agent/get-started-cli), [deploy with IaC](https://learn.microsoft.com/en-us/azure/sre-agent/deploy-iac)).

**Configure** (setup page → *Quickstart* tab):
- **Code:** GitHub (your account, PAT or a BYO GitHub App), Azure DevOps (your account, managed identity or PAT), or GitLab (PAT).
- **Logs:** Log Analytics, Application Insights or Azure Data Explorer. Saving a Log Analytics or App Insights connector assigns **Log Analytics Reader + Monitoring Reader** to the agent identity. The agent can also query Azure Monitor without a connector through built-in az CLI/KQL; connectors only lower latency and token use ([log connectors](https://learn.microsoft.com/en-us/azure/sre-agent/log-analytics-app-insights)).
- **Azure resources** (optional):
  - **Resource group** scope:
    - *Reader* level: **Reader**, **Monitoring Reader**, **Log Analytics Reader**, plus resource-type reader/operator roles.
    - *Privileged* level: adds contributor/administrator/operator roles.
  - **Subscription** or **management group** scope: **Reader + Azure Monitor Monitoring Contributor**.
  - Use resource-group scope by default ([create and set up](https://learn.microsoft.com/en-us/azure/sre-agent/create-and-set-up), [permissions](https://learn.microsoft.com/en-us/azure/sre-agent/permissions)).
- **People** ([user roles](https://learn.microsoft.com/en-us/azure/sre-agent/user-roles)):
  - **SRE Agent Reader**: view.
  - **SRE Agent Standard User**: chat and investigate.
  - **SRE Agent Author**: configure.
  - **SRE Agent Administrator**: everything, including **approving actions**.

**Run modes** ([run modes](https://learn.microsoft.com/en-us/azure/sre-agent/run-modes)):
- **Review:** the agent proposes, and an *SRE Agent Administrator* clicks **Approve/Deny**. This applies to Azure infrastructure operations.
- **Autonomous:** the agent acts without asking.
- You set the run mode **per incident response plan and per scheduled task**, and **both default to Autonomous**. The agent-level fallback is Review.
- Microsoft recommends **Review for production and security-sensitive** plans.
- If the agent's identity lacks a role, it can request **OBO** (on-behalf-of) using the approving user's permissions.

**Incidents → investigation → resolution:**
- **Azure Monitor alerts** are picked up by a scanner every minute. Repeated firings of the same alert merge into one thread, and severities Sev0–Sev4 are supported ([Azure Monitor alerts](https://learn.microsoft.com/en-us/azure/sre-agent/azure-monitor-alerts)).
- **Incident response plans** filter incidents by severity, service, type or title, and route each match to a **custom agent** (subagent) with its own instructions and run mode ([response plans](https://learn.microsoft.com/en-us/azure/sre-agent/incident-response-plans), [automate incidents](https://learn.microsoft.com/en-us/azure/sre-agent/automate-incidents)).
- **Investigation phases:** read knowledge files → explore code → query Azure resources and telemetry → deliver a diagnosis with **root cause, evidence and recommended fix** (code diff) ([first investigation](https://learn.microsoft.com/en-us/azure/sre-agent/first-investigation)).
- **Mitigation** runs Azure CLI/ARM operations in the run mode you chose ([execute mitigations](https://learn.microsoft.com/en-us/azure/sre-agent/execute-mitigations)).
- **Close the loop:** the **GitHub connector** creates issues and PRs. A GitHub issue can then be assigned to the GitHub Copilot cloud agent, which ties into Section 1.7 ([GitHub connector](https://learn.microsoft.com/en-us/azure/sre-agent/github-connector)).
- **Audit:** every agent action is logged to the agent's Application Insights `customEvents` table. The nine event names are `AgentResponse`, `ModelGeneration`, `AgentToolExecution`, `AgentExecution`, `MetaAgent`, `AgentHandoff`, `IncidentActivitySnapshot`, `AgentAzCliExecution` and `ApprovalDecision`. Open them from **Monitor → Logs** in the agent portal ([audit agent actions](https://learn.microsoft.com/en-us/azure/sre-agent/audit-agent-actions)).
- **Cost control** ([pricing and billing](https://learn.microsoft.com/en-us/azure/sre-agent/pricing-billing), [monitor usage](https://learn.microsoft.com/en-us/azure/sre-agent/monitor-agent-usage)):
  - **Build + setup → Monitor → Agent consumption** shows AAU per thread and lets you set the monthly **active-flow** allocation (**500 to 1,000,000 AAU**). Hitting the limit stops chat and actions, but always-on keeps billing.
  - **Stop** an agent (**Settings → General**) to stop the active flow. Only **Delete** stops always-on.

```mermaid
flowchart LR
    A["Azure Monitor alert<br/>Sev1 · App Insights failures"]:::alert --> S["SRE Agent scanner<br/>(every 1 min, merges repeats)"]:::agent
    S --> P{"Incident response plan<br/>severity / service / title filter"}:::plan
    P -->|"match"| SA["Custom agent (subagent)<br/>instructions + tools"]:::agent
    SA --> I["Investigate<br/>code · logs (KQL) · Azure resources"]:::inv
    I --> D["Diagnosis<br/>root cause · evidence · fix"]:::inv
    D --> M{"Run mode"}:::plan
    M -->|"Review"| AP["Approve / Deny<br/>(SRE Agent Administrator)"]:::human
    M -->|"Autonomous"| X["Mitigate<br/>az / ARM action"]:::act
    AP -->|"approved"| X
    X --> GH["GitHub issue / PR<br/>(GitHub connector)"]:::gh
    GH --> CP["Assign issue to<br/>Copilot cloud agent"]:::gh
    SA -. "every step logged" .-> AU["App Insights customEvents<br/>AgentAzCliExecution · ApprovalDecision"]:::audit
    classDef alert fill:#d63031,stroke:#7f1d1d,color:#ffffff
    classDef agent fill:#e17055,stroke:#a04000,color:#ffffff
    classDef plan fill:#fdcb6e,stroke:#b7791f,color:#2d3436
    classDef inv fill:#0984e3,stroke:#074f8a,color:#ffffff
    classDef human fill:#6c5ce7,stroke:#3d2f9e,color:#ffffff
    classDef act fill:#00b894,stroke:#006b56,color:#ffffff
    classDef gh fill:#24292f,stroke:#8b949e,color:#ffffff
    classDef audit fill:#636e72,stroke:#2d3436,color:#ffffff
```

### 1.4 Azure Copilot Observability Agent: deploy and configure

- **What it needs:**
  - Users need **Azure Copilot access** and read access to the telemetry.
  - Chat and deep investigations need **no resource**.
  - Limits: a conversation lasts at most **24 hours**, it works in **English only**, and there's **no customer-managed key** support ([overview](https://learn.microsoft.com/en-us/azure/azure-monitor/aiops/observability-agent-overview)).
- **Chat with your data:** open **Logs** in Application Insights or Log Analytics and select **Observability Agent** to "chat with your data by using natural language … without writing KQL" ([Log Analytics overview](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/log-analytics-overview), [chat](https://learn.microsoft.com/en-us/azure/azure-monitor/aiops/observability-agent-chat)).
- **Deep investigation** runs six fixed stages:
  1. Scope the problem
  2. Collect data
  3. Detect anomalies
  4. Correlate across resources
  5. Run deep diagnostics
  6. Summarize findings

  Start one from a fired alert (**Investigate**), the alert email, or chat ([deep investigations](https://learn.microsoft.com/en-us/azure/azure-monitor/aiops/observability-agent-deep-investigations)).
- **Issues** (preview) keep investigations, findings and status together for an incident ([issues](https://learn.microsoft.com/en-us/azure/azure-monitor/aiops/issues-overview)).
- **Deploy the agent resource** (preview, only for **autonomous operations**) ([agent resource](https://learn.microsoft.com/en-us/azure/azure-monitor/aiops/observability-agent-resource), [create in portal](https://learn.microsoft.com/en-us/azure/azure-monitor/aiops/observability-agent-resource-create-portal)):
  - Requirements:
    - **Monitoring Contributor** on the RG.
    - An **Azure Monitor workspace in the same region**.
    - At most **5 per subscription**.
  - Created through the **portal or ARM/Bicep**. There's no CLI or Terraform.
  - Its managed identity needs **Issue Contributor** on the Azure Monitor workspace and **Monitoring Reader** (or Monitoring Contributor) on the monitored subscriptions.
  - On the **Operations** tab, **Allow the agent to run autonomously** enables two things: *Correlation + issue creation*, and *Investigation*. Investigation means an automatic, **billable** deep investigation on every agent-created issue. Clear it if you want a human to decide ([autonomous operations](https://learn.microsoft.com/en-us/azure/azure-monitor/aiops/observability-agent-autonomous-operations)).
- **Billing:** consumption-based in **AAC**, uniform across models. Since 1 Jul 2026 you're billed for chat and deep investigations. Autonomous correlation isn't billed during preview. Track it in Cost Management ([billing](https://learn.microsoft.com/en-us/azure/azure-monitor/aiops/observability-agent-billing)).

### 1.5 Distributed tracing with Application Insights

- **Data model:** every telemetry item has `operation_Id`, the W3C **trace-id**, shared by everything in one distributed operation. `id` on a request or dependency is the **span id**. `operation_ParentId` is the **parent span id**, and it's empty for a root span. The **dependency** row in the caller is the **parent** of the **request** row in the callee. Headers use **W3C Trace Context** (`traceparent`, `tracestate`) ([telemetry correlation](https://learn.microsoft.com/en-us/previous-versions/azure/azure-monitor/app/classic-api), [data model](https://learn.microsoft.com/en-us/azure/azure-monitor/app/data-model-complete)).
- **Two schemas, same data** ([data model](https://learn.microsoft.com/en-us/azure/azure-monitor/app/data-model-complete), [AppRequests](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/tables/apprequests)):
  - **Application Insights (classic) names**, used in the App Insights *Logs* blade and in `az monitor app-insights query`: `requests`, `dependencies`, `exceptions`, `traces`, `performanceCounters`, with fields `operation_Id`, `operation_ParentId`, `duration`, `success`, `cloud_RoleName`, `cloud_RoleInstance`.
  - **Workspace names**, used in Log Analytics and `az monitor log-analytics query`: `AppRequests`, `AppDependencies`, `AppExceptions`, `AppTraces`, `AppPerformanceCounters`, with fields `OperationId`, `ParentId`, `DurationMs`, `Success`, `AppRoleName`, `AppRoleInstance`.
- **Instrument with OpenTelemetry:**
  - New apps use the **Microsoft OpenTelemetry Distro**. In Python that's the `microsoft-opentelemetry` package (1.6.0 on PyPI, Python 3.10+) with `use_microsoft_opentelemetry(enable_azure_monitor=True)`.
  - The **connection string** comes from `APPLICATIONINSIGHTS_CONNECTION_STRING`.
  - Existing `azure-monitor-opentelemetry` users don't need to change anything, but don't initialise both distros ([enable OpenTelemetry](https://learn.microsoft.com/en-us/azure/azure-monitor/app/opentelemetry-enable), [PyPI](https://pypi.org/project/microsoft-opentelemetry/)).
  - **Cloud role name** = `service.namespace` + `service.name`, so set `OTEL_SERVICE_NAME`. **Cloud role instance** = `service.instance.id`, which you can set through `OTEL_RESOURCE_ATTRIBUTES` ([configuration](https://learn.microsoft.com/en-us/azure/azure-monitor/app/opentelemetry-configuration)).
- **Portal views:**
  - **Application map** builds nodes from the cloud role name and edges from HTTP dependency calls ([app map](https://learn.microsoft.com/en-us/azure/azure-monitor/app/app-map)).
  - **Failures**, **Performance** and **Transaction search** lead to the **end-to-end transaction details** view (the Gantt chart for one `operation_Id`) ([failures, performance, transactions](https://learn.microsoft.com/en-us/azure/azure-monitor/app/failures-performance-transactions)).
- **New at scale (preview):** **Azure Monitor traces** stores OpenTelemetry spans in an **Azure Monitor workspace** for trace analytics across services. During preview the workspace regions are limited (New Zealand North, West Europe, East US 2) ([traces overview](https://learn.microsoft.com/en-us/azure/azure-monitor/app/traces-overview), [announcement](https://techcommunity.microsoft.com/blog/azureobservabilityblog/see-the-patterns-then-the-trace-distributed-tracing-at-scale-with-azure-monitor/4573318)).

```mermaid
flowchart LR
    U["curl<br/>GET /checkout<br/>(no traceparent → new trace)"]:::user
    subgraph FE["cloud_RoleName = frontend"]
      R1["requests row<br/>operation_Id = T<br/>id = S1<br/>operation_ParentId = (root)"]:::fe
      D1["dependencies row<br/>GET /stock · type HTTP<br/>operation_Id = T · id = S2<br/>operation_ParentId = S1"]:::fe
      L1["traces row<br/>checkout completed<br/>operation_Id = T"]:::log
    end
    subgraph INV["cloud_RoleName = inventory"]
      R2["requests row<br/>GET /stock<br/>operation_Id = T · id = S3<br/>operation_ParentId = S2"]:::inv
    end
    AI[("Application Insights<br/>→ Log Analytics workspace<br/>requests = AppRequests<br/>operation_Id = OperationId")]:::store
    MAP["Application map edge<br/>frontend → inventory<br/>= dependency S2 ⋈ request S3"]:::map
    U --> R1
    R1 -->|"child span"| D1
    D1 -->|"HTTP + W3C traceparent<br/>00-T-S2-01"| R2
    R1 -.-> L1
    R1 & D1 & L1 & R2 -.->|"OTel export"| AI
    AI --> MAP
    classDef user fill:#636e72,stroke:#2d3436,color:#ffffff
    classDef fe fill:#0984e3,stroke:#074f8a,color:#ffffff
    classDef inv fill:#00b894,stroke:#006b56,color:#ffffff
    classDef log fill:#74b9ff,stroke:#0984e3,color:#2d3436
    classDef store fill:#fdcb6e,stroke:#b7791f,color:#2d3436
    classDef map fill:#e17055,stroke:#a04000,color:#ffffff
```

### 1.6 Infrastructure and application performance: CPU, memory, disk, network

| Layer | Where the numbers live | Query language | Typical names |
|---|---|---|---|
| **VM host (platform) metrics** | Azure Monitor metrics, collected automatically and free | Metrics explorer, `az monitor metrics list` | `Percentage CPU`, `Available Memory Bytes`, `Disk Read Bytes`, `Disk Write Operations/Sec`, `Network In Total`, `Network Out Total` ([VM metrics](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/supported-metrics/microsoft-compute-virtualmachines-metrics)) |
| **VM guest, OpenTelemetry metrics** (recommended for new setups) | Azure Monitor **workspace** (Prometheus format) | PromQL | e.g. `system.cpu.utilization`, `system.memory.usage`, `system.disk.io`, `system.network.io`. The default metric set is free ([OTel guest metrics](https://learn.microsoft.com/en-us/azure/azure-monitor/vm/metrics-opentelemetry-guest), [reference](https://learn.microsoft.com/en-us/azure/azure-monitor/vm/metrics-guest-reference)) |
| **VM guest, logs-based (classic VM insights)** | Log Analytics `InsightsMetrics` (+ `Perf`) | KQL | `Namespace`/`Name`: `Processor/UtilizationPercentage`, `Memory/AvailableMB`, `LogicalDisk/FreeSpacePercentage`, `LogicalDisk/TransfersPerSecond`, `Network/ReadBytesPerSecond`, `Network/WriteBytesPerSecond` ([VM alerts queries](https://learn.microsoft.com/en-us/azure/azure-monitor/vm/monitor-virtual-machine-alerts), [InsightsMetrics queries](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/queries/insightsmetrics)) |
| **App process counters** | Application Insights `performanceCounters` / `AppPerformanceCounters` | KQL | `\Processor(_Total)\% Processor Time`, `\Memory\Available Bytes`, `\Process(...)\% Processor Time`, `Private Bytes`, `IO Data Bytes/sec`. Counter names come from the [data model](https://learn.microsoft.com/en-us/azure/azure-monitor/app/data-model-complete). The Python distro sends them by default: `azure_monitor_enable_performance_counters` "Defaults to True" in the `use_microsoft_opentelemetry` docstring of `microsoft-opentelemetry` 1.6.0 ([distro repo](https://github.com/microsoft/opentelemetry-distro-python)) |
| **App performance** | `requests`/`AppRequests`, `dependencies`/`AppDependencies` | KQL | p50/p95/p99 duration, failure rate, request rate, dependency latency |

**How to read them (exam style):**
- **High CPU + rising p95** → compute-bound; scale up or out.
- **Low available memory + rising Private Bytes** → leak.
- **Disk transfers at the size limit** → disk throttling; use a bigger disk tier.
- **Network out near the size cap** → the network is the bottleneck.
- Always compare the **app** view (latency, failures) with the **infra** view over the **same time window**. That cross-layer correlation is exactly what the Observability Agent's deep investigation automates.

### 1.7 GitHub Copilot agent logs: configure, collect and manage

| What | Where | Who can see it | Source |
|---|---|---|---|
| **Session logs** (reasoning, tool calls, commands, token usage, length) | Repo **Agents** tab, agents panel, `github.com/copilot`, `gh agent-task view --log [--follow]` | Anyone with repo access (sessions are shared on the repo by default) | [manage and track agents](https://docs.github.com/en/copilot/how-tos/copilot-on-github/use-copilot-agents/manage-and-track-agents), [Agents tab](https://github.blog/changelog/2026-01-26-introducing-the-agents-tab-in-your-repository/), [CLI](https://docs.github.com/en/copilot/how-tos/use-copilot-agents/cloud-agent/use-cloud-agent-from-cli) |
| **Commit → session trace** | Each cloud-agent commit is authored by Copilot, with you as co-author, and **links to its session log**. Commits are signed (*Verified*) | Reviewers and auditors | [manage and track agents](https://docs.github.com/en/copilot/how-tos/copilot-on-github/use-copilot-agents/manage-and-track-agents) |
| **Stop / archive** | **Stop session** ends the Actions run and keeps the commits already pushed. **Archive** hides a stopped session; you can't delete cloud-agent sessions | You | [manage and track agents](https://docs.github.com/en/copilot/how-tos/copilot-on-github/use-copilot-agents/manage-and-track-agents), [session data](https://docs.github.com/en/copilot/concepts/security-governance-and-network-settings/session-data) |
| **Hooks** (configure collection) | `.github/hooks/*.json` with `sessionStart`, `sessionEnd`, `userPromptSubmitted`, `preToolUse`, `postToolUse` and `errorOccurred`, each with `bash`/`powershell` commands. The file **must be on the default branch** | Your scripts (e.g. append to a log or forward to a SIEM) | [use hooks](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/customize-cloud-agent/use-hooks) |
| **Local CLI session data** | `~/.copilot/session-state/` and `session-store.db`. Syncing is controlled by `"remoteExport"` in the CLI settings | You | [session data](https://docs.github.com/en/copilot/concepts/security-governance-and-network-settings/session-data) |
| **IDE logs** | VS Code Output → GitHub Copilot, and the **Agent Debug Panel** (preview) | You | [view logs](https://docs.github.com/en/copilot/how-tos/troubleshoot-copilot/view-logs) |
| **Firewall warnings** | Session log / PR comment when the agent was blocked from a host | Repo users | [customize the firewall](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/customize-the-firewall) |
| **Audit log** (`actor:Copilot`, `actor_is_agent`, `agent_session_id`), 180 days, **streaming** | Enterprise/organization audit log | Enterprise owners and org owners (**not available to you on Copilot Pro without Enterprise**) | [agentic audit log events](https://docs.github.com/en/copilot/reference/enterprise-administrators/agentic-audit-log-events) |
| **Usage metrics** dashboards and API | Organization and enterprise insights | Org/enterprise admins | [Copilot metrics](https://docs.github.com/en/copilot/concepts/billing-and-usage/copilot-usage-metrics/copilot-metrics) |

**Behaviour worth remembering:**
- **Actions workflows don't run automatically** on the cloud agent's pushes. A human selects **Approve and run workflows** in the PR merge box ([use cloud agent on GitHub](https://docs.github.com/en/copilot/how-tos/use-copilot-agents/cloud-agent/use-cloud-agent-on-github)).
- The product is now called **Copilot cloud agent**; older docs say "coding agent". Since 28 Oct 2026, sessions run in cloud sandboxes by default, and their compute comes from your included Actions entitlement ([changelog](https://github.blog/changelog/2026-10-28-work-from-anywhere-with-a-new-connected-copilot-cloud-experience/)).

### 1.8 KQL and natural language: which tool for which question?

**Five KQL moves cover most exam questions:**

| Move | Example |
|---|---|
| **Filter + time** | `where timestamp > ago(1h)` |
| **Aggregate** | `summarize count(), countif(success == false), percentile(duration, 95) by cloud_RoleName` ([percentiles](https://learn.microsoft.com/en-us/kusto/query/percentiles-aggregation-function?view=microsoft-fabric)) |
| **Correlate** | `union requests, dependencies, exceptions` or `join kind=inner … on operation_Id` ([join](https://learn.microsoft.com/en-us/kusto/query/join-operator?view=microsoft-fabric)) |
| **Time series + anomalies** | `make-series … step 5m` → `series_decompose_anomalies()` ([make-series](https://learn.microsoft.com/en-us/kusto/query/make-series-operator?view=microsoft-fabric), [anomalies](https://learn.microsoft.com/en-us/kusto/query/series-decompose-anomalies-function?view=microsoft-fabric)) |
| **Shape output** | `project`, `extend`, `top`, `render timechart` |

**Natural language options:**

| Option | Cost | Where | Source |
|---|---|---|---|
| **Azure Copilot** | Free; it generates example KQL | Azure portal | [monitoring info](https://learn.microsoft.com/en-us/azure/copilot/get-monitoring-information) |
| **Observability Agent** chat | AAC | Logs page | [chat](https://learn.microsoft.com/en-us/azure/azure-monitor/aiops/observability-agent-chat) |
| **Simple mode** | Point-and-click, no AI | Log Analytics | [simple mode](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/log-analytics-simple-mode) |
| **SRE Agent** chat | AAU | SRE Agent portal | — |

```mermaid
flowchart TD
    Q{"What do you need?"}:::q
    Q -->|"one request across services"| T["union requests, dependencies, exceptions<br/>| where operation_Id == X"]:::trace
    Q -->|"who called whom"| J["dependencies | join requests<br/>on operation_Id,<br/>$left.id == $right.operation_ParentId"]:::trace
    Q -->|"is the app slow / failing?"| P["summarize percentile(duration,95),<br/>countif(success == false)<br/>by cloud_RoleName"]:::perf
    Q -->|"is this spike unusual?"| A["make-series count() step 5m<br/>| series_decompose_anomalies()"]:::perf
    Q -->|"CPU / memory / disk / network"| H{"Host or guest?"}:::q
    H -->|"host, no agent"| M["Metrics: Percentage CPU,<br/>Network In/Out Total<br/>(az monitor metrics list)"]:::infra
    H -->|"guest, logs-based"| G["InsightsMetrics / Perf<br/>(KQL)"]:::infra
    H -->|"guest, OTel-based"| O["Azure Monitor workspace<br/>(PromQL)"]:::infra
    H -->|"inside the app process"| C["performanceCounters /<br/>AppPerformanceCounters"]:::infra
    Q -->|"don't know KQL / want a draft"| N{"Natural language"}:::nl
    N -->|"free"| CP["Azure Copilot<br/>(generates KQL)"]:::nl
    N -->|"cross-layer root cause"| OA["Observability Agent<br/>chat / deep investigation (AAC)"]:::agent
    N -->|"on-call automation"| SR["Azure SRE Agent (AAU)"]:::agent
    classDef q fill:#2d3436,stroke:#000000,color:#ffffff
    classDef trace fill:#0984e3,stroke:#074f8a,color:#ffffff
    classDef perf fill:#00b894,stroke:#006b56,color:#ffffff
    classDef infra fill:#fdcb6e,stroke:#b7791f,color:#2d3436
    classDef nl fill:#a29bfe,stroke:#6c5ce7,color:#2d3436
    classDef agent fill:#e17055,stroke:#a04000,color:#ffffff
```

### 1.9 Scenario → tool (exam shortcuts)

| Scenario | Answer |
|---|---|
| Ask "why did errors spike?" in plain English with no deployment, using your own permissions | Observability Agent **chat** (from Logs) |
| An alert fired and you want a cross-layer root-cause report | Observability Agent **deep investigation** (**Investigate** on the alert) |
| Have issues created and investigated automatically for alerts | Observability Agent **resource** with autonomous operations (preview), Monitoring Contributor + an Azure Monitor workspace in the same region |
| 24×7 agent that handles Sev1 alerts, restarts an app after approval and opens a GitHub issue | **Azure SRE Agent** + incident response plan in **Review** mode + GitHub connector |
| Make the SRE Agent wait for a human before changing Azure resources | Run mode **Review**. An **SRE Agent Administrator** approves |
| Stop SRE Agent charges completely | **Delete** the agent (stop only halts active flow) |
| Prove what the SRE Agent did | App Insights **`customEvents`** (`AgentAzCliExecution`, `ApprovalDecision`) |
| Follow one request across two services | Application Insights **end-to-end transaction** view or a KQL query on **`operation_Id`** |
| Components on the map show the wrong names | Set **`OTEL_SERVICE_NAME`** (cloud role name) |
| VM CPU/network with no agent installed | Host **platform metrics** (Percentage CPU, Network In/Out Total) |
| Guest memory or disk free space | Azure Monitor Agent: OTel guest metrics (PromQL) or `InsightsMetrics` (KQL) |
| See what the Copilot cloud agent ran and why | **Session log** (Agents tab / `gh agent-task view --log`); commits link to it |
| Log every Copilot cloud agent session start to your own system | **Hooks** in `.github/hooks/*.json` on the default branch |
| Enterprise-wide audit of agent actions | **Audit log** `actor:Copilot` (Enterprise), optionally **streamed** |

### 1.10 What changed recently (teach current features only)

| When (IST) | Change | Source |
|---|---|---|
| 26 Jan 2026 | Repository **Agents** tab with redesigned session logs | [changelog](https://github.blog/changelog/2026-01-26-introducing-the-agents-tab-in-your-repository/) |
| 10 Mar 2026 | **Azure SRE Agent GA**. AAU per-million-token rates apply from 15 Apr 2026 | [GA blog](https://techcommunity.microsoft.com/blog/appsonazureblog/announcing-general-availability-for-the-azure-sre-agent/4500682), [pricing](https://learn.microsoft.com/en-us/azure/sre-agent/pricing-billing) |
| 23 Jun 2026 | **Azure Copilot Observability Agent GA**, with autonomous operations in preview | [GA blog](https://techcommunity.microsoft.com/blog/azureobservabilityblog/azure-copilot-observability-agent-is-generally-available-with-autonomous-operati/4528213) |
| 1 Jul 2026 | Observability Agent billing in **Azure Agent Credits** starts | [billing](https://learn.microsoft.com/en-us/azure/azure-monitor/aiops/observability-agent-billing) |
| 2026 | **Microsoft OpenTelemetry Distro** (`microsoft-opentelemetry`) recommended for new apps. Classic .NET SDK 2.x retires 31 Mar 2027 | [enable OpenTelemetry](https://learn.microsoft.com/en-us/azure/azure-monitor/app/opentelemetry-enable), [classic API](https://learn.microsoft.com/en-us/previous-versions/azure/azure-monitor/app/classic-api) |
| 28 Oct 2026 | New connected **Copilot cloud** experience GA for paid plans; cloud sandboxes by default | [changelog](https://github.blog/changelog/2026-10-28-work-from-anywhere-with-a-new-connected-copilot-cloud-experience/) |
| 16 Nov 2026 | **Azure Monitor traces** (distributed tracing at scale) public preview | [blog](https://techcommunity.microsoft.com/blog/azureobservabilityblog/see-the-patterns-then-the-trace-distributed-tracing-at-scale-with-azure-monitor/4573318) |
| 17 Nov 2026 | Azure Copilot agents page: Observability, Troubleshooting, Deployment and Catalyst are GA; Optimization and Resiliency are preview | [Azure Copilot agents](https://learn.microsoft.com/en-us/azure/copilot/agents) |

---

## 2. Hands-on labs (about 2 h 20 min, ≈ ₹0–₹5 without Lab D hands-on)

| Lab | What you build | Where | Cost |
|---|---|---|---|
| 0 | Resource group → **Log Analytics workspace** (30-day retention, daily cap) → **workspace-based Application Insights** → user-assigned identity with **Monitoring Reader** on the RG → a tiny two-role **OpenTelemetry** app (frontend → inventory) run on your machine → Application map and end-to-end transaction | Azure + your PC | ₹0 |
| A | Azure DevOps: **WIF service connection** to the identity → YAML pipeline `az401-day16-trace-gate` that runs the instrumented app on the hosted agent and gates the run with **KQL** (`az monitor app-insights query`: failure rate and p95 for this run's `cloud_RoleInstance`) → one passing and one failing run | Azure DevOps + Azure | ₹0 |
| B | GitHub: public repo `az401-day16-tracing` → environment + **OIDC** federated credential → **Trace gate** workflow (`az monitor log-analytics query` on `AppRequests`) → a **Copilot cloud agent** task from `gh agent-task` → review the **session log**, commit → session links, **Approve and run workflows**, optional **hooks** | GitHub + Azure | ₹0 + a few Copilot AI credits |
| C | **KQL drills** on your own telemetry (trace by `operation_Id`, caller → callee join, p95/failure rate, `make-series` anomalies, process CPU/memory/IO) → **natural language** (Azure Copilot free; Observability Agent optional) → optional VM **host metrics** (CPU, memory, disk, network) and VM-insights KQL | Azure | ₹0 (optional VM ≈ ₹1 per hour; optional Observability Agent a few ₹) |
| D | **Azure SRE Agent** walkthrough: docs-first map of deploy → connect → investigate → approve → audit. Optional same-day hands-on: Central India agent, Review mode, Reader access to `rg-az401-day16`, one investigation of your `/fail` errors, audit in `customEvents`, **delete** | Azure (sre.azure.com) | ₹0 docs-only. Hands-on: always-on waived only under the 30-day evaluation, plus ≈ ₹150–₹500 active AAU |

**Recommended order:** 0 → A → B → C → D. Labs A and B each generate telemetry from a CI run that Lab C queries. Lab D investigates the failures you created.

```mermaid
flowchart LR
    subgraph L0["Lab 0 · Azure (shared)"]
      W["law-az401-d16<br/>Log Analytics"]:::law
      AI["appi-az401-d16<br/>App Insights (workspace-based)"]:::ai
      I["id-az401-d16<br/>Monitoring Reader on RG"]:::id
      APP["frontend → inventory<br/>OpenTelemetry app"]:::app
    end
    subgraph LA["Lab A · Azure DevOps"]
      A1["WIF service connection"]:::ado --> A2["az401-day16-trace-gate<br/>run app + KQL gate"]:::ado
    end
    subgraph LB["Lab B · GitHub"]
      B1["environment + OIDC FIC"]:::gh --> B2["Trace gate workflow"]:::gh
      B3["gh agent-task → Copilot cloud agent<br/>session log review"]:::gh
    end
    subgraph LC["Lab C · Query"]
      C1["KQL drills"]:::kql --> C2["Azure Copilot / Observability Agent<br/>natural language"]:::nl
    end
    subgraph LD["Lab D · optional"]
      D1["Azure SRE Agent<br/>Review mode · audit · delete"]:::agent
    end
    APP --> AI --> W
    A2 -->|"telemetry + query"| AI
    B2 -->|"telemetry + query"| W
    I -. federated credentials .-> A1
    I -. federated credentials .-> B1
    W --> C1
    W --> D1
    classDef law fill:#00b894,stroke:#006b56,color:#ffffff
    classDef ai fill:#0984e3,stroke:#074f8a,color:#ffffff
    classDef id fill:#a29bfe,stroke:#6c5ce7,color:#2d3436
    classDef app fill:#fdcb6e,stroke:#b7791f,color:#2d3436
    classDef ado fill:#0078d4,stroke:#004e8c,color:#ffffff
    classDef gh fill:#24292f,stroke:#8b949e,color:#ffffff
    classDef kql fill:#55efc4,stroke:#00b894,color:#2d3436
    classDef nl fill:#6c5ce7,stroke:#3d2f9e,color:#ffffff
    classDef agent fill:#e17055,stroke:#a04000,color:#ffffff
```

---

### Lab 0: Telemetry backbone: workspace-based Application Insights, a monitoring identity and a tiny OpenTelemetry app (30 min, ₹0)

#### Lab 0 prerequisites

**Accounts and plans**

| Item | Needed for |
|---|---|
| Your MCT Azure subscription (₹8,000 monthly spending limit; Lab 0 stays at ₹0) | Workspace, Application Insights, identity |
| The Microsoft Entra tenant that backs your Azure DevOps org (Day 1) | Same sign-in for Lab A |

**Tools and minimum versions**

| Tool | Minimum | Why |
|---|---|---|
| PowerShell | 7.4 (7.7.0 is current) | `pwsh` commands |
| Azure CLI | 2.75.0 (2.94.1 is current) | `az monitor …`. 2.75.0 is also the minimum for the Lab D `sre` extension ([CLI quickstart](https://learn.microsoft.com/en-us/azure/sre-agent/get-started-cli)). `az monitor app-insights` and `az monitor log-analytics query` are **extensions** (`application-insights`, `log-analytics`) that the verify block installs ([az monitor app-insights](https://learn.microsoft.com/en-us/cli/azure/monitor/app-insights?view=azure-cli-latest), [az monitor log-analytics](https://learn.microsoft.com/en-us/cli/azure/monitor/log-analytics?view=azure-cli-latest)) |
| Python | **3.10+** (3.12 recommended) | `microsoft-opentelemetry` 1.6.0 requires Python ≥ 3.10 ([PyPI](https://pypi.org/project/microsoft-opentelemetry/)) |
| curl (bash only) | any | Generate traffic |

Sources: [Azure CLI releases](https://github.com/Azure/azure-cli/releases), [PowerShell releases](https://github.com/PowerShell/PowerShell/releases).

**Required roles and permissions**

| Where | Role | Why |
|---|---|---|
| Subscription (or the new RG) | **Contributor** | Create the workspace, Application Insights and identity |
| Same scope | **Owner**, **User Access Administrator** or **Role Based Access Control Administrator** | Assign **Monitoring Reader** to the identity ([az role assignment](https://learn.microsoft.com/en-us/cli/azure/role/assignment?view=azure-cli-latest)) |
| Resource providers | `Microsoft.OperationalInsights`, `Microsoft.Insights`, `Microsoft.ManagedIdentity` registered | Workspace, Application Insights, identity |

**Sign-in and defaults**
- Run `az login` into the tenant that backs your Azure DevOps org. If you have more than one subscription, run `az account set --subscription "<MCT subscription>"`.
- Use region **Central India** for everything.

**Environment variables (Labs A–D reuse them, so keep the same terminal or re-run the first block)**

| PowerShell / bash | Value |
|---|---|
| `$env:WORK` / `WORK` | `~/az401-day16` (work folder) |
| `$env:LOC` / `LOC` | `centralindia` |
| `$env:RG` / `RG` | `rg-az401-day16` |
| `$env:LAW` / `LAW` | `law-az401-d16` |
| `$env:APPI` / `APPI` | `appi-az401-d16` |
| `$env:UAMI` / `UAMI` | `id-az401-d16` |
| Set by the steps | `SUB_ID`, `SUB_NAME`, `TENANT_ID`, `RG_ID`, `LAW_ID`, `LAW_CUSTOMER_ID`, `APPLICATIONINSIGHTS_CONNECTION_STRING`, `CLIENT_ID`, `PRINCIPAL_ID` |

**Earlier labs this depends on:** none (the WIF/OIDC knowledge from Days 12 and 15 helps in Labs A and B).

**Verify prerequisites**

**PowerShell**
```powershell
# Lab variables (work folder, region and resource names); New-Item creates the folder if missing.
$env:WORK = "$HOME/az401-day16"; $env:LOC = "centralindia"; $env:RG = "rg-az401-day16"; $env:LAW = "law-az401-d16"; $env:APPI = "appi-az401-d16"; $env:UAMI = "id-az401-d16"; New-Item -ItemType Directory -Force $env:WORK | Out-Null
# Tool versions: expect PowerShell 7.4+, azure-cli 2.75+ and Python 3.10+ (on Linux/macOS use python3).
$PSVersionTable.PSVersion.ToString(); az version --query '"azure-cli"' -o tsv; python --version
# Install or upgrade the two query extensions used today.
az extension add --name application-insights --upgrade --only-show-errors; az extension add --name log-analytics --upgrade --only-show-errors
# Signed-in account, tenant and subscription the CLI will use.
az account show --query "{user:user.name, tenant:tenantId, subscription:name}" -o table
# Resource providers: each should say Registered (register with: az provider register -n <namespace>).
foreach ($ns in "Microsoft.OperationalInsights","Microsoft.Insights","Microsoft.ManagedIdentity") { "{0}: {1}" -f $ns, (az provider show -n $ns --query registrationState -o tsv) }
# The resource group name must be free (expect: false).
az group exists --name $env:RG
```

**Ubuntu (bash)**
```bash
# Lab variables (work folder, region and resource names); mkdir -p creates the folder if missing.
export WORK="$HOME/az401-day16" LOC=centralindia RG=rg-az401-day16 LAW=law-az401-d16 APPI=appi-az401-d16 UAMI=id-az401-d16; mkdir -p "$WORK"
# Tool versions: expect azure-cli 2.75+ and Python 3.10+ (python3-venv must be installed: sudo apt install python3-venv).
az version --query '"azure-cli"' -o tsv; python3 --version
# Install or upgrade the two query extensions used today.
az extension add --name application-insights --upgrade --only-show-errors; az extension add --name log-analytics --upgrade --only-show-errors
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
**Why:** one RG holds every Azure resource today (including the optional VM and SRE Agent), so cleanup is a single delete ([az group](https://learn.microsoft.com/en-us/cli/azure/group?view=azure-cli-latest)).

**PowerShell**
```powershell
# Subscription ID, subscription name and tenant ID for the service connection and OIDC steps.
$env:SUB_ID = az account show --query id -o tsv; $env:SUB_NAME = az account show --query name -o tsv; $env:TENANT_ID = az account show --query tenantId -o tsv
# Create the lab resource group with tags that say what it is and when to delete it; keep its ID for role scopes.
$env:RG_ID = az group create --name $env:RG --location $env:LOC --tags purpose=az401-day16 deleteAfter=2026-12-13 --query id -o tsv; $env:RG_ID
```

**Ubuntu (bash)**
```bash
# Subscription ID, subscription name and tenant ID for the service connection and OIDC steps.
export SUB_ID=$(az account show --query id -o tsv) SUB_NAME=$(az account show --query name -o tsv) TENANT_ID=$(az account show --query tenantId -o tsv)
# Create the lab resource group with tags that say what it is and when to delete it; keep its ID for role scopes.
export RG_ID=$(az group create --name "$RG" --location "$LOC" --tags purpose=az401-day16 deleteAfter=2026-12-13 --query id -o tsv); echo "$RG_ID"
```

**Expected result:** `/subscriptions/<id>/resourceGroups/rg-az401-day16`.
**Portal path:** **Resource groups → rg-az401-day16 → Tags**.
**Common errors:** `AuthorizationFailed` means you're in the wrong subscription; fix it with `az account set --subscription <id>`.

#### Step 0.2: Create the Log Analytics workspace with a daily cap (3 min)

**Goal:** workspace `law-az401-d16`: pay-as-you-go (`PerGB2018`), 30-day retention, **0.05 GB/day cap**.
**Why:** *Analyze application performance by using telemetry*: workspace-based Application Insights stores its data here, which is what lets the same rows show up as `requests` in Application Insights and `AppRequests` in Log Analytics. The cap protects your spending limit ([workspace overview](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/log-analytics-workspace-overview), [daily cap](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/daily-cap)).

**PowerShell**
```powershell
# Create the workspace: PerGB2018 = pay-as-you-go; --retention-time in days; --quota = daily cap in GB.
az monitor log-analytics workspace create --resource-group $env:RG --workspace-name $env:LAW --location $env:LOC --sku PerGB2018 --retention-time 30 --quota 0.05 --query "{name:name, sku:sku.name, retention:retentionInDays, capGB:workspaceCapping.dailyQuotaGb}" -o table
# Keep the ARM resource ID (for Application Insights) and the customer ID (workspace GUID, used by log queries).
$env:LAW_ID = az monitor log-analytics workspace show -g $env:RG -n $env:LAW --query id -o tsv; $env:LAW_CUSTOMER_ID = az monitor log-analytics workspace show -g $env:RG -n $env:LAW --query customerId -o tsv
```

**Ubuntu (bash)**
```bash
# Create the workspace: PerGB2018 = pay-as-you-go; --retention-time in days; --quota = daily cap in GB.
az monitor log-analytics workspace create --resource-group "$RG" --workspace-name "$LAW" --location "$LOC" --sku PerGB2018 --retention-time 30 --quota 0.05 --query "{name:name, sku:sku.name, retention:retentionInDays, capGB:workspaceCapping.dailyQuotaGb}" -o table
# Keep the ARM resource ID (for Application Insights) and the customer ID (workspace GUID, used by log queries).
export LAW_ID=$(az monitor log-analytics workspace show -g "$RG" -n "$LAW" --query id -o tsv) LAW_CUSTOMER_ID=$(az monitor log-analytics workspace show -g "$RG" -n "$LAW" --query customerId -o tsv)
```

**Expected result:** `law-az401-d16  PerGB2018  30  0.05`.
**Portal path:** **Log Analytics workspaces → law-az401-d16 → Usage and estimated costs → Daily cap**.
**Common errors:** `--quota` below the minimum is rejected; 0.05 is fine.

#### Step 0.3: Create workspace-based Application Insights (3 min)

**Goal:** `appi-az401-d16` linked to `law-az401-d16`, with its **connection string** in an environment variable for this terminal only (never committed).
**Why:** *Analyze distributed tracing by using Azure Monitor Application Insights*: the OpenTelemetry distro reads `APPLICATIONINSIGHTS_CONNECTION_STRING` ([enable OpenTelemetry](https://learn.microsoft.com/en-us/azure/azure-monitor/app/opentelemetry-enable), [create a resource](https://learn.microsoft.com/en-us/azure/azure-monitor/app/create-workspace-resource), [az monitor app-insights component create](https://learn.microsoft.com/en-us/cli/azure/monitor/app-insights/component?view=azure-cli-latest#az-monitor-app-insights-component-create)).

**PowerShell**
```powershell
# Create Application Insights in workspace-based mode (--workspace = Log Analytics resource ID).
az monitor app-insights component create --app $env:APPI --location $env:LOC --resource-group $env:RG --application-type web --kind web --workspace $env:LAW_ID --tags purpose=az401-day16 --query "{name:name, ingestionMode:ingestionMode, workspace:workspaceResourceId}" -o table
# Read the connection string into this terminal only; the app and later labs read it at runtime.
$env:APPLICATIONINSIGHTS_CONNECTION_STRING = az monitor app-insights component show --app $env:APPI -g $env:RG --query connectionString -o tsv; $env:APPLICATIONINSIGHTS_CONNECTION_STRING.Substring(0, 40)
```

**Ubuntu (bash)**
```bash
# Create Application Insights in workspace-based mode (--workspace = Log Analytics resource ID).
az monitor app-insights component create --app "$APPI" --location "$LOC" --resource-group "$RG" --application-type web --kind web --workspace "$LAW_ID" --tags purpose=az401-day16 --query "{name:name, ingestionMode:ingestionMode, workspace:workspaceResourceId}" -o table
# Read the connection string into this terminal only; the app and later labs read it at runtime.
export APPLICATIONINSIGHTS_CONNECTION_STRING=$(az monitor app-insights component show --app "$APPI" -g "$RG" --query connectionString -o tsv); echo "${APPLICATIONINSIGHTS_CONNECTION_STRING:0:40}"
```

**Expected result:** `appi-az401-d16  LogAnalytics  /subscriptions/…/law-az401-d16`, then `InstrumentationKey=…;IngestionEndpoint=` (the first 40 characters).
**Portal path:** **Application Insights → appi-az401-d16 → Overview** (Workspace link and *Connection String*).
**Common errors:** `'component' is misspelled or not recognized` means the extension is missing; re-run the verify block's `az extension add`.

#### Step 0.4: Create the monitoring identity (least privilege) (3 min)

**Goal:** user-assigned managed identity `id-az401-d16` with **Monitoring Reader** on `rg-az401-day16` only. Labs A and B use it through federation, so no secret exists.
**Why:** Monitoring Reader includes `*/read` (read the Application Insights resource and its connection string, run App Insights queries) and `Microsoft.OperationalInsights/workspaces/search/action` (Log Analytics queries) ([Monitoring Reader](https://learn.microsoft.com/en-us/azure/role-based-access-control/built-in-roles/monitor#monitoring-reader)). Sending telemetry uses the connection string, not an Azure role.

**PowerShell**
```powershell
# Create the identity and keep its client ID (for sign-in) and principal ID (for role assignment).
az identity create --name $env:UAMI --resource-group $env:RG --location $env:LOC --tags purpose=az401-day16 -o none; $env:CLIENT_ID = az identity show -n $env:UAMI -g $env:RG --query clientId -o tsv; $env:PRINCIPAL_ID = az identity show -n $env:UAMI -g $env:RG --query principalId -o tsv
# Grant Monitoring Reader on the lab resource group only.
az role assignment create --assignee-object-id $env:PRINCIPAL_ID --assignee-principal-type ServicePrincipal --role "Monitoring Reader" --scope $env:RG_ID --query "{role:roleDefinitionName, scope:scope}" -o table
```

**Ubuntu (bash)**
```bash
# Create the identity and keep its client ID (for sign-in) and principal ID (for role assignment).
az identity create --name "$UAMI" --resource-group "$RG" --location "$LOC" --tags purpose=az401-day16 -o none; export CLIENT_ID=$(az identity show -n "$UAMI" -g "$RG" --query clientId -o tsv) PRINCIPAL_ID=$(az identity show -n "$UAMI" -g "$RG" --query principalId -o tsv)
# Grant Monitoring Reader on the lab resource group only.
az role assignment create --assignee-object-id "$PRINCIPAL_ID" --assignee-principal-type ServicePrincipal --role "Monitoring Reader" --scope "$RG_ID" --query "{role:roleDefinitionName, scope:scope}" -o table
```

**Expected result:** `Monitoring Reader  /subscriptions/…/resourceGroups/rg-az401-day16`.
**Portal path:** **Managed Identities → id-az401-d16 → Azure role assignments**.
**Common errors:** `PrincipalNotFound` happens when the new identity hasn't replicated yet; wait 30 seconds and retry.

#### Step 0.5: Create the two-role OpenTelemetry app (5 min)

**Goal:** one Python file that runs as **frontend** (port 8000) or **inventory** (port 8001). `/checkout` on the frontend calls `/stock` on inventory, so one user request becomes **one trace across two roles**. `/fail` throws an exception.
**Why:** *Analyze distributed tracing*: the distro auto-instruments Flask (incoming → **requests**) and `requests` (outgoing → **dependencies**), and propagates W3C `traceparent` ([enable OpenTelemetry](https://learn.microsoft.com/en-us/azure/azure-monitor/app/opentelemetry-enable), [telemetry correlation](https://learn.microsoft.com/en-us/previous-versions/azure/azure-monitor/app/classic-api)). `OTEL_SERVICE_NAME` becomes the **cloud role name** ([configuration](https://learn.microsoft.com/en-us/azure/azure-monitor/app/opentelemetry-configuration)). The same files are reused by Labs A and B.

**PowerShell**
```powershell
# Create the app folder and open the two files in VS Code; paste the contents below and save.
New-Item -ItemType Directory -Force "$env:WORK/app" | Out-Null; code "$env:WORK/app/app.py" "$env:WORK/app/requirements.txt"
```

**Ubuntu (bash)**
```bash
# Create the app folder and open the two files in VS Code; paste the contents below and save.
mkdir -p "$WORK/app" && code "$WORK/app/app.py" "$WORK/app/requirements.txt"
```

`app/requirements.txt` (versions current on 9 Dec 2026: [microsoft-opentelemetry](https://pypi.org/project/microsoft-opentelemetry/), [Flask](https://pypi.org/project/Flask/), [requests](https://pypi.org/project/requests/)):
```text
microsoft-opentelemetry==1.6.0
flask==3.1.3
requests==2.34.2
```

`app/app.py` (tested on Python 3.13 with these versions: one trace ID across frontend → inventory):
```python
# Day 16 demo service: one file, two roles (frontend and inventory), instrumented with the Microsoft OpenTelemetry Distro.
import logging
import os
import random
import signal
import sys
import time

# Initialise OpenTelemetry BEFORE importing Flask/requests so their instrumentations hook in.
from microsoft.opentelemetry import use_microsoft_opentelemetry

use_microsoft_opentelemetry(
    # Export to Application Insights; the connection string comes from APPLICATIONINSIGHTS_CONNECTION_STRING.
    enable_azure_monitor=True,
    # Only this logger's records become Application Insights traces (AppTraces).
    logger_name="day16",
)

import requests  # noqa: E402  (instrumented outgoing HTTP calls -> dependencies)
from flask import Flask, jsonify  # noqa: E402  (instrumented incoming HTTP -> requests)

app = Flask(__name__)
log = logging.getLogger("day16")
log.setLevel(logging.INFO)

# The frontend calls the inventory role over HTTP; W3C traceparent headers carry the trace across.
INVENTORY_URL = os.environ.get("INVENTORY_URL", "http://127.0.0.1:8001")


@app.get("/")
def home():
    return jsonify(service=os.environ.get("OTEL_SERVICE_NAME", "day16"), status="ok")


@app.get("/checkout")
def checkout():
    # Outgoing HTTP call -> a dependency row here and a request row in the inventory role (same operation_Id).
    r = requests.get(f"{INVENTORY_URL}/stock", timeout=5)
    log.info("checkout completed, stock=%s", r.json().get("stock"))
    return jsonify(order="created", inventory_status=r.status_code)


@app.get("/stock")
def stock():
    # Random 50-400 ms delay so percentiles and make-series have something to show.
    time.sleep(random.uniform(0.05, 0.4))
    return jsonify(stock=random.randint(1, 100))


@app.get("/fail")
def fail():
    # Unhandled exception -> HTTP 500 request (success = false) plus an exceptions row.
    log.warning("about to fail on purpose")
    raise RuntimeError("Day 16 simulated failure")


def _graceful_exit(*_):
    # SIGTERM -> normal interpreter exit, so OpenTelemetry flushes buffered telemetry.
    sys.exit(0)


signal.signal(signal.SIGTERM, _graceful_exit)

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", "8000")))
```

**Expected result:** two saved files in `~/az401-day16/app`.
**Common errors:** importing Flask **before** `use_microsoft_opentelemetry(...)` gives requests without dependencies (no app map edge).

#### Step 0.6: Run both roles locally and generate traffic (8 min incl. waiting)

**Goal:** about 30 checkouts and 5 failures sent to Application Insights, tagged with cloud role instance `local-<you>`.
**Why:** *Analyze application performance by using telemetry and instrumentation data*: you need requests, dependencies, exceptions, logs and process counters to query. Spans export within seconds, and performance counters export about every 60 seconds, so keep the processes alive for ~75 seconds before stopping them.

**PowerShell**
```powershell
# Create a virtual environment and install the pinned packages (Windows uses Scripts\python.exe, Linux/macOS bin/python).
Set-Location "$env:WORK/app"; python -m venv .venv; $py = if ($IsWindows) { "$env:WORK/app/.venv/Scripts/python.exe" } else { "$env:WORK/app/.venv/bin/python" }; & $py -m pip install -q -r requirements.txt
# Tag this run (cloud role instance) and start the inventory role on port 8001 in the background.
$env:OTEL_RESOURCE_ATTRIBUTES = "service.instance.id=local-$env:USERNAME$env:USER"; $env:OTEL_SERVICE_NAME = "inventory"; $env:PORT = "8001"; $inv = Start-Process -FilePath $py -ArgumentList "app.py" -PassThru -NoNewWindow
# Start the frontend role on port 8000 in the background, then wait for both to listen.
$env:OTEL_SERVICE_NAME = "frontend"; $env:PORT = "8000"; $fe = Start-Process -FilePath $py -ArgumentList "app.py" -PassThru -NoNewWindow; Start-Sleep -Seconds 8
# 30 checkouts (each one crosses frontend -> inventory) and 5 deliberate failures (HTTP 500).
1..30 | ForEach-Object { Invoke-RestMethod -Uri "http://127.0.0.1:8000/checkout" | Out-Null }; 1..5 | ForEach-Object { try { Invoke-RestMethod -Uri "http://127.0.0.1:8000/fail" } catch { "fail $_ -> HTTP 500 (expected)" } }
# Keep the processes alive ~75 s so spans and performance counters are exported, then stop both.
Start-Sleep -Seconds 75; Stop-Process -Id $fe.Id, $inv.Id
```

**Ubuntu (bash)**
```bash
# Create a virtual environment and install the pinned packages.
cd "$WORK/app" && python3 -m venv .venv && .venv/bin/python -m pip install -q -r requirements.txt
# Tag this run (cloud role instance) and start the inventory role on port 8001 in the background.
export OTEL_RESOURCE_ATTRIBUTES="service.instance.id=local-$USER"; OTEL_SERVICE_NAME=inventory PORT=8001 .venv/bin/python app.py & INV=$!
# Start the frontend role on port 8000 in the background, then wait for both to listen.
OTEL_SERVICE_NAME=frontend PORT=8000 .venv/bin/python app.py & FE=$!; sleep 8
# 30 checkouts (each one crosses frontend -> inventory) and 5 deliberate failures (HTTP 500).
for i in $(seq 1 30); do curl -s -o /dev/null http://127.0.0.1:8000/checkout; done; for i in $(seq 1 5); do curl -s -o /dev/null -w "fail -> HTTP %{http_code} (expected 500)\n" http://127.0.0.1:8000/fail; done
# Keep the processes alive ~75 s so spans and performance counters are exported, then stop both gracefully (SIGTERM flushes).
sleep 75; kill -TERM "$FE" "$INV"; wait
```

**Expected result:** Flask logs `GET /checkout … 200` and `GET /fail … 500` with a `RuntimeError` traceback, plus five `HTTP 500 (expected)` lines.
**Common errors:**
- `Address already in use`: an old process still holds the port. On Windows run `Get-Process python | Stop-Process`; on Linux run `pkill -f app.py`.
- Nothing arrives in Azure: the connection-string variable is empty in this terminal; re-run the end of Step 0.3.

#### Step 0.7: See the distributed trace (portal + CLI, 5 min)

**Goal:** confirm the **Application map** edge `frontend → inventory`, one **end-to-end transaction**, and counts by role from the CLI.
**Why:** *Analyze distributed tracing by using Azure Monitor Application Insights* ([app map](https://learn.microsoft.com/en-us/azure/azure-monitor/app/app-map), [failures, performance, transactions](https://learn.microsoft.com/en-us/azure/azure-monitor/app/failures-performance-transactions)). Ingestion usually takes a few minutes.

1. **Application Insights → appi-az401-d16 → Investigate → Application map**: two nodes, **frontend** and **inventory**, with an arrow and call count. Select the arrow to see dependency duration.
2. **Investigate → Performance → Operations → GET /checkout → Drill into … Samples** → pick one → **End-to-end transaction details**. You'll see a Gantt chart: `frontend GET /checkout` → `GET /stock` dependency → `inventory GET /stock` request, plus the `checkout completed` trace.
3. **Investigate → Failures → Exceptions → RuntimeError**: you'll see the stack trace and the `about to fail on purpose` log in the same transaction.

**PowerShell**
```powershell
# Requests by role and result code in the last hour (classic Application Insights schema).
az monitor app-insights query --apps $env:APPI -g $env:RG --offset 1h --analytics-query "requests | summarize count() by cloud_RoleName, resultCode" --query "tables[0].rows" -o tsv
```

**Ubuntu (bash)**
```bash
# Requests by role and result code in the last hour (classic Application Insights schema).
az monitor app-insights query --apps "$APPI" -g "$RG" --offset 1h --analytics-query "requests | summarize count() by cloud_RoleName, resultCode" --query "tables[0].rows" -o tsv
```

**Expected result:** `frontend 200 30`, `frontend 500 5`, `inventory 200 30` (empty for the first few minutes).
**Common errors:** no rows after 10 minutes means the app ran without a connection string, or the daily cap was hit (the workspace's *Usage* blade shows this).

#### Verify Lab 0

**PowerShell**
```powershell
# Same data through the workspace schema: AppRequests rows per role and instance (proves workspace-based mode).
az monitor log-analytics query --workspace $env:LAW_CUSTOMER_ID --analytics-query "AppRequests | where TimeGenerated > ago(2h) | summarize Requests = count() by AppRoleName, AppRoleInstance" -o table
```

**Ubuntu (bash)**
```bash
# Same data through the workspace schema: AppRequests rows per role and instance (proves workspace-based mode).
az monitor log-analytics query --workspace "$LAW_CUSTOMER_ID" --analytics-query "AppRequests | where TimeGenerated > ago(2h) | summarize Requests = count() by AppRoleName, AppRoleInstance" -o table
```

**Expected result:** two rows, `frontend local-<you> 35` and `inventory local-<you> 30`.

#### Low-cost notes (Lab 0)
- A few hundred rows are far below the 5 GB monthly free allowance. The 0.05 GB cap stops runaway ingestion.
- Application Insights and the identity have no standing charge. You only pay for ingestion beyond the free allowance ([Azure Monitor pricing](https://azure.microsoft.com/en-us/pricing/details/monitor/)).
- Cleanup for Lab 0 is at the very end (**Cleanup Lab 0**) because every other lab uses these resources.

---

### Lab A: Azure DevOps: run the instrumented app in a pipeline and gate it with KQL over WIF (30 min, ₹0)

#### Lab A prerequisites

**Accounts and plans**

| Item | Needed for |
|---|---|
| Entra-backed Azure DevOps org with project **`az401-lab`** and Azure Repos repo `az401-lab` (Day 1) | Repo, pipeline, service connection |
| The free Microsoft-hosted parallel job (Day 6) | Pipeline runs |
| Lab 0 finished in this terminal (`CLIENT_ID`, `SUB_ID`, `TENANT_ID`, app files in `$WORK/app`) | Identity and app |

**Tools and minimum versions**

| Tool | Minimum | Why |
|---|---|---|
| Azure CLI + `azure-devops` extension | 2.75.0+ (latest extension) | `az devops service-endpoint`, `az pipelines`, `az rest --resource` for Azure DevOps REST ([az pipelines](https://learn.microsoft.com/en-us/cli/azure/pipelines?view=azure-cli-latest), [az devops service-endpoint](https://learn.microsoft.com/en-us/cli/azure/devops/service-endpoint?view=azure-cli-latest)) |
| Git with Git Credential Manager | 2.40+ | Push to Azure Repos |
| VS Code (`code`) | any | Edit the YAML |

**Required roles and permissions**

| Where | Role / permission | Why |
|---|---|---|
| Project `az401-lab` | **Project Administrators** (or Endpoint Creator + pipeline create rights) | Service connection, pipeline, pipeline permissions |
| Azure | Nothing new: the identity already has Monitoring Reader (Lab 0) | — |

**Sign-in and defaults**
- Use the same `az login` as Lab 0 and `az devops configure --defaults organization=https://dev.azure.com/<org> project=az401-lab` (verify block).
- Azure DevOps REST calls use `az rest --resource 499b84ac-1321-427f-aa17-267ca6975798`, which gets an Entra token for Azure DevOps, so no PAT is needed ([Entra tokens with CLI](https://learn.microsoft.com/en-us/azure/devops/cli/entra-tokens?view=azure-devops)).

**Environment variables (Lab A)**

| PowerShell / bash | Value |
|---|---|
| `$env:ORG` / `ORG` | your Azure DevOps org name |
| `$env:PROJ` / `PROJ` | `az401-lab` |
| `$env:BRANCH` / `BRANCH` | `day16-instrumentation` |
| `$env:PIPE` / `PIPE` | `az401-day16-trace-gate` |
| `$env:SC` / `SC` | `sc-az401-d16-observe` |
| Set by the steps | `PROJ_ID`, `SC_ID`, `WIF_ISSUER`, `WIF_SUBJECT`, `PIPE_ID`, `RUN_OK`, `RUN_FAIL` |

**Earlier labs this depends on:** Day 1 (org, project, repo), Day 6 (hosted job), Day 9 (runtime parameters), Day 12/15 (WIF automation), Lab 0.

**Verify prerequisites**

**PowerShell**
```powershell
# Lab A variables. Replace <org> with your Azure DevOps org name.
$env:ORG = "<org>"; $env:PROJ = "az401-lab"; $env:BRANCH = "day16-instrumentation"; $env:PIPE = "az401-day16-trace-gate"; $env:SC = "sc-az401-d16-observe"
# Install or upgrade the Azure DevOps extension, then pin org and project defaults.
az extension add --name azure-devops --upgrade --only-show-errors; az devops configure --defaults organization="https://dev.azure.com/$env:ORG" project=$env:PROJ
# Project exists; keep its ID for the service connection.
$env:PROJ_ID = az devops project show --project $env:PROJ --query id -o tsv; "PROJ_ID=$env:PROJ_ID"
# Lab 0 values are still in this shell (both should be non-empty).
"CLIENT_ID=$env:CLIENT_ID  SUB_ID=$env:SUB_ID"
# Names are free: no pipeline and no service connection with today's names (expect two empty lines).
az pipelines list --query "[?name=='$($env:PIPE)'].id" -o tsv; az devops service-endpoint list --query "[?name=='$($env:SC)'].id" -o tsv
```

**Ubuntu (bash)**
```bash
# Lab A variables. Replace <org> with your Azure DevOps org name.
export ORG="<org>" PROJ=az401-lab BRANCH=day16-instrumentation PIPE=az401-day16-trace-gate SC=sc-az401-d16-observe
# Install or upgrade the Azure DevOps extension, then pin org and project defaults.
az extension add --name azure-devops --upgrade --only-show-errors; az devops configure --defaults organization="https://dev.azure.com/$ORG" project="$PROJ"
# Project exists; keep its ID for the service connection.
export PROJ_ID=$(az devops project show --project "$PROJ" --query id -o tsv); echo "PROJ_ID=$PROJ_ID"
# Lab 0 values are still in this shell (both should be non-empty).
echo "CLIENT_ID=$CLIENT_ID  SUB_ID=$SUB_ID"
# Names are free: no pipeline and no service connection with today's names (expect two empty lines).
az pipelines list --query "[?name=='$PIPE'].id" -o tsv; az devops service-endpoint list --query "[?name=='$SC'].id" -o tsv
```

**Expected result:** a project GUID, both Lab 0 values, and two empty lines.

---

#### Step A1: Create the WIF service connection and its federated credential (5 min)

**Goal:** service connection `sc-az401-d16-observe` (`WorkloadIdentityFederation`, `creationMode: Manual`) pointing at `id-az401-d16`, plus the matching federated credential.
**Why:** the pipeline needs an Azure token to read the connection string and run KQL. Workload identity federation gives it that token with **no stored secret** ([automate WIF](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/automate-service-connections?view=azure-devops), [az identity federated-credential](https://learn.microsoft.com/en-us/cli/azure/identity/federated-credential?view=azure-cli-latest)).

**PowerShell**
```powershell
# Service connection body: AzureRM + WIF + Manual creation, the identity's client ID, one project reference, not shared.
@{ data = @{ subscriptionId = $env:SUB_ID; subscriptionName = $env:SUB_NAME; environment = "AzureCloud"; scopeLevel = "Subscription"; creationMode = "Manual" }; name = $env:SC; type = "AzureRM"; url = "https://management.azure.com/"; authorization = @{ scheme = "WorkloadIdentityFederation"; parameters = @{ tenantid = $env:TENANT_ID; serviceprincipalid = $env:CLIENT_ID } }; isShared = $false; isReady = $true; serviceEndpointProjectReferences = @(@{ projectReference = @{ id = $env:PROJ_ID; name = $env:PROJ }; name = $env:SC; description = "Day 16 observe (Monitoring Reader on rg-az401-day16 only)" }) } | ConvertTo-Json -Depth 6 | Set-Content "$env:WORK/sc.json" -Encoding utf8NoBOM
# Create it and keep ID, issuer and subject.
$out = az devops service-endpoint create --service-endpoint-configuration "$env:WORK/sc.json" -o json | ConvertFrom-Json; $env:SC_ID = $out.id; $env:WIF_ISSUER = $out.authorization.parameters.workloadIdentityFederationIssuer; $env:WIF_SUBJECT = $out.authorization.parameters.workloadIdentityFederationSubject
# Federated credential on the identity that trusts exactly this connection.
az identity federated-credential create --name "fic-$env:SC" --identity-name $env:UAMI --resource-group $env:RG --issuer $env:WIF_ISSUER --subject $env:WIF_SUBJECT --audiences api://AzureADTokenExchange --query "{name:name, subject:subject}" -o table
```

**Ubuntu (bash)**
```bash
# Service connection body: AzureRM + WIF + Manual creation, the identity's client ID, one project reference, not shared.
jq -n --arg sub "$SUB_ID" --arg subn "$SUB_NAME" --arg sc "$SC" --arg ten "$TENANT_ID" --arg cid "$CLIENT_ID" --arg pid "$PROJ_ID" --arg proj "$PROJ" '{data:{subscriptionId:$sub, subscriptionName:$subn, environment:"AzureCloud", scopeLevel:"Subscription", creationMode:"Manual"}, name:$sc, type:"AzureRM", url:"https://management.azure.com/", authorization:{scheme:"WorkloadIdentityFederation", parameters:{tenantid:$ten, serviceprincipalid:$cid}}, isShared:false, isReady:true, serviceEndpointProjectReferences:[{projectReference:{id:$pid, name:$proj}, name:$sc, description:"Day 16 observe (Monitoring Reader on rg-az401-day16 only)"}]}' > "$WORK/sc.json"
# Create it and keep ID, issuer and subject.
OUT=$(az devops service-endpoint create --service-endpoint-configuration "$WORK/sc.json" -o json); export SC_ID=$(jq -r .id <<<"$OUT") WIF_ISSUER=$(jq -r .authorization.parameters.workloadIdentityFederationIssuer <<<"$OUT") WIF_SUBJECT=$(jq -r .authorization.parameters.workloadIdentityFederationSubject <<<"$OUT")
# Federated credential on the identity that trusts exactly this connection.
az identity federated-credential create --name "fic-$SC" --identity-name "$UAMI" --resource-group "$RG" --issuer "$WIF_ISSUER" --subject "$WIF_SUBJECT" --audiences api://AzureADTokenExchange --query "{name:name, subject:subject}" -o table
```

**Expected result:** a row `fic-sc-az401-d16-observe` with the subject Azure DevOps generated. Always read the subject from `workloadIdentityFederationSubject`; never type it.
**Portal path:** **Project settings → Service connections → sc-az401-d16-observe** (*Workload identity federation*). **Managed Identities → id-az401-d16 → Federated credentials**.
**Common errors:** if the issuer or subject is empty, read them with `az devops service-endpoint show --id <SC_ID> --query authorization.parameters`. `jq: command not found` means you need `sudo apt install jq`.

#### Step A2: Add the app and the trace-gate pipeline on a branch (7 min)

**Goal:** `day16/app/*` and `day16/azure-pipelines.yml` on branch `day16-instrumentation` of the `az401-lab` repo.
**Why:** *Analyze application performance by using telemetry*: this is a **quality gate on real telemetry**.
- The first `AzureCLI@2` step runs both roles on the hosted agent, tagged with `service.instance.id=ado-<BuildId>`.
- The second step polls Application Insights with **KQL** until this run's rows arrive. It then fails the run if the **failure rate** or **p95 latency** exceeds the limits.
- Both steps sign in through the WIF connection ([AzureCLI@2](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/azure-cli-v2?view=azure-pipelines), [az monitor app-insights query](https://learn.microsoft.com/en-us/cli/azure/monitor/app-insights?view=azure-cli-latest#az-monitor-app-insights-query)).
- The `fail` runtime parameter injects `/fail` calls ([runtime parameters](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/runtime-parameters?view=azure-devops)).
- The roles start and stop **inside one step**, because background processes don't survive between steps.

**PowerShell**
```powershell
# Clone the Day 1 repo into the work folder (Git Credential Manager signs you in) and create the lab branch.
Set-Location $env:WORK; git clone "https://dev.azure.com/$env:ORG/$env:PROJ/_git/az401-lab" ado; Set-Location ado; git switch -c $env:BRANCH
# Copy the Lab 0 app (without its virtual environment) and open the pipeline file in VS Code; paste the YAML below and save.
New-Item -ItemType Directory -Force day16/app | Out-Null; Copy-Item "$env:WORK/app/app.py", "$env:WORK/app/requirements.txt" day16/app/; code day16/azure-pipelines.yml
```

**Ubuntu (bash)**
```bash
# Clone the Day 1 repo into the work folder (Git Credential Manager signs you in) and create the lab branch.
cd "$WORK" && git clone "https://dev.azure.com/$ORG/$PROJ/_git/az401-lab" ado && cd ado && git switch -c "$BRANCH"
# Copy the Lab 0 app (without its virtual environment) and open the pipeline file in VS Code; paste the YAML below and save.
mkdir -p day16/app && cp "$WORK/app/app.py" "$WORK/app/requirements.txt" day16/app/ && code day16/azure-pipelines.yml
```

`day16/azure-pipelines.yml`:
```yaml
# Day 16: run the instrumented app on the hosted agent, then gate the run on Application Insights telemetry (KQL).
trigger: none
pr: none

# Runtime parameter: true = also call /fail 10 times, which should break the quality gate.
parameters:
  - name: fail
    displayName: Inject failures (breaks the quality gate)
    type: boolean
    default: false

# Non-secret settings; RUN_TAG becomes the cloud role instance, so the gate only counts this run's telemetry.
variables:
  RG: rg-az401-day16
  APPI: appi-az401-d16
  RUN_TAG: ado-$(Build.BuildId)
  MIN_REQUESTS: 80  # 40 frontend /checkout + 40 inventory /stock; the gate waits for 10 more when fail=true
  MAX_FAILURE_PCT: 5
  MAX_P95_MS: 1500

# Free Microsoft-hosted Ubuntu agent (Day 6).
pool:
  vmImage: ubuntu-latest

# Steps run in order on one agent; both AzureCLI@2 steps use the WIF service connection.
steps:
  # Check out the repo that holds day16/app.
  - checkout: self

  # Use Python 3.12 from the agent's tool cache (microsoft-opentelemetry needs 3.10+).
  - task: UsePythonVersion@0
    displayName: Use Python 3.12
    inputs:
      versionSpec: '3.12'

  # Install the pinned app dependencies.
  - script: python -m pip install -q -r day16/app/requirements.txt
    displayName: Install app dependencies

  # Sign in with WIF, read the connection string at runtime (never stored), run both roles and generate traffic.
  - task: AzureCLI@2
    displayName: Run instrumented app and generate traffic
    env:
      INJECT_FAIL: ${{ parameters.fail }}
    inputs:
      azureSubscription: sc-az401-d16-observe
      scriptType: bash
      scriptLocation: inlineScript
      inlineScript: |
        set -euo pipefail
        CS=$(az monitor app-insights component show --app "$APPI" -g "$RG" --query connectionString -o tsv)
        export APPLICATIONINSIGHTS_CONNECTION_STRING="$CS"
        export OTEL_RESOURCE_ATTRIBUTES="service.instance.id=$RUN_TAG"
        OTEL_SERVICE_NAME=inventory PORT=8001 python day16/app/app.py & INV=$!
        OTEL_SERVICE_NAME=frontend PORT=8000 python day16/app/app.py & FE=$!
        sleep 8
        for _ in $(seq 1 40); do curl -s -o /dev/null http://127.0.0.1:8000/checkout; done
        if [ "${INJECT_FAIL,,}" = "true" ]; then
          for _ in $(seq 1 10); do curl -s -o /dev/null http://127.0.0.1:8000/fail; done
        fi
        sleep 75
        kill -TERM "$FE" "$INV"
        wait || true
        echo "Telemetry sent with cloud_RoleInstance=$RUN_TAG"

  # KQL quality gate: wait for this run's rows, then fail on failure rate or p95 latency.
  - task: AzureCLI@2
    displayName: KQL quality gate (failure rate and p95)
    env:
      INJECT_FAIL: ${{ parameters.fail }}
    inputs:
      azureSubscription: sc-az401-d16-observe
      scriptType: bash
      scriptLocation: inlineScript
      inlineScript: |
        set -euo pipefail
        Q="requests | where cloud_RoleInstance == '$RUN_TAG' | summarize Total = count(), Failed = countif(success == false), P95 = round(percentile(duration, 95), 0)"
        TOTAL=0; FAILED=0; P95=0; MIN=$MIN_REQUESTS
        if [ "${INJECT_FAIL,,}" = "true" ]; then MIN=$((MIN_REQUESTS + 10)); fi
        for i in $(seq 1 16); do
          ROW=$(az monitor app-insights query --apps "$APPI" -g "$RG" --offset 2h --analytics-query "$Q" --query "tables[0].rows[0]" -o tsv)
          read -r TOTAL FAILED P95 <<< "$ROW"
          echo "attempt $i: total=$TOTAL failed=$FAILED p95_ms=${P95:-n/a}"
          if [ "${TOTAL:-0}" -ge "$MIN" ]; then break; fi
          sleep 30
        done
        if [ "${TOTAL:-0}" -lt "$MIN" ]; then
          echo "##vso[task.logissue type=error]Telemetry for $RUN_TAG did not arrive in time (got ${TOTAL:-0} requests)"
          exit 1
        fi
        RATE=$(awk -v f="$FAILED" -v t="$TOTAL" 'BEGIN { printf "%.2f", 100 * f / t }')
        echo "failure_rate_pct=$RATE p95_ms=$P95 (limits: $MAX_FAILURE_PCT % and $MAX_P95_MS ms)"
        if awk -v r="$RATE" -v m="$MAX_FAILURE_PCT" -v p="$P95" -v mp="$MAX_P95_MS" 'BEGIN { exit !(r > m || p > mp) }'; then
          echo "##vso[task.logissue type=error]Quality gate failed: failure rate $RATE % or p95 $P95 ms over the limit"
          exit 1
        fi
        echo "Quality gate passed"
```

**PowerShell**
```powershell
# Commit the app and the YAML and push the branch.
git add day16; git commit -m "Day 16: instrumented app and KQL trace gate"; git push -u origin $env:BRANCH
```

**Ubuntu (bash)**
```bash
# Commit the app and the YAML and push the branch.
git add day16 && git commit -m "Day 16: instrumented app and KQL trace gate" && git push -u origin "$BRANCH"
```

**Expected result:** the branch `day16-instrumentation` appears in **Repos → Branches**, containing `day16/app/app.py`, `day16/app/requirements.txt` and `day16/azure-pipelines.yml`.
**Common errors:**
- YAML indentation errors under `inlineScript: |`: every script line needs the same 8-space indent.
- The `.venv` folder got committed: only `app.py` and `requirements.txt` should be copied.

#### Step A3: Create, authorize and run the pipeline twice (10 min incl. runs)

**Goal:** pipeline `az401-day16-trace-gate`, authorized on the service connection only. One **succeeded** run (`fail=false`) and one **failed** run (`fail=true`, failure rate 10/90 ≈ 11 % > 5 %).
**Why:** per-pipeline authorization keeps the connection least-privileged ([Pipeline Permissions - Update](https://learn.microsoft.com/en-us/rest/api/azure/devops/approvalsandchecks/pipeline-permissions/update-pipeline-permisions-for-resource?view=azure-devops-rest-7.1), [az pipelines](https://learn.microsoft.com/en-us/cli/azure/pipelines?view=azure-cli-latest)).

**PowerShell**
```powershell
# Create the pipeline from the YAML on the branch without running it; keep its ID.
$env:PIPE_ID = az pipelines create --name $env:PIPE --repository az401-lab --repository-type tfsgit --branch $env:BRANCH --yml-path day16/azure-pipelines.yml --skip-first-run true --query id -o tsv
# Authorize only this pipeline on the service connection (body in a file avoids JSON quoting issues).
@{ pipelines = @(@{ id = [int]$env:PIPE_ID; authorized = $true }) } | ConvertTo-Json -Depth 3 | Set-Content "$env:WORK/permit.json" -Encoding utf8NoBOM
# PATCH Pipeline Permissions for resource type "endpoint" with an Entra token for Azure DevOps.
az rest --method patch --url "https://dev.azure.com/$($env:ORG)/$($env:PROJ)/_apis/pipelines/pipelinepermissions/endpoint/$($env:SC_ID)?api-version=7.1-preview.1" --resource 499b84ac-1321-427f-aa17-267ca6975798 --headers "Content-Type=application/json" --body "@$env:WORK/permit.json" --query "pipelines[].{id:id, authorized:authorized}" -o table
# Run 1 (should pass), then run 2 with fail=true (should fail the gate); keep both run IDs.
$env:RUN_OK = az pipelines run --id $env:PIPE_ID --branch $env:BRANCH --query id -o tsv; $env:RUN_FAIL = az pipelines run --id $env:PIPE_ID --branch $env:BRANCH --parameters fail=true --query id -o tsv
# After 5-10 minutes, check both results: expect succeeded and failed.
foreach ($r in $env:RUN_OK, $env:RUN_FAIL) { az pipelines runs show --id $r --query "{id:id, status:status, result:result}" -o table }
```

**Ubuntu (bash)**
```bash
# Create the pipeline from the YAML on the branch without running it; keep its ID.
export PIPE_ID=$(az pipelines create --name "$PIPE" --repository az401-lab --repository-type tfsgit --branch "$BRANCH" --yml-path day16/azure-pipelines.yml --skip-first-run true --query id -o tsv)
# Authorize only this pipeline on the service connection (body in a file avoids JSON quoting issues).
jq -n --argjson id "$PIPE_ID" '{pipelines:[{id:$id, authorized:true}]}' > "$WORK/permit.json"
# PATCH Pipeline Permissions for resource type "endpoint" with an Entra token for Azure DevOps.
az rest --method patch --url "https://dev.azure.com/$ORG/$PROJ/_apis/pipelines/pipelinepermissions/endpoint/$SC_ID?api-version=7.1-preview.1" --resource 499b84ac-1321-427f-aa17-267ca6975798 --headers "Content-Type=application/json" --body "@$WORK/permit.json" --query "pipelines[].{id:id, authorized:authorized}" -o table
# Run 1 (should pass), then run 2 with fail=true (should fail the gate); keep both run IDs.
export RUN_OK=$(az pipelines run --id "$PIPE_ID" --branch "$BRANCH" --query id -o tsv) RUN_FAIL=$(az pipelines run --id "$PIPE_ID" --branch "$BRANCH" --parameters fail=true --query id -o tsv)
# After 5-10 minutes, check both results: expect succeeded and failed.
for r in "$RUN_OK" "$RUN_FAIL"; do az pipelines runs show --id "$r" --query "{id:id, status:status, result:result}" -o table; done
```

**Expected result:**
- Run 1 is **succeeded**. The gate log shows `attempt N: total=80 failed=0 p95_ms=…` and then `Quality gate passed`.
- Run 2 is **failed**, with `failure_rate_pct=11.11` and the error annotation.

**Portal path:** **Pipelines → az401-day16-trace-gate → run → KQL quality gate (failure rate and p95)**. Then go to **Application Insights → Application map**, filter by **cloud role instance** `ado-<BuildId>` (*Filters* or *Search*).
**Common errors:**
- `AADSTS700213: No matching federated identity record found`: the subject on the credential doesn't match. Re-run Step A1's last command with the values from the service connection.
- `AuthorizationFailed … Microsoft.Insights/components/read`: role propagation is still in progress; wait 5 minutes and re-run.
- The gate times out: ingestion was slow. Re-run the gate stage only, or raise the loop count.

#### Verify Lab A

**PowerShell**
```powershell
# Pipeline runs and results for the lab pipeline (expect one succeeded and one failed).
az pipelines runs list --pipeline-ids $env:PIPE_ID --query "[].{id:id, result:result, finished:finishTime}" -o table
# Telemetry per ADO run: requests and failures per cloud role instance (ado-<BuildId>).
az monitor app-insights query --apps $env:APPI -g $env:RG --offset 6h --analytics-query "requests | where cloud_RoleInstance startswith 'ado-' | summarize Total = count(), Failed = countif(success == false) by cloud_RoleInstance" --query "tables[0].rows" -o tsv
```

**Ubuntu (bash)**
```bash
# Pipeline runs and results for the lab pipeline (expect one succeeded and one failed).
az pipelines runs list --pipeline-ids "$PIPE_ID" --query "[].{id:id, result:result, finished:finishTime}" -o table
# Telemetry per ADO run: requests and failures per cloud role instance (ado-<BuildId>).
az monitor app-insights query --apps "$APPI" -g "$RG" --offset 6h --analytics-query "requests | where cloud_RoleInstance startswith 'ado-' | summarize Total = count(), Failed = countif(success == false) by cloud_RoleInstance" --query "tables[0].rows" -o tsv
```

**Expected result:** `ado-<ok id> 80 0` and `ado-<fail id> 90 10`.

#### Cleanup Lab A (documentation only: you run it when you're done; nothing was deleted for you)

**PowerShell**
```powershell
# Delete the pipeline definition (its run history goes with it).
az pipelines delete --id $env:PIPE_ID --yes
# Delete the service connection, then the federated credential that trusted it.
az devops service-endpoint delete --id $env:SC_ID --yes; az identity federated-credential delete --name "fic-$env:SC" --identity-name $env:UAMI --resource-group $env:RG --yes
# Delete the lab branch on the server (local clone stays; remove the folder if you like).
git -C "$env:WORK/ado" push origin --delete $env:BRANCH
```

**Ubuntu (bash)**
```bash
# Delete the pipeline definition (its run history goes with it).
az pipelines delete --id "$PIPE_ID" --yes
# Delete the service connection, then the federated credential that trusted it.
az devops service-endpoint delete --id "$SC_ID" --yes; az identity federated-credential delete --name "fic-$SC" --identity-name "$UAMI" --resource-group "$RG" --yes
# Delete the lab branch on the server (local clone stays; remove the folder if you like).
git -C "$WORK/ado" push origin --delete "$BRANCH"
```

#### Low-cost notes (Lab A)
- Each run takes about 4–6 minutes of the free hosted job, and the telemetry is a few hundred rows.
- The gate filters on `cloud_RoleInstance`, so concurrent runs never pollute each other's numbers. The same trick works for canary vs stable deployments.

---

### Lab B: GitHub: OIDC trace gate with Log Analytics KQL, plus a Copilot cloud agent task and its session logs (35 min, ₹0 + a few Copilot AI credits)

#### Lab B prerequisites

**Accounts and plans**

| Item | Needed for |
|---|---|
| GitHub account `vijayraavi` with **Copilot Pro** (Copilot cloud agent is included; usage consumes AI credits from your 1,500 credits per month) | Copilot cloud agent task ([individual billing](https://docs.github.com/en/copilot/concepts/billing-and-usage/individuals/billing)) |
| GitHub Free is enough for a **public** repo, environments and standard hosted runners | Workflow + environment ([Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions), [manage environments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)) |
| Lab 0 finished in this terminal (`CLIENT_ID`, `TENANT_ID`, `SUB_ID`, `LAW_CUSTOMER_ID`, app files) | Identity, workspace, app |

**Tools and minimum versions**

| Tool | Minimum | Why |
|---|---|---|
| GitHub CLI | **2.80.0** (`gh agent-task` is preview and needs 2.80.0+; 2.103.0 was verified for this lesson) | `gh repo`, `gh api`, `gh variable`, `gh workflow`, `gh agent-task` ([cloud agent from CLI](https://docs.github.com/en/copilot/how-tos/use-copilot-agents/cloud-agent/use-cloud-agent-from-cli), [GitHub CLI releases](https://github.com/cli/cli/releases)) |
| Git | 2.40+ | Push |
| Azure CLI | 2.75.0+ | Federated credential |

**Required roles and permissions**

| Where | Role | Why |
|---|---|---|
| GitHub | Owner of the new repo (you) | Environments, variables, OIDC subject |
| Azure | Contributor on `rg-az401-day16` (you already have it) | Add a federated credential to `id-az401-d16` |
| `gh` token scopes | `repo`, `workflow` (default login) | Push workflows, set variables |

**Sign-in and defaults**
- Run `gh auth login` (HTTPS) and confirm with `gh auth status`.
- Use the same Azure terminal as Lab 0.

**Environment variables (Lab B)**

| PowerShell / bash | Value |
|---|---|
| `$env:GH_REPO` / `GH_REPO` | `vijayraavi/az401-day16-tracing` |
| `$env:GH_ENV` / `GH_ENV` | `day16-observe` |
| Set by the steps | `PREFIX`, `PR` |

**Earlier labs this depends on:** Lab 0, and the OIDC pattern from Days 12 and 15.

**Verify prerequisites**

**PowerShell**
```powershell
# Lab B variables.
$env:GH_REPO = "vijayraavi/az401-day16-tracing"; $env:GH_ENV = "day16-observe"
# gh 2.80.0+ (needed for agent-task) and the signed-in account.
gh --version; gh auth status
# agent-task is available (first help line: "Working with agent tasks in the GitHub CLI is in preview and").
gh agent-task --help | Select-Object -First 1
# The repo name is free (expect: an error "Could not resolve to a Repository").
gh repo view $env:GH_REPO --json name
# Lab 0 values are present.
"CLIENT_ID=$env:CLIENT_ID  LAW_CUSTOMER_ID=$env:LAW_CUSTOMER_ID"
```

**Ubuntu (bash)**
```bash
# Lab B variables.
export GH_REPO=vijayraavi/az401-day16-tracing GH_ENV=day16-observe
# gh 2.80.0+ (needed for agent-task) and the signed-in account.
gh --version; gh auth status
# agent-task is available (first help line: "Working with agent tasks in the GitHub CLI is in preview and").
gh agent-task --help | head -1
# The repo name is free (expect: an error "Could not resolve to a Repository").
gh repo view "$GH_REPO" --json name
# Lab 0 values are present.
echo "CLIENT_ID=$CLIENT_ID  LAW_CUSTOMER_ID=$LAW_CUSTOMER_ID"
```

**Expected result:** gh 2.80.0 or later, logged in as `vijayraavi`, the agent-task preview help line, a *Could not resolve* error, and both values.

---

#### Step B1: Create the public repo with the app (3 min)

**Goal:** `vijayraavi/az401-day16-tracing` with `app/app.py`, `app/requirements.txt` and a README.
**Why:** a public repo gives free standard runners. The app is the same one used in Lab 0 ([gh repo create](https://cli.github.com/manual/gh_repo_create)).

**PowerShell**
```powershell
# Create the public repo with a README and clone it into the work folder.
Set-Location $env:WORK; gh repo create $env:GH_REPO --public --add-readme --description "AZ-401 Day 16: OpenTelemetry trace gate and Copilot agent logs" --clone; Set-Location az401-day16-tracing
# Copy the app (without its virtual environment), commit and push.
New-Item -ItemType Directory -Force app | Out-Null; Copy-Item "$env:WORK/app/app.py", "$env:WORK/app/requirements.txt" app/; git add app; git commit -m "Add two-role OpenTelemetry demo app"; git push
```

**Ubuntu (bash)**
```bash
# Create the public repo with a README and clone it into the work folder.
cd "$WORK" && gh repo create "$GH_REPO" --public --add-readme --description "AZ-401 Day 16: OpenTelemetry trace gate and Copilot agent logs" --clone && cd az401-day16-tracing
# Copy the app (without its virtual environment), commit and push.
mkdir -p app && cp "$WORK/app/app.py" "$WORK/app/requirements.txt" app/ && git add app && git commit -m "Add two-role OpenTelemetry demo app" && git push
```

**Expected result:** `https://github.com/vijayraavi/az401-day16-tracing` shows `app/` and `README.md`.
**Common errors:** `name already exists on this account`: pick another name and update `GH_REPO`.

#### Step B2: Environment, variables and the OIDC federated credential (5 min)

**Goal:**
- Environment `day16-observe`, deployable from `main` only.
- Five environment variables (IDs only, no secrets).
- A federated credential on `id-az401-d16` for the repo's **immutable** OIDC subject.

**Why:** the workflow signs in with **OIDC**, so no secret exists. Binding the subject to an **environment** limits which jobs can get a token ([OIDC in Azure](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-azure), [OIDC reference](https://docs.github.com/en/actions/reference/security/oidc)).

**PowerShell**
```powershell
# Environment with a custom deployment-branch policy, then allow only main.
gh api -X PUT "repos/$env:GH_REPO/environments/$env:GH_ENV" -F "deployment_branch_policy[protected_branches]=false" -F "deployment_branch_policy[custom_branch_policies]=true" --jq '{name, deployment_branch_policy}'; gh api -X POST "repos/$env:GH_REPO/environments/$env:GH_ENV/deployment-branch-policies" -f name=main -f type=branch --jq '{name, type}'
# Environment variables: sign-in IDs, the Application Insights name/RG and the workspace GUID (not secrets).
gh variable set AZURE_CLIENT_ID --env $env:GH_ENV --body $env:CLIENT_ID --repo $env:GH_REPO; gh variable set AZURE_TENANT_ID --env $env:GH_ENV --body $env:TENANT_ID --repo $env:GH_REPO; gh variable set AZURE_SUBSCRIPTION_ID --env $env:GH_ENV --body $env:SUB_ID --repo $env:GH_REPO
# Two more variables for the workflow: the workspace GUID for KQL and the Application Insights name.
gh variable set LAW_CUSTOMER_ID --env $env:GH_ENV --body $env:LAW_CUSTOMER_ID --repo $env:GH_REPO; gh variable set APPI --env $env:GH_ENV --body $env:APPI --repo $env:GH_REPO
# Read the repo's immutable subject prefix and build the environment subject.
$env:PREFIX = gh api "repos/$env:GH_REPO/actions/oidc/customization/sub" --jq .sub_claim_prefix; $subject = "$($env:PREFIX):environment:$($env:GH_ENV)"; $subject
# Federated credential on the Day 16 identity for that exact subject.
az identity federated-credential create --name fic-gh-day16 --identity-name $env:UAMI --resource-group $env:RG --issuer https://token.actions.githubusercontent.com --subject $subject --audiences api://AzureADTokenExchange --query "{name:name, subject:subject}" -o table
```

**Ubuntu (bash)**
```bash
# Environment with a custom deployment-branch policy, then allow only main.
gh api -X PUT "repos/$GH_REPO/environments/$GH_ENV" -F "deployment_branch_policy[protected_branches]=false" -F "deployment_branch_policy[custom_branch_policies]=true" --jq '{name, deployment_branch_policy}'; gh api -X POST "repos/$GH_REPO/environments/$GH_ENV/deployment-branch-policies" -f name=main -f type=branch --jq '{name, type}'
# Environment variables: sign-in IDs, the Application Insights name/RG and the workspace GUID (not secrets).
gh variable set AZURE_CLIENT_ID --env "$GH_ENV" --body "$CLIENT_ID" --repo "$GH_REPO"; gh variable set AZURE_TENANT_ID --env "$GH_ENV" --body "$TENANT_ID" --repo "$GH_REPO"; gh variable set AZURE_SUBSCRIPTION_ID --env "$GH_ENV" --body "$SUB_ID" --repo "$GH_REPO"
# Two more variables for the workflow: the workspace GUID for KQL and the Application Insights name.
gh variable set LAW_CUSTOMER_ID --env "$GH_ENV" --body "$LAW_CUSTOMER_ID" --repo "$GH_REPO"; gh variable set APPI --env "$GH_ENV" --body "$APPI" --repo "$GH_REPO"
# Read the repo's immutable subject prefix and build the environment subject.
export PREFIX=$(gh api "repos/$GH_REPO/actions/oidc/customization/sub" --jq .sub_claim_prefix); SUBJECT="$PREFIX:environment:$GH_ENV"; echo "$SUBJECT"
# Federated credential on the Day 16 identity for that exact subject.
az identity federated-credential create --name fic-gh-day16 --identity-name "$UAMI" --resource-group "$RG" --issuer https://token.actions.githubusercontent.com --subject "$SUBJECT" --audiences api://AzureADTokenExchange --query "{name:name, subject:subject}" -o table
```

**Expected result:** the environment JSON, `main branch`, five ✓ lines, and a subject such as `repo:vijayraavi/az401-day16-tracing:environment:day16-observe`. Your prefix may include immutable IDs, which is why it's read from the API.
**Portal path:** **GitHub → repo → Settings → Environments → day16-observe**. **Azure → Managed Identities → id-az401-d16 → Federated credentials**.
**Common errors:** `AADSTS700213` later in the workflow means the subject doesn't match; compare it with the `sub` printed in the azure/login debug log.

#### Step B3: Add the trace-gate workflow and a PR CI check, then run the gate twice (10 min incl. runs)

**Goal:**
- `.github/workflows/trace-gate.yml` runs the app on the runner and gates on **`AppRequests`** in Log Analytics (workspace schema).
- `.github/workflows/ci.yml` is a tiny, Azure-free PR check used in Step B4.

**Why:** the same gate as Lab A, but through **`az monitor log-analytics query`** and workspace column names (`AppRoleInstance`, `Success`, `DurationMs`). The workflow uses `permissions: id-token: write` + `azure/login@v3` ([azure/login](https://github.com/Azure/login), [az monitor log-analytics query](https://learn.microsoft.com/en-us/cli/azure/monitor/log-analytics?view=azure-cli-latest#az-monitor-log-analytics-query)). Action versions current on 9 Dec 2026: `actions/checkout@v7`, `actions/setup-python@v7`, `azure/login@v3` ([checkout releases](https://github.com/actions/checkout/releases), [setup-python releases](https://github.com/actions/setup-python/releases), [azure/login releases](https://github.com/Azure/login/releases)).

**PowerShell**
```powershell
# Create the workflows folder and open both files in VS Code; paste the YAML below and save.
New-Item -ItemType Directory -Force .github/workflows | Out-Null; code .github/workflows/trace-gate.yml .github/workflows/ci.yml
```

**Ubuntu (bash)**
```bash
# Create the workflows folder and open both files in VS Code; paste the YAML below and save.
mkdir -p .github/workflows && code .github/workflows/trace-gate.yml .github/workflows/ci.yml
```

`.github/workflows/trace-gate.yml`:
```yaml
# Day 16: run the instrumented app, then gate on Log Analytics (AppRequests) with KQL. OIDC sign-in, no secrets.
name: Trace gate

# Runs on pushes to main that touch the app or this file, and manually (with an optional failure injection).
on:
  push:
    branches: [main]
    paths: ['app/**', '.github/workflows/trace-gate.yml']
  workflow_dispatch:
    inputs:
      fail:
        description: Inject failures (breaks the quality gate)
        type: boolean
        default: false

# Least privilege by default; the job adds id-token for OIDC.
permissions:
  contents: read

# One job on a free hosted runner.
jobs:
  trace-gate:
    runs-on: ubuntu-latest
    # The environment's variables and the federated credential subject (environment:day16-observe).
    environment: day16-observe
    permissions:
      id-token: write
      contents: read
    # RUN_TAG becomes the cloud role instance (AppRoleInstance), so the gate only counts this run.
    env:
      RUN_TAG: gh-${{ github.run_id }}-${{ github.run_attempt }}
      INJECT_FAIL: ${{ inputs.fail || false }}
      MIN_REQUESTS: 80
      MAX_FAILURE_PCT: 5
      MAX_P95_MS: 1500
    steps:
      # Check out the repo (app/).
      - uses: actions/checkout@v7

      # Python 3.12 for microsoft-opentelemetry (3.10+).
      - uses: actions/setup-python@v7
        with:
          python-version: '3.12'

      # Install the pinned app dependencies.
      - name: Install app dependencies
        run: python -m pip install -q -r app/requirements.txt

      # OIDC sign-in to Azure with the user-assigned identity (Monitoring Reader on rg-az401-day16).
      - uses: azure/login@v3
        with:
          client-id: ${{ vars.AZURE_CLIENT_ID }}
          tenant-id: ${{ vars.AZURE_TENANT_ID }}
          subscription-id: ${{ vars.AZURE_SUBSCRIPTION_ID }}

      # Read the connection string at runtime, run both roles, generate traffic, stop gracefully.
      - name: Run instrumented app and generate traffic
        run: |
          set -euo pipefail
          az extension add --name application-insights --only-show-errors
          CS=$(az monitor app-insights component show --app "${{ vars.APPI }}" -g rg-az401-day16 --query connectionString -o tsv)
          export APPLICATIONINSIGHTS_CONNECTION_STRING="$CS"
          export OTEL_RESOURCE_ATTRIBUTES="service.instance.id=$RUN_TAG"
          OTEL_SERVICE_NAME=inventory PORT=8001 python app/app.py & INV=$!
          OTEL_SERVICE_NAME=frontend PORT=8000 python app/app.py & FE=$!
          sleep 8
          for _ in $(seq 1 40); do curl -s -o /dev/null http://127.0.0.1:8000/checkout; done
          if [ "$INJECT_FAIL" = "true" ]; then
            for _ in $(seq 1 10); do curl -s -o /dev/null http://127.0.0.1:8000/fail; done
          fi
          sleep 75
          kill -TERM "$FE" "$INV"
          wait || true

      # KQL quality gate on the workspace schema; writes a job summary.
      - name: KQL quality gate (failure rate and p95)
        env:
          LAW_CUSTOMER_ID: ${{ vars.LAW_CUSTOMER_ID }}
        run: |
          set -euo pipefail
          az extension add --name log-analytics --only-show-errors
          Q="AppRequests | where TimeGenerated > ago(2h) and AppRoleInstance == '$RUN_TAG' | summarize Total = count(), Failed = countif(Success == false), P95 = round(percentile(DurationMs, 95), 0)"
          MIN=$MIN_REQUESTS; if [ "$INJECT_FAIL" = "true" ]; then MIN=$((MIN_REQUESTS + 10)); fi
          TOTAL=0; FAILED=0; P95=0
          for i in $(seq 1 16); do
            read -r TOTAL FAILED P95 <<< "$(az monitor log-analytics query --workspace "$LAW_CUSTOMER_ID" --analytics-query "$Q" -o json | jq -r '.[0] | "\(.Total) \(.Failed) \(.P95)"')"
            echo "attempt $i: total=$TOTAL failed=$FAILED p95_ms=$P95"
            if [ "${TOTAL:-0}" -ge "$MIN" ]; then break; fi
            sleep 30
          done
          if [ "${TOTAL:-0}" -lt "$MIN" ]; then echo "::error::Telemetry for $RUN_TAG did not arrive in time"; exit 1; fi
          RATE=$(awk -v f="$FAILED" -v t="$TOTAL" 'BEGIN { printf "%.2f", 100 * f / t }')
          printf '| Run tag | Requests | Failed | Failure rate %% | p95 ms |\n|---|---|---|---|---|\n| %s | %s | %s | %s | %s |\n' "$RUN_TAG" "$TOTAL" "$FAILED" "$RATE" "$P95" >> "$GITHUB_STEP_SUMMARY"
          if awk -v r="$RATE" -v m="$MAX_FAILURE_PCT" -v p="$P95" -v mp="$MAX_P95_MS" 'BEGIN { exit !(r > m || p > mp) }'; then
            echo "::error::Quality gate failed: failure rate $RATE % or p95 $P95 ms over the limit"
            exit 1
          fi
          echo "Quality gate passed"
```

`.github/workflows/ci.yml`:
```yaml
# Tiny PR check (no Azure): byte-compile the app. Used to see "Approve and run workflows" on Copilot's PR.
name: CI

# Runs on pull requests to main.
on:
  pull_request:
    branches: [main]

# Read-only token; this job needs no Azure access and no OIDC.
permissions:
  contents: read

# One job on a free hosted runner.
jobs:
  compile:
    runs-on: ubuntu-latest
    steps:
      # Check out the PR head.
      - uses: actions/checkout@v7
      # Python 3.12.
      - uses: actions/setup-python@v7
        with:
          python-version: '3.12'
      # Syntax check only; fails on a Python syntax error.
      - name: Byte-compile app
        run: python -m py_compile app/app.py
```

**PowerShell**
```powershell
# Commit and push both workflows (the push to main starts "Trace gate" automatically).
git add .github; git commit -m "Add KQL trace gate and CI workflows"; git push
# Start a second run with failures injected.
gh workflow run trace-gate.yml --repo $env:GH_REPO -f fail=true
# After ~6 minutes, list the runs: expect one success and one failure.
gh run list --repo $env:GH_REPO --workflow trace-gate.yml --limit 5
```

**Ubuntu (bash)**
```bash
# Commit and push both workflows (the push to main starts "Trace gate" automatically).
git add .github && git commit -m "Add KQL trace gate and CI workflows" && git push
# Start a second run with failures injected.
gh workflow run trace-gate.yml --repo "$GH_REPO" -f fail=true
# After ~6 minutes, list the runs: expect one success and one failure.
gh run list --repo "$GH_REPO" --workflow trace-gate.yml --limit 5
```

**Expected result:**
- The push run is ✓, and its job summary shows `gh-<id>-1 | 80 | 0 | 0.00 | …`.
- The `fail=true` run is ✗, with `failure_rate_pct` 11.11 and the `::error::` annotation.

**Portal path:** **Actions → Trace gate → run → Summary**. **Azure → Log Analytics workspaces → law-az401-d16 → Logs** → `AppRequests | where AppRoleInstance startswith "gh-"`.
**Common errors:**
- `No subscriptions found` / `AADSTS700213` in azure/login: the federated subject doesn't match (see Step B2).
- The gate returns `None` for P95: no rows yet. The loop keeps waiting.

#### Step B4: Give a task to the Copilot cloud agent and follow its session log (10 min)

**Goal:** a Copilot cloud agent session that adds a `/health` route. You follow its **session log** live, then find the session from the CLI, the **Agents** tab and the commits.
**Why:** *Configure and collection and management GitHub Copilot agent logs*:
- Session logs show the agent's reasoning, tool calls and commands.
- `gh agent-task view --log` prints them, and `--follow` streams them.
- Each agent commit links back to its session log ([cloud agent from CLI](https://docs.github.com/en/copilot/how-tos/use-copilot-agents/cloud-agent/use-cloud-agent-from-cli), [manage and track agents](https://docs.github.com/en/copilot/how-tos/copilot-on-github/use-copilot-agents/manage-and-track-agents)).

Create `task-health.md` in the repo folder (not committed) with this text:
```text
In app/app.py add a GET /health route that returns JSON {"status": "ok"} with HTTP 200.
Keep the use_microsoft_opentelemetry(...) call before the Flask and requests imports.
Do not change any other route. Add one line about /health to README.md.
```

**PowerShell**
```powershell
# Start the cloud agent task from the file and stream the session log until it finishes (Ctrl+C stops following, not the agent).
gh agent-task create -F task-health.md --repo $env:GH_REPO --follow
# List your most recent agent tasks (across your repos, newest first): state, PR number and URL.
gh agent-task list --limit 5 --json name,state,pullRequestNumber,pullRequestUrl,createdAt
# Keep the PR number of the newest task (this one), then print that session's full log again.
$env:PR = gh agent-task list --limit 1 --json pullRequestNumber --jq '.[0].pullRequestNumber'; gh agent-task view $env:PR --repo $env:GH_REPO --log
```

**Ubuntu (bash)**
```bash
# Start the cloud agent task from the file and stream the session log until it finishes (Ctrl+C stops following, not the agent).
gh agent-task create -F task-health.md --repo "$GH_REPO" --follow
# List your most recent agent tasks (across your repos, newest first): state, PR number and URL.
gh agent-task list --limit 5 --json name,state,pullRequestNumber,pullRequestUrl,createdAt
# Keep the PR number of the newest task (this one), then print that session's full log again.
export PR=$(gh agent-task list --limit 1 --json pullRequestNumber --jq '.[0].pullRequestNumber'); gh agent-task view "$PR" --repo "$GH_REPO" --log
```

**Expected result:**
- The session log streams: reading `app/app.py`, editing, running checks, then committing.
- `list` shows the task with a draft PR such as `[WIP] Add /health route`.
- `view --log` prints the same log again.

**Portal path:**
- **Repo → Agents tab** → the session, which shows the log, token usage and length ([Agents tab](https://github.blog/changelog/2026-01-26-introducing-the-agents-tab-in-your-repository/)).
- **github.com/copilot** → the agents panel.

**Common errors:**
- `agent-task` unknown: gh is older than 2.80.0.
- The task can't start: Copilot cloud agent isn't enabled for your account or repo, or you're out of AI credits ([troubleshoot cloud agent](https://docs.github.com/en/copilot/how-tos/use-copilot-agents/cloud-agent/troubleshoot-cloud-agent)).

#### Step B5: Audit the agent's work: commits → session, approve workflows, stop/archive, optional hooks (7 min)

**Goal:** prove which session produced which commit, let CI run on the agent's PR, and know how to stop/archive sessions and add **hooks**.
**Why:**
- Cloud agent commits are authored by Copilot, with you as co-author. They're **signed**, and the commit message links to the session logs.
- Workflows don't run on Copilot's pushes until you select **Approve and run workflows**.
- **Hooks** in `.github/hooks/*.json` (on the default branch) run your commands at `sessionStart`, `sessionEnd`, `preToolUse` and other points.
- Sources: [manage and track agents](https://docs.github.com/en/copilot/how-tos/copilot-on-github/use-copilot-agents/manage-and-track-agents), [use cloud agent on GitHub](https://docs.github.com/en/copilot/how-tos/use-copilot-agents/cloud-agent/use-cloud-agent-on-github), [use hooks](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/customize-cloud-agent/use-hooks).

**PowerShell**
```powershell
# Commit messages, authors and signature status of the agent's PR (look for the session-log link and verified = true).
gh api "repos/$env:GH_REPO/pulls/$env:PR/commits" --jq '.[] | {author: .commit.author.name, verified: .commit.verification.verified, message: .commit.message}'
```

**Ubuntu (bash)**
```bash
# Commit messages, authors and signature status of the agent's PR (look for the session-log link and verified = true).
gh api "repos/$GH_REPO/pulls/$PR/commits" --jq '.[] | {author: .commit.author.name, verified: .commit.verification.verified, message: .commit.message}'
```

**Expected result:** `author: "Copilot"`, `verified: true`, and a message with a co-author trailer for you and a link to the session.

Then in the browser:
1. **PR → merge box → Approve and run workflows**. The **CI** check runs and passes.
2. Review the diff. If it's good, **Ready for review → Merge**. The merge touches `app/`, so **Trace gate** runs again on `main` and must still pass.
3. **Agents tab → session → … → Archive session** hides a finished session; cloud agent sessions can't be deleted. **Stop session** on a running session ends its Actions run and keeps pushed commits ([manage and track agents](https://docs.github.com/en/copilot/how-tos/copilot-on-github/use-copilot-agents/manage-and-track-agents), [session data](https://docs.github.com/en/copilot/concepts/security-governance-and-network-settings/session-data)).
4. *(Optional, configure collection with hooks.)* Add `.github/hooks/session-log.json` to `main` with the content below. It's the documented `sessionStart` example plus a matching `sessionEnd`. Then run a second small task with `gh agent-task create`.
   - The log file is written inside the agent's working copy in its sandbox. It reaches your repo only if the agent commits it.
   - For durable collection, make the hook command send the event to your own endpoint or SIEM instead.
   - The docs don't say whether hook runs appear in the session log; check yours.

`.github/hooks/session-log.json`:
```json
{
  "version": 1,
  "hooks": {
    "sessionStart": [
      {
        "type": "command",
        "bash": "mkdir -p logs && echo \"Session started: $(date)\" >> logs/session.log",
        "powershell": "New-Item -ItemType Directory -Force logs | Out-Null; Add-Content -Path logs/session.log -Value \"Session started: $(Get-Date)\"",
        "cwd": ".",
        "timeoutSec": 10
      }
    ],
    "sessionEnd": [
      {
        "type": "command",
        "bash": "mkdir -p logs && echo \"Session ended: $(date)\" >> logs/session.log",
        "powershell": "New-Item -ItemType Directory -Force logs | Out-Null; Add-Content -Path logs/session.log -Value \"Session ended: $(Get-Date)\"",
        "cwd": ".",
        "timeoutSec": 10
      }
    ]
  }
}
```

**Common errors:**
- Hooks don't run: the file isn't on the default branch, `"version": 1` is missing, or the JSON is invalid (check with `jq . .github/hooks/session-log.json`) ([use hooks](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/customize-cloud-agent/use-hooks)).
- You want the enterprise **audit log** (`actor:Copilot`, `agent_session_id`). It needs GitHub Enterprise, which you don't have, so know it for the exam ([agentic audit log events](https://docs.github.com/en/copilot/reference/enterprise-administrators/agentic-audit-log-events)).

#### Verify Lab B

**PowerShell**
```powershell
# Trace gate runs: expect at least one success and one failure.
gh run list --repo $env:GH_REPO --workflow trace-gate.yml --json conclusion,event,createdAt --jq '.[] | [.conclusion, .event, .createdAt] | @tsv'
# Agent task state and its PR.
gh agent-task list --limit 3 --json state,pullRequestState,pullRequestUrl
# GitHub telemetry in the workspace, by run tag.
az monitor log-analytics query --workspace $env:LAW_CUSTOMER_ID --analytics-query "AppRequests | where TimeGenerated > ago(6h) and AppRoleInstance startswith 'gh-' | summarize Total = count(), Failed = countif(Success == false) by AppRoleInstance" -o table
```

**Ubuntu (bash)**
```bash
# Trace gate runs: expect at least one success and one failure.
gh run list --repo "$GH_REPO" --workflow trace-gate.yml --json conclusion,event,createdAt --jq '.[] | [.conclusion, .event, .createdAt] | @tsv'
# Agent task state and its PR.
gh agent-task list --limit 3 --json state,pullRequestState,pullRequestUrl
# GitHub telemetry in the workspace, by run tag.
az monitor log-analytics query --workspace "$LAW_CUSTOMER_ID" --analytics-query "AppRequests | where TimeGenerated > ago(6h) and AppRoleInstance startswith 'gh-' | summarize Total = count(), Failed = countif(Success == false) by AppRoleInstance" -o table
```

**Expected result:** `success push`, `failure workflow_dispatch` (plus another success after the merge); the task `completed` with PR `MERGED` (or `OPEN`); `gh-…` rows with `80 0` and `90 10`.

#### Cleanup Lab B (documentation only: you run it when you're done)

**PowerShell**
```powershell
# Remove the GitHub federated credential from the identity.
az identity federated-credential delete --name fic-gh-day16 --identity-name $env:UAMI --resource-group $env:RG --yes
# Allow gh to delete repos (one-time scope refresh), then delete the lab repo (environment, variables, runs and agent PRs go with it).
gh auth refresh -s delete_repo; gh repo delete $env:GH_REPO --yes
```

**Ubuntu (bash)**
```bash
# Remove the GitHub federated credential from the identity.
az identity federated-credential delete --name fic-gh-day16 --identity-name "$UAMI" --resource-group "$RG" --yes
# Allow gh to delete repos (one-time scope refresh), then delete the lab repo (environment, variables, runs and agent PRs go with it).
gh auth refresh -s delete_repo; gh repo delete "$GH_REPO" --yes
```

#### Low-cost notes (Lab B)
- Standard hosted runners are free for public repos.
- The agent task uses Copilot **AI credits**: one small task is a small share of your 1,500 credits per month. Sandbox compute comes from your included Actions entitlement ([individual billing](https://docs.github.com/en/copilot/concepts/billing-and-usage/individuals/billing), [changelog](https://github.blog/changelog/2026-10-28-work-from-anywhere-with-a-new-connected-copilot-cloud-experience/)).
- Check usage at **github.com → Settings → Billing and licensing**.

---

### Lab C: KQL drills and natural-language queries on your own telemetry, plus CPU/memory/disk/network (35 min, ₹0; optional VM ≈ ₹1 per hour)

#### Lab C prerequisites

**Accounts and plans**

| Item | Needed for |
|---|---|
| Lab 0 telemetry (plus Labs A/B runs for more data) | Every drill |
| **Azure Copilot** access in the portal. Some tenants don't have it by default; a Global Administrator can enable it, and Copilot only sees resources you can access ([manage access](https://learn.microsoft.com/en-us/azure/copilot/manage-access)) | Natural-language → KQL (free) |
| *(Optional)* Observability Agent availability for your resource region. The documented regions don't list Central India, so the button may be missing for `appi-az401-d16` | Observability Agent chat (billed in AAC) |

**Tools and minimum versions:** Azure CLI 2.75.0+ with the `application-insights` and `log-analytics` extensions (Lab 0 verify block). Optional VM step: an SSH key isn't needed, because `--generate-ssh-keys` creates one and you never log in.

**Required roles and permissions**

| Where | Role | Why |
|---|---|---|
| `rg-az401-day16` | **Monitoring Reader** or **Log Analytics Reader** at least (you're Owner/Contributor) | Run queries ([Monitoring Reader](https://learn.microsoft.com/en-us/azure/role-based-access-control/built-in-roles/monitor#monitoring-reader)) |
| Optional VM | **Virtual Machine Contributor** or Contributor on the RG | Create, run-command and delete the VM |

**Sign-in and defaults:** same terminal as Lab 0.

**Environment variables (Lab C):** `$env:VM` / `VM` = `vm-az401-d16` (optional step). `VM_ID` is set by the step. All Lab 0 variables are reused.

**Earlier labs this depends on:** Lab 0 (Labs A and B add more data, with `ado-*` and `gh-*` instances).

**Verify prerequisites**

**PowerShell**
```powershell
# Telemetry exists: requests, dependencies and exceptions in the last 24 h (expect three non-zero counts).
az monitor app-insights query --apps $env:APPI -g $env:RG --offset 24h --analytics-query "union requests, dependencies, exceptions | summarize count() by itemType" --query "tables[0].rows" -o tsv
# Folder for the saved KQL files.
New-Item -ItemType Directory -Force "$env:WORK/kql" | Out-Null
```

**Ubuntu (bash)**
```bash
# Telemetry exists: requests, dependencies and exceptions in the last 24 h (expect three non-zero counts).
az monitor app-insights query --apps "$APPI" -g "$RG" --offset 24h --analytics-query "union requests, dependencies, exceptions | summarize count() by itemType" --query "tables[0].rows" -o tsv
# Folder for the saved KQL files.
mkdir -p "$WORK/kql"
```

**Expected result:** `request …`, `dependency …`, `exception …` rows.

**How to run each drill:**
- **Portal:** paste the KQL into **Application Insights → appi-az401-d16 → Monitoring → Logs** (classic names: `requests`, `operation_Id`). For workspace names (`AppRequests`, `OperationId`), use **Log Analytics workspaces → law-az401-d16 → Logs**. Switch the editor to **KQL mode** if it opens in Simple mode ([simple mode](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/log-analytics-simple-mode)).
- **CLI:** save the query as `$WORK/kql/<name>.kql` and run the matching command below. A leading `@` makes the Azure CLI read an argument from a file ([Azure CLI tips](https://learn.microsoft.com/en-us/cli/azure/use-azure-cli-successfully-troubleshooting?view=azure-cli-latest)).

**PowerShell**
```powershell
# Run a saved classic-schema query (C1, C2) against Application Insights for the last 24 h.
az monitor app-insights query --apps $env:APPI -g $env:RG --offset 24h --analytics-query "@$env:WORK/kql/c1.kql" --query "tables[0].rows" -o tsv
# Run a saved workspace-schema query (C3-C5) against Log Analytics.
az monitor log-analytics query --workspace $env:LAW_CUSTOMER_ID --analytics-query "@$env:WORK/kql/c3.kql" -o table
```

**Ubuntu (bash)**
```bash
# Run a saved classic-schema query (C1, C2) against Application Insights for the last 24 h.
az monitor app-insights query --apps "$APPI" -g "$RG" --offset 24h --analytics-query "@$WORK/kql/c1.kql" --query "tables[0].rows" -o tsv
# Run a saved workspace-schema query (C3-C5) against Log Analytics.
az monitor log-analytics query --workspace "$LAW_CUSTOMER_ID" --analytics-query "@$WORK/kql/c3.kql" -o table
```

All KQL below was syntax-checked against the public Azure Monitor demo workspace/app on 9 Dec 2026. The VM-insights query was checked with a `datatable` stand-in.

---

#### Step C1: Follow one distributed trace by `operation_Id` (5 min)

**Goal:** every telemetry item of the latest `/checkout`, in time order, with ids and parent ids.
**Why:** *Analyze distributed tracing by using Azure Monitor Application Insights*: all items in one operation share `operation_Id`, and `operation_ParentId` points to the parent span ([telemetry correlation](https://learn.microsoft.com/en-us/previous-versions/azure/azure-monitor/app/classic-api)).

`c1.kql` (Application Insights, classic names):
```kql
// Latest checkout's operation_Id, then every item that shares it (request -> dependency -> downstream request -> log).
let op = toscalar(requests | where timestamp > ago(24h) and name has "checkout" | top 1 by timestamp desc | project operation_Id);
union requests, dependencies, exceptions, traces
| where timestamp > ago(24h) and operation_Id == op
| project timestamp, itemType, cloud_RoleName, name, id, operation_ParentId, duration, success
| order by timestamp asc
```

**Expected result:** four rows, all sharing one `operation_Id`:
1. `request frontend GET /checkout`, with `operation_ParentId` empty (root) or the trace's root id.
2. `dependency frontend GET` whose `operation_ParentId` = the request's `id`.
3. `request inventory GET /stock` whose `operation_ParentId` = the dependency's `id`.
4. `trace frontend "checkout completed, stock=…"`.

**Portal path:** **Transaction search** → paste the `operation_Id` → **End-to-end transaction details**.
**Common errors:** zero rows because the run is older than 24 h; widen `ago(...)` and `--offset`.

#### Step C2: Who calls whom (the Application map as a query) (4 min)

**Goal:** caller → callee pairs with call counts and p95, built from a dependency ↔ request **join**.
**Why:** an Application map edge is exactly *dependency.id = downstream request.operation_ParentId* within one `operation_Id` ([app map](https://learn.microsoft.com/en-us/azure/azure-monitor/app/app-map), [join](https://learn.microsoft.com/en-us/kusto/query/join-operator?view=microsoft-fabric)).

`c2.kql` (Application Insights, classic names):
```kql
// Outgoing HTTP dependencies joined to the request they caused: one row per caller -> callee edge.
dependencies
| where timestamp > ago(24h) and type =~ "HTTP"
| project operation_Id, depId = id, caller = cloud_RoleName, target, depDuration = duration
| join kind=inner (
    requests
    | where timestamp > ago(24h)
    | project operation_Id, operation_ParentId, callee = cloud_RoleName, reqName = name, reqDuration = duration, resultCode
  ) on operation_Id, $left.depId == $right.operation_ParentId
| summarize calls = count(), p95_ms = percentile(depDuration, 95) by caller, callee, reqName
```

**Expected result:** `frontend → inventory  GET /stock  calls = 30+ (more with Labs A/B)  p95_ms ≈ 380–420`.
**Common errors:** zero rows if the dependency type differs; drop the `type` filter to check.

#### Step C3: Application performance: p95, failure rate and the failing operation (6 min)

**Goal:** per-role request count, failures, p50/p95 and failure rate, plus the top failing operation and its exception type.
**Why:** *Analyze application performance by using telemetry and instrumentation data* ([percentiles](https://learn.microsoft.com/en-us/kusto/query/percentiles-aggregation-function?view=microsoft-fabric), [AppRequests](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/tables/apprequests)).

`c3.kql` (Log Analytics, workspace names):
```kql
// Golden signals per role: traffic, errors, latency percentiles and failure rate.
AppRequests
| where TimeGenerated > ago(1d)
| summarize Requests = count(), Failed = countif(Success == false), P50 = percentile(DurationMs, 50), P95 = percentile(DurationMs, 95) by AppRoleName
| extend FailureRatePct = round(100.0 * Failed / Requests, 2)
| order by FailureRatePct desc
```

`c3b.kql` (Log Analytics, workspace names):
```kql
// Failed requests joined to their exceptions on OperationId: which operation fails and why.
AppRequests
| where TimeGenerated > ago(1d) and Success == false
| join kind=leftouter (AppExceptions | where TimeGenerated > ago(1d) | project OperationId, ExceptionType, OuterMessage) on OperationId
| summarize Failures = count() by Name, ResultCode, ExceptionType
| top 10 by Failures
```

**Expected result:** `frontend` with the non-zero failure rate. `GET /fail  500  RuntimeError` is the top failure.

#### Step C4: Is this spike unusual? `make-series` + anomaly detection (5 min)

**Goal:** a 5-minute request series per role, with points flagged as anomalies.
**Why:** `make-series` creates a regular time series (filling gaps with `default = 0`), and `series_decompose_anomalies()` returns anomaly flags (+1/−1), scores and a baseline ([make-series](https://learn.microsoft.com/en-us/kusto/query/make-series-operator?view=microsoft-fabric), [series_decompose_anomalies](https://learn.microsoft.com/en-us/kusto/query/series-decompose-anomalies-function?view=microsoft-fabric)).

`c4.kql` (Log Analytics, workspace names):
```kql
// 5-minute request counts per role for 2 h, then anomaly flags (threshold 1.5); only anomalous points are kept.
AppRequests
| where TimeGenerated > ago(2h)
| make-series Requests = count() default = 0 on TimeGenerated from ago(2h) to now() step 5m by AppRoleName
| extend (Anomalies, Score, Baseline) = series_decompose_anomalies(Requests, 1.5)
| mv-expand TimeGenerated to typeof(datetime), Requests to typeof(long), Anomalies to typeof(int), Score to typeof(double)
| where Anomalies != 0
| project TimeGenerated, AppRoleName, Requests, Anomalies, Score = round(Score, 2)
```

**Expected result:** your test bursts (Lab 0, A, B) show up as `Anomalies = 1` points against a near-zero baseline. In the portal, remove the last three lines and add `| render timechart` to see the series.

#### Step C5: CPU, memory and I/O of the app process (performance counters) (4 min)

**Goal:** average and max of the counters the distro sends, per role.
**Why:** *Analyze infrastructure performance indicators, including CPU, memory, disk, and network* at the **process** level: `% Processor Time`, `Available Bytes`, `Private Bytes` and `IO Data Bytes/sec` ([data model](https://learn.microsoft.com/en-us/azure/azure-monitor/app/data-model-complete)).

`c5.kql` (Log Analytics, workspace names):
```kql
// Process and machine counters exported by the OpenTelemetry distro (about every 60 s while the app ran).
AppPerformanceCounters
| where TimeGenerated > ago(1d)
| summarize Avg = round(avg(Value), 2), Max = round(max(Value), 2), Samples = count() by AppRoleName, Name
| order by AppRoleName asc, Name asc
```

**Expected result:** rows such as `% Processor Time`, `Available Bytes`, `Private Bytes` and `IO Data Bytes/sec` for `frontend` and `inventory`. There are only a few samples, because each process lived for about 90 seconds.
**Common errors:** no rows means the processes were killed before the first 60-second export; let them run longer.

#### Step C6: Natural language: Azure Copilot (free) and the Observability Agent (optional, billed) (6 min)

**Goal:** ask questions in English, get KQL back, and compare it with your drills.
**Why:** *Interrogate logs by using natural language queries or basic KQL queries*. Azure Copilot answers metrics, logs and alerts questions and can generate example KQL at no extra cost. The Observability Agent chats over your telemetry and is billed in AAC ([monitoring info](https://learn.microsoft.com/en-us/azure/copilot/get-monitoring-information), [Observability Agent chat](https://learn.microsoft.com/en-us/azure/azure-monitor/aiops/observability-agent-chat), [Azure Copilot overview](https://learn.microsoft.com/en-us/azure/copilot/overview)).

1. **Azure Copilot (free).** Open **Application Insights → appi-az401-d16**, select **Copilot** in the portal header, and try:
   - *"Write a KQL query for this Application Insights resource that shows the 95th percentile request duration by cloud role name for the last 24 hours."*
   - *"Which operations failed most often in the last 24 hours and with what exception?"*
   - *"Show me the request count trend for the last 2 hours."*

   Compare the generated KQL with C3/C4. Copilot's KQL is a draft, so always read it before you trust the numbers.
2. **Observability Agent chat (optional, a few AAC).** Open **Application Insights → appi-az401-d16 → Logs → Observability Agent** (toolbar) and ask *"Why did requests to the frontend fail in the last 24 hours?"*.
   - The agent explores the logs with **your** permissions and shows the queries it ran.
   - Don't start a **deep investigation** here (it's capped at 500 AAC ≈ ₹465).
   - If the button is missing or disabled, your resource region (Central India) may not be supported. The documented regions are listed in Section 1.2.

**Expected result:** KQL drafts similar to C3/C4. With the Observability Agent, you also get a short summary naming `GET /fail` and `RuntimeError`.
**Portal path:** **Cost Management → Cost analysis** (filter on the meter *Azure Agent Credit*) the next day shows any AAC charges ([billing](https://learn.microsoft.com/en-us/azure/azure-monitor/aiops/observability-agent-billing)).

#### Step C7 (optional, ≈ ₹1 per hour): VM host metrics for CPU, memory, disk and network (12 min)

**Goal:** a tiny Linux VM with **no public IP**, a 4-minute CPU and disk load via **Run Command**, and the four host metrics read with the CLI. Then **delete the VM in the same session**.
**Why:** host (platform) metrics need **no agent**, and `Percentage CPU`, `Available Memory Bytes`, `Disk Write Bytes` and `Network In/Out Total` are collected every minute ([VM metrics](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/supported-metrics/microsoft-compute-virtualmachines-metrics), [az monitor metrics list](https://learn.microsoft.com/en-us/cli/azure/monitor/metrics?view=azure-cli-latest#az-monitor-metrics-list), [az vm run-command invoke](https://learn.microsoft.com/en-us/cli/azure/vm/run-command?view=azure-cli-latest#az-vm-run-command-invoke)).
- Price: Standard_B2ats_v2 Linux ₹0.5714 per hour, and the Standard SSD E4 OS disk ≈ ₹0.34 per hour (retail API, Central India, 9 Dec 2026).
- B-series VMs also expose `CPU Credits Remaining`.

**PowerShell**
```powershell
# Create a 2-vCPU burstable Ubuntu 24.04 VM without public IP or NSG ('""' = "none" for az in PowerShell on Windows; use "" in pwsh on Linux/macOS); NIC and OS disk are deleted with the VM.
$env:VM = "vm-az401-d16"; az vm create -g $env:RG -n $env:VM --location $env:LOC --image Canonical:ubuntu-24_04-lts:server:latest --size Standard_B2ats_v2 --admin-username azureuser --generate-ssh-keys --public-ip-address '""' --nsg '""' --storage-sku StandardSSD_LRS --os-disk-delete-option Delete --nic-delete-option Delete --tags purpose=az401-day16 --query "{name:id, state:powerState, privateIp:privateIpAddress}" -o table
# Keep the VM resource ID for metric queries.
$env:VM_ID = az vm show -g $env:RG -n $env:VM --query id -o tsv
# Load for ~4 minutes: two busy CPU loops plus a 1 GiB direct disk write (Run Command needs no SSH or public IP).
az vm run-command invoke -g $env:RG -n $env:VM --command-id RunShellScript --scripts "timeout 240 sh -c 'while :; do :; done' & timeout 240 sh -c 'while :; do :; done' & dd if=/dev/zero of=/var/tmp/d16.bin bs=1M count=1024 oflag=direct; rm -f /var/tmp/d16.bin; wait; echo load-done" --query "value[0].message" -o tsv
# Read 5-minute averages and maxima for the last hour, one metric at a time.
foreach ($m in "Percentage CPU", "Available Memory Bytes", "Disk Write Bytes", "Network In Total", "CPU Credits Remaining") { "== $m"; az monitor metrics list --resource $env:VM_ID --metrics $m --interval 5m --offset 1h --aggregation Average Maximum --query "value[0].timeseries[0].data[].{time:timeStamp, avg:average, max:maximum}" -o table }
```

**Ubuntu (bash)**
```bash
# Create a 2-vCPU burstable Ubuntu 24.04 VM without public IP or NSG; NIC and OS disk are deleted with the VM.
export VM=vm-az401-d16; az vm create -g "$RG" -n "$VM" --location "$LOC" --image Canonical:ubuntu-24_04-lts:server:latest --size Standard_B2ats_v2 --admin-username azureuser --generate-ssh-keys --public-ip-address "" --nsg "" --storage-sku StandardSSD_LRS --os-disk-delete-option Delete --nic-delete-option Delete --tags purpose=az401-day16 --query "{name:id, state:powerState, privateIp:privateIpAddress}" -o table
# Keep the VM resource ID for metric queries.
export VM_ID=$(az vm show -g "$RG" -n "$VM" --query id -o tsv)
# Load for ~4 minutes: two busy CPU loops plus a 1 GiB direct disk write (Run Command needs no SSH or public IP).
az vm run-command invoke -g "$RG" -n "$VM" --command-id RunShellScript --scripts "timeout 240 sh -c 'while :; do :; done' & timeout 240 sh -c 'while :; do :; done' & dd if=/dev/zero of=/var/tmp/d16.bin bs=1M count=1024 oflag=direct; rm -f /var/tmp/d16.bin; wait; echo load-done" --query "value[0].message" -o tsv
# Read 5-minute averages and maxima for the last hour, one metric at a time.
for m in "Percentage CPU" "Available Memory Bytes" "Disk Write Bytes" "Network In Total" "CPU Credits Remaining"; do echo "== $m"; az monitor metrics list --resource "$VM_ID" --metrics "$m" --interval 5m --offset 1h --aggregation Average Maximum --query "value[0].timeseries[0].data[].{time:timeStamp, avg:average, max:maximum}" -o table; done
```

**Expected result:**
- `load-done` and the `dd` summary (`1073741824 bytes … copied`).
- **Percentage CPU** max near 100 during the load window.
- **Disk Write Bytes** spikes.
- **Available Memory Bytes** roughly steady.
- **Network In Total** low (management traffic only, since this VM has no public IP and you sent no traffic).
- **CPU Credits Remaining** falling during the load.

**Portal path:** **Virtual machines → vm-az401-d16 → Monitoring → Metrics** (pick the same metrics, 1-minute granularity).
**Common errors:**
- `SkuNotAvailable`: list small sizes you can use with `az vm list-skus --location centralindia --size Standard_B2 --resource-type virtualMachines -o table`. Pick another x64 size (Arm sizes such as `Standard_B2pts_v2` need an Arm64 image).
- A public IP was created on Windows PowerShell: the empty value was dropped. Use `'""'` exactly as shown (the `az vm create --help` text for `--nsg`/`--public-ip-address`).
- Metrics are empty for the first 3–5 minutes; re-run the loop.

**VM guest metrics with KQL (reference for the exam; needs VM insights logs-based collection, which this lab doesn't enable):**

`c7.kql` (Log Analytics with VM insights logs-based data):
```kql
// Guest CPU, free memory, disk free space and network throughput per VM, 5-minute buckets (VM insights logs-based).
InsightsMetrics
| where TimeGenerated > ago(1h)
| where Origin == "vm.azm.ms"
| where (Namespace == "Processor" and Name == "UtilizationPercentage")
    or (Namespace == "Memory" and Name == "AvailableMB")
    or (Namespace == "LogicalDisk" and Name == "FreeSpacePercentage")
    or (Namespace == "Network" and Name in ("ReadBytesPerSecond", "WriteBytesPerSecond"))
| extend Metric = strcat(Namespace, "/", Name)
| summarize AvgValue = round(avg(Val), 1), MaxValue = round(max(Val), 1) by Computer, Metric, bin(TimeGenerated, 5m)
| order by Computer asc, Metric asc
```

Source for these names: [VM alert queries](https://learn.microsoft.com/en-us/azure/azure-monitor/vm/monitor-virtual-machine-alerts), [InsightsMetrics queries](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/queries/insightsmetrics). For new setups, Microsoft recommends the **OpenTelemetry guest metrics** in an Azure Monitor workspace (PromQL, default metrics free) ([OTel guest metrics](https://learn.microsoft.com/en-us/azure/azure-monitor/vm/metrics-opentelemetry-guest)).

**Cleanup Step C7 (do it as soon as you've read the metrics; documentation only: you run it):**

**PowerShell**
```powershell
# Delete the VM; its NIC and OS disk go with it (delete options set at creation).
az vm delete -g $env:RG -n $env:VM --yes
# The VNet created by az vm create has no charge, but remove it so the RG is tidy (name ends in VNET).
az network vnet list -g $env:RG --query "[].name" -o tsv | ForEach-Object { az network vnet delete -g $env:RG -n $_ }
```

**Ubuntu (bash)**
```bash
# Delete the VM; its NIC and OS disk go with it (delete options set at creation).
az vm delete -g "$RG" -n "$VM" --yes
# The VNet created by az vm create has no charge, but remove it so the RG is tidy (name ends in VNET).
for v in $(az network vnet list -g "$RG" --query "[].name" -o tsv); do az network vnet delete -g "$RG" -n "$v"; done
```

#### Verify Lab C

**PowerShell**
```powershell
# One-line health check across both schemas: classic requests vs workspace AppRequests should match for the last 24 h.
az monitor app-insights query --apps $env:APPI -g $env:RG --offset 24h --analytics-query "requests | count" --query "tables[0].rows[0][0]" -o tsv; az monitor log-analytics query --workspace $env:LAW_CUSTOMER_ID --analytics-query "AppRequests | where TimeGenerated > ago(24h) | count" --query "[0].Count" -o tsv
# No VM left running (expect empty output if you did C7 and cleaned up).
az vm list -g $env:RG --query "[].name" -o tsv
```

**Ubuntu (bash)**
```bash
# One-line health check across both schemas: classic requests vs workspace AppRequests should match for the last 24 h.
az monitor app-insights query --apps "$APPI" -g "$RG" --offset 24h --analytics-query "requests | count" --query "tables[0].rows[0][0]" -o tsv; az monitor log-analytics query --workspace "$LAW_CUSTOMER_ID" --analytics-query "AppRequests | where TimeGenerated > ago(24h) | count" --query "[0].Count" -o tsv
# No VM left running (expect empty output if you did C7 and cleaned up).
az vm list -g "$RG" --query "[].name" -o tsv
```

**Expected result:** two equal numbers (same data, two schemas) and no VM.

#### Low-cost notes (Lab C)
- KQL queries against Analytics Logs have no per-query charge.
- Azure Copilot is free. Each Observability Agent chat consumes AAC (₹0.9291 each).
- The optional VM costs about ₹1 per hour; delete it the same session.

---

### Lab D: Azure SRE Agent walkthrough: docs-first, with an optional same-day hands-on (25 min docs-only ₹0; hands-on ≈ 45 min, see cost box)

> **Read before you click anything.**
> - An SRE Agent costs money **because it exists**: always-on is 4 AAU per hour (≈ ₹42.37 per hour in Central India). **Only deleting the agent stops it.**
> - The 30-day evaluation waives always-on for customers **new to SRE Agent**, for up to **three agents per account** (deleted agents still count). The trial starts the day you create your first agent. **Active usage is always charged** ([evaluate](https://learn.microsoft.com/en-us/azure/sre-agent/evaluate), [pricing and billing](https://learn.microsoft.com/en-us/azure/sre-agent/pricing-billing)).
> - Active usage examples from the pricing page:
>   - A quick question is ~1.3 AAU (GPT-5.3 Codex) to ~3.8 AAU (Claude Opus 4.6).
>   - An incident investigation is ~11.7 to ~35.3 AAU.
>   - A full remediation is ~30.1 to ~86.5 AAU.
> - At ₹10.5916 per AAU, three questions plus one investigation is roughly **₹165 (GPT-5.3 Codex) to ₹495 (Claude Opus 4.6)**.
> - The **minimum** monthly active-flow allocation you can set is **500 AAU (≈ ₹5,296)**. It's a ceiling, not a charge, but it means your ₹8,000 limit is the real backstop. Watch **Agent consumption** and delete the agent the same day.
>
> **Docs-only path (default, ₹0):** do Step D0, then read Steps D1–D6 without running them. **Hands-on path:** run D1–D6 on one day and finish with **Cleanup Lab D**.

#### Lab D prerequisites

**Accounts and plans**

| Item | Needed for |
|---|---|
| Your MCT subscription, with room under the ₹8,000 limit for ≈ ₹500 of active AAU (plus ≈ ₹42 per hour always-on if you're **not** eligible for the evaluation) | The agent resource ([pricing and billing](https://learn.microsoft.com/en-us/azure/sre-agent/pricing-billing)) |
| Browser access to `sre.azure.com` and `*.azuresre.ai` | Agent portal and chat ([create and set up](https://learn.microsoft.com/en-us/azure/sre-agent/create-and-set-up)) |
| Lab 0 resources (and ideally the Lab B repo, still undeleted) | Telemetry and code for the investigation |

**Tools and minimum versions**

| Tool | Minimum | Why |
|---|---|---|
| Azure CLI | **2.75.0** | Required by the `sre` extension ([CLI quickstart](https://learn.microsoft.com/en-us/azure/sre-agent/get-started-cli)) |
| `sre` extension | latest **preview** (installer verifies the SHA-256) | `az sre agent show/stop/delete`, `az sre managed-resource list`. The CLI doesn't do chat ([CLI quickstart](https://learn.microsoft.com/en-us/azure/sre-agent/get-started-cli), [command reference](https://github.com/microsoft/sre-agent/blob/main/cli/command-reference.md)) |

**Required roles and permissions**

| Where | Role | Why |
|---|---|---|
| `rg-az401-day16` (agent RG and target RG) | **Owner**, or **Contributor + User Access Administrator** | Create the agent, and let the portal assign the agent's roles on the target scope ([create and set up](https://learn.microsoft.com/en-us/azure/sre-agent/create-and-set-up)) |
| Subscription | `Microsoft.App` and `Microsoft.ManagedIdentity` providers **registered** | The agent is a `Microsoft.App/agents` resource. An empty Region list usually means an unregistered provider ([CLI quickstart](https://learn.microsoft.com/en-us/azure/sre-agent/get-started-cli), [supported regions](https://learn.microsoft.com/en-us/azure/sre-agent/supported-regions)) |
| The agent | **SRE Agent Administrator**, assigned to you by the wizard | Approve actions in Review mode ([user roles](https://learn.microsoft.com/en-us/azure/sre-agent/user-roles)) |

**Sign-in and defaults:** the same `az login`. The region is **Central India**, which is in the supported list, and it can't be changed later. If no model provider is offered there, use **East US 2** (₹9.2909 per AAU) ([supported regions](https://learn.microsoft.com/en-us/azure/sre-agent/supported-regions)).

**Environment variables (Lab D):** `$env:SRE` / `SRE` = `sre-az401-d16`. All Lab 0 variables are reused.

**Earlier labs this depends on:** Lab 0 (the `/fail` errors are what the agent investigates). Lab B's repo is optional (code context).

**Verify prerequisites**

**PowerShell**
```powershell
# Agent name; providers must be Registered (register with: az provider register -n <namespace>).
$env:SRE = "sre-az401-d16"; foreach ($ns in "Microsoft.App","Microsoft.ManagedIdentity") { "{0}: {1}" -f $ns, (az provider show -n $ns --query registrationState -o tsv) }
# Azure CLI must be 2.75.0 or later for the sre extension.
az version --query '"azure-cli"' -o tsv
# There must be failed requests to investigate (expect a number > 0).
az monitor app-insights query --apps $env:APPI -g $env:RG --offset 24h --analytics-query "requests | where success == false | count" --query "tables[0].rows[0][0]" -o tsv
```

**Ubuntu (bash)**
```bash
# Agent name; providers must be Registered (register with: az provider register -n <namespace>).
export SRE=sre-az401-d16; for ns in Microsoft.App Microsoft.ManagedIdentity; do echo "$ns: $(az provider show -n $ns --query registrationState -o tsv)"; done
# Azure CLI must be 2.75.0 or later for the sre extension.
az version --query '"azure-cli"' -o tsv
# There must be failed requests to investigate (expect a number > 0).
az monitor app-insights query --apps "$APPI" -g "$RG" --offset 24h --analytics-query "requests | where success == false | count" --query "tables[0].rows[0][0]" -o tsv
```

**Expected result:** two `Registered` lines, a version ≥ 2.75.0, and a failure count > 0.

---

#### Step D0: Docs walkthrough: map the exam skills to the product (15 min, ₹0)

**Goal:** be able to explain each step of the SRE Agent loop in Section 1.3 and its diagram without having deployed one.
**Why:** *Deploy and configure Azure SRE Agent* and *Investigate and resolve issues raised by Azure SRE Agent*.

Read in this order, and for each page write one line in your notes: *what it is, who can do it, what it costs*.
1. [Overview](https://learn.microsoft.com/en-us/azure/sre-agent/overview) → [Evaluate](https://learn.microsoft.com/en-us/azure/sre-agent/evaluate) → [Pricing and billing](https://learn.microsoft.com/en-us/azure/sre-agent/pricing-billing)
2. [Create and set up](https://learn.microsoft.com/en-us/azure/sre-agent/create-and-set-up) → [Permissions](https://learn.microsoft.com/en-us/azure/sre-agent/permissions) → [User roles](https://learn.microsoft.com/en-us/azure/sre-agent/user-roles)
3. [Run modes](https://learn.microsoft.com/en-us/azure/sre-agent/run-modes) → [Execute mitigations](https://learn.microsoft.com/en-us/azure/sre-agent/execute-mitigations)
4. [Azure Monitor alerts](https://learn.microsoft.com/en-us/azure/sre-agent/azure-monitor-alerts) → [Incident response plans](https://learn.microsoft.com/en-us/azure/sre-agent/incident-response-plans) → [Automate incidents](https://learn.microsoft.com/en-us/azure/sre-agent/automate-incidents)
5. [GitHub connector](https://learn.microsoft.com/en-us/azure/sre-agent/github-connector) → [Audit agent actions](https://learn.microsoft.com/en-us/azure/sre-agent/audit-agent-actions) → [Monitor agent usage](https://learn.microsoft.com/en-us/azure/sre-agent/monitor-agent-usage)

**Expected result:** you can answer these:
- Which role approves actions?
- What do response plans default to?
- What stops always-on billing?
- Where are agent actions audited?

The answers are in Section 3.

#### Step D1: Install the `sre` CLI extension (2 min)

**Goal:** the preview `sre` extension installed and its version printed.
**Why:** CLI management of the agent (show, stop, delete, permissions). Chat stays in the portal ([CLI quickstart](https://learn.microsoft.com/en-us/azure/sre-agent/get-started-cli)).

**PowerShell**
```powershell
# Run Microsoft's documented installer for the sre extension (it verifies the wheel's SHA-256), then print the version.
irm https://aka.ms/az-sre-cli-install-ps | iex; az sre version
```

**Ubuntu (bash)**
```bash
# Run Microsoft's documented installer for the sre extension (it verifies the wheel's SHA-256), then print the version.
curl -fsSL https://aka.ms/az-sre-cli-install | bash; az sre version
```

**Expected result:** the extension version, for example `1.0.0b2` or later.
**Common errors:** `az: 'sre' is not in the 'az' command group`: re-open the terminal after installing.

#### Step D2: Create the agent in the portal, reusing your Application Insights (8 min; billing starts here)

**Goal:** agent `sre-az401-d16` in `rg-az401-day16`, Central India, linked to **existing** `appi-az401-d16`. That way the audit `customEvents` land next to your app data and no extra workspace is created.
**Why:** *Deploy and configure Azure SRE Agent*. The wizard creates the agent, a UAMI, and your **SRE Agent Administrator** assignment ([create and set up](https://learn.microsoft.com/en-us/azure/sre-agent/create-and-set-up)). The portal path (rather than the CLI quickstart) also links Application Insights for agent traces. The CLI quickstart says its setup "doesn't link Application Insights for agent traces" ([CLI quickstart](https://learn.microsoft.com/en-us/azure/sre-agent/get-started-cli)).

1. Open **https://sre.azure.com** → **Create agent**.
2. Fill in the fields:
   - **Subscription:** your MCT subscription.
   - **Resource group:** `rg-az401-day16`.
   - **Agent name:** `sre-az401-d16`.
   - **Region:** **Central India**.
   - **Model provider:** pick the default offered. It's changeable later in agent settings; cheaper models cost fewer AAU per token (see Section 1.3).
   - **Application Insights:** **Use existing → appi-az401-d16**.
3. **Next** → **Review** → **Create**. Deployment typically takes 2–5 minutes.
4. Right away, go to **Build + setup → Monitor → Agent consumption → Change AAU allocation** and set it to **500** (the minimum) ([monitor usage](https://learn.microsoft.com/en-us/azure/sre-agent/monitor-agent-usage)).

**PowerShell**
```powershell
# Confirm the agent and its provisioning state and model from the CLI (shape from the CLI quickstart).
az sre agent show --resource-group $env:RG --name $env:SRE --query '{name:name, provisioningState:properties.provisioningState, model:properties.defaultModel}' -o json
```

**Ubuntu (bash)**
```bash
# Confirm the agent and its provisioning state and model from the CLI (shape from the CLI quickstart).
az sre agent show --resource-group "$RG" --name "$SRE" --query '{name:name, provisioningState:properties.provisioningState, model:properties.defaultModel}' -o json
```

**Expected result:** `provisioningState: Succeeded`, plus the model.
**Portal path:** **Azure portal → rg-az401-day16**, which now also lists the agent and its managed identity.
**Common errors:**
- The Region list is empty: `Microsoft.App` isn't registered.
- `AuthorizationFailed`: you need Owner, or Contributor + User Access Administrator, on the RG.

#### Step D3: Connect logs, code and Reader-level resource access (6 min)

**Goal:**
- **Logs:** Application Insights `appi-az401-d16`.
- **Code** (optional): GitHub `vijayraavi/az401-day16-tracing` with **your account**.
- **Azure resources:** resource group `rg-az401-day16` at the **Reader** permission level.

**Why:**
- Saving a log connector assigns **Log Analytics Reader + Monitoring Reader**.
- RG scope at *Reader* level assigns **Reader, Monitoring Reader, Log Analytics Reader** (plus resource-type reader roles).
- *Privileged* would add contributor/operator roles, so don't pick it for a lab ([create and set up](https://learn.microsoft.com/en-us/azure/sre-agent/create-and-set-up), [permissions](https://learn.microsoft.com/en-us/azure/sre-agent/permissions)).

1. **Set up your agent → Quickstart** tab:
   - **Logs** card **+** → **Application Insights** → `appi-az401-d16` → **Add connector**.
   - **Code** card **+** → **GitHub** → *Your account* → select `az401-day16-tracing` → **Save**.
   - **Azure resources** → **Add resources** → **Resource group** → `rg-az401-day16` → **Reader** → **Add resource group**.
2. **Done and go to agent**.

**PowerShell**
```powershell
# List the role assignments the agent's identity now holds in this subscription (expect Reader-type roles only).
az sre managed-resource list --agent-name $env:SRE --resource-group $env:RG -o table
```

**Ubuntu (bash)**
```bash
# List the role assignments the agent's identity now holds in this subscription (expect Reader-type roles only).
az sre managed-resource list --agent-name "$SRE" --resource-group "$RG" -o table
```

**Expected result:** **Reader**, **Monitoring Reader** and **Log Analytics Reader** on `rg-az401-day16`. There should be no Contributor.
**Common errors:** role assignment can take several minutes; re-run.

#### Step D4: Run one investigation in chat (Review mode stays on) (8 min)

**Goal:** a diagnosis of the `/fail` 500s grounded in your telemetry (and code, if connected), without the agent changing anything.
**Why:** *Investigate and resolve issues raised by Azure SRE Agent*. The agent reads context, explores code, queries resources and telemetry, then delivers **root cause, evidence and a recommended fix** ([first investigation](https://learn.microsoft.com/en-us/azure/sre-agent/first-investigation)).
- The agent-level fallback run mode is **Review**: any Azure write needs an Administrator's **Approve** ([run modes](https://learn.microsoft.com/en-us/azure/sre-agent/run-modes)).
- With Reader-only access, it can't write anyway, but it could request **OBO**. **Deny** that if asked.

1. **New chat** → send:
   *"Investigate the HTTP 500 errors of the frontend role in Application Insights appi-az401-d16 (resource group rg-az401-day16) over the last 24 hours. Use the connected repository az401-day16-tracing to find the root cause in code. Do not change any Azure resources and do not create issues or pull requests."*
2. Watch the plan and tool calls stream, and note every KQL query it runs. Compare them with Lab C (C3b).
3. If it proposes an action with **Approve/Deny**, select **Deny** (lab rule: no changes).
4. Optional (exam practice, more AAU): ask *"Draft the GitHub issue you would open for this, but don't create it."* This shows the close-the-loop text without touching GitHub ([GitHub connector](https://learn.microsoft.com/en-us/azure/sre-agent/github-connector)).

**Expected result:** the root cause is `RuntimeError("Day 16 simulated failure")` raised in `fail()` in `app/app.py`. The evidence is failed `GET /fail` requests and `RuntimeError` exceptions, and the recommended fix is to remove or handle the deliberate exception.
**Common errors:** "I don't have access": the connector or role assignment hasn't propagated yet; wait and retry.

#### Step D5: Audit what the agent did, and check the bill so far (5 min)

**Goal:** see the agent's own telemetry in `customEvents`, and the AAU used so far.
**Why:** every agent action, incident handling step and approval decision is logged to Application Insights ([audit agent actions](https://learn.microsoft.com/en-us/azure/sre-agent/audit-agent-actions)). **Agent consumption** shows AAU per thread ([monitor usage](https://learn.microsoft.com/en-us/azure/sre-agent/monitor-agent-usage)).

`d5.kql` (Application Insights `appi-az401-d16`, classic names):
```kql
// Agent audit events by type for the last day (AgentAzCliExecution = commands it ran, ApprovalDecision = approvals).
customEvents
| where timestamp > ago(1d)
| summarize Count = count() by name
| sort by Count desc
```

**PowerShell**
```powershell
# Run the audit query from the CLI after saving it as $WORK/kql/d5.kql.
az monitor app-insights query --apps $env:APPI -g $env:RG --offset 24h --analytics-query "@$env:WORK/kql/d5.kql" --query "tables[0].rows" -o tsv
```

**Ubuntu (bash)**
```bash
# Run the audit query from the CLI after saving it as $WORK/kql/d5.kql.
az monitor app-insights query --apps "$APPI" -g "$RG" --offset 24h --analytics-query "@$WORK/kql/d5.kql" --query "tables[0].rows" -o tsv
```

**Expected result:** event names such as `AgentResponse`, `ModelGeneration`, `AgentToolExecution`, `AgentExecution` and possibly `AgentAzCliExecution` / `ApprovalDecision`. Separately, the portal path **Build + setup → Monitor → Agent consumption** shows the AAU for your thread.
**Common errors:** no `customEvents` rows means you chose *Create new* Application Insights in D2. Use **Monitor → Logs** in the agent portal instead.

#### Step D6: Know the incident path (read-only, 3 min)

**Goal:** know how you'd wire alerts → response plan → subagent in Review mode, **without** enabling it.
**Why:** *Deploy and configure Azure SRE Agent* for incidents ([Azure Monitor alerts](https://learn.microsoft.com/en-us/azure/sre-agent/azure-monitor-alerts), [response plans](https://learn.microsoft.com/en-us/azure/sre-agent/incident-response-plans)).
- **Incidents → Connect an incident platform → Azure Monitor:** the connection uses the agent's managed identity, and only one platform can be connected at a time. The scanner checks for new alerts every minute and merges repeated firings into one thread.
- **Response plans:** filter by severity (e.g. Sev0–Sev1), service and title, and route each match to a custom agent. Set the plan's run mode to **Review**, because new plans default to **Autonomous**.
- Don't create an alert rule or plan today. Alert rules cost money, and every investigation consumes AAU.

#### Verify Lab D

**PowerShell**
```powershell
# The agent exists and is Reader-scoped (only if you did the hands-on path).
az sre agent show --resource-group $env:RG --name $env:SRE --query '{name:name, provisioningState:properties.provisioningState}' -o json; az sre managed-resource list --agent-name $env:SRE --resource-group $env:RG -o table
```

**Ubuntu (bash)**
```bash
# The agent exists and is Reader-scoped (only if you did the hands-on path).
az sre agent show --resource-group "$RG" --name "$SRE" --query '{name:name, provisioningState:properties.provisioningState}' -o json; az sre managed-resource list --agent-name "$SRE" --resource-group "$RG" -o table
```

**Expected result:** `Succeeded`, with Reader-type roles only. Now delete the agent.

#### Cleanup Lab D (same day; documentation only: you run it)

**Stop vs delete:** **Stop** (**Settings → General**, or `az sre agent stop`) stops **active** flow only, and **always-on keeps billing**. **Delete** stops all billing ([pricing and billing](https://learn.microsoft.com/en-us/azure/sre-agent/pricing-billing)).

**PowerShell**
```powershell
# Delete the agent: the only action that stops always-on AAU billing.
az sre agent delete --resource-group $env:RG --name $env:SRE --yes
# Anything the wizard left in the RG (for example its managed identity) shows up here; delete leftovers with az resource delete --ids <id>.
az resource list -g $env:RG --query "[].{name:name, type:type}" -o table
```

**Ubuntu (bash)**
```bash
# Delete the agent: the only action that stops always-on AAU billing.
az sre agent delete --resource-group "$RG" --name "$SRE" --yes
# Anything the wizard left in the RG (for example its managed identity) shows up here; delete leftovers with az resource delete --ids <id>.
az resource list -g "$RG" --query "[].{name:name, type:type}" -o table
```

**Also:**
- Revoke the agent's GitHub access at **GitHub → Settings → Applications** if you connected your account.
- The portal alternative to the CLI delete is **sre.azure.com → agent → Settings → General → Delete** ([evaluate](https://learn.microsoft.com/en-us/azure/sre-agent/evaluate)).

#### Low-cost notes (Lab D)
- The docs-only path is ₹0.
- On the hands-on path, keep **one** chat thread and **one** investigation, then delete the agent within the hour. Check **Cost Management** the next day for the *SRE Agent Unit* meter.
- Deleted agents still count toward the three evaluation agents, so don't create and delete agents casually.

---

#### Cleanup Lab 0 (do this last; documentation only: you run it)

**PowerShell**
```powershell
# Make sure the SRE Agent (Lab D) and the VM (Lab C) are gone first (expect no Microsoft.App/agents and no virtualMachines).
az resource list -g $env:RG --query "[].{name:name, type:type}" -o table
# Delete the whole lab resource group (workspace, Application Insights, identity and its federated credentials) without waiting.
az group delete --name $env:RG --yes --no-wait
# Remove the local work folder (app, venv, clones, KQL files) when you no longer need it.
Remove-Item -Recurse -Force $env:WORK
```

**Ubuntu (bash)**
```bash
# Make sure the SRE Agent (Lab D) and the VM (Lab C) are gone first (expect no Microsoft.App/agents and no virtualMachines).
az resource list -g "$RG" --query "[].{name:name, type:type}" -o table
# Delete the whole lab resource group (workspace, Application Insights, identity and its federated credentials) without waiting.
az group delete --name "$RG" --yes --no-wait
# Remove the local work folder (app, venv, clones, KQL files) when you no longer need it.
rm -rf "$WORK"
```

**Notes:**
- A deleted Log Analytics workspace goes into a soft-delete state for 14 days, during which `az monitor log-analytics workspace recover` can bring it back ([az monitor log-analytics](https://learn.microsoft.com/en-us/cli/azure/monitor/log-analytics?view=azure-cli-latest)). To reuse the same name sooner, delete the workspace first with `az monitor log-analytics workspace delete -g <rg> -n <name> --force true --yes` ([delete workspace](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/delete-workspace)).
- Deleting the RG removes the managed identity, so both federated credentials disappear with it.

#### Low-cost notes (whole day)
- **Without** Lab D hands-on, the day costs ≈ ₹0–₹5 (the optional VM hour and an optional Observability Agent chat).
- **With** Lab D hands-on under the evaluation, add ≈ ₹150–₹500 of active AAU. Without the evaluation, also add ≈ ₹42 per hour of agent lifetime.
- Set a **budget alert** on the subscription (Day 15 pattern) if you plan to repeat Lab D.

---

## 3. Exam traps

- **SRE Agent "stop" ≠ "stop billing".** Stop halts active flow. **Always-on (4 AAU/h) continues until you delete** the agent ([pricing and billing](https://learn.microsoft.com/en-us/azure/sre-agent/pricing-billing)).
- **Run mode defaults.** New **incident response plans and scheduled tasks default to Autonomous**, and the agent-level fallback is Review. Only an **SRE Agent Administrator** can approve in Review mode ([run modes](https://learn.microsoft.com/en-us/azure/sre-agent/run-modes)).
- **Creating an SRE Agent** needs **Owner** or **Contributor + User Access Administrator**, not just Contributor, because the deployment assigns roles ([create and set up](https://learn.microsoft.com/en-us/azure/sre-agent/create-and-set-up)).
- **SRE Agent region is permanent.** Pick it at creation ([supported regions](https://learn.microsoft.com/en-us/azure/sre-agent/supported-regions)).
- **Observability Agent: no resource needed for chat or deep investigation.** The `observabilityAgents` resource (preview) is only for **autonomous** correlation and investigation. It needs **Monitoring Contributor** and an **Azure Monitor workspace in the same region**, with max 5 per subscription, created via portal/ARM/Bicep only ([agent resource](https://learn.microsoft.com/en-us/azure/azure-monitor/aiops/observability-agent-resource)).
- **Automatic deep investigation is billable.** Turn off the *Investigation* checkbox if a human should decide ([autonomous operations](https://learn.microsoft.com/en-us/azure/azure-monitor/aiops/observability-agent-autonomous-operations)).
- **`operation_Id` vs `operation_ParentId`.** Same `operation_Id` = same distributed operation (trace-id). The callee request's `operation_ParentId` = the caller **dependency's** `id` ([telemetry correlation](https://learn.microsoft.com/en-us/previous-versions/azure/azure-monitor/app/classic-api)).
- **Wrong node names on the Application map** → set the **cloud role name** (`OTEL_SERVICE_NAME` / `service.name`). Role **instance** = `service.instance.id` ([configuration](https://learn.microsoft.com/en-us/azure/azure-monitor/app/opentelemetry-configuration)).
- **Classic vs workspace names.** `requests.duration` and `success` vs `AppRequests.DurationMs` and `Success`. `cloud_RoleName` vs `AppRoleName` ([data model](https://learn.microsoft.com/en-us/azure/azure-monitor/app/data-model-complete)).
- **Host vs guest VM metrics.** `Percentage CPU`, `Available Memory Bytes`, disk bytes/operations and `Network In/Out Total` are **host** metrics that need no agent ([VM metrics](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/supported-metrics/microsoft-compute-virtualmachines-metrics)). **Guest** detail such as free disk space per mount or per-process data needs the **Azure Monitor Agent**: OTel guest metrics (PromQL) or `InsightsMetrics`/`Perf` (KQL) ([OTel guest metrics](https://learn.microsoft.com/en-us/azure/azure-monitor/vm/metrics-opentelemetry-guest)).
- **Copilot agent logs.**
  - **Session logs** are per repo/session, and anyone with repo access can see them.
  - **Audit log** events (`actor:Copilot`, `agent_session_id`) and **streaming** are **Enterprise/org** features.
  - Cloud agent sessions can be **archived, not deleted**.
  - Hooks must be on the **default branch** ([manage and track agents](https://docs.github.com/en/copilot/how-tos/copilot-on-github/use-copilot-agents/manage-and-track-agents), [agentic audit log events](https://docs.github.com/en/copilot/reference/enterprise-administrators/agentic-audit-log-events), [use hooks](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/customize-cloud-agent/use-hooks)).
- **Workflows on agent PRs don't run until someone selects Approve and run workflows** ([use cloud agent on GitHub](https://docs.github.com/en/copilot/how-tos/use-copilot-agents/cloud-agent/use-cloud-agent-on-github)).
- **Natural language is free in Azure Copilot, but not in the Observability Agent** (AAC). The **SRE Agent** bills in AAU, a different unit and meter ([Azure Copilot overview](https://learn.microsoft.com/en-us/azure/copilot/overview), [billing](https://learn.microsoft.com/en-us/azure/azure-monitor/aiops/observability-agent-billing)).

## 4. Key takeaways

1. **Three AI helpers:**
   - **Azure Copilot** (free NL → KQL).
   - **Observability Agent** (NL chat + six-stage deep investigation, AAC, no resource).
   - **SRE Agent** (deployed on-call agent, AAU, Review/Autonomous, GitHub/ADO close-the-loop).
2. **Trace = `operation_Id`.** Parent links run through `operation_ParentId` → dependency `id`. Name your services with `OTEL_SERVICE_NAME`, and tag runs with `service.instance.id`.
3. **KQL gates work in both CI systems with zero secrets:**
   - WIF/OIDC → **Monitoring Reader** → `az monitor app-insights query` (classic) or `az monitor log-analytics query` (workspace).
4. **Infra metrics:**
   - Host metrics (no agent): `Percentage CPU`, `Available Memory Bytes`, disk bytes/ops, `Network In/Out Total`.
   - Guest (AMA): OTel/PromQL or `InsightsMetrics` KQL.
   - App process: `performanceCounters`.
5. **Copilot agent logs:**
   - Session logs (Agents tab, `gh agent-task view --log`); commits link to sessions.
   - Hooks for your own collection.
   - Enterprise audit log + streaming for org-wide governance.

## Sources

**Study guide and exam:** [AZ-401 study guide](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/az-401)

**Azure SRE Agent:** [overview](https://learn.microsoft.com/en-us/azure/sre-agent/overview) · [GA announcement](https://techcommunity.microsoft.com/blog/appsonazureblog/announcing-general-availability-for-the-azure-sre-agent/4500682) · [evaluate](https://learn.microsoft.com/en-us/azure/sre-agent/evaluate) · [pricing and billing](https://learn.microsoft.com/en-us/azure/sre-agent/pricing-billing) · [supported regions](https://learn.microsoft.com/en-us/azure/sre-agent/supported-regions) · [create and set up](https://learn.microsoft.com/en-us/azure/sre-agent/create-and-set-up) · [CLI quickstart](https://learn.microsoft.com/en-us/azure/sre-agent/get-started-cli) · [deploy with IaC](https://learn.microsoft.com/en-us/azure/sre-agent/deploy-iac) · [permissions](https://learn.microsoft.com/en-us/azure/sre-agent/permissions) · [user roles](https://learn.microsoft.com/en-us/azure/sre-agent/user-roles) · [run modes](https://learn.microsoft.com/en-us/azure/sre-agent/run-modes) · [execute mitigations](https://learn.microsoft.com/en-us/azure/sre-agent/execute-mitigations) · [Azure Monitor alerts](https://learn.microsoft.com/en-us/azure/sre-agent/azure-monitor-alerts) · [incident response plans](https://learn.microsoft.com/en-us/azure/sre-agent/incident-response-plans) · [automate incidents](https://learn.microsoft.com/en-us/azure/sre-agent/automate-incidents) · [first investigation](https://learn.microsoft.com/en-us/azure/sre-agent/first-investigation) · [GitHub connector](https://learn.microsoft.com/en-us/azure/sre-agent/github-connector) · [log connectors](https://learn.microsoft.com/en-us/azure/sre-agent/log-analytics-app-insights) · [audit agent actions](https://learn.microsoft.com/en-us/azure/sre-agent/audit-agent-actions) · [monitor agent usage](https://learn.microsoft.com/en-us/azure/sre-agent/monitor-agent-usage) · [microsoft/sre-agent](https://github.com/microsoft/sre-agent) · [CLI command reference](https://github.com/microsoft/sre-agent/blob/main/cli/command-reference.md)

**Azure Copilot and the Observability Agent:** [Azure Copilot overview](https://learn.microsoft.com/en-us/azure/copilot/overview) · [Azure Copilot agents](https://learn.microsoft.com/en-us/azure/copilot/agents) · [monitoring information](https://learn.microsoft.com/en-us/azure/copilot/get-monitoring-information) · [manage access](https://learn.microsoft.com/en-us/azure/copilot/manage-access) · [Observability Agent overview](https://learn.microsoft.com/en-us/azure/azure-monitor/aiops/observability-agent-overview) · [chat](https://learn.microsoft.com/en-us/azure/azure-monitor/aiops/observability-agent-chat) · [deep investigations](https://learn.microsoft.com/en-us/azure/azure-monitor/aiops/observability-agent-deep-investigations) · [autonomous operations](https://learn.microsoft.com/en-us/azure/azure-monitor/aiops/observability-agent-autonomous-operations) · [agent resource](https://learn.microsoft.com/en-us/azure/azure-monitor/aiops/observability-agent-resource) · [create in portal](https://learn.microsoft.com/en-us/azure/azure-monitor/aiops/observability-agent-resource-create-portal) · [billing](https://learn.microsoft.com/en-us/azure/azure-monitor/aiops/observability-agent-billing) · [issues](https://learn.microsoft.com/en-us/azure/azure-monitor/aiops/issues-overview) · [GA announcement](https://techcommunity.microsoft.com/blog/azureobservabilityblog/azure-copilot-observability-agent-is-generally-available-with-autonomous-operati/4528213)

**Application Insights and OpenTelemetry:** [enable OpenTelemetry](https://learn.microsoft.com/en-us/azure/azure-monitor/app/opentelemetry-enable) · [configuration](https://learn.microsoft.com/en-us/azure/azure-monitor/app/opentelemetry-configuration) · [create a workspace-based resource](https://learn.microsoft.com/en-us/azure/azure-monitor/app/create-workspace-resource) · [data model](https://learn.microsoft.com/en-us/azure/azure-monitor/app/data-model-complete) · [telemetry correlation (classic API page)](https://learn.microsoft.com/en-us/previous-versions/azure/azure-monitor/app/classic-api) · [app map](https://learn.microsoft.com/en-us/azure/azure-monitor/app/app-map) · [failures, performance, transactions](https://learn.microsoft.com/en-us/azure/azure-monitor/app/failures-performance-transactions) · [Azure Monitor traces](https://learn.microsoft.com/en-us/azure/azure-monitor/app/traces-overview) · [traces announcement](https://techcommunity.microsoft.com/blog/azureobservabilityblog/see-the-patterns-then-the-trace-distributed-tracing-at-scale-with-azure-monitor/4573318) · [AppRequests table](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/tables/apprequests) · [microsoft-opentelemetry on PyPI](https://pypi.org/project/microsoft-opentelemetry/) · [distro repo](https://github.com/microsoft/opentelemetry-distro-python)

**VMs and metrics:** [VM metrics reference](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/supported-metrics/microsoft-compute-virtualmachines-metrics) · [OTel guest metrics](https://learn.microsoft.com/en-us/azure/azure-monitor/vm/metrics-opentelemetry-guest) · [guest metrics reference](https://learn.microsoft.com/en-us/azure/azure-monitor/vm/metrics-guest-reference) · [VM alert queries](https://learn.microsoft.com/en-us/azure/azure-monitor/vm/monitor-virtual-machine-alerts) · [InsightsMetrics queries](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/queries/insightsmetrics)

**KQL and Log Analytics:** [make-series](https://learn.microsoft.com/en-us/kusto/query/make-series-operator?view=microsoft-fabric) · [series_decompose_anomalies](https://learn.microsoft.com/en-us/kusto/query/series-decompose-anomalies-function?view=microsoft-fabric) · [percentiles](https://learn.microsoft.com/en-us/kusto/query/percentiles-aggregation-function?view=microsoft-fabric) · [join](https://learn.microsoft.com/en-us/kusto/query/join-operator?view=microsoft-fabric) · [Log Analytics overview](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/log-analytics-overview) · [simple mode](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/log-analytics-simple-mode) · [Log Analytics tutorial (demo environment)](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/log-analytics-tutorial) · [workspace overview](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/log-analytics-workspace-overview) · [daily cap](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/daily-cap) · [delete workspace](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/delete-workspace) · [Monitoring Reader](https://learn.microsoft.com/en-us/azure/role-based-access-control/built-in-roles/monitor#monitoring-reader)

**GitHub Copilot agents:** [manage and track agents](https://docs.github.com/en/copilot/how-tos/copilot-on-github/use-copilot-agents/manage-and-track-agents) · [cloud agent from CLI](https://docs.github.com/en/copilot/how-tos/use-copilot-agents/cloud-agent/use-cloud-agent-from-cli) · [use cloud agent on GitHub](https://docs.github.com/en/copilot/how-tos/use-copilot-agents/cloud-agent/use-cloud-agent-on-github) · [troubleshoot cloud agent](https://docs.github.com/en/copilot/how-tos/use-copilot-agents/cloud-agent/troubleshoot-cloud-agent) · [use hooks](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/customize-cloud-agent/use-hooks) · [session data](https://docs.github.com/en/copilot/concepts/security-governance-and-network-settings/session-data) · [view logs](https://docs.github.com/en/copilot/how-tos/troubleshoot-copilot/view-logs) · [customize the firewall](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/customize-the-firewall) · [agentic audit log events](https://docs.github.com/en/copilot/reference/enterprise-administrators/agentic-audit-log-events) · [Copilot metrics](https://docs.github.com/en/copilot/concepts/billing-and-usage/copilot-usage-metrics/copilot-metrics) · [individual billing](https://docs.github.com/en/copilot/concepts/billing-and-usage/individuals/billing) · [Agents tab changelog](https://github.blog/changelog/2026-01-26-introducing-the-agents-tab-in-your-repository/) · [Copilot cloud changelog](https://github.blog/changelog/2026-10-28-work-from-anywhere-with-a-new-connected-copilot-cloud-experience/)

**CLI, pipelines and workflows:** [az monitor app-insights](https://learn.microsoft.com/en-us/cli/azure/monitor/app-insights?view=azure-cli-latest) · [az monitor app-insights component](https://learn.microsoft.com/en-us/cli/azure/monitor/app-insights/component?view=azure-cli-latest) · [az monitor log-analytics](https://learn.microsoft.com/en-us/cli/azure/monitor/log-analytics?view=azure-cli-latest) · [az monitor metrics](https://learn.microsoft.com/en-us/cli/azure/monitor/metrics?view=azure-cli-latest) · [az vm run-command](https://learn.microsoft.com/en-us/cli/azure/vm/run-command?view=azure-cli-latest) · [az group](https://learn.microsoft.com/en-us/cli/azure/group?view=azure-cli-latest) · [az role assignment](https://learn.microsoft.com/en-us/cli/azure/role/assignment?view=azure-cli-latest) · [az identity federated-credential](https://learn.microsoft.com/en-us/cli/azure/identity/federated-credential?view=azure-cli-latest) · [az pipelines](https://learn.microsoft.com/en-us/cli/azure/pipelines?view=azure-cli-latest) · [az devops service-endpoint](https://learn.microsoft.com/en-us/cli/azure/devops/service-endpoint?view=azure-cli-latest) · [Azure CLI tips (@file)](https://learn.microsoft.com/en-us/cli/azure/use-azure-cli-successfully-troubleshooting?view=azure-cli-latest) · [Entra tokens with CLI](https://learn.microsoft.com/en-us/azure/devops/cli/entra-tokens?view=azure-devops) · [automate WIF](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/automate-service-connections?view=azure-devops) · [AzureCLI@2](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/azure-cli-v2?view=azure-pipelines) · [runtime parameters](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/runtime-parameters?view=azure-devops) · [Pipeline Permissions - Update](https://learn.microsoft.com/en-us/rest/api/azure/devops/approvalsandchecks/pipeline-permissions/update-pipeline-permisions-for-resource?view=azure-devops-rest-7.1) · [OIDC in Azure](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-azure) · [OIDC reference](https://docs.github.com/en/actions/reference/security/oidc) · [manage environments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments) · [Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions) · [azure/login](https://github.com/Azure/login) · [gh repo create](https://cli.github.com/manual/gh_repo_create) · [GitHub CLI releases](https://github.com/cli/cli/releases) · [Azure CLI releases](https://github.com/Azure/azure-cli/releases) · [PowerShell releases](https://github.com/PowerShell/PowerShell/releases)

**Pricing:** [Azure Monitor pricing](https://azure.microsoft.com/en-us/pricing/details/monitor/) · [retail prices API](https://learn.microsoft.com/en-us/rest/api/cost-management/retail-prices/azure-retail-prices). All INR prices above were read from the retail prices API on 9 Dec 2026, Central India unless marked otherwise.
