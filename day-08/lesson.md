# Day 8 (Tue 1 Dec 2026): Azure Pipelines vs GitHub Actions, agent/runner infrastructure, Azure Pipelines ↔ GitHub repos, and pipeline trigger rules

**Domain 3: Design and implement build and release pipelines (35–40%)**
Study-guide bullets covered today, under *Design and implement Azure DevOps pipelines and GitHub Actions* ([source](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/az-401)):
- Select a deployment automation solution, including Azure Pipelines and GitHub Actions
- Design an Azure DevOps agent or GitHub runner infrastructure, including cost, tool selection, licenses, connectivity, and maintainability
- Implement an Azure DevOps or GitHub runner agent infrastructure
- Design and implement integration between Azure Pipelines and GitHub repositories
- Develop pipelines in YAML by using GitHub Copilot
- Develop and implement pipeline trigger rules

Day 9 covers job order, parallelism, multi-stage pipelines, templates, and checks/approvals on environments ([PLAN.md](../PLAN.md)). Today stays with **where jobs run**, **who pays for them**, **how Azure Pipelines talks to GitHub**, and **what starts a run**.

Time box: about 3.5 h (45 min concepts, 2.25 h labs, 20 min cheat sheet + questions).
Lab assets reused from Days 1–7: the Entra-backed Azure DevOps organization and project **`az401-lab`** (Day 1), the Microsoft-hosted free parallel job (granted on Day 6), and the **public** GitHub repo **`vijayraavi/az401-lab-app`** with its `main-traceability` ruleset (`require-ab-link` check) ([Day 1 lesson](../day-01/lesson.md), [Day 4 lesson](../day-04/lesson.md), [Day 6 lesson](../day-06/lesson.md)). Everything goes on a new **`day8-triggers`** branch in `az401-lab-app`. Today you **install the Azure Pipelines GitHub App** on that one repo, create two YAML pipelines in `az401-lab` that build it, and add two GitHub Actions workflows. Labs A–C cost **₹0** (Microsoft-hosted free grant + free standard runners on a public repo). The optional Lab D self-hosted agent/runner also costs ₹0. The optional Lab E Managed DevOps Pool costs a few rupees of VM time and is deleted at the end. You run all labs yourself. Nothing here was run against your Azure subscription.

> **Note on the exam.** The study guide says most questions cover GA features, with preview features possible if commonly used ([study guide](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/az-401)). Today only teaches YAML pipelines. Classic build-completion triggers set in the UI "still work" but are "no longer recommended" ([pipeline triggers](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/pipeline-triggers?view=azure-devops)). Preview items today: the pay-as-you-go **GitHub-hosted Agents** pool for Azure Pipelines (Apple Silicon macOS) ([Sprint 275](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/pipelines/sprint-275-update)), and Copilot Code Review in Azure Repos ([Sprint 281](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/sprint-281-update)).

---

## 1. Concepts

### 1.1 Today's skills on one map

```mermaid
flowchart LR
    R["Pipelines platform<br/>& triggers"]:::root
    R --> S["SELECT<br/>Azure Pipelines vs GitHub Actions<br/>or hybrid"]:::sel
    R --> A["AGENTS / RUNNERS<br/>Microsoft-hosted · self-hosted · Managed DevOps Pools<br/>GitHub-hosted standard · larger · self-hosted"]:::agent
    R --> C["COST & LICENCES<br/>ADO parallel jobs · free grant<br/>Actions included compute · per-minute SKUs"]:::cost
    R --> G["ADO ↔ GITHUB<br/>GitHub App vs OAuth vs PAT<br/>Checks · status checks · forks · /azp"]:::gh
    R --> T["TRIGGERS<br/>CI · PR · paths · tags · batch · schedules<br/>pipeline completion · workflow_run · concurrency"]:::trig
    R --> AI["COPILOT & MCP<br/>YAML + cron drafts · copilot-setup-steps.yml<br/>pipelines_* / actions_* MCP tools"]:::ai
    classDef root fill:#2d3436,stroke:#fdcb6e,stroke-width:3px,color:#ffffff
    classDef sel fill:#0984e3,stroke:#074f8a,color:#ffffff
    classDef agent fill:#00b894,stroke:#006b56,color:#ffffff
    classDef cost fill:#e17055,stroke:#8a3b26,color:#ffffff
    classDef gh fill:#6c5ce7,stroke:#3d2f9e,color:#ffffff
    classDef trig fill:#fdcb6e,stroke:#b38a1e,color:#2d3436
    classDef ai fill:#e84393,stroke:#8e1f58,color:#ffffff
```

### 1.2 Selecting a deployment automation solution: Azure Pipelines, GitHub Actions, or both

Both tools keep their definitions as YAML files in the repo, both are made of jobs and steps, and steps or tasks can be shared ([migrate from Azure Pipelines](https://docs.github.com/en/actions/tutorials/migrate-to-github-actions/manual-migrations/migrate-from-azure-pipelines)). The differences the exam likes, all from the same GitHub doc unless another link is given:

| Topic | Azure Pipelines | GitHub Actions |
|---|---|---|
| Definition | YAML (recommended). A legacy classic GUI editor still exists | YAML only. No graphical editor |
| Structure | `stages` → `jobs` → `steps` in one file. Single-job pipelines can omit `jobs:` | `jobs` → `steps`. Structure can't be omitted. No stages, so stages become separate workflow files or jobs with `needs` |
| Picking a self-hosted machine | Agent **capabilities** / demands | Runner **labels** |
| Where code can live | Azure Repos, GitHub, GitHub Enterprise Server, Bitbucket Cloud, other Git ([supported repos](https://learn.microsoft.com/en-us/azure/devops/pipelines/repos/?view=azure-devops)) | The workflow lives in the GitHub repo it automates |
| Governance strengths | Fine-grained permissions, gates, custom checks, test reporting, multi-stage pipelines, centralized templates ([CAF DevOps toolchain](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/considerations/devops-toolchain)) | Repo-native, event-rich (every GitHub event), Marketplace actions, environments with protection rules ([events](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows)) |
| Pricing model | Parallel jobs per organization ([parallel jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/licensing/concurrent-jobs?view=azure-devops)) | Per-minute compute drawn from the plan's included amount. Free for standard runners in public repos ([Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions)) |

Microsoft's Cloud Adoption Framework says: use GitHub Actions to automate workflows when your repositories are in GitHub, and adopt Azure Pipelines when you need to access code from outside GitHub or need centralized management of workflow templates and build pipelines. Azure Pipelines can also build GitHub repositories, so a **hybrid** (GitHub repo + Azure Pipelines) is a supported pattern ([CAF DevOps toolchain](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/considerations/devops-toolchain), [build GitHub repositories](https://learn.microsoft.com/en-us/azure/devops/pipelines/repos/github?view=azure-devops)).

```mermaid
flowchart TD
    Q1{"Where is the code?"}:::q
    Q1 -->|"GitHub only"| Q2{"Need ADO-only features?<br/>(centralized templates, ADO environments/checks,<br/>Test Plans reporting, Boards-centric governance)"}:::q
    Q1 -->|"Azure Repos, Bitbucket,<br/>several hosts"| AP["Azure Pipelines"]:::ap
    Q2 -->|"No"| GA["GitHub Actions<br/>(repo-native, free on public repos)"]:::ga
    Q2 -->|"Yes"| HY["Hybrid: GitHub repo +<br/>Azure Pipelines via the GitHub App"]:::hy
    GA --> AG["Agentic extras: Copilot cloud agent<br/>& code review run on Actions runners"]:::ai
    classDef q fill:#fdcb6e,stroke:#b38a1e,color:#2d3436
    classDef ap fill:#0984e3,stroke:#074f8a,color:#ffffff
    classDef ga fill:#2d3436,stroke:#00b894,stroke-width:2px,color:#ffffff
    classDef hy fill:#6c5ce7,stroke:#3d2f9e,color:#ffffff
    classDef ai fill:#e84393,stroke:#8e1f58,color:#ffffff
```

The Copilot point in the last box: Copilot cloud agent works in "its own ephemeral development environment, powered by GitHub Actions" and uses Actions minutes plus AI usage ([about cloud agent](https://docs.github.com/en/copilot/concepts/agents/cloud-agent/about-cloud-agent)). Copilot code review consumes Actions minutes on top of AI Credits since 1 June 2026 ([changelog, 1 Jun 2026](https://github.blog/changelog/2026-06-01-updates-to-github-copilot-billing-and-plans/)). If agents matter to your design, GitHub Actions capacity matters too.

### 1.3 Agent and runner infrastructure

**Azure Pipelines**

- **Microsoft-hosted agents**: pool **Azure Pipelines**. You get a fresh VM for each job, and it's discarded after the job. Images: `ubuntu-latest` (= Ubuntu 24.04, the default if you don't specify a pool), `ubuntu-26.04`, `windows-latest` (Windows Server 2025 + VS 2026), `windows-2022`, `macOS-latest` (macOS 26), and others. Windows/Linux VMs have 2 cores, 7 GB RAM, 14 GB SSD (at least 10 GB free). You **can't** increase disk or CPU. They run in your organization's geography. macOS always runs in the US. You **can't** use ExpressRoute or VPN to reach your corporate network from them ([Microsoft-hosted agents](https://learn.microsoft.com/en-us/azure/devops/pipelines/agents/hosted?view=azure-devops)).
- **Self-hosted agents**: agent software **4.x** (.NET 8) on your own Linux/Windows/macOS machine. It registers with a **PAT, device code flow, or service principal**. It can run interactively (`./run.sh`, `--once` for a single job) or as a service (`svc.sh`). Agent download domain: `download.agent.dev.azure.com` ([Linux agent](https://learn.microsoft.com/en-us/azure/devops/pipelines/agents/linux-agent?view=azure-devops)).
- **Managed DevOps Pools (MDP)**: "an evolution of Azure DevOps Virtual Machine Scale Sets agent pools". It's a fully managed service, and the VMs run in a **Microsoft** subscription, not yours. You get custom images or the same software as Microsoft-hosted agents, private networking, stateful agents up to 7 days, jobs up to 2 days, data disks, Key Vault certificates, and proxy support ([MDP overview](https://learn.microsoft.com/en-us/azure/devops/managed-devops-pools/overview?view=azure-devops)). It needs the `Microsoft.DevOpsInfrastructure` + `Microsoft.DevCenter` providers, a dev center + project, the least-privilege role **DevOps Infrastructure Contributor**, and quota (5 cores per listed SKU family per region by default) ([MDP prerequisites](https://learn.microsoft.com/en-us/azure/devops/managed-devops-pools/prerequisites?view=azure-devops)). Standby agents are **off** by default, so a job can wait "from a few moments to 15 minutes" while an agent is provisioned ([MDP scaling](https://learn.microsoft.com/en-us/azure/devops/managed-devops-pools/configure-scaling?view=azure-devops)).
- **GitHub-hosted Agents pool (preview)**: pay-as-you-go Apple Silicon macOS agents (`macos-26-arm64`, `macos-26-arm64-xl`) in a new pool called **GitHub-hosted Agents**, enabled in billing settings ([Sprint 275](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/pipelines/sprint-275-update)).

**GitHub Actions**

- **Standard GitHub-hosted runners**: a new VM per job, except `ubuntu-slim` (1 CPU, a container on a shared VM). In **public** repos `ubuntu-latest` has 4 CPU / 16 GB, while in **private** repos it has 2 CPU / 8 GB. Labels include `ubuntu-latest` (24.04), `ubuntu-26.04`, `windows-latest` (2025 + VS 2026), `ubuntu-24.04-arm`, `macos-latest` ([runner reference](https://docs.github.com/en/actions/reference/runners/github-hosted-runners)).
- **Larger runners** (GitHub Team / Enterprise Cloud): more CPU/RAM/disk, GPU, **static IPs**, **Azure private networking**, runner groups, autoscaling, and custom images (Linux/Windows only). They're billed per minute only while running, and billed in public repos too ([larger runners](https://docs.github.com/en/actions/concepts/runners/larger-runners), [GitHub-hosted runners](https://docs.github.com/en/actions/concepts/runners/github-hosted-runners)).
- **Self-hosted runners**: free to use with Actions, but you pay for and patch the machine. They can be registered at repo, org or enterprise level ([self-hosted runners](https://docs.github.com/en/actions/concepts/runners/self-hosted-runners)). GitHub says they "should almost never be used for public repositories" because anyone can open a PR and compromise the machine ([secure use](https://docs.github.com/en/actions/reference/security/secure-use)). Prefer **ephemeral** runners for autoscaling ([self-hosted runner reference](https://docs.github.com/en/actions/reference/runners/self-hosted-runners)).

```mermaid
flowchart TB
    subgraph ADO["Azure Pipelines"]
      direction TB
      MH["Microsoft-hosted<br/>2 vCPU · 7 GB · fresh VM/job<br/>no VPN/ExpressRoute"]:::mh
      SH["Self-hosted agent 4.x<br/>your VM / laptop / container<br/>you patch it"]:::sh
      MDP["Managed DevOps Pools<br/>Azure VMs in Microsoft sub<br/>custom image · VNet · stateful ≤7 d"]:::mdp
    end
    subgraph GH["GitHub Actions"]
      direction TB
      GS["Standard GitHub-hosted<br/>public: 4 vCPU free<br/>private: 2 vCPU from included compute"]:::gs
      GL["Larger runners (Team/Enterprise)<br/>static IP · Azure private networking<br/>GPU · custom images"]:::gl
      GSH["Self-hosted / ARC<br/>free minutes · you pay the host<br/>avoid on public repos"]:::sh
    end
    NEED{"Need private network,<br/>bigger box or custom image?"}:::q
    NEED -->|"No"| MH
    NEED -->|"No"| GS
    NEED -->|"Yes, managed"| MDP
    NEED -->|"Yes, managed"| GL
    NEED -->|"Yes, full control"| SH
    NEED -->|"Yes, full control"| GSH
    classDef mh fill:#0984e3,stroke:#074f8a,color:#ffffff
    classDef sh fill:#636e72,stroke:#2d3436,color:#ffffff
    classDef mdp fill:#00b894,stroke:#006b56,color:#ffffff
    classDef gs fill:#2d3436,stroke:#fdcb6e,stroke-width:2px,color:#ffffff
    classDef gl fill:#6c5ce7,stroke:#3d2f9e,color:#ffffff
    classDef q fill:#fdcb6e,stroke:#b38a1e,color:#2d3436
```

**Design checklist (cost, tool selection, licences, connectivity, maintainability)**, mapped to the study-guide wording ([study guide](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/az-401)):

| Requirement | Pick | Why (source) |
|---|---|---|
| Zero maintenance, standard tools, public endpoints only | Microsoft-hosted / standard GitHub-hosted | Images maintained for you, fresh VM per job ([hosted](https://learn.microsoft.com/en-us/azure/devops/pipelines/agents/hosted?view=azure-devops), [GitHub-hosted](https://docs.github.com/en/actions/concepts/runners/github-hosted-runners)) |
| Reach private Azure resources (VNet) with low ops effort | **Managed DevOps Pools** (ADO) / **larger runners with Azure private networking** (GitHub) | VNet support without managing VMs ([MDP](https://learn.microsoft.com/en-us/azure/devops/managed-devops-pools/overview?view=azure-devops), [larger runners](https://docs.github.com/en/actions/concepts/runners/larger-runners)) |
| Firewall allow-list by fixed IP | Larger runners with **static IPs** (GitHub). For Microsoft-hosted agents, IP ranges vary weekly, so allow-list every region in your geography | ([larger runners](https://docs.github.com/en/actions/concepts/runners/larger-runners), [hosted networking](https://learn.microsoft.com/en-us/azure/devops/pipelines/agents/hosted?view=azure-devops)) |
| Warm caches between runs | MDP **stateful** agents (≤ 7 days) or a self-hosted agent | ([MDP scaling](https://learn.microsoft.com/en-us/azure/devops/managed-devops-pools/configure-scaling?view=azure-devops)) |
| Job longer than 60 min (ADO free tier) or 360 min (ADO paid hosted) | Paid hosted job (360 min), self-hosted (no limit) or MDP (≤ 2 days per job) | ([parallel jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/licensing/concurrent-jobs?view=azure-devops), [MDP](https://learn.microsoft.com/en-us/azure/devops/managed-devops-pools/overview?view=azure-devops)) |
| PRs from untrusted forks | Microsoft-hosted agents. VMs are deleted after the build, "so there's no lasting impact if they're compromised" | ([GitHub repos: forks](https://learn.microsoft.com/en-us/azure/devops/pipelines/repos/github?view=azure-devops)) |

### 1.4 Cost and licences

**Azure DevOps Services: parallel jobs** ([parallel jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/licensing/concurrent-jobs?view=azure-devops), [pricing page](https://azure.microsoft.com/en-us/pricing/details/devops/azure-devops-services/)):
- A parallel job = capacity to run **one job at a time**, organization-wide. It's shared by all projects and can't be dedicated to a project or pool.
- **Microsoft-hosted free tier** (private projects): 1 job, **60 min per run, 1,800 min/month**. It must be **enabled** by linking billing to an Azure subscription. Paid hosted job: **$40/month** each, 360 min per job, no monthly cap. Buying your first paid job removes the time limits but you still have **one** job. To run two concurrently you buy **two**.
- **Self-hosted free tier**: **1 job** (+1 per Visual Studio Enterprise subscriber) with unlimited minutes. Extra jobs are **$15/month** each. You can register any number of agents, but billing is by concurrent jobs.
- A run waiting for an **approval** doesn't consume a parallel job. Server jobs don't either.
- **MDP cost** = Azure VM/disk/egress at standard rates **+ self-hosted parallel jobs** (the pool's *Maximum agents* doesn't buy concurrency, so 5 agents with 1 free job still run 1 job at a time). With standby agents you pay for idle hours ([MDP pricing](https://learn.microsoft.com/en-us/azure/devops/managed-devops-pools/pricing?view=azure-devops)). Example: Linux `Standard_D2as_v5` in Central India is **₹5.2947/hour** pay-as-you-go (Azure Retail Prices API, fetched 1 Dec 2026: [query](https://prices.azure.com/api/retail/prices?currencyCode='INR'&$filter=serviceName%20eq%20'Virtual%20Machines'%20and%20armRegionName%20eq%20'centralindia'%20and%20armSkuName%20eq%20'Standard_D2as_v5'%20and%20priceType%20eq%20'Consumption')).
- Public projects are retired. Existing ones convert to private in 2027 ([parallel jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/licensing/concurrent-jobs?view=azure-devops)).

**GitHub Actions** ([Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions)):
- **Free** for standard GitHub-hosted runners in **public repos**, for GitHub Pages and for Dependabot. Self-hosted runners are free too.
- Private repos draw from a monthly **included compute amount in USD**, not minutes: **GitHub Free $12**, **GitHub Pro $18**, Team $18, Enterprise Cloud $300. Rates: Linux 2-core **$0.006/min**, Linux 1-core (`ubuntu-slim`) $0.002, Windows 2-core $0.010, macOS $0.062. Artifact storage: 500 MB on Free, 1 GB on Pro. Cache: 10 GB per repo.
- No payment method = usage **blocked** once the included amount runs out. Larger runners need a payment method and are billed even in public repos.
- **Copilot Pro / Copilot Free are Copilot plans, not GitHub plans**. Your Actions allowance comes from your GitHub account plan (Free or Pro). Copilot cloud agent and Copilot code review **consume Actions minutes** from that allowance in private repos. Code review is free in public repos ([Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions), [about cloud agent](https://docs.github.com/en/copilot/concepts/agents/cloud-agent/about-cloud-agent)). Since 1 June 2026, Copilot plans bill AI usage in **GitHub AI Credits** instead of premium requests ([changelog, 1 Jun 2026](https://github.blog/changelog/2026-06-01-updates-to-github-copilot-billing-and-plans/)).

### 1.5 Integrating Azure Pipelines with GitHub repositories

Source for this section: [Build GitHub repositories](https://learn.microsoft.com/en-us/azure/devops/pipelines/repos/github?view=azure-devops) unless another link is given.

| Authentication type | Pipelines run as | GitHub **Checks** | Notes |
|---|---|---|---|
| **1. GitHub App** (recommended for CI) | The **Azure Pipelines** identity | **Yes** (build, test and coverage results shown in GitHub) | Install on the user/org for **selected repos** (all repos = the token can reach private ones too). Once installed, it becomes the default auth for new pipelines. Requires org owner or repo admin to install |
| **2. OAuth** | Your personal GitHub identity | No | Simplest for personal repos. Status updates are posted as you. Revoke in GitHub → OAuth Apps |
| **3. PAT** | Your personal GitHub identity | No | Scopes `repo`, `admin:repo_hook`, `read:user`, `user:email`. Stored in a GitHub service connection |

Facts the exam likes:
- **GitHub App permissions**: write to code (only when *you* ask it to commit a YAML file), read metadata, **read/write checks**, read/write pull requests.
- **Multiple Azure DevOps orgs** for one repo: only the **first** org's pipelines are triggered automatically by commits/PRs. Others can still run manually or on a schedule. Comment `/azp where` on a PR to see which org the repo is mapped to.
- **Status as a required check**: build the pipeline once so GitHub learns its name, then pick it in branch protection / rulesets. If it isn't in the list, check that you use **GitHub App** auth and that the pipeline **ran in the last week**.
- **Path exclusions**: when a PR build is skipped because of a path filter, Azure Pipelines posts a **neutral** status, so a required check doesn't hang (required checks pass on `successful`, `skipped` or `neutral`: [protected branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches)). GitHub Actions is different: a workflow skipped by `paths`/`branches` filters leaves its checks **Pending**, which **blocks** a PR that requires them ([workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax)).
- **Forks**: since Sprint 229, new orgs/projects default to **Disable building pull requests from forked repositories**. Secrets aren't given to fork builds by default. **Securely build** forces comment-triggered builds without secrets.
- **Comment triggers**: `/AzurePipelines run [pipeline]` or `/azp run`. Enable *Require a team member's comment before building a pull request* (all PRs, or only non-team members). Only owners/collaborators with **Write** can trigger. Replies appear only with the **GitHub App**. Sprint 275 lets you set comment requirements **separately for fork PRs and same-repo PRs** ([Sprint 275](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/pipelines/sprint-275-update)).
- **Users**: GitHub users get no access to Azure Pipelines automatically, so notifications go to Azure DevOps identities.
- **Performance**: best ≤ 50 pipelines per repo, acceptable ≤ 100.

```mermaid
sequenceDiagram
    autonumber
    participant Dev as Developer
    participant GH as GitHub repo<br/>(az401-lab-app)
    participant App as Azure Pipelines<br/>GitHub App
    participant AZP as Azure Pipelines<br/>(org/az401-lab)
    participant Agent as Microsoft-hosted agent
    Dev->>GH: push to day8-triggers / open PR to main
    GH->>App: webhook (push / pull_request)
    App->>AZP: evaluate trigger + pr (branch & path filters)
    alt filters match
        AZP->>Agent: queue job (1 parallel job)
        Agent-->>AZP: logs, test results
        AZP-->>GH: Check run "az401-day8-ci" ✔ / ✖
    else excluded by path
        AZP-->>GH: neutral status (no run)
    end
    GH-->>Dev: ruleset can require the check before merge
```

### 1.6 Pipeline trigger rules

#### Azure Pipelines (YAML)

Source: [Build GitHub repositories](https://learn.microsoft.com/en-us/azure/devops/pipelines/repos/github?view=azure-devops) unless another link is given.

- **CI trigger (`trigger:`)**: with no `trigger`, the default is *all branches* (unless the *Disable implied YAML CI trigger* setting is on). Once you write a `trigger`, only the included branches trigger. Includes are processed first, then excludes. `exclude` without `include` = include `*`. `trigger: none` turns CI off. For CI, the YAML **in the pushed branch** is evaluated.
- **Paths**: relative to repo root, **case-sensitive**, wildcards `*`, `**`, `?` supported, order doesn't matter. An excluded folder can only be re-included at a deeper path. **No variables** in paths. When a **new branch** is pushed, a pipeline with path filters runs only if the branch has changes to matching files.
- **Tags**: `trigger.tags.include/exclude` (or `refs/tags/...` in `branches`). With no tag filter, tags don't trigger. If you combine branch and tag filters, **either** match fires the run.
- **Batch (`batch: true`)**: while a run is in progress, later pushes wait and are built together in one run. Not supported for repository-resource triggers. With multi-stage pipelines/approvals, a run must finish before the next starts, so split CI and CD instead.
- **Skip**: `[skip ci]`, `[ci skip]`, `skip-checks: true`, `[skip azp]`, `***NO_CI***` in any commit of the push. A PR-triggered run on the merge commit runs regardless.
- **PR trigger (`pr:`)**, **GitHub and Bitbucket Cloud only**. With no `pr`, PRs to **all** branches are validated. It builds the **merge commit** (`refs/pull/N/merge`), so the YAML used is the merge of source + target. `autoCancel` defaults to `true`. `drafts` defaults to `true` (set `false` to skip drafts). `pr: none` opts out. For **Azure Repos**, PR validation comes from a **build validation branch policy**, not `pr:` ([PR trigger schema](https://learn.microsoft.com/en-us/azure/devops/pipelines/yaml-schema/pr?view=azure-pipelines)).
- **UI overrides YAML**: a CI trigger override in the pipeline's *Triggers* settings makes YAML CI triggers ignored. UI-defined scheduled triggers make YAML schedules ignored ([scheduled triggers](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/scheduled-triggers?view=azure-devops)).
- **Condition on trigger type**: `Build.Reason` = `IndividualCI`, `BatchedCI`, `PullRequest`, `Schedule`, `Manual`, `ResourceTrigger`… ([predefined variables](https://learn.microsoft.com/en-us/azure/devops/pipelines/build/variables?view=azure-devops)).

**Scheduled triggers (`schedules:`)** ([scheduled triggers](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/scheduled-triggers?view=azure-devops)):
- Cron is **UTC** (02:00 IST = `30 20 * * *` the previous UTC day). No pipeline variables. Must be in the **main YAML file**, not templates. Copilot can help you write the cron.
- `always: false` (default) runs only if code or pipeline changed since the **last successful scheduled run**. `always: true` runs every time.
- `batch: true` skips a scheduled run while the previous scheduled run is still in progress, but `always: true` overrides that.
- Schedules are evaluated **per branch**: a branch is scheduled only if the YAML **in that branch** includes it in `branches`. Re-evaluated when the pipeline is created, its YAML is updated, or a branch is created.
- `Build.CronSchedule.DisplayName` tells you which schedule fired.
- YAML pipelines on GitHub have CI and PR triggers **on by default**. For schedule-only, set `trigger: none` and `pr: none`.

**Pipeline-completion triggers (`resources.pipelines[].trigger`)** ([pipeline triggers](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/pipeline-triggers?view=azure-devops)):
- `trigger: true` or filters on `branches`, `tags` (AND-ed) and `stages` (all listed stages complete). `project:` is needed only when the source pipeline is in another project.
- Branch filters are read from the YAML in the triggered pipeline's **Default branch for manual and scheduled builds**. That's the classic reason "my completion trigger doesn't fire" for a new branch.
- Same repo: both pipelines use the same commit. Different repos: the triggered pipeline uses its default branch.
- Not supported inside templates. If B has both a CI trigger and a completion trigger on A in the same repo, one push gives **two** runs of B, so set `trigger: none` in B.

#### GitHub Actions (`on:`)

Sources: [events](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows), [workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax), [concurrency](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency).

- `push`: `branches`/`branches-ignore`, `tags`/`tags-ignore`, `paths`/`paths-ignore`. You can't use both `x` and `x-ignore` for one event, so use `!pattern` negation inside `paths`. Branch **and** path filters must **both** match. **Path filters aren't evaluated for tag pushes**. Define only `tags` → branch pushes don't run (and vice versa). No events for more than 3 tags pushed at once.
- `pull_request`: default activity types `opened`, `synchronize`, `reopened`. It runs on the **merge ref** `refs/pull/N/merge`, and doesn't run if the PR has a merge conflict. PRs opened/updated with `GITHUB_TOKEN` create runs that **require approval**.
- `schedule`: POSIX cron, **UTC by default**, optional IANA **`timezone:`** (e.g. `Asia/Kolkata`, shipped 19 Mar 2026: [changelog](https://github.blog/changelog/2026-03-19-github-actions-late-march-2026-updates/)). Shortest interval **5 min**. Runs only on the **default branch's latest commit** and only if the file is on the default branch. Can be delayed or dropped at the top of the hour. Auto-disabled after **60 days without activity in public repos**.
- `workflow_dispatch`: manual, with up to 25 typed `inputs`. The **Run workflow** button needs the file on the default branch.
- `workflow_run`: runs after another workflow is `requested`/`in_progress`/`completed`. It gets secrets and write tokens even if the triggering workflow didn't, so never run untrusted code from it. Max **3 levels** of chaining. The file must be on the default branch.
- `concurrency`: `group` (case-insensitive) + `cancel-in-progress`. By default only **one pending** run per group (newer replaces older). **`queue: max`** allows up to 100 pending runs (shipped 7 May 2026: [changelog](https://github.blog/changelog/2026-05-07-github-actions-concurrency-groups-now-allow-larger-queues/)) and can't be combined with `cancel-in-progress: true`.

| Need | Azure Pipelines YAML | GitHub Actions |
|---|---|---|
| CI on main + release branches | `trigger: branches: include: [main, releases/*]` | `on: push: branches: [main, 'releases/**']` |
| Only when `src/` changes, not docs | `paths: include: [src] exclude: [src/docs]` | `paths: ['src/**', '!src/docs/**']` |
| Skipped by path → required check | **Neutral** status posted (doesn't block) | Check stays **Pending** (blocks) |
| PR validation | `pr:` (GitHub, Bitbucket Cloud) or build-validation policy (Azure Repos) | `pull_request` (+ `branches`, `paths`) |
| Coalesce rapid pushes | `trigger: batch: true` | `concurrency:` with `cancel-in-progress` or `queue: max` |
| Nightly | `schedules: - cron: '30 20 * * *'` (UTC only), `always:` | `schedule: - cron: '0 2 * * *'` + `timezone: Asia/Kolkata` |
| Run after another pipeline | `resources.pipelines[].trigger` | `workflow_run` |
| Manual with inputs | `parameters:` + Run pipeline | `workflow_dispatch: inputs:` |
| Skip CI for a commit | `[skip ci]`, `[skip azp]`, `***NO_CI***` | `[skip ci]`, `[skip actions]` … ([skip runs](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/skip-workflow-runs)) |

```mermaid
flowchart LR
    E(["Git event"]):::ev --> B{"Branch / tag<br/>filter match?"}:::q
    B -->|no| X1["No run"]:::no
    B -->|yes| P{"Path filter match?<br/>(not for GH tag pushes)"}:::q
    P -->|no| N1["ADO: neutral status<br/>GH: check Pending"]:::warn
    P -->|yes| S{"[skip ci] in commits?"}:::q
    S -->|yes| X2["No CI run"]:::no
    S -->|no| C{"Run already in progress?"}:::q
    C -->|"ADO batch: true"| BA["Wait, then one<br/>batched run"]:::run
    C -->|"GH concurrency"| CA["cancel-in-progress<br/>or queue: max"]:::run
    C -->|"no"| R["Run on agent/runner"]:::run
    classDef ev fill:#2d3436,stroke:#fdcb6e,stroke-width:2px,color:#ffffff
    classDef q fill:#fdcb6e,stroke:#b38a1e,color:#2d3436
    classDef no fill:#d63031,stroke:#7f1d1d,color:#ffffff
    classDef warn fill:#e17055,stroke:#8a3b26,color:#ffffff
    classDef run fill:#00b894,stroke:#006b56,color:#ffffff
```

### 1.7 Copilot and MCP for pipelines (checked 1 Dec 2026)

- **Develop pipelines in YAML with Copilot**: it's a study-guide bullet ([study guide](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/az-401)). Use Copilot Chat in VS Code to draft or convert YAML (e.g. "convert this azure-pipelines.yml to a GitHub Actions workflow"), then **review** it. Microsoft's schedule docs suggest Copilot for cron expressions, and you still must remember **UTC** in Azure Pipelines ([scheduled triggers](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/scheduled-triggers?view=azure-devops)). The mapping table in [migrate from Azure Pipelines](https://docs.github.com/en/actions/tutorials/migrate-to-github-actions/manual-migrations/migrate-from-azure-pipelines) is the reference to check Copilot's answer against.
- **Copilot cloud agent on runners**: `.github/workflows/copilot-setup-steps.yml` must contain a single job named **`copilot-setup-steps`**. It runs only from the **default branch** and can switch Copilot to **larger runners**, **self-hosted runners**, or **Windows** (Windows is recommended only with self-hosted or private-networked larger runners, because the agent firewall isn't Windows-compatible) ([customize the agent environment](https://docs.github.com/en/copilot/how-tos/use-copilot-agents/cloud-agent/customize-the-agent-environment)). Each session on Actions has a hard **59-minute** limit ([about cloud agent](https://docs.github.com/en/copilot/concepts/agents/cloud-agent/about-cloud-agent)).
- **MCP**: Azure DevOps MCP server pipeline tools are `pipelines_definition` (list), `pipelines_run` (get/list), `pipelines_build`, `pipelines_build_log`, `pipelines_artifact` and `pipelines_write` (`run_pipeline`, `create_pipeline`, …) ([TOOLSET.md](https://github.com/microsoft/azure-devops-mcp/blob/main/docs/TOOLSET.md)). GitHub MCP server has `actions_list`, `actions_get` and `actions_run_trigger` (e.g. `run_workflow` with `ref` + `inputs`) ([github-mcp-server](https://github.com/github/github-mcp-server)). Trigger **rules** themselves live in YAML, so agents change them through PRs, and your branch rules gate those PRs.

### 1.8 What changed recently (teach current features only)

- **Ubuntu 26.04** hosted image GA (29 Sep 2026). **Ubuntu 22.04** deprecated, removal 17 Apr 2027. **Windows Server 2025 + VS 2026** GA, and `windows-latest` moves to it ([Microsoft-hosted agents](https://learn.microsoft.com/en-us/azure/devops/pipelines/agents/hosted?view=azure-devops)).
- **Azure DevOps service connection with Entra workload identity** replaces PATs for pipelines calling Azure DevOps. **Fork vs same-repo comment requirements** for GitHub PR validation. **Apple Silicon** pay-as-you-go agents (preview) ([Sprint 275](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/pipelines/sprint-275-update)).
- Pipeline builds moving to **Entra-issued access tokens** ([Sprint 278](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/pipelines/sprint-278-update)). **Abandon run**, **out-of-order stage execution**, **force-cancel** ([Sprint 281](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/sprint-281-update)).
- GitHub Actions: schedule **`timezone`** (Mar 2026), concurrency **`queue: max`** (May 2026), billing shown as **included compute in USD**, and Copilot code review consuming Actions minutes (Jun 2026) (changelogs linked above, [Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions)).

---
## 2. Hands-on labs (about 2.25 h, ₹0 for A–D, a few rupees for optional E)

| Lab | What you build | Platform | Cost |
|---|---|---|---|
| A | Azure Pipeline on the GitHub repo through the **Azure Pipelines GitHub App**, with branch/path filters, `batch`, PR trigger, and a GitHub **Check** | Azure DevOps + GitHub | ₹0 (free hosted job) |
| B | **Scheduled triggers** (`always`, UTC cron) and a **pipeline-completion trigger**, plus the "default branch" trap | Azure DevOps | ₹0 |
| C | The **equivalent GitHub Actions** workflows: `push`/`pull_request` with paths, tags, `concurrency`, `workflow_dispatch`, `schedule` with `timezone`, `workflow_run`. Copilot drafts the YAML | GitHub | ₹0 (public repo) |
| D (optional) | **Self-hosted** Azure Pipelines agent + GitHub runner on your own PC | Both | ₹0 |
| E (optional) | **Managed DevOps Pool** (1 agent, stateless, no standby) running one job, then deleted | Azure + ADO | ≈ ₹5–15 |
| F (optional) | Copilot + MCP: inspect runs, queue a pipeline, trigger a workflow | Both | Your Copilot allowance |

### Prerequisites

#### Accounts and licences

| Item | Requirement | Used in |
|---|---|---|
| **Azure DevOps** | Your Entra-backed org from Day 1, **Basic** access, project `az401-lab`, and the **Microsoft-hosted free parallel job** enabled (Day 6). The free grant needs billing linked to an Azure subscription ([parallel jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/licensing/concurrent-jobs?view=azure-devops)) | A, B, D, E |
| **GitHub** | Personal account `vijayraavi` (GitHub Free or Pro) that owns the **public** repo `az401-lab-app`. Standard runners are free in public repos ([Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions)) | A, C, D |
| **Copilot** | Copilot Pro (yours) for Copilot Chat in VS Code. Cloud agent is optional ([about cloud agent](https://docs.github.com/en/copilot/concepts/agents/cloud-agent/about-cloud-agent)) | C, F |
| **Azure** | Your MCT subscription (₹8,000/month cap). Only Lab E creates Azure resources | E |

#### Tools and minimum versions

| Tool | Version | Why |
|---|---|---|
| PowerShell | **7.4+** (`pwsh`) on Windows, or bash on Ubuntu 22.04/24.04 | All commands come in both flavours |
| Git | 2.40+ | Branch, commit, tag, push |
| GitHub CLI `gh` | 2.60+ | PRs, checks, workflow runs, REST calls ([gh manual](https://cli.github.com/manual/)) |
| Azure CLI | Current. The `azure-devops` extension reference lists **2.92.0 or higher** ([az pipelines](https://learn.microsoft.com/en-us/cli/azure/pipelines?view=azure-cli-latest)). The `mdp` extension needs 2.57.0+ ([MDP CLI quickstart](https://learn.microsoft.com/en-us/azure/devops/managed-devops-pools/quickstart-azure-cli?view=azure-devops)) | `az pipelines`, `az devops`, `az mdp` |
| Node.js | **24 LTS** | Local tests (same as CI) |
| VS Code + GitHub Copilot Chat | Current | Lab C step 1, Lab F |
| jq (bash only) | 1.6+ | JSON parsing in bash |

#### Permissions and roles

| Where | Role / permission | Needed for |
|---|---|---|
| GitHub `az401-lab-app` | **Owner/admin** (installing the Azure Pipelines app requires an org owner or repo admin) ([GitHub repos](https://learn.microsoft.com/en-us/azure/devops/pipelines/repos/github?view=azure-devops)) | A (app install), C (rulesets/workflows) |
| Azure DevOps `az401-lab` | **Project Administrators** (you created it on Day 1). This covers creating pipelines, the GitHub service connection, and a project agent pool | A, B, D |
| Azure DevOps org | **Project Collection Administrator** only if you have to enable parallel jobs/billing | prerequisite |
| Azure subscription | **Contributor** on the subscription (registers providers, creates RG + dev center) and **DevOps Infrastructure Contributor** as the least-privileged role for the pool. **Project-level agent pools Administrator/Creator** in ADO ([MDP prerequisites](https://learn.microsoft.com/en-us/azure/devops/managed-devops-pools/prerequisites?view=azure-devops)) | E |

#### Sign-in and environment

Sign in once per shell: `az login` (pick the MCT subscription), `gh auth login` (github.com, HTTPS), and `git config --global user.name/user.email` if not set. Then set the lab-wide variables in the verify block below. Every later command uses them, so **keep the same shell** or re-run the variable lines.

#### Earlier lab outputs this day depends on

| Dependency | From | Used in |
|---|---|---|
| ADO org + project `az401-lab`, `az devops` defaults | Day 1 Lab A/B | A, B, D, E |
| Microsoft-hosted free parallel job working | Day 6 | A, B |
| Public repo `vijayraavi/az401-lab-app`, ruleset `main-traceability` (requires `require-ab-link`) | Day 1 Lab C, Day 4 | A, C |
| Day 1 user story ID (for `AB#` in PR descriptions) | Day 1 Lab B | A step 5, C step 6 |
| Day 7 cleanup done (no `day7-quality-gate` ruleset left) | Day 7 | A, C |

#### Verify prerequisites

**PowerShell**
```powershell
# Lab-wide variables. Replace <org> with your Entra-backed Azure DevOps org name and <story-id> with the Day 1 user story ID.
$org = "<org>"; $proj = "az401-lab"; $me = "vijayraavi"; $ghRepo = "$me/az401-lab-app"; $branch = "day8-triggers"; $work = "$HOME/az401-day8"; $story = "<story-id>"
# Names created today (used again in cleanup).
$pipe = "az401-day8-ci"; $pipeDown = "az401-day8-downstream"; $pool = "az401-day8-selfhosted"; $rgMdp = "rg-az401-day8-mdp"; $loc = "centralindia"
# Tool versions: PowerShell, Git, GitHub CLI, Node, Azure CLI + extensions.
$PSVersionTable.PSVersion; git --version; gh --version; node --version; az version --query '{cli:"azure-cli", ext:extensions}' -o json
# Default org/project for az devops/pipelines, then confirm the project exists.
az devops configure --defaults organization="https://dev.azure.com/$org" project="$proj"
az devops project show --project $proj --query "{name:name, state:state}" -o table
# Existing pipelines (expect no az401-day8-* yet).
az pipelines list --query "[].name" -o tsv
# gh is signed in as vijayraavi, the lab repo is public, and its rulesets (expect main-traceability only).
gh auth status
gh repo view $ghRepo --json visibility,defaultBranchRef
gh api "repos/$ghRepo/rulesets" --jq '.[].name'
```

**Ubuntu (bash)**
```bash
# Lab-wide variables. Replace <org> with your Entra-backed Azure DevOps org name and <story-id> with the Day 1 user story ID.
ORG="<org>"; PROJ=az401-lab; ME=vijayraavi; GH_REPO="$ME/az401-lab-app"; BRANCH=day8-triggers; WORK="$HOME/az401-day8"; STORY="<story-id>"
# Names created today (used again in cleanup).
PIPE=az401-day8-ci; PIPE_DOWN=az401-day8-downstream; POOL=az401-day8-selfhosted; RG_MDP=rg-az401-day8-mdp; LOC=centralindia
# Tool versions: Git, GitHub CLI, Node, jq, Azure CLI + extensions.
git --version; gh --version; node --version; jq --version; az version --query '{cli:"azure-cli", ext:extensions}' -o json
# Default org/project for az devops/pipelines, then confirm the project exists.
az devops configure --defaults organization="https://dev.azure.com/$ORG" project="$PROJ"
az devops project show --project "$PROJ" --query "{name:name, state:state}" -o table
# Existing pipelines (expect no az401-day8-* yet).
az pipelines list --query "[].name" -o tsv
# gh is signed in as vijayraavi, the lab repo is public, and its rulesets (expect main-traceability only).
gh auth status
gh repo view "$GH_REPO" --json visibility,defaultBranchRef
gh api "repos/$GH_REPO/rulesets" --jq '.[].name'
```

**Expected result:** PowerShell 7.4+, Node `v24.x`, `azure-cli` with `azure-devops` listed, project `az401-lab` `wellFormed`, no `az401-day8-*` pipelines, `Logged in to github.com account vijayraavi`, `"visibility":"PUBLIC"`, default branch `main`, and the single ruleset `main-traceability`.
**Common errors:** `az devops` asks for login: run `az login` again (Entra-backed orgs accept your Azure CLI token). `HTTP 404` from `gh api .../rulesets`: wrong repo name in `$ghRepo`. A leftover `day7-quality-gate` ruleset: finish the Day 7 cleanup first, or PRs today will wait for a Day 7 check.

---

### Lab A: Azure Pipelines on a GitHub repo: GitHub App, branch/path filters, batch, PR checks (45 min, ₹0)

**Lab-specific prerequisites:** the verify block above passed. Microsoft-hosted free job working. You're the admin of `az401-lab-app`. Work folder: `~/az401-day8`.

#### Step 1: Create the lab branch with a tiny app, a docs folder and the pipeline YAML

**Goal:** `day8-triggers` holds `day8/` (app + tests + docs) and `day8/azure-pipelines.yml`.
**Why:** *Develop and implement pipeline trigger rules*. The YAML **in the pushed branch** decides whether CI runs, and path filters are relative to the repo root ([GitHub repos: CI triggers](https://learn.microsoft.com/en-us/azure/devops/pipelines/repos/github?view=azure-devops)).

**PowerShell**
```powershell
# Fresh work folder, clone the lab repo, create the lab branch from main.
New-Item -ItemType Directory -Force -Path $work | Out-Null; Set-Location $work
gh repo clone $ghRepo; Set-Location "$work/az401-lab-app"; git switch -c $branch
# App folders: src (code), test (node:test), docs (excluded from triggers).
New-Item -ItemType Directory -Force -Path day8/src, day8/test, day8/docs | Out-Null
# package.json: "npm test" runs the built-in Node test runner over test/.
Set-Content -Path day8/package.json -Value @'
{ "name": "az401-day8", "version": "0.8.0", "private": true, "type": "module",
  "scripts": { "test": "node --test test/" } }
'@
# src/greet.js: one pure function to test.
Set-Content -Path day8/src/greet.js -Value @'
export function greet(name = "AZ-401") { return `Hello, ${name}!`; }
'@
# test/greet.test.js: two unit tests.
Set-Content -Path day8/test/greet.test.js -Value @'
import { test } from "node:test";
import assert from "node:assert/strict";
import { greet } from "../src/greet.js";
test("default name", () => assert.equal(greet(), "Hello, AZ-401!"));
test("custom name", () => assert.equal(greet("Vijay"), "Hello, Vijay!"));
'@
# docs/NOTES.md: changes here must NOT start CI (path exclude).
Set-Content -Path day8/docs/NOTES.md -Value "# Day 8 notes"
# Run the tests locally first (expect: pass 2).
Push-Location day8; npm test; Pop-Location
# Open the pipeline file in VS Code; paste the YAML below and save.
code day8/azure-pipelines.yml
```

**Ubuntu (bash)**
```bash
# Fresh work folder, clone the lab repo, create the lab branch from main.
mkdir -p "$WORK" && cd "$WORK"
gh repo clone "$GH_REPO" && cd "$WORK/az401-lab-app" && git switch -c "$BRANCH"
# App folders: src (code), test (node:test), docs (excluded from triggers).
mkdir -p day8/src day8/test day8/docs
# package.json: "npm test" runs the built-in Node test runner over test/.
cat > day8/package.json <<'JSON'
{ "name": "az401-day8", "version": "0.8.0", "private": true, "type": "module",
  "scripts": { "test": "node --test test/" } }
JSON
# src/greet.js: one pure function to test.
cat > day8/src/greet.js <<'JS'
export function greet(name = "AZ-401") { return `Hello, ${name}!`; }
JS
# test/greet.test.js: two unit tests.
cat > day8/test/greet.test.js <<'JS'
import { test } from "node:test";
import assert from "node:assert/strict";
import { greet } from "../src/greet.js";
test("default name", () => assert.equal(greet(), "Hello, AZ-401!"));
test("custom name", () => assert.equal(greet("Vijay"), "Hello, Vijay!"));
JS
# docs/NOTES.md: changes here must NOT start CI (path exclude).
echo "# Day 8 notes" > day8/docs/NOTES.md
# Run the tests locally first (expect: pass 2).
(cd day8 && npm test)
# Open the pipeline file in VS Code; paste the YAML below and save.
code day8/azure-pipelines.yml
```

`day8/azure-pipelines.yml` (YAML, single version):
```yaml
# CI trigger: pushes to main or the lab branch, only when day8/ changes (day8/docs excluded).
# batch: while a run is in progress, later pushes wait and are built together in ONE run.
trigger:
  batch: true
  branches:
    include:
    - main
    - day8-triggers
  paths:
    include:
    - day8
    exclude:
    - day8/docs

# PR trigger (GitHub/Bitbucket Cloud only): PRs that target main and touch day8/ (docs excluded).
# drafts: false skips draft PRs; autoCancel: true cancels an older run when the PR gets a new push.
pr:
  autoCancel: true
  drafts: false
  branches:
    include:
    - main
  paths:
    include:
    - day8
    exclude:
    - day8/docs

# Scheduled triggers (Lab B). Cron is ALWAYS UTC: 20:30 UTC = 02:00 IST; 03:30 UTC Monday = 09:00 IST Monday.
# Each schedule only applies to branches listed here, in THIS branch's copy of the file.
schedules:
- cron: '30 20 * * *'
  displayName: Nightly 0200 IST if changed
  branches:
    include:
    - day8-triggers
  always: false
- cron: '30 3 * * 1'
  displayName: Weekly Mon 0900 IST always
  branches:
    include:
    - day8-triggers
  always: true

# Microsoft-hosted agent (Azure Pipelines pool): fresh Ubuntu 24.04 VM per job, uses the free parallel job.
pool:
  vmImage: ubuntu-latest

steps:
# Shallow checkout of the commit being built (merge commit for PR runs).
- checkout: self
  fetchDepth: 1
# Install Node 24 on the agent.
- task: UseNode@1
  inputs:
    version: '24.x'
# Print WHY this run started: Build.Reason = IndividualCI | BatchedCI | PullRequest | Schedule | Manual.
# Build.CronSchedule.DisplayName is set only for scheduled runs; otherwise the macro stays as literal text.
- script: |
    echo "Build.Reason=$(Build.Reason)"
    echo "Schedule=$(Build.CronSchedule.DisplayName)"
    echo "SourceBranch=$(Build.SourceBranch)"
  displayName: Show why this run started
# Unit tests from the app folder.
- script: npm test
  workingDirectory: day8
  displayName: Unit tests (node:test)
```

Works in both (PowerShell and bash, inside `~/az401-day8/az401-lab-app`):
```bash
# Stage the app + pipeline, commit, and publish the branch (no Azure pipeline exists yet, so nothing runs in ADO).
git add day8
git commit -m "Day 8: app, docs and Azure Pipelines YAML with branch/path/PR/schedule triggers"
git push -u origin day8-triggers
```

**Expected result:** `npm test` prints `ℹ pass 2`. The push creates branch `day8-triggers` on GitHub. No Actions run starts: `traceability.yml` only listens to `pull_request`.
**Common errors:** `SyntaxError: Cannot use import statement`: `"type": "module"` is missing from `package.json`. `remote: Permission denied`: `gh auth status` shows a different account. In PowerShell the backticks inside `greet.js` are safe because the here-string is single-quoted (`@'…'@`).

#### Step 2: Create the pipeline in Azure DevOps and install the Azure Pipelines GitHub App (portal)

**Goal:** a YAML pipeline in `az401-lab` that points at `day8/azure-pipelines.yml` on GitHub and authenticates with the **GitHub App**.
**Why:** *Design and implement integration between Azure Pipelines and GitHub repositories*. The GitHub App is the recommended auth type: builds run as the Azure Pipelines identity, and only the app posts **GitHub Checks** ([GitHub repos: authentication](https://learn.microsoft.com/en-us/azure/devops/pipelines/repos/github?view=azure-devops)).

Portal path: **dev.azure.com/<org>/az401-lab → Pipelines → New pipeline**:
1. **Where is your code?** → **GitHub** (not "GitHub Enterprise Server", not "Other Git").
2. If prompted, sign in to GitHub and **Authorize Azure Pipelines**.
3. **Select a repository** → `vijayraavi/az401-lab-app`. Because the app isn't installed yet, GitHub opens **Install & Authorize Azure Pipelines** → choose **Only select repositories** → `az401-lab-app` → **Approve & install**. Selecting single repos keeps the app's token away from your other (private) repos (same doc).
4. **Configure your pipeline** → **Existing Azure Pipelines YAML file** → Branch `day8-triggers`, Path `/day8/azure-pipelines.yml` → **Continue**.
5. On **Review**, open the **Run** drop-down → **Save** (don't run yet).

Then rename it and look at what was created:

**PowerShell**
```powershell
# Find the new pipeline (the wizard names it after the repo, e.g. "vijayraavi.az401-lab-app") and keep its ID.
$pipeId = az pipelines list --query "[?contains(name,'az401-lab-app')].id | [0]" -o tsv
# Rename it to the name the downstream pipeline (Lab B) and the GitHub check will use.
az pipelines update --id $pipeId --new-name $pipe --query "{id:id, name:name, yaml:process.yamlFilename}" -o table
# Repository + default branch for manual/scheduled builds (expect GitHub, vijayraavi/az401-lab-app, refs/heads/main).
az pipelines show --id $pipeId --query "{type:repository.type, repo:repository.name, defaultBranch:repository.defaultBranch}" -o table
# The GitHub service connection the wizard created (authorization scheme shows App vs OAuth vs PAT).
az devops service-endpoint list --query "[?type=='GitHub'].{name:name, id:id, scheme:authorization.scheme}" -o table
```

**Ubuntu (bash)**
```bash
# Find the new pipeline (the wizard names it after the repo, e.g. "vijayraavi.az401-lab-app") and keep its ID.
PIPE_ID=$(az pipelines list --query "[?contains(name,'az401-lab-app')].id | [0]" -o tsv)
# Rename it to the name the downstream pipeline (Lab B) and the GitHub check will use.
az pipelines update --id "$PIPE_ID" --new-name "$PIPE" --query "{id:id, name:name, yaml:process.yamlFilename}" -o table
# Repository + default branch for manual/scheduled builds (expect GitHub, vijayraavi/az401-lab-app, refs/heads/main).
az pipelines show --id "$PIPE_ID" --query "{type:repository.type, repo:repository.name, defaultBranch:repository.defaultBranch}" -o table
# The GitHub service connection the wizard created (authorization scheme shows App vs OAuth vs PAT).
az devops service-endpoint list --query "[?type=='GitHub'].{name:name, id:id, scheme:authorization.scheme}" -o table
```

Check the app on the GitHub side (portal): **github.com → your avatar → Settings → Applications → Installed GitHub Apps → Azure Pipelines → Configure** should show **Only select repositories: az401-lab-app** (direct URL `https://github.com/settings/installations`).

**Expected result:** pipeline `az401-day8-ci` with YAML `day8/azure-pipelines.yml`, repo type `GitHub`, default branch `refs/heads/main`. One GitHub service connection created by the wizard. The `scheme` value differs between GitHub App, OAuth and PAT connections. The portal shows it in plain words: **Project settings → Service connections → (connection)** says *GitHub App*. The app is installed on one repo only.
**Common errors:** the repo isn't listed: you aren't its admin, or the app was installed for a different account ([GitHub repos: permissions](https://learn.microsoft.com/en-us/azure/devops/pipelines/repos/github?view=azure-devops)). `You do not have permission to modify this app`: it's already installed, so continue. You picked **Starter pipeline** by mistake: cancel and choose **Existing YAML**, otherwise the wizard commits a new `azure-pipelines.yml` to the repo.

#### Step 3: Prove the branch and path filters (and `[skip ci]`)

**Goal:** a code change runs CI, while a docs-only change and a `[skip ci]` commit don't.
**Why:** path filters are case-sensitive and relative to the root, and `[skip ci]` in any commit of the push skips CI ([GitHub repos: paths, skipping CI](https://learn.microsoft.com/en-us/azure/devops/pipelines/repos/github?view=azure-devops)).

**PowerShell**
```powershell
# 1) Docs-only change: excluded path, expect NO run.
Add-Content day8/docs/NOTES.md "- docs change at $(Get-Date -Format s)"; git commit -am "docs only (excluded path)"; git push
# 2) Code change: included path, expect ONE IndividualCI run.
Add-Content day8/src/greet.js "// touch $(Get-Date -Format s)"; git commit -am "code change (included path)"; git push
# 3) Code change with [skip ci]: expect NO run.
Add-Content day8/src/greet.js "// skip $(Get-Date -Format s)"; git commit -am "tweak [skip ci]"; git push
# Wait ~1 minute, then list this pipeline's runs: reason, source version, result.
Start-Sleep -Seconds 60
az pipelines runs list --pipeline-ids $pipeId --query "[].{id:id, reason:reason, branch:sourceBranch, commit:sourceVersion, status:status, result:result}" -o table
```

**Ubuntu (bash)**
```bash
# 1) Docs-only change: excluded path, expect NO run.
echo "- docs change at $(date -Is)" >> day8/docs/NOTES.md && git commit -am "docs only (excluded path)" && git push
# 2) Code change: included path, expect ONE IndividualCI run.
echo "// touch $(date -Is)" >> day8/src/greet.js && git commit -am "code change (included path)" && git push
# 3) Code change with [skip ci]: expect NO run.
echo "// skip $(date -Is)" >> day8/src/greet.js && git commit -am "tweak [skip ci]" && git push
# Wait ~1 minute, then list this pipeline's runs: reason, source version, result.
sleep 60
az pipelines runs list --pipeline-ids "$PIPE_ID" --query "[].{id:id, reason:reason, branch:sourceBranch, commit:sourceVersion, status:status, result:result}" -o table
```

**Expected result:** exactly **one** run, reason `individualCI`, branch `refs/heads/day8-triggers`, result `succeeded`. Its log step *Show why this run started* prints `Build.Reason=IndividualCI` and `Schedule=$(Build.CronSchedule.DisplayName)` as literal text, because a macro with no value stays unchanged ([variables](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/variables?view=azure-devops)).
**Common errors:** no run at all: the job is queued waiting for a parallel job (check **Organization settings → Pipelines → Parallel jobs**) or `No hosted parallelism has been purchased or granted` ([parallel jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/licensing/concurrent-jobs?view=azure-devops)). The docs push **did** run: you typed `Day8/docs` (paths are case-sensitive). CI triggers overridden in the UI: **Edit → ⋮ → Triggers** must not have *Override the YAML continuous integration trigger* ticked.

#### Step 4: See `batch: true` coalesce rapid pushes

**Goal:** three quick pushes during a running build produce **one** extra run, reason `batchedCI`.
**Why:** batching reduces runs, and the next run starts only after the current one finishes ([GitHub repos: batching CI runs](https://learn.microsoft.com/en-us/azure/devops/pipelines/repos/github?view=azure-devops)).

**PowerShell**
```powershell
# Three code commits pushed ~10 s apart while the first build is still running.
1..3 | ForEach-Object { Add-Content day8/src/greet.js "// batch $_"; git commit -qam "batch push $_"; git push -q; Start-Sleep -Seconds 10 }
# After ~3 minutes: expect one individualCI run for push 1 and one batchedCI run containing pushes 2+3.
Start-Sleep -Seconds 180
az pipelines runs list --pipeline-ids $pipeId --top 3 --query "[].{id:id, reason:reason, commit:sourceVersion, result:result}" -o table
```

**Ubuntu (bash)**
```bash
# Three code commits pushed ~10 s apart while the first build is still running.
for i in 1 2 3; do echo "// batch $i" >> day8/src/greet.js && git commit -qam "batch push $i" && git push -q; sleep 10; done
# After ~3 minutes: expect one individualCI run for push 1 and one batchedCI run containing pushes 2+3.
sleep 180
az pipelines runs list --pipeline-ids "$PIPE_ID" --top 3 --query "[].{id:id, reason:reason, commit:sourceVersion, result:result}" -o table
```

**Expected result:** the newest run has reason `batchedCI` and builds the commit of push 3. There's no separate run for push 2.
**Common errors:** three `individualCI` runs: the first build finished before push 2 arrived (Microsoft-hosted builds can take under 30 s), so push faster or add a `sleep 60` script step temporarily.

#### Step 5: PR trigger, draft PRs, and the GitHub Check

**Goal:** a **draft** PR isn't built. Marking it ready builds the merge commit and shows an **Azure Pipelines check** on the PR.
**Why:** `drafts: false`, the merge-commit build, and Checks via the GitHub App are all exam facts. A required status check must first have run once so GitHub knows its name ([GitHub repos: PR triggers, protected branches](https://learn.microsoft.com/en-us/azure/devops/pipelines/repos/github?view=azure-devops)).

**PowerShell**
```powershell
# Draft PR into main; the AB# link satisfies Day 4's require-ab-link check. Expect NO Azure Pipelines run (drafts: false).
$prUrl = gh pr create --repo $ghRepo --base main --head $branch --draft --title "Day 8: triggers lab (do not merge yet)" --body "Day 8 trigger experiments. Related AB#$story"
$pr = ($prUrl -split '/')[-1]
# Mark it ready for review: now the PR trigger fires on refs/pull/<n>/merge.
Start-Sleep -Seconds 30; gh pr ready $pr --repo $ghRepo
# Ask Azure Pipelines which ADO org this repo is mapped to (reply comes from the GitHub App).
gh pr comment $pr --repo $ghRepo --body "/azp where"
# After ~2 minutes: list checks on the PR (expect require-ab-link AND the Azure Pipelines check).
Start-Sleep -Seconds 120; gh pr checks $pr --repo $ghRepo
# Exact check-run names on the PR head commit: copy the Azure Pipelines one for Step 6.
$head = gh pr view $pr --repo $ghRepo --json headRefOid --jq .headRefOid
gh api "repos/$ghRepo/commits/$head/check-runs" --jq '.check_runs[] | "\(.app.slug)  |  \(.name)  |  \(.conclusion)"'
```

**Ubuntu (bash)**
```bash
# Draft PR into main; the AB# link satisfies Day 4's require-ab-link check. Expect NO Azure Pipelines run (drafts: false).
PR_URL=$(gh pr create --repo "$GH_REPO" --base main --head "$BRANCH" --draft --title "Day 8: triggers lab (do not merge yet)" --body "Day 8 trigger experiments. Related AB#$STORY")
PR=${PR_URL##*/}
# Mark it ready for review: now the PR trigger fires on refs/pull/<n>/merge.
sleep 30 && gh pr ready "$PR" --repo "$GH_REPO"
# Ask Azure Pipelines which ADO org this repo is mapped to (reply comes from the GitHub App).
gh pr comment "$PR" --repo "$GH_REPO" --body "/azp where"
# After ~2 minutes: list checks on the PR (expect require-ab-link AND the Azure Pipelines check).
sleep 120 && gh pr checks "$PR" --repo "$GH_REPO"
# Exact check-run names on the PR head commit: copy the Azure Pipelines one for Step 6.
HEAD_SHA=$(gh pr view "$PR" --repo "$GH_REPO" --json headRefOid --jq .headRefOid)
gh api "repos/$GH_REPO/commits/$HEAD_SHA/check-runs" --jq '.check_runs[] | "\(.app.slug)  |  \(.name)  |  \(.conclusion)"'
```

**Expected result:** while the PR is a draft, `az pipelines runs list` shows no `pullRequest` run. After `gh pr ready`, a run with reason `pullRequest` appears, and the log shows `SourceBranch=refs/pull/<n>/merge`. The Azure Pipelines app replies to `/azp where` with your org. `gh pr checks` lists `require-ab-link` (GitHub Actions) and an `azure-pipelines` app check named after the pipeline (`az401-day8-ci`, possibly with a job suffix).
**Common errors:** no reply to `/azp where`: the pipeline uses OAuth/PAT, and replies only appear with the GitHub App (same doc, *Comment triggers*). The PR run shows up while still a draft: `drafts: false` must be in the YAML on **both** sides of the merge, because the PR build reads the **merged** YAML.

#### Step 6 (optional): Require the Azure Pipelines check with a ruleset, and see why path exclusion doesn't block

**Goal:** a ruleset on `main` requires the Azure Pipelines check. A PR that doesn't touch `day8/` still isn't blocked, because Azure Pipelines posts **neutral**.
**Why:** required checks pass on `successful`, `skipped` or `neutral` ([about protected branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches)). Azure Pipelines posts neutral when a path rule skips the build ([GitHub repos](https://learn.microsoft.com/en-us/azure/devops/pipelines/repos/github?view=azure-devops)). Compare GitHub Actions in Lab C, where a path-skipped workflow stays **Pending**.

**PowerShell**
```powershell
# Paste the exact Azure Pipelines check name from Step 5 (e.g. az401-day8-ci).
$azpCheck = "az401-day8-ci"
# Ruleset JSON: active on the default branch, one rule = required status check (loose: branch needn't be up to date).
$rules = @{ name = "day8-azp-check"; target = "branch"; enforcement = "active"
  conditions = @{ ref_name = @{ include = @("~DEFAULT_BRANCH"); exclude = @() } }
  rules = @(@{ type = "required_status_checks"; parameters = @{ strict_required_status_checks_policy = $false; required_status_checks = @(@{ context = $azpCheck }) } }) } | ConvertTo-Json -Depth 10
# Create the ruleset (gh reads the JSON body from stdin).
$rules | gh api -X POST "repos/$ghRepo/rulesets" --input - --jq '{id, name, enforcement}'
```

**Ubuntu (bash)**
```bash
# Paste the exact Azure Pipelines check name from Step 5 (e.g. az401-day8-ci).
AZP_CHECK="az401-day8-ci"
# Create the ruleset: active on the default branch, one rule = required status check (loose: branch needn't be up to date).
jq -n --arg c "$AZP_CHECK" '{name:"day8-azp-check", target:"branch", enforcement:"active",
  conditions:{ref_name:{include:["~DEFAULT_BRANCH"], exclude:[]}},
  rules:[{type:"required_status_checks", parameters:{strict_required_status_checks_policy:false, required_status_checks:[{context:$c}]}}]}' \
  | gh api -X POST "repos/$GH_REPO/rulesets" --input - --jq '{id, name, enforcement}'
```

Portal alternative: **GitHub → az401-lab-app → Settings → Rules → Rulesets → New branch ruleset** → target **Default** → **Require status checks to pass** → add the Azure Pipelines check → **Create**.

**Expected result:** `{"enforcement":"active","name":"day8-azp-check"}`. The Lab A PR now lists the check as **Required** and it's green. Cleanup deletes this ruleset.
**Common errors:** the check isn't offered in the portal picker: it hasn't run in the last week, or the pipeline doesn't use the GitHub App (same doc). `422`: JSON shape. Compare with the Day 7 ruleset command.

#### Verify Lab A

**PowerShell**
```powershell
# Expect: individualCI, batchedCI and pullRequest runs, all succeeded.
az pipelines runs list --pipeline-ids $pipeId --query "[].{id:id, reason:reason, branch:sourceBranch, result:result}" -o table
```

**Ubuntu (bash)**
```bash
# Expect: individualCI, batchedCI and pullRequest runs, all succeeded.
az pipelines runs list --pipeline-ids "$PIPE_ID" --query "[].{id:id, reason:reason, branch:sourceBranch, result:result}" -o table
```

---
### Lab B: Scheduled triggers and a pipeline-completion trigger, plus the default-branch trap (25 min, ₹0)

**Lab-specific prerequisites:** Lab A done (`$pipeId`/`$PIPE_ID` set, pipeline `az401-day8-ci` exists, the `schedules:` block is already in its YAML). Same shell and folder.

#### Step 1: Read the scheduled runs Azure Pipelines computed from YAML

**Goal:** see the two schedules for `day8-triggers` and understand when each fires.
**Why:** cron is UTC, schedules are evaluated per branch from that branch's YAML, and `always: false` runs only if something changed since the last successful scheduled run ([scheduled triggers](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/scheduled-triggers?view=azure-devops)).

Portal path: **Pipelines → az401-day8-ci → ⋮ (More actions) → Scheduled runs**.

**Expected result:** upcoming runs for **Nightly 0200 IST if changed** (shown at 20:30 UTC = 02:00 IST) and **Weekly Mon 0900 IST always** (Monday 03:30 UTC = 09:00 IST), both on `day8-triggers`. Tonight's nightly run will happen once, because there's no successful scheduled run yet. After that it runs only on nights with new commits. The weekly one runs regardless (`always: true`).
**Common errors:** the panel is empty: a schedule set in the pipeline **UI** overrides YAML schedules, so remove UI schedules and push once ([scheduled triggers](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/scheduled-triggers?view=azure-devops)). The branch isn't listed: the YAML **in `day8-triggers`** must include `day8-triggers` under `schedules.branches`.

**Next morning (optional check, IST):**

**PowerShell**
```powershell
# Runs started by a schedule (reason "schedule"); the log line "Schedule=Nightly 0200 IST if changed" proves which cron fired.
az pipelines runs list --pipeline-ids $pipeId --reason schedule --query "[].{id:id, start:startTime, result:result}" -o table
```

**Ubuntu (bash)**
```bash
# Runs started by a schedule (reason "schedule"); the log line "Schedule=Nightly 0200 IST if changed" proves which cron fired.
az pipelines runs list --pipeline-ids "$PIPE_ID" --reason schedule --query "[].{id:id, start:startTime, result:result}" -o table
```

The `startTime` is UTC (ends in `Z`), so add 5:30 to read it in IST.

#### Step 2: Add a downstream pipeline that runs when `az401-day8-ci` completes

**Goal:** `az401-day8-downstream` has no CI/PR trigger of its own and runs only on completion of the upstream pipeline.
**Why:** pipeline-completion triggers chain pipelines. Disable B's CI trigger, or one push gives two runs of B ([pipeline triggers](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/pipeline-triggers?view=azure-devops)).

Works in both (PowerShell and bash, inside the repo folder):
```bash
# Open the downstream YAML in VS Code; paste the YAML below and save.
code day8/azure-pipelines-downstream.yml
```

`day8/azure-pipelines-downstream.yml`:
```yaml
# No CI and no PR trigger: this pipeline starts ONLY when the upstream pipeline completes.
trigger: none
pr: none

# Pipeline resource "upstream" = the az401-day8-ci pipeline (same project, so no project: key).
# Fire only when the upstream run was on day8-triggers. Branch filters are read from THIS pipeline's
# "Default branch for manual and scheduled builds" version of the file.
resources:
  pipelines:
  - pipeline: upstream
    source: az401-day8-ci
    trigger:
      branches:
        include:
        - day8-triggers

pool:
  vmImage: ubuntu-latest

steps:
# Nothing to build: skip the repo checkout to save time.
- checkout: none
# Pipeline resource variables describe the run that triggered us; Build.Reason is ResourceTrigger.
- script: |
    echo "Build.Reason=$(Build.Reason)"
    echo "Upstream run $(resources.pipeline.upstream.runName) (id $(resources.pipeline.upstream.runID)) on $(resources.pipeline.upstream.sourceBranch)"
  displayName: Who triggered me
```

**PowerShell**
```powershell
# Commit and push the new YAML (this push also runs az401-day8-ci, because day8/ changed).
git add day8/azure-pipelines-downstream.yml; git commit -m "Day 8: downstream pipeline with pipeline-completion trigger"; git push
# ID of the GitHub service connection the wizard created in Lab A.
$scId = az devops service-endpoint list --query "[?type=='GitHub'].id | [0]" -o tsv
# Create the downstream pipeline from the GitHub repo + branch + YAML path, without a first run.
az pipelines create --name $pipeDown --repository $ghRepo --repository-type github --branch $branch --yml-path day8/azure-pipelines-downstream.yml --service-connection $scId --skip-first-run true --query "{id:id, name:name}" -o table
$downId = az pipelines show --name $pipeDown --query id -o tsv
```

**Ubuntu (bash)**
```bash
# Commit and push the new YAML (this push also runs az401-day8-ci, because day8/ changed).
git add day8/azure-pipelines-downstream.yml && git commit -m "Day 8: downstream pipeline with pipeline-completion trigger" && git push
# ID of the GitHub service connection the wizard created in Lab A.
SC_ID=$(az devops service-endpoint list --query "[?type=='GitHub'].id | [0]" -o tsv)
# Create the downstream pipeline from the GitHub repo + branch + YAML path, without a first run.
az pipelines create --name "$PIPE_DOWN" --repository "$GH_REPO" --repository-type github --branch "$BRANCH" \
  --yml-path day8/azure-pipelines-downstream.yml --service-connection "$SC_ID" --skip-first-run true --query "{id:id, name:name}" -o table
DOWN_ID=$(az pipelines show --name "$PIPE_DOWN" --query id -o tsv)
```

**Expected result:** a table with the new pipeline ID and name `az401-day8-downstream` ([az pipelines create](https://learn.microsoft.com/en-us/cli/azure/pipelines?view=azure-cli-latest)).
**Common errors:** `--service-connection` rejected or the command asks questions: create it in the portal instead (**New pipeline → GitHub → az401-lab-app → Existing YAML → `day8-triggers` / `/day8/azure-pipelines-downstream.yml` → Save**, then rename it as in Lab A Step 2).

#### Step 3: Watch the completion trigger NOT fire, fix the default branch, watch it fire

**Goal:** see the documented trap and its fix.
**Why:** for completion triggers, branch filters come from the triggered pipeline's **Default branch for manual and scheduled builds** (here `main`, where this YAML doesn't exist). That's why "my completion trigger doesn't fire on the new branch" ([pipeline triggers: branch considerations](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/pipeline-triggers?view=azure-devops)).

**PowerShell**
```powershell
# Default branch of the downstream pipeline (expect refs/heads/main).
az pipelines show --id $downId --query "repository.defaultBranch" -o tsv
# Queue the upstream manually on the lab branch (Build.Reason = Manual).
az pipelines run --id $pipeId --branch $branch --query "{id:id, reason:reason}" -o table
# After ~2 minutes: the downstream has NO runs yet.
Start-Sleep -Seconds 120; az pipelines runs list --pipeline-ids $downId -o table
# Fix: point "Default branch for manual and scheduled builds" at day8-triggers, then confirm.
az pipelines update --id $downId --branch $branch --query "repository.defaultBranch" -o tsv
# Queue the upstream again; after ~3 minutes the downstream shows a run with reason resourceTrigger.
az pipelines run --id $pipeId --branch $branch --query id -o tsv
Start-Sleep -Seconds 180; az pipelines runs list --pipeline-ids $downId --query "[].{id:id, reason:reason, result:result}" -o table
```

**Ubuntu (bash)**
```bash
# Default branch of the downstream pipeline (expect refs/heads/main).
az pipelines show --id "$DOWN_ID" --query "repository.defaultBranch" -o tsv
# Queue the upstream manually on the lab branch (Build.Reason = Manual).
az pipelines run --id "$PIPE_ID" --branch "$BRANCH" --query "{id:id, reason:reason}" -o table
# After ~2 minutes: the downstream has NO runs yet.
sleep 120 && az pipelines runs list --pipeline-ids "$DOWN_ID" -o table
# Fix: point "Default branch for manual and scheduled builds" at day8-triggers, then confirm.
az pipelines update --id "$DOWN_ID" --branch "$BRANCH" --query "repository.defaultBranch" -o tsv
# Queue the upstream again; after ~3 minutes the downstream shows a run with reason resourceTrigger.
az pipelines run --id "$PIPE_ID" --branch "$BRANCH" --query id -o tsv
sleep 180 && az pipelines runs list --pipeline-ids "$DOWN_ID" --query "[].{id:id, reason:reason, result:result}" -o table
```

Portal alternative for the fix: **Pipelines → az401-day8-downstream → Edit → ⋮ → Triggers → YAML tab → Get sources → Default branch for manual and scheduled builds = `day8-triggers` → Save**.

**Expected result:** the first check shows `refs/heads/main` and no downstream run. After the update, the default branch is `refs/heads/day8-triggers`. The next upstream completion starts a downstream run with reason `resourceTrigger`, and its log prints `Upstream run <yyyymmdd.n> (id …) on refs/heads/day8-triggers`.
**Common errors:** `az pipelines update --branch` didn't change `defaultBranch`: use the portal path above. The downstream run waits on *"This pipeline needs permission to access a resource"*: click **View → Permit**, which is a one-time resource authorization ([pipeline triggers](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/pipeline-triggers?view=azure-devops)).

#### Verify Lab B

**PowerShell**
```powershell
# Both day 8 pipelines and their YAML paths; downstream default branch must be day8-triggers.
az pipelines list --query "[?starts_with(name,'az401-day8')].{id:id, name:name, yaml:process.yamlFilename}" -o table
az pipelines show --id $downId --query "repository.defaultBranch" -o tsv
```

**Ubuntu (bash)**
```bash
# Both day 8 pipelines and their YAML paths; downstream default branch must be day8-triggers.
az pipelines list --query "[?starts_with(name,'az401-day8')].{id:id, name:name, yaml:process.yamlFilename}" -o table
az pipelines show --id "$DOWN_ID" --query "repository.defaultBranch" -o tsv
```

---

### Lab C: The same trigger rules in GitHub Actions, drafted with Copilot (40 min, ₹0)

**Lab-specific prerequisites:** Lab A done (branch `day8-triggers` pushed, PR open). VS Code with Copilot Chat signed in as `vijayraavi`. Standard runners are free here because the repo is public ([Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions)).

#### Step 1: Let Copilot draft the workflow from the Azure Pipelines YAML, then review it

**Goal:** a Copilot draft you compare against the reference below.
**Why:** *Develop pipelines in YAML by using GitHub Copilot* ([study guide](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/az-401)). Check the draft against the official mapping ([migrate from Azure Pipelines](https://docs.github.com/en/actions/tutorials/migrate-to-github-actions/manual-migrations/migrate-from-azure-pipelines)).

In VS Code, open `day8/azure-pipelines.yml`, start **Copilot Chat** (Agent or Ask mode), attach the file, and prompt:

> Convert this Azure Pipelines YAML into `.github/workflows/day8-ci.yml`. Keep the same push branches and path filters (include `day8/**`, exclude `day8/docs/**`) using a single `paths` list with `!` negation. Add a `pull_request` trigger for `main` with the same paths, run on pushes of tags `day8-v*`, add `workflow_dispatch` with a string input `reason`, and a daily schedule at 02:00 Asia/Kolkata using the `timezone` key. Add workflow-level `concurrency` per workflow+ref with cancel-in-progress, `permissions: contents: read`, Node 24, and pass any `${{ }}` values to scripts through `env`.

**Review checklist (each item is a documented rule):** `paths` and `paths-ignore` aren't both used for one event. `timezone:` sits next to `cron:` rather than a manual UTC conversion. `branches` + `paths` both apply. There's no Azure-only syntax (`$(...)` macros, `vmImage`) ([workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax), [events](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows)). Replace the draft with the reference file in Step 2 if it differs.

#### Step 2: Add the reference workflows (CI + a `workflow_run` follower)

**Goal:** `.github/workflows/day8-ci.yml` and `.github/workflows/day8-after-ci.yml` on the lab branch.
**Why:** these are the GitHub equivalents of Lab A/B's CI, PR, schedule and completion triggers ([events](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows), [concurrency](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency)).

Works in both (inside the repo folder):
```bash
# Open both workflow files in VS Code; paste the YAML below into each and save.
code .github/workflows/day8-ci.yml .github/workflows/day8-after-ci.yml
```

`.github/workflows/day8-ci.yml`:
```yaml
name: day8-ci

on:
  # CI: lab branch or main, only when day8/ (not day8/docs/) or this file changes.
  # Tags day8-v* also run; path filters are NOT evaluated for tag pushes.
  push:
    branches: [day8-triggers, main]
    tags: ['day8-v*']
    paths:
      - 'day8/**'
      - '!day8/docs/**'
      - '.github/workflows/day8-ci.yml'
  # PR validation into main with the same paths (runs on refs/pull/N/merge).
  pull_request:
    branches: [main]
    paths:
      - 'day8/**'
      - '!day8/docs/**'
      - '.github/workflows/day8-ci.yml'
  # Nightly 02:00 IST. Fires only from the DEFAULT branch (main), and only if this file is there.
  schedule:
    - cron: '0 2 * * *'
      timezone: 'Asia/Kolkata'
  # Manual run with a typed input (Run workflow button needs this file on the default branch).
  workflow_dispatch:
    inputs:
      reason:
        description: Why are you running this manually?
        type: string
        default: manual test

# GITHUB_TOKEN can only read the repo.
permissions:
  contents: read

# One run per workflow+ref: a newer push cancels the running one (the GitHub analogue of "batch").
concurrency:
  group: ${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: true

jobs:
  test:
    # Standard GitHub-hosted runner: free in public repos (4 vCPU / 16 GB for public repos).
    runs-on: ubuntu-latest
    timeout-minutes: 10
    steps:
      # Check out the commit (merge commit for pull_request).
      - uses: actions/checkout@v7
      # Node 24 on the runner.
      - uses: actions/setup-node@v7
        with:
          node-version: 24
      # Print WHY this run started; values go through env (never inline ${{ }} in run:).
      - name: Show why this run started
        env:
          EVENT: ${{ github.event_name }}
          REF: ${{ github.ref }}
          CRON: ${{ github.event.schedule }}
          REASON: ${{ inputs.reason }}
        run: echo "event=$EVENT ref=$REF schedule=$CRON reason=$REASON"
      # Slow step so you can watch concurrency cancel an in-progress run in Step 3.
      - name: Simulated work (45 s)
        run: sleep 45
      # Unit tests from the app folder.
      - name: Unit tests (node:test)
        working-directory: day8
        run: npm test
```

`.github/workflows/day8-after-ci.yml`:
```yaml
name: day8-after-ci

# Runs after day8-ci completes on main. workflow_run fires only when THIS file is on the default branch.
on:
  workflow_run:
    workflows: [day8-ci]
    types: [completed]
    branches: [main]

permissions:
  contents: read

jobs:
  report:
    # Only react to successful upstream runs.
    if: ${{ github.event.workflow_run.conclusion == 'success' }}
    # 1-vCPU container runner (cheapest label; free in public repos).
    runs-on: ubuntu-slim
    steps:
      # workflow_run gets secrets/write tokens even if the upstream didn't: never run untrusted code here.
      - name: Report the upstream run
        env:
          RUN_ID: ${{ github.event.workflow_run.id }}
          RUN_EVENT: ${{ github.event.workflow_run.event }}
          RUN_BRANCH: ${{ github.event.workflow_run.head_branch }}
        run: echo "day8-ci run $RUN_ID ($RUN_EVENT on $RUN_BRANCH) succeeded"
```

Works in both:
```bash
# Commit both workflows and push: day8-ci runs on push (its own file is in the path list) and on the open PR.
git add .github/workflows/day8-ci.yml .github/workflows/day8-after-ci.yml
git commit -m "Day 8: GitHub Actions equivalents (push/PR paths, tags, schedule tz, dispatch, concurrency, workflow_run)"
git push
```

**Expected result:** two `day8-ci` runs: event `push` on `refs/heads/day8-triggers`, and event `pull_request` on `refs/pull/<n>/merge`. `day8-after-ci` doesn't run, because `workflow_run` needs the file on `main` and only follows runs on `main` here. Azure Pipelines does **not** start `az401-day8-ci` for this push, because only `.github/` changed and that's outside its `day8` path filter.
**Common errors:** `Invalid workflow file … timezone`: indentation, since `timezone` must be at the same level as `cron` ([workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax)).

#### Step 3: Path filters, tags and concurrency in practice

**Goal:** docs-only = no run. A tag = a run without path evaluation. Two quick pushes = the first run **cancelled**.
**Why:** each of these is a documented `on:`/`concurrency` behaviour ([workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax), [concurrency](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency)).

**PowerShell**
```powershell
# 1) Docs-only push: excluded by '!day8/docs/**', expect NO day8-ci push run.
Add-Content day8/docs/NOTES.md "- gh docs $(Get-Date -Format s)"; git commit -qam "docs only"; git push -q
# 2) Two code pushes 15 s apart: the second cancels the first (same concurrency group).
Add-Content day8/src/greet.js "// c1"; git commit -qam "concurrency 1"; git push -q; Start-Sleep -Seconds 15
Add-Content day8/src/greet.js "// c2"; git commit -qam "concurrency 2"; git push -q
# 3) Lightweight tag on the current commit: tag pushes ignore path filters, expect a run on refs/tags/day8-v0.8.0.
git tag day8-v0.8.0; git push origin day8-v0.8.0
# After ~2 minutes list the latest day8-ci runs: event, branch/tag, conclusion.
Start-Sleep -Seconds 120
gh run list --repo $ghRepo --workflow day8-ci.yml --limit 6 --json event,headBranch,displayTitle,conclusion --jq '.[] | "\(.event)\t\(.headBranch)\t\(.conclusion)\t\(.displayTitle)"'
```

**Ubuntu (bash)**
```bash
# 1) Docs-only push: excluded by '!day8/docs/**', expect NO day8-ci push run.
echo "- gh docs $(date -Is)" >> day8/docs/NOTES.md && git commit -qam "docs only" && git push -q
# 2) Two code pushes 15 s apart: the second cancels the first (same concurrency group).
echo "// c1" >> day8/src/greet.js && git commit -qam "concurrency 1" && git push -q && sleep 15
echo "// c2" >> day8/src/greet.js && git commit -qam "concurrency 2" && git push -q
# 3) Lightweight tag on the current commit: tag pushes ignore path filters, expect a run on refs/tags/day8-v0.8.0.
git tag day8-v0.8.0 && git push origin day8-v0.8.0
# After ~2 minutes list the latest day8-ci runs: event, branch/tag, conclusion.
sleep 120
gh run list --repo "$GH_REPO" --workflow day8-ci.yml --limit 6 --json event,headBranch,displayTitle,conclusion \
  --jq '.[] | "\(.event)\t\(.headBranch)\t\(.conclusion)\t\(.displayTitle)"'
```

**Expected result:** no run titled `docs only`. `concurrency 1` is **cancelled** and `concurrency 2` succeeds. A `push` run with head branch `day8-v0.8.0` succeeds. Each code push also updates the open PR, so you'll see `pull_request` runs too, and those have their own concurrency group (`refs/pull/<n>/merge`).
**Common errors:** `concurrency 1` wasn't cancelled: it finished before push 2 arrived, so lower the sleep between pushes (the job sleeps 45 s on purpose). No tag run: you pushed more than three tags at once, which creates no events ([events: push](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows)).

#### Step 4: Compare the checks on the PR

**Goal:** the PR shows three kinds of checks: `require-ab-link` (Actions), `test` from `day8-ci` (Actions), and `az401-day8-ci` (Azure Pipelines app).
**Why:** both tools report into the same GitHub PR, and either can be a required check. If you made `test` **required**, a PR that doesn't touch `day8/` would sit at **Pending** forever, because GitHub doesn't post a result for path-skipped workflows. Azure Pipelines posts **neutral** instead ([workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax), [GitHub repos](https://learn.microsoft.com/en-us/azure/devops/pipelines/repos/github?view=azure-devops)).

**PowerShell**
```powershell
# All checks on the Lab A PR, with the app that produced each one.
gh pr checks $pr --repo $ghRepo
```

**Ubuntu (bash)**
```bash
# All checks on the Lab A PR, with the app that produced each one.
gh pr checks "$PR" --repo "$GH_REPO"
```

**Expected result:** `require-ab-link pass`, `test pass` (from `day8-ci`), and the Azure Pipelines check `pass`.
**Common errors:** `require-ab-link` fails: the PR body lost its `AB#<id>`, so run `gh pr edit` to add it back.

#### Step 5 (optional): Merge to `main` to see `schedule`, `workflow_dispatch` and `workflow_run` fire

**Goal:** with the workflows on the default branch, dispatch `day8-ci` manually and watch `day8-after-ci` follow it. The nightly 02:00 IST schedule becomes active.
**Why:** `schedule`, `workflow_dispatch` (UI button) and `workflow_run` only trigger when the workflow file is on the **default branch** ([events](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows)). Cleanup removes these files from `main` again with a revert PR.

**PowerShell**
```powershell
# Squash-merge the Lab A PR (main-traceability needs require-ab-link; day8-azp-check, if created, needs the Azure check).
gh pr merge $pr --repo $ghRepo --squash
# Manual run on main with an input (the "Run workflow" button does the same).
gh workflow run day8-ci.yml --repo $ghRepo --ref main -f reason="Day 8 dispatch test"
# After ~2 minutes: the dispatch run, then a day8-after-ci run started by workflow_run.
Start-Sleep -Seconds 120
gh run list --repo $ghRepo --limit 6 --json workflowName,event,headBranch,conclusion --jq '.[] | "\(.workflowName)\t\(.event)\t\(.headBranch)\t\(.conclusion)"'
# Workflow states (scheduled workflows in public repos auto-disable after 60 days of inactivity).
gh workflow list --repo $ghRepo
```

**Ubuntu (bash)**
```bash
# Squash-merge the Lab A PR (main-traceability needs require-ab-link; day8-azp-check, if created, needs the Azure check).
gh pr merge "$PR" --repo "$GH_REPO" --squash
# Manual run on main with an input (the "Run workflow" button does the same).
gh workflow run day8-ci.yml --repo "$GH_REPO" --ref main -f reason="Day 8 dispatch test"
# After ~2 minutes: the dispatch run, then a day8-after-ci run started by workflow_run.
sleep 120
gh run list --repo "$GH_REPO" --limit 6 --json workflowName,event,headBranch,conclusion --jq '.[] | "\(.workflowName)\t\(.event)\t\(.headBranch)\t\(.conclusion)"'
# Workflow states (scheduled workflows in public repos auto-disable after 60 days of inactivity).
gh workflow list --repo "$GH_REPO"
```

**Expected result:** `day8-ci workflow_dispatch main success`, then `day8-after-ci workflow_run main success`. The merge itself also triggered `day8-ci` (`push` to `main`) and the Azure pipeline (`trigger` includes `main`). Tomorrow at about 02:00 IST a `schedule` run appears. It can be delayed at busy times, especially at the top of the hour ([events: schedule](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows)).
**Common errors:** `HTTP 422: Workflow does not have 'workflow_dispatch' trigger`: the merge didn't land on `main` yet. The merge is blocked: a required check is still running, so wait for `gh pr checks` to show all pass.

#### Verify Lab C

**PowerShell**
```powershell
# Day 8 workflow files on the lab branch (and on main if you did Step 5).
gh api "repos/$ghRepo/contents/.github/workflows?ref=$branch" --jq '.[].name'
gh run list --repo $ghRepo --workflow day8-ci.yml --limit 10 --json event,conclusion --jq 'group_by(.event)[] | "\(.[0].event): \(length) run(s)"'
```

**Ubuntu (bash)**
```bash
# Day 8 workflow files on the lab branch (and on main if you did Step 5).
gh api "repos/$GH_REPO/contents/.github/workflows?ref=$BRANCH" --jq '.[].name'
gh run list --repo "$GH_REPO" --workflow day8-ci.yml --limit 10 --json event,conclusion --jq 'group_by(.event)[] | "\(.[0].event): \(length) run(s)"'
```

---
### Lab D (optional): Self-hosted Azure Pipelines agent and GitHub self-hosted runner on your own PC (30 min, ₹0)

**Lab-specific prerequisites:** Labs A–B done. A Windows 10/11 x64 or Ubuntu 22.04/24.04 x64 machine (your laptop or WSL) with Git 2.9+ (the agent's minimum) and outbound HTTPS to `*.dev.azure.com` and `github.com` ([Linux agent](https://learn.microsoft.com/en-us/azure/devops/pipelines/agents/linux-agent?view=azure-devops)). Self-hosted jobs use the **free self-hosted parallel job** in ADO and are free in GitHub ([parallel jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/licensing/concurrent-jobs?view=azure-devops), [Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions)). The GitHub half uses a **private scratch repo**, because GitHub says self-hosted runners "should almost never be used for public repositories" ([secure use](https://docs.github.com/en/actions/reference/security/secure-use)).

#### Step 1: Create a project agent pool and register an agent (device code sign-in, no PAT)

**Goal:** agent `<your-pc>` online in pool `az401-day8-selfhosted`.
**Why:** *Implement an Azure DevOps … agent infrastructure*. Agent 4.x registers with PAT, **device code flow** or service principal ([Linux agent](https://learn.microsoft.com/en-us/azure/devops/pipelines/agents/linux-agent?view=azure-devops)).

Portal path: **az401-lab → Project settings → Pipelines → Agent pools → Add pool** → Pool to link **New** → Pool type **Self-hosted** → Name `az401-day8-selfhosted` → leave **Grant access permission to all pipelines** unticked (you'll permit only the Day 8 pipeline) → **Create**. Then open the pool → **New agent** → pick your OS → **Download** the agent (the package comes from `download.agent.dev.azure.com`).

**PowerShell (Windows)**
```powershell
# Path of the agent zip you just downloaded (adjust the file name/version shown by the portal).
$agentZip = "$HOME/Downloads/vsts-agent-win-x64-4.x.y.zip"
# Unpack into a dedicated folder (the agent's work folder lives under it).
New-Item -ItemType Directory -Force -Path C:\agents\day8 | Out-Null; Expand-Archive -Path $agentZip -DestinationPath C:\agents\day8
# Interactive setup: server URL https://dev.azure.com/<org>, auth type = device code flow, pool az401-day8-selfhosted, agent name = default, run as service = N.
Set-Location C:\agents\day8; .\config.cmd
# Run interactively; leave this window open (Ctrl+C stops the agent).
.\run.cmd
```

**Ubuntu (bash)**
```bash
# Path of the agent tarball you just downloaded (adjust the file name/version shown by the portal).
AGENT_TGZ="$HOME/Downloads/vsts-agent-linux-x64-4.x.y.tar.gz"
# Unpack into a dedicated folder and install any missing .NET dependencies (script ships with the agent).
mkdir -p ~/agents/day8 && tar zxf "$AGENT_TGZ" -C ~/agents/day8 && cd ~/agents/day8 && sudo ./bin/installdependencies.sh
# Interactive setup: server URL https://dev.azure.com/<org>, auth type = device code flow, pool az401-day8-selfhosted, agent name = default.
./config.sh
# Run interactively; leave this terminal open (Ctrl+C stops the agent).
./run.sh
```

**Expected result:** `Connecting to the server… Listening for Jobs`. The pool's **Agents** tab shows your machine **Online**.
**Common errors:** an access/permission error during `config`: you need Administrator or Creator on the pool (as a Project Administrator you have it). The download is blocked: allow `https://*.dev.azure.com` or `https://download.agent.dev.azure.com` ([Linux agent](https://learn.microsoft.com/en-us/azure/devops/pipelines/agents/linux-agent?view=azure-devops)). `--unattended` setup only supports PAT, so use the interactive prompts for device code (same doc).

#### Step 2: Run a job on the self-hosted pool (pipeline reused by Lab E)

**Goal:** a manual pipeline whose pool is a runtime parameter runs on your agent.
**Why:** a `pool: name:` selects a self-hosted or MDP pool, and `vmImage` is only for Microsoft-hosted agents ([Microsoft-hosted agents](https://learn.microsoft.com/en-us/azure/devops/pipelines/agents/hosted?view=azure-devops), [MDP CLI quickstart](https://learn.microsoft.com/en-us/azure/devops/managed-devops-pools/quickstart-azure-cli?view=azure-devops)). Parameters "expand before the pipeline runs" ([runtime parameters](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/runtime-parameters?view=azure-devops)).

Works in both (inside `~/az401-day8/az401-lab-app`):
```bash
# Open the self-hosted pipeline YAML in VS Code; paste the YAML below and save.
code day8/azure-pipelines-selfhosted.yml
```

`day8/azure-pipelines-selfhosted.yml`:
```yaml
# Manual only: no CI, no PR trigger.
trigger: none
pr: none

# Pool chosen at queue time: your self-hosted pool (Lab D) or the Managed DevOps Pool name (Lab E).
parameters:
- name: poolName
  displayName: Agent pool
  type: string
  default: az401-day8-selfhosted

pool:
  name: ${{ parameters.poolName }}

steps:
# No source needed: just prove which machine ran the job.
- checkout: none
- script: echo "Agent.Name=$(Agent.Name) Agent.OS=$(Agent.OS) Pool=${{ parameters.poolName }}"
  displayName: Which agent am I on
```

**PowerShell**
```powershell
# Commit + push the YAML (from a second terminal; the agent window stays open).
git add day8/azure-pipelines-selfhosted.yml; git commit -m "Day 8: self-hosted/MDP pipeline"; git push
# Create the pipeline (no first run), then queue it on the lab branch with the default pool.
az pipelines create --name az401-day8-selfhosted --repository $ghRepo --repository-type github --branch $branch --yml-path day8/azure-pipelines-selfhosted.yml --service-connection $scId --skip-first-run true --query id -o tsv
$shId = az pipelines show --name az401-day8-selfhosted --query id -o tsv
az pipelines run --id $shId --branch $branch --query "{id:id, status:status}" -o table
```

**Ubuntu (bash)**
```bash
# Commit + push the YAML (from a second terminal; the agent window stays open).
git add day8/azure-pipelines-selfhosted.yml && git commit -m "Day 8: self-hosted/MDP pipeline" && git push
# Create the pipeline (no first run), then queue it on the lab branch with the default pool.
az pipelines create --name az401-day8-selfhosted --repository "$GH_REPO" --repository-type github --branch "$BRANCH" \
  --yml-path day8/azure-pipelines-selfhosted.yml --service-connection "$SC_ID" --skip-first-run true --query id -o tsv
SH_ID=$(az pipelines show --name az401-day8-selfhosted --query id -o tsv)
az pipelines run --id "$SH_ID" --branch "$BRANCH" --query "{id:id, status:status}" -o table
```

**Expected result:** the run first waits with *"This pipeline needs permission to access a resource"*. Open it → **View → Permit** (pool authorization). Then the agent window prints `Running job: Job`, and the log shows `Agent.Name=<your-pc>`.
**Common errors:** `No agent found in pool az401-day8-selfhosted which satisfies the specified demands`: the agent isn't running. The job queues forever: another self-hosted job is using the single free self-hosted parallel job ([parallel jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/licensing/concurrent-jobs?view=azure-devops)).

#### Step 3: Ephemeral GitHub self-hosted runner on a private scratch repo

**Goal:** a runner labelled `day8` runs exactly one job, then unregisters itself.
**Why:** *runner infrastructure: maintainability and security*. GitHub recommends ephemeral runners for autoscaling, and a runner gets one job and is then removed ([self-hosted runner reference](https://docs.github.com/en/actions/reference/runners/self-hosted-runners)). The registration token comes from the REST endpoint *Create a registration token for a repository* ([self-hosted runners REST](https://docs.github.com/en/rest/actions/self-hosted-runners)).

First create the scratch repo and open **Settings → Actions → Runners → New self-hosted runner** in it. Pick your OS, then copy the **Download** commands shown there (they pin the runner version and checksum) into a folder `~/actions-runner-day8` (Windows: `C:\actions-runner-day8`) and run them. Skip the page's *Configure* block and use the one below.

**PowerShell (Windows)**
```powershell
# Private scratch repo with a README so main exists.
gh repo create "$me/az401-day8-runner" --private --add-readme
# Short-lived registration token for that repo (needs admin on the repo).
$regToken = gh api -X POST "repos/$me/az401-day8-runner/actions/runners/registration-token" --jq .token
# Configure: URL, token, name, extra label "day8", ephemeral (one job then auto-remove), no prompts.
Set-Location C:\actions-runner-day8
.\config.cmd --url "https://github.com/$me/az401-day8-runner" --token $regToken --name day8-pc --labels day8 --ephemeral --unattended
# Start listening for a job (leave this window open).
.\run.cmd
```

**Ubuntu (bash)**
```bash
# Private scratch repo with a README so main exists.
gh repo create "$ME/az401-day8-runner" --private --add-readme
# Short-lived registration token for that repo (needs admin on the repo).
REG_TOKEN=$(gh api -X POST "repos/$ME/az401-day8-runner/actions/runners/registration-token" --jq .token)
# Configure: URL, token, name, extra label "day8", ephemeral (one job then auto-remove), no prompts.
cd ~/actions-runner-day8
./config.sh --url "https://github.com/$ME/az401-day8-runner" --token "$REG_TOKEN" --name day8-pc --labels day8 --ephemeral --unattended
# Start listening for a job (leave this terminal open).
./run.sh
```

In a **second terminal**, push one workflow to the scratch repo:

**PowerShell**
```powershell
# Clone the scratch repo next to the lab repo.
Set-Location $work; gh repo clone "$me/az401-day8-runner"; Set-Location az401-day8-runner
New-Item -ItemType Directory -Force -Path .github/workflows | Out-Null
# Workflow: runs on push to main, on a runner that has BOTH labels self-hosted and day8.
Set-Content -Path .github/workflows/selfhosted.yml -Value @'
name: selfhosted-demo
on:
  push:
    branches: [main]
permissions:
  contents: read
jobs:
  hello:
    runs-on: [self-hosted, day8]
    steps:
      - run: echo "Runner $RUNNER_NAME on $RUNNER_OS"
'@
# Commit and push; the ephemeral runner picks the job up, then unregisters.
git add .; git commit -m "self-hosted runner demo"; git push
```

**Ubuntu (bash)**
```bash
# Clone the scratch repo next to the lab repo.
cd "$WORK" && gh repo clone "$ME/az401-day8-runner" && cd az401-day8-runner && mkdir -p .github/workflows
# Workflow: runs on push to main, on a runner that has BOTH labels self-hosted and day8.
cat > .github/workflows/selfhosted.yml <<'YAML'
name: selfhosted-demo
on:
  push:
    branches: [main]
permissions:
  contents: read
jobs:
  hello:
    runs-on: [self-hosted, day8]
    steps:
      - run: echo "Runner $RUNNER_NAME on $RUNNER_OS"
YAML
# Commit and push; the ephemeral runner picks the job up, then unregisters.
git add . && git commit -m "self-hosted runner demo" && git push
```

**Expected result:** the runner window shows `Running job: hello` → `Job hello completed with result: Succeeded`, then exits. **Settings → Actions → Runners** is empty again (ephemeral). The run log prints `Runner day8-pc on Windows` or `on Linux`. This private repo used **no** included compute, because self-hosted runners are free ([Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions)).
**Common errors:** config fails with an authentication/not-found error: registration tokens are short-lived, so request a new one and re-run `config`. The job sits in *Queued*: the label doesn't match (`runs-on` needs **all** listed labels) ([choose the runner](https://docs.github.com/en/actions/how-tos/write-workflows/choose-where-workflows-run/choose-the-runner-for-a-job)).

---

### Lab E (optional, costed): Managed DevOps Pool with one stateless agent (30 min, ≈ ₹5–15)

**Cost note:** a pool costs Azure VM/disk/egress at standard rates plus self-hosted parallel jobs. You use the one free self-hosted job ([MDP pricing](https://learn.microsoft.com/en-us/azure/devops/managed-devops-pools/pricing?view=azure-devops)). Linux `Standard_D2as_v5` in Central India is ₹5.2947/hour pay-as-you-go ([Azure Retail Prices API](https://prices.azure.com/api/retail/prices?currencyCode='INR'&$filter=serviceName%20eq%20'Virtual%20Machines'%20and%20armRegionName%20eq%20'centralindia'%20and%20armSkuName%20eq%20'Standard_D2as_v5'%20and%20priceType%20eq%20'Consumption')). With standby **off** (the default), agents exist only while jobs need them ([MDP scaling](https://learn.microsoft.com/en-us/azure/devops/managed-devops-pools/configure-scaling?view=azure-devops)). One short job plus provisioning should stay in single-digit rupees. The ₹5–15 range is an estimate, not a quote. **Delete the resource group the same day.**

**Lab-specific prerequisites:** Contributor on the MCT subscription, and Lab D Step 2's pipeline `az401-day8-selfhosted` (reused with a different `poolName`). Roles and quota are as listed in the prerequisites table ([MDP prerequisites](https://learn.microsoft.com/en-us/azure/devops/managed-devops-pools/prerequisites?view=azure-devops)). Stop the Lab D agent first (Ctrl+C) so the free self-hosted job is available.

#### Step 1: Register providers, check the region, create the RG + dev center + project

**Goal:** the providers are registered, `centralindia` (or another supported region) is confirmed, and a dev center project exists.
**Why:** MDP requires `Microsoft.DevOpsInfrastructure` + `Microsoft.DevCenter` and a dev center project ([MDP prerequisites](https://learn.microsoft.com/en-us/azure/devops/managed-devops-pools/prerequisites?view=azure-devops), [MDP CLI quickstart](https://learn.microsoft.com/en-us/azure/devops/managed-devops-pools/quickstart-azure-cli?view=azure-devops)).

**PowerShell**
```powershell
# Register both resource providers (idempotent; needs Contributor/Owner on the subscription).
az provider register --namespace Microsoft.DevOpsInfrastructure; az provider register --namespace Microsoft.DevCenter
# Regions where MDP pools are offered to this subscription: pick centralindia if listed, otherwise the nearest listed region.
az provider show --namespace Microsoft.DevOpsInfrastructure --query "resourceTypes[?resourceType=='pools'].locations | [0]" -o tsv
# Random suffix: the pool name must be globally unique.
$rid = -join ((48..57) + (97..102) | Get-Random -Count 6 | ForEach-Object { [char]$_ })
$mdpName = "mdp-az401-day8-$rid"; $dcName = "dc-az401-day8-$rid"; $dcProj = "dcp-az401-day8"
# Resource group (tagged so it's easy to find and delete).
az group create --name $rgMdp --location $loc --tags purpose=az401-day8 -o table
# Dev center + dev center project (devcenter extension installs/updates first).
az extension add --name devcenter --upgrade
az devcenter admin devcenter create -n $dcName -g $rgMdp -l $loc -o none
$dcId = az devcenter admin devcenter show -n $dcName -g $rgMdp --query id -o tsv
az devcenter admin project create -n $dcProj -g $rgMdp -l $loc --dev-center-id $dcId --description "AZ-401 Day 8 MDP" -o none
$dcpId = az devcenter admin project show -n $dcProj -g $rgMdp --query id -o tsv
```

**Ubuntu (bash)**
```bash
# Register both resource providers (idempotent; needs Contributor/Owner on the subscription).
az provider register --namespace Microsoft.DevOpsInfrastructure && az provider register --namespace Microsoft.DevCenter
# Regions where MDP pools are offered to this subscription: pick centralindia if listed, otherwise the nearest listed region.
az provider show --namespace Microsoft.DevOpsInfrastructure --query "resourceTypes[?resourceType=='pools'].locations | [0]" -o tsv
# Random suffix: the pool name must be globally unique.
RID=$(openssl rand -hex 3); MDP_NAME="mdp-az401-day8-$RID"; DC_NAME="dc-az401-day8-$RID"; DC_PROJ=dcp-az401-day8
# Resource group (tagged so it's easy to find and delete).
az group create --name "$RG_MDP" --location "$LOC" --tags purpose=az401-day8 -o table
# Dev center + dev center project (devcenter extension installs/updates first).
az extension add --name devcenter --upgrade
az devcenter admin devcenter create -n "$DC_NAME" -g "$RG_MDP" -l "$LOC" -o none
DC_ID=$(az devcenter admin devcenter show -n "$DC_NAME" -g "$RG_MDP" --query id -o tsv)
az devcenter admin project create -n "$DC_PROJ" -g "$RG_MDP" -l "$LOC" --dev-center-id "$DC_ID" --description "AZ-401 Day 8 MDP" -o none
DCP_ID=$(az devcenter admin project show -n "$DC_PROJ" -g "$RG_MDP" --query id -o tsv)
```

**Expected result:** the provider location list (e.g. `Central India` among others), a resource group `rg-az401-day8-mdp` `Succeeded`, and `$dcpId`/`$DCP_ID` holding a `/subscriptions/…/providers/Microsoft.DevCenter/projects/dcp-az401-day8` ID.
**Common errors:** `MissingSubscriptionRegistration`: registration takes a minute, so check it with `az provider show -n Microsoft.DevOpsInfrastructure --query registrationState`. Central India isn't listed: set `$loc`/`LOC` to a listed region and re-run from `az group create`.

#### Step 2: Create the pool (stateless, max 1 agent, no standby)

**Goal:** Managed DevOps Pool `mdp-az401-day8-<rid>` appears as an agent pool in `az401-lab`.
**Why:** *agent infrastructure: cost, connectivity, maintainability*. The three JSON profiles control state/standby, VM size + image, and which org/projects can use the pool ([MDP CLI quickstart](https://learn.microsoft.com/en-us/azure/devops/managed-devops-pools/quickstart-azure-cli?view=azure-devops)).

**PowerShell**
```powershell
# agent-profile.json: Stateless = fresh agent per job; no resourcePredictionsProfile = standby agents OFF.
Set-Content -Path "$work/agent-profile.json" -Value '{ "Stateless": {} }'
# fabric-profile.json: 2-vCPU D2as_v5, Azure Pipelines ubuntu-24.04 image, Standard OS disk, no data disk.
Set-Content -Path "$work/fabric-profile.json" -Value @'
{ "vmss": { "sku": { "name": "Standard_D2as_v5" },
    "images": [ { "aliases": [ "ubuntu-24.04" ], "buffer": "*", "wellKnownImageName": "ubuntu-24.04/latest" } ],
    "osProfile": { "secretsManagementSettings": { "observedCertificates": [], "keyExportable": false }, "logonType": "Service" },
    "storageProfile": { "osDiskStorageAccountType": "Standard", "dataDisks": [] } } }
'@
# organization-profile.json: only project az401-lab in your org, 1 parallel agent, only you can manage the ADO pool.
Set-Content -Path "$work/organization-profile.json" -Value (@{ AzureDevOps = @{ organizations = @(@{ url = "https://dev.azure.com/$org"; projects = @($proj); parallelism = 1 }); permissionProfile = @{ kind = "CreatorOnly" } } } | ConvertTo-Json -Depth 6)
# Create the pool (mdp extension installs/updates first); --maximum-concurrency 1 caps it at one agent.
az extension add --name mdp --upgrade
az mdp pool create -n $mdpName -g $rgMdp -l $loc --devcenter-project-id $dcpId --maximum-concurrency 1 --agent-profile "$work/agent-profile.json" --fabric-profile "$work/fabric-profile.json" --organization-profile "$work/organization-profile.json" --query "{name:name, state:provisioningState}" -o table
```

**Ubuntu (bash)**
```bash
# agent-profile.json: Stateless = fresh agent per job; no resourcePredictionsProfile = standby agents OFF.
echo '{ "Stateless": {} }' > "$WORK/agent-profile.json"
# fabric-profile.json: 2-vCPU D2as_v5, Azure Pipelines ubuntu-24.04 image, Standard OS disk, no data disk.
cat > "$WORK/fabric-profile.json" <<'JSON'
{ "vmss": { "sku": { "name": "Standard_D2as_v5" },
    "images": [ { "aliases": [ "ubuntu-24.04" ], "buffer": "*", "wellKnownImageName": "ubuntu-24.04/latest" } ],
    "osProfile": { "secretsManagementSettings": { "observedCertificates": [], "keyExportable": false }, "logonType": "Service" },
    "storageProfile": { "osDiskStorageAccountType": "Standard", "dataDisks": [] } } }
JSON
# organization-profile.json: only project az401-lab in your org, 1 parallel agent, only you can manage the ADO pool.
jq -n --arg u "https://dev.azure.com/$ORG" --arg p "$PROJ" \
  '{AzureDevOps:{organizations:[{url:$u, projects:[$p], parallelism:1}], permissionProfile:{kind:"CreatorOnly"}}}' > "$WORK/organization-profile.json"
# Create the pool (mdp extension installs/updates first); --maximum-concurrency 1 caps it at one agent.
az extension add --name mdp --upgrade
az mdp pool create -n "$MDP_NAME" -g "$RG_MDP" -l "$LOC" --devcenter-project-id "$DCP_ID" --maximum-concurrency 1 \
  --agent-profile "$WORK/agent-profile.json" --fabric-profile "$WORK/fabric-profile.json" \
  --organization-profile "$WORK/organization-profile.json" --query "{name:name, state:provisioningState}" -o table
```

**Expected result:** `provisioningState Succeeded` after a few minutes. Portal: **Azure portal → Managed DevOps Pools → mdp-az401-day8-…**, and in ADO **az401-lab → Project settings → Agent pools** lists the pool.
**Common errors:** `Cores needed … exceeds the current limit of 0 for SKU family …`: request quota (**Azure portal → Quotas → Managed DevOps Pools**) or choose a region with quota ([MDP prerequisites](https://learn.microsoft.com/en-us/azure/devops/managed-devops-pools/prerequisites?view=azure-devops)). The pool name is taken: rerun with a new suffix. Permission error on the ADO side: you need project-level agent pools Administrator/Creator (same doc).

#### Step 3: Run the Lab D pipeline on the MDP pool

**PowerShell**
```powershell
# Same pipeline, different pool: pass the MDP pool name as the runtime parameter.
az pipelines run --id $shId --branch $branch --parameters "poolName=$mdpName" --query "{id:id, status:status}" -o table
```

**Ubuntu (bash)**
```bash
# Same pipeline, different pool: pass the MDP pool name as the runtime parameter.
az pipelines run --id "$SH_ID" --branch "$BRANCH" --parameters "poolName=$MDP_NAME" --query "{id:id, status:status}" -o table
```

**Expected result:** after **Permit** (first use of the pool) and up to ~15 minutes of on-demand provisioning, the log shows an `Agent.Name` of the MDP agent and `Agent.OS=Linux`. The agent's IP appears in the *Initialize job* step ([MDP overview](https://learn.microsoft.com/en-us/azure/devops/managed-devops-pools/overview?view=azure-devops)). Go straight to cleanup Step 3 afterwards.
**Common errors:** the run waits a long time: that's expected with standby off ([MDP scaling](https://learn.microsoft.com/en-us/azure/devops/managed-devops-pools/configure-scaling?view=azure-devops)). It queues behind the Lab D agent: stop that agent, because both share the one free self-hosted job.

---

### Lab F (optional): Copilot + MCP on pipelines and workflows (10 min)

Prompts in VS Code Copilot Chat (agent mode, Day 3 MCP servers):
1. `In Azure DevOps project az401-lab, list the runs of pipeline az401-day8-ci and group them by reason.` → `pipelines_definition` (`list`) + `pipelines_run` (`list`). **Expected:** `individualCI`, `batchedCI`, `pullRequest`, `manual` (and `schedule` after tonight) ([TOOLSET.md](https://github.com/microsoft/azure-devops-mcp/blob/main/docs/TOOLSET.md)).
2. `Queue az401-day8-ci on branch day8-triggers.` → `pipelines_write` `run_pipeline` ([TOOLSET.md](https://github.com/microsoft/azure-devops-mcp/blob/main/docs/TOOLSET.md)). Approve the tool call when VS Code asks.
3. `In vijayraavi/az401-lab-app, trigger the day8-ci workflow on main with reason "MCP test".` → GitHub MCP `actions_run_trigger` (`run_workflow`, `ref`, `inputs`). It works only if Lab C Step 5 put the workflow on `main` ([github-mcp-server](https://github.com/github/github-mcp-server), [events](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows)).
4. `Change the nightly schedule of az401-day8-ci to 01:00 IST.` → **Expected:** Copilot edits `schedules[0].cron` to `30 19 * * *` (UTC) and explains why. No MCP tool changes triggers, because triggers live in YAML ([scheduled triggers](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/scheduled-triggers?view=azure-devops)).
5. **Cloud agent setup (read only):** ask `What would a .github/workflows/copilot-setup-steps.yml for the day8 app need?`. **Expected:** one job named `copilot-setup-steps`, Node 24 + `npm ci`, and an optional `runs-on` larger/self-hosted label. It must be on the default branch ([customize the agent environment](https://docs.github.com/en/copilot/how-tos/use-copilot-agents/cloud-agent/customize-the-agent-environment)).

---
### Cleanup (run these yourself; this removes only what today's labs created)

Created today: branch `day8-triggers`, tag `day8-v0.8.0`, the Lab A PR, ruleset `day8-azp-check`, and (if you did Lab C Step 5) the `day8/` folder + two workflows on `main` of `az401-lab-app`. The private repo `az401-day8-runner` and its runner. Pipelines `az401-day8-ci`, `az401-day8-downstream`, `az401-day8-selfhosted`, agent pool `az401-day8-selfhosted`, and the GitHub service connection + Azure Pipelines GitHub App installation in `az401-lab`. Resource group `rg-az401-day8-mdp` (MDP + dev center + project). Local folders `~/az401-day8` and the agent/runner folders. **Nothing here touches `main-traceability`, the Day 1–7 pipelines, the `az401-lab` project or the `az401-lab-app` repo itself.** If you opened a new shell, re-run the variable lines of the verify block first.

#### Step 1: GitHub: ruleset first, then main (if merged), PR, tag, branch, scratch repo

Run the lines marked *ONLY if you merged* or *If you did NOT merge*, whichever matches what you did in Lab C Step 5.

**PowerShell**
```powershell
# Delete the Day 8 ruleset FIRST, so it doesn't require az401-day8-ci on the revert PR (DELETE /repos/{owner}/{repo}/rulesets/{id}).
$rsId = gh api "repos/$ghRepo/rulesets" --jq '.[] | select(.name=="day8-azp-check") | .id'
if ($rsId) { gh api -X DELETE "repos/$ghRepo/rulesets/$rsId" }
# ONLY if you merged in Lab C Step 5: remove the Day 8 files from main through a PR (main-traceability needs a PR + AB#).
Set-Location "$work/az401-lab-app"; git fetch origin; git switch -c day8-cleanup origin/main
git rm -r -q day8 .github/workflows/day8-ci.yml .github/workflows/day8-after-ci.yml; git commit -m "Day 8 cleanup: remove lab files from main"; git push -u origin day8-cleanup
gh pr create --repo $ghRepo --base main --head day8-cleanup --title "Day 8 cleanup" --body "Remove Day 8 lab files. Related AB#$story"
gh pr merge day8-cleanup --repo $ghRepo --squash --delete-branch
# If you did NOT merge: just close the Lab A PR (keeps history, changes nothing on main).
gh pr close $branch --repo $ghRepo --comment "Day 8 lab finished"
# Delete the remote tag and the lab branch.
git push origin --delete day8-v0.8.0; git push origin --delete $branch
# Delete the private scratch repo (needs the delete_repo scope once: gh auth refresh -h github.com -s delete_repo).
gh repo delete "$me/az401-day8-runner" --yes
```

**Ubuntu (bash)**
```bash
# Delete the Day 8 ruleset FIRST, so it doesn't require az401-day8-ci on the revert PR (DELETE /repos/{owner}/{repo}/rulesets/{id}).
RS_ID=$(gh api "repos/$GH_REPO/rulesets" --jq '.[] | select(.name=="day8-azp-check") | .id')
[ -n "$RS_ID" ] && gh api -X DELETE "repos/$GH_REPO/rulesets/$RS_ID"
# ONLY if you merged in Lab C Step 5: remove the Day 8 files from main through a PR (main-traceability needs a PR + AB#).
cd "$WORK/az401-lab-app" && git fetch origin && git switch -c day8-cleanup origin/main
git rm -r -q day8 .github/workflows/day8-ci.yml .github/workflows/day8-after-ci.yml && git commit -m "Day 8 cleanup: remove lab files from main" && git push -u origin day8-cleanup
gh pr create --repo "$GH_REPO" --base main --head day8-cleanup --title "Day 8 cleanup" --body "Remove Day 8 lab files. Related AB#$STORY"
gh pr merge day8-cleanup --repo "$GH_REPO" --squash --delete-branch
# If you did NOT merge: just close the Lab A PR (keeps history, changes nothing on main).
gh pr close "$BRANCH" --repo "$GH_REPO" --comment "Day 8 lab finished"
# Delete the remote tag and the lab branch.
git push origin --delete day8-v0.8.0 && git push origin --delete "$BRANCH"
# Delete the private scratch repo (needs the delete_repo scope once: gh auth refresh -h github.com -s delete_repo).
gh repo delete "$ME/az401-day8-runner" --yes
```

**Expected result:** no `day8-azp-check` in `gh api repos/.../rulesets`. `main` no longer has `day8/` (if merged). The PR is merged-cleanup or closed. The tag, branch and scratch repo are gone.
**Common errors:** `gh pr merge` refuses: wait until `require-ab-link` passes (`gh pr checks day8-cleanup`). `HTTP 403` on repo delete: run the `gh auth refresh … -s delete_repo` shown above. If the runner from Lab D didn't run a job, it's still registered. Remove it with a remove token: `gh api -X POST repos/<owner>/az401-day8-runner/actions/runners/remove-token --jq .token`, then `config.cmd remove --token <t>` / `./config.sh remove --token <t>` ([self-hosted runners REST](https://docs.github.com/en/rest/actions/self-hosted-runners)). Deleting the repo also removes its runners.

#### Step 2: Azure DevOps: pipelines, self-hosted agent and pool, GitHub connection

**PowerShell**
```powershell
# Delete the three Day 8 pipelines (run history goes with them).
foreach ($n in "az401-day8-ci","az401-day8-downstream","az401-day8-selfhosted") { $id = az pipelines show --name $n --query id -o tsv 2>$null; if ($id) { az pipelines delete --id $id --yes } }
# Unregister the Lab D agent (prompts for device code sign-in), then remove its folder.
Set-Location C:\agents\day8; .\config.cmd remove; Set-Location $HOME; Remove-Item -Recurse -Force C:\agents\day8
# Optional: delete the GitHub service connection the wizard created (list first; only if no other pipeline uses it).
az devops service-endpoint list --query "[?type=='GitHub'].{name:name, id:id}" -o table
$scId = az devops service-endpoint list --query "[?type=='GitHub'].id | [0]" -o tsv; az devops service-endpoint delete --id $scId --yes
```

**Ubuntu (bash)**
```bash
# Delete the three Day 8 pipelines (run history goes with them).
for n in az401-day8-ci az401-day8-downstream az401-day8-selfhosted; do id=$(az pipelines show --name "$n" --query id -o tsv 2>/dev/null); [ -n "$id" ] && az pipelines delete --id "$id" --yes; done
# Unregister the Lab D agent (prompts for device code sign-in), then remove its folder.
cd ~/agents/day8 && ./config.sh remove && cd ~ && rm -rf ~/agents/day8
# Optional: delete the GitHub service connection the wizard created (list first; only if no other pipeline uses it).
az devops service-endpoint list --query "[?type=='GitHub'].{name:name, id:id}" -o table
SC_ID=$(az devops service-endpoint list --query "[?type=='GitHub'].id | [0]" -o tsv) && az devops service-endpoint delete --id "$SC_ID" --yes
```

Then in the portals: **az401-lab → Project settings → Agent pools → az401-day8-selfhosted → ⋮ → Delete**. Optionally uninstall the app: **GitHub → Settings → Applications → Installed GitHub Apps → Azure Pipelines → Configure → Uninstall** (keep it if you want to build GitHub repos from Azure Pipelines again later).
**Expected result:** `az pipelines list` shows no `az401-day8-*`, and the pool and agent are gone.
**Common errors:** `config remove` fails because the agent is running: stop it first (Ctrl+C or `svc` uninstall).

#### Step 3: Azure: delete the Managed DevOps Pool resource group (Lab E only)

**PowerShell**
```powershell
# Deletes the MDP pool, dev center and dev center project together (everything in the RG); --yes skips the prompt.
az group delete --name $rgMdp --yes
# Confirm it's gone (expect "false"). The providers can stay registered.
az group exists --name $rgMdp
```

**Ubuntu (bash)**
```bash
# Deletes the MDP pool, dev center and dev center project together (everything in the RG); --yes skips the prompt.
az group delete --name "$RG_MDP" --yes
# Confirm it's gone (expect "false"). The providers can stay registered.
az group exists --name "$RG_MDP"
```

**Expected result:** `false`. If the MDP agent pool still shows in **az401-lab → Project settings → Agent pools**, delete it there.
**Common errors:** the delete takes several minutes. Don't add `--no-wait` if you want to confirm right away.

#### Step 4: Remove local files

**PowerShell**
```powershell
# Lab clone, JSON profiles and the GitHub runner folder.
Set-Location $HOME; Remove-Item -Recurse -Force $work, C:\actions-runner-day8 -ErrorAction SilentlyContinue
```

**Ubuntu (bash)**
```bash
# Lab clone, JSON profiles and the GitHub runner folder.
cd ~ && rm -rf "$WORK" ~/actions-runner-day8
```

### Cost notes

- **Azure Pipelines**: all Microsoft-hosted runs today (≈ 10–15 short runs) fit in the free grant of 1,800 min/month, max 60 min per run. Self-hosted and MDP jobs use the 1 free self-hosted job ([parallel jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/licensing/concurrent-jobs?view=azure-devops)). The weekly `always: true` schedule runs each Monday until you delete the pipeline.
- **GitHub Actions**: standard runners in the **public** `az401-lab-app` are free. The private scratch repo used only a self-hosted runner, which is also free ([Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions)).
- **Azure (Lab E only)**: VM time at ₹5.2947/hour for `Standard_D2as_v5` Linux in Central India, plus disk/egress, with standby off. Delete the RG the same day ([MDP pricing](https://learn.microsoft.com/en-us/azure/devops/managed-devops-pools/pricing?view=azure-devops)). No other Azure resources are created today.
- **Copilot**: Chat and MCP prompts use your Copilot Pro AI Credits. The cloud agent would also use Actions minutes, which are free in this public repo ([about cloud agent](https://docs.github.com/en/copilot/concepts/agents/cloud-agent/about-cloud-agent)).

---

## 3. Key takeaways

1. **Select**: GitHub repos plus simple, repo-native automation → GitHub Actions. Code outside GitHub, centralized templates, or ADO governance → Azure Pipelines. Hybrid = GitHub repo + Azure Pipelines through the **GitHub App** ([CAF](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/considerations/devops-toolchain)).
2. **Agents/runners**: Microsoft-hosted (2 vCPU, no VPN, fresh VM) → Managed DevOps Pools for VNet/custom images/stateful agents with low ops → self-hosted for full control. GitHub: standard → **larger runners** (static IP, Azure private networking, GPU; Team/Enterprise) → self-hosted (never on public repos) ([hosted](https://learn.microsoft.com/en-us/azure/devops/pipelines/agents/hosted?view=azure-devops), [MDP](https://learn.microsoft.com/en-us/azure/devops/managed-devops-pools/overview?view=azure-devops), [larger runners](https://docs.github.com/en/actions/concepts/runners/larger-runners)).
3. **Licences**: ADO pays per **parallel job** (free: 1 hosted job, 60 min/run, 1,800 min/month once billing is linked, plus 1 self-hosted job. $40 hosted / $15 self-hosted extra). MDP = Azure VM cost + self-hosted jobs. GitHub = included **USD** compute ($12 Free / $18 Pro), free on public repos, and Copilot agents/code review consume Actions minutes ([parallel jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/licensing/concurrent-jobs?view=azure-devops), [Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions)).
4. **GitHub integration**: GitHub App = Azure Pipelines identity + **Checks**. OAuth/PAT = your identity, no Checks. The required check must have run in the last week. Path-skipped builds post **neutral**. Only the first ADO org mapped to a repo gets automatic triggers. `/azp run`, `/azp where` ([GitHub repos](https://learn.microsoft.com/en-us/azure/devops/pipelines/repos/github?view=azure-devops)).
5. **Azure Pipelines triggers**: the pushed branch's YAML decides CI. Paths are case-sensitive with no variables. Tags never trigger unless listed. `batch` coalesces runs. `pr:` exists for GitHub/Bitbucket Cloud only, builds the merge commit, `drafts`/`autoCancel`. Schedules are **UTC**, per-branch, `always`/`batch`, and UI schedules override YAML. Completion triggers read filters from the **default branch for manual and scheduled builds** ([GitHub repos](https://learn.microsoft.com/en-us/azure/devops/pipelines/repos/github?view=azure-devops), [scheduled](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/scheduled-triggers?view=azure-devops), [pipeline triggers](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/pipeline-triggers?view=azure-devops)).
6. **GitHub Actions triggers**: `paths` with `!` negation (not mixed with `paths-ignore`). Branch AND path must match. No path evaluation for tags. A path-skipped workflow leaves required checks **Pending**. `schedule`/`workflow_dispatch` UI/`workflow_run` need the **default branch**. `timezone:` on schedules. `concurrency` with `cancel-in-progress` or `queue: max` ([workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax), [events](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows), [concurrency](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency)).
7. **Copilot/MCP**: Copilot drafts YAML and cron, and you check UTC and filter rules. `copilot-setup-steps.yml` (one job, default branch) moves the cloud agent to larger/self-hosted/Windows runners. MCP tools queue and inspect runs (`pipelines_*`, `actions_*`), but trigger rules change only through YAML PRs ([agent environment](https://docs.github.com/en/copilot/how-tos/use-copilot-agents/cloud-agent/customize-the-agent-environment), [TOOLSET.md](https://github.com/microsoft/azure-devops-mcp/blob/main/docs/TOOLSET.md), [github-mcp-server](https://github.com/github/github-mcp-server)).

## Sources

All fetched 1 Dec 2026 (IST).
- Exam: AZ-401 study guide https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/az-401
- Azure Pipelines: build GitHub repositories https://learn.microsoft.com/en-us/azure/devops/pipelines/repos/github?view=azure-devops · supported repos https://learn.microsoft.com/en-us/azure/devops/pipelines/repos/?view=azure-devops · scheduled triggers https://learn.microsoft.com/en-us/azure/devops/pipelines/process/scheduled-triggers?view=azure-devops · pipeline triggers https://learn.microsoft.com/en-us/azure/devops/pipelines/process/pipeline-triggers?view=azure-devops · PR trigger schema https://learn.microsoft.com/en-us/azure/devops/pipelines/yaml-schema/pr?view=azure-pipelines · resources https://learn.microsoft.com/en-us/azure/devops/pipelines/process/resources?view=azure-devops · predefined variables https://learn.microsoft.com/en-us/azure/devops/pipelines/build/variables?view=azure-devops · variables (macro syntax) https://learn.microsoft.com/en-us/azure/devops/pipelines/process/variables?view=azure-devops · runtime parameters https://learn.microsoft.com/en-us/azure/devops/pipelines/process/runtime-parameters?view=azure-devops · az pipelines https://learn.microsoft.com/en-us/cli/azure/pipelines?view=azure-cli-latest
- Agents and cost: Microsoft-hosted agents https://learn.microsoft.com/en-us/azure/devops/pipelines/agents/hosted?view=azure-devops · Linux self-hosted agent https://learn.microsoft.com/en-us/azure/devops/pipelines/agents/linux-agent?view=azure-devops · parallel jobs https://learn.microsoft.com/en-us/azure/devops/pipelines/licensing/concurrent-jobs?view=azure-devops · Azure DevOps pricing https://azure.microsoft.com/en-us/pricing/details/devops/azure-devops-services/ · Managed DevOps Pools overview https://learn.microsoft.com/en-us/azure/devops/managed-devops-pools/overview?view=azure-devops · MDP prerequisites https://learn.microsoft.com/en-us/azure/devops/managed-devops-pools/prerequisites?view=azure-devops · MDP CLI quickstart https://learn.microsoft.com/en-us/azure/devops/managed-devops-pools/quickstart-azure-cli?view=azure-devops · MDP pricing https://learn.microsoft.com/en-us/azure/devops/managed-devops-pools/pricing?view=azure-devops · MDP scaling https://learn.microsoft.com/en-us/azure/devops/managed-devops-pools/configure-scaling?view=azure-devops · Azure Retail Prices API https://prices.azure.com/api/retail/prices
- Release notes: Sprint 275 (Pipelines) https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/pipelines/sprint-275-update · Sprint 278 (Pipelines) https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/pipelines/sprint-278-update · Sprint 281 https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/sprint-281-update
- Strategy: CAF DevOps toolchain https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/considerations/devops-toolchain · migrate from Azure Pipelines to GitHub Actions https://docs.github.com/en/actions/tutorials/migrate-to-github-actions/manual-migrations/migrate-from-azure-pipelines
- GitHub Actions: events https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows · workflow syntax https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax · concurrency https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency · skip runs https://docs.github.com/en/actions/how-tos/manage-workflow-runs/skip-workflow-runs · GitHub-hosted runners https://docs.github.com/en/actions/concepts/runners/github-hosted-runners · runner reference https://docs.github.com/en/actions/reference/runners/github-hosted-runners · larger runners https://docs.github.com/en/actions/concepts/runners/larger-runners · self-hosted runners https://docs.github.com/en/actions/concepts/runners/self-hosted-runners · self-hosted reference https://docs.github.com/en/actions/reference/runners/self-hosted-runners · choose the runner https://docs.github.com/en/actions/how-tos/write-workflows/choose-where-workflows-run/choose-the-runner-for-a-job · self-hosted runners REST https://docs.github.com/en/rest/actions/self-hosted-runners · secure use https://docs.github.com/en/actions/reference/security/secure-use · Actions billing https://docs.github.com/en/billing/concepts/product-billing/github-actions · protected branches (required checks) https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches
- GitHub changelog: schedule timezone (19 Mar 2026) https://github.blog/changelog/2026-03-19-github-actions-late-march-2026-updates/ · concurrency queue (7 May 2026) https://github.blog/changelog/2026-05-07-github-actions-concurrency-groups-now-allow-larger-queues/ · Copilot billing/Actions minutes (1 Jun 2026) https://github.blog/changelog/2026-06-01-updates-to-github-copilot-billing-and-plans/
- Copilot and MCP: about cloud agent https://docs.github.com/en/copilot/concepts/agents/cloud-agent/about-cloud-agent · agent environment (copilot-setup-steps) https://docs.github.com/en/copilot/how-tos/use-copilot-agents/cloud-agent/customize-the-agent-environment · Azure DevOps MCP TOOLSET https://github.com/microsoft/azure-devops-mcp/blob/main/docs/TOOLSET.md · GitHub MCP server https://github.com/github/github-mcp-server · gh manual https://cli.github.com/manual/
