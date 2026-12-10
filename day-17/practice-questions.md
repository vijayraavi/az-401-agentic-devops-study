# Day 17 Practice Questions (exam style, revision mix)

### Q1
Contoso deploys a web API with an Azure Pipelines multi-stage YAML pipeline. Every team must deploy through the security team's `deploy-base.yml` template. Production deployments must wait for a release manager's sign-off, and a waiting run must **not** hold one of the organization's two paid Microsoft-hosted parallel jobs. Pipeline authors can edit their own YAML. What should you configure?

- **A.** Add a `ManualValidation@1` task at the start of the production stage, and include `deploy-base.yml` with `- template:`.
- **B.** Create a `production` environment with an **Approvals** check and a **Required template** check for `deploy-base.yml`, and have the production stage use a deployment job that targets that environment.
- **C.** Add a stage `condition` that checks `eq(variables['Build.RequestedFor'], 'release-manager')`, and protect the YAML file with a branch policy.
- **D.** Move production to a classic release pipeline with a pre-deployment approval, and keep the build in YAML.

**Answer: B.**
- Checks are defined on the **resource** (the environment), so pipeline authors can't remove them by editing YAML. **Required template** is the check that forces the run to extend the approved template, and the **Approvals** check pauses the stage for the release manager.
- While a stage waits for approvals and checks, **no parallel job is consumed**.
- Why the others are wrong:
  - **A:** `ManualValidation@1` runs in an agentless job, but authors can delete it, and `- template:` only **includes** a file; it doesn't enforce anything.
  - **C:** a condition evaluates who **queued** the run; it's not an approval, and authors can edit it.
  - **D:** classic release pipelines aren't the current approach, and it doesn't enforce the template.

[Approvals and checks](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops), [ManualValidation@1](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/manual-validation-v1?view=azure-pipelines), [template security](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/templates?view=azure-devops), [parallel jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/licensing/concurrent-jobs?view=azure-devops)

### Q2
You're refactoring a GitHub Actions workflow into a caller workflow and a reusable workflow `deploy.yml` that deploys to Azure with `azure/login@v3` (OIDC). The production deployment must require a reviewer on the `prod` environment. Your first attempt adds `environment: prod` to the **calling** job (`deploy-prod: uses: ./.github/workflows/deploy.yml`), and the workflow file is rejected. The Azure federated credential subject is `repo:contoso@123/api@456:environment:prod`. What should you do?

- **A.** Keep `environment: prod` on the calling job and add `secrets: inherit` so the reusable workflow receives the environment.
- **B.** Remove `environment:` from the calling job, pass the environment name as an input, set `environment: ${{ inputs.environment }}` on the job inside `deploy.yml`, and grant `id-token: write` in the calling job's `permissions`.
- **C.** Convert `deploy.yml` into a composite action and set `environment: prod` on the step that runs `azure/login`.
- **D.** Change the federated credential subject to `repo:contoso@123/api@456:ref:refs/heads/main` so no environment is needed.

**Answer: B.**
- A calling job supports only `name`, `uses`, `with`, `secrets`, `strategy`, `needs`, `if`, `concurrency` and `permissions`, so `environment:` belongs on the **called** job.
- Permissions passed to a reusable workflow can only stay the same or be reduced, so the caller must grant `id-token: write`.
- A job that uses an environment gets the OIDC subject `…:environment:prod`, which matches the existing credential.
- Why the others are wrong:
  - **A:** `secrets: inherit` passes secrets, not an environment, and the calling job still can't declare `environment:`.
  - **C:** `environment` is a **job** property; steps can't declare it.
  - **D:** this removes the reviewer gate, and a job that uses an environment would no longer match a branch subject.

[Reusable workflows reference](https://docs.github.com/en/actions/reference/workflows-and-actions/reusable-workflows), [OIDC reference](https://docs.github.com/en/actions/reference/security/oidc), [deployments and environments](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments)

### Q3
**Case study (Fabrikam).** Fabrikam's Azure Pipelines deploy to an Azure SQL database that has public network access **disabled** and is reachable only through a private endpoint in `vnet-prod`. The platform team doesn't want to patch or scale build VMs themselves, needs agents to start from a custom image that includes the SQL tools, and wants pipelines to keep using YAML and the existing project. What should you recommend?

- **A.** Keep the Microsoft-hosted `ubuntu-latest` pool and add the hosted-agent IP ranges to the SQL server firewall.
- **B.** Create a **Managed DevOps Pool** with a custom image, injected into a subnet of `vnet-prod`, and point the deployment stages at it.
- **C.** Install self-hosted agents on two VMs in `vnet-prod` and register them with a PAT that never expires.
- **D.** Buy additional Microsoft-hosted parallel jobs and use the `windows-latest` image.

**Answer: B.**
- **Managed DevOps Pools** run the agent VMs for you (no patching), support **custom images**, and can be **injected into your VNet**, so they reach private endpoints.
- Why the others are wrong:
  - **A:** Microsoft-hosted agents can't join your network, and with public access disabled, firewall IP rules don't help. Their IP ranges also change weekly.
  - **C:** this works technically but contradicts "doesn't want to patch", and a non-expiring PAT is poor practice.
  - **D:** more parallel jobs doesn't give network access.

[Managed DevOps Pools overview](https://learn.microsoft.com/en-us/azure/devops/managed-devops-pools/overview?view=azure-devops), [configure networking](https://learn.microsoft.com/en-us/azure/devops/managed-devops-pools/configure-networking?view=azure-devops), [Microsoft-hosted agents](https://learn.microsoft.com/en-us/azure/devops/pipelines/agents/hosted?view=azure-devops)

### Q4
Your web app sends telemetry to workspace-based Application Insights with **sampling enabled**. You need a KQL query for a release-health workbook that shows, **per operation** over the last 24 hours, the true number of requests, the true number of failed requests, and the 95th-percentile duration, so that sampled rows don't distort the result. Which query should you use?

- **A.** `AppRequests | where TimeGenerated > ago(1d) | summarize Requests = count(), Failed = countif(Success == false), P95 = percentile(DurationMs, 95) by OperationName`
- **B.** `AppRequests | where TimeGenerated > ago(1d) | summarize Requests = sum(ItemCount), Failed = sumif(ItemCount, Success == false), P95 = percentilew(DurationMs, ItemCount, 95) by OperationName`
- **C.** `AppRequests | where TimeGenerated > ago(1d) | make-series Requests = count() default = 0 on TimeGenerated step 1h by OperationName`
- **D.** `AppRequests | where TimeGenerated > ago(1d) | summarize arg_max(TimeGenerated, *) by OperationName`

**Answer: B.**
- With sampling, each retained row represents `ItemCount` original items, so counts must use `sum(ItemCount)` / `sumif(ItemCount, …)`, and `percentilew()` weights each duration by its `ItemCount`.
- Why the others are wrong:
  - **A:** `count()` counts only retained rows and under-reports traffic; the unweighted percentile treats a row standing for 40 requests like a single request.
  - **C:** `make-series` builds a time series (useful for anomalies and gaps), not per-operation totals and p95, and `count()` still ignores sampling.
  - **D:** `arg_max` returns the latest row per operation, not aggregates.

[Sampling in Application Insights](https://learn.microsoft.com/en-us/azure/azure-monitor/app/opentelemetry-sampling), [percentiles / percentilew](https://learn.microsoft.com/en-us/kusto/query/percentiles-aggregation-function?view=microsoft-fabric), [summarize](https://learn.microsoft.com/en-us/kusto/query/summarize-operator?view=microsoft-fabric)

### Q5
A YAML pipeline has a stage `Deploy_prod` containing a runOnce deployment job named `Deploy`. In its `deploy` hook, a step named `deployStep` runs:

`echo "##vso[task.setvariable variable=identityName;isOutput=true]$NAME"`

A second job, `Smoke`, in the **same stage** (`dependsOn: Deploy`) must read the value into a variable. Which mapping is correct?

- **A.** `identityName: $[ dependencies.Deploy.outputs['deployStep.identityName'] ]`
- **B.** `identityName: $[ stageDependencies.Deploy_prod.Deploy.outputs['deployStep.identityName'] ]`
- **C.** `identityName: $[ dependencies.Deploy.outputs['Deploy.deployStep.identityName'] ]`
- **D.** `identityName: ${{ dependencies.Deploy.outputs['Deploy.deployStep.identityName'] }}`

**Answer: C.**
- For a **runOnce** deployment job, the output path is `<job-name>.<step-name>.<variable>`, read through `dependencies` within the same stage, so the job name appears **twice**.
- Why the others are wrong:
  - **A:** that's the format for a regular job, not a deployment job.
  - **B:** `stageDependencies` is for reading outputs from **another stage**.
  - **D:** `${{ }}` is evaluated at **compile time**, before any output exists; output variables need the runtime `$[ ]` syntax.

[Deployment jobs: output variables](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/deployment-jobs?view=azure-devops), [expressions](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/expressions?view=azure-devops)
