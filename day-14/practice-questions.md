# Day 14 Practice Questions (exam style)

### Q1
Your Azure DevOps project has a Go service in Azure Repos. GitHub Advanced Security for Azure DevOps Code Security is enabled for the repository. You need CodeQL results for the service in the **Security** hub and want the least effort. What should you do?

- **A.** Turn on **CodeQL default setup** for the repository in **Project settings → Repositories → Security**.
- **B.** Add `AdvancedSecurity-Codeql-Init@1` with `languages: go`, build the code (or `AdvancedSecurity-Codeql-Autobuild@1`), then `AdvancedSecurity-Codeql-Analyze@1` to a pipeline.
- **C.** Add `AdvancedSecurity-Dependency-Scanning@1` to the pipeline.
- **D.** Run the Microsoft Security DevOps extension and connect the organization to Defender for Cloud.

**Answer: B.** GHAzDO CodeQL **default setup** supports C#, C/C++, Java, JavaScript/TypeScript, Python, Ruby and Rust, but **not Go or Swift**, so A won't analyze the service. **Advanced setup** supports Go: Init → build/Autobuild → Analyze, and the results publish to Advanced Security. C finds vulnerable **dependencies**, not code flaws. D adds other scanners and a posture view but doesn't produce GHAzDO CodeQL alerts. [GHAzDO code scanning](https://learn.microsoft.com/en-us/azure/devops/repos/security/github-advanced-security-code-scanning?view=azure-devops), [CodeQL Init task](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/advanced-security-codeql-init-v1?view=azure-pipelines)

### Q2
A repository in Azure Repos has hundreds of existing code scanning alerts from GitHub Advanced Security for Azure DevOps. Management wants pull requests to `main` blocked only when they **introduce** new high or critical findings, without fixing the backlog first. What should you configure?

- **A.** A branch policy status check for `AdvancedSecurity/AllHighAndCritical`.
- **B.** A branch policy status check for `AdvancedSecurity/NewHighAndCritical`, together with a build validation policy that runs the scanning pipeline.
- **C.** Push protection with `blockPushes` enabled.
- **D.** A required reviewer policy that adds the security team to every pull request.

**Answer: B.** `NewHighAndCritical` fails only for high/critical alerts that the PR introduces, and it relies on a build validation pipeline that runs the scans on the PR. `AllHighAndCritical` (A) would block every PR because of the existing backlog. Push protection (C) is for secrets, not code findings. D adds manual effort and doesn't detect anything. [Sprint 275 release notes](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/sprint-275-update), [GHAzDO code scanning](https://learn.microsoft.com/en-us/azure/devops/repos/security/github-advanced-security-code-scanning?view=azure-devops)

### Q3
Your organization enables GitHub Advanced Security for Azure DevOps Secret Protection and Code Security on every repository. In the last 90 days, Asha pushed to repositories in two projects of the same organization, and Ravi only commented on pull requests. The organization is billed to a single Azure subscription. How many billable active committers does this add for **each** product?

- **A.** 0. Only users with a Basic + Test Plans license are billed.
- **B.** 1. Asha counts once per product; Ravi isn't a committer.
- **C.** 2. Asha is billed once per project.
- **D.** 2. Both users have access to the repositories.

**Answer: B.** GHAzDO bills per **active committer**: a user whose commit was pushed to an enabled repo in the last **90 days**. Committers are **deduplicated across the Azure subscription** and counted separately per product (Secret Protection and Code Security). Comments and access alone don't count, so Ravi isn't billed. Access level (A) is irrelevant. [GHAzDO billing](https://learn.microsoft.com/en-us/azure/devops/repos/security/github-advanced-security-billing?view=azure-devops)

### Q4
A public GitHub repository already has Dependabot alerts enabled. The team wants pull requests that **add** a dependency with a high-severity vulnerability, or a GPL-3.0 licence, to fail **before merge**. What should you implement?

- **A.** Enable Dependabot security updates.
- **B.** Add a `dependabot.yml` with weekly version updates.
- **C.** Add a workflow that uses `actions/dependency-review-action` with `fail-on-severity: high` and `deny-licenses: GPL-3.0`, and make it a required status check with a ruleset.
- **D.** Enable CodeQL default setup with the extended query suite.

**Answer: C.** Dependency review compares the dependency changes in a PR against the GitHub Advisory Database and licence rules, and can fail the check. A **required** status check (ruleset) blocks the merge. Dependency review is free on public repos. A and B open PRs to **fix or update** packages already in the branch; they don't gate incoming changes. CodeQL (D) analyzes your source code, not dependency advisories or licences. [About dependency review](https://docs.github.com/en/code-security/concepts/supply-chain-security/about-dependency-review), [configure the dependency review action](https://docs.github.com/en/code-security/how-tos/secure-your-supply-chain/manage-your-dependency-security/configuring-the-dependency-review-action)

### Q5
You must onboard an Azure DevOps organization to Microsoft Defender for Cloud DevOps security with **no additional Defender plan cost**, and see exposed secrets and vulnerable open-source dependencies for its repositories in Defender. Which **two** actions are required? Each correct answer presents part of the solution.

- **A.** Create the Azure DevOps connector from **Defender for Cloud → Environment settings** using an account that is a Project Collection Administrator with Basic access, with *Third-party application access via OAuth* turned on.
- **B.** Enable the **Defender CSPM** plan on the subscription.
- **C.** Enable GitHub Advanced Security for Azure DevOps (Secret Protection and Code Security) on the repositories.
- **D.** Deploy the connector to the Central India region.

**Answer: A and C.** The connector is created in Defender for Cloud **Environment settings** with OAuth, which requires a PCA with Basic access and the OAuth policy On. Inventory and posture recommendations are included in **foundational CSPM (free)**. Secret and open-source vulnerability recommendations require **GHAzDO** on the repos, because Defender surfaces GHAzDO findings. Defender CSPM (B) is a paid plan for attack paths, code-to-cloud mapping and PR annotations, which isn't needed here. DevOps connectors are only available in specific regions (for example Central US, West Europe), and **no India region** is listed (D). [Connect Azure DevOps](https://learn.microsoft.com/en-us/azure/defender-for-cloud/quickstart-onboard-devops), [DevOps support](https://learn.microsoft.com/en-us/azure/defender-for-cloud/devops-support)
