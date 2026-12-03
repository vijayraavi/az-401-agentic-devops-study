# Day 10 (Thu 3 Dec 2026): Deployment strategies, slots and swap, rolling and canary deployment jobs, hotfix path, resiliency, and secretless container deploys

**Domain 3: Design and implement build and release pipelines (35–40%)**
Study-guide bullets covered today, under *Design and implement deployments* ([source](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/az-401)):
- Design a deployment strategy, including blue-green, canary, ring, progressive exposure, feature flags, and A/B testing
- Design a pipeline to ensure that dependency deployments are reliably ordered
- Plan for minimizing downtime during deployments by using load balancing, deployment slot usage and swap, and rolling deployments
- Design a hotfix path plan for responding to high-priority code fixes
- Design and implement a resiliency strategy for deployment
- Implement deployment by using containers, binaries, scripts, and database tasks

Day 9 built the *shape* of a multi-stage pipeline (stages, templates, environments, approvals). Today is about **how the new version reaches users**: which strategy limits the blast radius, how App Service slots and Container Apps revisions give you zero-downtime cut-overs and one-command rollbacks, how a YAML **deployment job** runs lifecycle hooks (`deploy` → `routeTraffic` → `postRouteTraffic` → `on: failure|success`), and how to authenticate the deploy with **workload identity federation / OIDC** instead of secrets ([PLAN.md](../PLAN.md)).

Time box: about 3.5 h (45 min concepts, 2.25 h labs, 20 min cheat sheet + questions).
Lab assets reused from Days 1–9: the Entra-backed Azure DevOps organization and project **`az401-lab`** with its Azure Repos repo **`az401-lab`** (Day 1), the Microsoft-hosted free parallel job (Day 6), the **public** GitHub repo **`vijayraavi/az401-lab-app`** (Day 1, rulesets from Day 4), and the WIF service-connection flow you used on Day 7 ([Day 1](../day-01/lesson.md), [Day 7](../day-07/lesson.md), [Day 9](../day-09/lesson.md)).

> **Cost today (you run everything yourself; nothing was run against your Azure subscription, Azure DevOps org or GitHub repos).** Lab A needs an App Service plan in **Standard (S1) or higher**, because Free and Basic plans have **no deployment slots** (Standard = 5 slots, Premium = 20, Isolated = 20) ([App Service limits](https://learn.microsoft.com/en-us/azure/azure-resource-manager/management/azure-subscription-service-limits)). Retail price in Central India on 3 Dec 2026: **S1 Linux ₹8.18/hour**, S1 Windows ₹10.22/hour, P0v3 Linux ₹7.62/hour, B1 Linux ₹1.67/hour (no slots) ([Azure Retail Prices API](https://prices.azure.com/api/retail/prices), [pricing page](https://azure.microsoft.com/en-us/pricing/details/app-service/linux/)). Slots themselves cost nothing extra ([slots](https://learn.microsoft.com/en-us/azure/app-service/deploy-staging-slots)). A 3-hour lab is about **₹25**; an S1 plan left running for a month is about **₹5,970**, so **run the cleanup the same day**. Lab B uses Container Apps on the **Consumption** plan: the first 180,000 vCPU-seconds, 360,000 GiB-seconds and 2 million requests per subscription per month are free ([Container Apps pricing](https://azure.microsoft.com/en-us/pricing/details/container-apps/)), so expect **₹0**. Total: **≈ ₹25–35** against your ₹8,000 monthly limit.

> **Note on the exam.** The study guide says most questions cover GA features, with preview features possible if commonly used ([study guide](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/az-401)). Today teaches **YAML deployment jobs and environments only** (no Classic release pipelines) and **WIF/OIDC only** (no client secrets). One preview item appears: Container Apps **deployment labels** revision mode ([revisions](https://learn.microsoft.com/en-us/azure/container-apps/revisions)).

---

## 1. Concepts

### 1.1 Today's skills on one map

```mermaid
flowchart LR
    R["Deployments<br/>Day 10"]:::root
    R --> S["STRATEGY<br/>blue-green · canary · ring<br/>progressive exposure · A/B"]:::strat
    R --> F["RELEASE ≠ DEPLOY<br/>feature flags · kill switch<br/>App Configuration"]:::flag
    R --> D["DOWNTIME<br/>slots + swap · traffic %<br/>rolling · revisions"]:::slot
    R --> O["ORDER<br/>dependsOn · DB before app<br/>lockBehavior"]:::order
    R --> H["HOTFIX<br/>hotfix branch · same gates<br/>out-of-order stages"]:::hot
    R --> X["RESILIENCY<br/>health checks · warm-up<br/>on failure rollback"]:::res
    R --> A["ARTIFACT TYPES<br/>containers · binaries<br/>scripts · DB tasks · OIDC"]:::art
    classDef root fill:#2d3436,stroke:#fdcb6e,stroke-width:3px,color:#ffffff
    classDef strat fill:#0984e3,stroke:#074f8a,color:#ffffff
    classDef flag fill:#e84393,stroke:#8e1f58,color:#ffffff
    classDef slot fill:#00b894,stroke:#006b56,color:#ffffff
    classDef order fill:#6c5ce7,stroke:#3d2f9e,color:#ffffff
    classDef hot fill:#d63031,stroke:#7a1414,color:#ffffff
    classDef res fill:#fdcb6e,stroke:#b38a1e,color:#2d3436
    classDef art fill:#e17055,stroke:#8a3b26,color:#ffffff
```

### 1.2 Deployment strategies compared

| Strategy | What happens | Rollback | Azure building blocks | Source |
|---|---|---|---|---|
| **Blue-green** | Two identical environments. Deploy to the idle one (green), test it, then switch **all** traffic. The old one (blue) stays as the fallback | Switch back (seconds) | App Service **slot swap**; Container Apps **labels** `blue`/`green` + `--label-weight` | [slots](https://learn.microsoft.com/en-us/azure/app-service/deploy-staging-slots), [ACA blue-green](https://learn.microsoft.com/en-us/azure/container-apps/blue-green-deployment) |
| **Canary** | Send a **small percentage** of real traffic (or a subset of servers) to the new version, watch health, then increase | Set the canary weight back to 0 | App Service **Traffic %** routing; ACA **traffic splitting** by revision weight; deployment job `strategy: canary` (`increments`) | [slots: route traffic](https://learn.microsoft.com/en-us/azure/app-service/deploy-staging-slots), [ACA traffic splitting](https://learn.microsoft.com/en-us/azure/container-apps/traffic-splitting), [deployment jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/deployment-jobs?view=azure-devops) |
| **Ring / tier-based** | Release to rings of users with **decreasing risk tolerance** (internal → early adopters → broad → everyone). Each ring is usually a stage or region | Stop the rollout before the next ring | Multi-stage pipeline: one stage/environment per ring, with checks between rings | [safe deployment practices](https://learn.microsoft.com/en-us/devops/operate/safe-deployment-practices) |
| **Progressive exposure** | The umbrella idea: expose a release gradually (rings, canary %, flags, user opt-in) and expand only while quality signals stay green | Halt exposure | Rings + traffic % + flags combined | [safe deployment practices](https://learn.microsoft.com/en-us/devops/operate/safe-deployment-practices) |
| **Feature flags** | Ship the code dark, then turn the feature on by **configuration**, per environment, ring, percentage or user group. Decouples *deploy* from *release* | Flip the flag off (**kill switch**), no redeploy | Azure App Configuration feature flags: **Switch**, **Rollout** (percentage, targeting, time window), **Experiment** (variants) | [feature management](https://learn.microsoft.com/en-us/azure/azure-app-configuration/concept-feature-management) |
| **A/B testing** | Compare **two or more variants** on live users and measure which one meets a goal better (an experiment, not a safety mechanism) | End the experiment | App Configuration **Experiment** flags (variants + allocation) with telemetry; or traffic split | [feature management](https://learn.microsoft.com/en-us/azure/azure-app-configuration/concept-feature-management), [safe deployment practices](https://learn.microsoft.com/en-us/devops/operate/safe-deployment-practices) |
| **Rolling** | Replace instances in **batches** on a fixed set of servers; the rest keep serving | Redeploy the previous version batch by batch | Deployment job `strategy: rolling` with `maxParallel` (**VM resources only**) | [deployment jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/deployment-jobs?view=azure-devops) |

Exam hints that follow from the sources above:
- "**Instant** rollback, **zero** downtime, **all users switch at once**" → blue-green (slot swap / label switch).
- "Expose to **5% of users** first and watch metrics" → canary (traffic %) or a **Rollout** feature flag.
- "Turn a misbehaving feature off **without redeploying**" → feature flag (**Switch** kill switch) ([feature management](https://learn.microsoft.com/en-us/azure/azure-app-configuration/concept-feature-management)).
- "Measure which **checkout design** converts better" → A/B testing with an **Experiment** flag ([feature management](https://learn.microsoft.com/en-us/azure/azure-app-configuration/concept-feature-management)).
- "Internal users first, then one region, then everyone" → rings ([safe deployment practices](https://learn.microsoft.com/en-us/devops/operate/safe-deployment-practices)).

```mermaid
flowchart TD
    Q1{"Must a feature be turned off<br/>without a redeploy?"}:::q
    Q1 -- yes --> FF["Feature flag<br/>Switch = kill switch"]:::flag
    Q1 -- no --> Q2{"Comparing variants<br/>against a business metric?"}:::q
    Q2 -- yes --> AB["A/B test<br/>Experiment flag + telemetry"]:::flag
    Q2 -- no --> Q3{"Expose to a small share<br/>of real traffic first?"}:::q
    Q3 -- yes --> CAN["Canary<br/>slot Traffic % · ACA revision weights"]:::can
    Q3 -- no --> Q4{"Distinct user groups or regions<br/>with rising risk?"}:::q
    Q4 -- yes --> RING["Rings<br/>one stage per ring + checks"]:::ring
    Q4 -- no --> Q5{"Fixed set of VMs<br/>updated in batches?"}:::q
    Q5 -- yes --> ROLL["Rolling<br/>strategy: rolling · maxParallel"]:::roll
    Q5 -- no --> BG["Blue-green<br/>slot swap · ACA labels"]:::bg
    classDef q fill:#2d3436,stroke:#fdcb6e,color:#ffffff
    classDef flag fill:#e84393,stroke:#8e1f58,color:#ffffff
    classDef can fill:#fdcb6e,stroke:#b38a1e,color:#2d3436
    classDef ring fill:#6c5ce7,stroke:#3d2f9e,color:#ffffff
    classDef roll fill:#e17055,stroke:#8a3b26,color:#ffffff
    classDef bg fill:#0984e3,stroke:#074f8a,color:#ffffff
```

### 1.3 Azure Pipelines deployment jobs, strategies and lifecycle hooks

A **deployment job** (`- deployment:`) runs steps against an **environment**, records **deployment history** on it, and lets you choose a strategy. It does **not** check out the repo automatically (add `- checkout: self`), and the **Download artifact** step is auto-injected **only in the `deploy` hook** ([deployment jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/deployment-jobs?view=azure-devops)). Referencing an environment that doesn't exist creates it ([deployment jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/deployment-jobs?view=azure-devops)).

| Hook | Purpose (from the docs) | runOnce | rolling | canary |
|---|---|---|---|---|
| `preDeploy` | Initialize resources before deploying | once | once **per batch** | **once** |
| `deploy` | Deploy the app (artifacts auto-downloaded here) | once | per batch | **per increment** |
| `routeTraffic` | Serve traffic to the updated version | once | per batch | per increment |
| `postRouteTraffic` | Monitor health for a defined interval after routing | once | per batch | per increment |
| `on: failure` / `on: success` | Rollback or clean-up / notify | once | once | once |

Source for every row: [deployment jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/deployment-jobs?view=azure-devops). Each hook runs as its own agent job or **server job** (`pool: server`), inheriting the deployment job's pool by default (same doc).

Key strategy facts ([deployment jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/deployment-jobs?view=azure-devops), [jobs.deployment.strategy](https://learn.microsoft.com/en-us/azure/devops/pipelines/yaml-schema/jobs-deployment-strategy?view=azure-pipelines)):
- **runOnce**: every hook once, then `on.success` or `on.failure`. The simplest and the default choice for PaaS targets.
- **rolling**: supported **only for VM resources** in an environment. `maxParallel: 5` or `maxParallel: 25%` controls how many targets update at once; the rolling strategy updates up to five targets per iteration. Known gap: retrying a stage re-runs **all** VMs.
- **canary**: `increments: [10, 20]` → `preDeploy` once, then `deploy`/`routeTraffic`/`postRouteTraffic` per increment; variables `strategy.name`, `strategy.action` (deploy/promote/reject) and `strategy.increment`. The documented traffic-shifting example targets **AKS** with `KubernetesManifest@1`.
- **Output variables** differ per strategy: runOnce `$[dependencies.<job>.outputs['<job>.<step>.<var>']]`, canary `…outputs['<hook>_<increment>.<step>.<var>']`, rolling `…outputs['<hook>_<resource>.<step>.<var>']`.

```mermaid
flowchart LR
    PD["preDeploy<br/>init · backup"]:::pre --> DP["deploy<br/>artifact auto-download<br/>deploy to staging slot"]:::dep
    DP --> RT["routeTraffic<br/>send N% to new version"]:::route
    RT --> PRT["postRouteTraffic<br/>health probes · bake time"]:::post
    PRT -- all hooks passed --> OS["on success<br/>promote · swap · notify"]:::ok
    PRT -- any hook failed --> OF["on failure<br/>route 0% · rollback"]:::bad
    DP -. failure .-> OF
    RT -. failure .-> OF
    classDef pre fill:#636e72,stroke:#2d3436,color:#ffffff
    classDef dep fill:#0984e3,stroke:#074f8a,color:#ffffff
    classDef route fill:#fdcb6e,stroke:#b38a1e,color:#2d3436
    classDef post fill:#6c5ce7,stroke:#3d2f9e,color:#ffffff
    classDef ok fill:#00b894,stroke:#006b56,color:#ffffff
    classDef bad fill:#d63031,stroke:#7a1414,color:#ffffff
```

**One deployment at a time.** An environment's **Exclusive lock** check allows a single run to use the resource; `lockBehavior: sequential` makes every run take its turn, `runLatest` (the default) lets only the newest waiting run proceed. Setting `lockBehavior` on a stage creates a lock for that stage automatically ([approvals and checks](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops)). GitHub's equivalent is a `concurrency:` group with `cancel-in-progress: false` ([concurrency](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency)).

### 1.4 App Service deployment slots and swap

| Fact | Detail | Source |
|---|---|---|
| Tier | Slots need **Standard, Premium or Isolated**. Standard = **5** slots, Premium/Isolated = **20**. You can't scale down to a tier that supports fewer slots than you use | [slots](https://learn.microsoft.com/en-us/azure/app-service/deploy-staging-slots), [limits](https://learn.microsoft.com/en-us/azure/azure-resource-manager/management/azure-subscription-service-limits) |
| Cost | No extra charge for slots; all slots run on the **same plan instances** | [slots](https://learn.microsoft.com/en-us/azure/app-service/deploy-staging-slots), [plans](https://learn.microsoft.com/en-us/azure/app-service/overview-hosting-plans) |
| New slot | Empty content even when you clone configuration; own host name `<app>-<slot>.azurewebsites.net`; Traffic % starts at 0 | [slots](https://learn.microsoft.com/en-us/azure/app-service/deploy-staging-slots) |
| Swap sequence | 1) apply the **target's slot-specific settings** to the source and restart it; 2) warm up every source instance (local cache, `applicationInitialization`, or an HTTP request to `/`); 3) switch routing rules; 4) apply settings to the old production, now in the source slot. The **target stays online** throughout, and a failed restart reverts the swap | [slots](https://learn.microsoft.com/en-us/azure/app-service/deploy-staging-slots) |
| Swapped (move with the code) | Framework version, 32/64-bit, WebSockets, **app settings and connection strings unless marked as slot settings**, handler mappings, public certificates, WebJobs content, hybrid connections, service endpoints, CDN, path mappings | [slots](https://learn.microsoft.com/en-us/azure/app-service/deploy-staging-slots) |
| Not swapped (stick to the slot) | Publishing endpoints, custom domains, non-public certificates/TLS, **scale settings**, WebJobs schedulers, IP restrictions, Always On, diagnostic settings, CORS, **managed identities**, `*_EXTENSION_VERSION`, VNet integration | [slots](https://learn.microsoft.com/en-us/azure/app-service/deploy-staging-slots) |
| Slot setting | Portal **Deployment slot setting** checkbox, or `az webapp config appsettings set --slot-settings KEY=VALUE` | [slots](https://learn.microsoft.com/en-us/azure/app-service/deploy-staging-slots), [az webapp config appsettings](https://learn.microsoft.com/en-us/cli/azure/webapp/config/appsettings?view=azure-cli-latest) |
| **Swap with preview** | Pauses after phase 1 so you can test the source slot **with production settings**: `--action preview` → `--action swap` (complete) or `--action reset` (cancel). Not available when site authentication is enabled in either slot | [slots](https://learn.microsoft.com/en-us/azure/app-service/deploy-staging-slots) |
| **Auto swap** | Every push to the source slot swaps into the target after warm-up. **Not supported on Linux web apps or Web App for Containers** | [slots](https://learn.microsoft.com/en-us/azure/app-service/deploy-staging-slots) |
| Custom warm-up | `WEBSITE_SWAP_WARMUP_PING_PATH` (e.g. `/health`) and `WEBSITE_SWAP_WARMUP_PING_STATUSES` (e.g. `200`). If the code isn't in the list, **the swap is stopped** | [slots](https://learn.microsoft.com/en-us/azure/app-service/deploy-staging-slots) |
| Rollback | Swap the same two slots again immediately | [slots](https://learn.microsoft.com/en-us/azure/app-service/deploy-staging-slots) |
| Canary on slots | `az webapp traffic-routing set --distribution staging=15`; clients are **pinned** by the `x-ms-routing-name` cookie for one hour; opt in/out with `?x-ms-routing-name=staging` or `=self` | [slots](https://learn.microsoft.com/en-us/azure/app-service/deploy-staging-slots), [az webapp traffic-routing](https://learn.microsoft.com/en-us/cli/azure/webapp/traffic-routing?view=azure-cli-latest) |
| Pipeline tasks | `AzureWebApp@1` with `deployToSlotOrASE: true` + `slotName`; `AzureAppServiceManage@0` actions **Swap Slots**, **Start Swap With Preview**, **Complete Swap**, **Cancel Swap** | [AzureWebApp@1](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/azure-web-app-v1?view=azure-pipelines), [AzureAppServiceManage@0](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/azure-app-service-manage-v0?view=azure-pipelines) |

```mermaid
flowchart LR
    subgraph PLAN["App Service plan S1 · same instances"]
        PROD["production slot<br/>v1 · SLOT_LABEL=prod sticky"]:::prod
        STG["staging slot<br/>v2 · SLOT_LABEL=staging sticky"]:::stg
    end
    U["Users<br/>app.azurewebsites.net"]:::user -- "100% minus canary" --> PROD
    U -. "Traffic % canary<br/>or ?x-ms-routing-name=staging" .-> STG
    STG -- "1 apply prod slot settings<br/>2 warm up /health = 200<br/>3 switch routing" --> SW{{"SWAP"}}:::swap
    SW --> PROD
    PROD -. "rollback = swap again" .-> STG
    classDef prod fill:#00b894,stroke:#006b56,color:#ffffff
    classDef stg fill:#0984e3,stroke:#074f8a,color:#ffffff
    classDef user fill:#2d3436,stroke:#fdcb6e,color:#ffffff
    classDef swap fill:#e84393,stroke:#8e1f58,color:#ffffff
```

### 1.5 Container Apps revisions: blue-green and canary for containers

- A **revision** is an immutable snapshot created when you change the revision-scope template (for example the image) ([revisions](https://learn.microsoft.com/en-us/azure/container-apps/revisions)).
- Revision modes: **Single** (default; the new revision takes traffic only once it's ready, and **if it fails traffic stays on the old revision**), **Multiple** (several active revisions, you split traffic), and **Labels** (*deployment labels, preview*) ([revisions](https://learn.microsoft.com/en-us/azure/container-apps/revisions)).
- Traffic splitting: `az containerapp ingress traffic set --revision-weight <rev1>=80 <rev2>=20` or `--label-weight blue=0 green=100`. Weights must total **100%**. `latest=<n>` targets the latest revision ([traffic splitting](https://learn.microsoft.com/en-us/azure/container-apps/traffic-splitting), [az containerapp ingress traffic](https://learn.microsoft.com/en-us/cli/azure/containerapp/ingress/traffic?view=azure-cli-latest)).
- **Trap:** the default ingress rule sends traffic to the *latest* revision. Pin the stable revision by name (`--revision-weight <stable>=100`) **before** a canary, otherwise a new revision takes 100% as soon as it's ready ([traffic splitting](https://learn.microsoft.com/en-us/azure/container-apps/traffic-splitting)).
- **Labels** give a revision a stable URL `https://<app>---<label>.<env-domain>`; move the label to switch. `--revision-suffix <commit>` gives deterministic names `<app>--<suffix>` ([blue-green](https://learn.microsoft.com/en-us/azure/container-apps/blue-green-deployment)).

### 1.6 Feature flags and A/B with Azure App Configuration

| Flag type | Use when | Example | Source |
|---|---|---|---|
| **Switch** | Instant on/off for everyone: kill switch, maintenance mode | Turn `EnableNewCheckout` off when error rates spike, no redeploy | [feature management](https://learn.microsoft.com/en-us/azure/azure-app-configuration/concept-feature-management) |
| **Rollout** | Gradual exposure by **percentage**, **targeting** (users/groups), or **time window**; can carry configuration | 5% → 25% → 50% → 100%, QA group at 100% | same |
| **Experiment** | **A/B testing**: variants + allocation; telemetry and metric scorecards (preview) | `Control` vs `NewDesign` at 50/50 | same |

Feature flags let the code be **deployed** to every ring while the feature is **released** only where the flag is on ([safe deployment practices](https://learn.microsoft.com/en-us/devops/operate/safe-deployment-practices)).

### 1.7 Dependency ordering

- Azure Pipelines: stages run in sequence by default; `dependsOn: [A, B]` makes a stage wait for **all** listed stages, and the default condition is `succeeded()` ([stages](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/stages?view=azure-devops)). Put **shared dependencies first**: database schema → API → front end, each with its own deployment job and environment.
- GitHub Actions: jobs run in parallel unless they declare `needs:`; a needed job's failure skips its dependants ([workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax)).
- Pass values forward (connection names, revision names, versions) with output variables (`stageDependencies…` in Azure Pipelines, `needs.<job>.outputs` in Actions) ([deployment jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/deployment-jobs?view=azure-devops), [pass job outputs](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/pass-job-outputs)).
- Because a slot rollback is "swap back" ([slots](https://learn.microsoft.com/en-us/azure/app-service/deploy-staging-slots)), any database change made *before* the swap must also work with the **previous** app version. Make schema changes additive in the DB stage, and remove old columns only in a later release.
- Prevent two runs overlapping on the same target with an **Exclusive lock** + `lockBehavior` (Azure Pipelines) or `concurrency` (Actions) ([approvals and checks](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops), [concurrency](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency)).

### 1.8 Hotfix path

| Element | Azure DevOps | GitHub | Source |
|---|---|---|---|
| Where the fix starts | `hotfix/*` branch cut from the released commit (or `main` in trunk-based flow), merged back afterwards (Day 4) | same | [Day 4 lesson](../day-04/lesson.md) |
| Same pipeline, same gates | Run the normal multi-stage YAML on the hotfix branch; shorten only the **bake time / canary steps** with a runtime parameter, never skip quality gates | `workflow_dispatch` inputs, same protected environments | [runtime parameters](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/runtime-parameters?view=azure-devops), [deployments and environments](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments) |
| Skip ahead | **Out-of-order stage execution** (Sprint 281): run a later stage before an earlier one finishes or after it failed. Needs the **Manage stage run order** permission; blocked by `isSkippable: false`; the stage `condition` is still evaluated | Re-run only the needed jobs | [Sprint 281](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/sprint-281-update) |
| Emergency approvals | Approvers on the environment still apply. Use a small on-call approver group rather than removing checks | Required reviewers; admins can bypass unless you disallow bypass | [approvals and checks](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops), [deployments and environments](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments) |
| Fastest mitigation | Often **not** a code hotfix: swap back, set canary weight to 0, or flip a feature flag off | same | [slots](https://learn.microsoft.com/en-us/azure/app-service/deploy-staging-slots), [feature management](https://learn.microsoft.com/en-us/azure/azure-app-configuration/concept-feature-management) |

### 1.9 Resiliency strategy for deployments

| Control | What it does | Source |
|---|---|---|
| App Service **Health check** | Pings your path on every instance every minute; an instance that fails (default **10** pings, `WEBSITE_HEALTHCHECK_MAXPINGFAILURES` 2–10) leaves the load balancer; unhealthy for **one hour** → replaced (max one per hour, three per day per plan). Needs 2+ instances to matter; the path should check critical dependencies and return 200 only when warmed up | [health check](https://learn.microsoft.com/en-us/azure/app-service/monitor-instances-health-check) |
| Swap warm-up | `WEBSITE_SWAP_WARMUP_PING_PATH` + `…_STATUSES` stop a swap of an unhealthy build | [slots](https://learn.microsoft.com/en-us/azure/app-service/deploy-staging-slots) |
| `postRouteTraffic` + `on: failure` | Probe after routing; any failure runs your rollback hook | [deployment jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/deployment-jobs?view=azure-devops) |
| **Query Azure Monitor alerts** check | Gate the next stage/ring on open alerts after a canary | [approvals and checks](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops) |
| GitHub custom deployment protection rules | GitHub Apps (observability, change management) approve or reject a deployment; up to **6** rules enabled per environment | [deployments and environments](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments) |
| Container Apps single-revision mode | A failed new revision never receives traffic | [revisions](https://learn.microsoft.com/en-us/azure/container-apps/revisions) |
| Rollback options | Slot: swap back. ACA: weight back to the stable revision. Flags: turn off. VMs: `on: failure` restore | sources above |

### 1.10 Deploying containers, binaries, scripts and database tasks

| Artifact | Azure Pipelines (YAML) | GitHub Actions | Source |
|---|---|---|---|
| Binaries / zip to App Service | `AzureWebApp@1` (`appType: webAppLinux`, `package`, `deployToSlotOrASE`, `slotName`) | `azure/webapps-deploy` after `azure/login` | [AzureWebApp@1](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/azure-web-app-v1?view=azure-pipelines), [deploy with GitHub Actions](https://learn.microsoft.com/en-us/azure/app-service/deploy-github-actions) |
| Containers to Container Apps | `AzureContainerApps@1` or `AzureCLI@2` with `az containerapp update` | `azure/login@v3` + `az containerapp update`, or `azure/container-apps-deploy-action` | [AzureContainerApps@1](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/azure-container-apps-v1?view=azure-pipelines), [ACA + GitHub Actions](https://learn.microsoft.com/en-us/azure/container-apps/github-actions) |
| Containers to AKS | `KubernetesManifest@1` (supports `strategy: canary`, `percentage`) | `azure/k8s-deploy` | [deployment jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/deployment-jobs?view=azure-devops) |
| Scripts | `AzureCLI@2` (`scriptType: bash|pscore`, inline or file) using a service connection | `run:` steps after `azure/login` | [AzureCLI@2](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/azure-cli-v2?view=azure-pipelines) |
| Database | `SqlAzureDacpacDeployment@1`: deploy a **DACPAC** or run **SQLCMD** scripts against Azure SQL | `azure/sql-action` | [SqlAzureDacpacDeployment@1](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/sql-azure-dacpac-deployment-v1?view=azure-pipelines) |

Example DB stage (reference only, not run in today's lab because it needs an Azure SQL database):

```yaml
# Reference: DB stage that must finish before the app stage (dependsOn on the app stage).
- stage: DB
  jobs:
  # Deployment job = history recorded on the 'az401-sql-prod' environment.
  - deployment: Schema
    environment: az401-sql-prod
    pool: { vmImage: windows-latest }
    strategy:
      runOnce:
        deploy:
          steps:
          # Publishes the DACPAC built earlier; Entra auth through the WIF service connection.
          - task: SqlAzureDacpacDeployment@1
            inputs:
              azureSubscription: sc-az401-day10
              AuthenticationType: servicePrincipal
              ServerName: sql-az401.database.windows.net
              DatabaseName: appdb
              deployType: DacpacTask
              DacpacFile: $(Pipeline.Workspace)/drop/appdb.dacpac
```

### 1.11 Secretless deployment identity

- **Azure DevOps**: an Azure Resource Manager service connection with **workload identity federation** (App registration automatic, or a managed identity) needs no secret ([connect to Azure](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/connect-to-azure?view=azure-devops)). New WIF connections use the **Microsoft Entra issuer**; the older Azure DevOps issuer (`https://vstoken.dev.azure.com`) retires on **1 July 2027**, and the connection list flags connections that need **Update** ([Sprint 276](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/sprint-276-update)).
- **GitHub Actions**: `azure/login@v3` with `client-id`, `tenant-id`, `subscription-id` and job permission `id-token: write`; v2 is now maintenance-only ([azure/login](https://github.com/Azure/login), [OIDC with Azure](https://learn.microsoft.com/en-us/azure/developer/github/connect-from-azure-openid-connect)). These three IDs aren't secrets; today's lab stores them as **variables**.
- The federated credential's **subject** must match the token: `…:environment:<name>` for jobs that use an environment, `…:ref:refs/heads/<branch>` otherwise ([GitHub OIDC reference](https://docs.github.com/en/actions/reference/security/oidc)).
- **Immutable subject claims**: repositories created after **15 July 2026** (and repos that opt in) use `repo:OWNER@OWNER_ID/REPO@REPO_ID:…`. Your `az401-lab-app` repo was created on 26 Nov 2026, so its prefix is `repo:vijayraavi@11045643/az401-lab-app@1473385359` (read live from `GET /repos/{owner}/{repo}/actions/oidc/customization/sub` on 3 Dec 2026) ([GitHub OIDC reference](https://docs.github.com/en/actions/reference/security/oidc), [azure/login README](https://github.com/Azure/login)). An old name-only subject gives `AADSTS700213` ([azure/login README](https://github.com/Azure/login)).
- A **user-assigned managed identity** can hold the federated credential, so you don't need an app registration ([UAMI federated credential](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation-create-trust-user-assigned-managed-identity)).

### 1.12 Authoring deployment YAML with Copilot and agents

- Ask Copilot (agent mode, Copilot CLI or **Copilot in the cloud**, available to paid Copilot plans from 28 Oct 2026) to draft the deployment job or workflow, then review it in a PR ([Copilot on GitHub.com](https://docs.github.com/en/copilot/concepts/copilot-surfaces/copilot-on-github)). Keep Day 9's path-specific instructions (least-privilege `permissions`, pinned actions, `timeout-minutes`) so drafts follow your rules ([GitHub Actions helper](https://docs.github.com/en/copilot/tutorials/customization-library/custom-instructions/github-actions-helper)).
- Good prompts name the **strategy**, the **health signal**, the **rollback action** and the **identity** ("runOnce deployment job, deploy to `staging` slot, route 20%, probe `/health` 10×, on failure clear routing, on success swap, WIF service connection `sc-az401-day10`").
- **GitHub Agentic Workflows** (GA 28 Oct 2026) fit *around* deterministic deploys, for example a read-only workflow that summarises a failed deployment and opens an issue through `safe-outputs` ([GA changelog](https://github.blog/changelog/2026-10-28-github-agentic-workflows-generally-available/), [safe outputs](https://github.github.com/gh-aw/reference/safe-outputs/)). Keep the actual swap/traffic shift in normal YAML with environment protection.

### 1.13 What changed recently (teach current features only)

| When | Change | Source |
|---|---|---|
| 23 Apr 2026 → 15 Jul 2026 | GitHub OIDC **immutable subject claims**; default for repos created after 15 Jul 2026 | [changelog](https://github.blog/changelog/2026-04-23-immutable-subject-claims-for-github-actions-oidc-tokens/), [OIDC reference](https://docs.github.com/en/actions/reference/security/oidc) |
| 2026 | `azure/login` **v3** supported, v2 maintenance-only, v1 EOL | [azure/login](https://github.com/Azure/login) |
| Sprint 276 | WIF: Azure DevOps issuer deprecated (retires 1 Jul 2027); Entra issuer default | [Sprint 276](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/sprint-276-update) |
| Sprint 281 | **Out-of-order stage execution** (hotfix skip-ahead), Manage stage run order permission | [Sprint 281](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/sprint-281-update) |
| 2026 | Container Apps **deployment labels** revision mode (preview) | [revisions](https://learn.microsoft.com/en-us/azure/container-apps/revisions) |
| 28 Oct 2026 | GitHub Agentic Workflows GA; Copilot in the cloud for paid plans | [changelog](https://github.blog/changelog/2026-10-28-github-agentic-workflows-generally-available/), [Copilot on GitHub.com](https://docs.github.com/en/copilot/concepts/copilot-surfaces/copilot-on-github) |

---
## 2. Hands-on labs (about 2.25 h, ≈ ₹25–35 Azure spend)

| Lab | What you build | Platform | Cost |
|---|---|---|---|
| A | Linux web app on an **S1** plan with a **staging slot**, sticky slot settings, health check and swap warm-up. A 3-stage YAML pipeline (Build → DB script → Deploy) whose **deployment job** deploys to `staging`, routes a **canary %** of production traffic, probes `/health`, then **swaps** on success or **clears routing** on failure. Then swap with preview, rollback by swap, and a hotfix run | Azure DevOps + Azure | ≈ ₹8.18/hour while the S1 plan exists (≈ ₹25 for 3 h) |
| B | Container image to **GHCR**, deployed to **Azure Container Apps** (multiple-revision mode) by GitHub Actions with **OIDC** (`azure/login@v3`, user-assigned managed identity, immutable subject claims): 20% canary → probe → **required-reviewer** promotion → 100%, plus an automatic rollback | GitHub + Azure | ₹0 inside the Consumption free grant |
| C (optional) | Feature-flag **kill switch** in App Configuration (Free tier) + Copilot prompts for deployment YAML | Azure + Copilot | ₹0 (Free tier) |

### Prerequisites

#### Accounts and licences

| Item | Requirement | Used in |
|---|---|---|
| **Azure** | Your MCT subscription (₹8,000/month spending limit) with **Owner**, or **Contributor + User Access Administrator**, so you can create resources and one role assignment ([role assignments](https://learn.microsoft.com/en-us/cli/azure/role/assignment?view=azure-cli-latest)) | A, B, C |
| **Azure DevOps** | Your Entra-backed org, **Basic** access, project `az401-lab` with Azure Repos repo `az401-lab` (Day 1), and the **Microsoft-hosted free parallel job** (1 job, 60 min/run, 1,800 min/month) ([parallel jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/licensing/concurrent-jobs?view=azure-devops)) | A |
| **GitHub** | `vijayraavi` on **GitHub Pro**, owner of the **public** repo `az401-lab-app`. On Free/Pro, required reviewers only work on **public** repos ([deployments and environments](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments)); standard runners are free in public repos ([Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions)). Public GHCR packages can be pulled **anonymously** ([package visibility](https://docs.github.com/en/packages/learn-github-packages/configuring-a-packages-access-control-and-visibility)) | B |
| **Copilot** | Copilot Pro (yours) for the optional prompts | C |

#### Tools and minimum versions

| Tool | Version | Why |
|---|---|---|
| PowerShell | **7.4+** (`pwsh`) on Windows, or bash on Ubuntu 22.04/24.04 | All commands come in both flavours |
| Azure CLI | **2.93.0** or later (the version whose help pages were checked for today's flags). `az containerapp` needs the `containerapp` extension ([az containerapp](https://learn.microsoft.com/en-us/cli/azure/containerapp?view=azure-cli-latest)) and `az pipelines` needs `azure-devops` ([az pipelines](https://learn.microsoft.com/en-us/cli/azure/pipelines?view=azure-cli-latest)) | Azure + Azure DevOps |
| Git | 2.40+ | Branches, commits, pushes |
| GitHub CLI `gh` | **2.90+** | Environments, variables, runs, OIDC settings |
| Node.js | **24 LTS** | Local `npm test` (the built-in `node --test` runner) |
| curl (both OSes) and jq (bash only) | curl 8+, jq 1.6+ | Probing endpoints, JSON in bash |
| Docker | **Not needed**. GitHub's runner builds the image | B |

#### Permissions and roles

| Where | Role / permission | Needed for |
|---|---|---|
| Azure subscription | Create resource group, App Service plan/app/slot, Container Apps environment/app, user-assigned identity; create **one** role assignment (Contributor on `rg-az401-day10` for the GitHub identity) | A, B |
| Azure DevOps `az401-lab` | **Project Administrators** (you): create the service connection, pipeline, pipeline variables, environments | A |
| Microsoft Entra ID | Permission to let Azure DevOps create an **app registration** for the WIF service connection (the *automatic* option). If your tenant blocks app registrations, choose **Managed identity** as the identity type instead ([connect to Azure](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/connect-to-azure?view=azure-devops)) | A |
| GitHub `az401-lab-app` | **Admin** (owner): environments, variables, packages ([manage environments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)) | B |

#### Sign-in and environment

Sign in once per shell:
- `az login`, then pick the MCT subscription (`az account set --subscription <id>`).
- `gh auth login --scopes repo,workflow`. The `workflow` scope lets you push workflow files.
- `git config --global user.name/user.email` if not set yet.

Then set the lab-wide **environment variables** in the verify block. Every later command uses them, so **keep the same shell** or re-run the variable lines.

| Variable (PowerShell / bash) | Value |
|---|---|
| `$env:ORG` / `ORG` | Your Azure DevOps org name |
| `$env:PROJ` / `PROJ` | `az401-lab` |
| `$env:GH_REPO` / `GH_REPO` | `vijayraavi/az401-lab-app` |
| `$env:WORK` / `WORK` | `~/az401-day10` (work folder) |
| `$env:LOC` / `LOC` | `centralindia` |
| `$env:RG` / `RG` | `rg-az401-day10` (everything Azure lives here, so cleanup is one command) |
| `$env:SUFFIX` / `SUFFIX` | 5 random lowercase letters/digits (global names must be unique) |
| `$env:PLAN`, `$env:WEBAPP` / `PLAN`, `WEBAPP` | `asp-az401-d10`, `app-az401-d10-<suffix>` |
| `$env:SC`, `$env:PIPE`, `$env:ADO_BRANCH` / `SC`, `PIPE`, `ADO_BRANCH` | `sc-az401-day10`, `az401-day10-deploy`, `day10-deploy` |
| `$env:ACA_ENV`, `$env:ACA_APP`, `$env:UAMI` / `ACA_ENV`, `ACA_APP`, `UAMI` | `cae-az401-d10`, `ca-az401-d10`, `id-az401-d10-gh` |
| `$env:GH_BRANCH`, `$env:IMAGE` / `GH_BRANCH`, `IMAGE` | `day10-containers`, `ghcr.io/vijayraavi/az401-day10-web` |

#### Earlier lab outputs this day depends on

| Dependency | From | Used in |
|---|---|---|
| ADO org + project `az401-lab`, Azure Repos repo `az401-lab`, `az devops` defaults | Day 1 | A |
| Microsoft-hosted free parallel job working | Day 6 | A |
| WIF service-connection flow (portal) | Day 7 Step 3 (same clicks, new name and scope) | A |
| Deployment jobs, environments, runtime parameters, `${{ if }}` | Day 9 | A |
| Public repo `vijayraavi/az401-lab-app` (rulesets only protect `main`; today uses a branch) | Day 1, Day 4 | B |
| Day 9 cleanup done (no `day9-*` environments or branches left) | Day 9 | A, B |

#### Verify prerequisites

**PowerShell**
```powershell
# Lab-wide environment variables. Replace <org> with your Azure DevOps org; SUFFIX gets 5 random lowercase characters.
$env:ORG = "<org>"; $env:PROJ = "az401-lab"; $env:GH_REPO = "vijayraavi/az401-lab-app"; $env:WORK = "$HOME/az401-day10"; $env:LOC = "centralindia"; $env:RG = "rg-az401-day10"
$env:SUFFIX = -join ((97..122) + (48..57) | Get-Random -Count 5 | ForEach-Object { [char]$_ })
# Names created today (also used in cleanup).
$env:PLAN = "asp-az401-d10"; $env:WEBAPP = "app-az401-d10-$env:SUFFIX"; $env:SC = "sc-az401-day10"; $env:PIPE = "az401-day10-deploy"; $env:ADO_BRANCH = "day10-deploy"
$env:ACA_ENV = "cae-az401-d10"; $env:ACA_APP = "ca-az401-d10"; $env:UAMI = "id-az401-d10-gh"; $env:GH_BRANCH = "day10-containers"; $env:IMAGE = "ghcr.io/vijayraavi/az401-day10-web"
# Write the names down: you need the same SUFFIX if you open a new shell.
Get-ChildItem env: | Where-Object Name -in "SUFFIX", "WEBAPP", "RG" | Format-Table Name, Value
# Tool versions.
$PSVersionTable.PSVersion; az version --query '{cli:"azure-cli", ext:extensions}' -o json; git --version; gh --version; node --version
# Extensions used today (install or upgrade).
az extension add --name azure-devops --upgrade --only-show-errors; az extension add --name containerapp --upgrade --only-show-errors
# Signed-in subscription (expect your MCT subscription) and providers for App Service and Container Apps.
az account show --query "{name:name, id:id, user:user.name}" -o table
az provider register --namespace Microsoft.Web; az provider register --namespace Microsoft.App
# Node 24 runtime is offered for Linux web apps.
az webapp list-runtimes --os linux --query "[?contains(@, 'NODE')]" -o tsv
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
# Lab-wide environment variables. Replace <org> with your Azure DevOps org; SUFFIX gets 5 random lowercase characters.
export ORG="<org>" PROJ=az401-lab GH_REPO=vijayraavi/az401-lab-app WORK="$HOME/az401-day10" LOC=centralindia RG=rg-az401-day10
export SUFFIX=$(tr -dc 'a-z0-9' </dev/urandom | head -c 5)
# Names created today (also used in cleanup).
export PLAN=asp-az401-d10 WEBAPP="app-az401-d10-$SUFFIX" SC=sc-az401-day10 PIPE=az401-day10-deploy ADO_BRANCH=day10-deploy
export ACA_ENV=cae-az401-d10 ACA_APP=ca-az401-d10 UAMI=id-az401-d10-gh GH_BRANCH=day10-containers IMAGE=ghcr.io/vijayraavi/az401-day10-web
# Write the names down: you need the same SUFFIX if you open a new shell.
echo "SUFFIX=$SUFFIX WEBAPP=$WEBAPP RG=$RG"
# Tool versions.
az version --query '{cli:"azure-cli", ext:extensions}' -o json; git --version; gh --version; node --version; jq --version
# Extensions used today (install or upgrade).
az extension add --name azure-devops --upgrade --only-show-errors; az extension add --name containerapp --upgrade --only-show-errors
# Signed-in subscription (expect your MCT subscription) and providers for App Service and Container Apps.
az account show --query "{name:name, id:id, user:user.name}" -o table
az provider register --namespace Microsoft.Web; az provider register --namespace Microsoft.App
# Node 24 runtime is offered for Linux web apps.
az webapp list-runtimes --os linux --query "[?contains(@, 'NODE')]" -o tsv
# Azure DevOps defaults + the Day 1 repo.
az devops configure --defaults organization="https://dev.azure.com/$ORG" project="$PROJ"
az repos show --repository az401-lab --query "{name:name, defaultBranch:defaultBranch}" -o table
# GitHub: signed in with workflow scope, repo is public, and its OIDC subject prefix (immutable format expected).
gh auth status
gh repo view "$GH_REPO" --json visibility,defaultBranchRef
gh api "repos/$GH_REPO/actions/oidc/customization/sub"
```

**Expected result:**
- PowerShell 7.4+, `azure-cli` 2.93+ with `azure-devops` and `containerapp` listed, Node `v24.x`.
- Your MCT subscription name. The provider commands return without error (registration can take a minute).
- A list that includes `NODE:24-lts` (if your CLI prints a different spelling, use that exact string in Lab A Step 1).
- Repo `az401-lab` with default branch `refs/heads/main`.
- `"visibility":"PUBLIC"` and an OIDC response like `{"use_default":true,"use_immutable_subject":true,"sub_claim_prefix":"repo:vijayraavi@11045643/az401-lab-app@1473385359"}` (the values read on 3 Dec 2026) ([REST: OIDC](https://docs.github.com/en/rest/actions/oidc)).

**Common errors:**
- `az devops` asks for login: run `az login` again.
- `list-runtimes` shows no Node 24: pick the newest `NODE:*-lts` it lists and use it in Lab A Step 1.
- `gh auth status` lacks `workflow`: `gh auth refresh -s workflow`.

---
### Lab A: Azure DevOps: slot canary + swap with a YAML deployment job (75 min, ≈ ₹25)

**Lab-specific prerequisites:** the verify block passed in this shell. You can push to Azure Repos `az401-lab`. Work folder `~/az401-day10`.

```mermaid
flowchart LR
    B["Build<br/>npm test · version.txt<br/>app.zip artifact"]:::build --> DB["DB<br/>deployment job<br/>additive schema script"]:::db
    B --> DEP
    DB --> DEP["Deploy_Prod · lockBehavior sequential<br/>deployment job runOnce"]:::dep
    DEP --> H1["deploy<br/>AzureWebApp@1 → staging slot<br/>smoke test /"]:::hook
    H1 --> H2["routeTraffic<br/>staging = canaryPercent %"]:::route
    H2 --> H3["postRouteTraffic<br/>10 × /health?x-ms-routing-name=staging"]:::post
    H3 --> OK["on success<br/>clear routing · Swap Slots"]:::ok
    H3 --> KO["on failure<br/>clear routing = rollback"]:::bad
    classDef build fill:#0984e3,stroke:#074f8a,color:#ffffff
    classDef db fill:#6c5ce7,stroke:#3d2f9e,color:#ffffff
    classDef dep fill:#2d3436,stroke:#fdcb6e,color:#ffffff
    classDef hook fill:#00cec9,stroke:#008080,color:#2d3436
    classDef route fill:#fdcb6e,stroke:#b38a1e,color:#2d3436
    classDef post fill:#a29bfe,stroke:#5f4fd1,color:#2d3436
    classDef ok fill:#00b894,stroke:#006b56,color:#ffffff
    classDef bad fill:#d63031,stroke:#7a1414,color:#ffffff
```

#### Step 1: Create the S1 plan, the web app, the staging slot and the slot settings

**Goal:** `rg-az401-day10` with a Linux **S1** plan, web app `$WEBAPP` (Node 24), slot `staging`, health check `/health`, swap warm-up on `/health` = 200, and a **sticky** `SLOT_LABEL` per slot.
**Why:** *Plan for minimizing downtime … deployment slot usage and swap*. Slots need Standard or higher ([slots](https://learn.microsoft.com/en-us/azure/app-service/deploy-staging-slots)). Health check takes bad instances out of rotation ([health check](https://learn.microsoft.com/en-us/azure/app-service/monitor-instances-health-check)). The warm-up settings stop a swap of an unhealthy build, and slot settings show what does and doesn't swap ([slots](https://learn.microsoft.com/en-us/azure/app-service/deploy-staging-slots)).

**PowerShell**
```powershell
# Resource group for everything today (one-command cleanup later).
az group create --name $env:RG --location $env:LOC -o table
# Linux App Service plan, S1 = cheapest Standard tier (5 slots). Billing starts now (≈ ₹8.18/hour).
az appservice plan create --name $env:PLAN --resource-group $env:RG --is-linux --sku S1 -o table
# Web app on Node 24 with an explicit startup command; basic-auth publishing stays disabled (default for new apps).
az webapp create --name $env:WEBAPP --resource-group $env:RG --plan $env:PLAN --runtime "NODE:24-lts" --startup-file "node server.js" --query defaultHostName -o tsv
# App settings on production: GREETING swaps with the code; SLOT_LABEL is a slot setting (sticky).
az webapp config appsettings set --name $env:WEBAPP --resource-group $env:RG --settings GREETING=hello-v1 WEBSITE_SWAP_WARMUP_PING_PATH=/health WEBSITE_SWAP_WARMUP_PING_STATUSES=200 -o none
az webapp config appsettings set --name $env:WEBAPP --resource-group $env:RG --slot-settings SLOT_LABEL=prod -o none
# Health check path on production (pinged every minute on each instance).
az webapp config set --name $env:WEBAPP --resource-group $env:RG --generic-configurations healthCheckPath=/health -o none
# Staging slot, cloning production's configuration (settings + startup command); content starts empty.
az webapp deployment slot create --name $env:WEBAPP --resource-group $env:RG --slot staging --configuration-source $env:WEBAPP -o table
# Give the staging slot its own sticky label and the same health check path.
az webapp config appsettings set --name $env:WEBAPP --resource-group $env:RG --slot staging --slot-settings SLOT_LABEL=staging -o none
az webapp config set --name $env:WEBAPP --resource-group $env:RG --slot staging --generic-configurations healthCheckPath=/health -o none
# Check: two slots, and which settings are sticky (slotSetting = true).
az webapp deployment slot list --name $env:WEBAPP --resource-group $env:RG --query "[].{slot:name, host:defaultHostName, state:state}" -o table
az webapp config appsettings list --name $env:WEBAPP --resource-group $env:RG --slot staging --query "[].{name:name, value:value, sticky:slotSetting}" -o table
```

**Ubuntu (bash)**
```bash
# Resource group for everything today (one-command cleanup later).
az group create --name "$RG" --location "$LOC" -o table
# Linux App Service plan, S1 = cheapest Standard tier (5 slots). Billing starts now (≈ ₹8.18/hour).
az appservice plan create --name "$PLAN" --resource-group "$RG" --is-linux --sku S1 -o table
# Web app on Node 24 with an explicit startup command; basic-auth publishing stays disabled (default for new apps).
az webapp create --name "$WEBAPP" --resource-group "$RG" --plan "$PLAN" --runtime "NODE:24-lts" --startup-file "node server.js" --query defaultHostName -o tsv
# App settings on production: GREETING swaps with the code; SLOT_LABEL is a slot setting (sticky).
az webapp config appsettings set --name "$WEBAPP" --resource-group "$RG" --settings GREETING=hello-v1 WEBSITE_SWAP_WARMUP_PING_PATH=/health WEBSITE_SWAP_WARMUP_PING_STATUSES=200 -o none
az webapp config appsettings set --name "$WEBAPP" --resource-group "$RG" --slot-settings SLOT_LABEL=prod -o none
# Health check path on production (pinged every minute on each instance).
az webapp config set --name "$WEBAPP" --resource-group "$RG" --generic-configurations healthCheckPath=/health -o none
# Staging slot, cloning production's configuration (settings + startup command); content starts empty.
az webapp deployment slot create --name "$WEBAPP" --resource-group "$RG" --slot staging --configuration-source "$WEBAPP" -o table
# Give the staging slot its own sticky label and the same health check path.
az webapp config appsettings set --name "$WEBAPP" --resource-group "$RG" --slot staging --slot-settings SLOT_LABEL=staging -o none
az webapp config set --name "$WEBAPP" --resource-group "$RG" --slot staging --generic-configurations healthCheckPath=/health -o none
# Check: two slots, and which settings are sticky (slotSetting = true).
az webapp deployment slot list --name "$WEBAPP" --resource-group "$RG" --query "[].{slot:name, host:defaultHostName, state:state}" -o table
az webapp config appsettings list --name "$WEBAPP" --resource-group "$RG" --slot staging --query "[].{name:name, value:value, sticky:slotSetting}" -o table
```

**Expected result:** the plan shows `S1`/`Standard`; the app prints a host name like `app-az401-d10-xxxxx.azurewebsites.net` (newer apps may get a longer unique host name, which is why later steps read `defaultHostName` instead of guessing it); the slot list shows `staging` with host `app-az401-d10-xxxxx-staging…`; the staging settings list `SLOT_LABEL=staging` with `sticky: True`, while `GREETING` and both warm-up settings show `False` (they were cloned and will swap) ([az appservice plan](https://learn.microsoft.com/en-us/cli/azure/appservice/plan?view=azure-cli-latest), [az webapp](https://learn.microsoft.com/en-us/cli/azure/webapp?view=azure-cli-latest), [az webapp deployment slot](https://learn.microsoft.com/en-us/cli/azure/webapp/deployment/slot?view=azure-cli-latest), [az webapp config](https://learn.microsoft.com/en-us/cli/azure/webapp/config?view=azure-cli-latest)).
**Portal path:** **App Services → `$WEBAPP` → Deployment → Deployment slots** (Traffic % column) and **Settings → Environment variables** (the *Deployment slot setting* column) ([slots](https://learn.microsoft.com/en-us/azure/app-service/deploy-staging-slots)).
**Common errors:**
- `The pricing tier 'S1' is not allowed` or a quota error in Central India: try `--location southindia` for the whole group, or `--sku P0V3` (≈ ₹7.62/hour, 20 slots).
- `Linux Runtime 'NODE|24-lts' is not supported`: use the exact string from `az webapp list-runtimes --os linux`.
- `Cannot create more than 0 slot(s)`: the plan is Free/Basic. Scale it up with `az appservice plan update --sku S1`.

#### Step 2: Workload identity federation service connection scoped to the resource group

**Goal:** Service connection `sc-az401-day10` (Azure Resource Manager → **App registration (automatic)** → **Workload identity federation**, scope `rg-az401-day10`) that only this pipeline may use.
**Why:** *Secretless auth* for deployment tasks. WIF stores no secret, and the automatic option grants the identity access to the chosen scope ([connect to Azure](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/connect-to-azure?view=azure-devops)). New connections use the Microsoft Entra issuer ([Sprint 276](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/sprint-276-update)).

**Portal path:** **Project settings → Service connections → New service connection → Azure Resource Manager → Next → Identity type: App registration (automatic) · Credential: Workload identity federation → Scope level: Subscription → your MCT subscription → Resource group: `rg-az401-day10` → Service connection name: `sc-az401-day10` → leave *Grant access permission to all pipelines* unchecked → Save** ([connect to Azure](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/connect-to-azure?view=azure-devops)).

**PowerShell**
```powershell
# Confirm the scheme is WorkloadIdentityFederation and the scope is your resource group.
az devops service-endpoint list --query "[?name=='$env:SC'].{name:name, scheme:authorization.scheme, scope:authorization.parameters.scope, ready:isReady}" -o table
# The app (client) ID behind it, then its role assignments (expect Contributor on rg-az401-day10 only).
$scAppId = az devops service-endpoint list --query "[?name=='$env:SC'].authorization.parameters.serviceprincipalid | [0]" -o tsv
az role assignment list --assignee $scAppId --all --query "[].{role:roleDefinitionName, scope:scope}" -o table
```

**Ubuntu (bash)**
```bash
# Confirm the scheme is WorkloadIdentityFederation and the scope is your resource group.
az devops service-endpoint list --query "[?name=='$SC'].{name:name, scheme:authorization.scheme, scope:authorization.parameters.scope, ready:isReady}" -o table
# The app (client) ID behind it, then its role assignments (expect Contributor on rg-az401-day10 only).
SC_APP_ID=$(az devops service-endpoint list --query "[?name=='$SC'].authorization.parameters.serviceprincipalid | [0]" -o tsv)
az role assignment list --assignee "$SC_APP_ID" --all --query "[].{role:roleDefinitionName, scope:scope}" -o table
```

**Expected result:** `scheme = WorkloadIdentityFederation`, scope ending in `/resourceGroups/rg-az401-day10`, `ready = True`; one role assignment, **Contributor** on the resource group ([az devops service-endpoint](https://learn.microsoft.com/en-us/cli/azure/devops/service-endpoint?view=azure-cli-latest)).
**Common errors:** `AADSTS700223` or a creation error: WIF or app registrations are blocked in your tenant. Use **Identity type: Managed identity** instead ([troubleshoot WIF](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/troubleshoot-workload-identity?view=azure-devops)). Empty app ID: open the service connection → **Manage App registration** and copy the Application (client) ID.

#### Step 3: App code and the 3-stage pipeline on branch `day10-deploy`

**Goal:** Azure Repos branch `day10-deploy` with `day10/` (a dependency-free Node app with `/` and `/health`, three unit tests) and `day10/azure-pipelines.yml`.
**Why:** *Implement deployment by using … binaries, scripts, and database tasks* and *dependency deployments are reliably ordered*: build once, run the DB script stage first, then a **deployment job** with lifecycle hooks ([deployment jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/deployment-jobs?view=azure-devops), [stages](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/stages?view=azure-devops)).

**PowerShell**
```powershell
# Work folder + clone of the Day 1 Azure Repos repo (Git Credential Manager signs you in), then the lab branch.
New-Item -ItemType Directory -Force -Path $env:WORK | Out-Null; Set-Location $env:WORK
git clone "https://dev.azure.com/$env:ORG/$env:PROJ/_git/az401-lab" ado
Set-Location "$env:WORK/ado"; git switch -c $env:ADO_BRANCH
# App folder with a test subfolder.
New-Item -ItemType Directory -Force -Path day10/test | Out-Null
# package.json: "npm start" runs the server, "npm test" runs Node's built-in test runner (finds *.test.js).
Set-Content -Path day10/package.json -Value @'
{ "name": "az401-day10", "version": "1.0.0", "private": true, "type": "module",
  "scripts": { "start": "node server.js", "test": "node --test" } }
'@
# lib.js: pure functions (health code, info payload) that the tests cover.
Set-Content -Path day10/lib.js -Value @'
export const GREETING = "hello";
export function healthCode(broken) { return broken ? 500 : 200; }
export function info(env, version) {
  return { app: "az401-day10", version, greeting: env.GREETING ?? GREETING, slot: env.SLOT_LABEL ?? "n/a" };
}
'@
# server.js: / returns version + greeting + sticky slot label; /health returns 500 if a BROKEN file was packaged.
Set-Content -Path day10/server.js -Value @'
import http from "node:http";
import fs from "node:fs";
import { healthCode, info } from "./lib.js";
const file = (n) => new URL(n, import.meta.url);
const broken = fs.existsSync(file("BROKEN"));
const version = process.env.APP_VERSION ?? (fs.existsSync(file("version.txt")) ? fs.readFileSync(file("version.txt"), "utf8").trim() : "dev");
http.createServer((req, res) => {
  const isHealth = req.url.startsWith("/health");
  const code = isHealth ? healthCode(broken) : 200;
  res.writeHead(code, { "content-type": "application/json" });
  res.end(JSON.stringify(isHealth ? { status: code === 200 ? "ok" : "unhealthy", version } : info(process.env, version)));
}).listen(process.env.PORT ?? 8080, () => console.log(`az401-day10 ${version} listening`));
'@
# Three unit tests.
Set-Content -Path day10/test/lib.test.js -Value @'
import { test } from "node:test";
import assert from "node:assert/strict";
import { healthCode, info } from "../lib.js";
test("healthy build returns 200", () => assert.equal(healthCode(false), 200));
test("broken build returns 500", () => assert.equal(healthCode(true), 500));
test("info shows the sticky slot label", () => assert.equal(info({ SLOT_LABEL: "prod" }, "1").slot, "prod"));
'@
# Run the tests locally (expect: pass 3).
Push-Location day10; npm test; Pop-Location
# Open the pipeline file in VS Code; paste the YAML shown below and save.
code day10/azure-pipelines.yml
```

**Ubuntu (bash)**
```bash
# Work folder + clone of the Day 1 Azure Repos repo (Git Credential Manager signs you in), then the lab branch.
mkdir -p "$WORK" && cd "$WORK"
git clone "https://dev.azure.com/$ORG/$PROJ/_git/az401-lab" ado
cd "$WORK/ado" && git switch -c "$ADO_BRANCH"
# App folder with a test subfolder.
mkdir -p day10/test
# package.json: "npm start" runs the server, "npm test" runs Node's built-in test runner (finds *.test.js).
cat > day10/package.json <<'JSON'
{ "name": "az401-day10", "version": "1.0.0", "private": true, "type": "module",
  "scripts": { "start": "node server.js", "test": "node --test" } }
JSON
# lib.js: pure functions (health code, info payload) that the tests cover.
cat > day10/lib.js <<'JS'
export const GREETING = "hello";
export function healthCode(broken) { return broken ? 500 : 200; }
export function info(env, version) {
  return { app: "az401-day10", version, greeting: env.GREETING ?? GREETING, slot: env.SLOT_LABEL ?? "n/a" };
}
JS
# server.js: / returns version + greeting + sticky slot label; /health returns 500 if a BROKEN file was packaged.
cat > day10/server.js <<'JS'
import http from "node:http";
import fs from "node:fs";
import { healthCode, info } from "./lib.js";
const file = (n) => new URL(n, import.meta.url);
const broken = fs.existsSync(file("BROKEN"));
const version = process.env.APP_VERSION ?? (fs.existsSync(file("version.txt")) ? fs.readFileSync(file("version.txt"), "utf8").trim() : "dev");
http.createServer((req, res) => {
  const isHealth = req.url.startsWith("/health");
  const code = isHealth ? healthCode(broken) : 200;
  res.writeHead(code, { "content-type": "application/json" });
  res.end(JSON.stringify(isHealth ? { status: code === 200 ? "ok" : "unhealthy", version } : info(process.env, version)));
}).listen(process.env.PORT ?? 8080, () => console.log(`az401-day10 ${version} listening`));
JS
# Three unit tests.
cat > day10/test/lib.test.js <<'JS'
import { test } from "node:test";
import assert from "node:assert/strict";
import { healthCode, info } from "../lib.js";
test("healthy build returns 200", () => assert.equal(healthCode(false), 200));
test("broken build returns 500", () => assert.equal(healthCode(true), 500));
test("info shows the sticky slot label", () => assert.equal(info({ SLOT_LABEL: "prod" }, "1").slot, "prod"));
JS
# Run the tests locally (expect: pass 3).
(cd day10 && npm test)
# Open the pipeline file in VS Code; paste the YAML shown below and save.
code day10/azure-pipelines.yml
```

`day10/azure-pipelines.yml`:

```yaml
# Manual runs only (the lab passes runtime parameters); no CI or PR trigger today.
trigger: none
pr: none

# Runtime parameters: shown in the Run pipeline panel, fixed once the run is queued.
parameters:
# Share of production traffic routed to the staging slot during the canary.
- name: canaryPercent
  displayName: Canary percent routed to the staging slot
  type: number
  default: 20
  values: [10, 20, 50]
# true = package a BROKEN marker so /health returns 500 (rollback demo).
- name: breakHealth
  displayName: Ship a build whose /health returns 500
  type: boolean
  default: false

# WEBAPP and RG are pipeline variables created with az pipelines variable create (Step 4), not hard-coded here.
variables:
  serviceConnection: sc-az401-day10
  slot: staging

stages:
# Stage 1: test and package once; every later stage deploys this same artifact.
- stage: Build
  jobs:
  - job: Package
    pool:
      vmImage: ubuntu-latest
    steps:
    # Node 24 on the hosted agent.
    - task: UseNode@1
      inputs:
        version: '24.x'
    # Unit tests (node --test).
    - script: npm test
      workingDirectory: day10
      displayName: npm test
    # Stamp the run's build number into the package (the app reports it as "version").
    - script: echo "$(Build.BuildNumber)" > day10/version.txt
      displayName: Stamp version
    # Compile-time insert: only when breakHealth is true, add the BROKEN marker.
    - ${{ if eq(parameters.breakHealth, true) }}:
      - script: touch day10/BROKEN
        displayName: Break /health on purpose
    # Zip the folder contents (no root folder) for zip deploy.
    - task: ArchiveFiles@2
      inputs:
        rootFolderOrFile: day10
        includeRootFolder: false
        archiveType: zip
        archiveFile: $(Build.ArtifactStagingDirectory)/app.zip
    # Pipeline artifact "drop" (auto-downloaded later in the deploy hook).
    - publish: $(Build.ArtifactStagingDirectory)/app.zip
      artifact: drop

# Stage 2: database/script task that must finish BEFORE the app (dependency ordering).
- stage: DB
  dependsOn: Build
  jobs:
  # Deployment job = history on environment az401-day10-db (auto-created on first use).
  - deployment: Migrate
    environment: az401-day10-db
    pool:
      vmImage: ubuntu-latest
    strategy:
      runOnce:
        deploy:
          steps:
          # The DB stage needs no app artifact.
          - download: none
          # Script task through the WIF connection; a real pipeline would run SqlAzureDacpacDeployment@1 here.
          - task: AzureCLI@2
            displayName: Apply additive schema change (simulated)
            inputs:
              azureSubscription: $(serviceConnection)
              scriptType: bash
              scriptLocation: inlineScript
              inlineScript: |
                az group show --name "$(RG)" --query "{rg:name, state:properties.provisioningState}" -o table
                echo "schema v2 applied: additive only, so the previous app version keeps working after a swap-back"

# Stage 3: canary in production through the staging slot, then swap (waits for Build AND DB).
- stage: Deploy_Prod
  dependsOn:
  - Build
  - DB
  # One run at a time on this stage; later runs queue in order.
  lockBehavior: sequential
  jobs:
  - deployment: WebApp
    displayName: Slot canary and swap
    environment: az401-day10-prod
    pool:
      vmImage: ubuntu-latest
    strategy:
      runOnce:
        # Hook 1: deploy the artifact to the staging slot and smoke-test it on its own host name.
        deploy:
          steps:
          # Zip deploy to the staging slot; production keeps serving the old version.
          - task: AzureWebApp@1
            displayName: Deploy to staging slot
            inputs:
              azureSubscription: $(serviceConnection)
              appType: webAppLinux
              appName: $(WEBAPP)
              deployToSlotOrASE: true
              resourceGroupName: $(RG)
              slotName: $(slot)
              package: $(Pipeline.Workspace)/drop/app.zip
          # Wait until the slot serves this run's version on / (up to 2 minutes).
          - task: AzureCLI@2
            displayName: Smoke test staging
            inputs:
              azureSubscription: $(serviceConnection)
              scriptType: bash
              scriptLocation: inlineScript
              inlineScript: |
                host=$(az webapp show -g "$(RG)" -n "$(WEBAPP)" --slot "$(slot)" --query defaultHostName -o tsv)
                for i in $(seq 1 12); do
                  body=$(curl -s "https://$host/")
                  if echo "$body" | grep -q '"version":"$(Build.BuildNumber)"'; then echo "staging OK: $body"; exit 0; fi
                  echo "waiting for $(Build.BuildNumber) on staging ($i)"; sleep 10
                done
                echo "##vso[task.logissue type=error]staging never served $(Build.BuildNumber)"; exit 1
        # Hook 2: send a slice of real production traffic to the staging slot.
        routeTraffic:
          steps:
          - task: AzureCLI@2
            displayName: Route ${{ parameters.canaryPercent }}% to staging
            inputs:
              azureSubscription: $(serviceConnection)
              scriptType: bash
              scriptLocation: inlineScript
              inlineScript: az webapp traffic-routing set -g "$(RG)" -n "$(WEBAPP)" --distribution $(slot)=${{ parameters.canaryPercent }} -o table
        # Hook 3: probe the canary through the PRODUCTION host name, forced to the staging slot.
        postRouteTraffic:
          steps:
          - task: AzureCLI@2
            displayName: Probe canary /health 10 times
            inputs:
              azureSubscription: $(serviceConnection)
              scriptType: bash
              scriptLocation: inlineScript
              inlineScript: |
                host=$(az webapp show -g "$(RG)" -n "$(WEBAPP)" --query defaultHostName -o tsv)
                fails=0
                for i in $(seq 1 10); do
                  code=$(curl -s -o /dev/null -w '%{http_code}' "https://$host/health?x-ms-routing-name=$(slot)")
                  echo "probe $i -> $code"
                  [ "$code" = "200" ] || fails=$((fails+1))
                  sleep 6
                done
                if [ "$fails" -gt 0 ]; then echo "##vso[task.logissue type=error]$fails of 10 canary probes failed"; exit 1; fi
        on:
          # Any hook failed: stop the canary. Production never got the bad build.
          failure:
            steps:
            - task: AzureCLI@2
              displayName: Roll back - route 0% to staging
              inputs:
                azureSubscription: $(serviceConnection)
                scriptType: bash
                scriptLocation: inlineScript
                inlineScript: |
                  az webapp traffic-routing clear -g "$(RG)" -n "$(WEBAPP)"
                  echo "canary stopped; production unchanged; staging keeps the bad build for debugging"
          # All hooks passed: end the canary, then swap staging into production (warm-up gate applies).
          success:
            steps:
            # Remove the routing rule so the swap starts from a clean 100/0 split.
            - task: AzureCLI@2
              displayName: Clear canary routing
              inputs:
                azureSubscription: $(serviceConnection)
                scriptType: bash
                scriptLocation: inlineScript
                inlineScript: az webapp traffic-routing clear -g "$(RG)" -n "$(WEBAPP)"
            # Swap Slots: staging becomes production; the old production moves to staging (instant rollback target).
            - task: AzureAppServiceManage@0
              displayName: Swap staging to production
              inputs:
                azureSubscription: $(serviceConnection)
                Action: Swap Slots
                WebAppName: $(WEBAPP)
                ResourceGroupName: $(RG)
                SourceSlot: $(slot)
                SwapWithProduction: true
            # Show what production serves now.
            - task: AzureCLI@2
              displayName: Verify production
              inputs:
                azureSubscription: $(serviceConnection)
                scriptType: bash
                scriptLocation: inlineScript
                inlineScript: |
                  host=$(az webapp show -g "$(RG)" -n "$(WEBAPP)" --query defaultHostName -o tsv)
                  curl -s "https://$host/"; echo
```

**PowerShell**
```powershell
# Stage, commit and publish the branch (trigger: none, so nothing runs yet).
git add day10; git commit -m "Day 10: slot canary + swap deployment pipeline"; git push -u origin $env:ADO_BRANCH
```

**Ubuntu (bash)**
```bash
# Stage, commit and publish the branch (trigger: none, so nothing runs yet).
git add day10 && git commit -m "Day 10: slot canary + swap deployment pipeline" && git push -u origin "$ADO_BRANCH"
```

**Expected result:** `ℹ pass 3` locally, then `* [new branch] day10-deploy -> day10-deploy` ([deployment jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/deployment-jobs?view=azure-devops), [AzureWebApp@1](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/azure-web-app-v1?view=azure-pipelines), [AzureAppServiceManage@0](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/azure-app-service-manage-v0?view=azure-pipelines), [AzureCLI@2](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/azure-cli-v2?view=azure-pipelines)).
**Common errors:**
- `node --test` finds no tests: the test file must end in `.test.js`.
- Push rejected on `main`: you're on the wrong branch. `git switch day10-deploy`.
- The `$(seq …)` and `$((fails+1))` in the YAML are bash, not pipeline macros. Azure Pipelines only replaces `$(name)` where *name* is a defined variable, so leave them as they are ([variables](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/variables?view=azure-devops)).

#### Step 4: Create the pipeline, add its variables, and run the first (good) release

**Goal:** Pipeline `az401-day10-deploy` with pipeline variables `WEBAPP` and `RG`, and a first run that ends with v-*buildNumber* in production.
**Why:** Watch the **lifecycle hooks** run in order, and the **environment** record deployment history ([deployment jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/deployment-jobs?view=azure-devops), [environments](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/environments?view=azure-devops)).

**PowerShell**
```powershell
# Create the YAML pipeline from the lab branch without a first run.
az pipelines create --name $env:PIPE --repository az401-lab --repository-type tfsgit --branch $env:ADO_BRANCH --yml-path day10/azure-pipelines.yml --skip-first-run true --query "{id:id, name:name}" -o table
# Pipeline variables read as $(WEBAPP) and $(RG) by the YAML.
az pipelines variable create --pipeline-name $env:PIPE --name WEBAPP --value $env:WEBAPP -o none
az pipelines variable create --pipeline-name $env:PIPE --name RG --value $env:RG -o none
# Queue run 1 (defaults: canaryPercent=20, breakHealth=false) and keep its ID.
$runId = az pipelines run --name $env:PIPE --branch $env:ADO_BRANCH --query id -o tsv; $runId
# Open the run in the browser: approve "Permit" for the service connection the first time.
az pipelines runs show --id $runId --open -o none
```

**Ubuntu (bash)**
```bash
# Create the YAML pipeline from the lab branch without a first run.
az pipelines create --name "$PIPE" --repository az401-lab --repository-type tfsgit --branch "$ADO_BRANCH" --yml-path day10/azure-pipelines.yml --skip-first-run true --query "{id:id, name:name}" -o table
# Pipeline variables read as $(WEBAPP) and $(RG) by the YAML.
az pipelines variable create --pipeline-name "$PIPE" --name WEBAPP --value "$WEBAPP" -o none
az pipelines variable create --pipeline-name "$PIPE" --name RG --value "$RG" -o none
# Queue run 1 (defaults: canaryPercent=20, breakHealth=false) and keep its ID.
RUN_ID=$(az pipelines run --name "$PIPE" --branch "$ADO_BRANCH" --query id -o tsv); echo "$RUN_ID"
# Open the run in the browser: approve "Permit" for the service connection the first time.
az pipelines runs show --id "$RUN_ID" --open -o none
```

In the browser: the DB stage shows **"This pipeline needs permission to access a resource before this run can continue"** → **View → Permit → Permit** (for `sc-az401-day10`; if an environment asks too, permit it the same way) ([connect to Azure](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/connect-to-azure?view=azure-devops)). Then watch **Deploy_Prod**: the deployment job expands into jobs for **deploy**, **routeTraffic**, **postRouteTraffic** and **on success** ([deployment jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/deployment-jobs?view=azure-devops)).

While the canary is live (during *postRouteTraffic*), see the split from your own shell:

**PowerShell**
```powershell
# Current routing rule (expect staging = 20).
az webapp traffic-routing show --name $env:WEBAPP --resource-group $env:RG -o table
# 10 fresh requests (no cookie kept) to production: about 2 of 10 should report slot "staging".
$prodHost = az webapp show --name $env:WEBAPP --resource-group $env:RG --query defaultHostName -o tsv
1..10 | ForEach-Object { (Invoke-RestMethod -Uri "https://$prodHost/").slot }
```

**Ubuntu (bash)**
```bash
# Current routing rule (expect staging = 20).
az webapp traffic-routing show --name "$WEBAPP" --resource-group "$RG" -o table
# 10 fresh requests (no cookie kept) to production: about 2 of 10 should report slot "staging".
PROD_HOST=$(az webapp show --name "$WEBAPP" --resource-group "$RG" --query defaultHostName -o tsv)
for i in $(seq 1 10); do curl -s "https://$PROD_HOST/" | jq -r .slot; done
```

When the run finishes:

**PowerShell**
```powershell
# Run result and build number (= the version now in production).
az pipelines runs show --id $runId --query "{result:result, version:buildNumber}" -o table
# Production now serves that version; its slot label is still "prod" (sticky), and GREETING moved with the code.
Invoke-RestMethod -Uri "https://$prodHost/" | Format-List
```

**Ubuntu (bash)**
```bash
# Run result and build number (= the version now in production).
az pipelines runs show --id "$RUN_ID" --query "{result:result, version:buildNumber}" -o table
# Production now serves that version; its slot label is still "prod" (sticky), and GREETING moved with the code.
curl -s "https://$PROD_HOST/" | jq
```

**Expected result:** `result = succeeded`; production returns `{"app":"az401-day10","version":"<buildNumber>","greeting":"hello-v1","slot":"prod"}`. During the canary about 20% of the fresh requests showed `"slot":"staging"`. Requests that land on staging get the `x-ms-routing-name` cookie and stay pinned there; your loop sends no cookie, so each request is routed afresh ([slots](https://learn.microsoft.com/en-us/azure/app-service/deploy-staging-slots)). In **Pipelines → Environments → az401-day10-prod → Deployments** you see run 1 ([environments](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/environments?view=azure-devops)).
**Common errors:**
- `Resource … not found` in *Deploy to staging slot*: the `WEBAPP`/`RG` pipeline variables don't match Step 1. Fix them with `az pipelines variable update` ([az pipelines variable](https://learn.microsoft.com/en-us/cli/azure/pipelines/variable?view=azure-cli-latest)).
- `AuthorizationFailed`: the service connection is scoped to a different resource group than `$RG` (Step 2).
- Smoke test loops until timeout: the first start on a new slot can take 1–2 minutes. Re-run the stage.
- `$(WEBAPP)` appears literally in the log: you skipped the `az pipelines variable create` lines.

#### Step 5: A bad release: the canary fails and `on: failure` rolls it back

**Goal:** Run 2 with `breakHealth=true`. Postroute probes fail, the failure hook clears routing, and production keeps the good version.
**Why:** *Design and implement a resiliency strategy for deployment*: `postRouteTraffic` monitors health after routing and `on: failure` holds the rollback steps ([deployment jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/deployment-jobs?view=azure-devops)).

**PowerShell**
```powershell
# Queue run 2 with the broken /health and a 10% canary.
$runId2 = az pipelines run --name $env:PIPE --branch $env:ADO_BRANCH --parameters breakHealth=true canaryPercent=10 --query id -o tsv
# Poll every 20 s until it completes (about 6–8 minutes).
do { Start-Sleep 20; $s = az pipelines runs show --id $runId2 --query status -o tsv; Write-Host $s } while ($s -ne "completed")
# Expect result = failed.
az pipelines runs show --id $runId2 --query "{result:result, version:buildNumber}" -o table
# Routing rule is gone (empty table) and production still serves run 1's version.
az webapp traffic-routing show --name $env:WEBAPP --resource-group $env:RG -o table
Invoke-RestMethod -Uri "https://$prodHost/"
```

**Ubuntu (bash)**
```bash
# Queue run 2 with the broken /health and a 10% canary.
RUN_ID2=$(az pipelines run --name "$PIPE" --branch "$ADO_BRANCH" --parameters breakHealth=true canaryPercent=10 --query id -o tsv)
# Poll every 20 s until it completes (about 6–8 minutes).
until [ "$(az pipelines runs show --id "$RUN_ID2" --query status -o tsv)" = "completed" ]; do sleep 20; echo waiting; done
# Expect result = failed.
az pipelines runs show --id "$RUN_ID2" --query "{result:result, version:buildNumber}" -o table
# Routing rule is gone (empty table) and production still serves run 1's version.
az webapp traffic-routing show --name "$WEBAPP" --resource-group "$RG" -o table
curl -s "https://$PROD_HOST/" | jq
```

**Expected result:** `result = failed`. In the run, *Probe canary /health 10 times* prints `probe n -> 500` and **Roll back - route 0% to staging** ran, while the *on success* job was skipped. Production still returns run 1's version ([deployment jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/deployment-jobs?view=azure-devops)).
**Common errors:** the run succeeds: `breakHealth` wasn't applied. Check that the Build stage shows the step *Break /health on purpose* (the `${{ if }}` insert).

#### Step 6: Swap protections: warm-up gate, swap with preview, and rollback by swapping back

**Goal:** (a) watch a direct swap of the broken staging build get stopped by the warm-up gate; (b) fix staging; (c) swap **with preview** and cancel it; (d) roll back production by swapping, then swap forward again.
**Why:** *Minimizing downtime … slot usage and swap* and *resiliency*: warm-up status codes, multi-phase swap, and "swap again" rollback are all documented swap behaviours ([slots](https://learn.microsoft.com/en-us/azure/app-service/deploy-staging-slots)).

**PowerShell**
```powershell
# (a) Staging still holds run 2's broken build. Try a direct swap: the warm-up ping to /health returns 500, which isn't in WEBSITE_SWAP_WARMUP_PING_STATUSES=200.
az webapp deployment slot swap --name $env:WEBAPP --resource-group $env:RG --slot staging --target-slot production
# Production is unchanged.
Invoke-RestMethod -Uri "https://$prodHost/"
# (b) Run 3: a healthy build (default parameters). This one swaps, so staging ends up with run 1's build.
$runId3 = az pipelines run --name $env:PIPE --branch $env:ADO_BRANCH --query id -o tsv
do { Start-Sleep 20; $s = az pipelines runs show --id $runId3 --query status -o tsv; Write-Host $s } while ($s -ne "completed")
# (c) Phase 1 of a swap with preview: production's slot settings are applied to staging, then it pauses.
az webapp deployment slot swap --name $env:WEBAPP --resource-group $env:RG --slot staging --target-slot production --action preview
# Staging now runs with production settings: its sticky label reads "prod" while paused.
$stgHost = az webapp show --name $env:WEBAPP --resource-group $env:RG --slot staging --query defaultHostName -o tsv
Invoke-RestMethod -Uri "https://$stgHost/"
# Cancel the pending swap: staging gets its own settings back ("staging").
az webapp deployment slot swap --name $env:WEBAPP --resource-group $env:RG --slot staging --target-slot production --action reset
Invoke-RestMethod -Uri "https://$stgHost/"
# (d) Rollback drill: swap = production goes back to run 1's build...
az webapp deployment slot swap --name $env:WEBAPP --resource-group $env:RG --slot staging --target-slot production
Invoke-RestMethod -Uri "https://$prodHost/"
# ...and swap again = run 3's build is back in production.
az webapp deployment slot swap --name $env:WEBAPP --resource-group $env:RG --slot staging --target-slot production
Invoke-RestMethod -Uri "https://$prodHost/"
# Swap operations recorded in the activity log.
az monitor activity-log list --resource-group $env:RG --offset 2h --query "[?contains(operationName.value,'slotsswap')].{time:eventTimestamp, status:status.value}" -o table
```

**Ubuntu (bash)**
```bash
# (a) Staging still holds run 2's broken build. Try a direct swap: the warm-up ping to /health returns 500, which isn't in WEBSITE_SWAP_WARMUP_PING_STATUSES=200.
az webapp deployment slot swap --name "$WEBAPP" --resource-group "$RG" --slot staging --target-slot production
# Production is unchanged.
curl -s "https://$PROD_HOST/" | jq
# (b) Run 3: a healthy build (default parameters). This one swaps, so staging ends up with run 1's build.
RUN_ID3=$(az pipelines run --name "$PIPE" --branch "$ADO_BRANCH" --query id -o tsv)
until [ "$(az pipelines runs show --id "$RUN_ID3" --query status -o tsv)" = "completed" ]; do sleep 20; echo waiting; done
# (c) Phase 1 of a swap with preview: production's slot settings are applied to staging, then it pauses.
az webapp deployment slot swap --name "$WEBAPP" --resource-group "$RG" --slot staging --target-slot production --action preview
# Staging now runs with production settings: its sticky label reads "prod" while paused.
STG_HOST=$(az webapp show --name "$WEBAPP" --resource-group "$RG" --slot staging --query defaultHostName -o tsv)
curl -s "https://$STG_HOST/" | jq
# Cancel the pending swap: staging gets its own settings back ("staging").
az webapp deployment slot swap --name "$WEBAPP" --resource-group "$RG" --slot staging --target-slot production --action reset
curl -s "https://$STG_HOST/" | jq
# (d) Rollback drill: swap = production goes back to run 1's build...
az webapp deployment slot swap --name "$WEBAPP" --resource-group "$RG" --slot staging --target-slot production
curl -s "https://$PROD_HOST/" | jq
# ...and swap again = run 3's build is back in production.
az webapp deployment slot swap --name "$WEBAPP" --resource-group "$RG" --slot staging --target-slot production
curl -s "https://$PROD_HOST/" | jq
# Swap operations recorded in the activity log.
az monitor activity-log list --resource-group "$RG" --offset 2h --query "[?contains(operationName.value,'slotsswap')].{time:eventTimestamp, status:status.value}" -o table
```

**Expected result:**
- (a) The swap command returns an error after a few minutes (the warm-up didn't get `200`), and production still shows run 1's version. "If the returned status code isn't in the list, the warm-up and swap operations are stopped" ([slots](https://learn.microsoft.com/en-us/azure/app-service/deploy-staging-slots)).
- (b) Run 3 succeeds.
- (c) During preview, staging returns `"slot":"prod"`; after `reset` it returns `"slot":"staging"` again ([slots](https://learn.microsoft.com/en-us/azure/app-service/deploy-staging-slots)).
- (d) Production shows run 1's version, then run 3's version.
- The activity log lists several `Succeeded`/`Failed` swap events ([monitor a swap](https://learn.microsoft.com/en-us/azure/app-service/deploy-staging-slots)).

**Portal path:** **App Services → `$WEBAPP` → Deployment slots → Swap**. Its *Perform swap with preview* checkbox and the *Source slot changes / Target slot changes* tabs show the same settings diff ([slots](https://learn.microsoft.com/en-us/azure/app-service/deploy-staging-slots)).
**Common errors:**
- (a) **succeeds**: the warm-up settings were missing on the staging slot. Check `az webapp config appsettings list --slot staging` for both `WEBSITE_SWAP_WARMUP_*` settings.
- `Cannot swap … a swap is already in progress`: an earlier preview is still pending. Run the `--action reset` line.
- Auto swap isn't part of this lab because it isn't supported for Linux web apps ([slots](https://learn.microsoft.com/en-us/azure/app-service/deploy-staging-slots)).

#### Step 7: Hotfix path: same pipeline, same gates, shorter canary

**Goal:** A `hotfix/day10-greeting` branch with a one-line fix, released through the **same** pipeline with `canaryPercent=50`.
**Why:** *Design a hotfix path plan*: a hotfix reuses the normal quality gates and only shortens exposure. Azure Pipelines also lets someone with **Manage stage run order** run a later stage out of order, unless a stage is `isSkippable: false` ([runtime parameters](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/runtime-parameters?view=azure-devops), [Sprint 281](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/sprint-281-update)).

**PowerShell**
```powershell
# Hotfix branch from the released code.
git switch -c hotfix/day10-greeting
# The "fix": change the default greeting constant.
(Get-Content day10/lib.js) -replace 'GREETING = "hello"', 'GREETING = "hello-hotfix"' | Set-Content day10/lib.js
# Tests still pass, then commit and push the hotfix branch.
Push-Location day10; npm test; Pop-Location
git commit -am "Hotfix: greeting"; git push -u origin hotfix/day10-greeting
# Release it through the same pipeline from the hotfix branch with a 50% canary.
$runId4 = az pipelines run --name $env:PIPE --branch hotfix/day10-greeting --parameters canaryPercent=50 --query id -o tsv
do { Start-Sleep 20; $s = az pipelines runs show --id $runId4 --query status -o tsv; Write-Host $s } while ($s -ne "completed")
az pipelines runs show --id $runId4 --query "{result:result, branch:sourceBranch, version:buildNumber}" -o table
```

**Ubuntu (bash)**
```bash
# Hotfix branch from the released code.
git switch -c hotfix/day10-greeting
# The "fix": change the default greeting constant.
sed -i 's/GREETING = "hello"/GREETING = "hello-hotfix"/' day10/lib.js
# Tests still pass, then commit and push the hotfix branch.
(cd day10 && npm test)
git commit -am "Hotfix: greeting" && git push -u origin hotfix/day10-greeting
# Release it through the same pipeline from the hotfix branch with a 50% canary.
RUN_ID4=$(az pipelines run --name "$PIPE" --branch hotfix/day10-greeting --parameters canaryPercent=50 --query id -o tsv)
until [ "$(az pipelines runs show --id "$RUN_ID4" --query status -o tsv)" = "completed" ]; do sleep 20; echo waiting; done
az pipelines runs show --id "$RUN_ID4" --query "{result:result, branch:sourceBranch, version:buildNumber}" -o table
```

**Expected result:** `succeeded`, `branch = refs/heads/hotfix/day10-greeting`. Production still shows `"greeting":"hello-v1"`, because the **app setting** `GREETING` overrides the code default. That's a useful reminder that configuration travels with the slot swap ([slots](https://learn.microsoft.com/en-us/azure/app-service/deploy-staging-slots)). Remove the setting to see the hotfix text: `az webapp config appsettings delete --name <app> --resource-group <rg> --setting-names GREETING` (both shells) ([az webapp config appsettings](https://learn.microsoft.com/en-us/cli/azure/webapp/config/appsettings?view=azure-cli-latest)).
**Common errors:** the run queues behind another one. That's `lockBehavior: sequential` doing its job ([approvals and checks](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops)).

#### Verify Lab A

**PowerShell**
```powershell
# Four runs with results (expect: succeeded, failed, succeeded, succeeded).
az pipelines runs list --pipeline-ids (az pipelines show --name $env:PIPE --query id -o tsv) --query "[].{id:id, result:result, branch:sourceBranch, version:buildNumber}" -o table
# Slots and what each one serves now.
Invoke-RestMethod -Uri "https://$prodHost/"; Invoke-RestMethod -Uri "https://$stgHost/"
```

**Ubuntu (bash)**
```bash
# Four runs with results (expect: succeeded, failed, succeeded, succeeded).
az pipelines runs list --pipeline-ids "$(az pipelines show --name "$PIPE" --query id -o tsv)" --query "[].{id:id, result:result, branch:sourceBranch, version:buildNumber}" -o table
# Slots and what each one serves now.
curl -s "https://$PROD_HOST/" | jq; curl -s "https://$STG_HOST/" | jq
```

**Expected result:** four runs with the expected results; production on the hotfix build (`"slot":"prod"`), staging on the previous build (`"slot":"staging"`). **Pipelines → Environments → az401-day10-prod** lists the deployments ([az pipelines runs](https://learn.microsoft.com/en-us/cli/azure/pipelines/runs?view=azure-cli-latest)).

If you're doing Lab B now, keep the resource group: Lab B adds to it, and one cleanup at the end removes everything. If you stop here, run **Cleanup** (section 3) **today**. The S1 plan bills by the hour.

---
### Lab B: GitHub Actions: container canary on Azure Container Apps with OIDC (50 min, ₹0)

**Lab-specific prerequisites:** the verify block passed in this shell (same `RG`, `LOC`, `SUFFIX`). Lab A's app files exist in `~/az401-day10/ado/day10/`. If you skipped Lab A, run the file-creation lines of Lab A Step 3 inside `~/az401-day10/gh` instead of copying. Resource group `rg-az401-day10` exists (Lab A Step 1, first command).

```mermaid
flowchart LR
    P["push to day10-containers"]:::trig --> BLD["build<br/>npm test · docker build<br/>push ghcr.io …:sha7"]:::build
    BLD --> CAN["canary · env day10-canary<br/>azure/login@v3 OIDC<br/>new revision r-sha7 at 0%"]:::can
    CAN --> SPL["traffic stable 80 · candidate 20"]:::split
    SPL --> PRB{"10 × /health<br/>on candidate FQDN"}:::probe
    PRB -- all 200 --> APR["promote · env day10-prod<br/>required reviewer"]:::gate
    APR --> FULL["candidate 100%"]:::ok
    PRB -- any failure --> RB["rollback step<br/>stable 100 · candidate 0"]:::bad
    classDef trig fill:#636e72,stroke:#2d3436,color:#ffffff
    classDef build fill:#24292f,stroke:#fdcb6e,color:#ffffff
    classDef can fill:#0984e3,stroke:#074f8a,color:#ffffff
    classDef split fill:#fdcb6e,stroke:#b38a1e,color:#2d3436
    classDef probe fill:#6c5ce7,stroke:#3d2f9e,color:#ffffff
    classDef gate fill:#e84393,stroke:#8e1f58,color:#ffffff
    classDef ok fill:#00b894,stroke:#006b56,color:#ffffff
    classDef bad fill:#d63031,stroke:#7a1414,color:#ffffff
```

#### Step 1: Container Apps environment, a user-assigned identity, and two federated credentials

**Goal:** Consumption environment `cae-az401-d10` (no log destination), identity `id-az401-d10-gh` with **Contributor on the resource group only**, and federated credentials for the subjects `…:environment:day10-canary` and `…:environment:day10-prod` in your repo's **immutable** format.
**Why:** *Secretless auth* for GitHub deployments. A user-assigned managed identity can trust GitHub's OIDC issuer directly ([UAMI federated credential](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation-create-trust-user-assigned-managed-identity)). Jobs that use an environment send `sub = …:environment:<name>`, and repos created after 15 July 2026 use `repo:OWNER@ID/REPO@ID` ([GitHub OIDC reference](https://docs.github.com/en/actions/reference/security/oidc)).

**PowerShell**
```powershell
# Container Apps environment on the Consumption plan; --logs-destination none avoids a Log Analytics workspace.
az containerapp env create --name $env:ACA_ENV --resource-group $env:RG --location $env:LOC --logs-destination none --query "{name:name, domain:properties.defaultDomain}" -o table
# User-assigned managed identity that the workflow signs in as (no app registration, no secret).
az identity create --name $env:UAMI --resource-group $env:RG -o none
# Its client ID (goes to GitHub as a variable) and principal ID (gets the role).
$env:AZURE_CLIENT_ID = az identity show --name $env:UAMI --resource-group $env:RG --query clientId -o tsv
$principalId = az identity show --name $env:UAMI --resource-group $env:RG --query principalId -o tsv
# Contributor on rg-az401-day10 only (creating revisions and changing traffic needs write on the app and its environment).
$rgId = az group show --name $env:RG --query id -o tsv
az role assignment create --assignee-object-id $principalId --assignee-principal-type ServicePrincipal --role Contributor --scope $rgId --query "{role:roleDefinitionName, scope:scope}" -o table
# Your repo's OIDC subject prefix, read from GitHub (immutable owner/repo IDs).
$prefix = gh api "repos/$env:GH_REPO/actions/oidc/customization/sub" --jq .sub_claim_prefix; $prefix
# One federated credential per GitHub environment: issuer = GitHub, audience = api://AzureADTokenExchange.
foreach ($e in "day10-canary", "day10-prod") { az identity federated-credential create --name "gh-$e" --identity-name $env:UAMI --resource-group $env:RG --issuer https://token.actions.githubusercontent.com --subject "${prefix}:environment:$e" --audiences api://AzureADTokenExchange -o none }
# Check both subjects.
az identity federated-credential list --identity-name $env:UAMI --resource-group $env:RG --query "[].{name:name, subject:subject}" -o table
```

**Ubuntu (bash)**
```bash
# Container Apps environment on the Consumption plan; --logs-destination none avoids a Log Analytics workspace.
az containerapp env create --name "$ACA_ENV" --resource-group "$RG" --location "$LOC" --logs-destination none --query "{name:name, domain:properties.defaultDomain}" -o table
# User-assigned managed identity that the workflow signs in as (no app registration, no secret).
az identity create --name "$UAMI" --resource-group "$RG" -o none
# Its client ID (goes to GitHub as a variable) and principal ID (gets the role).
export AZURE_CLIENT_ID=$(az identity show --name "$UAMI" --resource-group "$RG" --query clientId -o tsv)
PRINCIPAL_ID=$(az identity show --name "$UAMI" --resource-group "$RG" --query principalId -o tsv)
# Contributor on rg-az401-day10 only (creating revisions and changing traffic needs write on the app and its environment).
RG_ID=$(az group show --name "$RG" --query id -o tsv)
az role assignment create --assignee-object-id "$PRINCIPAL_ID" --assignee-principal-type ServicePrincipal --role Contributor --scope "$RG_ID" --query "{role:roleDefinitionName, scope:scope}" -o table
# Your repo's OIDC subject prefix, read from GitHub (immutable owner/repo IDs).
PREFIX=$(gh api "repos/$GH_REPO/actions/oidc/customization/sub" --jq .sub_claim_prefix); echo "$PREFIX"
# One federated credential per GitHub environment: issuer = GitHub, audience = api://AzureADTokenExchange.
for e in day10-canary day10-prod; do az identity federated-credential create --name "gh-$e" --identity-name "$UAMI" --resource-group "$RG" --issuer https://token.actions.githubusercontent.com --subject "$PREFIX:environment:$e" --audiences api://AzureADTokenExchange -o none; done
# Check both subjects.
az identity federated-credential list --identity-name "$UAMI" --resource-group "$RG" --query "[].{name:name, subject:subject}" -o table
```

**Expected result:** the environment with a default domain like `<random>.centralindia.azurecontainerapps.io`; a Contributor assignment scoped to `/subscriptions/…/resourceGroups/rg-az401-day10`; prefix `repo:vijayraavi@11045643/az401-lab-app@1473385359`; two credentials with subjects `repo:vijayraavi@11045643/az401-lab-app@1473385359:environment:day10-canary` and `…:environment:day10-prod` ([az containerapp env](https://learn.microsoft.com/en-us/cli/azure/containerapp/env?view=azure-cli-latest), [az identity federated-credential](https://learn.microsoft.com/en-us/cli/azure/identity/federated-credential?view=azure-cli-latest), [az role assignment](https://learn.microsoft.com/en-us/cli/azure/role/assignment?view=azure-cli-latest)).
**Portal path:** **Managed Identities → id-az401-d10-gh → Settings → Federated credentials** ([UAMI federated credential](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation-create-trust-user-assigned-managed-identity)).
**Common errors:**
- `sub_claim_prefix` is empty (older `gh`/API): build it by hand as `repo:vijayraavi@<owner id>/az401-lab-app@<repo id>`, using `gh api repos/vijayraavi/az401-lab-app --jq '.owner.id, .id'` (both shells) ([GitHub OIDC reference](https://docs.github.com/en/actions/reference/security/oidc)).
- `MissingSubscriptionRegistration` for `Microsoft.App`: rerun the provider registration from the verify block and wait a minute.

#### Step 2: GitHub environments (canary open, prod with you as required reviewer) and repository variables

**Goal:** Environments `day10-canary` (no reviewers) and `day10-prod` (required reviewer = you), both deployable only from `day10-containers`. Repository variables `AZURE_CLIENT_ID`, `AZURE_TENANT_ID`, `AZURE_SUBSCRIPTION_ID`, `ACA_APP`, `ACA_RG`, and `DEPLOY_ENABLED=false`.
**Why:** *Checks and approvals by using YAML-based environments* plus *progressive exposure*: canary automatically, then promote only after a human approves. Branch rules restrict which refs can deploy ([deployments and environments](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments)). The three IDs aren't credentials, so variables are fine ([OIDC with Azure](https://learn.microsoft.com/en-us/azure/developer/github/connect-from-azure-openid-connect)).

**PowerShell**
```powershell
# Your numeric GitHub user ID (reviewers are referenced by ID).
$env:MY_ID = gh api user --jq .id
# day10-canary: no reviewers, custom deployment-branch policy on.
@{ deployment_branch_policy = @{ protected_branches = $false; custom_branch_policies = $true } } | ConvertTo-Json -Depth 4 |
  gh api -X PUT "repos/$env:GH_REPO/environments/day10-canary" --input - --jq .name
# day10-prod: you as the required reviewer (self-review allowed because you're the only reviewer), custom branch policy.
@{ prevent_self_review = $false; reviewers = @(@{ type = "User"; id = [int64]$env:MY_ID });
   deployment_branch_policy = @{ protected_branches = $false; custom_branch_policies = $true } } | ConvertTo-Json -Depth 5 |
  gh api -X PUT "repos/$env:GH_REPO/environments/day10-prod" --input - --jq '[.protection_rules[].type]'
# Allow deployments to both environments only from the lab branch.
foreach ($e in "day10-canary", "day10-prod") { gh api -X POST "repos/$env:GH_REPO/environments/$e/deployment-branch-policies" -f name=$env:GH_BRANCH -f type=branch --jq .name }
# Repository variables read as vars.* by the workflow (IDs, names, and the deploy switch, off for the first run).
gh variable set AZURE_CLIENT_ID --body $env:AZURE_CLIENT_ID --repo $env:GH_REPO
gh variable set AZURE_TENANT_ID --body (az account show --query tenantId -o tsv) --repo $env:GH_REPO
gh variable set AZURE_SUBSCRIPTION_ID --body (az account show --query id -o tsv) --repo $env:GH_REPO
gh variable set ACA_APP --body $env:ACA_APP --repo $env:GH_REPO
gh variable set ACA_RG --body $env:RG --repo $env:GH_REPO
gh variable set DEPLOY_ENABLED --body false --repo $env:GH_REPO
gh variable list --repo $env:GH_REPO
```

**Ubuntu (bash)**
```bash
# Your numeric GitHub user ID (reviewers are referenced by ID).
export MY_ID=$(gh api user --jq .id)
# day10-canary: no reviewers, custom deployment-branch policy on.
jq -n '{deployment_branch_policy:{protected_branches:false, custom_branch_policies:true}}' \
  | gh api -X PUT "repos/$GH_REPO/environments/day10-canary" --input - --jq .name
# day10-prod: you as the required reviewer (self-review allowed because you're the only reviewer), custom branch policy.
jq -n --argjson id "$MY_ID" '{prevent_self_review:false, reviewers:[{type:"User", id:$id}],
  deployment_branch_policy:{protected_branches:false, custom_branch_policies:true}}' \
  | gh api -X PUT "repos/$GH_REPO/environments/day10-prod" --input - --jq '[.protection_rules[].type]'
# Allow deployments to both environments only from the lab branch.
for e in day10-canary day10-prod; do gh api -X POST "repos/$GH_REPO/environments/$e/deployment-branch-policies" -f name="$GH_BRANCH" -f type=branch --jq .name; done
# Repository variables read as vars.* by the workflow (IDs, names, and the deploy switch, off for the first run).
gh variable set AZURE_CLIENT_ID --body "$AZURE_CLIENT_ID" --repo "$GH_REPO"
gh variable set AZURE_TENANT_ID --body "$(az account show --query tenantId -o tsv)" --repo "$GH_REPO"
gh variable set AZURE_SUBSCRIPTION_ID --body "$(az account show --query id -o tsv)" --repo "$GH_REPO"
gh variable set ACA_APP --body "$ACA_APP" --repo "$GH_REPO"
gh variable set ACA_RG --body "$RG" --repo "$GH_REPO"
gh variable set DEPLOY_ENABLED --body false --repo "$GH_REPO"
gh variable list --repo "$GH_REPO"
```

**Expected result:** `day10-canary`; `["required_reviewers","branch_policy"]`; `day10-containers` twice; six variables listed ([REST: environments](https://docs.github.com/en/rest/deployments/environments), [gh variable set](https://cli.github.com/manual/gh_variable_set)).
**Common errors:** `422 … reviewers` on a private repo with GitHub Pro: required reviewers need a public repo on Free/Pro ([deployments and environments](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments)).

#### Step 3: App, Dockerfile and workflow on branch `day10-containers`; first push builds the image only

**Goal:** `day10/` (same Node app + `Dockerfile` + `.dockerignore`) and `.github/workflows/day10-container-canary.yml` on the branch. The first run builds and pushes `ghcr.io/vijayraavi/az401-day10-web:<sha7>`; the deploy jobs skip because `DEPLOY_ENABLED=false`.
**Why:** *Implement deployment by using containers*. Build once, tag immutably with the commit, and deploy that exact tag ([publish Docker images](https://docs.github.com/en/actions/tutorials/publish-packages/publish-docker-images), [ACA + GitHub Actions](https://learn.microsoft.com/en-us/azure/container-apps/github-actions)).

**PowerShell**
```powershell
# Clone the GitHub lab repo next to the ADO clone and create the lab branch from main.
Set-Location $env:WORK; gh repo clone $env:GH_REPO gh; Set-Location "$env:WORK/gh"; git switch -c $env:GH_BRANCH
# Folders for the app, its tests and the workflow.
New-Item -ItemType Directory -Force -Path day10/test, .github/workflows | Out-Null
# Reuse Lab A's app files (same code in both labs).
Copy-Item "$env:WORK/ado/day10/package.json", "$env:WORK/ado/day10/lib.js", "$env:WORK/ado/day10/server.js" day10/
Copy-Item "$env:WORK/ado/day10/test/lib.test.js" day10/test/
# Reset the greeting constant to "hello" in case Lab A's hotfix branch was checked out.
(Get-Content day10/lib.js) -replace 'GREETING = "[^"]*"', 'GREETING = "hello"' | Set-Content day10/lib.js
# Dockerfile: small Node 24 image, runs as the non-root "node" user on port 8080; APP_VERSION baked in at build time.
Set-Content -Path day10/Dockerfile -Value @'
FROM node:24-alpine
WORKDIR /app
COPY . .
ARG APP_VERSION=dev
ENV APP_VERSION=$APP_VERSION PORT=8080
EXPOSE 8080
USER node
CMD ["node", "server.js"]
'@
# Keep tests and the Dockerfile out of the image.
Set-Content -Path day10/.dockerignore -Value "test`nDockerfile`n.dockerignore"
# Tests pass locally, then open the workflow file in VS Code and paste the YAML below.
Push-Location day10; npm test; Pop-Location
code .github/workflows/day10-container-canary.yml
```

**Ubuntu (bash)**
```bash
# Clone the GitHub lab repo next to the ADO clone and create the lab branch from main.
cd "$WORK" && gh repo clone "$GH_REPO" gh && cd "$WORK/gh" && git switch -c "$GH_BRANCH"
# Folders for the app, its tests and the workflow.
mkdir -p day10/test .github/workflows
# Reuse Lab A's app files (same code in both labs).
cp "$WORK/ado/day10/package.json" "$WORK/ado/day10/lib.js" "$WORK/ado/day10/server.js" day10/
cp "$WORK/ado/day10/test/lib.test.js" day10/test/
# Reset the greeting constant to "hello" in case Lab A's hotfix branch was checked out.
sed -i -E 's/GREETING = "[^"]*"/GREETING = "hello"/' day10/lib.js
# Dockerfile: small Node 24 image, runs as the non-root "node" user on port 8080; APP_VERSION baked in at build time.
cat > day10/Dockerfile <<'DOCKER'
FROM node:24-alpine
WORKDIR /app
COPY . .
ARG APP_VERSION=dev
ENV APP_VERSION=$APP_VERSION PORT=8080
EXPOSE 8080
USER node
CMD ["node", "server.js"]
DOCKER
# Keep tests and the Dockerfile out of the image.
printf 'test\nDockerfile\n.dockerignore\n' > day10/.dockerignore
# Tests pass locally, then open the workflow file in VS Code and paste the YAML below.
(cd day10 && npm test)
code .github/workflows/day10-container-canary.yml
```

`.github/workflows/day10-container-canary.yml`:

```yaml
name: day10-container-canary

# Runs on pushes to the lab branch that touch the app or this workflow.
on:
  push:
    branches: [day10-containers]
    paths:
      - 'day10/**'
      - '.github/workflows/day10-container-canary.yml'

# Default GITHUB_TOKEN is read-only; jobs add only what they need.
permissions:
  contents: read

# One production rollout at a time; queue new runs instead of cancelling a half-finished canary.
concurrency:
  group: day10-aca-prod
  cancel-in-progress: false

# Image name in GHCR (must be lowercase).
env:
  IMAGE: ghcr.io/vijayraavi/az401-day10-web

jobs:
  # Job 1: test, build and push the image tagged with the short commit SHA.
  build:
    runs-on: ubuntu-latest
    timeout-minutes: 10
    permissions:
      contents: read
      packages: write
    outputs:
      tag: ${{ steps.tag.outputs.tag }}
    steps:
      # Source code.
      - uses: actions/checkout@v7
      # Short SHA = image tag and revision suffix (deterministic names).
      - id: tag
        run: echo "tag=${GITHUB_SHA::7}" >> "$GITHUB_OUTPUT"
      # Node 24 for the unit tests.
      - uses: actions/setup-node@v7
        with:
          node-version: 24
      # Unit tests gate the image build.
      - run: npm test
        working-directory: day10
      # Sign in to GHCR with the job's GITHUB_TOKEN (packages: write); no PAT.
      - uses: docker/login-action@v4
        with:
          registry: ghcr.io
          username: ${{ github.actor }}
          password: ${{ secrets.GITHUB_TOKEN }}
      # Build and push; the source label links the package to this repo.
      - uses: docker/build-push-action@v7
        with:
          context: day10
          push: true
          tags: ${{ env.IMAGE }}:${{ steps.tag.outputs.tag }}
          build-args: APP_VERSION=${{ steps.tag.outputs.tag }}
          labels: org.opencontainers.image.source=${{ github.server_url }}/${{ github.repository }}

  # Job 2: new revision at 0%, then 20% canary, then health probes; automatic rollback on failure.
  canary:
    needs: build
    if: vars.DEPLOY_ENABLED == 'true'
    runs-on: ubuntu-latest
    timeout-minutes: 15
    # The OIDC subject becomes ...:environment:day10-canary (matches federated credential gh-day10-canary).
    environment: day10-canary
    permissions:
      id-token: write
      contents: read
    env:
      APP: ${{ vars.ACA_APP }}
      RG: ${{ vars.ACA_RG }}
      TAG: ${{ needs.build.outputs.tag }}
    outputs:
      stable: ${{ steps.stable.outputs.stable }}
      candidate: ${{ steps.deploy.outputs.candidate }}
    steps:
      # OIDC sign-in: no client secret; the three IDs are plain repository variables.
      - uses: azure/login@v3
        with:
          client-id: ${{ vars.AZURE_CLIENT_ID }}
          tenant-id: ${{ vars.AZURE_TENANT_ID }}
          subscription-id: ${{ vars.AZURE_SUBSCRIPTION_ID }}
      # The revision that holds 100% now is the rollback target.
      - id: stable
        name: Find the stable revision
        run: |
          az extension add --name containerapp --upgrade --only-show-errors
          stable=$(az containerapp ingress traffic show -n "$APP" -g "$RG" --query "[?weight==\`100\`].revisionName | [0]" -o tsv)
          if [ -z "$stable" ]; then echo "::error::no revision holds 100% - pin one first (Lab B Step 4)"; exit 1; fi
          echo "stable=$stable" >> "$GITHUB_OUTPUT"
      # New revision from the new image; traffic is pinned by name, so it starts at 0%.
      - id: deploy
        name: Create the candidate revision
        run: |
          az containerapp update -n "$APP" -g "$RG" --image "$IMAGE:$TAG" --revision-suffix "r$TAG" -o none
          echo "candidate=$APP--r$TAG" >> "$GITHUB_OUTPUT"
      # Canary: 20% of requests on the app URL go to the candidate.
      - name: Route 20% to the candidate
        run: az containerapp ingress traffic set -n "$APP" -g "$RG" --revision-weight "${{ steps.stable.outputs.stable }}=80" "${{ steps.deploy.outputs.candidate }}=20" -o table
      # Health gate: 10 probes on the candidate's own revision FQDN.
      - name: Probe candidate /health
        run: |
          fqdn=$(az containerapp revision show -n "$APP" -g "$RG" --revision "${{ steps.deploy.outputs.candidate }}" --query properties.fqdn -o tsv)
          fails=0
          for i in $(seq 1 10); do
            code=$(curl -s -o /dev/null -w '%{http_code}' --max-time 30 "https://$fqdn/health")
            echo "probe $i -> $code"
            [ "$code" = "200" ] || fails=$((fails+1))
            sleep 5
          done
          if [ "$fails" -gt 0 ]; then echo "::error::$fails of 10 probes failed"; exit 1; fi
      # Rollback: only if something failed after the candidate was created.
      - name: Roll back to the stable revision
        if: failure() && steps.deploy.outcome == 'success'
        run: az containerapp ingress traffic set -n "$APP" -g "$RG" --revision-weight "${{ steps.stable.outputs.stable }}=100" "${{ steps.deploy.outputs.candidate }}=0" -o table

  # Job 3: promotion waits for the required reviewer on day10-prod, then moves 100% to the candidate.
  promote:
    needs: [build, canary]
    runs-on: ubuntu-latest
    timeout-minutes: 10
    # The OIDC subject becomes ...:environment:day10-prod (matches federated credential gh-day10-prod).
    environment: day10-prod
    permissions:
      id-token: write
      contents: read
    env:
      APP: ${{ vars.ACA_APP }}
      RG: ${{ vars.ACA_RG }}
      STABLE: ${{ needs.canary.outputs.stable }}
      CANDIDATE: ${{ needs.canary.outputs.candidate }}
    steps:
      # Same identity, different federated credential (subject = environment day10-prod).
      - uses: azure/login@v3
        with:
          client-id: ${{ vars.AZURE_CLIENT_ID }}
          tenant-id: ${{ vars.AZURE_TENANT_ID }}
          subscription-id: ${{ vars.AZURE_SUBSCRIPTION_ID }}
      # Blue-green cut-over: candidate 100%, old stable stays active at 0% as the rollback target.
      - name: Promote candidate to 100%
        run: |
          az extension add --name containerapp --upgrade --only-show-errors
          az containerapp ingress traffic set -n "$APP" -g "$RG" --revision-weight "$CANDIDATE=100" "$STABLE=0" -o table
      # Show the app URL response and write the one-line rollback command into the run summary.
      - name: Verify and record rollback
        run: |
          fqdn=$(az containerapp show -n "$APP" -g "$RG" --query properties.configuration.ingress.fqdn -o tsv)
          curl -s "https://$fqdn/"; echo
          echo "Rollback: az containerapp ingress traffic set -n $APP -g $RG --revision-weight $STABLE=100 $CANDIDATE=0" >> "$GITHUB_STEP_SUMMARY"
```

**PowerShell**
```powershell
# Commit and push the branch: the workflow runs the build job only (DEPLOY_ENABLED=false).
git add day10 .github/workflows/day10-container-canary.yml; git commit -m "Day 10: container canary workflow"; git push -u origin $env:GH_BRANCH
# Wait a few seconds for the run to register, then follow it to the end.
Start-Sleep 10; $run = gh run list --repo $env:GH_REPO --branch $env:GH_BRANCH --limit 1 --json databaseId --jq '.[0].databaseId'
gh run watch $run --repo $env:GH_REPO --exit-status
# Remember the image tag (= short SHA of this commit).
$env:TAG1 = git rev-parse --short=7 HEAD; $env:TAG1
```

**Ubuntu (bash)**
```bash
# Commit and push the branch: the workflow runs the build job only (DEPLOY_ENABLED=false).
git add day10 .github/workflows/day10-container-canary.yml && git commit -m "Day 10: container canary workflow" && git push -u origin "$GH_BRANCH"
# Wait a few seconds for the run to register, then follow it to the end.
sleep 10; RUN=$(gh run list --repo "$GH_REPO" --branch "$GH_BRANCH" --limit 1 --json databaseId --jq '.[0].databaseId')
gh run watch "$RUN" --repo "$GH_REPO" --exit-status
# Remember the image tag (= short SHA of this commit).
export TAG1=$(git rev-parse --short=7 HEAD); echo "$TAG1"
```

**Expected result:** `build` ✓, `canary` and `promote` **skipped**. A new package `az401-day10-web` appears under your profile's **Packages** tab, linked to `az401-lab-app` ([gh run watch](https://cli.github.com/manual/gh_run_watch), [Container registry](https://docs.github.com/en/packages/working-with-a-github-packages-registry/working-with-the-container-registry)).
**Common errors:**
- `refusing to allow an OAuth App to create or update workflow`: `gh auth refresh -s workflow`.
- `denied: installation not allowed to Write organization package` / `403` on push: the job needs `permissions: packages: write` (it's in the YAML; check your paste).
- The workflow doesn't start: the push didn't touch `day10/**` or the workflow path.

#### Step 4: Make the image public, create the container app from it (revision `v1`), pin 100%, enable deploys

**Goal:** A public GHCR package, container app `ca-az401-d10` in **multiple** revision mode with revision `ca-az401-d10--v1` holding **100%**, and `DEPLOY_ENABLED=true`.
**Why:** New GHCR packages start **private**; public container packages can be pulled anonymously, so Azure needs no registry secret ([Container registry](https://docs.github.com/en/packages/working-with-a-github-packages-registry/working-with-the-container-registry), [package visibility](https://docs.github.com/en/packages/learn-github-packages/configuring-a-packages-access-control-and-visibility)). Multiple revision mode + traffic pinned by **name** keeps new revisions at 0% until you route to them ([traffic splitting](https://learn.microsoft.com/en-us/azure/container-apps/traffic-splitting), [revisions](https://learn.microsoft.com/en-us/azure/container-apps/revisions)).

**Portal path (GitHub):** **github.com/vijayraavi → Packages → az401-day10-web → Package settings → Danger Zone → Change visibility → Public → type the name → I understand…** ([package visibility](https://docs.github.com/en/packages/learn-github-packages/configuring-a-packages-access-control-and-visibility)).

**PowerShell**
```powershell
# Anonymous pull check: get an anonymous token and list tags (works only once the package is public).
$tok = (Invoke-RestMethod -Uri "https://ghcr.io/token?scope=repository:vijayraavi/az401-day10-web:pull").token
Invoke-RestMethod -Uri "https://ghcr.io/v2/vijayraavi/az401-day10-web/tags/list" -Headers @{ Authorization = "Bearer $tok" }
# Container app from the first image as revision "v1": external ingress on 8080, scale to zero, smallest size.
az containerapp create --name $env:ACA_APP --resource-group $env:RG --environment $env:ACA_ENV --image "$($env:IMAGE):$env:TAG1" --ingress external --target-port 8080 --revisions-mode multiple --revision-suffix v1 --min-replicas 0 --max-replicas 1 --cpu 0.25 --memory 0.5Gi --query properties.configuration.ingress.fqdn -o tsv
# Pin 100% to v1 BY NAME (otherwise the default "latest revision" rule would hand new revisions 100%).
az containerapp ingress traffic set --name $env:ACA_APP --resource-group $env:RG --revision-weight "$($env:ACA_APP)--v1=100" -o table
# The app answers on its URL with version = TAG1.
$acaFqdn = az containerapp show --name $env:ACA_APP --resource-group $env:RG --query properties.configuration.ingress.fqdn -o tsv
Invoke-RestMethod -Uri "https://$acaFqdn/"
# Switch the workflow's deploy jobs on.
gh variable set DEPLOY_ENABLED --body true --repo $env:GH_REPO
```

**Ubuntu (bash)**
```bash
# Anonymous pull check: get an anonymous token and list tags (works only once the package is public).
TOK=$(curl -s "https://ghcr.io/token?scope=repository:vijayraavi/az401-day10-web:pull" | jq -r .token)
curl -s -H "Authorization: Bearer $TOK" "https://ghcr.io/v2/vijayraavi/az401-day10-web/tags/list" | jq
# Container app from the first image as revision "v1": external ingress on 8080, scale to zero, smallest size.
az containerapp create --name "$ACA_APP" --resource-group "$RG" --environment "$ACA_ENV" --image "$IMAGE:$TAG1" --ingress external --target-port 8080 --revisions-mode multiple --revision-suffix v1 --min-replicas 0 --max-replicas 1 --cpu 0.25 --memory 0.5Gi --query properties.configuration.ingress.fqdn -o tsv
# Pin 100% to v1 BY NAME (otherwise the default "latest revision" rule would hand new revisions 100%).
az containerapp ingress traffic set --name "$ACA_APP" --resource-group "$RG" --revision-weight "$ACA_APP--v1=100" -o table
# The app answers on its URL with version = TAG1.
ACA_FQDN=$(az containerapp show --name "$ACA_APP" --resource-group "$RG" --query properties.configuration.ingress.fqdn -o tsv)
curl -s "https://$ACA_FQDN/" | jq
# Switch the workflow's deploy jobs on.
gh variable set DEPLOY_ENABLED --body true --repo "$GH_REPO"
```

**Expected result:** `{"name":"vijayraavi/az401-day10-web","tags":["<TAG1>"]}`; an FQDN like `ca-az401-d10.<random>.centralindia.azurecontainerapps.io`; a traffic table with `ca-az401-d10--v1 100`; the app returns `{"app":"az401-day10","version":"<TAG1>","greeting":"hello","slot":"n/a"}` (the first request may take ~10–20 s while a replica starts from zero) ([az containerapp](https://learn.microsoft.com/en-us/cli/azure/containerapp?view=azure-cli-latest), [az containerapp ingress traffic](https://learn.microsoft.com/en-us/cli/azure/containerapp/ingress/traffic?view=azure-cli-latest)).
**Common errors:**
- Tag list returns `UNAUTHORIZED`/`DENIED`: the package is still private. Change its visibility first.
- `az containerapp create` hangs in *Provisioning* then fails with an image pull error: same cause (private package).
- `Invalid value for revision suffix`: the suffix must be lowercase letters, numbers and `-`.

#### Step 5: Ship v2: automatic 20% canary, health gate, then you approve the promotion

**Goal:** Push a v2 change. The run creates revision `ca-az401-d10--r<sha7>`, routes 20%, probes it, then waits for your approval on `day10-prod` before moving to 100%.
**Why:** *Canary + progressive exposure* with a **human gate** at the riskiest step. A required reviewer must approve before the job (and its OIDC token for `day10-prod`) can run ([deployments and environments](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments), [review deployments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/review-deployments)).

**PowerShell**
```powershell
# v2: change the default greeting, test, commit, push (this run deploys).
(Get-Content day10/lib.js) -replace 'GREETING = "[^"]*"', 'GREETING = "hello-v2"' | Set-Content day10/lib.js
Push-Location day10; npm test; Pop-Location
git commit -am "Day 10: v2 greeting"; git push
# Find the run; watch until build + canary finish and promote is waiting (Ctrl+C once it shows "Waiting").
Start-Sleep 10; $run = gh run list --repo $env:GH_REPO --branch $env:GH_BRANCH --limit 1 --json databaseId --jq '.[0].databaseId'
gh run watch $run --repo $env:GH_REPO
# While promote waits: the split is live. Expect roughly 20% "hello-v2" in 20 fresh requests.
1..20 | ForEach-Object { (Invoke-RestMethod -Uri "https://$acaFqdn/").greeting } | Group-Object | Format-Table Name, Count
az containerapp ingress traffic show --name $env:ACA_APP --resource-group $env:RG -o table
# Approve the pending deployment to day10-prod (same as the "Review deployments" button).
$envId = gh api "repos/$env:GH_REPO/actions/runs/$run/pending_deployments" --jq '.[0].environment.id'
@{ environment_ids = @([int64]$envId); state = "approved"; comment = "canary healthy" } | ConvertTo-Json |
  gh api -X POST "repos/$env:GH_REPO/actions/runs/$run/pending_deployments" --input - --jq '.[0].environment'
# Follow the run to the end, then check the traffic table.
gh run watch $run --repo $env:GH_REPO --exit-status
az containerapp ingress traffic show --name $env:ACA_APP --resource-group $env:RG -o table
```

**Ubuntu (bash)**
```bash
# v2: change the default greeting, test, commit, push (this run deploys).
sed -i -E 's/GREETING = "[^"]*"/GREETING = "hello-v2"/' day10/lib.js
(cd day10 && npm test)
git commit -am "Day 10: v2 greeting" && git push
# Find the run; watch until build + canary finish and promote is waiting (Ctrl+C once it shows "Waiting").
sleep 10; RUN=$(gh run list --repo "$GH_REPO" --branch "$GH_BRANCH" --limit 1 --json databaseId --jq '.[0].databaseId')
gh run watch "$RUN" --repo "$GH_REPO"
# While promote waits: the split is live. Expect roughly 20% "hello-v2" in 20 fresh requests.
for i in $(seq 1 20); do curl -s "https://$ACA_FQDN/" | jq -r .greeting; done | sort | uniq -c
az containerapp ingress traffic show --name "$ACA_APP" --resource-group "$RG" -o table
# Approve the pending deployment to day10-prod (same as the "Review deployments" button).
ENV_ID=$(gh api "repos/$GH_REPO/actions/runs/$RUN/pending_deployments" --jq '.[0].environment.id')
jq -n --argjson id "$ENV_ID" '{environment_ids:[$id], state:"approved", comment:"canary healthy"}' \
  | gh api -X POST "repos/$GH_REPO/actions/runs/$RUN/pending_deployments" --input - --jq '.[0].environment'
# Follow the run to the end, then check the traffic table.
gh run watch "$RUN" --repo "$GH_REPO" --exit-status
az containerapp ingress traffic show --name "$ACA_APP" --resource-group "$RG" -o table
```

**Expected result:** the canary job logs `probe 1..10 -> 200`; during the wait, the greeting counts are roughly 16 × `hello` / 4 × `hello-v2` and the traffic table shows `--v1 80` and `--r<sha7> 20`; after approval `promote` succeeds, the traffic table shows `--r<sha7> 100` and `--v1 0`, and the run summary contains the one-line rollback command ([traffic splitting](https://learn.microsoft.com/en-us/azure/container-apps/traffic-splitting), [REST: workflow runs](https://docs.github.com/en/rest/actions/workflow-runs)).
**Portal path:** **Container Apps → ca-az401-d10 → Application → Revisions and replicas** shows both revisions with their traffic % ([traffic splitting](https://learn.microsoft.com/en-us/azure/container-apps/traffic-splitting)).
**Common errors:**
- `AADSTS700213: No matching federated identity record found for presented assertion subject 'repo:…:environment:day10-canary'`: the subject in Azure differs from the token's. Compare it with Step 1's list character by character ([azure/login README](https://github.com/Azure/login)).
- `AuthorizationFailed … Microsoft.App/containerApps/write`: the role assignment isn't on `rg-az401-day10` or hasn't propagated yet (wait 2–5 minutes, re-run the job).
- `no revision holds 100%`: you skipped the pin in Step 4.

#### Step 6: Ship a bad v3: the probe fails and the rollback step restores 100% to the stable revision

**Goal:** A commit that packages `day10/BROKEN` (its `/health` returns 500). The canary job fails, the rollback step runs, and `promote` never asks for approval.
**Why:** *Resiliency strategy*: an automated health gate plus an automated rollback ([traffic splitting](https://learn.microsoft.com/en-us/azure/container-apps/traffic-splitting), [workflow syntax: if/failure()](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax)).

**PowerShell**
```powershell
# Add the BROKEN marker (copied into the image by COPY . .), commit and push.
New-Item -ItemType File -Force -Path day10/BROKEN | Out-Null
git add day10/BROKEN; git commit -m "Day 10: bad release (health 500)"; git push
# Follow the run (expect it to fail in canary).
Start-Sleep 10; $run = gh run list --repo $env:GH_REPO --branch $env:GH_BRANCH --limit 1 --json databaseId --jq '.[0].databaseId'
gh run watch $run --repo $env:GH_REPO --exit-status
# Traffic is back: the previous candidate (now stable) holds 100%, the bad revision 0%.
az containerapp ingress traffic show --name $env:ACA_APP --resource-group $env:RG -o table
# Remove the marker so the branch is healthy again (this push runs one more good canary; approve or cancel it).
git rm -q day10/BROKEN; git commit -m "Day 10: remove BROKEN"; git push
```

**Ubuntu (bash)**
```bash
# Add the BROKEN marker (copied into the image by COPY . .), commit and push.
touch day10/BROKEN
git add day10/BROKEN && git commit -m "Day 10: bad release (health 500)" && git push
# Follow the run (expect it to fail in canary).
sleep 10; RUN=$(gh run list --repo "$GH_REPO" --branch "$GH_BRANCH" --limit 1 --json databaseId --jq '.[0].databaseId')
gh run watch "$RUN" --repo "$GH_REPO" --exit-status
# Traffic is back: the previous candidate (now stable) holds 100%, the bad revision 0%.
az containerapp ingress traffic show --name "$ACA_APP" --resource-group "$RG" -o table
# Remove the marker so the branch is healthy again (this push runs one more good canary; approve or cancel it).
git rm -q day10/BROKEN && git commit -m "Day 10: remove BROKEN" && git push
```

**Expected result:** `gh run watch` exits non-zero. In the run, *Probe candidate /health* shows `probe n -> 500` and `::error::10 of 10 probes failed`, *Roll back to the stable revision* ran, and `promote` is **skipped** (no approval prompt). The traffic table shows the v2 revision at 100 and the bad revision at 0 ([workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax)).
**Common errors:** the rollback step is skipped: the failure happened *before* the candidate existed (`steps.deploy.outcome` wasn't `success`), so there was nothing to roll back.

#### Verify Lab B

**PowerShell**
```powershell
# Revisions with active state, traffic weight and creation time.
az containerapp revision list --name $env:ACA_APP --resource-group $env:RG --query "[].{name:name, active:properties.active, traffic:properties.trafficWeight, created:properties.createdTime}" -o table
# Workflow runs on the lab branch with their conclusions.
gh run list --repo $env:GH_REPO --branch $env:GH_BRANCH --limit 5
# Deployment history GitHub recorded per environment.
gh api "repos/$env:GH_REPO/deployments?per_page=10" --jq '.[] | [.environment, .ref, .created_at] | @tsv'
```

**Ubuntu (bash)**
```bash
# Revisions with active state, traffic weight and creation time.
az containerapp revision list --name "$ACA_APP" --resource-group "$RG" --query "[].{name:name, active:properties.active, traffic:properties.trafficWeight, created:properties.createdTime}" -o table
# Workflow runs on the lab branch with their conclusions.
gh run list --repo "$GH_REPO" --branch "$GH_BRANCH" --limit 5
# Deployment history GitHub recorded per environment.
gh api "repos/$GH_REPO/deployments?per_page=10" --jq '.[] | [.environment, .ref, .created_at] | @tsv'
```

**Expected result:** `--v1`, `--r<v2>` (traffic 100), `--r<bad>` (0) and possibly the last good run's revision; runs: success (build only), success, failure, …; deployments to `day10-canary` and `day10-prod` from `day10-containers` ([az containerapp revision](https://learn.microsoft.com/en-us/cli/azure/containerapp/revision?view=azure-cli-latest), [REST: deployments](https://docs.github.com/en/rest/deployments/deployments)).

---

### Lab C (optional, 10 min, ₹0): feature-flag kill switch + Copilot prompts

**Goal:** A Free-tier App Configuration store with a **Switch** flag you turn on and off, which is the "release without redeploy" lever. Then prompts that let Copilot draft or review today's YAML.
**Why:** *Feature flags* and *A/B testing* in the strategy bullet ([feature management](https://learn.microsoft.com/en-us/azure/azure-app-configuration/concept-feature-management)). The CLI default SKU is **Standard**, so pass `--sku Free` (one Free store per subscription) ([az appconfig](https://learn.microsoft.com/en-us/cli/azure/appconfig?view=azure-cli-latest)).

**PowerShell**
```powershell
# Free-tier store in the lab resource group (removed by the same cleanup).
$env:APPCS = "appcs-az401-d10-$env:SUFFIX"
az appconfig create --name $env:APPCS --resource-group $env:RG --location $env:LOC --sku Free -o none
# Create the flag (off by default), then release the feature by turning it on: no deployment involved.
az appconfig feature set --name $env:APPCS --feature NewCheckout --yes -o none
az appconfig feature enable --name $env:APPCS --feature NewCheckout --yes -o none
# Kill switch: incident? turn it off in seconds, then confirm the state.
az appconfig feature disable --name $env:APPCS --feature NewCheckout --yes -o none
az appconfig feature show --name $env:APPCS --feature NewCheckout --query "{feature:name, state:state}" -o table
```

**Ubuntu (bash)**
```bash
# Free-tier store in the lab resource group (removed by the same cleanup).
export APPCS="appcs-az401-d10-$SUFFIX"
az appconfig create --name "$APPCS" --resource-group "$RG" --location "$LOC" --sku Free -o none
# Create the flag (off by default), then release the feature by turning it on: no deployment involved.
az appconfig feature set --name "$APPCS" --feature NewCheckout --yes -o none
az appconfig feature enable --name "$APPCS" --feature NewCheckout --yes -o none
# Kill switch: incident? turn it off in seconds, then confirm the state.
az appconfig feature disable --name "$APPCS" --feature NewCheckout --yes -o none
az appconfig feature show --name "$APPCS" --feature NewCheckout --query "{feature:name, state:state}" -o table
```

**Expected result:** `NewCheckout  off` ([az appconfig feature](https://learn.microsoft.com/en-us/cli/azure/appconfig/feature?view=azure-cli-latest)). In the portal (**App Configuration → Operations → Feature manager**) you can turn the same flag into a **Rollout** (percentage/targeting) or **Experiment** (variants for A/B) flag ([feature management](https://learn.microsoft.com/en-us/azure/azure-app-configuration/concept-feature-management)).
**Common errors:** `The subscription has reached its limit of Free stores`: you already have a Free store. Reuse it (`--name <existing>`) or skip this lab.

**Copilot prompts** (Copilot Chat agent mode in VS Code, or Copilot in the cloud on github.com; review every line before committing) ([Copilot on GitHub.com](https://docs.github.com/en/copilot/concepts/copilot-surfaces/copilot-on-github)):
1. *"Review `day10/azure-pipelines.yml`. Which lifecycle hooks run per strategy if I change `runOnce` to `canary: increments: [10, 50]`? Cite learn.microsoft.com."*
2. *"In `.github/workflows/day10-container-canary.yml`, add a manual `rollback` job triggered by `workflow_dispatch` that sets the previous revision to 100% using `azure/login@v3` OIDC and environment `day10-prod`. Least-privilege permissions, timeout-minutes, no secrets."*
3. *"Explain why `environment:` on the canary job changes the OIDC `sub` claim, and what federated credential subject my repo needs (immutable format)."*

---
## 3. Cleanup (you run it; nothing is deleted for you)

Run this **today** when you finish. The S1 plan bills about ₹8.18 per hour until the resource group is gone ([Azure Retail Prices API](https://prices.azure.com/api/retail/prices)). Each command only touches today's `rg-az401-day10`, `az401-day10-*`, `day10-*`, `sc-az401-day10` or `az401-day10-web` names. Check the names in your shell before you press Enter.

#### Step 1: Azure: delete the lab resource group (plan, web app + slot, Container Apps, identity, App Configuration, role assignment)

**PowerShell**
```powershell
# List what's inside first, so you know exactly what the next command removes.
az resource list --resource-group $env:RG --query "[].{name:name, type:type}" -o table
# Delete the whole group: S1 plan + web app + staging slot, Container Apps env + app, managed identity (and its federated credentials), App Configuration store. --no-wait returns immediately.
az group delete --name $env:RG --yes --no-wait
# Re-run after a few minutes until it prints false.
az group exists --name $env:RG
```

**Ubuntu (bash)**
```bash
# List what's inside first, so you know exactly what the next command removes.
az resource list --resource-group "$RG" --query "[].{name:name, type:type}" -o table
# Delete the whole group: S1 plan + web app + staging slot, Container Apps env + app, managed identity (and its federated credentials), App Configuration store. --no-wait returns immediately.
az group delete --name "$RG" --yes --no-wait
# Re-run after a few minutes until it prints false.
az group exists --name "$RG"
```

Role assignments scoped to the group go with it ([az group](https://learn.microsoft.com/en-us/cli/azure/group?view=azure-cli-latest)). If you only want to stop the hourly charge but keep Lab B, delete just the plan side instead: `az webapp delete` for the app, then `az appservice plan delete` for the plan (shown in both shells below).

**PowerShell**
```powershell
# Optional alternative: remove only the web app (slots go with it) and then the S1 plan; keeps Container Apps.
az webapp delete --name $env:WEBAPP --resource-group $env:RG
az appservice plan delete --name $env:PLAN --resource-group $env:RG --yes
```

**Ubuntu (bash)**
```bash
# Optional alternative: remove only the web app (slots go with it) and then the S1 plan; keeps Container Apps.
az webapp delete --name "$WEBAPP" --resource-group "$RG"
az appservice plan delete --name "$PLAN" --resource-group "$RG" --yes
```

#### Step 2: Azure DevOps: pipeline, environments, service connection, branches

**PowerShell**
```powershell
# Delete the pipeline (its runs and pipeline variables go with it).
az pipelines delete --id (az pipelines show --name $env:PIPE --query id -o tsv) --yes
# Delete both environments (REST DELETE by ID, looked up by name). Short-lived Entra token for Azure DevOps.
$adoTok = az account get-access-token --resource 499b84ac-1321-427f-aa17-267ca6975798 --query accessToken -o tsv; $h = @{ Authorization = "Bearer $adoTok" }
(Invoke-RestMethod -Uri "https://dev.azure.com/$env:ORG/$env:PROJ/_apis/distributedtask/environments?api-version=7.1" -Headers $h).value | Where-Object { $_.name -like "az401-day10-*" } |
  ForEach-Object { Invoke-RestMethod -Method Delete -Uri "https://dev.azure.com/$env:ORG/$env:PROJ/_apis/distributedtask/environments/$($_.id)?api-version=7.1" -Headers $h; "deleted $($_.name)" }
# Delete the WIF service connection.
az devops service-endpoint delete --id (az devops service-endpoint list --query "[?name=='$env:SC'].id | [0]" -o tsv) --yes
# Delete both lab branches in Azure Repos.
Set-Location "$env:WORK/ado"; git push origin --delete $env:ADO_BRANCH hotfix/day10-greeting
```

**Ubuntu (bash)**
```bash
# Delete the pipeline (its runs and pipeline variables go with it).
az pipelines delete --id "$(az pipelines show --name "$PIPE" --query id -o tsv)" --yes
# Delete both environments (REST DELETE by ID, looked up by name). Short-lived Entra token for Azure DevOps.
ADO_TOK=$(az account get-access-token --resource 499b84ac-1321-427f-aa17-267ca6975798 --query accessToken -o tsv)
for id in $(curl -s -H "Authorization: Bearer $ADO_TOK" "https://dev.azure.com/$ORG/$PROJ/_apis/distributedtask/environments?api-version=7.1" | jq -r '.value[] | select(.name|startswith("az401-day10-")) | .id'); do
  curl -s -o /dev/null -w "deleted $id: %{http_code}\n" -X DELETE -H "Authorization: Bearer $ADO_TOK" "https://dev.azure.com/$ORG/$PROJ/_apis/distributedtask/environments/$id?api-version=7.1"; done
# Delete the WIF service connection.
az devops service-endpoint delete --id "$(az devops service-endpoint list --query "[?name=='$SC'].id | [0]" -o tsv)" --yes
# Delete both lab branches in Azure Repos.
cd "$WORK/ado" && git push origin --delete "$ADO_BRANCH" hotfix/day10-greeting
```

Then check **Microsoft Entra ID → App registrations → All applications** for an app registration Azure DevOps created for `sc-az401-day10`. If it's still there, delete it in the portal (same as Day 7) ([az pipelines](https://learn.microsoft.com/en-us/cli/azure/pipelines?view=azure-cli-latest), [az devops service-endpoint](https://learn.microsoft.com/en-us/cli/azure/devops/service-endpoint?view=azure-cli-latest), [REST Environments - Delete](https://learn.microsoft.com/en-us/rest/api/azure/devops/distributedtask/environments/delete?view=azure-devops-rest-7.1)).

#### Step 3: GitHub: environments, variables, branch, package

**PowerShell**
```powershell
# Delete both environments (their branch policies and reviewers go with them).
foreach ($e in "day10-canary", "day10-prod") { gh api -X DELETE "repos/$env:GH_REPO/environments/$e" }
# Delete the six repository variables.
foreach ($v in "AZURE_CLIENT_ID", "AZURE_TENANT_ID", "AZURE_SUBSCRIPTION_ID", "ACA_APP", "ACA_RG", "DEPLOY_ENABLED") { gh variable delete $v --repo $env:GH_REPO }
# Delete the lab branch (the workflow file lives only there).
Set-Location "$env:WORK/gh"; git push origin --delete $env:GH_BRANCH
# Package deletion needs the delete:packages scope; add it, then delete the container package.
gh auth refresh -s read:packages,delete:packages
gh api -X DELETE "/user/packages/container/az401-day10-web"
```

**Ubuntu (bash)**
```bash
# Delete both environments (their branch policies and reviewers go with them).
for e in day10-canary day10-prod; do gh api -X DELETE "repos/$GH_REPO/environments/$e"; done
# Delete the six repository variables.
for v in AZURE_CLIENT_ID AZURE_TENANT_ID AZURE_SUBSCRIPTION_ID ACA_APP ACA_RG DEPLOY_ENABLED; do gh variable delete "$v" --repo "$GH_REPO"; done
# Delete the lab branch (the workflow file lives only there).
cd "$WORK/gh" && git push origin --delete "$GH_BRANCH"
# Package deletion needs the delete:packages scope; add it, then delete the container package.
gh auth refresh -s read:packages,delete:packages
gh api -X DELETE "/user/packages/container/az401-day10-web"
```

([REST: environments](https://docs.github.com/en/rest/deployments/environments), [gh variable](https://cli.github.com/manual/gh_variable_delete), [REST: packages](https://docs.github.com/en/rest/packages/packages))

#### Step 4: Local work folder (optional)

**PowerShell**
```powershell
# Remove both local clones (Azure Repos and GitHub) for today.
Set-Location $HOME; Remove-Item -Recurse -Force $env:WORK
```

**Ubuntu (bash)**
```bash
# Remove both local clones (Azure Repos and GitHub) for today.
cd ~ && rm -rf "$WORK"
```

**Verify cleanup:** `az group exists --name rg-az401-day10` → `false`; `gh api repos/vijayraavi/az401-lab-app/environments --jq '.environments[].name'` shows no `day10-*`; **Pipelines** has no `az401-day10-deploy` (all three commands work in both shells).

### Low-cost notes

- **Only Lab A costs money**: S1 Linux ≈ ₹8.18/hour in Central India (3 Dec 2026 retail). Deleting the plan stops the meter. Slots add no charge because they share the plan's instances ([Azure Retail Prices API](https://prices.azure.com/api/retail/prices), [slots](https://learn.microsoft.com/en-us/azure/app-service/deploy-staging-slots)).
- P0v3 Linux is slightly cheaper (≈ ₹7.62/hour) and allows 20 slots. Use it if S1 is blocked by quota.
- Container Apps: Consumption plan, `--min-replicas 0`, 0.25 vCPU/0.5 GiB, no Log Analytics (`--logs-destination none`). Today's few minutes of activity sit inside the monthly free grant ([Container Apps pricing](https://azure.microsoft.com/en-us/pricing/details/container-apps/)). The Dedicated plan, private endpoints and planned maintenance have an hourly management meter; Consumption-only environments don't (same page).
- GHCR public packages and standard GitHub-hosted runners in public repos are free ([Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions), [package visibility](https://docs.github.com/en/packages/learn-github-packages/configuring-a-packages-access-control-and-visibility)).
- Azure DevOps runs use the free Microsoft-hosted job: about 4 runs × 3 stages ≈ 25–35 minutes of your 1,800 free minutes ([parallel jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/licensing/concurrent-jobs?view=azure-devops)).

---

## 4. Key takeaways

1. **Pick the strategy from the requirement wording.** Instant all-at-once switch with instant rollback → blue-green (slot swap, ACA labels). Small % of real traffic → canary. User groups/regions → rings. Turn off without redeploy → feature flag. Measure variants → A/B ([safe deployment practices](https://learn.microsoft.com/en-us/devops/operate/safe-deployment-practices), [feature management](https://learn.microsoft.com/en-us/azure/azure-app-configuration/concept-feature-management)).
2. **Deployment jobs:** `runOnce` for PaaS, `rolling` only for VM environments (`maxParallel`), `canary` with `increments` (AKS example). Hooks: `preDeploy` → `deploy` → `routeTraffic` → `postRouteTraffic` → `on: failure|success`. Artifacts download only in `deploy`, and there's no automatic checkout ([deployment jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/deployment-jobs?view=azure-devops)).
3. **Slots:** Standard+ (5), Premium/Isolated (20). The swap warms up the source and keeps the target online. Slot settings stay with the slot. Swap with preview = `preview` → `swap`/`reset`. Auto swap isn't available on Linux. Rollback = swap again. Traffic % + `x-ms-routing-name` = canary on slots ([slots](https://learn.microsoft.com/en-us/azure/app-service/deploy-staging-slots)).
4. **Container Apps:** multiple revision mode + weights totalling 100. Pin the stable revision by name before a canary. Labels give stable per-revision URLs ([traffic splitting](https://learn.microsoft.com/en-us/azure/container-apps/traffic-splitting), [blue-green](https://learn.microsoft.com/en-us/azure/container-apps/blue-green-deployment)).
5. **Order and safety:** DB (additive) → app via `dependsOn`/`needs`; one rollout at a time with `lockBehavior`/exclusive lock or `concurrency`; health check, warm-up status codes and monitor-alert checks stop bad releases ([approvals and checks](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops), [health check](https://learn.microsoft.com/en-us/azure/app-service/monitor-instances-health-check)).
6. **Hotfix:** same pipeline and gates from a `hotfix/*` branch, shorter bake via parameters; out-of-order stage execution needs **Manage stage run order** and respects `isSkippable: false` ([Sprint 281](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/sprint-281-update)).
7. **Secretless:** WIF service connections (Entra issuer; Azure DevOps issuer retires 1 Jul 2027) and `azure/login@v3` OIDC. The federated subject must match `…:environment:<name>`, in the **immutable** `OWNER@ID/REPO@ID` format for new repos ([Sprint 276](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/sprint-276-update), [GitHub OIDC reference](https://docs.github.com/en/actions/reference/security/oidc)).

## Sources

All fetched 3 Dec 2026 (IST).

**Exam**
- [AZ-401 study guide](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/az-401)

**Strategies and feature flags**
- [Safe deployment practices](https://learn.microsoft.com/en-us/devops/operate/safe-deployment-practices) · [App Configuration feature management](https://learn.microsoft.com/en-us/azure/azure-app-configuration/concept-feature-management) · [az appconfig feature](https://learn.microsoft.com/en-us/cli/azure/appconfig/feature?view=azure-cli-latest)

**Azure Pipelines**
- [Deployment jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/deployment-jobs?view=azure-devops) · [jobs.deployment.strategy](https://learn.microsoft.com/en-us/azure/devops/pipelines/yaml-schema/jobs-deployment-strategy?view=azure-pipelines) · [Environments](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/environments?view=azure-devops) · [Approvals and checks](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops) · [Stages](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/stages?view=azure-devops) · [Runtime parameters](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/runtime-parameters?view=azure-devops) · [Variables](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/variables?view=azure-devops)
- Tasks: [AzureWebApp@1](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/azure-web-app-v1?view=azure-pipelines) · [AzureAppServiceManage@0](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/azure-app-service-manage-v0?view=azure-pipelines) · [AzureCLI@2](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/azure-cli-v2?view=azure-pipelines) · [AzureContainerApps@1](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/azure-container-apps-v1?view=azure-pipelines) · [SqlAzureDacpacDeployment@1](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/sql-azure-dacpac-deployment-v1?view=azure-pipelines)
- [Connect to Azure (WIF)](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/connect-to-azure?view=azure-devops) · [Troubleshoot WIF](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/troubleshoot-workload-identity?view=azure-devops) · [Parallel jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/licensing/concurrent-jobs?view=azure-devops)
- Release notes: [Sprint 276](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/sprint-276-update) · [Sprint 281](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/sprint-281-update)
- CLI: [az pipelines](https://learn.microsoft.com/en-us/cli/azure/pipelines?view=azure-cli-latest) · [az pipelines variable](https://learn.microsoft.com/en-us/cli/azure/pipelines/variable?view=azure-cli-latest) · [az pipelines runs](https://learn.microsoft.com/en-us/cli/azure/pipelines/runs?view=azure-cli-latest) · [az devops service-endpoint](https://learn.microsoft.com/en-us/cli/azure/devops/service-endpoint?view=azure-cli-latest) · [REST Environments - Delete](https://learn.microsoft.com/en-us/rest/api/azure/devops/distributedtask/environments/delete?view=azure-devops-rest-7.1)

**App Service**
- [Deployment slots](https://learn.microsoft.com/en-us/azure/app-service/deploy-staging-slots) · [Health check](https://learn.microsoft.com/en-us/azure/app-service/monitor-instances-health-check) · [Hosting plans](https://learn.microsoft.com/en-us/azure/app-service/overview-hosting-plans) · [Service limits](https://learn.microsoft.com/en-us/azure/azure-resource-manager/management/azure-subscription-service-limits) · [Linux pricing](https://azure.microsoft.com/en-us/pricing/details/app-service/linux/) · [Azure Retail Prices API](https://prices.azure.com/api/retail/prices) · [Deploy with GitHub Actions](https://learn.microsoft.com/en-us/azure/app-service/deploy-github-actions)
- CLI: [az appservice plan](https://learn.microsoft.com/en-us/cli/azure/appservice/plan?view=azure-cli-latest) · [az webapp](https://learn.microsoft.com/en-us/cli/azure/webapp?view=azure-cli-latest) · [az webapp config](https://learn.microsoft.com/en-us/cli/azure/webapp/config?view=azure-cli-latest) · [az webapp config appsettings](https://learn.microsoft.com/en-us/cli/azure/webapp/config/appsettings?view=azure-cli-latest) · [az webapp deployment slot](https://learn.microsoft.com/en-us/cli/azure/webapp/deployment/slot?view=azure-cli-latest) · [az webapp traffic-routing](https://learn.microsoft.com/en-us/cli/azure/webapp/traffic-routing?view=azure-cli-latest)

**Container Apps**
- [Revisions](https://learn.microsoft.com/en-us/azure/container-apps/revisions) · [Traffic splitting](https://learn.microsoft.com/en-us/azure/container-apps/traffic-splitting) · [Blue-green deployment](https://learn.microsoft.com/en-us/azure/container-apps/blue-green-deployment) · [GitHub Actions](https://learn.microsoft.com/en-us/azure/container-apps/github-actions) · [Pricing](https://azure.microsoft.com/en-us/pricing/details/container-apps/)
- CLI: [az containerapp](https://learn.microsoft.com/en-us/cli/azure/containerapp?view=azure-cli-latest) · [az containerapp env](https://learn.microsoft.com/en-us/cli/azure/containerapp/env?view=azure-cli-latest) · [az containerapp ingress traffic](https://learn.microsoft.com/en-us/cli/azure/containerapp/ingress/traffic?view=azure-cli-latest) · [az containerapp revision](https://learn.microsoft.com/en-us/cli/azure/containerapp/revision?view=azure-cli-latest)

**Identity (OIDC / WIF)**
- [OIDC with Azure (Microsoft Learn)](https://learn.microsoft.com/en-us/azure/developer/github/connect-from-azure-openid-connect) · [OIDC in Azure (GitHub Docs)](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-azure) · [GitHub OIDC reference (immutable subject claims)](https://docs.github.com/en/actions/reference/security/oidc) · [Immutable subject claims changelog](https://github.blog/changelog/2026-04-23-immutable-subject-claims-for-github-actions-oidc-tokens/) · [REST: OIDC](https://docs.github.com/en/rest/actions/oidc) · [azure/login](https://github.com/Azure/login) · [UAMI federated credential](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation-create-trust-user-assigned-managed-identity) · [az identity federated-credential](https://learn.microsoft.com/en-us/cli/azure/identity/federated-credential?view=azure-cli-latest) · [Built-in roles](https://learn.microsoft.com/en-us/azure/role-based-access-control/built-in-roles) · [az role assignment](https://learn.microsoft.com/en-us/cli/azure/role/assignment?view=azure-cli-latest)

**GitHub Actions and packages**
- [Deployments and environments](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments) · [Manage environments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments) · [Review deployments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/review-deployments) · [Concurrency](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency) · [Workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax) · [Pass job outputs](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/pass-job-outputs) · [Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions)
- [Publish Docker images](https://docs.github.com/en/actions/tutorials/publish-packages/publish-docker-images) · [Container registry](https://docs.github.com/en/packages/working-with-a-github-packages-registry/working-with-the-container-registry) · [Package visibility](https://docs.github.com/en/packages/learn-github-packages/configuring-a-packages-access-control-and-visibility) · REST: [environments](https://docs.github.com/en/rest/deployments/environments) · [deployments](https://docs.github.com/en/rest/deployments/deployments) · [workflow runs](https://docs.github.com/en/rest/actions/workflow-runs) · [packages](https://docs.github.com/en/rest/packages/packages) · [gh variable set](https://cli.github.com/manual/gh_variable_set) · [gh run watch](https://cli.github.com/manual/gh_run_watch)

**Copilot and agentic workflows**
- [Copilot on GitHub.com (Copilot in the cloud)](https://docs.github.com/en/copilot/concepts/copilot-surfaces/copilot-on-github) · [Copilot custom instructions: GitHub Actions helper](https://docs.github.com/en/copilot/tutorials/customization-library/custom-instructions/github-actions-helper) · [GitHub Agentic Workflows GA](https://github.blog/changelog/2026-10-28-github-agentic-workflows-generally-available/) · [Safe outputs](https://github.github.com/gh-aw/reference/safe-outputs/)
