# Day 7 Cheat Sheet: Testing strategy & quality/release gates: test tasks, test results, code coverage, approvals/checks, required status checks, Azure Load Testing, Copilot + MCP (Domain: Pipelines)

**Testing strategy** ([study guide](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/az-401), [JavaScript pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/ecosystems/customize-javascript?view=azure-devops), [Load Testing CI/CD](https://learn.microsoft.com/en-us/azure/load-testing/how-to-configure-load-test-cicd))
- **Local** (pre-push, fast) → **unit** (every PR, gate) → **integration** (PR/CI, real dependencies) → **load** (after deploy, before prod, costs money, so put an approval in front of it).
- Fail fast and cheap first. Put expensive suites behind `condition:` / `if:` (skip on PRs) and an environment approval.

**Azure Pipelines test tasks** ([PublishTestResults@2](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/publish-test-results-v2?view=azure-pipelines), [PublishCodeCoverageResults@2](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/publish-code-coverage-results-v2?view=azure-pipelines), [diff coverage](https://learn.microsoft.com/en-us/azure/devops/pipelines/test/codecoverage-for-pullrequests?view=azure-devops), [review coverage](https://learn.microsoft.com/en-us/azure/devops/pipelines/test/review-code-coverage-results?view=azure-devops))
- `PublishTestResults@2`: `testResultsFormat` JUnit (default) | NUnit | VSTest (TRX) | XUnit | CTest. Use `condition: succeededOrFailed()` so failures still publish. `failTaskOnFailedTests` / `failTaskOnMissingResultsFile` default **false**.
- `PublishCodeCoverageResults@2`: `summaryFileLocation` (Cobertura/JaCoCo/.coverage…), `pathToSources`, `failIfCoverageEmpty`. **v1 is deprecated.** Docs list **UseDotNet** as a prerequisite. Multistage pipelines fill the Code Coverage tab only **after the whole run completes**.
- **Diff coverage** on PRs: `azurepipelines-coverage.yml` (default target **70%**). It's advisory until you add a branch **status policy** on `{pipeline}/codecoverage` (Azure Repos only).
- `##vso[task.uploadsummary]file.md` puts Markdown on the run's Extensions tab ([logging commands](https://learn.microsoft.com/en-us/azure/devops/pipelines/scripts/logging-commands?view=azure-devops)).
- Scale: `strategy: parallel: N` + `System.JobPositionInPhase`/`TotalJobsInPhase` slicing ([any runner](https://learn.microsoft.com/en-us/azure/devops/pipelines/test/parallel-testing-any-test-runner?view=azure-devops)). **TIA = VSTest/managed code only** ([TIA](https://learn.microsoft.com/en-us/azure/devops/pipelines/test/test-impact-analysis?view=azure-devops)). Flaky tests: Project settings → Test management ([flaky](https://learn.microsoft.com/en-us/azure/devops/pipelines/test/flaky-test-management?view=azure-devops)).

**GitHub Actions test reporting** ([workflow commands](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-commands), [dorny/test-reporter](https://github.com/dorny/test-reporter), [Code Quality coverage](https://docs.github.com/en/code-security/how-tos/maintain-quality-code/set-up-code-coverage))
- No built-in test-results tab. Use `$GITHUB_STEP_SUMMARY` (job summary), annotations, `upload-artifact@v7`, or `dorny/test-reporter@v3` (`checks: write`).
- Coverage gate = the test tool's threshold (e.g. `c8 --check-coverage --lines 80`) failing the job, plus a **required status check**.
- GitHub Code Quality coverage (`actions/upload-code-coverage@v1`, Cobertura) is in **public preview, Team/GHEC only**, so it isn't on Pro.

**Gates: ADO vs GitHub** ([approvals & checks](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops), [branch policies](https://learn.microsoft.com/en-us/azure/devops/repos/git/branch-policies?view=azure-devops), [GH environments](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments), [rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets))

| | Azure DevOps | GitHub |
|---|---|---|
| PR quality gate | **Build validation** branch policy (path filter, expiry). Drafts don't trigger it | Ruleset **required status checks** (job name = context; strict = branch up to date) |
| Release gate | **Environment checks** (UI/REST, **not YAML**): Approval, Business hours, Invoke REST/Azure Function, Azure Monitor alerts, Branch control, Required template, Exclusive lock | **Environment protection**: required reviewers (≤ 6, 1 approval suffices, prevent self-review), wait timer (≤ 43,200 min), deployment branches/tags, custom rules (preview, ≤ 6) |
| Order | Static checks → pre-check approvals → dynamic checks → post-check approvals → exclusive lock | Rules evaluated before the job starts. Env secrets released **only after approval** |
| Timeout | Approval timeout → stage **skipped** | Wait timer up to 30 days (43,200 min) |
| Plan caveat | n/a | Free/Pro/Team: reviewers + wait timer **public repos only**. Undefined env is auto-created **without** protection |

**Azure Load Testing** ([config YAML](https://learn.microsoft.com/en-us/azure/load-testing/reference-test-config-yaml), [fail criteria](https://learn.microsoft.com/en-us/azure/load-testing/how-to-define-test-criteria), [roles](https://learn.microsoft.com/en-us/azure/load-testing/how-to-assign-roles), [pricing](https://azure.microsoft.com/en-us/pricing/details/app-testing/), [az load test-run](https://learn.microsoft.com/en-us/cli/azure/load/test-run?view=azure-cli-latest))
- Config: `version: v0.1`, `testId`, `testType: URL|JMX|Locust`, `testPlan`, `engineInstances`, `failureCriteria` (e.g. `avg(response_time_ms) > 1000`, `percentage(error) > 5`), `autoStop`.
- CI: GitHub `azure/load-testing@v1` after `azure/login@v3` (OIDC, `id-token: write`). ADO `AzureLoadTest@1` (Marketplace) or `AzureCLI@2` (WIF) + `az load test-run create` → `testResult` PASSED/FAILED.
- Identity needs **Load Test Contributor** on the resource.
- Cost: **$0.15/VUH** (≈ ₹14), no monthly fee. **Minimum per run**: 10 VUs × max(duration, 10 min) per engine ≈ 1.67 VUH ≈ ₹24 ([min usage](https://techcommunity.microsoft.com/blog/appsonazureblog/minimum-usage-in-azure-app-testing/4490658)).

**Identity** ([WIF service connection](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/connect-to-azure?view=azure-devops), [Azure login OIDC](https://learn.microsoft.com/en-us/azure/developer/github/connect-from-azure-openid-connect)): ADO **WIF** ARM service connection. GitHub federated credential subject `repo:OWNER/REPO:environment:NAME`, audience `api://AzureADTokenExchange`. No client secrets.

**Copilot** ([write tests](https://docs.github.com/en/copilot/tutorials/write-tests), [custom instructions](https://docs.github.com/en/copilot/how-tos/configure-custom-instructions/add-repository-instructions), [cloud agent](https://docs.github.com/en/copilot/concepts/agents/cloud-agent/about-cloud-agent), [Agent Merge](https://docs.github.com/en/copilot/how-tos/copilot-on-github/use-copilot-agents/get-pull-requests-ready-to-merge))
- `/tests`, `/fixTestFailure`. `.github/copilot-instructions.md` + `.github/instructions/*.instructions.md` (`applyTo:` glob).
- Cloud agent: `copilot-setup-steps.yml`. Its pushes need **Approve and run workflows** by default. Agent Merge fixes failing checks/conflicts.

**MCP** ([ADO remote MCP](https://learn.microsoft.com/en-us/azure/devops/mcp-server/remote-mcp-server?view=azure-devops), [azure-devops-mcp](https://github.com/microsoft/azure-devops-mcp), [github-mcp-server](https://github.com/github/github-mcp-server)): ADO `testplan_*` tools (plans/suites/cases, `testplan_show_test_results_from_build_id`), `pipelines_build_log`. GitHub `get_job_logs` (`failed_only`), `actions_*`. **No branch-policy tools**, so gates stay in UI/REST/CLI.
