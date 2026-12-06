# Day 13 Cheat Sheet: Sensitive information in automation (Domain 4)

**Exam skills** ([AZ-401 study guide](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/az-401)): integrate Azure Key Vault into Azure Pipelines and GitHub Actions · implement and manage secrets, keys, certificates · manage sensitive information during deployment (secure files, GitHub secrets) · design pipelines that prevent leakage.

**Strategy** ([secrets in Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/secrets?view=azure-devops))
- 1) **Avoid** secrets: WIF/OIDC, managed identities. 2) **Centralise** the rest in **Key Vault**. 3) **Scope**: Secrets User on one vault + protected resources + environments. 4) **Keep out of logs**: `env:` mapping, masking, no forks.

**Key Vault** ([RBAC guide](https://learn.microsoft.com/en-us/azure/key-vault/general/rbac-guide), [RBAC default](https://learn.microsoft.com/en-us/azure/key-vault/general/access-control-default), [soft delete](https://learn.microsoft.com/en-us/azure/key-vault/general/soft-delete-overview), [about certificates](https://learn.microsoft.com/en-us/azure/key-vault/certificates/about-certificates), [about keys](https://learn.microsoft.com/en-us/azure/key-vault/keys/about-keys), [pricing](https://azure.microsoft.com/en-us/pricing/details/key-vault/))
- Objects: **secret** (≤ 25 KB) · **key** (used *through* the vault; HSM-protected keys need Premium) · **certificate** (creates addressable key + secret, same name; PFX via the *secret*).
- **RBAC = default for new vaults** (API 2026-02-01+); API versions before 2026-02-01 retire **27 Feb 2027**; CLI **2.90+**. Owner has **no data actions**.
- Roles: **Secrets User** (read values incl. cert PFX → pipelines) · Secrets Officer (manage secrets) · Certificate User / Certificates Officer · Crypto User / Crypto Officer · **Key Vault Reader** (metadata only) · Administrator (all data plane, no role assignments) · Data Access Administrator (assign KV roles).
- **Soft delete** always on, **7–90 days** (default 90, set at creation); name blocked until purge/expiry; `az keyvault recover` / `purge`. **Purge protection** optional, irreversible, needed by e.g. Storage CMK. Deleted state = no usage charge; purge/recover billed.
- Standard: no vault fee, **₹2.79 / 10,000 operations** (Central India, retail API, 6 Dec 2026).

**Azure Pipelines** ([link variable groups](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/link-variable-groups-to-key-vaults?view=azure-devops), [AzureKeyVault@2](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/azure-key-vault-v2?view=azure-pipelines), [secret variables](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/set-secret-variables?view=azure-devops), [variable groups](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/variable-groups?view=azure-devops))
- **KV-linked variable group**: maps secret **names**, fetches **latest value** at run time; **secrets only** (no keys/certs); new/deleted secrets → re-map; CLI can't update it; RBAC vault + **private endpoint** not supported (ADO isn't a trusted service).
- **`AzureKeyVault@2`**: `azureSubscription`, `KeyVaultName`, `SecretsFilter` (default `*` → use a list), `RunAsPreJob`; cert → base64 PFX string; Forbidden = missing role/policy; firewall → hosted-agent IP ranges.
- Secret variables: RSA-2048 encrypted; **not auto-mapped** → `env: X: $(secret)`; never on the command line; substrings and JSON not masked; fork PRs (GitHub repos) get none.
- `##vso[task.setvariable variable=x;issecret=true;isoutput=true;isreadonly=true]v` (debug only) · `##vso[task.setsecret]derived` (masks from then on) · cross-job: `$[ dependencies.job.outputs['step.x'] ]`.
- **Protected resources**: service connections, variable groups (secret vars), secure files, environments, repos, pools → per-pipeline authorization (`pipelinepermissions/{endpoint|variablegroup}/{id}`), approvals, **branch control**; avoid *Open access*.

**Secure files** ([secure files](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/secure-files?view=azure-devops), [DownloadSecureFile@1](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/download-secure-file-v1?view=azure-pipelines))
- Certs, keystores, provisioning profiles, SSH keys · **≤ 10 MB** · encrypted · can't edit (delete + re-upload) · authorize per pipeline.
- `DownloadSecureFile@1` `secureFile: <uploaded name>`, `name: x` → `$(x.secureFilePath)` in `$(Agent.TempDirectory)`; runs at **stage start**; **deleted when the job ends**; agent ≥ 2.182.1.

**GitHub Actions** ([secrets reference](https://docs.github.com/en/actions/reference/security/secrets), [use secrets](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-secrets), [environments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments), [KV in Actions](https://learn.microsoft.com/en-us/azure/developer/github/github-actions-key-vault))
- Levels: org (policy all/private/selected; not for private repos on Free) → repo → **environment**; same name → **lowest level wins**. Limits 1,000 / 100 / 100; **48 KB**; names no `GITHUB_` prefix.
- Read time: org/repo at **queue**, environment at **job start** (after required reviewers + branch rules). Reviewers/wait timer on Free/Pro/Team = **public repos** only.
- Not passed to **forks** (except `GITHUB_TOKEN`), **Dependabot**, or **reusable workflows** (use `secrets:` / `secrets: inherit`). Write access = can read all repo secrets.
- KV pattern: `id-token: write` → `azure/login@v3` (`allow-no-subscriptions: true` if only a vault role) → `az keyvault secret show … -o tsv` → `echo "::add-mask::$V"` **first** → `$GITHUB_ENV`. Masked values can't be step outputs. Pin actions to SHA.
- `gh secret set NAME --env ENV` · `--app actions|agents|dependabot|codespaces` · values encrypted locally (libsodium sealed box).

**Leakage prevention** ([secure use reference](https://docs.github.com/en/actions/reference/security/secure-use), [push protection](https://docs.github.com/en/code-security/secret-scanning/introduction/about-push-protection))
- Register derived values · no structured secrets · `-o none` · review logs after valid + invalid input · leak → **delete log + rotate** · avoid `pull_request_target` + untrusted checkout · env var instead of `${{ github.event.* }}` in `run:`.
- Push protection for users: on by default for public repos. Actions workflow-log secret scanning (preview, GHEC). Deep dive = Day 14.

**Agents** ([Copilot secrets](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/customize-cloud-agent/configure-secrets-and-variables), [firewall](https://docs.github.com/en/copilot/how-tos/use-copilot-agents/coding-agent/customize-the-agent-firewall), [MCP](https://docs.github.com/en/copilot/how-tos/use-copilot-agents/coding-agent/extend-coding-agent-with-mcp))
- Copilot cloud agent → **Agents** secrets/variables (repo + org, since 8 May 2026; old `copilot` env values migrated); no Actions secrets; `COPILOT_MCP_*` → MCP servers only; cloud sandbox = secrets only. Azure: OIDC in `copilot-setup-steps.yml` (`environment: copilot`). Firewall limits exfiltration, but not other MCP servers or setup steps.
