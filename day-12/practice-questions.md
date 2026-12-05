# Day 12 Practice Questions (exam style)

### Q1
Your security team forbids client secrets and certificates for CI/CD. An Azure Pipelines YAML pipeline must deploy to resource group `rg-app-prod`. You aren't allowed to create app registrations in Microsoft Entra ID, but you are **Owner** of the subscription. What should you configure?

- **A.** An Azure Resource Manager service connection that uses **App registration (automatic)** with a client secret, rotated by an Azure Key Vault task.
- **B.** A **user-assigned managed identity**, an Azure Resource Manager service connection that uses **workload identity federation** with that identity, a federated credential with the connection's issuer and subject, and a role assignment on `rg-app-prod`.
- **C.** A **system-assigned managed identity** on the Microsoft-hosted agent, referenced by an **agent-assigned managed identity** service connection.
- **D.** A personal access token with full scope stored as a secret pipeline variable, used by `az login`.

**Answer: B.** Workload identity federation removes secrets. It works with an app registration or a managed identity, and the docs call the managed identity option useful when you don't have permissions to create service principals. Creating a user-assigned identity only needs Managed Identity Contributor on the group, and you (Owner) can add the federated credential and the role. A uses a secret. C: Microsoft-hosted agents aren't your Azure resources, and agent-assigned managed identity is a legacy option kept for backwards compatibility. D isn't an Azure credential at all. [Source](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/configure-workload-identity?view=azure-devops), [connect to Azure](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/connect-to-azure?view=azure-devops)

### Q2
You're writing a script that creates an Azure Resource Manager service connection with workload identity federation for an existing app registration, without any portal steps. Which sequence works?

- **A.** `az devops service-endpoint azurerm create --azure-rm-service-principal-id <appId> …`, then `az role assignment create`.
- **B.** `az ad app federated-credential create` with subject `sc://<org>/<project>/<name>`, then `az devops service-endpoint create` with `"creationMode": "Automatic"`.
- **C.** `az devops service-endpoint create --service-endpoint-configuration sc.json` with `"scheme": "WorkloadIdentityFederation"` and `"creationMode": "Manual"`, then `az ad app federated-credential create` using the returned `workloadIdentityFederationIssuer` and `workloadIdentityFederationSubject`, then `az role assignment create`.
- **D.** `az devops service-endpoint convert --azdo-subject sc://<org>/<project>/<name>` on a new, empty connection name.

**Answer: C.** For automation you must use `creationMode: Manual` and create each object in order: identity → service connection → federated credential (which needs the issuer and subject the connection returns) → role assignment. `creationMode: Automatic` isn't supported for non-user principals (B), and new connections use the Microsoft Entra issuer, so a hand-built `sc://` subject is wrong. `az devops service-endpoint azurerm create` only creates secret- or certificate-based connections (A). `convert` migrates an existing connection that uses the Azure DevOps issuer (D). [Source](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/automate-service-connections?view=azure-devops), [az devops service-endpoint](https://learn.microsoft.com/en-us/cli/azure/devops/service-endpoint?view=azure-cli-latest)

### Q3
The repository `contoso/web` was created on **20 November 2026**. A GitHub Actions job uses `environment: production` and `azure/login@v3` with OIDC. Login fails with `AADSTS700213: No matching federated identity record found`. The federated credential subject is `repo:contoso/web:environment:production`. What should you do?

- **A.** Change the job's permissions to `id-token: read`.
- **B.** Change the federated credential subject to the repo's immutable format, `repo:contoso@<owner-id>/web@<repo-id>:environment:production`, read from `GET /repos/contoso/web/actions/oidc/customization/sub`.
- **C.** Store `AZURE_CLIENT_ID` as a secret instead of a variable.
- **D.** Change the subject to `repo:contoso/web:ref:refs/heads/main`.

**Answer: B.** Repositories created after 15 July 2026 use immutable subject claims that include the owner and repository IDs (`repo:OWNER@OWNER-ID/REPO@REPO-ID:…`), so a name-only subject never matches. Because the job references an environment, the subject ends in `:environment:production`, not a branch ref (D). `id-token` only supports `write` or `none` (A). Whether the client ID is a secret or a variable doesn't affect subject matching (C). [Source](https://docs.github.com/en/actions/reference/security/oidc), [azure/login](https://github.com/Azure/login)

### Q4
A release workflow in `contoso/app` must push a version tag and open pull requests in **three other repositories** in the same organization, and those pushes must **trigger their CI workflows**. The credential must not depend on any employee's account and should be short-lived. What should you use?

- **A.** The workflow's `GITHUB_TOKEN` with `permissions: contents: write, pull-requests: write`.
- **B.** A personal access token (classic) of the release manager with the `repo` scope, stored as an organization secret.
- **C.** A GitHub App installed on the four repositories, with a token minted in the workflow by `actions/create-github-app-token@v3` using `repositories` and `permission-contents`/`permission-pull-requests`.
- **D.** A fine-grained PAT owned by a dedicated "bot" user account with a 366-day expiry.

**Answer: C.** A GitHub App acts as itself, isn't tied to a user or seat, and keeps working when people leave. Its installation tokens expire after one hour and can be narrowed to specific repositories and permissions. `GITHUB_TOKEN` (A) is limited to the workflow's own repository, and events it creates don't start new workflow runs (except `workflow_dispatch`/`repository_dispatch`). PATs (B, D) act as a user and are long-lived; GitHub recommends a GitHub App for long-lived integrations. [Source](https://docs.github.com/en/apps/creating-github-apps/about-creating-github-apps/deciding-when-to-build-a-github-app), [GITHUB_TOKEN](https://docs.github.com/en/actions/concepts/security/github_token), [installation tokens](https://docs.github.com/en/apps/creating-github-apps/authenticating-with-a-github-app/generating-an-installation-access-token-for-a-github-app)

### Q5
In Azure DevOps, contractors in team **Vendors** are members of the project's **Contributors** group. They must be able to read the `payments` repository but must never push to it, even if someone later adds them to other groups that allow contributing. Other repositories stay unchanged. They don't need Azure Test Plans. What should you do?

- **A.** Assign the Vendors users the **Stakeholder** access level.
- **B.** Remove the **Contribute** permission (set it to *Not set*) for Contributors on the `payments` repository.
- **C.** Add the Vendors team to a security group that has **Allow Read** and **Deny Contribute** on the `payments` repository (token `repoV2/<projectId>/<paymentsRepoId>`), and keep them on the **Basic** access level.
- **D.** Make the Vendors team administrators of their team so they can manage their own permissions.

**Answer: C.** Permissions are set per security namespace and token, and an explicit **Deny** from one group generally takes precedence over an **Allow** from other groups, so a later Allow can't override it. Setting the permission at the repository token leaves other repositories unchanged. Access levels control features, not per-repo rights: Stakeholder (A) would also remove Repos features they still need to read code, and Basic is enough without Test Plans. *Not set* (B) grants nothing, but any other group's Allow would still win, and it affects every contributor. Team administrators (D) manage team settings, which is the opposite of restricting them. [Source](https://learn.microsoft.com/en-us/azure/devops/organizations/security/about-permissions?view=azure-devops), [namespace reference](https://learn.microsoft.com/en-us/azure/devops/organizations/security/namespace-reference?view=azure-devops), [access levels](https://learn.microsoft.com/en-us/azure/devops/organizations/security/access-levels?view=azure-devops)
