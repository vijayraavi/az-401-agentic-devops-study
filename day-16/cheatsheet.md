# Day 16 Cheat Sheet: AI agents for operations, distributed tracing and KQL (Domain 5)

**Exam skills** ([AZ-401 study guide](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/az-401)):
- Deploy/configure the **Azure Copilot Observability Agent** and the **Azure SRE Agent**; investigate and resolve SRE Agent issues.
- Analyze CPU, memory, disk and network.
- Analyze app performance and **distributed tracing** in Application Insights.
- Configure, collect and manage **GitHub Copilot agent logs**.
- Use **natural language or basic KQL**.

**Which AI helper?** ([Azure Copilot overview](https://learn.microsoft.com/en-us/azure/copilot/overview), [Observability Agent](https://learn.microsoft.com/en-us/azure/azure-monitor/aiops/observability-agent-overview), [SRE Agent](https://learn.microsoft.com/en-us/azure/sre-agent/overview))
- **Azure Copilot** (portal chat): **free**, uses **your** permissions, and answers metrics, logs and alerts questions with example KQL.
- **Observability Agent** (GA; resource and autonomous operations are preview):
  - Starts from **Logs → Observability Agent**, an alert's **Investigate**, the alert email or the Activity log.
  - **No resource** needed for chat or deep investigation.
  - Deep investigation runs six stages: scope → collect → detect anomalies → correlate → deep diagnostics → summarize.
  - Billed in **AAC** (₹0.9291 each). A deep investigation is capped at **500 AAC** on the billing page (the deep-investigation page says 300). English only, max 24-hour conversation.
  - **Resource** (`Microsoft.Monitor/observabilityAgents`) is only for **autonomous** issue creation and investigation. It needs **Monitoring Contributor** and an **Azure Monitor workspace in the same region**, max 5 per subscription, and is created via portal/ARM/Bicep only. Its identity needs **Issue Contributor** on that workspace and **Monitoring Reader** on the subscriptions. Automatic investigation is billable; clear the **Investigation** checkbox to opt out ([agent resource](https://learn.microsoft.com/en-us/azure/azure-monitor/aiops/observability-agent-resource), [autonomous operations](https://learn.microsoft.com/en-us/azure/azure-monitor/aiops/observability-agent-autonomous-operations)).
- **Azure SRE Agent** (GA 10 Mar 2026; the `az sre` CLI is preview):
  - A deployed agent (`Microsoft.App/agents`) with a **UAMI + SAMI** and its own portal at sre.azure.com.
  - Region is fixed at creation; Central India is supported.
  - Create with **Owner** or **Contributor + User Access Administrator** ([create and set up](https://learn.microsoft.com/en-us/azure/sre-agent/create-and-set-up)).

**SRE Agent: configure → investigate → resolve** ([run modes](https://learn.microsoft.com/en-us/azure/sre-agent/run-modes), [permissions](https://learn.microsoft.com/en-us/azure/sre-agent/permissions), [response plans](https://learn.microsoft.com/en-us/azure/sre-agent/incident-response-plans), [audit](https://learn.microsoft.com/en-us/azure/sre-agent/audit-agent-actions))
- **Connect:**
  - **Code:** GitHub, ADO or GitLab.
  - **Logs:** App Insights or Log Analytics. The connector assigns Log Analytics Reader + Monitoring Reader.
  - **Resources:** RG at *Reader* level (Reader, Monitoring Reader, Log Analytics Reader) or *Privileged* (adds contributor/operator). Subscription or management-group scope assigns Reader + Monitoring Contributor.
- **People:** SRE Agent **Reader / Standard User / Author / Administrator**. Only **Administrators approve**.
- **Run mode:** **Review** (Approve/Deny) or **Autonomous**. **Response plans and scheduled tasks default to Autonomous**; the fallback is Review. Use Review for production. If the agent lacks a role, it uses **OBO**.
- **Incidents:** Azure Monitor alerts (scanner every 1 minute, repeated firings merged, Sev0–Sev4), PagerDuty or ServiceNow → response plan filter → custom agent → diagnosis (root cause, evidence, fix) → GitHub/ADO issue or PR.
- **Audit:** App Insights **`customEvents`**: `AgentAzCliExecution`, `ApprovalDecision`, `AgentToolExecution` and others.
- **Cost** ([pricing and billing](https://learn.microsoft.com/en-us/azure/sre-agent/pricing-billing), [evaluate](https://learn.microsoft.com/en-us/azure/sre-agent/evaluate)):
  - **Always-on 4 AAU/h** from creation until **delete**. ₹10.5916/AAU in Central India ≈ **₹42/h ≈ ₹30.9k/month**.
  - Active flow is billed per million tokens by model. The monthly active limit is 500–1,000,000 AAU.
  - **Stop ≠ stop billing; only delete does.**
  - The 30-day evaluation waives always-on for new customers, up to 3 agents (deleted agents count).

**Distributed tracing** ([correlation](https://learn.microsoft.com/en-us/previous-versions/azure/azure-monitor/app/classic-api), [data model](https://learn.microsoft.com/en-us/azure/azure-monitor/app/data-model-complete), [OTel config](https://learn.microsoft.com/en-us/azure/azure-monitor/app/opentelemetry-configuration))
- `operation_Id` = W3C **trace-id**, shared by everything in one operation. `id` = span id. `operation_ParentId` = parent span. The callee request's parent = the caller **dependency** id. Headers: `traceparent` and `tracestate`.
- **Classic vs workspace names:**

  | Classic (App Insights) | Workspace (Log Analytics) |
  |---|---|
  | `requests` | `AppRequests` |
  | `operation_Id` | `OperationId` |
  | `duration` | `DurationMs` |
  | `success` | `Success` |
  | `cloud_RoleName` | `AppRoleName` |
  | `cloud_RoleInstance` | `AppRoleInstance` |
- **Microsoft OpenTelemetry Distro** (Python `microsoft-opentelemetry` 1.6.0): call `use_microsoft_opentelemetry(enable_azure_monitor=True)` **before** importing Flask/requests. Configure it with `APPLICATIONINSIGHTS_CONNECTION_STRING`, `OTEL_SERVICE_NAME` (role name) and `OTEL_RESOURCE_ATTRIBUTES=service.instance.id=…` (role instance).
- **Portal:** Application map (nodes = role names, edges = HTTP dependencies), Failures/Performance → **end-to-end transaction details**. **Azure Monitor traces** (preview) does trace analytics at scale.

**CPU / memory / disk / network** ([VM metrics](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/supported-metrics/microsoft-compute-virtualmachines-metrics), [OTel guest](https://learn.microsoft.com/en-us/azure/azure-monitor/vm/metrics-opentelemetry-guest), [InsightsMetrics](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/queries/insightsmetrics))
- **Host (no agent):** `Percentage CPU`, `Available Memory Bytes`, `Disk Read/Write Bytes`, `Disk Write Operations/Sec`, `Network In/Out Total`, and `CPU Credits Remaining` (B-series). Query with `az monitor metrics list --metrics … --interval 5m --offset 1h --aggregation Average Maximum`.
- **Guest (Azure Monitor Agent):**
  - OTel metrics in an Azure Monitor workspace: PromQL, default metrics **free**, recommended.
  - Logs-based `InsightsMetrics` with `Origin == "vm.azm.ms"`: `Processor/UtilizationPercentage`, `Memory/AvailableMB`, `LogicalDisk/FreeSpacePercentage`, `Network/Read|WriteBytesPerSecond`.
- **App process:** `performanceCounters` / `AppPerformanceCounters`: `% Processor Time`, `Available Bytes`, `Private Bytes`, `IO Data Bytes/sec`.

**KQL in five moves** ([make-series](https://learn.microsoft.com/en-us/kusto/query/make-series-operator?view=microsoft-fabric), [anomalies](https://learn.microsoft.com/en-us/kusto/query/series-decompose-anomalies-function?view=microsoft-fabric), [join](https://learn.microsoft.com/en-us/kusto/query/join-operator?view=microsoft-fabric))
- **Trace:** `union requests, dependencies, exceptions, traces | where operation_Id == op | order by timestamp asc`.
- **Edges:** `dependencies | join kind=inner (requests) on operation_Id, $left.id == $right.operation_ParentId`.
- **Health:** `summarize count(), countif(success == false), percentile(duration, 95) by cloud_RoleName`.
- **Anomalies:** `make-series count() default=0 on timestamp step 5m` → `series_decompose_anomalies(x, 1.5)`.
- **CLI:**
  - `az monitor app-insights query --apps <name> -g <rg> --offset 2h --analytics-query "<kql>"` returns `tables[0].rows`.
  - `az monitor log-analytics query --workspace <GUID> --analytics-query "<kql>"` returns a list of rows with values as strings.
  - **Monitoring Reader** is enough for both.

**GitHub Copilot agent logs** ([manage and track](https://docs.github.com/en/copilot/how-tos/copilot-on-github/use-copilot-agents/manage-and-track-agents), [CLI](https://docs.github.com/en/copilot/how-tos/use-copilot-agents/cloud-agent/use-cloud-agent-from-cli), [hooks](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/customize-cloud-agent/use-hooks), [audit](https://docs.github.com/en/copilot/reference/enterprise-administrators/agentic-audit-log-events))
- **Session logs** (reasoning, tools, commands, tokens) are in the **Agents tab**, the agents panel, and `gh agent-task view <id|PR> --log [--follow]` (gh ≥ 2.80, preview). Use `gh agent-task create -F task.md --follow` to start a task and `gh agent-task list --json …` to see tasks.
- **Commits:** authored by Copilot with you as co-author, **signed**, and **linking to the session**. CI waits for **Approve and run workflows**.
- **Sessions:** stop ends the Actions run; archive is possible, delete isn't.
- **Hooks:** `.github/hooks/*.json` (`version: 1`; `sessionStart`/`sessionEnd`/`preToolUse`/`postToolUse`/`userPromptSubmitted`/`errorOccurred`) must be on the **default branch**.
- **Enterprise only:** audit log `actor:Copilot` (`agent_session_id`), streaming, and usage metrics dashboards/API.
- **Billing:** Copilot Pro has 1,500 AI credits per month; the cloud agent uses credits, and its sandbox uses Actions minutes.
