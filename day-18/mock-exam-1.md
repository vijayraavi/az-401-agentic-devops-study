# Day 18 Mock Exam 1 (AZ-401 beta style): 25 questions, 50 minutes

**Rules:** set a 50-minute timer; no notes; one "Microsoft Learn lookup" allowed (to rehearse the in-exam Learn feature). Write your letter(s) and a confidence mark (✓ / ?) for each question. Don't scroll to the answer key until the timer ends. Log every ✗ and every lucky ? in [error-log.md](error-log.md).

**Weighting** (from the [AZ-401 study guide](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/az-401), re-checked 11 Dec 2026):

| Domain | Weight | Questions here |
|---|---|---|
| D1 Processes and communications | 15–20% | 4 (Q1, Q8, Q9, Q10) |
| D2 Source control strategy | 10–15% | 3 (Q6, Q11, Q12) |
| D3 Build and release pipelines | 35–40% | 10 (Q2, Q4, Q5, Q13, Q15–Q20) |
| D4 Security and compliance | 15–20% | 4 (Q3, Q14, Q21, Q22) |
| D5 Instrumentation | 15–20% | 4 (Q7, Q23, Q24, Q25) |

Suggested pacing: case study (Q1–Q7) **16 min**, Q8–Q25 **30 min**, review **4 min**.

---

## Case study: Contoso Health (Q1–Q7)

> Review the case, then answer Q1–Q7. In the real exam, finish and review every case-study question before you leave the case study.

**Overview.** Contoso Health builds a claims-processing platform. 120 developers work in an **Entra-backed Azure DevOps** organization (Azure Boards, Azure Pipelines) and a **GitHub Enterprise Cloud** organization `contoso-health`. New services are written in GitHub; the legacy `claims-api` repository is still in **Azure Repos**.

**Existing environment.**
- Azure Pipelines YAML pipelines deploy to Azure through an Azure Resource Manager service connection that uses an **app registration with a client secret** that expires every six months.
- All pipelines run on **Microsoft-hosted agents**.
- Production runs on **Azure App Service (Premium v3)** with a `staging` deployment slot. **Azure SQL Database** is reachable only through a **private endpoint** in the `vnet-claims` virtual network.
- Pipeline authors can edit the YAML in their own repositories.

**Requirements.**
- **R1 Traceability:** every pull request in GitHub must be linked to an Azure Boards user story.
- **R2 Release control:** production deployments must wait for a release manager's approval. Pipeline authors must not be able to remove the approval by editing YAML.
- **R3 Secretless:** no stored secrets or certificates may be used to authenticate pipelines to Azure.
- **R4 Network:** database migration jobs must reach Azure SQL over the private network. Minimize agent maintenance (no OS patching by Contoso).
- **R5 Zero downtime:** application releases must have no downtime and an instant rollback.
- **R6 Migration:** move `claims-api` from Azure Repos to GitHub and keep its pull request history.
- **R7 Operations:** the on-call team wants a notification when the production pipeline fails, and a trend of pipeline failures per day.

### Q1 (Case study, D1)
Developers type `AB#4521` in the **title** of their GitHub pull requests, but the user stories show no link. The Azure Boards app is installed and connected to the repositories. What should the developers do to meet R1?

- **A.** Add `AB#4521` as a comment on the pull request.
- **B.** Put `AB#4521` in the pull request **description** or in a commit message.
- **C.** Replace `AB#4521` with `#4521` in the title.
- **D.** Install the Azure Pipelines GitHub app on the repositories.

### Q2 (Case study, D3)
You need to meet R4 for the database migration jobs. What should you use?

- **A.** Microsoft-hosted agents, and add the agents' IP ranges to the Azure SQL firewall.
- **B.** A **Managed DevOps Pool** injected into a subnet of `vnet-claims`.
- **C.** Self-hosted agents on Azure virtual machines in `vnet-claims`.
- **D.** A Microsoft-hosted agent that runs `az network private-endpoint-connection approve` before each job.

### Q3 (Case study, D4)
You need to meet R3 for the existing Azure Resource Manager service connection. What should you do?

- **A.** Store the client secret in Azure Key Vault and link it to a variable group.
- **B.** Replace the client secret with a certificate stored as a secure file.
- **C.** Convert the service connection to **workload identity federation** (app registration or managed identity) and remove the client secret.
- **D.** Use a personal access token in an Azure CLI task.

### Q4 (Case study, D3)
You need to meet R2. Which **two** actions should you perform? Each correct answer presents part of the solution.

- **A.** Create a `production` environment and add an **Approvals** check for the release manager.
- **B.** Add a `ManualValidation@1` task to the production stage.
- **C.** Make the production stage a **deployment job** that targets the `production` environment.
- **D.** Add `condition: eq(variables['Build.RequestedFor'], 'Release Manager')` to the production stage.
- **E.** Protect `azure-pipelines.yml` with a CODEOWNERS entry.

### Q5 (Case study, D3)
You need to meet R5 for the App Service app. What should the release do?

- **A.** Deploy to the `staging` slot, warm it up and validate it, then **swap** `staging` into production; to roll back, swap again.
- **B.** Stop the production app, deploy, and start it again.
- **C.** Deploy to production with a rolling update across instances, and redeploy the previous build to roll back.
- **D.** Create a new App Service app for every release and update DNS.

### Q6 (Case study, D2)
You need to meet R6. What should you use?

- **A.** `git clone --mirror` from Azure Repos and `git push --mirror` to GitHub.
- **B.** **GitHub Enterprise Importer** (`gh ado2gh`) to migrate the repository.
- **C.** Download the repository as a ZIP and upload it to a new GitHub repository.
- **D.** An Azure Pipelines job that runs `git push` to GitHub on every commit.

### Q7 (Case study, D5)
You need to meet R7 with the least effort. Which **two** actions should you perform? Each correct answer presents part of the solution.

- **A.** Create an Azure DevOps notification subscription (or service hook) for **build completed** events filtered to status **Failed** for the production pipeline.
- **B.** Open the pipeline's **Analytics** tab and use the **pipeline pass rate** report, which includes a **failure trend** per day.
- **C.** Export pipeline logs to a storage account every night and build a Power BI report.
- **D.** Add a final step to every pipeline that sends an email by using SMTP credentials stored in a variable group.

---

## Standalone questions (Q8–Q25)

### Q8 (D1)
Your leadership wants to track the DORA metric **change lead time**. Which definition should you use?

- **A.** From work item creation to work item completion in Azure Boards.
- **B.** From a code change being **committed** to that change running successfully **in production**.
- **C.** From the first "In Progress" state of a work item to its completion.
- **D.** From a failed deployment to the service being restored.

### Q9 (D1)
You configure the **Azure DevOps remote MCP server** in VS Code for an agent that must only **read** work items. Which configuration should you use?

- **A.** URL `https://mcp.dev.azure.com/{org}`, Microsoft Entra sign-in, header `X-MCP-Toolsets: wit` and header `X-MCP-Readonly: true`.
- **B.** URL `https://dev.azure.com/{org}/_apis/mcp`, a full-scope PAT, and no headers.
- **C.** URL `https://api.githubcopilot.com/mcp/` with the `wit` toolset.
- **D.** URL `https://mcp.dev.azure.com/{org}`, a Microsoft account (MSA) organization, and header `X-MCP-Tools: all`.

### Q10 (D1)
A platform team wants a custom Copilot agent for writing pipeline YAML that **cannot** run terminal commands or call MCP servers other than the GitHub MCP server. Where and how should you enforce this?

- **A.** In `.github/copilot-instructions.md`, write "Never run terminal commands".
- **B.** In `.github/agents/pipeline-author.agent.md`, set the `tools` property to only the allowed GitHub MCP tools.
- **C.** In `AGENTS.md` at the repository root, list the forbidden commands.
- **D.** In a `.github/instructions/yaml.instructions.md` file with `applyTo: "**/*.yml"`.

### Q11 (D2)
Repository `contoso/web` has two **active** rulesets that target `main`. Ruleset **A** requires **1** approving review. Ruleset **B** requires **3** approving reviews. Classic branch protection isn't used. How many approvals does a pull request into `main` need?

- **A.** 1
- **B.** 3
- **C.** 4
- **D.** The ruleset created last wins.

### Q12 (D2)
Contoso uses a release-branch strategy (`release/2026.12`) with trunk-based development on `main`. A critical bug is found in production, which runs from `release/2026.12`. Microsoft's recommended approach is to:

- **A.** Fix the bug directly on `release/2026.12` and merge the release branch back into `main`.
- **B.** Fix the bug on `main` through a pull request, then **cherry-pick** the fix into `release/2026.12`.
- **C.** Create a long-lived `hotfix` branch and merge it into every release branch.
- **D.** Revert `release/2026.12` to the previous tag.

### Q13 (D3)
An Azure Artifacts feed holds an npm package. Only packages validated by QA may be consumed by production builds. What should you do?

- **A.** Create a second feed and copy packages manually.
- **B.** **Promote** validated packages to the feed's `@Release` **view**, and have production builds consume `feed@Release`.
- **C.** Add an upstream source to npmjs.com.
- **D.** Set the feed's retention policy to keep only the latest version.

### Q14 (D4)
Developers keep pushing storage account keys to an **Azure Repos** repository. You need to block the push before the secret enters the repository. What should you enable?

- **A.** A pre-commit Git hook in each developer's clone.
- **B.** **GitHub Advanced Security for Azure DevOps** Secret Protection with **push protection**.
- **C.** A build validation branch policy that runs a secret scanner.
- **D.** Microsoft Defender for Cloud Foundational CSPM only.

### Q15 (D3)
A GitHub Actions workflow on the `feature/reports` branch has `on: schedule: - cron: '0 2 * * *'`. It never runs. Why?

- **A.** Cron expressions in GitHub Actions use local time.
- **B.** Scheduled workflows run only from the workflow file on the **default branch**.
- **C.** Schedules need a `workflow_dispatch` trigger as well.
- **D.** The minimum interval is 24 hours.

### Q16 (D3)
An Azure Pipelines stage has `condition: eq(variables['Build.SourceBranch'], 'refs/heads/main')`. It runs on `main` **even when the previous stage failed**. How should you fix it?

- **A.** `condition: succeeded()`
- **B.** `condition: and(succeeded(), eq(variables['Build.SourceBranch'], 'refs/heads/main'))`
- **C.** `condition: always()`
- **D.** `condition: and(always(), eq(variables['Build.SourceBranch'], 'refs/heads/main'))`

### Q17 (D3)
Security requires that every production deployment pipeline **extends** the approved template `security/deploy-base.yml` from the `platform` repository. Pipeline authors can edit their own YAML. What should you configure?

- **A.** A **Required template** check on the production environment (or its service connection) that references `security/deploy-base.yml`.
- **B.** A comment at the top of each pipeline reminding authors to use the template.
- **C.** An `- template:` include of `deploy-base.yml` in each pipeline.
- **D.** A branch policy that requires two reviewers on `azure-pipelines.yml`.

### Q18 (D3)
Which statement about **GitHub Agentic Workflows** (`gh aw`) is true?

- **A.** You commit only the `.md` workflow; GitHub compiles it at run time.
- **B.** You write the workflow in Markdown, compile it with `gh aw compile` to a `.lock.yml`, and commit **both**; the agent job is read-only and writes happen through **safe outputs**.
- **C.** The agent job runs with `contents: write` so it can push fixes directly.
- **D.** Agentic workflows can run only on self-hosted runners.

### Q19 (D3)
You manage a resource group with Bicep. When a resource is removed from the template, it must also be deleted from Azure, and resources outside the template's scope must not be touched. What should you use?

- **A.** `az deployment group create --mode Complete`
- **B.** A **deployment stack**: `az stack group create … --action-on-unmanage deleteResources`
- **C.** `az deployment group what-if`
- **D.** A resource lock on the resource group.

### Q20 (D3)
An Azure Pipelines job runs unit tests that write JUnit XML. Test results must be published **even when tests fail**. Which step should you add?

- **A.** `PublishTestResults@2` with `testResultsFormat: JUnit` and `condition: succeededOrFailed()`
- **B.** `PublishBuildArtifacts@1` with the XML files.
- **C.** `PublishTestResults@2` with the default condition.
- **D.** `PublishCodeCoverageResults@2` with `summaryFileLocation` set to the XML.

### Q21 (D4)
An automation must open issues across **20 repositories** in your GitHub organization, keep working when the engineer who built it leaves, and use short-lived tokens. What should you use?

- **A.** The `GITHUB_TOKEN` of a workflow in one repository.
- **B.** A **GitHub App** installed on the organization, using **installation access tokens**.
- **C.** A classic PAT with `repo` scope owned by the engineer.
- **D.** A fine-grained PAT that never expires.

### Q22 (D4)
A pipeline must read two secrets from a Key Vault that uses the **Azure RBAC** permission model, through a WIF service connection. Which combination follows least privilege?

- **A.** **Key Vault Secrets User** on the vault for the service connection's identity, and `AzureKeyVault@2` with `SecretsFilter` listing only the two secrets.
- **B.** **Key Vault Administrator** on the vault, and `SecretsFilter: '*'`.
- **C.** **Owner** on the resource group, and a vault access policy.
- **D.** **Key Vault Reader** on the vault, and `SecretsFilter` listing the two secrets.

### Q23 (D5)
You deploy **Azure SRE Agent** for a production subscription. The agent should investigate alerts and **propose** fixes, but a human must approve any Azure infrastructure change. What should you configure?

- **A.** **Review** run mode for the production incident response plan.
- **B.** **Autonomous** run mode, and give the agent Reader only.
- **C.** Disable the incident response plan and use chat only.
- **D.** Grant the on-call engineers Contributor and remove the agent's managed identity.

### Q24 (D5)
Application Insights uses sampling. You need the true number of failed requests per operation in the last hour. Which query should you use?

- **A.** `AppRequests | where TimeGenerated > ago(1h) and Success == false | summarize count() by OperationName`
- **B.** `AppRequests | where TimeGenerated > ago(1h) and Success == false | summarize sum(ItemCount) by OperationName`
- **C.** `AppRequests | where TimeGenerated > ago(1h) | summarize dcount(Id) by OperationName`
- **D.** `AppRequests | where TimeGenerated > ago(1h) | summarize avg(DurationMs) by OperationName`

### Q25 (D5)
Two microservices both appear as one node named after the process in the Application Insights **Application map**. You use the Azure Monitor OpenTelemetry Distro. What should you set so each service appears separately and traces still correlate end to end?

- **A.** A different Application Insights resource per service, with no shared operation ID.
- **B.** The **cloud role name** (OpenTelemetry `service.name` resource attribute) per service.
- **C.** A custom dimension named `Service` on every log line.
- **D.** Disable sampling.

---

## Answer key

| Q | Answer | Domain → study-guide bullet | Why (and why not the others) | Source |
|---|---|---|---|---|
| 1 | **B** | D1 → *Design traceability, including repositories, bugs, and quality* | `AB#ID` links from a commit message, PR **description** or issue description; "Using AB#ID in a comment or in a pull request title doesn't create a link". C: `#4521` isn't the Boards syntax on GitHub. D: the Pipelines app doesn't link work items. | [link GitHub to Boards](https://learn.microsoft.com/en-us/azure/devops/boards/github/link-to-from-github?view=azure-devops) |
| 2 | **B** | D3 → *Design an Azure DevOps agent or GitHub runner infrastructure, including cost, … connectivity, and maintainability* | Managed DevOps Pools run in a Microsoft-managed subscription, can be **injected into your VNet**, and Microsoft maintains the images. A: hosted agents can't reach a private endpoint. C: works, but you patch the VMs (breaks "minimize maintenance"). D: nonsense. | [Managed DevOps Pools overview](https://learn.microsoft.com/en-us/azure/devops/managed-devops-pools/overview?view=azure-devops) |
| 3 | **C** | D4 → *Implement and manage secretless authentication in Azure Pipelines* | "Workload identity federation eliminates the need for secrets and secret management". A and B still store a secret/certificate; D: PATs don't authenticate to Azure ARM. | [connect to Azure](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/connect-to-azure?view=azure-devops) |
| 4 | **A, C** | D3 → *Design and implement checks and approvals by using YAML-based environments* | Checks live on the **environment** (a protected resource) and apply when a **deployment job** targets it, so authors can't delete them from YAML. B and D are in YAML (removable); E only requests reviews of the file. | [approvals and checks](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops), [deployment jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/deployment-jobs?view=azure-devops) |
| 5 | **A** | D3 → *Plan for minimizing downtime … deployment slot usage and swap* | Swap warms up the slot and switches with no downtime; swapping back is the instant rollback. C: redeploy isn't instant. B/D cause downtime or DNS delay. | [staging slots](https://learn.microsoft.com/en-us/azure/app-service/deploy-staging-slots) |
| 6 | **B** | D2 → *Perform a repository-to-repository migration from Azure DevOps to GitHub* | GEI migrates Git history **and pull requests** (with work-item links and attachments) and branch policies; pipelines and Boards aren't migrated. A and C copy Git data only, no PRs. | [GEI: about migrations from ADO](https://docs.github.com/en/migrations/using-github-enterprise-importer/migrating-from-azure-devops-to-github-enterprise-cloud/about-migrations-from-azure-devops-to-github-enterprise-cloud) |
| 7 | **A, B** | D5 → *Configure alerts for events in Azure Pipelines and GitHub Actions*; *Design dashboards* | A notification subscription / service hook on build completion (status Failed) is built in; the pipeline **Analytics** tab's pass-rate report has a **failure trend** per day. C is heavy; D stores SMTP credentials. | [notifications](https://learn.microsoft.com/en-us/azure/devops/organizations/notifications/about-notifications?view=azure-devops), [service hooks](https://learn.microsoft.com/en-us/azure/devops/service-hooks/overview?view=azure-devops), [pipeline reports](https://learn.microsoft.com/en-us/azure/devops/pipelines/reports/pipelinereport?view=azure-devops) |
| 8 | **B** | D1 → *Translate business KPIs into success metrics* | DORA change lead time = commit → running in production. A is Boards lead time; C is Boards cycle time; D is failed deployment recovery time. | [DORA metrics](https://dora.dev/guides/dora-metrics/), [cycle and lead time](https://learn.microsoft.com/en-us/azure/devops/report/dashboards/cycle-time-and-lead-time?view=azure-devops) |
| 9 | **A** | D1 → *Configure MCP servers, including Azure DevOps MCP server and GitHub MCP server* | Remote server URL `https://mcp.dev.azure.com/{org}`, Entra auth only (Entra-backed org), `X-MCP-Toolsets` limits tools and `X-MCP-Readonly` removes writes. B: wrong URL, PAT. C: that's GitHub's server. D: MSA orgs aren't supported. | [ADO remote MCP server](https://learn.microsoft.com/en-us/azure/devops/mcp-server/remote-mcp-server?view=azure-devops) |
| 10 | **B** | D1 → *Specify requirements and restrictions for agentic development, including agents, skills, and loops* | Instructions guide behaviour but aren't a permission boundary; a custom agent's `tools` list **restricts** what it can call. A, C, D are instructions only. | [custom agents configuration](https://docs.github.com/en/copilot/reference/custom-agents-configuration) |
| 11 | **B** | D2 → *Implement branch merging restrictions by using … branch protection rules* | Rules from all rulesets aggregate; "the most restrictive version of the rule applies" → 3. C: counts don't add. D: no "last wins". | [about rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets) |
| 12 | **B** | D2 → *Design a branch strategy, including … release branch* | Microsoft's release flow fixes on `main` first, then **cherry-picks** into the release branch so the fix is never lost. A risks merging release-only changes back. | [Git branching guidance](https://learn.microsoft.com/en-us/azure/devops/repos/git/git-branching-guidance?view=azure-devops) |
| 13 | **B** | D3 → *Design and implement package feeds and views for local and upstream sources* | Views (`@Local`, `@Prerelease`, `@Release`) are how you promote and consume validated packages. C adds public packages, not QA gating. | [feed views](https://learn.microsoft.com/en-us/azure/devops/artifacts/concepts/views?view=azure-devops) |
| 14 | **B** | D4 → *Configure … secret scanning by using GitHub Advanced Security for Azure DevOps* | Push protection blocks the push server-side. A: hooks are local and bypassable. C: runs after the push. D: free CSPM doesn't scan for secrets (needs GHAzDO/GHAS). | [configure GHAzDO](https://learn.microsoft.com/en-us/azure/devops/repos/security/configure-github-advanced-security-features?view=azure-devops), [Defender DevOps support](https://learn.microsoft.com/en-us/azure/defender-for-cloud/devops-support) |
| 15 | **B** | D3 → *Develop and implement pipeline trigger rules* | `schedule` runs on the latest commit of the **default branch**. A: UTC (or an explicit time zone). D: minimum is 5 minutes. | [events that trigger workflows](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows) |
| 16 | **B** | D3 → *Design and implement a strategy for job execution order* | A custom condition **replaces** the default `succeeded()`, so combine them with `and()`. A drops the branch check; C and D run even after a failure. | [conditions](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/conditions?view=azure-devops) |
| 17 | **A** | D3 → *Create reusable pipeline elements, including YAML templates* | The **Required template** check fails any run that doesn't `extends:` the approved template; it's on the resource, so authors can't remove it. C only **includes** a file. | [template security](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/templates?view=azure-devops), [approvals and checks](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops) |
| 18 | **B** | D3 → *Design and implement GitHub Agentic Workflows* | `.md` + compiled `.lock.yml` are both committed; the agent runs read-only and writes go through safe outputs. GA since 28 Oct 2026. | [creating agentic workflows](https://docs.github.com/en/copilot/how-tos/github-agentic-workflows/creating-github-agentic-workflows), [GA changelog](https://github.blog/changelog/2026-10-28-github-agentic-workflows-generally-available/) |
| 19 | **B** | D3 → *Recommend a strategy for IaC and configuration management* | A deployment stack tracks managed resources; `deleteResources` removes those dropped from the template and leaves unmanaged ones alone. A (Complete mode) deletes **everything** not in the template. | [deployment stacks](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deployment-stacks) |
| 20 | **A** | D3 → *Implement tests in a pipeline, including … documenting test results* | `PublishTestResults@2` reads JUnit; `succeededOrFailed()` runs it after failing tests. C would skip after a failure. D is for coverage. | [PublishTestResults@2](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/publish-test-results-v2?view=azure-pipelines) |
| 21 | **B** | D4 → *Implement and manage GitHub authentication, including GitHub Apps, GITHUB_TOKEN, and personal access tokens* | App installation tokens are short-lived (1 hour), scoped to the installation and not tied to a person. A: `GITHUB_TOKEN` is scoped to one repo. C/D: tied to a person and long-lived. | [about GitHub Apps auth](https://docs.github.com/en/apps/creating-github-apps/authenticating-with-a-github-app/about-authentication-with-a-github-app), [GITHUB_TOKEN](https://docs.github.com/en/actions/concepts/security/github_token) |
| 22 | **A** | D4 → *Integrate Azure Key Vault into Azure Pipelines and GitHub Actions* | **Key Vault Secrets User** reads secret values; a narrow `SecretsFilter` fetches only what's needed. D: Key Vault Reader reads metadata only. B/C over-privileged. | [Key Vault RBAC guide](https://learn.microsoft.com/en-us/azure/key-vault/general/rbac-guide), [AzureKeyVault@2](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/azure-key-vault-v2?view=azure-pipelines) |
| 23 | **A** | D5 → *Deploy and configure Azure SRE Agent* | In **Review** mode the agent proposes and you approve or deny Azure infrastructure operations; incident response plans default to **Autonomous**, so set Review explicitly. Only SRE Agent Administrators can approve. | [SRE Agent run modes](https://learn.microsoft.com/en-us/azure/sre-agent/run-modes) |
| 24 | **B** | D5 → *Interrogate logs by using … basic KQL queries* | With sampling, each row stands for `ItemCount` requests, so `sum(ItemCount)` gives the true count; A undercounts. | [OpenTelemetry sampling](https://learn.microsoft.com/en-us/azure/azure-monitor/app/opentelemetry-sampling) |
| 25 | **B** | D5 → *Analyze distributed tracing by using Azure Monitor Application Insights* | Cloud role name (from `service.name`) separates nodes on the Application map; trace context still correlates calls. A breaks correlation. | [OpenTelemetry configuration](https://learn.microsoft.com/en-us/azure/azure-monitor/app/opentelemetry-configuration), [Application map](https://learn.microsoft.com/en-us/azure/azure-monitor/app/app-map) |

**Score:** ___ / 25 (Q4 and Q7 score one point each only if both letters are right). Log every miss in [error-log.md](error-log.md).
