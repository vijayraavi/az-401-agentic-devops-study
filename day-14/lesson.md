# Day 14 (Mon 7 Dec 2026): Security and compliance scanning: GitHub Advanced Security (Secret Protection and Code Security), GitHub Advanced Security for Azure DevOps, Dependabot and dependency review, Copilot Autofix, and Microsoft Defender for Cloud DevOps security connectors

**Domain 4: Design and implement a security and compliance plan (15–20%)**
Study-guide bullets covered today ([source](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/az-401)):
- *Automate security and compliance scanning*
  - Design a strategy for security, vulnerability, and compliance scanning
  - Configure dependency scanning, code scanning, and secret scanning by using GitHub Advanced Security for Azure DevOps and GitHub Advanced Security
  - Connect Microsoft Defender for Cloud DevOps Security to other DevOps environments, including Azure DevOps and GitHub

Day 12 removed stored cloud credentials and Day 13 moved the remaining secrets into Key Vault. Today you add the **detective and preventive scanners** that catch what still slips through: secrets in code (secret scanning and push protection), vulnerable open-source packages (Dependabot / dependency scanning / dependency review), and vulnerable code you wrote (CodeQL code scanning, plus third-party tools through SARIF). Then you give the security team **one posture view** across Azure DevOps and GitHub with Microsoft Defender for Cloud DevOps security ([PLAN.md](../PLAN.md)).

Time box: about 3 h 15 min (50 min concepts, about 2 h labs, 25 min cheat sheet + questions).
Lab assets reused: the Entra-backed Azure DevOps organization and project **`az401-lab`** (Day 1), the free Microsoft-hosted parallel job (Day 6), your GitHub account `vijayraavi` with GitHub CLI (Day 1) and your MCT Azure subscription. Today's labs create **new, throwaway** repos (`az401-day14-ghazdo` in Azure Repos, **public** `vijayraavi/az401-day14-scanning` on GitHub), so no existing repo, history or alert list is touched.

> **Cost today (you run everything yourself; nothing was run against your Azure subscription, Azure DevOps org or GitHub account).**
> - **Lab B (GitHub): ₹0.** Secret scanning, push protection, CodeQL code scanning, Copilot Autofix and the dependency review action are free for **public** repositories, and Dependabot alerts are included in all plans ([About GitHub Advanced Security](https://docs.github.com/en/get-started/learning-about-github/about-github-advanced-security), [about dependency review](https://docs.github.com/en/code-security/concepts/supply-chain-security/about-dependency-review)). Standard GitHub-hosted runners are free in public repos ([Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions)).
> - **Lab C (Defender for Cloud): ₹0.** Foundational CSPM is free, and Azure DevOps repositories are onboarded at no extra cost ([CSPM plans](https://learn.microsoft.com/en-us/azure/defender-for-cloud/concept-cloud-security-posture-management), [connect Azure DevOps](https://learn.microsoft.com/en-us/azure/defender-for-cloud/quickstart-onboard-devops)). Don't turn on the paid **Defender CSPM** plan.
> - **Lab A (GitHub Advanced Security for Azure DevOps): paid and optional.** Billing is **per active committer per month**, charged daily to the Azure subscription linked to your Azure DevOps organization ([GHAzDO billing](https://learn.microsoft.com/en-us/azure/devops/repos/security/github-advanced-security-billing?view=azure-devops)). List prices: **Secret Protection $19** and **Code Security $30** per committer per month ([Azure DevOps pricing](https://azure.microsoft.com/en-us/pricing/details/devops/azure-devops-services/)). In INR (Azure retail prices API, read 7 Dec 2026): **₹1,765.27** (Secret Scanning for AzDO Committer) and **₹2,787.26** (Code Scanning for AzDO Committer) per month; the legacy bundled "Advanced Security for AzDO Committer" meter is ₹4,552.53 ([retail prices API](https://learn.microsoft.com/en-us/rest/api/cost-management/retail-prices/azure-retail-prices)). With **one** committer (you) enabled on **one** repo for **one day**, expect roughly **₹59 + ₹93 ≈ ₹150** (best-effort: a 30-day proration of the daily charge). **Blocker:** Azure DevOps can't bill a subscription that has a spending limit, and Visual Studio-style monthly credits can't pay for Azure DevOps ([billing FAQ](https://learn.microsoft.com/en-us/azure/devops/organizations/billing/billing-faq?view=azure-devops)). Your MCT subscription has a ₹8,000 spending limit, so **Step A0** checks this first. If billing isn't possible, do Lab A as a **read-along** (the YAML and REST calls are still exam material).
>
> Expected total: **₹0** for Labs B + C, **about ₹150** if you choose to run Lab A for a day.

> **Note on the exam.** The study guide says most questions cover GA features, with preview features possible if commonly used ([study guide](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/az-401)). Preview items today are marked **(preview)**: Copilot Autofix in Azure DevOps ([configure GHAzDO](https://learn.microsoft.com/en-us/azure/devops/repos/security/configure-github-advanced-security-features?view=azure-devops)), Defender for Cloud agentless code scanning ([agentless code scanning](https://learn.microsoft.com/en-us/azure/defender-for-cloud/agentless-code-scanning)), push protection for AI-detected secrets ([push protection](https://docs.github.com/en/code-security/concepts/secret-security/push-protection)), and the newer secret scanning rulesets and agent features in section 1.8. The `az security security-connector` CLI group is **Preview** ([CLI reference](https://learn.microsoft.com/en-us/cli/azure/security/security-connector?view=azure-cli-latest)).

---

## 1. Concepts

### 1.1 Today's skills on one map

```mermaid
flowchart LR
    R["Day 14<br/>Security scanning"]:::root
    R --> S["SECRET SCANNING<br/>repo history · push protection<br/>bypass · validity checks"]:::secret
    R --> D["DEPENDENCIES<br/>Dependabot alerts / updates<br/>dependency review · ADO dep. scanning"]:::dep
    R --> C["CODE SCANNING<br/>CodeQL default vs advanced<br/>SARIF upload · Autofix"]:::code
    R --> GH["GITHUB<br/>Secret Protection $19<br/>Code Security $30<br/>free on public repos"]:::gh
    R --> ADO["GHAzDO<br/>Azure Repos only · per active<br/>committer · status checks"]:::ado
    R --> MDC["DEFENDER FOR CLOUD<br/>DevOps connectors<br/>foundational CSPM free"]:::mdc
    R --> AG["AGENTS<br/>Copilot agent validation<br/>MCP run_secret_scanning"]:::agent
    classDef root fill:#2d3436,stroke:#fdcb6e,stroke-width:3px,color:#ffffff
    classDef secret fill:#d63031,stroke:#7f1d1d,color:#ffffff
    classDef dep fill:#e17055,stroke:#8a3b26,color:#ffffff
    classDef code fill:#6c5ce7,stroke:#3d2f9e,color:#ffffff
    classDef gh fill:#24292f,stroke:#8b949e,color:#ffffff
    classDef ado fill:#0078d4,stroke:#004e8c,color:#ffffff
    classDef mdc fill:#00b894,stroke:#006b56,color:#ffffff
    classDef agent fill:#00cec9,stroke:#008080,color:#2d3436
```

### 1.2 Designing a scanning strategy: layers from the keyboard to the posture dashboard

The exam skill is *design a strategy*, so think in **layers**. Each layer catches something the previous one missed, and each has a different owner.

```mermaid
flowchart LR
    L1["1 · WHILE CODING<br/>Copilot security review<br/>MCP run_secret_scanning"]:::agent --> L2["2 · AT PUSH<br/>push protection<br/>GitHub + Azure Repos"]:::secret
    L2 --> L3["3 · IN THE PR<br/>dependency review · CodeQL on PR<br/>ADO status checks · PR annotations"]:::pr
    L3 --> L4["4 · DEFAULT BRANCH<br/>scheduled CodeQL · Dependabot alerts<br/>dependency scanning · history scan"]:::code
    L4 --> L5["5 · REMEDIATE<br/>Dependabot security updates<br/>Copilot Autofix · rotate secrets"]:::fix
    L5 --> L6["6 · POSTURE<br/>Defender for Cloud DevOps security<br/>one view across ADO, GitHub, GitLab"]:::mdc
    classDef agent fill:#00cec9,stroke:#008080,color:#2d3436
    classDef secret fill:#d63031,stroke:#7f1d1d,color:#ffffff
    classDef pr fill:#fdcb6e,stroke:#b7791f,color:#2d3436
    classDef code fill:#6c5ce7,stroke:#3d2f9e,color:#ffffff
    classDef fix fill:#e84393,stroke:#8e1f58,color:#ffffff
    classDef mdc fill:#00b894,stroke:#006b56,color:#ffffff
```

| Risk | Prevent (shift left) | Detect | Fix | Sources |
|---|---|---|---|---|
| **Secret in code** | Push protection (GitHub and Azure Repos); MCP / Copilot pre-commit scans | Secret scanning of the whole history; validity checks | Revoke and **rotate** first, then clean history | [push protection](https://docs.github.com/en/code-security/concepts/secret-security/push-protection), [GHAzDO secret scanning](https://learn.microsoft.com/en-us/azure/devops/repos/security/github-advanced-security-secret-scanning?view=azure-devops) |
| **Vulnerable dependency** | **Dependency review action** on PRs (GitHub); `AdvancedSecurity/NewHighAndCritical` status check (Azure DevOps) | Dependabot alerts (GitHub); `AdvancedSecurity-Dependency-Scanning@1` or dependency scanning default setup (Azure DevOps) | Dependabot security updates; Copilot Autofix for dependency alerts in ADO (preview) | [dependency review](https://docs.github.com/en/code-security/concepts/supply-chain-security/about-dependency-review), [Dependabot alerts](https://docs.github.com/en/code-security/concepts/supply-chain-security/about-dependabot-alerts), [GHAzDO dependency scanning](https://learn.microsoft.com/en-us/azure/devops/repos/security/github-advanced-security-dependency-scanning?view=azure-devops) |
| **Vulnerable code** | CodeQL on pull requests; PR annotations / status checks | CodeQL default setup (scheduled + on push) or advanced setup; third-party SARIF | Copilot Autofix / agentic autofix | [code scanning default setup](https://docs.github.com/en/code-security/how-tos/find-and-fix-code-vulnerabilities/configure-code-scanning/configuring-default-setup-for-code-scanning), [GHAzDO code scanning](https://learn.microsoft.com/en-us/azure/devops/repos/security/github-advanced-security-code-scanning?view=azure-devops), [autofix](https://docs.github.com/en/code-security/concepts/code-scanning/copilot-autofix-for-code-scanning) |
| **Insecure DevOps config / IaC** | MSDO extension/action (IaC tools), agentless code scanning (preview) | Defender for Cloud DevOps posture recommendations | Assign owners, PR annotations (Defender CSPM) | [DevOps security support](https://learn.microsoft.com/en-us/azure/defender-for-cloud/devops-support) |
| **Compliance evidence** | Required checks / branch policies | Security overview; Defender recommendations | Track to closed | [configure GHAzDO](https://learn.microsoft.com/en-us/azure/devops/repos/security/configure-github-advanced-security-features?view=azure-devops), [Defender DevOps overview](https://learn.microsoft.com/en-us/azure/defender-for-cloud/defender-for-devops-introduction) |

Design rules you can apply in any scenario question:
1. **Prevent beats detect** for secrets: push protection blocks the leak before it's in history. Once a secret is pushed, assume it's compromised: "invalidate the exposed credential and create a new one", then store it in Key Vault ([GHAzDO secret scanning](https://learn.microsoft.com/en-us/azure/devops/repos/security/github-advanced-security-secret-scanning?view=azure-devops)).
2. **Gate on *new* findings in PRs, scan *everything* on the default branch.** Azure DevOps offers `NewHighAndCritical` (needs a build validation policy) vs `AllHighAndCritical` ([configure GHAzDO](https://learn.microsoft.com/en-us/azure/devops/repos/security/configure-github-advanced-security-features?view=azure-devops)). GitHub's dependency review blocks only the dependencies a PR *introduces* ([about dependency review](https://docs.github.com/en/code-security/concepts/supply-chain-security/about-dependency-review)).
3. **Start with default setup, move to advanced only when needed** (custom build, other branches, other pools, custom queries). Both platforms say this ([GHAzDO code scanning](https://learn.microsoft.com/en-us/azure/devops/repos/security/github-advanced-security-code-scanning?view=azure-devops), [default setup](https://docs.github.com/en/code-security/how-tos/find-and-fix-code-vulnerabilities/configure-code-scanning/configuring-default-setup-for-code-scanning)).
4. **Pick the platform-native scanner for the repo's host.** GHAzDO works only with **Azure Repos** Git repos on Azure DevOps Services. For GitHub repos (even when built by Azure Pipelines), use GitHub Advanced Security ([configure GHAzDO](https://learn.microsoft.com/en-us/azure/devops/repos/security/configure-github-advanced-security-features?view=azure-devops)).
5. **Centralise posture, not tooling.** Defender for Cloud doesn't replace GHAS/GHAzDO; it *ingests* their findings (secrets and dependency recommendations require GHAS / GHAzDO) and adds DevOps configuration posture ([DevOps security support](https://learn.microsoft.com/en-us/azure/defender-for-cloud/devops-support)).

### 1.3 GitHub Advanced Security on GitHub: Secret Protection and Code Security

**Packaging (current).** GitHub sells two products ([About GitHub Advanced Security](https://docs.github.com/en/get-started/learning-about-github/about-github-advanced-security)):
- **GitHub Secret Protection**: secret scanning, push protection, AI-detected secrets, custom patterns, delegated bypass and delegated alert dismissal, security campaigns, security overview.
- **GitHub Code Security**: code scanning (CodeQL or third-party), CodeQL CLI, Copilot Autofix, AI Scan, security campaigns, custom auto-triage rules for Dependabot, **dependency review**, security overview.
- Price: **$19** (Secret Protection) and **$30** (Code Security) per **active committer** per month ([GitHub security plans](https://github.com/security/plans)). You must be on **GitHub Team or Enterprise** to buy them ([About GitHub Advanced Security](https://docs.github.com/en/get-started/learning-about-github/about-github-advanced-security)). Your Copilot Pro personal account can't buy them, but **public repos get the core features free**:

| Feature | Public repo, no license | Private repo, no license | With the product | Source |
|---|---|---|---|---|
| Secret scanning (provider patterns) | ✅ (runs automatically) | ❌ | ✅ | [about secret scanning](https://docs.github.com/en/code-security/concepts/secret-security/about-secret-scanning) |
| Push protection | ✅ | ❌ | ✅ | [About GHAS](https://docs.github.com/en/get-started/learning-about-github/about-github-advanced-security) |
| AI-detected secrets, custom patterns, delegated bypass | ❌ | ❌ | ✅ | [About GHAS](https://docs.github.com/en/get-started/learning-about-github/about-github-advanced-security) |
| Code scanning (CodeQL), CodeQL CLI, Copilot Autofix | ✅ | ❌ | ✅ | [About GHAS](https://docs.github.com/en/get-started/learning-about-github/about-github-advanced-security) |
| **Dependency review action** | ✅ | ❌ | ✅ | [about dependency review](https://docs.github.com/en/code-security/concepts/supply-chain-security/about-dependency-review) |
| Dependency graph, **Dependabot alerts**, Dependabot security/version updates | ✅ (all plans) | ✅ (all plans) | ✅ (+ custom auto-triage rules) | [About GHAS](https://docs.github.com/en/get-started/learning-about-github/about-github-advanced-security), [Dependabot security updates](https://docs.github.com/en/code-security/concepts/supply-chain-security/about-dependabot-security-updates) |
| Security overview, security campaigns | ❌ | ❌ | ✅ (org level) | [About GHAS](https://docs.github.com/en/get-started/learning-about-github/about-github-advanced-security) |

**Secret scanning** ([about secret scanning](https://docs.github.com/en/code-security/concepts/secret-security/about-secret-scanning), [push protection](https://docs.github.com/en/code-security/concepts/secret-security/push-protection)):
- Scans the whole Git history plus issues, PRs, discussions and wikis. **Partner** secrets found in public repos are reported to the provider (who may revoke them) and don't show as repo alerts.
- Push protection can block **partner (provider) patterns**, **generic / non-provider patterns** (private keys, connection strings; enable "non-provider patterns"), **custom patterns**, and **AI-detected generic secrets (preview)**.
- Two kinds: **push protection for users** (on by default, your account, stops you pushing secrets to *any* public repo, no alert unless repo push protection is also on) and **push protection for repositories** (repo/org setting, creates alerts on bypass).
- **Bypass**: anyone with write access can bypass with a reason. *It's used in tests* → closed alert ("used in tests"); *It's a false positive* → closed alert; *I'll fix it later* → **open** alert. Bypasses are audited and emailed. **Delegated bypass** (Secret Protection) turns bypass into a request that reviewers approve.
- New control: a ruleset rule *Require secret scanning alerts are resolved* blocks PR merge while the PR introduces open secret alerts (**preview**, Secret Protection; REST rule type `require_secret_scanning_alert_resolution`) ([changelog 9 Sep 2026](https://github.blog/changelog/2026-09-09-block-pull-requests-with-exposed-secrets-from-merging/)).

**Code scanning** ([default setup](https://docs.github.com/en/code-security/how-tos/find-and-fix-code-vulnerabilities/configure-code-scanning/configuring-default-setup-for-code-scanning), [REST: code scanning](https://docs.github.com/en/rest/code-scanning/code-scanning)):
- **Default setup**: GitHub picks languages, query suite and triggers. It's available when the repo is **public or has Code Security**. REST: `PATCH /repos/{owner}/{repo}/code-scanning/default-setup` with `state: configured`, `query_suite: default|extended`, `threat_model: remote|remote_and_local`, `languages` (`actions, c-cpp, csharp, go, java-kotlin, javascript-typescript, python, ruby, swift`), `runner_type: standard|labeled`.
- **Advanced setup**: your own `codeql.yml` workflow using `github/codeql-action/init|autobuild|analyze@v4` (current major v4; latest 4.39.5) ([codeql-action](https://github.com/github/codeql-action)). Switching to default setup **disables the existing workflow and blocks CodeQL analysis API uploads** ([default setup](https://docs.github.com/en/code-security/how-tos/find-and-fix-code-vulnerabilities/configure-code-scanning/configuring-default-setup-for-code-scanning)).
- **Third-party tools**: upload **SARIF** with `github/codeql-action/upload-sarif@v4` (`sarif_file`, `category` to keep runs apart) or `POST /repos/{owner}/{repo}/code-scanning/sarifs`. The workflow needs `security-events: write` ([REST: code scanning](https://docs.github.com/en/rest/code-scanning/code-scanning)).
- **Copilot Autofix** is on by default for repos that use CodeQL and available to **all public repos**. It suggests one fix per alert that you turn into a PR, and it **doesn't consume AI credits**. **Agentic autofix** assigns alerts to Copilot, which opens a draft PR after validating with CodeQL. It consumes AI credits + Actions minutes, and a personal-account public repo admin can enable it without a Copilot license ([about autofix](https://docs.github.com/en/code-security/concepts/code-scanning/copilot-autofix-for-code-scanning)). REST: `POST …/code-scanning/alerts/{n}/autofix`, then `POST …/autofix/commits` with `target_ref` (the branch must already exist) ([REST: code scanning](https://docs.github.com/en/rest/code-scanning/code-scanning)).

**Supply chain** ([Dependabot alerts](https://docs.github.com/en/code-security/concepts/supply-chain-security/about-dependabot-alerts), [Dependabot security updates](https://docs.github.com/en/code-security/concepts/supply-chain-security/about-dependabot-security-updates), [dependency review](https://docs.github.com/en/code-security/concepts/supply-chain-security/about-dependency-review), [configure the action](https://docs.github.com/en/code-security/how-tos/secure-your-supply-chain/manage-your-dependency-security/configuring-the-dependency-review-action)):
- **Dependency graph** (built from manifests/lockfiles) → **Dependabot alerts** (GitHub Advisory Database match) → **Dependabot security updates** (auto PRs to the minimum patched version, for every alert with a patch, including vulnerable **GitHub Actions**) → **Dependabot version updates** (`.github/dependabot.yml`, keep current even without a CVE). Alerts can be assigned to people, teams or AI agents. Reachability analysis is **preview** (JavaScript/TypeScript).
- **Dependency review** shows the dependency diff of a PR. The **`actions/dependency-review-action`** enforces it as a required check: `fail-on-severity`, `fail-on-scopes`, `allow-licenses` / `deny-licenses` (only one), `deny-packages`, `comment-summary-in-pr`, `warn-only`, `show-patched-versions`. Current major: **v5** (Node 24, released 8 May 2026 UTC; latest v5.0.1), although the docs still show `@v4` ([releases](https://github.com/actions/dependency-review-action/releases)).
- Mnemonic: **Dependabot = after merge (alerts + fix PRs); dependency review = before merge (block the PR).**

**APIs to enable features on a repo** ([REST: repos](https://docs.github.com/en/rest/repos/repos)): `PATCH /repos/{owner}/{repo}` with `security_and_analysis` → `secret_scanning`, `secret_scanning_push_protection`, `secret_scanning_non_provider_patterns`, `secret_scanning_ai_detection`, `secret_scanning_delegated_bypass`, `code_security`, `advanced_security` (bundled only), `dependabot_security_updates`; plus `PUT /repos/{owner}/{repo}/vulnerability-alerts` (Dependabot alerts) and `PUT /repos/{owner}/{repo}/automated-security-fixes` (security updates). At scale, organizations use **security configurations** ([About GHAS](https://docs.github.com/en/get-started/learning-about-github/about-github-advanced-security)).

### 1.4 GitHub Advanced Security for Azure DevOps (GHAzDO)

**What it is.** GHAS features built into **Azure Repos** (Azure DevOps Services, Git repos only): secret scanning push protection, secret scanning of the repo (including history), dependency scanning, and CodeQL code scanning. It's sold as **GitHub Secret Protection for Azure DevOps** and **GitHub Code Security for Azure DevOps**. Older orgs may still see the bundled "Advanced Security" toggle; moving from bundled to standalone is an irreversible support request at subscription level ([configure GHAzDO](https://learn.microsoft.com/en-us/azure/devops/repos/security/configure-github-advanced-security-features?view=azure-devops), [billing](https://learn.microsoft.com/en-us/azure/devops/repos/security/github-advanced-security-billing?view=azure-devops)).

| | Secret Protection for Azure DevOps | Code Security for Azure DevOps |
|---|---|---|
| Features | Push protection, secret scanning alerts + notifications, validity checks, security overview | Dependency alerts (dependency scanning), CodeQL scanning, findings from third-party tools (SARIF), security overview, Copilot Autofix (preview) |
| How it runs | **Service-side**: starts automatically when enabled; push protection only checks pushes **after** enablement; repo scanning includes **history** | **Pipeline-based**: needs `AdvancedSecurity-*` tasks, or **default setup** |
| Price | $19 / committer / month (₹1,765.27) | $30 / committer / month (₹2,787.26) |

Sources: [configure GHAzDO](https://learn.microsoft.com/en-us/azure/devops/repos/security/configure-github-advanced-security-features?view=azure-devops), [Azure DevOps pricing](https://azure.microsoft.com/en-us/pricing/details/devops/azure-devops-services/), [retail prices API](https://learn.microsoft.com/en-us/rest/api/cost-management/retail-prices/azure-retail-prices).

**Enablement and billing** ([configure GHAzDO](https://learn.microsoft.com/en-us/azure/devops/repos/security/configure-github-advanced-security-features?view=azure-devops), [billing](https://learn.microsoft.com/en-us/azure/devops/repos/security/github-advanced-security-billing?view=azure-devops)):
- Enable at the **repository** (Project settings → Repos → Repositories → repo), **project** (Repos → Settings → *Enable all*) or **organization** (Organization settings → Repositories → *Enable all*) level, then select **Begin billing**. *Enable all* only covers **existing** repos. *Automatically enable for new repositories/projects* is a **separate** toggle.
- An **active committer** is anyone in a push in the **last 90 days** (even for old commits) to at least one enabled repo, and must be an org member. Committers are **deduplicated per Azure subscription and per product**. Billing is monthly, with **daily** charges to the Azure subscription linked to the org. The exact count is in **Organization settings → Billing** (previous day). Disabling a repo removes its committers from the count, and alerts are **retained** for re-enablement.
- REST: `PATCH https://advsec.dev.azure.com/{org}/{project}/_apis/management/repositories/{repo}/enablement?api-version=7.2-preview.3` with `secretProtectionFeatures` (`secretProtectionEnabled`, `blockPushes`) and `codeSecurityFeatures` (`codeSecurityEnabled`, `codeQLEnabled` = default setup, `dependencyScanningInjectionEnabled`, `autofixEnabled`, `malwareAlertsEnabled`) ([REST: repo enablement](https://learn.microsoft.com/en-us/rest/api/azure/devops/advancedsecurity/repo-enablement/update?view=azure-devops-rest-7.2)).
- Permissions: **Contributor** to view a repo's alerts, **Project Administrator** to dismiss, **Project Collection Administrators** or *Advanced Security: manage settings* to manage ([configure GHAzDO](https://learn.microsoft.com/en-us/azure/devops/repos/security/configure-github-advanced-security-features?view=azure-devops)).

**Secret scanning in Azure Repos** ([GHAzDO secret scanning](https://learn.microsoft.com/en-us/azure/devops/repos/security/github-advanced-security-secret-scanning?view=azure-devops)):
- Push protection works from the **command line and the web UI**. Paired credentials alert only when both parts are in the same file. Some legacy token formats (for example old Azure Storage key patterns) aren't blocked.
- Blocked? Remove the secret and rewrite history (`git commit --amend`, or `git rebase -i`). A fake/sample value can be prefixed with **`Placeholder`**. To bypass a false positive, put **`skip-secret-scanning:true`** in the commit message; an alert is **still** created. Since Sprint 270, bypasses are in the audit log ([Sprint 270](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/sprint-270-update)).
- **Validity checks** are automatic with Secret Protection (or the bundle) for supported types.

**Dependency scanning** ([GHAzDO dependency scanning](https://learn.microsoft.com/en-us/azure/devops/repos/security/github-advanced-security-dependency-scanning?view=azure-devops), [ecosystems](https://learn.microsoft.com/en-us/azure/devops/repos/security/github-advanced-security-dependency-scanning-ecosystems?view=azure-devops)):
- **Pipeline-based**: run `AdvancedSecurity-Dependency-Scanning@1` (input `directoryExclusionList`), or turn on **dependency scanning default setup** ("Scan for vulnerable dependencies"), which **injects** the task into pipelines that target the default branch (and PR builds into it). Enabling Code Security alone **doesn't** run anything.
- Detects direct and transitive vulnerable components that have a **GitHub-reviewed advisory**. Filter by **scope** (runtime/development) and **EPSS** percentile (since Sprint 280). An alert closes automatically when the component disappears from the latest build. Add a **package restore** step for accurate results (pip: `requirements.txt`/`setup.py`, pip ≥ 22.2 for `pip report`).

**Code scanning** ([GHAzDO code scanning](https://learn.microsoft.com/en-us/azure/devops/repos/security/github-advanced-security-code-scanning?view=azure-devops)):

| | Default setup (GA since Sprint 276) | Advanced setup |
|---|---|---|
| Config | Toggle; no YAML | Tasks in your pipeline: `AdvancedSecurity-Codeql-Init@1` → (your build, or `AdvancedSecurity-Codeql-Autobuild@1`) → `AdvancedSecurity-Codeql-Analyze@1` |
| Languages | Auto-detected: C#, C/C++, Java, JS/TS, Python, Ruby, Rust (**not Go or Swift**) | You list them: `csharp, cpp, go, java, javascript, python, ruby, rust, swift` |
| Branches | Default branch only, **weekly** schedule (an initial run is queued on enablement) | Any branch that triggers the pipeline |
| Build | `none` build mode | `buildtype: None` (interpreted languages + C#, Java, C/C++) or `Manual` |
| Pool / schedule | Org-wide setting: Organization settings → Repositories → *CodeQL default setup configurable options* (Azure Pipelines, self-hosted, or Managed DevOps Pools) | Your pipeline's pool and triggers |

- Other inputs on `Codeql-Init@1`: `querysuite` (`code-scanning`, `security-extended`, `security-experimental`, `security-and-quality`), `enableAutomaticCodeQLInstall` (self-hosted agents), `configfilepath` ([Codeql-Init@1](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/advanced-security-codeql-init-v1?view=azure-pipelines), [Codeql-Autobuild@1](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/advanced-security-codeql-autobuild-v1?view=azure-pipelines)).
- **Third-party SARIF**: `AdvancedSecurity-Publish@1` (`SarifsInputDirectory`, `Category`, `WaitForProcessing`). The category is ignored for CodeQL SARIF ([Publish@1](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/advanced-security-publish-v1?view=azure-pipelines)).
- Requirements: **Marketplace tasks must not be disabled** (Organization settings → Pipelines → Settings → Task restrictions). Self-hosted agents need the `advsec.dev.azure.com` / `governance.dev.azure.com` URLs allowed and .NET 8 for dependency scanning ([configure GHAzDO](https://learn.microsoft.com/en-us/azure/devops/repos/security/configure-github-advanced-security-features?view=azure-devops), [GHAzDO code scanning](https://learn.microsoft.com/en-us/azure/devops/repos/security/github-advanced-security-code-scanning?view=azure-devops)).

**Pull requests** ([configure GHAzDO](https://learn.microsoft.com/en-us/azure/devops/repos/security/configure-github-advanced-security-features?view=azure-devops), [Sprint 275](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/sprint-275-update)):
- **PR annotations** appear automatically when a **build validation policy** runs the dependency/code scanning tasks, after the default and target branches have been scanned.
- **Status checks (GA)**: add a *Status check* branch policy with genre `AdvancedSecurity` and name **`AllHighAndCritical`** (all open high/critical alerts in the repo must be fixed) or **`NewHighAndCritical`** (block only new ones; needs a build validation policy with the scan tasks). Turn on **Wait for Processing** on the analyze/publish tasks. The options appear after the first successful run with Advanced Security tasks.
- The **build service identity can no longer read alerts** for gating (removed 1–15 Jul 2026). Use status checks instead ([Sprint 275](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/sprint-275-update)).

**Copilot Autofix in Azure DevOps (preview)**: agentic remediation for **code scanning and dependency** alerts (not secrets or malware). The Copilot coding agent opens a PR that you review. Enable it per org/project/repo (*Autofix for security alerts*). It consumes **AI credits** billed to the Azure subscription (meter *AI Credit for AzDO GAC*), separate from committer licenses. GitHub-side Copilot budgets **don't** apply ([configure GHAzDO](https://learn.microsoft.com/en-us/azure/devops/repos/security/configure-github-advanced-security-features?view=azure-devops), [billing](https://learn.microsoft.com/en-us/azure/devops/repos/security/github-advanced-security-billing?view=azure-devops), [Sprint 282](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/sprint-282-update)).

**GitHub vs GHAzDO side by side**

| Question | GitHub (GHAS) | Azure DevOps (GHAzDO) |
|---|---|---|
| Where it works | GitHub repos | **Azure Repos** Git only (not GitHub repos built by Azure Pipelines) |
| Billing | GitHub Team/Enterprise license, per active committer; free core features on public repos | Azure subscription linked to the org; per active committer (90 days), daily charges, no spending-limit subscriptions |
| Code scanning | Default setup (Actions) or `codeql-action@v4` workflow | Default setup (Azure Pipelines) or `AdvancedSecurity-Codeql-*` tasks |
| Dependencies | Dependency graph + Dependabot alerts (service-side, all plans) + dependency review action | `AdvancedSecurity-Dependency-Scanning@1` or dependency scanning default setup (pipeline-based) |
| Third-party SARIF | `upload-sarif@v4` (`category`) | `AdvancedSecurity-Publish@1` (`Category`) |
| Bypass push protection | Choose a reason in the CLI URL / web dialog (or a delegated bypass request) | `skip-secret-scanning:true` in the commit message |
| Block PRs | Required checks / rulesets (code scanning results, dependency review, secret alerts rule) | Status check policies `AdvancedSecurity/AllHighAndCritical` / `NewHighAndCritical` |

### 1.5 Microsoft Defender for Cloud DevOps security

```mermaid
flowchart LR
    subgraph SRC["Sources of findings"]
      GHAS["GitHub Advanced Security<br/>secrets · dependencies · CodeQL"]:::gh
      GHAZDO["GHAzDO<br/>secrets · dependencies · CodeQL"]:::ado
      MSDO["MSDO extension / action<br/>IaC · containers"]:::msdo
      AGL["Agentless code scanning<br/>(preview) code · IaC · SBOM"]:::agl
    end
    subgraph CON["Connectors · Microsoft.Security/securityConnectors"]
      CADO["Azure DevOps connector<br/>OAuth · PCA + Basic"]:::ado
      CGH["GitHub connector<br/>GitHub App · org owner"]:::gh
      CGL["GitLab connector"]:::gl
    end
    MDC["DEFENDER FOR CLOUD<br/>DevOps security console<br/>inventory · recommendations · workbook"]:::mdc
    GHAS --> CGH
    GHAZDO --> CADO
    MSDO --> CADO
    MSDO --> CGH
    AGL --> CADO
    AGL --> CGH
    CADO --> MDC
    CGH --> MDC
    CGL --> MDC
    MDC --> CSPM["Defender CSPM (paid)<br/>attack paths · code-to-cloud<br/>PR annotations · SBOM query"]:::paid
    classDef gh fill:#24292f,stroke:#8b949e,color:#ffffff
    classDef ado fill:#0078d4,stroke:#004e8c,color:#ffffff
    classDef msdo fill:#e17055,stroke:#8a3b26,color:#ffffff
    classDef agl fill:#a29bfe,stroke:#5f4bb6,color:#2d3436
    classDef gl fill:#fc6d26,stroke:#a33f0c,color:#ffffff
    classDef mdc fill:#00b894,stroke:#006b56,color:#ffffff
    classDef paid fill:#fdcb6e,stroke:#b7791f,color:#2d3436
```

- **What it gives you**: one console (Defender for Cloud → **DevOps security**) with the inventory of onboarded repos (Azure DevOps, GitHub, GitLab), findings by type (code, secrets, dependency, IaC) and severity, the **Advanced security status** of each repo (On / Off / Partially enabled; ADO and GitHub), PR annotation status (ADO), and **DevOps environment posture recommendations** ([DevOps security overview](https://learn.microsoft.com/en-us/azure/defender-for-cloud/defender-for-devops-introduction)).
- **Free vs paid** ([DevOps security support](https://learn.microsoft.com/en-us/azure/defender-for-cloud/devops-support), [CSPM plans](https://learn.microsoft.com/en-us/azure/defender-for-cloud/concept-cloud-security-posture-management)):

| Capability (Azure DevOps / GitHub) | Foundational CSPM (free) | Defender CSPM (paid) | Needs |
|---|---|---|---|
| Inventory of DevOps resources | ✅ | ✅ | connector |
| DevOps environment misconfiguration recommendations | ✅ | ✅ | connector |
| Code vulnerability recommendations | ✅ | ✅ | agentless code scanning (preview), MSDO, or GHAS / GHAzDO code scanning |
| IaC misconfiguration recommendations | ✅ | ✅ | agentless code scanning (preview) or MSDO |
| **Exposed secrets** recommendations | ✅ | ✅ | **GHAS / GHAzDO** |
| **Open-source vulnerability** recommendations | ✅ | ✅ | **GHAS / GHAzDO** |
| SBOM query, PR annotations (ADO), code-to-cloud mapping, attack paths, cloud security explorer | ❌ | ✅ | Defender CSPM in the same tenant |

- **Permissions to connect** ([DevOps security support](https://learn.microsoft.com/en-us/azure/defender-for-cloud/devops-support), [connect Azure DevOps](https://learn.microsoft.com/en-us/azure/defender-for-cloud/quickstart-onboard-devops), [connect GitHub](https://learn.microsoft.com/en-us/azure/defender-for-cloud/quickstart-onboard-github)):
  - Azure: **Contributor** (or Security Admin) on the subscription. Read-only users get **Security Reader** on the resource group / connector scope.
  - Azure DevOps: **Project Collection Administrator** *and* **Basic** (or Basic + Test Plans) access level (Stakeholder isn't enough), and the org policy **Third-party application access via OAuth = On**.
  - GitHub: **Organization Owner**. You install the Defender for Cloud GitHub App on the organizations (Free, Pro, Team and Enterprise Cloud plans are supported).
- **Behaviour**: the connector is a `Microsoft.Security/securityConnectors` resource. DevOps security regions are Central US, East US, West/North Europe, Sweden Central, UK South, Canada Central, Australia East and East Asia (**no India region**). Only **one** connector per ADO org / GitHub org per tenant. Resources appear in **up to 8 hours**. For ADO, the connector acts **as the authorizing user** (use a dedicated service account in production) and counts against that identity's ADO rate limits. It auto-installs the **Microsoft Defender for DevOps Container Mapping** extension ([connect Azure DevOps](https://learn.microsoft.com/en-us/azure/defender-for-cloud/quickstart-onboard-devops), [DevOps security support](https://learn.microsoft.com/en-us/azure/defender-for-cloud/devops-support)).
- **MSDO** (Microsoft Security DevOps) runs Bandit, BinSkim, Checkov, ESLint, Template Analyzer, Terrascan, Trivy and others in pipelines. Its old **CredScan** secret scanner was deprecated in favour of GHAzDO ([MSDO for Azure DevOps](https://learn.microsoft.com/en-us/azure/defender-for-cloud/azure-devops-extension)).
- **Agentless code scanning (preview)** scans the **default branch** daily through the connectors, with no pipeline changes (Bandit, ESLint, Checkov, Template Analyzer, Trivy, Syft SBOM; repos < 1 GB) ([agentless code scanning](https://learn.microsoft.com/en-us/azure/defender-for-cloud/agentless-code-scanning)).
- **CLI**: `az security security-connector` (**Preview**) can list/show/delete connectors and list onboarded orgs, projects and repos. The OAuth authorization is done in the portal ([CLI reference](https://learn.microsoft.com/en-us/cli/azure/security/security-connector?view=azure-cli-latest)).

### 1.6 Agents and scanning

- **Copilot cloud agent validates its own code** by default: **CodeQL** for code issues, new dependencies checked against the **GitHub Advisory Database** (malware + High/Critical CVEs), and **secret scanning**. It **doesn't need** a Secret Protection / Code Security / GHAS license, and admins can turn individual tools off ([risks and mitigations](https://docs.github.com/en/copilot/concepts/agents/cloud-agent/risks-and-mitigations)).
- **GitHub MCP server secret scanning** (GA 5 May 2026): the remote server's **`run_secret_scanning`** tool scans content or diffs from your agent before you commit. Enable the `secret_protection` toolset **and** add the `run_secret_scanning` tool (headers `X-MCP-Toolsets` / `X-MCP-Tools`). It's **remote server only** and needs **Secret Protection** on the repo. Findings are **ephemeral** (no alerts are stored). The same toolset has `list_secret_scanning_alerts`, `get_secret_scanning_alert` and `update_secret_scanning_alert` ([scan with MCP server](https://docs.github.com/en/code-security/how-tos/use-ghas-with-ai-coding-agents/scan-for-secrets-with-github-mcp-server), [changelog](https://github.blog/changelog/2026-05-05-secret-scanning-with-github-mcp-server-is-now-generally-available/), [github-mcp-server](https://github.com/github/github-mcp-server)).
- **Push protection covers content created through the GitHub MCP server** in public repositories ([push protection](https://docs.github.com/en/code-security/concepts/secret-security/push-protection)).
- **Copilot security review runs secret scanning on demand (preview, 17 Nov 2026)**: Copilot CLI (`/settings aiSecretDetection on`, then `/security-review`), the Copilot app, the SDK, and Copilot code review (repo Settings → Copilot → Code review → Secret scanning). It checks changes, not history, and consumes Secret Protection AI credits ([changelog](https://github.blog/changelog/2026-11-17-secret-scanning-on-demand-for-developers-and-agents/)).
- **Autofix agents**: GitHub agentic autofix and Azure DevOps Copilot Autofix (preview) both open PRs that a **human** reviews. Treat them like any contributor ([about autofix](https://docs.github.com/en/code-security/concepts/code-scanning/copilot-autofix-for-code-scanning), [Sprint 282](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/sprint-282-update)).

### 1.7 Scenario → tool (exam shortcuts)

| Scenario | Pick | Source |
|---|---|---|
| Stop developers pushing a storage key to an **Azure Repos** repo | GHAzDO **Secret Protection** (push protection is on when enabled) | [configure GHAzDO](https://learn.microsoft.com/en-us/azure/devops/repos/security/configure-github-advanced-security-features?view=azure-devops) |
| Block a GitHub PR that adds a package with a **critical** CVE | `actions/dependency-review-action` with `fail-on-severity: critical`, made a **required** check | [configure the action](https://docs.github.com/en/code-security/how-tos/secure-your-supply-chain/manage-your-dependency-security/configuring-the-dependency-review-action) |
| Block an **Azure DevOps** PR only when it introduces *new* high/critical alerts | Status check policy `AdvancedSecurity/NewHighAndCritical` + build validation with scan tasks | [configure GHAzDO](https://learn.microsoft.com/en-us/azure/devops/repos/security/configure-github-advanced-security-features?view=azure-devops) |
| Fastest CodeQL for a Python repo, no YAML | **Default setup** (either platform) | [GHAzDO code scanning](https://learn.microsoft.com/en-us/azure/devops/repos/security/github-advanced-security-code-scanning?view=azure-devops) |
| CodeQL for **Go/Swift** in Azure Repos, or feature branches, or a custom pool | **Advanced setup** (tasks) | [GHAzDO code scanning](https://learn.microsoft.com/en-us/azure/devops/repos/security/github-advanced-security-code-scanning?view=azure-devops) |
| Show Checkov / Bandit / Trivy findings next to CodeQL | SARIF → `upload-sarif@v4` (GitHub) / `AdvancedSecurity-Publish@1` (ADO), with a **category** | [Publish@1](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/advanced-security-publish-v1?view=azure-pipelines), [REST: code scanning](https://docs.github.com/en/rest/code-scanning/code-scanning) |
| Security team wants one view of ADO + GitHub repos, at no cost | Defender for Cloud **DevOps connectors**, foundational CSPM | [DevOps security support](https://learn.microsoft.com/en-us/azure/defender-for-cloud/devops-support) |
| Attack paths from a vulnerable repo to a running container | **Defender CSPM** (paid) + MSDO container mapping | [DevOps security support](https://learn.microsoft.com/en-us/azure/defender-for-cloud/devops-support) |
| Reader access to DevOps findings without subscription rights | **Security Reader** on the connector / resource group | [connect Azure DevOps](https://learn.microsoft.com/en-us/azure/defender-for-cloud/quickstart-onboard-devops) |
| Keep Dependabot fix PRs manageable | Grouped security updates; `open-pull-requests-limit` in `dependabot.yml` | [Dependabot security updates](https://docs.github.com/en/code-security/concepts/supply-chain-security/about-dependabot-security-updates) |
| A developer's AI agent should check for secrets before commit | GitHub MCP server `run_secret_scanning` (Secret Protection) / Copilot security review | [scan with MCP server](https://docs.github.com/en/code-security/how-tos/use-ghas-with-ai-coding-agents/scan-for-secrets-with-github-mcp-server) |

### 1.8 What changed recently (teach current features only)

| When (IST) | Change | Source |
|---|---|---|
| 15 Mar 2026 (Sprint 270) | GHAzDO: push-protection bypasses recorded in the audit log | [Sprint 270](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/sprint-270-update) |
| Apr 2026 (Sprint 272) | GHAzDO: CodeQL default setup (preview) | [Sprint 272](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/sprint-272-update) |
| 5 May 2026 | GitHub MCP server secret scanning GA (`run_secret_scanning`) | [changelog](https://github.blog/changelog/2026-05-05-secret-scanning-with-github-mcp-server-is-now-generally-available/) |
| 9 May 2026 (8 May UTC) | `actions/dependency-review-action` **v5** (Node 24) | [releases](https://github.com/actions/dependency-review-action/releases) |
| Jun–Jul 2026 (Sprints 275–276) | GHAzDO: **status checks GA**; build identity alert access removed (1–15 Jul); **CodeQL default setup GA**, C/C++ support, initial run on enablement; Autofix controls | [Sprint 275](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/sprint-275-update), [Sprint 276](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/sprint-276-update) |
| Sep 2026 | GitHub ruleset rule *Require secret scanning alerts are resolved* (preview) | [changelog](https://github.blog/changelog/2026-09-09-block-pull-requests-with-exposed-secrets-from-merging/) |
| Oct 2026 (Sprints 280–281) | GHAzDO: EPSS for dependency alerts; Autofix on an agentic foundation; Autofix for dependency alerts | [Sprint 280](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/sprint-280-update), [Sprint 281](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/sprint-281-update) |
| 9 Nov 2026 | GitHub: secret scanning of Actions workflow logs (preview, GHEC) | [changelog](https://github.blog/changelog/2026-11-09-secret-scanning-detects-secrets-in-github-actions-workflow-logs/) |
| 17 Nov 2026 | Copilot security review runs secret scanning on demand (preview) | [changelog](https://github.blog/changelog/2026-11-17-secret-scanning-on-demand-for-developers-and-agents/) |
| Nov 2026 (Sprint 282) | GHAzDO: **agentic Autofix public preview**, batch-dismiss alerts via REST, security overview metrics GA, pipeline repo-reference requirement for Advanced Security API calls | [Sprint 282](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/sprint-282-update) |

---

## 2. Hands-on labs (about 2 h; Labs B + C ₹0, Lab A optional ≈ ₹150/day)

| Lab | What you build | Where | Cost |
|---|---|---|---|
| 0 | A tiny, **intentionally vulnerable** Flask app (command injection, SQL injection, debug mode) with old pinned packages, used by Labs A and B | your PC | ₹0 |
| A | New Azure Repos repo → billing gate → enable **Secret Protection + Code Security** on that **one** repo → **push protection** demo → YAML pipeline with `AdvancedSecurity-Codeql-Init@1` / `Dependency-Scanning@1` / `Codeql-Analyze@1` + Bandit SARIF via `AdvancedSecurity-Publish@1` → alerts via portal and REST → optional `AdvancedSecurity/NewHighAndCritical` status check → **disable** | Azure DevOps (+ Azure billing) | ≈ ₹150 for one day (optional) |
| B | New **public** GitHub repo → secret scanning + push protection, Dependabot alerts + security updates, **CodeQL default setup** via REST → push protection demo with GitHub's documented dummy token → code scanning alerts + **Copilot Autofix** → Bandit **SARIF upload** with a category → Dependabot alerts/PRs → **dependency review** action blocking a PR | GitHub | ₹0 |
| C | Defender for Cloud: check the plan is **Foundational CSPM (free)** → ADO OAuth policy → **Azure DevOps connector** (portal) → verify with `az security security-connector` → DevOps security console; optional GitHub connector | Azure + Azure DevOps (+ GitHub org) | ₹0 |

**Recommended order:** 0 → **B** (free, fastest feedback) → **C** (needs up to 8 h to populate, so start it early) → **A** (only if Step A0 passes and you accept the cost).

```mermaid
flowchart LR
    Z["0 sample app<br/>app.py + requirements.txt"]:::z
    subgraph LA["Lab A · Azure DevOps (optional, paid)"]
      A0["A0 billing gate"]:::a --> A1["A1 repo + push"]:::a --> A2["A2 enable SP + CS<br/>one repo"]:::a --> A3["A3 push protection"]:::a --> A4["A4 YAML: CodeQL +<br/>dependency + SARIF"]:::a --> A5["A5 alerts · REST"]:::a --> A6["A6 status check<br/>(optional)"]:::a
    end
    subgraph LB["Lab B · GitHub (free)"]
      B1["B1 public repo"]:::b --> B2["B2 enable via REST"]:::b --> B3["B3 push protection"]:::b --> B4["B4 CodeQL + Autofix"]:::b --> B5["B5 SARIF upload"]:::b --> B6["B6 Dependabot"]:::b --> B7["B7 dependency review"]:::b
    end
    subgraph LC["Lab C · Defender for Cloud (free)"]
      C1["C1 plan check + RG"]:::c --> C2["C2 OAuth policy"]:::c --> C3["C3 ADO connector"]:::c --> C4["C4 verify CLI"]:::c --> C5["C5 DevOps console"]:::c
    end
    Z --> A1
    Z --> B1
    A2 -.->|Advanced security status| C5
    classDef z fill:#636e72,stroke:#2d3436,color:#ffffff
    classDef a fill:#0078d4,stroke:#004e8c,color:#ffffff
    classDef b fill:#24292f,stroke:#8b949e,color:#ffffff
    classDef c fill:#00b894,stroke:#006b56,color:#ffffff
```

How to read the commands: every shell block comes in a **PowerShell 7 (pwsh)** and an **Ubuntu (bash)** version, unless it's marked *works in both*. Each command has a comment line above it. YAML is shown once (it's the same on both). Run the blocks in order in **one** shell session, because later steps use the environment variables that earlier steps set.

> **Safety rules for these labs.** The sample app is deliberately insecure: **never run or deploy it**; scanners only read it. The push protection demos use **GitHub's documented dummy token** from [Storing your secrets safely](https://docs.github.com/en/get-started/learning-to-code/storing-your-secrets-safely), never a real credential. The commands build that string from two halves at run time so that this lesson file itself doesn't trip push protection when it's pushed to your public study repo.

---

### Step 0: Create the sample app (both labs, 5 min, ₹0)

**Goal:** one folder with an intentionally vulnerable `app.py` and a `requirements.txt` pinned to old versions with published advisories.
**Why:** *Configure dependency scanning, code scanning, and secret scanning*: you need known findings to see each scanner work. Expected findings: CodeQL `py/command-line-injection`, `py/sql-injection` and `py/flask-debug` (best-effort rule IDs from the CodeQL Python default suite) ([CodeQL queries](https://github.com/github/codeql)); dependency alerts such as Flask 2.2.4 → GHSA-m2qf-hxjv-5gpq / CVE-2023-30861 (high) and urllib3 1.26.17 → several high advisories ([GitHub Advisory Database](https://github.com/advisories)).

**PowerShell**
```powershell
# Work folder for today (both labs use it); Join-Path keeps it portable.
$env:WORK = Join-Path $HOME "az401-day14"; New-Item -ItemType Directory -Force -Path "$env:WORK/app" | Out-Null
# app.py: three deliberate flaws (shell command from user input, string-built SQL, Flask debug mode). Never run it.
@'
"""AZ-401 Day 14 scanning lab: intentionally vulnerable demo app. Do not run or deploy."""
import sqlite3
import subprocess

from flask import Flask, request

app = Flask(__name__)


@app.route("/ping")
def ping():
    host = request.args.get("host", "127.0.0.1")
    # Intentional flaw: user input reaches a shell command.
    out = subprocess.run("ping -c 1 " + host, shell=True, capture_output=True, text=True)
    return out.stdout


@app.route("/user")
def user():
    name = request.args.get("name", "")
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE users (name TEXT)")
    # Intentional flaw: SQL built from user input.
    rows = conn.execute("SELECT name FROM users WHERE name = '" + name + "'").fetchall()
    return {"rows": rows}


if __name__ == "__main__":
    # Intentional flaw: debug mode exposes the Werkzeug debugger.
    app.run(debug=True)
'@ | Set-Content -Path "$env:WORK/app/app.py" -Encoding utf8NoBOM
# requirements.txt: old pins with GitHub-reviewed advisories (Dependabot / dependency scanning will flag them).
@'
Flask==2.2.4
Werkzeug==2.2.3
Jinja2==3.1.2
requests==2.31.0
urllib3==1.26.17
'@ | Set-Content -Path "$env:WORK/app/requirements.txt" -Encoding utf8NoBOM
# README so readers know the repo is a scanning target, not an app.
"# AZ-401 Day 14 scanning lab`n`nIntentionally vulnerable sample for CodeQL, dependency and secret scanning demos. Do not deploy." | Set-Content -Path "$env:WORK/app/README.md" -Encoding utf8NoBOM
# List the three files.
Get-ChildItem "$env:WORK/app" | Select-Object Name, Length
```

**Ubuntu (bash)**
```bash
# Work folder for today (both labs use it).
export WORK="$HOME/az401-day14"; mkdir -p "$WORK/app"
# app.py: three deliberate flaws (shell command from user input, string-built SQL, Flask debug mode). Never run it.
cat > "$WORK/app/app.py" <<'EOF'
"""AZ-401 Day 14 scanning lab: intentionally vulnerable demo app. Do not run or deploy."""
import sqlite3
import subprocess

from flask import Flask, request

app = Flask(__name__)


@app.route("/ping")
def ping():
    host = request.args.get("host", "127.0.0.1")
    # Intentional flaw: user input reaches a shell command.
    out = subprocess.run("ping -c 1 " + host, shell=True, capture_output=True, text=True)
    return out.stdout


@app.route("/user")
def user():
    name = request.args.get("name", "")
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE users (name TEXT)")
    # Intentional flaw: SQL built from user input.
    rows = conn.execute("SELECT name FROM users WHERE name = '" + name + "'").fetchall()
    return {"rows": rows}


if __name__ == "__main__":
    # Intentional flaw: debug mode exposes the Werkzeug debugger.
    app.run(debug=True)
EOF
# requirements.txt: old pins with GitHub-reviewed advisories (Dependabot / dependency scanning will flag them).
printf '%s\n' "Flask==2.2.4" "Werkzeug==2.2.3" "Jinja2==3.1.2" "requests==2.31.0" "urllib3==1.26.17" > "$WORK/app/requirements.txt"
# README so readers know the repo is a scanning target, not an app.
printf '# AZ-401 Day 14 scanning lab\n\nIntentionally vulnerable sample for CodeQL, dependency and secret scanning demos. Do not deploy.\n' > "$WORK/app/README.md"
# List the three files.
ls -l "$WORK/app"
```

**Expected result:** `app.py`, `requirements.txt` and `README.md` in `~/az401-day14/app`.
**Common errors:** in PowerShell, the closing `'@` must be at the **start** of a line; `-Encoding utf8NoBOM` needs PowerShell 7.

---

### Lab A: Azure DevOps: GitHub Advanced Security for Azure DevOps on one repo (push protection, CodeQL, dependency scanning, third-party SARIF, status checks) (45 min, ≈ ₹150 for one day, optional)

#### Lab A prerequisites

**Accounts and plans**

| Item | Needed for |
|---|---|
| Entra-backed Azure DevOps org with project `az401-lab` (Day 1) and the free Microsoft-hosted parallel job (Day 6) | Repo, pipeline |
| **Azure DevOps billing** set up with an Azure subscription that has **no spending limit** (Step A0 checks this). Visual Studio/MCT-style monthly credits can't pay for Azure DevOps | GHAzDO committer charges ([billing FAQ](https://learn.microsoft.com/en-us/azure/devops/organizations/billing/billing-faq?view=azure-devops), [set up billing](https://learn.microsoft.com/en-us/azure/devops/organizations/billing/set-up-billing-for-your-organization-vs?view=azure-devops)) |
| Your user with **Basic** access in the org | Being an active committer; creating pipelines |

**Tools and minimum versions**

| Tool | Minimum | Why |
|---|---|---|
| PowerShell | 7.4 (Windows; 7.7.0 is current) | `pwsh` commands, `utf8NoBOM` |
| Azure CLI | 2.90.0 (2.94.0 is current) | `az repos`, `az pipelines`, `az rest`, Entra tokens |
| `azure-devops` extension | 1.0.x (auto-installs) | `az repos …`, `az pipelines …` |
| Git | 2.40+ (with Git Credential Manager) | Push to Azure Repos |
| VS Code (`code`) | any | Edit the YAML |
| curl + jq (bash only) | curl 8+, jq 1.6+ | REST and JSON in bash |

Sources: [az repos](https://learn.microsoft.com/en-us/cli/azure/repos?view=azure-cli-latest), [az pipelines](https://learn.microsoft.com/en-us/cli/azure/pipelines?view=azure-cli-latest), [Azure CLI releases](https://github.com/Azure/azure-cli/releases), [PowerShell releases](https://github.com/PowerShell/PowerShell/releases).

**Required roles and permissions**

| Where | Role / permission | Why |
|---|---|---|
| Azure DevOps org | **Project Collection Administrators** (or *Advanced Security: manage settings* = Allow) | Enable/disable Secret Protection and Code Security, begin billing ([configure GHAzDO](https://learn.microsoft.com/en-us/azure/devops/repos/security/configure-github-advanced-security-features?view=azure-devops), [permissions](https://learn.microsoft.com/en-us/azure/devops/repos/security/github-advanced-security-permissions?view=azure-devops)) |
| Project `az401-lab` | **Project Administrators** (dismiss alerts, branch policies, create repo/pipeline); **Contributor** is enough to view alerts | Steps A1, A4–A6 |
| Azure subscription linked for billing | **Owner** or **Contributor** on the billing subscription (to view costs) | Cost check ([billing](https://learn.microsoft.com/en-us/azure/devops/repos/security/github-advanced-security-billing?view=azure-devops)) |
| Org pipeline settings | *Disable Marketplace tasks* = **Off** | The `AdvancedSecurity-*` tasks come from the Marketplace ([GHAzDO code scanning](https://learn.microsoft.com/en-us/azure/devops/repos/security/github-advanced-security-code-scanning?view=azure-devops)) |

**Sign-in and defaults**
- `az login` (tenant that backs your Azure DevOps org), then `az devops configure --defaults organization=https://dev.azure.com/<org> project=az401-lab` (in the verify block). `az devops` and the REST calls use your **Entra sign-in** (resource `499b84ac-1321-427f-aa17-267ca6975798`), so no PAT is needed ([Entra tokens with CLI](https://learn.microsoft.com/en-us/azure/devops/cli/entra-tokens?view=azure-devops)).
- Git to Azure Repos uses Git Credential Manager (Entra sign-in), as on Days 10–13.

**Environment variables (Lab A)**

| PowerShell / bash | Value |
|---|---|
| `$env:ORG` / `ORG` | your Azure DevOps org name |
| `$env:PROJ` / `PROJ` | `az401-lab` |
| `$env:WORK` / `WORK` | `~/az401-day14` (Step 0) |
| `$env:ADO_REPO` / `ADO_REPO` | `az401-day14-ghazdo` (new repo, created in Step A1) |
| `$env:PIPE` / `PIPE` | `az401-day14-ghazdo-scan` |
| Set by the steps | `SUB_ID`, `REPO_ID`, `REMOTE_URL`, `PIPE_ID`, `RUN_ID`, `POLICY_ID`, `PR_ID` (+ the token variable `$adoTok` / `ADO_TOK`) |

**Earlier labs this depends on:** Day 1 (org, project, `az devops` defaults), Day 4 (branch policies), Day 6 (hosted job), Day 9 (YAML pipelines), Day 13 (Entra token REST pattern), and Step 0 above.

**Verify prerequisites**

**PowerShell**
```powershell
# Lab A variables. Replace <org> with your Azure DevOps org name.
$env:ORG = "<org>"; $env:PROJ = "az401-lab"; $env:WORK = Join-Path $HOME "az401-day14"; $env:ADO_REPO = "az401-day14-ghazdo"; $env:PIPE = "az401-day14-ghazdo-scan"
# Tool versions: expect PowerShell 7.4+, azure-cli 2.90+, git 2.40+.
$PSVersionTable.PSVersion.ToString(); az version --query '{cli:"azure-cli", devops:extensions."azure-devops"}' -o json; git --version
# Install or upgrade the Azure DevOps extension.
az extension add --name azure-devops --upgrade --only-show-errors
# Azure DevOps defaults, then confirm the project exists and the lab repo name is still free.
az devops configure --defaults organization="https://dev.azure.com/$env:ORG" project=$env:PROJ; az devops project show --project $env:PROJ --query "{name:name, state:state}" -o table; az repos list --query "[?name=='$env:ADO_REPO'].name" -o tsv
# Step 0 files are present.
Get-ChildItem "$env:WORK/app" -Name
```

**Ubuntu (bash)**
```bash
# Lab A variables. Replace <org> with your Azure DevOps org name.
export ORG="<org>" PROJ="az401-lab" WORK="$HOME/az401-day14" ADO_REPO="az401-day14-ghazdo" PIPE="az401-day14-ghazdo-scan"
# Tool versions: expect azure-cli 2.90+, git 2.40+, jq 1.6+.
az version --query '{cli:"azure-cli", devops:extensions."azure-devops"}' -o json; git --version; jq --version
# Install or upgrade the Azure DevOps extension.
az extension add --name azure-devops --upgrade --only-show-errors
# Azure DevOps defaults, then confirm the project exists and the lab repo name is still free.
az devops configure --defaults organization="https://dev.azure.com/$ORG" project="$PROJ"; az devops project show --project "$PROJ" --query "{name:name, state:state}" -o table; az repos list --query "[?name=='$ADO_REPO'].name" -o tsv
# Step 0 files are present.
ls "$WORK/app"
```

**Expected result:** versions at or above the minimums, project `az401-lab` `wellFormed`, an **empty** line for the repo check (name free), and the three Step 0 files.

---

#### Step A0: Billing gate (5 min, ₹0)

**Goal:** confirm Azure DevOps can bill GHAzDO before you enable anything.
**Why:** *Configure … by using GitHub Advanced Security for Azure DevOps*: GHAzDO is billed to the **Azure subscription linked to the org**, and Azure DevOps rejects subscriptions with a **spending limit** ([billing](https://learn.microsoft.com/en-us/azure/devops/repos/security/github-advanced-security-billing?view=azure-devops), [billing FAQ](https://learn.microsoft.com/en-us/azure/devops/organizations/billing/billing-faq?view=azure-devops)).

**Portal:** Azure DevOps → **Organization settings → Billing**: note the linked subscription (or *Set up billing*). Azure portal → **Subscriptions → <that subscription> → Overview**: check *Spending limit*.

**PowerShell**
```powershell
# Subscription the CLI is using (pick the one shown in Organization settings > Billing if different: az account set --subscription <id>).
$env:SUB_ID = az account show --query id -o tsv
# ARM subscription policies: spendingLimit "On" means Azure DevOps can't bill it; quotaId shows the offer type. $() stops PowerShell reading "?" as part of the variable name.
az rest --method get --url "https://management.azure.com/subscriptions/$($env:SUB_ID)?api-version=2022-12-01" --query "{name:displayName, state:state, spendingLimit:subscriptionPolicies.spendingLimit, offer:subscriptionPolicies.quotaId}" -o jsonc
```

**Ubuntu (bash)**
```bash
# Subscription the CLI is using (pick the one shown in Organization settings > Billing if different: az account set --subscription <id>).
export SUB_ID=$(az account show --query id -o tsv)
# ARM subscription policies: spendingLimit "On" means Azure DevOps can't bill it; quotaId shows the offer type.
az rest --method get --url "https://management.azure.com/subscriptions/$SUB_ID?api-version=2022-12-01" --query "{name:displayName, state:state, spendingLimit:subscriptionPolicies.spendingLimit, offer:subscriptionPolicies.quotaId}" -o jsonc
```

**Expected result and decision:**
- `spendingLimit: "Off"` **and** that subscription is linked in Organization settings → Billing → continue with A1.
- `spendingLimit: "On"` (likely for your MCT subscription) → **don't remove the limit for this lab.** Either link a pay-as-you-go subscription you're happy to be billed on, or do the rest of Lab A as a **read-along** (read the steps, YAML and REST calls; they're exam material) and spend the time on Labs B and C.

**Common errors:** `az rest` 403 → you're in the wrong tenant (`az login --tenant <tenant>`).

#### Step A1: Create a throwaway Azure Repos repo and push the sample app (5 min, ₹0)

**Goal:** a new repo `az401-day14-ghazdo` whose only committer is you.
**Why:** enable GHAzDO on the **smallest possible scope**: billing counts active committers per enabled repo, deduplicated per subscription ([billing](https://learn.microsoft.com/en-us/azure/devops/repos/security/github-advanced-security-billing?view=azure-devops)).

**PowerShell**
```powershell
# Create the repo in az401-lab; keep its ID and HTTPS clone URL.
$repo = az repos create --name $env:ADO_REPO --project $env:PROJ --query "{id:id, url:remoteUrl}" -o json | ConvertFrom-Json; $env:REPO_ID = $repo.id; $env:REMOTE_URL = $repo.url; $repo
# Local repo with main as the default branch, seeded with the Step 0 files.
New-Item -ItemType Directory -Force -Path "$env:WORK/ado" | Out-Null; Copy-Item "$env:WORK/app/*" "$env:WORK/ado/"; Set-Location "$env:WORK/ado"; git init -b main
# First commit and push (Git Credential Manager signs you in with Entra ID).
git add .; git commit -m "Day 14: sample app for GHAzDO scanning"; git remote add origin $env:REMOTE_URL; git push -u origin main
```

**Ubuntu (bash)**
```bash
# Create the repo in az401-lab; keep its ID and HTTPS clone URL.
read -r REPO_ID REMOTE_URL < <(az repos create --name "$ADO_REPO" --project "$PROJ" --query "[id, remoteUrl]" -o tsv | paste -sd' '); export REPO_ID REMOTE_URL; echo "$REPO_ID $REMOTE_URL"
# Local repo with main as the default branch, seeded with the Step 0 files.
mkdir -p "$WORK/ado" && cp "$WORK/app/"* "$WORK/ado/" && cd "$WORK/ado" && git init -b main
# First commit and push (Git Credential Manager signs you in with Entra ID).
git add . && git commit -m "Day 14: sample app for GHAzDO scanning" && git remote add origin "$REMOTE_URL" && git push -u origin main
```

**Expected result:** a GUID + `https://…@dev.azure.com/<org>/az401-lab/_git/az401-day14-ghazdo`; `main -> main` on push.
**Common errors:** `TF401019`/name exists → the repo already exists (reuse it, or pick another name); the push asks for a password → install/upgrade Git Credential Manager.

#### Step A2: Enable Secret Protection and Code Security on this one repo (5 min, billing starts)

**Goal:** both products on `az401-day14-ghazdo` only, with push blocking on and **default setup / Autofix off** (you'll use advanced setup in A4).
**Why:** *Configure dependency scanning, code scanning, and secret scanning by using GHAzDO*: enablement is per org/project/repo; Secret Protection starts push protection + history scanning immediately; Code Security only unlocks the pipeline-based scanners ([configure GHAzDO](https://learn.microsoft.com/en-us/azure/devops/repos/security/configure-github-advanced-security-features?view=azure-devops)).

**Portal (recommended, shows the committer estimate before billing):**
1. **Project settings → Repos → Repositories → az401-day14-ghazdo** (Settings tab).
2. Toggle **Secret Protection** and **Code Security**. Check the **estimated active committers** (expect **1**), then select **Begin billing**. A shield icon appears on the repo.
3. Select **Options** (Code Security features): leave **Dependency scanning default setup**, **CodeQL default setup** and **Autofix for security alerts** **off**. Check that **push protection / block pushes** is on.
4. If your org still shows a single **Advanced Security** toggle (bundled), use that instead; the price is the bundled meter (₹4,552.53/committer/month).

**Verify with REST**

**PowerShell**
```powershell
# Entra access token for Azure DevOps (same pattern as Day 13); valid about an hour, so rerun this line if a later call returns 401.
$adoTok = az account get-access-token --resource 499b84ac-1321-427f-aa17-267ca6975798 --query accessToken -o tsv; $h = @{ Authorization = "Bearer $adoTok" }
# Read the repo's enablement: expect secretProtectionEnabled, blockPushes and codeSecurityEnabled = true; codeQLEnabled and autofixEnabled = false.
Invoke-RestMethod -Uri "https://advsec.dev.azure.com/$env:ORG/$env:PROJ/_apis/management/repositories/$($env:ADO_REPO)/enablement?includeAllProperties=true&api-version=7.2-preview.3" -Headers $h | ConvertTo-Json -Depth 5
```

**Ubuntu (bash)**
```bash
# Entra access token for Azure DevOps (same pattern as Day 13); valid about an hour, so rerun this line if a later call returns 401.
export ADO_TOK=$(az account get-access-token --resource 499b84ac-1321-427f-aa17-267ca6975798 --query accessToken -o tsv)
# Read the repo's enablement: expect secretProtectionEnabled, blockPushes and codeSecurityEnabled = true; codeQLEnabled and autofixEnabled = false.
curl -s -H "Authorization: Bearer $ADO_TOK" "https://advsec.dev.azure.com/$ORG/$PROJ/_apis/management/repositories/$ADO_REPO/enablement?includeAllProperties=true&api-version=7.2-preview.3" | jq .
```

**Optional REST alternative to the portal toggles** (best-effort: body built from the REST reference's `secretProtectionFeatures` / `codeSecurityFeatures` definitions; the portal is the documented path and shows the estimate) ([REST: repo enablement](https://learn.microsoft.com/en-us/rest/api/azure/devops/advancedsecurity/repo-enablement/update?view=azure-devops-rest-7.2)):

**PowerShell**
```powershell
# Desired state: Secret Protection with push blocking; Code Security without default setup, dependency injection or Autofix.
$body = @{ secretProtectionFeatures = @{ secretProtectionEnabled = $true; blockPushes = $true }; codeSecurityFeatures = @{ codeSecurityEnabled = $true; codeQLEnabled = $false; dependencyScanningInjectionEnabled = $false; autofixEnabled = $false } } | ConvertTo-Json -Depth 4
# PATCH this one repo (this starts billing for its active committers).
Invoke-RestMethod -Method Patch -Uri "https://advsec.dev.azure.com/$env:ORG/$env:PROJ/_apis/management/repositories/$($env:ADO_REPO)/enablement?api-version=7.2-preview.3" -Headers $h -ContentType "application/json" -Body $body
```

**Ubuntu (bash)**
```bash
# PATCH this one repo: Secret Protection with push blocking; Code Security without default setup, dependency injection or Autofix (starts billing).
curl -s -X PATCH -H "Authorization: Bearer $ADO_TOK" -H "Content-Type: application/json" -d '{"secretProtectionFeatures":{"secretProtectionEnabled":true,"blockPushes":true},"codeSecurityFeatures":{"codeSecurityEnabled":true,"codeQLEnabled":false,"dependencyScanningInjectionEnabled":false,"autofixEnabled":false}}' "https://advsec.dev.azure.com/$ORG/$PROJ/_apis/management/repositories/$ADO_REPO/enablement?api-version=7.2-preview.3" -w "HTTP %{http_code}\n"
```

**Expected result:** the GET shows both products `true`; the portal shows the shield icon; **Repos → Advanced Security** appears for the repo.
**Common errors:** toggles greyed out → you're not a PCA / lack *manage settings*; "billing not set up" → back to A0; 401 on REST → refresh the token.

#### Step A3: Push protection demo in Azure Repos (5 min)

**Goal:** see a push that contains a secret rejected by Azure Repos, then undo it locally.
**Why:** push protection is the *prevent* layer; it checks pushes **after** enablement, from the CLI and the web UI. Bypass is `skip-secret-scanning:true` and still raises an alert ([GHAzDO secret scanning](https://learn.microsoft.com/en-us/azure/devops/repos/security/github-advanced-security-secret-scanning?view=azure-devops)).

**PowerShell**
```powershell
# GitHub's documented dummy token, built from two halves so this lesson file never contains the literal.
$tok = "secret_scanning_ab85fc6f8d7638cf1c11da812da308d43" + "_abcde"
# Throwaway branch with a config file that contains the dummy token, committed locally.
Set-Location "$env:WORK/ado"; git switch -c day14-pp; "GH_TOKEN: `"$tok`"" | Set-Content -Path leak-test.yml -Encoding utf8NoBOM; git add leak-test.yml; git commit -m "Day 14: push protection test (dummy token)"
# Try to push: expect "rejected" with the secret type, file and line from Advanced Security.
git push -u origin day14-pp
```

**Ubuntu (bash)**
```bash
# GitHub's documented dummy token, built from two halves so this lesson file never contains the literal.
TOK="secret_scanning_ab85fc6f8d7638cf1c11da812da308d43""_abcde"
# Throwaway branch with a config file that contains the dummy token, committed locally.
cd "$WORK/ado" && git switch -c day14-pp && printf 'GH_TOKEN: "%s"\n' "$TOK" > leak-test.yml && git add leak-test.yml && git commit -m "Day 14: push protection test (dummy token)"
# Try to push: expect "rejected" with the secret type, file and line from Advanced Security.
git push -u origin day14-pp
```

**Expected result:** `! [remote rejected] day14-pp -> day14-pp` with a message that lists the secret in `leak-test.yml`.
**Best-effort note:** GitHub documents this dummy value for **GitHub** push protection. Whether GHAzDO's pattern set also flags it isn't documented. If the push **succeeds**, nothing real leaked (it's a dummy); repository secret scanning may still raise an alert later, and the branch is deleted in cleanup. For a guaranteed block you'd need a real provider token (for example a GitHub fine-grained PAT with **no** repository access and a 1-day expiry, **deleted immediately** afterwards). That's optional and not needed for the exam.

Undo the local commit (nothing reached the server if it was blocked):

**PowerShell**
```powershell
# Back to main and delete the local branch with the dummy secret.
git switch main; git branch -D day14-pp
```

**Ubuntu (bash)**
```bash
# Back to main and delete the local branch with the dummy secret.
git switch main && git branch -D day14-pp
```

**Know for the exam (don't run with a real secret):** to bypass a *false positive*, amend the commit message to include `skip-secret-scanning:true` and push again: `git commit --amend -m "test fixture skip-secret-scanning:true"` (*works in both*). The push goes through, an alert is **still** created, and the bypass is in the audit log. To clean a real leak from history: `git commit --amend` (last commit) or `git rebase -i <sha>~1` (older), and **rotate the credential first** ([GHAzDO secret scanning](https://learn.microsoft.com/en-us/azure/devops/repos/security/github-advanced-security-secret-scanning?view=azure-devops)).

#### Step A4: Advanced setup pipeline: CodeQL + dependency scanning + third-party SARIF (15 min incl. run)

**Goal:** one YAML pipeline that initializes CodeQL for Python (no build), restores packages, runs dependency scanning, analyzes, and publishes Bandit results as a second tool.
**Why:** *Configure dependency scanning, code scanning …*: Code Security is **pipeline-based**; the task order is Init → build/restore → Analyze. Dependency scanning needs `AdvancedSecurity-Dependency-Scanning@1` (or its default setup), and third-party SARIF uses `AdvancedSecurity-Publish@1` with a `Category` ([GHAzDO code scanning](https://learn.microsoft.com/en-us/azure/devops/repos/security/github-advanced-security-code-scanning?view=azure-devops), [Dependency-Scanning@1](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/advanced-security-dependency-scanning-v1?view=azure-pipelines), [Publish@1](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/advanced-security-publish-v1?view=azure-pipelines)).

Open the file in VS Code (`code azure-pipelines-ghazdo.yml`, *works in both*, from `~/az401-day14/ado`) and paste:

```yaml
# azure-pipelines-ghazdo.yml: GHAzDO advanced setup for a Python repo (Day 14 Lab A).
# Run on pushes to main; PR runs come from the build validation policy in Step A6 (Azure Repos ignores YAML pr: triggers).
trigger:
  branches:
    include:
      - main

# Microsoft-hosted Ubuntu agent (free parallel job, Day 6); CodeQL is in the hosted tool cache.
pool:
  vmImage: ubuntu-latest

steps:
  # Pin Python 3.12 so pip report/restore behaves predictably (pip >= 22.2 enables pip report detection).
  - task: UsePythonVersion@0
    displayName: Use Python 3.12
    inputs:
      versionSpec: '3.12'

  # 1) Initialize CodeQL: Python only, build mode None (interpreted language), default code-scanning suite.
  - task: AdvancedSecurity-Codeql-Init@1
    displayName: Initialize CodeQL
    inputs:
      languages: python
      buildtype: None
      querysuite: code-scanning

  # 2) Package restore: dependency scanning gives more accurate results after a restore step.
  - script: |
      python -m pip install --upgrade pip
      pip install -r requirements.txt
    displayName: Restore Python packages

  # 3) Dependency scanning: finds vulnerable direct + transitive packages (GitHub-reviewed advisories).
  - task: AdvancedSecurity-Dependency-Scanning@1
    displayName: Dependency scanning

  # 4) Finalize the CodeQL database, run the queries, and wait until Advanced Security has processed the results (needed for status checks).
  - task: AdvancedSecurity-Codeql-Analyze@1
    displayName: Perform CodeQL analysis
    inputs:
      WaitForProcessing: true

  # 5) Third-party tool: Bandit writes SARIF; --exit-zero keeps the job green so results are published, not failed.
  - script: |
      pip install "bandit[sarif]"
      mkdir -p "$(Build.ArtifactStagingDirectory)/sarif"
      bandit -r . -f sarif -o "$(Build.ArtifactStagingDirectory)/sarif/bandit.sarif" --exit-zero
    displayName: Bandit (SARIF)

  # 6) Publish the Bandit SARIF to Advanced Security under its own category so it doesn't overwrite CodeQL results.
  - task: AdvancedSecurity-Publish@1
    displayName: Publish Bandit SARIF
    inputs:
      SarifsInputDirectory: $(Build.ArtifactStagingDirectory)/sarif
      Category: bandit
      WaitForProcessing: true
```

Commit, create the pipeline and run it:

**PowerShell**
```powershell
# Commit and push the pipeline file to main.
Set-Location "$env:WORK/ado"; git add azure-pipelines-ghazdo.yml; git commit -m "Day 14: GHAzDO advanced setup pipeline"; git push
# Create the YAML pipeline from the Azure Repos file without an automatic first run; keep its ID.
$env:PIPE_ID = az pipelines create --name $env:PIPE --repository $env:ADO_REPO --repository-type tfsgit --branch main --yml-path azure-pipelines-ghazdo.yml --skip-first-run true --query id -o tsv; $env:PIPE_ID
# Queue a run on main and keep the run ID.
$env:RUN_ID = az pipelines run --id $env:PIPE_ID --branch main --query id -o tsv; $env:RUN_ID
# Poll until it completes (about 5-8 min); rerun this line to refresh.
az pipelines runs show --id $env:RUN_ID --query "{status:status, result:result}" -o table
```

**Ubuntu (bash)**
```bash
# Commit and push the pipeline file to main.
cd "$WORK/ado" && git add azure-pipelines-ghazdo.yml && git commit -m "Day 14: GHAzDO advanced setup pipeline" && git push
# Create the YAML pipeline from the Azure Repos file without an automatic first run; keep its ID.
export PIPE_ID=$(az pipelines create --name "$PIPE" --repository "$ADO_REPO" --repository-type tfsgit --branch main --yml-path azure-pipelines-ghazdo.yml --skip-first-run true --query id -o tsv); echo "$PIPE_ID"
# Queue a run on main and keep the run ID.
export RUN_ID=$(az pipelines run --id "$PIPE_ID" --branch main --query id -o tsv); echo "$RUN_ID"
# Poll until it completes (about 5-8 min); rerun this line to refresh.
az pipelines runs show --id "$RUN_ID" --query "{status:status, result:result}" -o table
```

**Expected result:** `completed  succeeded`. The dependency scanning log lists vulnerable components (Flask, Werkzeug, Jinja2, requests, urllib3) with links to alerts; the CodeQL log shows the queries that ran.
**Portal path:** Pipelines → `az401-day14-ghazdo-scan` → run → each task log.
**Common errors:** *task not found* → Marketplace tasks are disabled at org level; CodeQL "not enabled" / results hidden → Code Security is off for the repo (A2); the pipeline asks for permission → select **Permit** once.

#### Step A5: Review the alerts (portal + REST) (5 min)

**Goal:** see code (CodeQL + Bandit), dependency and secret alerts for the repo.
**Why:** results are **aggregated per repository** in **Repos → Advanced Security**; you filter by branch, pipeline, severity, scope and **EPSS**; dismissing needs Project Administrator ([GHAzDO dependency scanning](https://learn.microsoft.com/en-us/azure/devops/repos/security/github-advanced-security-dependency-scanning?view=azure-devops), [GHAzDO code scanning](https://learn.microsoft.com/en-us/azure/devops/repos/security/github-advanced-security-code-scanning?view=azure-devops)).

**Portal:** **Repos → Advanced Security** (repo `az401-day14-ghazdo`): **Dependencies** tab (try the *Scope* and *EPSS percentile* filters), **Code scanning** tab (filter *Tool*: CodeQL vs bandit), **Secrets** tab.

**PowerShell**
```powershell
# Fresh Entra token for Azure DevOps.
$adoTok = az account get-access-token --resource 499b84ac-1321-427f-aa17-267ca6975798 --query accessToken -o tsv; $h = @{ Authorization = "Bearer $adoTok" }
# List alerts per type (code, dependency, secret) with ID, severity, title and tool (field names best-effort from the Alerts - List reference).
foreach ($t in "code", "dependency", "secret") { (Invoke-RestMethod -Uri "https://advsec.dev.azure.com/$env:ORG/$env:PROJ/_apis/alert/repositories/$($env:ADO_REPO)/alerts?criteria.alertType=$t&api-version=7.2-preview.1" -Headers $h).value | Select-Object alertId, alertType, severity, title, @{ n = "tool"; e = { $_.tools[0].name } } | Format-Table -AutoSize }
```

**Ubuntu (bash)**
```bash
# Fresh Entra token for Azure DevOps.
export ADO_TOK=$(az account get-access-token --resource 499b84ac-1321-427f-aa17-267ca6975798 --query accessToken -o tsv)
# List alerts per type (code, dependency, secret) with ID, severity, title and tool (field names best-effort from the Alerts - List reference).
for t in code dependency secret; do curl -s -H "Authorization: Bearer $ADO_TOK" "https://advsec.dev.azure.com/$ORG/$PROJ/_apis/alert/repositories/$ADO_REPO/alerts?criteria.alertType=$t&api-version=7.2-preview.1" | jq -r '.value[] | [.alertId, .alertType, .severity, .title, (.tools[0].name // "")] | @tsv'; done
```

**Expected result:** several `code` alerts (command injection, SQL injection, Flask debug from CodeQL; Bandit findings such as `subprocess` with `shell=True`), several `dependency` alerts, and **no** `secret` alerts if A3 was blocked ([REST: alerts list](https://learn.microsoft.com/en-us/rest/api/azure/devops/advancedsecurity/alerts/list?view=azure-devops-rest-7.2)).
**Common errors:** empty lists right after the run → processing can lag a few minutes; a pipeline job that **queries** these APIs must reference the repo with `checkout` or `uses.repositories` (Sprint 282), and the **build identity can't read alerts** any more (Sprint 275) ([Sprint 282](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/sprint-282-update), [Sprint 275](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/sprint-275-update)).

#### Step A6 (optional, 10 min): Block PRs that add new high/critical findings

**Goal:** a build validation policy that runs the scan on PRs into `main`, plus the `AdvancedSecurity/NewHighAndCritical` status check; then a PR that adds a critical-severity package is blocked.
**Why:** status checks are the GA way to gate PRs on GHAzDO results; `NewHighAndCritical` needs build validation with the scan tasks; the options appear after the first successful run ([configure GHAzDO](https://learn.microsoft.com/en-us/azure/devops/repos/security/configure-github-advanced-security-features?view=azure-devops)).

**PowerShell**
```powershell
# Build validation on main: run the scan pipeline for every PR update; required (blocking); result valid until the source changes.
$env:POLICY_ID = az repos policy build create --repository-id $env:REPO_ID --branch main --build-definition-id $env:PIPE_ID --display-name "GHAzDO scan" --blocking true --enabled true --manual-queue-only false --queue-on-source-update-only false --valid-duration 0 --query id -o tsv; $env:POLICY_ID
```

**Ubuntu (bash)**
```bash
# Build validation on main: run the scan pipeline for every PR update; required (blocking); result valid until the source changes.
export POLICY_ID=$(az repos policy build create --repository-id "$REPO_ID" --branch main --build-definition-id "$PIPE_ID" --display-name "GHAzDO scan" --blocking true --enabled true --manual-queue-only false --queue-on-source-update-only false --valid-duration 0 --query id -o tsv); echo "$POLICY_ID"
```

**Portal (status check):** **Project settings → Repos → Repositories → az401-day14-ghazdo → Policies → Branch policies → main → Status checks → +**: *Status to check* genre **`AdvancedSecurity`**, name **`NewHighAndCritical`**, *Policy requirement* **Required**; leave *Advanced options* at defaults (changing the authorized identity or requiring an iteration ID stops the status from posting) → **Save**.

Test it with a PR that adds `PyYAML==5.3.1` (GHSA-8q59-q68h-6hv4 / CVE-2020-14343, **critical**) ([advisory](https://github.com/advisories/GHSA-8q59-q68h-6hv4)):

**PowerShell**
```powershell
# Branch that adds one critical-severity dependency, pushed to Azure Repos.
Set-Location "$env:WORK/ado"; git switch -c day14-vuln-dep; Add-Content -Path requirements.txt -Value "PyYAML==5.3.1"; git commit -am "Day 14: add PyYAML 5.3.1 (critical CVE) to test the status check"; git push -u origin day14-vuln-dep
# Open the PR into main; the build validation policy queues the scan automatically.
$env:PR_ID = az repos pr create --repository $env:ADO_REPO --source-branch day14-vuln-dep --target-branch main --title "Day 14: status check test" --query pullRequestId -o tsv; $env:PR_ID
# After the build finishes, list policy evaluations: expect the AdvancedSecurity/NewHighAndCritical status to be rejected.
az repos pr policy list --id $env:PR_ID --query "[].{policy:configuration.type.displayName, status:status}" -o table
```

**Ubuntu (bash)**
```bash
# Branch that adds one critical-severity dependency, pushed to Azure Repos.
cd "$WORK/ado" && git switch -c day14-vuln-dep && echo "PyYAML==5.3.1" >> requirements.txt && git commit -am "Day 14: add PyYAML 5.3.1 (critical CVE) to test the status check" && git push -u origin day14-vuln-dep
# Open the PR into main; the build validation policy queues the scan automatically.
export PR_ID=$(az repos pr create --repository "$ADO_REPO" --source-branch day14-vuln-dep --target-branch main --title "Day 14: status check test" --query pullRequestId -o tsv); echo "$PR_ID"
# After the build finishes, list policy evaluations: expect the AdvancedSecurity/NewHighAndCritical status to be rejected.
az repos pr policy list --id "$PR_ID" --query "[].{policy:configuration.type.displayName, status:status}" -o table
```

**Expected result:** *Build* policy `approved` (the job itself succeeds) but the **status** policy `rejected`, so the PR can't complete; the PR also shows **annotations** for the new dependency alert.
**Common errors:** the status check isn't offered in the dropdown → run the pipeline successfully on `main` first (A4); the status stays *pending* → `WaitForProcessing` is off or the build validation didn't run.

#### Verify Lab A

**PowerShell**
```powershell
# Enablement still on (until cleanup), last main run succeeded, and alert counts by type.
$adoTok = az account get-access-token --resource 499b84ac-1321-427f-aa17-267ca6975798 --query accessToken -o tsv; $h = @{ Authorization = "Bearer $adoTok" }
# Enablement flags for the lab repo.
(Invoke-RestMethod -Uri "https://advsec.dev.azure.com/$env:ORG/$env:PROJ/_apis/management/repositories/$($env:ADO_REPO)/enablement?api-version=7.2-preview.3" -Headers $h) | ConvertTo-Json -Depth 4
# Pipeline run result.
az pipelines runs show --id $env:RUN_ID --query "{status:status, result:result}" -o table
```

**Ubuntu (bash)**
```bash
# Fresh token.
export ADO_TOK=$(az account get-access-token --resource 499b84ac-1321-427f-aa17-267ca6975798 --query accessToken -o tsv)
# Enablement flags for the lab repo.
curl -s -H "Authorization: Bearer $ADO_TOK" "https://advsec.dev.azure.com/$ORG/$PROJ/_apis/management/repositories/$ADO_REPO/enablement?api-version=7.2-preview.3" | jq .
# Pipeline run result.
az pipelines runs show --id "$RUN_ID" --query "{status:status, result:result}" -o table
```

**Expected result:** Secret Protection and Code Security enabled; `completed  succeeded`; alerts visible in **Repos → Advanced Security**.

#### Cleanup Lab A (you run it; your choice, but do step 1 the same day to stop billing)

1. **Turn both products off for the repo (stops committer billing).** Portal: **Project settings → Repos → Repositories → az401-day14-ghazdo** → toggle **Secret Protection** and **Code Security** off. Alerts are retained if you re-enable ([configure GHAzDO](https://learn.microsoft.com/en-us/azure/devops/repos/security/configure-github-advanced-security-features?view=azure-devops)). REST alternative (best-effort body, as in A2):

**PowerShell**
```powershell
# Disable both products on this repo only (billing for its committers stops).
$body = @{ secretProtectionFeatures = @{ secretProtectionEnabled = $false }; codeSecurityFeatures = @{ codeSecurityEnabled = $false } } | ConvertTo-Json -Depth 3
# PATCH the enablement back to off.
Invoke-RestMethod -Method Patch -Uri "https://advsec.dev.azure.com/$env:ORG/$env:PROJ/_apis/management/repositories/$($env:ADO_REPO)/enablement?api-version=7.2-preview.3" -Headers $h -ContentType "application/json" -Body $body
```

**Ubuntu (bash)**
```bash
# Disable both products on this repo only (billing for its committers stops).
curl -s -X PATCH -H "Authorization: Bearer $ADO_TOK" -H "Content-Type: application/json" -d '{"secretProtectionFeatures":{"secretProtectionEnabled":false},"codeSecurityFeatures":{"codeSecurityEnabled":false}}' "https://advsec.dev.azure.com/$ORG/$PROJ/_apis/management/repositories/$ADO_REPO/enablement?api-version=7.2-preview.3" -w "HTTP %{http_code}\n"
```

2. **Remove the lab objects** (all created by this lab):

**PowerShell**
```powershell
# Abandon the test PR (if you did A6) so the branch can go.
if ($env:PR_ID) { az repos pr update --id $env:PR_ID --status abandoned --query status -o tsv }
# Delete the build validation policy (if you did A6); remove the status check policy in the portal (Branch policies > main).
if ($env:POLICY_ID) { az repos policy delete --id $env:POLICY_ID --yes }
# Delete the pipeline (its runs go with it).
az pipelines delete --id $env:PIPE_ID --yes
# Optional: delete the whole lab repo (Azure Repos keeps deleted repos in the recycle bin for a while). Skip this if you want to keep the alerts for review.
az repos delete --id $env:REPO_ID --yes
```

**Ubuntu (bash)**
```bash
# Abandon the test PR (if you did A6) so the branch can go.
[ -n "$PR_ID" ] && az repos pr update --id "$PR_ID" --status abandoned --query status -o tsv
# Delete the build validation policy (if you did A6); remove the status check policy in the portal (Branch policies > main).
[ -n "$POLICY_ID" ] && az repos policy delete --id "$POLICY_ID" --yes
# Delete the pipeline (its runs go with it).
az pipelines delete --id "$PIPE_ID" --yes
# Optional: delete the whole lab repo (Azure Repos keeps deleted repos in the recycle bin for a while). Skip this if you want to keep the alerts for review.
az repos delete --id "$REPO_ID" --yes
```

3. **Next day:** **Organization settings → Billing** should show **0** active committers for both products; check the cost in Azure **Cost Management** (filter the subscription linked to the org) ([billing](https://learn.microsoft.com/en-us/azure/devops/repos/security/github-advanced-security-billing?view=azure-devops)).

**Common errors:** `az repos delete` refuses → you're not a Project Administrator; disabling greyed out → needs PCA / *manage settings*.

#### Low-cost notes (Lab A)
- Enable on **one new repo**, never *Enable all* at project/org level, and never tick *Automatically enable for new repositories/projects* in a lab ([configure GHAzDO](https://learn.microsoft.com/en-us/azure/devops/repos/security/configure-github-advanced-security-features?view=azure-devops)).
- Committers are counted per day from pushes in the last 90 days and deduplicated per subscription and product; turning the repo off the same day limits the charge to that day (best-effort estimate ≈ ₹150 for both products, one committer) ([billing](https://learn.microsoft.com/en-us/azure/devops/repos/security/github-advanced-security-billing?view=azure-devops)).
- Keep **Autofix** off: each generated fix consumes AI credits on the *AI Credit for AzDO GAC* meter, on top of committer charges ([billing](https://learn.microsoft.com/en-us/azure/devops/repos/security/github-advanced-security-billing?view=azure-devops)).
- The pipeline uses the free Microsoft-hosted job ([parallel jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/licensing/concurrent-jobs?view=azure-devops)).

---

### Lab B: GitHub: secret scanning + push protection, CodeQL default setup + Copilot Autofix, SARIF upload, Dependabot and dependency review on a public repo (45 min, ₹0)

#### Lab B prerequisites

**Accounts and plans**

| Item | Needed for |
|---|---|
| GitHub account `vijayraavi` (GitHub Free plan features + Copilot Pro; **no** GitHub Team/Enterprise or GHAS license needed) | Public repos get secret scanning, push protection, CodeQL, Copilot Autofix and dependency review free ([About GHAS](https://docs.github.com/en/get-started/learning-about-github/about-github-advanced-security), [about dependency review](https://docs.github.com/en/code-security/concepts/supply-chain-security/about-dependency-review)) |
| A **new public** repo `vijayraavi/az401-day14-scanning` (created in B1). Your existing `az401-lab-app` is public too, but a fresh repo keeps Days 10–13 history and secrets/environments untouched | Scanning target |
| GitHub Actions enabled for your account (default) | CodeQL default setup, workflows |

**Tools and minimum versions:** PowerShell 7.4 (Windows), GitHub CLI **2.90+** (2.106.1 current, released 4 Dec 2026 UTC), Git 2.40+, VS Code; bash also uses the same `gh --jq` filters, so jq isn't required here ([gh api](https://cli.github.com/manual/gh_api), [GitHub CLI releases](https://github.com/cli/cli/releases)).

**Required roles and permissions**

| Where | Role / scope | Why |
|---|---|---|
| GitHub repo | **Admin** (you own it) | `security_and_analysis`, default setup, Dependabot settings ([REST: repos](https://docs.github.com/en/rest/repos/repos)) |
| `gh` token scopes | `repo` + `workflow` (you have both); `delete_repo` only for the optional cleanup | REST calls on public repos need `repo` (or `public_repo`); pushing workflow files needs `workflow` ([REST: code scanning](https://docs.github.com/en/rest/code-scanning/code-scanning)) |
| Workflows | `security-events: write` (SARIF upload), `pull-requests: write` (dependency review comment) | Set in each workflow's `permissions:` |

**Sign-in and defaults**
- `gh auth status` should show `vijayraavi` with `repo` and `workflow` scopes (add with `gh auth refresh -h github.com -s workflow`, *works in both*).
- Git pushes to GitHub use the `gh` credential helper (`gh auth setup-git`, *works in both*).

**Environment variables (Lab B)**

| PowerShell / bash | Value |
|---|---|
| `$env:WORK` / `WORK` | `~/az401-day14` (Step 0) |
| `$env:GH_NAME` / `GH_NAME` | `az401-day14-scanning` |
| `$env:GH_REPO` / `GH_REPO` | `vijayraavi/az401-day14-scanning` |
| Set by the steps | `ALERT` (a code scanning alert number), `MAIN_SHA` |

**Earlier labs this depends on:** Day 1 (`gh` sign-in), Day 4 (rulesets, optional for making checks required), Day 9 (workflow syntax), Step 0.

**Verify prerequisites**

**PowerShell**
```powershell
# Lab B variables.
$env:WORK = Join-Path $HOME "az401-day14"; $env:GH_NAME = "az401-day14-scanning"; $env:GH_REPO = "vijayraavi/$env:GH_NAME"
# Tool versions: expect gh 2.90+ and git 2.40+.
gh --version; git --version
# Signed in as vijayraavi with repo + workflow scopes.
gh auth status
# The lab repo name must be free (expect an error saying it can't be resolved).
gh repo view $env:GH_REPO --json name
```

**Ubuntu (bash)**
```bash
# Lab B variables.
export WORK="$HOME/az401-day14" GH_NAME="az401-day14-scanning"; export GH_REPO="vijayraavi/$GH_NAME"
# Tool versions: expect gh 2.90+ and git 2.40+.
gh --version; git --version
# Signed in as vijayraavi with repo + workflow scopes.
gh auth status
# The lab repo name must be free (expect an error saying it can't be resolved).
gh repo view "$GH_REPO" --json name
```

**Expected result:** versions at or above the minimums, `Logged in to github.com account vijayraavi` with `'repo', 'workflow'` scopes, and *Could not resolve to a Repository* for the lab repo.

---

#### Step B1: Create the public lab repo with the sample app and a Dependabot config (5 min)

**Goal:** `vijayraavi/az401-day14-scanning` (public) containing the Step 0 files and `.github/dependabot.yml`.
**Why:** public visibility is what makes the scanners free; `dependabot.yml` turns on **version updates** (security updates are a separate setting in B2) ([Dependabot security updates](https://docs.github.com/en/code-security/concepts/supply-chain-security/about-dependabot-security-updates)).

**PowerShell**
```powershell
# Local repo with main as default branch, seeded with Step 0 files and a .github folder.
New-Item -ItemType Directory -Force -Path "$env:WORK/gh/.github/workflows" | Out-Null; Copy-Item "$env:WORK/app/*" "$env:WORK/gh/"; Set-Location "$env:WORK/gh"; git init -b main
# Open the Dependabot config in VS Code and paste the YAML below.
code .github/dependabot.yml
```

**Ubuntu (bash)**
```bash
# Local repo with main as default branch, seeded with Step 0 files and a .github folder.
mkdir -p "$WORK/gh/.github/workflows" && cp "$WORK/app/"* "$WORK/gh/" && cd "$WORK/gh" && git init -b main
# Open the Dependabot config in VS Code and paste the YAML below.
code .github/dependabot.yml
```

```yaml
# .github/dependabot.yml: Dependabot version updates (weekly), kept small for a lab.
version: 2
updates:
  # Python packages from requirements.txt in the repo root; at most 2 open version-update PRs.
  - package-ecosystem: "pip"
    directory: "/"
    schedule:
      interval: "weekly"
    open-pull-requests-limit: 2
  # Keep the actions used in workflows current (Dependabot also raises security updates for vulnerable actions).
  - package-ecosystem: "github-actions"
    directory: "/"
    schedule:
      interval: "weekly"
    open-pull-requests-limit: 2
```

**PowerShell**
```powershell
# First commit, then create the PUBLIC repo from this folder and push main.
git add .; git commit -m "Day 14: sample app + Dependabot config"; gh repo create $env:GH_NAME --public --description "AZ-401 Day 14 scanning lab (intentionally vulnerable sample, do not deploy)" --source . --remote origin --push
```

**Ubuntu (bash)**
```bash
# First commit, then create the PUBLIC repo from this folder and push main.
git add . && git commit -m "Day 14: sample app + Dependabot config" && gh repo create "$GH_NAME" --public --description "AZ-401 Day 14 scanning lab (intentionally vulnerable sample, do not deploy)" --source . --remote origin --push
```

**Expected result:** `✓ Created repository vijayraavi/az401-day14-scanning on GitHub` and `✓ Pushed commits`.
**Common errors:** `name already exists` → pick another name and update `GH_NAME`/`GH_REPO`.

#### Step B2: Turn on secret scanning, push protection, Dependabot and CodeQL default setup through the REST API (5 min)

**Goal:** every free feature on for this repo, scripted.
**Why:** *Configure dependency scanning, code scanning, and secret scanning by using GitHub Advanced Security*: `security_and_analysis`, `vulnerability-alerts`, `automated-security-fixes` and `code-scanning/default-setup` are the APIs behind the **Settings → Advanced Security** page ([REST: repos](https://docs.github.com/en/rest/repos/repos), [REST: code scanning](https://docs.github.com/en/rest/code-scanning/code-scanning)).

**PowerShell**
```powershell
# Current settings: public repos usually show secret_scanning and push protection already enabled.
gh api "repos/$env:GH_REPO" --jq '.security_and_analysis'
# Enable secret scanning + push protection explicitly (idempotent); the JSON body is piped to gh with --input -.
'{"security_and_analysis":{"secret_scanning":{"status":"enabled"},"secret_scanning_push_protection":{"status":"enabled"}}}' | gh api -X PATCH "repos/$env:GH_REPO" --input - --jq '.security_and_analysis'
# Dependabot alerts on (204 No Content = success), then Dependabot security updates on.
gh api -X PUT "repos/$env:GH_REPO/vulnerability-alerts"; gh api -X PUT "repos/$env:GH_REPO/automated-security-fixes"
# Confirm security updates: expect {"enabled":true,"paused":false}.
gh api "repos/$env:GH_REPO/automated-security-fixes"
# CodeQL default setup: configured, default query suite, languages auto-detected (Python); returns a run_id for the first analysis.
'{"state":"configured","query_suite":"default"}' | gh api -X PATCH "repos/$env:GH_REPO/code-scanning/default-setup" --input -
# Read back the default setup: expect state configured, languages [python], schedule weekly.
gh api "repos/$env:GH_REPO/code-scanning/default-setup"
```

**Ubuntu (bash)**
```bash
# Current settings: public repos usually show secret_scanning and push protection already enabled.
gh api "repos/$GH_REPO" --jq '.security_and_analysis'
# Enable secret scanning + push protection explicitly (idempotent); the JSON body is piped to gh with --input -.
echo '{"security_and_analysis":{"secret_scanning":{"status":"enabled"},"secret_scanning_push_protection":{"status":"enabled"}}}' | gh api -X PATCH "repos/$GH_REPO" --input - --jq '.security_and_analysis'
# Dependabot alerts on (204 No Content = success), then Dependabot security updates on.
gh api -X PUT "repos/$GH_REPO/vulnerability-alerts" && gh api -X PUT "repos/$GH_REPO/automated-security-fixes"
# Confirm security updates: expect {"enabled":true,"paused":false}.
gh api "repos/$GH_REPO/automated-security-fixes"
# CodeQL default setup: configured, default query suite, languages auto-detected (Python); returns a run_id for the first analysis.
echo '{"state":"configured","query_suite":"default"}' | gh api -X PATCH "repos/$GH_REPO/code-scanning/default-setup" --input -
# Read back the default setup: expect state configured, languages [python], schedule weekly.
gh api "repos/$GH_REPO/code-scanning/default-setup"
```

**Expected result:** `secret_scanning` and `secret_scanning_push_protection` `enabled`; `{"enabled":true,"paused":false}`; a `run_id` and `run_url`; then `"state":"configured"`.
**Portal path:** repo **Settings → Advanced Security** (labels can differ slightly): *Dependency graph*, *Dependabot alerts*, *Dependabot security updates*, *Secret Protection / push protection*, *CodeQL analysis → Default*.
**Common errors:** `422` on default setup right after creation → wait a minute (the repo needs its first push indexed) and rerun; `403 … Advanced Security is not enabled` → the repo isn't public.
**Optional:** non-provider (generic) patterns: `'{"security_and_analysis":{"secret_scanning_non_provider_patterns":{"status":"enabled"}}}'` piped the same way. On a free public repo this may be rejected (best-effort: not listed among the free public-repo features).

#### Step B3: Push protection demo with GitHub's documented dummy token (5 min)

**Goal:** see `GH013` reject a push that contains a secret, then undo locally.
**Why:** push protection blocks partner patterns on the command line, web UI, API and MCP surfaces; bypass needs a reason and creates an alert (open for *I'll fix it later*, closed for *used in tests* / *false positive*) ([push protection](https://docs.github.com/en/code-security/concepts/secret-security/push-protection), [dummy token](https://docs.github.com/en/get-started/learning-to-code/storing-your-secrets-safely)).

**PowerShell**
```powershell
# GitHub's documented dummy token, built from two halves so this lesson file never contains the literal.
$tok = "secret_scanning_ab85fc6f8d7638cf1c11da812da308d43" + "_abcde"
# Throwaway branch with a workflow-style file that contains the dummy token, committed locally.
Set-Location "$env:WORK/gh"; git switch -c day14-pp; "GH_TOKEN: `"$tok`"" | Set-Content -Path leak-test.yml -Encoding utf8NoBOM; git add leak-test.yml; git commit -m "Day 14: push protection test (dummy token)"
# Try to push: expect GH013 "Push cannot contain secrets" with an unblock URL; don't open the URL.
git push -u origin day14-pp
# Undo: back to main and delete the local branch (nothing reached GitHub).
git switch main; git branch -D day14-pp
```

**Ubuntu (bash)**
```bash
# GitHub's documented dummy token, built from two halves so this lesson file never contains the literal.
TOK="secret_scanning_ab85fc6f8d7638cf1c11da812da308d43""_abcde"
# Throwaway branch with a workflow-style file that contains the dummy token, committed locally.
cd "$WORK/gh" && git switch -c day14-pp && printf 'GH_TOKEN: "%s"\n' "$TOK" > leak-test.yml && git add leak-test.yml && git commit -m "Day 14: push protection test (dummy token)"
# Try to push: expect GH013 "Push cannot contain secrets" with an unblock URL; don't open the URL.
git push -u origin day14-pp
# Undo: back to main and delete the local branch (nothing reached GitHub).
git switch main && git branch -D day14-pp
```

**Expected result:** `remote: error: GH013: Repository rule violations found …  Push cannot contain secrets … GitHub Secret Scanning … path: leak-test.yml:1` and `! [remote rejected]`.
**Also try (web UI, 1 min):** on github.com, edit `README.md`, paste the same dummy string, select **Commit changes** → the push protection dialog appears with the bypass reasons → select **Cancel**.
**Common errors:** the push **isn't** blocked → check that `secret_scanning_push_protection` is `enabled` (B2). Push protection for users also blocks pushes to public repos from your account by default.

#### Step B4: CodeQL alerts and Copilot Autofix (10 min)

**Goal:** read the CodeQL alerts from default setup, generate a Copilot Autofix for one, and open a PR with the fix.
**Why:** default setup is the recommended start; Copilot Autofix is on by default for CodeQL repos and free for public repos (no AI credits); REST lets automation request a fix and commit it to an **existing** branch ([about autofix](https://docs.github.com/en/code-security/concepts/code-scanning/copilot-autofix-for-code-scanning), [REST: code scanning](https://docs.github.com/en/rest/code-scanning/code-scanning)).

**PowerShell**
```powershell
# Default setup runs as a GitHub-managed "CodeQL" workflow; list recent runs (wait until it shows completed/success, about 3-5 min).
gh run list -R $env:GH_REPO --limit 5
# Open CodeQL alerts: number, rule, severity, file:line.
gh api "repos/$env:GH_REPO/code-scanning/alerts?state=open&tool_name=CodeQL" --jq '.[] | "\(.number)  \(.rule.id)  \(.rule.security_severity_level)  \(.most_recent_instance.location.path):\(.most_recent_instance.location.start_line)"'
# Pick the first alert number for the Autofix demo.
$env:ALERT = gh api "repos/$env:GH_REPO/code-scanning/alerts?state=open&tool_name=CodeQL" --jq '.[0].number'; $env:ALERT
# Ask Copilot Autofix for a fix (202 = generating, 200 = already exists).
gh api -X POST "repos/$env:GH_REPO/code-scanning/alerts/$env:ALERT/autofix" --jq '.status'
# Poll until status is "success" (rerun after ~30 s); description explains the change.
gh api "repos/$env:GH_REPO/code-scanning/alerts/$env:ALERT/autofix" --jq '{status, description}'
# Create the target branch from main (the autofix commit API needs an existing branch).
$env:MAIN_SHA = gh api "repos/$env:GH_REPO/git/ref/heads/main" --jq '.object.sha'; gh api -X POST "repos/$env:GH_REPO/git/refs" -f ref="refs/heads/day14-autofix" -f sha=$env:MAIN_SHA --jq '.ref'
# Commit the suggested fix to that branch, then open a PR for human review.
gh api -X POST "repos/$env:GH_REPO/code-scanning/alerts/$env:ALERT/autofix/commits" -f target_ref="refs/heads/day14-autofix" -f message="Day 14: Copilot Autofix for code scanning alert $env:ALERT" --jq '.sha'; gh pr create -R $env:GH_REPO --head day14-autofix --base main --title "Day 14: Copilot Autofix for alert $env:ALERT" --body "Suggested by Copilot Autofix. Review and test before merging."
```

**Ubuntu (bash)**
```bash
# Default setup runs as a GitHub-managed "CodeQL" workflow; list recent runs (wait until it shows completed/success, about 3-5 min).
gh run list -R "$GH_REPO" --limit 5
# Open CodeQL alerts: number, rule, severity, file:line.
gh api "repos/$GH_REPO/code-scanning/alerts?state=open&tool_name=CodeQL" --jq '.[] | "\(.number)  \(.rule.id)  \(.rule.security_severity_level)  \(.most_recent_instance.location.path):\(.most_recent_instance.location.start_line)"'
# Pick the first alert number for the Autofix demo.
export ALERT=$(gh api "repos/$GH_REPO/code-scanning/alerts?state=open&tool_name=CodeQL" --jq '.[0].number'); echo "$ALERT"
# Ask Copilot Autofix for a fix (202 = generating, 200 = already exists).
gh api -X POST "repos/$GH_REPO/code-scanning/alerts/$ALERT/autofix" --jq '.status'
# Poll until status is "success" (rerun after ~30 s); description explains the change.
gh api "repos/$GH_REPO/code-scanning/alerts/$ALERT/autofix" --jq '{status, description}'
# Create the target branch from main (the autofix commit API needs an existing branch).
export MAIN_SHA=$(gh api "repos/$GH_REPO/git/ref/heads/main" --jq '.object.sha'); gh api -X POST "repos/$GH_REPO/git/refs" -f ref="refs/heads/day14-autofix" -f sha="$MAIN_SHA" --jq '.ref'
# Commit the suggested fix to that branch, then open a PR for human review.
gh api -X POST "repos/$GH_REPO/code-scanning/alerts/$ALERT/autofix/commits" -f target_ref="refs/heads/day14-autofix" -f message="Day 14: Copilot Autofix for code scanning alert $ALERT" --jq '.sha' && gh pr create -R "$GH_REPO" --head day14-autofix --base main --title "Day 14: Copilot Autofix for alert $ALERT" --body "Suggested by Copilot Autofix. Review and test before merging."
```

**Expected result:** about three CodeQL alerts (for example `py/command-line-injection`, `py/sql-injection`, `py/flask-debug`, best-effort IDs), an Autofix with status `success`, and a PR URL. CodeQL also runs on that PR and should show the fixed alert as resolved.
**Portal path:** repo **Security and quality → Code scanning → alert → Generate fix** (or *Assign to Copilot* for agentic autofix, which uses AI credits).
**Common errors:** no alerts yet → the first analysis is still running; Autofix `status: error` / unsupported → not every rule has a fix; try another alert.

#### Step B5: Upload a third-party tool's SARIF with a category (10 min)

**Goal:** Bandit results next to CodeQL in code scanning, kept separate by `category`.
**Why:** code scanning accepts any SARIF; `category` lets several analyses of the same commit coexist. Default setup only blocks **CodeQL** uploads, not third-party SARIF ([REST: code scanning](https://docs.github.com/en/rest/code-scanning/code-scanning), [default setup](https://docs.github.com/en/code-security/how-tos/find-and-fix-code-vulnerabilities/configure-code-scanning/configuring-default-setup-for-code-scanning)).

Open `code .github/workflows/bandit-sarif.yml` (*works in both*, from `~/az401-day14/gh`) and paste:

```yaml
# .github/workflows/bandit-sarif.yml: run Bandit and upload its SARIF to code scanning (third-party tool).
name: bandit-sarif

# Run on pushes to main and on demand.
on:
  push:
    branches: [main]
  workflow_dispatch:

# Least privilege: read the code, write security events (SARIF upload).
permissions:
  contents: read
  security-events: write

jobs:
  bandit:
    runs-on: ubuntu-latest
    steps:
      # Check out the repo (actions/checkout v7 is current).
      - uses: actions/checkout@v7
      # Python 3.12 for Bandit.
      - uses: actions/setup-python@v7
        with:
          python-version: "3.12"
      # Bandit with the SARIF formatter extra.
      - run: pip install "bandit[sarif]"
      # Scan the repo, write SARIF, and don't fail the job on findings (results go to code scanning instead).
      - run: bandit -r . -f sarif -o bandit.sarif --exit-zero
      # Upload the SARIF under its own category so it doesn't replace other analyses.
      - uses: github/codeql-action/upload-sarif@v4
        with:
          sarif_file: bandit.sarif
          category: bandit
```

**PowerShell**
```powershell
# Commit and push the workflow (needs the workflow scope), then watch the run.
git add .github/workflows/bandit-sarif.yml; git commit -m "Day 14: Bandit SARIF upload"; git push; gh run watch -R $env:GH_REPO $(gh run list -R $env:GH_REPO --workflow bandit-sarif --limit 1 --json databaseId --jq '.[0].databaseId')
# Open alerts grouped by tool: expect CodeQL and Bandit.
gh api "repos/$env:GH_REPO/code-scanning/alerts?state=open&per_page=100" --jq 'group_by(.tool.name) | map({tool: .[0].tool.name, open: length})'
```

**Ubuntu (bash)**
```bash
# Commit and push the workflow (needs the workflow scope), then watch the run.
git add .github/workflows/bandit-sarif.yml && git commit -m "Day 14: Bandit SARIF upload" && git push && gh run watch -R "$GH_REPO" "$(gh run list -R "$GH_REPO" --workflow bandit-sarif --limit 1 --json databaseId --jq '.[0].databaseId')"
# Open alerts grouped by tool: expect CodeQL and Bandit.
gh api "repos/$GH_REPO/code-scanning/alerts?state=open&per_page=100" --jq 'group_by(.tool.name) | map({tool: .[0].tool.name, open: length})'
```

**Expected result:** the run succeeds; output like `[{"tool":"Bandit","open":3},{"tool":"CodeQL","open":3}]` (counts vary).
**Common errors:** `Resource not accessible by integration` → missing `security-events: write`; `refusing to allow an OAuth App to create or update workflow` → `gh auth refresh -h github.com -s workflow`; `gh run list` empty → wait a few seconds after the push.

#### Step B6: Dependabot alerts and security update PRs (5 min)

**Goal:** see the vulnerable packages and the automatic fix PRs.
**Why:** Dependabot alerts come from the dependency graph + GitHub Advisory Database; security updates open PRs to the **minimum patched** version for every alert with a fix ([Dependabot alerts](https://docs.github.com/en/code-security/concepts/supply-chain-security/about-dependabot-alerts), [Dependabot security updates](https://docs.github.com/en/code-security/concepts/supply-chain-security/about-dependabot-security-updates)).

**PowerShell**
```powershell
# Open Dependabot alerts: number, package, severity, GHSA, first patched version.
gh api "repos/$env:GH_REPO/dependabot/alerts?state=open&per_page=100" --jq '.[] | "\(.number)  \(.dependency.package.name)  \(.security_advisory.severity)  \(.security_advisory.ghsa_id)  fix: \(.security_vulnerability.first_patched_version.identifier // "none")"'
# PRs opened by Dependabot (security updates and, later, weekly version updates).
gh pr list -R $env:GH_REPO --author "app/dependabot"
```

**Ubuntu (bash)**
```bash
# Open Dependabot alerts: number, package, severity, GHSA, first patched version.
gh api "repos/$GH_REPO/dependabot/alerts?state=open&per_page=100" --jq '.[] | "\(.number)  \(.dependency.package.name)  \(.security_advisory.severity)  \(.security_advisory.ghsa_id)  fix: \(.security_vulnerability.first_patched_version.identifier // "none")"'
# PRs opened by Dependabot (security updates and, later, weekly version updates).
gh pr list -R "$GH_REPO" --author "app/dependabot"
```

**Expected result:** alerts for `flask` (GHSA-m2qf-hxjv-5gpq, high), `werkzeug`, `jinja2`, `requests`, `urllib3`, and a few Dependabot PRs (can take several minutes).
**Portal path:** **Security and quality → Dependabot**; **Insights → Dependency graph**.
**Common errors:** no alerts → the dependency graph hasn't processed `requirements.txt` yet (wait a few minutes) or Dependabot alerts weren't enabled (B2).

#### Step B7: Dependency review blocks a PR that adds a critical vulnerability (10 min)

**Goal:** a PR check that fails when the PR **introduces** a dependency with a high or critical advisory.
**Why:** dependency review is the *prevent* layer for supply chain; the action is free on public repos, and you make it a **required** check with a ruleset ([about dependency review](https://docs.github.com/en/code-security/concepts/supply-chain-security/about-dependency-review), [configure the action](https://docs.github.com/en/code-security/how-tos/secure-your-supply-chain/manage-your-dependency-security/configuring-the-dependency-review-action)).

Open `code .github/workflows/dependency-review.yml` (*works in both*) and paste:

```yaml
# .github/workflows/dependency-review.yml: fail PRs that add dependencies with high/critical advisories.
name: dependency-review

# Run for pull requests into main.
on:
  pull_request:
    branches: [main]

# Read code; write PR comments for the summary.
permissions:
  contents: read
  pull-requests: write

jobs:
  dependency-review:
    runs-on: ubuntu-latest
    steps:
      # Check out the PR merge ref.
      - uses: actions/checkout@v7
      # v5 is the current major (Node 24); fail on high or critical, always post a summary comment, show fixed versions.
      - uses: actions/dependency-review-action@v5
        with:
          fail-on-severity: high
          comment-summary-in-pr: always
          show-patched-versions: true
```

**PowerShell**
```powershell
# Put the workflow on main first.
git add .github/workflows/dependency-review.yml; git commit -m "Day 14: dependency review workflow"; git push
# Branch that adds PyYAML 5.3.1 (GHSA-8q59-q68h-6hv4, critical) and opens a PR.
git switch -c day14-vuln-dep; Add-Content -Path requirements.txt -Value "PyYAML==5.3.1"; git commit -am "Day 14: add PyYAML 5.3.1 to test dependency review"; git push -u origin day14-vuln-dep; gh pr create -R $env:GH_REPO --head day14-vuln-dep --base main --title "Day 14: dependency review test" --body "Adds a package with a critical advisory; dependency review should fail."
# Watch the PR checks: expect dependency-review to fail.
gh pr checks day14-vuln-dep -R $env:GH_REPO --watch
```

**Ubuntu (bash)**
```bash
# Put the workflow on main first.
git add .github/workflows/dependency-review.yml && git commit -m "Day 14: dependency review workflow" && git push
# Branch that adds PyYAML 5.3.1 (GHSA-8q59-q68h-6hv4, critical) and opens a PR.
git switch -c day14-vuln-dep && echo "PyYAML==5.3.1" >> requirements.txt && git commit -am "Day 14: add PyYAML 5.3.1 to test dependency review" && git push -u origin day14-vuln-dep && gh pr create -R "$GH_REPO" --head day14-vuln-dep --base main --title "Day 14: dependency review test" --body "Adds a package with a critical advisory; dependency review should fail."
# Watch the PR checks: expect dependency-review to fail.
gh pr checks day14-vuln-dep -R "$GH_REPO" --watch
```

**Expected result:** `dependency-review` **fails** with *Dependency review detected vulnerable packages* listing `pyyaml 5.3.1` (critical) and the patched version; a summary comment appears on the PR. To **enforce** it, add a ruleset on `main` with *Require status checks to pass* → `dependency-review` (Day 4) ([available rules](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets)).
**Common errors:** *Dependency review is not supported on this repository* → the repo isn't public or the dependency graph is off; the check passes → the dependency graph snapshot lagged (re-run the job).

#### Step B8 (optional, 5 min, ₹0): Agents and secret scanning

- **Copilot cloud agent**: assign an issue such as *"Fix the SQL injection in app.py"* to Copilot. The session log shows its built-in **CodeQL, advisory database and secret scanning** checks, which need no GHAS license ([risks and mitigations](https://docs.github.com/en/copilot/concepts/agents/cloud-agent/risks-and-mitigations)).
- **GitHub MCP server secret scanning**: add the `secret_protection` toolset and the `run_secret_scanning` tool to the **remote** server in VS Code (`.vscode/mcp.json`). Then ask *"Scan my current changes for exposed secrets before I commit."* The tool requires **Secret Protection** on the repo, so on a free public repo it may be unavailable (best-effort). Findings aren't stored as alerts ([scan with MCP server](https://docs.github.com/en/code-security/how-tos/use-ghas-with-ai-coding-agents/scan-for-secrets-with-github-mcp-server)).

```json
{
  "servers": {
    "github": {
      "type": "http",
      "url": "https://api.githubcopilot.com/mcp/",
      "headers": {
        "X-MCP-Toolsets": "secret_protection",
        "X-MCP-Tools": "run_secret_scanning"
      }
    }
  }
}
```

#### Verify Lab B

**PowerShell**
```powershell
# Feature flags, default setup state, and alert counts by source.
gh api "repos/$env:GH_REPO" --jq '.security_and_analysis | {secret_scanning: .secret_scanning.status, push_protection: .secret_scanning_push_protection.status, dependabot_security_updates: .dependabot_security_updates.status}'
# CodeQL default setup state.
gh api "repos/$env:GH_REPO/code-scanning/default-setup" --jq '{state, languages, query_suite}'
# Open code scanning alerts per tool, open Dependabot alerts, and secret scanning alerts (expect 0 because B3 was blocked).
gh api "repos/$env:GH_REPO/code-scanning/alerts?state=open&per_page=100" --jq 'group_by(.tool.name) | map({tool: .[0].tool.name, open: length})'; gh api "repos/$env:GH_REPO/dependabot/alerts?state=open&per_page=100" --jq 'length'; gh api "repos/$env:GH_REPO/secret-scanning/alerts" --jq 'length'
```

**Ubuntu (bash)**
```bash
# Feature flags, default setup state, and alert counts by source.
gh api "repos/$GH_REPO" --jq '.security_and_analysis | {secret_scanning: .secret_scanning.status, push_protection: .secret_scanning_push_protection.status, dependabot_security_updates: .dependabot_security_updates.status}'
# CodeQL default setup state.
gh api "repos/$GH_REPO/code-scanning/default-setup" --jq '{state, languages, query_suite}'
# Open code scanning alerts per tool, open Dependabot alerts, and secret scanning alerts (expect 0 because B3 was blocked).
gh api "repos/$GH_REPO/code-scanning/alerts?state=open&per_page=100" --jq 'group_by(.tool.name) | map({tool: .[0].tool.name, open: length})'; gh api "repos/$GH_REPO/dependabot/alerts?state=open&per_page=100" --jq 'length'; gh api "repos/$GH_REPO/secret-scanning/alerts" --jq 'length'
```

**Expected result:** all three features `enabled`; `state: configured`; CodeQL + Bandit alert counts; several Dependabot alerts; `0` secret alerts.

#### Cleanup Lab B (you run it; your choice)

Everything here was created by Lab B. Keeping the public repo costs nothing, but it's intentionally vulnerable, so archiving or deleting it is tidier.

**PowerShell**
```powershell
# Close the lab PRs (Autofix, dependency review) and delete their branches.
gh pr close day14-autofix -R $env:GH_REPO --delete-branch; gh pr close day14-vuln-dep -R $env:GH_REPO --delete-branch
# Close Dependabot PRs too (Dependabot deletes its branches when a PR is closed).
gh pr list -R $env:GH_REPO --author "app/dependabot" --json number --jq '.[].number' | ForEach-Object { gh pr close $_ -R $env:GH_REPO }
# Option 1: archive the repo (read-only; scanning and Dependabot stop for archived repos).
gh repo archive $env:GH_REPO --yes
# Option 2 (instead of 1): delete it for good. Needs the delete_repo scope, so refresh the token first; permanent after GitHub's short restore window.
gh auth refresh -h github.com -s delete_repo; gh repo delete $env:GH_REPO --yes
```

**Ubuntu (bash)**
```bash
# Close the lab PRs (Autofix, dependency review) and delete their branches.
gh pr close day14-autofix -R "$GH_REPO" --delete-branch; gh pr close day14-vuln-dep -R "$GH_REPO" --delete-branch
# Close Dependabot PRs too (Dependabot deletes its branches when a PR is closed).
gh pr list -R "$GH_REPO" --author "app/dependabot" --json number --jq '.[].number' | xargs -r -I{} gh pr close {} -R "$GH_REPO"
# Option 1: archive the repo (read-only; scanning and Dependabot stop for archived repos).
gh repo archive "$GH_REPO" --yes
# Option 2 (instead of 1): delete it for good. Needs the delete_repo scope, so refresh the token first; permanent after GitHub's short restore window.
gh auth refresh -h github.com -s delete_repo && gh repo delete "$GH_REPO" --yes
```

**Common errors:** `gh repo delete` → `HTTP 403 … delete_repo` scope missing (run the refresh line); a PR is already closed → harmless error.

#### Low-cost notes (Lab B)
- **Public** repo = free secret scanning, push protection, CodeQL, Copilot Autofix and dependency review. The same setup on a **private** repo would need GitHub Team/Enterprise + Secret Protection ($19) / Code Security ($30) per active committer ([About GHAS](https://docs.github.com/en/get-started/learning-about-github/about-github-advanced-security), [plans](https://github.com/security/plans)).
- CodeQL default setup, Bandit and dependency review run on standard GitHub-hosted runners, which are free for public repos ([Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions)).
- Copilot Autofix suggestions don't consume AI credits; **agentic** autofix (assign to Copilot) does, plus Actions minutes ([about autofix](https://docs.github.com/en/code-security/concepts/code-scanning/copilot-autofix-for-code-scanning)).

---

### Lab C: Connect Azure DevOps (and optionally GitHub) to Microsoft Defender for Cloud DevOps security (30 min + up to 8 h discovery, ₹0 on foundational CSPM)

#### Lab C prerequisites

**Accounts and plans**

| Item | Needed for |
|---|---|
| Your Azure subscription (MCT benefit, ₹8,000/month cap). **Foundational CSPM is free**; this lab doesn't enable the paid **Defender CSPM** plan | Hosts the connector resource ([DevOps support](https://learn.microsoft.com/en-us/azure/defender-for-cloud/devops-support)) |
| Azure DevOps Services org `$ORG` with project `az401-lab` (Days 5–13) | Repos to discover |
| Optional: GitHub account `vijayraavi` (Free/Pro accounts are listed in the GitHub quickstart) | Step C6 ([GitHub quickstart](https://learn.microsoft.com/en-us/azure/defender-for-cloud/quickstart-onboard-github)) |

**Tools and minimum versions:** PowerShell 7.4 / bash, Azure CLI **2.90+** (2.94.0 current; `az security security-connector` is **Preview**), a browser for the OAuth step ([CLI reference](https://learn.microsoft.com/en-us/cli/azure/security/security-connector)).

**Required roles and permissions**

| Where | Role | Why |
|---|---|---|
| Azure subscription | **Contributor** (or Owner) to create the connector; **Security Admin** also works for Defender settings; **Security Reader** to view results | Connector is `Microsoft.Security/securityConnectors` ([ADO quickstart](https://learn.microsoft.com/en-us/azure/defender-for-cloud/quickstart-onboard-devops)) |
| Azure DevOps | **Project Collection Administrator** + **Basic** access level (Stakeholder isn't enough) | Authorizing the OAuth connection |
| ADO org policy | *Third-party application access via OAuth* = **On** | Connector uses OAuth (Step C2) |
| GitHub (optional) | **Organization Owner** of the account/org where the GitHub App is installed | Step C6 |

**Sign-in and defaults:** `az login` to your tenant; `az account set --subscription <your-sub>` (*works in both*). Defender DevOps connectors are only available in some regions (East Asia, Australia East, Canada Central, West Europe, North Europe, Sweden Central, UK South, East US, Central US). **There is no India region**, so use **Central US** for the connector, while the resource group itself can be in Central India.

**Environment variables (Lab C)**

| PowerShell / bash | Value |
|---|---|
| `$env:ORG` / `ORG` | your ADO org name (as in Lab A) |
| `$env:PROJ` / `PROJ` | `az401-lab` |
| `$env:RG` / `RG` | `rg-az401-day14` (new, created by this lab) |
| `$env:LOC` / `LOC` | `centralindia` (resource group) |
| `$env:MDC_LOC` / `MDC_LOC` | `centralus` (connector region) |
| `$env:CONN_ADO` / `CONN_ADO` | `az401-ado-conn` |
| `$env:CONN_GH` / `CONN_GH` | `az401-gh-conn` (≤20 characters, optional C6) |
| Set by the steps | `SUB_ID` |

**Earlier labs this depends on:** Day 5 (ADO org/project), Lab A's repo (optional, gives the connector something to show), Lab B's public repo (optional C6).

**Verify prerequisites**

**PowerShell**
```powershell
# Lab C variables (replace ORG with your Azure DevOps organization name).
$env:ORG = "<your-ado-org>"; $env:PROJ = "az401-lab"; $env:RG = "rg-az401-day14"; $env:LOC = "centralindia"; $env:MDC_LOC = "centralus"; $env:CONN_ADO = "az401-ado-conn"; $env:CONN_GH = "az401-gh-conn"
# Azure CLI version (2.90+) and the signed-in subscription.
(az version -o json | ConvertFrom-Json).'azure-cli'; az account show --query "{name:name, id:id, user:user.name}" -o table
# Save the subscription ID and check your role assignments on it (expect Owner or Contributor).
$env:SUB_ID = az account show --query id -o tsv; az role assignment list --assignee (az ad signed-in-user show --query id -o tsv) --scope "/subscriptions/$env:SUB_ID" --query "[].roleDefinitionName" -o tsv
```

**Ubuntu (bash)**
```bash
# Lab C variables (replace ORG with your Azure DevOps organization name).
export ORG="<your-ado-org>" PROJ="az401-lab" RG="rg-az401-day14" LOC="centralindia" MDC_LOC="centralus" CONN_ADO="az401-ado-conn" CONN_GH="az401-gh-conn"
# Azure CLI version (2.90+) and the signed-in subscription.
az version --query '"azure-cli"' -o tsv; az account show --query "{name:name, id:id, user:user.name}" -o table
# Save the subscription ID and check your role assignments on it (expect Owner or Contributor).
export SUB_ID=$(az account show --query id -o tsv); az role assignment list --assignee "$(az ad signed-in-user show --query id -o tsv)" --scope "/subscriptions/$SUB_ID" --query "[].roleDefinitionName" -o tsv
```

**Expected result:** a CLI version ≥ 2.90, your MCT subscription, and `Owner` or `Contributor`. In ADO, **Organization settings → Users** shows you with **Basic** access, and **Organization settings → Permissions → Project Collection Administrators** lists you.
**Common errors:** the role list is empty → your access may come from a group (check **Subscriptions → Access control (IAM) → Check access** in the portal).

---

#### Step C1: Register the provider, confirm you're on free foundational CSPM, create the lab resource group (3 min)

**Goal:** `Microsoft.Security` registered, Defender CSPM (`CloudPosture`) still **Free**, and an empty `rg-az401-day14`.
**Why:** the DevOps connector's posture features are **free with foundational CSPM**; the paid **Defender CSPM** plan adds code-to-cloud mapping, attack paths, PR annotations and SBOM queries. Knowing what's free is part of *design a scanning strategy* ([DevOps support](https://learn.microsoft.com/en-us/azure/defender-for-cloud/devops-support), [pricing API: CloudPosture](https://learn.microsoft.com/en-us/rest/api/defenderforcloud/pricings/get)).

**PowerShell**
```powershell
# Register the Defender for Cloud resource provider (no-op if already registered) and wait.
az provider register --namespace Microsoft.Security --wait
# Defender CSPM plan tier: expect Free (do NOT change it to Standard in this lab).
az security pricing show --name CloudPosture --query "{plan:name, tier:pricingTier}" -o table
# Lab resource group for the connector resource.
az group create --name $env:RG --location $env:LOC --tags project=az401 day=14 --query "{name:name, state:properties.provisioningState}" -o table
```

**Ubuntu (bash)**
```bash
# Register the Defender for Cloud resource provider (no-op if already registered) and wait.
az provider register --namespace Microsoft.Security --wait
# Defender CSPM plan tier: expect Free (do NOT change it to Standard in this lab).
az security pricing show --name CloudPosture --query "{plan:name, tier:pricingTier}" -o table
# Lab resource group for the connector resource.
az group create --name "$RG" --location "$LOC" --tags project=az401 day=14 --query "{name:name, state:properties.provisioningState}" -o table
```

**Expected result:** `CloudPosture  Free` and `rg-az401-day14  Succeeded`.
**Common errors:** `AuthorizationFailed` on registration → you need Contributor at subscription scope. If the tier shows `Standard`, someone enabled Defender CSPM, which is billed per resource; leave it alone and check it with **Defender for Cloud → Environment settings → your subscription → Defender plans**.

#### Step C2: Allow third-party OAuth in your Azure DevOps org (2 min, portal only)

**Goal:** the org policy that lets the Defender connector authorize.
**Why:** the ADO connector uses OAuth and fails without this policy ([ADO quickstart](https://learn.microsoft.com/en-us/azure/defender-for-cloud/quickstart-onboard-devops), [change app access policies](https://learn.microsoft.com/en-us/azure/devops/organizations/accounts/change-application-access-policies)).

**Portal path:** `https://dev.azure.com/<org>` → **Organization settings → Security → Policies → Application connection policies → Third-party application access via OAuth → On**.
**Expected result:** the toggle shows **On** and saves automatically.
**Common errors:** the toggle is missing or locked → the org is governed by an Entra tenant policy, so ask the tenant admin (unlikely for a personal org).

#### Step C3: Create the Azure DevOps connector in Defender for Cloud (5 min, portal)

**Goal:** a `Microsoft.Security/securityConnectors` resource named `az401-ado-conn` that auto-discovers your org.
**Why:** *Connect Microsoft Defender for Cloud DevOps Security to … Azure DevOps*. The portal is the supported path because creation needs an interactive OAuth consent. The CLI's `devops create --authorization-code` exists but expects a token you'd have to obtain yourself, so it isn't used here ([ADO quickstart](https://learn.microsoft.com/en-us/azure/defender-for-cloud/quickstart-onboard-devops), [CLI devops create](https://learn.microsoft.com/en-us/cli/azure/security/security-connector/devops)).

1. Azure portal → **Microsoft Defender for Cloud → Environment settings → Add environment → Azure DevOps**.
2. **Name** `az401-ado-conn`, **Subscription** your MCT subscription, **Resource group** `rg-az401-day14`, **Region** **Central US**.
3. **Next: Configure access → Authorize**. Check that the tenant dropdown matches the tenant your ADO org is connected to → read the permission list → **Accept**.
4. **Organizations:** select **all existing organizations** (auto-discovers projects and repos in orgs where you're PCA).
5. If a plans page offers **Defender CSPM** or other paid plans, leave them **Off**.
6. **Next: Review and generate → Create**.

**Expected result:** the connector shows in **Environment settings** with the Azure DevOps icon. In ADO, **Organization settings → Extensions** shows *Microsoft Defender for DevOps Container Mapping* installed automatically.
**Common errors:** *no organizations found* → OAuth policy off (C2) or you're not PCA/Basic; wrong tenant → reauthorize after switching the tenant dropdown. Everything the connector does in ADO is **attributed to your identity**; production setups use a dedicated service account.

#### Step C4: Verify the connector with the Azure CLI (5 min)

**Goal:** see the connector, its DevOps configuration, and the discovered org/projects/repos from the CLI.
**Why:** `az security security-connector` (Preview) is the scriptable view for audits and automation ([CLI security-connector](https://learn.microsoft.com/en-us/cli/azure/security/security-connector), [CLI repo list](https://learn.microsoft.com/en-us/cli/azure/security/security-connector/devops/azuredevopsorg/project/repo)).

**PowerShell**
```powershell
# Connectors in the lab resource group: name, environment, region.
az security security-connector list --resource-group $env:RG --query "[].{name:name, environment:environmentName, location:location}" -o table
# DevOps configuration of the connector (provisioning state, auto-discovery).
az security security-connector devops show --security-connector-name $env:CONN_ADO --resource-group $env:RG -o jsonc
# Discovered organizations, projects in your org, and repos in az401-lab (can take a while to populate).
az security security-connector devops azuredevopsorg list --security-connector-name $env:CONN_ADO --resource-group $env:RG --query "[].name" -o tsv; az security security-connector devops azuredevopsorg project list --security-connector-name $env:CONN_ADO --resource-group $env:RG --org-name $env:ORG --query "[].name" -o tsv; az security security-connector devops azuredevopsorg project repo list --security-connector-name $env:CONN_ADO --resource-group $env:RG --org-name $env:ORG --project-name $env:PROJ --query "[].name" -o tsv
```

**Ubuntu (bash)**
```bash
# Connectors in the lab resource group: name, environment, region.
az security security-connector list --resource-group "$RG" --query "[].{name:name, environment:environmentName, location:location}" -o table
# DevOps configuration of the connector (provisioning state, auto-discovery).
az security security-connector devops show --security-connector-name "$CONN_ADO" --resource-group "$RG" -o jsonc
# Discovered organizations, projects in your org, and repos in az401-lab (can take a while to populate).
az security security-connector devops azuredevopsorg list --security-connector-name "$CONN_ADO" --resource-group "$RG" --query "[].name" -o tsv; az security security-connector devops azuredevopsorg project list --security-connector-name "$CONN_ADO" --resource-group "$RG" --org-name "$ORG" --query "[].name" -o tsv; az security security-connector devops azuredevopsorg project repo list --security-connector-name "$CONN_ADO" --resource-group "$RG" --org-name "$ORG" --project-name "$PROJ" --query "[].name" -o tsv
```

**Expected result:** `az401-ado-conn  AzureDevOps  centralus`; a DevOps configuration with `provisioningState` `Succeeded` and `autoDiscovery` `Enabled` (field names best-effort); your org, `az401-lab`, and its repos (including `az401-day14-ghazdo` if you ran Lab A).
**Common errors:** `az: 'security-connector' is not in the 'az security' command group` → upgrade the CLI (`az upgrade`); empty lists → discovery takes up to **8 hours**.

#### Step C5: Read DevOps posture in Defender for Cloud (5 min now, revisit after discovery)

**Goal:** know where DevOps findings surface.
**Why:** Defender aggregates GHAzDO/GHAS findings (code, secrets, dependencies) and posture recommendations (for example, branch policies) across ADO, GitHub and GitLab into one console ([Defender for DevOps overview](https://learn.microsoft.com/en-us/azure/defender-for-cloud/defender-for-devops-introduction)).

**Portal path:** **Defender for Cloud → DevOps security** (the *Advanced Security status* column shows whether GHAzDO/GHAS is on per repo) → select a repo; **Defender for Cloud → Recommendations** filtered by *Environment = Azure DevOps*; **Defender for Cloud → Inventory**.
**Expected result:** after discovery, `az401-day14-ghazdo` lists its code, secret and dependency findings **only if Lab A's GHAzDO products are on**; otherwise you'll see recommendations such as *Azure DevOps repositories should have GitHub Advanced Security for Azure DevOps enabled* (wording best-effort).
**Common errors:** nothing visible after 8 hours → open the connector in **Environment settings** and check its status; reauthorize if the authorizing account lost access.

#### Step C6 (optional, 10 min, ₹0): GitHub connector for the public lab repo

**Goal:** `az401-gh-conn` connected to your GitHub account so Lab B's repo appears in DevOps security.
**Why:** the same console covers GitHub; the connector installs the **Defender for Cloud (DevOps security) GitHub App**, and you need the **Organization Owner** role in GitHub ([GitHub quickstart](https://learn.microsoft.com/en-us/azure/defender-for-cloud/quickstart-onboard-github)).

1. **Defender for Cloud → Environment settings → Add environment → GitHub**. Name `az401-gh-conn` (**max 20 characters**), same subscription, RG and region (Central US).
2. **Next: Configure access → Authorize** → sign in to GitHub → **Install** the Defender for Cloud GitHub App and grant access to **Only select repositories → az401-day14-scanning** (lab hygiene; Microsoft recommends *All repositories* for full coverage).
3. Choose auto-discovery for existing organizations → **Next: Review and generate → Create**.
4. Verify with `az security security-connector devops githubowner list --security-connector-name <name> --resource-group <rg> -o table` (*works in both* after you substitute the values).

**Expected result:** `vijayraavi` listed as a GitHub owner. The support page lists GitHub Enterprise Cloud while the quickstart lists Free/Pro/Team too, so personal-account behavior is **best-effort**.
**Common errors:** session timeout if you wait too long before installing the app; repeat the Authorize step.

#### Verify Lab C

**PowerShell**
```powershell
# Connector exists, Defender CSPM is still Free, and the lab RG contains only connector resources.
az security security-connector show --name $env:CONN_ADO --resource-group $env:RG --query "{name:name, env:environmentName, region:location}" -o table; az security pricing show --name CloudPosture --query pricingTier -o tsv; az resource list --resource-group $env:RG --query "[].{name:name, type:type}" -o table
```

**Ubuntu (bash)**
```bash
# Connector exists, Defender CSPM is still Free, and the lab RG contains only connector resources.
az security security-connector show --name "$CONN_ADO" --resource-group "$RG" --query "{name:name, env:environmentName, region:location}" -o table; az security pricing show --name CloudPosture --query pricingTier -o tsv; az resource list --resource-group "$RG" --query "[].{name:name, type:type}" -o table
```

**Expected result:** `az401-ado-conn  AzureDevOps  centralus`, `Free`, and only `Microsoft.Security/securityConnectors` resources.

#### Cleanup Lab C (you run it; your choice)

Everything below was created by Lab C. Keeping the connector costs ₹0 on foundational CSPM, so you can keep it for Days 15–19 and delete it later.

**PowerShell**
```powershell
# Delete the Azure DevOps connector (stops discovery; its findings disappear from Defender).
az security security-connector delete --name $env:CONN_ADO --resource-group $env:RG --yes
# Only if you ran C6: delete the GitHub connector too.
az security security-connector delete --name $env:CONN_GH --resource-group $env:RG --yes
# Delete the lab resource group (created in C1; contains nothing else) without waiting.
az group delete --name $env:RG --yes --no-wait
```

**Ubuntu (bash)**
```bash
# Delete the Azure DevOps connector (stops discovery; its findings disappear from Defender).
az security security-connector delete --name "$CONN_ADO" --resource-group "$RG" --yes
# Only if you ran C6: delete the GitHub connector too.
az security security-connector delete --name "$CONN_GH" --resource-group "$RG" --yes
# Delete the lab resource group (created in C1; contains nothing else) without waiting.
az group delete --name "$RG" --yes --no-wait
```

Then, in the portals (optional):
- ADO **Organization settings → Extensions → Microsoft Defender for DevOps Container Mapping → Uninstall** (it was installed by the connector).
- GitHub **Settings → Applications → Installed GitHub Apps → the Defender for Cloud DevOps security app → Configure → Uninstall** (only if you ran C6).
- Set **Third-party application access via OAuth** back to Off **only if** nothing else you use (for example, other OAuth apps) depends on it.

#### Low-cost notes (Lab C)
- Connectors, discovery, inventory and DevOps recommendations are part of **foundational CSPM (free)**. Don't enable **Defender CSPM** (`CloudPosture` → Standard), which is billed per billable resource ([DevOps support](https://learn.microsoft.com/en-us/azure/defender-for-cloud/devops-support)).
- Secret/code/dependency findings in Defender come **from** GHAzDO/GHAS, so they cost what those products cost (Lab A), not extra Defender fees.
- Agentless code scanning (preview) runs daily on the default branch through the connectors (repos < 1 GB) and is listed as one way to get code/IaC recommendations. Which plan includes it isn't clear from the support table, so treat it as best-effort and leave its toggle at the default in this lab ([DevOps support](https://learn.microsoft.com/en-us/azure/defender-for-cloud/devops-support)).

---

## 3. Exam traps

| Trap | Right answer | Source |
|---|---|---|
| "Enable GHAS on a **private** GitHub repo for a team on GitHub Free" | Secret Protection / Code Security need **GitHub Team or Enterprise**; public repos get the core features free | [About GHAS](https://docs.github.com/en/get-started/learning-about-github/about-github-advanced-security) |
| "Dependabot alerts need Code Security" | Dependabot alerts and security updates are free on **all** repos; dependency review on **private** repos needs Code Security | [Dependabot alerts](https://docs.github.com/en/code-security/concepts/supply-chain-security/about-dependabot-alerts), [dependency review](https://docs.github.com/en/code-security/concepts/supply-chain-security/about-dependency-review) |
| Block a PR that **adds** a vulnerable package | **Dependency review action** + required status check (Dependabot alerts only report what is already in the branch) | [configure the action](https://docs.github.com/en/code-security/how-tos/secure-your-supply-chain/manage-your-dependency-security/configuring-the-dependency-review-action) |
| "Push protection scans the whole history" | Push protection checks **new pushes** only; secret scanning (GitHub) / history scanning (GHAzDO) find existing secrets | [push protection](https://docs.github.com/en/code-security/concepts/secret-security/push-protection), [GHAzDO secret scanning](https://learn.microsoft.com/en-us/azure/devops/repos/security/github-advanced-security-secret-scanning?view=azure-devops) |
| Bypass GHAzDO push protection | Add `skip-secret-scanning:true` to the commit message; an alert is still created (and audited) | [GHAzDO secret scanning](https://learn.microsoft.com/en-us/azure/devops/repos/security/github-advanced-security-secret-scanning?view=azure-devops) |
| Bypass reason on GitHub that leaves an **open** alert | *I'll fix it later* (open). *Used in tests* and *false positive* close the alert | [push protection](https://docs.github.com/en/code-security/concepts/secret-security/push-protection) |
| GHAzDO CodeQL default setup for **Go** or **Swift** | Not supported by default setup → use **advanced setup** (`AdvancedSecurity-Codeql-Init@1` / `-Autobuild@1` / `-Analyze@1`) | [GHAzDO code scanning](https://learn.microsoft.com/en-us/azure/devops/repos/security/github-advanced-security-code-scanning?view=azure-devops) |
| Order of the GHAzDO CodeQL tasks | **Init → build (or Autobuild) → Analyze**; Dependency-Scanning runs after restore/build | [CodeQL Init task](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/advanced-security-codeql-init-v1?view=azure-pipelines) |
| Publish results from a non-CodeQL tool in ADO | `AdvancedSecurity-Publish@1` with SARIF files (`SarifsInputDirectory`, `Category`) | [Publish task](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/advanced-security-publish-v1?view=azure-pipelines) |
| PR gate that ignores **existing** debt | Status check **`NewHighAndCritical`** (needs build validation); `AllHighAndCritical` blocks on all | [Sprint 275](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/sprint-275-update) |
| GHAzDO is billed per user license | Per **active committer** (pushed in the last 90 days), deduplicated per Azure subscription and per product; billed to the subscription linked to the org | [GHAzDO billing](https://learn.microsoft.com/en-us/azure/devops/repos/security/github-advanced-security-billing?view=azure-devops) |
| "Enable all" also covers new repos | No: auto-enable for **new** repos/projects is a separate toggle | [configure GHAzDO](https://learn.microsoft.com/en-us/azure/devops/repos/security/configure-github-advanced-security-features?view=azure-devops) |
| Who creates the Defender ADO connector | Azure **Contributor/Security Admin** + ADO **Project Collection Administrator** with **Basic** access + OAuth policy On | [ADO quickstart](https://learn.microsoft.com/en-us/azure/defender-for-cloud/quickstart-onboard-devops) |
| Defender DevOps connector cost | Inventory + DevOps recommendations are **foundational CSPM (free)**; attack paths, code-to-cloud, PR annotations need **Defender CSPM** | [DevOps support](https://learn.microsoft.com/en-us/azure/defender-for-cloud/devops-support) |
| Secret/dependency findings in Defender for an ADO repo | Require **GHAzDO** enabled on that repo (Defender aggregates, it doesn't scan secrets itself; CredScan is deprecated) | [DevOps support](https://learn.microsoft.com/en-us/azure/defender-for-cloud/devops-support), [MSDO](https://learn.microsoft.com/en-us/azure/defender-for-cloud/azure-devops-extension) |
| Copilot coding agent needs GHAS to scan its code | No: CodeQL, advisory and secret checks run **without a GHAS license** | [risks and mitigations](https://docs.github.com/en/copilot/concepts/agents/cloud-agent/risks-and-mitigations) |

## 4. Key takeaways

1. **Layer the controls:** prevent (push protection, dependency review, PR status checks), detect (secret/code/dependency scanning, CodeQL), fix (Dependabot security updates, Copilot Autofix), and govern (Defender for Cloud DevOps security across ADO, GitHub and GitLab) ([DevOps support](https://learn.microsoft.com/en-us/azure/defender-for-cloud/devops-support)).
2. **GitHub:** Secret Protection $19 and Code Security $30 per active committer per month, purchasable on Team/Enterprise; **public repos get the core features free** ([plans](https://github.com/security/plans), [About GHAS](https://docs.github.com/en/get-started/learning-about-github/about-github-advanced-security)).
3. **GHAzDO:** the same two products for Azure Repos; enable at repo/project/org level; billed **per active committer** to the org's linked Azure subscription; a subscription with a spending limit can't pay ([billing](https://learn.microsoft.com/en-us/azure/devops/repos/security/github-advanced-security-billing?view=azure-devops), [billing FAQ](https://learn.microsoft.com/en-us/azure/devops/organizations/billing/billing-faq?view=azure-devops)).
4. **CodeQL:** start with **default setup** (both platforms); move to **advanced setup** for unsupported languages, custom build steps, extra query suites or non-default branches ([GHAzDO code scanning](https://learn.microsoft.com/en-us/azure/devops/repos/security/github-advanced-security-code-scanning?view=azure-devops), [GitHub default setup](https://docs.github.com/en/code-security/how-tos/find-and-fix-code-vulnerabilities/configure-code-scanning/configuring-default-setup-for-code-scanning)).
5. **SARIF** is the interchange format: `github/codeql-action/upload-sarif` with `category` on GitHub, `AdvancedSecurity-Publish@1` in ADO ([REST: code scanning](https://docs.github.com/en/rest/code-scanning/code-scanning), [Publish task](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/advanced-security-publish-v1?view=azure-pipelines)).
6. **Dependabot vs dependency review:** alerts and fix PRs for what's already there, vs a PR gate for what's being added ([Dependabot security updates](https://docs.github.com/en/code-security/concepts/supply-chain-security/about-dependabot-security-updates), [dependency review](https://docs.github.com/en/code-security/concepts/supply-chain-security/about-dependency-review)).
7. **Copilot Autofix** suggests fixes for code scanning alerts (free on public repos); in ADO it is **preview** and billed with AI credits ([about autofix](https://docs.github.com/en/code-security/concepts/code-scanning/copilot-autofix-for-code-scanning), [Sprint 282](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/sprint-282-update)).
8. **Defender for Cloud connectors:** one per org per tenant, OAuth as the authorizing user, supported regions only (no India region), up to 8 h discovery, free on foundational CSPM ([ADO quickstart](https://learn.microsoft.com/en-us/azure/defender-for-cloud/quickstart-onboard-devops), [GitHub quickstart](https://learn.microsoft.com/en-us/azure/defender-for-cloud/quickstart-onboard-github)).
9. **Agents:** Copilot cloud agent self-checks with CodeQL, the advisory database and secret scanning; the GitHub MCP server's `run_secret_scanning` lets any MCP agent scan before committing (needs Secret Protection) ([risks and mitigations](https://docs.github.com/en/copilot/concepts/agents/cloud-agent/risks-and-mitigations), [MCP secret scanning](https://docs.github.com/en/code-security/how-tos/use-ghas-with-ai-coding-agents/scan-for-secrets-with-github-mcp-server)).

## Sources

Every source below was read on Mon 7 Dec 2026 (IST).

**Study guide:** [AZ-401 study guide](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/az-401)

**GitHub Advanced Security for Azure DevOps (Microsoft Learn):** [Configure GHAzDO](https://learn.microsoft.com/en-us/azure/devops/repos/security/configure-github-advanced-security-features?view=azure-devops) · [Billing](https://learn.microsoft.com/en-us/azure/devops/repos/security/github-advanced-security-billing?view=azure-devops) · [Permissions](https://learn.microsoft.com/en-us/azure/devops/repos/security/github-advanced-security-permissions?view=azure-devops) · [Secret scanning](https://learn.microsoft.com/en-us/azure/devops/repos/security/github-advanced-security-secret-scanning?view=azure-devops) · [Dependency scanning](https://learn.microsoft.com/en-us/azure/devops/repos/security/github-advanced-security-dependency-scanning?view=azure-devops) · [Dependency scanning ecosystems](https://learn.microsoft.com/en-us/azure/devops/repos/security/github-advanced-security-dependency-scanning-ecosystems?view=azure-devops) · [Code scanning](https://learn.microsoft.com/en-us/azure/devops/repos/security/github-advanced-security-code-scanning?view=azure-devops) · [CodeQL Init task](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/advanced-security-codeql-init-v1?view=azure-pipelines) · [CodeQL Autobuild task](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/advanced-security-codeql-autobuild-v1?view=azure-pipelines) · [Dependency Scanning task](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/advanced-security-dependency-scanning-v1?view=azure-pipelines) · [Publish task](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/advanced-security-publish-v1?view=azure-pipelines) · [REST: repo enablement](https://learn.microsoft.com/en-us/rest/api/azure/devops/advancedsecurity/repo-enablement/update?view=azure-devops-rest-7.2) · [REST: alerts](https://learn.microsoft.com/en-us/rest/api/azure/devops/advancedsecurity/alerts/list?view=azure-devops-rest-7.2) · [Entra tokens for ADO](https://learn.microsoft.com/en-us/azure/devops/cli/entra-tokens?view=azure-devops) · [Billing FAQ](https://learn.microsoft.com/en-us/azure/devops/organizations/billing/billing-faq?view=azure-devops) · [Set up billing](https://learn.microsoft.com/en-us/azure/devops/organizations/billing/set-up-billing-for-your-organization-vs?view=azure-devops) · [Application access policies](https://learn.microsoft.com/en-us/azure/devops/organizations/accounts/change-application-access-policies) · [az repos](https://learn.microsoft.com/en-us/cli/azure/repos?view=azure-cli-latest) · [az pipelines](https://learn.microsoft.com/en-us/cli/azure/pipelines?view=azure-cli-latest)

**Microsoft Defender for Cloud:** [DevOps security overview](https://learn.microsoft.com/en-us/azure/defender-for-cloud/defender-for-devops-introduction) · [DevOps support and prerequisites](https://learn.microsoft.com/en-us/azure/defender-for-cloud/devops-support) · [Connect Azure DevOps](https://learn.microsoft.com/en-us/azure/defender-for-cloud/quickstart-onboard-devops) · [Connect GitHub](https://learn.microsoft.com/en-us/azure/defender-for-cloud/quickstart-onboard-github) · [CSPM plans](https://learn.microsoft.com/en-us/azure/defender-for-cloud/concept-cloud-security-posture-management) · [Agentless code scanning](https://learn.microsoft.com/en-us/azure/defender-for-cloud/agentless-code-scanning) · [MSDO for Azure DevOps](https://learn.microsoft.com/en-us/azure/defender-for-cloud/azure-devops-extension) · [az security security-connector](https://learn.microsoft.com/en-us/cli/azure/security/security-connector?view=azure-cli-latest) · [az … devops](https://learn.microsoft.com/en-us/cli/azure/security/security-connector/devops) · [az … repo list](https://learn.microsoft.com/en-us/cli/azure/security/security-connector/devops/azuredevopsorg/project/repo) · [REST: pricings](https://learn.microsoft.com/en-us/rest/api/defenderforcloud/pricings/get)

**GitHub Docs:** [About GHAS](https://docs.github.com/en/get-started/learning-about-github/about-github-advanced-security) · [About secret scanning](https://docs.github.com/en/code-security/concepts/secret-security/about-secret-scanning) · [Push protection](https://docs.github.com/en/code-security/concepts/secret-security/push-protection) · [Storing secrets safely (dummy token)](https://docs.github.com/en/get-started/learning-to-code/storing-your-secrets-safely) · [Default setup](https://docs.github.com/en/code-security/how-tos/find-and-fix-code-vulnerabilities/configure-code-scanning/configuring-default-setup-for-code-scanning) · [Copilot Autofix](https://docs.github.com/en/code-security/concepts/code-scanning/copilot-autofix-for-code-scanning) · [Dependabot alerts](https://docs.github.com/en/code-security/concepts/supply-chain-security/about-dependabot-alerts) · [Dependabot security updates](https://docs.github.com/en/code-security/concepts/supply-chain-security/about-dependabot-security-updates) · [About dependency review](https://docs.github.com/en/code-security/concepts/supply-chain-security/about-dependency-review) · [Configure the dependency review action](https://docs.github.com/en/code-security/how-tos/secure-your-supply-chain/manage-your-dependency-security/configuring-the-dependency-review-action) · [Ruleset rules](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets) · [REST: repos](https://docs.github.com/en/rest/repos/repos) · [REST: code scanning](https://docs.github.com/en/rest/code-scanning/code-scanning) · [Scan for secrets with the GitHub MCP server](https://docs.github.com/en/code-security/how-tos/use-ghas-with-ai-coding-agents/scan-for-secrets-with-github-mcp-server) · [Copilot cloud agent risks and mitigations](https://docs.github.com/en/copilot/concepts/agents/cloud-agent/risks-and-mitigations) · [Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions) · [gh api](https://cli.github.com/manual/gh_api)

**Changelogs and release notes:** [ADO Sprint 270](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/sprint-270-update) · [Sprint 272](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/sprint-272-update) · [Sprint 275](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/sprint-275-update) · [Sprint 276](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/sprint-276-update) · [Sprint 280](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/sprint-280-update) · [Sprint 281](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/sprint-281-update) · [Sprint 282](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/sprint-282-update) · [MCP secret scanning GA](https://github.blog/changelog/2026-05-05-secret-scanning-with-github-mcp-server-is-now-generally-available/) · [Block PRs with exposed secrets](https://github.blog/changelog/2026-09-09-block-pull-requests-with-exposed-secrets-from-merging/) · [Secrets in Actions logs](https://github.blog/changelog/2026-11-09-secret-scanning-detects-secrets-in-github-actions-workflow-logs/) · [Secret scanning on demand](https://github.blog/changelog/2026-11-17-secret-scanning-on-demand-for-developers-and-agents/) · [dependency-review-action releases](https://github.com/actions/dependency-review-action/releases) · [codeql-action](https://github.com/github/codeql-action) · [github-mcp-server](https://github.com/github/github-mcp-server) · [GitHub CLI releases](https://github.com/cli/cli/releases) · [Azure CLI releases](https://github.com/Azure/azure-cli/releases) · [PowerShell releases](https://github.com/PowerShell/PowerShell/releases)

**Pricing:** [GitHub security plans](https://github.com/security/plans) · [Azure DevOps pricing](https://azure.microsoft.com/en-us/pricing/details/devops/azure-devops-services/) · [Azure Retail Prices API](https://learn.microsoft.com/en-us/rest/api/cost-management/retail-prices/azure-retail-prices) · [GHSA-8q59-q68h-6hv4 (PyYAML)](https://github.com/advisories/GHSA-8q59-q68h-6hv4)
