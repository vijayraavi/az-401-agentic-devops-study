# Day 15 Practice Questions (exam style)

### Q1
Your team uses Azure Boards (Agile process). The product owner wants a dashboard widget that shows how long user stories take **from the moment a developer starts work until they're closed**, so the team can see whether its work-in-progress limits are helping. Which widget should you add?

- **A.** Lead Time
- **B.** Cycle Time
- **C.** Cumulative Flow Diagram
- **D.** Velocity

**Answer: B.** **Cycle time** is measured from the first time a work item enters an *In Progress* state category until it reaches *Completed*, which is exactly "from start of work to closed". **Lead time** (A) starts when the item is **created**, so it also includes backlog waiting time. The CFD (C) shows how many items are in each column over time. It helps spot bottlenecks but doesn't show per-item duration. Velocity (D) shows the work completed per sprint, not elapsed time. [Lead time and cycle time widgets](https://learn.microsoft.com/en-us/azure/devops/report/dashboards/cycle-time-and-lead-time?view=azure-devops)

### Q2
You need every Azure Pipelines run and every GitHub Actions workflow run to write a record to a custom table in a Log Analytics workspace. Security requires **no stored secrets** and least privilege. Both platforms already sign in to Azure with workload identity federation / OIDC to a user-assigned managed identity. What should you implement?

- **A.** The HTTP Data Collector API, with the workspace primary key stored as a pipeline secret and a GitHub secret.
- **B.** The Logs Ingestion API through a data collection rule (`kind: Direct`), with the **Monitoring Metrics Publisher** role on the DCR for the managed identity.
- **C.** The Logs Ingestion API, with a data collection endpoint (DCE), which is always required, and the **Log Analytics Contributor** role on the workspace.
- **D.** A diagnostic setting on the Azure DevOps organization and on the GitHub repository that sends logs to the workspace.

**Answer: B.** The **Logs Ingestion API** accepts JSON from any client that has a Microsoft Entra token. The caller needs **Monitoring Metrics Publisher** on the **DCR**, and a DCR created with `kind: Direct` has its own ingestion endpoint, so no DCE is needed. A uses a shared workspace key, which is a secret, through the legacy API. C is wrong twice: a DCE is only required for scenarios such as Private Link, and Log Analytics Contributor is far broader than needed. D isn't possible, because Azure DevOps organizations and GitHub repositories aren't Azure resources with diagnostic settings. [Logs Ingestion API overview](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/logs-ingestion-api-overview), [Data collection endpoints](https://learn.microsoft.com/en-us/azure/azure-monitor/data-collection/data-collection-endpoint-overview)

### Q3
A team tracks its issues in a GitHub project. The engineering manager wants a chart that shows **how many issues were open versus completed each day over the last month**. What should you configure in the project's insights?

- **A.** A new chart with **X-axis = Status** and **Group by = Labels**.
- **B.** A chart with **X-axis = Time** (a historical chart, such as the default *Burn up*).
- **C.** The repository's **Pulse** page.
- **D.** **Actions Performance Metrics** in the repository's Insights tab.

**Answer: B.** Setting the **X-axis to Time** creates a **historical chart**, which tracks changes in item state over time: *Open*, *Completed*, *Not planned* and closed pull requests. The default *Burn up* chart is one of these. A is a **current** chart, a snapshot of today only. Pulse (C) summarizes recent repository activity, not project items. Actions metrics (D) cover workflow usage and performance, not issues. [About insights for Projects](https://docs.github.com/en/issues/planning-and-tracking-with-projects/viewing-insights-from-your-project/about-insights-for-projects), [Configuring charts](https://docs.github.com/en/issues/planning-and-tracking-with-projects/viewing-insights-from-your-project/configuring-charts)

### Q4
Compliance requires you to keep Azure DevOps **organization audit events**, such as permission and policy changes, for one year. You also need to be able to raise an Azure Monitor alert when a specific event occurs. The organization is backed by Microsoft Entra ID. What should you do?

- **A.** Create a service hook subscription for each event type that posts to a webhook.
- **B.** Configure an Azure DevOps **audit stream** with the **Azure Monitor Logs** target, then query and alert on the `AzureDevOpsAuditing` table with workspace retention set to one year.
- **C.** Add a diagnostic setting on the Azure DevOps organization's Azure resource.
- **D.** Export the audit log every 90 days with the Analytics OData feed.

**Answer: B.** An **audit stream** (preview) sends audit events to **Azure Monitor Logs**, where they appear in the `AzureDevOpsAuditing` table. There you can set retention beyond the **90 days** that the in-product audit log keeps, and you can create alert rules. Setting up a stream needs Project Collection Administrator rights (or the *Manage audit streams* and *View audit log* permissions). Service hooks (A) cover work, code and pipeline events, not the audit log. C doesn't exist for audit data. The Analytics OData feed (D) doesn't expose audit events. [Create audit streams](https://learn.microsoft.com/en-us/azure/devops/organizations/audit/auditing-streaming?view=azure-devops), [Access the audit log](https://learn.microsoft.com/en-us/azure/devops/organizations/audit/azure-devops-auditing?view=azure-devops)

### Q5
Run results from Azure Pipelines and GitHub Actions already land in one Log Analytics table with a normalized `Result` column. The on-call distribution list must get an email **within about 15 minutes** of **any** failed run on either platform, at the **lowest cost**. What should you create?

- **A.** One log search alert rule on the table (`Result == "failed"`, evaluated every 15 minutes) that calls an action group with an email receiver.
- **B.** Two log search alert rules, one per platform, each evaluated every minute.
- **C.** A metric alert on the Log Analytics workspace's *Ingestion volume* metric.
- **D.** Personal "Only notify for failed workflows" notifications in GitHub, plus an Azure DevOps personal notification for every engineer.

**Answer: A.** A **log search alert** runs KQL on a schedule, and one rule over the shared table covers both platforms. Log alert pricing is **per rule** and depends on the **evaluation frequency**: in Central India, a 15-minute rule costs ₹46.45 per month, while a 1-minute rule costs ₹278.73 (retail prices read 8 Dec 2026). That makes B about 12 times the cost. The **action group** emails the distribution list, and the first 1,000 emails per month are free. C fires on data volume, not on failed runs. D only covers runs each person triggered, and it doesn't reach a distribution list. [Types of Azure Monitor alerts](https://learn.microsoft.com/en-us/azure/azure-monitor/alerts/alerts-types), [Action groups](https://learn.microsoft.com/en-us/azure/azure-monitor/alerts/action-groups), [Azure Monitor pricing](https://azure.microsoft.com/en-us/pricing/details/monitor/), [Notifications for workflow runs](https://docs.github.com/en/actions/concepts/workflows-and-actions/notifications-for-workflow-runs)
