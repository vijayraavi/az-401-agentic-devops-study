# Day 13 Practice Questions (exam style)

### Q1
In November 2026 you create a new key vault with Azure CLI 2.94 using default settings and store a database password in it. An Azure Pipelines YAML pipeline uses a variable group linked to this vault through a workload identity federation service connection. The run fails with a **Forbidden** error when the group's secrets are fetched. What should you do, following least privilege?

- **A.** Add an access policy that grants the service connection's identity **Get** and **List** secret permissions.
- **B.** Assign the service connection's identity the **Key Vault Secrets User** role on the vault.
- **C.** Assign the service connection's identity the **Key Vault Reader** role on the vault.
- **D.** Assign the service connection's identity the **Contributor** role on the resource group that contains the vault.

**Answer: B.** New vaults created with API version 2026-02-01 or later (Azure CLI 2.90+) use **Azure RBAC** by default, and `az keyvault create` enables RBAC authorization by default. Access policies (A) are ignored on an RBAC vault. For RBAC vaults, Microsoft says to grant the service connection **Key Vault Secrets User** (or Officer). Secrets User can read secret contents and list secret metadata, nothing more. **Key Vault Reader** (C) reads metadata only, never values. **Contributor** (D) is a control-plane role with no data actions, so it can't read secrets and is far too broad. [Plan for RBAC default](https://learn.microsoft.com/en-us/azure/key-vault/general/access-control-default), [link variable groups: RBAC key vaults](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/link-variable-groups-to-key-vaults?view=azure-devops), [Key Vault RBAC guide](https://learn.microsoft.com/en-us/azure/key-vault/general/rbac-guide)

### Q2
A team stores an Android **keystore** (2 MB) and its password for a release pipeline in Azure Pipelines. Security requires that the keystore be encrypted at rest, usable only by pipelines you explicitly authorize, and removed from the agent after each job. Which design should you use?

- **A.** Commit the keystore to the repo and store its password as a secret pipeline variable.
- **B.** Store the keystore as a base64 string in a variable group linked to Azure Key Vault, and decode it in a script.
- **C.** Upload the keystore as a **secure file**, authorize only the release pipeline, download it with `DownloadSecureFile@1`, and keep the password in Key Vault (linked variable group or `AzureKeyVault@2`).
- **D.** Store the keystore as a Key Vault **certificate** and map it into a Key Vault-linked variable group.

**Answer: C.** Secure files are for signing certificates, keystores, provisioning profiles and SSH keys up to **10 MB**. They're encrypted at rest and are a **protected resource** that YAML pipelines must be authorized to use. `DownloadSecureFile@1` puts the file in the agent temp directory (`$(name.secureFilePath)`) and **deletes it when the job completes**, whether it succeeds, fails or is cancelled. A puts the key in source control. B misuses a secret (structured, large data defeats masking, and a secret is limited to 25 KB). D fails because Key Vault-linked variable groups support **secrets only**, not keys or certificates. [Secure files](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/secure-files?view=azure-devops), [DownloadSecureFile@1](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/download-secure-file-v1?view=azure-pipelines), [link variable groups](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/link-variable-groups-to-key-vaults?view=azure-devops)

### Q3
A pipeline step reads a secret variable `apiKey`, base64-encodes it, and prints the encoded value while debugging. The secret's plain value is masked as `***`, but a reviewer worries about the encoded value. What should you add so that the encoded value is masked in all later log lines of the job?

- **A.** `echo "##vso[task.setvariable variable=apiKey;isreadonly=true]$ENCODED"`
- **B.** `echo "##vso[task.setsecret]$ENCODED"` **before** the value is printed
- **C.** `echo "::add-mask::$ENCODED"`
- **D.** Nothing; Azure Pipelines masks every substring and transformation of a secret automatically.

**Answer: B.** `task.setsecret` registers a value as a secret for the rest of the job, which is exactly the documented case of a transformed (for example base64) or derived secret. Earlier occurrences aren't masked, so register it before printing. A makes a variable read-only but doesn't mask a new value. C is the **GitHub Actions** workflow command, not Azure Pipelines. D is wrong: Microsoft says it never masks substrings, and masking is a best effort, not a guarantee. [Logging commands: SetSecret](https://learn.microsoft.com/en-us/azure/devops/pipelines/scripts/logging-commands?view=azure-devops), [set secret variables](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/set-secret-variables?view=azure-devops)

### Q4
Repository `contoso/web` defines a secret named `DB_PASSWORD` at the **repository** level and also in the **environment** `production`, with different values. The organization also has an org secret `DB_PASSWORD` shared with this repo. A job declares `environment: production`. `production` has a required reviewer. Which statement is true?

- **A.** The job receives the organization value, because organization secrets take precedence.
- **B.** The job receives the repository value; environment secrets are only for deployment protection rules.
- **C.** The job receives the **environment** value, and only after the required reviewer approves. Environment secrets are read when the job that references the environment starts.
- **D.** The workflow fails because a secret name may exist at only one level.

**Answer: C.** If a secret with the same name exists at several levels, the **lowest level wins**: environment over repository over organization. A job can't access environment secrets until required reviewers approve, and environment secrets are read when the job referencing the environment starts. Org and repo secrets are read when the run is queued. [Secrets reference](https://docs.github.com/en/actions/reference/security/secrets), [secrets concepts](https://docs.github.com/en/actions/concepts/security/secrets)

### Q5
A GitHub Actions workflow must read an API key from Azure Key Vault without storing any Azure credential in GitHub, and the key must never appear in logs. The user-assigned managed identity used for sign-in has only the **Key Vault Secrets User** role on the vault (no subscription roles). Which job design meets the requirements?

- **A.** Store a client secret in `AZURE_CREDENTIALS`, use `azure/login` with `creds`, then `az keyvault secret show` and `echo` the value to verify it.
- **B.** `permissions: id-token: write`; `azure/login@v3` with `client-id`, `tenant-id` and `allow-no-subscriptions: true`; `VALUE=$(az keyvault secret show … --query value -o tsv)`; then `echo "::add-mask::$VALUE"` before any other use, and pass it on via `$GITHUB_ENV`.
- **C.** `permissions: id-token: write`; `azure/login@v3` with `subscription-id`; `az keyvault secret show` and set the value as a **step output** so later jobs can use it unmasked.
- **D.** Copy the key into a repository secret once a day with a scheduled workflow, so jobs read `${{ secrets.API_KEY }}` instead of Key Vault.

**Answer: B.** OIDC (`id-token: write` + `azure/login`) avoids any stored Azure secret. Because the identity has **no subscription access**, `allow-no-subscriptions: true` lets the sign-in succeed for a data-plane-only role. Microsoft's Key Vault-in-Actions sample fetches the value with `az keyvault secret show`, masks it with `::add-mask::`, and passes it on through `GITHUB_ENV`. GitHub says to register values with `add-mask` before they're printed, and a masked value can't be set as an output, which rules out C. A stores a client secret and echoes it. D duplicates the secret outside Key Vault, losing central rotation and auditing. [Key Vault in GitHub Actions](https://learn.microsoft.com/en-us/azure/developer/github/github-actions-key-vault), [azure/login](https://github.com/Azure/login), [workflow commands](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-commands), [secure use reference](https://docs.github.com/en/actions/reference/security/secure-use)
