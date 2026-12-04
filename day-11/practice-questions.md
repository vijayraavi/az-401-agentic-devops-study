# Day 11 Practice Questions (exam style)

### Q1
Your team deploys a Bicep file to resource group `rg-app-prod` from a pipeline. Two requirements: (1) when a resource is removed from the Bicep file, the next deployment must delete it from Azure; (2) nobody, including subscription Owners working in the portal, may delete the resources the template manages. Engineers must still be able to change settings (for example tags) during incidents. What should the pipeline run?

- **A.** `az deployment group create --mode Complete`, plus a `CanNotDelete` resource lock on the resource group.
- **B.** `az stack group create --action-on-unmanage deleteResources --deny-settings-mode denyDelete`.
- **C.** `az stack group create --action-on-unmanage detachAll --deny-settings-mode denyWriteAndDelete`.
- **D.** `az deployment group what-if`, followed by `az deployment group create` in incremental mode.

**Answer: B.** A deployment stack with `deleteResources` deletes managed resources that are no longer in the template, and `denyDelete` creates a deny assignment that blocks delete operations on the managed resources but still allows writes. `detachAll` would leave removed resources in Azure, and `denyWriteAndDelete` would also block the tag changes. Complete mode is being deprecated in favour of deployment stacks, and incremental mode never deletes resources. [Source](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deployment-stacks), [deployment modes](https://learn.microsoft.com/en-us/azure/azure-resource-manager/templates/deployment-modes)

### Q2
A pipeline updates an existing deployment stack. Before the approval gate, reviewers must see which resources the update would **create, modify, delete, or detach**, and whether anyone changed managed resources outside the stack. Which command should the preview stage run?

- **A.** `az deployment group what-if --resource-group rg-app-prod --template-file main.json`
- **B.** `az bicep lint --file main.bicep --diagnostics-format sarif`
- **C.** `az stack-whatif group create --stack-id <stack id> --template-file main.json --action-on-unmanage deleteResources --deny-settings-mode denyDelete --retention-interval PT3H`
- **D.** `az deployment group create --confirm-with-what-if --template-file main.json`

**Answer: C.** Deployment stack what-if evaluates the template **against the stack** with the same `actionOnUnmanage` and deny settings, so it can report **Delete** and **Detach** changes and detect **drift**. The result is saved as a resource for the retention interval you specify. Standard what-if (A, and the interactive D) previews a deployment, not stack unmanage behaviour, and D can't run unattended before an approval gate. The linter (B) checks code quality, not Azure state. [Source](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deployment-stacks-what-if), [what-if](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deploy-what-if)

### Q3
In Azure DevOps, project retention keeps YAML pipeline runs for 30 days. Compliance says every run that deploys to **production** must be kept for **one year**, while other runs keep the 30-day policy. The solution must be automated. What should you do?

- **A.** Set a 365-day run retention on the production pipeline only, in that pipeline's settings.
- **B.** In the production deployment stage, call the **Leases - Add** REST API (`_apis/build/retention/leases`) for the current run with `daysValid: 365`.
- **C.** Raise the project's "Days to keep runs" to 365.
- **D.** Add `retention: 365` to the production environment in the YAML file.

**Answer: B.** Retention leases keep specific runs beyond the project policy, and the docs suggest leases for runs that deploy to production. Per-pipeline retention rules aren't supported for YAML pipelines; retention is project-level only. Raising the project setting keeps **all** runs for a year. YAML has no retention setting per environment. [Source](https://learn.microsoft.com/en-us/azure/devops/pipelines/policies/retention?view=azure-devops), [Leases - Add](https://learn.microsoft.com/en-us/rest/api/azure/devops/build/leases/add?view=azure-devops-rest-7.1)

### Q4
A **public** GitHub repository keeps artifacts and logs for the default 90 days. One workflow uploads a large build artifact that only the next job needs. You want that artifact kept for **2 days**, while all other artifacts and logs keep 90 days. What should you do?

- **A.** Set the repository's artifact and log retention to 2 days.
- **B.** Set `retention-days: 2` on the `actions/upload-artifact` step in that workflow.
- **C.** Store the file with `actions/cache` instead; caches expire after 2 days.
- **D.** Make the repository private and set its retention to 2 days.

**Answer: B.** `retention-days` on `upload-artifact` sets a custom retention for that artifact, up to the repository limit. Changing the repository setting (A, D) affects every artifact, log and (since 1 Oct 2026) workflow run, check and commit status in the repo. Caches are evicted after **7 days** without access by default, and the cache isn't meant to pass build outputs between jobs. [Source](https://docs.github.com/en/actions/tutorials/store-and-share-data), [repo Actions settings](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/enabling-features-for-your-repository/managing-github-actions-settings-for-a-repository), [dependency caching](https://docs.github.com/en/actions/reference/workflows-and-actions/dependency-caching)

### Q5
An Azure Pipelines YAML pipeline runs tests with the Visual Studio Test task. A few tests fail intermittently and then pass on rerun, failing about 15% of runs. You need Azure DevOps to **identify these tests automatically** and stop them from **failing the pipeline**, while you keep their history for troubleshooting. What should you configure?

- **A.** Set `continueOnError: true` on the test task.
- **B.** Turn on flaky test management (**Project settings → Pipelines → Test management**) with system detection, and choose the option to exclude flaky tests from the test summary.
- **C.** Add `retryCountOnTaskFailure: 3` to the test task.
- **D.** Lower the pipeline pass-rate threshold on the Analytics tab to 85%.

**Answer: B.** Flaky test management detects tests that fail and then pass on a rerun within the same pipeline run (system detection). Its option to exclude flaky tests from the test summary means a flaky failure doesn't fail the pipeline; this works with the Visual Studio Test and Publish Test Results tasks. Flaky results stay available for troubleshooting. `continueOnError` hides **every** failure; retrying the task doesn't label anything as flaky; the Analytics tab reports pass rate but has no threshold that changes run results. [Source](https://learn.microsoft.com/en-us/azure/devops/pipelines/test/flaky-test-management?view=azure-devops), [pipeline reports](https://learn.microsoft.com/en-us/azure/devops/pipelines/reports/pipelinereport?view=azure-devops)
