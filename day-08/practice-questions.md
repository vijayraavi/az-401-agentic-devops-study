# Day 8 Practice Questions (exam style)

### Q1
Your team keeps its code in a GitHub repository and builds it with Azure Pipelines. You want build, test and code coverage results to show up as **GitHub Checks** on pull requests, and you don't want builds or status updates to run under any developer's personal GitHub identity. Which authentication should the pipeline use to connect to GitHub?

- **A.** An OAuth GitHub service connection authorized by the repository owner.
- **B.** A GitHub personal access token with `repo`, `admin:repo_hook`, `read:user` and `user:email` scopes.
- **C.** The Azure Pipelines GitHub App installed on the repository.
- **D.** An Azure Resource Manager service connection that uses workload identity federation.

**Answer: C.** The GitHub App is the recommended authentication type for CI. Pipelines run as the **Azure Pipelines identity**, and it's the only option that works with **GitHub Checks**. OAuth and PAT run as your personal GitHub identity and don't support Checks. An ARM service connection authenticates to Azure, not GitHub. [Source](https://learn.microsoft.com/en-us/azure/devops/pipelines/repos/github?view=azure-devops)

### Q2
A YAML pipeline for a GitHub repo has this trigger:

```yaml
schedules:
- cron: '0 2 * * *'
  displayName: Nightly
  branches:
    include: [ main ]
```

The team, in India (UTC+5:30), wants a build at **02:00 IST every night, even when nothing changed**. Builds currently happen at 07:30 IST, and only on nights after a commit. What should you change?

- **A.** Set `cron: '30 20 * * *'` and add `always: true`.
- **B.** Set `cron: '0 2 * * *'`, add `timezone: 'Asia/Kolkata'`, and add `batch: true`.
- **C.** Keep the cron, add `always: true`, and set the org time zone to IST in Organization settings.
- **D.** Set `cron: '30 20 * * *'` and add `batch: true`.

**Answer: A.** Azure Pipelines cron schedules are always **UTC**, so 02:00 IST is 20:30 UTC the previous day. `always: false` (the default) runs only if code changed since the last successful scheduled run, so `always: true` forces a nightly run. `timezone:` is GitHub Actions syntax, not Azure Pipelines. `batch` only skips a run while the previous scheduled run is still in progress. [Source](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/scheduled-triggers?view=azure-devops)

### Q3
Pipeline `app-ci` in Azure DevOps has this resource trigger, committed only on the new branch `release/2026`:

```yaml
resources:
  pipelines:
  - pipeline: lib
    source: lib-ci
    trigger:
      branches:
        include: [ release/* ]
```

`lib-ci` completes successfully on `release/2026`, but `app-ci` never starts. Both pipelines are in the same repo and project. What is the most likely cause?

- **A.** Pipeline-completion triggers require `project:` even inside one project.
- **B.** The branch filters are evaluated from the version of `app-ci` in its **Default branch for manual and scheduled builds** (`main`), which doesn't contain this trigger.
- **C.** `batch: true` is required for pipeline resource triggers.
- **D.** Pipeline-completion triggers only work when the two pipelines are in different repositories.

**Answer: B.** For completion triggers, Azure DevOps evaluates the branch filters in the triggered pipeline's version in the *Default branch for manual and scheduled builds*. A trigger added only on a new branch doesn't fire until you update the filters on that default branch or change the setting. `project:` is needed only across projects, `batch` isn't a resource-trigger setting, and same-repo chaining is supported. [Source](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/pipeline-triggers?view=azure-devops)

### Q4
A GitHub workflow `ci.yml` runs on `pull_request` with `paths: ['src/**']`, and its job `build` is a **required status check** in a ruleset on `main`. A pull request that only edits `docs/README.md` can't be merged, because the required `build` check stays **Pending**. Which change lets docs-only PRs merge while keeping `src/` changes gated?

- **A.** Replace `paths` with `paths-ignore: ['docs/**']` and also keep `paths: ['src/**']` in the same event.
- **B.** Remove the path filter from `ci.yml` (or run the job always and skip the expensive steps with a condition), so the required check always reports a result.
- **C.** Add `concurrency: { group: ci, cancel-in-progress: true }`.
- **D.** Move the trigger to `schedule` so the check runs nightly.

**Answer: B.** When a workflow is skipped because of path or branch filtering, its checks remain **Pending**, and a PR that requires them is blocked. The check needs to report a result for every PR. You can't use `paths` and `paths-ignore` for the same event. Concurrency and schedules don't produce a check on the PR. (Contrast: Azure Pipelines posts a *neutral* status when a path rule skips a PR build.) Sources: [workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax), [Azure Pipelines GitHub repos](https://learn.microsoft.com/en-us/azure/devops/pipelines/repos/github?view=azure-devops)

### Q5
Your Azure DevOps organization builds from Azure Repos. Pipelines must reach an Azure SQL database and a storage account that **only allow private endpoints in a VNet**. Builds also need a custom image with preinstalled tools. The platform team doesn't want to patch or scale build VMs, and wants to keep cost low when no jobs run. What should you recommend?

- **A.** Microsoft-hosted agents connected to the VNet through a site-to-site VPN.
- **B.** Managed DevOps Pools with VNet injection, a custom image, and standby agents turned off.
- **C.** Self-hosted agents on Azure VMs in the VNet, built from the custom image and scaled by the platform team.
- **D.** Buy more Microsoft-hosted parallel jobs and add the agents' public IP ranges to the SQL firewall.

**Answer: B.** Managed DevOps Pools is a managed service that supports custom images and access to resources in your company network. With standby agent mode **off** (the default), agents are provisioned on demand, so you pay for VM time only when jobs run (plus self-hosted parallel jobs). Microsoft-hosted agents **can't** use VPN or ExpressRoute and can't reach private-endpoint-only resources. Self-hosted VMs would work technically, but the platform team would have to patch and scale them, which is exactly what they want to avoid ([self-hosted Linux agent](https://learn.microsoft.com/en-us/azure/devops/pipelines/agents/linux-agent?view=azure-devops)). Sources: [MDP overview](https://learn.microsoft.com/en-us/azure/devops/managed-devops-pools/overview?view=azure-devops), [MDP scaling](https://learn.microsoft.com/en-us/azure/devops/managed-devops-pools/configure-scaling?view=azure-devops), [MDP pricing](https://learn.microsoft.com/en-us/azure/devops/managed-devops-pools/pricing?view=azure-devops), [Microsoft-hosted agents](https://learn.microsoft.com/en-us/azure/devops/pipelines/agents/hosted?view=azure-devops)
