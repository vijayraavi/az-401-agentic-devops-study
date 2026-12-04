# Day 11 (Fri 4 Dec 2026): Infrastructure as code with Bicep (what-if, deployment stacks, Azure Verified Modules), configuration management, and maintaining pipelines (health, flaky tests, cost/time, retention)

**Domain 3: Design and implement build and release pipelines (35–40%)**
Study-guide bullets covered today ([source](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/az-401)):
- *Design and implement infrastructure as code (IaC)*
  - Recommend a strategy for IaC and configuration management
  - Implement a configuration management strategy for application infrastructure
- *Maintain Azure DevOps pipelines and GitHub Actions*
  - Monitor pipeline health, including failure rate, duration, and flaky tests
  - Optimize a pipeline for cost, time, performance, and reliability
  - Design and implement a retention strategy for pipeline artifacts and dependencies

Today closes the pipelines domain. Day 10 shipped **apps**. Today you ship the **infrastructure** under them, in the same gated way: **lint → what-if preview → approval → deployment stack**. Then you look after the pipelines themselves: pass rate, duration, flaky tests, caching, agent choice, and how long runs, logs, artifacts and caches are kept ([PLAN.md](../PLAN.md)).

Time box: about 3 h (40 min concepts, about 2 h labs, 20 min cheat sheet + questions).
Lab assets reused from Days 1–10: the Entra-backed Azure DevOps organization and project **`az401-lab`** with its Azure Repos repo **`az401-lab`** (Day 1), the Microsoft-hosted free parallel job (Day 6), the WIF service-connection clicks (Days 7 and 10), environments and approvals (Day 9), and the **public** GitHub repo **`vijayraavi/az401-lab-app`** with its **immutable** OIDC subject prefix (Day 10) ([Day 1](../day-01/lesson.md), [Day 9](../day-09/lesson.md), [Day 10](../day-10/lesson.md)).

> **Cost today (you run everything yourself; nothing was run against your Azure subscription, Azure DevOps org or GitHub repos).** Both labs deploy one **empty Standard_LRS storage account** each, and Labs A and B each add one **Free-tier App Configuration** store, one at a time (Lab A removes its store in Step 7 before Lab B creates one). Blob storage is billed per GB stored and per operation, so an empty account costs about **₹0** ([Blob pricing](https://azure.microsoft.com/en-us/pricing/details/storage/blobs/)). App Configuration has a **Free** tier, limited to one Free store per subscription ([App Configuration pricing](https://azure.microsoft.com/en-us/pricing/details/app-configuration/), [az appconfig](https://learn.microsoft.com/en-us/cli/azure/appconfig?view=azure-cli-latest)). Deployment stacks, what-if results, managed identities and role assignments have no charge of their own. Pipelines run on the Azure DevOps **free Microsoft-hosted job** (1,800 min/month) ([parallel jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/licensing/concurrent-jobs?view=azure-devops)), and standard GitHub-hosted runners are free in **public** repos ([Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions)). Expected total: **≈ ₹0**. Run the cleanup the same day anyway.

> **Note on the exam.** The study guide says most questions cover GA features, with preview features possible if commonly used ([study guide](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/az-401)). Today teaches **YAML pipelines only** (no Classic release) and **WIF/OIDC only** (no client secrets). Everything used in the labs is GA: `az stack` and `az stack-whatif` are listed as **Core, GA** in the CLI reference ([az stack group](https://learn.microsoft.com/en-us/cli/azure/stack/group?view=azure-cli-latest), [az stack-whatif group](https://learn.microsoft.com/en-us/cli/azure/stack-whatif/group?view=azure-cli-latest)). The Azure Pipelines **OData** endpoint is versioned `v3.0-preview` ([outcome sample](https://learn.microsoft.com/en-us/azure/devops/report/powerbi/sample-pipelines-outcome-summary?view=azure-devops)).

---

## 1. Concepts

### 1.1 Today's skills on one map

```mermaid
flowchart LR
    R["Day 11<br/>IaC + maintaining pipelines"]:::root
    R --> I["IaC STRATEGY<br/>declarative · idempotent<br/>Bicep · modules · AVM"]:::iac
    R --> P["PREVIEW<br/>linter · what-if<br/>stack what-if · snapshots"]:::prev
    R --> S["DEPLOYMENT STACKS<br/>actionOnUnmanage<br/>deny settings · drift"]:::stack
    R --> C["CONFIG MANAGEMENT<br/>App Configuration<br/>Machine Configuration"]:::cfg
    R --> H["PIPELINE HEALTH<br/>pass rate · duration<br/>flaky tests · metrics"]:::health
    R --> O["OPTIMIZE<br/>cache · shallow fetch<br/>parallel · agent choice"]:::opt
    R --> T["RETENTION<br/>runs · artifacts · leases<br/>logs · caches"]:::ret
    classDef root fill:#2d3436,stroke:#fdcb6e,stroke-width:3px,color:#ffffff
    classDef iac fill:#0984e3,stroke:#074f8a,color:#ffffff
    classDef prev fill:#00cec9,stroke:#008080,color:#2d3436
    classDef stack fill:#6c5ce7,stroke:#3d2f9e,color:#ffffff
    classDef cfg fill:#e84393,stroke:#8e1f58,color:#ffffff
    classDef health fill:#00b894,stroke:#006b56,color:#ffffff
    classDef opt fill:#fdcb6e,stroke:#b38a1e,color:#2d3436
    classDef ret fill:#e17055,stroke:#8a3b26,color:#ffffff
```

### 1.2 IaC strategy: what to recommend

| Decision | Recommendation | Source |
|---|---|---|
| Declarative vs imperative | Prefer a **declarative** desired-state file. Bicep is declarative and **idempotent**: deploy the same file many times and get the same result | [Bicep overview](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/overview) |
| Bicep vs ARM JSON | Bicep is more concise, transpiles to ARM JSON, and supports all resource types and API versions | [Bicep overview](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/overview) |
| Deployment mode | **Incremental** is the default and recommended mode. To delete resources that left the template, use **deployment stacks**, because **complete mode will be gradually deprecated** | [deployment modes](https://learn.microsoft.com/en-us/azure/azure-resource-manager/templates/deployment-modes) |
| Partial updates | Incremental mode reapplies **all** properties. Properties missing from the template are reset to defaults, so the template must describe the full final state | [deployment modes](https://learn.microsoft.com/en-us/azure/azure-resource-manager/templates/deployment-modes) |
| Reuse | **Modules** from local files, a **private registry** (`br:<acr>.azurecr.io/...`), the **public registry** (`br/public:`), or **template specs** (template specs work outside Bicep too) | [modules](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/modules) |
| Public modules | **Azure Verified Modules (AVM)**: Microsoft-owned, tested, versioned, aligned to the Well-Architected Framework. Resource, pattern and (draft) utility modules for Bicep and Terraform. Non-AVM modules are **retired** from the public registry | [AVM](https://learn.microsoft.com/en-us/community/content/azure-verified-modules), [modules](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/modules) |
| Parameters per environment | One `.bicepparam` file per environment. Its `using` statement links it to the Bicep file. `extends` lets one params file build on another | [parameter files](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/parameter-files) |
| Quality gate | The **linter** runs in VS Code and in `bicep lint`/`bicep build`. Rules set to `error` in `bicepconfig.json` **fail the pipeline** | [linter](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/linter) |
| Preview gate | **what-if** before every deploy (no changes made). For stacks, **stack what-if** also shows what would be **detached or deleted** | [what-if](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deploy-what-if), [stack what-if](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deployment-stacks-what-if) |
| Lifecycle as a unit | **Deployment stacks**: manage a group of resources as one unit, delete what you remove from the template, and block out-of-band changes with deny settings | [deployment stacks](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deployment-stacks) |

```mermaid
flowchart LR
    A["Author<br/>Bicep + AVM modules<br/>.bicepparam per env"]:::a --> L["Lint + build<br/>bicepconfig.json rules<br/>errors fail CI"]:::l
    L --> W["Preview<br/>stack what-if<br/>Create · Modify · Delete · Detach"]:::w
    W --> G["Gate<br/>environment approval<br/>(ADO check / GitHub reviewer)"]:::g
    G --> D["Apply<br/>az stack group create<br/>actionOnUnmanage + deny settings"]:::d
    D --> C["Configure<br/>App Configuration import<br/>labels per env"]:::c
    D --> X["Detect drift<br/>re-run what-if<br/>same template + settings"]:::x
    X -.-> W
    classDef a fill:#0984e3,stroke:#074f8a,color:#ffffff
    classDef l fill:#00cec9,stroke:#008080,color:#2d3436
    classDef w fill:#fdcb6e,stroke:#b38a1e,color:#2d3436
    classDef g fill:#e84393,stroke:#8e1f58,color:#ffffff
    classDef d fill:#6c5ce7,stroke:#3d2f9e,color:#ffffff
    classDef c fill:#00b894,stroke:#006b56,color:#ffffff
    classDef x fill:#d63031,stroke:#7a1414,color:#ffffff
```

### 1.3 Preview options: linter, what-if, stack what-if, snapshots

| Tool | What it checks | Talks to Azure? | Key facts | Source |
|---|---|---|---|---|
| **Linter** (`bicep lint`, `az bicep lint`) | Syntax + best-practice rules (for example `no-hardcoded-location`, `outputs-should-not-contain-secrets`, `use-recent-api-versions`) | No | Set a rule's `level` (for example `off`, `warning`, `error`) in `bicepconfig.json`; `--diagnostics-format sarif` for code-scanning tools | [linter](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/linter), [az bicep](https://learn.microsoft.com/en-us/cli/azure/bicep?view=azure-cli-latest) |
| **Snapshots** | Normalized JSON of the resources a `.bicepparam` would produce, for comparing logic changes locally | No | `az bicep snapshot --file main.bicepparam` | [snapshots](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/snapshots), [az bicep](https://learn.microsoft.com/en-us/cli/azure/bicep?view=azure-cli-latest) |
| **Deployment what-if** | Predicted Create / Delete / Modify / NoChange / Ignore against live state | Yes | `az deployment group what-if`; `--confirm-with-what-if` (`-c`) on `create`; `--no-pretty-print` for JSON; `--validation-level Provider \| ProviderNoRbac \| Template` (CLI 2.76.0+). Same permissions as a deployment. Doesn't evaluate `reference()`, `listKeys()`, `newGuid()`/`utcNow()` or secure values | [what-if](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deploy-what-if) |
| **Stack what-if** | As above, plus **Delete** / **Detach** for resources that leave the stack | Yes | Creates a **result resource** (`Microsoft.Resources/deploymentStacksWhatIfResults`) you name, kept for a **retention interval** (`PT1H`–`PT3H`), max **800** per scope, doesn't use deployment history. Noise reduction uses a baseline recorded on each stack deploy on or after **13 Aug 2026** | [stack what-if](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deployment-stacks-what-if) |

> **CLI help text vs service.** The `az stack-whatif group create` help says `--retention-interval` takes 1–30 days and its examples use `P5D`, but the conceptual article (updated 4 Nov 2026) says the value **must be between `PT1H` and `PT3H`**. The labs use `PT3H`, the value the article documents ([az stack-whatif group](https://learn.microsoft.com/en-us/cli/azure/stack-whatif/group?view=azure-cli-latest), [stack what-if](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deployment-stacks-what-if)).

**Drift detection with stacks.** Re-run stack what-if with the **same template, parameters, `actionOnUnmanage` and deny settings**. Because noise is filtered against the last deploy's baseline, the remaining differences are changes made outside the stack (portal edits, scripts). Each one shows what re-applying the stack would restore. What-if is a point-in-time check: it shows *what* differs, not *who* changed it (use the activity log or Resource Graph changes for that) ([stack what-if](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deployment-stacks-what-if)).

### 1.4 Deployment stacks in detail

| Setting | Values | Meaning | Source |
|---|---|---|---|
| Scope | Resource group, subscription, management group | RG stack deploys into its RG; subscription stack into an RG or the subscription; MG stack into a subscription | [stacks](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deployment-stacks) |
| `--action-on-unmanage` (required) | `detachAll` · `deleteResources` · `deleteAll` | What happens to resources **removed from the template** (on update) or **left by the stack** (on delete). `deleteAll` also deletes **managed resource groups** | [az stack group](https://learn.microsoft.com/en-us/cli/azure/stack/group?view=azure-cli-latest), [stacks](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deployment-stacks) |
| `--deny-settings-mode` (required) | `none` · `denyDelete` · `denyWriteAndDelete` | Creates a **deny assignment** on managed resources; applies to **everyone** unless excluded. Control plane only (not blobs/secrets) and only explicitly created resources | [stacks](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deployment-stacks) |
| Exclusions | `--deny-settings-excluded-principals` (≤ 5), `--deny-settings-excluded-actions` (≤ 200), `--deny-settings-apply-to-child-scopes` | Let a break-glass identity or specific actions through; extend the deny to unmanaged child resources | [az stack group](https://learn.microsoft.com/en-us/cli/azure/stack/group?view=azure-cli-latest) |
| Built-in roles | **Azure Deployment Stack Contributor** (manage stacks, no deny assignments) · **Azure Deployment Stack Owner** (manage stacks including deny settings) | Contributor alone can't set deny settings other than `none` | [stacks](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deployment-stacks), [Bicep + GitHub Actions](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deploy-github-actions) |
| Update | Re-run `az stack group create` with `--yes` (the CLI has no `set` command) | Without `--yes` the CLI asks to overwrite | [stacks](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deployment-stacks), [az stack group](https://learn.microsoft.com/en-us/cli/azure/stack/group?view=azure-cli-latest) |
| Out-of-sync error | `--bypass-stack-out-of-sync-error` | Only after reviewing the managed-resource list; never by default | [stacks](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deployment-stacks) |
| Protect a subscription's resources | Put the stack at the **parent** scope (for example the management group) so app teams can't edit the stack or its deny assignment | | [stacks](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deployment-stacks) |

```mermaid
flowchart TB
    T["Template v2<br/>resource B removed"]:::t --> Q{"actionOnUnmanage?"}:::q
    Q -->|detachAll| D1["B stays in Azure<br/>no longer managed"]:::det
    Q -->|deleteResources| D2["B deleted<br/>RGs only detached"]:::del
    Q -->|deleteAll| D3["B deleted<br/>+ managed RGs deleted"]:::all
    S["denyDelete / denyWriteAndDelete<br/>deny assignment on managed resources"]:::deny -.blocks.-> P["Portal / CLI delete by anyone<br/>(unless excluded principal)"]:::p
    classDef t fill:#0984e3,stroke:#074f8a,color:#ffffff
    classDef q fill:#fdcb6e,stroke:#b38a1e,color:#2d3436
    classDef det fill:#00b894,stroke:#006b56,color:#ffffff
    classDef del fill:#e17055,stroke:#8a3b26,color:#ffffff
    classDef all fill:#d63031,stroke:#7a1414,color:#ffffff
    classDef deny fill:#6c5ce7,stroke:#3d2f9e,color:#ffffff
    classDef p fill:#636e72,stroke:#2d3436,color:#ffffff
```

### 1.5 Deploying Bicep from pipelines: your options

| Platform | Option | Notes | Source |
|---|---|---|---|
| Azure Pipelines | **`BicepDeploy@0`** | First-party, **recommended for new pipelines**: deploys `.bicep`/`.bicepparam` directly, `type: deployment \| deploymentStack`, `operation: create \| whatIf \| validate`, masks sensitive outputs; agent 2.144.0+ | [Bicep + Azure Pipelines](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/add-template-to-azure-pipelines) |
| Azure Pipelines | `AzureResourceManagerTemplateDeployment@3` | Supports `.bicepparam` from task version 3.235.0 | [Bicep + Azure Pipelines](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/add-template-to-azure-pipelines) |
| Azure Pipelines | **`AzureCLI@2`** + `az` | Full control: `az deployment group what-if`, `az stack-whatif`, `az stack group create`. Signs in with the service connection (WIF) | [AzureCLI@2](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/azure-cli-v2?view=azure-pipelines) |
| GitHub Actions | **`azure/bicep-deploy@v2`** | Recommended action: deployments and stacks, `operation: create \| validate \| whatIf` (+ `delete` for stacks), `what-if-exclude-change-types`, `masked-outputs` | [Bicep + GitHub Actions](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deploy-github-actions), [azure/bicep-deploy](https://github.com/Azure/bicep-deploy) |
| GitHub Actions | `azure/login@v3` (OIDC) + `az` in `run:` | Same CLI commands as Azure Pipelines; `permissions: id-token: write` | [OIDC with Azure](https://learn.microsoft.com/en-us/azure/developer/github/connect-from-azure-openid-connect), [azure/login](https://github.com/Azure/login) |

The labs use **`AzureCLI@2` / `az`** so you see every flag the exam can ask about, and show the `BicepDeploy@0` / `azure/bicep-deploy@v2` equivalents for comparison.

### 1.6 Configuration management for application infrastructure

| Need | Service / approach | Key facts | Source |
|---|---|---|---|
| App settings and feature flags outside the code | **Azure App Configuration** | Central key-values with **labels** (per environment), feature flags, snapshots; tiers Free, Developer, Standard, Premium | [App Configuration](https://learn.microsoft.com/en-us/azure/azure-app-configuration/overview), [pricing](https://azure.microsoft.com/en-us/pricing/details/app-configuration/) |
| Push settings from the repo during a pipeline | **`AzureAppConfigurationImport@10`** | Imports a json/yaml/properties file; `Label`, `Prefix`, `Separator`; `Strict: true` deletes keys not in the file (for that prefix + label); `DryRun`; identity needs **App Configuration Data Owner** | [import task](https://learn.microsoft.com/en-us/azure/azure-app-configuration/azure-pipeline-import-task), [task reference](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/azure-app-configuration-import-v10?view=azure-pipelines) |
| Read settings into a pipeline | **`AzureAppConfigurationExport@10`** | Key/label filters or a **snapshot**; later tasks override earlier ones (compose `default` + `dev`); identity needs **App Configuration Data Reader** | [export task](https://learn.microsoft.com/en-us/azure/azure-app-configuration/azure-pipeline-export-task) |
| Recovery | Soft delete is automatic on **Standard/Premium**; **not available on Free/Developer** | Purge protection can't be turned off once on | [soft delete](https://learn.microsoft.com/en-us/azure/azure-app-configuration/concept-soft-delete) |
| OS / guest configuration as code (the DSC successor in Azure) | **Azure Machine Configuration** (Azure Policy) | Audit or configure OS settings, app presence and environment settings on Azure and Arc machines; assign per machine or at scale with Policy | [Machine Configuration](https://learn.microsoft.com/en-us/azure/governance/machine-configuration/overview), [State Configuration retires 30 Sep 2027](https://learn.microsoft.com/en-us/azure/automation/automation-dsc-overview) |
| Infra shape + protection | Bicep + **deployment stacks** with deny settings | Desired state in Git; drift found with stack what-if | [stacks](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deployment-stacks), [stack what-if](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deployment-stacks-what-if) |

### 1.7 Monitoring pipeline health

| Signal | Azure Pipelines | GitHub Actions | Source |
|---|---|---|---|
| **Failure rate / pass rate** | Pipeline → **Analytics** tab → **Pipeline pass rate** report: summary, failure trend per stage, **top failing tasks**; default 14 days; branch filter | Repo/org **Insights → Actions Performance Metrics**: failure rates, average run and queue times per workflow, job, runner type | [pipeline reports](https://learn.microsoft.com/en-us/azure/devops/pipelines/reports/pipelinereport?view=azure-devops), [Actions metrics](https://docs.github.com/en/actions/concepts/metrics), [view metrics](https://docs.github.com/en/actions/how-tos/administer/view-metrics) |
| **Duration** | **Pipeline duration** report with top tasks by duration; OData `percentile_cont(TotalDurationSeconds, 0.5/0.8/0.95)` | Performance metrics: average run time and **queue time**; **Usage metrics** for minutes by workflow/job/OS/runner type | [pipeline reports](https://learn.microsoft.com/en-us/azure/devops/pipelines/reports/pipelinereport?view=azure-devops), [duration sample](https://learn.microsoft.com/en-us/azure/devops/report/powerbi/sample-pipelines-duration?view=azure-devops), [Actions metrics](https://docs.github.com/en/actions/concepts/metrics) |
| **Flaky tests** | **Flaky test management** (Project settings → Test management): **system detection** (a test that fails then passes on rerun in the same run: VSTest rerun or *Rerun failed jobs*) or **custom detection** via the Result Meta Data API; option to keep flaky failures **out of the test summary** so they don't fail the pipeline (VSTest and Publish Test Results tasks); mark/unmark manually; Azure DevOps Services only | No built-in flaky flag in the GitHub docs used today: use failure-rate metrics, **re-run failed jobs** (up to 30 days), and retries/quarantine in your test framework | [flaky tests](https://learn.microsoft.com/en-us/azure/devops/pipelines/test/flaky-test-management?view=azure-devops), [re-run jobs](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/re-run-workflows-and-jobs) |
| **Test failures** | **Test failures** report (Analytics tab) | Test reports from your framework / Day 7 | [pipeline reports](https://learn.microsoft.com/en-us/azure/devops/pipelines/reports/pipelinereport?view=azure-devops) |
| **Raw data** | Analytics OData `PipelineRuns` (`SucceededCount`, `FailedCount`, `PartiallySucceededCount`, `CanceledCount`, `TotalDurationSeconds`) | `gh run list --json conclusion,startedAt,updatedAt,...` | [outcome sample](https://learn.microsoft.com/en-us/azure/devops/report/powerbi/sample-pipelines-outcome-summary?view=azure-devops), [gh run list](https://cli.github.com/manual/gh_run_list) |

### 1.8 Optimizing for cost, time, performance and reliability

| Lever | Azure Pipelines | GitHub Actions | Source |
|---|---|---|---|
| **Dependency caching** | `Cache@2` with `key` + `restoreKeys`; caches are **immutable**, scoped per pipeline + branch (PRs read the target branch, can't write it), expire after **7 days** without use. For npm, cache `$(Pipeline.Workspace)/.npm` via `npm_config_cache`, not `node_modules` | `actions/cache` or `setup-*` built-in caching; restores from current branch, default branch, PR base; **10 GB** per repo by default, eviction by last access, unused >7 days removed; `cache-mode` (`read`/`write`/`write-only`/`none`) and read-only defaults for low-trust triggers (`pull_request_target`, `issue_comment`, `workflow_run`) against **cache poisoning** | [ADO caching](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/caching?view=azure-devops), [GitHub dependency caching](https://docs.github.com/en/actions/reference/workflows-and-actions/dependency-caching) |
| **Less checkout** | `fetchDepth` (shallow fetch); new pipelines default to depth 1 | `actions/checkout` fetches a single commit by default (`fetch-depth: 0` = full history) | [checkout step](https://learn.microsoft.com/en-us/azure/devops/pipelines/yaml-schema/steps-checkout?view=azure-pipelines), [pipeline Git options](https://learn.microsoft.com/en-us/azure/devops/pipelines/repos/pipeline-options-for-git?view=azure-devops), [actions/checkout](https://github.com/actions/checkout) |
| **Don't run what you don't need** | Path/branch trigger filters (Day 8), `condition:`, stage `dependsOn` for parallel stages | `paths:` filters, `if:`, `needs:` | [triggers (Day 8)](../day-08/lesson.md) |
| **Stop runaway jobs** | `timeoutInMinutes`, `cancelTimeoutInMinutes` | `timeout-minutes` (default 360) | [jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/phases?view=azure-devops), [workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax) |
| **Parallelism** | Matrix + `maxParallel`; parallel jobs are a **licence**: free tier 1 Microsoft-hosted job, 60 min/run, 1,800 min/month; paid 360 min/job | Matrix + `max-parallel`; `concurrency` + `cancel-in-progress` to drop superseded runs | [parallel jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/licensing/concurrent-jobs?view=azure-devops), [workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax) |
| **Agent / runner choice** | Microsoft-hosted vs self-hosted vs **Managed DevOps Pools** (balance cost and performance, the successor to VMSS agent pools) | Standard runners free in public repos; **larger runners are billed** even for public repos; self-hosted | [Managed DevOps Pools](https://learn.microsoft.com/en-us/azure/devops/managed-devops-pools/overview), [Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions) |
| **Artifacts vs cache** | **Pipeline artifacts** pass files a later job *needs* (for example the compiled template: build once, deploy that artifact); **caching** only speeds up a job that would still work without it. Both are free on all tiers | `upload-artifact` / `download-artifact` with a short `retention-days` vs `actions/cache` | [ADO caching](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/caching?view=azure-devops), [upload-artifact](https://github.com/actions/upload-artifact) |

### 1.9 Retention strategy for artifacts and dependencies

| Item | Azure Pipelines | GitHub Actions | Source |
|---|---|---|---|
| Where | **Project settings → Pipelines → Settings** (runs, artifacts/symbols/attachments, PR runs, recent runs to keep). **Per-pipeline retention is no longer supported** | **Settings → Actions → General → "Check, workflow run, status, artifact and log retention"** (repo, org, enterprise caps) | [ADO retention](https://learn.microsoft.com/en-us/azure/devops/pipelines/policies/retention?view=azure-devops), [repo Actions settings](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/enabling-features-for-your-repository/managing-github-actions-settings-for-a-repository) |
| Defaults / limits | Each setting has a **min/max/value** (read them with `GET _apis/build/retention`). Artifacts can't outlive their run. Only **succeeded and partially succeeded** runs are retained by the "recent runs" rule; for Azure Repos it keeps N per **default branch and each protected branch** plus N overall. Processed **once a day** | Default **90 days**; public repos **1–90**, private **1–400**; new values apply only to new data. **Since 1 Oct 2026** the setting also governs **checks, workflow runs and commit statuses** (previously kept 400+ days) | [ADO retention](https://learn.microsoft.com/en-us/azure/devops/pipelines/policies/retention?view=azure-devops), [REST retention](https://learn.microsoft.com/en-us/rest/api/azure/devops/build/retention/update?view=azure-devops-rest-7.1), [repo Actions settings](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/enabling-features-for-your-repository/managing-github-actions-settings-for-a-repository), [changelog](https://github.blog/changelog/2026-07-17-actions-retention-will-cover-checks-workflow-runs-and-statuses/) |
| Keep one thing longer | **Retention leases** (Leases API, `daysValid`, `protectPipeline`; > 36,500 days shows as "forever") or **Retain** from the run's ⋯ menu. YAML can't set retention per environment | Per-artifact `retention-days` on `actions/upload-artifact` (1–90) | [ADO retention](https://learn.microsoft.com/en-us/azure/devops/pipelines/policies/retention?view=azure-devops), [Leases - Add](https://learn.microsoft.com/en-us/rest/api/azure/devops/build/leases/add?view=azure-devops-rest-7.1), [upload-artifact](https://github.com/actions/upload-artifact) |
| What's deleted | Logs, artifacts, symbols, binaries, test results, run metadata, auto-created tags. **Not** packages (NuGet/npm/Universal): use **feed retention** (Day 6) | Artifacts and logs (billed storage), plus checks/runs/statuses metadata (not billed) | [ADO retention](https://learn.microsoft.com/en-us/azure/devops/pipelines/policies/retention?view=azure-devops), [changelog](https://github.blog/changelog/2026-07-17-actions-retention-will-cover-checks-workflow-runs-and-statuses/) |
| Caches (dependencies) | `Cache@2` entries expire after 7 days unused | **Cache retention** default 7 days (up to 90 public / 365 private) and **cache size eviction limit** default 10 GB (up to 10,000 GB), opt-in with a payment method or paid plan | [ADO caching](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/caching?view=azure-devops), [repo Actions settings](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/enabling-features-for-your-repository/managing-github-actions-settings-for-a-repository) |
| Keep beyond policy | Copy output with **Copy Files** to your own storage (published artifacts still get cleaned up) | Export/archive before the retention period ends | [ADO retention](https://learn.microsoft.com/en-us/azure/devops/pipelines/policies/retention?view=azure-devops), [changelog](https://github.blog/changelog/2026-07-17-actions-retention-will-cover-checks-workflow-runs-and-statuses/) |
| Automation | `GET/PATCH https://dev.azure.com/{org}/{project}/_apis/build/retention?api-version=7.1` | `GET/PUT /repos/{owner}/{repo}/actions/permissions/artifact-and-log-retention`; `/actions/cache/retention-limit`, `/actions/cache/storage-limit`; `gh cache list/delete` | [REST retention](https://learn.microsoft.com/en-us/rest/api/azure/devops/build/retention/get?view=azure-devops-rest-7.1), [REST permissions](https://docs.github.com/en/rest/actions/permissions), [REST cache](https://docs.github.com/en/rest/actions/cache), [gh cache](https://cli.github.com/manual/gh_cache) |

### 1.10 Copilot, agents and MCP for IaC

- **Bicep MCP server** (VS Code Bicep extension 0.40.2+, or `dnx -y Azure.Bicep.McpServer` with .NET 10) gives agents tools such as `get_bicep_best_practices`, `get_az_resource_type_schema`, `list_avm_metadata`, `get_bicep_file_diagnostics`, `get_deployment_snapshot` and ARM→Bicep decompile. It helps generate code; it **doesn't deploy**. You review all generated code ([Bicep MCP server](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/bicep-mcp-server)).
- **Azure MCP Server** has a **Bicep schema** tool that returns the latest API version and properties for a resource type ([Azure MCP Bicep schema](https://learn.microsoft.com/en-us/azure/developer/azure-mcp-server/tools/azure-bicep-schema)).
- Prompt tip from the docs: name the tool behaviour you want, for example *"Create a Bicep file to do X using Bicep best practices"* ([Bicep MCP server](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/bicep-mcp-server)). Copilot agent mode can then run `az bicep lint` and fix diagnostics in a loop (Day 7 covered agent mode).

### 1.11 What changed recently (teach current features only)

| When | Change | Source |
|---|---|---|
| 17 Jul 2026 → 1 Oct 2026 | GitHub Actions retention now also covers **checks, workflow runs and commit statuses** | [changelog](https://github.blog/changelog/2026-07-17-actions-retention-will-cover-checks-workflow-runs-and-statuses/) |
| 13 Aug 2026 | Stack what-if **noise reduction** baseline recorded for stacks created/updated from this date | [stack what-if](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deployment-stacks-what-if) |
| 2026 | **`BicepDeploy@0`** task and **`azure/bicep-deploy@v2`** action are the recommended way to deploy Bicep | [Bicep + Azure Pipelines](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/add-template-to-azure-pipelines), [Bicep + GitHub Actions](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deploy-github-actions) |
| 2026 | GitHub Actions **`cache-mode`** and read-only cache defaults for low-trust triggers | [dependency caching](https://docs.github.com/en/actions/reference/workflows-and-actions/dependency-caching) |
| 2026 | Configurable GitHub **cache retention** (default 7 days) and **cache size** (default 10 GB) per repo | [repo Actions settings](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/enabling-features-for-your-repository/managing-github-actions-settings-for-a-repository) |
| Ongoing | **Complete mode** being deprecated in favour of deployment stacks; **non-AVM** modules retired from the public registry | [deployment modes](https://learn.microsoft.com/en-us/azure/azure-resource-manager/templates/deployment-modes), [modules](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/modules) |
| 2027 | Azure DevOps public projects convert to private (free tier: 1 job, 1,800 min/month) | [parallel jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/licensing/concurrent-jobs?view=azure-devops) |

---
## 2. Hands-on labs (about 2 h, ≈ ₹0 Azure spend)

| Lab | What you build | Platform | Cost |
|---|---|---|---|
| A | Azure Repos branch `day11-iac` with Bicep (AVM storage module + Free App Configuration store), `bicepconfig.json` linter rules and a `.bicepparam` file. A 3-stage YAML pipeline: **Validate** (lint, build once, `Cache@2` for Bicep modules, publish artifact) → **Preview** (`az stack-whatif` via `AzureCLI@2` + WIF, summary on the run page) → **Deploy** (deployment job on an environment with **approval**: `az stack group create` with `deleteResources` + **`denyDelete`**, then `AzureAppConfigurationImport@10`). Then a lint failure, a blocked delete, drift found by what-if, a resource removed by `actionOnUnmanage`, **retention settings + a retention lease**, and **pipeline analytics** (Analytics tab, OData pass rate and duration percentiles, flaky-test settings) | Azure DevOps + Azure | ≈ ₹0 (empty storage account, Free App Configuration) |
| B | GitHub Actions on `vijayraavi/az401-lab-app`: `azure/login@v3` **OIDC** with a user-assigned managed identity (immutable subject claims), lint → **stack what-if** (job summary + short-lived artifact) → **required-reviewer** environment → `az stack group create`; `actions/cache` for Bicep modules, `concurrency`, `timeout-minutes`; then **retention** (artifact/log, cache retention and size) and **Actions metrics** / `gh run list` failure rate and duration | GitHub + Azure | ≈ ₹0 (empty storage account; free runners in a public repo) |
| C (optional) | `BicepDeploy@0` / `azure/bicep-deploy@v2` equivalents and Copilot + Bicep MCP prompts | Azure DevOps / GitHub / Copilot | ₹0 |

### Prerequisites

#### Accounts and licences

| Item | Requirement | Used in |
|---|---|---|
| **Azure** | Your MCT subscription (₹8,000/month spending limit) with **Owner**, or **Contributor + User Access Administrator**. You create two resource groups and **four role assignments** (two extra for the Azure DevOps service connection, **App Configuration Data Reader** for yourself in Lab A Step 4, Contributor for the GitHub identity); the service connection's Contributor role is created by Azure DevOps ([role assignments](https://learn.microsoft.com/en-us/cli/azure/role/assignment?view=azure-cli-latest)) | A, B |
| **Azure DevOps** | Your Entra-backed org, **Basic** access, project `az401-lab` with Azure Repos repo `az401-lab` (Day 1), and the **Microsoft-hosted free parallel job** (1 job, 60 min/run, 1,800 min/month) ([parallel jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/licensing/concurrent-jobs?view=azure-devops)) | A |
| **GitHub** | `vijayraavi` on **GitHub Pro**, owner of the **public** repo `az401-lab-app`. Required reviewers on Free/Pro work on **public** repos ([deployments and environments](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments)); standard runners are free in public repos ([Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions)). Cache settings need a payment method or a paid plan such as Pro ([repo Actions settings](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/enabling-features-for-your-repository/managing-github-actions-settings-for-a-repository)) | B |
| **Copilot** | Copilot Pro (yours) for the optional prompts | C |

#### Tools and minimum versions

| Tool | Version | Why |
|---|---|---|
| PowerShell | **7.4+** (`pwsh`) on Windows, or bash on Ubuntu 22.04/24.04 | All commands come in both flavours |
| Azure CLI | **2.93.0** or later (the version used on Day 10). Deployment stacks need **2.61.0+** ([stacks](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deployment-stacks)), `--validation-level` on what-if needs **2.76.0+** ([what-if](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deploy-what-if)), and `az stack-whatif` must exist (check below) ([az stack-whatif group](https://learn.microsoft.com/en-us/cli/azure/stack-whatif/group?view=azure-cli-latest)). `az pipelines`/`az devops` need the `azure-devops` extension ([az pipelines](https://learn.microsoft.com/en-us/cli/azure/pipelines?view=azure-cli-latest)) | Azure + Azure DevOps |
| Bicep CLI | Installed by `az bicep install`; **0.49.x** was current on 4 Dec 2026 ([Bicep releases](https://github.com/Azure/bicep/releases)). `.bicepparam` with the CLI needs Bicep 0.22+ and CLI 2.53.0+ ([parameter files](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/parameter-files)) | Lint/build locally |
| VS Code + Bicep extension | Optional; **0.40.2+** includes the Bicep MCP server ([Bicep MCP server](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/bicep-mcp-server)) | Editing, Lab C |
| Git | 2.40+ | Branches, commits, pushes |
| GitHub CLI `gh` | **2.90+** | Environments, variables, runs, caches, REST |
| curl (both OSes) and jq (bash only) | curl 8+, jq 1.6+ | REST calls and JSON in bash |

#### Permissions and roles

| Where | Role / permission | Needed for |
|---|---|---|
| Azure subscription | Create resource groups; assign **Azure Deployment Stack Owner** and **App Configuration Data Owner** to the Azure DevOps service-connection identity, and **Contributor** to the GitHub identity, all scoped to the lab resource groups ([stacks](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deployment-stacks), [import task](https://learn.microsoft.com/en-us/azure/azure-app-configuration/azure-pipeline-import-task)) | A, B |
| Azure DevOps `az401-lab` | **Project Administrators** (you): service connection, pipeline, environment + approval check, Test management setting. Retention settings: Contributors, Build Admins, Project Admins or Release Admins. The same doc page also lists an Enterprise / Test Professional / MSDN Platforms subscription (or Basic + Test Plans) for managing retention policies, so if the settings page is read-only for you, that's the reason ([retention](https://learn.microsoft.com/en-us/azure/devops/pipelines/policies/retention?view=azure-devops)) | A |
| Microsoft Entra ID | Permission for Azure DevOps to create an **app registration** for the WIF service connection (*App registration (automatic)*). If your tenant blocks this, choose **Managed identity** as the identity type ([connect to Azure](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/connect-to-azure?view=azure-devops)) | A |
| GitHub `az401-lab-app` | **Admin** (owner): environments, variables, Actions settings ([REST: permissions](https://docs.github.com/en/rest/actions/permissions)) | B |

#### Sign-in and environment

Sign in once per shell:
- `az login`, then pick the MCT subscription (`az account set --subscription <id>`).
- `gh auth login --scopes repo,workflow`. The `workflow` scope lets you push workflow files. Repository Actions settings endpoints need the `repo` scope (classic token) or Administration permission ([REST: permissions](https://docs.github.com/en/rest/actions/permissions)).
- `git config --global user.name/user.email` if not set yet.

Then set the lab-wide **environment variables** in the verify block. Every later command uses them, so **keep the same shell** or re-run the variable lines.

| Variable (PowerShell / bash) | Value |
|---|---|
| `$env:ORG` / `ORG` | Your Azure DevOps org name |
| `$env:PROJ` / `PROJ` | `az401-lab` |
| `$env:GH_REPO` / `GH_REPO` | `vijayraavi/az401-lab-app` |
| `$env:WORK` / `WORK` | `~/az401-day11` (work folder) |
| `$env:LOC` / `LOC` | `centralindia` |
| `$env:RG_ADO`, `$env:RG_GH` / `RG_ADO`, `RG_GH` | `rg-az401-day11-ado`, `rg-az401-day11-gh` (one group per lab, so each cleanup is self-contained) |
| `$env:STACK` / `STACK` | `stack-az401-day11` (same stack name in both groups) |
| `$env:SC`, `$env:PIPE`, `$env:ADO_ENV` / `SC`, `PIPE`, `ADO_ENV` | `sc-az401-day11`, `az401-day11-iac`, `az401-day11-infra` |
| `$env:BRANCH` / `BRANCH` | `day11-iac` (lab branch in both repos) |
| `$env:UAMI` / `UAMI` | `id-az401-d11-gh` (GitHub's Azure identity) |

#### Earlier lab outputs this day depends on

| Dependency | From | Used in |
|---|---|---|
| ADO org + project `az401-lab`, Azure Repos repo `az401-lab`, `az devops` defaults | Day 1 | A |
| Microsoft-hosted free parallel job working | Day 6 | A |
| WIF service-connection flow (portal) | Days 7 and 10 (same clicks, new name and scope) | A |
| Environments + approvals, deployment jobs, runtime parameters, `${{ if }}` | Days 9 and 10 | A |
| Analytics OData with an Entra token | Day 2 | A |
| Public repo `vijayraavi/az401-lab-app`, immutable OIDC subject prefix, environments with required reviewers | Days 1, 4, 10 | B |
| Day 10 cleanup done (no `rg-az401-day10`, so no other **Free** App Configuration store in the subscription) | Day 10 | A |

#### Verify prerequisites

**PowerShell**
```powershell
# Lab-wide environment variables. Replace <org> with your Azure DevOps org name.
$env:ORG = "<org>"; $env:PROJ = "az401-lab"; $env:GH_REPO = "vijayraavi/az401-lab-app"; $env:WORK = "$HOME/az401-day11"; $env:LOC = "centralindia"
# Names created today (also used in cleanup).
$env:RG_ADO = "rg-az401-day11-ado"; $env:RG_GH = "rg-az401-day11-gh"; $env:STACK = "stack-az401-day11"; $env:SC = "sc-az401-day11"; $env:PIPE = "az401-day11-iac"; $env:ADO_ENV = "az401-day11-infra"; $env:BRANCH = "day11-iac"; $env:UAMI = "id-az401-d11-gh"
# Tool versions (expect PowerShell 7.4+, azure-cli 2.93+, gh 2.90+).
$PSVersionTable.PSVersion; az version --query '{cli:"azure-cli", ext:extensions}' -o json; git --version; gh --version
# Azure DevOps extension (install or upgrade) and the Bicep CLI that az uses.
az extension add --name azure-devops --upgrade --only-show-errors; az bicep install; az bicep version
# The stack what-if command group exists in this CLI (prints its help summary).
az stack-whatif group create --help | Select-Object -First 3
# Signed-in subscription (expect your MCT subscription) and the App Configuration provider.
az account show --query "{name:name, id:id, user:user.name}" -o table
az provider register --namespace Microsoft.AppConfiguration
# No other Free App Configuration store in the subscription (Free = one per subscription). Expect an empty result.
az appconfig list --query "[?sku.name=='free'].{name:name, rg:resourceGroup}" -o table
# Azure DevOps defaults + the Day 1 repo.
az devops configure --defaults organization="https://dev.azure.com/$env:ORG" project="$env:PROJ"
az repos show --repository az401-lab --query "{name:name, defaultBranch:defaultBranch}" -o table
# GitHub: signed in with workflow scope, repo is public, and its OIDC subject prefix (immutable format expected).
gh auth status
gh repo view $env:GH_REPO --json visibility,defaultBranchRef
gh api "repos/$env:GH_REPO/actions/oidc/customization/sub"
```

**Ubuntu (bash)**
```bash
# Lab-wide environment variables. Replace <org> with your Azure DevOps org name.
export ORG="<org>" PROJ=az401-lab GH_REPO=vijayraavi/az401-lab-app WORK="$HOME/az401-day11" LOC=centralindia
# Names created today (also used in cleanup).
export RG_ADO=rg-az401-day11-ado RG_GH=rg-az401-day11-gh STACK=stack-az401-day11 SC=sc-az401-day11 PIPE=az401-day11-iac ADO_ENV=az401-day11-infra BRANCH=day11-iac UAMI=id-az401-d11-gh
# Tool versions (expect azure-cli 2.93+, gh 2.90+, jq 1.6+).
az version --query '{cli:"azure-cli", ext:extensions}' -o json; git --version; gh --version; jq --version
# Azure DevOps extension (install or upgrade) and the Bicep CLI that az uses.
az extension add --name azure-devops --upgrade --only-show-errors; az bicep install; az bicep version
# The stack what-if command group exists in this CLI (prints its help summary).
az stack-whatif group create --help | head -n 3
# Signed-in subscription (expect your MCT subscription) and the App Configuration provider.
az account show --query "{name:name, id:id, user:user.name}" -o table
az provider register --namespace Microsoft.AppConfiguration
# No other Free App Configuration store in the subscription (Free = one per subscription). Expect an empty result.
az appconfig list --query "[?sku.name=='free'].{name:name, rg:resourceGroup}" -o table
# Azure DevOps defaults + the Day 1 repo.
az devops configure --defaults organization="https://dev.azure.com/$ORG" project="$PROJ"
az repos show --repository az401-lab --query "{name:name, defaultBranch:defaultBranch}" -o table
# GitHub: signed in with workflow scope, repo is public, and its OIDC subject prefix (immutable format expected).
gh auth status
gh repo view "$GH_REPO" --json visibility,defaultBranchRef
gh api "repos/$GH_REPO/actions/oidc/customization/sub"
```

**Expected result:**
- PowerShell 7.4+, `azure-cli` 2.93+ with `azure-devops` listed, a Bicep CLI version (0.49.x on 4 Dec 2026).
- The first lines of the `az stack-whatif group create` help ("Create a deployment stack what-if result at resource group scope").
- Your MCT subscription name; the provider command returns without error; **no** Free App Configuration store listed.
- Repo `az401-lab` with default branch `refs/heads/main`.
- `"visibility":"PUBLIC"` and `{"use_default":true,"use_immutable_subject":true,"sub_claim_prefix":"repo:vijayraavi@11045643/az401-lab-app@1473385359"}` (read live on 4 Dec 2026) ([REST: OIDC](https://docs.github.com/en/rest/actions/oidc)).

**Common errors:**
- `'stack-whatif' is misspelled or not recognized`: your CLI is too old. Run `az upgrade` (both shells) and re-check ([az stack-whatif group](https://learn.microsoft.com/en-us/cli/azure/stack-whatif/group?view=azure-cli-latest)).
- A Free App Configuration store is listed: delete it (or its Day 10 resource group) first, or Lab A's deployment fails with a Free-tier quota error ([az appconfig](https://learn.microsoft.com/en-us/cli/azure/appconfig?view=azure-cli-latest)).
- `gh auth status` lacks `workflow`: `gh auth refresh -s workflow`.

---
### Lab A: Azure DevOps: Bicep → stack what-if → approval → deployment stack, then retention and analytics (70 min, ≈ ₹0)

**Lab-specific prerequisites:** the verify block passed in this shell. You can push to Azure Repos `az401-lab`. Work folder `~/az401-day11`.

```mermaid
flowchart LR
    V["Validate<br/>Cache@2 Bicep modules<br/>az bicep lint · build once<br/>publish artifact iac"]:::v --> P["Preview<br/>AzureCLI@2 + WIF<br/>az stack-whatif group create<br/>summary on run page"]:::p
    P --> A{"Environment<br/>az401-day11-infra<br/>approval"}:::a
    A --> D["Deploy (deployment job)<br/>az stack group create<br/>deleteResources · denyDelete"]:::d
    D --> C["AzureAppConfigurationImport@10<br/>label dev · Strict"]:::c
    classDef v fill:#0984e3,stroke:#074f8a,color:#ffffff
    classDef p fill:#fdcb6e,stroke:#b38a1e,color:#2d3436
    classDef a fill:#e84393,stroke:#8e1f58,color:#ffffff
    classDef d fill:#6c5ce7,stroke:#3d2f9e,color:#ffffff
    classDef c fill:#00b894,stroke:#006b56,color:#ffffff
```

#### Step 1: Resource group, WIF service connection and its two extra roles

**Goal:** `rg-az401-day11-ado`; service connection `sc-az401-day11` (Azure Resource Manager → App registration (automatic) → Workload identity federation, scope = that resource group) with **Contributor** (granted automatically) plus **Azure Deployment Stack Owner** and **App Configuration Data Owner** on the group.
**Why:** *Recommend a strategy for IaC*: least privilege per resource group, secretless sign-in ([connect to Azure](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/connect-to-azure?view=azure-devops)). Contributor can't set deny settings other than `none`; **Azure Deployment Stack Owner** can ([stacks](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deployment-stacks), [Bicep + GitHub Actions](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deploy-github-actions)). The App Configuration import task needs **App Configuration Data Owner** ([import task](https://learn.microsoft.com/en-us/azure/azure-app-configuration/azure-pipeline-import-task)).

First create the group (the service connection's scope must exist):

**PowerShell**
```powershell
# Resource group for Lab A (one-command cleanup later). Tags help you find lab resources.
az group create --name $env:RG_ADO --location $env:LOC --tags project=az401 day=11 --query "{name:name, state:properties.provisioningState}" -o table
```

**Ubuntu (bash)**
```bash
# Resource group for Lab A (one-command cleanup later). Tags help you find lab resources.
az group create --name "$RG_ADO" --location "$LOC" --tags project=az401 day=11 --query "{name:name, state:properties.provisioningState}" -o table
```

**Portal path (service connection):** **Project settings → Service connections → New service connection → Azure Resource Manager → Next → Identity type: App registration (automatic) · Credential: Workload identity federation → Scope level: Subscription → your MCT subscription → Resource group: `rg-az401-day11-ado` → Service connection name: `sc-az401-day11` → leave *Grant access permission to all pipelines* unchecked → Save** ([connect to Azure](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/connect-to-azure?view=azure-devops)).

Then check it and add the two roles:

**PowerShell**
```powershell
# Confirm the scheme is WorkloadIdentityFederation and the scope is the Lab A resource group.
az devops service-endpoint list --query "[?name=='$env:SC'].{name:name, scheme:authorization.scheme, scope:authorization.parameters.scope, ready:isReady}" -o table
# App (client) ID behind the connection, then its service principal object ID (needed for role assignments).
$scAppId = az devops service-endpoint list --query "[?name=='$env:SC'].authorization.parameters.serviceprincipalid | [0]" -o tsv
$scObjId = az ad sp show --id $scAppId --query id -o tsv
# Resource group ID = the scope for both role assignments.
$rgAdoId = az group show --name $env:RG_ADO --query id -o tsv
# Azure Deployment Stack Owner: lets the pipeline create stacks WITH deny settings (Contributor alone can't).
az role assignment create --assignee-object-id $scObjId --assignee-principal-type ServicePrincipal --role "Azure Deployment Stack Owner" --scope $rgAdoId -o none
# App Configuration Data Owner: lets AzureAppConfigurationImport@10 write key-values (data plane).
az role assignment create --assignee-object-id $scObjId --assignee-principal-type ServicePrincipal --role "App Configuration Data Owner" --scope $rgAdoId -o none
# Expect three roles, all on rg-az401-day11-ado.
az role assignment list --assignee $scObjId --all --query "[].{role:roleDefinitionName, scope:scope}" -o table
```

**Ubuntu (bash)**
```bash
# Confirm the scheme is WorkloadIdentityFederation and the scope is the Lab A resource group.
az devops service-endpoint list --query "[?name=='$SC'].{name:name, scheme:authorization.scheme, scope:authorization.parameters.scope, ready:isReady}" -o table
# App (client) ID behind the connection, then its service principal object ID (needed for role assignments).
SC_APP_ID=$(az devops service-endpoint list --query "[?name=='$SC'].authorization.parameters.serviceprincipalid | [0]" -o tsv)
SC_OBJ_ID=$(az ad sp show --id "$SC_APP_ID" --query id -o tsv)
# Resource group ID = the scope for both role assignments.
RG_ADO_ID=$(az group show --name "$RG_ADO" --query id -o tsv)
# Azure Deployment Stack Owner: lets the pipeline create stacks WITH deny settings (Contributor alone can't).
az role assignment create --assignee-object-id "$SC_OBJ_ID" --assignee-principal-type ServicePrincipal --role "Azure Deployment Stack Owner" --scope "$RG_ADO_ID" -o none
# App Configuration Data Owner: lets AzureAppConfigurationImport@10 write key-values (data plane).
az role assignment create --assignee-object-id "$SC_OBJ_ID" --assignee-principal-type ServicePrincipal --role "App Configuration Data Owner" --scope "$RG_ADO_ID" -o none
# Expect three roles, all on rg-az401-day11-ado.
az role assignment list --assignee "$SC_OBJ_ID" --all --query "[].{role:roleDefinitionName, scope:scope}" -o table
```

**Expected result:** `scheme = WorkloadIdentityFederation`, scope ending in `/resourceGroups/rg-az401-day11-ado`, `ready = True`; three role assignments: **Contributor**, **Azure Deployment Stack Owner**, **App Configuration Data Owner**, all on the group ([az devops service-endpoint](https://learn.microsoft.com/en-us/cli/azure/devops/service-endpoint?view=azure-cli-latest), [az role assignment](https://learn.microsoft.com/en-us/cli/azure/role/assignment?view=azure-cli-latest)).
**Common errors:**
- `AADSTS700223` or a creation error: WIF or app registrations are blocked in your tenant. Use **Identity type: Managed identity** ([troubleshoot WIF](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/troubleshoot-workload-identity?view=azure-devops)).
- `AuthorizationFailed` on `role assignment create`: you need Owner or User Access Administrator on the subscription or group.
- Empty app ID: open the service connection → **Manage App registration** and copy the Application (client) ID.

#### Step 2: Bicep, linter config, parameters and app settings on branch `day11-iac`

**Goal:** Azure Repos branch `day11-iac` with `day11/bicepconfig.json`, `day11/infra/main.bicep`, `day11/infra/main.ado.bicepparam` and `day11/config/app.dev.json`, linting cleanly on your machine.
**Why:** *Recommend a strategy for IaC*: a declarative template that reuses a pinned **Azure Verified Module** from the public registry (`br/public:`), one `.bicepparam` per environment, and linter rules at `error` so CI fails on bad patterns ([modules](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/modules), [AVM](https://learn.microsoft.com/en-us/community/content/azure-verified-modules), [parameter files](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/parameter-files), [linter](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/linter)).

**PowerShell**
```powershell
# Work folder + clone of the Day 1 Azure Repos repo (Git Credential Manager signs you in), then the lab branch.
New-Item -ItemType Directory -Force -Path $env:WORK | Out-Null; Set-Location $env:WORK
git clone "https://dev.azure.com/$env:ORG/$env:PROJ/_git/az401-lab" ado
Set-Location "$env:WORK/ado"; git switch -c $env:BRANCH
# Folders for templates and app settings.
New-Item -ItemType Directory -Force -Path day11/infra, day11/config | Out-Null
# Open each file in VS Code, paste the content shown below, and save (code works the same in both shells).
code day11/bicepconfig.json day11/infra/main.bicep day11/infra/main.ado.bicepparam day11/config/app.dev.json
```

**Ubuntu (bash)**
```bash
# Work folder + clone of the Day 1 Azure Repos repo (Git Credential Manager signs you in), then the lab branch.
mkdir -p "$WORK" && cd "$WORK"
git clone "https://dev.azure.com/$ORG/$PROJ/_git/az401-lab" ado
cd "$WORK/ado" && git switch -c "$BRANCH"
# Folders for templates and app settings.
mkdir -p day11/infra day11/config
# Open each file in VS Code, paste the content shown below, and save (code works the same in both shells).
code day11/bicepconfig.json day11/infra/main.bicep day11/infra/main.ado.bicepparam day11/config/app.dev.json
```

`day11/bicepconfig.json` (the linter uses the nearest config file; these rules **fail** `bicep lint`/`build` at `error` level ([linter](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/linter), [Bicep config](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/bicep-config))):

```json
{
  "analyzers": {
    "core": {
      "enabled": true,
      "rules": {
        "no-hardcoded-location": { "level": "error" },
        "no-unused-params": { "level": "error" },
        "no-unused-vars": { "level": "error" },
        "outputs-should-not-contain-secrets": { "level": "error" },
        "use-recent-api-versions": { "level": "warning" }
      }
    }
  }
}
```

`day11/infra/main.bicep` (storage account from the **AVM** module `avm/res/storage/storage-account`, pinned to **0.33.3**, the newest tag in the public registry on 4 Dec 2026; optional Free App Configuration store; `enableTelemetry: false` stops the module adding its telemetry deployment) ([modules](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/modules), [MCR tag list](https://mcr.microsoft.com/v2/bicep/avm/res/storage/storage-account/tags/list), [App Configuration Bicep reference](https://learn.microsoft.com/en-us/azure/templates/microsoft.appconfiguration/configurationstores)):

```bicep
// Day 11: storage account from an Azure Verified Module + optional App Configuration (Free) store.
targetScope = 'resourceGroup'

@description('Prefix for globally unique names: 3-11 lowercase letters or digits.')
@minLength(3)
@maxLength(11)
param prefix string

@description('Environment label used in tags and App Configuration labels.')
@allowed([
  'dev'
  'test'
])
param env string = 'dev'

@description('Location for all resources (defaults to the resource group location).')
param location string = resourceGroup().location

@description('Deploy an App Configuration store (Free SKU: one per subscription).')
param deployAppConfig bool = false

var tags = {
  project: 'az401'
  day: '11'
  env: env
}
var suffix = uniqueString(resourceGroup().id)

// Azure Verified Module from the public Bicep registry (br/public alias), pinned to a version.
module stg 'br/public:avm/res/storage/storage-account:0.33.3' = {
  params: {
    name: take('${prefix}${suffix}', 24)
    location: location
    skuName: 'Standard_LRS'
    kind: 'StorageV2'
    allowBlobPublicAccess: false
    allowSharedKeyAccess: false
    publicNetworkAccess: 'Enabled'
    networkAcls: {
      defaultAction: 'Allow'
      bypass: 'AzureServices'
    }
    enableTelemetry: false
    tags: tags
  }
}

// App Configuration store for application settings (config management), only when requested.
resource appcs 'Microsoft.AppConfiguration/configurationStores@2024-06-01' = if (deployAppConfig) {
  name: 'appcs-${prefix}-${suffix}'
  location: location
  sku: {
    name: 'free'
  }
  tags: tags
  properties: {
    disableLocalAuth: true
  }
}

output storageAccountName string = stg.outputs.name
output appConfigEndpoint string = deployAppConfig ? appcs!.properties.endpoint : ''
```

`day11/infra/main.ado.bicepparam` (the `using` line ties it to `main.bicep`) ([parameter files](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/parameter-files)):

```bicep
using './main.bicep'

param prefix = 'az401ado'
param env = 'dev'
param deployAppConfig = true
```

`day11/config/app.dev.json` (imported as `App:Title`, `App:Theme`, `Features:Retries` with label `dev`) ([import task](https://learn.microsoft.com/en-us/azure/azure-app-configuration/azure-pipeline-import-task)):

```json
{
  "App": {
    "Title": "AZ-401 Day 11",
    "Theme": "light"
  },
  "Features": {
    "Retries": "3"
  }
}
```

Lint and build locally before you push (works in both PowerShell and bash; run from `~/az401-day11/ado`):

```bash
# Lint with the rules in day11/bicepconfig.json (restores the AVM module from mcr.microsoft.com on first use).
az bicep lint --file day11/infra/main.bicep
# Compile the parameters file (proves the using statement and parameter types line up); prints JSON.
az bicep build-params --file day11/infra/main.ado.bicepparam --stdout
```

**Expected result:** `lint` prints nothing (no warnings or errors); `build-params` prints JSON with `parametersJson` and `templateJson` ([az bicep](https://learn.microsoft.com/en-us/cli/azure/bicep?view=azure-cli-latest)). These files were linted and built with Bicep CLI 0.49.2 on 4 Dec 2026.
**Common errors:**
- `Unable to restore the target module` / `BCP192`: no access to `mcr.microsoft.com`. Check proxy/firewall; the registry hostname must be on Bicep's allowlist ([modules](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/modules)).
- `use-recent-api-versions` warning: Bicep found a newer API version; it's only a warning here.

#### Step 3: The pipeline YAML

**Goal:** `day11/azure-pipelines.yml` with three stages, pushed on `day11-iac`.
**Why:** *Recommend a strategy for IaC* (preview before apply, build once) and *Optimize a pipeline* (shallow fetch, `Cache@2`, timeouts, path filter) ([AzureCLI@2](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/azure-cli-v2?view=azure-pipelines), [caching](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/caching?view=azure-devops), [checkout](https://learn.microsoft.com/en-us/azure/devops/pipelines/yaml-schema/steps-checkout?view=azure-pipelines)).

**PowerShell**
```powershell
# Open the pipeline file in VS Code; paste the YAML shown below and save.
code day11/azure-pipelines.yml
```

**Ubuntu (bash)**
```bash
# Open the pipeline file in VS Code; paste the YAML shown below and save.
code day11/azure-pipelines.yml
```

```yaml
# Day 11 Lab A: Bicep pipeline. Validate (lint + build once) -> Preview (stack what-if) -> Deploy (approval, stack, App Configuration import).

# CI only for the lab branch, and only when something under day11/ changes (cost/time: no pointless runs).
trigger:
  branches:
    include:
    - day11-iac
  paths:
    include:
    - day11
# Azure Repos uses branch policies for PR validation, so no pr: block here.
pr: none

# Runtime parameter: lets you skip the App Configuration import (used in Step 7).
parameters:
- name: importConfig
  displayName: Import day11/config/app.dev.json into App Configuration
  type: boolean
  default: true

# Names used by every stage. denyMode drives both the what-if and the real stack, so they always match.
variables:
  serviceConnection: sc-az401-day11
  rg: rg-az401-day11-ado
  stackName: stack-az401-day11
  iacDir: day11
  denyMode: denyDelete

# Microsoft-hosted Ubuntu agent (free tier: 1 job, 60 min per run).
pool:
  vmImage: ubuntu-latest

stages:
- stage: Validate
  displayName: Validate (lint + build once)
  jobs:
  - job: Lint
    # Fail fast instead of burning free minutes if something hangs.
    timeoutInMinutes: 10
    steps:
    # Shallow fetch: only the commit being built.
    - checkout: self
      fetchDepth: 1
    # Logging command: store the Bicep module cache path (~/.bicep on Linux) in a variable for Cache@2.
    - bash: echo "##vso[task.setvariable variable=BICEP_CACHE]$HOME/.bicep"
      displayName: Locate Bicep module cache
    # Restore modules restored by earlier runs; the key changes when main.bicep changes, restoreKeys gives a fallback.
    - task: Cache@2
      displayName: Cache Bicep modules
      inputs:
        key: 'bicep | "$(Agent.OS)" | $(iacDir)/infra/main.bicep'
        restoreKeys: |
          bicep | "$(Agent.OS)"
        path: $(BICEP_CACHE)
    # Lint (error-level rules fail the job), then compile the template and parameters ONCE into the staging folder.
    - bash: |
        set -euo pipefail
        az bicep install
        az bicep version
        az bicep lint --file $(iacDir)/infra/main.bicep
        mkdir -p "$(Build.ArtifactStagingDirectory)/iac"
        az bicep build --file $(iacDir)/infra/main.bicep --outfile "$(Build.ArtifactStagingDirectory)/iac/main.json"
        az bicep build-params --file $(iacDir)/infra/main.ado.bicepparam --outfile "$(Build.ArtifactStagingDirectory)/iac/main.parameters.json"
      displayName: Bicep lint + build
    # Pipeline artifact: Preview and Deploy use exactly these compiled files (retention policy applies to it).
    - publish: $(Build.ArtifactStagingDirectory)/iac
      artifact: iac
      displayName: Publish iac artifact

- stage: Preview
  displayName: Preview (stack what-if)
  dependsOn: Validate
  jobs:
  - job: WhatIf
    timeoutInMinutes: 15
    steps:
    # No source needed here, only the compiled artifact.
    - checkout: none
    - download: current
      artifact: iac
    # Signs in with the WIF service connection. Creates a what-if RESULT resource kept for 3 h (PT3H).
    # Same actionOnUnmanage + deny mode as the real deployment, so Delete/Detach predictions are accurate.
    - task: AzureCLI@2
      displayName: az stack-whatif group create
      inputs:
        azureSubscription: $(serviceConnection)
        scriptType: bash
        scriptLocation: inlineScript
        inlineScript: |
          set -euo pipefail
          STACK_ID="$(az group show --name $(rg) --query id -o tsv)/providers/Microsoft.Resources/deploymentStacks/$(stackName)"
          az stack-whatif group create \
            --name "whatif-$(Build.BuildId)" \
            --resource-group $(rg) \
            --stack-id "$STACK_ID" \
            --template-file "$(Pipeline.Workspace)/iac/main.json" \
            --parameters "@$(Pipeline.Workspace)/iac/main.parameters.json" \
            --action-on-unmanage deleteResources \
            --deny-settings-mode $(denyMode) \
            --retention-interval PT3H \
            --no-color | tee "$(Agent.TempDirectory)/whatif.txt"
          { echo '### Stack what-if (review before approving Deploy)'; echo; sed 's/^/    /' "$(Agent.TempDirectory)/whatif.txt"; } > "$(Agent.TempDirectory)/whatif.md"
          echo "##vso[task.uploadsummary]$(Agent.TempDirectory)/whatif.md"

- stage: Deploy
  displayName: Deploy (approval, stack, config)
  dependsOn: Preview
  jobs:
  # Deployment job: records history on the environment, and the environment's approval check pauses the run here.
  - deployment: DeployInfra
    displayName: Deploy stack
    environment: az401-day11-infra
    timeoutInMinutes: 20
    strategy:
      runOnce:
        deploy:
          steps:
          # Deployment jobs don't check out source automatically; the app settings file lives in the repo.
          - checkout: self
            fetchDepth: 1
          # The iac artifact is downloaded automatically in the deploy hook to $(Pipeline.Workspace)/iac.
          # --yes skips the "stack already exists, overwrite?" prompt. deleteResources: resources removed from the template are deleted.
          # denyDelete: a deny assignment blocks deletes of managed resources by anyone outside the stack.
          - task: AzureCLI@2
            name: stack
            displayName: az stack group create
            inputs:
              azureSubscription: $(serviceConnection)
              scriptType: bash
              scriptLocation: inlineScript
              inlineScript: |
                set -euo pipefail
                az stack group create \
                  --name $(stackName) \
                  --resource-group $(rg) \
                  --template-file "$(Pipeline.Workspace)/iac/main.json" \
                  --parameters "@$(Pipeline.Workspace)/iac/main.parameters.json" \
                  --action-on-unmanage deleteResources \
                  --deny-settings-mode $(denyMode) \
                  --description "Day 11 run $(Build.BuildNumber)" \
                  --yes \
                  --query "{state:provisioningState, resources:resources[].id}" -o yaml
                ENDPOINT=$(az stack group show --name $(stackName) --resource-group $(rg) --query "outputs.appConfigEndpoint.value" -o tsv)
                echo "App Configuration endpoint: ${ENDPOINT:-<none>}"
                echo "##vso[task.setvariable variable=APPCS_ENDPOINT]$ENDPOINT"
          # Compile-time condition: the import step only exists in the run when importConfig is true.
          # Strict: true removes dev-labelled keys that are no longer in the file (configuration as code).
          - ${{ if eq(parameters.importConfig, true) }}:
            - task: AzureAppConfigurationImport@10
              displayName: Import app.dev.json (label dev)
              inputs:
                azureSubscription: $(serviceConnection)
                AppConfigurationEndpoint: $(APPCS_ENDPOINT)
                ConfigurationFile: $(Build.SourcesDirectory)/$(iacDir)/config/app.dev.json
                Separator: ':'
                Label: dev
                Strict: true
```

Key facts behind the YAML: deployment jobs don't check out automatically and download artifacts only in the `deploy` hook ([deployment jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/deployment-jobs?view=azure-devops)); `##vso[task.setvariable]` and `##vso[task.uploadsummary]` are logging commands, and the summary shows on the run's **Extensions** tab ([logging commands](https://learn.microsoft.com/en-us/azure/devops/pipelines/scripts/logging-commands?view=azure-devops)); caches are immutable and scoped per pipeline and branch ([caching](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/caching?view=azure-devops)); the Bicep module cache is `~/.bicep` on Linux ([Bicep CLI](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/bicep-cli)); the stack flags come from the CLI reference ([az stack group](https://learn.microsoft.com/en-us/cli/azure/stack/group?view=azure-cli-latest), [az stack-whatif group](https://learn.microsoft.com/en-us/cli/azure/stack-whatif/group?view=azure-cli-latest)); the import inputs come from the task reference ([AzureAppConfigurationImport@10](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/azure-app-configuration-import-v10?view=azure-pipelines)).

Commit and push:

**PowerShell**
```powershell
# Commit the four Day 11 files plus the pipeline and push the new branch.
git add day11; git commit -m "Day 11: Bicep stack pipeline (lint, what-if, approval, deploy)"; git push -u origin $env:BRANCH
```

**Ubuntu (bash)**
```bash
# Commit the four Day 11 files plus the pipeline and push the new branch.
git add day11 && git commit -m "Day 11: Bicep stack pipeline (lint, what-if, approval, deploy)" && git push -u origin "$BRANCH"
```

**Expected result:** the branch `day11-iac` appears in **Repos → Branches**. Nothing runs yet (the pipeline doesn't exist).
**Common errors:** a YAML indentation error shows only when you create the pipeline in Step 4. Paste the YAML exactly; YAML is indentation-sensitive.

#### Step 4: Environment with an approval, the pipeline, and the first run

**Goal:** Environment `az401-day11-infra` with **you** as approver; pipeline `az401-day11-iac`; first run → what-if on the run page → approve → stack deployed and app settings imported.
**Why:** *Recommend a strategy for IaC*: a human reviews the **predicted** change before it's applied. YAML environments carry approvals and checks ([approvals and checks](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops), [deployment jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/deployment-jobs?view=azure-devops)).

**PowerShell**
```powershell
# Short-lived (~1 h) Entra token for Azure DevOps. --resource 499b84ac-... is the Azure DevOps app ID, not a URL.
$adoTok = az account get-access-token --resource 499b84ac-1321-427f-aa17-267ca6975798 --query accessToken -o tsv
$h = @{ Authorization = "Bearer $adoTok" }
# Create the environment (REST "Environments - Add"); the approval is added in the portal next.
$envBody = @{ name = $env:ADO_ENV; description = "Day 11 IaC: approval before the deployment stack" } | ConvertTo-Json
Invoke-RestMethod -Method Post -Uri "https://dev.azure.com/$env:ORG/$env:PROJ/_apis/distributedtask/environments?api-version=7.1" -Headers $h -ContentType "application/json" -Body $envBody | Select-Object id, name
```

**Ubuntu (bash)**
```bash
# Short-lived (~1 h) Entra token for Azure DevOps. --resource 499b84ac-... is the Azure DevOps app ID, not a URL.
ADO_TOK=$(az account get-access-token --resource 499b84ac-1321-427f-aa17-267ca6975798 --query accessToken -o tsv)
# Create the environment (REST "Environments - Add"); the approval is added in the portal next.
curl -s -X POST -H "Authorization: Bearer $ADO_TOK" -H "Content-Type: application/json" \
  -d "{\"name\":\"$ADO_ENV\",\"description\":\"Day 11 IaC: approval before the deployment stack\"}" \
  "https://dev.azure.com/$ORG/$PROJ/_apis/distributedtask/environments?api-version=7.1" | jq '{id, name}'
```

**Portal path (approval):** **Pipelines → Environments → az401-day11-infra → ⋯ (More actions) → Approvals and checks → + → Approvals → Approvers: you → (optional) Instructions: "Read the what-if on the Extensions tab first" → Create** ([approvals and checks](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops)). Sources: [Environments - Add](https://learn.microsoft.com/en-us/rest/api/azure/devops/distributedtask/environments/add?view=azure-devops-rest-7.1), [Entra tokens](https://learn.microsoft.com/en-us/azure/devops/cli/entra-tokens?view=azure-devops).

Now create the pipeline and run it:

**PowerShell**
```powershell
# Create the pipeline from the YAML on the lab branch without running it yet.
az pipelines create --name $env:PIPE --repository az401-lab --repository-type tfsgit --branch $env:BRANCH --yml-path day11/azure-pipelines.yml --skip-first-run true --query "{id:id, name:name}" -o table
# Queue run 1 (importConfig defaults to true) and open it in the browser.
$runId = az pipelines run --name $env:PIPE --branch $env:BRANCH --query id -o tsv; $runId
az pipelines runs show --id $runId --open -o none
```

**Ubuntu (bash)**
```bash
# Create the pipeline from the YAML on the lab branch without running it yet.
az pipelines create --name "$PIPE" --repository az401-lab --repository-type tfsgit --branch "$BRANCH" --yml-path day11/azure-pipelines.yml --skip-first-run true --query "{id:id, name:name}" -o table
# Queue run 1 (importConfig defaults to true) and open it in the browser.
RUN_ID=$(az pipelines run --name "$PIPE" --branch "$BRANCH" --query id -o tsv); echo "$RUN_ID"
az pipelines runs show --id "$RUN_ID" --open -o none
```

In the browser:
1. **Validate** succeeds. The **Cache Bicep modules** step logs a cache miss on this first run; the **Post-job: Cache Bicep modules** step saves it ([caching](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/caching?view=azure-devops)).
2. **Preview** may show *"This pipeline needs permission to access a resource"* for `sc-az401-day11`: select **View → Permit**. Open the run's **Extensions** tab: the stack what-if lists the storage account and the App Configuration store as **Create** (`+`) ([logging commands](https://learn.microsoft.com/en-us/azure/devops/pipelines/scripts/logging-commands?view=azure-devops), [stack what-if](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deployment-stacks-what-if)).
3. **Deploy** shows *Waiting for approval* (and may ask permission for the environment: **Permit**). Select **Review → Approve**.
4. The deploy job prints `state: succeeded`, two resource IDs, the App Configuration endpoint, and the import step adds three key-values.

Then check from your shell. Your Owner role is control plane only, so give yourself **App Configuration Data Reader** to read the keys (the store has local/key auth disabled) ([App Configuration Bicep reference](https://learn.microsoft.com/en-us/azure/templates/microsoft.appconfiguration/configurationstores), [export task roles](https://learn.microsoft.com/en-us/azure/azure-app-configuration/azure-pipeline-export-task)):

**PowerShell**
```powershell
# The stack: state, deny mode, unmanage behaviour, and the managed resource IDs.
az stack group show --name $env:STACK --resource-group $env:RG_ADO --query "{state:provisioningState, deny:denySettings.mode, unmanage:actionOnUnmanage, resources:resources[].id}" -o yaml
# Store names for later steps (read from the stack outputs).
$env:STG = az stack group show --name $env:STACK --resource-group $env:RG_ADO --query "outputs.storageAccountName.value" -o tsv
$env:APPCS_ENDPOINT = az stack group show --name $env:STACK --resource-group $env:RG_ADO --query "outputs.appConfigEndpoint.value" -o tsv
# Data-plane read access for you on the Lab A group (role propagation can take a few minutes).
az role assignment create --assignee (az ad signed-in-user show --query id -o tsv) --role "App Configuration Data Reader" --scope (az group show --name $env:RG_ADO --query id -o tsv) -o none
# The imported keys with label dev, read with your Entra identity (--auth-mode login).
az appconfig kv list --endpoint $env:APPCS_ENDPOINT --auth-mode login --label dev --fields key value label -o table
```

**Ubuntu (bash)**
```bash
# The stack: state, deny mode, unmanage behaviour, and the managed resource IDs.
az stack group show --name "$STACK" --resource-group "$RG_ADO" --query "{state:provisioningState, deny:denySettings.mode, unmanage:actionOnUnmanage, resources:resources[].id}" -o yaml
# Store names for later steps (read from the stack outputs).
export STG=$(az stack group show --name "$STACK" --resource-group "$RG_ADO" --query "outputs.storageAccountName.value" -o tsv)
export APPCS_ENDPOINT=$(az stack group show --name "$STACK" --resource-group "$RG_ADO" --query "outputs.appConfigEndpoint.value" -o tsv)
# Data-plane read access for you on the Lab A group (role propagation can take a few minutes).
az role assignment create --assignee "$(az ad signed-in-user show --query id -o tsv)" --role "App Configuration Data Reader" --scope "$(az group show --name "$RG_ADO" --query id -o tsv)" -o none
# The imported keys with label dev, read with your Entra identity (--auth-mode login).
az appconfig kv list --endpoint "$APPCS_ENDPOINT" --auth-mode login --label dev --fields key value label -o table
```

**Expected result:** `state: succeeded`, `deny: denyDelete`, `unmanage` showing delete for resources, two resource IDs (`Microsoft.Storage/storageAccounts/az401ado…` and `Microsoft.AppConfiguration/configurationStores/appcs-az401ado-…`); keys `App:Title`, `App:Theme`, `Features:Retries` with label `dev` ([az stack group](https://learn.microsoft.com/en-us/cli/azure/stack/group?view=azure-cli-latest), [az appconfig kv](https://learn.microsoft.com/en-us/cli/azure/appconfig/kv?view=azure-cli-latest)).
**Portal path:** **Resource groups → rg-az401-day11-ado → Settings → Deployment stacks → stack-az401-day11** (managed resources, deny settings) ([stacks](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deployment-stacks)).
**Common errors:**
- `'stack-whatif' is misspelled or not recognized` in the Preview log: the hosted agent's Azure CLI is older than yours. Replace the `az stack-whatif group create …` block with `az deployment group what-if --resource-group $(rg) --template-file … --parameters @…` (standard what-if: no Delete/Detach predictions) ([what-if](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deploy-what-if)).
- `retention interval` validation error: use `PT1H`–`PT3H` as in the article (or the `P1D` format from the CLI help if the service rejects hours) ([stack what-if](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deployment-stacks-what-if), [az stack-whatif group](https://learn.microsoft.com/en-us/cli/azure/stack-whatif/group?view=azure-cli-latest)).
- `AuthorizationFailed … deploymentStacks/manageDenySetting/action`: the service connection lacks **Azure Deployment Stack Owner** (Step 1) ([stacks](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deployment-stacks)).
- Import step `403`: the **App Configuration Data Owner** role hasn't propagated yet. Wait a few minutes and **Rerun failed jobs**.
- `Forbidden` on `az appconfig kv list`: your Data Reader assignment is still propagating; retry after a few minutes.

#### Step 5: A lint failure (and a cache hit) to feed the health reports

**Goal:** Push a hard-coded location so **Validate** fails on `no-hardcoded-location`, then revert it so the next run passes and restores the Bicep module cache.
**Why:** *Monitor pipeline health, including failure rate*: you need failed runs to see a pass-rate trend and the **top failing tasks**. It also proves the linter is a real gate ([linter](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/linter), [pipeline reports](https://learn.microsoft.com/en-us/azure/devops/pipelines/reports/pipelinereport?view=azure-devops)).

In `day11/infra/main.bicep`, change **only** the App Configuration store's `location: location` line to `location: 'centralindia'`, save, then:

**PowerShell**
```powershell
# Push the bad change: the CI trigger (path day11) starts a run automatically.
git commit -am "Day 11: hard-coded location (should fail lint)"; git push
# Wait ~1 minute, then list the latest runs: expect the newest to be failed.
az pipelines runs list --pipeline-ids (az pipelines show --name $env:PIPE --query id -o tsv) --top 3 --query "[].{id:id, result:result, status:status, reason:reason}" -o table
```

**Ubuntu (bash)**
```bash
# Push the bad change: the CI trigger (path day11) starts a run automatically.
git commit -am "Day 11: hard-coded location (should fail lint)" && git push
# Wait ~1 minute, then list the latest runs: expect the newest to be failed.
az pipelines runs list --pipeline-ids "$(az pipelines show --name "$PIPE" --query id -o tsv)" --top 3 --query "[].{id:id, result:result, status:status, reason:reason}" -o table
```

**Expected result:** the newest run is `failed` in **Validate → Bicep lint + build** with an `Error` from rule `no-hardcoded-location` (set to `error` in `bicepconfig.json`) ([linter](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/linter)). The **Cache Bicep modules** step reports a cache hit this time ([caching](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/caching?view=azure-devops)).

Now revert it:

**PowerShell**
```powershell
# Undo the bad commit with a new commit (history stays honest) and push: this run should pass Validate.
git revert --no-edit HEAD; git push
```

**Ubuntu (bash)**
```bash
# Undo the bad commit with a new commit (history stays honest) and push: this run should pass Validate.
git revert --no-edit HEAD && git push
```

**Expected result:** Validate and Preview pass; the what-if shows **no changes** (`=` NoChange) because nothing differs. At the approval you can **Reject** (the run ends as failed, more data for the report) or **Approve** (no-op) ([approvals and checks](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops)).
**Common errors:** no run starts after the push: the trigger only fires for changes under `day11` on `day11-iac` ([Azure Repos triggers](https://learn.microsoft.com/en-us/azure/devops/pipelines/repos/azure-repos-git?view=azure-devops)).

#### Step 6: Deny settings block a delete; what-if finds drift

**Goal:** See `denyDelete` stop a delete by **you** (Owner), make an out-of-band tag change, and catch it as drift with stack what-if.
**Why:** *Implement a configuration management strategy for application infrastructure*: the template is the source of truth, deny settings protect it, and what-if with the same inputs reports what changed outside the stack ([stacks](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deployment-stacks), [stack what-if](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deployment-stacks-what-if)).

> This step deliberately runs a delete **that should be blocked** on the lab storage account. It's an empty lab resource; if the delete somehow succeeds, just re-run the pipeline and the stack recreates it.

**PowerShell**
```powershell
# Run from the Lab A repo folder (relative paths below).
Set-Location "$env:WORK/ado"
# Try to delete a stack-managed resource as yourself: the deny assignment should refuse it.
az storage account delete --name $env:STG --resource-group $env:RG_ADO --yes
# Out-of-band change (writes are allowed by denyDelete): --tags replaces the tag set, so keep the three template tags and add owner=portal.
az storage account update --name $env:STG --resource-group $env:RG_ADO --tags project=az401 day=11 env=dev owner=portal --query tags -o json
# Compile the same template + parameters the pipeline uses into a temp folder.
New-Item -ItemType Directory -Force -Path "$env:WORK/out" | Out-Null
az bicep build --file day11/infra/main.bicep --outfile "$env:WORK/out/main.json"
az bicep build-params --file day11/infra/main.ado.bicepparam --outfile "$env:WORK/out/main.parameters.json"
# Stack what-if with the SAME actionOnUnmanage and deny mode as the stack: remaining differences = drift.
$stackId = az stack group show --name $env:STACK --resource-group $env:RG_ADO --query id -o tsv
az stack-whatif group create --name whatif-drift --resource-group $env:RG_ADO --stack-id $stackId `
  --template-file "$env:WORK/out/main.json" --parameters "@$env:WORK/out/main.parameters.json" `
  --action-on-unmanage deleteResources --deny-settings-mode denyDelete --retention-interval PT3H
```

**Ubuntu (bash)**
```bash
# Run from the Lab A repo folder (relative paths below).
cd "$WORK/ado"
# Try to delete a stack-managed resource as yourself: the deny assignment should refuse it.
az storage account delete --name "$STG" --resource-group "$RG_ADO" --yes
# Out-of-band change (writes are allowed by denyDelete): --tags replaces the tag set, so keep the three template tags and add owner=portal.
az storage account update --name "$STG" --resource-group "$RG_ADO" --tags project=az401 day=11 env=dev owner=portal --query tags -o json
# Compile the same template + parameters the pipeline uses into a temp folder.
mkdir -p "$WORK/out"
az bicep build --file day11/infra/main.bicep --outfile "$WORK/out/main.json"
az bicep build-params --file day11/infra/main.ado.bicepparam --outfile "$WORK/out/main.parameters.json"
# Stack what-if with the SAME actionOnUnmanage and deny mode as the stack: remaining differences = drift.
STACK_ID=$(az stack group show --name "$STACK" --resource-group "$RG_ADO" --query id -o tsv)
az stack-whatif group create --name whatif-drift --resource-group "$RG_ADO" --stack-id "$STACK_ID" \
  --template-file "$WORK/out/main.json" --parameters "@$WORK/out/main.parameters.json" \
  --action-on-unmanage deleteResources --deny-settings-mode denyDelete --retention-interval PT3H
```

**Expected result:**
- The delete fails with an authorization error that mentions a **deny assignment** created by the deployment stack.
- The tag update succeeds and shows four tags.
- The what-if lists the storage account as **Modify** (`~`) with `- tags.owner: "portal"`: re-applying the stack would remove it ([stack what-if](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deployment-stacks-what-if)). The App Configuration store shows `=` (NoChange).

Restore the intended state by running the pipeline again and approving:

**PowerShell**
```powershell
# Re-apply the stack (importConfig true): the drifted tag is removed.
$runId = az pipelines run --name $env:PIPE --branch $env:BRANCH --query id -o tsv; az pipelines runs show --id $runId --open -o none
```

**Ubuntu (bash)**
```bash
# Re-apply the stack (importConfig true): the drifted tag is removed.
RUN_ID=$(az pipelines run --name "$PIPE" --branch "$BRANCH" --query id -o tsv); az pipelines runs show --id "$RUN_ID" --open -o none
```

**Expected result:** the Preview summary shows the same `- tags.owner` line; after approval, `az storage account show --name <STG> --resource-group rg-az401-day11-ado --query tags` (both shells, with your variable) returns only `project`, `day`, `env`.
**Common errors:**
- The what-if shows many property differences (noise): the stack has no baseline yet. Baselines are recorded on deploys on or after 13 Aug 2026, which is true for a stack created today; review anyway ([stack what-if](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deployment-stacks-what-if)).
- `--parameters` file not found in PowerShell: keep the `@` inside the quotes as shown.

#### Step 7: Remove a resource from the template; `actionOnUnmanage` deletes it

**Goal:** Set `deployAppConfig = false`, preview a **Delete** for the App Configuration store, approve, and see it removed.
**Why:** *Recommend a strategy for IaC*: deletions belong in the template workflow (deployment stacks), not in complete mode or manual clean-up ([deployment modes](https://learn.microsoft.com/en-us/azure/azure-resource-manager/templates/deployment-modes), [stacks](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deployment-stacks)).

Change `param deployAppConfig = true` to `false` in `day11/infra/main.ado.bicepparam`, save, then:

**PowerShell**
```powershell
# [skip ci] stops the automatic run (it would try to import into a store that's going away).
git commit -am "Day 11: remove App Configuration from the stack [skip ci]"; git push
# Queue the run manually WITHOUT the import step (runtime parameter importConfig=false).
$runId = az pipelines run --name $env:PIPE --branch $env:BRANCH --parameters importConfig=false --query id -o tsv; az pipelines runs show --id $runId --open -o none
```

**Ubuntu (bash)**
```bash
# [skip ci] stops the automatic run (it would try to import into a store that's going away).
git commit -am "Day 11: remove App Configuration from the stack [skip ci]" && git push
# Queue the run manually WITHOUT the import step (runtime parameter importConfig=false).
RUN_ID=$(az pipelines run --name "$PIPE" --branch "$BRANCH" --parameters importConfig=false --query id -o tsv); az pipelines runs show --id "$RUN_ID" --open -o none
```

**Expected result:** the Preview summary shows the configuration store as **Delete** (`-`), because the stack uses `deleteResources`. After you approve, the Deploy log lists only the storage account, and `az appconfig list --resource-group rg-az401-day11-ado -o table` (both shells) returns nothing. Free stores aren't soft-deleted, so nothing lingers ([stack what-if](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deployment-stacks-what-if), [soft delete](https://learn.microsoft.com/en-us/azure/azure-app-configuration/concept-soft-delete), [skip CI](https://learn.microsoft.com/en-us/azure/devops/pipelines/repos/azure-repos-git?view=azure-devops)).
**Common errors:** the store shows **Detach** instead of Delete: the stack was created with `detachAll`; check `denyMode`/`--action-on-unmanage` in the YAML.

#### Step 8: Retention: read and adjust project settings, then protect one run with a lease

**Goal:** Record the project's current retention values, set artifact retention to 14 days and recent runs per protected branch to 5, then add a **30-day retention lease** to your last successful run.
**Why:** *Design and implement a retention strategy for pipeline artifacts and dependencies*. Retention is **project-level only** for YAML pipelines; leases keep specific runs (for example the run that deployed production) longer ([retention](https://learn.microsoft.com/en-us/azure/devops/pipelines/policies/retention?view=azure-devops), [Leases - Add](https://learn.microsoft.com/en-us/rest/api/azure/devops/build/leases/add?view=azure-devops-rest-7.1)).

> **Project-wide change.** These settings apply to **every** pipeline in `az401-lab`. The step saves the current values to a file, and the cleanup puts them back.

**Portal path:** **Project settings → Pipelines → Settings** (retention fields) ([retention](https://learn.microsoft.com/en-us/azure/devops/pipelines/policies/retention?view=azure-devops)).

**PowerShell**
```powershell
# Fresh Entra token for Azure DevOps (valid ~1 h).
$adoTok = az account get-access-token --resource 499b84ac-1321-427f-aa17-267ca6975798 --query accessToken -o tsv; $h = @{ Authorization = "Bearer $adoTok" }
$base = "https://dev.azure.com/$env:ORG/$env:PROJ/_apis/build"
# Read current retention (each setting has min / max / value) and save it for the cleanup.
$ret = Invoke-RestMethod -Uri "$base/retention?api-version=7.1" -Headers $h; $ret | ConvertTo-Json -Depth 5 | Set-Content "$env:WORK/retention-before.json"; $ret | ConvertTo-Json -Depth 5
# Update two settings (body uses the *Retention update names; all fields optional).
$patch = @{ artifactsRetention = @{ value = 14 }; retainRunsPerProtectedBranch = @{ value = 5 } } | ConvertTo-Json -Depth 3
Invoke-RestMethod -Method Patch -Uri "$base/retention?api-version=7.1" -Headers $h -ContentType "application/json" -Body $patch | ConvertTo-Json -Depth 5
# Pipeline ID and the latest succeeded run of the Day 11 pipeline.
$pipeId = [int](az pipelines show --name $env:PIPE --query id -o tsv)
$okRun = [int](az pipelines runs list --pipeline-ids $pipeId --result succeeded --top 1 --query "[0].id" -o tsv)
# Retention lease: keep that run 30 days regardless of policy (body is an ARRAY of leases).
$lease = ConvertTo-Json -InputObject @(@{ daysValid = 30; definitionId = $pipeId; runId = $okRun; ownerId = "User:day11-lab"; protectPipeline = $false }) -Depth 3
Invoke-RestMethod -Method Post -Uri "$base/retention/leases?api-version=7.1" -Headers $h -ContentType "application/json" -Body $lease | ConvertTo-Json -Depth 4
# List leases on that run (lease IDs are needed in the cleanup).
(Invoke-RestMethod -Uri "$base/builds/$okRun/leases?api-version=7.1" -Headers $h).value | Select-Object leaseId, ownerId, validUntil
```

**Ubuntu (bash)**
```bash
# Fresh Entra token for Azure DevOps (valid ~1 h).
ADO_TOK=$(az account get-access-token --resource 499b84ac-1321-427f-aa17-267ca6975798 --query accessToken -o tsv)
BASE="https://dev.azure.com/$ORG/$PROJ/_apis/build"
# Read current retention (each setting has min / max / value) and save it for the cleanup.
curl -s -H "Authorization: Bearer $ADO_TOK" "$BASE/retention?api-version=7.1" | tee "$WORK/retention-before.json" | jq .
# Update two settings (body uses the *Retention update names; all fields optional).
curl -s -X PATCH -H "Authorization: Bearer $ADO_TOK" -H "Content-Type: application/json" \
  -d '{"artifactsRetention":{"value":14},"retainRunsPerProtectedBranch":{"value":5}}' \
  "$BASE/retention?api-version=7.1" | jq .
# Pipeline ID and the latest succeeded run of the Day 11 pipeline.
PIPE_ID=$(az pipelines show --name "$PIPE" --query id -o tsv)
OK_RUN=$(az pipelines runs list --pipeline-ids "$PIPE_ID" --result succeeded --top 1 --query "[0].id" -o tsv)
# Retention lease: keep that run 30 days regardless of policy (body is an ARRAY of leases).
curl -s -X POST -H "Authorization: Bearer $ADO_TOK" -H "Content-Type: application/json" \
  -d "[{\"daysValid\":30,\"definitionId\":$PIPE_ID,\"runId\":$OK_RUN,\"ownerId\":\"User:day11-lab\",\"protectPipeline\":false}]" \
  "$BASE/retention/leases?api-version=7.1" | jq .
# List leases on that run (lease IDs are needed in the cleanup).
curl -s -H "Authorization: Bearer $ADO_TOK" "$BASE/builds/$OK_RUN/leases?api-version=7.1" | jq '.value[] | {leaseId, ownerId, validUntil}'
```

**Expected result:** the GET returns `purgeArtifacts`, `purgePullRequestRuns`, `purgeRuns` and `retainRunsPerProtectedBranch`, each with `min`, `max` and `value`; the PATCH response shows artifacts `14` and runs-per-branch `5`; the lease list shows one lease owned by `User:day11-lab`, valid for 30 days. The run page now shows it as **retained** ([Retention - Get](https://learn.microsoft.com/en-us/rest/api/azure/devops/build/retention/get?view=azure-devops-rest-7.1), [Retention - Update](https://learn.microsoft.com/en-us/rest/api/azure/devops/build/retention/update?view=azure-devops-rest-7.1), [Builds - Get Retention Leases For Build](https://learn.microsoft.com/en-us/rest/api/azure/devops/build/builds/get-retention-leases-for-build?view=azure-devops-rest-7.1)).
**Exam notes from the doc:** artifacts can't outlive their run; the "recent runs" rule keeps only **succeeded and partially succeeded** runs; policies run **once a day**; a run with a lease (or marked *retain indefinitely*) isn't deleted; packages aren't covered (use feed retention) ([retention](https://learn.microsoft.com/en-us/azure/devops/pipelines/policies/retention?view=azure-devops)).
**Common errors:** `400` on PATCH: a value is outside that setting's `min`/`max`, or artifacts exceed runs. Pick values inside the ranges the GET returned. `401`: the token expired; get a new one.

#### Step 9: Pipeline analytics, OData health queries, and flaky-test settings

**Goal:** Read the **pass rate** and **duration** reports, query the same data with OData, and switch on flaky test management.
**Why:** *Monitor pipeline health, including failure rate, duration, and flaky tests* ([pipeline reports](https://learn.microsoft.com/en-us/azure/devops/pipelines/reports/pipelinereport?view=azure-devops), [flaky tests](https://learn.microsoft.com/en-us/azure/devops/pipelines/test/flaky-test-management?view=azure-devops)).

**Portal path (reports):** **Pipelines → az401-day11-iac → Analytics** tab → **Pipeline pass rate** (summary, failure trend by stage, **top failing tasks** → expect *Bicep lint + build* from Step 5) and **Pipeline duration** (top tasks by duration). Default range 14 days; filter by branch `day11-iac` ([pipeline reports](https://learn.microsoft.com/en-us/azure/devops/pipelines/reports/pipelinereport?view=azure-devops)).

**PowerShell**
```powershell
# Fresh token; OData endpoint for pipeline runs (Analytics v3.0-preview).
$adoTok = az account get-access-token --resource 499b84ac-1321-427f-aa17-267ca6975798 --query accessToken -o tsv; $h = @{ Authorization = "Bearer $adoTok" }
$odata = "https://analytics.dev.azure.com/$env:ORG/$env:PROJ/_odata/v3.0-preview/PipelineRuns"
# 1) Outcome counts since 1 Dec 2026 (pass rate = Succeeded / Total). Single quotes keep $apply/$count literal.
$apply1 = "filter(Pipeline/PipelineName eq '$env:PIPE' and CompletedDate ge 2026-12-01Z)/aggregate(`$count as TotalCount, SucceededCount with sum as Succeeded, FailedCount with sum as Failed, PartiallySucceededCount with sum as Partial, CanceledCount with sum as Canceled)"
(Invoke-RestMethod -Uri ('{0}?$apply={1}' -f $odata, [uri]::EscapeDataString($apply1)) -Headers $h).value
# 2) Duration percentiles (seconds) of successful runs: p50 / p80 / p95.
$apply2 = "filter(Pipeline/PipelineName eq '$env:PIPE' and CompletedDate ge 2026-12-01Z and (SucceededCount eq 1 or PartiallySucceededCount eq 1))/compute(percentile_cont(TotalDurationSeconds, 0.5) as P50, percentile_cont(TotalDurationSeconds, 0.8) as P80, percentile_cont(TotalDurationSeconds, 0.95) as P95)/groupby((P50, P80, P95))"
(Invoke-RestMethod -Uri ('{0}?$apply={1}' -f $odata, [uri]::EscapeDataString($apply2)) -Headers $h).value
```

**Ubuntu (bash)**
```bash
# Fresh token; OData endpoint for pipeline runs (Analytics v3.0-preview).
ADO_TOK=$(az account get-access-token --resource 499b84ac-1321-427f-aa17-267ca6975798 --query accessToken -o tsv)
ODATA="https://analytics.dev.azure.com/$ORG/$PROJ/_odata/v3.0-preview/PipelineRuns"
# 1) Outcome counts since 1 Dec 2026 (pass rate = Succeeded / Total). \$ keeps $apply/$count literal; -G + --data-urlencode encodes it.
curl -sG "$ODATA" -H "Authorization: Bearer $ADO_TOK" \
  --data-urlencode "\$apply=filter(Pipeline/PipelineName eq '$PIPE' and CompletedDate ge 2026-12-01Z)/aggregate(\$count as TotalCount, SucceededCount with sum as Succeeded, FailedCount with sum as Failed, PartiallySucceededCount with sum as Partial, CanceledCount with sum as Canceled)" \
  | jq '.value'
# 2) Duration percentiles (seconds) of successful runs: p50 / p80 / p95.
curl -sG "$ODATA" -H "Authorization: Bearer $ADO_TOK" \
  --data-urlencode "\$apply=filter(Pipeline/PipelineName eq '$PIPE' and CompletedDate ge 2026-12-01Z and (SucceededCount eq 1 or PartiallySucceededCount eq 1))/compute(percentile_cont(TotalDurationSeconds, 0.5) as P50, percentile_cont(TotalDurationSeconds, 0.8) as P80, percentile_cont(TotalDurationSeconds, 0.95) as P95)/groupby((P50, P80, P95))" \
  | jq '.value'
```

**Expected result:** query 1 returns one object such as `TotalCount: 5, Succeeded: 3, Failed: 2` (your numbers depend on approvals/rejections); query 2 returns `P50`, `P80`, `P95` in seconds. Analytics can lag a few minutes behind the run list ([outcome sample](https://learn.microsoft.com/en-us/azure/devops/report/powerbi/sample-pipelines-outcome-summary?view=azure-devops), [duration sample](https://learn.microsoft.com/en-us/azure/devops/report/powerbi/sample-pipelines-duration?view=azure-devops)).

**Portal path (flaky tests):** **Project settings → Pipelines → Test management → On**. Leave **Flaky test options** on the default (flaky tests included in the test summary, used for troubleshooting), and note the alternative: exclude flaky tests from the summary so a flaky failure doesn't fail the pipeline (works with the VSTest and Publish Test Results tasks). System detection marks a test flaky when it fails and then passes on a rerun in the same pipeline run (VSTest rerun or **Rerun failed jobs**); custom detection uses the Result Meta Data API. Switching detection systems erases flakiness history ([flaky tests](https://learn.microsoft.com/en-us/azure/devops/pipelines/test/flaky-test-management?view=azure-devops)). Day 7's test pipeline is where flaky flags would appear (Tests tab → **Flaky** tag).
**Common errors:** empty `value`: Analytics hasn't caught up, or the date filter excludes your runs. PowerShell expanding `$apply`: keep the `'{0}?$apply={1}'` format string in **single** quotes as written.

#### Verify Lab A

**PowerShell**
```powershell
# Stack: succeeded, denyDelete, and only the storage account left after Step 7.
az stack group show --name $env:STACK --resource-group $env:RG_ADO --query "{state:provisioningState, deny:denySettings.mode, resources:resources[].id}" -o yaml
# What-if results kept in the group (expire automatically after the retention interval).
az stack-whatif group list --resource-group $env:RG_ADO --query "[].name" -o tsv
# Pipeline runs: a mix of succeeded and failed results.
az pipelines runs list --pipeline-ids (az pipelines show --name $env:PIPE --query id -o tsv) --query "[].{id:id, result:result, reason:reason}" -o table
```

**Ubuntu (bash)**
```bash
# Stack: succeeded, denyDelete, and only the storage account left after Step 7.
az stack group show --name "$STACK" --resource-group "$RG_ADO" --query "{state:provisioningState, deny:denySettings.mode, resources:resources[].id}" -o yaml
# What-if results kept in the group (expire automatically after the retention interval).
az stack-whatif group list --resource-group "$RG_ADO" --query "[].name" -o tsv
# Pipeline runs: a mix of succeeded and failed results.
az pipelines runs list --pipeline-ids "$(az pipelines show --name "$PIPE" --query id -o tsv)" --query "[].{id:id, result:result, reason:reason}" -o table
```

**Expected result:** one managed resource (the storage account), `denyDelete`; what-if results named `whatif-<buildId>` and `whatif-drift`; several runs with both `succeeded` and `failed` ([az stack-whatif group](https://learn.microsoft.com/en-us/cli/azure/stack-whatif/group?view=azure-cli-latest), [az pipelines runs](https://learn.microsoft.com/en-us/cli/azure/pipelines/runs?view=azure-cli-latest)).

---

### Lab B: GitHub Actions: OIDC → stack what-if → required reviewer → deployment stack, then retention, cache and metrics (50 min, ≈ ₹0)

**Lab-specific prerequisites:** the verify block passed in this shell. Lab A Step 2 files exist in `~/az401-day11/ado/day11/` (if you skipped Lab A, create `bicepconfig.json` and `infra/main.bicep` from Lab A Step 2 directly in the GitHub repo folder). Lab A **Step 7 is done** (or Lab A was skipped), so no Free App Configuration store is left in the subscription before Lab B Step 5.

This lab uses the **other** stack settings on purpose: `--action-on-unmanage detachAll` and `--deny-settings-mode none`, so the workflow identity only needs **Contributor** on its resource group, and removed resources are **detached**, not deleted ([stacks](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deployment-stacks)).

```mermaid
flowchart LR
    P["push to day11-iac<br/>(paths day11/**)"]:::trig --> L["lint job<br/>actions/cache ~/.bicep<br/>az bicep lint · build"]:::build
    L --> ART[("artifact iac<br/>retention-days 3")]:::art
    ART --> W["whatif job · env day11-preview<br/>azure/login@v3 OIDC<br/>az stack-whatif group create"]:::prev
    W --> SUM["job summary<br/>+ create ~ modify ↷ detach"]:::sum
    SUM --> G{"env day11-infra<br/>required reviewer"}:::gate
    G -- approve --> D["deploy job<br/>az stack group create<br/>detachAll · deny none"]:::ok
    G -- reject --> X["run ends, nothing changed"]:::bad
    classDef trig fill:#636e72,stroke:#2d3436,color:#ffffff
    classDef build fill:#24292f,stroke:#fdcb6e,color:#ffffff
    classDef art fill:#fdcb6e,stroke:#b38a1e,color:#2d3436
    classDef prev fill:#0984e3,stroke:#074f8a,color:#ffffff
    classDef sum fill:#6c5ce7,stroke:#3d2f9e,color:#ffffff
    classDef gate fill:#e84393,stroke:#8e1f58,color:#ffffff
    classDef ok fill:#00b894,stroke:#006b56,color:#ffffff
    classDef bad fill:#d63031,stroke:#7a1414,color:#ffffff
```

#### Step 1: Resource group, user-assigned identity, Contributor, two federated credentials

**Goal:** `rg-az401-day11-gh`, identity `id-az401-d11-gh` with **Contributor on that group only**, and federated credentials for `…:environment:day11-preview` and `…:environment:day11-infra` in your repo's immutable subject format.
**Why:** secretless deployment identity for the IaC pipeline (*OIDC/WIF, not secrets*). Jobs that use an environment send `sub = <prefix>:environment:<name>` ([UAMI federated credential](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation-create-trust-user-assigned-managed-identity), [GitHub OIDC reference](https://docs.github.com/en/actions/reference/security/oidc)).

**PowerShell**
```powershell
# Lab B resource group (empty; the stack fills it).
az group create --name $env:RG_GH --location $env:LOC --tags project=az401 day=11 -o none
# User-assigned managed identity the workflow signs in as (no secret).
az identity create --name $env:UAMI --resource-group $env:RG_GH -o none
# Client ID (GitHub variable) and principal ID (gets the role).
$env:AZURE_CLIENT_ID = az identity show --name $env:UAMI --resource-group $env:RG_GH --query clientId -o tsv
$principalId = az identity show --name $env:UAMI --resource-group $env:RG_GH --query principalId -o tsv
# Contributor on rg-az401-day11-gh only: enough for a stack with deny mode none.
az role assignment create --assignee-object-id $principalId --assignee-principal-type ServicePrincipal --role Contributor --scope (az group show --name $env:RG_GH --query id -o tsv) --query "{role:roleDefinitionName, scope:scope}" -o table
# Your repo's OIDC subject prefix (immutable owner/repo IDs), read from GitHub.
$prefix = gh api "repos/$env:GH_REPO/actions/oidc/customization/sub" --jq .sub_claim_prefix; $prefix
# One federated credential per GitHub environment.
foreach ($e in "day11-preview", "day11-infra") { az identity federated-credential create --name "gh-$e" --identity-name $env:UAMI --resource-group $env:RG_GH --issuer https://token.actions.githubusercontent.com --subject "${prefix}:environment:$e" --audiences api://AzureADTokenExchange -o none }
# Check both subjects.
az identity federated-credential list --identity-name $env:UAMI --resource-group $env:RG_GH --query "[].{name:name, subject:subject}" -o table
```

**Ubuntu (bash)**
```bash
# Lab B resource group (empty; the stack fills it).
az group create --name "$RG_GH" --location "$LOC" --tags project=az401 day=11 -o none
# User-assigned managed identity the workflow signs in as (no secret).
az identity create --name "$UAMI" --resource-group "$RG_GH" -o none
# Client ID (GitHub variable) and principal ID (gets the role).
export AZURE_CLIENT_ID=$(az identity show --name "$UAMI" --resource-group "$RG_GH" --query clientId -o tsv)
PRINCIPAL_ID=$(az identity show --name "$UAMI" --resource-group "$RG_GH" --query principalId -o tsv)
# Contributor on rg-az401-day11-gh only: enough for a stack with deny mode none.
az role assignment create --assignee-object-id "$PRINCIPAL_ID" --assignee-principal-type ServicePrincipal --role Contributor --scope "$(az group show --name "$RG_GH" --query id -o tsv)" --query "{role:roleDefinitionName, scope:scope}" -o table
# Your repo's OIDC subject prefix (immutable owner/repo IDs), read from GitHub.
PREFIX=$(gh api "repos/$GH_REPO/actions/oidc/customization/sub" --jq .sub_claim_prefix); echo "$PREFIX"
# One federated credential per GitHub environment.
for e in day11-preview day11-infra; do az identity federated-credential create --name "gh-$e" --identity-name "$UAMI" --resource-group "$RG_GH" --issuer https://token.actions.githubusercontent.com --subject "$PREFIX:environment:$e" --audiences api://AzureADTokenExchange -o none; done
# Check both subjects.
az identity federated-credential list --identity-name "$UAMI" --resource-group "$RG_GH" --query "[].{name:name, subject:subject}" -o table
```

**Expected result:** a Contributor assignment scoped to `/subscriptions/…/resourceGroups/rg-az401-day11-gh`; prefix `repo:vijayraavi@11045643/az401-lab-app@1473385359` (read from your repo's OIDC settings on 4 Dec 2026); subjects ending `:environment:day11-preview` and `:environment:day11-infra` ([REST: OIDC](https://docs.github.com/en/rest/actions/oidc), [az identity federated-credential](https://learn.microsoft.com/en-us/cli/azure/identity/federated-credential?view=azure-cli-latest)).
**Portal path:** **Managed Identities → id-az401-d11-gh → Settings → Federated credentials**.
**Common errors:** empty `sub_claim_prefix`: build it as `repo:vijayraavi@<owner id>/az401-lab-app@<repo id>` from `gh api repos/vijayraavi/az401-lab-app --jq '.owner.id, .id'` (works in both shells) ([GitHub OIDC reference](https://docs.github.com/en/actions/reference/security/oidc)).

#### Step 2: Environments (preview open, infra with you as required reviewer) and repository variables

**Goal:** `day11-preview` (no reviewer) and `day11-infra` (required reviewer = you), both limited to branch `day11-iac`; variables `AZURE_CLIENT_ID`, `AZURE_TENANT_ID`, `AZURE_SUBSCRIPTION_ID`, `IAC_RG`.
**Why:** the approval gate between **what-if** and **apply** (*IaC strategy*), and branch rules for which refs may touch infrastructure ([deployments and environments](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments)). IDs aren't secrets, so variables are fine ([OIDC with Azure](https://learn.microsoft.com/en-us/azure/developer/github/connect-from-azure-openid-connect)).

**PowerShell**
```powershell
# Your numeric GitHub user ID (reviewers are referenced by ID).
$env:MY_ID = gh api user --jq .id
# day11-preview: no reviewers, custom deployment-branch policy on.
@{ deployment_branch_policy = @{ protected_branches = $false; custom_branch_policies = $true } } | ConvertTo-Json -Depth 4 |
  gh api -X PUT "repos/$env:GH_REPO/environments/day11-preview" --input - --jq .name
# day11-infra: you as required reviewer (self-review allowed: you're the only reviewer), custom branch policy.
@{ prevent_self_review = $false; reviewers = @(@{ type = "User"; id = [int64]$env:MY_ID });
   deployment_branch_policy = @{ protected_branches = $false; custom_branch_policies = $true } } | ConvertTo-Json -Depth 5 |
  gh api -X PUT "repos/$env:GH_REPO/environments/day11-infra" --input - --jq '[.protection_rules[].type]'
# Only the lab branch may deploy to either environment.
foreach ($e in "day11-preview", "day11-infra") { gh api -X POST "repos/$env:GH_REPO/environments/$e/deployment-branch-policies" -f name=$env:BRANCH -f type=branch --jq .name }
# Repository variables (vars.* in the workflow); set overwrites any Day 10 values.
gh variable set AZURE_CLIENT_ID --body $env:AZURE_CLIENT_ID --repo $env:GH_REPO
gh variable set AZURE_TENANT_ID --body (az account show --query tenantId -o tsv) --repo $env:GH_REPO
gh variable set AZURE_SUBSCRIPTION_ID --body (az account show --query id -o tsv) --repo $env:GH_REPO
gh variable set IAC_RG --body $env:RG_GH --repo $env:GH_REPO
gh variable list --repo $env:GH_REPO
```

**Ubuntu (bash)**
```bash
# Your numeric GitHub user ID (reviewers are referenced by ID).
export MY_ID=$(gh api user --jq .id)
# day11-preview: no reviewers, custom deployment-branch policy on.
jq -n '{deployment_branch_policy:{protected_branches:false, custom_branch_policies:true}}' \
  | gh api -X PUT "repos/$GH_REPO/environments/day11-preview" --input - --jq .name
# day11-infra: you as required reviewer (self-review allowed: you're the only reviewer), custom branch policy.
jq -n --argjson id "$MY_ID" '{prevent_self_review:false, reviewers:[{type:"User", id:$id}],
  deployment_branch_policy:{protected_branches:false, custom_branch_policies:true}}' \
  | gh api -X PUT "repos/$GH_REPO/environments/day11-infra" --input - --jq '[.protection_rules[].type]'
# Only the lab branch may deploy to either environment.
for e in day11-preview day11-infra; do gh api -X POST "repos/$GH_REPO/environments/$e/deployment-branch-policies" -f name="$BRANCH" -f type=branch --jq .name; done
# Repository variables (vars.* in the workflow); set overwrites any Day 10 values.
gh variable set AZURE_CLIENT_ID --body "$AZURE_CLIENT_ID" --repo "$GH_REPO"
gh variable set AZURE_TENANT_ID --body "$(az account show --query tenantId -o tsv)" --repo "$GH_REPO"
gh variable set AZURE_SUBSCRIPTION_ID --body "$(az account show --query id -o tsv)" --repo "$GH_REPO"
gh variable set IAC_RG --body "$RG_GH" --repo "$GH_REPO"
gh variable list --repo "$GH_REPO"
```

**Expected result:** `day11-preview`; `["required_reviewers","branch_policy"]`; `day11-iac` twice; the four variables listed (plus any left from earlier days) ([REST: environments](https://docs.github.com/en/rest/deployments/environments), [gh variable set](https://cli.github.com/manual/gh_variable_set)).
**Common errors:** `422 … reviewers`: required reviewers on GitHub Free/Pro need a **public** repo ([deployments and environments](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments)).

#### Step 3: Files and workflow on branch `day11-iac`; the first push runs lint → what-if → waits for you

**Goal:** `day11/` (same template, its own parameters file) and `.github/workflows/day11-iac.yml` in `az401-lab-app`.
**Why:** the same IaC flow on the second platform: build once, preview with what-if, approve, apply with a stack ([Bicep with GitHub Actions](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deploy-github-actions), [stack what-if](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deployment-stacks-what-if)).

**PowerShell**
```powershell
# Clone the GitHub lab repo into the work folder if it isn't there yet, then branch from an up-to-date main.
Set-Location $env:WORK; if (-not (Test-Path "$env:WORK/gh")) { gh repo clone $env:GH_REPO gh }
Set-Location "$env:WORK/gh"; git switch main; git pull; git switch -c $env:BRANCH
# Folders, then reuse Lab A's linter config and template (identical files).
New-Item -ItemType Directory -Force -Path day11/infra, .github/workflows | Out-Null
Copy-Item "$env:WORK/ado/day11/bicepconfig.json" day11/; Copy-Item "$env:WORK/ado/day11/infra/main.bicep" day11/infra/
# Create the parameters file and the workflow (paste the content shown below, save).
code day11/infra/main.gh.bicepparam .github/workflows/day11-iac.yml
```

**Ubuntu (bash)**
```bash
# Clone the GitHub lab repo into the work folder if it isn't there yet, then branch from an up-to-date main.
cd "$WORK" && { [ -d "$WORK/gh" ] || gh repo clone "$GH_REPO" gh; }
cd "$WORK/gh" && git switch main && git pull && git switch -c "$BRANCH"
# Folders, then reuse Lab A's linter config and template (identical files).
mkdir -p day11/infra .github/workflows
cp "$WORK/ado/day11/bicepconfig.json" day11/ && cp "$WORK/ado/day11/infra/main.bicep" day11/infra/
# Create the parameters file and the workflow (paste the content shown below, save).
code day11/infra/main.gh.bicepparam .github/workflows/day11-iac.yml
```

`day11/infra/main.gh.bicepparam` ([parameters files](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/parameter-files)):

```bicep
using './main.bicep'

param prefix = 'az401gh'
param env = 'dev'
param deployAppConfig = false
```

`.github/workflows/day11-iac.yml` (action versions current on 4 Dec 2026: `actions/checkout@v7`, `actions/cache@v6`, `actions/upload-artifact@v7`, `actions/download-artifact@v8`, `azure/login@v3`) ([workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax), [dependency caching](https://docs.github.com/en/actions/reference/workflows-and-actions/dependency-caching), [store and share data](https://docs.github.com/en/actions/tutorials/store-and-share-data), [azure/login](https://github.com/Azure/login)):

```yaml
# Day 11 Lab B: Bicep lint/build once -> stack what-if -> required reviewer -> deployment stack (OIDC, no secrets)
name: day11-iac

# Run on pushes that touch the IaC folder or this file on the lab branch, or manually.
on:
  push:
    branches: [day11-iac]
    paths: ['day11/**', '.github/workflows/day11-iac.yml']
  workflow_dispatch:

# One run at a time per branch; never cancel a running deployment (a newer run waits as "pending").
concurrency:
  group: day11-iac-${{ github.ref }}
  cancel-in-progress: false

# Least privilege by default; the Azure jobs add id-token: write.
permissions:
  contents: read

# Shared names.
env:
  IAC_DIR: day11
  STACK: stack-az401-day11

jobs:
  lint:
    name: Bicep lint + build
    runs-on: ubuntu-latest
    timeout-minutes: 10
    steps:
      # Shallow checkout of this commit (fetch-depth 1 is the default).
      - uses: actions/checkout@v7
      # Restore/save the Bicep module cache (~/.bicep), keyed on the files that pin module versions.
      - uses: actions/cache@v6
        with:
          path: ~/.bicep
          key: bicep-${{ runner.os }}-${{ hashFiles('day11/infra/*.bicep', 'day11/bicepconfig.json') }}
          restore-keys: |
            bicep-${{ runner.os }}-
      # Latest Bicep CLI for az; lint (error-level rules fail the job); build template + parameters ONCE.
      - name: Lint and build
        run: |
          az bicep install
          az bicep version
          az bicep lint --file "$IAC_DIR/infra/main.bicep"
          mkdir -p out
          az bicep build --file "$IAC_DIR/infra/main.bicep" --outfile out/main.json
          az bicep build-params --file "$IAC_DIR/infra/main.gh.bicepparam" --outfile out/main.parameters.json
      # Build-once artifact with a short retention (the next push makes a new one).
      - uses: actions/upload-artifact@v7
        with:
          name: iac
          path: out/
          retention-days: 3

  whatif:
    name: Stack what-if
    needs: lint
    runs-on: ubuntu-latest
    timeout-minutes: 15
    environment: day11-preview
    permissions:
      contents: read
      id-token: write
    steps:
      # The exact files built by the lint job.
      - uses: actions/download-artifact@v8
        with:
          name: iac
          path: out
      # OIDC sign-in as the user-assigned identity (subject ...:environment:day11-preview).
      - uses: azure/login@v3
        with:
          client-id: ${{ vars.AZURE_CLIENT_ID }}
          tenant-id: ${{ vars.AZURE_TENANT_ID }}
          subscription-id: ${{ vars.AZURE_SUBSCRIPTION_ID }}
      # Preview the stack (the stack doesn't have to exist yet); write the result to the job summary.
      - name: az stack-whatif group create
        env:
          IAC_RG: ${{ vars.IAC_RG }}
        run: |
          STACK_ID="$(az group show --name "$IAC_RG" --query id -o tsv)/providers/Microsoft.Resources/deploymentStacks/$STACK"
          az stack-whatif group create --name "whatif-${{ github.run_id }}-${{ github.run_attempt }}" --resource-group "$IAC_RG" --stack-id "$STACK_ID" --template-file out/main.json --parameters @out/main.parameters.json --action-on-unmanage detachAll --deny-settings-mode none --retention-interval PT3H --no-color | tee whatif.txt
          { echo '### Stack what-if (review before approving day11-infra)'; echo; sed 's/^/    /' whatif.txt; } >> "$GITHUB_STEP_SUMMARY"

  deploy:
    name: Deployment stack
    needs: whatif
    runs-on: ubuntu-latest
    timeout-minutes: 30
    environment: day11-infra
    permissions:
      contents: read
      id-token: write
    steps:
      # Same artifact as the what-if: what you approved is what gets applied.
      - uses: actions/download-artifact@v8
        with:
          name: iac
          path: out
      # OIDC sign-in (subject ...:environment:day11-infra).
      - uses: azure/login@v3
        with:
          client-id: ${{ vars.AZURE_CLIENT_ID }}
          tenant-id: ${{ vars.AZURE_TENANT_ID }}
          subscription-id: ${{ vars.AZURE_SUBSCRIPTION_ID }}
      # Create or update the stack: unmanaged resources are detached, no deny assignment.
      - name: az stack group create
        env:
          IAC_RG: ${{ vars.IAC_RG }}
        run: |
          az stack group create --name "$STACK" --resource-group "$IAC_RG" --template-file out/main.json --parameters @out/main.parameters.json --action-on-unmanage detachAll --deny-settings-mode none --description "Day 11 Lab B (GitHub Actions)" --yes --query "{state:provisioningState, resources:resources[].id}" -o yaml
```

Notes tied to the exam: `cancel-in-progress: false` because cancelling a running deployment can leave infrastructure half-applied (a newer run waits as *pending* instead) ([workflow syntax: concurrency](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax)); `timeout-minutes` caps hung jobs (default 360) ([workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax)); `retention-days` can't exceed the repository limit ([store and share data](https://docs.github.com/en/actions/tutorials/store-and-share-data)); the Day 11 Bicep MCP server or Copilot can draft this file, but `az bicep lint` and what-if are what you trust ([Bicep MCP server](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/bicep-mcp-server)).

**PowerShell**
```powershell
# Commit and push: the push trigger starts the first run; then follow it live.
git add day11 .github/workflows/day11-iac.yml; git commit -m "Day 11: Bicep + stack what-if + deployment stack workflow"; git push -u origin $env:BRANCH
gh run watch --repo $env:GH_REPO (gh run list --repo $env:GH_REPO --workflow day11-iac.yml --limit 1 --json databaseId --jq '.[0].databaseId')
```

**Ubuntu (bash)**
```bash
# Commit and push: the push trigger starts the first run; then follow it live.
git add day11 .github/workflows/day11-iac.yml && git commit -m "Day 11: Bicep + stack what-if + deployment stack workflow" && git push -u origin "$BRANCH"
gh run watch --repo "$GH_REPO" "$(gh run list --repo "$GH_REPO" --workflow day11-iac.yml --limit 1 --json databaseId --jq '.[0].databaseId')"
```

**Expected result:** `lint` and `whatif` succeed; `deploy` shows **Waiting** for review. The run's **Summary** page shows the what-if with the storage account as **Create** ([gh run watch](https://cli.github.com/manual/gh_run_watch), [workflow commands: job summary](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-commands)).
**Common errors:**
- `AADSTS700213: No matching federated identity record found`: the subject doesn't match. Compare the error's subject with `az identity federated-credential list` (Step 1).
- `refusing to allow an OAuth App to create or update workflow`: `gh auth refresh -s workflow`.
- `'stack-whatif' is misspelled or not recognized`: the runner image's Azure CLI is older; use `az deployment group what-if` with the same files as a fallback ([what-if](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deploy-what-if)).

#### Step 4: Approve, then verify the stack

**Goal:** Approve `day11-infra` after reading the what-if; confirm the stack and its one managed resource.
**Why:** the reviewer gate is the human control between a predicted change and the real one ([reviewing deployments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/review-deployments)).

**Portal path:** **az401-lab-app → Actions → day11-iac → the run → Review deployments → tick day11-infra → Approve and deploy**.

**PowerShell**
```powershell
# Stack state and managed resources (detachAll, deny none).
az stack group show --name $env:STACK --resource-group $env:RG_GH --query "{state:provisioningState, deny:denySettings.mode, unmanage:actionOnUnmanage, resources:resources[].id}" -o yaml
```

**Ubuntu (bash)**
```bash
# Stack state and managed resources (detachAll, deny none).
az stack group show --name "$STACK" --resource-group "$RG_GH" --query "{state:provisioningState, deny:denySettings.mode, unmanage:actionOnUnmanage, resources:resources[].id}" -o yaml
```

**Expected result:** `state: succeeded`, `deny: none`, `unmanage` showing detach, one storage account `az401gh…` ([az stack group](https://learn.microsoft.com/en-us/cli/azure/stack/group?view=azure-cli-latest)).
**Common errors:** `AuthorizationFailed` in `deploy`: the Contributor assignment from Step 1 is still propagating. Wait a few minutes, then `gh run rerun <run id> --failed` (both shells).

#### Step 5: Add a resource and change a tag; then a lint failure and a "rerun failed jobs" check

**Goal:** (a) Set `env = 'test'` and `deployAppConfig = true`: the what-if shows **Modify** (tags) and **Create** (store). (b) Push a hard-coded location to get a failed run, rerun its failed job once, and revert.
**Why:** *Monitor pipeline health*: a failure that **also fails on rerun** is a real defect; one that passes on rerun is flaky. GitHub has no built-in flaky-test flag, so rerun history is your signal ([re-run workflows and jobs](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/re-run-workflows-and-jobs), [Azure DevOps flaky tests](https://learn.microsoft.com/en-us/azure/devops/pipelines/test/flaky-test-management?view=azure-devops)).

Edit `day11/infra/main.gh.bicepparam` to `param env = 'test'` and `param deployAppConfig = true`, save, then:

**PowerShell**
```powershell
# (a) Push the change; approve after reading the summary (Modify tags.env + Create configurationStores).
git commit -am "Day 11: env test + App Configuration store"; git push
```

**Ubuntu (bash)**
```bash
# (a) Push the change; approve after reading the summary (Modify tags.env + Create configurationStores).
git commit -am "Day 11: env test + App Configuration store" && git push
```

**Expected result:** the summary shows `~ Microsoft.Storage/storageAccounts/az401gh…` with `~ tags.env: "dev" => "test"` and `+ Microsoft.AppConfiguration/configurationStores/appcs-az401gh-…`. After approval the stack manages two resources ([stack what-if](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deployment-stacks-what-if)).

Now (b): change the store's `location: location` in `day11/infra/main.bicep` to `location: 'centralindia'`, save, then:

**PowerShell**
```powershell
# (b) Push the bad change: the lint job fails.
git commit -am "Day 11: hard-coded location (should fail lint)"; git push
# Wait for it to finish, then rerun only the failed job once (a real defect fails again).
$failedRun = gh run list --repo $env:GH_REPO --workflow day11-iac.yml --status failure --limit 1 --json databaseId --jq '.[0].databaseId'
gh run rerun $failedRun --failed --repo $env:GH_REPO
# Revert the bad commit and push: this run passes again (approve or reject the no-op deploy).
git revert --no-edit HEAD; git push
```

**Ubuntu (bash)**
```bash
# (b) Push the bad change: the lint job fails.
git commit -am "Day 11: hard-coded location (should fail lint)" && git push
# Wait for it to finish, then rerun only the failed job once (a real defect fails again).
FAILED_RUN=$(gh run list --repo "$GH_REPO" --workflow day11-iac.yml --status failure --limit 1 --json databaseId --jq '.[0].databaseId')
gh run rerun "$FAILED_RUN" --failed --repo "$GH_REPO"
# Revert the bad commit and push: this run passes again (approve or reject the no-op deploy).
git revert --no-edit HEAD && git push
```

**Expected result:** the run fails in **Bicep lint + build** with `no-hardcoded-location`; the rerun (attempt 2) fails the same way, so it's not flaky; the revert run passes lint and what-if shows **NoChange** ([gh run rerun](https://cli.github.com/manual/gh_run_rerun), [linter](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/linter)). The lint job logs a **cache hit** for `~/.bicep` on the later runs ([dependency caching](https://docs.github.com/en/actions/reference/workflows-and-actions/dependency-caching)).
**Common errors:** the deploy fails with an error about the Free-tier store limit: another Free store exists in the subscription (Lab A Step 7 not done, or a store from another day). Find it with the verify-block `az appconfig list` query.

#### Step 6: Remove the store from the template: `detachAll` keeps it

**Goal:** Set `deployAppConfig = false`; the what-if shows **Detach**; after approval the store still exists but is no longer managed.
**Why:** compare with Lab A Step 7 (`deleteResources` deleted it). Choosing the unmanage action is part of the *IaC strategy* ([stacks](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deployment-stacks), [stack what-if](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deployment-stacks-what-if)).

Edit `day11/infra/main.gh.bicepparam` back to `param deployAppConfig = false`, save, then:

**PowerShell**
```powershell
# Push; approve after the summary shows the store as Detach.
git commit -am "Day 11: stop managing App Configuration (detach)"; git push
# After the deploy job: the store still exists in the group...
az appconfig list --resource-group $env:RG_GH --query "[].name" -o tsv
# ...but the stack now manages only the storage account.
az stack group show --name $env:STACK --resource-group $env:RG_GH --query "resources[].id" -o tsv
```

**Ubuntu (bash)**
```bash
# Push; approve after the summary shows the store as Detach.
git commit -am "Day 11: stop managing App Configuration (detach)" && git push
# After the deploy job: the store still exists in the group...
az appconfig list --resource-group "$RG_GH" --query "[].name" -o tsv
# ...but the stack now manages only the storage account.
az stack group show --name "$STACK" --resource-group "$RG_GH" --query "resources[].id" -o tsv
```

**Expected result:** what-if lists the store as **Detach**; afterwards `appcs-az401gh-…` is still listed, and the stack shows one resource ID. The cleanup removes the detached store with the resource group ([stack what-if](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deployment-stacks-what-if)).

#### Step 7: Retention and cache settings for the repository

**Goal:** Read the artifact-and-log retention (90 days), set it to **30**, check the artifact's own `expires_at` (3 days from `retention-days`), and read the cache retention, size limit and usage.
**Why:** *Design and implement a retention strategy for pipeline artifacts and dependencies*. Since **1 Oct 2026** this retention setting also covers checks, workflow runs and commit statuses ([changelog](https://github.blog/changelog/2026-07-17-actions-retention-will-cover-checks-workflow-runs-and-statuses/), [repo Actions settings](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/enabling-features-for-your-repository/managing-github-actions-settings-for-a-repository)).

**Portal path:** **az401-lab-app → Settings → Actions → General → Artifact and log retention** (and the cache settings on the same page) ([repo Actions settings](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/enabling-features-for-your-repository/managing-github-actions-settings-for-a-repository)).

**PowerShell**
```powershell
# Current artifact/log retention: {"days":90,"maximum_allowed_days":90} for this public repo.
gh api "repos/$env:GH_REPO/actions/permissions/artifact-and-log-retention"
# Set 30 days (applies only to NEW runs, checks, statuses, artifacts and logs; not retroactive), then read it back.
gh api -X PUT "repos/$env:GH_REPO/actions/permissions/artifact-and-log-retention" -F days=30
gh api "repos/$env:GH_REPO/actions/permissions/artifact-and-log-retention"
# Each artifact's own expiry: the iac artifacts expire 3 days after upload (retention-days: 3).
gh api "repos/$env:GH_REPO/actions/artifacts" --jq '.artifacts[] | select(.name=="iac") | {id, created_at, expires_at, size_in_bytes}'
# Cache: retention limit (days unused), size limit (GB), current usage, and the cache entries.
gh api "repos/$env:GH_REPO/actions/cache/retention-limit"
gh api "repos/$env:GH_REPO/actions/cache/storage-limit"
gh api "repos/$env:GH_REPO/actions/cache/usage"
gh cache list --repo $env:GH_REPO
```

**Ubuntu (bash)**
```bash
# Current artifact/log retention: {"days":90,"maximum_allowed_days":90} for this public repo.
gh api "repos/$GH_REPO/actions/permissions/artifact-and-log-retention"
# Set 30 days (applies only to NEW runs, checks, statuses, artifacts and logs; not retroactive), then read it back.
gh api -X PUT "repos/$GH_REPO/actions/permissions/artifact-and-log-retention" -F days=30
gh api "repos/$GH_REPO/actions/permissions/artifact-and-log-retention"
# Each artifact's own expiry: the iac artifacts expire 3 days after upload (retention-days: 3).
gh api "repos/$GH_REPO/actions/artifacts" --jq '.artifacts[] | select(.name=="iac") | {id, created_at, expires_at, size_in_bytes}'
# Cache: retention limit (days unused), size limit (GB), current usage, and the cache entries.
gh api "repos/$GH_REPO/actions/cache/retention-limit"
gh api "repos/$GH_REPO/actions/cache/storage-limit"
gh api "repos/$GH_REPO/actions/cache/usage"
gh cache list --repo "$GH_REPO"
```

**Expected result:** `{"days":90,"maximum_allowed_days":90}` before and `{"days":30,…}` after; `expires_at` about 3 days after `created_at`; `{"max_cache_retention_days":7}` (read from this repo on 4 Dec 2026); a `max_cache_size_gb` value (10 by default); one or more `bicep-Linux-…` cache keys ([REST: permissions](https://docs.github.com/en/rest/actions/permissions), [REST: cache](https://docs.github.com/en/rest/actions/cache), [REST: artifacts](https://docs.github.com/en/rest/actions/artifacts), [gh cache](https://cli.github.com/manual/gh_cache)). Public repos allow 1–90 days, private 1–400; caches unused for 7 days are evicted by default ([repo Actions settings](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/enabling-features-for-your-repository/managing-github-actions-settings-for-a-repository), [dependency caching](https://docs.github.com/en/actions/reference/workflows-and-actions/dependency-caching)).
**Low cost:** leave the cache limits at their defaults. Raising them above the included amounts needs a payment method and can be billed ([repo Actions settings](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/enabling-features-for-your-repository/managing-github-actions-settings-for-a-repository)).
**Common errors:** `404`/`403` on the PUT: the token lacks the `repo` scope or you aren't an admin of the repo ([REST: permissions](https://docs.github.com/en/rest/actions/permissions)).

#### Step 8: Actions metrics and a failure-rate / duration query

**Goal:** Read the repository's Actions **Performance Metrics**, then compute failure rate and average duration from `gh run list`.
**Why:** *Monitor pipeline health, including failure rate and duration* on GitHub ([Actions metrics](https://docs.github.com/en/actions/concepts/metrics), [view metrics](https://docs.github.com/en/actions/how-tos/administer/view-metrics)).

**Portal path:** **az401-lab-app → Insights → Actions Performance Metrics** (workflow/job run times, failure rates, queue times) and **Actions Usage Metrics** (minutes); choose a **Period** at the top right ([view metrics](https://docs.github.com/en/actions/how-tos/administer/view-metrics)).

**PowerShell**
```powershell
# Last 50 runs of the Day 11 workflow, completed ones only.
$runs = gh run list --repo $env:GH_REPO --workflow day11-iac.yml --limit 50 --json conclusion,startedAt,updatedAt | ConvertFrom-Json | Where-Object { $_.conclusion }
# Failure rate = failed / completed.
$failed = @($runs | Where-Object { $_.conclusion -eq "failure" }).Count
"completed: {0}  failed: {1}  failure rate: {2:P0}" -f $runs.Count, $failed, ($failed / [math]::Max(1, $runs.Count))
# Average minutes from start to last update (includes time waiting for your approval).
"average minutes: {0:N1}" -f ($runs | ForEach-Object { ([datetime]$_.updatedAt - [datetime]$_.startedAt).TotalMinutes } | Measure-Object -Average).Average
```

**Ubuntu (bash)**
```bash
# Last 50 runs of the Day 11 workflow, completed ones only; failure rate and average minutes (includes approval wait).
gh run list --repo "$GH_REPO" --workflow day11-iac.yml --limit 50 --json conclusion,startedAt,updatedAt \
  | jq '[.[] | select(.conclusion != "")] | {completed: length, failed: (map(select(.conclusion == "failure")) | length), avg_minutes: (if length == 0 then 0 else (map((.updatedAt | fromdateiso8601) - (.startedAt | fromdateiso8601)) | add / length / 60) end)} | .failure_rate = (if .completed == 0 then 0 else .failed / .completed end)'
```

**Expected result:** something like `completed: 6  failed: 1  failure rate: 17%` (your numbers vary); average minutes inflated by approval waits, so judge job durations in Performance Metrics ([gh run list](https://cli.github.com/manual/gh_run_list)).
**Common errors:** metrics pages empty: data can take time to appear for a new workflow; try a longer **Period**.

#### Verify Lab B

**PowerShell**
```powershell
# Stack: succeeded, deny none, one managed resource; detached store still in the group.
az stack group show --name $env:STACK --resource-group $env:RG_GH --query "{state:provisioningState, deny:denySettings.mode, resources:resources[].id}" -o yaml
az resource list --resource-group $env:RG_GH --query "[].{name:name, type:type}" -o table
# Workflow runs with both outcomes.
gh run list --repo $env:GH_REPO --workflow day11-iac.yml --limit 10
```

**Ubuntu (bash)**
```bash
# Stack: succeeded, deny none, one managed resource; detached store still in the group.
az stack group show --name "$STACK" --resource-group "$RG_GH" --query "{state:provisioningState, deny:denySettings.mode, resources:resources[].id}" -o yaml
az resource list --resource-group "$RG_GH" --query "[].{name:name, type:type}" -o table
# Workflow runs with both outcomes.
gh run list --repo "$GH_REPO" --workflow day11-iac.yml --limit 10
```

**Expected result:** stack `succeeded`, `none`, one storage account; the group lists the storage account, the App Configuration store and the identity; runs show ✓ and X ([az resource](https://learn.microsoft.com/en-us/cli/azure/resource?view=azure-cli-latest), [gh run list](https://cli.github.com/manual/gh_run_list)).

---

### Lab C (optional, 10 min, ₹0): the "one task / one action" alternatives + Copilot prompts

**Goal:** Know the purpose-built deploy steps the exam may show, and use AI to draft Bicep without trusting it blindly. Nothing here needs to run.
**Why:** *Recommend a strategy for IaC*: `az` scripts (Labs A and B) give full control; the Bicep Deploy task/action wraps the same operations, including stacks and what-if ([Bicep in Azure Pipelines](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/add-template-to-azure-pipelines), [azure/bicep-deploy](https://github.com/Azure/bicep-deploy)).

Azure Pipelines: **BicepDeploy@0** as a stack what-if, then create (needs agent 2.144.0+, which Microsoft-hosted agents meet) ([Bicep in Azure Pipelines](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/add-template-to-azure-pipelines)):

```yaml
# Preview the stack with the Bicep Deploy task (.bicepparam read directly).
- task: BicepDeploy@0
  inputs:
    azureResourceManagerConnection: 'sc-az401-day11'
    type: 'deploymentStack'
    operation: 'whatIf'
    name: 'stack-az401-day11'
    scope: 'resourceGroup'
    subscriptionId: '$(subscriptionId)'
    resourceGroupName: 'rg-az401-day11-ado'
    templateFile: 'day11/infra/main.bicep'
    parametersFile: 'day11/infra/main.ado.bicepparam'
    actionOnUnmanageResources: 'delete'
    denySettingsMode: 'denyDelete'
# Same inputs with operation create applies it (put this in the approved deployment job).
- task: BicepDeploy@0
  inputs:
    azureResourceManagerConnection: 'sc-az401-day11'
    type: 'deploymentStack'
    operation: 'create'
    name: 'stack-az401-day11'
    scope: 'resourceGroup'
    subscriptionId: '$(subscriptionId)'
    resourceGroupName: 'rg-az401-day11-ado'
    templateFile: 'day11/infra/main.bicep'
    parametersFile: 'day11/infra/main.ado.bicepparam'
    actionOnUnmanageResources: 'delete'
    denySettingsMode: 'denyDelete'
```

GitHub Actions: **azure/bicep-deploy@v2** (after `azure/login`); `operation` can be `create`, `delete`, `validate` or `whatIf` for stacks ([azure/bicep-deploy](https://github.com/Azure/bicep-deploy)):

```yaml
# Stack what-if with the Bicep deploy action (run after azure/login@v3).
- name: Stack what-if
  uses: azure/bicep-deploy@v2
  with:
    type: deploymentStack
    operation: whatIf
    name: stack-az401-day11
    scope: resourceGroup
    subscription-id: ${{ vars.AZURE_SUBSCRIPTION_ID }}
    resource-group-name: ${{ vars.IAC_RG }}
    template-file: ./day11/infra/main.bicep
    parameters-file: ./day11/infra/main.gh.bicepparam
    action-on-unmanage-resources: detach
    deny-settings-mode: none
```

Copilot prompts (VS Code with the Bicep extension 0.40.2+, which includes the **Bicep MCP server**: tools such as `get_bicep_best_practices`, `list_avm_metadata`, `get_az_resource_type_schema`, `get_bicep_file_diagnostics`, `get_deployment_snapshot`) ([Bicep MCP server](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/bicep-mcp-server)):
1. *"Using Bicep best practices and the latest Azure Verified Module, add a Key Vault with RBAC authorization and no public network access to day11/infra/main.bicep; keep location from the resource group."*
2. *"Run diagnostics on day11/infra/main.bicep and fix every linter error without disabling rules."*
3. *"Create a deployment snapshot from day11/infra/main.ado.bicepparam and list the resources it would create."*

**Expected result:** a draft you then check with `az bicep lint` and a stack what-if. The MCP tools don't deploy, and you're responsible for reviewing generated code ([Bicep MCP server](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/bicep-mcp-server)).

---
## 3. Cleanup (you run it; nothing is deleted for you)

Run this **today** when you finish. Each command only touches today's `rg-az401-day11-*`, `stack-az401-day11`, `az401-day11-*`, `sc-az401-day11`, `day11-*` names. Check the names in your shell before you press Enter.

#### Step 1: Azure: delete both stacks (with their resources), then both resource groups

**Why this order:** Lab A's stack has `denyDelete`, so a plain `az group delete` is refused for its managed resources. Deleting the stack with `--action-on-unmanage deleteResources` removes the managed resources **and** the deny assignment ([stacks](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deployment-stacks), [az stack group](https://learn.microsoft.com/en-us/cli/azure/stack/group?view=azure-cli-latest)).

**PowerShell**
```powershell
# List what's in both groups first, so you know exactly what goes.
foreach ($g in $env:RG_ADO, $env:RG_GH) { az resource list --resource-group $g --query "[].{name:name, type:type}" -o table }
# Delete each stack AND the resources it manages (Lab A: storage account + deny assignment; Lab B: storage account).
foreach ($g in $env:RG_ADO, $env:RG_GH) { az stack group delete --name $env:STACK --resource-group $g --action-on-unmanage deleteResources --yes }
# Delete both groups: what's left (Lab B's detached App Configuration store and identity with its federated credentials, what-if results, role assignments).
foreach ($g in $env:RG_ADO, $env:RG_GH) { az group delete --name $g --yes --no-wait }
# Re-run after a few minutes until both print false.
foreach ($g in $env:RG_ADO, $env:RG_GH) { az group exists --name $g }
```

**Ubuntu (bash)**
```bash
# List what's in both groups first, so you know exactly what goes.
for g in "$RG_ADO" "$RG_GH"; do az resource list --resource-group "$g" --query "[].{name:name, type:type}" -o table; done
# Delete each stack AND the resources it manages (Lab A: storage account + deny assignment; Lab B: storage account).
for g in "$RG_ADO" "$RG_GH"; do az stack group delete --name "$STACK" --resource-group "$g" --action-on-unmanage deleteResources --yes; done
# Delete both groups: what's left (Lab B's detached App Configuration store and identity with its federated credentials, what-if results, role assignments).
for g in "$RG_ADO" "$RG_GH"; do az group delete --name "$g" --yes --no-wait; done
# Re-run after a few minutes until both print false.
for g in "$RG_ADO" "$RG_GH"; do az group exists --name "$g"; done
```

**Common errors:** `DenyAssignmentAuthorizationFailed` on the group delete: the stack delete hasn't finished or was skipped; run the stack delete again. `DeploymentStackNotFound`: that lab wasn't done; carry on.

#### Step 2: Azure DevOps: retention values, lease, pipeline, environment, service connection, branch

**Why:** retention is **project-wide**, so put back the values you saved in Lab A Step 8. Remove the lease before the pipeline: runs that retention still applies to can't be deleted until it's removed ([retention](https://learn.microsoft.com/en-us/azure/devops/pipelines/policies/retention?view=azure-devops), [Leases - Delete](https://learn.microsoft.com/en-us/rest/api/azure/devops/build/leases/delete?view=azure-devops-rest-7.1)).

**PowerShell**
```powershell
# Token and base URL.
$adoTok = az account get-access-token --resource 499b84ac-1321-427f-aa17-267ca6975798 --query accessToken -o tsv; $h = @{ Authorization = "Bearer $adoTok" }
$base = "https://dev.azure.com/$env:ORG/$env:PROJ/_apis"
# Restore the two retention values saved before the change.
$before = Get-Content "$env:WORK/retention-before.json" | ConvertFrom-Json
$restore = @{ artifactsRetention = @{ value = $before.purgeArtifacts.value }; retainRunsPerProtectedBranch = @{ value = $before.retainRunsPerProtectedBranch.value } } | ConvertTo-Json -Depth 3
Invoke-RestMethod -Method Patch -Uri "$base/build/retention?api-version=7.1" -Headers $h -ContentType "application/json" -Body $restore | ConvertTo-Json -Depth 5
# Delete the lab's leases (found by owner ID and pipeline ID).
$pipeId = az pipelines show --name $env:PIPE --query id -o tsv
$ids = ((Invoke-RestMethod -Uri "$base/build/retention/leases?ownerId=User:day11-lab&definitionId=$pipeId&api-version=7.1" -Headers $h).value.leaseId) -join ","
if ($ids) { Invoke-RestMethod -Method Delete -Uri "$base/build/retention/leases?ids=$ids&api-version=7.1" -Headers $h; "deleted leases $ids" }
# Delete the pipeline (its runs go with it).
az pipelines delete --id $pipeId --yes
# Delete the environment (looked up by name).
$envId = ((Invoke-RestMethod -Uri "$base/distributedtask/environments?name=$env:ADO_ENV&api-version=7.1" -Headers $h).value | Select-Object -First 1).id
Invoke-RestMethod -Method Delete -Uri "$base/distributedtask/environments/${envId}?api-version=7.1" -Headers $h
# Delete the WIF service connection.
az devops service-endpoint delete --id (az devops service-endpoint list --query "[?name=='$env:SC'].id | [0]" -o tsv) --yes
# Delete the lab branch in Azure Repos.
Set-Location "$env:WORK/ado"; git push origin --delete $env:BRANCH
```

**Ubuntu (bash)**
```bash
# Token and base URL.
ADO_TOK=$(az account get-access-token --resource 499b84ac-1321-427f-aa17-267ca6975798 --query accessToken -o tsv)
BASE="https://dev.azure.com/$ORG/$PROJ/_apis"
# Restore the two retention values saved before the change.
jq '{artifactsRetention:{value:.purgeArtifacts.value}, retainRunsPerProtectedBranch:{value:.retainRunsPerProtectedBranch.value}}' "$WORK/retention-before.json" \
  | curl -s -X PATCH -H "Authorization: Bearer $ADO_TOK" -H "Content-Type: application/json" -d @- "$BASE/build/retention?api-version=7.1" | jq .
# Delete the lab's leases (found by owner ID and pipeline ID).
PIPE_ID=$(az pipelines show --name "$PIPE" --query id -o tsv)
IDS=$(curl -s -H "Authorization: Bearer $ADO_TOK" "$BASE/build/retention/leases?ownerId=User:day11-lab&definitionId=$PIPE_ID&api-version=7.1" | jq -r '[.value[].leaseId] | join(",")')
[ -n "$IDS" ] && curl -s -o /dev/null -w "deleted leases $IDS: %{http_code}\n" -X DELETE -H "Authorization: Bearer $ADO_TOK" "$BASE/build/retention/leases?ids=$IDS&api-version=7.1"
# Delete the pipeline (its runs go with it).
az pipelines delete --id "$PIPE_ID" --yes
# Delete the environment (looked up by name).
ENV_ID=$(curl -s -H "Authorization: Bearer $ADO_TOK" "$BASE/distributedtask/environments?name=$ADO_ENV&api-version=7.1" | jq -r '.value[0].id')
curl -s -o /dev/null -w "deleted environment: %{http_code}\n" -X DELETE -H "Authorization: Bearer $ADO_TOK" "$BASE/distributedtask/environments/$ENV_ID?api-version=7.1"
# Delete the WIF service connection.
az devops service-endpoint delete --id "$(az devops service-endpoint list --query "[?name=='$SC'].id | [0]" -o tsv)" --yes
# Delete the lab branch in Azure Repos.
cd "$WORK/ado" && git push origin --delete "$BRANCH"
```

Then check **Microsoft Entra ID → App registrations → All applications** for an app registration Azure DevOps created for `sc-az401-day11`; if it's still there, delete it in the portal (as on Day 7). Optionally turn **Test management** back off in **Project settings → Pipelines** if you won't use flaky-test detection ([Retention - Update](https://learn.microsoft.com/en-us/rest/api/azure/devops/build/retention/update?view=azure-devops-rest-7.1), [Leases - Get Retention Leases By Owner Id](https://learn.microsoft.com/en-us/rest/api/azure/devops/build/leases/get-retention-leases-by-owner-id?view=azure-devops-rest-7.1), [REST Environments - Delete](https://learn.microsoft.com/en-us/rest/api/azure/devops/distributedtask/environments/delete?view=azure-devops-rest-7.1), [az pipelines](https://learn.microsoft.com/en-us/cli/azure/pipelines?view=azure-cli-latest), [az devops service-endpoint](https://learn.microsoft.com/en-us/cli/azure/devops/service-endpoint?view=azure-cli-latest)).

#### Step 3: GitHub: retention back to 90 days, environments, variables, branch, caches

**Why:** the retention change applies to the whole repo; the environments and variables only existed for this lab; the cache entries would otherwise be evicted after 7 days unused anyway ([repo Actions settings](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/enabling-features-for-your-repository/managing-github-actions-settings-for-a-repository), [dependency caching](https://docs.github.com/en/actions/reference/workflows-and-actions/dependency-caching)).

**PowerShell**
```powershell
# Put artifact/log retention back to the 90 days you read in Lab B Step 7.
gh api -X PUT "repos/$env:GH_REPO/actions/permissions/artifact-and-log-retention" -F days=90
# Delete both environments (reviewers and branch policies go with them).
foreach ($e in "day11-preview", "day11-infra") { gh api -X DELETE "repos/$env:GH_REPO/environments/$e" }
# Delete the four repository variables.
foreach ($v in "AZURE_CLIENT_ID", "AZURE_TENANT_ID", "AZURE_SUBSCRIPTION_ID", "IAC_RG") { gh variable delete $v --repo $env:GH_REPO }
# Delete the lab branch (the workflow file lives only there).
Set-Location "$env:WORK/gh"; git switch main; git push origin --delete $env:BRANCH
# Optional: delete the Bicep module caches now instead of waiting for eviction.
gh cache delete --all --repo $env:GH_REPO
```

**Ubuntu (bash)**
```bash
# Put artifact/log retention back to the 90 days you read in Lab B Step 7.
gh api -X PUT "repos/$GH_REPO/actions/permissions/artifact-and-log-retention" -F days=90
# Delete both environments (reviewers and branch policies go with them).
for e in day11-preview day11-infra; do gh api -X DELETE "repos/$GH_REPO/environments/$e"; done
# Delete the four repository variables.
for v in AZURE_CLIENT_ID AZURE_TENANT_ID AZURE_SUBSCRIPTION_ID IAC_RG; do gh variable delete "$v" --repo "$GH_REPO"; done
# Delete the lab branch (the workflow file lives only there).
cd "$WORK/gh" && git switch main && git push origin --delete "$BRANCH"
# Optional: delete the Bicep module caches now instead of waiting for eviction.
gh cache delete --all --repo "$GH_REPO"
```

The `iac` artifacts expire on their own after 3 days (`retention-days: 3`) ([store and share data](https://docs.github.com/en/actions/tutorials/store-and-share-data), [gh cache](https://cli.github.com/manual/gh_cache), [REST: environments](https://docs.github.com/en/rest/deployments/environments)).

#### Step 4: Local work folder (optional)

**PowerShell**
```powershell
# Remove the local clones and compiled files (keep it if you want the files for revision).
Set-Location $HOME; Remove-Item -Recurse -Force $env:WORK
```

**Ubuntu (bash)**
```bash
# Remove the local clones and compiled files (keep it if you want the files for revision).
cd "$HOME" && rm -rf "$WORK"
```

### Low-cost notes

- Both labs deploy only empty Standard_LRS storage accounts and Free App Configuration stores: about **₹0** ([Blob pricing](https://azure.microsoft.com/en-us/pricing/details/storage/blobs/), [App Configuration pricing](https://azure.microsoft.com/en-us/pricing/details/app-configuration/)).
- Deployment stacks and what-if don't add charges; what-if results expire on their own after the retention interval ([stack what-if](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deployment-stacks-what-if)).
- Azure Pipelines: one free Microsoft-hosted job, 1,800 minutes a month. Today uses a few minutes per run ([parallel jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/licensing/concurrent-jobs?view=azure-devops)). The Bicep cache and `fetchDepth: 1` cut minutes further ([caching](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/caching?view=azure-devops)).
- GitHub: standard runners are free in public repos; keep the cache limits at their defaults (higher limits can be billed) ([Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions), [repo Actions settings](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/enabling-features-for-your-repository/managing-github-actions-settings-for-a-repository)).
- Rejecting a deployment approval costs nothing and still feeds the failure-rate data.

## 4. Key takeaways

1. **Bicep + linter as a gate**: `bicepconfig.json` rules at `error` fail `az bicep lint`/`build` in CI ([linter](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/linter)).
2. **Preview before apply**: `az deployment group what-if` for deployments, `az stack-whatif group create` for stacks (adds **Delete/Detach** predictions and drift) ([what-if](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deploy-what-if), [stack what-if](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deployment-stacks-what-if)).
3. **Deployment stacks** replace complete mode for clean-up: `--action-on-unmanage` (detachAll / deleteResources / deleteAll) and `--deny-settings-mode` (none / denyDelete / denyWriteAndDelete) are both required ([stacks](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deployment-stacks), [deployment modes](https://learn.microsoft.com/en-us/azure/azure-resource-manager/templates/deployment-modes)).
4. **AVM modules** from `br/public:avm/...`, pinned to a version ([AVM](https://learn.microsoft.com/en-us/community/content/azure-verified-modules), [modules](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/modules)).
5. **App settings** live in App Configuration, imported by the pipeline with labels; Entra roles, not keys ([import task](https://learn.microsoft.com/en-us/azure/azure-app-configuration/azure-pipeline-import-task)).
6. **Health**: ADO **Analytics** tab (pass rate, duration, test failures) and OData; GitHub **Insights → Actions Performance Metrics**; flaky tests: ADO **Test management**, GitHub has no built-in flag, so use reruns ([pipeline reports](https://learn.microsoft.com/en-us/azure/devops/pipelines/reports/pipelinereport?view=azure-devops), [view metrics](https://docs.github.com/en/actions/how-tos/administer/view-metrics), [flaky tests](https://learn.microsoft.com/en-us/azure/devops/pipelines/test/flaky-test-management?view=azure-devops)).
7. **Optimise**: cache (Cache@2 / actions/cache), shallow fetch, build once + artifacts, timeouts, concurrency, right agent ([caching](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/caching?view=azure-devops), [dependency caching](https://docs.github.com/en/actions/reference/workflows-and-actions/dependency-caching)).
8. **Retention**: ADO is project-level (+ leases for runs you must keep); GitHub is repo/org-level, 1–90 days public / 1–400 private, per-artifact `retention-days`, and since 1 Oct 2026 it covers runs/checks/statuses too ([retention](https://learn.microsoft.com/en-us/azure/devops/pipelines/policies/retention?view=azure-devops), [repo Actions settings](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/enabling-features-for-your-repository/managing-github-actions-settings-for-a-repository), [changelog](https://github.blog/changelog/2026-07-17-actions-retention-will-cover-checks-workflow-runs-and-statuses/)).

## Sources

Every source below was read on 4 Dec 2026 (IST).

**Bicep, what-if and deployment stacks**
- [AVM](https://learn.microsoft.com/en-us/community/content/azure-verified-modules) · [az bicep](https://learn.microsoft.com/en-us/cli/azure/bicep?view=azure-cli-latest) · [az resource](https://learn.microsoft.com/en-us/cli/azure/resource?view=azure-cli-latest) · [az stack group](https://learn.microsoft.com/en-us/cli/azure/stack/group?view=azure-cli-latest) · [az stack-whatif group](https://learn.microsoft.com/en-us/cli/azure/stack-whatif/group?view=azure-cli-latest) · [Azure MCP Bicep schema](https://learn.microsoft.com/en-us/azure/developer/azure-mcp-server/tools/azure-bicep-schema) · [Bicep + Azure Pipelines](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/add-template-to-azure-pipelines) · [Bicep + GitHub Actions](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deploy-github-actions) · [Bicep CLI](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/bicep-cli) · [Bicep config](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/bicep-config) · [Bicep MCP server](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/bicep-mcp-server) · [Bicep overview](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/overview) · [Bicep releases](https://github.com/Azure/bicep/releases) · [deployment modes](https://learn.microsoft.com/en-us/azure/azure-resource-manager/templates/deployment-modes) · [deployment stacks](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deployment-stacks) · [linter](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/linter) · [MCR tag list](https://mcr.microsoft.com/v2/bicep/avm/res/storage/storage-account/tags/list) · [modules](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/modules) · [parameter files](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/parameter-files) · [snapshots](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/snapshots) · [stack what-if](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deployment-stacks-what-if) · [what-if](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deploy-what-if)

**Azure Pipelines (tasks, caching, retention, analytics, tests)**
- [ADO caching](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/caching?view=azure-devops) · [ADO retention](https://learn.microsoft.com/en-us/azure/devops/pipelines/policies/retention?view=azure-devops) · [approvals and checks](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops) · [Azure Repos triggers](https://learn.microsoft.com/en-us/azure/devops/pipelines/repos/azure-repos-git?view=azure-devops) · [AzureCLI@2](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/azure-cli-v2?view=azure-pipelines) · [checkout step](https://learn.microsoft.com/en-us/azure/devops/pipelines/yaml-schema/steps-checkout?view=azure-pipelines) · [connect to Azure](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/connect-to-azure?view=azure-devops) · [deployment jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/deployment-jobs?view=azure-devops) · [flaky tests](https://learn.microsoft.com/en-us/azure/devops/pipelines/test/flaky-test-management?view=azure-devops) · [jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/phases?view=azure-devops) · [logging commands](https://learn.microsoft.com/en-us/azure/devops/pipelines/scripts/logging-commands?view=azure-devops) · [Managed DevOps Pools](https://learn.microsoft.com/en-us/azure/devops/managed-devops-pools/overview) · [parallel jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/licensing/concurrent-jobs?view=azure-devops) · [pipeline Git options](https://learn.microsoft.com/en-us/azure/devops/pipelines/repos/pipeline-options-for-git?view=azure-devops) · [pipeline reports](https://learn.microsoft.com/en-us/azure/devops/pipelines/reports/pipelinereport?view=azure-devops) · [task reference](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/azure-app-configuration-import-v10?view=azure-pipelines) · [troubleshoot WIF](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/troubleshoot-workload-identity?view=azure-devops)

**Azure DevOps REST and CLI**
- [az devops service-endpoint](https://learn.microsoft.com/en-us/cli/azure/devops/service-endpoint?view=azure-cli-latest) · [az pipelines](https://learn.microsoft.com/en-us/cli/azure/pipelines?view=azure-cli-latest) · [az pipelines runs](https://learn.microsoft.com/en-us/cli/azure/pipelines/runs?view=azure-cli-latest) · [Builds - Get Retention Leases For Build](https://learn.microsoft.com/en-us/rest/api/azure/devops/build/builds/get-retention-leases-for-build?view=azure-devops-rest-7.1) · [duration sample](https://learn.microsoft.com/en-us/azure/devops/report/powerbi/sample-pipelines-duration?view=azure-devops) · [Entra tokens](https://learn.microsoft.com/en-us/azure/devops/cli/entra-tokens?view=azure-devops) · [Environments - Add](https://learn.microsoft.com/en-us/rest/api/azure/devops/distributedtask/environments/add?view=azure-devops-rest-7.1) · [Leases - Add](https://learn.microsoft.com/en-us/rest/api/azure/devops/build/leases/add?view=azure-devops-rest-7.1) · [Leases - Delete](https://learn.microsoft.com/en-us/rest/api/azure/devops/build/leases/delete?view=azure-devops-rest-7.1) · [Leases - Get Retention Leases By Owner Id](https://learn.microsoft.com/en-us/rest/api/azure/devops/build/leases/get-retention-leases-by-owner-id?view=azure-devops-rest-7.1) · [outcome sample](https://learn.microsoft.com/en-us/azure/devops/report/powerbi/sample-pipelines-outcome-summary?view=azure-devops) · [REST Environments - Delete](https://learn.microsoft.com/en-us/rest/api/azure/devops/distributedtask/environments/delete?view=azure-devops-rest-7.1) · [REST retention](https://learn.microsoft.com/en-us/rest/api/azure/devops/build/retention/update?view=azure-devops-rest-7.1) · [REST retention](https://learn.microsoft.com/en-us/rest/api/azure/devops/build/retention/get?view=azure-devops-rest-7.1)

**App Configuration**
- [App Configuration](https://learn.microsoft.com/en-us/azure/azure-app-configuration/overview) · [App Configuration Bicep reference](https://learn.microsoft.com/en-us/azure/templates/microsoft.appconfiguration/configurationstores) · [App Configuration pricing](https://azure.microsoft.com/en-us/pricing/details/app-configuration/) · [az appconfig](https://learn.microsoft.com/en-us/cli/azure/appconfig?view=azure-cli-latest) · [az appconfig kv](https://learn.microsoft.com/en-us/cli/azure/appconfig/kv?view=azure-cli-latest) · [export task](https://learn.microsoft.com/en-us/azure/azure-app-configuration/azure-pipeline-export-task) · [import task](https://learn.microsoft.com/en-us/azure/azure-app-configuration/azure-pipeline-import-task) · [Machine Configuration](https://learn.microsoft.com/en-us/azure/governance/machine-configuration/overview) · [Automation State Configuration (retiring)](https://learn.microsoft.com/en-us/azure/automation/automation-dsc-overview) · [soft delete](https://learn.microsoft.com/en-us/azure/azure-app-configuration/concept-soft-delete)

**GitHub Actions**
- [Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions) · [Actions metrics](https://docs.github.com/en/actions/concepts/metrics) · [actions/checkout](https://github.com/actions/checkout) · [azure/bicep-deploy](https://github.com/Azure/bicep-deploy) · [azure/login](https://github.com/Azure/login) · [changelog](https://github.blog/changelog/2026-07-17-actions-retention-will-cover-checks-workflow-runs-and-statuses/) · [deployments and environments](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments) · [gh cache](https://cli.github.com/manual/gh_cache) · [gh run list](https://cli.github.com/manual/gh_run_list) · [gh run rerun](https://cli.github.com/manual/gh_run_rerun) · [gh run watch](https://cli.github.com/manual/gh_run_watch) · [gh variable set](https://cli.github.com/manual/gh_variable_set) · [GitHub dependency caching](https://docs.github.com/en/actions/reference/workflows-and-actions/dependency-caching) · [GitHub OIDC reference](https://docs.github.com/en/actions/reference/security/oidc) · [re-run jobs](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/re-run-workflows-and-jobs) · [repo Actions settings](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/enabling-features-for-your-repository/managing-github-actions-settings-for-a-repository) · [REST cache](https://docs.github.com/en/rest/actions/cache) · [REST permissions](https://docs.github.com/en/rest/actions/permissions) · [REST: artifacts](https://docs.github.com/en/rest/actions/artifacts) · [REST: environments](https://docs.github.com/en/rest/deployments/environments) · [REST: OIDC](https://docs.github.com/en/rest/actions/oidc) · [reviewing deployments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/review-deployments) · [store and share data](https://docs.github.com/en/actions/tutorials/store-and-share-data) · [upload-artifact](https://github.com/actions/upload-artifact) · [view metrics](https://docs.github.com/en/actions/how-tos/administer/view-metrics) · [workflow commands: job summary](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-commands) · [workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax)

**Identity**
- [az identity federated-credential](https://learn.microsoft.com/en-us/cli/azure/identity/federated-credential?view=azure-cli-latest) · [OIDC with Azure](https://learn.microsoft.com/en-us/azure/developer/github/connect-from-azure-openid-connect) · [role assignments](https://learn.microsoft.com/en-us/cli/azure/role/assignment?view=azure-cli-latest) · [UAMI federated credential](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation-create-trust-user-assigned-managed-identity)

**Pricing and other**
- [Blob pricing](https://azure.microsoft.com/en-us/pricing/details/storage/blobs/) · [AZ-401 study guide](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/az-401)
