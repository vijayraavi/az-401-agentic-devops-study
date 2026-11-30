# Day 7 (Mon 30 Nov 2026): Testing strategy and quality/release gates: unit, integration and load tests; test tasks, test results and code coverage with Copilot + MCP

**Domain 3: Design and implement build and release pipelines (35–40%)**
Study-guide bullets covered today, under *Design and implement a testing strategy for Azure DevOps pipelines and GitHub Actions* ([source](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/az-401)):
- Design quality and release gates
- Implement quality and release gates by using GitHub Copilot and MCP servers
- Design a comprehensive testing strategy, including local tests, unit tests, integration tests, and load tests
- Implement tests in a pipeline, including configuring test tasks, configuring test agents, and documenting test results, by using GitHub Copilot and MCP servers
- Implement code coverage analysis by using GitHub Copilot and MCP servers

Plus a preview of *Design and implement checks and approvals by using YAML-based environments* (same domain, same source). Day 9 goes deeper on multi-stage templates and checks. Today you use one environment as a **release gate** in front of a load test.

Time box: about 3.5 h (40 min concepts, 2.5 h labs, 20 min cheat sheet + questions).
Lab assets reused from Days 1–6: Azure DevOps project **`az401-lab`** (Azure Repos repo `az401-lab`, Day 4 branch policies on `main`) and the public GitHub repo **`vijayraavi/az401-lab-app`** with the `main-traceability` ruleset ([Day 1 lesson](../day-01/lesson.md), [Day 4 lesson](../day-04/lesson.md), [Day 6 lesson](../day-06/lesson.md)). Everything is pushed to a **`day7-tests` branch** in both repos. New today: a small Azure footprint for the load test (one resource group with a Storage static website and an Azure Load Testing resource), one Azure DevOps environment + service connection + pipeline + build-validation policy, and one GitHub environment + ruleset + Entra app. Expected Azure spend is **under ₹100** (see the cost notes). Cleanup removes exactly what today created. You run it yourself.

> **Note on the exam.** The study guide says most questions cover generally available features, with preview features possible if commonly used ([study guide](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/az-401)). Today's preview items: GitHub **custom deployment protection rules** ([deployments and environments](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments)), GitHub **Code Quality code coverage** on pull requests ([changelog, 26 May 2026](https://github.blog/changelog/2026-05-26-code-coverage-in-pull-requests-is-now-in-public-preview/)), and the `az load test-run` CLI group ([az load test-run](https://learn.microsoft.com/en-us/cli/azure/load/test-run?view=azure-cli-latest)). Classic release pipelines and their "release gates" aren't taught. In YAML the same job is done by **checks on environments and other protected resources** ([approvals and checks](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops)).

---

## 1. Concepts

### 1.1 Today's skills on one map

```mermaid
flowchart LR
    R["Testing strategy<br/>& quality gates"]:::root
    R --> S["STRATEGY<br/>local → unit → integration → load<br/>fast & many → slow & few"]:::strat
    R --> T["TEST TASKS & AGENTS<br/>PublishTestResults@2 · VSTest@3<br/>parallel slicing · test shards"]:::task
    R --> D["DOCUMENT RESULTS<br/>ADO Tests tab · flaky tests<br/>GitHub job summary · artifacts"]:::doc
    R --> C["CODE COVERAGE<br/>PublishCodeCoverageResults@2 · Cobertura<br/>diff coverage · tool thresholds"]:::cov
    R --> G["QUALITY & RELEASE GATES<br/>build validation · required status checks<br/>environment checks · required reviewers"]:::gate
    R --> L["LOAD TESTS<br/>Azure Load Testing · Locust/JMeter<br/>fail criteria · VUH cost"]:::load
    R --> A["COPILOT + MCP<br/>/tests · custom instructions · cloud agent<br/>ADO testplan tools · GitHub get_job_logs"]:::ai
    classDef root fill:#2d3436,stroke:#000,color:#fff,stroke-width:2px
    classDef strat fill:#0984E3,stroke:#064f8a,color:#fff,stroke-width:2px
    classDef task fill:#00B894,stroke:#006b56,color:#fff,stroke-width:2px
    classDef doc fill:#e17055,stroke:#8a3a22,color:#fff,stroke-width:2px
    classDef cov fill:#6C5CE7,stroke:#3b2f99,color:#fff,stroke-width:2px
    classDef gate fill:#d63031,stroke:#7a1414,color:#fff,stroke-width:2px
    classDef load fill:#fdcb6e,stroke:#b07d0a,color:#2d3436,stroke-width:2px
    classDef ai fill:#e84393,stroke:#8a1f55,color:#fff,stroke-width:2px
```

### 1.2 A comprehensive testing strategy: which test, where, gated how

The study guide names four layers: **local, unit, integration and load** ([study guide](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/az-401)). Design them so the fast, cheap tests run first and most often, and the slow, costly ones run later and behind a gate.

| Layer | What it proves | Where it runs | Typical gate |
|---|---|---|---|
| **Local** | Code builds and the fast tests pass before you push | Developer machine, Git hooks (Day 5) | Pre-commit / pre-push hook ([Day 5 lesson](../day-05/lesson.md)) |
| **Unit** | One function or class in isolation, no I/O, milliseconds each | Every CI run and every PR | Build validation (Azure Repos) / required status check (GitHub) |
| **Integration** | Real components talk to each other (HTTP, DB, queue) | CI after the unit tests, often in the same job | Same PR gate, sometimes a separate stage |
| **Load** | Response time and error rate under concurrent users | After deployment to a test environment, never on every PR | **Release gate**: environment approval plus **load-test fail criteria** |

- Azure Pipelines speeds up large suites by **slicing tests across agents**: `strategy: parallel: N` gives each job `System.JobPositionInPhase` and `System.TotalJobsInPhase` (up to 99 agents), and you split the suite with them ([parallel testing, any runner](https://learn.microsoft.com/en-us/azure/devops/pipelines/test/parallel-testing-any-test-runner?view=azure-devops)). `VSTest@3` can slice .NET tests for you ([parallel VSTest](https://learn.microsoft.com/en-us/azure/devops/pipelines/test/parallel-testing-vstest?view=azure-devops)). The Node.js test runner has a built-in `--test-shard=index/total` ([Node test runner](https://nodejs.org/api/test.html)).
- **Test agents** are the agents/runners that execute tests. Each agent runs one job at a time, so parallel testing needs enough agents **and** parallel jobs ([parallel testing](https://learn.microsoft.com/en-us/azure/devops/pipelines/test/parallel-testing-any-test-runner?view=azure-devops)). Microsoft-hosted agents are fine for unit and integration tests. A load test runs on **Azure Load Testing engines**, not on your agent ([Azure Load Testing CI/CD](https://learn.microsoft.com/en-us/azure/load-testing/how-to-configure-load-test-cicd)).
- **Test Impact Analysis** runs only the tests affected by a commit. It's **managed code with `VSTest` only** and falls back to all tests when it can't reason about a change ([TIA](https://learn.microsoft.com/en-us/azure/devops/pipelines/test/test-impact-analysis?view=azure-devops)).
- **Flaky test management** (Azure DevOps Services): **Project settings → Test management**. System detection reruns failed tests (tightly coupled with `VSTest`). You choose whether flaky failures fail the build or are only used for troubleshooting (the default) ([flaky tests](https://learn.microsoft.com/en-us/azure/devops/pipelines/test/flaky-test-management?view=azure-devops)). Monitoring flaky tests over time is Day 11.

```mermaid
flowchart LR
    DEV["💻 Local<br/>git hook · npm test"]:::local --> PR["🔀 Pull request"]:::pr
    PR --> UT["🧪 Unit + integration<br/>JUnit + Cobertura"]:::test
    UT --> G1{"PR GATE<br/>build validation /<br/>required status check<br/>+ coverage threshold"}:::gate
    G1 -->|pass| MERGE["✅ Merge / CI on branch"]:::ok
    G1 -->|fail| FIX["🤖 Copilot /tests ·<br/>Agent Merge 'Watch and fix'"]:::ai
    FIX --> PR
    MERGE --> G2{"RELEASE GATE<br/>environment approval /<br/>required reviewer"}:::gate
    G2 -->|approved| LT["📈 Azure Load Testing<br/>fail criteria"]:::load
    LT -->|PASSED| PROD["🚀 Promote / deploy"]:::ok
    LT -->|FAILED| STOP["⛔ Stage fails"]:::bad
    classDef local fill:#636e72,stroke:#2d3436,color:#fff
    classDef pr fill:#0984E3,stroke:#064f8a,color:#fff
    classDef test fill:#00B894,stroke:#006b56,color:#fff
    classDef gate fill:#d63031,stroke:#7a1414,color:#fff
    classDef ok fill:#27ae60,stroke:#145a32,color:#fff
    classDef ai fill:#e84393,stroke:#8a1f55,color:#fff
    classDef load fill:#fdcb6e,stroke:#b07d0a,color:#2d3436
    classDef bad fill:#2d3436,stroke:#000,color:#fff
```

### 1.3 Implementing tests in a pipeline: test tasks and documenting results

**Azure Pipelines**
- **`PublishTestResults@2`** publishes results to the run's **Tests** tab. Formats: `JUnit` (default), `NUnit`, `VSTest` (= TRX, also from Microsoft.Testing.Platform), `XUnit`, `CTest`. Key inputs: `testResultsFiles` (default `**/TEST-*.xml`), `searchFolder`, `mergeTestResults`, `testRunTitle`, `failTaskOnFailedTests`, `failTaskOnMissingResultsFile`, `failTaskOnFailureToPublishResults` (all default `false`) ([PublishTestResults@2](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/publish-test-results-v2?view=azure-pipelines)).
- Give it `condition: succeededOrFailed()` so results are published **even when the test step failed**. That's exactly when you need them ([JavaScript: publish test results](https://learn.microsoft.com/en-us/azure/devops/pipelines/ecosystems/customize-javascript?view=azure-devops)).
- Without a publish step, Azure DevOps can only **infer** results from logs for Mocha, Jest, Jasmine and Python unittest. That's a limited experience, so publish a fully formed report ([review test results](https://learn.microsoft.com/en-us/azure/devops/pipelines/test/review-continuous-test-results-after-build?view=azure-devops)).
- `VSTest@3`, `DotNetCoreCLI@2`, Maven and Gradle tasks can publish results and coverage themselves, so no separate publish task is needed with them ([PublishCodeCoverageResults@2](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/publish-code-coverage-results-v2?view=azure-pipelines)).
- `##vso[task.uploadsummary]<file.md>` attaches your own Markdown (for example a test/coverage table) to the run summary, on the **Extensions** tab ([logging commands](https://learn.microsoft.com/en-us/azure/devops/pipelines/scripts/logging-commands?view=azure-devops)).

**GitHub Actions**
- Actions **doesn't parse test results natively**. You document them with a **job summary** (Markdown appended to `$GITHUB_STEP_SUMMARY`, grouped per job on the run summary page), with **annotations** (`::error file=…,line=…::`), and by uploading the XML as an **artifact** ([workflow commands: job summaries](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-commands)).
- Marketplace reporters turn JUnit into a check run. For example `dorny/test-reporter@v3` needs `checks: write` ([dorny/test-reporter](https://github.com/dorny/test-reporter)). Treat third-party actions like any dependency (pin, review).
- .NET's Microsoft.Testing.Platform can emit GitHub annotations and a job summary with `--report-gh`, or Azure DevOps annotations with `--report-azdo` ([.NET blog, Aug 2026](https://devblogs.microsoft.com/dotnet/microsoft-testing-platform-reporting/)).

### 1.4 Code coverage analysis

| | Azure Pipelines | GitHub |
|---|---|---|
| Publish | **`PublishCodeCoverageResults@2`** (`summaryFileLocation`, `pathToSources`, `failIfCoverageEmpty`). **v1 will be deprecated**, so use v2 ([v2](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/publish-code-coverage-results-v2?view=azure-pipelines), [v1](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/publish-code-coverage-results-v1?view=azure-pipelines)) | Upload the report as an artifact and summarise it. **Code Quality code coverage** (`actions/upload-code-coverage@v1`, `code-quality: write`) is **public preview for GitHub Team / Enterprise Cloud only** ([set up code coverage](https://docs.github.com/en/code-security/how-tos/maintain-quality-code/set-up-code-coverage)) |
| Formats | Cobertura, JaCoCo, Clover, gcov, pcov, `.coverage`/`.cjson`/`.covx` ([review coverage](https://learn.microsoft.com/en-us/azure/devops/pipelines/test/review-code-coverage-results?view=azure-devops)) | Code Quality accepts **Cobertura XML** only and reports **line** coverage only ([coverage reference](https://docs.github.com/en/code-security/reference/code-quality/code-coverage), [changelog 23 Nov 2026](https://github.blog/changelog/2026-11-23-code-coverage-uploads-now-flag-invalid-report-formats/)) |
| Where you see it | **Code Coverage** tab (folder → file → source drill-down) plus an HTML report artifact | PR coverage summary from `github-code-quality[bot]` (Team/GHEC). On Pro: your own job summary |
| PR gate | **Diff coverage** via `azurepipelines-coverage.yml` at the repo root (default target **70 %** of changed lines). The status is **advisory** until you add a **status policy** on `{pipeline-name}/codecoverage`. **Azure Repos only** ([coverage for PRs](https://learn.microsoft.com/en-us/azure/devops/pipelines/test/codecoverage-for-pullrequests?view=azure-devops)) | Make the job fail below a threshold (for example `c8 --check-coverage`) and make that job a **required status check**. Team/GHEC can use the *Restrict code coverage* rule ([set up code coverage](https://docs.github.com/en/code-security/how-tos/maintain-quality-code/set-up-code-coverage)) |

Gotchas worth a question each:
- In a **multi-stage YAML** pipeline, code coverage results are only available **after the entire pipeline completes**. Split the build into its own pipeline if you need coverage before production ([review coverage](https://learn.microsoft.com/en-us/azure/devops/pipelines/test/review-code-coverage-results?view=azure-devops)).
- Merging coverage from several test runs works only for **.NET / .NET Core** ([review coverage](https://learn.microsoft.com/en-us/azure/devops/pipelines/test/review-code-coverage-results?view=azure-devops)).
- `PublishCodeCoverageResults@2` docs ask for the **Use .NET Core** task (`UseDotNet@2`) before it, and the task runs only in build (YAML) pipelines, not classic release pipelines ([v2 task](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/publish-code-coverage-results-v2?view=azure-pipelines)).
- For JavaScript, the task expects **Cobertura or JaCoCo** output (for example Istanbul `--reporter=cobertura`) ([JavaScript coverage](https://learn.microsoft.com/en-us/azure/devops/pipelines/ecosystems/customize-javascript?view=azure-devops)). Today's labs use **c8** (Istanbul reporters on V8 coverage) with `--check-coverage --lines --branches` thresholds ([c8](https://github.com/bcoe/c8)).

### 1.5 Designing quality and release gates

**Quality gates** stop bad code from merging. **Release gates** stop a good build from reaching an environment until conditions hold.

| Gate | Azure DevOps (YAML) | GitHub |
|---|---|---|
| PR must build and test | **Build validation** branch policy: Required/Optional, Automatic/Manual trigger, **build expiration**, **path filter**. In Azure Repos, PR triggers *are* build validation. YAML `pr:` doesn't apply ([branch policies](https://learn.microsoft.com/en-us/azure/devops/repos/git/branch-policies?view=azure-devops), [Azure Repos triggers](https://learn.microsoft.com/en-us/azure/devops/pipelines/repos/azure-repos-git?view=azure-devops)) | **Ruleset → Require status checks to pass**. *Strict* = branch must be up to date. You can pin the check to a specific GitHub App source ([available rules](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets)) |
| External tool must report | **Status check** policy (for example `codecoverage`) ([branch policies](https://learn.microsoft.com/en-us/azure/devops/repos/git/branch-policies?view=azure-devops)) | Commit status / check run + required status check. Also *Require code scanning results*, *Require code quality results*, *Require deployments to succeed* ([available rules](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets)) |
| Human sign-off before deploy | **Approvals** check on an environment (group = any one member; timeout → stage skipped; *deferred approval*) ([approvals and checks](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops)) | **Required reviewers** on an environment (up to 6 users/teams, **one** approval suffices, optional *prevent self-review*) ([deployments and environments](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments)) |
| Automated health/time gate | **Invoke Azure Function**, **Invoke REST API**, **Query Azure Monitor alerts**, **Business hours** ([approvals and checks](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops)) | **Wait timer** (1–43,200 min) and **custom deployment protection rules** from GitHub Apps (public preview, max 6 enabled per environment) ([deployments and environments](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments)) |
| Only approved sources may deploy | **Branch control**, **Required template**, **Evaluate artifact** (container images) ([approvals and checks](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops)) | **Deployment branches and tags** (protected branches only / selected patterns) ([deployments and environments](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments)) |
| One deployment at a time | **Exclusive lock** + `lockBehavior: sequential \| runLatest` ([approvals and checks](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops)) | `concurrency:` groups ([workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax)) |
| Performance gate | Load-test **fail criteria** fail the stage ([define test criteria](https://learn.microsoft.com/en-us/azure/load-testing/how-to-define-test-criteria)) | Same, via `azure/load-testing@v1` ([Azure/load-testing](https://github.com/Azure/load-testing)) |

Key rules for Azure DevOps checks ([approvals and checks](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops)):
- Checks are **not in YAML**. Resource owners set them in the web UI, so a YAML author can't remove them. They can sit on environments, service connections, repositories, variable groups, secure files and agent pools.
- **Evaluation order:** static checks (Branch control, Required template, Evaluate artifact) → pre-check approvals → dynamic checks (Approval, Invoke Azure Function, Invoke REST API, Business hours, Query Azure Monitor alerts) → post-check approvals → exclusive lock. All checks on all resources a stage uses must pass before the stage starts.
- Admins of the resource can **bypass** approval, business hours, Azure Function and REST API checks (hotfixes), and the bypass is recorded.

GitHub plan facts you need for Vijay's account (Pro, personal) ([deployments and environments](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments), [reviewing deployments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/review-deployments)):
- On Free/Pro/Team, **required reviewers, wait timers, admin-bypass control and custom protection rules work only on public repositories**. `az401-lab-app` is public, so they work today.
- Environment secrets and deployment branch policies also work in private repos on Pro.
- A workflow that references a non-existent environment **creates it with no protection rules**. Only repository admins can configure it ([managing environments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)). So create and protect the environment **before** the first run.

```mermaid
flowchart TB
    subgraph ADO["Azure DevOps stage start"]
        direction LR
        A1["Static checks<br/>Branch control · Required template<br/>Evaluate artifact"]:::s --> A2["Pre-check<br/>approvals"]:::a --> A3["Dynamic checks<br/>Approval · Azure Function · REST API<br/>Business hours · Azure Monitor alerts"]:::d --> A4["Post-check<br/>approvals"]:::a --> A5["Exclusive<br/>lock"]:::l
    end
    subgraph GH["GitHub job referencing an environment"]
        direction LR
        G1["Deployment branches<br/>& tags"]:::s --> G2["Required reviewers<br/>(≤6, one approves)"]:::a --> G3["Wait timer<br/>1–43,200 min"]:::d --> G4["Custom protection rules<br/>(GitHub Apps, preview)"]:::l --> G5["Environment secrets<br/>released to the job"]:::sec
    end
    classDef s fill:#0984E3,stroke:#064f8a,color:#fff
    classDef a fill:#d63031,stroke:#7a1414,color:#fff
    classDef d fill:#e17055,stroke:#8a3a22,color:#fff
    classDef l fill:#6C5CE7,stroke:#3b2f99,color:#fff
    classDef sec fill:#00B894,stroke:#006b56,color:#fff
    style ADO fill:#eaf2fb,stroke:#0984E3
    style GH fill:#f3f0ff,stroke:#6C5CE7
```

### 1.6 Load tests with Azure Load Testing

- **What it is:** a managed service that generates high-scale load against any endpoint, now sold under the **Azure App Testing** pricing page ([pricing](https://azure.microsoft.com/en-us/pricing/details/app-testing/)). Test types: **URL-based**, **JMeter (`JMX`)** and **Locust** ([test config YAML](https://learn.microsoft.com/en-us/azure/load-testing/reference-test-config-yaml)).
- **Test configuration YAML** (`version: v0.1`, `testId`, `testType`, `testPlan`, `engineInstances`, `failureCriteria`, `autoStop`, `properties.userPropertyFile` = Locust `.conf`/`.ini`/`.toml` or JMeter properties, `env`, `secrets` from Key Vault, `appComponents`) is what CI/CD runs ([test config YAML](https://learn.microsoft.com/en-us/azure/load-testing/reference-test-config-yaml)).
- **Fail criteria** = the performance gate: `avg|min|max|pNN(response_time_ms)`, `latency`, `percentage(error) > N`, `avg(requests_per_sec)`, `count(requests)`, globally or per request. Up to 50 per test. If any criterion is true, the run fails ([define test criteria](https://learn.microsoft.com/en-us/azure/load-testing/how-to-define-test-criteria)). **Auto-stop** ends a run early when the error % exceeds a threshold ([test config YAML](https://learn.microsoft.com/en-us/azure/load-testing/reference-test-config-yaml)).
- **CI/CD:** GitHub uses **`azure/load-testing@v1`** after `azure/login` (results are written to `loadTest/`). Azure Pipelines uses the **`AzureLoadTest@1`** task from the free **Azure Load Testing Marketplace extension** (succeeds only if the run completes and all criteria pass), or plain **Azure CLI** (`az load test create`, `az load test-run create`) ([CI/CD](https://learn.microsoft.com/en-us/azure/load-testing/how-to-configure-load-test-cicd), [AzureLoadTest@1](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/azure-load-test-v1?view=azure-pipelines), [Azure/load-testing](https://github.com/Azure/load-testing)).
- **Identity:** the pipeline identity needs **Load Test Contributor** on the resource ([CI/CD](https://learn.microsoft.com/en-us/azure/load-testing/how-to-configure-load-test-cicd), [roles](https://learn.microsoft.com/en-us/azure/load-testing/how-to-assign-roles)). The docs still show secret-based service principals. Use **OIDC** with `azure/login` instead ([Azure login with OIDC](https://learn.microsoft.com/en-us/azure/developer/github/connect-from-azure-openid-connect)). In Azure Pipelines, use a **workload identity federation** service connection ([ARM service connection](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/connect-to-azure?view=azure-devops)). Marketplace tasks support WIF only if the publisher implemented it. `AzureCLI@2` is listed as supported ([WIF task support](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/troubleshoot-workload-identity?view=azure-devops)), so today's Azure DevOps lab runs the test with `AzureCLI@2` + `az load`.
- **Cost model:** pay per **virtual user hour (VUH)** = VUs × minutes ÷ 60. List price is $0.15/VUH for the first 10,000 and $0.06 after that (Central India retail ≈ ₹14.28/VUH from the [Azure Retail Prices API](https://prices.azure.com/api/retail/prices?currencyCode='INR'&$filter=serviceName%20eq%20'Azure%20App%20Testing'%20and%20armRegionName%20eq%20'centralindia'), checked 30 Nov 2026). **Since 1 Mar 2026 each run is billed at least 10 VUs per engine for max(duration, 10 min)**, so a tiny run costs about 1.67 VUH ≈ ₹24 ([pricing FAQ](https://azure.microsoft.com/en-us/pricing/details/app-testing/), [Minimum usage blog](https://techcommunity.microsoft.com/blog/appsonazureblog/minimum-usage-in-azure-app-testing/4490658)). The old $10 monthly resource fee was removed on 1 Mar 2025 ([Microsoft Community Hub](https://techcommunity.microsoft.com/blog/appsonazureblog/azure-load-testing-celebrates-two-years-with-two-exciting-announcements/4389751)).

### 1.7 Copilot and MCP for tests, coverage and gates (checked 30 Nov 2026)

**GitHub Copilot**
- **IDE:** `/tests` generates unit tests for the selection. `/fixTestFailure` (VS Code) finds and fixes a failing test ([Copilot Chat cheat sheet](https://docs.github.com/en/copilot/reference/cheat-sheet)). Copilot can write unit **and** integration tests, but they may not cover every scenario, so review them ([writing tests with Copilot](https://docs.github.com/en/copilot/tutorials/write-tests)).
- **Custom instructions** steer every test Copilot writes: repo-wide `.github/copilot-instructions.md`, path-specific `.github/instructions/NAME.instructions.md` with `applyTo:` globs (and optional `excludeAgent: "code-review" | "cloud-agent"`), or `AGENTS.md` (nearest file wins) ([repository instructions](https://docs.github.com/en/copilot/how-tos/configure-custom-instructions/add-repository-instructions)).
- **Copilot cloud agent / Copilot in the cloud:** plans changes, edits files and runs tests and linters in a cloud environment, then opens a PR ([Copilot on GitHub.com](https://docs.github.com/en/copilot/concepts/agents/cloud-agent/about-cloud-agent)). Since **28 Oct 2026** paid plans get the new *Copilot in the cloud* experience (same source). `.github/workflows/copilot-setup-steps.yml` (single job `copilot-setup-steps`, must be on the default branch) pre-installs your test tools ([agent environment](https://docs.github.com/en/copilot/how-tos/use-copilot-agents/cloud-agent/customize-the-agent-environment)).
- **Gate safety:** by default **Actions workflows don't run automatically on Copilot's pushes**. You click **Approve and run workflows**. Admins can turn off *Require approval for workflow runs*, at the risk of unreviewed code reaching secrets ([cloud agent settings](https://docs.github.com/en/copilot/how-tos/use-copilot-agents/cloud-agent/configuring-agent-settings)).
- **Agent Merge** (*Watch and fix* in the PR merge box) lets Copilot fix **failed Actions workflows** and/or merge conflicts. It doesn't replace review or merge requirements, and it doesn't enable auto-merge ([Agent Merge](https://docs.github.com/en/copilot/how-tos/copilot-on-github/use-copilot-agents/get-pull-requests-ready-to-merge)).

**MCP servers**
- **Azure DevOps MCP Server** `testplan` toolset: read-only `testplan` (`list_plans`, `list_suites`, `list_cases`), **`testplan_show_test_results_from_build_id`**, `testplan_test_run` (`get_results` with outcome filters). Write tools create test plans, suites, cases and manual runs, and update outcomes. Use the `X-MCP-Readonly` header to block writes ([remote MCP Server](https://learn.microsoft.com/en-us/azure/devops/mcp-server/remote-mcp-server?view=azure-devops), [azure-devops-mcp](https://github.com/microsoft/azure-devops-mcp)). `pipelines_build_log` reads logs of a failed run (same sources). There are **no branch-policy write tools**, so gates are configured in the portal or CLI ([branch policies](https://learn.microsoft.com/en-us/azure/devops/repos/git/branch-policies?view=azure-devops)).
- **GitHub MCP server:** `get_job_logs` with **`failed_only: true`** fetches the logs of every failed job in a run, and `actions_get` / `actions_list` / `actions_run_trigger` inspect and re-run workflows ([github-mcp-server](https://github.com/github/github-mcp-server)). For Copilot cloud agent the **GitHub and Playwright MCP servers are on by default**. Allowlist read-only tools for others ([MCP for cloud agent](https://docs.github.com/en/copilot/how-tos/use-copilot-agents/cloud-agent/extend-cloud-agent-with-mcp)).
- The pattern the exam wants: **Copilot generates or fixes tests → CI publishes results and coverage → gates evaluate → MCP lets an agent read the results and logs to explain failures**. Humans still approve the release gate.

### 1.8 What changed recently (teach current features only)

- `PublishCodeCoverageResults@1` → **@2** (v1 "will be deprecated") ([v1](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/publish-code-coverage-results-v1?view=azure-pipelines)). `PublishTestResults@2` `VSTest` format also covers TRX from Microsoft.Testing.Platform ([PublishTestResults@2](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/publish-test-results-v2?view=azure-pipelines)).
- **WIF service connections** now use the **Microsoft Entra issuer** by default. The Azure DevOps issuer retires on **1 Jul 2027** ([ARM service connection](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/connect-to-azure?view=azure-devops)).
- **GitHub Code Quality code coverage** (public preview since 26 May 2026; invalid formats now fail the upload, 23 Nov 2026), Team/GHEC only ([changelog](https://github.blog/changelog/2026-05-26-code-coverage-in-pull-requests-is-now-in-public-preview/), [changelog](https://github.blog/changelog/2026-11-23-code-coverage-uploads-now-flag-invalid-report-formats/)).
- **Copilot in the cloud** experience and **Agent Merge** (from 28 Oct 2026 for paid plans) ([Copilot on GitHub.com](https://docs.github.com/en/copilot/concepts/agents/cloud-agent/about-cloud-agent)).
- **Azure Load Testing:** minimum VUH per run from 1 Mar 2026, no monthly fee since 1 Mar 2025 ([pricing](https://azure.microsoft.com/en-us/pricing/details/app-testing/)).
- **Current action majors (30 Nov 2026):** `actions/checkout@v7`, `actions/setup-node@v7`, `actions/upload-artifact@v7`, `azure/login@v3`, `azure/load-testing@v1` (v1.2.x) (GitHub release pages: [checkout](https://github.com/actions/checkout/releases), [setup-node](https://github.com/actions/setup-node/releases), [upload-artifact](https://github.com/actions/upload-artifact/releases), [azure/login](https://github.com/Azure/login/releases), [azure/load-testing](https://github.com/Azure/load-testing/releases)).

---
## 2. Hands-on labs (about 2.5 h, under ₹100)

Five labs. **A** builds a tiny Node.js API locally with **unit + integration tests**, JUnit and Cobertura output, and a **coverage gate that fails on purpose**. Then **Copilot `/tests`** closes the gap (₹0). **B** creates the Azure footprint for load testing: a Storage **static website** as the target and an **Azure Load Testing** resource with a Locust test and fail criteria (about ₹25 for one run). **C** Azure DevOps: a YAML pipeline with **`PublishTestResults@2`**, **`PublishCodeCoverageResults@2`** and a Markdown summary. A **build-validation** policy and **diff-coverage** settings gate PRs. An **environment with an approval check** guards a load-test stage that runs through a **workload identity federation** service connection (about ₹25). **D** GitHub: an Actions workflow with a **job summary**, a **required status check** in a new ruleset, an **environment with a required reviewer**, and **OIDC** `azure/login` + **`azure/load-testing@v1`** (about ₹25). **E** (optional) Copilot cloud agent, Agent Merge and MCP prompts to analyse results.

### Prerequisites

#### Accounts and licences

| Account / plan | What you need | Used in |
|---|---|---|
| **Azure subscription** | Your MCT subscription (₹8,000/month cap) with **Owner** (needed for role assignments and the automatic WIF service connection) ([ARM service connection](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/connect-to-azure?view=azure-devops)). Microsoft Entra permission to create app registrations | Labs B–D |
| **Azure DevOps** | Entra-backed org from Day 1, **Basic** access, project `az401-lab` with Azure Repos repo `az401-lab`, Microsoft-hosted parallel job (granted on Day 6) ([parallel jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/licensing/concurrent-jobs?view=azure-devops)) | Lab C |
| **GitHub** | `vijayraavi`, **Pro**. `vijayraavi/az401-lab-app` is **public**, so required reviewers work on Pro ([deployments and environments](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments)) and standard runners are free in public repos ([Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions)) | Lab D |
| **GitHub Copilot** | **Copilot Pro** with VS Code agent mode (Lab A `/tests`). Cloud agent / Agent Merge use your monthly allowance (Lab E, optional) ([Copilot on GitHub.com](https://docs.github.com/en/copilot/concepts/agents/cloud-agent/about-cloud-agent)) | Labs A, E |
| **GitHub Code Quality** | **Not available** on a personal Pro account (Team/GHEC only) ([set up code coverage](https://docs.github.com/en/code-security/how-tos/maintain-quality-code/set-up-code-coverage)). The lab uses a c8 threshold + required status check instead | Lab D |

#### Tools and minimum versions

| Tool | Minimum | Check |
|---|---|---|
| **Node.js** | **24.x LTS** (npm 11). Built-in `node:test` with `junit` reporter, glob patterns and `--test-shard` ([Node test runner](https://nodejs.org/api/test.html)). `c8@12` needs Node ≥ 20.19 ([c8](https://github.com/bcoe/c8)) | `node --version` |
| **Git** | 2.30+ with Git Credential Manager (Day 1) | `git --version` |
| **Azure CLI** | **2.66.0+** (the `load` extension needs it, and it installs on first use) ([az load](https://learn.microsoft.com/en-us/cli/azure/load?view=azure-cli-latest)) plus the **`azure-devops`** extension | `az version` |
| **GitHub CLI** | Current 2.x (`gh api`, `gh secret set --env`, `gh variable set --env`) | `gh --version` |
| **PowerShell** | 7.x (`pwsh`) on Windows | `$PSVersionTable.PSVersion` |
| **Ubuntu** | bash, `curl`, `jq` | `jq --version` |
| **VS Code** | Current, with GitHub Copilot Chat (agent mode) and `code` on PATH | `code --version` |

#### Permissions and roles

| Where | Role | Needed for |
|---|---|---|
| Azure subscription | **Owner** (or Contributor + User Access Administrator) | Create RG and resources, assign *Load Test Contributor* and *Storage Blob Data Contributor* ([Load Testing roles](https://learn.microsoft.com/en-us/azure/load-testing/how-to-assign-roles)) |
| Azure Load Testing resource | You: inherited Owner. Pipeline identities (ADO service connection SP, GitHub Entra app): **Load Test Contributor** at **resource scope** ([CI/CD](https://learn.microsoft.com/en-us/azure/load-testing/how-to-configure-load-test-cicd)) | Labs B–D |
| ADO project `az401-lab` | **Project Administrator**: build-validation policies require it ([Azure Repos triggers](https://learn.microsoft.com/en-us/azure/devops/pipelines/repos/azure-repos-git?view=azure-devops)). Also service connection and environment creation (you become their admin) | Lab C |
| GitHub `az401-lab-app` | **Admin** (owner): environments, rulesets, environment secrets ([managing environments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)) | Lab D |
| `GITHUB_TOKEN` | `contents: read`. Load-test job adds `id-token: write` for OIDC ([Azure login with OIDC](https://learn.microsoft.com/en-us/azure/developer/github/connect-from-azure-openid-connect)) | Lab D |

#### Sign-in and environment

- `az login` (the tenant of your MCT subscription), then `az account set --subscription <id>`. Then `az devops configure --defaults organization=https://dev.azure.com/<org> project=az401-lab` ([az devops](https://learn.microsoft.com/en-us/cli/azure/devops?view=azure-cli-latest)).
- Azure DevOps REST calls use a short-lived **Entra token** (`az account get-access-token --resource 499b84ac-1321-427f-aa17-267ca6975798`), not a PAT ([Entra OAuth](https://learn.microsoft.com/en-us/azure/devops/integrate/get-started/authentication/entra-oauth?view=azure-devops)).
- `gh auth login` + `gh auth setup-git` (Day 1). No GitHub PAT is created today.

| Variable (PowerShell / bash) | Set in | Meaning |
|---|---|---|
| `$org` / `ORG` | Verify block | Azure DevOps org name (replace `<org>`). |
| `$proj` / `PROJ` | Verify block | `az401-lab`. |
| `$me` / `ME`, `$ghRepo` / `GH_REPO` | Verify block | `vijayraavi`, `vijayraavi/az401-lab-app`. |
| `$branch` / `BRANCH` | Verify block | `day7-tests` (both repos). |
| `$work` / `WORK` | Verify block | `~/az401-day7` (all local files). |
| `$sub` / `SUB`, `$tenant` / `TENANT` | Verify block | Subscription ID and tenant ID from `az account show`. |
| `$rg` / `RG`, `$loc` / `LOC` | Verify block | `rg-az401-day7`, `centralindia`. |
| `$alt` / `ALT`, `$testId` / `TEST_ID` | Verify block | Load Testing resource `alt-az401-day7`, test `az401-day7-static`. |
| `$sa` / `SA` | Lab B step 1 | Globally unique storage account name (`staz401d7` + digits). **Write it down.** |
| `$pipe` / `PIPE`, `$adoEnv` / `ADO_ENV`, `$sc` / `SC` | Verify block | Pipeline `az401-day7-tests`, environment `az401-day7-perf`, service connection `sc-az401-day7`. |
| `$ghEnv` / `GH_ENV`, `$ghApp` / `GH_APP` | Verify block | GitHub environment `loadtest`, Entra app `app-az401-day7-gh`. |
| `$adoTok` / `ADO_TOK` | Lab C (refresh as needed) | Entra access token for Azure DevOps REST (about 1 h, never saved). |

#### Earlier lab outputs this day depends on

| From | Used today |
|---|---|
| Day 1: project **`az401-lab`** + repo **`az401-lab`**, Git Credential Manager | Lab C |
| Day 1: **`vijayraavi/az401-lab-app`**, `gh auth login`, `gh auth setup-git` | Lab D |
| Day 4: branch policies on ADO `main`, ruleset `main-traceability` (PR + `require-ab-link`) on GitHub `main` | Why everything goes to `day7-tests`, and why today's PRs aren't merged |
| Day 3: MCP configuration for Azure DevOps and GitHub in VS Code | Lab E |
| Day 6: hosted parallel job working in `az401-lab` | Lab C |

#### Verify prerequisites

Replace `<org>` first. If you have several subscriptions, run `az account set --subscription <id>` before this block.

**PowerShell**
```powershell
# Lab-wide variables. Replace <org> with your Entra-backed Azure DevOps org name.
$org = "<org>"; $proj = "az401-lab"; $me = "vijayraavi"; $ghRepo = "$me/az401-lab-app"; $branch = "day7-tests"; $work = "$HOME/az401-day7"
$rg = "rg-az401-day7"; $loc = "centralindia"; $alt = "alt-az401-day7"; $testId = "az401-day7-static"
$pipe = "az401-day7-tests"; $adoEnv = "az401-day7-perf"; $sc = "sc-az401-day7"; $ghEnv = "loadtest"; $ghApp = "app-az401-day7-gh"
# Subscription and tenant of the signed-in Azure CLI session (check that this is the MCT subscription).
$sub = az account show --query id -o tsv; $tenant = az account show --query tenantId -o tsv
az account show --query "{name:name, id:id, user:user.name}" -o table
# Tool versions: Node 24, Git, Azure CLI 2.66+ with extensions, GitHub CLI, PowerShell 7.
node --version; git --version; az version --query '{cli:"azure-cli", ext:extensions}' -o json; gh --version; $PSVersionTable.PSVersion
# Default org/project for az devops/pipelines/repos, then confirm the Day 1 repo exists.
az devops configure --defaults organization="https://dev.azure.com/$org" project=$proj
az repos show --repository az401-lab --query "{name:name, defaultBranch:defaultBranch}" -o table
# Today's resource group must NOT exist yet (expect "false").
az group exists --name $rg
# gh is signed in, and the lab repo is public.
gh auth status
gh repo view $ghRepo --json visibility,defaultBranchRef
```

**Ubuntu (bash)**
```bash
# Lab-wide variables. Replace <org> with your Entra-backed Azure DevOps org name.
ORG="<org>"; PROJ=az401-lab; ME=vijayraavi; GH_REPO="$ME/az401-lab-app"; BRANCH=day7-tests; WORK="$HOME/az401-day7"
RG=rg-az401-day7; LOC=centralindia; ALT=alt-az401-day7; TEST_ID=az401-day7-static
PIPE=az401-day7-tests; ADO_ENV=az401-day7-perf; SC=sc-az401-day7; GH_ENV=loadtest; GH_APP=app-az401-day7-gh
# Subscription and tenant of the signed-in Azure CLI session (check that this is the MCT subscription).
SUB=$(az account show --query id -o tsv); TENANT=$(az account show --query tenantId -o tsv)
az account show --query "{name:name, id:id, user:user.name}" -o table
# Tool versions: Node 24, Git, Azure CLI 2.66+ with extensions, GitHub CLI, jq.
node --version; git --version; az version --query '{cli:"azure-cli", ext:extensions}' -o json; gh --version; jq --version
# Default org/project for az devops/pipelines/repos, then confirm the Day 1 repo exists.
az devops configure --defaults organization="https://dev.azure.com/$ORG" project="$PROJ"
az repos show --repository az401-lab --query "{name:name, defaultBranch:defaultBranch}" -o table
# Today's resource group must NOT exist yet (expect "false").
az group exists --name "$RG"
# gh is signed in, and the lab repo is public.
gh auth status
gh repo view "$GH_REPO" --json visibility,defaultBranchRef
```

**Expected result:** your MCT subscription name, Node `v24.x`, `azure-cli` ≥ 2.66 with `azure-devops` listed, repo `az401-lab` on `refs/heads/main`, `false`, `Logged in to github.com account vijayraavi`, `"visibility":"PUBLIC"`.
**Common errors:** wrong subscription shown: `az account set --subscription <id>` and re-run the `$sub` line. `az devops` asks for login: run `az login` again. Node 20/22: `node --test` glob patterns and the `junit` reporter still exist, but use 24 LTS to match CI.

---

### Lab A: Local testing strategy: unit + integration tests, JUnit, Cobertura and a coverage gate (30 min, ₹0)

**Lab-specific prerequisites:** Node 24, VS Code with Copilot Chat. Everything lives in `~/az401-day7/app`. Nothing is pushed yet.

#### Step 1: Create the sample app and its tests

**Goal:** A dependency-free HTTP API (`src/`), two **unit** tests and two **integration** tests (`test/`), and npm scripts that write **JUnit XML** and **Cobertura XML**.
**Why:** *Design a comprehensive testing strategy, including local, unit and integration tests*. The same scripts run locally, in Azure Pipelines and in GitHub Actions, so local and CI results match ([study guide](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/az-401)). `node:test` writes JUnit with `--test-reporter=junit` ([Node test runner](https://nodejs.org/api/test.html)). c8 writes Cobertura and enforces thresholds ([c8](https://github.com/bcoe/c8)).

**PowerShell**
```powershell
# Create the app folders and enter the app root.
New-Item -ItemType Directory -Force -Path "$work/app/src", "$work/app/test/unit", "$work/app/test/integration", "$work/app/scripts" | Out-Null
Set-Location "$work/app"
# package.json: "test" prints spec output AND writes test-results/junit.xml; "coverage" wraps the tests in c8 with an 80 % lines/branches gate.
Set-Content -Path package.json -Value @'
{
  "name": "az401-day7-calc",
  "version": "1.0.0",
  "private": true,
  "scripts": {
    "start": "node src/server.js",
    "pretest": "node -e \"require('fs').mkdirSync('test-results',{recursive:true})\"",
    "test": "node --test --test-reporter=spec --test-reporter-destination=stdout --test-reporter=junit --test-reporter-destination=test-results/junit.xml \"test/**/*.test.js\"",
    "test:unit": "node --test \"test/unit/*.test.js\"",
    "coverage": "c8 --reporter=cobertura --reporter=text --reporter=json-summary --reports-dir=coverage --check-coverage --lines 80 --branches 80 npm test"
  }
}
'@
# src/calc.js: pure functions = unit-test target (note the divide-by-zero branch).
Set-Content -Path src/calc.js -Value @'
// Pure functions: the unit-test target.
function add(a, b) {
  return a + b;
}
function divide(a, b) {
  if (b === 0) {
    throw new RangeError('Division by zero');
  }
  return a / b;
}
module.exports = { add, divide };
'@
# src/server.js: tiny HTTP API = integration-test target; the c8 ignore line excludes the "run directly" block.
Set-Content -Path src/server.js -Value @'
// Tiny HTTP API: the integration-test target. GET /health and GET /api/divide?a=10&b=2
const http = require('node:http');
const { divide } = require('./calc');
function createServer() {
  return http.createServer((req, res) => {
    const url = new URL(req.url, 'http://localhost');
    if (url.pathname === '/health') {
      res.writeHead(200, { 'content-type': 'application/json' });
      return res.end(JSON.stringify({ status: 'ok' }));
    }
    if (url.pathname === '/api/divide') {
      try {
        const result = divide(Number(url.searchParams.get('a')), Number(url.searchParams.get('b')));
        res.writeHead(200, { 'content-type': 'application/json' });
        return res.end(JSON.stringify({ result }));
      } catch (err) {
        res.writeHead(400, { 'content-type': 'application/json' });
        return res.end(JSON.stringify({ error: err.message }));
      }
    }
    res.writeHead(404);
    res.end();
  });
}
/* c8 ignore next 3 */
if (require.main === module) {
  createServer().listen(process.env.PORT || 3000);
}
module.exports = { createServer };
'@
# Unit tests: describe() becomes a <testsuite> in JUnit XML; only the happy paths for now.
Set-Content -Path test/unit/calc.test.js -Value @'
// Unit tests: pure functions, no I/O, milliseconds each. describe() = <testsuite> in JUnit XML.
const { describe, it } = require('node:test');
const assert = require('node:assert/strict');
const { add, divide } = require('../../src/calc');
describe('calc (unit)', () => {
  it('add sums two numbers', () => {
    assert.equal(add(2, 3), 5);
  });
  it('divide returns the quotient', () => {
    assert.equal(divide(10, 4), 2.5);
  });
});
'@
# Integration tests: start the real server on port 0 (any free port) and call it over HTTP with fetch.
Set-Content -Path test/integration/server.test.js -Value @'
// Integration tests: start the real HTTP server on a free port (0) and call it over HTTP.
const { describe, it, before, after } = require('node:test');
const assert = require('node:assert/strict');
const { createServer } = require('../../src/server');
describe('server (integration)', () => {
  let server;
  let base;
  before(async () => {
    server = createServer().listen(0);
    await new Promise((resolve) => server.once('listening', resolve));
    base = `http://127.0.0.1:${server.address().port}`;
  });
  after(() => server.close());
  it('GET /health returns 200', async () => {
    const res = await fetch(`${base}/health`);
    assert.equal(res.status, 200);
  });
  it('GET /api/divide returns the result', async () => {
    const res = await fetch(`${base}/api/divide?a=10&b=2`);
    assert.deepEqual(await res.json(), { result: 5 });
  });
});
'@
# scripts/test-summary.js: turns junit.xml + coverage-summary.json into a Markdown table (used by both CI systems).
Set-Content -Path scripts/test-summary.js -Value @'
// Builds a Markdown test + coverage summary from test-results/junit.xml and coverage/coverage-summary.json.
// Usage: node scripts/test-summary.js > test-summary.md
const fs = require('node:fs');
const xml = fs.readFileSync('test-results/junit.xml', 'utf8');
const count = (k) => Number((xml.match(new RegExp(`<!-- ${k} (\\d+) -->`)) || [0, 0])[1]);
const lines = ['### Test results', '', '| Total | Passed | Failed | Skipped |', '|---|---|---|---|',
  `| ${count('tests')} | ${count('pass')} | ${count('fail')} | ${count('skipped')} |`, ''];
if (fs.existsSync('coverage/coverage-summary.json')) {
  const t = JSON.parse(fs.readFileSync('coverage/coverage-summary.json', 'utf8')).total;
  lines.push('### Code coverage', '', '| Lines | Branches | Functions | Statements |', '|---|---|---|---|',
    `| ${t.lines.pct}% | ${t.branches.pct}% | ${t.functions.pct}% | ${t.statements.pct}% |`);
}
console.log(lines.join('\n'));
'@
# Keep generated output out of Git.
Set-Content -Path .gitignore -Value "node_modules/`ncoverage/`ntest-results/"
# Install c8 as the only dev dependency (creates package-lock.json, which CI's "npm ci" needs).
npm install --save-dev c8@12
```

**Ubuntu (bash)**
```bash
# Create the app folders and enter the app root.
mkdir -p "$WORK/app/src" "$WORK/app/test/unit" "$WORK/app/test/integration" "$WORK/app/scripts"
cd "$WORK/app"
# package.json: "test" prints spec output AND writes test-results/junit.xml; "coverage" wraps the tests in c8 with an 80 % lines/branches gate.
cat > package.json <<'EOF'
{
  "name": "az401-day7-calc",
  "version": "1.0.0",
  "private": true,
  "scripts": {
    "start": "node src/server.js",
    "pretest": "node -e \"require('fs').mkdirSync('test-results',{recursive:true})\"",
    "test": "node --test --test-reporter=spec --test-reporter-destination=stdout --test-reporter=junit --test-reporter-destination=test-results/junit.xml \"test/**/*.test.js\"",
    "test:unit": "node --test \"test/unit/*.test.js\"",
    "coverage": "c8 --reporter=cobertura --reporter=text --reporter=json-summary --reports-dir=coverage --check-coverage --lines 80 --branches 80 npm test"
  }
}
EOF
# src/calc.js: pure functions = unit-test target (note the divide-by-zero branch).
cat > src/calc.js <<'EOF'
// Pure functions: the unit-test target.
function add(a, b) {
  return a + b;
}
function divide(a, b) {
  if (b === 0) {
    throw new RangeError('Division by zero');
  }
  return a / b;
}
module.exports = { add, divide };
EOF
# src/server.js: tiny HTTP API = integration-test target; the c8 ignore line excludes the "run directly" block.
cat > src/server.js <<'EOF'
// Tiny HTTP API: the integration-test target. GET /health and GET /api/divide?a=10&b=2
const http = require('node:http');
const { divide } = require('./calc');
function createServer() {
  return http.createServer((req, res) => {
    const url = new URL(req.url, 'http://localhost');
    if (url.pathname === '/health') {
      res.writeHead(200, { 'content-type': 'application/json' });
      return res.end(JSON.stringify({ status: 'ok' }));
    }
    if (url.pathname === '/api/divide') {
      try {
        const result = divide(Number(url.searchParams.get('a')), Number(url.searchParams.get('b')));
        res.writeHead(200, { 'content-type': 'application/json' });
        return res.end(JSON.stringify({ result }));
      } catch (err) {
        res.writeHead(400, { 'content-type': 'application/json' });
        return res.end(JSON.stringify({ error: err.message }));
      }
    }
    res.writeHead(404);
    res.end();
  });
}
/* c8 ignore next 3 */
if (require.main === module) {
  createServer().listen(process.env.PORT || 3000);
}
module.exports = { createServer };
EOF
# Unit tests: describe() becomes a <testsuite> in JUnit XML; only the happy paths for now.
cat > test/unit/calc.test.js <<'EOF'
// Unit tests: pure functions, no I/O, milliseconds each. describe() = <testsuite> in JUnit XML.
const { describe, it } = require('node:test');
const assert = require('node:assert/strict');
const { add, divide } = require('../../src/calc');
describe('calc (unit)', () => {
  it('add sums two numbers', () => {
    assert.equal(add(2, 3), 5);
  });
  it('divide returns the quotient', () => {
    assert.equal(divide(10, 4), 2.5);
  });
});
EOF
# Integration tests: start the real server on port 0 (any free port) and call it over HTTP with fetch.
cat > test/integration/server.test.js <<'EOF'
// Integration tests: start the real HTTP server on a free port (0) and call it over HTTP.
const { describe, it, before, after } = require('node:test');
const assert = require('node:assert/strict');
const { createServer } = require('../../src/server');
describe('server (integration)', () => {
  let server;
  let base;
  before(async () => {
    server = createServer().listen(0);
    await new Promise((resolve) => server.once('listening', resolve));
    base = `http://127.0.0.1:${server.address().port}`;
  });
  after(() => server.close());
  it('GET /health returns 200', async () => {
    const res = await fetch(`${base}/health`);
    assert.equal(res.status, 200);
  });
  it('GET /api/divide returns the result', async () => {
    const res = await fetch(`${base}/api/divide?a=10&b=2`);
    assert.deepEqual(await res.json(), { result: 5 });
  });
});
EOF
# scripts/test-summary.js: turns junit.xml + coverage-summary.json into a Markdown table (used by both CI systems).
cat > scripts/test-summary.js <<'EOF'
// Builds a Markdown test + coverage summary from test-results/junit.xml and coverage/coverage-summary.json.
// Usage: node scripts/test-summary.js > test-summary.md
const fs = require('node:fs');
const xml = fs.readFileSync('test-results/junit.xml', 'utf8');
const count = (k) => Number((xml.match(new RegExp(`<!-- ${k} (\\d+) -->`)) || [0, 0])[1]);
const lines = ['### Test results', '', '| Total | Passed | Failed | Skipped |', '|---|---|---|---|',
  `| ${count('tests')} | ${count('pass')} | ${count('fail')} | ${count('skipped')} |`, ''];
if (fs.existsSync('coverage/coverage-summary.json')) {
  const t = JSON.parse(fs.readFileSync('coverage/coverage-summary.json', 'utf8')).total;
  lines.push('### Code coverage', '', '| Lines | Branches | Functions | Statements |', '|---|---|---|---|',
    `| ${t.lines.pct}% | ${t.branches.pct}% | ${t.functions.pct}% | ${t.statements.pct}% |`);
}
console.log(lines.join('\n'));
EOF
# Keep generated output out of Git.
printf 'node_modules/\ncoverage/\ntest-results/\n' > .gitignore
# Install c8 as the only dev dependency (creates package-lock.json, which CI's "npm ci" needs).
npm install --save-dev c8@12
```

**Expected result:** `added N packages`, and `package-lock.json` plus `node_modules/` exist.
**Common errors:** `npm ERR! engine` → Node is too old for c8 12. PowerShell shows `>>` prompts → a here-string's closing `'@` isn't at the very start of a line.

#### Step 2: Run the tests and watch the coverage gate fail

**Goal:** All 4 tests pass, but the **branch-coverage gate fails** (about 73 % < 80 %).
**Why:** A quality gate is a threshold that turns a metric into pass/fail. Running it locally first is the "local tests" layer of the strategy, and the same command runs in CI ([study guide](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/az-401), [c8](https://github.com/bcoe/c8)).

Works in both (PowerShell and bash, inside `~/az401-day7/app`):
```bash
# Unit tests only (fast inner loop, no reports).
npm run test:unit
# Full suite under c8: writes test-results/junit.xml, coverage/cobertura-coverage.xml and coverage-summary.json, then checks thresholds.
npm run coverage
# Run only shard 1 of 2 of the suite: the same mechanism CI uses to split tests across parallel agents.
node --test --test-shard=1/2 "test/**/*.test.js"
```

**Expected result:** `ℹ pass 4`, then a table where `calc.js` shows uncovered lines `7-8` and `server.js` shows uncovered error/404 lines, followed by `ERROR: Coverage for branches (72.72%) does not meet global threshold (80%)` and exit code 1. The shard run reports **2 tests**. `test-results/junit.xml` contains two `<testsuite>` elements.
**Common errors:** `ENOENT ... test-results/junit.xml`: you ran `node --test` directly instead of `npm test` (the `pretest` script creates the folder). `Could not find 'test/**/*.test.js'`: you're in the wrong folder.

#### Step 3: Let Copilot generate the missing tests (`/tests`), with custom instructions

**Goal:** Copilot proposes tests for the uncovered branches, you review them, and the gate passes.
**Why:** *Implement tests … and code coverage analysis by using GitHub Copilot*. `/tests` generates unit tests for the selection ([cheat sheet](https://docs.github.com/en/copilot/reference/cheat-sheet)). Path-specific instructions (`applyTo`) make Copilot follow your test conventions ([repository instructions](https://docs.github.com/en/copilot/how-tos/configure-custom-instructions/add-repository-instructions)). Copilot's tests "may not cover all scenarios", so you review them ([writing tests](https://docs.github.com/en/copilot/tutorials/write-tests)).

1. Add test-writing instructions. They go to GitHub in Lab D, where the repo root is `az401-lab-app` and the app sits in `day7/`, so `applyTo` uses that path.

**PowerShell**
```powershell
# Path-specific Copilot instructions: apply to test files under day7/test (repo-relative path used in Lab D).
New-Item -ItemType Directory -Force -Path "$work/app/.github/instructions" | Out-Null
Set-Content -Path "$work/app/.github/instructions/tests.instructions.md" -Value @'
---
applyTo: "day7/test/**/*.js"
---
- Use only node:test (describe/it/before/after) and node:assert/strict. No other test frameworks.
- Put pure-function tests in test/unit and HTTP tests in test/integration; integration tests start createServer() on port 0.
- Cover error branches: RangeError for division by zero, HTTP 400 and HTTP 404.
- One behaviour per it(); descriptive names; no network calls outside 127.0.0.1.
'@
# Open the app in VS Code for the Copilot step.
code "$work/app"
```

**Ubuntu (bash)**
```bash
# Path-specific Copilot instructions: apply to test files under day7/test (repo-relative path used in Lab D).
mkdir -p "$WORK/app/.github/instructions"
cat > "$WORK/app/.github/instructions/tests.instructions.md" <<'EOF'
---
applyTo: "day7/test/**/*.js"
---
- Use only node:test (describe/it/before/after) and node:assert/strict. No other test frameworks.
- Put pure-function tests in test/unit and HTTP tests in test/integration; integration tests start createServer() on port 0.
- Cover error branches: RangeError for division by zero, HTTP 400 and HTTP 404.
- One behaviour per it(); descriptive names; no network calls outside 127.0.0.1.
EOF
# Open the app in VS Code for the Copilot step.
code "$WORK/app"
```

2. In VS Code, open `src/calc.js`, select `divide`, and in Copilot Chat type: `/tests cover the division-by-zero branch; save as test/unit/calc.edge.test.js`. Then open `src/server.js`, select `createServer`, and type: `/tests add integration tests for HTTP 400 on b=0 and 404 on an unknown path; save as test/integration/server.errors.test.js`. (Locally the `applyTo` glob doesn't match yet because there's no `day7/` folder, so paste the bullet rules into the prompt, or attach the file with `#file`.)
3. **Review** the proposals (framework, assertions, port 0), accept them, and re-run the gate. Works in both:

```bash
# Re-run the full suite with the coverage gate; it should now pass.
npm run coverage
# Print the Markdown summary the pipelines will publish.
node scripts/test-summary.js
```

If Copilot's output differs, compare it with this reference (create the files with the same `Set-Content`/`cat` pattern as step 1 if you want to use them as they are):

```javascript
// test/unit/calc.edge.test.js: edge case for the uncovered branch.
const { describe, it } = require('node:test');
const assert = require('node:assert/strict');
const { divide } = require('../../src/calc');
describe('calc edge cases (unit)', () => {
  it('divide throws RangeError on division by zero', () => {
    assert.throws(() => divide(1, 0), { name: 'RangeError', message: 'Division by zero' });
  });
});
```

```javascript
// test/integration/server.errors.test.js: 400 on division by zero and 404 on an unknown route.
const { describe, it, before, after } = require('node:test');
const assert = require('node:assert/strict');
const { createServer } = require('../../src/server');
describe('server errors (integration)', () => {
  let server;
  let base;
  before(async () => {
    server = createServer().listen(0);
    await new Promise((resolve) => server.once('listening', resolve));
    base = `http://127.0.0.1:${server.address().port}`;
  });
  after(() => server.close());
  it('GET /api/divide with b=0 returns 400', async () => {
    const res = await fetch(`${base}/api/divide?a=1&b=0`);
    assert.equal(res.status, 400);
    assert.deepEqual(await res.json(), { error: 'Division by zero' });
  });
  it('unknown path returns 404', async () => {
    const res = await fetch(`${base}/nope`);
    assert.equal(res.status, 404);
  });
});
```

**Expected result:** `ℹ pass 7` (or however many Copilot wrote), **100 %** lines and branches, no `ERROR:` line, exit code 0. The summary prints two Markdown tables.
**Common errors:** Copilot writes Jest/Mocha syntax: your instructions weren't applied, so restate "node:test only". A test hangs: the server wasn't closed. Check `after(() => server.close())`.

#### Step 4: Keep a copy of the "failing" state for the CI demos

**Goal:** Save the two edge-test files aside so CI can first **fail** the gate and then pass it.
**Why:** Watching a gate block a PR, then turn green after a fix, is the point of Labs C and D ([branch policies](https://learn.microsoft.com/en-us/azure/devops/repos/git/branch-policies?view=azure-devops), [available rules](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets)).

**PowerShell**
```powershell
# Move the two edge-case test files into $work/edge-tests (outside the app) so the first CI run fails the coverage gate.
New-Item -ItemType Directory -Force -Path "$work/edge-tests" | Out-Null
Move-Item "$work/app/test/unit/calc.edge.test.js", "$work/app/test/integration/server.errors.test.js" "$work/edge-tests/"
Get-ChildItem "$work/edge-tests"
```

**Ubuntu (bash)**
```bash
# Move the two edge-case test files into $WORK/edge-tests (outside the app) so the first CI run fails the coverage gate.
mkdir -p "$WORK/edge-tests"
mv "$WORK/app/test/unit/calc.edge.test.js" "$WORK/app/test/integration/server.errors.test.js" "$WORK/edge-tests/"
ls "$WORK/edge-tests"
```

**Expected result:** both files are listed in `edge-tests`. Use the file names Copilot actually created if they differ.

#### Verify Lab A

Works in both:
```bash
# With the edge tests moved out, the gate must fail again (exit code 1 = gate works).
npm run coverage; echo "exit=$?"
```
**Expected result:** `ERROR: Coverage for branches … does not meet global threshold (80%)` and `exit=1`. In PowerShell, `$?` prints `False` instead of `1`.

---
### Lab B: Azure footprint for load testing: static-website target + Azure Load Testing resource + Locust test (25 min, about ₹25)

**Lab-specific prerequisites:** Owner on the subscription. Lab A finished (`$work/app` exists). Pick **Central India** for everything. Azure Load Testing prices are listed for `centralindia` in the [Retail Prices API](https://prices.azure.com/api/retail/prices?currencyCode='INR'&$filter=serviceName%20eq%20'Azure%20App%20Testing'%20and%20armRegionName%20eq%20'centralindia'), and it keeps engines and target in one region ([Locust quickstart](https://learn.microsoft.com/en-us/azure/load-testing/quickstart-create-run-load-test-with-locust)).

> **Why a static website as the target?** Load testing needs an endpoint **you own**. A Storage static website costs a few rupees a month and needs no compute ([static website how-to](https://learn.microsoft.com/en-us/azure/storage/blobs/storage-blob-static-website-how-to)). Day 10 deploys a real App Service. Never point a load test at a site you don't own.

#### Step 1: Resource group, storage account and static website

**Goal:** `https://<sa>.z29.web.core.windows.net/` (the exact host varies) returns a small HTML page.
**Why:** The load test needs a target, and the release gate in Labs C/D protects this "environment" ([static website how-to](https://learn.microsoft.com/en-us/azure/storage/blobs/storage-blob-static-website-how-to)).

**PowerShell**
```powershell
# Globally unique storage name: lowercase letters + digits, 3-24 chars. WRITE IT DOWN for cleanup.
$sa = "staz401d7" + (Get-Random -Minimum 10000 -Maximum 99999); $sa
# Resource group for everything created today (cleanup deletes exactly this group).
az group create --name $rg --location $loc --tags purpose=az401-day7
# Cheapest general-purpose account: Standard_LRS, StorageV2, no anonymous blob access, TLS 1.2.
az storage account create --name $sa --resource-group $rg --location $loc --sku Standard_LRS --kind StorageV2 `
  --allow-blob-public-access false --min-tls-version TLS1_2
# Give yourself data-plane rights so uploads work with Entra sign-in (no account keys).
$saId = az storage account show --name $sa --resource-group $rg --query id -o tsv
az role assignment create --assignee (az ad signed-in-user show --query id -o tsv) --role "Storage Blob Data Contributor" --scope $saId
```

**Ubuntu (bash)**
```bash
# Globally unique storage name: lowercase letters + digits, 3-24 chars. WRITE IT DOWN for cleanup.
SA="staz401d7$RANDOM"; echo "$SA"
# Resource group for everything created today (cleanup deletes exactly this group).
az group create --name "$RG" --location "$LOC" --tags purpose=az401-day7
# Cheapest general-purpose account: Standard_LRS, StorageV2, no anonymous blob access, TLS 1.2.
az storage account create --name "$SA" --resource-group "$RG" --location "$LOC" --sku Standard_LRS --kind StorageV2 \
  --allow-blob-public-access false --min-tls-version TLS1_2
# Give yourself data-plane rights so uploads work with Entra sign-in (no account keys).
SA_ID=$(az storage account show --name "$SA" --resource-group "$RG" --query id -o tsv)
az role assignment create --assignee "$(az ad signed-in-user show --query id -o tsv)" --role "Storage Blob Data Contributor" --scope "$SA_ID"
```

Wait 1–2 minutes for the role assignment to propagate, then:

**PowerShell**
```powershell
# Turn on static website hosting (creates the $web container) with index.html as the default document.
az storage blob service-properties update --account-name $sa --static-website --index-document index.html --auth-mode login
# Create a tiny page and upload it to $web (single quotes stop PowerShell expanding $web).
Set-Content -Path "$work/index.html" -Value '<!doctype html><html><body><h1>AZ-401 Day 7 load-test target</h1></body></html>'
az storage blob upload --account-name $sa --container-name '$web' --name index.html --file "$work/index.html" `
  --content-type "text/html" --auth-mode login --overwrite
# Read the public web endpoint and call it once.
$web = az storage account show --name $sa --resource-group $rg --query "primaryEndpoints.web" -o tsv; $web
(Invoke-WebRequest -Uri $web).StatusCode
```

**Ubuntu (bash)**
```bash
# Turn on static website hosting (creates the $web container) with index.html as the default document.
az storage blob service-properties update --account-name "$SA" --static-website --index-document index.html --auth-mode login
# Create a tiny page and upload it to $web (single quotes stop bash expanding $web).
echo '<!doctype html><html><body><h1>AZ-401 Day 7 load-test target</h1></body></html>' > "$WORK/index.html"
az storage blob upload --account-name "$SA" --container-name '$web' --name index.html --file "$WORK/index.html" \
  --content-type "text/html" --auth-mode login --overwrite
# Read the public web endpoint and call it once.
WEB=$(az storage account show --name "$SA" --resource-group "$RG" --query "primaryEndpoints.web" -o tsv); echo "$WEB"
curl -s -o /dev/null -w '%{http_code}\n' "$WEB"
```

**Expected result:** `200` from the web endpoint.
**Portal path:** **Storage account → Data management → Static website** shows *Enabled* and the primary endpoint.
**Common errors:** `AuthorizationPermissionMismatch`: the role hasn't propagated yet, so wait and retry. If `service-properties update` still fails, enable it in the portal (path above) and continue. `StorageAccountAlreadyTaken`: pick another `$sa`.

#### Step 2: Create the Azure Load Testing resource

**Goal:** Resource `alt-az401-day7` in `rg-az401-day7`.
**Why:** CI/CD runs tests **against an existing resource**, so you create it once ([CI/CD](https://learn.microsoft.com/en-us/azure/load-testing/how-to-configure-load-test-cicd)). There's no monthly resource fee, only VUH when a test runs ([pricing](https://azure.microsoft.com/en-us/pricing/details/app-testing/)).

**PowerShell**
```powershell
# Create the Load Testing resource (the "load" CLI extension installs on first use).
az load create --name $alt --resource-group $rg --location $loc --tags purpose=az401-day7
# Keep its resource ID for role assignments in Labs C and D.
$altId = az load show --name $alt --resource-group $rg --query id -o tsv; $altId
```

**Ubuntu (bash)**
```bash
# Create the Load Testing resource (the "load" CLI extension installs on first use).
az load create --name "$ALT" --resource-group "$RG" --location "$LOC" --tags purpose=az401-day7
# Keep its resource ID for role assignments in Labs C and D.
ALT_ID=$(az load show --name "$ALT" --resource-group "$RG" --query id -o tsv); echo "$ALT_ID"
```

**Expected result:** an ID ending in `/providers/Microsoft.LoadTestService/loadtests/alt-az401-day7` ([az load](https://learn.microsoft.com/en-us/cli/azure/load?view=azure-cli-latest)).
**Common errors:** the extension prompt blocks scripts: run `az extension add --name load` first. `MissingSubscriptionRegistration`: `az provider register --namespace Microsoft.LoadTestService`, then retry.

#### Step 3: Write the Locust test, its config and the fail criteria

**Goal:** `loadtest/` in the app with `locustfile.py`, `locust.conf` (10 users, 2 minutes, your host) and `day7-loadtest.yaml` (fail criteria).
**Why:** The **test configuration YAML** is what CI runs, and **`failureCriteria` is the performance gate** ([test config YAML](https://learn.microsoft.com/en-us/azure/load-testing/reference-test-config-yaml), [define test criteria](https://learn.microsoft.com/en-us/azure/load-testing/how-to-define-test-criteria)). Locust's load parameters can live in a Locust config file referenced by `properties.userPropertyFile` ([Locust quickstart](https://learn.microsoft.com/en-us/azure/load-testing/quickstart-create-run-load-test-with-locust), [Locust configuration](https://docs.locust.io/en/stable/configuration.html)).

**PowerShell**
```powershell
# Folder for the load-test assets (goes to both repos with the app).
New-Item -ItemType Directory -Force -Path "$work/app/loadtest" | Out-Null
# Locust script: each virtual user GETs "/" and waits 1-2 s between requests.
Set-Content -Path "$work/app/loadtest/locustfile.py" -Value @'
from locust import HttpUser, task, between


class WebsiteUser(HttpUser):
    wait_time = between(1, 2)

    @task
    def home(self):
        self.client.get("/", name="home")
'@
# Locust config: target host (your static website, no trailing slash), 10 users, spawn 5/s, run 2 minutes.
Set-Content -Path "$work/app/loadtest/locust.conf" -Value @"
host = $($web.TrimEnd('/'))
users = 10
spawn-rate = 5
run-time = 2m
"@
# Azure Load Testing config: Locust test, 1 engine, fail criteria (= the gate) and auto-stop.
Set-Content -Path "$work/app/loadtest/day7-loadtest.yaml" -Value @'
version: v0.1
testId: az401-day7-static
displayName: AZ-401 Day 7 static site
description: Day 7 release gate - 10 users for 2 minutes
testType: Locust
testPlan: locustfile.py
engineInstances: 1
properties:
  userPropertyFile: locust.conf
failureCriteria:
  - avg(response_time_ms) > 1000
  - percentage(error) > 5
autoStop:
  errorPercentage: 80
  timeWindow: 60
'@
Get-Content "$work/app/loadtest/locust.conf"
```

**Ubuntu (bash)**
```bash
# Folder for the load-test assets (goes to both repos with the app).
mkdir -p "$WORK/app/loadtest"
# Locust script: each virtual user GETs "/" and waits 1-2 s between requests.
cat > "$WORK/app/loadtest/locustfile.py" <<'EOF'
from locust import HttpUser, task, between


class WebsiteUser(HttpUser):
    wait_time = between(1, 2)

    @task
    def home(self):
        self.client.get("/", name="home")
EOF
# Locust config: target host (your static website, no trailing slash), 10 users, spawn 5/s, run 2 minutes.
cat > "$WORK/app/loadtest/locust.conf" <<EOF
host = ${WEB%/}
users = 10
spawn-rate = 5
run-time = 2m
EOF
# Azure Load Testing config: Locust test, 1 engine, fail criteria (= the gate) and auto-stop.
cat > "$WORK/app/loadtest/day7-loadtest.yaml" <<'EOF'
version: v0.1
testId: az401-day7-static
displayName: AZ-401 Day 7 static site
description: Day 7 release gate - 10 users for 2 minutes
testType: Locust
testPlan: locustfile.py
engineInstances: 1
properties:
  userPropertyFile: locust.conf
failureCriteria:
  - avg(response_time_ms) > 1000
  - percentage(error) > 5
autoStop:
  errorPercentage: 80
  timeWindow: 60
EOF
cat "$WORK/app/loadtest/locust.conf"
```

**Expected result:** `locust.conf` shows `host = https://<sa>.z29.web.core.windows.net` (no trailing slash).
**Common errors:** `host =` is empty: `$web`/`WEB` from step 1 isn't set in this shell, so re-run the `az storage account show` line.

#### Step 4: Create the test once (no run yet)

**Goal:** Test `az401-day7-static` exists in the resource, so the Azure DevOps pipeline only has to **run** it.
**Why:** `az load test create --load-test-config-file` creates the test from the YAML. `az load test-run create` later runs it and **waits for completion by default** ([az load test](https://learn.microsoft.com/en-us/cli/azure/load/test?view=azure-cli-latest), [az load test-run](https://learn.microsoft.com/en-us/cli/azure/load/test-run?view=azure-cli-latest)). Creating a test is free. You pay only for runs ([pricing](https://azure.microsoft.com/en-us/pricing/details/app-testing/)).

**PowerShell**
```powershell
# Create the test from the config YAML (uploads locustfile.py and locust.conf from the same folder).
az load test create --load-test-resource $alt --resource-group $rg --test-id $testId `
  --load-test-config-file "$work/app/loadtest/day7-loadtest.yaml"
# Confirm: test type, engine count and the two fail criteria.
az load test show --load-test-resource $alt --resource-group $rg --test-id $testId `
  --query "{kind:kind, engines:loadTestConfiguration.engineInstances, criteria:passFailCriteria}" -o json
```

**Ubuntu (bash)**
```bash
# Create the test from the config YAML (uploads locustfile.py and locust.conf from the same folder).
az load test create --load-test-resource "$ALT" --resource-group "$RG" --test-id "$TEST_ID" \
  --load-test-config-file "$WORK/app/loadtest/day7-loadtest.yaml"
# Confirm: test type, engine count and the two fail criteria.
az load test show --load-test-resource "$ALT" --resource-group "$RG" --test-id "$TEST_ID" \
  --query "{kind:kind, engines:loadTestConfiguration.engineInstances, criteria:passFailCriteria}" -o json
```

**Expected result:** `"kind": "Locust"`, `"engines": 1`, and two pass/fail metrics (`response_time_ms` avg > 1000, `error` percentage > 5).
**Portal path:** **Azure Load Testing → alt-az401-day7 → Tests → AZ-401 Day 7 static site → Configure → Test criteria**.
**Common errors:** `Forbidden` on data-plane calls right after creating the resource: wait a minute, because your Owner role maps to Load Test Owner ([roles](https://learn.microsoft.com/en-us/azure/load-testing/how-to-assign-roles)). If the `--query` shows `null`, run `az load test show` without `--query`, because property names can differ between extension versions.

#### Verify Lab B

**PowerShell**
```powershell
# Everything in today's RG: the storage account and the Load Testing resource (plus nothing else).
az resource list --resource-group $rg --query "[].{name:name, type:type}" -o table
```

**Ubuntu (bash)**
```bash
# Everything in today's RG: the storage account and the Load Testing resource (plus nothing else).
az resource list --resource-group "$RG" --query "[].{name:name, type:type}" -o table
```

**Expected result:** two rows: `Microsoft.Storage/storageAccounts` and `Microsoft.LoadTestService/loadtests`. You haven't run a load test yet, so cost so far is about ₹0.

---
### Lab C: Azure DevOps: test tasks, coverage, PR gate and an approval-gated load test (60 min, about ₹25)

**Lab-specific prerequisites:** Labs A and B done. Project Administrator in `az401-lab`. Variables from the verify block plus `$web`/`WEB` and `$altId`/`ALT_ID` from Lab B. Paths below assume the app lives in a `day7/` folder of the Azure Repos repo.

#### Step 1: Put the app, the coverage settings and the pipeline on branch `day7-tests`

**Goal:** Branch `day7-tests` in Azure Repos `az401-lab` with `day7/` (app + tests + load test), `azurepipelines-coverage.yml` at the root, and `day7/azure-pipelines.yml`.
**Why:** *Implement tests in a pipeline, including configuring test tasks … and documenting test results*. `PublishTestResults@2` fills the **Tests** tab, `PublishCodeCoverageResults@2` fills the **Code Coverage** tab ([PublishTestResults@2](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/publish-test-results-v2?view=azure-pipelines), [PublishCodeCoverageResults@2](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/publish-code-coverage-results-v2?view=azure-pipelines)), and `azurepipelines-coverage.yml` sets the **diff-coverage** target for PRs ([coverage for PRs](https://learn.microsoft.com/en-us/azure/devops/pipelines/test/codecoverage-for-pullrequests?view=azure-devops)). A branch keeps Day 4's `main` policies untouched.

**PowerShell**
```powershell
# Clone the Day 1 Azure Repos repo into the Day 7 work folder and create the lab branch.
Set-Location $work
git clone "https://dev.azure.com/$org/$proj/_git/az401-lab" ado
Set-Location "$work/ado"
git switch -c $branch
# Copy the app (without node_modules, coverage, test-results) into day7/.
New-Item -ItemType Directory -Force -Path day7 | Out-Null
Copy-Item -Recurse -Force "$work/app/src", "$work/app/test", "$work/app/scripts", "$work/app/loadtest" day7/
Copy-Item -Force "$work/app/package.json", "$work/app/package-lock.json", "$work/app/.gitignore" day7/
# Open the two YAML files in VS Code; paste the contents shown below and save.
code azurepipelines-coverage.yml day7/azure-pipelines.yml
```

**Ubuntu (bash)**
```bash
# Clone the Day 1 Azure Repos repo into the Day 7 work folder and create the lab branch.
cd "$WORK"
git clone "https://dev.azure.com/$ORG/$PROJ/_git/az401-lab" ado
cd "$WORK/ado"
git switch -c "$BRANCH"
# Copy the app (without node_modules, coverage, test-results) into day7/.
mkdir -p day7
cp -r "$WORK/app/src" "$WORK/app/test" "$WORK/app/scripts" "$WORK/app/loadtest" day7/
cp "$WORK/app/package.json" "$WORK/app/package-lock.json" "$WORK/app/.gitignore" day7/
# Open the two YAML files in VS Code; paste the contents shown below and save.
code azurepipelines-coverage.yml day7/azure-pipelines.yml
```

`azurepipelines-coverage.yml` (repo root, exact file name):
```yaml
# Repository-level coverage settings for PRs (Azure Repos only): post a diff-coverage status + per-file comment.
coverage:
  status:
    # Post per-file coverage details as a PR comment.
    comments: on
    # Diff coverage = coverage of the lines changed in the PR; default target is 70 %.
    diff:
      target: 80%
```

`day7/azure-pipelines.yml`:
```yaml
# CI on the lab branch only, and only when the app or the coverage settings change.
# (PR validation in Azure Repos comes from the build-validation branch policy, not from a pr: block.)
trigger:
  branches:
    include:
      - day7-tests
  paths:
    include:
      - day7
      - azurepipelines-coverage.yml

# Microsoft-hosted Ubuntu agent for the test stage.
pool:
  vmImage: ubuntu-latest

# Non-secret names used by both stages.
variables:
  appDir: $(System.DefaultWorkingDirectory)/day7
  altName: alt-az401-day7
  altRg: rg-az401-day7
  testId: az401-day7-static

stages:
  # Stage 1: quality gate (unit + integration tests, results, coverage).
  - stage: Test
    displayName: Unit + integration tests
    jobs:
      - job: UnitAndIntegration
        steps:
          # Install Node 24 on the agent.
          - task: UseNode@1
            inputs:
              version: '24.x'
          # Clean, reproducible install from package-lock.json.
          - script: npm ci
            workingDirectory: $(appDir)
            displayName: npm ci
          # Runs node:test under c8: JUnit + Cobertura output; fails the job if lines/branches < 80 %.
          - script: npm run coverage
            workingDirectory: $(appDir)
            displayName: Run tests + coverage gate (c8)
          # Publish JUnit results to the Tests tab even when the previous step failed.
          - task: PublishTestResults@2
            condition: succeededOrFailed()
            inputs:
              testResultsFormat: JUnit
              testResultsFiles: '**/junit.xml'
              searchFolder: $(appDir)/test-results
              testRunTitle: 'Day 7 unit + integration'
              failTaskOnMissingResultsFile: true
              failTaskOnFailedTests: true
          # The PublishCodeCoverageResults@2 docs list the .NET task as a prerequisite.
          - task: UseDotNet@2
            condition: succeededOrFailed()
            inputs:
              packageType: sdk
              version: '10.x'
          # Publish Cobertura coverage to the Code Coverage tab (+ HTML report artifact).
          - task: PublishCodeCoverageResults@2
            condition: succeededOrFailed()
            inputs:
              summaryFileLocation: $(appDir)/coverage/cobertura-coverage.xml
              pathToSources: $(appDir)
              failIfCoverageEmpty: true
          # Attach our own Markdown table to the run summary (Extensions tab).
          - script: |
              node scripts/test-summary.js > "$(Agent.TempDirectory)/test-summary.md"
              echo "##vso[task.uploadsummary]$(Agent.TempDirectory)/test-summary.md"
            condition: succeededOrFailed()
            workingDirectory: $(appDir)
            displayName: Markdown test summary

  # Stage 2: release gate + performance gate. Skipped for PR validation builds to save VUH.
  - stage: LoadTest
    displayName: Load test (approval-gated)
    dependsOn: Test
    condition: and(succeeded(), ne(variables['Build.Reason'], 'PullRequest'))
    jobs:
      # A deployment job targets the environment, so its approval check runs before the stage starts.
      - deployment: RunLoadTest
        environment: az401-day7-perf
        strategy:
          runOnce:
            deploy:
              steps:
                # Deployment jobs don't check out code automatically, and we need no pipeline artifacts here.
                - download: none
                - checkout: self
                # Run the existing Azure Load Testing test through the WIF service connection and gate on its result.
                - task: AzureCLI@2
                  displayName: Run Azure Load Testing test
                  inputs:
                    azureSubscription: sc-az401-day7
                    scriptType: bash
                    scriptLocation: inlineScript
                    inlineScript: |
                      set -euo pipefail
                      az extension add --name load --upgrade --yes --only-show-errors
                      RUN_ID="ado-$(Build.BuildId)-$(System.JobAttempt)"
                      az load test-run create --load-test-resource "$(altName)" --resource-group "$(altRg)" --test-id "$(testId)" --test-run-id "$RUN_ID" --display-name "ADO $(Build.BuildNumber)" --description "Azure Pipelines release gate" --output none
                      RESULT=$(az load test-run show --load-test-resource "$(altName)" --resource-group "$(altRg)" --test-run-id "$RUN_ID" --query testResult -o tsv)
                      mkdir -p "$(Pipeline.Workspace)/loadtest-results"
                      az load test-run download-files --load-test-resource "$(altName)" --resource-group "$(altRg)" --test-run-id "$RUN_ID" --path "$(Pipeline.Workspace)/loadtest-results" --result --report --force
                      echo "Load test result: $RESULT"
                      if [ "$RESULT" != "PASSED" ]; then echo "##vso[task.logissue type=error]Load test fail criteria not met: $RESULT"; exit 1; fi
                # Keep the results CSV and HTML report with the run.
                - publish: $(Pipeline.Workspace)/loadtest-results
                  artifact: loadTestResults
                  condition: succeededOrFailed()
```

The YAML is built from: `UseNode@1` ([UseNode@1](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/use-node-v1?view=azure-pipelines)), `UseDotNet@2` ([UseDotNet@2](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/use-dotnet-v2?view=azure-pipelines)), deployment jobs + `download: none` / `checkout: self` ([deployment jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/deployment-jobs?view=azure-devops)), stage conditions ([stages](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/stages?view=azure-devops)), `AzureCLI@2` ([AzureCLI@2](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/azure-cli-v2?view=azure-pipelines)), `az load test-run create/show/download-files` ([az load test-run](https://learn.microsoft.com/en-us/cli/azure/load/test-run?view=azure-cli-latest)) and the `testResult` field (`PASSED`/`FAILED`) ([Load Testing REST: test run](https://learn.microsoft.com/en-us/rest/api/loadtesting/dataplane/load-test-run/get-test-run?view=rest-loadtesting-dataplane-2024-12-01-preview)).

Commit and push (works in both, inside the `ado` clone):
```bash
# Stage everything new on the lab branch.
git add .
# Commit with a message that says what the pipeline proves.
git commit -m "Day 7: tests, coverage gate, load-test stage"
# Push the branch (Git Credential Manager signs you in to Azure Repos).
git push -u origin day7-tests
```

**Expected result:** `* [new branch] day7-tests -> day7-tests`. Nothing runs yet because the pipeline doesn't exist.
**Common errors:** `TF401027 ... needs GenericContribute` = you lack Contribute on the repo. A push to `main` rejected = you forgot `git switch -c`.

#### Step 2: Create the environment and its approval check (the release gate)

**Goal:** Environment `az401-day7-perf` with an **Approvals** check (you as approver), plus optionally **Business hours**.
**Why:** *Design and implement checks and approvals by using YAML-based environments*. Checks live on the resource, not in YAML, so the YAML author can't skip them ([approvals and checks](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops)). Here the gate also protects your **budget**: no approval, no VUH spent.

**PowerShell**
```powershell
# Short-lived Entra token for Azure DevOps REST (resource 499b84ac-...); re-run if a call returns 401.
$adoTok = az account get-access-token --resource 499b84ac-1321-427f-aa17-267ca6975798 --query accessToken -o tsv
$h = @{ Authorization = "Bearer $adoTok" }
# Create the environment (POST distributedtask/environments) and keep its numeric ID.
$envBody = @{ name = $adoEnv; description = "AZ-401 Day 7 load-test gate" } | ConvertTo-Json
$envObj = Invoke-RestMethod -Method Post -Uri "https://dev.azure.com/$org/$proj/_apis/distributedtask/environments?api-version=7.1" `
  -Headers $h -ContentType "application/json" -Body $envBody
$envId = $envObj.id; $envId
```

**Ubuntu (bash)**
```bash
# Short-lived Entra token for Azure DevOps REST (resource 499b84ac-...); re-run if a call returns 401.
ADO_TOK=$(az account get-access-token --resource 499b84ac-1321-427f-aa17-267ca6975798 --query accessToken -o tsv)
# Create the environment (POST distributedtask/environments) and keep its numeric ID.
ENV_ID=$(curl -s -X POST -H "Authorization: Bearer $ADO_TOK" -H "Content-Type: application/json" \
  -d "{\"name\":\"$ADO_ENV\",\"description\":\"AZ-401 Day 7 load-test gate\"}" \
  "https://dev.azure.com/$ORG/$PROJ/_apis/distributedtask/environments?api-version=7.1" | jq -r .id); echo "$ENV_ID"
```

([REST Environments - Add](https://learn.microsoft.com/en-us/rest/api/azure/devops/distributedtask/environments/add?view=azure-devops-rest-7.1))

**Portal path (approval):** **Pipelines → Environments → az401-day7-perf → ⋮ → Approvals and checks → + → Approvals → Next** → Approvers: *you* → Instructions: `Approve only if Azure spend is OK (≈ ₹25 per run)` → leave *Allow approvers to approve their own runs* **checked** (you're the only approver) → Timeout `1` hour → **Create** ([approvals](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops)).
**Optional (business hours):** **+ → Business hours** → India Standard Time, Mon–Fri 09:00–18:00. If you run the lab outside that window, the stage waits. Disable it from the check's ⋮ menu ([business hours](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops)).

Verify the checks on the environment:

**PowerShell**
```powershell
# List check configurations on this environment (type name + timeout); preview API version is required.
(Invoke-RestMethod -Uri "https://dev.azure.com/$org/$proj/_apis/pipelines/checks/configurations?resourceType=environment&resourceId=$envId&api-version=7.1-preview.1" -Headers $h).value |
  Select-Object id, @{n='type';e={$_.type.name}}, timeout
```

**Ubuntu (bash)**
```bash
# List check configurations on this environment (type name + timeout); preview API version is required.
curl -s -H "Authorization: Bearer $ADO_TOK" \
  "https://dev.azure.com/$ORG/$PROJ/_apis/pipelines/checks/configurations?resourceType=environment&resourceId=$ENV_ID&api-version=7.1-preview.1" \
  | jq -r '.value[] | "\(.id)  \(.type.name)  timeout=\(.timeout)"'
```

**Expected result:** one row of type `Approval` (plus `Task Check` for business hours, if added) ([REST Check Configurations - List](https://learn.microsoft.com/en-us/rest/api/azure/devops/approvalsandchecks/check-configurations/list?view=azure-devops-rest-7.1)).
**Common errors:** `409 ... already exists`: the environment was auto-created by an earlier run. Read its ID with `GET …/distributedtask/environments?name=az401-day7-perf&api-version=7.1`. An empty list means you haven't added the approval yet.

#### Step 3: Workload identity federation service connection + Load Test Contributor

**Goal:** Service connection `sc-az401-day7` (ARM, **App registration (automatic) + Workload identity federation**, scoped to `rg-az401-day7`) whose service principal has **Load Test Contributor** on the Load Testing resource.
**Why:** WIF is the recommended, **secret-free** option ([ARM service connection](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/connect-to-azure?view=azure-devops)). Running tests is a data-plane action that needs **Load Test Contributor** ([CI/CD](https://learn.microsoft.com/en-us/azure/load-testing/how-to-configure-load-test-cicd)). Grant it at **resource scope** for least privilege.

**Portal path:** **Project settings → Service connections → New service connection → Azure Resource Manager → Next → Identity type: App registration (automatic), Credential: Workload identity federation → Scope level: Subscription → your MCT subscription → Resource group: `rg-az401-day7` → Service connection name: `sc-az401-day7` → leave *Grant access permission to all pipelines* **unchecked** → Save** ([ARM service connection](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/connect-to-azure?view=azure-devops)).

**PowerShell**
```powershell
# Read the service principal (app) ID behind the new service connection.
$scAppId = az devops service-endpoint list --query "[?name=='$sc'].authorization.parameters.serviceprincipalid | [0]" -o tsv; $scAppId
# Grant only Load Test Contributor, only on the Load Testing resource.
az role assignment create --assignee $scAppId --role "Load Test Contributor" --scope $altId
```

**Ubuntu (bash)**
```bash
# Read the service principal (app) ID behind the new service connection.
SC_APP_ID=$(az devops service-endpoint list --query "[?name=='$SC'].authorization.parameters.serviceprincipalid | [0]" -o tsv); echo "$SC_APP_ID"
# Grant only Load Test Contributor, only on the Load Testing resource.
az role assignment create --assignee "$SC_APP_ID" --role "Load Test Contributor" --scope "$ALT_ID"
```

**Expected result:** a GUID, then a role assignment JSON with `"roleDefinitionName": "Load Test Contributor"` and your resource as `scope` ([az devops service-endpoint](https://learn.microsoft.com/en-us/cli/azure/devops/service-endpoint?view=azure-cli-latest), [role assignment](https://learn.microsoft.com/en-us/cli/azure/role/assignment?view=azure-cli-latest)).
**Common errors:** empty `$scAppId`: copy the **Application (client) ID** from **service connection → Manage App registration** instead. `AADSTS700223`: WIF is disabled in the tenant ([troubleshoot WIF](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/troubleshoot-workload-identity?view=azure-devops)).

#### Step 4: Create the pipeline and watch the quality gate fail

**Goal:** Pipeline `az401-day7-tests` runs from `day7-tests`. The **Test** stage fails on coverage, yet results and coverage are still published.
**Why:** `condition: succeededOrFailed()` documents results exactly when you need them, on failure ([JavaScript pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/ecosystems/customize-javascript?view=azure-devops)).

**PowerShell**
```powershell
# Create the YAML pipeline from the branch without running it yet.
az pipelines create --name $pipe --repository az401-lab --repository-type tfsgit --branch $branch `
  --yml-path day7/azure-pipelines.yml --skip-first-run true
# Queue a run on the lab branch and keep its ID.
$runId = az pipelines run --name $pipe --branch $branch --query id -o tsv; $runId
```

**Ubuntu (bash)**
```bash
# Create the YAML pipeline from the branch without running it yet.
az pipelines create --name "$PIPE" --repository az401-lab --repository-type tfsgit --branch "$BRANCH" \
  --yml-path day7/azure-pipelines.yml --skip-first-run true
# Queue a run on the lab branch and keep its ID.
RUN_ID=$(az pipelines run --name "$PIPE" --branch "$BRANCH" --query id -o tsv); echo "$RUN_ID"
```

([az pipelines](https://learn.microsoft.com/en-us/cli/azure/pipelines?view=azure-cli-latest))

Open the run: **Pipelines → az401-day7-tests → the run**. The first time, a banner says the pipeline **needs permission** to use `sc-az401-day7` and `az401-day7-perf`. Click **View → Permit** for both ([pipeline permissions](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/environments?view=azure-devops)).

**Expected result:** **Test** stage ❌ at *Run tests + coverage gate (c8)* with `ERROR: Coverage for branches (72.72%) does not meet global threshold (80%)`. The **Tests** tab shows **4 passed** in run *Day 7 unit + integration*. The **Code Coverage** tab shows the file drill-down with uncovered lines. **Extensions** shows your Markdown tables. **LoadTest** is *skipped* (its condition needs `succeeded()`).
**Common errors:** `No hosted parallelism has been purchased or granted`: request the free grant ([parallel jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/licensing/concurrent-jobs?view=azure-devops)). `##[error]No test result files matching` = wrong `searchFolder`, or `npm run coverage` failed before tests ran.

#### Step 5: Fix with the Copilot tests, pass the gate, approve and run the load test

**Goal:** Add the edge tests from Lab A, the Test stage passes, the LoadTest stage **waits for your approval**, runs about 3–4 minutes, and passes the fail criteria.
**Why:** It shows a **quality gate** (coverage) and a **release gate** (approval + performance criteria) working in sequence ([approvals and checks](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops), [define test criteria](https://learn.microsoft.com/en-us/azure/load-testing/how-to-define-test-criteria)).

**PowerShell**
```powershell
# Bring back the Copilot-generated edge tests from Lab A, commit and push (the push triggers CI).
Copy-Item "$work/edge-tests/calc.edge.test.js" "$work/ado/day7/test/unit/"
Copy-Item "$work/edge-tests/server.errors.test.js" "$work/ado/day7/test/integration/"
Set-Location "$work/ado"; git add day7/test; git commit -m "Day 7: add edge-case tests (Copilot /tests)"; git push
```

**Ubuntu (bash)**
```bash
# Bring back the Copilot-generated edge tests from Lab A, commit and push (the push triggers CI).
cp "$WORK/edge-tests/calc.edge.test.js" "$WORK/ado/day7/test/unit/"
cp "$WORK/edge-tests/server.errors.test.js" "$WORK/ado/day7/test/integration/"
cd "$WORK/ado" && git add day7/test && git commit -m "Day 7: add edge-case tests (Copilot /tests)" && git push
```

When the run shows **LoadTest: Waiting (1 check pending)**, approve it in the portal (**Review → Approve**), or with REST:

**PowerShell**
```powershell
# Find pending approvals in the project, then approve the one for this run.
$h = @{ Authorization = "Bearer $(az account get-access-token --resource 499b84ac-1321-427f-aa17-267ca6975798 --query accessToken -o tsv)" }
$pending = (Invoke-RestMethod -Uri "https://dev.azure.com/$org/$proj/_apis/pipelines/approvals?state=pending&api-version=7.1" -Headers $h).value; $pending | Select-Object id, status
$body = ConvertTo-Json -InputObject @(@{ approvalId = $pending[0].id; status = "approved"; comment = "Spend OK - run load test" })
Invoke-RestMethod -Method Patch -Uri "https://dev.azure.com/$org/$proj/_apis/pipelines/approvals?api-version=7.1" -Headers $h -ContentType "application/json" -Body $body
```

**Ubuntu (bash)**
```bash
# Find pending approvals in the project, then approve the one for this run.
ADO_TOK=$(az account get-access-token --resource 499b84ac-1321-427f-aa17-267ca6975798 --query accessToken -o tsv)
APPROVAL_ID=$(curl -s -H "Authorization: Bearer $ADO_TOK" "https://dev.azure.com/$ORG/$PROJ/_apis/pipelines/approvals?state=pending&api-version=7.1" | jq -r '.value[0].id'); echo "$APPROVAL_ID"
curl -s -X PATCH -H "Authorization: Bearer $ADO_TOK" -H "Content-Type: application/json" \
  -d "[{\"approvalId\":\"$APPROVAL_ID\",\"status\":\"approved\",\"comment\":\"Spend OK - run load test\"}]" \
  "https://dev.azure.com/$ORG/$PROJ/_apis/pipelines/approvals?api-version=7.1" | jq -r '.[0].status'
```

([REST Approvals - Query](https://learn.microsoft.com/en-us/rest/api/azure/devops/approvalsandchecks/approvals/query?view=azure-devops-rest-7.1), [REST Approvals - Update](https://learn.microsoft.com/en-us/rest/api/azure/devops/approvalsandchecks/approvals/update?view=azure-devops-rest-7.1))

**Expected result:** **Test** ✅ (Tests tab: 7 passed, coverage 100 %). **LoadTest** ✅ after approval, with log line `Load test result: PASSED` and artifact **loadTestResults** (CSV + HTML report). **Portal path:** **Azure Load Testing → alt-az401-day7 → Test runs → ADO <build number>** shows response time and errors. The Code Coverage tab of this run fills in only **after the whole multi-stage run finishes** ([review coverage](https://learn.microsoft.com/en-us/azure/devops/pipelines/test/review-code-coverage-results?view=azure-devops)).
**Common errors:** `AuthorizationFailed ... Microsoft.LoadTestService/loadtests/...` = step 3's role assignment is missing or still propagating. Re-run the stage. `Load test result: FAILED` = a fail criterion fired: check the HTML report. If an approval times out, the stage is **skipped**. Use **Rerun stage** ([approvals](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops)).

#### Step 6: Gate PRs with build validation (and see diff coverage)

**Goal:** A **build-validation** policy on `main` (path filter `/day7/*`) runs the pipeline for PRs. A demo PR shows the build and the **diff-coverage** status.
**Why:** In Azure Repos, PR triggers are implemented by **build validation** ([Azure Repos triggers](https://learn.microsoft.com/en-us/azure/devops/pipelines/repos/azure-repos-git?view=azure-devops)). The path filter keeps unrelated PRs unaffected ([branch policies](https://learn.microsoft.com/en-us/azure/devops/repos/git/branch-policies?view=azure-devops)). The coverage status is **advisory** until you add a status policy ([coverage for PRs](https://learn.microsoft.com/en-us/azure/devops/pipelines/test/codecoverage-for-pullrequests?view=azure-devops)).

**PowerShell**
```powershell
# IDs for the repo and the pipeline definition.
$repoId = az repos show --repository az401-lab --query id -o tsv
$pipeId = az pipelines show --name $pipe --query id -o tsv
# Required (blocking) build validation on main, automatic trigger, result valid 12 h (720 min), only for /day7/* changes.
$policyId = az repos policy build create --repository-id $repoId --branch main --blocking true --enabled true `
  --build-definition-id $pipeId --display-name "Day 7 tests" --manual-queue-only false `
  --queue-on-source-update-only false --valid-duration 720 --path-filter "/day7/*" --query id -o tsv; $policyId
# Open a demo PR from day7-tests to main (you will abandon it in cleanup, never complete it).
$prId = az repos pr create --repository az401-lab --source-branch $branch --target-branch main `
  --title "Day 7 demo: tests + gates (do not merge)" --description "AZ-401 Day 7 build validation demo" --query pullRequestId -o tsv; $prId
```

**Ubuntu (bash)**
```bash
# IDs for the repo and the pipeline definition.
REPO_ID=$(az repos show --repository az401-lab --query id -o tsv)
PIPE_ID=$(az pipelines show --name "$PIPE" --query id -o tsv)
# Required (blocking) build validation on main, automatic trigger, result valid 12 h (720 min), only for /day7/* changes.
POLICY_ID=$(az repos policy build create --repository-id "$REPO_ID" --branch main --blocking true --enabled true \
  --build-definition-id "$PIPE_ID" --display-name "Day 7 tests" --manual-queue-only false \
  --queue-on-source-update-only false --valid-duration 720 --path-filter "/day7/*" --query id -o tsv); echo "$POLICY_ID"
# Open a demo PR from day7-tests to main (you will abandon it in cleanup, never complete it).
PR_ID=$(az repos pr create --repository az401-lab --source-branch "$BRANCH" --target-branch main \
  --title "Day 7 demo: tests + gates (do not merge)" --description "AZ-401 Day 7 build validation demo" --query pullRequestId -o tsv); echo "$PR_ID"
```

([az repos policy build](https://learn.microsoft.com/en-us/cli/azure/repos/policy/build?view=azure-cli-latest), [az repos pr](https://learn.microsoft.com/en-us/cli/azure/repos/pr?view=azure-cli-latest))

**Expected result:** On the PR page, under **Checks**, *Day 7 tests* runs and succeeds. In that PR build, **LoadTest is skipped** (`Build.Reason = PullRequest`), so no VUH are spent. A **code coverage** status (`az401-day7-tests/codecoverage`) and a per-file coverage comment appear. The PR still can't complete because of Day 4's policies (work-item link, reviewers). That's expected, so don't merge.
**Optional (enforce coverage):** **Repos → Branches → main → Branch policies → Status checks → +** → pick `az401-day7-tests/codecoverage` → Required → Path filter `/day7/*` → Save ([coverage for PRs](https://learn.microsoft.com/en-us/azure/devops/pipelines/test/codecoverage-for-pullrequests?view=azure-devops)).
**Common errors:** no PR build: you aren't a Project Administrator, or the PR is a **draft** (drafts don't trigger build validation) ([Azure Repos triggers](https://learn.microsoft.com/en-us/azure/devops/pipelines/repos/azure-repos-git?view=azure-devops)). No coverage status: check the file name `azurepipelines-coverage.yml` at the repo root ([coverage troubleshooting](https://learn.microsoft.com/en-us/azure/devops/pipelines/test/codecoverage-for-pullrequests?view=azure-devops)).

#### Verify Lab C

**PowerShell**
```powershell
# Last three runs: expect the failed gate run, the passed run with the load test, and the PR validation run.
az pipelines runs list --pipeline-ids $pipeId --top 3 --query "[].{id:id, reason:reason, result:result, branch:sourceBranch}" -o table
# The Day 7 build-validation policy on main.
az repos policy list --repository-id $repoId --branch main --query "[?settings.displayName=='Day 7 tests'].{id:id, blocking:isBlocking}" -o table
```

**Ubuntu (bash)**
```bash
# Last three runs: expect the failed gate run, the passed run with the load test, and the PR validation run.
az pipelines runs list --pipeline-ids "$PIPE_ID" --top 3 --query "[].{id:id, reason:reason, result:result, branch:sourceBranch}" -o table
# The Day 7 build-validation policy on main.
az repos policy list --repository-id "$REPO_ID" --branch main --query "[?settings.displayName=='Day 7 tests'].{id:id, blocking:isBlocking}" -o table
```

**Expected result:** `pullRequest/succeeded`, `individualCI/succeeded` (or `manual`), and `manual/failed` rows, plus one blocking policy.

---
### Lab D: GitHub: job summary, required status check, environment reviewer and OIDC load test (45 min, about ₹25)

**Lab-specific prerequisites:** Labs A and B done. Owner of `vijayraavi/az401-lab-app` (public). Variables from the verify block plus `$altId`/`ALT_ID`. You never paste a client secret anywhere: `azure/login@v3` uses **OIDC** ([Azure login with OIDC](https://learn.microsoft.com/en-us/azure/developer/github/connect-from-azure-openid-connect)).

#### Step 1: Put the app, Copilot instructions and the workflow on branch `day7-tests`

**Goal:** Branch `day7-tests` in `az401-lab-app` with `day7/` (app, tests, load test), `.github/instructions/tests.instructions.md` and `.github/workflows/day7-quality.yml`.
**Why:** Actions has no Tests tab, so you **document test results** with a **job summary** and artifacts ([workflow commands: job summary](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-commands)). The job name becomes the **status check** a ruleset can require ([available rules](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets)). The path-specific instructions now match `day7/test/**` for Copilot in this repo ([repository instructions](https://docs.github.com/en/copilot/how-tos/configure-custom-instructions/add-repository-instructions)).

**PowerShell**
```powershell
# Clone the lab repo into the Day 7 folder and create the branch (main stays protected by main-traceability).
Set-Location $work
gh repo clone $ghRepo gh
Set-Location "$work/gh"
git switch -c $branch
# Copy the app WITHOUT the edge tests (they're in $work/edge-tests), so the first run fails the gate.
New-Item -ItemType Directory -Force -Path day7, .github/instructions, .github/workflows | Out-Null
Copy-Item -Recurse -Force "$work/app/src", "$work/app/test", "$work/app/scripts", "$work/app/loadtest" day7/
Copy-Item -Force "$work/app/package.json", "$work/app/package-lock.json", "$work/app/.gitignore" day7/
Copy-Item -Force "$work/app/.github/instructions/tests.instructions.md" .github/instructions/
# Open the workflow file in VS Code; paste the YAML below and save.
code .github/workflows/day7-quality.yml
```

**Ubuntu (bash)**
```bash
# Clone the lab repo into the Day 7 folder and create the branch (main stays protected by main-traceability).
cd "$WORK"
gh repo clone "$GH_REPO" gh
cd "$WORK/gh"
git switch -c "$BRANCH"
# Copy the app WITHOUT the edge tests (they're in $WORK/edge-tests), so the first run fails the gate.
mkdir -p day7 .github/instructions .github/workflows
cp -r "$WORK/app/src" "$WORK/app/test" "$WORK/app/scripts" "$WORK/app/loadtest" day7/
cp "$WORK/app/package.json" "$WORK/app/package-lock.json" "$WORK/app/.gitignore" day7/
cp "$WORK/app/.github/instructions/tests.instructions.md" .github/instructions/
# Open the workflow file in VS Code; paste the YAML below and save.
code .github/workflows/day7-quality.yml
```

`.github/workflows/day7-quality.yml`:
```yaml
# Runs on pushes to the lab branch and on PRs into main, only when Day 7 files change.
name: day7-quality
on:
  push:
    branches: [day7-tests]
    paths: ['day7/**', '.github/workflows/day7-quality.yml']
  pull_request:
    branches: [main]
    paths: ['day7/**', '.github/workflows/day7-quality.yml']

# Least privilege by default: read the repo only.
permissions:
  contents: read

jobs:
  # Quality gate. The job NAME "unit-and-integration" is the status-check context the ruleset requires.
  test:
    name: unit-and-integration
    runs-on: ubuntu-latest
    defaults:
      run:
        working-directory: day7
    steps:
      # Get the code.
      - uses: actions/checkout@v7
      # Node 24 with npm cache keyed on the lock file.
      - uses: actions/setup-node@v7
        with:
          node-version: 24
          cache: npm
          cache-dependency-path: day7/package-lock.json
      # Clean install from package-lock.json.
      - run: npm ci
      # node:test under c8: JUnit + Cobertura; non-zero exit if lines/branches < 80 % (fails the check).
      - name: Run tests + coverage gate (c8)
        run: npm run coverage
      # Document results on the run summary page even when the gate failed.
      - name: Job summary (tests + coverage)
        if: ${{ !cancelled() }}
        run: node scripts/test-summary.js >> "$GITHUB_STEP_SUMMARY"
      # Keep the raw JUnit and Cobertura files for 7 days (reporters/agents can read them later).
      - name: Upload JUnit + Cobertura
        if: ${{ !cancelled() }}
        uses: actions/upload-artifact@v7
        with:
          name: test-results
          path: |
            day7/test-results/junit.xml
            day7/coverage/cobertura-coverage.xml
          retention-days: 7

  # Release gate + performance gate: only after tests pass, only on push (never on PRs), behind the "loadtest" environment.
  load-test:
    name: load-test
    needs: test
    if: github.event_name == 'push'
    runs-on: ubuntu-latest
    environment: loadtest
    # id-token: write lets azure/login request a GitHub OIDC token (no client secret).
    permissions:
      contents: read
      id-token: write
    steps:
      # Get the load-test config and Locust files.
      - uses: actions/checkout@v7
      # Sign in to Azure with OIDC using environment secrets (released only after the reviewer approves).
      - uses: azure/login@v3
        with:
          client-id: ${{ secrets.AZURE_CLIENT_ID }}
          tenant-id: ${{ secrets.AZURE_TENANT_ID }}
          subscription-id: ${{ secrets.AZURE_SUBSCRIPTION_ID }}
      # Create/update the test from the YAML, run it, and fail the job if any fail criterion fires.
      - uses: azure/load-testing@v1
        with:
          loadTestConfigFile: day7/loadtest/day7-loadtest.yaml
          loadTestResource: ${{ vars.ALT_NAME }}
          resourceGroup: ${{ vars.ALT_RG }}
          loadTestRunDescription: GitHub Actions release gate run ${{ github.run_number }}
      # The action writes results to ./loadTest; keep them with the run.
      - uses: actions/upload-artifact@v7
        if: ${{ !cancelled() }}
        with:
          name: loadTestResults
          path: ${{ github.workspace }}/loadTest
          retention-days: 7
```

Sources for the YAML: job summaries ([workflow commands](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-commands)), `permissions`/`environment`/`needs`/`if` ([workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax)), `azure/login` OIDC with `id-token: write` ([Azure login with OIDC](https://learn.microsoft.com/en-us/azure/developer/github/connect-from-azure-openid-connect)), `azure/load-testing@v1` inputs and the `loadTest` results folder ([Azure/load-testing](https://github.com/Azure/load-testing), [CI/CD](https://learn.microsoft.com/en-us/azure/load-testing/how-to-configure-load-test-cicd)), `upload-artifact` `retention-days` ([upload-artifact](https://github.com/actions/upload-artifact)).

Don't push yet. The environment must exist and be protected **before** the first run, because a workflow that references a missing environment creates an **unprotected** one ([managing environments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)).

#### Step 2: Create the `loadtest` environment with a required reviewer and a branch rule

**Goal:** Environment `loadtest`: **required reviewer** = you (self-review allowed, because you're the only reviewer), deployments allowed only from `day7-tests`.
**Why:** *Design quality and release gates*. Required reviewers and deployment branch rules are GitHub's release gates. On Pro they need a **public** repo, which this one is ([deployments and environments](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments)). Environment **secrets are released only after approval** (same source).

**PowerShell**
```powershell
# Your numeric GitHub user ID (reviewers are referenced by ID).
$myId = gh api user --jq .id
# Create/update the environment: you as required reviewer, self-review allowed, custom branch policies on.
$envJson = @{ wait_timer = 0; prevent_self_review = $false; reviewers = @(@{ type = "User"; id = [int64]$myId });
  deployment_branch_policy = @{ protected_branches = $false; custom_branch_policies = $true } } | ConvertTo-Json -Depth 5
$envJson | gh api -X PUT "repos/$ghRepo/environments/$ghEnv" --input -
# Allow deployments to this environment only from the day7-tests branch.
gh api -X POST "repos/$ghRepo/environments/$ghEnv/deployment-branch-policies" -f name=$branch -f type=branch
```

**Ubuntu (bash)**
```bash
# Your numeric GitHub user ID (reviewers are referenced by ID).
MY_ID=$(gh api user --jq .id)
# Create/update the environment: you as required reviewer, self-review allowed, custom branch policies on.
jq -n --argjson id "$MY_ID" '{wait_timer:0, prevent_self_review:false, reviewers:[{type:"User", id:$id}],
  deployment_branch_policy:{protected_branches:false, custom_branch_policies:true}}' \
  | gh api -X PUT "repos/$GH_REPO/environments/$GH_ENV" --input -
# Allow deployments to this environment only from the day7-tests branch.
gh api -X POST "repos/$GH_REPO/environments/$GH_ENV/deployment-branch-policies" -f name="$BRANCH" -f type=branch
```

([REST environments](https://docs.github.com/en/rest/deployments/environments), [REST deployment branch policies](https://docs.github.com/en/rest/deployments/branch-policies))

**Expected result:** JSON with `"name": "loadtest"` and `protection_rules` containing `required_reviewers` and `branch_policy`, then a policy object `"name": "day7-tests"`.
**Portal path:** **Settings → Environments → loadtest**.
**Common errors:** `422 ... reviewers`: the ID must be a number, not your login. Don't tick **Prevent self-review** while you're the only reviewer, or no one can approve.

#### Step 3: Entra app + federated credential (OIDC) + Load Test Contributor + environment secrets

**Goal:** Entra app `app-az401-day7-gh` trusts **only** tokens for `repo:vijayraavi/az401-lab-app:environment:loadtest`, holds **Load Test Contributor** on the resource, and its IDs are stored as **environment** secrets.
**Why:** *Secretless authentication* in Actions. The federated subject for an environment job is `repo:<owner>/<repo>:environment:<name>` ([GitHub OIDC reference](https://docs.github.com/en/actions/reference/security/oidc)), the credential is created with `az ad app federated-credential create` ([Entra: create trust](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation-create-trust)), and Microsoft recommends **environment** secrets for public repos ([Azure login with OIDC](https://learn.microsoft.com/en-us/azure/developer/github/connect-from-azure-openid-connect)). Day 12 goes deeper on WIF.

**PowerShell**
```powershell
# App registration + service principal (no client secret is ever created).
$ghAppId = az ad app create --display-name $ghApp --query appId -o tsv; $ghAppId
$ghSpId = az ad sp create --id $ghAppId --query id -o tsv
# Least privilege: Load Test Contributor on the Load Testing resource only.
az role assignment create --assignee-object-id $ghSpId --assignee-principal-type ServicePrincipal --role "Load Test Contributor" --scope $altId
# Federated credential: trust GitHub's OIDC issuer for jobs that use the "loadtest" environment of this repo only.
Set-Content -Path "$work/fic.json" -Value (@{ name = "az401-lab-app-env-loadtest"; issuer = "https://token.actions.githubusercontent.com";
  subject = "repo:$($ghRepo):environment:$ghEnv"; audiences = @("api://AzureADTokenExchange"); description = "AZ-401 Day 7" } | ConvertTo-Json)
az ad app federated-credential create --id $ghAppId --parameters "$work/fic.json"
# Store the three IDs as ENVIRONMENT secrets (only jobs in "loadtest", after approval, can read them).
gh secret set AZURE_CLIENT_ID --env $ghEnv --body $ghAppId -R $ghRepo
gh secret set AZURE_TENANT_ID --env $ghEnv --body $tenant -R $ghRepo
gh secret set AZURE_SUBSCRIPTION_ID --env $ghEnv --body $sub -R $ghRepo
# Non-secret names as environment variables (read with ${{ vars.* }}).
gh variable set ALT_NAME --env $ghEnv --body $alt -R $ghRepo
gh variable set ALT_RG --env $ghEnv --body $rg -R $ghRepo
```

**Ubuntu (bash)**
```bash
# App registration + service principal (no client secret is ever created).
GH_APP_ID=$(az ad app create --display-name "$GH_APP" --query appId -o tsv); echo "$GH_APP_ID"
GH_SP_ID=$(az ad sp create --id "$GH_APP_ID" --query id -o tsv)
# Least privilege: Load Test Contributor on the Load Testing resource only.
az role assignment create --assignee-object-id "$GH_SP_ID" --assignee-principal-type ServicePrincipal --role "Load Test Contributor" --scope "$ALT_ID"
# Federated credential: trust GitHub's OIDC issuer for jobs that use the "loadtest" environment of this repo only.
jq -n --arg s "repo:$GH_REPO:environment:$GH_ENV" '{name:"az401-lab-app-env-loadtest", issuer:"https://token.actions.githubusercontent.com",
  subject:$s, audiences:["api://AzureADTokenExchange"], description:"AZ-401 Day 7"}' > "$WORK/fic.json"
az ad app federated-credential create --id "$GH_APP_ID" --parameters "$WORK/fic.json"
# Store the three IDs as ENVIRONMENT secrets (only jobs in "loadtest", after approval, can read them).
gh secret set AZURE_CLIENT_ID --env "$GH_ENV" --body "$GH_APP_ID" -R "$GH_REPO"
gh secret set AZURE_TENANT_ID --env "$GH_ENV" --body "$TENANT" -R "$GH_REPO"
gh secret set AZURE_SUBSCRIPTION_ID --env "$GH_ENV" --body "$SUB" -R "$GH_REPO"
# Non-secret names as environment variables (read with ${{ vars.* }}).
gh variable set ALT_NAME --env "$GH_ENV" --body "$ALT" -R "$GH_REPO"
gh variable set ALT_RG --env "$GH_ENV" --body "$RG" -R "$GH_REPO"
```

([az ad app](https://learn.microsoft.com/en-us/cli/azure/ad/app?view=azure-cli-latest), [gh secret set](https://cli.github.com/manual/gh_secret_set), [gh variable set](https://cli.github.com/manual/gh_variable_set))

**Expected result:** an app ID GUID, a role assignment, a federated credential with `"subject": "repo:vijayraavi/az401-lab-app:environment:loadtest"`, and `✓ Set Actions secret … for vijayraavi/az401-lab-app` (×3) plus `✓ Created variable …` (×2).
**Common errors:** `PrincipalNotFound` on the role assignment: the new SP hasn't replicated yet, so wait 30 s and retry (`--assignee-object-id` + principal type avoids the Graph lookup). Later `AADSTS700213: No matching federated identity record found`: the subject doesn't match. It must use `environment:loadtest`, because the job declares `environment: loadtest`.

#### Step 4: Add a ruleset that requires the test check on `main`

**Goal:** Ruleset `day7-quality-gate` on `main` requiring status check **`unit-and-integration`**.
**Why:** *Quality gate* for PRs: **required status checks** must pass before merging. Rulesets **layer** on top of `main-traceability`, so you don't edit Day 4's ruleset ([available rules](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets), [REST rulesets](https://docs.github.com/en/rest/repos/rules)).

**PowerShell**
```powershell
# Branch ruleset: active on main, one rule = required status check "unit-and-integration" (loose, i.e. branch needn't be up to date).
$rs = @{ name = "day7-quality-gate"; target = "branch"; enforcement = "active";
  conditions = @{ ref_name = @{ include = @("refs/heads/main"); exclude = @() } };
  rules = @(@{ type = "required_status_checks"; parameters = @{ strict_required_status_checks_policy = $false;
    required_status_checks = @(@{ context = "unit-and-integration" }) } }) } | ConvertTo-Json -Depth 8
$rulesetId = $rs | gh api -X POST "repos/$ghRepo/rulesets" --input - --jq .id; $rulesetId
```

**Ubuntu (bash)**
```bash
# Branch ruleset: active on main, one rule = required status check "unit-and-integration" (loose, i.e. branch needn't be up to date).
RULESET_ID=$(jq -n '{name:"day7-quality-gate", target:"branch", enforcement:"active",
  conditions:{ref_name:{include:["refs/heads/main"], exclude:[]}},
  rules:[{type:"required_status_checks", parameters:{strict_required_status_checks_policy:false,
    required_status_checks:[{context:"unit-and-integration"}]}}]}' \
  | gh api -X POST "repos/$GH_REPO/rulesets" --input - --jq .id); echo "$RULESET_ID"
```

**Expected result:** a numeric ruleset ID. **Settings → Rules → Rulesets** lists `main-traceability` and `day7-quality-gate`.
**Common errors:** `422 Validation Failed`: check the JSON shape (`rules[].parameters.required_status_checks[].context`). Remember that **every** PR into `main` now needs `unit-and-integration`, and PRs that don't touch `day7/` never get it. Cleanup deletes this ruleset.

#### Step 5: Push, watch the gate fail, fix it, approve the load test

**Goal:** Run 1 fails the coverage gate (job summary shows why). Run 2 passes, waits for your review, then runs the load test.
**Why:** Shows the quality gate, documented results and the release gate end to end ([reviewing deployments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/review-deployments)).

Works in both (inside the `gh` clone):
```bash
# Commit the app, instructions and workflow on the lab branch.
git add .
git commit -m "Day 7: tests, coverage gate, job summary, OIDC load test"
# Push: triggers run 1 (push event).
git push -u origin day7-tests
# Follow the run in the terminal (pick the newest day7-quality run).
gh run watch
```

**Expected result (run 1):** ❌ `unit-and-integration` at *Run tests + coverage gate (c8)*. The run **Summary** page shows your *Test results* (4/4 passed) and *Code coverage* (branches 72.72 %) tables, plus the `test-results` artifact. `load-test` is skipped.

**PowerShell**
```powershell
# Add the Copilot-generated edge tests, commit and push: triggers run 2.
Copy-Item "$work/edge-tests/calc.edge.test.js" "$work/gh/day7/test/unit/"
Copy-Item "$work/edge-tests/server.errors.test.js" "$work/gh/day7/test/integration/"
Set-Location "$work/gh"; git add day7/test; git commit -m "Day 7: add edge-case tests (Copilot /tests)"; git push
# When load-test shows "Waiting", read the run ID and the pending environment ID.
$ghRun = gh run list --workflow day7-quality.yml --branch $branch --limit 1 --json databaseId --jq ".[0].databaseId"
$ghEnvId = gh api "repos/$ghRepo/actions/runs/$ghRun/pending_deployments" --jq ".[0].environment.id"; $ghEnvId
# Approve the deployment (same as "Review deployments → Approve and deploy" in the UI).
gh api -X POST "repos/$ghRepo/actions/runs/$ghRun/pending_deployments" -F "environment_ids[]=$ghEnvId" -f state=approved -f comment="Spend OK - run load test"
```

**Ubuntu (bash)**
```bash
# Add the Copilot-generated edge tests, commit and push: triggers run 2.
cp "$WORK/edge-tests/calc.edge.test.js" "$WORK/gh/day7/test/unit/"
cp "$WORK/edge-tests/server.errors.test.js" "$WORK/gh/day7/test/integration/"
cd "$WORK/gh" && git add day7/test && git commit -m "Day 7: add edge-case tests (Copilot /tests)" && git push
# When load-test shows "Waiting", read the run ID and the pending environment ID.
GH_RUN=$(gh run list --workflow day7-quality.yml --branch "$BRANCH" --limit 1 --json databaseId --jq '.[0].databaseId')
GH_ENV_ID=$(gh api "repos/$GH_REPO/actions/runs/$GH_RUN/pending_deployments" --jq '.[0].environment.id'); echo "$GH_ENV_ID"
# Approve the deployment (same as "Review deployments → Approve and deploy" in the UI).
gh api -X POST "repos/$GH_REPO/actions/runs/$GH_RUN/pending_deployments" -F "environment_ids[]=$GH_ENV_ID" -f state=approved -f comment="Spend OK - run load test"
```

([REST workflow runs: pending deployments](https://docs.github.com/en/rest/actions/workflow-runs))

**Expected result (run 2):** ✅ `unit-and-integration` (7 passed, 100 %). `load-test` shows **Waiting for review** until you approve. Then `azure/login` succeeds with OIDC, the load-test log prints the run summary with the criteria results, the job succeeds, and the `loadTestResults` artifact appears. **Portal path:** **Azure Load Testing → Test runs** lists a second run.
**Common errors:** empty `pending_deployments`: the run hasn't reached the job yet, so wait and retry. `Login failed ... AADSTS70021/700213`: subject mismatch (step 3). `AuthorizationFailed`: the role assignment hasn't propagated, so re-run failed jobs. A job error saying the branch isn't allowed to deploy: the deployment branch policy doesn't match `day7-tests`.

#### Step 6: Open a PR and see the required check

**Goal:** A demo PR into `main` shows **`unit-and-integration` as Required**. The load test doesn't run for PRs.
**Why:** It proves the ruleset gate. `if: github.event_name == 'push'` keeps VUH out of PR validation ([workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax)).

Works in both:
```bash
# Demo PR from day7-tests into main (never merged; closed in cleanup).
gh pr create --base main --head day7-tests --title "Day 7 demo: tests + gates (do not merge)" --body "AZ-401 Day 7 required status check demo"
# Show the PR's checks: unit-and-integration (required, from day7-quality-gate) and require-ab-link (from Day 4).
gh pr checks
```

**Expected result:** `unit-and-integration` ✅ (pull_request run), `load-test` skipped, `require-ab-link` ❌ unless the PR body has an `AB#<id>` link (Day 4). The merge box lists both as required. Leave the PR open for Lab E, then close it in cleanup.
**Common errors:** the check shows *Expected — Waiting for status*: the job name must equal the context exactly (`unit-and-integration`).

#### Verify Lab D

**PowerShell**
```powershell
# Last runs of the Day 7 workflow (expect push failure, push success, pull_request success).
gh run list --workflow day7-quality.yml --limit 3 -R $ghRepo
# Environment protection rules and the Day 7 ruleset.
gh api "repos/$ghRepo/environments/$ghEnv" --jq "[.protection_rules[].type]"
gh api "repos/$ghRepo/rulesets/$rulesetId" --jq "{name, enforcement, checks: [.rules[].parameters.required_status_checks[]?.context]}"
```

**Ubuntu (bash)**
```bash
# Last runs of the Day 7 workflow (expect push failure, push success, pull_request success).
gh run list --workflow day7-quality.yml --limit 3 -R "$GH_REPO"
# Environment protection rules and the Day 7 ruleset.
gh api "repos/$GH_REPO/environments/$GH_ENV" --jq '[.protection_rules[].type]'
gh api "repos/$GH_REPO/rulesets/$RULESET_ID" --jq '{name, enforcement, checks: [.rules[].parameters.required_status_checks[]?.context]}'
```

**Expected result:** three runs as described, `["required_reviewers","branch_policy"]`, and `{"name":"day7-quality-gate","enforcement":"active","checks":["unit-and-integration"]}`.

---

### Lab E (optional): Copilot cloud agent, Agent Merge and MCP to analyse results (15 min)

**Goal:** Use agents to read test results and logs, and see where they stop.
**Why:** *Implement quality and release gates / tests / code coverage by using GitHub Copilot and MCP servers* ([study guide](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/az-401)).

Prompts in VS Code Copilot Chat (agent mode, Day 3 MCP servers):
1. `In Azure DevOps project az401-lab, show the test results of the latest failed run of pipeline az401-day7-tests and explain why the build failed.` → `pipelines_build` / `pipelines_run`, **`testplan_show_test_results_from_build_id`** and `pipelines_build_log` (`get_content`). **Expected:** 4 tests passed, and the failure comes from the c8 branch threshold in the log, not from a test ([remote MCP Server](https://learn.microsoft.com/en-us/azure/devops/mcp-server/remote-mcp-server?view=azure-devops)).
2. `In vijayraavi/az401-lab-app, get the logs of the failed jobs of the first day7-quality run and summarise the cause.` → GitHub MCP **`get_job_logs`** with `failed_only: true` and `run_id`. **Expected:** the same coverage error ([github-mcp-server](https://github.com/github/github-mcp-server)).
3. `Add a branch-validation policy for /day7/* on main in az401-lab.` → **Expected:** the agent says there's no MCP tool for branch policies and proposes the `az repos policy build create` command from Lab C. That's correct, so don't let it guess ([branch policies: AI section](https://learn.microsoft.com/en-us/azure/devops/repos/git/branch-policies?view=azure-devops)).
4. **Agent Merge (Copilot Pro, optional):** on the Lab D PR, click **Watch and fix → Fix failed Actions workflows**. Copilot will try to fix `require-ab-link` or coverage failures, and you review its commits ([Agent Merge](https://docs.github.com/en/copilot/how-tos/copilot-on-github/use-copilot-agents/get-pull-requests-ready-to-merge)). Workflows on Copilot's pushes need **Approve and run workflows** unless an admin disabled that protection ([cloud agent settings](https://docs.github.com/en/copilot/how-tos/use-copilot-agents/cloud-agent/configuring-agent-settings)).
5. **Cloud agent (optional):** in the repo's **Agents** tab, ask: `Add node:test unit tests for any uncovered branch in day7/src and keep coverage ≥ 80 %; follow .github/instructions/tests.instructions.md.` It works in a cloud environment and opens a PR, which your ruleset then gates ([start Copilot sessions](https://docs.github.com/en/copilot/how-tos/use-copilot-agents/cloud-agent/start-copilot-sessions)). Uses your Copilot allowance. Close the PR afterwards.

**Common errors:** testplan tools missing: the `X-MCP-Toolsets` header excludes `testplan` ([remote MCP Server](https://learn.microsoft.com/en-us/azure/devops/mcp-server/remote-mcp-server?view=azure-devops)). The remote server supports only Entra-backed orgs (same source).

---
### Cleanup (run these yourself; this removes only what today's labs created)

Every item below was created by today's labs: the GitHub PR, branch `day7-tests`, environment `loadtest` (with its secrets and variables) and ruleset `day7-quality-gate` in `az401-lab-app`; the Entra app `app-az401-day7-gh`; the ADO PR, build-validation policy *Day 7 tests*, pipeline `az401-day7-tests`, environment `az401-day7-perf`, service connection `sc-az401-day7` and branch `day7-tests` in `az401-lab`; the role assignments; resource group `rg-az401-day7` (storage account + Load Testing resource); and `~/az401-day7`. **Nothing here touches `main`, `main-traceability`, Day 4's policies, the `az401-lab` project or the `az401-lab-app` repo itself.** If you opened new shells, first re-run the verify block and re-read the IDs as shown.

#### Step 1: GitHub: PR, ruleset, environment, branch

**PowerShell**
```powershell
# Close the demo PR without merging (keeps history; deletes nothing else).
gh pr close day7-tests -R $ghRepo --comment "AZ-401 Day 7 demo finished"
# Delete ONLY the Day 7 ruleset (looked up by name); main-traceability stays.
$rulesetId = gh api "repos/$ghRepo/rulesets" --jq '.[] | select(.name=="day7-quality-gate") | .id'
gh api -X DELETE "repos/$ghRepo/rulesets/$rulesetId"
# Delete the loadtest environment: also removes its reviewers, branch policy, secrets and variables.
gh api -X DELETE "repos/$ghRepo/environments/$ghEnv"
# Delete the lab branch on GitHub (main untouched).
Set-Location "$work/gh"; git push origin --delete $branch
```

**Ubuntu (bash)**
```bash
# Close the demo PR without merging (keeps history; deletes nothing else).
gh pr close day7-tests -R "$GH_REPO" --comment "AZ-401 Day 7 demo finished"
# Delete ONLY the Day 7 ruleset (looked up by name); main-traceability stays.
RULESET_ID=$(gh api "repos/$GH_REPO/rulesets" --jq '.[] | select(.name=="day7-quality-gate") | .id')
gh api -X DELETE "repos/$GH_REPO/rulesets/$RULESET_ID"
# Delete the loadtest environment: also removes its reviewers, branch policy, secrets and variables.
gh api -X DELETE "repos/$GH_REPO/environments/$GH_ENV"
# Delete the lab branch on GitHub (main untouched).
cd "$WORK/gh" && git push origin --delete "$BRANCH"
```

Sources: [gh pr close](https://cli.github.com/manual/gh_pr_close), [REST rulesets](https://docs.github.com/en/rest/repos/rules), [deleting an environment](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments). Workflow runs and their artifacts expire on their own (7-day `retention-days`).

#### Step 2: Azure DevOps: PR, policy, pipeline, environment, service connection, branch

**PowerShell**
```powershell
# Abandon the demo PR (find it by source branch).
$prId = az repos pr list --repository az401-lab --source-branch $branch --status active --query "[0].pullRequestId" -o tsv
az repos pr update --id $prId --status abandoned --query status -o tsv
# Delete ONLY the "Day 7 tests" build-validation policy on main.
$repoId = az repos show --repository az401-lab --query id -o tsv
$policyId = az repos policy list --repository-id $repoId --branch main --query "[?settings.displayName=='Day 7 tests'].id | [0]" -o tsv
az repos policy delete --id $policyId --yes
# Delete the pipeline definition (its runs, test results and coverage go with it).
az pipelines delete --id (az pipelines show --name $pipe --query id -o tsv) --yes
# Delete the environment (REST) and the service connection.
$h = @{ Authorization = "Bearer $(az account get-access-token --resource 499b84ac-1321-427f-aa17-267ca6975798 --query accessToken -o tsv)" }
$envId = (Invoke-RestMethod -Uri "https://dev.azure.com/$org/$proj/_apis/distributedtask/environments?name=$adoEnv&api-version=7.1" -Headers $h).value[0].id
Invoke-RestMethod -Method Delete -Uri "https://dev.azure.com/$org/$proj/_apis/distributedtask/environments/$($envId)?api-version=7.1" -Headers $h
az devops service-endpoint delete --id (az devops service-endpoint list --query "[?name=='$sc'].id | [0]" -o tsv) --yes
# Delete the lab branch in Azure Repos (main untouched).
Set-Location "$work/ado"; git push origin --delete $branch
```

**Ubuntu (bash)**
```bash
# Abandon the demo PR (find it by source branch).
PR_ID=$(az repos pr list --repository az401-lab --source-branch "$BRANCH" --status active --query "[0].pullRequestId" -o tsv)
az repos pr update --id "$PR_ID" --status abandoned --query status -o tsv
# Delete ONLY the "Day 7 tests" build-validation policy on main.
REPO_ID=$(az repos show --repository az401-lab --query id -o tsv)
POLICY_ID=$(az repos policy list --repository-id "$REPO_ID" --branch main --query "[?settings.displayName=='Day 7 tests'].id | [0]" -o tsv)
az repos policy delete --id "$POLICY_ID" --yes
# Delete the pipeline definition (its runs, test results and coverage go with it).
az pipelines delete --id "$(az pipelines show --name "$PIPE" --query id -o tsv)" --yes
# Delete the environment (REST) and the service connection.
ADO_TOK=$(az account get-access-token --resource 499b84ac-1321-427f-aa17-267ca6975798 --query accessToken -o tsv)
ENV_ID=$(curl -s -H "Authorization: Bearer $ADO_TOK" "https://dev.azure.com/$ORG/$PROJ/_apis/distributedtask/environments?name=$ADO_ENV&api-version=7.1" | jq -r '.value[0].id')
curl -s -X DELETE -H "Authorization: Bearer $ADO_TOK" "https://dev.azure.com/$ORG/$PROJ/_apis/distributedtask/environments/$ENV_ID?api-version=7.1"
az devops service-endpoint delete --id "$(az devops service-endpoint list --query "[?name=='$SC'].id | [0]" -o tsv)" --yes
# Delete the lab branch in Azure Repos (main untouched).
cd "$WORK/ado" && git push origin --delete "$BRANCH"
```

Sources: [az repos pr](https://learn.microsoft.com/en-us/cli/azure/repos/pr?view=azure-cli-latest), [az repos policy](https://learn.microsoft.com/en-us/cli/azure/repos/policy?view=azure-cli-latest), [az pipelines](https://learn.microsoft.com/en-us/cli/azure/pipelines?view=azure-cli-latest), [REST Environments - Delete](https://learn.microsoft.com/en-us/rest/api/azure/devops/distributedtask/environments/delete?view=azure-devops-rest-7.1), [az devops service-endpoint](https://learn.microsoft.com/en-us/cli/azure/devops/service-endpoint?view=azure-cli-latest). Then check **Microsoft Entra ID → App registrations → All applications** for an app registration that Azure DevOps created for `sc-az401-day7`. If it's still there, delete it in the portal.

#### Step 3: Azure: role assignments, Entra app, resource group

**PowerShell**
```powershell
# IDs of today's resources (re-read in case this is a new shell).
$altId = az load show --name $alt --resource-group $rg --query id -o tsv
$saId = az storage account list --resource-group $rg --query "[0].id" -o tsv
# Remove every role assignment scoped to today's two resources (Load Test Contributor x2, Storage Blob Data Contributor).
az role assignment delete --scope $altId
az role assignment delete --scope $saId
# Delete the GitHub OIDC Entra app (its service principal and federated credential go with it).
az ad app delete --id (az ad app list --display-name $ghApp --query "[0].appId" -o tsv)
# Delete the resource group: storage account (static website) + Load Testing resource (tests and runs). --no-wait returns immediately.
az group delete --name $rg --yes --no-wait
```

**Ubuntu (bash)**
```bash
# IDs of today's resources (re-read in case this is a new shell).
ALT_ID=$(az load show --name "$ALT" --resource-group "$RG" --query id -o tsv)
SA_ID=$(az storage account list --resource-group "$RG" --query "[0].id" -o tsv)
# Remove every role assignment scoped to today's two resources (Load Test Contributor x2, Storage Blob Data Contributor).
az role assignment delete --scope "$ALT_ID"
az role assignment delete --scope "$SA_ID"
# Delete the GitHub OIDC Entra app (its service principal and federated credential go with it).
az ad app delete --id "$(az ad app list --display-name "$GH_APP" --query "[0].appId" -o tsv)"
# Delete the resource group: storage account (static website) + Load Testing resource (tests and runs). --no-wait returns immediately.
az group delete --name "$RG" --yes --no-wait
```

Sources: [az role assignment delete](https://learn.microsoft.com/en-us/cli/azure/role/assignment?view=azure-cli-latest), [az ad app delete](https://learn.microsoft.com/en-us/cli/azure/ad/app?view=azure-cli-latest), [az group delete](https://learn.microsoft.com/en-us/cli/azure/group?view=azure-cli-latest). After a few minutes, `az group exists --name rg-az401-day7` (works in both) returns `false`.

#### Step 4: Remove local files

**PowerShell**
```powershell
# Leave the folder, then delete the whole Day 7 tree (app, edge tests, both clones, fic.json, index.html). -Recurse -Force removes .git folders too.
Set-Location ~
Remove-Item -Recurse -Force "$work"
```

**Ubuntu (bash)**
```bash
# Leave the folder, then delete the whole Day 7 tree (app, edge tests, both clones, fic.json, index.html). -r recursive, -f no prompts.
cd ~
rm -rf "$WORK"
```

**Low-cost notes:**
- **Azure Load Testing** has no monthly fee and is billed per VUH. Every run is billed at least **10 VUs × 10 min per engine ≈ 1.67 VUH ≈ ₹24** (Central India retail ₹14.28/VUH, checked 30 Nov 2026). Today's plan is 2 runs (one per CI system), about **₹50**, or ₹75 if you re-run once ([pricing](https://azure.microsoft.com/en-us/pricing/details/app-testing/), [Retail Prices API](https://prices.azure.com/api/retail/prices?currencyCode='INR'&$filter=serviceName%20eq%20'Azure%20App%20Testing'%20and%20armRegionName%20eq%20'centralindia')). Because of the minimum, a 2-minute run costs the same as a 10-minute run, so keep `engineInstances: 1` and **gate runs behind approvals** (as today) instead of running on every PR.
- **Storage static website** (Standard_LRS, a few KB, a few hundred requests): well under ₹5 for the day ([Blob pricing](https://azure.microsoft.com/en-us/pricing/details/storage/blobs/)).
- **Azure Pipelines**: the Microsoft-hosted free grant covers today's 3–4 runs ([parallel jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/licensing/concurrent-jobs?view=azure-devops)). **GitHub Actions**: standard runners are free in public repos ([Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions)). Short `retention-days` keeps artifact storage tiny.
- **Copilot**: `/tests` in VS Code is part of Copilot Pro. Cloud agent / Agent Merge sessions draw on your monthly allowance ([Copilot on GitHub.com](https://docs.github.com/en/copilot/concepts/agents/cloud-agent/about-cloud-agent)).
- **Today's total: about ₹50–80**, well inside the ₹8,000 cap. Deleting `rg-az401-day7` stops all Azure charges.

---

## 3. Key takeaways

- **Strategy:** local (hooks) → unit (every PR) → integration (every PR, often same job) → load (after deploy, behind a release gate). Split large suites with `strategy: parallel` + `System.JobPositionInPhase` / `--test-shard`. TIA and system flaky detection are **VSTest**-centric.
- **Azure Pipelines results:** `PublishTestResults@2` (JUnit default, also NUnit, VSTest/TRX, XUnit, CTest) with `condition: succeededOrFailed()` and `failTaskOnFailedTests` / `failTaskOnMissingResultsFile`. The Tests tab gets fully formed results. Inferred results are limited.
- **Coverage:** `PublishCodeCoverageResults@2` (v1 deprecated) for Cobertura/JaCoCo/…. In multi-stage runs the Code Coverage tab fills **after the whole run**. **Diff coverage** via `azurepipelines-coverage.yml` (default 70 %) is advisory until you add a `…/codecoverage` status policy, and works on **Azure Repos only**. GitHub: **job summary + artifacts**, a threshold that fails the job + **required status check**. Code Quality coverage is preview and **Team/GHEC only**.
- **Gates:** ADO = branch policies (build validation with path filter/expiration, status checks) + **checks on resources** (not in YAML; order static → pre-approval → dynamic → post-approval → exclusive lock). GitHub = **rulesets** (required status checks, deployments, code scanning/quality) + **environments** (≤6 required reviewers, one suffices; wait timer; branch/tag rules; custom protection rules in preview). On Pro, reviewers and timers need a **public** repo.
- **Load tests:** Azure Load Testing config YAML + **fail criteria** = performance gate. `azure/load-testing@v1` (GitHub), `AzureLoadTest@1` (Marketplace) or `AzureCLI@2` + `az load` (ADO). Identity needs **Load Test Contributor**. Use OIDC/WIF, never secrets. VUH billing with a per-run minimum.
- **Copilot + MCP:** `/tests`, `/fixTestFailure`, custom instructions (`applyTo`) for test conventions. The cloud agent's PR workflows need **Approve and run** by default. **Agent Merge** fixes failed workflows but doesn't bypass rules. ADO MCP `testplan_show_test_results_from_build_id` / `testplan_test_run` and GitHub MCP `get_job_logs failed_only` explain failures. There are no MCP tools for branch policies, so humans and the portal/CLI own the gates.

---

## Sources

- AZ-401 study guide: https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/az-401
- Azure Pipelines testing: PublishTestResults@2 https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/publish-test-results-v2?view=azure-pipelines · PublishCodeCoverageResults@2 https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/publish-code-coverage-results-v2?view=azure-pipelines · v1 (deprecation note) https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/publish-code-coverage-results-v1?view=azure-pipelines · review test results https://learn.microsoft.com/en-us/azure/devops/pipelines/test/review-continuous-test-results-after-build?view=azure-devops · review code coverage / diff coverage https://learn.microsoft.com/en-us/azure/devops/pipelines/test/review-code-coverage-results?view=azure-devops and https://learn.microsoft.com/en-us/azure/devops/pipelines/test/codecoverage-for-pullrequests?view=azure-devops · JavaScript pipelines https://learn.microsoft.com/en-us/azure/devops/pipelines/ecosystems/customize-javascript?view=azure-devops · parallel testing https://learn.microsoft.com/en-us/azure/devops/pipelines/test/parallel-testing-any-test-runner?view=azure-devops and https://learn.microsoft.com/en-us/azure/devops/pipelines/test/parallel-testing-vstest?view=azure-devops · TIA https://learn.microsoft.com/en-us/azure/devops/pipelines/test/test-impact-analysis?view=azure-devops · flaky tests https://learn.microsoft.com/en-us/azure/devops/pipelines/test/flaky-test-management?view=azure-devops · logging commands https://learn.microsoft.com/en-us/azure/devops/pipelines/scripts/logging-commands?view=azure-devops
- Azure Pipelines gates: approvals and checks https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops · environments https://learn.microsoft.com/en-us/azure/devops/pipelines/process/environments?view=azure-devops · deployment jobs https://learn.microsoft.com/en-us/azure/devops/pipelines/process/deployment-jobs?view=azure-devops · branch policies https://learn.microsoft.com/en-us/azure/devops/repos/git/branch-policies?view=azure-devops · Azure Repos triggers https://learn.microsoft.com/en-us/azure/devops/pipelines/repos/azure-repos-git?view=azure-devops · REST approvals https://learn.microsoft.com/en-us/rest/api/azure/devops/approvalsandchecks/approvals/update?view=azure-devops-rest-7.1 · REST check configurations https://learn.microsoft.com/en-us/rest/api/azure/devops/approvalsandchecks/check-configurations/list?view=azure-devops-rest-7.1 · REST environments https://learn.microsoft.com/en-us/rest/api/azure/devops/distributedtask/environments/add?view=azure-devops-rest-7.1 · ARM service connection (WIF) https://learn.microsoft.com/en-us/azure/devops/pipelines/library/connect-to-azure?view=azure-devops · WIF task support https://learn.microsoft.com/en-us/azure/devops/pipelines/release/troubleshoot-workload-identity?view=azure-devops · az repos policy build https://learn.microsoft.com/en-us/cli/azure/repos/policy/build?view=azure-cli-latest
- Azure Load Testing: CI/CD https://learn.microsoft.com/en-us/azure/load-testing/how-to-configure-load-test-cicd · test config YAML https://learn.microsoft.com/en-us/azure/load-testing/reference-test-config-yaml · fail criteria https://learn.microsoft.com/en-us/azure/load-testing/how-to-define-test-criteria · Locust quickstart https://learn.microsoft.com/en-us/azure/load-testing/quickstart-create-run-load-test-with-locust · roles https://learn.microsoft.com/en-us/azure/load-testing/how-to-assign-roles · limits https://learn.microsoft.com/en-us/azure/load-testing/resource-limits-quotas-capacity · AzureLoadTest@1 https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/azure-load-test-v1?view=azure-pipelines · azure/load-testing https://github.com/Azure/load-testing · az load https://learn.microsoft.com/en-us/cli/azure/load?view=azure-cli-latest · az load test-run https://learn.microsoft.com/en-us/cli/azure/load/test-run?view=azure-cli-latest · pricing https://azure.microsoft.com/en-us/pricing/details/app-testing/ · minimum usage https://techcommunity.microsoft.com/blog/appsonazureblog/minimum-usage-in-azure-app-testing/4490658 · fee removal https://techcommunity.microsoft.com/blog/appsonazureblog/azure-load-testing-celebrates-two-years-with-two-exciting-announcements/4389751
- GitHub: deployments and environments https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments · managing environments https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments · reviewing deployments https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/review-deployments · custom protection rules https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/create-custom-protection-rules · available rules (rulesets) https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets · REST rulesets https://docs.github.com/en/rest/repos/rules · REST environments https://docs.github.com/en/rest/deployments/environments · workflow commands (job summaries) https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-commands · OIDC reference https://docs.github.com/en/actions/reference/security/oidc · Azure login with OIDC https://learn.microsoft.com/en-us/azure/developer/github/connect-from-azure-openid-connect · Entra federated credential https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation-create-trust · Code Quality coverage https://docs.github.com/en/code-security/how-tos/maintain-quality-code/set-up-code-coverage and https://docs.github.com/en/code-security/reference/code-quality/code-coverage · changelogs https://github.blog/changelog/2026-05-26-code-coverage-in-pull-requests-is-now-in-public-preview/ and https://github.blog/changelog/2026-11-23-code-coverage-uploads-now-flag-invalid-report-formats/ · dorny/test-reporter https://github.com/dorny/test-reporter
- Copilot: cheat sheet https://docs.github.com/en/copilot/reference/cheat-sheet · writing tests https://docs.github.com/en/copilot/tutorials/write-tests · repository custom instructions https://docs.github.com/en/copilot/how-tos/configure-custom-instructions/add-repository-instructions · Copilot on GitHub.com / cloud agent https://docs.github.com/en/copilot/concepts/agents/cloud-agent/about-cloud-agent · agent environment https://docs.github.com/en/copilot/how-tos/use-copilot-agents/cloud-agent/customize-the-agent-environment · cloud agent settings https://docs.github.com/en/copilot/how-tos/use-copilot-agents/cloud-agent/configuring-agent-settings · Agent Merge https://docs.github.com/en/copilot/how-tos/copilot-on-github/use-copilot-agents/get-pull-requests-ready-to-merge · MCP for cloud agent https://docs.github.com/en/copilot/how-tos/use-copilot-agents/cloud-agent/extend-cloud-agent-with-mcp
- MCP: Azure DevOps remote MCP Server https://learn.microsoft.com/en-us/azure/devops/mcp-server/remote-mcp-server?view=azure-devops · azure-devops-mcp https://github.com/microsoft/azure-devops-mcp · github-mcp-server https://github.com/github/github-mcp-server
- Tools: Node.js test runner https://nodejs.org/api/test.html · c8 https://github.com/bcoe/c8 · Locust configuration https://docs.locust.io/en/stable/configuration.html · Microsoft.Testing.Platform reporting https://devblogs.microsoft.com/dotnet/microsoft-testing-platform-reporting/
