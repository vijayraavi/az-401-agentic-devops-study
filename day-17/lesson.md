# Day 17 (Thu 10 Dec 2026): Revision: Pipelines re-drill (35–40%), instrumentation KQL top-up and weak-area review

**Revision day.** Today you consolidate the hardest Pipelines material from Days 8–11 into comparison tables, decision trees and exam traps. You re-run the hardest labs as one combined drill in each platform, top up KQL (the other half of the Instrumentation domain), and sweep the weak areas from the other domains.

Study-guide sections re-drilled, quoted as written ([AZ-401 study guide](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/az-401), last updated 13 Oct 2026, re-checked 10 Dec 2026):
- **Design and implement build and release pipelines (35–40%)**
  - *Design and implement Azure DevOps pipelines and GitHub Actions*: select a deployment automation solution; design and implement agent/runner infrastructure; integrate Azure Pipelines with GitHub repositories; develop pipelines in YAML by using GitHub Copilot; trigger rules; job execution order, parallelism and multi-stage pipelines; reusable pipeline elements; checks and approvals by using YAML-based environments; GitHub Agentic Workflows.
  - *Design and implement deployments*: blue-green, canary, ring, progressive exposure, feature flags, A/B testing; reliably ordered dependency deployments; minimising downtime (load balancing, slots and swap, rolling); hotfix path; resiliency; containers, binaries, scripts and database tasks.
  - *Design and implement infrastructure as code (IaC)*: IaC and configuration management strategy.
  - *Maintain Azure DevOps pipelines and GitHub Actions*: pipeline health (failure rate, duration, flaky tests); optimise cost, time, performance and reliability; retention.
- **Implement an instrumentation strategy (15–20%)**: *Interrogate logs by using natural language queries or basic Kusto Query Language (KQL) queries*, plus *Analyze application performance by using telemetry and instrumentation data*.
- **Weak-area sweep** (one table, Section 1.12): Boards traceability, success metrics, MCP, branching and rulesets, migration and Git recovery, packages and testing, WIF/OIDC, tokens, Key Vault, GHAS/GHAzDO and Defender for Cloud.

Time box: about 3 h. That's 50 min of concepts, about 1 h 50 min of labs, and 20 min for the cheat sheet and questions.

Lab assets reused:
- The Entra-backed Azure DevOps organization and project **`az401-lab`** (Day 1) with its repo `az401-lab`, and the free Microsoft-hosted parallel job (Day 6).
- Your public GitHub lab repo **`vijayraavi/az401-lab-app`** (Day 9) and GitHub CLI with the `gh aw` extension (Day 9).
- The WIF/OIDC patterns from Days 12, 15 and 16, and your MCT Azure subscription.

Today's **new, throwaway** resources (all removed by the cleanup sections):
- Resource group `rg-az401-day17` with one user-assigned identity `id-az401-d17` (the deployer) and two tiny identities that the pipelines deploy (`id-az401-d17-app-dev`, `id-az401-d17-app-prod`).
- Azure DevOps: branch `day17-revision`, service connection `sc-az401-d17-deploy`, environments `az401-d17-dev` / `az401-d17-prod`, pipeline `az401-day17-cicd`.
- GitHub (`az401-lab-app`): branch `day17-revision`, environments `day17-dev` / `day17-prod`, two workflows and one agentic workflow on that branch only.

> **Cost today (you run everything yourself; nothing was created, changed or deleted in your Azure subscription, Azure DevOps org or GitHub account while this lesson was written).**
> - **Azure: ₹0.** User-assigned managed identities have no charge, and ARM deployments and what-if are free ([managed identities overview: "no extra cost"](https://learn.microsoft.com/en-us/entra/identity/managed-identities-azure-resources/overview), [what-if](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deploy-what-if)). The Bicep template deploys **only** identities on purpose, so nothing bills by the hour.
> - **Azure DevOps: ₹0.** Two short runs on the free Microsoft-hosted job (1,800 min per month for private projects). A run waiting for an approval doesn't hold a parallel job ([parallel jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/licensing/concurrent-jobs?view=azure-devops)).
> - **GitHub: ₹0.** Standard GitHub-hosted runners are free in public repos ([Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions)). Lab D only **compiles** the agentic workflow; running it would consume Copilot AI credits from your Pro allowance, so it's optional.
> - **KQL drills: ₹0.** They run against Microsoft's public **demo workspace** with the `DEMO_KEY` API key, so you don't need your own workspace ([API access and authentication](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/api/access-api)).
>
> Expected total: **₹0**.

> **Note on the exam.** Most questions cover GA features; preview features can appear if they're commonly used ([study guide](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/az-401)). Status of today's items, verified 10 Dec 2026:
> - **GitHub Agentic Workflows**: GA since 28 Oct 2026 ([changelog](https://github.blog/changelog/2026-10-28-github-agentic-workflows-generally-available/)).
> - **Managed DevOps Pools**: GA ([overview](https://learn.microsoft.com/en-us/azure/devops/managed-devops-pools/overview?view=azure-devops)). The **GitHub-hosted Agents** pool in Azure DevOps is preview ([Sprint 275](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/pipelines/sprint-275-update)).
> - **Agentic Autofix in GHAzDO**: public preview ([Sprint 282](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/sprint-282-update)). **Azure DevOps integration with the GitHub Copilot app**: public preview ([Sprint 283](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/sprint-283-update)).

---

## 1. Concepts (revision)

### 1.1 Today's revision map

```mermaid
flowchart LR
    R["Day 17<br/>Revision"]:::root
    R --> P["PIPELINES 35–40%<br/>ADO vs Actions · agents/runners<br/>triggers · multi-stage · templates<br/>environments · deploy strategies<br/>Bicep · maintenance · gh aw"]:::pipe
    R --> K["KQL TOP-UP (½ day)<br/>summarize/bin · percentiles<br/>make-series · joins · ItemCount<br/>pipeline failure analysis"]:::kql
    R --> W["WEAK AREAS<br/>Boards & AB# · branching & rulesets<br/>WIF/OIDC · Key Vault · GHAS/GHAzDO"]:::weak
    P --> L1["Lab A · ADO<br/>template + approval + WIF"]:::ado
    P --> L2["Lab B · GitHub<br/>reusable workflow + reviewers + OIDC"]:::gh
    K --> L3["Lab C · KQL drills<br/>demo workspace"]:::kql
    P --> L4["Lab D · gh aw<br/>pipeline doctor (compile)"]:::ai
    classDef root fill:#2d3436,stroke:#000000,color:#ffffff
    classDef pipe fill:#0984e3,stroke:#074f8a,color:#ffffff
    classDef kql fill:#00b894,stroke:#006b56,color:#ffffff
    classDef weak fill:#e17055,stroke:#a04000,color:#ffffff
    classDef ado fill:#0078d4,stroke:#004e8c,color:#ffffff
    classDef gh fill:#24292f,stroke:#8b949e,color:#ffffff
    classDef ai fill:#6c5ce7,stroke:#3d2f9e,color:#ffffff
```

### 1.2 Azure Pipelines vs GitHub Actions: the side-by-side you must know cold

| Concept | Azure Pipelines (YAML) | GitHub Actions | Source |
|---|---|---|---|
| Hierarchy | stages → jobs → steps (tasks/scripts) | jobs → steps (no stages; model them as jobs + `needs`) | [stages](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/stages?view=azure-devops), [workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax) |
| Default order | stages **sequential**, jobs in a stage **parallel** | jobs **parallel** unless `needs:` | [stages](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/stages?view=azure-devops), [workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax) |
| Ordering keyword | `dependsOn` (`[]` = run in parallel) | `needs` | same |
| Default condition | `succeeded()`; a custom `condition` **replaces** it | `success()` is implied unless the `if:` uses a status function | [conditions](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/conditions?view=azure-devops), [expressions](https://docs.github.com/en/actions/reference/workflows-and-actions/expressions) |
| Compute | agent **pools**, capabilities/demands | runner **labels**/groups | [agents](https://learn.microsoft.com/en-us/azure/devops/pipelines/agents/agents?view=azure-devops), [runners](https://docs.github.com/en/actions/reference/runners/github-hosted-runners) |
| Reuse | `template:` (include), `extends:` (enforce), variable templates | reusable workflow (`workflow_call`), composite action | [templates](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/templates?view=azure-devops), [reuse workflows](https://docs.github.com/en/actions/how-tos/reuse-automations/reuse-workflows) |
| Gates | **environment** checks: Approval, Branch control, Required template, Business hours, Invoke REST/Function, Query Azure Monitor alerts, Exclusive lock | **environment** protection rules: required reviewers, wait timer, deployment branch/tag rules, custom protection rules | [approvals and checks](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops), [deployments and environments](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments) |
| Secretless Azure sign-in | ARM service connection with **workload identity federation** | `permissions: id-token: write` + `azure/login@v3` (OIDC) | [connect to Azure](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/connect-to-azure?view=azure-devops), [OIDC in Azure](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-azure) |
| Shared config | variable groups (can link to Key Vault), secure files | repo/org/environment **variables** and **secrets** | [variable groups](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/variable-groups?view=azure-devops), [variables](https://docs.github.com/en/actions/reference/workflows-and-actions/variables) |
| Classic UI | classic build/release still exist; **teach and use YAML** | YAML only | [classic vs YAML](https://learn.microsoft.com/en-us/azure/devops/pipelines/get-started/pipelines-get-started?view=azure-devops) |
| Pick it when | code outside GitHub, central templates, rich checks, test reporting, Azure Boards governance | code in GitHub, repo-native automation, Marketplace, Copilot cloud agent | [CAF toolchain](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/considerations/devops-toolchain) |

**Hybrid is legal:** a GitHub repo can be built by Azure Pipelines through the **Azure Pipelines GitHub App**. That gives you **Checks**, `/azp` comments and a pipeline identity. OAuth/PAT connections post statuses as **you** and have no Checks ([Build GitHub repositories](https://learn.microsoft.com/en-us/azure/devops/pipelines/repos/github?view=azure-devops)).

### 1.3 Agents and runners: decision tree and traps

```mermaid
flowchart TD
    S{"Where does the code<br/>and automation live?"}:::q
    S -->|"Azure DevOps (Azure Pipelines)"| A1{"Need VNet / private<br/>resources or bigger VMs?"}:::q
    S -->|"GitHub (Actions)"| G1{"Need private network,<br/>static IP or more CPU/GPU?"}:::q
    A1 -->|"No"| A2["Microsoft-hosted agents<br/>fresh VM per job · 2 vCPU/7 GB<br/>free tier 1 job, 1,800 min"]:::ms
    A1 -->|"Yes, and no VM patching"| A3["Managed DevOps Pools<br/>Azure VMs in MS subscription<br/>VNet · custom images · standby"]:::mdp
    A1 -->|"Yes, full control"| A4["Self-hosted agent (v5, .NET 10)<br/>you patch · free self-hosted job"]:::self
    G1 -->|"No"| G2["Standard GitHub-hosted<br/>free in public repos<br/>4 vCPU/16 GB public"]:::ms
    G1 -->|"Yes (Team/Enterprise Cloud)"| G3["Larger runners<br/>static IP · Azure private networking<br/>billed per minute, even public"]:::mdp
    G1 -->|"Yes, own hardware"| G4["Self-hosted runner<br/>--ephemeral · never on public repos"]:::self
    classDef q fill:#fdcb6e,stroke:#b7791f,color:#2d3436
    classDef ms fill:#00b894,stroke:#006b56,color:#ffffff
    classDef mdp fill:#0984e3,stroke:#074f8a,color:#ffffff
    classDef self fill:#e17055,stroke:#a04000,color:#ffffff
```

| Option | Key facts for the exam | Source |
|---|---|---|
| Microsoft-hosted agent | Fresh VM per job; 2 vCPU / 7 GB RAM / 14 GB disk, can't be resized; no VPN/ExpressRoute; IP ranges change weekly. Free tier: 1 job, 60 min per run, 1,800 min per month (private) | [hosted agents](https://learn.microsoft.com/en-us/azure/devops/pipelines/agents/hosted?view=azure-devops), [parallel jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/licensing/concurrent-jobs?view=azure-devops) |
| Self-hosted agent | You patch the host. Free self-hosted parallel job (+1 per Visual Studio Enterprise subscriber). Current agent releases are **v5.x on .NET 10** | [self-hosted Linux agent](https://learn.microsoft.com/en-us/azure/devops/pipelines/agents/linux-agent?view=azure-devops), [agent releases](https://github.com/microsoft/azure-pipelines-agent/releases) |
| **Managed DevOps Pools** | Evolution of VMSS agents: Microsoft runs the VMs, you get **VNet injection**, custom or hosted-equivalent images, stateful agents (≤ 7 days), standby agents (off by default), data disks. Needs `Microsoft.DevOpsInfrastructure` + `Microsoft.DevCenter`, a dev center + project. Billed as Azure compute **plus self-hosted parallel jobs**; *max agents* ≠ concurrency | [MDP overview](https://learn.microsoft.com/en-us/azure/devops/managed-devops-pools/overview?view=azure-devops), [MDP prerequisites](https://learn.microsoft.com/en-us/azure/devops/managed-devops-pools/prerequisites?view=azure-devops), [MDP pricing](https://learn.microsoft.com/en-us/azure/devops/managed-devops-pools/pricing?view=azure-devops) |
| GitHub-hosted standard runner | Free in public repos; `ubuntu-latest` = 4 vCPU / 16 GB in public repos (2 vCPU / 8 GB private) | [GitHub-hosted runners](https://docs.github.com/en/actions/reference/runners/github-hosted-runners) |
| GitHub **larger runner** | Team / Enterprise Cloud; more CPU/RAM/GPU, **static IP**, **Azure private networking**; billed per minute **even in public repos** | [larger runners](https://docs.github.com/en/actions/concepts/runners/larger-runners) |
| GitHub self-hosted runner | Prefer `--ephemeral`; don't use on public repos (fork PRs can run code on it) | [self-hosted runners](https://docs.github.com/en/actions/concepts/runners/self-hosted-runners), [secure use](https://docs.github.com/en/actions/reference/security/secure-use) |

**Exam traps**
- "Private endpoint / on-prem SQL / VNet-only resource" + "no VM patching" → **Managed DevOps Pools** (ADO) or **larger runners with Azure private networking** (GitHub). Not Microsoft-hosted ([MDP networking](https://learn.microsoft.com/en-us/azure/devops/managed-devops-pools/configure-networking?view=azure-devops), [private networking](https://docs.github.com/en/organizations/managing-organization-settings/about-azure-private-networking-for-github-hosted-runners-in-your-organization)).
- An ADO **parallel job is org-wide**, so buying "more agents" in a pool doesn't raise concurrency ([parallel jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/licensing/concurrent-jobs?view=azure-devops)).
- Copilot cloud agent sessions run on GitHub Actions; `copilot-setup-steps.yml` (one job named `copilot-setup-steps`, on the default branch) can pick larger or self-hosted runners ([customize the agent environment](https://docs.github.com/en/copilot/how-tos/use-copilot-agents/cloud-agent/customize-the-agent-environment)).

### 1.4 Trigger rules side by side

| Rule | Azure Pipelines | GitHub Actions | Source |
|---|---|---|---|
| CI default | no `trigger:` = **all branches**; writing one replaces the default; `trigger: none` disables | no default: only the events you list | [triggers (GitHub repos)](https://learn.microsoft.com/en-us/azure/devops/pipelines/repos/github?view=azure-devops), [events](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows) |
| Branch + path | include then exclude; paths are **case-sensitive**, no variables; branch **or** tag match fires | branch **and** path must match; never `paths` + `paths-ignore` together (use `!`); no path filters for tag pushes | same |
| PR | `pr:` only for **GitHub and Bitbucket Cloud**; Azure Repos uses a **build-validation branch policy** | `pull_request` (merge ref, safe default) vs `pull_request_target` (privileged, base context) | [pr schema](https://learn.microsoft.com/en-us/azure/devops/pipelines/yaml-schema/pr?view=azure-pipelines), [events](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows) |
| Schedule | cron in **UTC**, main YAML only, runs only if code changed since the last *successful* scheduled run unless `always: true`; UI schedules override YAML | cron UTC or `timezone:`, **default branch only**, ≥ 5 min, disabled after 60 days without activity (public) | [scheduled triggers](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/scheduled-triggers?view=azure-devops), [events](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows) |
| Chain pipelines | `resources.pipelines[].trigger` (set `trigger: none` on the downstream CI) | `workflow_run` (default branch, privileged) or `workflow_call` | [pipeline triggers](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/pipeline-triggers?view=azure-devops), [events](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows) |
| Skip | `[skip ci]` / `[skip azp]` / `***NO_CI***` | `[skip ci]` and variants | [triggers](https://learn.microsoft.com/en-us/azure/devops/pipelines/repos/github?view=azure-devops), [skipping runs](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/skip-workflow-runs) |
| Path-skipped required check | ADO: neutral status, accepted | GitHub: check stays **Pending** and blocks the merge | [protected branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches) |
| Manual | `az pipelines run`, runtime parameters | `workflow_dispatch` (file must be on the **default branch** to show) | [runtime parameters](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/runtime-parameters?view=azure-devops), [manually running a workflow](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/manually-run-a-workflow) |

### 1.5 Execution order, variables and reuse

**Expression timing** ([expressions](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/expressions?view=azure-devops), [runtime parameters](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/runtime-parameters?view=azure-devops)):

| Syntax | Evaluated | Use for | Trap |
|---|---|---|---|
| `${{ }}` | compile time | `parameters`, `if`/`each` insertion, template expansion | a removed stage **doesn't appear** in the run (not "skipped") |
| `$[ ]` | runtime | `condition`s, variables from `dependencies`/`stageDependencies` | only in variables and conditions |
| `$( )` | just before a task runs | macro in task inputs and scripts | stays literal if the variable doesn't exist |

**Output variables (the most-tested syntax)** ([expressions](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/expressions?view=azure-devops), [deployment jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/deployment-jobs?view=azure-devops)):

| From → to | Expression |
|---|---|
| Job → job, same stage | `$[ dependencies.Job1.outputs['step1.myVar'] ]` |
| Job → job in a later stage | `$[ stageDependencies.Stage1.Job1.outputs['step1.myVar'] ]` |
| Job → stage condition | `dependencies.Stage1.outputs['Job1.step1.myVar']` |
| **runOnce deployment job** → job, same stage | `$[ dependencies.Deploy.outputs['Deploy.step1.myVar'] ]` (job name twice) |
| runOnce deployment job with a resource | `…outputs['Deploy_<resource>.step1.myVar']` |
| canary / rolling | `…outputs['<hook>_<increment>.step.var']` / `…outputs['<hook>_<resource>.step.var']` |

Set it with `echo "##vso[task.setvariable variable=myVar;isOutput=true]value"` in a step that has a `name:`.

**Reuse: which construct?**

| Need | Azure Pipelines | GitHub Actions | Source |
|---|---|---|---|
| Include shared steps/jobs/stages | `- template: x.yml` with typed `parameters` | composite action (steps) or reusable workflow (jobs) | [templates](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/templates?view=azure-devops), [composite action](https://docs.github.com/en/actions/tutorials/create-actions/create-a-composite-action) |
| **Enforce** a structure | `extends:` + **Required template** check | no exact equivalent: a ruleset's **required status checks** make a named job (for example, from a reusable workflow) mandatory before merge | [template security](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/templates?view=azure-devops), [rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets) |
| Templates from another repo | `resources.repositories` + `template: x.yml@alias` (pin `ref`) | `uses: owner/repo/.github/workflows/x.yml@ref` | [templates](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/templates?view=azure-devops), [reuse workflows](https://docs.github.com/en/actions/how-tos/reuse-automations/reuse-workflows) |
| Shared values | variable templates, variable groups (authorize per pipeline) | configuration variables (repo/org/environment) | [variable groups](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/variable-groups?view=azure-devops), [variables](https://docs.github.com/en/actions/reference/workflows-and-actions/variables) |
| Task groups | **Classic only**, not YAML | n/a | [task groups](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/task-groups?view=azure-devops) |

**Reusable-workflow traps** ([reusable workflows reference](https://docs.github.com/en/actions/reference/workflows-and-actions/reusable-workflows)):
- The **calling** job allows only `name`, `uses`, `with`, `secrets`, `strategy`, `needs`, `if`, `concurrency`, `permissions`. **No `environment:`, no `runs-on`, no `steps`.** Put `environment:` on the **called** job.
- `permissions` passed down can only stay the same or be reduced; `env` at the caller isn't passed; use `secrets: inherit` or explicit secrets.
- Nesting is limited to 10 levels and 50 unique reusable workflows per run.
- Outputs flow from step → job `outputs` → `on.workflow_call.outputs` → caller `needs.<job>.outputs`.

### 1.6 Environments, approvals and checks

```mermaid
flowchart LR
    subgraph ADO["Azure Pipelines: stage targets environment az401-d17-prod"]
      direction LR
      S1["Static checks<br/>Branch control · Required template<br/>Evaluate artifact"]:::static --> S2["Pre-check approvals"]:::appr --> S3["Dynamic checks<br/>Approval · REST/Function<br/>Business hours · Query Monitor alerts"]:::dyn --> S4["Post-check approvals"]:::appr --> S5["Exclusive lock"]:::lock --> S6["Jobs run<br/>(no parallel job used while waiting)"]:::run
    end
    subgraph GH["GitHub Actions: job declares environment: day17-prod (every rule must pass)"]
      direction LR
      G0["Deployment branch/tag rules"]:::static --> G4["Job runs · env secrets/vars<br/>OIDC sub = …:environment:day17-prod"]:::run
      G1["Required reviewers (≤ 6, one approves)<br/>prevent self-review optional"]:::appr --> G4
      G2["Wait timer<br/>(1–43,200 min)"]:::dyn --> G4
      G3["Custom protection rules (≤ 6)"]:::dyn --> G4
    end
    classDef static fill:#636e72,stroke:#2d3436,color:#ffffff
    classDef appr fill:#fdcb6e,stroke:#b7791f,color:#2d3436
    classDef dyn fill:#0984e3,stroke:#074f8a,color:#ffffff
    classDef lock fill:#e17055,stroke:#a04000,color:#ffffff
    classDef run fill:#00b894,stroke:#006b56,color:#ffffff
```

| Behaviour | Azure Pipelines environment | GitHub environment | Source |
|---|---|---|---|
| What triggers the gate | a **deployment job** (`- deployment:` + `environment:`) or any stage using a protected resource | a job with `environment:` | [environments](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/environments?view=azure-devops), [deployments and environments](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments) |
| Missing environment | auto-created on first use, **no checks** | auto-created on first use, **no protection** | same |
| Approver group | **one** member of a group approves | ≤ 6 reviewers; **one** approval is enough | same |
| Timeout | approval not given within the check's **Timeout** → stage **skipped**; a rejection stops the stage | a run may wait up to **30 days** on environment approvals; wait timer 1–43,200 min | [approvals and checks](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops), [Actions limits](https://docs.github.com/en/actions/reference/limits), [deployments and environments](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments) |
| Plan limits | none | reviewers and wait timers on Free/Pro/Team need a **public** repo | [deployments and environments](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments) |
| One deployment at a time | **Exclusive lock** check + `lockBehavior: sequential \| runLatest` | `concurrency:` group + `cancel-in-progress: false` | [approvals and checks](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops), [concurrency](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency) |
| Health gate | **Query Azure Monitor alerts** check, **Invoke REST API / Azure Function** | custom deployment protection rule (GitHub App) | same |
| Cost while waiting | **no parallel job** consumed | no runner minutes consumed | [parallel jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/licensing/concurrent-jobs?view=azure-devops) |

**Exam traps:** checks live on the **resource** (environment, service connection, variable group, repo, secure file, agent pool), not in YAML, so a YAML author can't remove them. **Required template** is the static check to force `extends:` ([approvals and checks](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops)). Out-of-order stage runs need the **Manage stage run order** permission and are blocked by `isSkippable: false` ([Sprint 281](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/sprint-281-update)).

### 1.7 Deployment strategies: decision tree

```mermaid
flowchart TD
    Q{"What must the release do?"}:::q
    Q -->|"Switch ALL traffic at once,<br/>instant rollback"| BG["Blue-green<br/>slot swap · ACA labels"]:::bg
    Q -->|"Expose a small % of real users first"| CA["Canary<br/>slot traffic % · ACA weights<br/>deployment job canary: increments"]:::ca
    Q -->|"Internal → early adopters → everyone"| RI["Rings<br/>one stage/environment per ring<br/>checks between rings"]:::ri
    Q -->|"Turn a feature off without redeploying"| FF["Feature flag (kill switch)<br/>App Configuration"]:::ff
    Q -->|"Compare variants with telemetry"| AB["A/B test<br/>variant feature flags"]:::ff
    Q -->|"Update a fixed VM fleet in batches"| RO["Rolling<br/>strategy: rolling · maxParallel<br/>VM environments only"]:::ro
    Q -->|"Zero-downtime App Service"| SL["Staging slot + warm-up + swap<br/>Standard 5 · Premium 20 · Basic none"]:::bg
    classDef q fill:#fdcb6e,stroke:#b7791f,color:#2d3436
    classDef bg fill:#0984e3,stroke:#074f8a,color:#ffffff
    classDef ca fill:#00b894,stroke:#006b56,color:#ffffff
    classDef ri fill:#6c5ce7,stroke:#3d2f9e,color:#ffffff
    classDef ff fill:#e84393,stroke:#a3195b,color:#ffffff
    classDef ro fill:#e17055,stroke:#a04000,color:#ffffff
```

**Must-know details** ([safe deployment practices](https://learn.microsoft.com/en-us/devops/operate/safe-deployment-practices), [slots](https://learn.microsoft.com/en-us/azure/app-service/deploy-staging-slots), [deployment jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/deployment-jobs?view=azure-devops), [feature management](https://learn.microsoft.com/en-us/azure/azure-app-configuration/concept-feature-management), [Container Apps traffic splitting](https://learn.microsoft.com/en-us/azure/container-apps/traffic-splitting)):
- **Slot swap**: target's slot settings applied to the source → warm-up → routing switch. **Not swapped:** custom domains, TLS certs, scale, managed identity, VNet, IP restrictions. Sticky = *Deployment slot setting*. Auto swap isn't on Linux. **Rollback = swap again.**
- **Deployment job hooks:** `preDeploy` → `deploy` → `routeTraffic` → `postRouteTraffic` → `on: failure | success`. `runOnce` runs each hook once; `canary` runs deploy/route/postRoute per increment; `rolling` is for **VM environments** only. Deployment jobs **don't check out** the repo but **auto-download pipeline artifacts in `deploy`**.
- **Ordering dependencies:** deploy the **additive** DB change before the app, so swapping back still works; express it with `dependsOn` / `needs` ([stages](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/stages?view=azure-devops)).
- **Hotfix path:** `hotfix/*` branch through the **same** pipeline and gates, with a shorter canary via a runtime parameter. Never bypass checks.
- **Resiliency:** App Service health check (removes an instance after failed pings), Query Azure Monitor alerts gate, automatic rollback in `on: failure` ([health check](https://learn.microsoft.com/en-us/azure/app-service/monitor-instances-health-check)).
- **Deployment types and tasks:** containers `AzureContainerApps@1` / `KubernetesManifest@1`, binaries `AzureWebApp@1`, scripts `AzureCLI@2`, databases `SqlAzureDacpacDeployment@1`; GitHub `azure/login@v3` + `az` or `azure/webapps-deploy` ([AzureCLI@2](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/azure-cli-v2?view=azure-pipelines)).

### 1.8 IaC and configuration management

| Decision | Answer | Source |
|---|---|---|
| Preview changes | `az deployment group what-if` (or `--confirm-with-what-if`); can't evaluate `reference()`, `listKeys()`, secure params | [what-if](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deploy-what-if) |
| Clean up resources removed from the template | **deployment stacks** (`--action-on-unmanage deleteResources`), not Complete mode | [deployment stacks](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deployment-stacks) |
| Stop portal drift / deletes | stack `--deny-settings-mode denyDelete \| denyWriteAndDelete` | [deployment stacks](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deployment-stacks) |
| Quality gate | `az bicep lint` with `bicepconfig.json` rules at `level: error`; SARIF output for code scanning | [Bicep linter](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/linter) |
| Reusable modules | Azure Verified Modules `br/public:avm/res/...:<version>` (pin versions) | [modules](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/modules) |
| Pipeline pattern | lint/build **once** → artifact → what-if → **approval** → deploy the **same** artifact | [Bicep in Azure Pipelines](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/add-template-to-azure-pipelines), [Bicep + GitHub Actions](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deploy-github-actions) |
| App settings per environment | Azure App Configuration (labels, Key Vault references, feature flags); infra stays in Bicep | [App Configuration import task](https://learn.microsoft.com/en-us/azure/azure-app-configuration/azure-pipeline-import-task) |
| Guest OS configuration | Azure Machine Configuration (Automation State Configuration is retiring) | [Machine Configuration](https://learn.microsoft.com/en-us/azure/governance/machine-configuration/overview) |

### 1.9 Maintaining pipelines: health, cost and retention

| Signal / lever | Azure Pipelines | GitHub Actions | Source |
|---|---|---|---|
| Failure rate, duration | **Pipeline pass rate**, duration and test analytics reports; Analytics `PipelineRuns` OData | Actions **usage metrics** and **performance metrics** (org) | [pipeline reports](https://learn.microsoft.com/en-us/azure/devops/pipelines/reports/pipelinereport?view=azure-devops), [Actions metrics](https://docs.github.com/en/organizations/collaborating-with-groups-in-organizations/viewing-github-actions-metrics-for-your-organization) |
| Flaky tests | **flaky test detection** (system or custom) + test analytics | re-run failed jobs; detect with KQL (Lab C) | [flaky tests](https://learn.microsoft.com/en-us/azure/devops/pipelines/test/flaky-test-management?view=azure-devops) |
| Speed | `Cache@2`, parallel jobs/matrix, shallow fetch, path filters | `actions/cache`, matrix, `concurrency` + cancel-in-progress for PRs | [caching](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/caching?view=azure-devops), [dependency caching](https://docs.github.com/en/actions/reference/workflows-and-actions/dependency-caching) |
| Retention | **project-level** settings (runs, artifacts, PR runs); **no per-pipeline retention**; **retention leases** keep specific runs | repo/org setting (public 1–90 days, private 1–400); per-artifact `retention-days` ≤ the repo limit | [ADO retention](https://learn.microsoft.com/en-us/azure/devops/pipelines/policies/retention?view=azure-devops), [repo Actions settings](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/enabling-features-for-your-repository/managing-github-actions-settings-for-a-repository) |
| Alerts | notification *A build fails*, service hook `run-state-changed` | notifications for runs you triggered; `workflow_run` webhook | [service hook events](https://learn.microsoft.com/en-us/azure/devops/service-hooks/events?view=azure-devops), [notifications](https://docs.github.com/en/account-and-profile/managing-subscriptions-and-notifications-on-github/setting-up-notifications/configuring-notifications) |

### 1.10 GitHub Agentic Workflows recap (GA since 28 Oct 2026)

- You write **Markdown** (`.github/workflows/<name>.md`: YAML frontmatter + natural-language instructions). `gh aw compile` produces `<name>.lock.yml`. **Commit both**, never hand-edit the lock file, and recompile after changing the frontmatter ([how they work](https://github.github.com/gh-aw/introduction/how-they-work/), [GA changelog](https://github.blog/changelog/2026-10-28-github-agentic-workflows-generally-available/)).
- The **agent job is read-only**. Writes happen only through **safe outputs** (`create-issue`, `add-comment`, `create-pull-request`, …) in a separate job with its own scoped token, after a **threat-detection** job ([safe outputs](https://github.github.com/gh-aw/reference/safe-outputs/)).
- Frontmatter: `on`, `permissions`, `engine` (default `copilot`), `tools`, `network`, `safe-outputs`, `timeout-minutes` (default 20), `strict` (default true) ([frontmatter](https://github.github.com/gh-aw/reference/frontmatter/)).
- Auth on a personal repo: secret `COPILOT_GITHUB_TOKEN` = fine-grained PAT with **Copilot Requests: Read** ([auth](https://github.github.com/gh-aw/reference/auth/)).
- **Deterministic deploys stay in normal workflows**; agentic workflows add judgement (triage, CI-failure analysis, reports). Lab D's compiler run also caught a real rule: a `workflow_run` trigger **must** have `branches:` in strict mode.

### 1.11 KQL top-up (Instrumentation: the other half of the domain)

```mermaid
flowchart TD
    Q{"KQL question"}:::q
    Q -->|"How many / how slow per X?"| A["summarize count(), countif(),<br/>percentile(x, 95) by X"]:::op
    Q -->|"Trend over time"| B["summarize … by bin(TimeGenerated, 1h)<br/>| render timechart"]:::op
    Q -->|"Spikes / anomalies"| C["make-series … default=0 step 15m<br/>| series_decompose_anomalies()"]:::op
    Q -->|"Correlate two tables"| D["join kind=inner (…) on OperationId"]:::op
    Q -->|"Run-to-run (flaky, recovery)"| E["sort by … asc | extend next()/prev()"]:::op
    Q -->|"Sampled telemetry?"| F["sum(ItemCount) · percentilew(x, ItemCount, 95)"]:::warn
    classDef q fill:#fdcb6e,stroke:#b7791f,color:#2d3436
    classDef op fill:#00b894,stroke:#006b56,color:#ffffff
    classDef warn fill:#e17055,stroke:#a04000,color:#ffffff
```

| Move | Pattern | Source |
|---|---|---|
| Health per X | `summarize Requests = sum(ItemCount), Failed = sumif(ItemCount, Success == false), P95 = percentile(DurationMs, 95) by OperationName` | [summarize](https://learn.microsoft.com/en-us/kusto/query/summarize-operator?view=microsoft-fabric), [percentiles](https://learn.microsoft.com/en-us/kusto/query/percentiles-aggregation-function?view=microsoft-fabric) |
| Trend | `summarize … by bin(TimeGenerated, 1h) \| render timechart` | [bin()](https://learn.microsoft.com/en-us/kusto/query/bin-function?view=microsoft-fabric), [render](https://learn.microsoft.com/en-us/kusto/query/render-operator?view=microsoft-fabric) |
| Gaps as zero + anomalies | `make-series x = count() default = 0 on TimeGenerated step 15m \| extend (a, s, b) = series_decompose_anomalies(x, 1.5)` | [make-series](https://learn.microsoft.com/en-us/kusto/query/make-series-operator?view=microsoft-fabric), [series_decompose_anomalies](https://learn.microsoft.com/en-us/kusto/query/series-decompose-anomalies-function?view=microsoft-fabric) |
| Correlate | `AppRequests \| join kind=inner (AppExceptions) on OperationId` (default join kind is `innerunique`, which dedupes the left side) | [join](https://learn.microsoft.com/en-us/kusto/query/join-operator?view=microsoft-fabric) |
| Row-to-row | `sort by Pipeline asc, TimeGenerated asc \| extend NextResult = next(Result)` (needs a serialized, sorted set) | [next()](https://learn.microsoft.com/en-us/kusto/query/next-function?view=microsoft-fabric) |
| Latest per group | `summarize arg_max(TimeGenerated, *) by Pipeline` | [arg_max()](https://learn.microsoft.com/en-us/kusto/query/arg-max-aggregation-function?view=microsoft-fabric) |
| **Sampling** | each row stands for `ItemCount` items, so count with `sum(ItemCount)`, not `count()`; weighted percentile `percentilew(DurationMs, ItemCount, 95)` | [sampling](https://learn.microsoft.com/en-us/azure/azure-monitor/app/opentelemetry-sampling), [percentiles](https://learn.microsoft.com/en-us/kusto/query/percentiles-aggregation-function?view=microsoft-fabric) |
| Schemas | classic `requests/duration/success/operation_Id` ↔ workspace `AppRequests/DurationMs/Success/OperationId` | [workspace-based resources](https://learn.microsoft.com/en-us/azure/azure-monitor/app/convert-classic-resource) |
| Natural language | **Microsoft Copilot in Azure** generates example KQL from a prompt; the **Observability Agent** button in Log Analytics lets you chat with your data without writing KQL | [AIOps and agentic operations](https://learn.microsoft.com/en-us/azure/azure-monitor/aiops/aiops-and-agentic-operations), [Log Analytics overview](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/log-analytics-overview) |
| CLI | `az monitor log-analytics query --workspace <GUID> --analytics-query "<kql>"` · `az monitor app-insights query --apps <name> -g <rg> --analytics-query "<kql>"` | [az monitor log-analytics](https://learn.microsoft.com/en-us/cli/azure/monitor/log-analytics?view=azure-cli-latest), [az monitor app-insights](https://learn.microsoft.com/en-us/cli/azure/monitor/app-insights?view=azure-cli-latest) |

### 1.12 Weak-area sweep: one trap per line

| Domain | Trap (memorise the right answer) | Source |
|---|---|---|
| Processes | `AB#123` links from a commit message, PR **description** or issue description; a PR **title** or comment doesn't link. `Fixes AB#` transitions only on merge to the **default branch** | [link GitHub to Boards](https://learn.microsoft.com/en-us/azure/devops/boards/github/link-to-from-github?view=azure-devops) |
| Processes | **Lead time** = created → completed; **cycle time** = first In Progress → completed. DORA lead time for changes ≠ Boards lead time | [cycle and lead time](https://learn.microsoft.com/en-us/azure/devops/report/dashboards/cycle-time-and-lead-time?view=azure-devops), [DORA metrics](https://dora.dev/guides/dora-metrics/) |
| Processes | Azure DevOps **remote MCP server** `https://mcp.dev.azure.com/{org}` (Entra sign-in, toolsets, `X-MCP-Readonly`); GitHub remote MCP server for repos/issues/Actions | [ADO remote MCP](https://learn.microsoft.com/en-us/azure/devops/mcp-server/remote-mcp-server?view=azure-devops), [GitHub MCP server](https://github.com/github/github-mcp-server) |
| Source control | ADO **branch policies apply to the target branch**; GitHub: multiple rulesets layer and the **strictest wins**; Copilot code review is a comment, **not an approval** | [branch policies](https://learn.microsoft.com/en-us/azure/devops/repos/git/branch-policies?view=azure-devops), [rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets), [Copilot code reviews for Azure Repos](https://learn.microsoft.com/en-us/azure/devops/repos/git/copilot-code-reviews?view=azure-devops) |
| Source control | Copilot cloud agent PRs: the person who asked for the change **can't count as the approver**, and CI waits for **Approve and run workflows** | [cloud agent risks and mitigations](https://docs.github.com/en/copilot/concepts/agents/cloud-agent/risks-and-mitigations) |
| Source control | Purge a secret: **rotate first**, then `git filter-repo`, force-push, and contact support for cached views; `git revert` keeps it in history | [remove sensitive data](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository) |
| Source control | ADO → GitHub migration: GitHub Enterprise Importer (`gh ado2gh`) migrates Git history, pull requests (history, work-item links, attachments) and repo branch policies; **Azure Pipelines and Boards aren't migrated**, they integrate with GitHub instead | [GEI: about migrations from ADO](https://docs.github.com/en/migrations/using-github-enterprise-importer/migrating-from-azure-devops-to-github-enterprise-cloud/about-migrations-from-azure-devops-to-github-enterprise-cloud) |
| Packages/tests | Azure Artifacts **views** (`@Local`, `@Prerelease`, `@Release`) promote packages; **upstream sources** cache public packages; SemVer for libraries, CalVer for date-driven releases | [feed views](https://learn.microsoft.com/en-us/azure/devops/artifacts/concepts/views?view=azure-devops), [upstream sources](https://learn.microsoft.com/en-us/azure/devops/artifacts/concepts/upstream-sources?view=azure-devops) |
| Security | Prefer **managed identity** (Azure-hosted workload) → **WIF/OIDC** (pipelines) → certificate → secret. ADO WIF issuer is Entra by default; the `vstoken.dev.azure.com` issuer retires 1 Jul 2027 | [connect to Azure](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/connect-to-azure?view=azure-devops), [Sprint 276](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/sprint-276-update) |
| Security | GitHub OIDC subject: `…:environment:<env>` when the job uses an environment, else `…:ref:refs/heads/<branch>`; mismatch = `AADSTS700213`. Repos created after 15 Jul 2026 use immutable owner/repo IDs in the prefix, so read it from `GET /repos/{repo}/actions/oidc/customization/sub` | [OIDC reference](https://docs.github.com/en/actions/reference/security/oidc) |
| Security | `GITHUB_TOKEN` (per job, expires with the job) < GitHub App (1-hour installation token, survives leavers) < fine-grained PAT < classic PAT. ADO: global PATs stop working 27 Jan 2027; prefer Entra tokens | [GITHUB_TOKEN](https://docs.github.com/en/actions/concepts/security/github_token), [ADO PATs](https://learn.microsoft.com/en-us/azure/devops/organizations/accounts/use-personal-access-tokens-to-authenticate?view=azure-devops) |
| Security | Key Vault-linked variable group = **secrets only**, latest value at run time, no RBAC vault behind a private endpoint; `AzureKeyVault@2` with a narrow `SecretsFilter`; pipeline needs **Key Vault Secrets User** | [link variable groups to Key Vault](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/link-variable-groups-to-key-vaults?view=azure-devops), [AzureKeyVault@2](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/azure-key-vault-v2?view=azure-pipelines) |
| Security | Secrets reach ADO scripts **only via `env:`**; fork PR builds get no secrets; Actions masks secrets in logs, and **secret scanning of Actions workflow logs is GA** (8 Dec 2026) | [secrets in Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/secrets?view=azure-devops), [changelog](https://github.blog/changelog/2026-12-08-secret-scanning-alerts-for-github-actions-workflow-logs/) |
| Security | GHAzDO: **Secret Protection** and **Code Security** billed per active committer; PR gate via status check `NewHighAndCritical`. Defender for Cloud DevOps connectors: Foundational CSPM is free; secrets/OSS findings need GHAzDO/GHAS | [GHAzDO configure](https://learn.microsoft.com/en-us/azure/devops/repos/security/configure-github-advanced-security-features?view=azure-devops), [Defender DevOps support](https://learn.microsoft.com/en-us/azure/defender-for-cloud/devops-support) |

### 1.13 What changed recently (teach current features only)

| Date | Change | Why it matters | Source |
|---|---|---|---|
| Sprint 283 (Nov–Dec 2026) | Azure DevOps integration with the **GitHub Copilot app** (preview): agents work on **Azure Repos**, open PRs, *Agent Merge*; **Copilot Code Reviews for Azure Repos GA**; GHAzDO **malware alerts GA** | Copilot agents are no longer GitHub-only | [Sprint 283](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/sprint-283-update) |
| Sprint 282 | Azure DevOps plugin in **Microsoft Copilot Cowork**; **Agentic Autofix** (preview) drafts fix PRs for dependency and code-scanning alerts | AI-assisted remediation in ADO | [Sprint 282](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/sprint-282-update) |
| 8 Dec 2026 | **Secret scanning for Actions workflow logs GA** (`location:actions-logs`; alerts don't remove the secret, so rotate it) | leakage prevention in pipelines | [changelog](https://github.blog/changelog/2026-12-08-secret-scanning-alerts-for-github-actions-workflow-logs/) |
| 9 Dec 2026 | Severity filters for Copilot code review | review noise control | [changelog](https://github.blog/changelog/2026-12-09-filter-comments-by-severity-in-copilot-code-review-ga/) |
| 4 Dec 2026 | New GitHub Apps and OAuth apps require **expiring user tokens** | GitHub authentication design | [changelog](https://github.blog/changelog/2026-12-04-require-expiring-user-tokens-for-new-github-apps-and-oauth-apps-ga-ga/) |
| Nov 2026 | Azure Pipelines agent releases are **v5.x** (.NET 10) | self-hosted agent maintenance | [agent releases](https://github.com/microsoft/azure-pipelines-agent/releases) |

---

## 2. Hands-on labs: re-run the hardest labs as one combined drill (about 1 h 50 min, ₹0)

| Lab | What you re-drill | Where | Cost |
|---|---|---|---|
| 0 | Resource group + **deployer identity** `id-az401-d17` with **Contributor on the RG only** (shared by Labs A and B) | Azure | ₹0 |
| A | **WIF service connection** → environments `az401-d17-dev` / `az401-d17-prod` (**Approval** check) → pipeline `az401-day17-cicd`: Build (Bicep lint + build + artifact) → **stage template** used twice → **deployment jobs** (`runOnce`, what-if + deploy) → **output variable** read by a smoke job → compile-time optional prod stage → **Preview API** to see the expanded YAML | Azure DevOps + Azure | ₹0 |
| B | Environments `day17-dev` / `day17-prod` (**required reviewer**, branch rule, environment variables) → two **OIDC** federated credentials (environment subjects) → `day17-cicd` calls the **reusable workflow** `day17-deploy` twice (environment on the called job, `concurrency`, outputs) → approve with the REST API | GitHub + Azure | ₹0 |
| C | **KQL drills**: pipeline failure rate and p95 duration, flaky detection and time to recovery with `next()`, sampling-aware request health with `percentilew`, `bin` trends, `make-series` anomalies, request ↔ exception join, dependency p95 | Demo workspace (portal or REST) | ₹0 |
| D | **GitHub Agentic Workflow** "pipeline doctor": Markdown + frontmatter → `gh aw compile --strict` → `.lock.yml` (compile only) | GitHub | ₹0 (running it is optional and uses AI credits) |

**Recommended order:** 0 → A → B → C → D. Labs A and B deploy the **same** Bicep file and the same identity names into the same RG. That's deliberate: the second platform's what-if shows `NoChange` or `Modify` instead of `Create`, which proves the deployments are idempotent.

```mermaid
flowchart LR
    subgraph L0["Lab 0 · Azure (₹0)"]
      RG["rg-az401-day17"]:::az
      UAMI["id-az401-d17<br/>Contributor on the RG only"]:::id
    end
    subgraph LA["Lab A · Azure DevOps"]
      A1["sc-az401-d17-deploy<br/>WIF service connection"]:::ado --> A2["az401-day17-cicd<br/>Build → Deploy_dev → Deploy_prod<br/>stage template"]:::ado
      A3["az401-d17-prod<br/>Approval check"]:::appr --> A2
    end
    subgraph LB["Lab B · GitHub (az401-lab-app)"]
      B1["day17-dev / day17-prod<br/>reviewer · branch rule · env vars"]:::appr --> B2["day17-cicd → day17-deploy<br/>reusable workflow · OIDC"]:::gh
    end
    subgraph LC["Lab C · KQL"]
      C1["Demo workspace<br/>AppRequests · AppDependencies · AppExceptions"]:::kql
      C2["Pipeline runs table<br/>(datatable stand-in)"]:::kql
    end
    subgraph LD["Lab D · gh aw"]
      D1["day17-pipeline-doctor.md<br/>→ .lock.yml (compile)"]:::ai
    end
    UAMI -. "federated credential (ADO issuer)" .-> A1
    UAMI -. "federated credentials (environment subjects)" .-> B2
    A2 -->|"id-az401-d17-app-dev/prod"| RG
    B2 -->|"same Bicep, same names"| RG
    B2 -. "failure → workflow_run" .-> D1
    classDef az fill:#74b9ff,stroke:#0984e3,color:#2d3436
    classDef id fill:#a29bfe,stroke:#6c5ce7,color:#2d3436
    classDef ado fill:#0078d4,stroke:#004e8c,color:#ffffff
    classDef gh fill:#24292f,stroke:#8b949e,color:#ffffff
    classDef appr fill:#fdcb6e,stroke:#b7791f,color:#2d3436
    classDef kql fill:#00b894,stroke:#006b56,color:#ffffff
    classDef ai fill:#6c5ce7,stroke:#3d2f9e,color:#ffffff
```

---

### Lab 0: Shared deployer identity (10 min, ₹0)

#### Lab 0 prerequisites

**Accounts and plans**

| Item | Needed for |
|---|---|
| Your MCT Azure subscription (₹8,000 monthly spending limit; today stays at ₹0) | Resource group and identities |
| The Microsoft Entra tenant that backs your Azure DevOps org (Day 1) | Same sign-in for Lab A |

**Tools and minimum versions**

| Tool | Minimum | Why |
|---|---|---|
| PowerShell | 7.4 (7.7.1 is current) | `pwsh` commands ([PowerShell releases](https://github.com/PowerShell/PowerShell/releases)) |
| Azure CLI | 2.61.0 (2.94.1 is current) | `az identity`, `az role assignment`, `az bicep`, `az deployment group what-if` ([Azure CLI releases](https://github.com/Azure/azure-cli/releases), [az identity](https://learn.microsoft.com/en-us/cli/azure/identity?view=azure-cli-latest)) |
| jq (bash only) | 1.6 | JSON bodies and parsing in bash |

**Required roles and permissions**

| Where | Role | Why |
|---|---|---|
| Subscription (or the new RG) | **Contributor** | Create the RG and the identity |
| Same scope | **Owner**, **User Access Administrator** or **Role Based Access Control Administrator** | Assign **Contributor** on the RG to the identity ([az role assignment](https://learn.microsoft.com/en-us/cli/azure/role/assignment?view=azure-cli-latest)) |
| Resource provider | `Microsoft.ManagedIdentity` registered | Identities |

**Sign-in and defaults**
- `az login` into the tenant that backs your Azure DevOps org; `az account set --subscription "<MCT subscription>"` if you have more than one.
- Region: **Central India**.

**Environment variables (Labs A and B reuse them, so keep the same terminal or re-run the first block)**

| PowerShell / bash | Value |
|---|---|
| `$env:WORK` / `WORK` | `~/az401-day17` (work folder) |
| `$env:LOC` / `LOC` | `centralindia` |
| `$env:RG` / `RG` | `rg-az401-day17` |
| `$env:UAMI` / `UAMI` | `id-az401-d17` |
| Set by the steps | `SUB_ID`, `SUB_NAME`, `TENANT_ID`, `RG_ID`, `CLIENT_ID`, `PRINCIPAL_ID` |

**Earlier labs this depends on:** none. Day 12 explains WIF/OIDC; Day 11 explains Bicep and what-if.

**Verify prerequisites**

**PowerShell**
```powershell
# Lab variables (work folder, region and names); New-Item creates the work folder if it's missing.
$env:WORK = "$HOME/az401-day17"; $env:LOC = "centralindia"; $env:RG = "rg-az401-day17"; $env:UAMI = "id-az401-d17"; New-Item -ItemType Directory -Force $env:WORK | Out-Null
# Tool versions: expect PowerShell 7.4+ and azure-cli 2.61+.
$PSVersionTable.PSVersion.ToString(); az version --query '"azure-cli"' -o tsv
# Signed-in account, tenant and subscription the CLI will use.
az account show --query "{user:user.name, tenant:tenantId, subscription:name}" -o table
# Resource provider state: expect Registered (register with: az provider register -n Microsoft.ManagedIdentity).
az provider show -n Microsoft.ManagedIdentity --query registrationState -o tsv
# The resource group name must be free (expect: false).
az group exists --name $env:RG
```

**Ubuntu (bash)**
```bash
# Lab variables (work folder, region and names); mkdir -p creates the work folder if it's missing.
export WORK="$HOME/az401-day17" LOC=centralindia RG=rg-az401-day17 UAMI=id-az401-d17; mkdir -p "$WORK"
# Tool versions: expect azure-cli 2.61+ and jq 1.6+.
az version --query '"azure-cli"' -o tsv; jq --version
# Signed-in account, tenant and subscription the CLI will use.
az account show --query "{user:user.name, tenant:tenantId, subscription:name}" -o table
# Resource provider state: expect Registered (register with: az provider register -n Microsoft.ManagedIdentity).
az provider show -n Microsoft.ManagedIdentity --query registrationState -o tsv
# The resource group name must be free (expect: false).
az group exists --name "$RG"
```

**Expected result:** versions at or above the minimums, your MCT subscription, `Registered` and `false`.

---

#### Step 0.1: Capture IDs and create the resource group (2 min)

**Goal:** IDs in variables and an empty, tagged resource group in Central India.
**Why:** one RG holds every Azure object today, so the final cleanup is one delete, and **Contributor on this RG** is the least-privilege scope for both pipelines ([az group](https://learn.microsoft.com/en-us/cli/azure/group?view=azure-cli-latest)).

**PowerShell**
```powershell
# Subscription ID, subscription name and tenant ID for the service connection and OIDC steps.
$env:SUB_ID = az account show --query id -o tsv; $env:SUB_NAME = az account show --query name -o tsv; $env:TENANT_ID = az account show --query tenantId -o tsv
# Create the lab RG with tags that say what it is and when to delete it; keep its ID for the role scope.
$env:RG_ID = az group create --name $env:RG --location $env:LOC --tags purpose=az401-day17 deleteAfter=2026-12-13 --query id -o tsv; $env:RG_ID
```

**Ubuntu (bash)**
```bash
# Subscription ID, subscription name and tenant ID for the service connection and OIDC steps.
export SUB_ID=$(az account show --query id -o tsv) SUB_NAME=$(az account show --query name -o tsv) TENANT_ID=$(az account show --query tenantId -o tsv)
# Create the lab RG with tags that say what it is and when to delete it; keep its ID for the role scope.
export RG_ID=$(az group create --name "$RG" --location "$LOC" --tags purpose=az401-day17 deleteAfter=2026-12-13 --query id -o tsv); echo "$RG_ID"
```

**Expected result:** `/subscriptions/<id>/resourceGroups/rg-az401-day17`.
**Portal path:** **Resource groups → rg-az401-day17 → Tags**.
**Common errors:** `AuthorizationFailed` means you lack Contributor at subscription scope; `LocationNotAvailableForResourceGroup` means a typo in `LOC`.

#### Step 0.2: Create the deployer identity and give it Contributor on the RG only (3 min)

**Goal:** user-assigned identity `id-az401-d17` with **Contributor** scoped to `rg-az401-day17`.
**Why:** *Choose between Microsoft Entra service principals and managed identities* and *implement secretless authentication*. A user-assigned managed identity can be the target of **federated identity credentials** from Azure DevOps and GitHub, so neither platform stores a secret ([workload identity federation](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation), [az identity federated-credential](https://learn.microsoft.com/en-us/cli/azure/identity/federated-credential?view=azure-cli-latest)). RG scope keeps the blast radius to today's lab.

**PowerShell**
```powershell
# Create the identity; keep its client ID (used to sign in) and principal ID (used for the role assignment).
$id = az identity create --name $env:UAMI --resource-group $env:RG --location $env:LOC --tags purpose=az401-day17 -o json | ConvertFrom-Json; $env:CLIENT_ID = $id.clientId; $env:PRINCIPAL_ID = $id.principalId
# Contributor on the lab RG only; --assignee-principal-type avoids a Graph lookup race for brand-new identities.
az role assignment create --assignee-object-id $env:PRINCIPAL_ID --assignee-principal-type ServicePrincipal --role Contributor --scope $env:RG_ID --query "{role:roleDefinitionName, scope:scope}" -o table
```

**Ubuntu (bash)**
```bash
# Create the identity; keep its client ID (used to sign in) and principal ID (used for the role assignment).
ID_JSON=$(az identity create --name "$UAMI" --resource-group "$RG" --location "$LOC" --tags purpose=az401-day17 -o json); export CLIENT_ID=$(jq -r .clientId <<<"$ID_JSON") PRINCIPAL_ID=$(jq -r .principalId <<<"$ID_JSON")
# Contributor on the lab RG only; --assignee-principal-type avoids a Graph lookup race for brand-new identities.
az role assignment create --assignee-object-id "$PRINCIPAL_ID" --assignee-principal-type ServicePrincipal --role Contributor --scope "$RG_ID" --query "{role:roleDefinitionName, scope:scope}" -o table
```

**Expected result:** a row `Contributor  /subscriptions/…/resourceGroups/rg-az401-day17`.
**Portal path:** **Managed Identities → id-az401-d17 → Azure role assignments**.
**Common errors:** `PrincipalNotFound` right after creation: wait 30 seconds and re-run the role assignment. `AuthorizationFailed … roleAssignments/write`: you need Owner, User Access Administrator or RBAC Administrator.

#### Verify Lab 0

**PowerShell**
```powershell
# The identity's role assignments (expect exactly one: Contributor on the lab RG).
az role assignment list --assignee $env:PRINCIPAL_ID --all --query "[].{role:roleDefinitionName, scope:scope}" -o table
# Both IDs are set in this shell (needed by Labs A and B).
"CLIENT_ID=$env:CLIENT_ID  SUB_ID=$env:SUB_ID  TENANT_ID=$env:TENANT_ID"
```

**Ubuntu (bash)**
```bash
# The identity's role assignments (expect exactly one: Contributor on the lab RG).
az role assignment list --assignee "$PRINCIPAL_ID" --all --query "[].{role:roleDefinitionName, scope:scope}" -o table
# Both IDs are set in this shell (needed by Labs A and B).
echo "CLIENT_ID=$CLIENT_ID  SUB_ID=$SUB_ID  TENANT_ID=$TENANT_ID"
```

**Expected result:** one Contributor row on `rg-az401-day17`, and three non-empty IDs.

#### Low-cost notes (Lab 0)
- Identities and role assignments are free. **Cleanup Lab 0** is at the very end, because Labs A and B use this identity.

---

### Lab A: Azure DevOps: template-based multi-stage pipeline with an environment approval and a WIF service connection (40 min, ₹0)

This re-runs the hardest parts of Days 9–12 in one pipeline: a **stage template** called twice, **deployment jobs** on two **environments**, an **Approval** check on prod, the runOnce **output-variable** syntax, a **compile-time** optional stage, Bicep **what-if** before deploy, and sign-in through **workload identity federation**.

#### Lab A prerequisites

**Accounts and plans**

| Item | Needed for |
|---|---|
| Entra-backed Azure DevOps org with project **`az401-lab`** and Azure Repos repo `az401-lab` (Day 1) | Repo, pipeline, service connection, environments |
| The free Microsoft-hosted parallel job (Day 6) | Pipeline runs |
| Lab 0 finished in this terminal (`CLIENT_ID`, `SUB_ID`, `SUB_NAME`, `TENANT_ID`, `RG`, `UAMI`) | Identity for WIF |

**Tools and minimum versions**

| Tool | Minimum | Why |
|---|---|---|
| Azure CLI + `azure-devops` extension | 2.61.0+ (latest extension) | `az devops service-endpoint`, `az pipelines`, and `az rest --resource` for Azure DevOps REST ([az pipelines](https://learn.microsoft.com/en-us/cli/azure/pipelines?view=azure-cli-latest), [az devops service-endpoint](https://learn.microsoft.com/en-us/cli/azure/devops/service-endpoint?view=azure-cli-latest)) |
| Git with Git Credential Manager | 2.40+ | Push to Azure Repos |
| VS Code (`code`) | any | Paste the YAML and Bicep |

**Required roles and permissions**

| Where | Role / permission | Why |
|---|---|---|
| Project `az401-lab` | **Project Administrators** (or Endpoint Creator + Creator on environments + pipeline create rights) | Service connection, environments, checks, pipeline, pipeline permissions ([environment security](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/environments?view=azure-devops)) |
| Azure | Nothing new: the identity already has Contributor on the RG (Lab 0) | — |

**Sign-in and defaults**
- Same `az login` as Lab 0, plus `az devops configure --defaults organization=https://dev.azure.com/<org> project=az401-lab` (verify block).
- Azure DevOps REST calls use `az rest --resource 499b84ac-1321-427f-aa17-267ca6975798`, which gets an **Entra token** for Azure DevOps, so no PAT is needed ([Entra tokens with CLI](https://learn.microsoft.com/en-us/azure/devops/cli/entra-tokens?view=azure-devops)).

**Environment variables (Lab A)**

| PowerShell / bash | Value |
|---|---|
| `$env:ORG` / `ORG` | your Azure DevOps org name |
| `$env:PROJ` / `PROJ` | `az401-lab` |
| `$env:BRANCH` / `BRANCH` | `day17-revision` |
| `$env:PIPE` / `PIPE` | `az401-day17-cicd` |
| `$env:SC` / `SC` | `sc-az401-d17-deploy` |
| Set by the steps | `PROJ_ID`, `SC_ID`, `WIF_ISSUER`, `WIF_SUBJECT`, `ENV_DEV`, `ENV_PROD`, `PIPE_ID`, `RUN_ID` |

**Earlier labs this depends on:** Day 1 (org, project, repo), Day 6 (hosted job), Day 9 (templates, environments, checks), Day 11 (Bicep, what-if), Day 12/16 (WIF automation), Lab 0.

**Verify prerequisites**

**PowerShell**
```powershell
# Lab A variables. Replace <org> with your Azure DevOps org name.
$env:ORG = "<org>"; $env:PROJ = "az401-lab"; $env:BRANCH = "day17-revision"; $env:PIPE = "az401-day17-cicd"; $env:SC = "sc-az401-d17-deploy"
# Install or upgrade the Azure DevOps extension, then pin the org and project defaults.
az extension add --name azure-devops --upgrade --only-show-errors; az devops configure --defaults organization="https://dev.azure.com/$env:ORG" project=$env:PROJ
# The project exists; keep its ID for the service connection body.
$env:PROJ_ID = az devops project show --project $env:PROJ --query id -o tsv; "PROJ_ID=$env:PROJ_ID"
# Lab 0 values are still in this shell (both should be non-empty).
"CLIENT_ID=$env:CLIENT_ID  SUB_ID=$env:SUB_ID"
# Names are free: no pipeline and no service connection with today's names (expect two empty lines).
az pipelines list --query "[?name=='$($env:PIPE)'].id" -o tsv; az devops service-endpoint list --query "[?name=='$($env:SC)'].id" -o tsv
```

**Ubuntu (bash)**
```bash
# Lab A variables. Replace <org> with your Azure DevOps org name.
export ORG="<org>" PROJ=az401-lab BRANCH=day17-revision PIPE=az401-day17-cicd SC=sc-az401-d17-deploy
# Install or upgrade the Azure DevOps extension, then pin the org and project defaults.
az extension add --name azure-devops --upgrade --only-show-errors; az devops configure --defaults organization="https://dev.azure.com/$ORG" project="$PROJ"
# The project exists; keep its ID for the service connection body.
export PROJ_ID=$(az devops project show --project "$PROJ" --query id -o tsv); echo "PROJ_ID=$PROJ_ID"
# Lab 0 values are still in this shell (both should be non-empty).
echo "CLIENT_ID=$CLIENT_ID  SUB_ID=$SUB_ID"
# Names are free: no pipeline and no service connection with today's names (expect two empty lines).
az pipelines list --query "[?name=='$PIPE'].id" -o tsv; az devops service-endpoint list --query "[?name=='$SC'].id" -o tsv
```

**Expected result:** a project GUID, both Lab 0 values, and two empty lines.

---

#### Step A1: Create the WIF service connection and its federated credential (5 min)

**Goal:** service connection `sc-az401-d17-deploy` (`WorkloadIdentityFederation`, `creationMode: Manual`) pointing at `id-az401-d17`, plus the matching federated credential.
**Why:** *Implement and manage Azure DevOps service connections* and *secretless authentication*. Azure DevOps generates the issuer and subject; the identity trusts exactly that pair, and no secret exists anywhere ([automate WIF service connections](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/automate-service-connections?view=azure-devops), [connect to Azure](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/connect-to-azure?view=azure-devops)).

**PowerShell**
```powershell
# Service connection body: AzureRM + WIF + Manual creation, the identity's client ID, one project reference, not shared.
@{ data = @{ subscriptionId = $env:SUB_ID; subscriptionName = $env:SUB_NAME; environment = "AzureCloud"; scopeLevel = "Subscription"; creationMode = "Manual" }; name = $env:SC; type = "AzureRM"; url = "https://management.azure.com/"; authorization = @{ scheme = "WorkloadIdentityFederation"; parameters = @{ tenantid = $env:TENANT_ID; serviceprincipalid = $env:CLIENT_ID } }; isShared = $false; isReady = $true; serviceEndpointProjectReferences = @(@{ projectReference = @{ id = $env:PROJ_ID; name = $env:PROJ }; name = $env:SC; description = "Day 17 deploy (Contributor on rg-az401-day17 only)" }) } | ConvertTo-Json -Depth 6 | Set-Content "$env:WORK/sc.json" -Encoding utf8NoBOM
# Create it and keep its ID, plus the issuer and subject Azure DevOps generated.
$out = az devops service-endpoint create --service-endpoint-configuration "$env:WORK/sc.json" -o json | ConvertFrom-Json; $env:SC_ID = $out.id; $env:WIF_ISSUER = $out.authorization.parameters.workloadIdentityFederationIssuer; $env:WIF_SUBJECT = $out.authorization.parameters.workloadIdentityFederationSubject
# Federated credential on the identity that trusts exactly this connection (audience is always api://AzureADTokenExchange).
az identity federated-credential create --name "fic-$env:SC" --identity-name $env:UAMI --resource-group $env:RG --issuer $env:WIF_ISSUER --subject $env:WIF_SUBJECT --audiences api://AzureADTokenExchange --query "{name:name, subject:subject}" -o table
```

**Ubuntu (bash)**
```bash
# Service connection body: AzureRM + WIF + Manual creation, the identity's client ID, one project reference, not shared.
jq -n --arg sub "$SUB_ID" --arg subn "$SUB_NAME" --arg sc "$SC" --arg ten "$TENANT_ID" --arg cid "$CLIENT_ID" --arg pid "$PROJ_ID" --arg proj "$PROJ" '{data:{subscriptionId:$sub, subscriptionName:$subn, environment:"AzureCloud", scopeLevel:"Subscription", creationMode:"Manual"}, name:$sc, type:"AzureRM", url:"https://management.azure.com/", authorization:{scheme:"WorkloadIdentityFederation", parameters:{tenantid:$ten, serviceprincipalid:$cid}}, isShared:false, isReady:true, serviceEndpointProjectReferences:[{projectReference:{id:$pid, name:$proj}, name:$sc, description:"Day 17 deploy (Contributor on rg-az401-day17 only)"}]}' > "$WORK/sc.json"
# Create it and keep its ID, plus the issuer and subject Azure DevOps generated.
OUT=$(az devops service-endpoint create --service-endpoint-configuration "$WORK/sc.json" -o json); export SC_ID=$(jq -r .id <<<"$OUT") WIF_ISSUER=$(jq -r .authorization.parameters.workloadIdentityFederationIssuer <<<"$OUT") WIF_SUBJECT=$(jq -r .authorization.parameters.workloadIdentityFederationSubject <<<"$OUT")
# Federated credential on the identity that trusts exactly this connection (audience is always api://AzureADTokenExchange).
az identity federated-credential create --name "fic-$SC" --identity-name "$UAMI" --resource-group "$RG" --issuer "$WIF_ISSUER" --subject "$WIF_SUBJECT" --audiences api://AzureADTokenExchange --query "{name:name, subject:subject}" -o table
```

**Expected result:** a row `fic-sc-az401-d17-deploy` with the generated subject. Always read the subject from `workloadIdentityFederationSubject`; never type it.
**Portal path:** **Project settings → Service connections → sc-az401-d17-deploy** (*Workload identity federation*); **Managed Identities → id-az401-d17 → Federated credentials**.
**Common errors:** an empty issuer or subject: read them with `az devops service-endpoint show --id <SC_ID> --query authorization.parameters`. An identity holds at most **20** federated credentials ([workload identity federation considerations](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation-considerations)).

#### Step A2: Create both environments, then add an Approval check to prod (5 min)

**Goal:** environments `az401-d17-dev` (no checks) and `az401-d17-prod` with an **Approval** check (you as approver).
**Why:** *Design and implement checks and approvals by using YAML-based environments*. Creating environments **before** the first run means the check exists before anything can deploy; if the run auto-created them, they'd have **no checks** ([environments](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/environments?view=azure-devops), [REST Environments - Add](https://learn.microsoft.com/en-us/rest/api/azure/devops/distributedtask/environments/add?view=azure-devops-rest-7.1)).

**PowerShell**
```powershell
# Request bodies for the two environments (name + description), written to files to avoid JSON quoting problems.
@{ name = "az401-d17-dev"; description = "AZ-401 Day 17 dev (no checks)" } | ConvertTo-Json | Set-Content "$env:WORK/env-dev.json" -Encoding utf8NoBOM; @{ name = "az401-d17-prod"; description = "AZ-401 Day 17 prod (Approval check)" } | ConvertTo-Json | Set-Content "$env:WORK/env-prod.json" -Encoding utf8NoBOM
# POST distributedtask/environments with an Entra token for Azure DevOps; keep the numeric IDs.
$env:ENV_DEV = az rest --method post --url "https://dev.azure.com/$($env:ORG)/$($env:PROJ)/_apis/distributedtask/environments?api-version=7.1" --resource 499b84ac-1321-427f-aa17-267ca6975798 --headers "Content-Type=application/json" --body "@$env:WORK/env-dev.json" --query id -o tsv
# Same call for prod; then print both IDs.
$env:ENV_PROD = az rest --method post --url "https://dev.azure.com/$($env:ORG)/$($env:PROJ)/_apis/distributedtask/environments?api-version=7.1" --resource 499b84ac-1321-427f-aa17-267ca6975798 --headers "Content-Type=application/json" --body "@$env:WORK/env-prod.json" --query id -o tsv; "dev=$env:ENV_DEV prod=$env:ENV_PROD"
```

**Ubuntu (bash)**
```bash
# Request bodies for the two environments (name + description), written to files to avoid JSON quoting problems.
jq -n '{name:"az401-d17-dev", description:"AZ-401 Day 17 dev (no checks)"}' > "$WORK/env-dev.json"; jq -n '{name:"az401-d17-prod", description:"AZ-401 Day 17 prod (Approval check)"}' > "$WORK/env-prod.json"
# POST distributedtask/environments with an Entra token for Azure DevOps; keep the numeric IDs.
export ENV_DEV=$(az rest --method post --url "https://dev.azure.com/$ORG/$PROJ/_apis/distributedtask/environments?api-version=7.1" --resource 499b84ac-1321-427f-aa17-267ca6975798 --headers "Content-Type=application/json" --body "@$WORK/env-dev.json" --query id -o tsv)
# Same call for prod; then print both IDs.
export ENV_PROD=$(az rest --method post --url "https://dev.azure.com/$ORG/$PROJ/_apis/distributedtask/environments?api-version=7.1" --resource 499b84ac-1321-427f-aa17-267ca6975798 --headers "Content-Type=application/json" --body "@$WORK/env-prod.json" --query id -o tsv); echo "dev=$ENV_DEV prod=$ENV_PROD"
```

**Portal path (Approval):** **Pipelines → Environments → az401-d17-prod → ⋮ → Approvals and checks → + → Approvals → Next**, then:
- Approvers: *you*. Instructions: `Day 17: approve only if Deploy_dev's what-if and smoke test look right`.
- Leave *Allow approvers to approve their own runs* **checked** (you're the only approver).
- Timeout: `1` hour, then **Create**. If nobody approves within the timeout, the stage is **skipped** ([approvals and checks](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops)).

Verify the check:

**PowerShell**
```powershell
# List check configurations on the prod environment (type name + timeout in minutes); this API needs the preview version.
az rest --method get --url "https://dev.azure.com/$($env:ORG)/$($env:PROJ)/_apis/pipelines/checks/configurations?resourceType=environment&resourceId=$($env:ENV_PROD)&api-version=7.1-preview.1" --resource 499b84ac-1321-427f-aa17-267ca6975798 --query "value[].{id:id, type:type.name, timeoutMin:timeout}" -o table
```

**Ubuntu (bash)**
```bash
# List check configurations on the prod environment (type name + timeout in minutes); this API needs the preview version.
az rest --method get --url "https://dev.azure.com/$ORG/$PROJ/_apis/pipelines/checks/configurations?resourceType=environment&resourceId=$ENV_PROD&api-version=7.1-preview.1" --resource 499b84ac-1321-427f-aa17-267ca6975798 --query "value[].{id:id, type:type.name, timeoutMin:timeout}" -o table
```

**Expected result:** two numeric environment IDs, then one row of type `Approval` with timeout `60` ([REST Check Configurations - List](https://learn.microsoft.com/en-us/rest/api/azure/devops/approvalsandchecks/check-configurations/list?view=azure-devops-rest-7.1)).
**Common errors:** `409 … already exists`: an earlier run auto-created the environment; read its ID with `GET …/distributedtask/environments?name=az401-d17-prod&api-version=7.1`. An empty check list: you created the approval on the wrong environment.

#### Step A3: Add the Bicep file, the stage template and the pipeline on a branch (8 min)

**Goal:** `day17/infra/main.bicep`, `day17/templates/deploy-stage.yml` and `day17/azure-pipelines.yml` on branch `day17-revision`.
**Why:** *Create reusable pipeline elements, including YAML templates* and *job execution order … multi-stage pipelines*. One template, called twice with typed parameters, is the exam's favourite way to keep dev and prod identical ([templates](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/templates?view=azure-devops)).

**PowerShell**
```powershell
# Clone the Day 1 repo into the work folder (Git Credential Manager signs you in) and create the lab branch.
Set-Location $env:WORK; git clone "https://dev.azure.com/$env:ORG/$env:PROJ/_git/az401-lab" ado; Set-Location ado; git switch -c $env:BRANCH
# Create the folders and open the three files in VS Code; paste the contents below and save each one.
New-Item -ItemType Directory -Force day17/infra, day17/templates | Out-Null; code day17/infra/main.bicep day17/templates/deploy-stage.yml day17/azure-pipelines.yml
```

**Ubuntu (bash)**
```bash
# Clone the Day 1 repo into the work folder (Git Credential Manager signs you in) and create the lab branch.
cd "$WORK" && git clone "https://dev.azure.com/$ORG/$PROJ/_git/az401-lab" ado && cd ado && git switch -c "$BRANCH"
# Create the folders and open the three files in VS Code; paste the contents below and save each one.
mkdir -p day17/infra day17/templates && code day17/infra/main.bicep day17/templates/deploy-stage.yml day17/azure-pipelines.yml
```

`day17/infra/main.bicep` (Lab B uses the same file):
```bicep
// Day 17: a free, throwaway resource per environment so the pipeline has something real to what-if and deploy.
targetScope = 'resourceGroup'

@description('Environment short name; becomes part of the resource name and a tag.')
@allowed([
  'dev'
  'prod'
])
param envName string

@description('Region; defaults to the resource group location.')
param location string = resourceGroup().location

// A user-assigned managed identity costs nothing and deploys in seconds.
resource appIdentity 'Microsoft.ManagedIdentity/userAssignedIdentities@2023-01-31' = {
  name: 'id-az401-d17-app-${envName}'
  location: location
  tags: {
    purpose: 'az401-day17'
    env: envName
  }
}

@description('Name of the identity, read by the smoke test.')
output identityName string = appIdentity.name
```

`day17/templates/deploy-stage.yml`:
```yaml
# Stage template: one environment = one deployment job (runOnce) + a smoke job that reads the deployment's output variable.
parameters:
  # Typed parameters are validated at compile time; values limits envName to dev or prod.
  - name: envName
    type: string
    values:
      - dev
      - prod
  # Service connection name must be known at compile time, so it's a parameter, not a runtime variable.
  - name: serviceConnection
    type: string
  - name: resourceGroup
    type: string
  # object lets the caller pass a list of stage names.
  - name: dependsOn
    type: object
    default: []
  - name: condition
    type: string
    default: succeeded()

stages:
  - stage: Deploy_${{ parameters.envName }}
    displayName: Deploy ${{ parameters.envName }}
    dependsOn: ${{ parameters.dependsOn }}
    condition: ${{ parameters.condition }}
    jobs:
      # Deployment job: records history on the environment and triggers its checks (approval on prod).
      - deployment: Deploy
        displayName: What-if + deploy (${{ parameters.envName }})
        environment: az401-d17-${{ parameters.envName }}
        strategy:
          runOnce:
            deploy:
              steps:
                # WIF sign-in, what-if preview, then deploy the same compiled template; publish the identity name as an output.
                - task: AzureCLI@2
                  name: deployStep
                  displayName: What-if, then deploy
                  env:
                    TPL: $(Pipeline.Workspace)/infra/main.json
                    RG: ${{ parameters.resourceGroup }}
                    ENV_NAME: ${{ parameters.envName }}
                    DEPLOY_NAME: day17-${{ parameters.envName }}-$(Build.BuildId)
                  inputs:
                    azureSubscription: ${{ parameters.serviceConnection }}
                    scriptType: bash
                    scriptLocation: inlineScript
                    inlineScript: |
                      set -euo pipefail
                      az deployment group what-if -g "$RG" -f "$TPL" -p envName="$ENV_NAME" --no-pretty-print --query "changes[].{change:changeType, resource:resourceId}" -o table
                      NAME=$(az deployment group create -g "$RG" -n "$DEPLOY_NAME" -f "$TPL" -p envName="$ENV_NAME" --query properties.outputs.identityName.value -o tsv)
                      echo "Deployed $NAME"
                      echo "##vso[task.setvariable variable=identityName;isOutput=true]$NAME"

      # Smoke job in the same stage: runOnce output syntax is <job>.<step>.<var>, read through dependencies.
      - job: Smoke
        dependsOn: Deploy
        variables:
          identityName: $[ dependencies.Deploy.outputs['Deploy.deployStep.identityName'] ]
        steps:
          # Nothing to build here, so skip the checkout.
          - checkout: none

          # Read the deployed identity back through the same WIF connection; fail if its env tag is wrong.
          - task: AzureCLI@2
            displayName: Smoke test the deployed resource
            env:
              RG: ${{ parameters.resourceGroup }}
              ENV_NAME: ${{ parameters.envName }}
              ID_NAME: $(identityName)
            inputs:
              azureSubscription: ${{ parameters.serviceConnection }}
              scriptType: bash
              scriptLocation: inlineScript
              inlineScript: |
                set -euo pipefail
                TAG=$(az identity show -g "$RG" -n "$ID_NAME" --query tags.env -o tsv)
                echo "identity=$ID_NAME env-tag=$TAG"
                test "$TAG" = "$ENV_NAME"
```

`day17/azure-pipelines.yml`:
```yaml
# Day 17 revision: Build (Bicep lint + build) -> Deploy_dev -> Deploy_prod (approval), one stage template, WIF service connection.
# CI trigger: only pushes to the lab branch that touch day17/ (paths are case-sensitive, no variables allowed).
trigger:
  branches:
    include:
      - day17-revision
  paths:
    include:
      - day17
# Azure Repos ignores pr:, PR validation comes from a build-validation branch policy, so say so explicitly.
pr: none

# Runtime parameter: false removes the prod stage at compile time (it isn't shown as skipped).
parameters:
  - name: deployProd
    displayName: Deploy to prod (needs approval)
    type: boolean
    default: true

# Free Microsoft-hosted Ubuntu agent (Day 6); every job below inherits it.
pool:
  vmImage: ubuntu-latest

stages:
  # Stage 1: lint and compile once, publish the compiled template as a pipeline artifact (build once, deploy many).
  - stage: Build
    jobs:
      - job: Bicep
        steps:
          # Check out the repo that holds day17/infra.
          - checkout: self

          # az bicep needs no Azure sign-in; lint fails the job on error-level rules; build writes ARM JSON.
          - script: |
              set -euo pipefail
              az bicep install
              az bicep lint --file day17/infra/main.bicep
              az bicep build --file day17/infra/main.bicep --outdir "$OUT_DIR"
            displayName: Lint and build Bicep
            env:
              OUT_DIR: $(Build.ArtifactStagingDirectory)/infra

          # Publish the compiled template; deployment jobs download it automatically in their deploy hook.
          - publish: $(Build.ArtifactStagingDirectory)/infra
            artifact: infra
            displayName: Publish infra artifact

  # Stage 2: dev, from the shared stage template (no checks on the dev environment).
  - template: templates/deploy-stage.yml
    parameters:
      envName: dev
      serviceConnection: sc-az401-d17-deploy
      resourceGroup: rg-az401-day17
      dependsOn:
        - Build

  # Stage 3: prod, compile-time optional; the az401-d17-prod environment's Approval check pauses it before any job starts.
  - ${{ if eq(parameters.deployProd, true) }}:
      - template: templates/deploy-stage.yml
        parameters:
          envName: prod
          serviceConnection: sc-az401-d17-deploy
          resourceGroup: rg-az401-day17
          dependsOn:
            - Deploy_dev
          # A custom condition replaces the default succeeded(), so keep succeeded() in it.
          condition: and(succeeded(), ne(variables['Build.Reason'], 'PullRequest'))
```

What to notice in the YAML (each point is an exam favourite):
- **Template parameters are typed** (`values: [dev, prod]`, `type: object`), so a typo fails at **compile time** ([template parameters](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/template-parameters?view=azure-devops)).
- `${{ if eq(parameters.deployProd, true) }}` **removes** the prod stage at compile time. It doesn't appear in the run at all, which is different from a skipped stage ([expressions](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/expressions?view=azure-devops)).
- The custom prod `condition` **keeps `succeeded()`**, because a custom condition replaces the default ([conditions](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/conditions?view=azure-devops)).
- The **deployment job** doesn't check out the repo but **downloads the `infra` artifact automatically** in its `deploy` hook to `$(Pipeline.Workspace)/infra` ([deployment jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/deployment-jobs?view=azure-devops)).
- The smoke job reads the runOnce output with **`dependencies.Deploy.outputs['Deploy.deployStep.identityName']`**: the job name appears **twice** (same doc).
- Values reach scripts through **`env:`**, which is also the only way secrets reach scripts ([secrets in Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/secrets?view=azure-devops)).
- `pr: none` is documentation only for Azure Repos: PR validation for Azure Repos comes from a **build-validation branch policy** ([pr schema](https://learn.microsoft.com/en-us/azure/devops/pipelines/yaml-schema/pr?view=azure-pipelines)).

**PowerShell**
```powershell
# Commit the three files and push the branch (no pipeline exists yet, so nothing runs).
git add day17; git commit -m "Day 17: Bicep + stage template + multi-stage pipeline"; git push -u origin $env:BRANCH
```

**Ubuntu (bash)**
```bash
# Commit the three files and push the branch (no pipeline exists yet, so nothing runs).
git add day17 && git commit -m "Day 17: Bicep + stage template + multi-stage pipeline" && git push -u origin "$BRANCH"
```

**Expected result:** **Repos → Branches** shows `day17-revision` with the three files.
**Common errors:** YAML indentation under `inlineScript: |` (every script line needs the same indent); a Bicep paste that lost its line breaks (`az bicep lint` fails in the Build stage).

#### Step A4: Create the pipeline, authorize it, and preview the expanded YAML without running (7 min)

**Goal:** pipeline `az401-day17-cicd`, authorized on the service connection and both environments **only for this pipeline**, plus the final expanded YAML for `deployProd=false`.
**Why:**
- Per-pipeline authorization is least privilege. Without it, the first run pauses with *This pipeline needs permission to access a resource* ([Pipeline Permissions - Update](https://learn.microsoft.com/en-us/rest/api/azure/devops/approvalsandchecks/pipeline-permissions/update-pipeline-permisions-for-resource?view=azure-devops-rest-7.1)).
- The **Preview** API expands templates and `${{ }}` expressions without running anything, which is the fastest way to prove what compile time does ([Pipelines - Preview](https://learn.microsoft.com/en-us/rest/api/azure/devops/pipelines/preview/preview?view=azure-devops-rest-7.1)).

**PowerShell**
```powershell
# Create the pipeline from the YAML on the branch without running it; keep its ID.
$env:PIPE_ID = az pipelines create --name $env:PIPE --repository az401-lab --repository-type tfsgit --branch $env:BRANCH --yml-path day17/azure-pipelines.yml --skip-first-run true --query id -o tsv; "PIPE_ID=$env:PIPE_ID"
# Body that authorizes only this pipeline (written to a file to avoid JSON quoting issues).
@{ pipelines = @(@{ id = [int]$env:PIPE_ID; authorized = $true }) } | ConvertTo-Json -Depth 3 | Set-Content "$env:WORK/permit.json" -Encoding utf8NoBOM
# PATCH Pipeline Permissions for the service connection (resource type "endpoint") and both environments.
foreach ($r in "endpoint/$env:SC_ID", "environment/$env:ENV_DEV", "environment/$env:ENV_PROD") { az rest --method patch --url "https://dev.azure.com/$($env:ORG)/$($env:PROJ)/_apis/pipelines/pipelinepermissions/$($r)?api-version=7.1-preview.1" --resource 499b84ac-1321-427f-aa17-267ca6975798 --headers "Content-Type=application/json" --body "@$env:WORK/permit.json" --query "resource.type" -o tsv }
# Preview body: no run, deployProd=false, YAML from the lab branch.
@{ previewRun = $true; templateParameters = @{ deployProd = "false" }; resources = @{ repositories = @{ self = @{ refName = "refs/heads/$env:BRANCH" } } } } | ConvertTo-Json -Depth 5 | Set-Content "$env:WORK/preview.json" -Encoding utf8NoBOM
# POST Preview, save the expanded YAML, and list its stages (expect Build and Deploy_dev only).
az rest --method post --url "https://dev.azure.com/$($env:ORG)/$($env:PROJ)/_apis/pipelines/$($env:PIPE_ID)/preview?api-version=7.1" --resource 499b84ac-1321-427f-aa17-267ca6975798 --headers "Content-Type=application/json" --body "@$env:WORK/preview.json" --query finalYaml -o tsv | Set-Content "$env:WORK/final.yml"; Select-String -Path "$env:WORK/final.yml" -Pattern "- stage:"
```

**Ubuntu (bash)**
```bash
# Create the pipeline from the YAML on the branch without running it; keep its ID.
export PIPE_ID=$(az pipelines create --name "$PIPE" --repository az401-lab --repository-type tfsgit --branch "$BRANCH" --yml-path day17/azure-pipelines.yml --skip-first-run true --query id -o tsv); echo "PIPE_ID=$PIPE_ID"
# Body that authorizes only this pipeline (written to a file to avoid JSON quoting issues).
jq -n --argjson id "$PIPE_ID" '{pipelines:[{id:$id, authorized:true}]}' > "$WORK/permit.json"
# PATCH Pipeline Permissions for the service connection (resource type "endpoint") and both environments.
for r in "endpoint/$SC_ID" "environment/$ENV_DEV" "environment/$ENV_PROD"; do az rest --method patch --url "https://dev.azure.com/$ORG/$PROJ/_apis/pipelines/pipelinepermissions/$r?api-version=7.1-preview.1" --resource 499b84ac-1321-427f-aa17-267ca6975798 --headers "Content-Type=application/json" --body "@$WORK/permit.json" --query "resource.type" -o tsv; done
# Preview body: no run, deployProd=false, YAML from the lab branch.
jq -n --arg ref "refs/heads/$BRANCH" '{previewRun:true, templateParameters:{deployProd:"false"}, resources:{repositories:{self:{refName:$ref}}}}' > "$WORK/preview.json"
# POST Preview, save the expanded YAML, and list its stages (expect Build and Deploy_dev only).
az rest --method post --url "https://dev.azure.com/$ORG/$PROJ/_apis/pipelines/$PIPE_ID/preview?api-version=7.1" --resource 499b84ac-1321-427f-aa17-267ca6975798 --headers "Content-Type=application/json" --body "@$WORK/preview.json" --query finalYaml -o tsv > "$WORK/final.yml"; grep -n -- "- stage:" "$WORK/final.yml"
```

**Expected result:** a pipeline ID; `endpoint`, `environment`, `environment`; then two stage lines, `Build` and `Deploy_dev`. `Deploy_prod` is absent because the compile-time `if` removed it. Open `final.yml` to see the template **inlined** with `envName` replaced.
**Portal path:** **Pipelines → az401-day17-cicd → ⋮ → Manage security** (pipeline), **Project settings → Service connections → sc-az401-d17-deploy → Security → Pipeline permissions**, **Environments → az401-d17-prod → Security**.
**Common errors:** `TF401019`/`VS800075` on Preview: the branch or YAML path is wrong. A `400` that mentions `deployProd`: template parameter values must be **strings** in the body.

#### Step A5: Run it, approve prod, then run once more without prod (12 min incl. runs)

**Goal:** run 1 goes Build → Deploy_dev → (approval) → Deploy_prod, all **succeeded**; run 2 with `deployProd=false` shows only two stages.
**Why:** this proves the approval gate, the deployment history on the environments, idempotent what-if (run 2 shows `NoChange`), and compile-time removal. A run that waits for approval holds **no parallel job** ([parallel jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/licensing/concurrent-jobs?view=azure-devops)).

**PowerShell**
```powershell
# Run 1 with the default parameters; keep the run ID.
$env:RUN_ID = az pipelines run --id $env:PIPE_ID --branch $env:BRANCH --query id -o tsv; "RUN_ID=$env:RUN_ID"
# Stage states from the build timeline (re-run this until Deploy_prod shows "pending": it's waiting for your approval).
az rest --method get --url "https://dev.azure.com/$($env:ORG)/$($env:PROJ)/_apis/build/builds/$($env:RUN_ID)/timeline?api-version=7.1" --resource 499b84ac-1321-427f-aa17-267ca6975798 --query "records[?type=='Stage'].{stage:identifier, name:name, state:state, result:result}" -o table
```

**Ubuntu (bash)**
```bash
# Run 1 with the default parameters; keep the run ID.
export RUN_ID=$(az pipelines run --id "$PIPE_ID" --branch "$BRANCH" --query id -o tsv); echo "RUN_ID=$RUN_ID"
# Stage states from the build timeline (re-run this until Deploy_prod shows "pending": it's waiting for your approval).
az rest --method get --url "https://dev.azure.com/$ORG/$PROJ/_apis/build/builds/$RUN_ID/timeline?api-version=7.1" --resource 499b84ac-1321-427f-aa17-267ca6975798 --query "records[?type=='Stage'].{stage:identifier, name:name, state:state, result:result}" -o table
```

**Approve (portal):** **Pipelines → az401-day17-cicd → run → Review** on the *Deploy prod* stage → read the instructions → **Approve**. Before approving, open **Deploy dev → What-if + deploy (dev) → What-if, then deploy**: the what-if table shows `Create` for `id-az401-d17-app-dev`, and the smoke job prints `identity=id-az401-d17-app-dev env-tag=dev`.

**PowerShell**
```powershell
# After approving and ~3 minutes, the run result should be "succeeded".
az pipelines runs show --id $env:RUN_ID --query "{id:id, status:status, result:result}" -o table
# Run 2: deployProd=false removes the prod stage at compile time; keep its ID and check the stages after ~3 minutes.
$env:RUN2_ID = az pipelines run --id $env:PIPE_ID --branch $env:BRANCH --parameters deployProd=false --query id -o tsv; "RUN2_ID=$env:RUN2_ID"
```

**Ubuntu (bash)**
```bash
# After approving and ~3 minutes, the run result should be "succeeded".
az pipelines runs show --id "$RUN_ID" --query "{id:id, status:status, result:result}" -o table
# Run 2: deployProd=false removes the prod stage at compile time; keep its ID and check the stages after ~3 minutes.
export RUN2_ID=$(az pipelines run --id "$PIPE_ID" --branch "$BRANCH" --parameters deployProd=false --query id -o tsv); echo "RUN2_ID=$RUN2_ID"
```

**Expected result:**
- Run 1: `Build`, `Deploy_dev`, `Deploy_prod` all `completed / succeeded`.
- Run 2: only `Build` and `Deploy_dev`, and the dev what-if now shows **`NoChange`** (or `Modify` if tags differ).

**Common errors:**
- `AADSTS700213: No matching federated identity record found`: the credential's subject doesn't match the connection; re-run Step A1's last command with the values from the connection.
- `AuthorizationFailed … Microsoft.Resources/deployments/write`: the identity's Contributor assignment hasn't propagated yet; wait 5 minutes and **Rerun failed jobs**.
- Run paused with *needs permission*: Step A4's authorization didn't apply; select **View → Permit**.
- `The deployment … template file not found`: the artifact name changed; the path must be `$(Pipeline.Workspace)/infra/main.json`.

#### Verify Lab A

**PowerShell**
```powershell
# Both deployed identities with their env tags (expect id-az401-d17-app-dev/dev and id-az401-d17-app-prod/prod).
az identity list -g $env:RG --query "[?starts_with(name,'id-az401-d17-app')].{name:name, env:tags.env}" -o table
# Deployment history recorded on the prod environment (stage, result, finish time).
az rest --method get --url "https://dev.azure.com/$($env:ORG)/$($env:PROJ)/_apis/distributedtask/environments/$($env:ENV_PROD)/environmentdeploymentrecords?api-version=7.1" --resource 499b84ac-1321-427f-aa17-267ca6975798 --query "value[].{stage:stageName, result:result, finished:finishTime}" -o table
```

**Ubuntu (bash)**
```bash
# Both deployed identities with their env tags (expect id-az401-d17-app-dev/dev and id-az401-d17-app-prod/prod).
az identity list -g "$RG" --query "[?starts_with(name,'id-az401-d17-app')].{name:name, env:tags.env}" -o table
# Deployment history recorded on the prod environment (stage, result, finish time).
az rest --method get --url "https://dev.azure.com/$ORG/$PROJ/_apis/distributedtask/environments/$ENV_PROD/environmentdeploymentrecords?api-version=7.1" --resource 499b84ac-1321-427f-aa17-267ca6975798 --query "value[].{stage:stageName, result:result, finished:finishTime}" -o table
```

**Expected result:** two identities, and one prod deployment record (`Deploy_prod`, `succeeded`) ([Environment Deployment Records - List](https://learn.microsoft.com/en-us/rest/api/azure/devops/distributedtask/environmentdeployment-records/list?view=azure-devops-rest-7.1)).

#### Cleanup Lab A (you run it when you're done; nothing was deleted for you)

Delete only what Lab A created. The two `id-az401-d17-app-*` identities stay until **Cleanup Lab 0**, because Lab B deploys them too.

**PowerShell**
```powershell
# Delete the pipeline definition (its run history goes with it).
az pipelines delete --id $env:PIPE_ID --yes
# Delete the service connection, then the federated credential that trusted it.
az devops service-endpoint delete --id $env:SC_ID --yes; az identity federated-credential delete --name "fic-$env:SC" --identity-name $env:UAMI --resource-group $env:RG --yes
# Delete both lab environments (their checks and deployment history go with them).
foreach ($e in $env:ENV_DEV, $env:ENV_PROD) { az rest --method delete --url "https://dev.azure.com/$($env:ORG)/$($env:PROJ)/_apis/distributedtask/environments/$($e)?api-version=7.1" --resource 499b84ac-1321-427f-aa17-267ca6975798 }
# Delete the lab branch on the server (the local clone stays; remove $WORK/ado if you like).
git -C "$env:WORK/ado" push origin --delete $env:BRANCH
```

**Ubuntu (bash)**
```bash
# Delete the pipeline definition (its run history goes with it).
az pipelines delete --id "$PIPE_ID" --yes
# Delete the service connection, then the federated credential that trusted it.
az devops service-endpoint delete --id "$SC_ID" --yes; az identity federated-credential delete --name "fic-$SC" --identity-name "$UAMI" --resource-group "$RG" --yes
# Delete both lab environments (their checks and deployment history go with them).
for e in "$ENV_DEV" "$ENV_PROD"; do az rest --method delete --url "https://dev.azure.com/$ORG/$PROJ/_apis/distributedtask/environments/$e?api-version=7.1" --resource 499b84ac-1321-427f-aa17-267ca6975798; done
# Delete the lab branch on the server (the local clone stays; remove $WORK/ado if you like).
git -C "$WORK/ado" push origin --delete "$BRANCH"
```

([REST Environments - Delete](https://learn.microsoft.com/en-us/rest/api/azure/devops/distributedtask/environments/delete?view=azure-devops-rest-7.1))

#### Low-cost notes (Lab A)
- Two runs use about 8–10 minutes of the free hosted job. Waiting for approval costs nothing.

---

### Lab B: GitHub: reusable deploy workflow with environment protection and OIDC (35 min, ₹0)

The GitHub twin of Lab A, re-running the hardest parts of Days 9, 10 and 12: a **reusable workflow** called twice, `environment:` on the **called** job, a **required reviewer** on prod, **OIDC** with environment subjects, `concurrency` per environment, and outputs passed back to the caller.

#### Lab B prerequisites

**Accounts and plans**

| Item | Needed for |
|---|---|
| GitHub account `vijayraavi` (Free plan + Copilot Pro) and the **public** repo `vijayraavi/az401-lab-app` (Day 9) | Required reviewers on a personal account need a **public** repo ([deployments and environments](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments)) |
| Lab 0 finished in this terminal (`CLIENT_ID`, `TENANT_ID`, `SUB_ID`, `RG`, `UAMI`) | OIDC identity |

**Tools and minimum versions**

| Tool | Minimum | Why |
|---|---|---|
| GitHub CLI | 2.40+ (2.106.1 is current) | `gh api`, `gh variable set --env`, `gh run` ([GitHub CLI releases](https://github.com/cli/cli/releases)) |
| Git | 2.40+ | Push the branch |
| Azure CLI | 2.61.0+ | Federated credentials |

**Required roles and permissions**

| Where | Role / permission | Why |
|---|---|---|
| `az401-lab-app` | **Owner/Admin** (it's your personal repo) | Environments, variables, reviewers |
| `gh auth` token | scopes `repo` and `workflow` (`gh auth refresh -s workflow` if missing) | Pushing files under `.github/workflows` needs `workflow` ([gh auth refresh](https://cli.github.com/manual/gh_auth_refresh)) |
| Azure | Owner/Contributor on `id-az401-d17` (you created it in Lab 0) | Federated credentials |

**Sign-in and defaults**
- `gh auth status` shows `vijayraavi`; same `az login` as Lab 0.

**Environment variables (Lab B)**

| PowerShell / bash | Value |
|---|---|
| `$env:GH_REPO` / `GH_REPO` | `vijayraavi/az401-lab-app` |
| `$env:BRANCH` / `BRANCH` | `day17-revision` |
| Set by the steps | `MY_ID`, `PREFIX`, `RUN_ID`, `PROD_ENV_ID` |

**Earlier labs this depends on:** Day 9 (environments, reusable workflows, `az401-lab-app`), Day 12 (OIDC), Lab 0.

**Verify prerequisites**

**PowerShell**
```powershell
# Lab B variables.
$env:GH_REPO = "vijayraavi/az401-lab-app"; $env:BRANCH = "day17-revision"
# GitHub CLI version and sign-in (expect 2.40+ and the token scopes, including repo and workflow).
gh --version | Select-Object -First 1; gh auth status
# The repo must be public (required reviewers on a personal account) and default to main.
gh repo view $env:GH_REPO --json visibility,defaultBranchRef --jq '"\(.visibility) \(.defaultBranchRef.name)"'
# No day17 environments yet (expect no output).
gh api "repos/$env:GH_REPO/environments" --jq '.environments[].name | select(startswith("day17"))'
```

**Ubuntu (bash)**
```bash
# Lab B variables.
export GH_REPO=vijayraavi/az401-lab-app BRANCH=day17-revision
# GitHub CLI version and sign-in (expect 2.40+ and the token scopes, including repo and workflow).
gh --version | head -1; gh auth status
# The repo must be public (required reviewers on a personal account) and default to main.
gh repo view "$GH_REPO" --json visibility,defaultBranchRef --jq '"\(.visibility) \(.defaultBranchRef.name)"'
# No day17 environments yet (expect no output).
gh api "repos/$GH_REPO/environments" --jq '.environments[].name | select(startswith("day17"))'
```

**Expected result:** `gh version 2.x`, logged in as `vijayraavi` with `repo` and `workflow` scopes, `PUBLIC main`, and no output for the last command.

---

#### Step B1: Create both environments with protection rules and variables (5 min)

**Goal:** `day17-dev` (branch rule only) and `day17-prod` (you as **required reviewer** + branch rule), each with four environment variables.
**Why:** *Design and implement checks and approvals by using YAML-based environments* (GitHub side). Creating the environments first matters: a workflow that references a missing environment **auto-creates it with no protection** ([deployments and environments](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments), [REST environments](https://docs.github.com/en/rest/deployments/environments)).

**PowerShell**
```powershell
# Your numeric GitHub user ID (reviewers are referenced by ID, not login).
$env:MY_ID = gh api user --jq .id
# day17-dev: custom deployment-branch policy, no reviewers.
@{ deployment_branch_policy = @{ protected_branches = $false; custom_branch_policies = $true } } | ConvertTo-Json -Depth 4 | gh api -X PUT "repos/$env:GH_REPO/environments/day17-dev" --input - --jq .name
# day17-prod: you as required reviewer (self-review allowed because you're the only reviewer) + custom branch policy.
@{ prevent_self_review = $false; reviewers = @(@{ type = "User"; id = [int64]$env:MY_ID }); deployment_branch_policy = @{ protected_branches = $false; custom_branch_policies = $true } } | ConvertTo-Json -Depth 5 | gh api -X PUT "repos/$env:GH_REPO/environments/day17-prod" --input - --jq '[.protection_rules[].type]'
# Allow deployments to both environments only from the lab branch.
foreach ($e in "day17-dev", "day17-prod") { gh api -X POST "repos/$env:GH_REPO/environments/$e/deployment-branch-policies" -f name=$env:BRANCH -f type=branch --jq .name }
# Environment variables: sign-in IDs and the RG. They aren't secrets, and only jobs that use the environment can read them as vars.*.
foreach ($e in "day17-dev", "day17-prod") { gh variable set AZURE_CLIENT_ID --env $e --body $env:CLIENT_ID --repo $env:GH_REPO; gh variable set AZURE_TENANT_ID --env $e --body $env:TENANT_ID --repo $env:GH_REPO; gh variable set AZURE_SUBSCRIPTION_ID --env $e --body $env:SUB_ID --repo $env:GH_REPO; gh variable set AZURE_RG --env $e --body $env:RG --repo $env:GH_REPO }
```

**Ubuntu (bash)**
```bash
# Your numeric GitHub user ID (reviewers are referenced by ID, not login).
export MY_ID=$(gh api user --jq .id)
# day17-dev: custom deployment-branch policy, no reviewers.
jq -n '{deployment_branch_policy:{protected_branches:false, custom_branch_policies:true}}' | gh api -X PUT "repos/$GH_REPO/environments/day17-dev" --input - --jq .name
# day17-prod: you as required reviewer (self-review allowed because you're the only reviewer) + custom branch policy.
jq -n --argjson id "$MY_ID" '{prevent_self_review:false, reviewers:[{type:"User", id:$id}], deployment_branch_policy:{protected_branches:false, custom_branch_policies:true}}' | gh api -X PUT "repos/$GH_REPO/environments/day17-prod" --input - --jq '[.protection_rules[].type]'
# Allow deployments to both environments only from the lab branch.
for e in day17-dev day17-prod; do gh api -X POST "repos/$GH_REPO/environments/$e/deployment-branch-policies" -f name="$BRANCH" -f type=branch --jq .name; done
# Environment variables: sign-in IDs and the RG. They aren't secrets, and only jobs that use the environment can read them as vars.*.
for e in day17-dev day17-prod; do gh variable set AZURE_CLIENT_ID --env "$e" --body "$CLIENT_ID" --repo "$GH_REPO"; gh variable set AZURE_TENANT_ID --env "$e" --body "$TENANT_ID" --repo "$GH_REPO"; gh variable set AZURE_SUBSCRIPTION_ID --env "$e" --body "$SUB_ID" --repo "$GH_REPO"; gh variable set AZURE_RG --env "$e" --body "$RG" --repo "$GH_REPO"; done
```

**Expected result:** `day17-dev`, then `["required_reviewers","branch_policy"]` (order may vary), then `day17-revision` twice, then eight ✓ lines.
**Portal path:** **GitHub → az401-lab-app → Settings → Environments → day17-prod** (reviewers, *Deployment branches and tags*, *Environment variables*).
**Common errors:** `422 … reviewers`: the ID must be a number, not your login. `HTTP 404`: the token lacks `repo` scope or the repo name is wrong ([REST deployment branch policies](https://docs.github.com/en/rest/deployments/branch-policies), [gh variable set](https://cli.github.com/manual/gh_variable_set)).

#### Step B2: Two OIDC federated credentials, one per environment subject (4 min)

**Goal:** credentials `fic-gh-day17-dev` and `fic-gh-day17-prod` on `id-az401-d17`.
**Why:** a job that uses an environment gets the subject **`<prefix>:environment:<name>`**, not the branch subject. `az401-lab-app` was created on 26 Nov 2026, after 15 Jul 2026, so its prefix contains **immutable owner and repo IDs**. Read it from the API instead of typing it ([OIDC reference](https://docs.github.com/en/actions/reference/security/oidc), [REST OIDC](https://docs.github.com/en/rest/actions/oidc)).

**PowerShell**
```powershell
# Read the repo's current subject-claim prefix (repo:OWNER@ID/REPO@ID for repos created after 15 Jul 2026).
$env:PREFIX = gh api "repos/$env:GH_REPO/actions/oidc/customization/sub" --jq .sub_claim_prefix; $env:PREFIX
# One federated credential per environment subject on the deployer identity.
foreach ($e in "dev", "prod") { az identity federated-credential create --name "fic-gh-day17-$e" --identity-name $env:UAMI --resource-group $env:RG --issuer https://token.actions.githubusercontent.com --subject "$($env:PREFIX):environment:day17-$e" --audiences api://AzureADTokenExchange --query "{name:name, subject:subject}" -o table }
```

**Ubuntu (bash)**
```bash
# Read the repo's current subject-claim prefix (repo:OWNER@ID/REPO@ID for repos created after 15 Jul 2026).
export PREFIX=$(gh api "repos/$GH_REPO/actions/oidc/customization/sub" --jq .sub_claim_prefix); echo "$PREFIX"
# One federated credential per environment subject on the deployer identity.
for e in dev prod; do az identity federated-credential create --name "fic-gh-day17-$e" --identity-name "$UAMI" --resource-group "$RG" --issuer https://token.actions.githubusercontent.com --subject "$PREFIX:environment:day17-$e" --audiences api://AzureADTokenExchange --query "{name:name, subject:subject}" -o table; done
```

**Expected result:** a prefix such as `repo:vijayraavi@<owner-id>/az401-lab-app@<repo-id>`, then two rows ending `:environment:day17-dev` and `:environment:day17-prod`.
**Portal path:** **Managed Identities → id-az401-d17 → Federated credentials** (you now have three: one Azure DevOps, two GitHub).
**Common errors:** an empty prefix: your `gh` is too old or not signed in. Later `AADSTS700213` in `azure/login`: compare the `sub` in the job's debug log with the credential subject.

#### Step B3: Add the Bicep file and both workflows on a branch, and push (6 min)

**Goal:** `day17-gh/infra/main.bicep`, `.github/workflows/day17-cicd.yml` (caller) and `.github/workflows/day17-deploy.yml` (reusable) on `day17-revision`.
**Why:** *Create reusable pipeline elements* and *job execution order* on GitHub. The push itself starts the run, because the `push` trigger with branch **and** path filters matches ([reuse workflows](https://docs.github.com/en/actions/how-tos/reuse-automations/reuse-workflows), [events](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows)). Action versions current on 10 Dec 2026: `actions/checkout@v7`, `actions/upload-artifact@v7`, `actions/download-artifact@v8`, `azure/login@v3` ([checkout](https://github.com/actions/checkout/releases), [upload-artifact](https://github.com/actions/upload-artifact/releases), [download-artifact](https://github.com/actions/download-artifact/releases), [azure/login](https://github.com/Azure/login/releases)).

**PowerShell**
```powershell
# Clone the lab repo into the work folder and create the lab branch from main.
Set-Location $env:WORK; gh repo clone $env:GH_REPO gh-lab; Set-Location gh-lab; git switch -c $env:BRANCH
# Create the folders, copy the Bicep file from Lab A (identical), and open both workflow files in VS Code; paste and save.
New-Item -ItemType Directory -Force day17-gh/infra, .github/workflows | Out-Null; Copy-Item "$env:WORK/ado/day17/infra/main.bicep" day17-gh/infra/; code .github/workflows/day17-cicd.yml .github/workflows/day17-deploy.yml
```

**Ubuntu (bash)**
```bash
# Clone the lab repo into the work folder and create the lab branch from main.
cd "$WORK" && gh repo clone "$GH_REPO" gh-lab && cd gh-lab && git switch -c "$BRANCH"
# Create the folders, copy the Bicep file from Lab A (identical), and open both workflow files in VS Code; paste and save.
mkdir -p day17-gh/infra .github/workflows && cp "$WORK/ado/day17/infra/main.bicep" day17-gh/infra/ && code .github/workflows/day17-cicd.yml .github/workflows/day17-deploy.yml
```

(If you skipped Lab A, create `day17-gh/infra/main.bicep` with the Bicep shown in Step A3.)

`.github/workflows/day17-cicd.yml`:
```yaml
# Day 17 revision (GitHub): build once -> reusable deploy to day17-dev -> reusable deploy to day17-prod (required reviewer).
name: day17-cicd

# Push trigger on the lab branch; branch AND path filters must both match. workflow_dispatch would only show once on the default branch.
on:
  push:
    branches: [day17-revision]
    paths:
      - 'day17-gh/**'
      - '.github/workflows/day17-cicd.yml'
      - '.github/workflows/day17-deploy.yml'

# Least privilege for every job; deploy jobs add id-token: write for OIDC.
permissions:
  contents: read

jobs:
  # Job 1: lint and compile Bicep once, upload the compiled template as an artifact (no Azure sign-in needed).
  build:
    runs-on: ubuntu-latest
    timeout-minutes: 10
    steps:
      # Check out the repo (day17-gh/infra).
      - uses: actions/checkout@v7

      # az is preinstalled on ubuntu-latest; lint fails on error-level rules; build writes ARM JSON.
      - name: Lint and build Bicep
        run: |
          set -euo pipefail
          az bicep install
          az bicep lint --file day17-gh/infra/main.bicep
          az bicep build --file day17-gh/infra/main.bicep --outdir out/infra

      # Keep the artifact for 3 days only (must be <= the repo's retention setting).
      - uses: actions/upload-artifact@v7
        with:
          name: infra
          path: out/infra
          retention-days: 3

  # Job 2: call the reusable workflow for dev. The caller can't set environment:, the called job does.
  deploy-dev:
    needs: build
    uses: ./.github/workflows/day17-deploy.yml
    with:
      environment: day17-dev
      env_name: dev
    # Permissions passed to a called workflow can only stay the same or shrink, so grant id-token here.
    permissions:
      contents: read
      id-token: write

  # Job 3: prod after dev; the day17-prod environment's required reviewer pauses it.
  deploy-prod:
    needs: deploy-dev
    uses: ./.github/workflows/day17-deploy.yml
    with:
      environment: day17-prod
      env_name: prod
    permissions:
      contents: read
      id-token: write

  # Job 4: read the reusable workflow outputs and write them to the run summary.
  summary:
    needs: [deploy-dev, deploy-prod]
    runs-on: ubuntu-latest
    timeout-minutes: 5
    steps:
      # Outputs come in through env:, never inlined into the script.
      - name: Write run summary
        env:
          DEV_ID: ${{ needs.deploy-dev.outputs.identity_name }}
          PROD_ID: ${{ needs.deploy-prod.outputs.identity_name }}
        run: |
          {
            echo "### Day 17 deployments"
            echo "- dev: $DEV_ID"
            echo "- prod: $PROD_ID"
          } >> "$GITHUB_STEP_SUMMARY"
```

`.github/workflows/day17-deploy.yml`:
```yaml
# Reusable deploy workflow: one environment per call; OIDC sign-in, what-if, deploy, smoke test, output.
name: day17-deploy (reusable)

# workflow_call makes this callable with jobs.<id>.uses; inputs are typed, outputs map from a job output.
on:
  workflow_call:
    inputs:
      environment:
        description: GitHub environment (day17-dev or day17-prod)
        type: string
        required: true
      env_name:
        description: Short name passed to Bicep (dev or prod)
        type: string
        required: true
    outputs:
      identity_name:
        description: Name of the deployed identity
        value: ${{ jobs.deploy.outputs.identity_name }}

permissions:
  contents: read

jobs:
  deploy:
    runs-on: ubuntu-latest
    timeout-minutes: 15
    # The environment: protection rules + environment variables + the OIDC subject ...:environment:<name>.
    environment: ${{ inputs.environment }}
    # One deployment per environment at a time; queue instead of cancelling a running deployment.
    concurrency:
      group: day17-${{ inputs.environment }}
      cancel-in-progress: false
    permissions:
      contents: read
      id-token: write
    outputs:
      identity_name: ${{ steps.deploy.outputs.identity_name }}
    env:
      RG: ${{ vars.AZURE_RG }}
      ENV_NAME: ${{ inputs.env_name }}
    steps:
      # Same workflow run as the caller, so the build job's artifact is available.
      - uses: actions/download-artifact@v8
        with:
          name: infra
          path: infra

      # OIDC sign-in with the user-assigned identity; IDs are environment variables, not secrets.
      - uses: azure/login@v3
        with:
          client-id: ${{ vars.AZURE_CLIENT_ID }}
          tenant-id: ${{ vars.AZURE_TENANT_ID }}
          subscription-id: ${{ vars.AZURE_SUBSCRIPTION_ID }}

      # Preview the change set before deploying (Create on the first run, NoChange afterwards).
      - name: What-if
        run: az deployment group what-if -g "$RG" -f infra/main.json -p envName="$ENV_NAME" --no-pretty-print --query "changes[].{change:changeType, resource:resourceId}" -o table

      # Deploy the same compiled template and expose the identity name as a step output.
      - name: Deploy
        id: deploy
        env:
          DEPLOY_NAME: day17-gh-${{ inputs.env_name }}-${{ github.run_id }}
        run: |
          set -euo pipefail
          NAME=$(az deployment group create -g "$RG" -n "$DEPLOY_NAME" -f infra/main.json -p envName="$ENV_NAME" --query properties.outputs.identityName.value -o tsv)
          echo "identity_name=$NAME" >> "$GITHUB_OUTPUT"

      # Smoke test: the deployed identity exists and carries the right env tag.
      - name: Smoke test
        env:
          ID_NAME: ${{ steps.deploy.outputs.identity_name }}
        run: |
          set -euo pipefail
          TAG=$(az identity show -g "$RG" -n "$ID_NAME" --query tags.env -o tsv)
          echo "identity=$ID_NAME env-tag=$TAG"
          test "$TAG" = "$ENV_NAME"
```

What to notice (exam favourites):
- The **calling** jobs (`deploy-dev`, `deploy-prod`) only use `uses`, `with`, `needs`, `permissions`. `environment:` lives on the **called** job, fed by an input ([reusable workflows reference](https://docs.github.com/en/actions/reference/workflows-and-actions/reusable-workflows)).
- The caller grants `id-token: write`. A called workflow can only keep or **reduce** permissions, so without it `azure/login` fails to get a token (same doc).
- The reusable workflow runs in the **same workflow run**, so `download-artifact` sees the `build` job's artifact.
- `concurrency` with `cancel-in-progress: false` queues a second deployment to the same environment instead of killing a running one ([concurrency](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency)).
- Outputs travel step → job `outputs` → `on.workflow_call.outputs` → `needs.deploy-dev.outputs.identity_name`, and enter scripts through `env:` (script-injection safe) ([secure use](https://docs.github.com/en/actions/reference/security/secure-use)).
- No `workflow_dispatch`: a manual trigger only appears once the file is on the **default branch** ([manually run a workflow](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/manually-run-a-workflow)).

**PowerShell**
```powershell
# Commit the Bicep file and both workflows, then push; the push trigger starts day17-cicd.
git add day17-gh .github/workflows/day17-cicd.yml .github/workflows/day17-deploy.yml; git commit -m "Day 17: reusable deploy workflow with environments and OIDC"; git push -u origin $env:BRANCH
```

**Ubuntu (bash)**
```bash
# Commit the Bicep file and both workflows, then push; the push trigger starts day17-cicd.
git add day17-gh .github/workflows/day17-cicd.yml .github/workflows/day17-deploy.yml && git commit -m "Day 17: reusable deploy workflow with environments and OIDC" && git push -u origin "$BRANCH"
```

**Expected result:** **Actions → day17-cicd** shows a new run on `day17-revision`.
**Common errors:** `refusing to allow an OAuth App to create or update workflow … without workflow scope`: run `gh auth refresh -s workflow` and push again.

#### Step B4: Watch dev, approve prod through the REST API, finish the run (10 min incl. runs)

**Goal:** `build` → `deploy-dev / deploy` succeed; `deploy-prod / deploy` waits for review; you approve it with the API; `summary` writes both identity names.
**Why:** *checks and approvals by using YAML-based environments*. The REST call is exactly what the **Review deployments** button does ([REST: review pending deployments](https://docs.github.com/en/rest/actions/workflow-runs#review-pending-deployments-for-a-workflow-run)). Waiting for a review uses **no runner minutes**, and a run can wait up to **30 days** ([Actions limits](https://docs.github.com/en/actions/reference/limits)).

**PowerShell**
```powershell
# Newest day17-cicd run on the lab branch; keep its ID.
$env:RUN_ID = gh run list --repo $env:GH_REPO --workflow day17-cicd.yml --branch $env:BRANCH --limit 1 --json databaseId --jq '.[0].databaseId'; "RUN_ID=$env:RUN_ID"
# Job states (re-run until deploy-dev / deploy is completed/success and deploy-prod / deploy is waiting).
gh run view $env:RUN_ID --repo $env:GH_REPO --json jobs --jq '.jobs[] | "\(.name): \(.status) \(.conclusion)"'
# Which environments wait for review in this run (expect day17-prod).
gh api "repos/$env:GH_REPO/actions/runs/$env:RUN_ID/pending_deployments" --jq '.[].environment.name'
# Approve day17-prod by its numeric environment ID, with a comment that lands in the deployment history.
$env:PROD_ENV_ID = gh api "repos/$env:GH_REPO/environments/day17-prod" --jq .id; gh api -X POST "repos/$env:GH_REPO/actions/runs/$env:RUN_ID/pending_deployments" -F "environment_ids[]=$env:PROD_ENV_ID" -f state=approved -f comment="Day 17: dev what-if and smoke test OK" --jq '.[].environment'
# Follow the run to the end; --exit-status returns non-zero if it fails.
gh run watch $env:RUN_ID --repo $env:GH_REPO --exit-status
```

**Ubuntu (bash)**
```bash
# Newest day17-cicd run on the lab branch; keep its ID.
export RUN_ID=$(gh run list --repo "$GH_REPO" --workflow day17-cicd.yml --branch "$BRANCH" --limit 1 --json databaseId --jq '.[0].databaseId'); echo "RUN_ID=$RUN_ID"
# Job states (re-run until deploy-dev / deploy is completed/success and deploy-prod / deploy is waiting).
gh run view "$RUN_ID" --repo "$GH_REPO" --json jobs --jq '.jobs[] | "\(.name): \(.status) \(.conclusion)"'
# Which environments wait for review in this run (expect day17-prod).
gh api "repos/$GH_REPO/actions/runs/$RUN_ID/pending_deployments" --jq '.[].environment.name'
# Approve day17-prod by its numeric environment ID, with a comment that lands in the deployment history.
export PROD_ENV_ID=$(gh api "repos/$GH_REPO/environments/day17-prod" --jq .id); gh api -X POST "repos/$GH_REPO/actions/runs/$RUN_ID/pending_deployments" -F "environment_ids[]=$PROD_ENV_ID" -f state=approved -f comment="Day 17: dev what-if and smoke test OK" --jq '.[].environment'
# Follow the run to the end; --exit-status returns non-zero if it fails.
gh run watch "$RUN_ID" --repo "$GH_REPO" --exit-status
```

**Expected result:**
- Before approval: `build: completed success`, `deploy-dev / deploy: completed success`, `deploy-prod / deploy: waiting` (or `queued`), and `day17-prod` pending.
- After approval: all jobs succeed. The dev what-if shows **`NoChange`** or **`Modify`** (Lab A already created the identity), and the run summary lists both identity names.

**Portal path:** **Actions → day17-cicd → run** (graph with *Review deployments*); **Code → Deployments** (environment history with your comment).
**Common errors:**
- `AADSTS700213`: the job's subject doesn't match. The job must use the environment (it does in the called job), and the credential subject must be `<prefix>:environment:day17-<env>`.
- `Unable to get ACTIONS_ID_TOKEN_REQUEST_URL`: `id-token: write` is missing on the **calling** job.
- `Branch "…" is not allowed to deploy to day17-prod due to environment protection rules`: the deployment-branch policy in Step B1 doesn't list `day17-revision`.
- `Artifact not found: infra`: the `build` job failed or the artifact name differs.

#### Verify Lab B

**PowerShell**
```powershell
# Run conclusion and job results (expect success everywhere).
gh run view $env:RUN_ID --repo $env:GH_REPO --json conclusion,jobs --jq '"run: \(.conclusion)", (.jobs[] | "\(.name): \(.conclusion)")'
# GitHub deployment records for prod (environment history) and the ARM deployments the workflow made.
gh api "repos/$env:GH_REPO/deployments?environment=day17-prod" --jq '.[0] | "\(.environment) \(.ref) \(.created_at)"'; az deployment group list -g $env:RG --query "[?starts_with(name,'day17-gh')].{name:name, state:properties.provisioningState}" -o table
```

**Ubuntu (bash)**
```bash
# Run conclusion and job results (expect success everywhere).
gh run view "$RUN_ID" --repo "$GH_REPO" --json conclusion,jobs --jq '"run: \(.conclusion)", (.jobs[] | "\(.name): \(.conclusion)")'
# GitHub deployment records for prod (environment history) and the ARM deployments the workflow made.
gh api "repos/$GH_REPO/deployments?environment=day17-prod" --jq '.[0] | "\(.environment) \(.ref) \(.created_at)"'; az deployment group list -g "$RG" --query "[?starts_with(name,'day17-gh')].{name:name, state:properties.provisioningState}" -o table
```

**Expected result:** `run: success` and four successful jobs, a `day17-prod day17-revision …` deployment, and two `day17-gh-dev-…` / `day17-gh-prod-…` ARM deployments in state `Succeeded` ([REST deployments](https://docs.github.com/en/rest/deployments/deployments)).

#### Cleanup Lab B (you run it when you're done; nothing was deleted for you)

**PowerShell**
```powershell
# Delete both lab environments (their protection rules, variables and branch policies go with them).
foreach ($e in "day17-dev", "day17-prod") { gh api -X DELETE "repos/$env:GH_REPO/environments/$e" }
# Delete the two GitHub federated credentials from the deployer identity.
foreach ($e in "dev", "prod") { az identity federated-credential delete --name "fic-gh-day17-$e" --identity-name $env:UAMI --resource-group $env:RG --yes }
# Delete the lab branch on GitHub (main is untouched); the local clone in $WORK/gh-lab can be removed afterwards.
git -C "$env:WORK/gh-lab" push origin --delete $env:BRANCH
```

**Ubuntu (bash)**
```bash
# Delete both lab environments (their protection rules, variables and branch policies go with them).
for e in day17-dev day17-prod; do gh api -X DELETE "repos/$GH_REPO/environments/$e"; done
# Delete the two GitHub federated credentials from the deployer identity.
for e in dev prod; do az identity federated-credential delete --name "fic-gh-day17-$e" --identity-name "$UAMI" --resource-group "$RG" --yes; done
# Delete the lab branch on GitHub (main is untouched); the local clone in $WORK/gh-lab can be removed afterwards.
git -C "$WORK/gh-lab" push origin --delete "$BRANCH"
```

Do Lab D before deleting the branch if you want to compile the agentic workflow on it.

#### Low-cost notes (Lab B)
- Public repo + standard runners = free minutes; the review wait costs nothing. Artifacts expire after 3 days (`retention-days: 3`).

---

### Lab C: KQL top-up drills on the free demo workspace (25 min, ₹0)

Seven drills that cover the Instrumentation skills most likely to appear as "pick the right query" questions. K1 and K2 use a `datatable` stand-in shaped like the pipeline-run table you built on Day 15. K3–K7 query real sample telemetry (`AppRequests`, `AppExceptions`, `AppDependencies`) in Microsoft's demo workspace.

#### Lab C prerequisites

**Accounts and plans:** none. The demo workspace accepts the public API key `DEMO_KEY` ([API access and authentication](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/api/access-api)). Optional portal UI: the Log Analytics demo at [aka.ms/LADemo](https://aka.ms/LADemo) (Microsoft sign-in; access is sometimes refused depending on the account, which is why the terminal route is primary).

**Tools and minimum versions:** PowerShell 7.4+ (`Invoke-RestMethod`) or bash with `curl` and `jq` 1.6+. VS Code to paste the queries.

**Required roles and permissions:** none.

**Sign-in and defaults:** none. Endpoint `https://api.loganalytics.azure.com/v1/workspaces/DEMO_WORKSPACE/query`, header `X-Api-Key: DEMO_KEY` (same doc).

**Environment variables:** `$env:WORK` / `WORK` from Lab 0 (or set it again).

**Earlier labs this depends on:** none. Day 15 (pipeline-run table, `next()`) and Day 16 (traces, percentiles) give the background.

**Verify prerequisites**

**PowerShell**
```powershell
# Work folder for the queries (re-set it if this is a new terminal).
$env:WORK = "$HOME/az401-day17"; New-Item -ItemType Directory -Force "$env:WORK/kql" | Out-Null
# Helper: POST one .kql file to the demo workspace and print the columns and rows separated by " | ".
function Invoke-DemoKql([string]$Path) { $body = @{ query = (Get-Content $Path -Raw) } | ConvertTo-Json; $r = Invoke-RestMethod -Method Post -Uri "https://api.loganalytics.azure.com/v1/workspaces/DEMO_WORKSPACE/query" -Headers @{ "X-Api-Key" = "DEMO_KEY" } -ContentType "application/json" -Body $body; ($r.tables[0].columns.name -join " | "); $r.tables[0].rows | ForEach-Object { $_ -join " | " } }
# Smoke test: one row from AppRequests (expect a TimeGenerated header and one timestamp from the last day).
Set-Content "$env:WORK/kql/k0.kql" "AppRequests | take 1 | project TimeGenerated"; Invoke-DemoKql "$env:WORK/kql/k0.kql"
```

**Ubuntu (bash)**
```bash
# Work folder for the queries (re-set it if this is a new terminal).
export WORK="$HOME/az401-day17"; mkdir -p "$WORK/kql"
# Helper: POST one .kql file to the demo workspace and print the columns and rows separated by " | ".
demo_kql() { jq -Rs '{query: .}' "$1" | curl -s -X POST "https://api.loganalytics.azure.com/v1/workspaces/DEMO_WORKSPACE/query" -H "X-Api-Key: DEMO_KEY" -H "Content-Type: application/json" -d @- | jq -r '.tables[0] | ([.columns[].name] | join(" | ")), (.rows[] | map(tostring) | join(" | "))'; }
# Smoke test: one row from AppRequests (expect a TimeGenerated header and one timestamp from the last day).
echo "AppRequests | take 1 | project TimeGenerated" > "$WORK/kql/k0.kql"; demo_kql "$WORK/kql/k0.kql"
```

**Expected result:** `TimeGenerated` and one timestamp. A `403` means the key or workspace ID is mistyped.

#### Step C1: Create the seven query files (5 min)

**Goal:** `k1.kql` … `k7.kql` in `$WORK/kql`.
**Why:** saving queries as files is how you version KQL used in pipeline gates and alerts (Days 15 and 16).

**PowerShell**
```powershell
# Open the seven files in VS Code; paste each query below into its file and save.
code (1..7 | ForEach-Object { "$env:WORK/kql/k$_.kql" })
```

**Ubuntu (bash)**
```bash
# Open the seven files in VS Code; paste each query below into its file and save.
code "$WORK"/kql/k{1..7}.kql
```

**K1: pipeline/workflow failure rate and duration percentiles** ([summarize](https://learn.microsoft.com/en-us/kusto/query/summarize-operator?view=microsoft-fabric), [arg_max()](https://learn.microsoft.com/en-us/kusto/query/arg-max-aggregation-function?view=microsoft-fabric), [datatable](https://learn.microsoft.com/en-us/kusto/query/datatable-operator?view=microsoft-fabric)):
```kusto
// K1: pipeline/workflow failure rate, p50/p95 duration and last result per pipeline (datatable stand-in for your Day 15 table)
let Runs = datatable(TimeGenerated:datetime, Platform:string, Pipeline:string, RunId:long, Result:string, Stage:string, DurationSec:int, CommitSha:string)
[
  datetime(2026-12-08 04:00), "ADO",    "az401-day17-cicd", 101, "succeeded", "",          410, "a1",
  datetime(2026-12-08 06:00), "ADO",    "az401-day17-cicd", 102, "failed",    "DeployDev", 380, "b2",
  datetime(2026-12-08 06:20), "ADO",    "az401-day17-cicd", 103, "succeeded", "",          455, "b2",
  datetime(2026-12-08 09:00), "ADO",    "az401-day17-cicd", 104, "failed",    "Build",     120, "c3",
  datetime(2026-12-08 11:30), "ADO",    "az401-day17-cicd", 105, "succeeded", "",          470, "d4",
  datetime(2026-12-08 05:00), "GitHub", "day17-cicd",       201, "success",   "",          300, "a1",
  datetime(2026-12-08 07:00), "GitHub", "day17-cicd",       202, "failure",   "deploy-dev",290, "e5",
  datetime(2026-12-08 07:10), "GitHub", "day17-cicd",       203, "failure",   "deploy-dev",295, "e5",
  datetime(2026-12-08 08:00), "GitHub", "day17-cicd",       204, "success",   "",          310, "f6",
  datetime(2026-12-08 12:00), "GitHub", "day17-cicd",       205, "success",   "",          305, "g7"
];
Runs
| extend Failed = Result in ("failed", "failure")
| summarize Runs = count(), Failures = countif(Failed), P50Sec = percentile(DurationSec, 50), P95Sec = percentile(DurationSec, 95),
            LastResult = arg_max(TimeGenerated, Result) by Platform, Pipeline
| extend FailureRatePct = round(100.0 * Failures / Runs, 1)
| project Platform, Pipeline, Runs, Failures, FailureRatePct, P50Sec, P95Sec, LastResult = Result
```

**K2: flaky signal and time to recovery** (a failure followed by a success on the **same commit** is a flaky signal; failure → next success is recovery time) ([next()](https://learn.microsoft.com/en-us/kusto/query/next-function?view=microsoft-fabric), [datetime_diff()](https://learn.microsoft.com/en-us/kusto/query/datetime-diff-function?view=microsoft-fabric)):
```kusto
// K2: flaky signal (same commit failed, then passed on a re-run) and time to recovery with next()
let Runs = datatable(TimeGenerated:datetime, Pipeline:string, RunId:long, Result:string, CommitSha:string)
[
  datetime(2026-12-08 04:00), "az401-day17-cicd", 101, "succeeded", "a1",
  datetime(2026-12-08 06:00), "az401-day17-cicd", 102, "failed",    "b2",
  datetime(2026-12-08 06:20), "az401-day17-cicd", 103, "succeeded", "b2",
  datetime(2026-12-08 09:00), "az401-day17-cicd", 104, "failed",    "c3",
  datetime(2026-12-08 11:30), "az401-day17-cicd", 105, "succeeded", "d4"
];
Runs
| sort by Pipeline asc, TimeGenerated asc
| extend NextResult = next(Result), NextTime = next(TimeGenerated), NextSha = next(CommitSha), NextPipeline = next(Pipeline)
| where Result == "failed" and NextResult == "succeeded" and NextPipeline == Pipeline
| project Pipeline, FailedRun = RunId, CommitSha, Flaky = (NextSha == CommitSha), TimeToRecoveryMin = datetime_diff('minute', NextTime, TimeGenerated)
```

**K3: request health per operation, sampling-aware** (`ItemCount` > 1 means the row stands for several requests) ([percentiles / percentilew](https://learn.microsoft.com/en-us/kusto/query/percentiles-aggregation-function?view=microsoft-fabric), [sampling](https://learn.microsoft.com/en-us/azure/azure-monitor/app/opentelemetry-sampling)):
```kusto
// K3: request health per operation with sampling-aware counts (ItemCount) and weighted p95
AppRequests
| where TimeGenerated > ago(1d)
| summarize Requests = sum(ItemCount), Failed = sumif(ItemCount, Success == false),
            P95Ms = round(percentilew(DurationMs, ItemCount, 95), 0) by OperationName
| extend FailureRatePct = round(100.0 * Failed / Requests, 1)
| top 5 by Failed desc
```

**K4: hourly trend** ([bin()](https://learn.microsoft.com/en-us/kusto/query/bin-function?view=microsoft-fabric), [render](https://learn.microsoft.com/en-us/kusto/query/render-operator?view=microsoft-fabric)):
```kusto
// K4: hourly trend of requests and failures (summarize + bin) ready for a time chart
AppRequests
| where TimeGenerated > ago(1d)
| summarize Requests = sum(ItemCount), Failed = sumif(ItemCount, Success == false) by bin(TimeGenerated, 1h)
| extend FailureRatePct = round(100.0 * Failed / Requests, 1)
| order by TimeGenerated asc
| render timechart
```

**K5: failure anomalies** (`make-series` fills empty bins with `default = 0`, which `summarize … by bin()` can't do) ([make-series](https://learn.microsoft.com/en-us/kusto/query/make-series-operator?view=microsoft-fabric), [series_decompose_anomalies](https://learn.microsoft.com/en-us/kusto/query/series-decompose-anomalies-function?view=microsoft-fabric), [mv-expand](https://learn.microsoft.com/en-us/kusto/query/mv-expand-operator?view=microsoft-fabric)):
```kusto
// K5: failure anomalies with make-series (fills empty bins with 0) + series_decompose_anomalies
AppRequests
| where TimeGenerated > ago(1d)
| make-series Failed = sumif(ItemCount, Success == false) default = 0 on TimeGenerated from ago(1d) to now() step 15m
| extend (Anomalies, Score, Baseline) = series_decompose_anomalies(Failed, 1.5)
| mv-expand TimeGenerated to typeof(datetime), Failed to typeof(long), Anomalies to typeof(int)
| where Anomalies != 0
| project TimeGenerated, Failed, Anomalies
```

**K6: which exceptions break which operations** ([join](https://learn.microsoft.com/en-us/kusto/query/join-operator?view=microsoft-fabric), [dcount()](https://learn.microsoft.com/en-us/kusto/query/dcount-aggregation-function?view=microsoft-fabric)):
```kusto
// K6: which exceptions break which operations: join failed requests to exceptions on OperationId
AppRequests
| where TimeGenerated > ago(1d) and Success == false
| project OperationId, OperationName, ResultCode
| join kind=inner (
    AppExceptions
    | where TimeGenerated > ago(1d)
    | project OperationId, ExceptionType, ProblemId
  ) on OperationId
| summarize FailedOperations = dcount(OperationId) by OperationName, ExceptionType
| top 5 by FailedOperations desc
```

**K7: slowest and least reliable dependencies** ([top](https://learn.microsoft.com/en-us/kusto/query/top-operator?view=microsoft-fabric), [AppDependencies](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/tables/appdependencies)):
```kusto
// K7: slowest and least reliable dependencies (p95 and failure rate by type and target)
AppDependencies
| where TimeGenerated > ago(1d)
| summarize Calls = sum(ItemCount), Failed = sumif(ItemCount, Success == false),
            P95Ms = round(percentile(DurationMs, 95), 0) by DependencyType, Target
| extend FailureRatePct = round(100.0 * Failed / Calls, 2)
| top 5 by P95Ms desc
```

#### Step C2: Run the drills and read the answers (15 min)

**Goal:** run each file and answer the question under it.
**Why:** *Interrogate logs by using … basic KQL* and *Analyze application performance by using telemetry*.

**PowerShell**
```powershell
# Run the seven drills one after another, with a header per file.
foreach ($i in 1..7) { "== k$i"; Invoke-DemoKql "$env:WORK/kql/k$i.kql" }
```

**Ubuntu (bash)**
```bash
# Run the seven drills one after another, with a header per file.
for i in 1 2 3 4 5 6 7; do echo "== k$i"; demo_kql "$WORK/kql/k$i.kql"; done
```

**Expected result (checked against the demo workspace on 10 Dec 2026; live numbers change):**
- **K1:** two rows, ADO and GitHub, each `Runs 5`, `Failures 2`, `FailureRatePct 40`, ADO `P95Sec 470`. *Question: which number goes on a "pipeline health" dashboard tile?* Failure rate and p95 duration.
- **K2:** run 102 → `Flaky True`, `TimeToRecoveryMin 20`; run 104 → `Flaky False`, `150`. *Question: why sort first?* `next()` needs a serialized, ordered row set.
- **K3:** five operations such as `GET Customers/Details`, where `Requests` is far larger than the row count because of sampling. *Question: what would `count()` report?* Only the retained rows, under-counting traffic.
- **K4:** about 25 hourly rows with `FailureRatePct`; in the portal, `render timechart` draws them.
- **K5:** a few 15-minute bins flagged `Anomalies 1` (spikes) or `-1` (dips).
- **K6:** `(OperationName, ExceptionType, FailedOperations)` rows such as `GET Customers/Details | System.NullReferenceException`.
- **K7:** dependencies ordered by p95, with failure rate; one HTTP component with a very high failure rate stands out.

**Common errors:** `Failed to resolve table` means a typo in the table name (workspace tables are `AppRequests`, not `requests`). `'join' operator: Failed to resolve column`: both sides need `OperationId` in their `project`.

#### Step C3 (optional): Natural language → KQL (5 min)

**Goal:** have AI write a query, then check it against K3.
**Why:** the exam wording is *natural language queries or basic KQL*. In your own workspace, **Microsoft Copilot in Azure** generates example KQL from a prompt, and the **Observability Agent** button in Log Analytics lets you chat with your data ([AIOps and agentic operations](https://learn.microsoft.com/en-us/azure/azure-monitor/aiops/aiops-and-agentic-operations), [Log Analytics overview](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/log-analytics-overview)).

Steps (portal, no commands): open Copilot in the Azure portal and ask: *"Write a KQL query for AppRequests over the last day: requests, failed requests and p95 duration per operation, counting sampled rows correctly."* Compare its answer with K3. If it uses `count()` instead of `sum(ItemCount)`, that's the trap the exam likes.

#### Verify Lab C
- K1–K7 all returned rows without errors; you can explain why K3 uses `sum(ItemCount)`, why K5 uses `make-series` and why K2 sorts first.

#### Cleanup Lab C
- Nothing in Azure. Optionally delete the local query files (keep them for revision if you like):

**PowerShell**
```powershell
# Remove the local KQL drill files (only files this lab created).
Remove-Item -Recurse -Force "$env:WORK/kql"
```

**Ubuntu (bash)**
```bash
# Remove the local KQL drill files (only files this lab created).
rm -rf "$WORK/kql"
```

---

### Lab D: GitHub Agentic Workflow re-drill: a "pipeline doctor" that explains failed runs (15 min, ₹0 compile-only)

#### Lab D prerequisites

**Accounts and plans:** Lab B's clone `$WORK/gh-lab` on branch `day17-revision`. Running the workflow (optional, not done today) needs a `COPILOT_GITHUB_TOKEN` secret (fine-grained PAT with **Copilot Requests: Read**) and uses Copilot AI credits ([auth](https://github.github.com/gh-aw/reference/auth/)).

**Tools and minimum versions:** GitHub CLI 2.40+ with the **`gh aw`** extension (v1.4.8 is current) ([gh-aw releases](https://github.com/github/gh-aw/releases)).

**Required roles and permissions:** write access to `az401-lab-app` (yours).

**Sign-in and defaults:** `gh auth status` as `vijayraavi`.

**Environment variables:** `$env:WORK` / `WORK`, `$env:BRANCH` / `BRANCH` from Lab B.

**Earlier labs this depends on:** Day 9 Lab C (first agentic workflow), Lab B.

**Verify prerequisites**

**PowerShell**
```powershell
# Install or upgrade the gh aw extension and print its version (expect v1.4.8 or newer).
gh extension install github/gh-aw 2>$null; gh extension upgrade gh-aw; gh aw version
# You're in the Lab B clone, on the lab branch.
Set-Location "$env:WORK/gh-lab"; git branch --show-current
```

**Ubuntu (bash)**
```bash
# Install or upgrade the gh aw extension and print its version (expect v1.4.8 or newer).
gh extension install github/gh-aw 2>/dev/null; gh extension upgrade gh-aw; gh aw version
# You're in the Lab B clone, on the lab branch.
cd "$WORK/gh-lab" && git branch --show-current
```

**Expected result:** `gh aw version v1.4.x` and `day17-revision`.

#### Step D1: Write the agentic workflow (5 min)

**Goal:** `.github/workflows/day17-pipeline-doctor.md`.
**Why:** *Design and implement GitHub Agentic Workflows*. The agent reads a failed `day17-cicd` run (read-only), classifies the failure, and may write exactly **one issue** through a **safe output** ([safe outputs](https://github.github.com/gh-aw/reference/safe-outputs/), [frontmatter](https://github.github.com/gh-aw/reference/frontmatter/)).

**PowerShell**
```powershell
# Open the new workflow file in VS Code; paste the content below and save.
code .github/workflows/day17-pipeline-doctor.md
```

**Ubuntu (bash)**
```bash
# Open the new workflow file in VS Code; paste the content below and save.
code .github/workflows/day17-pipeline-doctor.md
```

`.github/workflows/day17-pipeline-doctor.md`:
```markdown
---
description: "AZ-401 Day 17: explain a failed day17-cicd run and open one issue with the likely fix"
on:
  workflow_run:
    workflows: ["day17-cicd"]
    types: [completed]
    branches: [day17-revision]
  workflow_dispatch:
if: ${{ github.event_name == 'workflow_dispatch' || github.event.workflow_run.conclusion == 'failure' }}
permissions:
  contents: read
  actions: read
  issues: read
  copilot-requests: none
engine: copilot
tools:
  github:
    toolsets: [repos, actions, issues]
network: defaults
timeout-minutes: 10
safe-outputs:
  create-issue:
    title-prefix: "[day17-doctor] "
    labels: [ci-failure]
    max: 1
---

# Day 17 pipeline doctor

You triage GitHub Actions failures for the AZ-401 study lab in this repository.

1. Find the most recent **failed** run of the `day17-cicd` workflow (if this run was started by `workflow_run`, use run ${{ github.event.workflow_run.id }}).
2. Read its jobs and the logs of the first failed step only.
3. Classify the failure as one of: OIDC/federated credential (`AADSTS700213`, `AADSTS70021`), environment protection (rejected or timed out review), Bicep lint/build, what-if/deploy (ARM error code), or flaky/infrastructure (runner, network, timeout).
4. Open exactly one issue: a one-line summary, the failing job and step, the key log lines (no secrets, no tokens), the classification and the smallest fix you'd try first. If there's no failed run, say so in the issue body.

Do not modify files. Do not re-run workflows.
```

What each frontmatter line does:
- `on.workflow_run` with **`branches:`**: fires when `day17-cicd` completes on the lab branch. **Strict mode rejects `workflow_run` without branch restrictions**; the compiler said so when this lesson was tested. Like every `workflow_run`, it only fires once this file is on the **default branch** ([events](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows)).
- `if:`: only run for failures (or a manual run).
- `permissions`: **read-only** for the agent job; `copilot-requests: none` means "use my PAT", which fits a personal repo.
- `tools.github.toolsets`: the GitHub MCP tools the agent may call (repo, Actions logs, issues).
- `safe-outputs.create-issue`: the **only** write, done by a separate job with a scoped token after threat detection.
- `timeout-minutes: 10`: caps cost below the 20-minute default.

#### Step D2: Compile in strict mode and commit both files (5 min)

**Goal:** `day17-pipeline-doctor.lock.yml` generated, both files committed to `day17-revision`.
**Why:** the lock file is the real Actions workflow (pinned actions, firewall, jobs: activation → agent → detection → safe outputs). You commit **both** and never edit the lock file by hand ([how they work](https://github.github.com/gh-aw/introduction/how-they-work/)).

**PowerShell**
```powershell
# Compile with strict validation (fails on risky settings such as workflow_run without branches).
gh aw compile day17-pipeline-doctor --strict
# Commit the Markdown source and the generated lock file together, then push the lab branch.
git add .github/workflows/day17-pipeline-doctor.md .github/workflows/day17-pipeline-doctor.lock.yml; git commit -m "Day 17: pipeline doctor agentic workflow"; git push
```

**Ubuntu (bash)**
```bash
# Compile with strict validation (fails on risky settings such as workflow_run without branches).
gh aw compile day17-pipeline-doctor --strict
# Commit the Markdown source and the generated lock file together, then push the lab branch.
git add .github/workflows/day17-pipeline-doctor.md .github/workflows/day17-pipeline-doctor.lock.yml && git commit -m "Day 17: pipeline doctor agentic workflow" && git push
```

**Expected result:** `✓ .github/workflows/day17-pipeline-doctor.md (… KB)` and `✓ Compiled 1 workflow: 1 succeeded, 0 warnings`, then a push. Pushing the `.md` doesn't start `day17-cicd`, because its path filter lists only `day17-gh/**` and the two workflow files by name (a `day17-*.yml` glob would have matched the new `.lock.yml` and started a deployment).
**Common errors:** `workflow_run trigger should include branch restrictions`: add `branches:` (strict mode). `actionlint` flagging `queue: max` inside the lock file is an older-linter false positive: `queue` is a newer `concurrency` key ([concurrency](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency)).

#### Verify Lab D

**PowerShell**
```powershell
# Both files exist on the remote lab branch.
gh api "repos/$env:GH_REPO/contents/.github/workflows?ref=$env:BRANCH" --jq '.[].name | select(startswith("day17-pipeline-doctor"))'
```

**Ubuntu (bash)**
```bash
# Both files exist on the remote lab branch.
gh api "repos/$GH_REPO/contents/.github/workflows?ref=$BRANCH" --jq '.[].name | select(startswith("day17-pipeline-doctor"))'
```

**Expected result:** `day17-pipeline-doctor.lock.yml` and `day17-pipeline-doctor.md`.

#### Cleanup Lab D
- Nothing extra: Lab B's branch delete removes both files from GitHub. Don't merge this branch into `main` unless you want the doctor to run (and spend AI credits) on future failures.

---

### Cleanup Lab 0 (last; you run it when you're done; nothing was deleted for you)

Run this only after Labs A and B are cleaned up. It deletes **only** the resource group this lesson created, which removes `id-az401-d17`, its federated credentials, its RG-scoped role assignment, `id-az401-d17-app-dev`, `id-az401-d17-app-prod` and the ARM deployment history.

**PowerShell**
```powershell
# Show what's in the lab RG before deleting it (expect three identities).
az resource list -g $env:RG --query "[].{name:name, type:type}" -o table
# Delete the lab RG and everything in it; --no-wait returns immediately.
az group delete --name $env:RG --yes --no-wait
# After a few minutes, confirm it's gone (expect: false).
az group exists --name $env:RG
```

**Ubuntu (bash)**
```bash
# Show what's in the lab RG before deleting it (expect three identities).
az resource list -g "$RG" --query "[].{name:name, type:type}" -o table
# Delete the lab RG and everything in it; --no-wait returns immediately.
az group delete --name "$RG" --yes --no-wait
# After a few minutes, confirm it's gone (expect: false).
az group exists --name "$RG"
```

Optional local cleanup: delete the work folder with the two clones (only files this lesson created).

**PowerShell**
```powershell
# Remove the local work folder (clones, JSON bodies, final.yml); run it from outside the folder.
Set-Location $HOME; Remove-Item -Recurse -Force $env:WORK
```

**Ubuntu (bash)**
```bash
# Remove the local work folder (clones, JSON bodies, final.yml); run it from outside the folder.
cd "$HOME" && rm -rf "$WORK"
```

**Cost check:** **Cost Management → Cost analysis**, scope = your subscription, filter tag `purpose = az401-day17`; expect ₹0 ([Cost analysis](https://learn.microsoft.com/en-us/azure/cost-management-billing/costs/quick-acm-cost-analysis)).

---

## 3. Exam traps: rapid review

1. A custom `condition` **replaces** `succeeded()`: write `and(succeeded(), …)`.
2. `${{ if }}` **removes** a stage at compile time (not shown); a false `condition` **skips** it (shown as skipped).
3. runOnce deployment-job output: `dependencies.<job>.outputs['<job>.<step>.<var>']` (job name twice); later stage: `stageDependencies.<stage>.<job>.outputs[…]`.
4. Deployment jobs **don't check out** source but **auto-download** pipeline artifacts in `deploy`.
5. Checks/approvals are configured on the **resource**, not in YAML. **Required template** forces `extends:`. Approval timeout → stage **skipped**. Waiting holds **no** parallel job.
6. A missing environment is **auto-created without protection** on both platforms: create it first.
7. GitHub reusable workflow: **no `environment:` on the calling job**; permissions can only shrink; grant `id-token: write` on the caller.
8. OIDC subject with an environment = `…:environment:<name>`; repos created after 15 Jul 2026 use `repo:OWNER@ID/REPO@ID`; mismatch = `AADSTS700213`.
9. `pr:` YAML triggers are **GitHub/Bitbucket only**; Azure Repos uses **build validation** policies.
10. `schedule` and `workflow_dispatch` / `workflow_run` need the file on the **default branch**; ADO cron is **UTC**.
11. Microsoft-hosted agents can't reach private networks → **Managed DevOps Pools** / larger runners with **Azure private networking**.
12. ADO parallel jobs are **org-wide**; MDP *max agents* doesn't buy concurrency.
13. **Deployment stacks**, not Complete mode, clean up resources removed from templates; what-if can't see `reference()`/`listKeys()`.
14. Retention in ADO is **project-level** (use **leases** to keep a run); GitHub artifact `retention-days` ≤ repo setting.
15. App Insights sampling: count with `sum(ItemCount)`, weighted percentile with `percentilew`; `make-series … default = 0` for gaps; `next()` needs a sorted set.
16. Agentic workflows: commit `.md` **and** `.lock.yml`; agent job is read-only; writes only via **safe outputs**; strict mode wants `branches:` on `workflow_run`.

---

## 4. Validation notes (how this lesson was checked on 10 Dec 2026)

- **Mermaid:** all six diagrams rendered with `mmdc` (Mermaid CLI).
- **YAML:** both GitHub workflows passed `actionlint` 1.7.12 with `shellcheck`; the Azure Pipelines YAML parsed as YAML, and its three inline scripts passed `shellcheck` after extraction. Azure Pipelines templates can't be compiled offline, so Step A4's **Preview** API is your compile check.
- **Bicep:** `main.bicep` passed `bicep lint` and `bicep build` (Bicep CLI on the authoring machine).
- **Agentic workflow:** `gh aw compile --strict` succeeded (gh-aw v1.2.2 on the authoring machine; v1.4.8 is current). It first rejected `workflow_run` without `branches:`, which is now fixed.
- **KQL:** K1–K7 ran without errors against the public demo workspace (`DEMO_WORKSPACE`), and both terminal helpers (`Invoke-DemoKql`, `demo_kql`) were run.
- **Not run:** nothing was created in Azure, Azure DevOps or GitHub while writing this lesson, so the Azure DevOps REST calls, `gh api` environment calls and both pipelines are untested end to end. They reuse the patterns that worked in Days 9, 12 and 16.
- **Links:** all 164 unique public links in the Day 17 files returned HTTP 200 on 10 Dec 2026. The one exception is `aka.ms/LADemo`, which redirects to a portal blade that needs Microsoft sign-in (403 without it). API endpoints and placeholder URLs (`dev.azure.com/$ORG`, `token.actions…`, `api.loganalytics.azure.com`) were not link-checked.
