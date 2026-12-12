# Day 19 Practice Questions: Final 30-question rapid fire

**Weighted by the study-guide domains** (11 Pipelines · 5 Processes · 5 Security · 5 Instrumentation · 4 Source control). Correct letters are spread evenly (A 8 · B 7 · C 7 · D 8). Closed book, about **90 seconds per question**, 45 minutes in total. Score 24 or more and you're exam-ready; otherwise re-read only the cheat-sheet lines of your two weakest domains and stop.

Sources: every answer links to the official documentation that supports it. Study-guide weights: [AZ-401 study guide](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/az-401).

---

## The 5 practice questions of the day (Q1–Q5, one per domain)

_Answer these five first. Everything from Q6 onward completes the 30._

### Q1 (Pipelines)
Four different YAML pipelines deploy to the Azure DevOps environment `prod`. Security requires a human approval before **any** pipeline deploys there, and you must **not** edit each pipeline's YAML. What do you configure?

- **A.** A `ManualValidation@1` task in every pipeline's deploy stage.
- **B.** A required-reviewers **branch policy** on `main`.
- **C.** An **Approvals** check on the `prod` environment.
- **D.** A **variable group** marked as secret and linked to the environment.

**Answer: C.** Approvals and checks are attached to the **environment** (a protected resource), so every pipeline run that targets it waits, without YAML changes. `ManualValidation@1` is a task that must be added to each pipeline (and run in an agentless job). A branch policy gates merges, not deployments. A variable group stores values, it doesn't gate anything. Sources: [approvals and checks](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops), [ManualValidation task](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/manual-validation-v1?view=azure-pipelines).

### Q2 (Security)
A GitHub Actions deploy job uses `environment: production` and signs in to Azure with `azure/login` and OIDC (no secrets). The Microsoft Entra federated credential uses the repository's default subject format. Which **subject suffix** must the credential contain?

- **A.** `:ref:refs/heads/main`
- **B.** `:pull_request`
- **C.** `:job:production`
- **D.** `:environment:production`

**Answer: D.** When a job references an environment, the OIDC `sub` claim ends with `environment:<name>`; only jobs **without** an environment get `ref:refs/heads/<branch>`, and `pull_request` is for PR-triggered runs. There is no `job:` suffix. A mismatch fails with `AADSTS700213`. New repositories can use the immutable prefix `repo:OWNER@ID/REPO@ID`, but the suffix rule is the same. Sources: [GitHub OIDC reference](https://docs.github.com/en/actions/reference/security/oidc), [Azure login from GitHub Actions](https://learn.microsoft.com/en-us/azure/developer/github/connect-from-azure-openid-connect).

### Q3 (Instrumentation)
Application Insights uses adaptive **sampling**. You need the **true number of failed requests** in the last hour from the `AppRequests` table. Which query is correct?

- **A.** `AppRequests | where TimeGenerated > ago(1h) and Success == false | summarize Failed = sum(ItemCount)`
- **B.** `AppRequests | where TimeGenerated > ago(1h) and Success == false | count`
- **C.** `AppRequests | where TimeGenerated > ago(1h) and Success == false | summarize dcount(OperationId)`
- **D.** `AppRequests | where TimeGenerated > ago(1h) and Success == false | summarize count() * 4`

**Answer: A.** With sampling, one stored row represents `ItemCount` original events, so you add up `ItemCount`. `count()` counts stored rows (too low), `dcount(OperationId)` counts distinct operations, and a fixed multiplier is wrong because adaptive sampling changes the rate. Sources: [sampling in Application Insights](https://learn.microsoft.com/en-us/azure/azure-monitor/app/sampling-classic-api), [summarize operator](https://learn.microsoft.com/en-us/kusto/query/summarize-operator?view=microsoft-fabric).

### Q4 (Processes)
You connect VS Code Copilot to the Azure DevOps **remote MCP server** (`https://mcp.dev.azure.com/{org}`). The agent may read work items and repos but must **never change anything**. What do you configure?

- **A.** Send **`X-MCP-Toolsets: wit`** to limit it to work item tools.
- **B.** Send the header **`X-MCP-Readonly: true`** with the server configuration.
- **C.** Remove the user's Basic license so writes fail.
- **D.** Add the server to the Copilot **cloud agent** settings with OAuth.

**Answer: B.** `X-MCP-Readonly: true` exposes only read tools. `X-MCP-Toolsets` selects *which areas* (for example `wit`, `repos`) but a toolset can still contain write tools. Removing a license breaks reads too. And the cloud agent doesn't support OAuth-based remote MCP servers. Sources: [Azure DevOps remote MCP server](https://learn.microsoft.com/en-us/azure/devops/mcp-server/remote-mcp-server?view=azure-devops), [configure MCP for the cloud agent](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/configure-mcp-servers).

### Q5 (Source control)
You must stop anyone from **deleting or moving** release tags that match `v*` in a GitHub repository. Which feature can do this?

- **A.** A **repository ruleset** that targets tags `v*` with the *restrict deletions* and *restrict updates* rules.
- **B.** A **branch protection rule** with the pattern `v*`.
- **C.** A **CODEOWNERS** entry for `v*`.
- **D.** A `.gitattributes` file that marks `v*` as protected.

**Answer: A.** Rulesets can target **branches or tags**; classic branch protection rules apply to branches only. CODEOWNERS assigns reviewers to files and `.gitattributes` has no protection feature. Sources: [about rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets), [available rules for rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets).

---

## Q6–Q30: the rest of the rapid fire

### Q6 (Pipelines)
Azure Pipelines agents must reach **private resources inside your virtual network**, scale automatically, and you want **minimal OS and image maintenance**. Which option fits best?

- **A.** Microsoft-hosted agents, with every Microsoft IP range allow-listed on your firewall.
- **B.** **Managed DevOps Pools** injected into your virtual network.
- **C.** A self-hosted VM that your team patches and rebuilds.
- **D.** A VM scale set agent pool built from a custom image your team maintains.

**Answer: B.** Managed DevOps Pools are Microsoft-managed pools of agents in **your Azure subscription**, can join your VNet, scale automatically and handle images and scaling for you. Hosted agents live outside your network, self-hosted VMs need patching, and scale set pools still require you to maintain the image and the scale set. Sources: [Managed DevOps Pools](https://learn.microsoft.com/en-us/azure/devops/managed-devops-pools/overview?view=azure-devops).

### Q7 (Pipelines)
Every pipeline that deploys to production must **extend a security-approved YAML template**. Where do you enforce that so a team can't skip it?

- **A.** A **Branch control** check on the environment.
- **B.** A `parameters:` block in the shared template.
- **C.** A variable group that contains the template path.
- **D.** A **Required template** check on the production environment (and on the service connection).

**Answer: D.** The *Required template* (`extends`) check fails a run whose YAML doesn't extend the approved template. Branch control restricts which **branches** can deploy. Template parameters don't force anyone to use the template, and a variable group is just data. Sources: [approvals and checks](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops), [secure pipelines with templates](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/templates?view=azure-devops).

### Q8 (Pipelines)
A CI pipeline should run **only** for commits to `main` that change files under `src/`. Which trigger is correct?

- **A.** `trigger: { branches: { include: [main] }, paths: { include: [src/*] } }`
- **B.** `pr: { branches: { include: [main] }, paths: { include: [src/*] } }`
- **C.** `trigger: { branches: { exclude: [main] }, paths: { include: [src/*] } }`
- **D.** `trigger: { branches: { include: [main] }, paths: { exclude: [src/*] } }`

**Answer: A.** `trigger:` is the CI trigger; `branches.include` limits it to `main` and `paths.include` limits it to changes under `src/`. The `pr:` block controls **pull-request validation** runs, not commits pushed to `main`. The other two exclude the wrong thing. Sources: [pipeline triggers](https://learn.microsoft.com/en-us/azure/devops/pipelines/build/triggers?view=azure-devops).

### Q9 (Pipelines)
A Node.js build spends 4 minutes restoring npm packages on every run. Which change speeds it up **without** a bigger agent?

- **A.** Run the job on a self-hosted agent with more CPU.
- **B.** Set `fetchDepth: 0` on the checkout step.
- **C.** Add the **`Cache@2`** task keyed on `package-lock.json` and cache the npm cache folder.
- **D.** Buy more parallel jobs.

**Answer: C.** Pipeline caching restores the downloaded packages when the lockfile hasn't changed (the **key** includes the lockfile hash). More CPU or parallel jobs doesn't remove the download, and `fetchDepth: 0` fetches the *full* history (slower, not faster). Sources: [pipeline caching](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/caching?view=azure-devops).

### Q10 (Pipelines)
Before the production approval, reviewers must **see exactly which Azure resources a Bicep deployment would change**. What do you run in a stage before the approval?

- **A.** `az bicep build` to compile to JSON.
- **B.** `az deployment group validate`, which checks the template is valid.
- **C.** `bicep lint` to check style rules.
- **D.** `az deployment group what-if` with the Bicep file.

**Answer: D.** `what-if` previews create/modify/delete results against the live resource group. `validate` and `lint`/`build` check correctness, not the *effect* on existing resources. Sources: [Bicep what-if](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deploy-what-if).

### Q11 (Pipelines)
An App Service web app needs **near-zero-downtime releases** and a **fast rollback**. Which approach fits?

- **A.** Deploy straight to the production slot after midnight.
- **B.** Deploy to a **staging slot**, warm it up, then **swap** into production; roll back by swapping again.
- **C.** Stop the app, deploy the package, then start it.
- **D.** Redeploy the previous build to production if the new one fails.

**Answer: B.** A slot swap routes traffic to an already-warmed instance, and the old version stays in the staging slot so swapping back is a quick rollback. The other options cause downtime or a slow rollback. Sources: [App Service staging slots](https://learn.microsoft.com/en-us/azure/app-service/deploy-staging-slots), [deployment jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/deployment-jobs?view=azure-devops).

### Q12 (Pipelines)
A multi-region YAML pipeline deploys West US → Central US → East US. West US fails on an unrelated issue, but a **hotfix** must reach Central US and East US now. What is the supported action?

- **A.** **Force-cancel** the run and start over.
- **B.** **Abandon** the run so it can be redeployed.
- **C.** Use **out-of-order stage execution** (*Run stage*) on the later stages; this needs the *Manage stage run order* permission.
- **D.** Edit the YAML to set `condition: always()` on every stage and re-run.

**Answer: C.** Out-of-order stage execution lets you skip ahead or bypass a failed stage (unless a stage is `isSkippable: false`, and the stage's `condition` is still evaluated). Force-cancel terminates all running work and abandons the run; abandon makes the run read-only so its stages can't be rerun; changing conditions is a code change that bypasses your normal controls. Sources: [Azure DevOps sprint 281 release notes](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/sprint-281-update).

### Q13 (Pipelines)
A **GitHub Agentic Workflow** (`gh aw`) must let the agent open an issue, but the agent job itself must stay **read-only**. What do you do?

- **A.** Declare **`safe-outputs: create-issue`** in the workflow's frontmatter and compile.
- **B.** Give the agent job `issues: write` permission.
- **C.** Store a personal access token in the workflow environment.
- **D.** Edit the generated `.lock.yml` to add a write step.

**Answer: A.** Agentic workflows run the agent with read-only permissions; any write goes through **safe outputs**, which a separate, permission-scoped job performs. Giving the agent write access or a PAT removes the guardrail, and the `.lock.yml` is generated by `gh aw compile` and overwritten on the next compile. Sources: [GitHub Agentic Workflows](https://github.github.com/gh-aw/).

### Q14 (Pipelines)
You promote tested package versions in an Azure Artifacts feed to production consumers **without rebuilding or republishing**. What do you use?

- **A.** Publish the package again to a new feed.
- **B.** Add an **upstream source** pointing to the dev feed.
- **C.** Tag the Git commit with `release`.
- **D.** Promote the package version to the **`@Release` feed view** and point consumers at that view.

**Answer: D.** Feed **views** (`@Local`, `@Prerelease`, `@Release`) expose a subset of versions of one feed; promoting a version to a view makes it visible to consumers of that view. Upstream sources pull packages *into* a feed; Git tags don't affect the package feed. Sources: [feed views](https://learn.microsoft.com/en-us/azure/devops/artifacts/concepts/views?view=azure-devops), [upstream sources](https://learn.microsoft.com/en-us/azure/devops/artifacts/concepts/upstream-sources?view=azure-devops).

### Q15 (Pipelines)
In a multi-stage pipeline, `Test_Linux` and `Test_Windows` must run **in parallel** after `Build`, and `Deploy` must start only when **both** pass. Which `dependsOn` is correct?

- **A.** `Test_Windows`: `dependsOn: Test_Linux`; `Deploy`: `dependsOn: Test_Windows`.
- **B.** `Test_Linux` and `Test_Windows`: `dependsOn: Build`; `Deploy`: `dependsOn: [Test_Linux, Test_Windows]`.
- **C.** All three stages: `dependsOn: []`.
- **D.** `Deploy`: `dependsOn: Build`; both test stages: `dependsOn: Deploy`.

**Answer: B.** Stages that depend on the same parent run in parallel; a stage with a list of dependencies waits for **all** of them (default condition `succeeded()`). Chaining the tests makes them sequential, and `dependsOn: []` removes ordering so Deploy could run first. Sources: [stages and dependencies](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/stages?view=azure-devops).

### Q16 (Processes)
A VP asks: *how long from the moment a customer request is logged as a work item until it is done?* Which Azure Boards measure answers this?

- **A.** **Lead time**.
- **B.** **Cycle time**.
- **C.** DORA **change lead time**.
- **D.** **Velocity**.

**Answer: A.** Lead time runs from work item **creation** to completion. Cycle time starts when work **begins** (first In Progress). DORA change lead time is **commit → production**. Velocity is points per sprint. Sources: [cycle time and lead time](https://learn.microsoft.com/en-us/azure/devops/report/dashboards/cycle-time-and-lead-time?view=azure-devops), [DORA metrics](https://dora.dev/guides/dora-metrics/).

### Q17 (Processes)
The Copilot **cloud agent's** MCP server needs an API key. Where and how do you provide it?

- **A.** Add a normal Actions secret named `API_KEY` and reference `$API_KEY`.
- **B.** Hard-code the key in the MCP configuration JSON.
- **C.** Add a secret in the repository's **`copilot` environment** named **`COPILOT_MCP_API_KEY`** and reference `$COPILOT_MCP_API_KEY` in the MCP JSON.
- **D.** Use an OAuth-based remote MCP server that asks the user to sign in.

**Answer: C.** Only **Agents secrets and variables whose names start with `COPILOT_MCP_`** (stored in the `copilot` environment) are available to the MCP configuration. Hard-coding a key leaks it, and the cloud agent doesn't support OAuth remote servers. Sources: [configure MCP servers for the cloud agent](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/configure-mcp-servers).

### Q18 (Processes)
You want Copilot to follow a rule **only for Bicep files** (for example, *always add `@description` to parameters*). Which file does that?

- **A.** `.github/copilot-instructions.md`, which applies to the whole repository.
- **B.** `.github/skills/bicep/SKILL.md`, which is loaded automatically for every request.
- **C.** `.gitattributes` with `*.bicep linguist-language=Bicep`.
- **D.** `.github/instructions/bicep.instructions.md` with front matter `applyTo: "**/*.bicep"`.

**Answer: D.** **Path-specific instructions** live in `.github/instructions/*.instructions.md` and use `applyTo` globs. `copilot-instructions.md` is repo-wide. Skills are loaded when relevant to a task, not for every request, and `.gitattributes` only affects language statistics. Sources: [repository custom instructions](https://docs.github.com/en/copilot/how-tos/configure-custom-instructions/add-repository-instructions).

### Q19 (Processes)
A repository's CODEOWNERS file contains these lines in order: `* @org/platform`, then `/infra/ @org/sre`, then `*.bicep @org/cloud`. A PR changes `/infra/main.bicep`. Who is the code owner?

- **A.** Only **@org/platform**.
- **B.** Only **@org/cloud**.
- **C.** Only **@org/sre**.
- **D.** All three teams.

**Answer: B.** In CODEOWNERS the **last matching pattern wins**, and owners from earlier matches are not added. `*.bicep` is the last line that matches `/infra/main.bicep`. Sources: [about code owners](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners).

### Q20 (Security)
One identity must be shared by a VM and an Azure Function so both read secrets from Key Vault, with **no credential to rotate** and a lifecycle independent of either resource. What do you create?

- **A.** A **system-assigned** managed identity on each resource.
- **B.** A **service principal** with a client secret stored in the app settings.
- **C.** A **user-assigned managed identity** with the *Key Vault Secrets User* role, assigned to both.
- **D.** A **service principal** with a certificate stored on the VM disk.

**Answer: C.** A user-assigned identity is a separate resource that can be attached to several resources and has no secret to manage. System-assigned identities are tied to one resource (two identities, deleted with it). Service principals need a secret or certificate that you must protect and rotate. Sources: [managed identities overview](https://learn.microsoft.com/en-us/entra/identity/managed-identities-azure-resources/overview).

### Q21 (Security)
You want **CodeQL code scanning** for an Azure Repos repository using **GitHub Advanced Security for Azure DevOps**. What do you add to the pipeline?

- **A.** **Enable Advanced Security** on the repo, then add the `AdvancedSecurity-Codeql-Init@1`, a build, and `AdvancedSecurity-Codeql-Analyze@1` tasks.
- **B.** Only turn on Microsoft Defender for Cloud; it runs CodeQL automatically.
- **C.** Use the GitHub `github/codeql-action` workflow inside Azure Pipelines.
- **D.** Enable secret scanning; it also runs CodeQL.

**Answer: A.** Code scanning in Azure Pipelines uses the **Init → build → Analyze** task sequence once Advanced Security is enabled for the repo. Defender for Cloud *connects* DevOps environments and shows findings, but doesn't replace the scanning tasks. The GitHub action is for GitHub Actions, and secret scanning is a different feature. Sources: [code scanning for GHAzDO](https://learn.microsoft.com/en-us/azure/devops/repos/security/github-advanced-security-code-scanning?view=azure-devops).

### Q22 (Security)
A workflow must automate tasks across **several repositories** with **short-lived, least-privilege** tokens that are not tied to a person. What is the best fit?

- **A.** A classic **personal access token** from an org owner.
- **B.** The workflow's **`GITHUB_TOKEN`**.
- **C.** A **deploy key** shared by the team.
- **D.** A **GitHub App**, using installation tokens.

**Answer: D.** A GitHub App has its own identity, fine-grained permissions and short-lived installation tokens, and can be installed on several repos. `GITHUB_TOKEN` is limited to the repository where the workflow runs, a classic PAT is long-lived and tied to a person, and a deploy key is a per-repo credential. Sources: [authenticate as a GitHub App](https://docs.github.com/en/apps/creating-github-apps/authenticating-with-a-github-app/about-authentication-with-a-github-app).

### Q23 (Security)
Secret scanning reports that a live cloud access key was committed to `main` two days ago. What is the **first** action?

- **A.** Delete the file in a new commit.
- **B.** **Revoke and rotate** the credential.
- **C.** Close the alert as a false positive.
- **D.** Rewrite history and force-push, then continue using the same key.

**Answer: B.** Anyone who cloned or saw the commit may have the key, so it must be treated as compromised: revoke/rotate first, then remove it from history if needed. A new commit doesn't remove it from history, and a rewrite doesn't un-leak it. Sources: [remediating a leaked secret](https://docs.github.com/en/code-security/secret-scanning/working-with-secret-scanning-and-push-protection/remediating-a-leaked-secret).

### Q24 (Instrumentation)
You need to see **which service calls which**, with failure rate and latency on each connection, across your microservices. Which Application Insights feature is built for that?

- **A.** **Live Metrics**.
- **B.** **Availability** tests.
- **C.** **Application Map**.
- **D.** **Usage** funnels.

**Answer: C.** Application Map draws the topology from distributed traces (requests and dependencies) and shows health per node and edge. Live Metrics is real-time counters, availability tests are synthetic pings, and funnels analyse user behaviour. Sources: [Application Map](https://learn.microsoft.com/en-us/azure/azure-monitor/app/app-map).

### Q25 (Instrumentation)
Pipeline results are exported to Log Analytics. You need an **email when the failure rate goes above 20 %**. Which setup is right?

- **A.** A **log search alert rule** on a KQL query that computes the failure rate, with an **action group** for the email.
- **B.** A **metric alert** on VM CPU percentage.
- **C.** An **Activity Log alert** for resource group deletions.
- **D.** An **Azure Advisor** recommendation.

**Answer: A.** Log search alerts run a KQL query on a schedule and fire when the result meets a threshold; an action group sends the notification. The others monitor unrelated signals. Sources: [create a log search alert rule](https://learn.microsoft.com/en-us/azure/azure-monitor/alerts/alerts-create-log-alert-rule).

### Q26 (Instrumentation)
Which KQL query gives the **number of failed runs per pipeline per day** from a `PipelineRuns` table (`TimeGenerated`, `Pipeline`, `Result`)?

- **A.** `PipelineRuns | where Result == "failed" | count`
- **B.** `PipelineRuns | summarize count() by Result`
- **C.** `PipelineRuns | project Pipeline, bin(TimeGenerated, 1d)`
- **D.** `PipelineRuns | summarize Failed = countif(Result == "failed") by Pipeline, bin(TimeGenerated, 1d)`

**Answer: D.** `countif` counts only matching rows and `bin(TimeGenerated, 1d)` buckets by day, grouped with the pipeline. The others return one total, a count by result with no time dimension, or no aggregation at all. Sources: [countif()](https://learn.microsoft.com/en-us/kusto/query/countif-aggregation-function?view=microsoft-fabric), [bin()](https://learn.microsoft.com/en-us/kusto/query/bin-function?view=microsoft-fabric).

### Q27 (Instrumentation)
You want an Azure DevOps dashboard that shows how long work items take from **start to finish** and the **trend of completed items**. Which widgets do you add?

- **A.** The **Burndown** widget only.
- **B.** The **Cycle Time** widget (and the **Lead Time** widget for creation-to-done).
- **C.** The **Build history** widget.
- **D.** The **Markdown** widget.

**Answer: B.** The Cycle Time and Lead Time widgets are Analytics-based and show how long work takes and the trend. Burndown shows remaining work in a sprint, and the others don't measure flow. Sources: [dashboard widget catalog](https://learn.microsoft.com/en-us/azure/devops/report/dashboards/widget-catalog?view=azure-devops), [cycle time and lead time](https://learn.microsoft.com/en-us/azure/devops/report/dashboards/cycle-time-and-lead-time?view=azure-devops).

### Q28 (Source control)
A secret was committed 20 commits ago and is in the history of a shared repository. After rotating the secret, how do you remove it from **all** history?

- **A.** Rewrite history with **`git filter-repo`** (or BFG), then force-push and have collaborators re-clone.
- **B.** `git revert` the commit that added it.
- **C.** `git commit --amend` on the latest commit.
- **D.** `git reset --soft HEAD~1`.

**Answer: A.** `filter-repo`/BFG rewrite **every** commit that contains the data. Revert adds a new commit and leaves the old one in history; amend and soft reset only touch the latest commit. Sources: [removing sensitive data from a repository](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository).

### Q29 (Source control)
Contoso (on **GitHub Enterprise Cloud**) migrates 40 repositories from Azure DevOps and wants **history, pull requests and work-item links** carried over, scripted in bulk. Which tool?

- **A.** `git clone --mirror` and `git push --mirror`, repo by repo.
- **B.** Azure Pipelines **mirror** task.
- **C.** Copy files into new repositories and commit.
- **D.** **GitHub Enterprise Importer**, using the `gh ado2gh` extension.

**Answer: D.** GEI migrates repositories **with PRs and metadata** and supports bulk scripts through `gh ado2gh`. A mirror push copies Git history only; copying files loses history. Sources: [migrating from Azure DevOps with GEI](https://docs.github.com/en/migrations/using-github-enterprise-importer/migrating-repositories-with-github-enterprise-importer/migrating-repositories-from-azure-devops-to-github-enterprise-cloud).

### Q30 (Source control)
You're halfway through a feature when an urgent hotfix lands. You don't want to stash, commit half-done work or clone the repo again. What do you use?

- **A.** `git stash` then `git switch`.
- **B.** A second `git clone` of the repository.
- **C.** `git worktree add ../hotfix hotfix/123`, which gives a second working folder on another branch.
- **D.** `git checkout -f hotfix/123`.

**Answer: C.** A **worktree** is an extra working directory linked to the same repository, so both branches stay checked out at once. Stash and force-checkout touch your current work, and a second clone duplicates the repository. Sources: [git worktree](https://git-scm.com/docs/git-worktree).
