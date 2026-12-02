# Day 9 (Wed 2 Dec 2026): Multi-stage YAML, dependsOn/conditions, matrix/parallelism, templates, variables & variable groups, environments with checks/approvals, and GitHub Agentic Workflows

**Domain 3: Design and implement build and release pipelines (35–40%)**
Study-guide bullets covered today, under *Design and implement Azure DevOps pipelines and GitHub Actions* ([source](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/az-401)):
- Develop pipelines in YAML by using GitHub Copilot
- Design and implement a strategy for job execution order, including parallelism and multi-stage pipelines
- Create reusable pipeline elements, including YAML templates, task groups, variables, and variable groups
- Design and implement checks and approvals by using YAML-based environments
- Design and implement GitHub Agentic Workflows

Day 8 covered *where* jobs run and *what starts* a run. Today is about **what a run looks like inside**: the order of stages and jobs, how they fan out and in, how you reuse and lock down YAML with templates, where values come from (parameters, variables, variable groups), how environments gate a deployment, and how an **agentic workflow** adds AI judgement on top of deterministic CI/CD ([PLAN.md](../PLAN.md)).

Time box: about 3.5 h (45 min concepts, 2.25 h labs, 20 min cheat sheet + questions).
Lab assets reused from Days 1–8: the Entra-backed Azure DevOps organization and project **`az401-lab`** with its Azure Repos repo **`az401-lab`** (Day 1, Day 4 branch policies on `main`), the Microsoft-hosted free parallel job (Day 6), and the **public** GitHub repo **`vijayraavi/az401-lab-app`** with its `main-traceability` ruleset (`require-ab-link` check) ([Day 1 lesson](../day-01/lesson.md), [Day 4 lesson](../day-04/lesson.md), [Day 6 lesson](../day-06/lesson.md), [Day 8 lesson](../day-08/lesson.md)). Everything goes on a new **`day9-multistage`** branch in both repos. Labs A–C create **no Azure resources**, so Azure spend is **₹0**. Azure Pipelines uses the free hosted job, GitHub Actions uses free standard runners on a public repo, and the agentic workflow uses your Copilot Pro AI Credits. You run all labs yourself. Nothing here was run against your Azure subscription, Azure DevOps organization or GitHub repos.

> **Note on the exam.** The study guide says most questions cover GA features, with preview features possible if commonly used ([study guide](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/az-401)). Today only teaches **YAML** pipelines: task groups exist only in Classic pipelines, and YAML uses templates instead ([task groups](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/task-groups?view=azure-devops)). **GitHub Agentic Workflows** went GA on **28 Oct 2026** ([changelog](https://github.blog/changelog/2026-10-28-github-agentic-workflows-generally-available/)). The preview item today is the **Azure DevOps service connection (Preview)**, which lets you use templates from another Azure DevOps organization ([Sprint 275](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/sprint-275-update)).

---

## 1. Concepts

### 1.1 Today's skills on one map

```mermaid
flowchart LR
    R["Pipeline design<br/>Day 9"]:::root
    R --> O["ORDER<br/>stages · jobs · steps<br/>dependsOn · conditions · outputs"]:::order
    R --> P["PARALLELISM<br/>matrix · maxParallel · parallel slicing<br/>GH matrix · fail-fast · max-parallel"]:::par
    R --> T["REUSE<br/>templates: includes vs extends<br/>parameters · expressions<br/>reusable workflows · composite actions"]:::tpl
    R --> V["VALUES<br/>runtime parameters · variables<br/>variable groups · GH vars/secrets"]:::vars
    R --> E["GATES<br/>environments · approvals · required template<br/>GH required reviewers · wait timer · branches"]:::gate
    R --> A["AGENTIC<br/>gh aw · Markdown → .lock.yml<br/>safe-outputs · Copilot authoring"]:::ai
    classDef root fill:#2d3436,stroke:#fdcb6e,stroke-width:3px,color:#ffffff
    classDef order fill:#0984e3,stroke:#074f8a,color:#ffffff
    classDef par fill:#00b894,stroke:#006b56,color:#ffffff
    classDef tpl fill:#6c5ce7,stroke:#3d2f9e,color:#ffffff
    classDef vars fill:#fdcb6e,stroke:#b38a1e,color:#2d3436
    classDef gate fill:#e17055,stroke:#8a3b26,color:#ffffff
    classDef ai fill:#e84393,stroke:#8e1f58,color:#ffffff
```

### 1.2 Multi-stage pipelines and job execution order

Azure Pipelines nests **stages → jobs → steps**. GitHub Actions has no stages. It has **jobs → steps**, and `needs` builds the graph ([migrate from Azure Pipelines](https://docs.github.com/en/actions/tutorials/migrate-to-github-actions/manual-migrations/migrate-from-azure-pipelines)).

| Rule | Azure Pipelines | GitHub Actions |
|---|---|---|
| Default order | **Stages** run one after another, in YAML order. **Jobs** in a stage run in parallel unless they use `dependsOn` ([stages](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/stages?view=azure-devops), [conditions](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/conditions?view=azure-devops)) | All jobs run in parallel unless they use `needs` ([workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax)) |
| Run in parallel | `dependsOn: []` on a stage ([stages](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/stages?view=azure-devops)) | Leave out `needs` |
| Fan-out / fan-in | Several stages `dependsOn: Test`. One stage `dependsOn: [A, B]` (same doc) | `needs: [a, b]` |
| Default condition | Run if **all direct and indirect dependencies succeeded** (`succeeded()`) ([conditions](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/conditions?view=azure-devops)) | `if:` defaults to `success()` ([expressions](https://docs.github.com/en/actions/reference/workflows-and-actions/expressions)) |
| Other status functions | `succeededOrFailed()` (not if canceled), `always()` (even if canceled), `failed()`, `canceled()` (same doc) | `always()`, `failure()`, `cancelled()`, `!cancelled()` (same doc) |
| Custom condition trap | A custom `condition` **replaces** the default. Without `succeeded()` it can run after a failure, or even after cancel. `eq(variables['Build.SourceBranch'], 'refs/heads/main')` alone keeps running when the run is canceled ([conditions](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/conditions?view=azure-devops)) | An `if:` with no status function gets `success()` added for you (same doc) |
| Passing data | Output variable: `##vso[task.setvariable variable=x;isOutput=true]` in a **named** step ([expressions](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/expressions?view=azure-devops)) | Job `outputs:` from `steps.<id>.outputs`, read with `needs.<job>.outputs.<name>` ([pass job outputs](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/pass-job-outputs)) |

**Output variable syntax** (all from [expressions](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/expressions?view=azure-devops) and [define variables](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/variables?view=azure-devops)):
- Job → job, same stage: `dependencies.<job>.outputs['<step>.<var>']`
- Job in a later stage (job `variables:` or job `condition`): `stageDependencies.<stage>.<job>.outputs['<step>.<var>']`
- Stage `condition`: `dependencies.<stage>.outputs['<job>.<step>.<var>']`. The doc's worked examples use this. Its overview table also shows `stageDependencies.<stage>.outputs[...]` and says alternate syntax can work.
- Deployment job (`runOnce`) output: `dependencies.<stage>.outputs['<deployJob>.<deployJob>.<step>.<var>']`
- Outputs reach only the **next downstream stage**. If a later stage also needs them, list the producing stage in its `dependsOn` too ([define variables](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/variables?view=azure-devops)). Lab A does exactly that: `Deploy_prod` has `dependsOn: [Build, Deploy_dev]`.

**Stage controls:**
- `trigger: manual` on a stage: the stage runs only when someone starts it.
- `isSkippable: false`: the stage can't be unticked in *Stages to run* ([stages](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/stages?view=azure-devops)).
- **Out-of-order stage execution** (Sprint 281): skip ahead with *Run stage*, for example to ship a hotfix. It needs the *Manage stage run order* permission. You can't jump past an `isSkippable: false` stage, and the target stage's `condition` is still evaluated. Sprint 281 also added **abandon** and **force-cancel** for runs ([Sprint 281](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/pipelines/sprint-281-update)).
- The stage **`group`** property and the **Stages** view show the run currently deployed to each stage ([Sprint 271](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/sprint-271-update)).
- YAML pipelines have **no queuing policies**. Each run is independent. Use approvals/checks such as **exclusive lock** to serialise deployments ([stages](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/stages?view=azure-devops), [approvals and checks](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops)).

Lab A builds this graph:

```mermaid
flowchart LR
    subgraph B["Stage: Build"]
        T1["Test<br/>matrix node22"]:::job --> P["Package<br/>setver.appVersion (isOutput)<br/>publish day9-app"]:::job
        T2["Test<br/>matrix node24"]:::job --> P
    end
    B --> D["Stage: Deploy_dev<br/>deployment job<br/>env az401-day9-dev<br/>group az401-day9-dev"]:::dev
    B --> PR
    D --> PR["Stage: Deploy_prod<br/>dependsOn: Build + Deploy_dev<br/>env az401-day9-prod"]:::prod
    C{{"Checks on az401-day9-prod<br/>1 Required template (static)<br/>2 Approval (dynamic)"}}:::check -.-> PR
    classDef job fill:#0984e3,stroke:#074f8a,color:#ffffff
    classDef dev fill:#00b894,stroke:#006b56,color:#ffffff
    classDef prod fill:#e17055,stroke:#8a3b26,color:#ffffff
    classDef check fill:#fdcb6e,stroke:#b38a1e,color:#2d3436
```

### 1.3 Parallelism

**Azure Pipelines** ([job strategy](https://learn.microsoft.com/en-us/azure/devops/pipelines/yaml-schema/jobs-job-strategy?view=azure-pipelines), [jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/phases?view=azure-devops)):
- `strategy.matrix` makes one copy of the job per leg. Each leg's keys become variables (`$(nodeVersion)`). Leg names may only use `A–Z a–z 0–9 _`, must start with a letter, and can be at most 100 characters.
- `maxParallel` caps how many legs run at once. Unset or `0` means no limit.
- A matrix can be **generated at runtime**: `matrix: $[ dependencies.generator.outputs['mtrx.legs'] ]` reads a JSON string from an earlier job.
- `strategy.parallel: N` runs N copies of a job for **slicing** (for example, test slicing). Use `System.JobPositionInPhase` and `System.TotalJobsInPhase` to pick a slice.
- Job `timeoutInMinutes` defaults to 60. `0` means the maximum: 360 minutes on Microsoft-hosted agents for a public project and repo, 60 for a private one (unless you buy extra capacity), and forever on self-hosted agents ([jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/phases?view=azure-devops)).
- **Licensing reality:** one parallel job = one job at a time, org-wide. With the free tier, matrix legs **queue** and run one by one ([parallel jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/licensing/concurrent-jobs?view=azure-devops)).

**GitHub Actions** ([workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax), [run job variations](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/run-job-variations)):
- `strategy.matrix` supports `include` and `exclude`, up to **256 jobs per workflow run**.
- `fail-fast` defaults to **true**: if one leg fails, GitHub cancels the in-progress and queued legs.
- `continue-on-error` on a job (for example an `experimental` leg) keeps the other legs running.
- `max-parallel` caps concurrency. By default GitHub runs as many legs as runners allow.

### 1.4 Expressions: compile time vs runtime vs macro

| Syntax | Evaluated | Typical use | Source |
|---|---|---|---|
| `${{ parameters.x }}`, `${{ if }}`, `${{ each }}` | **Compile time**, while templates expand, before the run plan exists | Structure: insert or remove stages/jobs/steps, choose a template, a variable group name or an environment name | [expressions](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/expressions?view=azure-devops), [template expressions](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/template-expressions?view=azure-devops) |
| `$[ ... ]` | **Runtime**, only in `variables` and `condition` | Values from earlier jobs/stages (`dependencies`, `stageDependencies`), `counter()` | [expressions](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/expressions?view=azure-devops) |
| `$(var)` | **Macro**, just before a task runs | Task inputs and scripts | [define variables](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/variables?view=azure-devops) |

Consequences:
- `${{ if eq(parameters.deployProd, true) }}` **removes** a stage from the run. It isn't drawn as skipped.
- `condition:` keeps the stage in the graph and shows it as **skipped**.
- Runtime parameters exist **only during template parsing**, are **immutable after queue**, and **can't hold secrets** ([runtime parameters](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/runtime-parameters?view=azure-devops)).
- Useful functions: `coalesce`, `iif`, `format`, `join`, `split`, `containsValue`, `convertToJson`, `counter` ([expressions](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/expressions?view=azure-devops)).

```mermaid
flowchart TD
    Q["Queue run<br/>runtime parameters chosen"]:::q --> X["Template expansion<br/>${{ }} · if / each / parameters<br/>stages added or REMOVED"]:::c
    X --> PL["Run plan (final YAML)<br/>preview: Pipelines Preview REST API"]:::p
    PL --> RT["Runtime<br/>$[ ] in variables + condition<br/>dependencies / stageDependencies"]:::r
    RT --> M["Task execution<br/>$( ) macro replaced"]:::m
    classDef q fill:#2d3436,stroke:#fdcb6e,color:#ffffff
    classDef c fill:#6c5ce7,stroke:#3d2f9e,color:#ffffff
    classDef p fill:#0984e3,stroke:#074f8a,color:#ffffff
    classDef r fill:#00b894,stroke:#006b56,color:#ffffff
    classDef m fill:#fdcb6e,stroke:#b38a1e,color:#2d3436
```

### 1.5 Templates: includes vs extends, parameters, other repos, security

From [templates](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/templates?view=azure-devops), [template parameters](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/template-parameters?view=azure-devops) and [templates for security](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/templates?view=azure-devops) unless another link is given.

- **Includes** templates insert stages, jobs, steps or variables, like `#include`. Use `- template: x.yml` under `stages:`, `jobs:`, `steps:` or `variables:`.
- **Extends** templates define the **outer structure** of the pipeline (like inheritance), using `extends: template: x.yml`. The pipeline can only pass typed parameters into the extension points the template offers. Extends is the recommended starting point for secure pipelines.
- **Parameters** need a `name` and a `type`. They can't be optional, so give them a default. Defaults must be literals. Types: `string`, `number`, `boolean`, `object`, `step`, `stepList`, `job`, `jobList`, `deployment`, `deploymentList`, `stage`, `stageList`. Use `values:` to restrict the choices.
- **Limits:** at most 100 YAML files per pipeline, 100 nesting levels, and 20 MB of parsing memory. Templates must exist when the run starts, so you can't load them from an artifact.
- **Other repositories:** declare `resources.repositories` (`type: git` or `github`), reference the template as `file.yml@alias`, and pin it with `ref:` (a tag or commit) so breaking changes don't hit every pipeline. `@self` points back to the original repo.
- **Cross-organization templates:** use the new **Azure DevOps service connection (Preview)** ([Sprint 275](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/sprint-275-update)).
- **Security features you can enforce in an extends template:**
  - Type-safe parameters (for example, pools restricted with `values:`).
  - Filtering `stepList` items, for example dropping `Bash@`, `CmdLine@` and `PowerShell@` tasks. `script`, `bash` and `pwsh` shortcuts are those tasks.
  - Template-inserted steps such as a credential scan before and after user steps.
  - Step `target:` containers.
  - Restricted logging commands.
  - `isSkippable: false` stages ([stages](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/stages?view=azure-devops)).
- **Enforcement:** templates only protect you if a **protected resource** requires them. Add a **Required template** check (repository type, repository, ref, path) to an environment, service connection, agent pool, repository, variable group or secure file. A stage that uses the resource fails if the pipeline doesn't **extend** that template ([approvals and checks](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops)). The check runs in the **static** group, before approvals (same doc). A community walkthrough confirms it works on environments, and notes that for a same-project Azure Repos repo you enter just the repo name ([josh-ops](https://josh-ops.com/posts/extends-template/)).
- **Task groups** are Classic-only. Templates are the YAML replacement ([task groups](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/task-groups?view=azure-devops)).

```mermaid
flowchart LR
    PIPE["azure-pipelines.yml<br/>extends: /day9/pipelines/day9-extends.yml<br/>parameters only"]:::pipe --> TPL["day9-extends.yml<br/>typed params · stepList filter<br/>stages from build-jobs.yml + deploy-stage.yml"]:::tpl
    BY["azure-pipelines-bypass.yml<br/>no extends"]:::bad --> ENV
    TPL --> ENV{{"Environment az401-day9-prod<br/>Required template check"}}:::chk
    ENV -->|"extends matches"| OK["Approval → deploy ✔"]:::ok
    ENV -->|"no / other template"| NO["Stage fails ✖<br/>never reaches approval"]:::bad
    classDef pipe fill:#0984e3,stroke:#074f8a,color:#ffffff
    classDef tpl fill:#6c5ce7,stroke:#3d2f9e,color:#ffffff
    classDef chk fill:#fdcb6e,stroke:#b38a1e,color:#2d3436
    classDef ok fill:#00b894,stroke:#006b56,color:#ffffff
    classDef bad fill:#d63031,stroke:#7f1d1d,color:#ffffff
```

### 1.6 Variables, variable groups and parameters

| | Runtime parameter | Variable | Variable group |
|---|---|---|---|
| Typed | Yes (`boolean`, `number`, `object`, …) | No (string) | No (string) |
| When resolved | Template parsing (queue). Immutable after that | Runtime | Runtime |
| Secrets | **No** | Secret variables set in pipeline settings (UI) | Yes (lock icon) or **linked to Azure Key Vault** |
| Scope | Pipeline/template | Root, stage or job | Linked at root, stage or job via `- group: name` (also from templates) |
| Sources | [runtime parameters](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/runtime-parameters?view=azure-devops) | [define variables](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/variables?view=azure-devops) | [variable groups](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/variable-groups?view=azure-devops) |

Rules the exam likes:
- **Precedence:** job-level YAML beats stage-level, which beats pipeline-level, which beats queue time, which beats the pipeline settings UI. In the **same** scope, the **last** definition wins. You can't override a YAML-defined variable at queue time ([define variables](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/variables?view=azure-devops)).
- **Mixing groups and names:** when you use variable groups, write the other variables as `- name: … value: …` items. Same-name variables in two groups at the same scope **collide unpredictably** ([variable groups](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/variable-groups?view=azure-devops)).
- **Authorisation:** a YAML pipeline must be **authorized** to use a variable group, either through *Pipeline permissions* (or *Open access*) or with `az pipelines variable-group create --authorize true`. Otherwise anyone who can push YAML could read its secrets. Variable groups can also carry approvals and checks ([variable groups](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/variable-groups?view=azure-devops), [approvals and checks](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops)).
- **Secrets in scripts:** secret variables aren't passed into scripts automatically. Map them with `env:` ([variable groups](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/variable-groups?view=azure-devops)).
- **GitHub equivalents:** `vars` (configuration variables at org, repo or **environment** level) and `secrets`. Workflow-level `env` is **not** passed to a reusable workflow. Share values through `vars`, inputs or outputs instead ([reusable workflows](https://docs.github.com/en/actions/reference/workflows-and-actions/reusable-workflows), [variables](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-variables)).

### 1.7 Environments, checks and approvals: Azure DevOps vs GitHub

Day 7 used one environment as a release gate. Here is the full comparison.

| Topic | Azure DevOps environment | GitHub environment |
|---|---|---|
| What it is | A logical deploy target with **deployment history** and **commit/work-item traceability**. Can hold Kubernetes and VM resources ([environments](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/environments?view=azure-devops)) | A deployment target with protection rules, environment **secrets** and **variables** ([deployments and environments](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments)) |
| Auto-create | YAML that names a missing environment creates it if the user is known. Otherwise the run fails (same doc) | A workflow that references a missing environment creates it with **no protection** ([manage environments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)). Create and protect it first |
| Who sets gates | Resource owners in the **web UI**. Checks are **not in YAML**, so a YAML author can't remove them ([approvals and checks](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops)) | Repo admins in **Settings → Environments** |
| Human approval | **Approvals** check: users or groups (one member of a group is enough), instructions, allow or block self-approval, timeout → stage **skipped**, **deferred approval** (same doc) | **Required reviewers**: up to **6** users/teams, **one** approval suffices, optional **prevent self-review** ([deployments and environments](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments)) |
| Other gates | Branch control, **Required template**, Evaluate artifact (static checks), Business hours, Invoke Azure Function / REST API, Query Azure Monitor alerts, **Exclusive lock** ([approvals and checks](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops)) | **Wait timer** (1–43,200 min), **deployment branches and tags**, custom protection rules from GitHub Apps (max 6 enabled per environment), admin bypass on/off (same doc) |
| Plan limits | Included in Azure DevOps | On **Free, Pro and Team**, required reviewers and wait timers work **only on public repos**. Deployment branch rules also work on private repos for Pro/Team (same doc). Your `az401-lab-app` is public, so everything works on your Pro plan |
| Job keyword | `deployment:` job + `environment:` | `environment:` on a job. `deployment: false` (Mar 2026) uses the environment's secrets/vars without creating a deployment. Reviewers and wait timers still apply, and custom protection rules then fail ([changelog](https://github.blog/changelog/2026-03-19-github-actions-late-march-2026-updates/), [deploying with GitHub Actions](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/control-deployments)) |

Deployment jobs ([deployment jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/deployment-jobs?view=azure-devops)):
- They **don't check out the repo automatically**. Add `checkout: self` if you need it.
- Artifact download is auto-injected only in the `deploy` hook. Use `download: none` or name a specific artifact to limit it.
- Strategies: `runOnce`, `rolling` (VM resources only) and `canary`. Day 10 goes deeper.

### 1.8 GitHub Actions reuse: reusable workflows vs composite actions

| | Reusable workflow (`on: workflow_call`) | Composite action (`runs.using: composite`) |
|---|---|---|
| Contains | **Jobs** (each with its own `runs-on`) | **Steps** only. Runs as **one step** of the caller's job |
| Called from | A job: `jobs.x.uses: owner/repo/.github/workflows/f.yml@ref` or `./.github/workflows/f.yml` | A step: `uses: ./path` or `owner/repo@ref` |
| Logging | Every job and step logged separately | Logged as a single step |
| Secrets | `secrets:` or `secrets: inherit` | Can't use secrets directly. Pass them as inputs |
| Nesting | Up to **10 levels**, at most **50** unique reusable workflows per run (raised from 4/20 in Nov 2025) | Up to 10 composite actions nested in one workflow |
| Marketplace | Can't be published | Can be published |
| Sources | [reusing workflow configurations](https://docs.github.com/en/actions/concepts/workflows-and-actions/reusing-workflow-configurations), [reusable workflows ref](https://docs.github.com/en/actions/reference/workflows-and-actions/reusable-workflows), [Nov 2025 changelog](https://github.blog/changelog/2025-11-06-new-releases-for-github-actions-november-2025/) | Same + [create a composite action](https://docs.github.com/en/actions/tutorials/create-actions/create-a-composite-action) |

Reusable-workflow gotchas ([reusable workflows ref](https://docs.github.com/en/actions/reference/workflows-and-actions/reusable-workflows), [reuse workflows](https://docs.github.com/en/actions/how-tos/reuse-automations/reuse-workflows)):
- The **calling job** may only use `name`, `uses`, `with`, `secrets`, `strategy`, `needs`, `if`, `concurrency`, `permissions` and `cache-mode`. It **can't set `environment:`**. Put `environment:` on the job **inside** the reusable workflow and pass its name as an input.
- `GITHUB_TOKEN` permissions can only be **reduced** down the chain.
- Workflow-level `env` doesn't flow in either direction.
- GitHub-hosted runner minutes are billed to the **caller**.
- Pin cross-repo calls to a **SHA** for immutability.
- Don't give caller and callee the same `concurrency.group` with `cancel-in-progress: true`, or the caller cancels itself.
- For an environment secret, set `environment` in the reusable job, and the caller must still pass the secret (or use `inherit`). Otherwise it silently resolves to an empty string.
- **Workflow templates** (starter workflows) are copied, not called. Reusable workflows are called by reference ([reusing workflow configurations](https://docs.github.com/en/actions/concepts/workflows-and-actions/reusing-workflow-configurations)).

```mermaid
flowchart LR
    subgraph CD["day9-cd.yml (caller)"]
        M1["test · node 22"]:::job --> PK["package<br/>outputs.version<br/>upload day9-app"]:::job
        M2["test · node 24"]:::job --> PK
        CA[["composite action<br/>day9-node-test"]]:::comp -.-> M1
        CA -.-> M2
        PK --> DD["deploy-dev<br/>uses: day9-deploy.yml"]:::caller
        PK --> DP
        DD --> DP["deploy-prod<br/>needs: package, deploy-dev"]:::caller
    end
    DD --> RW["day9-deploy.yml (reusable)<br/>environment: inputs.environment<br/>concurrency per env"]:::reuse
    DP --> RW
    RW --> G{{"day9-prod protection<br/>required reviewer · wait timer 1 min<br/>branch: day9-multistage"}}:::gate
    classDef job fill:#0984e3,stroke:#074f8a,color:#ffffff
    classDef comp fill:#00b894,stroke:#006b56,color:#ffffff
    classDef caller fill:#6c5ce7,stroke:#3d2f9e,color:#ffffff
    classDef reuse fill:#2d3436,stroke:#fdcb6e,color:#ffffff
    classDef gate fill:#e17055,stroke:#8a3b26,color:#ffffff
```

### 1.9 GitHub Agentic Workflows (`gh aw`)

**What they are.** You write AI-powered repository automation as **Markdown with YAML frontmatter**. Running `gh aw compile` turns the Markdown into a standard **GitHub Actions workflow** (`.lock.yml`), and you **commit both files** ([quick start](https://github.github.com/gh-aw/setup/quick-start/), [how they work](https://github.github.com/gh-aw/introduction/how-they-work/)). Deterministic work (build, test, deploy) stays in normal workflows. Agentic workflows add **judgement**: triage, review, CI-failure analysis and reports. Reusable workflows can be called from agentic workflows so the deterministic logic isn't duplicated ([how they work](https://github.github.com/gh-aw/introduction/how-they-work/), [reusing workflow configurations](https://docs.github.com/en/actions/concepts/workflows-and-actions/reusing-workflow-configurations)).

**Status.**
- Technical preview 13 Feb 2026 ([changelog](https://github.blog/changelog/2026-02-13-github-agentic-workflows-are-now-in-technical-preview/)), public preview 11 Jun 2026 ([changelog](https://github.blog/changelog/2026-06-11-github-agentic-workflows-is-now-in-public-preview/)), **GA 28 Oct 2026**.
- GA covers GitHub Free, Team and Enterprise. The default Copilot CLI engine needs a Copilot licence ([GA changelog](https://github.blog/changelog/2026-10-28-github-agentic-workflows-generally-available/)).

**Anatomy** ([frontmatter](https://github.github.com/gh-aw/reference/frontmatter/), [creating agentic workflows](https://docs.github.com/en/copilot/how-tos/github-agentic-workflows/creating-github-agentic-workflows)):

| Frontmatter key | Meaning |
|---|---|
| `on:` | Same triggers as Actions (`issues`, `pull_request`, `schedule`, `workflow_dispatch`, …). `gh aw new` also offers fuzzy schedules like `schedule: daily` |
| `permissions:` | What the **agent job** can read. Read-only by default. `copilot-requests: write` = org-billed Copilot inference (org-owned repos only). `copilot-requests: none` = use a PAT ([auth](https://github.github.com/gh-aw/reference/auth/), [billing](https://github.github.com/gh-aw/reference/billing/)) |
| `engine:` | `copilot` (default), `claude`, `codex`, `pi`, `gemini` (deprecated), `agy` (experimental) ([engines](https://github.github.com/gh-aw/reference/engines/)) |
| `tools:` | e.g. `github: toolsets: [repos, pull_requests]` (GitHub MCP server), `edit`, `bash`, `web-fetch` |
| `network:` | Egress allow-list (`defaults`) enforced by the **Agent Workflow Firewall** |
| `safe-outputs:` | The **only** write paths: `create-issue`, `add-comment`, `create-pull-request`, `add-labels`, … Each has limits such as `max`. Separate permission-scoped jobs execute them. With no `safe-outputs`, `create-issue` (max 1) is enabled by default ([safe outputs](https://github.github.com/gh-aw/reference/safe-outputs/)) |
| `timeout-minutes`, `max-turns` | Defaults: 20 min for the agent job, 500 turns ([engines](https://github.github.com/gh-aw/reference/engines/)) |
| `strict:` | Default `true`. Workflows compiled with `strict: false` **can't run on public repos** ([frontmatter](https://github.github.com/gh-aw/reference/frontmatter/)) |

**Security model.**
- The agent runs **read-only** in a sandboxed container behind the Agent Workflow Firewall.
- It accesses GitHub content under integrity filter rules.
- Its outputs pass through **safe outputs**, and a dedicated **threat detection** job scans proposed changes before they're applied ([GA changelog](https://github.blog/changelog/2026-10-28-github-agentic-workflows-generally-available/)).
- Prefer `pull_request` over `pull_request_target` ([quick start](https://github.github.com/gh-aw/setup/quick-start/)).

**Authentication for a personal repo like yours:**
- `copilot-requests: write` needs an **organization-owned** repo with centralized Copilot billing. It's **not available in personal repositories**.
- So you store a **fine-grained PAT** (resource owner = your user, *Account permissions → Copilot Requests: Read*) as the repo secret **`COPILOT_GITHUB_TOKEN`**. OAuth `gho_` tokens are rejected ([auth](https://github.github.com/gh-aw/reference/auth/)).
- Inference then counts against **your** Copilot entitlement, and the run also uses Actions minutes (free on public repos) ([billing](https://github.github.com/gh-aw/reference/billing/)).
- This is an AI-provider credential, not Azure access. Azure deployments still use OIDC (Day 12).

**Commands** ([CLI](https://github.github.com/gh-aw/setup/cli/)):

| Command | What it does |
|---|---|
| `gh extension install github/gh-aw` | Installs the extension. gh 2.90+ also prompts automatically ([creating](https://docs.github.com/en/copilot/how-tos/github-agentic-workflows/creating-github-agentic-workflows)) |
| `gh aw init` | Adds `.gitattributes`, the `agentic-workflows` skill, the Copilot custom agent and MCP integration |
| `gh aw new <name>` | Creates a new workflow |
| `gh aw add-wizard githubnext/agentics/<wf>` | Guided install of a sample workflow |
| `gh aw compile` | Compiles to `.lock.yml`. Add `--strict`, `--zizmor` or `--validate` for extra checks |
| `gh aw run <wf>` | Runs a workflow now |
| `gh aw status` | Shows workflow state and last results |
| `gh aw logs` | Downloads logs, including token use |
| `gh aw audit <run>` | Audits or compares a run |
| `gh aw secrets set` | Sets a secret for the workflow |
| `gh aw forecast` | AI-credit budget forecast |

When compiled on the box with gh-aw **v1.2.2** today, a `pull_request` workflow produced these jobs: `pre_activation → activation → agent → detection → safe_outputs → conclusion`, with actions pinned by SHA.

```mermaid
flowchart LR
    MD[".github/workflows/day9-pipeline-reviewer.md<br/>frontmatter + instructions"]:::md -->|"gh aw compile"| LOCK[".lock.yml<br/>SHA-pinned actions · containers"]:::lock
    LOCK --> ACT["pre_activation / activation<br/>who triggered? token valid?"]:::job
    ACT --> AG["agent (read-only)<br/>Copilot CLI · GitHub MCP tools<br/>firewall egress"]:::agent
    AG --> DET["detection<br/>threat scan of outputs"]:::det
    DET --> SO["safe_outputs<br/>add_comment (max 1)<br/>scoped write token"]:::so
    SO --> PRC["PR comment"]:::out
    classDef md fill:#6c5ce7,stroke:#3d2f9e,color:#ffffff
    classDef lock fill:#2d3436,stroke:#fdcb6e,color:#ffffff
    classDef job fill:#0984e3,stroke:#074f8a,color:#ffffff
    classDef agent fill:#e84393,stroke:#8e1f58,color:#ffffff
    classDef det fill:#fdcb6e,stroke:#b38a1e,color:#2d3436
    classDef so fill:#00b894,stroke:#006b56,color:#ffffff
    classDef out fill:#e17055,stroke:#8a3b26,color:#ffffff
```

### 1.10 Authoring pipeline YAML with GitHub Copilot

- **Path-specific custom instructions:** `.github/instructions/actions.instructions.md` with `applyTo: ".github/workflows/**/*.yml"` steers Copilot towards SHA or version pinning, least-privilege `permissions`, `timeout-minutes`, caching, matrices and `if: always()` cleanup ([GitHub Actions helper](https://docs.github.com/en/copilot/tutorials/customization-library/custom-instructions/github-actions-helper)). Lab B Step 1 adds `.github/instructions/pipelines.instructions.md`, which covers workflows and composite actions.
- **Agentic authoring:** after `gh aw init`, ask Copilot agent mode or Copilot CLI with `/agentic-workflows Create a workflow that …`. The agent writes **and compiles** the workflow ([creating agentic workflows](https://docs.github.com/en/copilot/how-tos/github-agentic-workflows/creating-github-agentic-workflows)).
- **Always verify Copilot's YAML with tools:**
  - Azure Pipelines: the **Pipelines Preview** REST API with `previewRun: true` returns the **final YAML after template expansion** without running anything ([Pipelines Preview](https://learn.microsoft.com/en-us/rest/api/azure/devops/pipelines/preview/preview?view=azure-devops-rest-7.1)).
  - GitHub: `actionlint` and `gh aw compile --strict`.
  - Day 8's MCP tools can queue and inspect runs.

### 1.11 What changed recently (teach current features only)

| When | Change | Source |
|---|---|---|
| Nov 2025 | Reusable workflows: 10 nesting levels, 50 workflows per run | [changelog](https://github.blog/changelog/2025-11-06-new-releases-for-github-actions-november-2025/) |
| Mar 2026 | GitHub environments with `deployment: false`, and schedule `timezone` | [changelog](https://github.blog/changelog/2026-03-19-github-actions-late-march-2026-updates/) |
| Sprint 271 | Stage `group` property + **Stages** deployment history view | [Sprint 271](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/sprint-271-update) |
| Sprint 274 | Stage index side panel for large multi-stage pipelines | [Sprint 274](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/sprint-274-update) |
| Sprint 275 | Azure DevOps service connection (Preview): checkout and **templates from another organization** | [Sprint 275](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/sprint-275-update) |
| Sprint 281 | **Out-of-order stage execution**, abandon run, force-cancel run | [Sprint 281](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/pipelines/sprint-281-update) |
| 28 Oct 2026 | **GitHub Agentic Workflows GA** | [changelog](https://github.blog/changelog/2026-10-28-github-agentic-workflows-generally-available/) |

---

## 2. Hands-on labs (about 2.25 h, ₹0 Azure spend)

| Lab | What you build | Platform | Cost |
|---|---|---|---|
| A | **Template-based 3-stage pipeline** (`extends` + job/stage/variable templates, matrix, output variables, `${{ each }}`/`${{ if }}`, runtime parameters, two **variable groups**), environments `az401-day9-dev`/`az401-day9-prod` with **Approval + Required template** checks, final-YAML preview, and a bypass attempt that the check blocks | Azure DevOps | ₹0 (free hosted job, about 10–14 short jobs) |
| B | The **GitHub Actions equivalent**: composite action, **matrix**, `needs`/`if`, job outputs, **reusable workflow** with environments `day9-dev`/`day9-prod` (**required reviewer**, wait timer, branch policy, environment variables), drafted with Copilot custom instructions | GitHub | ₹0 (public repo, standard runners) |
| C | Your **first agentic workflow** with `gh aw`: a PR reviewer for pipeline YAML with `safe-outputs: add-comment`, compiled to `.lock.yml` | GitHub + Copilot | ₹0 Actions. A few Copilot AI Credits per run |
| D (optional) | Copilot + MCP: inspect the multi-stage run, approvals and workflow runs | Both | Your Copilot allowance |

### Prerequisites

#### Accounts and licences

| Item | Requirement | Used in |
|---|---|---|
| **Azure DevOps** | Your Entra-backed org from Day 1, **Basic** access, project `az401-lab` with Azure Repos repo `az401-lab`, and the **Microsoft-hosted free parallel job** (Day 6). The free grant is 1 job, 60 min/run, 1,800 min/month ([parallel jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/licensing/concurrent-jobs?view=azure-devops)) | A, D |
| **GitHub** | Personal account `vijayraavi` on **GitHub Pro** that owns the **public** repo `az401-lab-app`. On Free/Pro, required reviewers and wait timers only work on **public** repos ([deployments and environments](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments)). Standard runners are free in public repos ([Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions)) | B, C |
| **Copilot** | **Copilot Pro** (yours): Copilot Chat/agent mode in VS Code (Lab B Step 1, Lab D) and the default `copilot` engine for `gh aw`, which needs a Copilot licence ([GA changelog](https://github.blog/changelog/2026-10-28-github-agentic-workflows-generally-available/)). No GitHub Enterprise needed | B, C, D |
| **Azure** | Your MCT subscription is only used for `az login`, so the Azure CLI can get an Entra token for Azure DevOps. **No Azure resources are created today** | A |

#### Tools and minimum versions

| Tool | Version | Why |
|---|---|---|
| PowerShell | **7.4+** (`pwsh`) on Windows, or bash on Ubuntu 22.04/24.04 | All commands come in both flavours |
| Git | 2.40+ | Branches, commits, pushes |
| GitHub CLI `gh` | **2.90+** (`gh aw` auto-install prompt). The `gh aw` quick start itself needs 2.0+ ([creating agentic workflows](https://docs.github.com/en/copilot/how-tos/github-agentic-workflows/creating-github-agentic-workflows), [quick start](https://github.github.com/gh-aw/setup/quick-start/)) | Environments, runs, approvals, PR, `gh aw` |
| `gh aw` extension | **v1.2.2** or later (the version used to test-compile today's workflow) ([CLI](https://github.github.com/gh-aw/setup/cli/)). Native Windows isn't listed, so use **WSL** on Windows (Linux, macOS, Windows with WSL) ([quick start](https://github.github.com/gh-aw/setup/quick-start/)) | Lab C |
| Azure CLI + `azure-devops` extension | Current. The extension reference lists **2.92.0 or higher** ([az pipelines](https://learn.microsoft.com/en-us/cli/azure/pipelines?view=azure-cli-latest)) | `az pipelines`, `az devops`, Entra token |
| Node.js | **24 LTS** (22 also fine) | Local tests. The matrix uses 22 and 24 |
| VS Code + GitHub Copilot Chat | Current | Pasting YAML, Copilot drafting |
| jq (bash only) | 1.6+ | JSON in bash |
| actionlint (optional) | 1.7+ | Lints workflow YAML before you push |

#### Permissions and roles

| Where | Role / permission | Needed for |
|---|---|---|
| Azure DevOps `az401-lab` | **Project Administrators** (you created it on Day 1). This covers creating pipelines, environments (Creator role), variable groups, and editing checks as the environment admin ([environments](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/environments?view=azure-devops), [templates](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/templates?view=azure-devops)) | A |
| Azure DevOps Azure Repos `az401-lab` | **Contribute** + **Create branch** (Project Administrators have them) | A |
| GitHub `az401-lab-app` | **Admin** (owner): environments, environment variables, secrets ([manage environments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)) | B, C |
| GitHub account | Create a **fine-grained PAT** with *Account permissions → Copilot Requests: Read* ([auth](https://github.github.com/gh-aw/reference/auth/)) | C |
| Azure subscription | Any role that lets you `az login`. No resource permissions are needed today | A |

#### Sign-in and environment

Sign in once per shell:
- `az login` (pick the MCT subscription). Entra-backed Azure DevOps orgs accept the Azure CLI token.
- `gh auth login --scopes repo,workflow`. The `workflow` scope lets you push workflow files ([quick start](https://github.github.com/gh-aw/setup/quick-start/)).
- `git config --global user.name/user.email`, if not set yet.

Then set the lab-wide **environment variables** in the verify block below. Every later command uses them, so **keep the same shell** or re-run the variable lines.

| Variable (PowerShell / bash) | Value |
|---|---|
| `$env:ORG` / `ORG` | Your Azure DevOps org name |
| `$env:PROJ` / `PROJ` | `az401-lab` |
| `$env:GH_REPO` / `GH_REPO` | `vijayraavi/az401-lab-app` |
| `$env:BRANCH` / `BRANCH` | `day9-multistage` (same branch name in both repos) |
| `$env:WORK` / `WORK` | `~/az401-day9` (work folder) |
| `$env:STORY` / `STORY` | Day 1 user story ID (for `AB#` in the Lab C PR) |
| `$env:PIPE` / `PIPE`, `$env:PIPE_BYPASS` / `PIPE_BYPASS` | `az401-day9-multistage`, `az401-day9-bypass` |

#### Earlier lab outputs this day depends on

| Dependency | From | Used in |
|---|---|---|
| ADO org + project `az401-lab`, Azure Repos repo `az401-lab`, `az devops` defaults | Day 1 Lab A/B | A |
| Microsoft-hosted free parallel job working | Day 6 | A |
| Public repo `vijayraavi/az401-lab-app` with ruleset `main-traceability` (requires `require-ab-link`) | Day 1 Lab C, Day 4 | B, C |
| Day 1 user story ID (for `AB#`) | Day 1 Lab B | C Step 4 |
| Day 7 and Day 8 cleanup done (no `day7-quality-gate` / `day8-azp-check` ruleset, no leftover `day8-triggers` branch). Day 8's GitHub App connection **isn't** needed: today's ADO pipeline uses Azure Repos | Day 7, Day 8 | A, B |
| Day 7 + Day 8 trigger and gate concepts (`trigger`, path filters, environment approvals) | Day 7, Day 8 | A, B |

#### Verify prerequisites

**PowerShell**
```powershell
# Lab-wide environment variables. Replace <org> with your Entra-backed Azure DevOps org name and <story-id> with the Day 1 user story ID.
$env:ORG = "<org>"; $env:PROJ = "az401-lab"; $env:GH_REPO = "vijayraavi/az401-lab-app"; $env:BRANCH = "day9-multistage"; $env:WORK = "$HOME/az401-day9"; $env:STORY = "<story-id>"
# Names created today (used again in cleanup).
$env:PIPE = "az401-day9-multistage"; $env:PIPE_BYPASS = "az401-day9-bypass"
# Tool versions: PowerShell, Git, GitHub CLI, Node, Azure CLI + extensions.
$PSVersionTable.PSVersion; git --version; gh --version; node --version; az version --query '{cli:"azure-cli", ext:extensions}' -o json
# Default org/project for az devops/pipelines, then confirm the project and its Azure Repos repo exist.
az devops configure --defaults organization="https://dev.azure.com/$env:ORG" project="$env:PROJ"
az repos show --repository az401-lab --query "{name:name, defaultBranch:defaultBranch}" -o table
# Existing pipelines and variable groups (expect no az401-day9-* yet).
az pipelines list --query "[].name" -o tsv
az pipelines variable-group list --query "[].name" -o tsv
# gh is signed in as vijayraavi with repo + workflow scopes; the lab repo is public; rulesets and environments today.
gh auth status
gh repo view $env:GH_REPO --json visibility,defaultBranchRef
gh api "repos/$env:GH_REPO/rulesets" --jq '.[].name'
gh api "repos/$env:GH_REPO/environments" --jq '.environments[].name'
```

**Ubuntu (bash)**
```bash
# Lab-wide environment variables. Replace <org> with your Entra-backed Azure DevOps org name and <story-id> with the Day 1 user story ID.
export ORG="<org>" PROJ=az401-lab GH_REPO=vijayraavi/az401-lab-app BRANCH=day9-multistage WORK="$HOME/az401-day9" STORY="<story-id>"
# Names created today (used again in cleanup).
export PIPE=az401-day9-multistage PIPE_BYPASS=az401-day9-bypass
# Tool versions: Git, GitHub CLI, Node, jq, Azure CLI + extensions.
git --version; gh --version; node --version; jq --version; az version --query '{cli:"azure-cli", ext:extensions}' -o json
# Default org/project for az devops/pipelines, then confirm the project and its Azure Repos repo exist.
az devops configure --defaults organization="https://dev.azure.com/$ORG" project="$PROJ"
az repos show --repository az401-lab --query "{name:name, defaultBranch:defaultBranch}" -o table
# Existing pipelines and variable groups (expect no az401-day9-* yet).
az pipelines list --query "[].name" -o tsv
az pipelines variable-group list --query "[].name" -o tsv
# gh is signed in as vijayraavi with repo + workflow scopes; the lab repo is public; rulesets and environments today.
gh auth status
gh repo view "$GH_REPO" --json visibility,defaultBranchRef
gh api "repos/$GH_REPO/rulesets" --jq '.[].name'
gh api "repos/$GH_REPO/environments" --jq '.environments[].name'
```

**Expected result:**
- PowerShell 7.4+, Node `v24.x`, and `azure-cli` with `azure-devops` listed.
- Repo `az401-lab` with default branch `refs/heads/main`.
- No `az401-day9-*` pipelines or variable groups.
- `Logged in to github.com account vijayraavi` with `repo` and `workflow` in the token scopes.
- `"visibility":"PUBLIC"`, default branch `main`, and the single ruleset `main-traceability`.
- The environments list may show Day 7's `loadtest` (if you kept it), but no `day9-*`.

**Common errors:**
- `az devops` asks for login: run `az login` again.
- `gh auth status` lacks `workflow`: run `gh auth refresh -s workflow`. Otherwise pushing `.github/workflows/*` is refused.
- Environments call returns `404`: wrong repo name in `GH_REPO`.

---

### Lab A: Azure DevOps template-based 3-stage pipeline with variable groups and environment checks (60 min, ₹0)

**Lab-specific prerequisites:** the verify block passed. You can push to Azure Repos `az401-lab`. Work folder: `~/az401-day9`.

#### Step 1: Put the app, the templates and two pipelines on branch `day9-multistage`

**Goal:** Azure Repos branch `day9-multistage` with `day9/` (a tiny Node app and tests), `day9/pipelines/` (four templates), `day9/azure-pipelines.yml` (extends the template) and `day9/azure-pipelines-bypass.yml` (doesn't).
**Why:** *Create reusable pipeline elements, including YAML templates … variables*. This uses an **extends** template for structure and security, **includes** templates for jobs, a stage and variables, and typed **parameters** ([templates](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/templates?view=azure-devops), [templates for security](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/templates?view=azure-devops)). A branch keeps Day 4's `main` policies untouched.

**PowerShell**
```powershell
# Work folder + clone of the Day 1 Azure Repos repo (Git Credential Manager signs you in), then create the lab branch.
New-Item -ItemType Directory -Force -Path $env:WORK | Out-Null; Set-Location $env:WORK
git clone "https://dev.azure.com/$env:ORG/$env:PROJ/_git/az401-lab" ado
Set-Location "$env:WORK/ado"; git switch -c $env:BRANCH
# App folders: src (code), test (node:test), pipelines (templates).
New-Item -ItemType Directory -Force -Path day9/src, day9/test, day9/pipelines | Out-Null
# package.json: "npm test" runs the built-in Node test runner; version feeds appVersion.
Set-Content -Path day9/package.json -Value @'
{ "name": "az401-day9", "version": "0.9.0", "private": true, "type": "module",
  "scripts": { "test": "node --test test/" } }
'@
# src/greet.js: one pure function to test.
Set-Content -Path day9/src/greet.js -Value @'
export function greet(name = "AZ-401") { return `Hello, ${name}!`; }
'@
# test/greet.test.js: two unit tests.
Set-Content -Path day9/test/greet.test.js -Value @'
import { test } from "node:test";
import assert from "node:assert/strict";
import { greet } from "../src/greet.js";
test("default name", () => assert.equal(greet(), "Hello, AZ-401!"));
test("custom name", () => assert.equal(greet("Vijay"), "Hello, Vijay!"));
'@
# Run the tests locally first (expect: pass 2).
Push-Location day9; npm test; Pop-Location
# Open the six YAML files in VS Code; paste the contents shown below and save each one.
code day9/azure-pipelines.yml day9/azure-pipelines-bypass.yml day9/pipelines/day9-extends.yml day9/pipelines/build-jobs.yml day9/pipelines/deploy-stage.yml day9/pipelines/vars-common.yml
```

**Ubuntu (bash)**
```bash
# Work folder + clone of the Day 1 Azure Repos repo (Git Credential Manager signs you in), then create the lab branch.
mkdir -p "$WORK" && cd "$WORK"
git clone "https://dev.azure.com/$ORG/$PROJ/_git/az401-lab" ado
cd "$WORK/ado" && git switch -c "$BRANCH"
# App folders: src (code), test (node:test), pipelines (templates).
mkdir -p day9/src day9/test day9/pipelines
# package.json: "npm test" runs the built-in Node test runner; version feeds appVersion.
cat > day9/package.json <<'JSON'
{ "name": "az401-day9", "version": "0.9.0", "private": true, "type": "module",
  "scripts": { "test": "node --test test/" } }
JSON
# src/greet.js: one pure function to test.
cat > day9/src/greet.js <<'JS'
export function greet(name = "AZ-401") { return `Hello, ${name}!`; }
JS
# test/greet.test.js: two unit tests.
cat > day9/test/greet.test.js <<'JS'
import { test } from "node:test";
import assert from "node:assert/strict";
import { greet } from "../src/greet.js";
test("default name", () => assert.equal(greet(), "Hello, AZ-401!"));
test("custom name", () => assert.equal(greet("Vijay"), "Hello, Vijay!"));
JS
# Run the tests locally first (expect: pass 2).
(cd day9 && npm test)
# Open the six YAML files in VS Code; paste the contents shown below and save each one.
code day9/azure-pipelines.yml day9/azure-pipelines-bypass.yml day9/pipelines/day9-extends.yml day9/pipelines/build-jobs.yml day9/pipelines/deploy-stage.yml day9/pipelines/vars-common.yml
```

`day9/azure-pipelines.yml`: the pipeline. Root parameters go straight into the extends template:
```yaml
# CI: pushes to the lab branch that touch day9/ start a run (Day 8 trigger rules).
trigger:
  branches:
    include:
    - day9-multistage
  paths:
    include:
    - day9

# Runtime parameters: typed, shown in the "Run pipeline" panel, fixed once the run is queued.
parameters:
- name: deployProd
  displayName: Deploy to prod (approval + required template)
  type: boolean
  default: true
- name: maxParallel
  displayName: Matrix legs at the same time
  type: number
  default: 1
  values:
  - 1
  - 2

# extends: the WHOLE pipeline structure comes from the template; this file may only pass parameters.
# The prod environment's "Required template" check verifies that this exact template was used.
extends:
  template: /day9/pipelines/day9-extends.yml
  parameters:
    deployProd: ${{ parameters.deployProd }}
    maxParallel: ${{ parameters.maxParallel }}
    # userSteps = the only extension point. The template keeps task steps and drops inline scripts.
    userSteps:
    - task: CopyFiles@2
      displayName: 'User step (allowed task): copy sources'
      inputs:
        SourceFolder: day9/src
        Contents: '*.js'
        TargetFolder: $(Build.ArtifactStagingDirectory)/user-copy
    - script: echo "If you can read this in the log, the template failed to strip inline scripts"
      displayName: 'User step (inline script): should be stripped'
```

`day9/pipelines/day9-extends.yml`: the **extends** template (the approved outer structure):
```yaml
# Extends template = the approved outer structure (Build -> Deploy_dev -> Deploy_prod).
# Typed parameters are the only way a pipeline can influence it.
parameters:
- name: deployProd
  type: boolean
  default: true
- name: maxParallel
  type: number
  default: 1
  values:
  - 1
  - 2
- name: environments
  type: object
  default:
  - dev
  - prod
- name: userSteps
  type: stepList
  default: []

# Variable template: shared non-secret values (appName, artifactName) for every stage.
variables:
- template: /day9/pipelines/vars-common.yml

stages:
# Stage 1: Build & test (matrix) + package (output variable + pipeline artifact).
- stage: Build
  displayName: Build and test
  jobs:
  - template: /day9/pipelines/build-jobs.yml
    parameters:
      maxParallel: ${{ parameters.maxParallel }}
      userSteps: ${{ parameters.userSteps }}

# Stages 2..n: one deploy stage per environment, generated at compile time with ${{ each }}.
# ${{ if }} removes the prod stage from the run entirely when deployProd is false (compile time, not a skip).
- ${{ each env in parameters.environments }}:
  - ${{ if or(ne(env, 'prod'), eq(parameters.deployProd, true)) }}:
    - template: /day9/pipelines/deploy-stage.yml
      parameters:
        envName: ${{ env }}
```

`day9/pipelines/build-jobs.yml`: **job template** with the matrix, the output variable and the filtered extension point:
```yaml
# Job template: Test (matrix) -> Package (dependsOn Test).
parameters:
- name: maxParallel
  type: number
  default: 1
- name: userSteps
  type: stepList
  default: []

jobs:
# Matrix = one copy of the job per leg (Test node22, Test node24). maxParallel caps legs running at once.
# With only the free parallel job, legs queue and run one after another anyway.
- job: Test
  displayName: Unit tests
  pool:
    vmImage: ubuntu-latest
  timeoutInMinutes: 10
  strategy:
    maxParallel: ${{ parameters.maxParallel }}
    matrix:
      node22:
        nodeVersion: '22.x'
      node24:
        nodeVersion: '24.x'
  steps:
  # Install the Node version of this matrix leg (matrix values are ordinary variables).
  - task: UseNode@1
    displayName: Use Node $(nodeVersion)
    inputs:
      version: $(nodeVersion)
  # Run the built-in node:test runner.
  - script: npm test
    workingDirectory: day9
    displayName: npm test on $(nodeVersion)

# Package runs only after ALL matrix legs of Test succeed (default condition: succeeded()).
- job: Package
  displayName: Package and version
  dependsOn: Test
  pool:
    vmImage: ubuntu-latest
  timeoutInMinutes: 10
  steps:
  # Output variable: isOutput=true + a step name make it readable by later jobs/stages.
  - bash: |
      v="$(node -p "require('./package.json').version")-$(Build.BuildId)"
      echo "##vso[task.setvariable variable=appVersion;isOutput=true]$v"
      echo "appVersion=$v"
    name: setver
    workingDirectory: day9
    displayName: Compute appVersion (output variable)
  # Extension point: only steps that are NOT Bash/CmdLine/PowerShell tasks survive (script, bash, pwsh are those tasks).
  - ${{ each step in parameters.userSteps }}:
    - ${{ if not(or(startsWith(step.task, 'Bash'), startsWith(step.task, 'CmdLine'), startsWith(step.task, 'PowerShell'))) }}:
      - ${{ step }}
  # Pipeline artifact consumed by the deploy stages.
  - publish: day9/src
    artifact: day9-app
    displayName: Publish pipeline artifact day9-app
```

`day9/pipelines/deploy-stage.yml`: **stage template** with a deployment job, a variable group and a cross-stage output:
```yaml
# Stage template: one deploy stage for one environment.
parameters:
- name: envName
  type: string
  values:
  - dev
  - prod

stages:
- stage: Deploy_${{ parameters.envName }}
  displayName: Deploy to ${{ parameters.envName }}
  # dev fans out from Build; prod fans in from Build AND Deploy_dev (it needs Build's output variable too).
  ${{ if eq(parameters.envName, 'dev') }}:
    dependsOn: Build
  ${{ else }}:
    dependsOn:
    - Build
    - Deploy_dev
  # A custom condition replaces the default, so keep succeeded() in it. No deploys from PR builds.
  condition: and(succeeded(), ne(variables['Build.Reason'], 'PullRequest'))
  # Variable group chosen at compile time from the parameter: az401-day9-dev or az401-day9-prod.
  variables:
  - group: az401-day9-${{ parameters.envName }}
  jobs:
  # Deployment job: targets the environment, so its checks (approval, required template) run before the stage starts.
  - deployment: Deploy
    displayName: Deploy ${{ parameters.envName }}
    environment: az401-day9-${{ parameters.envName }}
    pool:
      vmImage: ubuntu-latest
    timeoutInMinutes: 10
    # Map Build/Package's output variable into this job (stageDependencies.<stage>.<job>.outputs['<step>.<var>']).
    variables:
      appVersion: $[ stageDependencies.Build.Package.outputs['setver.appVersion'] ]
    strategy:
      runOnce:
        deploy:
          steps:
          # Deployment jobs don't check out code; download only the artifact we need.
          - download: current
            artifact: day9-app
          # Fake deploy: prints values, creates nothing. Secrets must be mapped into env explicitly.
          - bash: |
              echo "Deploying $(appName) $(appVersion) to $(Environment.Name)"
              echo "appMessage from variable group: $(appMessage)"
              echo "apiKey is ${#API_KEY} characters long (value is masked)"
              ls "$(Pipeline.Workspace)/day9-app"
            env:
              API_KEY: $(apiKey)
            displayName: Fake deploy (no Azure resources)
```

`day9/pipelines/vars-common.yml`: **variable template**:
```yaml
# Variable template: non-secret values shared by every stage and job.
variables:
- name: appName
  value: az401-day9
- name: artifactName
  value: day9-app
```

`day9/azure-pipelines-bypass.yml`: the **bypass attempt** used in Step 7:
```yaml
# Bypass attempt: targets the prod environment WITHOUT extending the approved template.
# Expected: the environment's Required template check fails and the stage never starts.
trigger: none

pool:
  vmImage: ubuntu-latest

stages:
- stage: Sneaky
  displayName: Deploy prod without the template
  jobs:
  - deployment: DeployProd
    environment: az401-day9-prod
    strategy:
      runOnce:
        deploy:
          steps:
          - script: echo "This must never run"
```

Works in both (PowerShell and bash, inside `~/az401-day9/ado`):
```bash
# Stage the app + templates + both pipelines, commit, and publish the branch (no pipeline exists yet, so nothing runs).
git add day9
git commit -m "Day 9: multi-stage templates, variable groups, environments"
git push -u origin day9-multistage
```

**Expected result:** `npm test` prints `ℹ pass 2`. The push creates branch `day9-multistage` in Azure Repos.
**Common errors:**
- `SyntaxError: Cannot use import statement`: `"type": "module"` is missing from `package.json`.
- PowerShell mangles the backticks in `greet.js`: use the single-quoted here-string `@'…'@` exactly as shown.
- Git asks for a password: sign in through Git Credential Manager with your Entra account.

#### Step 2: Create two variable groups (one secret each)

**Goal:** Variable groups `az401-day9-dev` and `az401-day9-prod`, each with `appMessage` (plain) and `apiKey` (**secret**, dummy value), **not** authorized for all pipelines.
**Why:** *Create reusable pipeline elements, including … variables, and variable groups*. The stage template picks the group at compile time with `az401-day9-${{ parameters.envName }}`. Leaving `--authorize false` makes you **permit** the pipeline explicitly, which is the safe default for groups holding secrets ([variable groups](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/variable-groups?view=azure-devops), [az pipelines variable-group](https://learn.microsoft.com/en-us/cli/azure/pipelines/variable-group?view=azure-cli-latest)).

**PowerShell**
```powershell
# Dev group with one plain variable; --authorize false = pipelines must be permitted one by one. Keep the numeric ID.
$env:VG_DEV = az pipelines variable-group create --name az401-day9-dev --variables "appMessage=Hello from DEV" --authorize false --query id -o tsv
# Prod group, same shape, different value.
$env:VG_PROD = az pipelines variable-group create --name az401-day9-prod --variables "appMessage=Hello from PROD" --authorize false --query id -o tsv
# Add a SECRET variable to each group (dummy values; never commit real secrets). --secret true hides it in UI, API and logs.
az pipelines variable-group variable create --group-id $env:VG_DEV --name apiKey --secret true --value "dev-not-a-real-key"
az pipelines variable-group variable create --group-id $env:VG_PROD --name apiKey --secret true --value "prod-not-a-real-key-123"
# Check: two groups, authorized = False, apiKey shows as secret with no value.
az pipelines variable-group list --query "[?starts_with(name,'az401-day9')].{id:id, name:name, authorized:authorized}" -o table
az pipelines variable-group variable list --group-id $env:VG_PROD -o table
```

**Ubuntu (bash)**
```bash
# Dev group with one plain variable; --authorize false = pipelines must be permitted one by one. Keep the numeric ID.
export VG_DEV=$(az pipelines variable-group create --name az401-day9-dev --variables "appMessage=Hello from DEV" --authorize false --query id -o tsv)
# Prod group, same shape, different value.
export VG_PROD=$(az pipelines variable-group create --name az401-day9-prod --variables "appMessage=Hello from PROD" --authorize false --query id -o tsv)
# Add a SECRET variable to each group (dummy values; never commit real secrets). --secret true hides it in UI, API and logs.
az pipelines variable-group variable create --group-id "$VG_DEV" --name apiKey --secret true --value "dev-not-a-real-key"
az pipelines variable-group variable create --group-id "$VG_PROD" --name apiKey --secret true --value "prod-not-a-real-key-123"
# Check: two groups, authorized = False, apiKey shows as secret with no value.
az pipelines variable-group list --query "[?starts_with(name,'az401-day9')].{id:id, name:name, authorized:authorized}" -o table
az pipelines variable-group variable list --group-id "$VG_PROD" -o table
```

**Expected result:** two IDs. The list shows both groups with `Authorized False`. `apiKey` shows `Is Secret True` and an empty value.
**Portal path:** **Pipelines → Library → az401-day9-prod** (variables and the lock icon) and its **Pipeline permissions** tab (empty for now).
**Common errors:** `--secret` with no `--value` prompts for the value, or reads `AZURE_DEVOPS_EXT_PIPELINE_VAR_apiKey`, which is fine ([variable groups](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/variable-groups?view=azure-devops)). `VS402962`-style name conflicts mean the group already exists, so delete it or reuse its ID.

#### Step 3: Create both environments, then add an Approval and a Required template check to prod

**Goal:** Environments `az401-day9-dev` (no checks) and `az401-day9-prod` with **Required template** = `day9/pipelines/day9-extends.yml` on `refs/heads/day9-multistage`, plus **Approvals** = you.
**Why:** *Design and implement checks and approvals by using YAML-based environments*. Creating the environments yourself (instead of letting the first run auto-create them) means the checks exist **before** anything can deploy ([environments](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/environments?view=azure-devops)). Required template is a **static** check, so it's evaluated before the approval and a bypass attempt never reaches an approver ([approvals and checks](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops)).

**PowerShell**
```powershell
# Short-lived Entra token for Azure DevOps REST (resource 499b84ac-...); re-run if a call returns 401.
$adoTok = az account get-access-token --resource 499b84ac-1321-427f-aa17-267ca6975798 --query accessToken -o tsv
$h = @{ Authorization = "Bearer $adoTok" }
# Create the two environments (POST distributedtask/environments) and keep their numeric IDs.
$env:ENV_DEV = (Invoke-RestMethod -Method Post -Uri "https://dev.azure.com/$env:ORG/$env:PROJ/_apis/distributedtask/environments?api-version=7.1" `
  -Headers $h -ContentType "application/json" -Body (@{ name = "az401-day9-dev"; description = "AZ-401 Day 9 dev" } | ConvertTo-Json)).id
$env:ENV_PROD = (Invoke-RestMethod -Method Post -Uri "https://dev.azure.com/$env:ORG/$env:PROJ/_apis/distributedtask/environments?api-version=7.1" `
  -Headers $h -ContentType "application/json" -Body (@{ name = "az401-day9-prod"; description = "AZ-401 Day 9 prod (approval + required template)" } | ConvertTo-Json)).id
"$env:ENV_DEV $env:ENV_PROD"
```

**Ubuntu (bash)**
```bash
# Short-lived Entra token for Azure DevOps REST (resource 499b84ac-...); re-run if a call returns 401. Not exported on purpose.
ADO_TOK=$(az account get-access-token --resource 499b84ac-1321-427f-aa17-267ca6975798 --query accessToken -o tsv)
# Create the two environments (POST distributedtask/environments) and keep their numeric IDs.
export ENV_DEV=$(curl -s -X POST -H "Authorization: Bearer $ADO_TOK" -H "Content-Type: application/json" \
  -d '{"name":"az401-day9-dev","description":"AZ-401 Day 9 dev"}' \
  "https://dev.azure.com/$ORG/$PROJ/_apis/distributedtask/environments?api-version=7.1" | jq -r .id)
export ENV_PROD=$(curl -s -X POST -H "Authorization: Bearer $ADO_TOK" -H "Content-Type: application/json" \
  -d '{"name":"az401-day9-prod","description":"AZ-401 Day 9 prod (approval + required template)"}' \
  "https://dev.azure.com/$ORG/$PROJ/_apis/distributedtask/environments?api-version=7.1" | jq -r .id)
echo "$ENV_DEV $ENV_PROD"
```

([REST Environments - Add](https://learn.microsoft.com/en-us/rest/api/azure/devops/distributedtask/environments/add?view=azure-devops-rest-7.1))

**Portal path (Required template):** **Pipelines → Environments → az401-day9-prod → ⋮ → Approvals and checks → + → Required template → Next**, then:
- Repository type: **Azure Repos**.
- Repository: `az401-lab`. Same project, so no project prefix ([josh-ops](https://josh-ops.com/posts/extends-template/)).
- Ref: `refs/heads/day9-multistage`.
- Path to required template: `day9/pipelines/day9-extends.yml`.
- **Create** ([approvals and checks](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops)).

**Portal path (Approval):** on the same tab, **+ → Approvals → Next**, then:
- Approvers: *you*.
- Instructions: `Day 9: approve only if Deploy_dev printed the right appVersion`.
- Leave *Allow approvers to approve their own runs* **checked**, because you're the only approver.
- Timeout: `1` hour.
- **Create**. If the approval isn't given within the timeout, the stage is **skipped** (same doc).

Verify the checks on prod:

**PowerShell**
```powershell
# List check configurations on the prod environment (type name + timeout); this API needs the preview version.
(Invoke-RestMethod -Uri "https://dev.azure.com/$env:ORG/$env:PROJ/_apis/pipelines/checks/configurations?resourceType=environment&resourceId=$env:ENV_PROD&api-version=7.1-preview.1" -Headers $h).value |
  Select-Object id, @{n='type';e={$_.type.name}}, timeout
```

**Ubuntu (bash)**
```bash
# List check configurations on the prod environment (type name + timeout); this API needs the preview version.
curl -s -H "Authorization: Bearer $ADO_TOK" \
  "https://dev.azure.com/$ORG/$PROJ/_apis/pipelines/checks/configurations?resourceType=environment&resourceId=$ENV_PROD&api-version=7.1-preview.1" \
  | jq -r '.value[] | "\(.id)  \(.type.name)  timeout=\(.timeout)"'
```

**Expected result:** two numeric environment IDs, then **two** check rows: one of type `Approval` and one for the required template. The API's type name for that one isn't documented and differs from the UI label *Required template*, so trust the **Approvals and checks** tab ([REST Check Configurations - List](https://learn.microsoft.com/en-us/rest/api/azure/devops/approvalsandchecks/check-configurations/list?view=azure-devops-rest-7.1)).
**Common errors:**
- `409 … already exists`: an earlier run auto-created the environment. Read its ID with `GET …/distributedtask/environments?name=az401-day9-prod&api-version=7.1`.
- **Required template** missing from the **+** list: refresh the page. Checks can sit on environments, service connections, repositories, variable groups, secure files and agent pools (same doc).

#### Step 4: Create both pipelines and preview the final YAML without running anything

**Goal:** Pipelines `az401-day9-multistage` and `az401-day9-bypass` exist (no runs yet). The **Preview** API shows what template expansion produces for `deployProd=false` vs `true`.
**Why:** *Design and implement a strategy for job execution order … multi-stage pipelines* and *Develop pipelines in YAML by using GitHub Copilot*. Before you trust YAML (yours or Copilot's), look at the **final YAML**. `${{ if }}` removes the prod stage at compile time, and the template's filter drops the inline-script user step ([Pipelines Preview](https://learn.microsoft.com/en-us/rest/api/azure/devops/pipelines/preview/preview?view=azure-devops-rest-7.1), [template expressions](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/template-expressions?view=azure-devops)).

**PowerShell**
```powershell
# Create both YAML pipelines from the lab branch without a first run.
az pipelines create --name $env:PIPE --repository az401-lab --repository-type tfsgit --branch $env:BRANCH `
  --yml-path day9/azure-pipelines.yml --skip-first-run true --query id -o tsv
az pipelines create --name $env:PIPE_BYPASS --repository az401-lab --repository-type tfsgit --branch $env:BRANCH `
  --yml-path day9/azure-pipelines-bypass.yml --skip-first-run true --query id -o tsv
# Pipeline ID of the main pipeline (needed by the Preview API).
$env:PIPE_ID = az pipelines show --name $env:PIPE --query id -o tsv
# Preview with deployProd=false: previewRun=true returns the expanded YAML and queues nothing.
$body = @{ previewRun = $true; templateParameters = @{ deployProd = "false" }; resources = @{ repositories = @{ self = @{ refName = "refs/heads/$env:BRANCH" } } } } | ConvertTo-Json -Depth 6
$prev = Invoke-RestMethod -Method Post -Uri "https://dev.azure.com/$env:ORG/$env:PROJ/_apis/pipelines/$env:PIPE_ID/preview?api-version=7.1" -Headers $h -ContentType "application/json" -Body $body
# Show stage names and whether the inline-script user step survived (it must not).
$prev.finalYaml -split "`n" | Select-String -Pattern 'stage: |should be stripped|User step'
# Same preview with deployProd=true: now Deploy_prod appears.
$body = $body -replace '"deployProd":\s*"false"', '"deployProd": "true"'
(Invoke-RestMethod -Method Post -Uri "https://dev.azure.com/$env:ORG/$env:PROJ/_apis/pipelines/$env:PIPE_ID/preview?api-version=7.1" -Headers $h -ContentType "application/json" -Body $body).finalYaml -split "`n" |
  Select-String -Pattern 'stage: '
```

**Ubuntu (bash)**
```bash
# Create both YAML pipelines from the lab branch without a first run.
az pipelines create --name "$PIPE" --repository az401-lab --repository-type tfsgit --branch "$BRANCH" \
  --yml-path day9/azure-pipelines.yml --skip-first-run true --query id -o tsv
az pipelines create --name "$PIPE_BYPASS" --repository az401-lab --repository-type tfsgit --branch "$BRANCH" \
  --yml-path day9/azure-pipelines-bypass.yml --skip-first-run true --query id -o tsv
# Pipeline ID of the main pipeline (needed by the Preview API).
export PIPE_ID=$(az pipelines show --name "$PIPE" --query id -o tsv)
# Preview with deployProd=false: previewRun=true returns the expanded YAML and queues nothing.
for DP in false true; do
  echo "=== deployProd=$DP"
  jq -n --arg ref "refs/heads/$BRANCH" --arg dp "$DP" \
    '{previewRun:true, templateParameters:{deployProd:$dp}, resources:{repositories:{self:{refName:$ref}}}}' \
  | curl -s -X POST -H "Authorization: Bearer $ADO_TOK" -H "Content-Type: application/json" -d @- \
    "https://dev.azure.com/$ORG/$PROJ/_apis/pipelines/$PIPE_ID/preview?api-version=7.1" \
  | jq -r .finalYaml | grep -E 'stage: |should be stripped|User step'
done
```

**Expected result:**
- With `deployProd=false`: `stage: Build` and `stage: Deploy_dev` only. `User step (allowed task): copy sources` is present. There's **no** `should be stripped` line.
- With `deployProd=true`: `Build`, `Deploy_dev`, `Deploy_prod`.
- No run appears under **Pipelines → az401-day9-multistage**.

**Common errors:**
- `400 … Unexpected value` / `parameter … not valid`: a paste error in the templates. The message names the file and line.
- `401`: refresh the token (Step 3 first line).
- `finalYaml` is empty: `refName` must be the full `refs/heads/day9-multistage`.
- PowerShell's `-replace` found nothing: run `$body` to see how `ConvertTo-Json` spaced the JSON.

#### Step 5: Run it, permit the resources, watch the matrix and the output variable, approve prod

**Goal:** One full run: **Build** (2 matrix legs → Package) → **Deploy_dev** → **Deploy_prod** after your approval.
**Why:** *Design and implement a strategy for job execution order, including parallelism*.
- Matrix legs share your single free parallel job, so they queue ([parallel jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/licensing/concurrent-jobs?view=azure-devops)).
- `stageDependencies` carries `appVersion` across stages ([define variables](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/variables?view=azure-devops)).
- Both environment checks gate prod ([approvals and checks](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops)).

**PowerShell**
```powershell
# Queue a run with runtime parameters (space-separated name=value pairs) and keep its ID.
$env:RUN_ID = az pipelines run --name $env:PIPE --branch $env:BRANCH --parameters deployProd=true maxParallel=1 --query id -o tsv; $env:RUN_ID
```

**Ubuntu (bash)**
```bash
# Queue a run with runtime parameters (space-separated name=value pairs) and keep its ID.
export RUN_ID=$(az pipelines run --name "$PIPE" --branch "$BRANCH" --parameters deployProd=true maxParallel=1 --query id -o tsv); echo "$RUN_ID"
```

([az pipelines run](https://learn.microsoft.com/en-us/cli/azure/pipelines?view=azure-cli-latest))

**Portal path:** **Pipelines → az401-day9-multistage → the run**.
1. **Build** runs `Unit tests node22`, then `Unit tests node24` (one after another on the free job), then **Package**. In the Package log, **User step (allowed task): copy sources** is there, and **no** "should be stripped" step exists.
2. **Deploy dev** shows *This pipeline needs permission to access 2 resources* (environment `az401-day9-dev` + variable group `az401-day9-dev`). Click **View → Permit** for each ([variable groups](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/variable-groups?view=azure-devops)). The log prints `Deploying az401-day9 0.9.0-<BuildId> to az401-day9-dev`, `Hello from DEV`, and `apiKey is 18 characters long`. The value itself never appears.
3. **Deploy prod** asks for permission again (prod environment + group). **Permit**. Then *1 of 2 checks passed* (Required template ✔), and **Approval** is waiting with your instructions. Click **Review → Approve**, or use the CLI below.

Approve from the CLI (optional, instead of the portal):

**PowerShell**
```powershell
# Pending approvals in the project (Approvals - Query, state=pending); expect one for this run.
$appr = (Invoke-RestMethod -Uri "https://dev.azure.com/$env:ORG/$env:PROJ/_apis/pipelines/approvals?state=pending&api-version=7.1" -Headers $h).value
$appr | Select-Object id, status, createdOn
# Approve the first pending approval (Approvals - Update takes a JSON ARRAY of updates).
$upd = ConvertTo-Json -InputObject @(@{ approvalId = $appr[0].id; status = "approved"; comment = "Day 9 approved from CLI" }) -Depth 3
Invoke-RestMethod -Method Patch -Uri "https://dev.azure.com/$env:ORG/$env:PROJ/_apis/pipelines/approvals?api-version=7.1" -Headers $h -ContentType "application/json" -Body $upd |
  Select-Object -ExpandProperty value | Select-Object id, status
```

**Ubuntu (bash)**
```bash
# Pending approvals in the project (Approvals - Query, state=pending); expect one for this run.
APPR_ID=$(curl -s -H "Authorization: Bearer $ADO_TOK" \
  "https://dev.azure.com/$ORG/$PROJ/_apis/pipelines/approvals?state=pending&api-version=7.1" | jq -r '.value[0].id'); echo "$APPR_ID"
# Approve it (Approvals - Update takes a JSON ARRAY of updates).
curl -s -X PATCH -H "Authorization: Bearer $ADO_TOK" -H "Content-Type: application/json" \
  -d "[{\"approvalId\":\"$APPR_ID\",\"status\":\"approved\",\"comment\":\"Day 9 approved from CLI\"}]" \
  "https://dev.azure.com/$ORG/$PROJ/_apis/pipelines/approvals?api-version=7.1" | jq -r '.value[] | "\(.id) \(.status)"'
```

([Approvals - Query](https://learn.microsoft.com/en-us/rest/api/azure/devops/approvalsandchecks/approvals/query?view=azure-devops-rest-7.1), [Approvals - Update](https://learn.microsoft.com/en-us/rest/api/azure/devops/approvalsandchecks/approvals/update?view=azure-devops-rest-7.1))

Then list stage results from the run timeline:

**PowerShell**
```powershell
# Build timeline: one record per stage/job/task; keep stages and jobs with their result.
(Invoke-RestMethod -Uri "https://dev.azure.com/$env:ORG/$env:PROJ/_apis/build/builds/$env:RUN_ID/timeline?api-version=7.1" -Headers $h).records |
  Where-Object { $_.type -in 'Stage','Job' } | Sort-Object type, name | Select-Object type, name, state, result
```

**Ubuntu (bash)**
```bash
# Build timeline: one record per stage/job/task; keep stages and jobs with their result.
curl -s -H "Authorization: Bearer $ADO_TOK" \
  "https://dev.azure.com/$ORG/$PROJ/_apis/build/builds/$RUN_ID/timeline?api-version=7.1" \
  | jq -r '.records[] | select(.type=="Stage" or .type=="Job") | "\(.type)\t\(.name)\t\(.state)\t\(.result)"' | sort
```

([REST Timeline - Get](https://learn.microsoft.com/en-us/rest/api/azure/devops/build/timeline/get?view=azure-devops-rest-7.1))

**Expected result:**
- Three stages `succeeded`.
- Jobs `Unit tests node22`, `Unit tests node24`, `Package and version`, and two `Deploy` jobs.
- **Pipelines → Environments → az401-day9-prod → Deployments** shows this run with its commits (deployment history and traceability) ([environments](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/environments?view=azure-devops)).

**Common errors:**
- `appVersion` prints empty: the step must be **named** `setver`, the variable needs `isOutput=true`, and `Deploy_prod` must list `Build` in `dependsOn`, because outputs only reach the next downstream stage unless listed.
- `$(apiKey)` printed literally: the stage isn't linked to the group, or the pipeline wasn't permitted.
- Approval list empty: the run is still waiting on **Permit** (pipeline permissions come before checks).
- `No hosted parallelism has been purchased or granted`: Day 6 free-grant step ([parallel jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/licensing/concurrent-jobs?view=azure-devops)).

#### Step 6: Runtime parameter `deployProd=false`: the prod stage disappears (it's not skipped)

**Goal:** A second run where the Run panel's `deployProd` is false, so `Deploy_prod` isn't in the run at all.
**Why:** compile-time `${{ if }}` vs runtime `condition`, a favourite exam distinction ([expressions](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/expressions?view=azure-devops), [runtime parameters](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/runtime-parameters?view=azure-devops)).

**PowerShell**
```powershell
# Second run: prod excluded at template-expansion time; maxParallel=2 still runs legs one at a time on 1 free job.
$env:RUN_ID2 = az pipelines run --name $env:PIPE --branch $env:BRANCH --parameters deployProd=false maxParallel=2 --query id -o tsv; $env:RUN_ID2
```

**Ubuntu (bash)**
```bash
# Second run: prod excluded at template-expansion time; maxParallel=2 still runs legs one at a time on 1 free job.
export RUN_ID2=$(az pipelines run --name "$PIPE" --branch "$BRANCH" --parameters deployProd=false maxParallel=2 --query id -o tsv); echo "$RUN_ID2"
```

**Expected result:**
- The run graph shows only **Build** and **Deploy dev**, with no greyed-out prod stage.
- One matrix leg waits *for an available agent* while the other runs. `maxParallel` can't exceed your purchased parallelism.
- **Portal alternative:** **Run pipeline** shows the two runtime parameters as a checkbox and a drop-down.

**Common errors:** `parameter maxParallel: value 3 is not in the allowed values` means `values:` restricts the input. That's intended.

#### Step 7: The bypass attempt: Required template stops a pipeline that doesn't extend the template

**Goal:** Run `az401-day9-bypass` and watch the prod stage fail on the Required template check without ever asking for approval.
**Why:** templates only secure you when a **protected resource** enforces them. The YAML author can't remove the check, because checks aren't in YAML ([templates for security](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/templates?view=azure-devops), [approvals and checks](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops)).

**PowerShell**
```powershell
# Queue the bypass pipeline (no parameters) and keep the run ID.
$env:RUN_BYPASS = az pipelines run --name $env:PIPE_BYPASS --branch $env:BRANCH --query id -o tsv; $env:RUN_BYPASS
```

**Ubuntu (bash)**
```bash
# Queue the bypass pipeline (no parameters) and keep the run ID.
export RUN_BYPASS=$(az pipelines run --name "$PIPE_BYPASS" --branch "$BRANCH" --query id -o tsv); echo "$RUN_BYPASS"
```

**Portal path:** **Pipelines → az401-day9-bypass → the run**.
- Click **Permit** for `az401-day9-prod` (a new pipeline needs permission too). The stage then shows *checks failed*.
- Open the check details: **Required template** ✖, because the pipeline doesn't extend `day9/pipelines/day9-extends.yml`. **No approval** was requested.
- Stage **Deploy prod without the template**: failed. The job never started.

**Expected result:** `az pipelines runs show --id <RUN_BYPASS> --query result -o tsv` returns `failed`.
**Common errors:**
- The check **passes** on the bypass: the check's Ref/Path doesn't match. Re-check `refs/heads/day9-multistage` and `day9/pipelines/day9-extends.yml`, then try the path with a leading `/`.
- The main pipeline **fails** the check in Step 5: same mismatch, the other way round.
- It sits on *Waiting for permission*: you didn't click **Permit**.

#### Verify Lab A

**PowerShell**
```powershell
# Last three runs of both pipelines with result (expect: multistage succeeded x2, bypass failed).
az pipelines runs list --pipeline-ids $env:PIPE_ID (az pipelines show --name $env:PIPE_BYPASS --query id -o tsv) --top 5 `
  --query "[].{id:id, pipeline:definition.name, result:result, branch:sourceBranch}" -o table
# Pipelines now authorized on each variable group (Pipeline permissions REST, preview API version).
Invoke-RestMethod -Uri "https://dev.azure.com/$env:ORG/$env:PROJ/_apis/pipelines/pipelinepermissions/variablegroup/$env:VG_PROD?api-version=7.1-preview.1" -Headers $h |
  Select-Object -ExpandProperty pipelines | Select-Object id, authorized
```

**Ubuntu (bash)**
```bash
# Last three runs of both pipelines with result (expect: multistage succeeded x2, bypass failed).
az pipelines runs list --pipeline-ids "$PIPE_ID" "$(az pipelines show --name "$PIPE_BYPASS" --query id -o tsv)" --top 5 \
  --query "[].{id:id, pipeline:definition.name, result:result, branch:sourceBranch}" -o table
# Pipelines now authorized on each variable group (Pipeline permissions REST, preview API version).
curl -s -H "Authorization: Bearer $ADO_TOK" \
  "https://dev.azure.com/$ORG/$PROJ/_apis/pipelines/pipelinepermissions/variablegroup/$VG_PROD?api-version=7.1-preview.1" \
  | jq -r '.pipelines[] | "\(.id) authorized=\(.authorized)"'
```

([Pipeline Permissions - Get](https://learn.microsoft.com/en-us/rest/api/azure/devops/approvalsandchecks/pipeline-permissions/get?view=azure-devops-rest-7.1))

**Expected result:** `az401-day9-multistage` has 2 × `succeeded`, and `az401-day9-bypass` has 1 × `failed`. The variable group lists **only** the multistage pipeline ID as authorized, because the bypass never used it.

---

### Lab B: The GitHub Actions equivalent: composite action, matrix, reusable workflow and protected environments (45 min, ₹0)

**Lab-specific prerequisites:** the verify block passed, you're admin of `az401-lab-app`, and your `gh` token has the `workflow` scope. Lab A's YAML is open in VS Code. Copilot uses it as the spec.

#### Step 1: Branch, app, Copilot custom instructions, then let Copilot draft the workflows

**Goal:** Branch `day9-multistage` in `az401-lab-app` with `day9-gh/` (same tiny app) and `.github/instructions/pipelines.instructions.md`. Copilot drafts the composite action, the reusable workflow and the caller.
**Why:** *Develop pipelines in YAML by using GitHub Copilot*. Path-specific instructions (`applyTo`) make Copilot follow your pipeline rules every time it touches those files ([GitHub Actions helper](https://docs.github.com/en/copilot/tutorials/customization-library/custom-instructions/github-actions-helper)). **Don't push yet.** A push before Step 2 would auto-create unprotected environments ([manage environments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)).

**PowerShell**
```powershell
# Fresh clone of the GitHub lab repo next to the ADO clone, then the lab branch from main.
Set-Location $env:WORK; gh repo clone $env:GH_REPO; Set-Location "$env:WORK/az401-lab-app"; git switch -c $env:BRANCH
# Folders: app, composite action, workflows, Copilot instructions.
New-Item -ItemType Directory -Force -Path day9-gh/src, day9-gh/test, .github/actions/day9-node-test, .github/workflows, .github/instructions | Out-Null
# Same tiny app as Lab A (version 0.9.0).
Set-Content -Path day9-gh/package.json -Value @'
{ "name": "az401-day9-gh", "version": "0.9.0", "private": true, "type": "module",
  "scripts": { "test": "node --test test/" } }
'@
Set-Content -Path day9-gh/src/greet.js -Value @'
export function greet(name = "AZ-401") { return `Hello, ${name}!`; }
'@
Set-Content -Path day9-gh/test/greet.test.js -Value @'
import { test } from "node:test";
import assert from "node:assert/strict";
import { greet } from "../src/greet.js";
test("default name", () => assert.equal(greet(), "Hello, AZ-401!"));
test("custom name", () => assert.equal(greet("Vijay"), "Hello, Vijay!"));
'@
# Path-specific Copilot instructions for every pipeline file in this repo (applyTo = comma-separated globs).
Set-Content -Path .github/instructions/pipelines.instructions.md -Value @'
---
applyTo: ".github/workflows/**/*.yml,.github/actions/**/action.yml"
---
When you write or change GitHub Actions YAML in this repo:
- Set `permissions:` to least privilege (start from `contents: read`).
- Give every job `timeout-minutes`.
- Pin actions to a major version from the actions org (checkout@v7, setup-node@v7, upload-artifact@v7, download-artifact@v8) and third-party actions to a full commit SHA.
- Deploy jobs must use `environment:` and a per-environment `concurrency` group with `cancel-in-progress: false`.
- In reusable workflows, put `environment:` on the called job (the calling job cannot set it) and pass the name as an input.
- Use job `outputs` + `needs` to pass values; never write secrets to logs.
- For Azure, authenticate with OIDC (`azure/login` with `id-token: write`), never client secrets.
'@
# Local test, then open Copilot Chat (agent mode) with the files it should create.
Push-Location day9-gh; npm test; Pop-Location
code .github/actions/day9-node-test/action.yml .github/workflows/day9-deploy.yml .github/workflows/day9-cd.yml
```

**Ubuntu (bash)**
```bash
# Fresh clone of the GitHub lab repo next to the ADO clone, then the lab branch from main.
cd "$WORK" && gh repo clone "$GH_REPO" && cd "$WORK/az401-lab-app" && git switch -c "$BRANCH"
# Folders: app, composite action, workflows, Copilot instructions.
mkdir -p day9-gh/src day9-gh/test .github/actions/day9-node-test .github/workflows .github/instructions
# Same tiny app as Lab A (version 0.9.0).
cat > day9-gh/package.json <<'JSON'
{ "name": "az401-day9-gh", "version": "0.9.0", "private": true, "type": "module",
  "scripts": { "test": "node --test test/" } }
JSON
cat > day9-gh/src/greet.js <<'JS'
export function greet(name = "AZ-401") { return `Hello, ${name}!`; }
JS
cat > day9-gh/test/greet.test.js <<'JS'
import { test } from "node:test";
import assert from "node:assert/strict";
import { greet } from "../src/greet.js";
test("default name", () => assert.equal(greet(), "Hello, AZ-401!"));
test("custom name", () => assert.equal(greet("Vijay"), "Hello, Vijay!"));
JS
# Path-specific Copilot instructions for every pipeline file in this repo (applyTo = comma-separated globs).
cat > .github/instructions/pipelines.instructions.md <<'MD'
---
applyTo: ".github/workflows/**/*.yml,.github/actions/**/action.yml"
---
When you write or change GitHub Actions YAML in this repo:
- Set `permissions:` to least privilege (start from `contents: read`).
- Give every job `timeout-minutes`.
- Pin actions to a major version from the actions org (checkout@v7, setup-node@v7, upload-artifact@v7, download-artifact@v8) and third-party actions to a full commit SHA.
- Deploy jobs must use `environment:` and a per-environment `concurrency` group with `cancel-in-progress: false`.
- In reusable workflows, put `environment:` on the called job (the calling job cannot set it) and pass the name as an input.
- Use job `outputs` + `needs` to pass values; never write secrets to logs.
- For Azure, authenticate with OIDC (`azure/login` with `id-token: write`), never client secrets.
MD
# Local test, then open Copilot Chat (agent mode) with the files it should create.
(cd day9-gh && npm test)
code .github/actions/day9-node-test/action.yml .github/workflows/day9-deploy.yml .github/workflows/day9-cd.yml
```

**Copilot prompt** (VS Code → Copilot Chat → **Agent** mode, with `~/az401-day9/ado/day9/pipelines/` added as context):
> Translate the Azure Pipelines templates in `day9/pipelines/` into GitHub Actions for the app in `day9-gh/`: (1) a composite action `.github/actions/day9-node-test` that sets up Node and runs `npm test`, (2) a reusable workflow `.github/workflows/day9-deploy.yml` (`workflow_call` inputs `environment`, `version`) that downloads artifact `day9-app` and fake-deploys, (3) a caller `.github/workflows/day9-cd.yml`: push to `day9-multistage`, matrix Node 22/24 → package (output `version`, upload `day9-app`) → deploy-dev → deploy-prod. Follow the repo instructions file.

Compare Copilot's draft with the reference files below:
- Did it put `environment:` on the **calling** job? That's invalid ([reusable workflows ref](https://docs.github.com/en/actions/reference/workflows-and-actions/reusable-workflows)).
- Did it forget `shell:` in the composite action? It's required ([composite action](https://docs.github.com/en/actions/tutorials/create-actions/create-a-composite-action)).

**Keep the reference versions** so the rest of the lab matches:

`.github/actions/day9-node-test/action.yml` (composite action):
```yaml
# Composite action: a bundle of STEPS that runs as ONE step in the caller's job (and log).
name: Day 9 Node setup and test
description: Install a Node.js version and run npm test in a folder
inputs:
  node-version:
    description: Node.js version to install
    required: true
  working-directory:
    description: Folder that contains package.json
    required: false
    default: day9-gh
outputs:
  node:
    description: Exact Node.js version that ran the tests
    value: ${{ steps.ver.outputs.node }}
runs:
  using: composite
  steps:
  # Marketplace actions are allowed inside a composite action.
  - uses: actions/setup-node@v7
    with:
      node-version: ${{ inputs.node-version }}
  # Every run: step in a composite action must declare its shell.
  - id: ver
    shell: bash
    run: echo "node=$(node --version)" >> "$GITHUB_OUTPUT"
  # Run the tests in the app folder.
  - shell: bash
    working-directory: ${{ inputs.working-directory }}
    run: npm test
```

`.github/workflows/day9-deploy.yml` (reusable workflow):
```yaml
# Reusable workflow (callee): one deploy job for ONE environment.
name: day9-deploy (reusable)

on:
  workflow_call:
    inputs:
      environment:
        description: GitHub environment to deploy to (day9-dev or day9-prod)
        type: string
        required: true
      version:
        description: Version computed by the caller's package job
        type: string
        required: true
    outputs:
      deployed-at:
        description: UTC time of the fake deployment
        value: ${{ jobs.deploy.outputs.deployed-at }}

# Least privilege. A called workflow can only keep or reduce the caller's GITHUB_TOKEN permissions.
permissions:
  contents: read

jobs:
  deploy:
    runs-on: ubuntu-latest
    timeout-minutes: 10
    # environment lives HERE: the caller job that uses a reusable workflow can't set environment:.
    # Protection rules (required reviewers, wait timer, branch policy) run before this job starts.
    environment:
      name: ${{ inputs.environment }}
    # One deployment per environment at a time; queued runs wait instead of cancelling a live deploy.
    concurrency:
      group: day9-deploy-${{ inputs.environment }}
      cancel-in-progress: false
    outputs:
      deployed-at: ${{ steps.deploy.outputs.deployed-at }}
    steps:
    # Artifact uploaded by the caller's package job in the same run.
    - uses: actions/download-artifact@v8
      with:
        name: day9-app
        path: app
    # Fake deploy: prints values, creates nothing. vars.APP_MESSAGE is an ENVIRONMENT variable.
    - id: deploy
      env:
        APP_MESSAGE: ${{ vars.APP_MESSAGE }}
        VERSION: ${{ inputs.version }}
        TARGET: ${{ inputs.environment }}
      run: |
        echo "Deploying day9-gh $VERSION to $TARGET"
        echo "APP_MESSAGE=$APP_MESSAGE"
        ls -R app
        echo "deployed-at=$(date -u +%Y-%m-%dT%H:%M:%SZ)" >> "$GITHUB_OUTPUT"
```

`.github/workflows/day9-cd.yml` (caller):
```yaml
# Caller workflow: test (matrix) -> package -> deploy-dev -> deploy-prod (approval).
name: day9-cd

on:
  # Pushes to the lab branch that touch the Day 9 app, these two workflows or the composite action
  # (the agentic workflow files are deliberately NOT listed, so adding them doesn't redeploy).
  push:
    branches:
    - day9-multistage
    paths:
    - "day9-gh/**"
    - ".github/workflows/day9-cd.yml"
    - ".github/workflows/day9-deploy.yml"
    - ".github/actions/day9-node-test/**"
  # Manual run with a typed input (the Run workflow button needs the file on the default branch).
  workflow_dispatch:
    inputs:
      deploy_prod:
        description: Also deploy to day9-prod
        type: boolean
        default: true

# Least-privilege GITHUB_TOKEN for every job (the called workflow inherits it).
permissions:
  contents: read

# One run per branch at a time; a newer push waits instead of cancelling a deployment.
concurrency:
  group: day9-cd-${{ github.ref }}
  cancel-in-progress: false

jobs:
  # Matrix: one job per Node version; fail-fast cancels the other leg if one fails.
  test:
    name: test (node ${{ matrix.node }})
    runs-on: ubuntu-latest
    timeout-minutes: 10
    strategy:
      fail-fast: true
      max-parallel: 2
      matrix:
        node: [22, 24]
    steps:
    # Get the repo (needed for the local composite action and the app).
    - uses: actions/checkout@v7
    # Local composite action (path starts with ./ and needs the checkout above).
    - id: nt
      uses: ./.github/actions/day9-node-test
      with:
        node-version: ${{ matrix.node }}
    # Composite action output (node -v of this leg).
    - run: echo "Tested on ${{ steps.nt.outputs.node }}"

  # needs: runs after ALL matrix legs succeed; job outputs pass the version downstream.
  package:
    needs: test
    runs-on: ubuntu-latest
    timeout-minutes: 10
    outputs:
      version: ${{ steps.ver.outputs.version }}
    steps:
    # Get the repo to read package.json.
    - uses: actions/checkout@v7
    # Step output -> job output: <package.json version>-<run number>.
    - id: ver
      working-directory: day9-gh
      run: echo "version=$(node -p "require('./package.json').version")-${GITHUB_RUN_NUMBER}" >> "$GITHUB_OUTPUT"
    # Artifact for the deploy jobs (kept 1 day to save storage).
    - uses: actions/upload-artifact@v7
      with:
        name: day9-app
        path: day9-gh/src
        retention-days: 1

  # Reusable workflow call: only name/uses/with/secrets/strategy/needs/if/concurrency/permissions allowed here.
  deploy-dev:
    needs: package
    uses: ./.github/workflows/day9-deploy.yml
    with:
      environment: day9-dev
      version: ${{ needs.package.outputs.version }}

  # Fan-in: needs both jobs (package for the output, deploy-dev for ordering).
  # if: without a status function GitHub adds success(), so a failed dev deploy stops prod.
  deploy-prod:
    needs: [package, deploy-dev]
    if: ${{ github.event_name == 'push' || inputs.deploy_prod }}
    uses: ./.github/workflows/day9-deploy.yml
    with:
      environment: day9-prod
      version: ${{ needs.package.outputs.version }}
```

Optional lint before pushing (works in both, if `actionlint` is installed):
```bash
# Static checks for workflow syntax, expressions, needs/outputs and reusable-workflow inputs (no output = clean).
actionlint .github/workflows/day9-cd.yml .github/workflows/day9-deploy.yml
```

**Expected result:** `ℹ pass 2`. Copilot proposes three files. After you paste the reference versions, `actionlint` prints nothing. These files passed `actionlint 1.7.12` when this lesson was written.
**Common errors:**
- Copilot ignores the instructions: check **Settings → Chat › Instructions** files are enabled in VS Code, and that the `applyTo` globs match.
- A draft uses `actions/checkout@v4`: older majors still work, but follow the instructions file.

#### Step 2: Create `day9-dev` and `day9-prod` with protection rules and environment variables (before the first push)

**Goal:**
- `day9-dev`: deployments only from `day9-multistage`, `APP_MESSAGE=Hello from DEV (GitHub)`.
- `day9-prod`: **required reviewer** = you, **wait timer** 1 minute, deployments only from `day9-multistage`, `APP_MESSAGE=Hello from PROD (GitHub)`.

**Why:** *Design and implement checks and approvals by using YAML-based environments*, GitHub side. Required reviewers and wait timers on Pro need a **public** repo. Deployment branch rules restrict which refs can deploy ([deployments and environments](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments)).

**PowerShell**
```powershell
# Your numeric GitHub user ID (reviewers are referenced by ID, not login).
$env:MY_ID = gh api user --jq .id
# day9-dev: no reviewers, custom deployment-branch policy on.
@{ deployment_branch_policy = @{ protected_branches = $false; custom_branch_policies = $true } } | ConvertTo-Json -Depth 4 |
  gh api -X PUT "repos/$env:GH_REPO/environments/day9-dev" --input - --jq .name
# day9-prod: you as required reviewer (self-review allowed: you're the only reviewer), 1-minute wait timer, custom branch policy.
@{ wait_timer = 1; prevent_self_review = $false; reviewers = @(@{ type = "User"; id = [int64]$env:MY_ID });
   deployment_branch_policy = @{ protected_branches = $false; custom_branch_policies = $true } } | ConvertTo-Json -Depth 5 |
  gh api -X PUT "repos/$env:GH_REPO/environments/day9-prod" --input - --jq '[.protection_rules[].type]'
# Allow deployments to both environments only from the lab branch.
foreach ($e in "day9-dev", "day9-prod") { gh api -X POST "repos/$env:GH_REPO/environments/$e/deployment-branch-policies" -f name=$env:BRANCH -f type=branch --jq .name }
# Environment-level configuration variables (read as vars.APP_MESSAGE only by jobs that use that environment).
gh variable set APP_MESSAGE --env day9-dev --body "Hello from DEV (GitHub)" --repo $env:GH_REPO
gh variable set APP_MESSAGE --env day9-prod --body "Hello from PROD (GitHub)" --repo $env:GH_REPO
```

**Ubuntu (bash)**
```bash
# Your numeric GitHub user ID (reviewers are referenced by ID, not login).
export MY_ID=$(gh api user --jq .id)
# day9-dev: no reviewers, custom deployment-branch policy on.
jq -n '{deployment_branch_policy:{protected_branches:false, custom_branch_policies:true}}' \
  | gh api -X PUT "repos/$GH_REPO/environments/day9-dev" --input - --jq .name
# day9-prod: you as required reviewer (self-review allowed: you're the only reviewer), 1-minute wait timer, custom branch policy.
jq -n --argjson id "$MY_ID" '{wait_timer:1, prevent_self_review:false, reviewers:[{type:"User", id:$id}],
  deployment_branch_policy:{protected_branches:false, custom_branch_policies:true}}' \
  | gh api -X PUT "repos/$GH_REPO/environments/day9-prod" --input - --jq '[.protection_rules[].type]'
# Allow deployments to both environments only from the lab branch.
for e in day9-dev day9-prod; do gh api -X POST "repos/$GH_REPO/environments/$e/deployment-branch-policies" -f name="$BRANCH" -f type=branch --jq .name; done
# Environment-level configuration variables (read as vars.APP_MESSAGE only by jobs that use that environment).
gh variable set APP_MESSAGE --env day9-dev --body "Hello from DEV (GitHub)" --repo "$GH_REPO"
gh variable set APP_MESSAGE --env day9-prod --body "Hello from PROD (GitHub)" --repo "$GH_REPO"
```

([REST environments](https://docs.github.com/en/rest/deployments/environments), [REST deployment branch policies](https://docs.github.com/en/rest/deployments/branch-policies), [gh variable set](https://cli.github.com/manual/gh_variable_set))

**Expected result:** `day9-dev`, then `["wait_timer","required_reviewers","branch_policy"]` (order may vary), then `day9-multistage` twice, then two `✓ Created variable APP_MESSAGE …` lines.
**Portal path:** **az401-lab-app → Settings → Environments → day9-prod**.
**Common errors:**
- `422 … reviewers`: the ID must be numeric.
- Don't tick **Prevent self-review** while you're the only reviewer, or no one can approve.
- On a **private** repo with Pro, the reviewer and wait-timer rules would be rejected or ignored. This repo is public.

#### Step 3: Push, watch the matrix and the fan-in, approve prod

**Goal:** One `day9-cd` run: `test (node 22)` + `test (node 24)` → `package` → `deploy-dev / deploy` → (1-minute wait + your review) → `deploy-prod / deploy`.
**Why:** *Design and implement a strategy for job execution order, including parallelism*. `needs` builds the graph, both matrix legs run in parallel on free public-repo runners, and the reusable workflow carries the environment gate ([workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax), [reuse workflows](https://docs.github.com/en/actions/how-tos/reuse-automations/reuse-workflows)).

Works in both (PowerShell and bash, inside `~/az401-day9/az401-lab-app`):
```bash
# Stage app, composite action, both workflows and the Copilot instructions; commit; publish the branch (this push starts day9-cd).
git add day9-gh .github
git commit -m "Day 9: matrix + composite action + reusable deploy workflow with protected environments"
git push -u origin day9-multistage
```

**PowerShell**
```powershell
# Newest day9-cd run on the lab branch (wait ~10 s after the push), then follow it live.
$env:GH_RUN = gh run list --repo $env:GH_REPO --workflow day9-cd.yml --branch $env:BRANCH --limit 1 --json databaseId --jq '.[0].databaseId'; $env:GH_RUN
gh run watch $env:GH_RUN --repo $env:GH_REPO
```

**Ubuntu (bash)**
```bash
# Newest day9-cd run on the lab branch (wait ~10 s after the push), then follow it live.
export GH_RUN=$(gh run list --repo "$GH_REPO" --workflow day9-cd.yml --branch "$BRANCH" --limit 1 --json databaseId --jq '.[0].databaseId'); echo "$GH_RUN"
gh run watch "$GH_RUN" --repo "$GH_REPO"
```

When `deploy-prod / deploy` shows **Waiting** (after the 1-minute timer), press **Ctrl+C** to stop watching. Approve in the UI (**Actions → the run → Review deployments → day9-prod → Approve and deploy**), or from the CLI:

**PowerShell**
```powershell
# Pending deployments of this run (environment id + name); you are listed as reviewer.
gh api "repos/$env:GH_REPO/actions/runs/$env:GH_RUN/pending_deployments" --jq '.[] | "\(.environment.id) \(.environment.name) wait_timer=\(.wait_timer)"'
# Approve day9-prod (POST pending_deployments with environment_ids[], state, comment).
$envId = gh api "repos/$env:GH_REPO/actions/runs/$env:GH_RUN/pending_deployments" --jq '.[] | select(.environment.name=="day9-prod") | .environment.id'
gh api -X POST "repos/$env:GH_REPO/actions/runs/$env:GH_RUN/pending_deployments" -F "environment_ids[]=$envId" -f state=approved -f comment="Day 9 prod approved" --jq '.[].environment'
```

**Ubuntu (bash)**
```bash
# Pending deployments of this run (environment id + name); you are listed as reviewer.
gh api "repos/$GH_REPO/actions/runs/$GH_RUN/pending_deployments" --jq '.[] | "\(.environment.id) \(.environment.name) wait_timer=\(.wait_timer)"'
# Approve day9-prod (POST pending_deployments with environment_ids[], state, comment).
ENV_ID=$(gh api "repos/$GH_REPO/actions/runs/$GH_RUN/pending_deployments" --jq '.[] | select(.environment.name=="day9-prod") | .environment.id')
gh api -X POST "repos/$GH_REPO/actions/runs/$GH_RUN/pending_deployments" -F "environment_ids[]=$ENV_ID" -f state=approved -f comment="Day 9 prod approved" --jq '.[].environment'
```

([REST workflow runs: pending deployments](https://docs.github.com/en/rest/actions/workflow-runs), [reviewing deployments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/review-deployments))

**Expected result:**
- The two `test` legs start together.
- `deploy-dev / deploy` prints `Deploying day9-gh 0.9.0-<run#> to day9-dev` and `APP_MESSAGE=Hello from DEV (GitHub)`.
- `deploy-prod` waits about 1 minute, then for you. After approval it prints the PROD message.
- **Code → Deployments** lists both environments.

**Common errors:**
- `pending_deployments` returns `[]`: the wait timer is still running, or prod already ran.
- `APP_MESSAGE=` is empty: the variable was set on the repo instead of the environment, or the job didn't reference the environment.
- `Branch "day9-multistage" is not allowed to deploy to day9-prod`: the branch policy name has a typo.
- No run at all: the push didn't touch a path in `on.push.paths` (Day 8 rule).

#### Step 4 (optional): See `fail-fast` and the default `success()` stop a bad build

**Goal:** Break one test, see the other matrix leg **cancelled**, and see `package`/`deploy-*` **skipped**. Then fix it.
**Why:** `fail-fast` defaults to true, and a job whose `needs` failed is skipped unless its `if` says otherwise ([workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax), [expressions](https://docs.github.com/en/actions/reference/workflows-and-actions/expressions)).

**PowerShell**
```powershell
# Break the greeting (test now fails), push, and look at the run graph.
(Get-Content day9-gh/src/greet.js) -replace 'Hello', 'Hi' | Set-Content day9-gh/src/greet.js
git commit -am "Day 9: break a test on purpose"; git push
# After checking the run: undo the change with a revert commit (history stays honest) and push.
git revert --no-edit HEAD; git push
```

**Ubuntu (bash)**
```bash
# Break the greeting (test now fails), push, and look at the run graph.
sed -i 's/Hello/Hi/' day9-gh/src/greet.js
git commit -am "Day 9: break a test on purpose" && git push
# After checking the run: undo the change with a revert commit (history stays honest) and push.
git revert --no-edit HEAD && git push
```

**Expected result:**
- The broken run shows `test (node 22)` ❌. `test (node 24)` is ❌ *cancelled* or ❌, depending on timing. `package`, `deploy-dev` and `deploy-prod` are **skipped**.
- The revert run is green again, and asks for prod approval again (approve or reject it, either is fine).

**Common errors:** both legs fail before cancellation can happen. That's normal for very fast jobs.

#### Verify Lab B

**PowerShell**
```powershell
# Last runs of day9-cd with conclusion, and the environments with their protection rules.
gh run list --repo $env:GH_REPO --workflow day9-cd.yml --limit 5
gh api "repos/$env:GH_REPO/environments" --jq '.environments[] | select(.name|startswith("day9")) | "\(.name): \([.protection_rules[].type] | join(","))"'
```

**Ubuntu (bash)**
```bash
# Last runs of day9-cd with conclusion, and the environments with their protection rules.
gh run list --repo "$GH_REPO" --workflow day9-cd.yml --limit 5
gh api "repos/$GH_REPO/environments" --jq '.environments[] | select(.name|startswith("day9")) | "\(.name): \([.protection_rules[].type] | join(","))"'
```

**Expected result:** at least one ✓ `day9-cd` run. `day9-dev: branch_policy` and `day9-prod: wait_timer,required_reviewers,branch_policy` (order may vary).

---

### Lab C: Your first GitHub Agentic Workflow: a pipeline-YAML reviewer on pull requests (35 min, ₹0 + a few AI Credits)

**Lab-specific prerequisites:**
- Lab B pushed `day9-multistage`.
- Copilot Pro is active on `vijayraavi`.
- `gh` is 2.90+.
- On Windows: the gh-aw docs list **Linux, macOS and Windows with WSL** as supported. Windows `.exe` builds are published in the releases, but if a PowerShell command below misbehaves, run this lab in **WSL** with the bash version ([quick start](https://github.github.com/gh-aw/setup/quick-start/), [gh-aw releases](https://github.com/github/gh-aw/releases)).

#### Step 1: Install (or upgrade) `gh aw` and create the workflow file

**Goal:** `gh aw` v1.2.2+ installed, and `.github/workflows/day9-pipeline-reviewer.md` created with today's frontmatter and instructions.
**Why:** *Design and implement GitHub Agentic Workflows*. An agentic workflow is Markdown + frontmatter that the CLI compiles into Actions YAML ([quick start](https://github.github.com/gh-aw/setup/quick-start/), [CLI](https://github.github.com/gh-aw/setup/cli/)).

**PowerShell**
```powershell
# Install the extension (or upgrade it if it's already there), then print its version.
gh extension install github/gh-aw; gh extension upgrade gh-aw; gh aw version
# Optional: add the agentic-workflows skill + Copilot custom agent so Copilot can author/compile workflows (/agentic-workflows ...).
# gh aw init
# Scaffold the workflow (template with commented options), then open it and replace everything with the content below.
Set-Location "$env:WORK/az401-lab-app"; gh aw new day9-pipeline-reviewer
code .github/workflows/day9-pipeline-reviewer.md
```

**Ubuntu (bash)**
```bash
# Install the extension (or upgrade it if it's already there), then print its version.
gh extension install github/gh-aw; gh extension upgrade gh-aw; gh aw version
# Optional: add the agentic-workflows skill + Copilot custom agent so Copilot can author/compile workflows (/agentic-workflows ...).
# gh aw init
# Scaffold the workflow (template with commented options), then open it and replace everything with the content below.
cd "$WORK/az401-lab-app" && gh aw new day9-pipeline-reviewer
code .github/workflows/day9-pipeline-reviewer.md
```

`.github/workflows/day9-pipeline-reviewer.md` (frontmatter is YAML. The body is the agent's instructions):
```markdown
---
description: "AZ-401 Day 9: review pipeline YAML changed in a PR and post one review comment"
on:
  pull_request:
    types: [opened, synchronize]
    paths:
      - "day9-gh/**"
      - ".github/workflows/day9-*.yml"
      - ".github/actions/day9-*/**"
permissions:
  contents: read
  pull-requests: read
  copilot-requests: none
engine: copilot
tools:
  github:
    toolsets: [repos, pull_requests]
network: defaults
timeout-minutes: 10
safe-outputs:
  add-comment:
    max: 1
---

# Day 9 pipeline reviewer

You review GitHub Actions YAML for the AZ-401 study lab in pull request #${{ github.event.pull_request.number }}.

1. List the files changed in this pull request. Only look at `.github/workflows/day9-*.yml`, `.github/actions/day9-*/action.yml` and `day9-gh/`.
2. Check each workflow for: least-privilege `permissions:`, `timeout-minutes` on every job, `concurrency` on deploy jobs, `needs`/`if` that stop production when an earlier job fails, environment names that match `day9-dev` / `day9-prod`, and actions pinned to a major version or SHA.
3. Post exactly one comment with a Markdown table: file, finding, severity (info/warn), suggested fix. If everything is fine, say so in one line.

Do not suggest secrets or tokens. Do not modify files.
```

What each frontmatter line does ([frontmatter](https://github.github.com/gh-aw/reference/frontmatter/), [safe outputs](https://github.github.com/gh-aw/reference/safe-outputs/), [auth](https://github.github.com/gh-aw/reference/auth/), [engines](https://github.github.com/gh-aw/reference/engines/)):
- `on.pull_request` with `paths`: normal Actions trigger syntax. The workflow runs from the PR branch, so no merge is needed. `pull_request` is preferred over `pull_request_target`.
- `permissions`: **read-only** for the agent job. `copilot-requests: none` says "use my PAT, not org billing" and silences the compiler tip, because this is a personal repo.
- `engine: copilot`: the default engine (Copilot CLI).
- `tools.github.toolsets`: which GitHub MCP tools the agent can call (read PRs and repo files).
- `network: defaults`: the egress allow-list enforced by the firewall.
- `timeout-minutes: 10`: lower than the 20-minute default, to cap cost.
- `safe-outputs.add-comment.max: 1`: the **only** thing the workflow may write, and a separate job with its own scoped token does it.

**Expected result:** `gh aw version` prints `v1.2.2` or newer, and `gh aw new` prints `✓ Created new workflow: …/day9-pipeline-reviewer.md`.
**Common errors:**
- `extension already installed`: fine, the `upgrade` handles it.
- `unknown command "aw"`: open a new shell after installing.
- If installation fails on authentication, the docs offer `curl -sL https://raw.githubusercontent.com/github/gh-aw/main/install-gh-aw.sh | bash` (bash/WSL) ([quick start](https://github.github.com/gh-aw/setup/quick-start/)).

#### Step 2: Compile to `.lock.yml` and read what was generated

**Goal:** `day9-pipeline-reviewer.lock.yml` is generated, strict-mode clean, and you can name its jobs.
**Why:** The `.lock.yml` is what GitHub Actions actually runs. You **commit both files**, and you recompile after **every** frontmatter change ([quick start](https://github.github.com/gh-aw/setup/quick-start/)). Strict mode (the default) is required on public repos ([frontmatter](https://github.github.com/gh-aw/reference/frontmatter/)).

**PowerShell**
```powershell
# Compile this one workflow (strict mode is the default); --zizmor adds a security scan of the generated YAML (warnings only).
gh aw compile day9-pipeline-reviewer --zizmor
# Jobs in the lock file (two-space-indented keys under jobs:).
Select-String -Path .github/workflows/day9-pipeline-reviewer.lock.yml -Pattern '^  [a-z_]+:$' | ForEach-Object { $_.Line.Trim() }
# Secrets the lock file expects (listed in its header comment).
Select-String -Path .github/workflows/day9-pipeline-reviewer.lock.yml -Pattern '^#   - ' | Select-Object -First 6 | ForEach-Object { $_.Line }
```

**Ubuntu (bash)**
```bash
# Compile this one workflow (strict mode is the default); --zizmor adds a security scan of the generated YAML (warnings only).
gh aw compile day9-pipeline-reviewer --zizmor
# Jobs in the lock file (two-space-indented keys under jobs:).
grep -E '^  [a-z_]+:$' .github/workflows/day9-pipeline-reviewer.lock.yml
# Secrets the lock file expects (listed in its header comment).
grep -E '^#   - ' .github/workflows/day9-pipeline-reviewer.lock.yml | head -6
```

**Expected result** (seen when this workflow was compiled with v1.2.2 on 2 Dec 2026):
- `✓ Compiled 1 workflow: 1 succeeded, 0 warnings`.
- Jobs: `pull_request:` (the trigger key also matches), `activation`, `agent`, `conclusion`, `detection`, `pre_activation`, `safe_outputs`.
- Secrets list starting with `COPILOT_GITHUB_TOKEN`.
- `.gitattributes` gains `.github/workflows/*.lock.yml linguist-generated=true`.

**Common errors:**
- A tip about `copilot-requests: write`: you removed `copilot-requests: none`. Org billing isn't available in personal repos ([auth](https://github.github.com/gh-aw/reference/auth/)).
- `strict mode` errors: don't set `strict: false`, because it **can't run on public repos**.
- Editing the `.lock.yml` by hand: never. Edit the `.md` and recompile.

#### Step 3: Give the Copilot engine its token: fine-grained PAT → `COPILOT_GITHUB_TOKEN`

**Goal:** Repo secret `COPILOT_GITHUB_TOKEN` holds a **fine-grained PAT** owned by `vijayraavi` with only *Copilot Requests: Read*.
**Why:** In a **personal** repo, Copilot inference can't use the workflow's `GITHUB_TOKEN` (`copilot-requests: write` needs an org-owned repo with centralized billing). The PAT path bills your own Copilot entitlement. OAuth (`gho_`) tokens are rejected ([auth](https://github.github.com/gh-aw/reference/auth/), [billing](https://github.github.com/gh-aw/reference/billing/)). Least privilege: one permission, short expiry.

**Portal path:** **github.com → Settings → Developer settings → Personal access tokens → Fine-grained tokens → Generate new token**, then:
- Name: `gh-aw-day9`.
- Expiration: **7 days**.
- Resource owner: **vijayraavi** (your user, not an org).
- Repository access: leave the default. Copilot Requests is an **account** permission, and the docs ask for nothing else.
- **Account permissions → Copilot Requests: Read**.
- **Generate token** and copy it ([auth](https://github.github.com/gh-aw/reference/auth/)).

Works in both (PowerShell and bash):
```bash
# Store the PAT as a repo secret; gh prompts for the value (paste, Enter) so it never lands in shell history.
gh secret set COPILOT_GITHUB_TOKEN --repo vijayraavi/az401-lab-app
# Confirm the secret exists (values are never shown).
gh secret list --repo vijayraavi/az401-lab-app
```

**Expected result:** `✓ Set Actions secret COPILOT_GITHUB_TOKEN for vijayraavi/az401-lab-app`, and the list shows it with today's date.
**Common errors:** you pasted a classic `ghp_` or OAuth `gho_` token. The activation job fails early with guidance. Use a **fine-grained** PAT ([auth](https://github.github.com/gh-aw/reference/auth/)).

#### Step 4: Commit both files, open a PR, and watch the agent comment

**Goal:** A PR `day9-multistage → main` triggers `day9-pipeline-reviewer`, and the agent posts **one** review comment about the Day 9 workflows.
**Why:** This is the agentic part of the bullet. The AI reasons about the YAML (judgement), while deterministic CI and CD stay in `day9-cd`. Writes go only through `safe-outputs` after the **threat detection** job ([GA changelog](https://github.blog/changelog/2026-10-28-github-agentic-workflows-generally-available/), [how they work](https://github.github.com/gh-aw/introduction/how-they-work/)).

Works in both (PowerShell and bash, inside `~/az401-day9/az401-lab-app`):
```bash
# Commit the .md source, the generated .lock.yml and .gitattributes together, then push (day9-cd does NOT run: its paths exclude these files).
git add .github/workflows/day9-pipeline-reviewer.md .github/workflows/day9-pipeline-reviewer.lock.yml .gitattributes
git commit -m "Day 9: first agentic workflow (pipeline YAML reviewer)"
git push
```

**PowerShell**
```powershell
# Open the PR; AB#<story> satisfies the main-traceability check from Day 1 (you won't merge it today).
gh pr create --repo $env:GH_REPO --base main --head $env:BRANCH --title "Day 9: multi-stage workflows + agentic reviewer" --body "AB#$env:STORY Day 9 lab PR (do not merge)."
# Follow the agentic run: gh aw status (state of agentic workflows), then the newest run of the lock workflow.
gh aw status
gh run list --repo $env:GH_REPO --workflow day9-pipeline-reviewer.lock.yml --limit 1
# When it finishes (2-5 min): read the PR comments.
gh pr view $env:BRANCH --repo $env:GH_REPO --comments
```

**Ubuntu (bash)**
```bash
# Open the PR; AB#<story> satisfies the main-traceability check from Day 1 (you won't merge it today).
gh pr create --repo "$GH_REPO" --base main --head "$BRANCH" --title "Day 9: multi-stage workflows + agentic reviewer" --body "AB#$STORY Day 9 lab PR (do not merge)."
# Follow the agentic run: gh aw status (state of agentic workflows), then the newest run of the lock workflow.
gh aw status
gh run list --repo "$GH_REPO" --workflow day9-pipeline-reviewer.lock.yml --limit 1
# When it finishes (2-5 min): read the PR comments.
gh pr view "$BRANCH" --repo "$GH_REPO" --comments
```

**Expected result:**
- The PR's **Checks** show `require-ab-link` ✔ and the agentic workflow.
- The run graph shows `pre_activation → activation → agent → detection → safe_outputs → conclusion`.
- One PR comment appears with a findings table for `day9-cd.yml`, `day9-deploy.yml` and the composite action. It might, for example, suggest SHA-pinning or confirm `timeout-minutes` everywhere. The AI wording differs each run.

**Common errors:**
- No run: the PR didn't change a path in `on.pull_request.paths`. It does here, because the workflows are new versus `main`.
- `agent` fails with an auth error: the secret is wrong or missing, or Copilot isn't active on the PAT owner ([auth](https://github.github.com/gh-aw/reference/auth/)).
- `Authentication failed … (HTTP 403)` can also mean the run hit `max-ai-credits` ([billing](https://github.github.com/gh-aw/reference/billing/)).

#### Step 5: Audit the run: logs, tokens, what the agent could and couldn't do

**Goal:** Use `gh aw logs` / `gh aw audit` to see tool calls, token use and the safe-output that was applied.
**Why:** Running agents in CI is only acceptable if you can **observe and cap** them. This also previews Day 16's *Copilot agent logs* bullet ([CLI](https://github.github.com/gh-aw/setup/cli/), [study guide](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/az-401)).

**PowerShell**
```powershell
# Download and summarise logs of this workflow's recent runs (duration, tokens, tool calls, safe outputs).
gh aw logs day9-pipeline-reviewer
# Deep audit of the latest run by ID (cost, tools used, outputs).
$env:AW_RUN = gh run list --repo $env:GH_REPO --workflow day9-pipeline-reviewer.lock.yml --limit 1 --json databaseId --jq '.[0].databaseId'
gh aw audit $env:AW_RUN
```

**Ubuntu (bash)**
```bash
# Download and summarise logs of this workflow's recent runs (duration, tokens, tool calls, safe outputs).
gh aw logs day9-pipeline-reviewer
# Deep audit of the latest run by ID (cost, tools used, outputs).
export AW_RUN=$(gh run list --repo "$GH_REPO" --workflow day9-pipeline-reviewer.lock.yml --limit 1 --json databaseId --jq '.[0].databaseId')
gh aw audit "$AW_RUN"
```

**Expected result:**
- A summary with run duration, token or AI-credit usage, and the GitHub MCP tools used (for example `get_pull_request_files`).
- One `add_comment` safe output.
- The agent job itself had **no write permission**.

**Common errors:** `logs` downloads into `.github/aw/logs` by default (`-o` changes it). Don't commit that folder: delete it, or add it to `.git/info/exclude`.

#### Verify Lab C

Works in both (PowerShell and bash):
```bash
# The agentic workflow is listed and enabled, its latest run succeeded, and the PR has the bot comment.
gh aw list
gh run list --repo vijayraavi/az401-lab-app --workflow day9-pipeline-reviewer.lock.yml --limit 3
gh pr view day9-multistage --repo vijayraavi/az401-lab-app --json comments --jq '.comments | length'
```

**Expected result:** `day9-pipeline-reviewer` is listed, the latest run is ✓, and the comment count is ≥ 1.

---

### Lab D (optional): Copilot + MCP on today's runs (10 min)

Prompts in VS Code Copilot Chat (agent mode, Day 3 MCP servers). Tool names are from the [Azure DevOps MCP TOOLSET](https://github.com/microsoft/azure-devops-mcp/blob/main/docs/TOOLSET.md) and the [GitHub MCP server](https://github.com/github/github-mcp-server), as checked on Day 8:
1. `In az401-lab, list the last runs of pipeline az401-day9-multistage and az401-day9-bypass with their results, and explain why the bypass failed.` → `pipelines_run` (list). **Expected:** the agent finds the failed check stage and explains the **Required template** rule. Confirm against Lab A Step 7.
2. `Add a fourth stage "Smoke" after Deploy_dev that runs only on the day9-multistage branch and never on PR builds. Change only day9/pipelines/*.yml.` **Expected:** a stage template or an `${{ each }}` change whose `condition` **keeps `succeeded()`** ([conditions](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/conditions?view=azure-devops)). Reject drafts that drop it. Preview them with Lab A Step 4 before pushing.
3. `In vijayraavi/az401-lab-app, list the workflow runs of day9-cd on branch day9-multistage and which ones waited for an environment approval.` → GitHub MCP `actions_list` / `actions_get`.
4. `/agentic-workflows Create a weekly agentic workflow that opens an issue summarising failed runs of day9-cd.` (needs `gh aw init` from Lab C Step 1). **Expected:** a new `.md`, compiled to `.lock.yml`, with `safe-outputs: create-issue`. Review it, and don't merge it ([creating agentic workflows](https://docs.github.com/en/copilot/how-tos/github-agentic-workflows/creating-github-agentic-workflows)).

---

### Cleanup (run these yourself; all optional; nothing touches Azure resources)

Today created **no Azure resources**: no subscription, resource group or service connection was used. Everything lives in Azure DevOps (free) and GitHub (free, public repo). **Day 10 reuses the `day9-multistage` branches and the environments**, so the safest choice is to keep them until Day 10 ends. Remove items only if you want a clean slate. Every command below is something **you** run. Re-set the variables from *Sign-in and environment* first if you're in a new shell.

#### Step 1 (optional): GitHub: close the lab PR, delete the branch, environments, secret and PAT

**Goal:** Nothing from Day 9 left in `az401-lab-app`, and no live PAT.
**Why:** Unused credentials are risk. Environments hold variables and protection rules ([manage environments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments), [REST environments](https://docs.github.com/en/rest/deployments/environments)).

**PowerShell**
```powershell
# Close the (never merged) PR and delete its remote branch.
gh pr close $env:BRANCH --repo $env:GH_REPO --delete-branch
# Delete both environments (their variables, branch policies and reviewers go with them).
foreach ($e in "day9-dev", "day9-prod") { gh api -X DELETE "repos/$env:GH_REPO/environments/$e" }
# Delete the Copilot PAT secret.
gh secret delete COPILOT_GITHUB_TOKEN --repo $env:GH_REPO
```

**Ubuntu (bash)**
```bash
# Close the (never merged) PR and delete its remote branch.
gh pr close "$BRANCH" --repo "$GH_REPO" --delete-branch
# Delete both environments (their variables, branch policies and reviewers go with them).
for e in day9-dev day9-prod; do gh api -X DELETE "repos/$GH_REPO/environments/$e"; done
# Delete the Copilot PAT secret.
gh secret delete COPILOT_GITHUB_TOKEN --repo "$GH_REPO"
```

Then revoke the PAT: **github.com → Settings → Developer settings → Personal access tokens → Fine-grained tokens → gh-aw-day9 → Delete**. It also expires by itself after 7 days.
**Expected result:** `✓ Closed pull request … and deleted branch day9-multistage`, no output from the DELETE calls (HTTP 204), and `✓ Deleted secret COPILOT_GITHUB_TOKEN …`.

#### Step 2 (optional): Azure DevOps: pipelines, variable groups, environments, branch

**Goal:** Nothing from Day 9 left in project `az401-lab`.
**Why:** Environments and variable groups are protected resources. Removing them also removes their checks and pipeline permissions ([environments](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/environments?view=azure-devops), [variable groups](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/variable-groups?view=azure-devops)).

**PowerShell**
```powershell
# Delete both pipelines (run history goes with them).
foreach ($p in $env:PIPE, $env:PIPE_BYPASS) { az pipelines delete --id (az pipelines show --name $p --query id -o tsv) --yes }
# Delete both variable groups (looked up by name).
foreach ($g in "az401-day9-dev", "az401-day9-prod") { az pipelines variable-group delete --group-id (az pipelines variable-group list --group-name $g --query "[0].id" -o tsv) --yes }
# Delete both environments (REST DELETE by ID; look the IDs up by name).
$adoTok = az account get-access-token --resource 499b84ac-1321-427f-aa17-267ca6975798 --query accessToken -o tsv; $h = @{ Authorization = "Bearer $adoTok" }
(Invoke-RestMethod -Uri "https://dev.azure.com/$env:ORG/$env:PROJ/_apis/distributedtask/environments?api-version=7.1" -Headers $h).value | Where-Object { $_.name -like "az401-day9-*" } |
  ForEach-Object { Invoke-RestMethod -Method Delete -Uri "https://dev.azure.com/$env:ORG/$env:PROJ/_apis/distributedtask/environments/$($_.id)?api-version=7.1" -Headers $h; "deleted $($_.name)" }
# Delete the lab branch in Azure Repos.
Set-Location "$env:WORK/ado"; git push origin --delete $env:BRANCH
```

**Ubuntu (bash)**
```bash
# Delete both pipelines (run history goes with them).
for p in "$PIPE" "$PIPE_BYPASS"; do az pipelines delete --id "$(az pipelines show --name "$p" --query id -o tsv)" --yes; done
# Delete both variable groups (looked up by name).
for g in az401-day9-dev az401-day9-prod; do az pipelines variable-group delete --group-id "$(az pipelines variable-group list --group-name "$g" --query '[0].id' -o tsv)" --yes; done
# Delete both environments (REST DELETE by ID; look the IDs up by name).
ADO_TOK=$(az account get-access-token --resource 499b84ac-1321-427f-aa17-267ca6975798 --query accessToken -o tsv)
for id in $(curl -s -H "Authorization: Bearer $ADO_TOK" "https://dev.azure.com/$ORG/$PROJ/_apis/distributedtask/environments?api-version=7.1" | jq -r '.value[] | select(.name|startswith("az401-day9-")) | .id'); do
  curl -s -o /dev/null -w "deleted $id: %{http_code}\n" -X DELETE -H "Authorization: Bearer $ADO_TOK" "https://dev.azure.com/$ORG/$PROJ/_apis/distributedtask/environments/$id?api-version=7.1"; done
# Delete the lab branch in Azure Repos.
cd "$WORK/ado" && git push origin --delete "$BRANCH"
```

([az pipelines delete](https://learn.microsoft.com/en-us/cli/azure/pipelines?view=azure-cli-latest), [az pipelines variable-group](https://learn.microsoft.com/en-us/cli/azure/pipelines/variable-group?view=azure-cli-latest), [REST Environments - List](https://learn.microsoft.com/en-us/rest/api/azure/devops/distributedtask/environments/list?view=azure-devops-rest-7.1), [REST Environments - Delete](https://learn.microsoft.com/en-us/rest/api/azure/devops/distributedtask/environments/delete?view=azure-devops-rest-7.1))

**Expected result:** no output from the deletes, `deleted az401-day9-dev` / `deleted az401-day9-prod` (bash prints the IDs with `204`), and `- [deleted] day9-multistage`.
**Common errors:**
- `--group-id` is empty: the group was already deleted.
- An environment delete returns 403: you need **Administrator** on the environment. As its creator you have it.

#### Step 3 (optional): Local folders

Works in both (PowerShell and bash):
```bash
# Remove the two local clones under ~/az401-day9 only after you no longer need them (Day 10 builds on them).
git -C ~/az401-day9/ado status --short; git -C ~/az401-day9/az401-lab-app status --short
```
Then delete `~/az401-day9` in File Explorer or with `rm -rf ~/az401-day9` (bash) or `Remove-Item -Recurse -Force ~/az401-day9` (PowerShell), if you choose to.

**Azure:** no action. Today created nothing in your subscription. The ₹8,000 MCT spend limit is untouched.

### Cost notes

- **Azure DevOps (Lab A):**
  - The Microsoft-hosted **free grant** you got on Day 6 covers it. A private project gets 1 parallel job and 1,800 min per month, so the matrix legs and the `parallel`/`maxParallel` demos **queue one at a time** ([parallel jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/licensing/concurrent-jobs?view=azure-devops)).
  - Both runs together use about 10–15 minutes.
  - Environments, checks, approvals and variable groups are free.
- **GitHub Actions (Lab B):** standard GitHub-hosted runners are **free for public repos** ([Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions)). The two matrix legs really do run in parallel. Environments with reviewers and wait timers are free on public repos.
- **Agentic workflow (Lab C):**
  - The Actions minutes are free (public repo).
  - The **Copilot engine** spends from the PAT owner's Copilot entitlement (Copilot Pro), one run per PR push ([gh-aw billing](https://github.github.com/gh-aw/reference/billing/)).
  - `timeout-minutes: 10`, `add-comment max: 1` and the narrow `paths` filter keep it small.
  - Don't push repeatedly to the PR branch once the comment has appeared.
- **Lab D:** your normal Copilot Chat allowance.
- **Azure:** ₹0. No subscription resources were created.

---

## 3. Key takeaways

1. **Stages run in sequence by default.** `dependsOn: []` makes one parallel. A custom `condition` **replaces** `succeeded()`, so write `and(succeeded(), …)` ([stages](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/stages?view=azure-devops), [conditions](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/conditions?view=azure-devops)).
2. **Output variables need `isOutput=true` + a named step.** Use `stageDependencies.<stage>.<job>.outputs['<step>.<var>']` in a later stage's job variables, and the producing stage must be a dependency ([expressions](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/expressions?view=azure-devops)).
3. **`${{ }}` runs at compile time and can remove whole stages.** `$[ ]` runs at runtime (variables and conditions only). `$( )` is a macro. Runtime **parameters** are compile-time, typed and immutable ([runtime parameters](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/runtime-parameters?view=azure-devops)).
4. **`template:` includes reuse.** `extends:` **enforces**, and a `stepList` parameter lets the template filter user steps. Pair it with the **Required template** check on the environment or resource ([security through templates](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/templates?view=azure-devops), [approvals and checks](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops)).
5. **Variable groups are protected resources.** They need pipeline authorization, secrets reach scripts only via `env:`, and you can't override YAML variables at queue time ([variable groups](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/variable-groups?view=azure-devops), [variables](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/variables?view=azure-devops)).
6. **ADO environments give deployment history, checks and approvals.** A group approval needs one member, and a timeout **skips** the stage. Deployment jobs don't check out the repo by default ([environments](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/environments?view=azure-devops), [deployment jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/deployment-jobs?view=azure-devops)).
7. **GitHub environments** support required reviewers (≤6, one approval suffices), a wait timer and deployment branch rules. Reviewers and wait timers need a **public** repo on Free/Pro/Team ([deployments and environments](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments)).
8. **Reusable workflow vs composite action:** a reusable workflow is a **job**, and `environment:` lives inside it. A composite action is **steps**: it needs `shell:` and gets no secrets directly ([reuse workflows](https://docs.github.com/en/actions/how-tos/reuse-automations/reuse-workflows), [composite action](https://docs.github.com/en/actions/tutorials/create-actions/create-a-composite-action)).
9. **Matrix:** `fail-fast` defaults to true, `max-parallel` throttles, and the limit is 256 jobs. ADO leg names must be alphanumeric/underscore ([GitHub matrix](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/run-job-variations), [ADO jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/phases?view=azure-devops)).
10. **GitHub Agentic Workflows (GA 28 Oct 2026):**
    - You write Markdown plus frontmatter, and `gh aw compile` turns it into `.lock.yml`. Commit both.
    - The agent job is read-only, and writes go through **safe-outputs** after threat detection.
    - Personal repos use a `COPILOT_GITHUB_TOKEN` fine-grained PAT.

    Sources: [GA changelog](https://github.blog/changelog/2026-10-28-github-agentic-workflows-generally-available/), [auth](https://github.github.com/gh-aw/reference/auth/), [safe outputs](https://github.github.com/gh-aw/reference/safe-outputs/).

## Sources

All fetched 2 Dec 2026 (IST).

**Exam**
- [AZ-401 study guide](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/az-401)

**Azure Pipelines: YAML structure, expressions, templates**
- [Stages](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/stages?view=azure-devops) · [Jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/phases?view=azure-devops) · [Conditions](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/conditions?view=azure-devops) · [Expressions](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/expressions?view=azure-devops)
- [Runtime parameters](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/runtime-parameters?view=azure-devops) · [Template usage reference](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/templates?view=azure-devops) · [Template parameters](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/template-parameters?view=azure-devops) · [Template expressions](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/template-expressions?view=azure-devops)
- [Security through templates](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/templates?view=azure-devops) · [YAML schema: jobs.job.strategy](https://learn.microsoft.com/en-us/azure/devops/pipelines/yaml-schema/jobs-job-strategy?view=azure-pipelines) · [Task groups (Classic only)](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/task-groups?view=azure-devops)

**Azure Pipelines: variables, environments, approvals**
- [Variables](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/variables?view=azure-devops) · [Variable groups](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/variable-groups?view=azure-devops) · [Predefined variables](https://learn.microsoft.com/en-us/azure/devops/pipelines/build/variables?view=azure-devops)
- [Environments](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/environments?view=azure-devops) · [Deployment jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/deployment-jobs?view=azure-devops) · [Approvals and checks](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops) · [Parallel jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/licensing/concurrent-jobs?view=azure-devops)

**Azure DevOps CLI and REST**
- [az pipelines](https://learn.microsoft.com/en-us/cli/azure/pipelines?view=azure-cli-latest) · [az pipelines runs](https://learn.microsoft.com/en-us/cli/azure/pipelines/runs?view=azure-cli-latest) · [az pipelines variable-group](https://learn.microsoft.com/en-us/cli/azure/pipelines/variable-group?view=azure-cli-latest)
- REST: [Pipelines Preview](https://learn.microsoft.com/en-us/rest/api/azure/devops/pipelines/preview/preview?view=azure-devops-rest-7.1) · [Approvals](https://learn.microsoft.com/en-us/rest/api/azure/devops/approvalsandchecks/approvals?view=azure-devops-rest-7.1) · [Check Configurations - List](https://learn.microsoft.com/en-us/rest/api/azure/devops/approvalsandchecks/check-configurations/list?view=azure-devops-rest-7.1) · [Pipeline Permissions - Get](https://learn.microsoft.com/en-us/rest/api/azure/devops/approvalsandchecks/pipeline-permissions/get?view=azure-devops-rest-7.1) · [Timeline - Get](https://learn.microsoft.com/en-us/rest/api/azure/devops/build/timeline/get?view=azure-devops-rest-7.1) · [Environments - Add/List/Delete](https://learn.microsoft.com/en-us/rest/api/azure/devops/distributedtask/environments?view=azure-devops-rest-7.1)

**Azure DevOps release notes**
- [Sprint 271](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/sprint-271-update) · [Sprint 274](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/sprint-274-update) · [Sprint 275](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/sprint-275-update) · [Sprint 281](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/sprint-281-update)

**GitHub Actions**
- [Workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax) · [Expressions](https://docs.github.com/en/actions/reference/workflows-and-actions/expressions) · [Matrix (run job variations)](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/run-job-variations) · [Passing job outputs](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/pass-job-outputs)
- [Reuse workflows](https://docs.github.com/en/actions/how-tos/reuse-automations/reuse-workflows) · [Reusable workflows reference](https://docs.github.com/en/actions/reference/workflows-and-actions/reusable-workflows) · [Create a composite action](https://docs.github.com/en/actions/tutorials/create-actions/create-a-composite-action)
- [Deployments and environments](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments) · [Manage environments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments) · [Review deployments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/review-deployments) · [Variables](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-variables)
- REST: [Environments](https://docs.github.com/en/rest/deployments/environments) · [Deployment branch policies](https://docs.github.com/en/rest/deployments/branch-policies) · [Workflow runs (pending deployments)](https://docs.github.com/en/rest/actions/workflow-runs) · [gh variable set](https://cli.github.com/manual/gh_variable_set) · [Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions)

**GitHub Agentic Workflows and Copilot**
- [GA changelog (28 Oct 2026)](https://github.blog/changelog/2026-10-28-github-agentic-workflows-generally-available/) · [Quick start](https://github.github.com/gh-aw/setup/quick-start/) · [CLI](https://github.github.com/gh-aw/setup/cli/) · [How they work](https://github.github.com/gh-aw/introduction/how-they-work/)
- [Frontmatter](https://github.github.com/gh-aw/reference/frontmatter/) · [Safe outputs](https://github.github.com/gh-aw/reference/safe-outputs/) · [Engines](https://github.github.com/gh-aw/reference/engines/) · [Authentication](https://github.github.com/gh-aw/reference/auth/) · [Billing](https://github.github.com/gh-aw/reference/billing/) · [Releases](https://github.com/github/gh-aw/releases)
- [Creating agentic workflows (GitHub Docs)](https://docs.github.com/en/copilot/how-tos/github-agentic-workflows/creating-github-agentic-workflows) · [Copilot custom instructions: GitHub Actions helper](https://docs.github.com/en/copilot/tutorials/customization-library/custom-instructions/github-actions-helper)
- [Azure DevOps MCP TOOLSET](https://github.com/microsoft/azure-devops-mcp/blob/main/docs/TOOLSET.md) · [GitHub MCP server](https://github.com/github/github-mcp-server)
