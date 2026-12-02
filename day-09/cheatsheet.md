# Day 9 Cheat Sheet: Multi-stage YAML, templates, variables, environments & approvals, GitHub Agentic Workflows (Domain: Pipelines)

**Stages & order** ([stages](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/stages?view=azure-devops), [conditions](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/conditions?view=azure-devops), [Sprint 281](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/sprint-281-update))
- Stages run **in sequence** by default. `dependsOn: []` = parallel, `dependsOn: [A, B]` = fan-in. Jobs in a stage run in parallel unless they have `dependsOn`.
- Default condition `succeeded()`. A custom `condition` **replaces** it → `and(succeeded(), ne(variables['Build.Reason'], 'PullRequest'))`. Others: `succeededOrFailed()`, `always()`, `failed()`, `canceled()`.
- Stage controls: `trigger: manual`, `isSkippable: false`, stage `group` (Sprint 271). Out-of-order stage runs need the **Manage stage run order** permission (Sprint 281).

**Output variables** ([expressions](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/expressions?view=azure-devops))
- Set with `##vso[task.setvariable variable=x;isOutput=true]` in a **named** step.
- Same stage: `dependencies.<job>.outputs['<step>.x']`.
- Later stage's job: `stageDependencies.<stage>.<job>.outputs['<step>.x']`.
- Stage condition: `dependencies.<stage>.outputs['<job>.<step>.x']`.
- Deployment job (runOnce): `<job>.<job>.<step>.x`.
- Only the stage it depends on can read the output. List the stage in `dependsOn`.

**Parallelism** ([jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/phases?view=azure-devops), [strategy](https://learn.microsoft.com/en-us/azure/devops/pipelines/yaml-schema/jobs-job-strategy?view=azure-pipelines), [parallel jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/licensing/concurrent-jobs?view=azure-devops))
- ADO `matrix` legs: letters/digits/`_`, starting with a letter, ≤100 chars. `maxParallel` 0/unset = unlimited. `parallel: N` slices (`System.JobPositionInPhase`). The real limit is **parallel jobs** (org-wide, free = 1).
- Job timeout: default 60 min. Setting `0` means 360 min on Microsoft-hosted agents for a public project + repo, 60 min for a private one (unless you pay for extra capacity), and unlimited on self-hosted agents.

**Expressions & parameters** ([runtime parameters](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/runtime-parameters?view=azure-devops))
- `${{ }}` = **compile time**: `if`/`each`/`parameters`. It can **remove** stages, which then aren't shown as skipped.
- `$[ ]` = **runtime**: variables and conditions only.
- `$( )` = macro, replaced just before a task runs.
- Parameters are typed (`boolean`, `number`, `object`, `stepList`, `jobList`, `stageList`…), immutable after queue, and can't be secrets.

**Templates** ([templates](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/templates?view=azure-devops), [security](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/templates?view=azure-devops), [approvals & checks](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops))
- `template:` = **include** (stage/job/step/variable). `extends:` = **enforce** (the template owns the structure). Limits: 100 files, 100 nesting levels, 20 MB.
- Templates from other repos: `resources.repositories` + `template: x.yml@alias` (pin a `ref`).
- `stepList` + `${{ each }}` filtering can drop `script`/`bash`/`pwsh` (= CmdLine/Bash/PowerShell tasks).
- Enforce with a **Required template** check on the environment, service connection, variable group, repo, secure file or pool.
- Check order: static (Branch control / Required template / Evaluate artifact) → pre-check approvals → dynamic (Approval, REST, Function, Business Hours…) → post-check approvals → **Exclusive lock**.
- Task groups = **Classic only**.

**Variables** ([variables](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/variables?view=azure-devops), [variable groups](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/variable-groups?view=azure-devops))
- Precedence: job > stage > root > queue time > pipeline settings UI. You **can't override YAML variables at queue time**.
- Variable groups: `- group: name`. Each pipeline must be **authorized** to use a group. Secrets reach scripts only via `env:`. A group can link to **Key Vault**. Same-name variables in two groups collide.

**Environments & approvals** ([environments](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/environments?view=azure-devops), [deployment jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/deployment-jobs?view=azure-devops), [GitHub envs](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments))
- **ADO:**
  - Deployment job + `environment:` gives deployment history and traceability.
  - Strategies: `runOnce` / `rolling` (VMs) / `canary`. No repo checkout by default. Artifacts are auto-downloaded in `deploy`.
  - Group approver = **one** member approves. Approval timeout → stage **skipped**. Deferred approval is available.
- **GitHub:**
  - Required reviewers ≤ 6 (one approval enough, optional *prevent self-review*), wait timer 1–43,200 min, deployment branch/tag rules, admin bypass.
  - Reviewers and wait timers on Free/Pro/Team need a **public** repo.
  - Referencing a missing environment **auto-creates it with no protection**.

**Reusable workflow vs composite action** ([reuse](https://docs.github.com/en/actions/how-tos/reuse-automations/reuse-workflows), [ref](https://docs.github.com/en/actions/reference/workflows-and-actions/reusable-workflows), [composite](https://docs.github.com/en/actions/tutorials/create-actions/create-a-composite-action))
- **Reusable workflow** (`on: workflow_call`, `jobs.<id>.uses:`):
  - Reuses whole **jobs**. Nests 10 levels, 50 workflows per run.
  - The calling job allows only name/uses/with/secrets/strategy/needs/if/concurrency/permissions, so **no `environment:`**. Put it on the called job.
  - Permissions can only be reduced. `env` isn't passed. `secrets: inherit` is available.
- **Composite action** (`runs.using: composite`): reuses **steps** that log as one step. Each `run` needs `shell:`. Can't read `secrets` directly, so pass them in as inputs.
- Matrix: ≤ 256 jobs, `fail-fast` true by default, `max-parallel`, `include`/`exclude`. `needs` + `if` (with an implicit `success()`).

**GitHub Agentic Workflows** ([GA](https://github.blog/changelog/2026-10-28-github-agentic-workflows-generally-available/), [frontmatter](https://github.github.com/gh-aw/reference/frontmatter/), [auth](https://github.github.com/gh-aw/reference/auth/), [safe outputs](https://github.github.com/gh-aw/reference/safe-outputs/))
- Status: GA since **28 Oct 2026**. You write a Markdown `.md` (frontmatter + instructions); **`gh aw compile`** produces `.lock.yml`. **Commit both**, never hand-edit the lock file, and recompile after frontmatter changes.
- Frontmatter: `on`, `permissions` (read-only), `engine` (copilot default / claude / codex…), `tools`, `network`, `safe-outputs`, `timeout-minutes` (default 20), `strict` (default true; `false` can't run on public repos).
- Compiled jobs: pre_activation → activation → **agent** (read-only) → **detection** → **safe_outputs** (writes) → conclusion.
- Auth: personal repo → secret `COPILOT_GITHUB_TOKEN` = **fine-grained PAT** with Copilot Requests: Read (`gho_` rejected). `copilot-requests: write` needs an **org** repo with centralized billing.
- CLI: `init`, `new`, `compile`, `run`, `status`, `logs`, `audit`, `list`.

**Copilot** ([Actions helper instructions](https://docs.github.com/en/copilot/tutorials/customization-library/custom-instructions/github-actions-helper), [Pipelines Preview API](https://learn.microsoft.com/en-us/rest/api/azure/devops/pipelines/preview/preview?view=azure-devops-rest-7.1))
- `.github/instructions/*.instructions.md` with `applyTo` globs sets pipeline rules for Copilot.
- Check the drafts: `succeeded()` kept, `environment:` on the called job, `shell:` in composites, least-privilege `permissions`.
- Preview the expanded YAML before running with `POST …/pipelines/{id}/preview` (`previewRun: true`) → `finalYaml`.
