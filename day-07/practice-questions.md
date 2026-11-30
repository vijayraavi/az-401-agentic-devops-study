# Day 7 Practice Questions (exam style)

### Q1
A YAML pipeline runs `npm test`, which writes `test-results/junit.xml`, and then runs `PublishTestResults@2` with default settings. When a unit test fails, the run is red but the **Tests** tab is empty, so developers can't see which test failed. What should you change?

- **A.** Set `failTaskOnFailedTests: true` on `PublishTestResults@2`.
- **B.** Add `condition: succeededOrFailed()` to the `PublishTestResults@2` step.
- **C.** Replace `PublishTestResults@2` with `PublishCodeCoverageResults@2`.
- **D.** Set `continueOnError: true` on the job.

**Answer: B.** A failed test step makes later steps skip by default, so the publish task never runs. Microsoft's JavaScript pipeline guidance runs `PublishTestResults@2` with `condition: succeededOrFailed()` so results publish even when tests fail. `failTaskOnFailedTests` only controls whether the publish task itself fails (default false). The coverage task doesn't publish test results, and `continueOnError` would hide the failure. Sources: [JavaScript pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/ecosystems/customize-javascript?view=azure-devops), [PublishTestResults@2](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/publish-test-results-v2?view=azure-pipelines)

### Q2
Your Azure Repos repository has an `azurepipelines-coverage.yml` file with a diff-coverage target of 80%, and the build-validation pipeline `az401-day7-tests` publishes coverage with `PublishCodeCoverageResults@2`. PRs get a coverage comment and status, but PRs below 80% can still be completed. What should you do?

- **A.** Raise the target in `azurepipelines-coverage.yml` to 100%.
- **B.** Switch to `PublishCodeCoverageResults@1`.
- **C.** Add a branch policy that requires the status check `az401-day7-tests/codecoverage`.
- **D.** Add `failIfCoverageEmpty: true` to the coverage task.

**Answer: C.** The diff-coverage status is advisory until a branch policy requires it. Code coverage status follows the naming convention `{name-of-your-pipeline}/codecoverage`. V1 is deprecated (the docs say its coverage policy can get stuck), and `failIfCoverageEmpty` only fails when no coverage is found. [Source](https://learn.microsoft.com/en-us/azure/devops/pipelines/test/codecoverage-for-pullrequests?view=azure-devops)

### Q3
A multistage YAML pipeline deploys to the `perf` environment with a deployment job before it runs an Azure Load Testing test. The team wants a manual approval and a business-hours restriction before that stage can start, and each approval must time out after 8 hours. Where do you configure this?

- **A.** In an `approvals:` block under the deployment job in `azure-pipelines.yml`.
- **B.** As **Approvals and checks** on the `perf` environment (an Approval check with an 8-hour timeout plus a Business hours check).
- **C.** In a classic release pipeline with pre-deployment conditions.
- **D.** As a build validation branch policy on `main`.

**Answer: B.** Checks and approvals are configured on the protected resource (the environment), not in YAML. The stage waits until all checks pass. If an approval isn't completed within its timeout, the stage is marked skipped. Classic release pipelines aren't needed, and build validation gates PRs, not stages. [Source](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops)

### Q4
You have a personal **GitHub Pro** account. A **private** repository's workflow has a job with `environment: loadtest` that runs a paid Azure Load Testing test. You add yourself as a required reviewer on `loadtest`, but the protection rule isn't available. What is the lowest-cost way to require approval before that job runs?

- **A.** Add a wait timer to the environment instead.
- **B.** Upgrade to GitHub Team.
- **C.** Make the repository public. Required reviewers then work, and the environment's secrets are released only after approval.
- **D.** Add a ruleset with a required status check named `load-test`.

**Answer: C.** On GitHub Free, Pro and Team, required reviewers (and wait timers) are only available for public repositories, so neither A nor B helps. A required status check gates merges, not deployment jobs. With approval required, a job can't access the environment's secrets until a reviewer approves it. [Source](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments)

### Q5
A GitHub Actions workflow authenticates to Azure with `azure/login@v3` using OIDC and runs `azure/load-testing@v1`. The workflow must fail if average response time exceeds 1 second or more than 5% of requests fail. The job fails with an authorization error when it creates the test run. Which **two** actions should you take? (Choose two.)

- **A.** Add `failureCriteria` with `avg(response_time_ms) > 1000` and `percentage(error) > 5` to the load test config YAML.
- **B.** Store a client secret in `AZURE_CREDENTIALS` and use it with `azure/login`.
- **C.** Assign the **Load Test Contributor** role on the Azure Load Testing resource to the federated identity's service principal.
- **D.** Add a `timeout-minutes: 1` to the job.
- **E.** Grant the identity **Owner** on the subscription.

**Answer: A and C.** Fail criteria in the test configuration make the test run FAILED, which fails the action and the workflow. Creating and running tests needs a data-plane role such as **Load Test Contributor**, granted least privilege on the resource. A client secret goes against the OIDC/no-secrets design, a job timeout doesn't measure response time, and Owner on the subscription is excessive. Sources: [fail criteria](https://learn.microsoft.com/en-us/azure/load-testing/how-to-define-test-criteria), [roles](https://learn.microsoft.com/en-us/azure/load-testing/how-to-assign-roles), [CI/CD](https://learn.microsoft.com/en-us/azure/load-testing/how-to-configure-load-test-cicd)
