# Day 18 Mock Exam 2 (AZ-401 beta style): 25 questions, 50 minutes

**Rules:** same as Mock 1. Start a fresh 50-minute timer, no notes, one Microsoft Learn lookup. Mark ✓ / ? per question, then log misses in [error-log.md](error-log.md).

**Weighting** (from the [AZ-401 study guide](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/az-401), re-checked 11 Dec 2026):

| Domain | Weight | Questions here |
|---|---|---|
| D1 Processes and communications | 15–20% | 4 (Q2, Q8, Q9, Q11) |
| D2 Source control strategy | 10–15% | 3 (Q1, Q12, Q13) |
| D3 Build and release pipelines | 35–40% | 10 (Q4, Q5, Q7, Q14–Q20) |
| D4 Security and compliance | 15–20% | 4 (Q3, Q21, Q22, Q23) |
| D5 Instrumentation | 15–20% | 4 (Q6, Q10, Q24, Q25) |

Suggested pacing: case study (Q1–Q7) **16 min**, Q8–Q25 **30 min**, review **4 min**.

---

## Case study: Fabrikam Retail (Q1–Q7)

> Review the case, then answer Q1–Q7. Finish and review every case-study question before you leave it.

**Overview.** Fabrikam Retail runs an online store. Code lives in **private** repositories in the GitHub Enterprise Cloud organization `fabrikam`, created in **September 2026**. Planning stays in an **Entra-backed Azure DevOps** project (`Shop`) on Azure Boards. Developers use **GitHub Copilot Business**, including **Copilot cloud agent**.

**Existing environment.**
- The `shop-api` repository deploys a container image to **Azure Container Apps** (`ca-shop-api`, single revision mode) with GitHub Actions.
- The workflow signs in to Azure with `azure/login@v3` through **OIDC** and a user-assigned managed identity. The `deploy-prod` job uses `environment: prod`.
- A ruleset on `main` requires **one** approving review and the `build-and-test` status check.
- Azure Monitor alerts fire into an **Azure SRE Agent** that has a managed identity with Contributor on the production resource group.

**Requirements.**
- **R1 Agent PRs:** Copilot cloud agent may open pull requests, but a human other than the requester must approve them before merge.
- **R2 Boards context:** during cloud agent sessions, Copilot must read the Azure Boards work items that are linked to the task.
- **R3 OIDC:** production deployments must sign in only from the `prod` environment; no other job may obtain a production token.
- **R4 Protection:** production deploys require approval by the `release-managers` team and can run only from `main`.
- **R5 Progressive delivery:** a new release must first receive **10%** of traffic, then 100% after validation.
- **R6 Test evidence:** test result files must be uploaded even when tests fail, but not when the run is cancelled.
- **R7 Operations:** the SRE Agent must investigate production incidents and **ask before** running Azure write operations.

### Q1 (Case study, D2)
Mia assigns an issue to Copilot cloud agent. Copilot opens a pull request, and Mia approves it. The pull request still shows **Review required**. Why?

- **A.** Copilot's draft pull requests can never be approved.
- **B.** The user who asked Copilot cloud agent to create the pull request **can't approve it**; another reviewer with write access must approve it.
- **C.** The ruleset requires a Copilot code review first.
- **D.** Mia's approval is dismissed because Copilot pushed after her review.

### Q2 (Case study, D1)
You need to meet R2. What should you configure?

- **A.** A `.vscode/mcp.json` file that points to `https://mcp.dev.azure.com/fabrikam` with OAuth sign-in.
- **B.** The repository's **Copilot cloud agent MCP configuration** with the **local** Azure DevOps MCP server (`npx @azure-devops/mcp`), an explicit `tools` list, authentication prepared in `copilot-setup-steps.yml` (for example `azure/login` with OIDC), and any secrets stored as `COPILOT_MCP_*` secrets.
- **C.** A PAT pasted into `.github/copilot-instructions.md`.
- **D.** The remote Azure DevOps MCP server with OAuth in the cloud agent's MCP configuration.

### Q3 (Case study, D4)
You need to meet R3. The repository ID is `987654` and the owner ID is `123456`. Which federated credential subject should the managed identity trust?

- **A.** `repo:fabrikam/shop-api:ref:refs/heads/main`
- **B.** `repo:fabrikam@123456/shop-api@987654:environment:prod`
- **C.** `repo:fabrikam/shop-api:environment:prod`
- **D.** `repo:fabrikam@123456/shop-api@987654:ref:refs/heads/main`

### Q4 (Case study, D3)
You need to meet R4. Which **two** settings should you configure on the `prod` environment? Each correct answer presents part of the solution.

- **A.** **Required reviewers**: the `release-managers` team.
- **B.** **Deployment branches and tags**: selected branches, `main`.
- **C.** A **wait timer** of 60 minutes.
- **D.** An environment secret named `APPROVER`.
- **E.** `concurrency: prod` in the workflow.

### Q5 (Case study, D3)
You need to meet R5 for `ca-shop-api`. What should you do?

- **A.** Keep single revision mode and deploy twice.
- **B.** Switch to **multiple revision mode**, deploy the new revision with 0% traffic, then set traffic weights (10% new / 90% current) with `az containerapp ingress traffic set`, and move to 100% after validation.
- **C.** Put Azure Front Door in front of two separate container apps and change DNS.
- **D.** Use a GitHub environment wait timer of 10% of the run time.

### Q6 (Case study, D5)
You need to meet R7. What should you configure?

- **A.** Set the incident response plan's run mode to **Review**.
- **B.** Leave the response plan at its default mode.
- **C.** Remove the agent's Contributor role and rely on Reader only.
- **D.** Configure an Azure Monitor action group that emails the on-call team instead.

### Q7 (Case study, D3)
You need to meet R6 for the `upload test results` step. Which condition should you use?

- **A.** `if: always()`
- **B.** `if: success()`
- **C.** `if: ${{ !cancelled() }}`
- **D.** `if: failure()`

---

## Standalone questions (Q8–Q25)

### Q8 (D1)
You ask Copilot to generate a `CODEOWNERS` file. It contains `* @fabrikam/core` on line 1 and `/infra/ @fabrikam/platform` on line 5. A pull request changes only `infra/main.bicep`. Who is requested as code owner?

- **A.** `@fabrikam/core` only (first match wins).
- **B.** `@fabrikam/platform` only (the **last matching pattern** takes precedence).
- **C.** Both teams.
- **D.** Nobody: `CODEOWNERS` needs a file per folder.

### Q9 (D1)
An external incident system must be called whenever an Azure Pipelines **build fails** in project `Shop`. You want no custom polling code. What should you create?

- **A.** A **service hook** subscription for **Build completed** with status **Failed**, consumer **Web Hooks**, sending to the system's HTTPS endpoint.
- **B.** A scheduled pipeline that calls the Builds REST API every 5 minutes.
- **C.** A personal notification subscription for each developer.
- **D.** A dashboard widget.

### Q10 (D5)
A Copilot cloud agent session produced an unexpected change. Where do you review what the agent reasoned and which tools it used?

- **A.** The repository's audit log only.
- **B.** The agent **session log** from the Agents panel/sessions list (or the link in the pull request).
- **C.** The Actions run of `copilot-setup-steps.yml` only.
- **D.** Copilot doesn't record session details.

### Q11 (D1)
You want Copilot to load a reusable "bicep-review" procedure (instructions plus a helper script) only when a task is about Bicep. What should you add?

- **A.** `.github/skills/bicep-review/SKILL.md` with `name` and `description` front matter, plus the script in the same folder.
- **B.** A paragraph in `.github/copilot-instructions.md`.
- **C.** A `.github/hooks/bicep.json` hook.
- **D.** A GitHub Actions composite action.

### Q12 (D2)
A developer ran `git reset --hard HEAD~3` on a local branch and lost three unpushed commits. How can they recover them?

- **A.** They can't; `--hard` deletes the commits.
- **B.** Run `git reflog`, find the commit before the reset, and run `git reset --hard <sha>` (or create a branch at it).
- **C.** Run `git revert HEAD~3`.
- **D.** Run `git filter-repo`.

### Q13 (D2)
You want every developer's clone to run a lint script before each commit, with the hook script **versioned in the repository**. What should you do?

- **A.** Commit the script to `.git/hooks/pre-commit`.
- **B.** Commit the script to a folder such as `.githooks/` and have developers run `git config core.hooksPath .githooks`.
- **C.** Add the script to the ruleset.
- **D.** Use a `post-receive` hook on the developer's machine.

### Q14 (D3)
A GitHub Actions job must reach a storage account that only allows traffic from a private endpoint in your Azure virtual network. You don't want to manage runner VMs. What should you use?

- **A.** Standard GitHub-hosted runners.
- **B.** **GitHub-hosted larger runners** with **Azure private networking**.
- **C.** A self-hosted runner on a laptop with VPN.
- **D.** `runs-on: windows-latest`.

### Q15 (D3)
In Azure Pipelines, job `SetVersion` in stage `Build` has a step named `ver` that runs `echo "##vso[task.setvariable variable=appVersion;isOutput=true]1.4.2"`. A job in a **later stage** needs the value. Which expression should it use?

- **A.** `$[ dependencies.SetVersion.outputs['ver.appVersion'] ]`
- **B.** `$[ stageDependencies.Build.SetVersion.outputs['ver.appVersion'] ]`
- **C.** `$(appVersion)`
- **D.** `${{ variables.appVersion }}`

### Q16 (D3)
Two pushes to `main` start two production deployments of the same GitHub workflow at the same time. Deployments must run **one at a time**, and a running deployment must **not** be cancelled. What should you add to the deploy job?

- **A.** `concurrency: { group: prod-deploy, cancel-in-progress: false }`
- **B.** `concurrency: { group: prod-deploy, cancel-in-progress: true }`
- **C.** `strategy: max-parallel: 1`
- **D.** `timeout-minutes: 1`

### Q17 (D3)
An Azure Pipelines run that produced a production release must be kept beyond the project's retention policy. What should you do?

- **A.** Increase the organization-wide retention to 10 years.
- **B.** Add a **retention lease** to the run (or select **Retain**).
- **C.** Copy the logs to a wiki.
- **D.** Disable retention for the project.

### Q18 (D3)
Developers must install public npm packages **through** your Azure Artifacts feed so that a copy is saved in the feed. What should you configure?

- **A.** An **upstream source** for npmjs.com on the feed, with developers' `.npmrc` pointing to the feed.
- **B.** A `@Release` view.
- **C.** GitHub Packages.
- **D.** A pipeline that downloads packages nightly.

### Q19 (D3)
An agentic workflow must open a GitHub issue with a summary of failed runs. The agent job must stay read-only. Which front-matter setting enables the write?

- **A.** `permissions: issues: write` on the agent job.
- **B.** A **`safe-outputs`** entry such as `create-issue:`.
- **C.** `strict: false`.
- **D.** A PAT stored as a repository secret.

### Q20 (D3)
An Azure Pipelines multi-stage pipeline must deploy the database schema **before** the API, and deploy the API to two regions **in parallel** after the database succeeds. How should you define the stages?

- **A.** `DeployDb`; `DeployApiEU` and `DeployApiUS` each with `dependsOn: DeployDb`.
- **B.** All three stages with `dependsOn: []`.
- **C.** `DeployApiEU` → `DeployApiUS` → `DeployDb` in sequence.
- **D.** One stage with three jobs and no `dependsOn`.

### Q21 (D4)
You connect your GitHub organization to **Microsoft Defender for Cloud DevOps security**. You want free posture recommendations now and secret findings later. Which statement is true?

- **A.** All DevOps findings, including secrets, are free in Foundational CSPM.
- **B.** **Foundational CSPM** (free) gives DevOps inventory and posture recommendations; secret and open-source dependency findings require **GitHub Advanced Security**.
- **C.** You must buy Defender CSPM before you can create the connector.
- **D.** The connector works only for Azure DevOps.

### Q22 (D4)
An iOS build in Azure Pipelines needs a signing certificate (`.p12`) at build time. The file must not be in the repository, and only approved pipelines may use it. What should you use?

- **A.** A **secure file** in the pipeline library, authorized per pipeline, downloaded with `DownloadSecureFile@1`.
- **B.** Commit the file encrypted with a password stored in a variable.
- **C.** Store the file in a public blob container.
- **D.** Paste the base64 string into the YAML.

### Q23 (D4)
A script step in Azure Pipelines needs the secret variable `dbPassword`. How do you pass it safely?

- **A.** Reference `$(dbPassword)` on the command line of the script.
- **B.** Map it explicitly with `env: DB_PASSWORD: $(dbPassword)` and read the environment variable in the script.
- **C.** Secret variables are automatically available as environment variables.
- **D.** Echo it once so it's cached.

### Q24 (D5)
You use the **Azure Copilot Observability Agent**. Your team wants natural-language chat and investigations now, and autonomous background alert correlation later. What do you need to create **now**?

- **A.** Nothing for chat and investigations; an **Observability Agent resource** only when you enable autonomous operations.
- **B.** An Azure SRE Agent.
- **C.** A Log Analytics workspace per user.
- **D.** An Azure AI Foundry project.

### Q25 (D5)
Which KQL returns hourly p95 request duration for the last 24 hours, correctly weighted for sampled Application Insights data?

- **A.** `AppRequests | where TimeGenerated > ago(24h) | summarize percentile(DurationMs, 95) by bin(TimeGenerated, 1h)`
- **B.** `AppRequests | where TimeGenerated > ago(24h) | summarize percentilew(DurationMs, ItemCount, 95) by bin(TimeGenerated, 1h)`
- **C.** `AppRequests | summarize max(DurationMs) by bin(TimeGenerated, 1d)`
- **D.** `AppRequests | where TimeGenerated > ago(24h) | summarize avg(DurationMs) * 0.95 by bin(TimeGenerated, 1h)`

---

## Answer key

| Q | Answer | Domain → study-guide bullet | Why (and why not the others) | Source |
|---|---|---|---|---|
| 1 | **B** | D2 → *Implement branch policies and branch protection rules for GitHub Copilot* | Copilot cloud agent "prevents the user who asked Copilot cloud agent to create a pull request from approving it", which keeps the **Required approvals** rule meaningful. A: other people can approve. | [cloud agent risks and mitigations](https://docs.github.com/en/copilot/concepts/agents/cloud-agent/risks-and-mitigations) |
| 2 | **B** | D1 → *Configure MCP servers* / *Configure integration between Azure Boards and GitHub repositories by using MCP* | Cloud agent MCP config is JSON in repo settings, needs a `tools` list, reads secrets prefixed `COPILOT_MCP_`, and doesn't support OAuth remote servers, so use the local ADO server with auth set up in `copilot-setup-steps.yml`. A is VS Code only; D needs OAuth. | [configure MCP for cloud agent](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/configure-mcp-servers), [azure-devops-mcp](https://github.com/microsoft/azure-devops-mcp) |
| 3 | **B** | D4 → *Implement and manage secretless authentication in … GitHub Actions* | The job uses `environment: prod`, so the subject ends `:environment:prod`; repos created after 15 Jul 2026 use the immutable `OWNER@ID/REPO@ID` prefix. A/D are branch subjects (any job on `main` could sign in); C is the old name-based format. | [GitHub OIDC reference](https://docs.github.com/en/actions/reference/security/oidc) |
| 4 | **A, B** | D3 → *Design and implement checks and approvals by using YAML-based environments* | Required reviewers (up to 6 users/teams) + deployment branch rule `main`. Private repos on Enterprise Cloud support both. C delays but doesn't approve; E serialises runs. | [manage environments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments) |
| 5 | **B** | D3 → *Design a deployment strategy, including … canary* | Container Apps traffic splitting needs **multiple revision mode**; weights move traffic gradually between revisions. | [Container Apps traffic splitting](https://learn.microsoft.com/en-us/azure/container-apps/traffic-splitting) |
| 6 | **A** | D5 → *Deploy and configure Azure SRE Agent* / *Investigate and resolve issues raised by Azure SRE Agent* | Incident response plans **default to Autonomous**; Review makes the agent ask (Approve/Deny) before Azure infrastructure operations. C would stop all fixes, not ask. | [SRE Agent run modes](https://learn.microsoft.com/en-us/azure/sre-agent/run-modes) |
| 7 | **C** | D3 → *Implement tests in a pipeline, including … documenting test results* | `!cancelled()` runs after success or failure but not after cancellation; `always()` also runs when cancelled. | [expressions: status check functions](https://docs.github.com/en/actions/reference/workflows-and-actions/expressions) |
| 8 | **B** | D1 → *Document a project, including … code owners … by using AI-assisted tools* | "Order is important; the last matching pattern takes the most precedence." Always review Copilot-generated CODEOWNERS for ordering. | [about code owners](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners) |
| 9 | **A** | D1 → *Configure integration by using webhooks, MCP servers, and skills* | Service hooks push events (here `build.complete` filtered by status) to a Web Hooks consumer over HTTPS. B is polling; C/D don't call external systems. | [service hooks](https://learn.microsoft.com/en-us/azure/devops/service-hooks/overview?view=azure-devops), [webhooks](https://learn.microsoft.com/en-us/azure/devops/service-hooks/services/webhooks?view=azure-devops) |
| 10 | **B** | D5 → *Configure and collection and management GitHub Copilot agent logs* (sic, study guide wording) | Session logs show Copilot's reasoning and the tools it used; open them from the sessions list or the PR. | [manage and track agents](https://docs.github.com/en/copilot/how-tos/copilot-on-github/use-copilot-agents/manage-and-track-agents) |
| 11 | **A** | D1 → *Specify requirements and restrictions for agentic development, including agents, skills, and loops* | Skills live in `.github/skills/<name>/SKILL.md` with `name` + `description`, can bundle scripts, and load **when relevant**. B is always loaded; C runs code at lifecycle events. | [add skills](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/customize-cloud-agent/add-skills) |
| 12 | **B** | D2 → *Recover or remove specific data by using Git commands* | The reflog records where `HEAD` pointed; reset or branch to that SHA. C creates new commits; D rewrites history. | [git reflog](https://git-scm.com/docs/git-reflog) |
| 13 | **B** | D2 → *Create and configure Git hooks that automatically check code* | `.git/hooks` isn't versioned; `core.hooksPath` points Git at a versioned folder. Hooks remain client-side (enforce server-side with status checks). | [githooks](https://git-scm.com/docs/githooks) |
| 14 | **B** | D3 → *Design an Azure DevOps agent or GitHub runner infrastructure* | Larger runners support **Azure private networking** and are GitHub-hosted. A can't reach private endpoints; C is unmanaged and fragile. | [larger runners](https://docs.github.com/en/actions/concepts/runners/larger-runners) |
| 15 | **B** | D3 → *Create reusable pipeline elements, including … variables* | Cross-stage output: `stageDependencies.<stage>.<job>.outputs['<step>.<var>']`. A is the same-stage form. | [define variables: output variables](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/variables?view=azure-devops) |
| 16 | **A** | D3 → *Design and implement a strategy for job execution order, including parallelism* | A concurrency group with `cancel-in-progress: false` queues the newer run. B cancels the running deployment. C applies to matrix jobs in one run. | [control workflow concurrency](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency) |
| 17 | **B** | D3 → *Design and implement a retention strategy for pipeline artifacts and dependencies* | Retention leases (or **Retain**) keep a specific run regardless of policy; retention settings are project-level. | [retention policies](https://learn.microsoft.com/en-us/azure/devops/pipelines/policies/retention?view=azure-devops) |
| 18 | **A** | D3 → *Design and implement package feeds and views for local and upstream sources* | Upstream sources proxy and **save** public packages into the feed. B is for promotion. | [upstream sources](https://learn.microsoft.com/en-us/azure/devops/artifacts/concepts/upstream-sources?view=azure-devops) |
| 19 | **B** | D3 → *Design and implement GitHub Agentic Workflows* | Writes happen in a separate job through **safe outputs**; the agent job keeps read-only permissions. C weakens security and can't run on public repos. | [safe outputs](https://github.github.com/gh-aw/reference/safe-outputs/), [creating agentic workflows](https://docs.github.com/en/copilot/how-tos/github-agentic-workflows/creating-github-agentic-workflows) |
| 20 | **A** | D3 → *Design a pipeline to ensure that dependency deployments are reliably ordered* | `dependsOn` orders stages; two stages that depend on the same stage run in parallel. B runs everything at once. | [stages](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/stages?view=azure-devops) |
| 21 | **B** | D4 → *Connect Microsoft Defender for Cloud DevOps Security to other DevOps environments* | Foundational CSPM is free; secrets and OSS findings come from GHAS/GHAzDO. | [Defender DevOps support](https://learn.microsoft.com/en-us/azure/defender-for-cloud/devops-support), [GitHub quickstart](https://learn.microsoft.com/en-us/azure/defender-for-cloud/quickstart-onboard-github) |
| 22 | **A** | D4 → *Design and implement a strategy for managing sensitive information during deployment, including Azure Pipelines secure files* | Secure files are encrypted, kept out of source, and are protected resources (per-pipeline authorization, approvals). | [secure files](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/secure-files?view=azure-devops) |
| 23 | **B** | D4 → *Design Azure Pipelines and GitHub Actions to prevent leakage of sensitive information* | Secret variables aren't mapped into scripts automatically; map them with `env:` and never put them on the command line. | [secrets in Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/secrets?view=azure-devops), [set secret variables](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/set-secret-variables?view=azure-devops) |
| 24 | **A** | D5 → *Deploy and configure Azure Copilot Observability Agent* | Chat and investigations need no provisioning; create an agent resource **only** for autonomous operations (preview). | [Observability Agent overview](https://learn.microsoft.com/en-us/azure/azure-monitor/aiops/observability-agent-overview) |
| 25 | **B** | D5 → *Analyze application performance by using telemetry and instrumentation data* | `percentilew()` weights each row by `ItemCount`; `bin(TimeGenerated, 1h)` buckets by hour. A ignores sampling; D isn't a percentile. | [percentiles / percentilew](https://learn.microsoft.com/en-us/kusto/query/percentiles-aggregation-function?view=microsoft-fabric), [sampling](https://learn.microsoft.com/en-us/azure/azure-monitor/app/opentelemetry-sampling) |

**Score:** ___ / 25 (Q4 scores one point only if both letters are right). Combine with Mock 1: **≥ 40/50** ready; **34–39** fix the logged misses today; **< 34** spend Day 19 morning on the two weakest domains.
