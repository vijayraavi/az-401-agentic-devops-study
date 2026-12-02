# Day 9 Practice Questions (exam style)

### Q1
A multi-stage Azure Pipelines YAML file has stages `Build` → `Test` → `Deploy`, all using the default sequence. In `Build`, job `Package` has a step named `setver` that runs:

```bash
echo "##vso[task.setvariable variable=appVersion;isOutput=true]1.4.$(Build.BuildId)"
```

A job in `Deploy` must read `appVersion`. It currently has `variables: v: $[ stageDependencies.Build.Package.outputs['setver.appVersion'] ]`, but the value is always empty. What should you do?

- **A.** Change the expression to `$[ dependencies.Build.Package.outputs['setver.appVersion'] ]`.
- **B.** Add `dependsOn: [Build, Test]` to the `Deploy` stage.
- **C.** Replace `$[ ]` with `${{ }}` so the value is resolved when the pipeline is compiled.
- **D.** Move `appVersion` into a variable group and authorize it for the pipeline.

**Answer: B.** Output variables of a stage are available only to stages that **depend on it**. With the default sequence, `Deploy` depends only on `Test`. Listing `Build` in `dependsOn` makes `stageDependencies.Build.Package.outputs['setver.appVersion']` resolvable. `dependencies.` is the syntax for stage *conditions* and for jobs in the same stage. `${{ }}` is evaluated before any step runs, so it can never see a runtime output. A variable group is static and can't receive a value set during the run. [Source](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/variables?view=azure-devops) ("Output variables are only available in the next downstream stage… use the dependsOn condition")

### Q2
Your platform team publishes `/templates/secure-deploy.yml`, which every deployment to the **Production** environment must use. A developer could still write a pipeline that deploys to Production directly with a deployment job. You need Azure DevOps to **block** any run that targets Production unless the pipeline is built from that template. What should you configure?

- **A.** A branch policy on `main` that requires a build validation pipeline.
- **B.** A **Required template** check on the Production environment, and pipelines that use `extends: template: secure-deploy.yml`.
- **C.** An **Approvals** check on the Production environment with the platform team as approvers.
- **D.** A task group containing the deployment steps, shared with all projects.

**Answer: B.** `extends` templates control what a pipeline may contain. The **Required template** check (a static check, evaluated before approvals) on the protected resource rejects any run whose pipeline doesn't extend the approved template. Branch policies don't protect environments. Approvals rely on a human noticing. Task groups are **Classic-only** and enforce nothing. [Source](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/templates?view=azure-devops)

### Q3
A pipeline has the runtime parameter `deployProd` (boolean). When `deployProd` is `false`, the team wants the `Deploy_prod` stage **not to appear in the run at all**, rather than show as skipped. Which YAML achieves this?

- **A.** `condition: eq(parameters.deployProd, true)` on the `Deploy_prod` stage.
- **B.** `condition: eq(variables['deployProd'], 'true')` on the `Deploy_prod` stage.
- **C.** Wrap the stage in `- ${{ if eq(parameters.deployProd, true) }}:`.
- **D.** Set `isSkippable: true` on the `Deploy_prod` stage.

**Answer: C.** `${{ }}` template expressions are evaluated at **compile time**. A false `${{ if }}` removes the stage from the run plan entirely. A `condition` is evaluated at **runtime**, so the stage is still in the run and is shown as *skipped*. Also note that a custom condition replaces the default `succeeded()`. `isSkippable` only controls whether a user may skip a stage when queueing a run. [Source](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/template-expressions?view=azure-devops)

### Q4
A GitHub Actions caller workflow contains:

```yaml
jobs:
  deploy-prod:
    needs: build
    environment: production
    uses: ./.github/workflows/deploy.yml
    with:
      target: prod
```

The workflow fails validation. The `production` environment has required reviewers, and you must keep that protection. What should you change?

- **A.** Replace `environment: production` with `secrets: inherit`.
- **B.** Remove `environment:` from the calling job, add `environment: ${{ inputs.target-env }}` to the job inside `deploy.yml`, and pass `target-env: production` through `with:`.
- **C.** Convert `deploy.yml` into a composite action and set `environment:` on the step that calls it.
- **D.** Add `permissions: deployments: write` to the calling job.

**Answer: B.** A job that calls a reusable workflow supports only `name`, `uses`, `with`, `secrets`, `strategy`, `needs`, `if`, `concurrency` and `permissions`, so `environment` isn't allowed there. Set the environment on the **called** job, where the protection rules then apply. Steps can't have an `environment`. `secrets: inherit` and extra permissions don't satisfy the reviewer gate. [Source](https://docs.github.com/en/actions/how-tos/reuse-automations/reuse-workflows)

### Q5
You add a GitHub Agentic Workflow to a **personal** public repository on a Copilot Pro account. It must review pull requests with the Copilot engine and post **one** comment. The agent must not have write access to the repository. Which configuration meets the requirements?

- **A.** `permissions: pull-requests: write` in the frontmatter, so the agent can comment directly.
- **B.** `permissions: copilot-requests: write` and no secrets, so inference uses the workflow's `GITHUB_TOKEN`.
- **C.** Read-only `permissions`, `safe-outputs: add-comment: max: 1`, and a repository secret `COPILOT_GITHUB_TOKEN` that holds a fine-grained PAT with **Copilot Requests: Read**.
- **D.** Edit the generated `.lock.yml` to add a step that calls `gh pr comment` with `GITHUB_TOKEN`.

**Answer: C.** Agentic workflows keep the agent job read-only. Writes go through **safe outputs**, handled by a separate job after threat detection. `copilot-requests: write` works only for **organization-owned** repositories with centralized Copilot billing. Personal repositories use a fine-grained PAT stored in `COPILOT_GITHUB_TOKEN` (OAuth `gho_` tokens are rejected). The `.lock.yml` is generated, so you edit the `.md` and recompile. [Source](https://github.github.com/gh-aw/reference/auth/), [safe outputs](https://github.github.com/gh-aw/reference/safe-outputs/)
