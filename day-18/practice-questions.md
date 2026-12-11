# Day 18 Practice Questions (exam style, weak-area re-test)

These five re-test the Day 17 weak areas with **new** scenarios (the mocks already used the obvious versions).

### Q1
You automate an Azure Resource Manager service connection that uses **workload identity federation** with a user-assigned managed identity. Which order of steps works?

- **A.** Create the federated credential with subject `sc://org/project/name` → create the identity → create the service connection with `creationMode: Automatic` → assign a role.
- **B.** Create the identity → create the service connection with `creationMode: Manual` → create the federated credential with the connection's generated **issuer and subject** → assign an Azure role to the identity.
- **C.** Create the service connection with `az devops service-endpoint azurerm create` → add a client secret → assign a role.
- **D.** Assign a role → create the federated credential with issuer `https://token.actions.githubusercontent.com` → create the service connection.

**Answer: B.** The federated credential can only be created after the service connection exists, because it must use the issuer and subject that Azure DevOps generates (Entra issuer by default). The role assignment on the identity is what grants access. A uses the old `sc://` subject format that belongs to the deprecated `vstoken.dev.azure.com` issuer (it retires 1 Jul 2027), and `creationMode: Automatic` isn't supported for non-user principals. C: `azurerm create` only supports a secret or certificate. D: that's GitHub's issuer. Sources: [automate WIF service connections](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/automate-service-connections?view=azure-devops), [connect to Azure](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/connect-to-azure?view=azure-devops), [az devops service-endpoint azurerm](https://learn.microsoft.com/en-us/cli/azure/devops/service-endpoint/azurerm?view=azure-cli-latest).

### Q2
Two rulesets target `main` in a repository in a **GitHub Enterprise Cloud** organization (Evaluate mode needs Enterprise). Ruleset **Core** is **Active** and requires **1** approving review. Ruleset **Strict** is in **Evaluate** mode and requires **2** approving reviews. How many approvals must a pull request into `main` have before it can merge?

- **A.** 0
- **B.** 1
- **C.** 2
- **D.** 3

**Answer: B.** Only **active** rulesets enforce rules; **Evaluate** mode lets you "test the effects … without impacting contributors" (results appear in rule insights), and the "Get rules for a branch" API doesn't even return rules from evaluate or disabled rulesets. Among active rulesets the most restrictive version would win, but there's only one active `pull_request` rule here. C would be right if **Strict** were Active. Sources: [creating rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/creating-rulesets-for-a-repository), [about rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets), [REST: rules](https://docs.github.com/en/rest/repos/rules).

### Q3
A developer commits `Fixes AB#310` on `feature/cart` and merges it by pull request into `release/2026.12`. The repository's default branch is `main`. The Azure Boards app is connected. What happens to work item 310?

- **A.** It's linked to the commit and moves to the Resolved/Done state.
- **B.** It's **linked** to the commit, but its **state doesn't change**, because transitions happen only when the change merges into the **default branch**.
- **C.** Nothing; `Fixes` keywords break the link.
- **D.** It's closed and the release branch is tagged.

**Answer: B.** `AB#` in a commit message creates the link. State keywords such as `Fixes` take effect only when the commit or PR is merged into the **default branch**. Sources: [link GitHub to Boards](https://learn.microsoft.com/en-us/azure/devops/boards/github/link-to-from-github?view=azure-devops).

### Q4
Table `TestRuns` has columns `CommitSha`, `TestName`, `Outcome` (`Passed`/`Failed`) and one row per test per run. You need tests that are **flaky** (they both failed and passed on the same commit), not tests that always fail. Which query should you use?

- **A.** `TestRuns | where Outcome == "Failed" | summarize count() by TestName | top 10 by count_`
- **B.** `TestRuns | summarize Outcomes = make_set(Outcome) by TestName, CommitSha | where set_has_element(Outcomes, "Passed") and set_has_element(Outcomes, "Failed") | distinct TestName`
- **C.** `TestRuns | summarize dcount(CommitSha) by TestName`
- **D.** `TestRuns | where Outcome == "Passed" | distinct TestName`

**Answer: B.** Grouping by test **and commit** and checking that the set of outcomes holds both values isolates flaky behaviour on identical code. A ranks failures, so a test that always fails (a real defect) tops the list. You ran this pattern in Lab C (F1). Sources: [make_set()](https://learn.microsoft.com/en-us/kusto/query/make-set-aggregation-function?view=microsoft-fabric), [set_has_element()](https://learn.microsoft.com/en-us/kusto/query/set-has-element-function?view=microsoft-fabric), [AZ-401 study guide: "Monitor pipeline health, including failure rate, duration, and flaky tests"](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/az-401).

### Q5
In Azure Repos, `main` has a required build validation policy. A branch folder policy with `--branch-match-type prefix` on `release/` requires **two** reviewers. You open a pull request from `main` into `release/2026.12`. Which policies are evaluated?

- **A.** The build validation policy from `main` only.
- **B.** The **two-reviewer** policy from `release/` only, because policies are evaluated against the PR's **target** branch.
- **C.** Both, because policies from the source and target branches combine.
- **D.** None, because pull requests into release branches skip policies.

**Answer: B.** Branch policies belong to the branch a PR merges **into**; the prefix (folder) scope makes the `release/` policy apply to `release/2026.12`. The source branch's policies (here `main`'s build validation) don't apply to this PR. Lab A Step A5 proves the same rule with `day18-target`. Sources: [branch policies](https://learn.microsoft.com/en-us/azure/devops/repos/git/branch-policies?view=azure-devops), [az repos policy approver-count](https://learn.microsoft.com/en-us/cli/azure/repos/policy/approver-count?view=azure-cli-latest).
