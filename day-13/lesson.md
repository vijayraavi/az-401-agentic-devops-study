# Day 13 (Sun 6 Dec 2026): Sensitive information in automation: Azure Key Vault in Azure Pipelines and GitHub Actions, secrets/keys/certificates, secure files, GitHub secrets and environments, and leakage prevention

**Domain 4: Design and implement a security and compliance plan (15–20%)**
Study-guide bullets covered today ([source](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/az-401)):
- *Design and implement a strategy for managing sensitive information in automation*
  - Integrate Azure Key Vault into Azure Pipelines and GitHub Actions
  - Implement and manage secrets, keys, and certificates
  - Design and implement a strategy for managing sensitive information during deployment, including Azure Pipelines secure files and GitHub secrets
  - Design Azure Pipelines and GitHub Actions to prevent leakage of sensitive information

Day 12 removed the *Azure* credential from your pipelines (workload identity federation and OIDC). Today covers the secrets that are left: API keys, database passwords, signing certificates, keystores. You keep them in **one** place (Azure Key Vault), give pipelines **read-only, short-lived** access to them, and design runs so the values never show up in logs, forks or artifacts. Secret *scanning* (push protection, GitHub Advanced Security) is Day 14. Today only touches it where it prevents leaks ([PLAN.md](../PLAN.md)).

Time box: about 3 h (45 min concepts, about 1 h 50 min labs, 25 min cheat sheet + questions).
Lab assets reused from Days 1–12: the Entra-backed Azure DevOps organization and project **`az401-lab`** with its Azure Repos repo **`az401-lab`** (Day 1), the free Microsoft-hosted parallel job (Day 6), and the **public** GitHub repo **`vijayraavi/az401-lab-app`** with its **immutable** OIDC subject prefix (Days 10 and 12). The WIF service connection and the GitHub OIDC identity use the **same CLI pattern as Day 12** (Lab A steps A2–A4 and Lab B steps B1–B2). If you skipped the Day 12 cleanup, you can reuse those identities. The prerequisites explain how ([Day 1](../day-01/lesson.md), [Day 12](../day-12/lesson.md)).

> **Cost today (you run everything yourself; nothing was run against your Azure subscription, Azure DevOps org or GitHub repos).** The labs create one **Key Vault (Standard)**, two user-assigned managed identities, federated credentials and role assignments. A Standard vault has **no monthly fee**. You pay per operation: **₹2.79 per 10,000 secret, key (RSA 2048) and certificate operations** in Central India (Azure retail prices API, read 6 Dec 2026) ([Key Vault pricing](https://azure.microsoft.com/en-us/pricing/details/key-vault/), [retail prices API](https://learn.microsoft.com/en-us/rest/api/cost-management/retail-prices/azure-retail-prices)). Today needs fewer than 200 operations (about ₹0.05). Managed identities, federated credentials and RBAC are free ([managed identities overview](https://learn.microsoft.com/en-us/entra/identity/managed-identities-azure-resources/overview)). Pipelines use the Azure DevOps **free Microsoft-hosted job** ([parallel jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/licensing/concurrent-jobs?view=azure-devops)), and standard GitHub-hosted runners are free in **public** repos ([Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions)). Expected total: **under ₹1**. A deleted vault stays **soft-deleted** (no charge for a vault that isn't used) until you purge it or the retention period ends. See the cleanup.

> **Note on the exam.** The study guide says most questions cover GA features, with preview features possible if commonly used ([study guide](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/az-401)). Today teaches **YAML pipelines only** and **WIF/OIDC only**: no client secret is stored anywhere. Preview items are marked **(preview)**: the Azure DevOps (Entra) service connection ([Sprint 275](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/sprint-275-update)), secret scanning of Actions workflow logs ([changelog](https://github.blog/changelog/2026-11-09-secret-scanning-detects-secrets-in-github-actions-workflow-logs/)) and push protection for AI-detected secrets ([push protection](https://docs.github.com/en/code-security/secret-scanning/introduction/about-push-protection)).

---

## 1. Concepts

### 1.1 Today's skills on one map

```mermaid
flowchart LR
    R["Day 13<br/>Sensitive information"]:::root
    R --> A["AVOID SECRETS FIRST<br/>WIF / OIDC<br/>managed identities"]:::avoid
    R --> K["AZURE KEY VAULT<br/>secrets · keys · certificates<br/>RBAC · soft delete"]:::kv
    R --> P["AZURE PIPELINES<br/>KV-linked variable group<br/>AzureKeyVault@2 · secret vars"]:::ado
    R --> F["SECURE FILES<br/>DownloadSecureFile@1<br/>certs · keystores · SSH keys"]:::file
    R --> G["GITHUB SECRETS<br/>org · repo · environment<br/>OIDC + az keyvault"]:::gh
    R --> M["LEAKAGE PREVENTION<br/>masking · setsecret · add-mask<br/>forks · least privilege"]:::leak
    R --> X["AGENTS<br/>Copilot Agents secrets<br/>COPILOT_MCP_ · firewall"]:::agent
    classDef root fill:#2d3436,stroke:#fdcb6e,stroke-width:3px,color:#ffffff
    classDef avoid fill:#00b894,stroke:#006b56,color:#ffffff
    classDef kv fill:#0984e3,stroke:#074f8a,color:#ffffff
    classDef ado fill:#6c5ce7,stroke:#3d2f9e,color:#ffffff
    classDef file fill:#e17055,stroke:#8a3b26,color:#ffffff
    classDef gh fill:#24292f,stroke:#8b949e,color:#ffffff
    classDef leak fill:#e84393,stroke:#8e1f58,color:#ffffff
    classDef agent fill:#00cec9,stroke:#008080,color:#2d3436
```

### 1.2 The strategy: avoid the secret, centralise what's left, scope access, keep values out of logs

1. **Avoid secrets where you can.** Microsoft's Azure Pipelines guidance starts with "Secrets present inherent security risks, so it's best not to use them at all": use **service connections**, **managed identities**, and `AzureCLI@2` with `addSpnToEnvironment` instead of stored credentials ([secrets in Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/secrets?view=azure-devops)). On GitHub, use **OIDC** to Azure, so no cloud credential is stored as a secret ([OIDC with Azure](https://learn.microsoft.com/en-us/azure/developer/github/connect-from-azure-openid-connect)). That was Day 12.
2. **Centralise the rest in Azure Key Vault.** It's "best to securely manage secret variables in Azure Key Vault", because Azure RBAC can limit access to a secret or a group of secrets ([secrets in Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/secrets?view=azure-devops)). The same vault serves both platforms: a KV-linked variable group or `AzureKeyVault@2` in Azure Pipelines, and `azure/login` (OIDC) + `az keyvault secret show` in GitHub Actions ([Key Vault in GitHub Actions](https://learn.microsoft.com/en-us/azure/developer/github/github-actions-key-vault)).
3. **Scope access.** Give the pipeline identity **Key Vault Secrets User** (read) on **one vault**, not Officer/Administrator ([Key Vault RBAC guide](https://learn.microsoft.com/en-us/azure/key-vault/general/rbac-guide)). Treat variable groups, secure files and service connections as **protected resources**: authorize pipelines one by one and add approvals and checks ([resource security](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/resources?view=azure-devops)). On GitHub, put production secrets in an **environment** with required reviewers and branch rules ([secrets concepts](https://docs.github.com/en/actions/concepts/security/secrets)).
4. **Keep values out of logs and untrusted code.** Masking is best-effort on both platforms. Map secrets to environment variables (never on the command line), don't use structured data as a secret, register derived values (`##vso[task.setsecret]`, `::add-mask::`), and never give secrets to fork PRs ([set secret variables](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/set-secret-variables?view=azure-devops), [secure use reference](https://docs.github.com/en/actions/reference/security/secure-use)).

```mermaid
flowchart TD
    Q1{"Does the target accept<br/>Entra ID / OIDC?"}:::q
    Q1 -->|Yes| W["No secret at all:<br/>WIF service connection ·<br/>azure/login OIDC · managed identity"]:::good
    Q1 -->|No: API key, DB password,<br/>3rd-party token| KV["Store it in Azure Key Vault<br/>(RBAC, one vault per app/env)"]:::kv
    KV --> Q2{"Platform?"}:::q
    Q2 -->|Azure Pipelines| Q3{"Many pipelines,<br/>same secrets?"}:::q
    Q3 -->|Yes| VG["Variable group linked to Key Vault<br/>+ pipeline permissions + checks"]:::ado
    Q3 -->|No / one job| T["AzureKeyVault@2 task<br/>SecretsFilter = only what you need"]:::ado
    Q2 -->|GitHub Actions| GH["Environment + OIDC azure/login<br/>az keyvault secret show + ::add-mask::"]:::gh
    KV -.->|"a FILE: .pfx, keystore,<br/>provisioning profile, SSH key"| SF["Azure Pipelines secure file<br/>DownloadSecureFile@1 (≤ 10 MB)"]:::file
    Q2 -.->|"small non-Azure secret,<br/>no vault needed"| GS["GitHub environment secret<br/>(required reviewers)"]:::gh
    classDef q fill:#fdcb6e,stroke:#b38a1e,color:#2d3436
    classDef good fill:#00b894,stroke:#006b56,color:#ffffff
    classDef kv fill:#0984e3,stroke:#074f8a,color:#ffffff
    classDef ado fill:#6c5ce7,stroke:#3d2f9e,color:#ffffff
    classDef gh fill:#24292f,stroke:#8b949e,color:#ffffff
    classDef file fill:#e17055,stroke:#8a3b26,color:#ffffff
```

### 1.3 Azure Key Vault essentials: secrets, keys, certificates, RBAC and soft delete

**Object types** ([Key Vault in Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/azure-key-vault?view=azure-devops), [Key Vault RBAC guide](https://learn.microsoft.com/en-us/azure/key-vault/general/rbac-guide), [about certificates](https://learn.microsoft.com/en-us/azure/key-vault/certificates/about-certificates), [export certificates](https://learn.microsoft.com/en-us/azure/key-vault/certificates/how-to-export-certificate)):

| Object | What it is | Pipeline use | Read with |
|---|---|---|---|
| **Secret** | Any string up to 25 KB: password, API key, connection string | KV-linked variable group, `AzureKeyVault@2`, `az keyvault secret show` | *Key Vault Secrets User* |
| **Key** | RSA/EC key you use *through* the vault (software-protected in Standard and Premium, HSM-protected in Premium) ([about keys](https://learn.microsoft.com/en-us/azure/key-vault/keys/about-keys)) | Sign/encrypt *through* the vault (`az keyvault key sign/encrypt`) | *Key Vault Crypto User* |
| **Certificate** | X.509 cert + policy (issuer, validity, auto-renew). Key Vault also stores an addressable **key** and **secret** (the PFX/PEM with private key) with the same name | Download the secret portion as base64 PFX (`AzureKeyVault@2` gives the PFX as a string) | Public part: *Key Vault Certificate User*; PFX with private key: *Key Vault Secrets User* |

Secret size: up to 25 KB per secret ([about secrets](https://learn.microsoft.com/en-us/azure/key-vault/secrets/about-secrets)). A certificate also creates an addressable key and secret with the same name ([about certificates](https://learn.microsoft.com/en-us/azure/key-vault/certificates/about-certificates)). Software vs HSM-protected keys and their prices are on the pricing page ([Key Vault pricing](https://azure.microsoft.com/en-us/pricing/details/key-vault/)). Variable groups linked to Key Vault map **secrets only**; keys and certificates aren't supported there ([link variable groups](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/link-variable-groups-to-key-vaults?view=azure-devops)). `AzureKeyVault@2` returns a certificate's PFX as a base64 string that you import in a script ([AzureKeyVault@2](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/azure-key-vault-v2?view=azure-pipelines)).

**Access model: Azure RBAC (default) vs access policies (legacy)**
- Starting with control-plane **API version 2026-02-01**, **Azure RBAC is the default** for **newly created** vaults (`enableRbacAuthorization = true`). Existing vaults keep their model. All control-plane API versions **before 2026-02-01 retire on 27 Feb 2027**. Use Azure CLI **2.90.0+** or Azure PowerShell **16.3.0+** ([plan for RBAC default](https://learn.microsoft.com/en-us/azure/key-vault/general/access-control-default)).
- `az keyvault create`: "RBAC authorization is enabled by default" ([az keyvault](https://learn.microsoft.com/en-us/cli/azure/keyvault?view=azure-cli-latest)). RBAC is the recommended data-plane model ([RBAC vs access policies](https://learn.microsoft.com/en-us/azure/key-vault/general/rbac-access-policy)).
- Exam trap: the `AzureKeyVault@2` docs still say to add an **access policy** with Get and List ([AzureKeyVault@2](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/azure-key-vault-v2?view=azure-pipelines)). That's for **access-policy vaults**. For an RBAC vault, assign **Key Vault Secrets User** to the service connection's identity ([link variable groups: RBAC key vaults](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/link-variable-groups-to-key-vaults?view=azure-devops)).

**Key Vault data-plane roles you must know** (all "only work for key vaults that use the Azure role-based access control permission model") ([Key Vault RBAC guide](https://learn.microsoft.com/en-us/azure/key-vault/general/rbac-guide)):

| Role | Can do | Give it to |
|---|---|---|
| Key Vault **Administrator** | All data-plane operations on certificates, keys and secrets; **can't** manage the vault resource or role assignments | You, in the lab (to create objects) |
| Key Vault **Secrets Officer** | Any action on secrets except managing permissions | A rotation job |
| Key Vault **Secrets User** | **Read secret contents**, including the secret portion of a certificate with private key | **Pipeline / workflow identity** |
| Key Vault **Certificates Officer** / **Certificate User** | Manage certificates / read entire certificate contents | Cert lifecycle automation / consumers |
| Key Vault **Crypto Officer** / **Crypto User** | Manage keys / perform cryptographic operations with keys | Key admins / a signing pipeline |
| Key Vault **Reader** | Read **metadata** only; can't read secret contents or key material | Auditors, inventory tools |
| Key Vault **Data Access Administrator** | Add/remove assignments of the Key Vault roles above (ABAC-constrained) | Delegated access managers |

You can assign roles at **vault** scope or even on an **individual secret** ([Key Vault RBAC guide](https://learn.microsoft.com/en-us/azure/key-vault/general/rbac-guide)). The Azure **Reader** role gives control-plane read (see the vault) but **no** data actions (no secret values) ([built-in roles: security](https://learn.microsoft.com/en-us/azure/role-based-access-control/built-in-roles/security)).

**Soft delete and purge protection** ([soft-delete overview](https://learn.microsoft.com/en-us/azure/key-vault/general/soft-delete-overview)):
- Soft delete is **on by default for new vaults and can't be disabled**. Deleted vaults and objects are retained **7–90 days** (default **90**), and you set the retention **only at creation**.
- You **can't reuse a soft-deleted vault's name** until the retention period expires or you purge it.
- **Purge protection** (optional, irreversible once on) blocks purging until the retention period passes. It's recommended for encryption keys, and services such as Storage require it.
- Billing: a soft-deleted object has no usage, so no bill. **Purge** and **recover** are billed as normal operations.

**Rotation and hygiene:** use separate vaults per application and environment, rotate secrets, set expiration dates, and log access ([secrets best practices](https://learn.microsoft.com/en-us/azure/key-vault/secrets/secrets-best-practices)). A KV-linked variable group always fetches the **latest** secret value at run time, so rotation needs no YAML change ([link variable groups](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/link-variable-groups-to-key-vaults?view=azure-devops)).

### 1.4 Azure Pipelines: where sensitive values live

| Option | Scope | Notes | Source |
|---|---|---|---|
| **Secret variable in the pipeline UI** | One pipeline | Encrypted at rest with a 2048-bit RSA key; lock icon / *Keep this value secret* | [set secret variables](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/set-secret-variables?view=azure-devops) |
| **Variable group** (Library) | Many pipelines in a project | Secret variables in a group are a **protected resource** (pipeline permissions, approvals, checks). Non-secret variables aren't protected. Library security roles | [variable groups](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/variable-groups?view=azure-devops) |
| **Variable group linked to Key Vault** | Many pipelines | Maps **secret names only**; values fetched at run time; new/deleted vault secrets must be re-mapped by hand; **secrets only** (no keys/certs); the CLI **can't update** an `AzureKeyVault` group | [link variable groups](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/link-variable-groups-to-key-vaults?view=azure-devops), [variable groups](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/variable-groups?view=azure-devops) |
| **`AzureKeyVault@2` task** | One job | `SecretsFilter` (default `*`; use a comma-separated list), `RunAsPreJob` (make secrets available to the whole job); certificates come back as base64 PFX | [AzureKeyVault@2](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/azure-key-vault-v2?view=azure-pipelines) |
| **Secure file** | Many pipelines | Certificates, keystores, provisioning profiles, SSH keys; **≤ 10 MB**; encrypted at rest; protected resource; **can't be edited** (delete + re-upload) | [secure files](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/secure-files?view=azure-devops) |
| **Logging command** `##vso[task.setvariable …;issecret=true]` | Rest of the job (or later jobs with `isOutput=true`) | **Least secure, so debugging only**: anyone who can see the pipeline can see the command | [set secret variables](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/set-secret-variables?view=azure-devops), [logging commands](https://learn.microsoft.com/en-us/azure/devops/pipelines/scripts/logging-commands?view=azure-devops) |

**Rules the exam likes:**
- Secrets are **not** decrypted into environment variables automatically. Map them with `env:` on each step (`API_KEY: $(demo-api-key)`). Non-secret variables *are* mapped automatically ([set secret variables](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/set-secret-variables?view=azure-devops)).
- **Never pass secrets on the command line** (some OSes log arguments) or echo them. Masking never covers **substrings**. If `abc123` is the secret, `abc` isn't masked. **Structured data** (JSON) defeats masking ([set secret variables](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/set-secret-variables?view=azure-devops), [secrets in Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/secrets?view=azure-devops)).
- `##vso[task.setsecret]value` registers a **transformed or derived** value (for example base64) as a secret for the rest of the job. Earlier occurrences aren't masked ([logging commands](https://learn.microsoft.com/en-us/azure/devops/pipelines/scripts/logging-commands?view=azure-devops)).
- `task.setvariable` properties: `issecret`, `isoutput` (reference as `$(stepName.var)` or `dependencies.<job>.outputs['<step>.<var>']`), `isreadonly` (downstream tasks can't overwrite it) ([set variables in scripts](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/set-variables-scripts?view=azure-devops)).
- With GitHub repos, **PR builds from forks can't access secret variables** by default ([define variables](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/variables?view=azure-devops)). You can also require a team member's comment before fork PR validation runs. Since Sprint 275 you can set this per PR source ([Sprint 275](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/sprint-275-update)).
- YAML pipelines must be **authorized** to use a variable group or secure file, because otherwise anyone who can push YAML could read the group. Prefer per-pipeline authorization over *Open access* ([variable groups](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/variable-groups?view=azure-devops), [secure files](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/secure-files?view=azure-devops)).
- Pin secrets to a branch: combine **branch control** checks on the protected resource, variable-group pipeline permissions and a `condition` on `Build.SourceBranch` ([secrets in Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/secrets?view=azure-devops), [resource security](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/resources?view=azure-devops)).
- **Network:** an RBAC vault behind a **private endpoint** isn't supported for variable-group linking, because Azure DevOps isn't a trusted service. Use public access, or an access-policy vault, or `AzureKeyVault@2` on a self-hosted agent that can reach the private endpoint. If the vault firewall is on, Microsoft-hosted agents need the weekly IP ranges ([link variable groups](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/link-variable-groups-to-key-vaults?view=azure-devops), [AzureKeyVault@2](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/azure-key-vault-v2?view=azure-pipelines), [Key Vault in Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/azure-key-vault?view=azure-devops)).
- Azure CLI output: use `-o none` on commands that return secrets, and pass secrets via secret variables ([secrets in Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/secrets?view=azure-devops)).
- `DownloadSecureFile@1`: the `secureFile` input is the **name you uploaded**; the output is `$(<name>.secureFilePath)` (in `$(Agent.TempDirectory)`). The task **runs at the start of its stage**, and the file is **deleted when the job ends** (success, failure or cancel). Needs agent 2.182.1+ ([DownloadSecureFile@1](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/download-secure-file-v1?view=azure-pipelines), [secure files](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/secure-files?view=azure-devops)).

```mermaid
sequenceDiagram
    autonumber
    participant Run as Pipeline run (YAML)
    participant ADO as Azure DevOps
    participant Entra as Microsoft Entra ID
    participant KV as Key Vault (RBAC)
    rect rgb(232, 224, 255)
    Run->>ADO: job needs group vg-az401-d13-kv
    ADO->>ADO: pipeline authorized? checks passed?
    ADO->>Entra: OIDC token of WIF service connection
    Entra-->>ADO: Entra access token (no client secret)
    end
    rect rgb(214, 234, 255)
    ADO->>KV: GET latest value of each mapped secret
    KV-->>ADO: values (Key Vault Secrets User)
    end
    rect rgb(255, 228, 236)
    ADO-->>Run: secret variables (masked as ***)
    Note over Run: map with env: API_KEY: $(demo-api-key)<br/>never echo, never on the command line
    end
```

### 1.5 GitHub Actions: secrets, variables and environments

**Levels and precedence** ([secrets concepts](https://docs.github.com/en/actions/concepts/security/secrets), [secrets reference](https://docs.github.com/en/actions/reference/security/secrets)):
- **Organization** secrets (policy: all / private / selected repos). **Not available to private repos on GitHub Free** ([use secrets](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-secrets)). **Repository** secrets. **Environment** secrets, readable only by jobs that reference the environment, after its protection rules pass.
- Same name at several levels: the **lowest level wins** (environment > repository > organization).
- Limits: 1,000 org, 100 repo and 100 environment secrets; **48 KB** per secret (larger: encrypt a file with gpg and store the passphrase as a secret). Names: letters, digits and `_`, no `GITHUB_` prefix, no leading digit, case-insensitive ([secrets reference](https://docs.github.com/en/actions/reference/security/secrets), [use secrets](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-secrets)).
- **When they're read:** org and repo secrets when the run is **queued**; environment secrets when the **job that references the environment starts** ([secrets reference](https://docs.github.com/en/actions/reference/security/secrets)).
- Secrets are encrypted client-side with **libsodium sealed boxes** before they reach GitHub ([secrets concepts](https://docs.github.com/en/actions/concepts/security/secrets)). `gh secret set` encrypts locally. Use `--env` for an environment secret and `--app agents|dependabot|codespaces` for other secret types ([gh secret set](https://cli.github.com/manual/gh_secret_set)).
- **Not passed:** to workflows triggered from **forks** (except `GITHUB_TOKEN`), automatically to **reusable workflows** (pass `secrets:` or `secrets: inherit`), or to **Dependabot**-triggered workflows ([use secrets](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-secrets), [reusable workflows](https://docs.github.com/en/actions/reference/workflows-and-actions/reusable-workflows)).
- **Anyone with write access to the repo can read all its secrets** (they can write a workflow that uses them). Use environments with **required reviewers** and **deployment branch** rules for anything sensitive ([secure use reference](https://docs.github.com/en/actions/reference/security/secure-use)).
- **Environments by plan:** on Free/Pro/Team, required reviewers and wait timers work only in **public** repos. Environments in private repos need Pro/Team/Enterprise ([manage environments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)). `vijayraavi/az401-lab-app` is public, so all of it works on your plan.
- Use **variables** (`vars.*`) for non-sensitive configuration (client IDs, vault name). Only secrets are redacted ([Key Vault in GitHub Actions](https://learn.microsoft.com/en-us/azure/developer/github/github-actions-key-vault), [OIDC with Azure](https://learn.microsoft.com/en-us/azure/developer/github/connect-from-azure-openid-connect)).

**Key Vault from GitHub Actions (no stored Azure secret)** ([Key Vault in GitHub Actions](https://learn.microsoft.com/en-us/azure/developer/github/github-actions-key-vault), [azure/login](https://github.com/Azure/login)):
1. `permissions: id-token: write` → `azure/login@v3` with `client-id`, `tenant-id`, `subscription-id` (or `allow-no-subscriptions: true` when the identity only has a vault role).
2. `az keyvault secret show --vault-name … --name … --query value -o tsv` into a shell variable.
3. `echo "::add-mask::$VALUE"` **before** anything prints or exports it; then hand it on via `$GITHUB_ENV` or use it in the same step. A masked value **can't be set as a step output** ([workflow commands](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-commands)).
4. Pin third-party actions to a **full-length commit SHA** (azure/login documents SHA pinning, and its version tags such as `v3.0.2` are immutable) ([secure use reference](https://docs.github.com/en/actions/reference/security/secure-use), [azure/login](https://github.com/Azure/login)).

```mermaid
flowchart LR
    subgraph ORG["Organization secrets (policy: all / private / selected)"]
      subgraph REPO["Repository secrets"]
        subgraph ENV["Environment secrets: day13-secrets"]
          E1["read when the job starts<br/>after reviewers + branch rules"]:::env
        end
        R1["read when the run is queued"]:::repo
      end
    end
    J1["job without environment"]:::job -->|"sees"| R1
    J2["job: environment: day13-secrets"]:::job -->|"sees (env wins on same name)"| E1
    F["workflow from a fork /<br/>Dependabot"]:::bad -.->|"no secrets<br/>(GITHUB_TOKEN only)"| R1
    classDef env fill:#00b894,stroke:#006b56,color:#ffffff
    classDef repo fill:#0984e3,stroke:#074f8a,color:#ffffff
    classDef job fill:#6c5ce7,stroke:#3d2f9e,color:#ffffff
    classDef bad fill:#d63031,stroke:#7f1d1d,color:#ffffff
    style ORG fill:#2d3436,stroke:#fdcb6e,color:#ffffff
    style REPO fill:#636e72,stroke:#dfe6e9,color:#ffffff
    style ENV fill:#55efc4,stroke:#00b894,color:#2d3436
```

### 1.6 Designing pipelines that don't leak

| Leak path | Control (Azure Pipelines) | Control (GitHub Actions) | Sources |
|---|---|---|---|
| Echo / debug output | Masking is best effort; never echo; map via `env:` | Redaction is best effort; never echo | [set secret variables](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/set-secret-variables?view=azure-devops), [secrets concepts](https://docs.github.com/en/actions/concepts/security/secrets) |
| Transformed values (base64, URL-encoded, signed JWT) | `##vso[task.setsecret]<derived>` | `::add-mask::<derived>` | [logging commands](https://learn.microsoft.com/en-us/azure/devops/pipelines/scripts/logging-commands?view=azure-devops), [secure use reference](https://docs.github.com/en/actions/reference/security/secure-use) |
| Substrings / structured secrets (JSON blob) | Substrings never masked; one secret per value | One secret per value | [set secret variables](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/set-secret-variables?view=azure-devops), [secure use reference](https://docs.github.com/en/actions/reference/security/secure-use) |
| Command-line arguments / tool error output | Env vars, not args; `-o none`; review logs after valid **and invalid** input | Same; review logs; delete the log and **rotate** if a value leaked | [secrets in Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/secrets?view=azure-devops), [secure use reference](https://docs.github.com/en/actions/reference/security/secure-use) |
| Untrusted PR code | Fork PRs get no secrets; require comments for fork PRs | Fork PRs get no secrets; avoid `pull_request_target`/`workflow_run` + checkout of untrusted code | [define variables](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/variables?view=azure-devops), [secure use reference](https://docs.github.com/en/actions/reference/security/secure-use) |
| Script injection | Pass values via `env:`/task inputs, not inline macros of user input | Intermediate env var instead of `${{ github.event... }}` in `run:` | [secrets in Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/secrets?view=azure-devops), [secure use reference](https://docs.github.com/en/actions/reference/security/secure-use) |
| Over-broad access | Per-pipeline authorization, approvals, branch control, Secrets User on one vault | Environment secrets + required reviewers, `permissions: {}` default | [resource security](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/resources?view=azure-devops), [secure use reference](https://docs.github.com/en/actions/reference/security/secure-use) |
| Secret committed to Git | GHAzDO push protection (Day 14); bypasses audited since Sprint 270 | **Push protection for users** is on by default for pushes to public repos; repo push protection needs Secret Protection (Day 14) | [Sprint 270](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/sprint-270-update), [push protection](https://docs.github.com/en/code-security/secret-scanning/introduction/about-push-protection) |
| Secret already in a log | Scrub manually; rotate | Delete the run log + rotate. Secret scanning of **Actions workflow logs** (preview, GHEC with Secret Protection/GHAS) | [secrets in Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/secrets?view=azure-devops), [changelog 9 Nov 2026](https://github.blog/changelog/2026-11-09-secret-scanning-detects-secrets-in-github-actions-workflow-logs/) |

GitHub also redacts some well-known formats **even when they aren't stored as secrets**: Azure keys, Azure AD client app passwords, database connection strings, bearer headers, JWTs, GitHub tokens and others ([secrets reference](https://docs.github.com/en/actions/reference/security/secrets)).

```mermaid
flowchart LR
    S["secret value<br/>abc123-demo-probe"]:::sec --> M1["exact value in log"]:::masked
    S --> M2["substring 'abc123'"]:::leak
    S --> M3["derived value<br/>(reversed, base64, JWT)"]:::leak
    M3 --> R["register it:<br/>##vso[task.setsecret] / ::add-mask::"]:::fix
    R --> M4["derived value in later lines"]:::masked
    S --> M5["JSON blob secret<br/>{ user, pass }"]:::leak
    M5 --> F2["split into one secret per value"]:::fix
    classDef sec fill:#2d3436,stroke:#fdcb6e,color:#ffffff
    classDef masked fill:#00b894,stroke:#006b56,color:#ffffff
    classDef leak fill:#d63031,stroke:#7f1d1d,color:#ffffff
    classDef fix fill:#0984e3,stroke:#074f8a,color:#ffffff
```

### 1.7 Agents: Copilot cloud agent secrets, MCP and the firewall

- **Agents secrets and variables (since 8 May 2026).** Copilot cloud agent has its own **Agents** type next to Actions, Codespaces and Dependabot, at **repository** and **organization** level (**Settings → Secrets and variables → Agents**). Values you previously kept in the repo's **`copilot` environment** were migrated automatically. The agent **doesn't** get Actions, Codespaces or Dependabot secrets. Secret values are masked in session logs ([changelog](https://github.blog/changelog/2026-05-08-more-flexible-secrets-and-variables-for-copilot-cloud-agent/), [configure secrets and variables](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/customize-cloud-agent/configure-secrets-and-variables)). CLI: `gh secret set NAME --app agents` ([gh secret set](https://cli.github.com/manual/gh_secret_set)).
- Names starting **`COPILOT_MCP_`** are given **only to MCP servers**, not to the agent's shell. Other Agents secrets are exposed as environment variables. In a **cloud sandbox** only secrets (not variables) are available ([configure secrets and variables](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/customize-cloud-agent/configure-secrets-and-variables), [extend cloud agent with MCP](https://docs.github.com/en/copilot/how-tos/use-copilot-agents/coding-agent/extend-coding-agent-with-mcp)).
- **Prefer OIDC over a stored secret for Azure:** the documented `copilot-setup-steps.yml` uses `id-token: write`, `environment: copilot` and `azure/login` with `allow-no-subscriptions: true`. Give that identity Key Vault Secrets User on one vault if the agent must read a secret ([extend cloud agent with MCP](https://docs.github.com/en/copilot/how-tos/use-copilot-agents/coding-agent/extend-coding-agent-with-mcp)).
- **Firewall:** on by default to limit **data exfiltration** (a recommended allowlist plus your custom hosts). It covers processes the agent starts through its Bash tool and the built-in Playwright MCP server. It does **not** cover other MCP servers or the setup steps, and "should not be considered a comprehensive security solution" ([agent firewall](https://docs.github.com/en/copilot/how-tos/use-copilot-agents/coding-agent/customize-the-agent-firewall)). MCP tools run **without asking for approval**, so give them least-privilege, read-only credentials ([extend cloud agent with MCP](https://docs.github.com/en/copilot/how-tos/use-copilot-agents/coding-agent/extend-coding-agent-with-mcp)).
- **Catch secrets before they're committed by agents:** secret scanning in the **GitHub MCP server** is GA (5 May 2026, repos with Secret Protection) ([changelog](https://github.blog/changelog/2026-05-05-secret-scanning-with-github-mcp-server-is-now-generally-available/)). Copilot's security review can run secret scanning on changes (preview, 17 Nov 2026) ([changelog](https://github.blog/changelog/2026-11-17-secret-scanning-on-demand-for-developers-and-agents/)).
- **Azure DevOps without PATs (preview):** the **Azure DevOps service connection** lets a pipeline call Azure DevOps with an Entra workload identity, so no PAT is stored. `AzureCLI@3` with `connectionType: azureDevOps` ([Sprint 275](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/sprint-275-update)).

### 1.8 What changed recently (teach current features only)

| When (IST) | Change | Source |
|---|---|---|
| 2026 (API 2026-02-01) | Key Vault: **Azure RBAC default** for new vaults; older control-plane API versions retire **27 Feb 2027**; CLI 2.90+ | [plan for RBAC default](https://learn.microsoft.com/en-us/azure/key-vault/general/access-control-default) |
| 15 Mar 2026 (Sprint 270) | GHAzDO: push-protection bypasses recorded in the Azure DevOps audit log | [Sprint 270](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/sprint-270-update) |
| 5 May 2026 | Secret scanning in the GitHub MCP server GA | [changelog](https://github.blog/changelog/2026-05-05-secret-scanning-with-github-mcp-server-is-now-generally-available/) |
| 8 May 2026 | Copilot cloud agent **Agents** secrets/variables (org + repo); `copilot` environment values migrated | [changelog](https://github.blog/changelog/2026-05-08-more-flexible-secrets-and-variables-for-copilot-cloud-agent/) |
| Jun 2026 (Sprint 275) | Azure DevOps (Entra) service connection (preview); fork-only comment requirement for GitHub PR validation | [Sprint 275](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/sprint-275-update) |
| 10 Sep 2026 (UTC) | `azure/login` v3.1.0 (latest); v1 is end of life | [azure/login](https://github.com/Azure/login) |
| 9 Sep 2026 | Ruleset rule: block PR merge while it introduces open secret scanning alerts (preview) | [changelog](https://github.blog/changelog/2026-09-09-block-pull-requests-with-exposed-secrets-from-merging/) |
| 9 Nov 2026 | Secret scanning of **Actions workflow logs** (preview, GHEC) | [changelog](https://github.blog/changelog/2026-11-09-secret-scanning-detects-secrets-in-github-actions-workflow-logs/) |
| 17 Nov 2026 | Copilot security review runs secret scanning on demand (preview) | [changelog](https://github.blog/changelog/2026-11-17-secret-scanning-on-demand-for-developers-and-agents/) |

---
## 2. Hands-on labs (about 1 h 50 min, under ₹1 Azure spend)

| Lab | What you build | Where | Cost |
|---|---|---|---|
| A | **Key Vault (Standard, Azure RBAC)** with two demo secrets, a key and a self-signed certificate → user-assigned identity + **WIF service connection** (Day 12 pattern) with **Key Vault Secrets User** on the vault only → **variable group linked to Key Vault** + a Library variable group with a secret → **secure file** (the PFX) → one YAML pipeline: KV-linked group, `AzureKeyVault@2` (secret + certificate), a read-yes/write-no test, a **log masking demo** (`issecret`, `setsecret`, secret output variables) and `DownloadSecureFile@1` | Azure DevOps + Azure | under ₹1 |
| B | Second user-assigned identity with an **environment-scoped federated credential** and **Key Vault Secrets User** only → environment `day13-secrets` with **you as required reviewer** + branch rule → environment variables, repo and environment **secrets with the same name** (precedence) → workflow: `azure/login@v3` (OIDC, `allow-no-subscriptions`), `az keyvault secret show` + `::add-mask::`, masking pitfalls, write denied | GitHub + Azure | ₹0 extra |

```mermaid
flowchart LR
    subgraph LA["Lab A · Azure DevOps"]
      A1["1 RG + Key Vault<br/>RBAC · Standard"]:::a --> A2["2 secrets · key<br/>· certificate"]:::a --> A3["3 UAMI + WIF SC<br/>Secrets User"]:::a --> A4["4 variable groups<br/>KV-linked + Library"]:::a --> A5["5 secure file<br/>(PFX)"]:::a --> A6["6-7 YAML · authorize<br/>· run · masking"]:::a
    end
    subgraph LB["Lab B · GitHub"]
      B1["1 UAMI + FIC<br/>Secrets User only"]:::b --> B2["2 environment<br/>reviewer + branch"]:::b --> B3["3 vars + secrets<br/>repo vs env"]:::b --> B4["4 workflow: OIDC →<br/>Key Vault · add-mask"]:::b
    end
    A2 -.->|same vault| B1
    classDef a fill:#0078d4,stroke:#004e8c,color:#ffffff
    classDef b fill:#24292f,stroke:#8b949e,color:#ffffff
```

How to read the commands: every shell block comes in a **PowerShell 7 (pwsh)** and an **Ubuntu (bash)** version, unless it's marked *works in both*. Each command has a comment line above it. YAML is shown once (it's the same on both). Run the blocks in order in **one** shell session, because later steps use the environment variables that earlier steps set.

---

### Lab A: Azure DevOps: Key Vault (RBAC) → WIF service connection → KV-linked variable group, `AzureKeyVault@2`, secure file and a log masking demo (65 min, under ₹1)

#### Lab A prerequisites

**Accounts and plans**

| Item | Needed for |
|---|---|
| Azure subscription (your MCT subscription; ₹8,000/month limit, today < ₹1) | Key Vault, identity, role assignments |
| Microsoft Entra tenant that backs your Azure DevOps org (Day 1) | WIF uses the Entra issuer; Entra tokens for REST |
| Azure DevOps org with project `az401-lab` and Azure Repos repo `az401-lab` (Day 1), free Microsoft-hosted job (Day 6) | Service connection, variable groups, secure file, pipeline |

**Tools and minimum versions**

| Tool | Minimum | Why |
|---|---|---|
| PowerShell | 7.4 (Windows; 7.7.0 is current) | `pwsh` commands |
| Azure CLI | **2.90.0** (Key Vault API 2026-02-01; 2.94.0 is current) | `az keyvault …`, `az identity …`, `az devops …`, `az pipelines …` |
| `azure-devops` extension | 1.0.x (auto-installs) | service connection, variable groups, pipeline |
| Git | 2.40+ | Push the YAML to Azure Repos |
| VS Code (`code`) | any | Edit the YAML |
| curl + jq (bash only) | curl 8+, jq 1.6+ | REST and JSON in bash |

Sources: [plan for RBAC default (CLI 2.90.0+)](https://learn.microsoft.com/en-us/azure/key-vault/general/access-control-default), [az keyvault](https://learn.microsoft.com/en-us/cli/azure/keyvault?view=azure-cli-latest), [az pipelines variable-group variable](https://learn.microsoft.com/en-us/cli/azure/pipelines/variable-group/variable?view=azure-devops-cli), [Azure CLI releases](https://github.com/Azure/azure-cli/releases).

**Required roles and permissions**

| Where | Role / permission | Why |
|---|---|---|
| Azure subscription | **Owner** (or Contributor + **User Access Administrator** / **Role Based Access Control Administrator**) | Create the group, vault and UAMI; assign Key Vault roles ([Key Vault RBAC guide](https://learn.microsoft.com/en-us/azure/key-vault/general/rbac-guide)) |
| Key Vault (data plane) | **Key Vault Administrator** for **you**, assigned in Step A1. Owner alone has **no data actions** on an RBAC vault | Create secrets, keys, certificates ([link variable groups: RBAC](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/link-variable-groups-to-key-vaults?view=azure-devops)) |
| Azure DevOps project | **Project Administrators** (or service connection **Creator/User** + Library **Creator** + pipeline create) | Service connection, variable groups, secure files, pipeline ([link variable groups](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/link-variable-groups-to-key-vaults?view=azure-devops), [secure files](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/secure-files?view=azure-devops)) |

**Sign-in and defaults**
- `az login` (pick the MCT subscription), then `az account set --subscription <id>` if needed.
- `az devops configure --defaults organization=https://dev.azure.com/<org> project=az401-lab` (in the verify block). `az devops` uses your **Entra sign-in**, so no PAT is needed ([Entra tokens with CLI](https://learn.microsoft.com/en-us/azure/devops/cli/entra-tokens?view=azure-devops)).
- Git to Azure Repos uses Git Credential Manager (Entra sign-in), as on Days 10–12.

**Environment variables (Lab A)**

| PowerShell / bash | Value |
|---|---|
| `$env:ORG` / `ORG` | your Azure DevOps org name |
| `$env:PROJ` / `PROJ` | `az401-lab` |
| `$env:WORK` / `WORK` | `~/az401-day13` (work folder) |
| `$env:LOC` / `LOC` | `centralindia` |
| `$env:RG` / `RG` | `rg-az401-day13` (both labs) |
| `$env:KV` / `KV` | `kv-az401-d13-<5 digits>` (set in Step A1, saved to `kv-name.txt`) |
| `$env:UAMI_ADO` / `UAMI_ADO` | `id-az401-d13-ado` |
| `$env:SC` / `SC` | `sc-az401-d13-kv` |
| `$env:VG_KV`, `$env:VG_APP` / `VG_KV`, `VG_APP` | `vg-az401-d13-kv` (linked to Key Vault), `vg-az401-d13-app` (Library secret) |
| `$env:SECURE_FILE` / `SECURE_FILE` | `az401-d13-demo.pfx` |
| `$env:PIPE`, `$env:BRANCH` / `PIPE`, `BRANCH` | `az401-day13-secrets`, `day13-secrets` |
| Set by the steps | `SUB_ID`, `SUB_NAME`, `TENANT_ID`, `PROJ_ID`, `KV_ID`, `ME_ID`, `CLIENT_ID`, `PRINCIPAL_ID`, `SC_ID`, `WIF_ISSUER`, `WIF_SUBJECT`, `VG_KV_ID`, `VG_APP_ID`, `PIPE_ID`, `RUN_ID` |

**Earlier labs this depends on:** Day 1 (org, project, repo, `az devops` defaults), Day 6 (hosted job works), Day 9 (runtime parameters), **Day 12 Lab A steps A2–A4** (the same UAMI → service connection → FIC pattern, repeated compactly in Step A3). **Reuse option:** if you didn't run the Day 12 cleanup and still have `sc-az401-d12-mi` (or `sc-az401-d12-app`), you can skip Step A3's first three commands. Set `SC` to that name, `SC_ID` from `az devops service-endpoint list --query "[?name=='<name>'].id" -o tsv`, and `PRINCIPAL_ID` to its identity's object ID (*works in both* with your shell's variable syntax). Then run only the two role assignments, and pass that name as the `serviceConnection` parameter in Step A7.

**Verify prerequisites**

**PowerShell**
```powershell
# Lab A variables. Replace <org> with your Azure DevOps org name.
$env:ORG = "<org>"; $env:PROJ = "az401-lab"; $env:WORK = "$HOME/az401-day13"; $env:LOC = "centralindia"; $env:RG = "rg-az401-day13"
# Names created in Lab A (also used in cleanup).
$env:UAMI_ADO = "id-az401-d13-ado"; $env:SC = "sc-az401-d13-kv"; $env:VG_KV = "vg-az401-d13-kv"; $env:VG_APP = "vg-az401-d13-app"; $env:SECURE_FILE = "az401-d13-demo.pfx"; $env:PIPE = "az401-day13-secrets"; $env:BRANCH = "day13-secrets"
# Work folder for JSON files, the cert policy and the clone.
New-Item -ItemType Directory -Force -Path $env:WORK | Out-Null
# Tool versions: expect PowerShell 7.4+, azure-cli 2.90+ and git 2.40+.
$PSVersionTable.PSVersion; az version --query '{cli:"azure-cli", ext:extensions}' -o json; git --version
# Install or upgrade the Azure DevOps extension.
az extension add --name azure-devops --upgrade --only-show-errors
# Signed-in subscription and tenant (expect your MCT subscription).
az account show --query "{name:name, id:id, tenant:tenantId, user:user.name}" -o table
# Azure DevOps defaults, then confirm the Day 1 repo exists.
az devops configure --defaults organization="https://dev.azure.com/$env:ORG" project="$env:PROJ"; az repos show --repository az401-lab --query "{name:name, defaultBranch:defaultBranch}" -o table
```

**Ubuntu (bash)**
```bash
# Lab A variables. Replace <org> with your Azure DevOps org name.
export ORG="<org>" PROJ=az401-lab WORK="$HOME/az401-day13" LOC=centralindia RG=rg-az401-day13
# Names created in Lab A (also used in cleanup).
export UAMI_ADO=id-az401-d13-ado SC=sc-az401-d13-kv VG_KV=vg-az401-d13-kv VG_APP=vg-az401-d13-app SECURE_FILE=az401-d13-demo.pfx PIPE=az401-day13-secrets BRANCH=day13-secrets
# Work folder for JSON files, the cert policy and the clone.
mkdir -p "$WORK"
# Tool versions: expect azure-cli 2.90+, git 2.40+, jq 1.6+.
az version --query '{cli:"azure-cli", ext:extensions}' -o json; git --version; jq --version
# Install or upgrade the Azure DevOps extension.
az extension add --name azure-devops --upgrade --only-show-errors
# Signed-in subscription and tenant (expect your MCT subscription).
az account show --query "{name:name, id:id, tenant:tenantId, user:user.name}" -o table
# Azure DevOps defaults, then confirm the Day 1 repo exists.
az devops configure --defaults organization="https://dev.azure.com/$ORG" project="$PROJ" && az repos show --repository az401-lab --query "{name:name, defaultBranch:defaultBranch}" -o table
```

**Expected result:** PowerShell 7.4+, `azure-cli` ≥ 2.90.0 with `azure-devops` listed, your MCT subscription and tenant, and repo `az401-lab` with default branch `refs/heads/main`.
**Common errors:** `azure-cli` older than 2.90.0: `az upgrade` (*works in both*). Older CLIs call Key Vault API versions that retire on 27 Feb 2027 ([plan for RBAC default](https://learn.microsoft.com/en-us/azure/key-vault/general/access-control-default)). `az devops` asks for a PAT: your `az login` account isn't a member of the org ([Entra tokens with CLI](https://learn.microsoft.com/en-us/azure/devops/cli/entra-tokens?view=azure-devops)).

---

#### Step A1: Resource group, Key Vault (Standard, Azure RBAC) and your data-plane role

**Goal:** an RBAC vault with 7-day soft-delete retention and no purge protection (lab only), plus **Key Vault Administrator** for you on that vault.
**Why:** *Integrate Azure Key Vault into Azure Pipelines and GitHub Actions*: one vault is the source of truth for both platforms. RBAC is the default and recommended model. The retention period can only be set at creation ([soft-delete overview](https://learn.microsoft.com/en-us/azure/key-vault/general/soft-delete-overview), [plan for RBAC default](https://learn.microsoft.com/en-us/azure/key-vault/general/access-control-default), [az keyvault](https://learn.microsoft.com/en-us/cli/azure/keyvault?view=azure-cli-latest)).

**PowerShell**
```powershell
# Resource group for both labs, tagged so you can find lab objects later.
az group create --name $env:RG --location $env:LOC --tags project=az401 day=13 --query "{name:name, state:properties.provisioningState}" -o table
# Globally unique vault name (3-24 chars); saved to a file so a new shell can reload it with: $env:KV = Get-Content "$env:WORK/kv-name.txt"
$env:KV = "kv-az401-d13-$(Get-Random -Minimum 10000 -Maximum 99999)"; Set-Content -Path "$env:WORK/kv-name.txt" -Value $env:KV; $env:KV
# Create the vault: Standard SKU, Azure RBAC (explicit, although it's the default), 7-day soft-delete retention (minimum), purge protection left off so cleanup can purge.
az keyvault create --name $env:KV --resource-group $env:RG --location $env:LOC --sku standard --enable-rbac-authorization true --retention-days 7 --tags project=az401 day=13 --query "{name:name, sku:properties.sku.name, rbac:properties.enableRbacAuthorization, softDelete:properties.enableSoftDelete, retentionDays:properties.softDeleteRetentionInDays, purgeProtection:properties.enablePurgeProtection, uri:properties.vaultUri}" -o jsonc
# Vault resource ID (the scope for every role assignment today) and your own Entra object ID.
$env:KV_ID = az keyvault show --name $env:KV --query id -o tsv; $env:ME_ID = az ad signed-in-user show --query id -o tsv
# Key Vault Administrator for you on this vault only; principal type avoids a Graph lookup.
az role assignment create --role "Key Vault Administrator" --assignee-object-id $env:ME_ID --assignee-principal-type User --scope $env:KV_ID --query "{role:roleDefinitionName, scope:scope}" -o table
```

**Ubuntu (bash)**
```bash
# Resource group for both labs, tagged so you can find lab objects later.
az group create --name "$RG" --location "$LOC" --tags project=az401 day=13 --query "{name:name, state:properties.provisioningState}" -o table
# Globally unique vault name (3-24 chars); saved to a file so a new shell can reload it with: export KV=$(cat "$WORK/kv-name.txt")
export KV="kv-az401-d13-$(shuf -i 10000-99999 -n 1)"; echo "$KV" > "$WORK/kv-name.txt"; echo "$KV"
# Create the vault: Standard SKU, Azure RBAC (explicit, although it's the default), 7-day soft-delete retention (minimum), purge protection left off so cleanup can purge.
az keyvault create --name "$KV" --resource-group "$RG" --location "$LOC" --sku standard --enable-rbac-authorization true --retention-days 7 --tags project=az401 day=13 --query "{name:name, sku:properties.sku.name, rbac:properties.enableRbacAuthorization, softDelete:properties.enableSoftDelete, retentionDays:properties.softDeleteRetentionInDays, purgeProtection:properties.enablePurgeProtection, uri:properties.vaultUri}" -o jsonc
# Vault resource ID (the scope for every role assignment today) and your own Entra object ID.
export KV_ID=$(az keyvault show --name "$KV" --query id -o tsv) ME_ID=$(az ad signed-in-user show --query id -o tsv)
# Key Vault Administrator for you on this vault only; principal type avoids a Graph lookup.
az role assignment create --role "Key Vault Administrator" --assignee-object-id "$ME_ID" --assignee-principal-type User --scope "$KV_ID" --query "{role:roleDefinitionName, scope:scope}" -o table
```

**Expected result:** `rg-az401-day13  Succeeded`, then `"sku": "standard"`, `"rbac": true`, `"softDelete": true`, `"retentionDays": 7`, `"purgeProtection": null`, `"uri": "https://kv-az401-d13-NNNNN.vault.azure.net/"`, and one row `Key Vault Administrator  /subscriptions/…/vaults/kv-az401-d13-NNNNN`.
**Portal path:** **Azure portal → Key vaults → kv-az401-d13-NNNNN → Settings → Access configuration** (*Permission model: Azure role-based access control*) and **Properties** (*Soft-delete: enabled, 7 days*; *Purge protection: disabled*).
**Common errors:**
- `VaultAlreadyExists` / `The vault name … is already in use`: names are global, and a **soft-deleted** vault keeps its name for the retention period. Rerun the name line to get a new suffix ([soft-delete overview](https://learn.microsoft.com/en-us/azure/key-vault/general/soft-delete-overview)).
- `AuthorizationFailed` on `az role assignment create`: you need Owner, User Access Administrator or Role Based Access Control Administrator ([Key Vault RBAC guide](https://learn.microsoft.com/en-us/azure/key-vault/general/rbac-guide)).
- Purge protection can't be turned off once it's on. Don't add `--enable-purge-protection` in a lab ([soft-delete overview](https://learn.microsoft.com/en-us/azure/key-vault/general/soft-delete-overview)).

#### Step A2: Store two secrets, a key and a self-signed certificate (values never on the command line)

**Goal:** secrets `demo-api-key` (30-day expiry) and `demo-db-password`, RSA key `demo-key`, and certificate `demo-cert`, created without printing a value.
**Why:** *Implement and manage secrets, keys, and certificates*: the three object types behave differently in pipelines. Variable groups map **secrets only**. A certificate's PFX is reachable as a **secret** with the same name. Keys are used through the vault ([about keys](https://learn.microsoft.com/en-us/azure/key-vault/keys/about-keys), [link variable groups](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/link-variable-groups-to-key-vaults?view=azure-devops), [about certificates](https://learn.microsoft.com/en-us/azure/key-vault/certificates/about-certificates)). Reading the value from a file keeps it out of shell history and process lists ([az keyvault secret](https://learn.microsoft.com/en-us/cli/azure/keyvault/secret?view=azure-cli-latest), [set secret variables](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/set-secret-variables?view=azure-devops)).

Wait 1–2 minutes after Step A1 so your new role can propagate.

**PowerShell**
```powershell
# Random 24-byte value, base64, written to a temp file with no trailing newline (the value is never printed).
$tmp = New-TemporaryFile; [Convert]::ToBase64String([Security.Cryptography.RandomNumberGenerator]::GetBytes(24)) | Set-Content -NoNewline -Path $tmp
# Store it as demo-api-key: content type + 30-day expiry (UTC); -o none keeps the response (which contains the value) off the screen.
az keyvault secret set --vault-name $env:KV --name demo-api-key --file $tmp --content-type "text/plain" --expires (Get-Date).ToUniversalTime().AddDays(30).ToString("yyyy-MM-ddTHH:mm:ssZ") -o none
# Second demo secret (a database password) the same way, then delete the temp file.
[Convert]::ToBase64String([Security.Cryptography.RandomNumberGenerator]::GetBytes(18)) | Set-Content -NoNewline -Path $tmp; az keyvault secret set --vault-name $env:KV --name demo-db-password --file $tmp -o none; Remove-Item $tmp
# RSA 2048 software-protected key (Standard SKU) for sign/verify; you use the key through the vault (sign/verify calls).
az keyvault key create --vault-name $env:KV --name demo-key --kty RSA --size 2048 --ops sign verify --query "{kid:key.kid, kty:key.kty}" -o table
# Save the default self-signed certificate policy (CN=CLIGetDefaultPolicy, 12 months, exportable PKCS#12).
az keyvault certificate get-default-policy | Set-Content -Path "$env:WORK/cert-policy.json"
# Create the self-signed certificate demo-cert from that policy (Key Vault also creates key + secret "demo-cert").
az keyvault certificate create --vault-name $env:KV --name demo-cert --policy "@$env:WORK/cert-policy.json" -o none
# Inventory: names and metadata only, never values (note demo-cert appears as a secret of type application/x-pkcs12).
az keyvault secret list --vault-name $env:KV --query "[].{name:name, contentType:contentType, expires:attributes.expires}" -o table
```

**Ubuntu (bash)**
```bash
# Random 24-byte value, base64, written to a temp file with no trailing newline (the value is never printed).
TMP=$(mktemp) && openssl rand -base64 24 | tr -d '\n' > "$TMP"
# Store it as demo-api-key: content type + 30-day expiry (UTC); -o none keeps the response (which contains the value) off the screen.
az keyvault secret set --vault-name "$KV" --name demo-api-key --file "$TMP" --content-type "text/plain" --expires "$(date -u -d '+30 days' +%Y-%m-%dT%H:%M:%SZ)" -o none
# Second demo secret (a database password) the same way, then delete the temp file.
openssl rand -base64 18 | tr -d '\n' > "$TMP" && az keyvault secret set --vault-name "$KV" --name demo-db-password --file "$TMP" -o none && rm -f "$TMP"
# RSA 2048 software-protected key (Standard SKU) for sign/verify; you use the key through the vault (sign/verify calls).
az keyvault key create --vault-name "$KV" --name demo-key --kty RSA --size 2048 --ops sign verify --query "{kid:key.kid, kty:key.kty}" -o table
# Save the default self-signed certificate policy (CN=CLIGetDefaultPolicy, 12 months, exportable PKCS#12).
az keyvault certificate get-default-policy > "$WORK/cert-policy.json"
# Create the self-signed certificate demo-cert from that policy (Key Vault also creates key + secret "demo-cert").
az keyvault certificate create --vault-name "$KV" --name demo-cert --policy "@$WORK/cert-policy.json" -o none
# Inventory: names and metadata only, never values (note demo-cert appears as a secret of type application/x-pkcs12).
az keyvault secret list --vault-name "$KV" --query "[].{name:name, contentType:contentType, expires:attributes.expires}" -o table
```

**Expected result:** a `demo-key` row with `kty RSA`, then three secrets: `demo-api-key  text/plain  <date in 30 days>`, `demo-cert  application/x-pkcs12  <date in 12 months>`, `demo-db-password`. No secret value was printed anywhere.
**Portal path:** **Key vaults → kv-az401-d13-NNNNN → Objects → Secrets / Keys / Certificates**.
**Common errors:**
- `(Forbidden) Caller is not authorized to perform action … ForbiddenByRbac`: the Step A1 role hasn't propagated yet. Wait a few minutes and retry. Owner alone has no data-plane rights ([Key Vault RBAC guide](https://learn.microsoft.com/en-us/azure/key-vault/general/rbac-guide)).
- `--policy` parse errors: keep the `@` prefix (it means "read from file") and the quotes ([az keyvault certificate](https://learn.microsoft.com/en-us/cli/azure/keyvault/certificate?view=azure-cli-latest)).

#### Step A3: User-assigned identity + WIF service connection + federated credential (Day 12 pattern), then **Key Vault Secrets User** + **Reader** on the vault only

**Goal:** `sc-az401-d13-kv` (workload identity federation, no secret), whose identity can **read secrets** and **see the vault**, and nothing else.
**Why:** *Integrate Azure Key Vault into Azure Pipelines*: for an RBAC vault, grant the service connection **Key Vault Secrets User** (or Officer) ([link variable groups: RBAC](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/link-variable-groups-to-key-vaults?view=azure-devops)). **Reader** at vault scope lets the Library UI list the vault and the Azure CLI task sign in, but gives no secret values ([built-in roles: security](https://learn.microsoft.com/en-us/azure/role-based-access-control/built-in-roles/security), [Key Vault RBAC guide](https://learn.microsoft.com/en-us/azure/key-vault/general/rbac-guide)). The order identity → connection (`creationMode: Manual`) → FIC → roles is from Day 12 ([automate WIF](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/automate-service-connections?view=azure-devops)).

**PowerShell**
```powershell
# IDs the service connection needs: subscription, tenant and Azure DevOps project.
$env:SUB_ID = az account show --query id -o tsv; $env:SUB_NAME = az account show --query name -o tsv; $env:TENANT_ID = az account show --query tenantId -o tsv; $env:PROJ_ID = az devops project show --project $env:PROJ --query id -o tsv
# User-assigned managed identity (no secret to manage); keep client ID and principal (object) ID.
$env:CLIENT_ID = az identity create --name $env:UAMI_ADO --resource-group $env:RG --location $env:LOC --query clientId -o tsv; $env:PRINCIPAL_ID = az identity show --name $env:UAMI_ADO --resource-group $env:RG --query principalId -o tsv
# Service connection body: AzureRM, WorkloadIdentityFederation, creationMode Manual, not shared, one project.
@{ data = @{ subscriptionId = $env:SUB_ID; subscriptionName = $env:SUB_NAME; environment = "AzureCloud"; scopeLevel = "Subscription"; creationMode = "Manual" }; name = $env:SC; type = "AzureRM"; url = "https://management.azure.com/"; authorization = @{ scheme = "WorkloadIdentityFederation"; parameters = @{ tenantid = $env:TENANT_ID; serviceprincipalid = $env:CLIENT_ID } }; isShared = $false; isReady = $true; serviceEndpointProjectReferences = @(@{ projectReference = @{ id = $env:PROJ_ID; name = $env:PROJ }; name = $env:SC; description = "Day 13 Key Vault (WIF, UAMI)" }) } | ConvertTo-Json -Depth 6 | Set-Content -Path "$env:WORK/sc.json"
# Create it; keep the ID, issuer and subject that Azure DevOps generated.
$out = az devops service-endpoint create --service-endpoint-configuration "$env:WORK/sc.json" -o json | ConvertFrom-Json; $env:SC_ID = $out.id; $env:WIF_ISSUER = $out.authorization.parameters.workloadIdentityFederationIssuer; $env:WIF_SUBJECT = $out.authorization.parameters.workloadIdentityFederationSubject; "SC_ID=$env:SC_ID`nISSUER=$env:WIF_ISSUER`nSUBJECT=$env:WIF_SUBJECT"
# Federated credential on the UAMI that trusts exactly this connection (audience = Entra token exchange).
az identity federated-credential create --name "fic-$env:SC" --identity-name $env:UAMI_ADO --resource-group $env:RG --issuer $env:WIF_ISSUER --subject $env:WIF_SUBJECT --audiences api://AzureADTokenExchange --query "{name:name, subject:subject}" -o table
# Data plane: read secret values in THIS vault only.
az role assignment create --role "Key Vault Secrets User" --assignee-object-id $env:PRINCIPAL_ID --assignee-principal-type ServicePrincipal --scope $env:KV_ID --query "{role:roleDefinitionName}" -o tsv
# Control plane: see the vault (Library dropdown, Azure CLI sign-in), no secret values.
az role assignment create --role "Reader" --assignee-object-id $env:PRINCIPAL_ID --assignee-principal-type ServicePrincipal --scope $env:KV_ID --query "{role:roleDefinitionName}" -o tsv
```

**Ubuntu (bash)**
```bash
# IDs the service connection needs: subscription, tenant and Azure DevOps project.
export SUB_ID=$(az account show --query id -o tsv) SUB_NAME=$(az account show --query name -o tsv) TENANT_ID=$(az account show --query tenantId -o tsv) PROJ_ID=$(az devops project show --project "$PROJ" --query id -o tsv)
# User-assigned managed identity (no secret to manage); keep client ID and principal (object) ID.
export CLIENT_ID=$(az identity create --name "$UAMI_ADO" --resource-group "$RG" --location "$LOC" --query clientId -o tsv) && export PRINCIPAL_ID=$(az identity show --name "$UAMI_ADO" --resource-group "$RG" --query principalId -o tsv)
# Service connection body: AzureRM, WorkloadIdentityFederation, creationMode Manual, not shared, one project.
jq -n --arg sub "$SUB_ID" --arg subn "$SUB_NAME" --arg sc "$SC" --arg t "$TENANT_ID" --arg c "$CLIENT_ID" --arg p "$PROJ_ID" --arg pn "$PROJ" '{data:{subscriptionId:$sub, subscriptionName:$subn, environment:"AzureCloud", scopeLevel:"Subscription", creationMode:"Manual"}, name:$sc, type:"AzureRM", url:"https://management.azure.com/", authorization:{scheme:"WorkloadIdentityFederation", parameters:{tenantid:$t, serviceprincipalid:$c}}, isShared:false, isReady:true, serviceEndpointProjectReferences:[{projectReference:{id:$p, name:$pn}, name:$sc, description:"Day 13 Key Vault (WIF, UAMI)"}]}' > "$WORK/sc.json"
# Create it; keep the ID, issuer and subject that Azure DevOps generated.
OUT=$(az devops service-endpoint create --service-endpoint-configuration "$WORK/sc.json" -o json) && export SC_ID=$(jq -r .id <<<"$OUT") WIF_ISSUER=$(jq -r .authorization.parameters.workloadIdentityFederationIssuer <<<"$OUT") WIF_SUBJECT=$(jq -r .authorization.parameters.workloadIdentityFederationSubject <<<"$OUT"); printf 'SC_ID=%s\nISSUER=%s\nSUBJECT=%s\n' "$SC_ID" "$WIF_ISSUER" "$WIF_SUBJECT"
# Federated credential on the UAMI that trusts exactly this connection (audience = Entra token exchange).
az identity federated-credential create --name "fic-$SC" --identity-name "$UAMI_ADO" --resource-group "$RG" --issuer "$WIF_ISSUER" --subject "$WIF_SUBJECT" --audiences api://AzureADTokenExchange --query "{name:name, subject:subject}" -o table
# Data plane: read secret values in THIS vault only.
az role assignment create --role "Key Vault Secrets User" --assignee-object-id "$PRINCIPAL_ID" --assignee-principal-type ServicePrincipal --scope "$KV_ID" --query "{role:roleDefinitionName}" -o tsv
# Control plane: see the vault (Library dropdown, Azure CLI sign-in), no secret values.
az role assignment create --role "Reader" --assignee-object-id "$PRINCIPAL_ID" --assignee-principal-type ServicePrincipal --scope "$KV_ID" --query "{role:roleDefinitionName}" -o tsv
```

**Expected result:** `SC_ID=<guid>`, `ISSUER=https://login.microsoftonline.com/<tenant>/v2.0` (Entra issuer), a generated `SUBJECT`, one FIC row, then `Key Vault Secrets User` and `Reader`.
**Portal path:** **Azure DevOps → Project settings → Service connections → sc-az401-d13-kv** (*Workload identity federation*). **Azure → Key vaults → kv-az401-d13-NNNNN → Access control (IAM) → Role assignments** (both roles at *This resource*).
**Common errors:**
- An issuer starting `https://vstoken.dev.azure.com`: that's the old Azure DevOps issuer. New connections should use Entra, and the old issuer retires 1 Jul 2027 ([connect to Azure](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/connect-to-azure?view=azure-devops)).
- `PrincipalNotFound` on the role assignment: the new identity hasn't replicated yet. Wait 30 s and rerun that line.
- Using **Key Vault Reader** instead of **Secrets User**: it reads metadata only, and pipelines fail with *Forbidden* when fetching values ([Key Vault RBAC guide](https://learn.microsoft.com/en-us/azure/key-vault/general/rbac-guide)).

#### Step A4: Variable group linked to Key Vault (portal), plus a Library variable group with a secret (CLI)

**Goal:** `vg-az401-d13-kv` maps `demo-api-key` and `demo-db-password` from the vault. `vg-az401-d13-app` holds `appEnvironment=lab` and a secret `appSecret`. Neither group is open to all pipelines.
**Why:** *Integrate Azure Key Vault into Azure Pipelines* and *managing sensitive information during deployment*: a linked group maps **names only** and fetches the **latest value** at run time. A Library secret is encrypted and write-only. Both are **protected resources** ([link variable groups](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/link-variable-groups-to-key-vaults?view=azure-devops), [variable groups](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/variable-groups?view=azure-devops)). The CLI can't create or update the Key Vault link, so that part is portal-only. Microsoft documents only the portal steps ([variable groups](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/variable-groups?view=azure-devops)).

**Portal (linked group):**
1. **Azure DevOps → az401-lab → Pipelines → Library → + Variable group**. Name: `vg-az401-d13-kv`, description *Day 13 Key Vault-linked*.
2. Turn on **Link secrets from an Azure key vault as variables**.
3. **Azure subscription:** select `sc-az401-d13-kv`. **Key vault name:** select `kv-az401-d13-NNNNN`. With an RBAC vault, **don't** click any *Authorize* button that offers to create an access policy. Your role assignments already grant access ([link variable groups: RBAC](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/link-variable-groups-to-key-vaults?view=azure-devops)).
4. **+ Add** → tick `demo-api-key` and `demo-db-password` → **OK** → **Save**. Leave **Pipeline permissions** empty (no *Open access*).

**PowerShell**
```powershell
# ID and type of the linked group you just created in the portal (type = AzureKeyVault).
$env:VG_KV_ID = az pipelines variable-group list --group-name $env:VG_KV --query "[0].id" -o tsv; az pipelines variable-group show --group-id $env:VG_KV_ID --query "{type:type, variables:keys(variables)}" -o json
# Plain Library group with one NON-secret variable; --authorize false = no open access for all pipelines.
$env:VG_APP_ID = az pipelines variable-group create --name $env:VG_APP --variables appEnvironment=lab --authorize false --description "Day 13 Library group" --query id -o tsv
# The CLI reads a secret's value from AZURE_DEVOPS_EXT_PIPELINE_VAR_<name>, so the value never appears on the command line.
$env:AZURE_DEVOPS_EXT_PIPELINE_VAR_appSecret = "lab-only-$([guid]::NewGuid().ToString('N').Substring(0,12))"
# Add appSecret as a SECRET variable (lock icon); its value is write-only from now on.
az pipelines variable-group variable create --group-id $env:VG_APP_ID --name appSecret --secret true -o table
# Drop the value from your session.
Remove-Item Env:AZURE_DEVOPS_EXT_PIPELINE_VAR_appSecret
```

**Ubuntu (bash)**
```bash
# ID and type of the linked group you just created in the portal (type = AzureKeyVault).
export VG_KV_ID=$(az pipelines variable-group list --group-name "$VG_KV" --query "[0].id" -o tsv) && az pipelines variable-group show --group-id "$VG_KV_ID" --query "{type:type, variables:keys(variables)}" -o json
# Plain Library group with one NON-secret variable; --authorize false = no open access for all pipelines.
export VG_APP_ID=$(az pipelines variable-group create --name "$VG_APP" --variables appEnvironment=lab --authorize false --description "Day 13 Library group" --query id -o tsv)
# The CLI reads a secret's value from AZURE_DEVOPS_EXT_PIPELINE_VAR_<name>, so the value never appears on the command line.
export AZURE_DEVOPS_EXT_PIPELINE_VAR_appSecret="lab-only-$(openssl rand -hex 6)"
# Add appSecret as a SECRET variable (lock icon); its value is write-only from now on.
az pipelines variable-group variable create --group-id "$VG_APP_ID" --name appSecret --secret true -o table
# Drop the value from your session.
unset AZURE_DEVOPS_EXT_PIPELINE_VAR_appSecret
```

**Expected result:** `"type": "AzureKeyVault"` with variables `demo-api-key`, `demo-db-password`. Then a row for `appSecret` with **IsSecret True** and no value shown. Secret values are never returned ([az pipelines variable-group variable](https://learn.microsoft.com/en-us/cli/azure/pipelines/variable-group/variable?view=azure-devops-cli), [variable groups](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/variable-groups?view=azure-devops)).
**Portal path:** **Pipelines → Library → Variable groups** (two groups). **vg-az401-d13-kv** shows the linked vault and two secrets with the *Key vault* icon.
**Common errors:**
- The vault isn't in the dropdown: the identity lacks **Reader** on the vault (Step A3) or the role hasn't propagated. Click refresh after a minute.
- The page asks you to authorize the connection by creating an **access policy** (Get/List) on an RBAC vault: don't. Grant **Key Vault Secrets User** (Step A3) instead ([link variable groups](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/link-variable-groups-to-key-vaults?view=azure-devops)).
- Vault with a **private endpoint** + RBAC: not supported for linking ([link variable groups](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/link-variable-groups-to-key-vaults?view=azure-devops)).

#### Step A5: Secure file: export the certificate's PFX, upload it to the Library, delete the local copy

**Goal:** secure file `az401-d13-demo.pfx` (the certificate with its private key) in **Pipelines → Library → Secure files**, authorized for no pipeline yet, and no PFX left on your disk.
**Why:** *Azure Pipelines secure files*: signing certificates, keystores, provisioning profiles and SSH keys belong in secure files (≤ 10 MB, encrypted at rest, protected resource, usable only from a pipeline task). They can't be edited, so you replace them by deleting and re-uploading ([secure files](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/secure-files?view=azure-devops)). Downloading the certificate **as a secret** gives the private key ([export certificates](https://learn.microsoft.com/en-us/azure/key-vault/certificates/how-to-export-certificate)).

**PowerShell**
```powershell
# Download demo-cert's secret portion; --encoding base64 decodes it to the binary PFX (private key included, no password).
az keyvault secret download --vault-name $env:KV --name demo-cert --encoding base64 --file "$env:WORK/$env:SECURE_FILE"
# Confirm the file exists and its size (well under the 10 MB limit).
Get-Item "$env:WORK/$env:SECURE_FILE" | Select-Object Name, Length
```

**Ubuntu (bash)**
```bash
# Download demo-cert's secret portion; --encoding base64 decodes it to the binary PFX (private key included, no password).
az keyvault secret download --vault-name "$KV" --name demo-cert --encoding base64 --file "$WORK/$SECURE_FILE"
# Confirm the file exists and its size (well under the 10 MB limit).
ls -l "$WORK/$SECURE_FILE"
```

**Portal:** **Pipelines → Library → Secure files → + Secure file** → browse to `~/az401-day13/az401-d13-demo.pfx` → **OK**. Then open the file → **Pipeline permissions**: leave it empty for now (you authorize the pipeline in Step A7). **Security** shows the item's roles (Reader / User / Administrator) ([secure files](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/secure-files?view=azure-devops)).

**PowerShell**
```powershell
# Delete the local PFX: from now on the private key exists only in Key Vault and the encrypted secure file.
Remove-Item "$env:WORK/$env:SECURE_FILE"
```

**Ubuntu (bash)**
```bash
# Delete the local PFX: from now on the private key exists only in Key Vault and the encrypted secure file.
rm -f "$WORK/$SECURE_FILE"
```

**Expected result:** a file of about 2.5–3 KB, then `az401-d13-demo.pfx` listed under **Secure files**, and no local copy.
**Common errors:** the `Get-Item`/`ls` size is **0** or the upload looks like text: you omitted `--encoding base64`, so the file holds base64 text, not a PFX. Download it again. An `Invalid Resource` error appears only on Azure DevOps Server with IIS Basic Authentication ([secure files](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/secure-files?view=azure-devops)).

#### Step A6: The pipeline YAML on branch `day13-secrets`

**Goal:** `day13/azure-pipelines.yml` with five jobs: KV-linked + Library groups, `AzureKeyVault@2` (secret + certificate) with a least-privilege test, a masking demo, a secret output variable consumed by another job, and `DownloadSecureFile@1`.
**Why:** *Design Azure Pipelines to prevent leakage of sensitive information*: explicit `env:` mapping, a narrow `SecretsFilter`, `-o none`, `task.setsecret` for derived values, and protected resources. Each line maps to a documented rule ([set secret variables](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/set-secret-variables?view=azure-devops), [logging commands](https://learn.microsoft.com/en-us/azure/devops/pipelines/scripts/logging-commands?view=azure-devops), [AzureKeyVault@2](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/azure-key-vault-v2?view=azure-pipelines), [DownloadSecureFile@1](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/download-secure-file-v1?view=azure-pipelines)).

**PowerShell**
```powershell
# Clone the Day 1 repo into the work folder and create the lab branch.
Set-Location $env:WORK; git clone "https://dev.azure.com/$env:ORG/$env:PROJ/_git/az401-lab" ado; Set-Location ado; git switch -c $env:BRANCH
# Create the folder and open the pipeline file in VS Code; paste the YAML below and save.
New-Item -ItemType Directory -Force -Path day13 | Out-Null; code day13/azure-pipelines.yml
```

**Ubuntu (bash)**
```bash
# Clone the Day 1 repo into the work folder and create the lab branch.
cd "$WORK" && git clone "https://dev.azure.com/$ORG/$PROJ/_git/az401-lab" ado && cd ado && git switch -c "$BRANCH"
# Create the folder and open the pipeline file in VS Code; paste the YAML below and save.
mkdir -p day13 && code day13/azure-pipelines.yml
```

```yaml
# Day 13: sensitive information in Azure Pipelines. Throwaway lab values only.
# Manual runs only: no CI or PR trigger.
trigger: none
pr: none

parameters:
# Your vault name from Step A1 (random suffix), entered at queue time.
- name: keyVaultName
  displayName: Key Vault name
  type: string
# WIF service connection; a template expression is resolved at compile time, so authorization works.
- name: serviceConnection
  displayName: Service connection (workload identity federation)
  type: string
  default: sc-az401-d13-kv

# Microsoft-hosted Ubuntu agent (free tier job).
pool:
  vmImage: ubuntu-latest

jobs:
# Job 1: secrets from the Key Vault-linked group and from a Library group.
- job: variable_groups
  displayName: 'Variable groups: Key Vault-linked + Library secret'
  variables:
  # Values are fetched from Key Vault at run time (latest version).
  - group: vg-az401-d13-kv
  # appEnvironment (plain) + appSecret (secret).
  - group: vg-az401-d13-app
  steps:
  # No source needed.
  - checkout: none
  # Non-secrets are auto-mapped to env vars; secrets must be mapped explicitly with env:.
  - bash: |
      set -euo pipefail
      echo "Plain variable auto-mapped as APPENVIRONMENT: $APPENVIRONMENT"
      echo "Env vars containing 'demo' before mapping: $(env | grep -ci 'demo' || true)"
      echo "API_KEY length: ${#API_KEY}  |  value in log: $API_KEY"
      echo "DB_PASSWORD length: ${#DB_PASSWORD}  |  APP_SECRET length: ${#APP_SECRET}"
    displayName: 'Map secrets with env: (values show as ***)'
    env:
      API_KEY: $(demo-api-key)
      DB_PASSWORD: $(demo-db-password)
      APP_SECRET: $(appSecret)

# Job 2: the Key Vault task, a certificate, and a least-privilege check.
- job: key_vault_task
  displayName: 'AzureKeyVault@2 + certificate + read-only identity'
  steps:
  - checkout: none
  # Fetch ONLY the secrets this job needs (not '*'); each becomes a secret variable named after the secret.
  - task: AzureKeyVault@2
    displayName: 'Fetch demo-api-key and demo-cert'
    inputs:
      azureSubscription: ${{ parameters.serviceConnection }}
      KeyVaultName: ${{ parameters.keyVaultName }}
      SecretsFilter: 'demo-api-key,demo-cert'
      RunAsPreJob: false
  # A certificate arrives as a base64 PFX string: import it in memory and print public facts only.
  - pwsh: |
      $bytes = [Convert]::FromBase64String($env:CERT_B64)
      $certs = [System.Security.Cryptography.X509Certificates.X509Certificate2Collection]::new()
      $certs.Import($bytes, $null, [System.Security.Cryptography.X509Certificates.X509KeyStorageFlags]::DefaultKeySet)
      $certs | Select-Object Subject, Thumbprint, NotAfter, HasPrivateKey | Format-List
      Write-Host "demo-api-key length: $($env:API_KEY.Length)"
    displayName: 'Use the certificate (public facts only)'
    env:
      CERT_B64: $(demo-cert)
      API_KEY: $(demo-api-key)
  # Same identity via the Azure CLI: reading works (output discarded with -o none), writing is denied.
  - task: AzureCLI@2
    displayName: 'Key Vault Secrets User: read yes, write no'
    inputs:
      azureSubscription: ${{ parameters.serviceConnection }}
      scriptType: bash
      scriptLocation: inlineScript
      inlineScript: |
        set -uo pipefail
        az keyvault secret show --vault-name "${{ parameters.keyVaultName }}" --name demo-db-password -o none && echo "Read demo-db-password: OK (value discarded with -o none)"
        echo "Secret names in the vault:"; az keyvault secret list --vault-name "${{ parameters.keyVaultName }}" --query "[].name" -o tsv
        if az keyvault secret set --vault-name "${{ parameters.keyVaultName }}" --name pipeline-write-test --value lab -o none 2>/dev/null; then
          echo "##vso[task.logissue type=warning]Unexpected: the write succeeded, so the role is too broad"
        else
          echo "Write denied as expected: Key Vault Secrets User is read-only"
        fi

# Job 3: what masking covers and what it doesn't (throwaway values only).
- job: masking
  displayName: 'Log masking demo'
  steps:
  - checkout: none
  # Logging command with issecret=true: the least secure way to create a secret, so debug/demo only.
  - bash: echo "##vso[task.setvariable variable=probe;issecret=true]abc123-demo-probe"
    displayName: 'Register a throwaway secret (issecret=true)'
  # Exact value and macro = masked; substring and derived value = visible until registered.
  - bash: |
      echo "1) exact value:   $PROBE"
      echo "2) macro syntax:  $(probe)"
      echo "3) substring:     ${PROBE:0:6}"
      REVERSED=$(echo "$PROBE" | rev)
      echo "4) derived value: $REVERSED"
      echo "##vso[task.setsecret]$REVERSED"
    displayName: 'Exact = masked; substring/derived = visible'
    env:
      PROBE: $(probe)
  # After task.setsecret, the derived value is masked from that point on.
  - bash: echo "5) derived after setsecret: $(echo "$PROBE" | rev)"
    displayName: 'Derived value after task.setsecret'
    env:
      PROBE: $(probe)
  # Secret OUTPUT variable for a later job (isOutput + issecret); the step needs a name.
  - bash: echo "##vso[task.setvariable variable=handoff;isoutput=true;issecret=true]handoff-demo-value"
    name: setOut
    displayName: 'Set a secret output variable'

# Job 4: read the secret output variable in another job.
- job: consume_output
  displayName: 'Consume the secret output variable'
  dependsOn: masking
  variables:
    # Cross-job syntax: dependencies.<job>.outputs['<step>.<variable>'].
    handoff: $[ dependencies.masking.outputs['setOut.handoff'] ]
  steps:
  - checkout: none
  - bash: echo "handoff length: ${#HANDOFF}  |  value in log: $HANDOFF"
    displayName: 'Use it (still mapped via env:)'
    env:
      HANDOFF: $(handoff)

# Job 5: a secure file (the PFX uploaded in Step A5).
- job: secure_file
  displayName: 'Secure file: DownloadSecureFile@1'
  steps:
  - checkout: none
  # Downloads to $(Agent.TempDirectory); runs at the start of the stage; deleted when the job ends.
  - task: DownloadSecureFile@1
    name: demoPfx
    displayName: 'Download az401-d13-demo.pfx'
    inputs:
      secureFile: 'az401-d13-demo.pfx'
  # Use the file through the task's output variable; print public facts only.
  - pwsh: |
      Get-Item $env:PFX_PATH | Select-Object Name, Length, DirectoryName | Format-List
      $certs = [System.Security.Cryptography.X509Certificates.X509Certificate2Collection]::new()
      $certs.Import($env:PFX_PATH, $null, [System.Security.Cryptography.X509Certificates.X509KeyStorageFlags]::DefaultKeySet)
      $certs | Select-Object Subject, Thumbprint, HasPrivateKey | Format-List
    displayName: 'Use the secure file'
    env:
      PFX_PATH: $(demoPfx.secureFilePath)
```

**PowerShell**
```powershell
# Commit the pipeline and push the new branch to Azure Repos (nothing runs: trigger none).
git add day13; git commit -m "Day 13: Key Vault, variable groups, secure file, masking demo"; git push -u origin $env:BRANCH
```

**Ubuntu (bash)**
```bash
# Commit the pipeline and push the new branch to Azure Repos (nothing runs: trigger none).
git add day13 && git commit -m "Day 13: Key Vault, variable groups, secure file, masking demo" && git push -u origin "$BRANCH"
```

**Expected result:** branch `day13-secrets` in **Repos → Branches**, and no run starts.
**Common errors:** a Day 4 branch policy rejects the push: you're on `main`. Run `git switch -c day13-secrets` first (*works in both*).

#### Step A7: Create the pipeline, authorize it on each protected resource (no open access), and run it

**Goal:** pipeline `az401-day13-secrets` authorized on the service connection and both variable groups (REST) and on the secure file (portal), with one green run.
**Why:** *Prevent leakage*: if a YAML pipeline could use a variable group just by naming it, anyone who can push YAML could read its secrets. So you authorize each pipeline on each protected resource ([variable groups](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/variable-groups?view=azure-devops), [resource security](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/resources?view=azure-devops), [Pipeline Permissions – Update](https://learn.microsoft.com/en-us/rest/api/azure/devops/approvalsandchecks/pipeline-permissions/update-pipeline-permisions-for-resource?view=azure-devops-rest-7.1)).

**PowerShell**
```powershell
# Create the pipeline from the YAML on the lab branch without running it.
$env:PIPE_ID = az pipelines create --name $env:PIPE --repository az401-lab --repository-type tfsgit --branch $env:BRANCH --yml-path day13/azure-pipelines.yml --skip-first-run true --query id -o tsv
# Short-lived Entra token for Azure DevOps (499b84ac-... is the Azure DevOps resource ID): no PAT.
$adoTok = az account get-access-token --resource 499b84ac-1321-427f-aa17-267ca6975798 --query accessToken -o tsv; $h = @{ Authorization = "Bearer $adoTok" }
# Body: authorize just this pipeline.
$body = @{ pipelines = @(@{ id = [int]$env:PIPE_ID; authorized = $true }) } | ConvertTo-Json -Depth 3
# PATCH pipeline permissions on the service connection (endpoint) and both variable groups (variablegroup).
foreach ($r in @("endpoint/$env:SC_ID", "variablegroup/$env:VG_KV_ID", "variablegroup/$env:VG_APP_ID")) { Invoke-RestMethod -Method Patch -Uri "https://dev.azure.com/$env:ORG/$env:PROJ/_apis/pipelines/pipelinepermissions/$($r)?api-version=7.1-preview.1" -Headers $h -ContentType "application/json" -Body $body | Select-Object @{n="resource";e={"$($_.resource.type)/$($_.resource.id)"}}, @{n="authorized";e={$_.pipelines.authorized}} }
```

**Ubuntu (bash)**
```bash
# Create the pipeline from the YAML on the lab branch without running it.
export PIPE_ID=$(az pipelines create --name "$PIPE" --repository az401-lab --repository-type tfsgit --branch "$BRANCH" --yml-path day13/azure-pipelines.yml --skip-first-run true --query id -o tsv)
# Short-lived Entra token for Azure DevOps (499b84ac-... is the Azure DevOps resource ID): no PAT.
ADO_TOK=$(az account get-access-token --resource 499b84ac-1321-427f-aa17-267ca6975798 --query accessToken -o tsv)
# PATCH pipeline permissions on the service connection (endpoint) and both variable groups (variablegroup): this pipeline only.
for r in "endpoint/$SC_ID" "variablegroup/$VG_KV_ID" "variablegroup/$VG_APP_ID"; do curl -s -X PATCH -H "Authorization: Bearer $ADO_TOK" -H "Content-Type: application/json" -d "{\"pipelines\":[{\"id\":$PIPE_ID,\"authorized\":true}]}" "https://dev.azure.com/$ORG/$PROJ/_apis/pipelines/pipelinepermissions/$r?api-version=7.1-preview.1" | jq -c '{resource: (.resource.type + "/" + .resource.id), authorized: [.pipelines[].authorized]}'; done
```

**Portal (secure file):** **Pipelines → Library → Secure files → az401-d13-demo.pfx → Pipeline permissions → +** → select `az401-day13-secrets` ([secure files](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/secure-files?view=azure-devops)).

**PowerShell**
```powershell
# Queue a run with your vault name and connection as runtime parameters.
$env:RUN_ID = az pipelines run --id $env:PIPE_ID --branch $env:BRANCH --parameters "keyVaultName=$env:KV" "serviceConnection=$env:SC" --query id -o tsv
# Open the run in the browser.
az pipelines runs show --id $env:RUN_ID --open -o none
```

**Ubuntu (bash)**
```bash
# Queue a run with your vault name and connection as runtime parameters.
export RUN_ID=$(az pipelines run --id "$PIPE_ID" --branch "$BRANCH" --parameters "keyVaultName=$KV" "serviceConnection=$SC" --query id -o tsv)
# Open the run in the browser.
az pipelines runs show --id "$RUN_ID" --open -o none
```

**Expected result (all five jobs green, no "needs permission" prompt):**
- **variable_groups:** `Plain variable auto-mapped as APPENVIRONMENT: lab`, `Env vars containing 'demo' before mapping: 0`, `API_KEY length: 32 | value in log: ***`, `DB_PASSWORD length: 24 | APP_SECRET length: 21`.
- **key_vault_task:** the task log lists the two downloaded secrets. Then `Subject: CN=CLIGetDefaultPolicy`, a thumbprint, `HasPrivateKey: True`, `demo-api-key length: 32`; `Read demo-db-password: OK`; the three secret names; **`Write denied as expected: Key Vault Secrets User is read-only`**.
- **masking:** `1) exact value: ***`, `2) macro syntax: ***`, **`3) substring: abc123`** (visible: substrings are never masked), **`4) derived value: eborp-omed-321cba`** (visible), then **`5) derived after setsecret: ***`**.
- **consume_output:** `handoff length: 18 | value in log: ***`.
- **secure_file:** `Name: az401-d13-demo.pfx` in a `_temp` directory, the **same thumbprint** as job 2, `HasPrivateKey: True`.
**Portal path:** **Pipelines → az401-day13-secrets → the run**. **Library → vg-az401-d13-kv → Pipeline permissions** lists only this pipeline. **Project settings → Service connections → sc-az401-d13-kv → Usage history**.
**Common errors:**
- *"This pipeline needs permission to access a resource"*: a PATCH used the wrong ID, or you skipped the secure-file permission. Select **View → Permit** once ([variable groups](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/variable-groups?view=azure-devops)).
- `AzureKeyVault@2` fails with a **Forbidden** error: Secrets User isn't assigned at the vault, or it hasn't propagated yet (the task docs describe this error for missing permissions). `SecretsFilter: '*'` also needs list permission, which Secrets User includes (`secrets/readMetadata/action`) ([built-in roles: security](https://learn.microsoft.com/en-us/azure/role-based-access-control/built-in-roles/security)) ([AzureKeyVault@2](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/azure-key-vault-v2?view=azure-pipelines)).
- `AADSTS700213`: the FIC issuer/subject don't match Step A3's output ([troubleshoot WIF](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/troubleshoot-workload-identity?view=azure-devops)).
- `AzureCLI@2` *"No subscriptions found"*: the vault-scoped **Reader** assignment hasn't propagated yet. Rerun the failed job.
- `X509Certificate2Collection.Import` *"The certificate data cannot be read"*: the secure file is base64 text (see Step A5).

#### Verify Lab A

**PowerShell**
```powershell
# Last run of the pipeline: completed + succeeded.
az pipelines runs show --id $env:RUN_ID --query "{status:status, result:result}" -o table
# The pipeline identity's roles: exactly Key Vault Secrets User + Reader, both at the vault.
az role assignment list --assignee $env:PRINCIPAL_ID --all --query "[].{role:roleDefinitionName, scope:scope}" -o table
# Both lab variable groups and their types (AzureKeyVault vs Vsts).
az pipelines variable-group list --query "[?starts_with(name,'vg-az401-d13')].{id:id, name:name, type:type}" -o table
```

**Ubuntu (bash)**
```bash
# Last run of the pipeline: completed + succeeded.
az pipelines runs show --id "$RUN_ID" --query "{status:status, result:result}" -o table
# The pipeline identity's roles: exactly Key Vault Secrets User + Reader, both at the vault.
az role assignment list --assignee "$PRINCIPAL_ID" --all --query "[].{role:roleDefinitionName, scope:scope}" -o table
# Both lab variable groups and their types (AzureKeyVault vs Vsts).
az pipelines variable-group list --query "[?starts_with(name,'vg-az401-d13')].{id:id, name:name, type:type}" -o table
```

**Expected result:** `completed  succeeded`; two roles scoped to `…/vaults/kv-az401-d13-NNNNN`; `vg-az401-d13-kv AzureKeyVault` and `vg-az401-d13-app Vsts`.

**Rotation test (optional, 2 min):** set a new value for `demo-api-key` exactly as in Step A2, rerun the pipeline, and watch `API_KEY length` change with **no YAML or variable-group edit**. The linked group always reads the latest version ([link variable groups](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/link-variable-groups-to-key-vaults?view=azure-devops)).

#### Cleanup Lab A: Azure DevOps objects (you run it; nothing was deleted for you)

Run this after Lab B if you're doing both. The **vault and resource group** are removed in [Cleanup Azure (both labs)](#cleanup-azure-both-labs-key-vault-soft-delete-and-purge) at the end of Lab B, because Lab B uses the same vault.

**PowerShell**
```powershell
# Delete the pipeline (its runs go with it).
az pipelines delete --id $env:PIPE_ID --yes
# Delete both variable groups (the linked group's secrets stay in Key Vault; only the mapping goes).
az pipelines variable-group delete --group-id $env:VG_KV_ID --yes; az pipelines variable-group delete --group-id $env:VG_APP_ID --yes
# Delete the service connection (the UAMI and its FIC are removed with the resource group later).
az devops service-endpoint delete --id $env:SC_ID --yes
# Delete the lab branch in Azure Repos.
Set-Location "$env:WORK/ado"; git switch main; git push origin --delete $env:BRANCH
```

**Ubuntu (bash)**
```bash
# Delete the pipeline (its runs go with it).
az pipelines delete --id "$PIPE_ID" --yes
# Delete both variable groups (the linked group's secrets stay in Key Vault; only the mapping goes).
az pipelines variable-group delete --group-id "$VG_KV_ID" --yes && az pipelines variable-group delete --group-id "$VG_APP_ID" --yes
# Delete the service connection (the UAMI and its FIC are removed with the resource group later).
az devops service-endpoint delete --id "$SC_ID" --yes
# Delete the lab branch in Azure Repos.
cd "$WORK/ado" && git switch main && git push origin --delete "$BRANCH"
```

**Portal (no CLI for secure files):** **Pipelines → Library → Secure files → az401-d13-demo.pfx → Delete** ([secure files](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/secure-files?view=azure-devops)).
**Common errors:** `az pipelines variable-group delete` fails with *in use*: delete the pipeline first.

#### Low-cost notes (Lab A)
- **Key Vault Standard** has no monthly vault fee: about ₹2.79 per 10,000 operations. Today's lab uses fewer than 200 ([Key Vault pricing](https://azure.microsoft.com/en-us/pricing/details/key-vault/)). **Premium** (HSM-backed keys) isn't needed for secrets and costs more per key.
- The self-signed certificate has no CA cost. Certificate **renewal requests** are billed separately, but a 12-month self-signed certificate never renews today ([Key Vault pricing](https://azure.microsoft.com/en-us/pricing/details/key-vault/)).
- Five short jobs on the free Microsoft-hosted job ([parallel jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/licensing/concurrent-jobs?view=azure-devops)). Variable groups, secure files and service connections are free.

---
### Lab B: GitHub: environment-protected secrets, repo vs environment precedence, Key Vault via OIDC and `::add-mask::` (45 min, ₹0 extra)

#### Lab B prerequisites

**Accounts and plans**

| Item | Needed for |
|---|---|
| Azure subscription (MCT) and the **Lab A vault** with `demo-api-key` (Steps A1–A2) | The secret the workflow reads |
| GitHub account `vijayraavi` (Copilot Pro; GitHub Free plan features are enough; no GitHub Enterprise needed) | Environments, secrets, variables |
| **Public** repo `vijayraavi/az401-lab-app` (Day 1; immutable OIDC subject, Days 10/12). Reference only: you push a lab branch to it yourself | Required reviewers and environment secrets on the Free plan need a public repo ([manage environments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)) |

**Tools and minimum versions:** PowerShell 7.4 (Windows), Azure CLI 2.90+ (2.94.0 current), GitHub CLI **2.90+** (2.106.1 current, 4 Dec 2026 UTC), Git 2.40+, VS Code, and jq 1.6+ for bash ([gh secret set](https://cli.github.com/manual/gh_secret_set), [GitHub CLI releases](https://github.com/cli/cli/releases)).

**Required roles and permissions**

| Where | Role / permission | Why |
|---|---|---|
| Azure | **Owner** (or User Access Administrator / Role Based Access Control Administrator) on the lab group | UAMI, FIC, role assignment on the vault ([UAMI trust](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation-create-trust-user-assigned-managed-identity)) |
| GitHub repo | **Owner** of the personal repo (only the owner can configure environments) | Environments, secrets, variables ([manage environments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)) |
| GitHub environment | You as the **required reviewer** (read access is enough to approve) | Approve the deployment ([REST: workflow runs](https://docs.github.com/en/rest/actions/workflow-runs)) |

**Sign-in and defaults**
- `az login` (MCT subscription).
- `gh auth login --scopes repo,workflow` (or `gh auth refresh -s workflow`). `workflow` lets you push workflow files, and `repo` covers secrets, environments and approvals ([REST: Actions secrets](https://docs.github.com/en/rest/actions/secrets), [REST: workflow runs](https://docs.github.com/en/rest/actions/workflow-runs)).
- Same shell as Lab A, or reload the vault name with the first line below.

**Environment variables (Lab B)**

| PowerShell / bash | Value |
|---|---|
| `$env:GH_REPO` / `GH_REPO` | `vijayraavi/az401-lab-app` |
| `$env:WORK`, `$env:LOC`, `$env:RG` / `WORK`, `LOC`, `RG` | `~/az401-day13`, `centralindia`, `rg-az401-day13` |
| `$env:KV` / `KV` | from `kv-name.txt` (Lab A) |
| `$env:UAMI_GH` / `UAMI_GH` | `id-az401-d13-gh` |
| `$env:GH_ENV`, `$env:BRANCH` / `GH_ENV`, `BRANCH` | `day13-secrets`, `day13-secrets` |
| Set by the steps | `GH_CLIENT_ID`, `GH_PRINCIPAL_ID`, `KV_ID`, `TENANT_ID`, `PREFIX`, `GH_USER_ID`, `RUN_ID` |

**Earlier labs this depends on:** Lab A Steps A1–A2 (vault + secret); Day 12 Lab B steps B1–B2 (the same UAMI + environment-scoped FIC pattern, repeated in Step B1). **Reuse option:** if `id-az401-d12-gh` from Day 12 still exists, you can skip `az identity create` and point `UAMI_GH` and the `--resource-group` of the FIC command at it. Its existing FIC is for `day12-azure`, so you still add one for `day13-secrets` (max 20 FICs per identity) ([Day 12](../day-12/lesson.md), [UAMI trust](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation-create-trust-user-assigned-managed-identity)). Day 4: if a ruleset targets **all** branches, add a bypass or the `day13-secrets` push is rejected.

**Verify prerequisites**

**PowerShell**
```powershell
# Lab B variables; the vault name comes from Lab A's file.
$env:GH_REPO = "vijayraavi/az401-lab-app"; $env:WORK = "$HOME/az401-day13"; $env:LOC = "centralindia"; $env:RG = "rg-az401-day13"; $env:UAMI_GH = "id-az401-d13-gh"; $env:GH_ENV = "day13-secrets"; $env:BRANCH = "day13-secrets"; $env:KV = Get-Content "$env:WORK/kv-name.txt"
# Tool versions: expect azure-cli 2.90+, gh 2.90+.
az version --query '{cli:"azure-cli"}' -o json; gh --version; git --version
# GitHub sign-in: look for the repo and workflow scopes.
gh auth status
# Repo must be PUBLIC; print the immutable OIDC subject prefix.
gh repo view $env:GH_REPO --json visibility --jq .visibility; gh api "repos/$env:GH_REPO/actions/oidc/customization/sub"
# The vault exists, uses RBAC, and holds demo-api-key (metadata only).
az keyvault show --name $env:KV --query "{name:name, rbac:properties.enableRbacAuthorization}" -o table; az keyvault secret show --vault-name $env:KV --name demo-api-key --query "{name:name, enabled:attributes.enabled}" -o table
```

**Ubuntu (bash)**
```bash
# Lab B variables; the vault name comes from Lab A's file.
export GH_REPO=vijayraavi/az401-lab-app WORK="$HOME/az401-day13" LOC=centralindia RG=rg-az401-day13 UAMI_GH=id-az401-d13-gh GH_ENV=day13-secrets BRANCH=day13-secrets KV=$(cat "$HOME/az401-day13/kv-name.txt")
# Tool versions: expect azure-cli 2.90+, gh 2.90+, jq 1.6+.
az version --query '{cli:"azure-cli"}' -o json; gh --version; git --version; jq --version
# GitHub sign-in: look for the repo and workflow scopes.
gh auth status
# Repo must be PUBLIC; print the immutable OIDC subject prefix.
gh repo view "$GH_REPO" --json visibility --jq .visibility; gh api "repos/$GH_REPO/actions/oidc/customization/sub"
# The vault exists, uses RBAC, and holds demo-api-key (metadata only).
az keyvault show --name "$KV" --query "{name:name, rbac:properties.enableRbacAuthorization}" -o table; az keyvault secret show --vault-name "$KV" --name demo-api-key --query "{name:name, enabled:attributes.enabled}" -o table
```

**Expected result:** `PUBLIC`; `{"use_default":true,"use_immutable_subject":true,"sub_claim_prefix":"repo:vijayraavi@11045643/az401-lab-app@1473385359"}` (as read on Day 12) ([REST: OIDC](https://docs.github.com/en/rest/actions/oidc)); your vault with `rbac True`; `demo-api-key  True`. The `--query` keeps the secret value off the screen.
**Common errors:** `gh auth status` lacks `workflow`: `gh auth refresh -s workflow` (*works in both*). `Get-Content`/`cat` can't find `kv-name.txt`: run Lab A Step A1 first, or recover the name with `az keyvault list -g rg-az401-day13 --query "[0].name" -o tsv` (*works in both*).

---

#### Step B1: User-assigned identity with an environment-scoped federated credential and **Key Vault Secrets User** only

**Goal:** `id-az401-d13-gh` trusts only jobs that use environment `day13-secrets` in this repo, and can only **read secrets in this one vault**. It has no subscription or resource-group role at all.
**Why:** *Integrate Azure Key Vault into GitHub Actions*: OIDC + a Key Vault role replaces any stored Azure secret ([Key Vault in GitHub Actions](https://learn.microsoft.com/en-us/azure/developer/github/github-actions-key-vault), [OIDC with Azure](https://learn.microsoft.com/en-us/azure/developer/github/connect-from-azure-openid-connect)). With no subscription role, `azure/login` needs `allow-no-subscriptions: true` ([azure/login](https://github.com/Azure/login)). The **environment** in the subject means only jobs that pass its protection rules can get a token ([GitHub OIDC reference](https://docs.github.com/en/actions/reference/security/oidc)).

**PowerShell**
```powershell
# User-assigned managed identity in the lab group; keep client ID and principal (object) ID.
$env:GH_CLIENT_ID = az identity create --name $env:UAMI_GH --resource-group $env:RG --location $env:LOC --query clientId -o tsv; $env:GH_PRINCIPAL_ID = az identity show --name $env:UAMI_GH --resource-group $env:RG --query principalId -o tsv
# Immutable subject prefix + environment suffix = the exact OIDC subject GitHub will send.
$env:PREFIX = gh api "repos/$env:GH_REPO/actions/oidc/customization/sub" --jq .sub_claim_prefix; $subject = "$($env:PREFIX):environment:$($env:GH_ENV)"; $subject
# Federated credential: GitHub issuer, that subject, Entra token-exchange audience.
az identity federated-credential create --name fic-gh-day13-secrets --identity-name $env:UAMI_GH --resource-group $env:RG --issuer https://token.actions.githubusercontent.com --subject $subject --audiences api://AzureADTokenExchange --query "{name:name, subject:subject}" -o table
# The ONLY role: read secrets in the Lab A vault (no Reader, no subscription access).
$env:KV_ID = az keyvault show --name $env:KV --query id -o tsv; az role assignment create --role "Key Vault Secrets User" --assignee-object-id $env:GH_PRINCIPAL_ID --assignee-principal-type ServicePrincipal --scope $env:KV_ID --query "{role:roleDefinitionName, scope:scope}" -o table
# Tenant ID for the workflow variable.
$env:TENANT_ID = az account show --query tenantId -o tsv
```

**Ubuntu (bash)**
```bash
# User-assigned managed identity in the lab group; keep client ID and principal (object) ID.
export GH_CLIENT_ID=$(az identity create --name "$UAMI_GH" --resource-group "$RG" --location "$LOC" --query clientId -o tsv) && export GH_PRINCIPAL_ID=$(az identity show --name "$UAMI_GH" --resource-group "$RG" --query principalId -o tsv)
# Immutable subject prefix + environment suffix = the exact OIDC subject GitHub will send.
export PREFIX=$(gh api "repos/$GH_REPO/actions/oidc/customization/sub" --jq .sub_claim_prefix); SUBJECT="$PREFIX:environment:$GH_ENV"; echo "$SUBJECT"
# Federated credential: GitHub issuer, that subject, Entra token-exchange audience.
az identity federated-credential create --name fic-gh-day13-secrets --identity-name "$UAMI_GH" --resource-group "$RG" --issuer https://token.actions.githubusercontent.com --subject "$SUBJECT" --audiences api://AzureADTokenExchange --query "{name:name, subject:subject}" -o table
# The ONLY role: read secrets in the Lab A vault (no Reader, no subscription access).
export KV_ID=$(az keyvault show --name "$KV" --query id -o tsv) && az role assignment create --role "Key Vault Secrets User" --assignee-object-id "$GH_PRINCIPAL_ID" --assignee-principal-type ServicePrincipal --scope "$KV_ID" --query "{role:roleDefinitionName, scope:scope}" -o table
# Tenant ID for the workflow variable.
export TENANT_ID=$(az account show --query tenantId -o tsv)
```

**Expected result:** the subject `repo:vijayraavi@11045643/az401-lab-app@1473385359:environment:day13-secrets`, one FIC row, and `Key Vault Secrets User  …/vaults/kv-az401-d13-NNNNN`.
**Portal path:** **Managed Identities → id-az401-d13-gh → Settings → Federated credentials** (scenario *GitHub Actions*, entity *Environment*). **Key vaults → kv-az401-d13-NNNNN → Access control (IAM)**.
**Common errors:** a subject in the **old** format (`repo:vijayraavi/az401-lab-app:…`) never matches for this repo and fails with `AADSTS700213` ([GitHub OIDC reference](https://docs.github.com/en/actions/reference/security/oidc)). `PrincipalNotFound`: wait 30 s and rerun the role line.

#### Step B2: Environment `day13-secrets` with you as required reviewer and a branch rule

**Goal:** a protected environment: only branch `day13-secrets` may deploy, and every job that uses it waits for **your approval** before it can read the environment's secrets or get an OIDC token.
**Why:** *Design and implement a strategy for managing sensitive information during deployment, including GitHub secrets*: "A workflow job cannot access environment secrets until approval is granted by required approvers" ([secrets concepts](https://docs.github.com/en/actions/concepts/security/secrets), [manage environments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments), [REST: environments](https://docs.github.com/en/rest/deployments/environments)).

**PowerShell**
```powershell
# Your numeric GitHub user ID (reviewers are set by ID).
$env:GH_USER_ID = gh api user --jq .id
# Create/update the environment: you as required reviewer, self-review allowed (solo lab), custom branch rules on.
@{ reviewers = @(@{ type = "User"; id = [long]$env:GH_USER_ID }); prevent_self_review = $false; deployment_branch_policy = @{ protected_branches = $false; custom_branch_policies = $true } } | ConvertTo-Json -Depth 4 | gh api -X PUT "repos/$env:GH_REPO/environments/$env:GH_ENV" --input - --jq '{name, rules: [.protection_rules[].type]}'
# Only branch day13-secrets may deploy to this environment.
gh api -X POST "repos/$env:GH_REPO/environments/$env:GH_ENV/deployment-branch-policies" -f name=$env:BRANCH -f type=branch --jq '{name, type}'
```

**Ubuntu (bash)**
```bash
# Your numeric GitHub user ID (reviewers are set by ID).
export GH_USER_ID=$(gh api user --jq .id)
# Create/update the environment: you as required reviewer, self-review allowed (solo lab), custom branch rules on.
jq -n --argjson id "$GH_USER_ID" '{reviewers:[{type:"User", id:$id}], prevent_self_review:false, deployment_branch_policy:{protected_branches:false, custom_branch_policies:true}}' | gh api -X PUT "repos/$GH_REPO/environments/$GH_ENV" --input - --jq '{name, rules: [.protection_rules[].type]}'
# Only branch day13-secrets may deploy to this environment.
gh api -X POST "repos/$GH_REPO/environments/$GH_ENV/deployment-branch-policies" -f name="$BRANCH" -f type=branch --jq '{name, type}'
```

**Expected result:** `{"name":"day13-secrets","rules":["required_reviewers","branch_policy"]}` and `{"name":"day13-secrets","type":"branch"}`.
**Portal path:** **GitHub → az401-lab-app → Settings → Environments → day13-secrets** (*Required reviewers: vijayraavi*; *Deployment branches and tags: Selected → day13-secrets*).
**Common errors:** `422` on the branch policy: custom branch policies weren't enabled, so rerun the PUT. Required reviewers missing on a **private** repo on Free: that feature needs a public repo or a paid plan ([manage environments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)).

#### Step B3: Environment variables, plus repo and environment secrets with the **same name**

**Goal:** non-secret IDs as **environment variables**. `DEMO_LEVEL` exists as a **repository** secret (`repo-level-value`) and an **environment** secret (`environment-level-value`). `DEMO_ENV_ONLY` (random) exists only in the environment.
**Why:** *GitHub secrets*: same name at several levels, so the lowest level (environment) wins. Environment secrets are read only when a job referencing the environment starts. IDs aren't secrets, so they're variables ([secrets reference](https://docs.github.com/en/actions/reference/security/secrets), [gh secret set](https://cli.github.com/manual/gh_secret_set), [gh variable set](https://cli.github.com/manual/gh_variable_set)). The two `DEMO_LEVEL` values are **labels, not secrets**, so you can see which level won.

**PowerShell**
```powershell
# Environment variables (visible only to jobs that use day13-secrets): client ID, tenant ID, vault name.
gh variable set AZURE_CLIENT_ID --env $env:GH_ENV --repo $env:GH_REPO --body $env:GH_CLIENT_ID; gh variable set AZURE_TENANT_ID --env $env:GH_ENV --repo $env:GH_REPO --body $env:TENANT_ID; gh variable set KEYVAULT_NAME --env $env:GH_ENV --repo $env:GH_REPO --body $env:KV
# Repository secret DEMO_LEVEL (a label, so --body is fine here; gh encrypts it locally before upload).
gh secret set DEMO_LEVEL --repo $env:GH_REPO --body "repo-level-value"
# Environment secret with the SAME name: it should win inside the environment job.
gh secret set DEMO_LEVEL --env $env:GH_ENV --repo $env:GH_REPO --body "environment-level-value"
# Environment-only secret with a random value piped on stdin (never on the command line).
[guid]::NewGuid().ToString("N") | gh secret set DEMO_ENV_ONLY --env $env:GH_ENV --repo $env:GH_REPO
# List names and dates (values are never returned).
gh secret list --repo $env:GH_REPO; gh secret list --env $env:GH_ENV --repo $env:GH_REPO; gh variable list --env $env:GH_ENV --repo $env:GH_REPO
```

**Ubuntu (bash)**
```bash
# Environment variables (visible only to jobs that use day13-secrets): client ID, tenant ID, vault name.
gh variable set AZURE_CLIENT_ID --env "$GH_ENV" --repo "$GH_REPO" --body "$GH_CLIENT_ID" && gh variable set AZURE_TENANT_ID --env "$GH_ENV" --repo "$GH_REPO" --body "$TENANT_ID" && gh variable set KEYVAULT_NAME --env "$GH_ENV" --repo "$GH_REPO" --body "$KV"
# Repository secret DEMO_LEVEL (a label, so --body is fine here; gh encrypts it locally before upload).
gh secret set DEMO_LEVEL --repo "$GH_REPO" --body "repo-level-value"
# Environment secret with the SAME name: it should win inside the environment job.
gh secret set DEMO_LEVEL --env "$GH_ENV" --repo "$GH_REPO" --body "environment-level-value"
# Environment-only secret with a random value piped on stdin (never on the command line).
openssl rand -hex 16 | gh secret set DEMO_ENV_ONLY --env "$GH_ENV" --repo "$GH_REPO"
# List names and dates (values are never returned).
gh secret list --repo "$GH_REPO"; gh secret list --env "$GH_ENV" --repo "$GH_REPO"; gh variable list --env "$GH_ENV" --repo "$GH_REPO"
```

**Expected result:** repo secrets include `DEMO_LEVEL`. Environment secrets: `DEMO_ENV_ONLY`, `DEMO_LEVEL`. Environment variables: `AZURE_CLIENT_ID`, `AZURE_TENANT_ID`, `KEYVAULT_NAME`.
**Portal path:** **Settings → Secrets and variables → Actions** (*Repository secrets*); **Settings → Environments → day13-secrets** (*Environment secrets / variables*).
**Common errors:** `HTTP 404` on `--env`: the environment name is misspelled, or Step B2 wasn't run. A name starting with `GITHUB_` is rejected ([secrets reference](https://docs.github.com/en/actions/reference/security/secrets)).

#### Step B4: The workflow: which job sees what, Key Vault via OIDC, `::add-mask::`, masking pitfalls, read-only proof

**Goal:** `.github/workflows/day13-secrets.yml` on branch `day13-secrets`. Job 1 has no environment. Job 2 uses the environment, waits for your approval, then reads `demo-api-key` from Key Vault.
**Why:** *Integrate Azure Key Vault into GitHub Actions* and *prevent leakage*: fetch at run time with OIDC, register the value with `::add-mask::` **before** it can be printed, register derived values too, and prove the identity is read-only ([Key Vault in GitHub Actions](https://learn.microsoft.com/en-us/azure/developer/github/github-actions-key-vault), [workflow commands](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-commands), [secure use reference](https://docs.github.com/en/actions/reference/security/secure-use)).

**PowerShell**
```powershell
# Clone the lab app repo (reference only; you push a lab branch yourself) and create the branch.
Set-Location $env:WORK; gh repo clone $env:GH_REPO gh; Set-Location gh; git switch -c $env:BRANCH
# Create the workflows folder and open the file in VS Code; paste the YAML below and save.
New-Item -ItemType Directory -Force -Path .github/workflows | Out-Null; code .github/workflows/day13-secrets.yml
```

**Ubuntu (bash)**
```bash
# Clone the lab app repo (reference only; you push a lab branch yourself) and create the branch.
cd "$WORK" && gh repo clone "$GH_REPO" gh && cd gh && git switch -c "$BRANCH"
# Create the workflows folder and open the file in VS Code; paste the YAML below and save.
mkdir -p .github/workflows && code .github/workflows/day13-secrets.yml
```

```yaml
# Day 13: GitHub secret levels, environment protection, Key Vault via OIDC, and log masking.
name: day13-secrets

# Run on pushes to the lab branch that change this file, or by hand.
on:
  push:
    branches: [day13-secrets]
    paths: ['.github/workflows/day13-secrets.yml']
  workflow_dispatch:

# Default for every job: no GITHUB_TOKEN permissions.
permissions: {}

jobs:
  # 1) No environment: sees repository secrets only; environment secrets/variables are invisible.
  no-environment:
    runs-on: ubuntu-latest
    steps:
      # Compare against the expected label instead of printing anything secret.
      - name: Which secrets can a job WITHOUT an environment see?
        env:
          DEMO_LEVEL: ${{ secrets.DEMO_LEVEL }}
          DEMO_ENV_ONLY: ${{ secrets.DEMO_ENV_ONLY }}
          KEYVAULT_NAME: ${{ vars.KEYVAULT_NAME }}
        run: |
          if [ "$DEMO_LEVEL" = "repo-level-value" ]; then echo "DEMO_LEVEL came from the REPOSITORY secret"; else echo "DEMO_LEVEL: unexpected source"; fi
          echo "Environment-only secret visible: $([ -n "$DEMO_ENV_ONLY" ] && echo yes || echo no)"
          echo "Environment variable KEYVAULT_NAME visible: $([ -n "$KEYVAULT_NAME" ] && echo yes || echo no)"

  # 2) Protected environment: waits for the required reviewer, then gets an OIDC token and reads Key Vault.
  key-vault:
    needs: no-environment
    runs-on: ubuntu-latest
    # Environment name = part of the OIDC subject; reviewers + branch rule apply before any secret is read.
    environment: day13-secrets
    permissions:
      # Needed to request the OIDC token; nothing else (no checkout).
      id-token: write
    steps:
      # Same secret name at repo and environment level: the environment (lowest level) wins.
      - name: Environment secret wins on the same name
        env:
          DEMO_LEVEL: ${{ secrets.DEMO_LEVEL }}
          DEMO_ENV_ONLY: ${{ secrets.DEMO_ENV_ONLY }}
        run: |
          if [ "$DEMO_LEVEL" = "environment-level-value" ]; then echo "DEMO_LEVEL came from the ENVIRONMENT secret (lowest level wins)"; else echo "DEMO_LEVEL: unexpected source"; fi
          echo "Environment-only secret visible now: $([ -n "$DEMO_ENV_ONLY" ] && echo yes || echo no), length ${#DEMO_ENV_ONLY}"

      # OIDC sign-in with no client secret; the identity has no subscription role, so allow-no-subscriptions.
      - name: Azure login (OIDC)
        uses: azure/login@v3
        with:
          client-id: ${{ vars.AZURE_CLIENT_ID }}
          tenant-id: ${{ vars.AZURE_TENANT_ID }}
          allow-no-subscriptions: true

      # Read the secret, mask it FIRST, then hand it to later steps through GITHUB_ENV.
      - name: Read demo-api-key from Key Vault and mask it
        env:
          KEYVAULT_NAME: ${{ vars.KEYVAULT_NAME }}
        run: |
          set -euo pipefail
          VALUE=$(az keyvault secret show --vault-name "$KEYVAULT_NAME" --name demo-api-key --query value -o tsv)
          echo "::add-mask::$VALUE"
          echo "DEMO_API_KEY=$VALUE" >> "$GITHUB_ENV"
          echo "Fetched demo-api-key, length ${#VALUE}"

      # The value is redacted wherever it appears from now on in this job.
      - name: Use it (redacted)
        run: |
          echo "Value in log: $DEMO_API_KEY"
          echo "Length: ${#DEMO_API_KEY}"

      # Pitfall: a DERIVED value isn't the registered secret, so it shows until you add-mask it.
      - name: Masking pitfalls (uses the harmless DEMO_LEVEL label)
        env:
          PROBE: ${{ secrets.DEMO_LEVEL }}
        run: |
          echo "1) secret as-is:       $PROBE"
          echo "2) derived (reversed): $(echo "$PROBE" | rev)"
          echo "::add-mask::$(echo "$PROBE" | rev)"
          echo "3) after add-mask:     $(echo "$PROBE" | rev)"

      # Least privilege: Key Vault Secrets User can read but not write.
      - name: Secrets User is read-only (write must fail)
        env:
          KEYVAULT_NAME: ${{ vars.KEYVAULT_NAME }}
        run: |
          if az keyvault secret set --vault-name "$KEYVAULT_NAME" --name gh-write-test --value lab -o none 2>/dev/null; then
            echo "::warning::Unexpected: the write succeeded, so the role is too broad"
          else
            echo "Write denied as expected: Key Vault Secrets User is read-only"
          fi
```

**PowerShell**
```powershell
# Commit and push the lab branch; the push starts the run (job 2 then waits for you).
git add .github/workflows/day13-secrets.yml; git commit -m "Day 13: secrets, environments, Key Vault via OIDC, masking"; git push -u origin $env:BRANCH
# Newest run ID of this workflow on the lab branch (wait a few seconds for it to appear).
Start-Sleep -Seconds 10; $env:RUN_ID = gh run list --repo $env:GH_REPO --workflow day13-secrets.yml --branch $env:BRANCH --limit 1 --json databaseId --jq ".[0].databaseId"; $env:RUN_ID
```

**Ubuntu (bash)**
```bash
# Commit and push the lab branch; the push starts the run (job 2 then waits for you).
git add .github/workflows/day13-secrets.yml && git commit -m "Day 13: secrets, environments, Key Vault via OIDC, masking" && git push -u origin "$BRANCH"
# Newest run ID of this workflow on the lab branch (wait a few seconds for it to appear).
sleep 10; export RUN_ID=$(gh run list --repo "$GH_REPO" --workflow day13-secrets.yml --branch "$BRANCH" --limit 1 --json databaseId --jq '.[0].databaseId'); echo "$RUN_ID"
```

**Approve the deployment:** in the browser, **Actions → day13-secrets → the run → Review deployments → day13-secrets → Approve and deploy**. Or use the REST API (the job must be waiting first):

**PowerShell**
```powershell
# Environment ID, then approve the pending deployment for this run (you are the required reviewer).
$envId = gh api "repos/$env:GH_REPO/environments/$env:GH_ENV" --jq .id; @{ environment_ids = @([long]$envId); state = "approved"; comment = "Day 13 lab approval" } | ConvertTo-Json | gh api -X POST "repos/$env:GH_REPO/actions/runs/$env:RUN_ID/pending_deployments" --input - --jq '.[].environment'
# Follow the run until it finishes.
gh run watch $env:RUN_ID --repo $env:GH_REPO
```

**Ubuntu (bash)**
```bash
# Environment ID, then approve the pending deployment for this run (you are the required reviewer).
ENV_ID=$(gh api "repos/$GH_REPO/environments/$GH_ENV" --jq .id) && jq -n --argjson id "$ENV_ID" '{environment_ids:[$id], state:"approved", comment:"Day 13 lab approval"}' | gh api -X POST "repos/$GH_REPO/actions/runs/$RUN_ID/pending_deployments" --input - --jq '.[].environment'
# Follow the run until it finishes.
gh run watch "$RUN_ID" --repo "$GH_REPO"
```

**Expected result (both jobs green):**
- `no-environment`: **`DEMO_LEVEL came from the REPOSITORY secret`**, `Environment-only secret visible: no`, `Environment variable KEYVAULT_NAME visible: no`.
- `key-vault` shows *Waiting* until you approve. Then **`DEMO_LEVEL came from the ENVIRONMENT secret (lowest level wins)`** and `Environment-only secret visible now: yes, length 32`. In the step's script header the literal `environment-level-value` itself shows as `***`, because it equals a secret. Then Azure login succeeds (no subscription), `Fetched demo-api-key, length 32`, `Value in log: ***`, `Length: 32`.
- Masking pitfalls: `1) secret as-is: ***`, **`2) derived (reversed): eulav-level-tnemnorivne`** (visible), **`3) after add-mask: ***`**.
- **`Write denied as expected: Key Vault Secrets User is read-only`**.
- `pending_deployments` printed `day13-secrets` (if you used the API).
**Portal path:** **Actions → day13-secrets → the run**. The repo home page **Deployments** shows `day13-secrets` with your approval. **Settings → Environments → day13-secrets** shows the deployment history.
**Common errors:**
- `AADSTS700213` in *Azure login*: the FIC subject doesn't match. Compare it with Step B1's printed subject ([azure/login](https://github.com/Azure/login)).
- `No subscriptions found`: `allow-no-subscriptions: true` is missing (the identity has no subscription role by design) ([azure/login](https://github.com/Azure/login)).
- `Forbidden … ForbiddenByRbac` on `az keyvault secret show`: the Secrets User assignment is still propagating. Re-run with `gh run rerun <run id> --failed` (*works in both*).
- `Branch "…" is not allowed to deploy to day13-secrets`: you pushed from another branch, so the rule works ([manage environments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)).
- The approval API returns `422`: the job wasn't waiting yet. Retry after it shows *Waiting* ([REST: workflow runs](https://docs.github.com/en/rest/actions/workflow-runs)).

#### Verify Lab B

**PowerShell**
```powershell
# Run result per job.
gh run view $env:RUN_ID --repo $env:GH_REPO --json conclusion,jobs --jq '{conclusion, jobs: [.jobs[] | {name, conclusion}]}'
# The GitHub identity's only role: Key Vault Secrets User at the vault.
az role assignment list --assignee $env:GH_PRINCIPAL_ID --all --query "[].{role:roleDefinitionName, scope:scope}" -o table
# Environment protection rules still in place.
gh api "repos/$env:GH_REPO/environments/$env:GH_ENV" --jq '[.protection_rules[].type]'
```

**Ubuntu (bash)**
```bash
# Run result per job.
gh run view "$RUN_ID" --repo "$GH_REPO" --json conclusion,jobs --jq '{conclusion, jobs: [.jobs[] | {name, conclusion}]}'
# The GitHub identity's only role: Key Vault Secrets User at the vault.
az role assignment list --assignee "$GH_PRINCIPAL_ID" --all --query "[].{role:roleDefinitionName, scope:scope}" -o table
# Environment protection rules still in place.
gh api "repos/$GH_REPO/environments/$GH_ENV" --jq '[.protection_rules[].type]'
```

**Expected result:** `conclusion: success` for both jobs; one role row; `["required_reviewers","branch_policy"]`.

#### Cleanup Lab B: GitHub objects (you run it; nothing was deleted for you)

**PowerShell**
```powershell
# Delete the environment: its secrets (DEMO_LEVEL, DEMO_ENV_ONLY), variables, reviewers and branch rule go with it.
gh api -X DELETE "repos/$env:GH_REPO/environments/$env:GH_ENV"
# Delete the repository-level secret.
gh secret delete DEMO_LEVEL --repo $env:GH_REPO
# Delete the lab branch (the workflow file exists only there).
Set-Location "$env:WORK/gh"; git switch main; git push origin --delete $env:BRANCH
```

**Ubuntu (bash)**
```bash
# Delete the environment: its secrets (DEMO_LEVEL, DEMO_ENV_ONLY), variables, reviewers and branch rule go with it.
gh api -X DELETE "repos/$GH_REPO/environments/$GH_ENV"
# Delete the repository-level secret.
gh secret delete DEMO_LEVEL --repo "$GH_REPO"
# Delete the lab branch (the workflow file exists only there).
cd "$WORK/gh" && git switch main && git push origin --delete "$BRANCH"
```

**Optional:** delete the workflow run logs, as you would after a real leak: **Actions → the run → ⋯ → Delete all logs**. Here nothing leaked, but it's the documented response together with rotating the secret ([secure use reference](https://docs.github.com/en/actions/reference/security/secure-use)).

#### Cleanup Azure (both labs): Key Vault soft delete and purge

Run this after both Azure DevOps and GitHub cleanups. Every command is explained. **Purge is permanent.** This lab is the only place it's acceptable, because the vault holds throwaway values.

**PowerShell**
```powershell
# Delete the resource group and wait: both UAMIs (with their FICs) and the vault go, and the role assignments on the vault stop applying. The vault becomes SOFT-DELETED, not gone.
az group delete --name $env:RG --yes
# The vault is now in the deleted-vaults list, with its scheduled purge date (7 days, because of --retention-days 7). A soft-deleted vault has no usage, so no charge.
az keyvault list-deleted --resource-type vault --query "[?name=='$env:KV'].{name:name, deleted:properties.deletionDate, scheduledPurge:properties.scheduledPurgeDate}" -o table
# Optional: purge now so the name is freed immediately. Allowed only because purge protection is off. IRREVERSIBLE; billed as one normal operation.
az keyvault purge --name $env:KV --location $env:LOC
# Optional: remove the local work folder (clones, JSON files, cert policy, kv-name.txt).
Set-Location $HOME; Remove-Item -Recurse -Force $env:WORK
```

**Ubuntu (bash)**
```bash
# Delete the resource group and wait: both UAMIs (with their FICs) and the vault go, and the role assignments on the vault stop applying. The vault becomes SOFT-DELETED, not gone.
az group delete --name "$RG" --yes
# The vault is now in the deleted-vaults list, with its scheduled purge date (7 days, because of --retention-days 7). A soft-deleted vault has no usage, so no charge.
az keyvault list-deleted --resource-type vault --query "[?name=='$KV'].{name:name, deleted:properties.deletionDate, scheduledPurge:properties.scheduledPurgeDate}" -o table
# Optional: purge now so the name is freed immediately. Allowed only because purge protection is off. IRREVERSIBLE; billed as one normal operation.
az keyvault purge --name "$KV" --location "$LOC"
# Optional: remove the local work folder (clones, JSON files, cert policy, kv-name.txt).
cd "$HOME" && rm -rf "$WORK"
```

**Expected result:** the group delete returns after a minute or two. `list-deleted` shows your vault with a purge date 7 days out. After `purge`, `list-deleted` no longer shows it.
**What if you skip the purge?** Nothing is billed, and the vault is purged automatically on the scheduled date. Until then, the name `kv-az401-d13-NNNNN` can't be reused, and the vault could be recovered with `az keyvault recover --name <name>` (*works in both*) ([soft-delete overview](https://learn.microsoft.com/en-us/azure/key-vault/general/soft-delete-overview)).
**If purge protection had been on:** `purge` fails until the retention period ends. That's the point of purge protection: nobody, including an attacker with Owner, can destroy keys early ([soft-delete overview](https://learn.microsoft.com/en-us/azure/key-vault/general/soft-delete-overview)).
**Common errors:** `az keyvault purge` *"Operation … is not allowed"*: purge protection is on, or you lack `Microsoft.KeyVault/locations/deletedVaults/purge/action` (Owner/Contributor have it) ([soft-delete overview](https://learn.microsoft.com/en-us/azure/key-vault/general/soft-delete-overview)).

#### Low-cost notes (Lab B)
- A UAMI, FIC and role assignment cost nothing ([managed identities overview](https://learn.microsoft.com/en-us/entra/identity/managed-identities-azure-resources/overview)). The workflow makes a handful of Key Vault operations (fractions of a paisa).
- Two short jobs on standard GitHub-hosted runners in a **public** repo are free ([Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions)). A job that references a protected environment waits for approval before it starts. A **wait timer** rule is documented as not counting toward billable time ([deployments and environments](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments)).
- Environments, secrets and variables have no charge ([manage environments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)).

---
### Optional (10 min, ₹0): agents and secrets

**A. Give Copilot cloud agent a secret the right way (read-only demo).** Copilot cloud agent gets **Agents** secrets only, not Actions secrets. `COPILOT_MCP_*` names reach only MCP servers ([configure secrets and variables](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/customize-cloud-agent/configure-secrets-and-variables)). Look at what's configured, without creating anything:

**PowerShell**
```powershell
# List Agents secrets (Copilot cloud agent) and Actions secrets separately; names only.
gh secret list --app agents --repo vijayraavi/az401-lab-app; gh secret list --app actions --repo vijayraavi/az401-lab-app
```

**Ubuntu (bash)**
```bash
# List Agents secrets (Copilot cloud agent) and Actions secrets separately; names only.
gh secret list --app agents --repo vijayraavi/az401-lab-app; gh secret list --app actions --repo vijayraavi/az401-lab-app
```

**Expected result:** `DEMO_LEVEL` appears under Actions only (until you delete it), and Agents is empty unless you added one. `--app {actions|agents|codespaces|dependabot}` is documented for `gh secret list` and `gh secret set` ([gh secret list](https://cli.github.com/manual/gh_secret_list), [gh secret set](https://cli.github.com/manual/gh_secret_set)). An older `gh` that rejects `agents` needs an upgrade.
To give the agent Azure access, prefer **OIDC** in `copilot-setup-steps.yml` (`environment: copilot`, `allow-no-subscriptions: true`) plus **Key Vault Secrets User** on one vault over storing any credential ([extend cloud agent with MCP](https://docs.github.com/en/copilot/how-tos/use-copilot-agents/coding-agent/extend-coding-agent-with-mcp)). Keep the agent **firewall** on, and remember it doesn't cover other MCP servers or setup steps ([agent firewall](https://docs.github.com/en/copilot/how-tos/use-copilot-agents/coding-agent/customize-the-agent-firewall)).

**B. Ask Copilot (VS Code agent mode, GitHub MCP + Azure DevOps remote MCP, Day 3).**
1. *"Review .github/workflows in vijayraavi/az401-lab-app: list every place a secret is passed on a command line, echoed, put in a structured value, or available to `pull_request_target`; suggest `env:` mapping and `::add-mask::` fixes."*
2. *"In project az401-lab, list variable groups and secure files that have Open access (all pipelines) and which pipelines are authorized on each."*
3. *"Scan my staged changes for secrets before I commit."* This uses the GitHub MCP server's secret scanning, GA for repos with Secret Protection ([changelog](https://github.blog/changelog/2026-05-05-secret-scanning-with-github-mcp-server-is-now-generally-available/)).

Treat the answers as a draft. MCP tools run with **your** permissions, and Copilot cloud agent uses MCP tools without asking ([extend cloud agent with MCP](https://docs.github.com/en/copilot/how-tos/use-copilot-agents/coding-agent/extend-coding-agent-with-mcp)).

## 3. Exam traps

| Trap | Right answer | Source |
|---|---|---|
| "Add an access policy with Get/List for the service connection" on a **new** vault | New vaults (API 2026-02-01+) use **Azure RBAC** by default; assign **Key Vault Secrets User** | [plan for RBAC default](https://learn.microsoft.com/en-us/azure/key-vault/general/access-control-default), [link variable groups](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/link-variable-groups-to-key-vaults?view=azure-devops) |
| Owner on the subscription can read secrets in an RBAC vault | Owner has no **data actions**; add a Key Vault data role | [Key Vault RBAC guide](https://learn.microsoft.com/en-us/azure/key-vault/general/rbac-guide) |
| **Key Vault Reader** for a pipeline that needs values | Reader = metadata only; use **Secrets User** | [Key Vault RBAC guide](https://learn.microsoft.com/en-us/azure/key-vault/general/rbac-guide) |
| Map a **certificate or key** into a KV-linked variable group | Only **secrets** map; use `AzureKeyVault@2` (cert as base64 PFX) or a secure file | [link variable groups](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/link-variable-groups-to-key-vaults?view=azure-devops), [AzureKeyVault@2](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/azure-key-vault-v2?view=azure-pipelines) |
| New secret added to the vault appears in the linked group automatically | **Value** changes flow automatically; **new/deleted** secrets must be re-mapped | [link variable groups](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/link-variable-groups-to-key-vaults?view=azure-devops) |
| A secret variable is available as `$MY_SECRET` in a script | Secrets are **not** auto-mapped; use `env: MY_SECRET: $(mySecret)` | [set secret variables](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/set-secret-variables?view=azure-devops) |
| Masking protects substrings and base64 forms | Substrings are never masked; register derived values with `task.setsecret` / `::add-mask::` | [set secret variables](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/set-secret-variables?view=azure-devops), [logging commands](https://learn.microsoft.com/en-us/azure/devops/pipelines/scripts/logging-commands?view=azure-devops), [secure use reference](https://docs.github.com/en/actions/reference/security/secure-use) |
| Store a JSON blob of credentials as one secret | One secret per value (structured data defeats redaction) | [secure use reference](https://docs.github.com/en/actions/reference/security/secure-use), [secrets in Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/secrets?view=azure-devops) |
| A signing cert for an iOS/Android build goes in a variable | **Secure file** + `DownloadSecureFile@1` (≤ 10 MB, deleted after the job) | [secure files](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/secure-files?view=azure-devops), [DownloadSecureFile@1](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/download-secure-file-v1?view=azure-pipelines) |
| Variable group set to *Open access* for convenience | Authorize pipelines one by one; add approvals/checks (secret variables are protected resources) | [variable groups](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/variable-groups?view=azure-devops), [resource security](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/resources?view=azure-devops) |
| Same secret name at org, repo and environment: org wins | **Environment** (lowest level) wins | [secrets reference](https://docs.github.com/en/actions/reference/security/secrets) |
| Reusable workflow automatically sees the caller's secrets | Pass `secrets:` explicitly or `secrets: inherit` | [use secrets](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-secrets), [reusable workflows](https://docs.github.com/en/actions/reference/workflows-and-actions/reusable-workflows) |
| Fork PRs need secrets, so switch to `pull_request_target` + checkout PR head | That runs untrusted code with secrets; keep secrets away from fork code | [secure use reference](https://docs.github.com/en/actions/reference/security/secure-use) |
| Org secret for a **private** repo on GitHub Free | Not available on Free; use repo/environment secrets or upgrade | [use secrets](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-secrets) |
| Copilot cloud agent reads the repo's Actions secrets / `copilot` environment | It uses **Agents** secrets (since 8 May 2026); `COPILOT_MCP_` only reach MCP servers | [configure secrets and variables](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/customize-cloud-agent/configure-secrets-and-variables) |

## 4. Key takeaways

1. **Avoid secrets first** (WIF/OIDC, managed identities). Then **one Key Vault** per app/environment as the source of truth for both platforms ([secrets in Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/secrets?view=azure-devops)).
2. **RBAC vaults:** the default for new vaults; pipeline identity = **Key Vault Secrets User** on one vault; you need a data role yourself ([plan for RBAC default](https://learn.microsoft.com/en-us/azure/key-vault/general/access-control-default), [Key Vault RBAC guide](https://learn.microsoft.com/en-us/azure/key-vault/general/rbac-guide)).
3. **Soft delete** is always on (7–90 days, set at creation, name blocked). **Purge protection** is irreversible and recommended for keys ([soft-delete overview](https://learn.microsoft.com/en-us/azure/key-vault/general/soft-delete-overview)).
4. **Azure Pipelines:** use a KV-linked variable group (many pipelines, latest value, secrets only) or `AzureKeyVault@2` (`SecretsFilter`, `RunAsPreJob`, certs as base64 PFX). Both are protected resources with per-pipeline authorization ([link variable groups](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/link-variable-groups-to-key-vaults?view=azure-devops), [AzureKeyVault@2](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/azure-key-vault-v2?view=azure-pipelines)).
5. **Secure files** hold certs, keystores, profiles and SSH keys: ≤ 10 MB, `DownloadSecureFile@1` → `$(name.secureFilePath)`, deleted after the job ([secure files](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/secure-files?view=azure-devops)).
6. **GitHub:** org → repo → environment secrets, where the lowest level wins. Environments add reviewers and branch rules before secrets are read. No secrets for forks/Dependabot; reusable workflows need `secrets:` ([secrets reference](https://docs.github.com/en/actions/reference/security/secrets), [use secrets](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-secrets)).
7. **Key Vault from Actions:** `id-token: write` → `azure/login@v3` → `az keyvault secret show` → `::add-mask::` first ([Key Vault in GitHub Actions](https://learn.microsoft.com/en-us/azure/developer/github/github-actions-key-vault)).
8. **Leakage:** map via `env:`, never on the command line, no structured secrets, register derived values, `-o none`, review logs, and delete logs + rotate after a leak ([set secret variables](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/set-secret-variables?view=azure-devops), [secure use reference](https://docs.github.com/en/actions/reference/security/secure-use)).
9. **Agents:** Copilot cloud agent uses **Agents** secrets, `COPILOT_MCP_` for MCP servers, the firewall to limit exfiltration, and OIDC for Azure ([configure secrets and variables](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/customize-cloud-agent/configure-secrets-and-variables), [agent firewall](https://docs.github.com/en/copilot/how-tos/use-copilot-agents/coding-agent/customize-the-agent-firewall)).

## Sources

Every source below was read on 6 Dec 2026 (IST).

**Exam**
- [AZ-401 study guide](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/az-401)

**Azure Key Vault**
- [RBAC guide](https://learn.microsoft.com/en-us/azure/key-vault/general/rbac-guide) · [Plan for Azure RBAC as the default (API 2026-02-01)](https://learn.microsoft.com/en-us/azure/key-vault/general/access-control-default) · [RBAC vs access policies](https://learn.microsoft.com/en-us/azure/key-vault/general/rbac-access-policy) · [Soft-delete overview](https://learn.microsoft.com/en-us/azure/key-vault/general/soft-delete-overview) · [About secrets](https://learn.microsoft.com/en-us/azure/key-vault/secrets/about-secrets) · [Secrets best practices](https://learn.microsoft.com/en-us/azure/key-vault/secrets/secrets-best-practices) · [About keys](https://learn.microsoft.com/en-us/azure/key-vault/keys/about-keys) · [About certificates](https://learn.microsoft.com/en-us/azure/key-vault/certificates/about-certificates) · [Export certificates](https://learn.microsoft.com/en-us/azure/key-vault/certificates/how-to-export-certificate) · [Built-in roles: security](https://learn.microsoft.com/en-us/azure/role-based-access-control/built-in-roles/security) · [Pricing](https://azure.microsoft.com/en-us/pricing/details/key-vault/) · [Retail prices API](https://learn.microsoft.com/en-us/rest/api/cost-management/retail-prices/azure-retail-prices)
- CLI: [az keyvault](https://learn.microsoft.com/en-us/cli/azure/keyvault?view=azure-cli-latest) · [az keyvault secret](https://learn.microsoft.com/en-us/cli/azure/keyvault/secret?view=azure-cli-latest) · [az keyvault certificate](https://learn.microsoft.com/en-us/cli/azure/keyvault/certificate?view=azure-cli-latest)

**Azure Pipelines**
- [Use Azure Key Vault secrets in Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/azure-key-vault?view=azure-devops) · [AzureKeyVault@2](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/azure-key-vault-v2?view=azure-pipelines) · [Link a variable group to Key Vault](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/link-variable-groups-to-key-vaults?view=azure-devops) · [Variable groups](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/variable-groups?view=azure-devops) · [Set secret variables](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/set-secret-variables?view=azure-devops) · [Define variables](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/variables?view=azure-devops) · [Set variables in scripts](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/set-variables-scripts?view=azure-devops) · [Logging commands](https://learn.microsoft.com/en-us/azure/devops/pipelines/scripts/logging-commands?view=azure-devops) · [Secure files](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/secure-files?view=azure-devops) · [DownloadSecureFile@1](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/download-secure-file-v1?view=azure-pipelines) · [Secrets in Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/secrets?view=azure-devops) · [Resource security](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/resources?view=azure-devops) · [Connect to Azure](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/connect-to-azure?view=azure-devops) · [Automate WIF service connections](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/automate-service-connections?view=azure-devops) · [Troubleshoot WIF](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/troubleshoot-workload-identity?view=azure-devops) · [Pipeline Permissions REST](https://learn.microsoft.com/en-us/rest/api/azure/devops/approvalsandchecks/pipeline-permissions/update-pipeline-permisions-for-resource?view=azure-devops-rest-7.1) · [az pipelines variable-group variable](https://learn.microsoft.com/en-us/cli/azure/pipelines/variable-group/variable?view=azure-devops-cli) · [Entra tokens with CLI](https://learn.microsoft.com/en-us/azure/devops/cli/entra-tokens?view=azure-devops) · [Parallel jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/licensing/concurrent-jobs?view=azure-devops)
- Release notes: [Sprint 270](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/sprint-270-update) · [Sprint 275](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/sprint-275-update)

**GitHub**
- [Secrets (concepts)](https://docs.github.com/en/actions/concepts/security/secrets) · [Secrets reference](https://docs.github.com/en/actions/reference/security/secrets) · [Using secrets](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-secrets) · [Secure use reference](https://docs.github.com/en/actions/reference/security/secure-use) · [Workflow commands](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-commands) · [Manage environments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments) · [Deployments and environments](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments) · [Reusable workflows](https://docs.github.com/en/actions/reference/workflows-and-actions/reusable-workflows) · [GitHub OIDC reference](https://docs.github.com/en/actions/reference/security/oidc) · [Push protection](https://docs.github.com/en/code-security/secret-scanning/introduction/about-push-protection) · [REST: Actions secrets](https://docs.github.com/en/rest/actions/secrets) · [REST: environments](https://docs.github.com/en/rest/deployments/environments) · [REST: workflow runs](https://docs.github.com/en/rest/actions/workflow-runs) · [REST: OIDC](https://docs.github.com/en/rest/actions/oidc) · [gh secret set](https://cli.github.com/manual/gh_secret_set) · [gh variable set](https://cli.github.com/manual/gh_variable_set) · [azure/login](https://github.com/Azure/login) · [Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions)
- Microsoft Learn: [OIDC with Azure](https://learn.microsoft.com/en-us/azure/developer/github/connect-from-azure-openid-connect) · [Key Vault in GitHub Actions](https://learn.microsoft.com/en-us/azure/developer/github/github-actions-key-vault) · [UAMI trust](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation-create-trust-user-assigned-managed-identity) · [Managed identities overview](https://learn.microsoft.com/en-us/entra/identity/managed-identities-azure-resources/overview)

**Agents**
- [Configure secrets and variables for Copilot cloud agent](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/customize-cloud-agent/configure-secrets-and-variables) · [Extend cloud agent with MCP](https://docs.github.com/en/copilot/how-tos/use-copilot-agents/coding-agent/extend-coding-agent-with-mcp) · [Agent firewall](https://docs.github.com/en/copilot/how-tos/use-copilot-agents/coding-agent/customize-the-agent-firewall) · [Customize the agent environment](https://docs.github.com/en/copilot/how-tos/use-copilot-agents/coding-agent/customize-the-agent-environment)

**Changelogs**
- [Secret scanning in GitHub MCP server GA (5 May 2026)](https://github.blog/changelog/2026-05-05-secret-scanning-with-github-mcp-server-is-now-generally-available/) · [Agents secrets and variables (8 May 2026)](https://github.blog/changelog/2026-05-08-more-flexible-secrets-and-variables-for-copilot-cloud-agent/) · [Block PRs with exposed secrets (9 Sep 2026)](https://github.blog/changelog/2026-09-09-block-pull-requests-with-exposed-secrets-from-merging/) · [Secret scanning in Actions workflow logs (9 Nov 2026)](https://github.blog/changelog/2026-11-09-secret-scanning-detects-secrets-in-github-actions-workflow-logs/) · [Secret scanning on demand for developers and agents (17 Nov 2026)](https://github.blog/changelog/2026-11-17-secret-scanning-on-demand-for-developers-and-agents/)
