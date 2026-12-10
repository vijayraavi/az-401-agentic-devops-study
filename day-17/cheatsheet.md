# Day 17 Cheat Sheet: Pipelines re-drill (35–40%) + KQL top-up + weak areas

**Exam skills** ([AZ-401 study guide](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/az-401)): select Azure Pipelines vs GitHub Actions · agent/runner infrastructure · triggers · multi-stage order · templates/variables · checks and approvals in environments · GitHub Agentic Workflows · deployment strategies · IaC · pipeline health/cost/retention · basic KQL.

**ADO vs GitHub in one breath** ([stages](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/stages?view=azure-devops), [workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax))
- ADO: stages (sequential) → jobs (parallel) → steps; `dependsOn`; pools + demands; `template:` / `extends:`; environment **checks**; WIF service connection.
- GitHub: jobs (parallel) → steps; `needs`; runner labels; reusable workflow / composite action; environment **protection rules**; OIDC + `azure/login@v3`.
- A custom `condition` / status-function `if:` **replaces** the implicit success check.

**Agents/runners** ([hosted](https://learn.microsoft.com/en-us/azure/devops/pipelines/agents/hosted?view=azure-devops), [MDP](https://learn.microsoft.com/en-us/azure/devops/managed-devops-pools/overview?view=azure-devops), [larger runners](https://docs.github.com/en/actions/concepts/runners/larger-runners))
- Microsoft-hosted: 2 vCPU/7 GB, no private network; free 1 job, 1,800 min/month. **Private network + no patching → Managed DevOps Pools** (Azure VMs in a Microsoft subscription, VNet, standby off by default, billed as compute + self-hosted parallel jobs).
- GitHub: standard runners free in public repos; **larger runners** = static IP / Azure private networking, billed even in public repos; self-hosted `--ephemeral`, never on public repos.
- ADO parallel jobs are **org-wide**; agent releases are v5.x (.NET 10) ([releases](https://github.com/microsoft/azure-pipelines-agent/releases)).

**Triggers** ([GitHub repos](https://learn.microsoft.com/en-us/azure/devops/pipelines/repos/github?view=azure-devops), [events](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows))
- ADO: no `trigger` = all branches; paths case-sensitive, no variables; `pr:` GitHub/Bitbucket only (Azure Repos → build validation); cron UTC.
- GitHub: branch **and** path must match; `schedule` / `workflow_dispatch` / `workflow_run` need the default branch; path-skipped required check stays **Pending**.

**Expressions & outputs** ([expressions](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/expressions?view=azure-devops), [deployment jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/deployment-jobs?view=azure-devops))
- `${{ }}` compile time (removes stages, not "skipped") · `$[ ]` runtime (conditions, dependencies) · `$( )` macro.
- Same stage `dependencies.J.outputs['step.v']` · later stage `stageDependencies.S.J.outputs['step.v']` · **runOnce deployment** `dependencies.Deploy.outputs['Deploy.step.v']`.

**Reuse** ([templates](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/templates?view=azure-devops), [reusable workflows](https://docs.github.com/en/actions/reference/workflows-and-actions/reusable-workflows))
- `template:` includes, `extends:` + **Required template** check enforces; task groups = Classic only.
- Calling job: `uses/with/secrets/needs/if/strategy/concurrency/permissions` only → **`environment:` on the called job**; permissions only shrink; 10 levels, 50 workflows.

**Environments & checks** ([approvals and checks](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops), [GitHub environments](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments), [limits](https://docs.github.com/en/actions/reference/limits))
- Checks live on resources. Order: static (branch control, required template) → approvals → dynamic (REST, Function, business hours, Monitor alerts) → exclusive lock. Timeout → stage **skipped**. Waiting = no parallel job.
- GitHub: ≤ 6 reviewers (one approves), wait timer ≤ 43,200 min, branch/tag rules; reviewers on Free/Pro need a **public** repo; a run waits ≤ 30 days. Missing environment = auto-created **unprotected** (both).
- One at a time: Exclusive lock (`lockBehavior`) / `concurrency` + `cancel-in-progress: false`.

**Deployments** ([safe deployment](https://learn.microsoft.com/en-us/devops/operate/safe-deployment-practices), [slots](https://learn.microsoft.com/en-us/azure/app-service/deploy-staging-slots))
- All traffic + instant rollback → blue-green / slot **swap** (rollback = swap again). Small % first → canary (slot traffic %, ACA weights, `canary: increments`). Rings → stage per ring. Kill switch → feature flag. Fixed VMs → `rolling`.
- Slots: Standard 5, Premium 20, Basic none; not swapped: domains, TLS, scale, managed identity, VNet. Deployment jobs: no checkout, artifacts auto-downloaded in `deploy`.

**IaC & maintenance** ([what-if](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deploy-what-if), [stacks](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deployment-stacks), [ADO retention](https://learn.microsoft.com/en-us/azure/devops/pipelines/policies/retention?view=azure-devops))
- Lint/build once → artifact → what-if → approval → deploy same artifact. Stacks (not Complete mode) delete unmanaged resources; deny settings stop drift.
- ADO retention = project-level + **leases**; GitHub artifacts 1–90 days public / 1–400 private, `retention-days` ≤ repo limit. Health: pass rate, duration, flaky tests ([pipeline reports](https://learn.microsoft.com/en-us/azure/devops/pipelines/reports/pipelinereport?view=azure-devops)).

**Agentic Workflows (GA 28 Oct 2026)** ([how they work](https://github.github.com/gh-aw/introduction/how-they-work/), [safe outputs](https://github.github.com/gh-aw/reference/safe-outputs/))
- `.md` → `gh aw compile` → `.lock.yml`, commit both. Agent job read-only; writes only via safe outputs; strict mode needs `branches:` on `workflow_run`.

**KQL** ([make-series](https://learn.microsoft.com/en-us/kusto/query/make-series-operator?view=microsoft-fabric), [percentiles](https://learn.microsoft.com/en-us/kusto/query/percentiles-aggregation-function?view=microsoft-fabric), [next()](https://learn.microsoft.com/en-us/kusto/query/next-function?view=microsoft-fabric))
- `summarize sum(ItemCount), sumif(ItemCount, Success == false), percentilew(DurationMs, ItemCount, 95) by OperationName` (sampling-aware).
- Trend `by bin(TimeGenerated, 1h) | render timechart` · gaps/anomalies `make-series … default = 0 step 15m | series_decompose_anomalies()` · `join kind=inner … on OperationId` · flaky/recovery `sort … | extend next(Result)`.

**Weak-area one-liners**: `AB#` in commit/PR **description** only, transitions on default-branch merge · policies apply to the **target** branch, strictest ruleset wins · OIDC env subject `…:environment:<env>`, immutable prefix for repos after 15 Jul 2026, mismatch `AADSTS700213` ([OIDC](https://docs.github.com/en/actions/reference/security/oidc)) · KV-linked variable group = secrets only, latest value · secrets reach ADO scripts via `env:` only; Actions log secret scanning GA 8 Dec 2026 ([changelog](https://github.blog/changelog/2026-12-08-secret-scanning-alerts-for-github-actions-workflow-logs/)) · GEI migrates repos + PRs, not pipelines/Boards.
