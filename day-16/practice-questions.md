# Day 16 Practice Questions (exam style)

### Q1
Your company deployed an Azure SRE Agent to handle Sev0 and Sev1 Azure Monitor alerts for a production web app. Its incident response plan was created with default settings. Security now requires that **no change is made to Azure resources unless an on-call lead explicitly approves it**, and that the agent still investigates every alert automatically. What should you do?

- **A.** Stop the agent from **Settings → General** and restart it only during business hours.
- **B.** Set the incident response plan's run mode to **Review**, and grant the on-call leads the **SRE Agent Administrator** role on the agent.
- **C.** Grant the on-call leads the **SRE Agent Standard User** role and keep the run mode **Autonomous**.
- **D.** Remove the agent's managed identity role assignments so that it can only use on-behalf-of (OBO) permissions.

**Answer: B.**
- Response plans and scheduled tasks **default to Autonomous**.
- In **Review** mode, the agent still investigates but shows **Approve/Deny** before Azure infrastructure operations, and **only SRE Agent Administrators can approve**.
- Why the others are wrong:
  - **A:** stopping halts active flow, so nothing would be investigated. Always-on billing would also continue.
  - **C:** Standard Users can chat and investigate but can't approve, and Autonomous would act without approval.
  - **D:** this breaks investigations and doesn't create an approval step.

[Run modes](https://learn.microsoft.com/en-us/azure/sre-agent/run-modes), [user roles](https://learn.microsoft.com/en-us/azure/sre-agent/user-roles), [pricing and billing](https://learn.microsoft.com/en-us/azure/sre-agent/pricing-billing)

### Q2
An Azure Monitor alert fired for high latency on an App Service app. You want an AI-generated, cross-layer root-cause report that correlates application, infrastructure and Azure platform signals. You **don't want to deploy any new Azure resource**, and the analysis must run with your own permissions. What should you use?

- **A.** Create an Azure SRE Agent and connect the App Service resource group at Reader level.
- **B.** Create an Observability Agent resource (`Microsoft.Monitor/observabilityAgents`) and enable autonomous operations.
- **C.** Select **Investigate** on the fired alert to start an Azure Copilot Observability Agent **deep investigation**.
- **D.** Enable Azure Monitor traces on an Azure Monitor workspace and open the trace explorer.

**Answer: C.**
- A **deep investigation** runs from a fired alert (or chat) and needs **no resource deployment**.
- It works through six stages (scope, collect, detect anomalies, correlate, deep diagnostics, summarize) and produces a report. It's billed in AAC.
- Why the others are wrong:
  - **A:** it deploys a billable agent resource that uses its own managed identity.
  - **B:** the agent resource is only needed for **autonomous** operations (preview), and it's a new resource.
  - **D:** it gives trace analytics, not a cross-layer root-cause report.

[Deep investigations](https://learn.microsoft.com/en-us/azure/azure-monitor/aiops/observability-agent-deep-investigations), [agent resource](https://learn.microsoft.com/en-us/azure/azure-monitor/aiops/observability-agent-resource), [billing](https://learn.microsoft.com/en-us/azure/azure-monitor/aiops/observability-agent-billing)

### Q3
Two Python services are instrumented with the Microsoft OpenTelemetry Distro and send to one workspace-based Application Insights resource. `frontend` calls `inventory` over HTTP. You need a KQL query that returns **one row per caller → callee edge**, the same relationship the Application map draws. Which join condition is correct?

- **A.** `requests | join kind=inner (dependencies) on operation_Id, $left.id == $right.id`
- **B.** `dependencies | join kind=inner (requests) on operation_Id, $left.id == $right.operation_ParentId`
- **C.** `dependencies | join kind=inner (requests) on $left.operation_ParentId == $right.operation_ParentId`
- **D.** `requests | join kind=inner (traces) on cloud_RoleName`

**Answer: B.**
- Every item in a distributed operation shares `operation_Id` (the W3C trace-id).
- The downstream **request's `operation_ParentId`** is the **`id` of the caller's dependency**, so joining dependencies to requests on both conditions yields caller → callee pairs.
- Why the others are wrong:
  - **A:** request and dependency ids are different spans, so they never match.
  - **C:** it would match siblings, not parent and child.
  - **D:** it joins on role name, not on causality.

[Telemetry correlation](https://learn.microsoft.com/en-us/previous-versions/azure/azure-monitor/app/classic-api), [data model](https://learn.microsoft.com/en-us/azure/azure-monitor/app/data-model-complete), [app map](https://learn.microsoft.com/en-us/azure/azure-monitor/app/app-map), [join](https://learn.microsoft.com/en-us/kusto/query/join-operator?view=microsoft-fabric)

### Q4
Your team assigns GitHub issues to the **Copilot cloud agent** in a repository owned by a GitHub organization on GitHub Team with Copilot Business (no GitHub Enterprise). An auditor asks how to (1) see the commands and tool calls the agent ran for a specific pull request, and (2) prove which agent session produced each commit. What should you tell them?

- **A.** Export the enterprise audit log filtered by `actor:Copilot` and `agent_session_id`.
- **B.** Open the session from the repository's **Agents** tab, or run `gh agent-task view <PR> --log`. Each Copilot commit message links to its session log, and the commits are signed.
- **C.** Enable Actions debug logging and download the workflow run logs of the CI workflow.
- **D.** Configure a `.github/hooks/*.json` file on a feature branch so the agent writes its log into the pull request.

**Answer: B.**
- **Session logs** show the agent's reasoning, tool calls and commands.
- They're available from the Agents tab and agents panel, and through `gh agent-task view --log` (preview, gh 2.80+).
- Cloud agent commits are authored by Copilot, with the requester as co-author. Each commit message **links to the session logs**, and the commits are **signed** (Verified).
- Why the others are wrong:
  - **A:** the agentic audit log events are an **enterprise** feature.
  - **C:** CI logs don't contain the agent's session.
  - **D:** hooks must be on the **default branch**, and they're for your own collection, not an audit trail of a past session.

[Manage and track agents](https://docs.github.com/en/copilot/how-tos/copilot-on-github/use-copilot-agents/manage-and-track-agents), [cloud agent from CLI](https://docs.github.com/en/copilot/how-tos/use-copilot-agents/cloud-agent/use-cloud-agent-from-cli), [agentic audit log events](https://docs.github.com/en/copilot/reference/enterprise-administrators/agentic-audit-log-events), [use hooks](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/customize-cloud-agent/use-hooks)

### Q5
A GitHub Actions workflow signs in to Azure with OIDC as a user-assigned managed identity. After a test run, it must **fail the job if more than 5 % of this run's requests failed**, using the `AppRequests` table in the Log Analytics workspace behind a workspace-based Application Insights resource. You must follow least privilege and store **no secrets**. Which combination should you use?

- **A.** Store the Application Insights API key as a repository secret and call the Application Insights REST API with `curl`.
- **B.** Grant the identity **Monitoring Contributor** on the subscription and run `az monitor metrics list` for the `requests/failed` metric.
- **C.** Grant the identity **Monitoring Reader** on the resource group and run `az monitor log-analytics query --workspace <workspace GUID>`, filtering on `AppRoleInstance` and computing `countif(Success == false)` / `count()`.
- **D.** Grant the identity **Log Analytics Contributor** and create a scheduled log search alert that fails the workflow.

**Answer: C.**
- **Monitoring Reader** includes `*/read` and `Microsoft.OperationalInsights/workspaces/search/action`, which is enough to run log queries without write rights.
- `az monitor log-analytics query` takes the workspace **customer ID (GUID)** and returns rows the script can compare against the threshold.
- Tagging the run through `service.instance.id` (→ `AppRoleInstance`) isolates its telemetry.
- Why the others are wrong:
  - **A:** it stores a secret.
  - **B:** it's over-privileged, and a metric can't isolate this run's telemetry.
  - **D:** it's over-privileged, and an alert can't fail a running job.

[Monitoring Reader](https://learn.microsoft.com/en-us/azure/role-based-access-control/built-in-roles/monitor#monitoring-reader), [az monitor log-analytics query](https://learn.microsoft.com/en-us/cli/azure/monitor/log-analytics?view=azure-cli-latest#az-monitor-log-analytics-query), [OIDC in Azure](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-azure), [OpenTelemetry configuration](https://learn.microsoft.com/en-us/azure/azure-monitor/app/opentelemetry-configuration)
