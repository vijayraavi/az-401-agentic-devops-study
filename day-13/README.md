# Day 13 | Sun 6 Dec 2026 (IST): Sensitive information (Azure Key Vault in Azure Pipelines and GitHub Actions, secrets/keys/certificates, secure files, GitHub secrets and environments, leakage prevention)

- [lesson.md](lesson.md): concepts and labs.
  - **Concepts:**
    - Strategy: avoid the secret (WIF/OIDC), centralise what's left in Key Vault, scope access, keep values out of logs.
    - Azure Key Vault essentials: secrets vs keys vs certificates (a certificate's PFX is read as a secret), **Azure RBAC as the default** (API 2026-02-01, CLI 2.90+; older API versions retire 27 Feb 2027), data-plane roles (Secrets User, Secrets Officer, Certificate User, Crypto User, Reader), soft delete (7–90 days) and purge protection, cost.
    - Azure Pipelines: Key Vault-linked variable groups (secrets only, latest value, re-mapping, private endpoint limit), `AzureKeyVault@2` (`SecretsFilter`, `RunAsPreJob`), secret variables (`env:` mapping, `issecret`/`isoutput`, `task.setsecret`, fork PRs), protected resources and per-pipeline authorization, secure files and `DownloadSecureFile@1`.
    - GitHub Actions: organization/repository/environment secrets (lowest level wins, limits, when each is read), environments with required reviewers and branch rules, forks/Dependabot/reusable workflows, Key Vault via `azure/login@v3` OIDC + `::add-mask::`, `gh secret set`.
    - Designing pipelines that don't leak: masking limits (substrings, transforms, JSON), never on the command line, `-o none`, `pull_request_target`, script injection, pin actions to SHA, push protection, and what to do after a leak (delete the log, rotate).
    - Agents: Copilot cloud agent **Agents** secrets and variables (since 8 May 2026), `COPILOT_MCP_` secrets for MCP servers, the agent firewall, Azure OIDC in `copilot-setup-steps.yml`, and what changed recently.
  - Mermaid diagrams.
  - **Labs A–B:**
    - A: Azure DevOps. Key Vault (RBAC, 7-day retention) with a secret, key and self-signed certificate → user-assigned managed identity + WIF service connection with **Key Vault Secrets User** → Key Vault-linked variable group + a normal variable group with a secret → certificate PFX uploaded as a **secure file** → YAML pipeline with 5 jobs (variable groups, `AzureKeyVault@2`, log masking demo with `task.setsecret`, secret output handoff, `DownloadSecureFile@1`) → per-pipeline authorization via REST.
    - B: GitHub (`vijayraavi/az401-lab-app`). User-assigned managed identity + environment-scoped federated credential (immutable subject) with only **Key Vault Secrets User** → environment `day13-secrets` with a required reviewer and branch rule → repository vs environment secret precedence → workflow with `azure/login@v3` (`allow-no-subscriptions`), `az keyvault secret show` + `::add-mask::` + `$GITHUB_ENV`, and masking pitfalls.
  - User-run cleanup (pipeline, variable groups, secure file, service connection, environment, secrets, branches, then the resource group; the vault stays soft-deleted for 7 days or can be purged) and cost notes: under ₹1.
- [cheatsheet.md](cheatsheet.md): one-page summary
- [infographic.png](infographic.png): visual summary (regenerate with `python3 make_infographic.py`)
- [practice-questions.md](practice-questions.md): 5 exam-style questions with answers
