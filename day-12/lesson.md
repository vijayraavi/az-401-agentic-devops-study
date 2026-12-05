# Day 12 (Sat 5 Dec 2026): Authentication and authorization: service principals vs managed identities, workload identity federation service connections, GitHub OIDC, GitHub Apps vs `GITHUB_TOKEN` vs PATs, and permissions, access levels and teams

**Domain 4: Design and implement a security and compliance plan (15–20%)**
Study-guide bullets covered today ([source](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/az-401)):
- *Design and implement authentication and authorization methods*
  - Choose between Microsoft Entra service principals and managed identities for Azure resources
  - Implement and manage GitHub authentication, including GitHub Apps, `GITHUB_TOKEN`, and personal access tokens
  - Implement and manage secretless authentication in Azure Pipelines and GitHub Actions
  - Implement and manage Azure DevOps service connections and personal access tokens
  - Design and implement permissions and access levels in Azure DevOps and GitHub
  - Configure projects in Azure DevOps (ADO) and GitHub, including ADO teams

Day 12 starts the security domain. Days 7, 10 and 11 used a WIF service connection and `azure/login` OIDC by following portal steps. Today you build both **by hand** so you know every moving part: the identity, its **federated credential** (issuer + subject + audience), the RBAC role, the pipeline/workflow that asks for a token, and who is allowed to use it. Then you look at the *other* credentials the exam asks about (GitHub Apps, `GITHUB_TOKEN`, fine-grained PATs, Azure DevOps PATs and Entra tokens) and at the permission model on both platforms ([PLAN.md](../PLAN.md)).

Time box: about 3 h (45 min concepts, about 1 h 50 min labs, 25 min cheat sheet + questions).
Lab assets reused from Days 1–11: the Entra-backed Azure DevOps organization and project **`az401-lab`** with its Azure Repos repo **`az401-lab`** (Day 1), the free Microsoft-hosted parallel job (Day 6), runtime parameters (Day 9), and the **public** GitHub repo **`vijayraavi/az401-lab-app`** with its **immutable** OIDC subject prefix (Day 10) ([Day 1](../day-01/lesson.md), [Day 9](../day-09/lesson.md), [Day 10](../day-10/lesson.md)).

> **Cost today (you run everything yourself; nothing was run against your Azure subscription, Azure DevOps org or GitHub repos).** The labs create only **resource groups, user-assigned managed identities, an app registration, federated credentials and role assignments**. None of these is billed: managed identities have no extra cost ([managed identities overview](https://learn.microsoft.com/en-us/entra/identity/managed-identities-azure-resources/overview)) and resource groups and Azure RBAC are free control-plane objects. No compute, storage or network resource is deployed. Pipelines use the Azure DevOps **free Microsoft-hosted job** (1,800 min/month) ([parallel jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/licensing/concurrent-jobs?view=azure-devops)), and standard GitHub-hosted runners are free in **public** repos ([Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions)). Expected total: **₹0**. Run the cleanup the same day anyway, so no unused identity keeps a role.

> **Note on the exam.** The study guide says most questions cover GA features, with preview features possible if commonly used ([study guide](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/az-401)). Today teaches **YAML pipelines only** and **WIF/OIDC only** (no client secrets for Azure). A **GitHub App** still needs a private key today, so that one secret is stored as an environment secret and the token it mints lasts one hour ([installation tokens](https://docs.github.com/en/apps/creating-github-apps/authenticating-with-a-github-app/generating-an-installation-access-token-for-a-github-app)). **Flexible federated identity credentials** are **preview** ([flexible FIC](https://learn.microsoft.com/en-us/entra/workload-id/workload-identities-flexible-federated-identity-credentials)); everything else in the labs is GA.

---

## 1. Concepts

### 1.1 Today's skills on one map

```mermaid
flowchart LR
    R["Day 12<br/>AuthN + AuthZ"]:::root
    R --> I["IDENTITIES<br/>service principal<br/>managed identity<br/>(system / user-assigned)"]:::id
    R --> W["SECRETLESS<br/>workload identity federation<br/>issuer · subject · audience"]:::wif
    R --> S["ADO SERVICE CONNECTIONS<br/>WIF (Entra issuer)<br/>roles · pipeline permissions"]:::sc
    R --> G["GITHUB OIDC<br/>azure/login@v3<br/>immutable sub · environments"]:::gh
    R --> T["GITHUB TOKENS<br/>GITHUB_TOKEN · GitHub App<br/>fine-grained / classic PAT"]:::tok
    R --> P["ADO TOKENS<br/>Entra tokens · org-scoped PAT<br/>global PATs retired"]:::pat
    R --> A["PERMISSIONS<br/>access levels · groups<br/>teams · repo roles"]:::perm
    R --> X["AGENTS<br/>Copilot cloud agent OIDC<br/>MCP auth · Foundry agent ID"]:::agent
    classDef root fill:#2d3436,stroke:#fdcb6e,stroke-width:3px,color:#ffffff
    classDef id fill:#0984e3,stroke:#074f8a,color:#ffffff
    classDef wif fill:#00b894,stroke:#006b56,color:#ffffff
    classDef sc fill:#6c5ce7,stroke:#3d2f9e,color:#ffffff
    classDef gh fill:#24292f,stroke:#8b949e,color:#ffffff
    classDef tok fill:#fdcb6e,stroke:#b38a1e,color:#2d3436
    classDef pat fill:#e17055,stroke:#8a3b26,color:#ffffff
    classDef perm fill:#e84393,stroke:#8e1f58,color:#ffffff
    classDef agent fill:#00cec9,stroke:#008080,color:#2d3436
```

### 1.2 Service principal vs managed identity: which one?

| | Service principal (app registration) | Managed identity |
|---|---|---|
| What it is | The local representation of an application in a Microsoft Entra tenant; an app registration has an **application object** and a **service principal object** | A special type of service principal whose credentials **Azure manages** |
| Credential | **Federated identity credential** (when the platform supports it), a certificate, or a client secret you store and rotate | None for you to hold. For external workloads (pipelines, GitHub) you add a **federated credential** to a **user-assigned** identity |
| Lifecycle | Independent of any Azure resource; can be multitenant | **System-assigned**: tied to one resource, deleted with it. **User-assigned**: a standalone Azure resource, reusable on many resources |
| Best for | Workloads outside Azure, or that need a portable/multitenant identity | Workloads hosted on Azure; also a good choice for pipelines when you can't create app registrations |
| Who can create it | Entra permission to register apps (*App registration delegation* or the **Application Developer** role) | **Managed Identity Contributor** on the resource group; no Entra directory role needed |

Sources: [SP and MI for Azure DevOps](https://learn.microsoft.com/en-us/azure/devops/integrate/get-started/authentication/service-principal-managed-identity?view=azure-devops), [managed identities overview](https://learn.microsoft.com/en-us/entra/identity/managed-identities-azure-resources/overview), [automate WIF service connections](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/automate-service-connections?view=azure-devops), [manual WIF service connection](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/configure-workload-identity?view=azure-devops).

Microsoft's guidance in one line: **prefer a managed identity for an Azure-hosted workload; for a service principal, prefer workload identity federation or a certificate over a client secret** ([SP and MI for Azure DevOps](https://learn.microsoft.com/en-us/azure/devops/integrate/get-started/authentication/service-principal-managed-identity?view=azure-devops)). For a WIF service connection, the managed identity option "is useful if you don't have permissions to create service principals or if you're using a different Microsoft Entra tenant than your Azure DevOps user" ([manual WIF service connection](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/configure-workload-identity?view=azure-devops)).

```mermaid
flowchart TD
    Q1{"Where does the code run?"}:::q
    Q1 -->|"On an Azure resource<br/>(App Service, Functions, VM, AKS, Container Apps)"| MI1["Managed identity<br/>system-assigned = 1 resource<br/>user-assigned = shared / pre-created"]:::mi
    Q1 -->|"Outside Azure<br/>(Azure Pipelines, GitHub Actions, other cloud)"| Q2{"Can you create<br/>app registrations?"}:::q
    Q2 -->|"Yes"| SP["App registration + service principal<br/>+ federated credential (no secret)"]:::sp
    Q2 -->|"No / different tenant"| MI2["User-assigned managed identity<br/>+ federated credential"]:::mi
    SP --> R["Assign the smallest Azure RBAC role<br/>at the smallest scope (RG / resource)"]:::rbac
    MI1 --> R
    MI2 --> R
    X["Client secret"]:::bad -. "only if nothing else works;<br/>store + rotate it" .-> SP
    classDef q fill:#fdcb6e,stroke:#b38a1e,color:#2d3436
    classDef mi fill:#00b894,stroke:#006b56,color:#ffffff
    classDef sp fill:#0984e3,stroke:#074f8a,color:#ffffff
    classDef rbac fill:#6c5ce7,stroke:#3d2f9e,color:#ffffff
    classDef bad fill:#d63031,stroke:#7f1d1d,color:#ffffff
```

**Exam angle:** an object ID trap. An app registration has an application (client) ID, an application *object* ID and a service principal *object* ID. Role assignments and Azure DevOps user entries need the **service principal's object ID** (Enterprise applications), not the application object's ID ([SP and MI for Azure DevOps](https://learn.microsoft.com/en-us/azure/devops/integrate/get-started/authentication/service-principal-managed-identity?view=azure-devops)). A WIF service connection takes the **app (client) ID** ([automate WIF service connections](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/automate-service-connections?view=azure-devops)).

### 1.3 Workload identity federation: how a pipeline gets an Azure token with no secret

A **federated identity credential (FIC)** on an app registration or user-assigned managed identity says: "trust tokens from **this issuer**, with **this subject**, for **this audience**". The pipeline or workflow gets a short-lived OIDC token from its own platform and exchanges it with Microsoft Entra for an Azure access token ([workload identity federation](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation), [create a trust (app)](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation-create-trust), [create a trust (UAMI)](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation-create-trust-user-assigned-managed-identity)).

```mermaid
flowchart LR
    subgraph ADO["Azure Pipelines job"]
      A1["AzureCLI@2 with a<br/>WIF service connection"]:::ado
    end
    subgraph GH["GitHub Actions job"]
      G1["azure/login@v3<br/>permissions: id-token: write"]:::gh
    end
    A1 -->|"1 OIDC token<br/>iss = login.microsoftonline.com/TENANT/v2.0<br/>sub = from the service connection"| E
    G1 -->|"1 OIDC token<br/>iss = token.actions.githubusercontent.com<br/>sub = repo:OWNER@ID/REPO@ID:environment:NAME"| E
    E{"Microsoft Entra ID<br/>match FIC: issuer + subject<br/>+ aud api://AzureADTokenExchange"}:::entra
    E -->|"2 Azure access token<br/>(short-lived)"| Z["Azure Resource Manager<br/>Azure RBAC decides what it can do"]:::az
    E -. "no match → AADSTS700213" .-> F["Sign-in fails"]:::bad
    classDef ado fill:#0078d4,stroke:#004e8c,color:#ffffff
    classDef gh fill:#24292f,stroke:#8b949e,color:#ffffff
    classDef entra fill:#fdcb6e,stroke:#b38a1e,color:#2d3436
    classDef az fill:#00b894,stroke:#006b56,color:#ffffff
    classDef bad fill:#d63031,stroke:#7f1d1d,color:#ffffff
```

| FIC field | Azure DevOps service connection | GitHub Actions |
|---|---|---|
| Issuer | **Microsoft Entra issuer** `https://login.microsoftonline.com/<tenant id>/v2.0` (default for new connections). The old Azure DevOps issuer `https://vstoken.dev.azure.com/<org id>` is deprecated and **retires 1 July 2027** | `https://token.actions.githubusercontent.com` |
| Subject | Generated by Azure DevOps; read it from the service connection (`workloadIdentityFederationSubject`). With the old issuer it was `sc://<org>/<project>/<service connection>` | `repo:OWNER@OWNER_ID/REPO@REPO_ID:` + `environment:NAME`, `ref:refs/heads/BRANCH`, `pull_request`, … (immutable format for repos created after 15 Jul 2026) |
| Audience | `api://AzureADTokenExchange` | `api://AzureADTokenExchange` (azure/login's default) |

Sources: [connect to Azure](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/connect-to-azure?view=azure-devops), [automate WIF service connections](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/automate-service-connections?view=azure-devops), [troubleshoot WIF](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/troubleshoot-workload-identity?view=azure-devops), [GitHub OIDC reference](https://docs.github.com/en/actions/reference/security/oidc), [azure/login](https://github.com/Azure/login).

Limits and options worth knowing:
- **20 federated identity credentials** per application or user-assigned managed identity. One per GitHub branch/environment adds up quickly ([flexible FIC](https://learn.microsoft.com/en-us/entra/workload-id/workload-identities-flexible-federated-identity-credentials)).
- **Flexible federated identity credentials (preview)** use a `claimsMatchingExpression` (for example `claims['sub'] matches 'repo:contoso/app:ref:refs/heads/*'`) instead of one exact subject. Supported for GitHub, GitLab and Terraform Cloud tokens, on applications and user-assigned identities ([flexible FIC](https://learn.microsoft.com/en-us/entra/workload-id/workload-identities-flexible-federated-identity-credentials)). Azure CLI 2.94 shows preview `--claims-matching-expression-value/--claims-matching-expression-version` flags on `az identity federated-credential create` ([az identity federated-credential](https://learn.microsoft.com/en-us/cli/azure/identity/federated-credential?view=azure-cli-latest)).
- `AADSTS700213: No matching federated identity record found` = issuer or subject mismatch, often after renaming an org, project, service connection, repo or environment ([troubleshoot WIF](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/troubleshoot-workload-identity?view=azure-devops), [azure/login](https://github.com/Azure/login)).

### 1.4 Azure DevOps service connections

**Recommended:** an **Azure Resource Manager** service connection using **workload identity federation**, with either an **app registration** or a **managed identity**. "Workload identity federation eliminates the need for secrets and secret management." Secret-based app registrations, agent-assigned managed identity and publish profiles remain only "for backwards compatibility and edge cases" ([connect to Azure](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/connect-to-azure?view=azure-devops)).

| Topic | What to know | Source |
|---|---|---|
| Ways to create | Portal **App registration (automatic)** (you need **Owner** on the subscription); **existing user-assigned managed identity**; **App registration or managed identity (manual)** with *Keep as draft* → add FIC → *Finish setup* | [connect to Azure](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/connect-to-azure?view=azure-devops), [manual setup](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/configure-workload-identity?view=azure-devops) |
| Automation order | identity → service connection (`"creationMode": "Manual"`, `"scheme": "WorkloadIdentityFederation"`) → FIC (uses the connection's issuer + subject) → role assignment. `creationMode: Automatic` isn't supported for non-user principals | [automate WIF service connections](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/automate-service-connections?view=azure-devops) |
| CLI | `az devops service-endpoint create --service-endpoint-configuration file.json` (any type, including WIF). `az devops service-endpoint azurerm create` only takes a **secret or certificate**, so don't use it for WIF. `az devops service-endpoint convert --azdo-subject sc://org/project/name` sends the migration request for a connection on the old issuer. The azure-devops extension needs Azure CLI **2.92.0+** | [az devops service-endpoint](https://learn.microsoft.com/en-us/cli/azure/devops/service-endpoint?view=azure-cli-latest), [azurerm create](https://learn.microsoft.com/en-us/cli/azure/devops/service-endpoint/azurerm?view=azure-cli-latest) |
| Issuer change | New WIF connections use the **Microsoft Entra issuer**; connections on `vstoken.dev.azure.com` are flagged and must be **converted** before **1 July 2027** (single-tenant apps and managed identities, public cloud) | [connect to Azure](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/connect-to-azure?view=azure-devops), [manual setup](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/configure-workload-identity?view=azure-devops) |
| Who can use it | Roles per connection: **Reader**, **User** (use in pipelines), **Creator** (project-level only), **Administrator**. Defaults: *Endpoint Administrators* = Administrator, *Endpoint Creators* = Creator; the creator becomes Administrator | [pipeline security](https://learn.microsoft.com/en-us/azure/devops/pipelines/policies/permissions?view=azure-devops) |
| Which pipelines | Don't tick **Grant access permission to all pipelines**; authorize each pipeline (portal *Permit*, or REST **Pipeline Permissions – Update**). Add **approvals and checks** to the connection for production | [manual setup](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/configure-workload-identity?view=azure-devops), [Pipeline Permissions REST](https://learn.microsoft.com/en-us/rest/api/azure/devops/approvalsandchecks/pipeline-permissions/update-pipeline-permisions-for-resource?view=azure-devops-rest-7.1) |
| Idle connections | Azure Pipelines **might automatically disable** ARM connections unused for **100 days**; re-enable in Project settings → Service connections (logged in the Audit log) | [connect to Azure](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/connect-to-azure?view=azure-devops) |
| Using it in YAML | `AzureCLI@2` `azureSubscription: <connection>`; `addSpnToEnvironment: true` exposes `servicePrincipalId`, `tenantId` and (for WIF) `idToken` to the script | [AzureCLI@2](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/azure-cli-v2?view=azure-pipelines) |
| Azure DevOps itself | An **Azure DevOps service connection** lets pipelines call Azure DevOps (repos/feeds/REST in other orgs) with a service principal or managed identity through WIF, **without PATs** | [Azure DevOps service connection](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/add-devops-entra-service-connection?view=azure-devops) |

Permissions are split: editing the service connection needs Azure DevOps rights; adding the FIC needs **Managed Identity Federated Credential Contributor**/**Managed Identity Contributor** (UAMI) or app **Owner** (app registration); granting the role needs Azure rights to assign it ([manual setup](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/configure-workload-identity?view=azure-devops)). Creating role assignments needs **User Access Administrator** or **Role Based Access Control Administrator** or higher ([automate WIF service connections](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/automate-service-connections?view=azure-devops)).

### 1.5 GitHub Actions OIDC to Azure

- The job needs `permissions: id-token: write` to request the OIDC token. Setting any permission sets every unlisted one to `none`, so also add `contents: read` if you check out code ([workflow syntax: permissions](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax)).
- `azure/login@v3` is the supported major version (v2 = maintenance mode, security fixes only; v1 = end of life). v3.1.0 is the latest release (published 10 Sep 2026 UTC). The action publishes **immutable releases**; pin `@v3` for updates or a full commit SHA for reproducibility. `mask-client-id` (default `true`) masks the client ID in logs ([azure/login](https://github.com/Azure/login), [releases](https://github.com/Azure/login/releases)).
- Pass `client-id`, `tenant-id`, `subscription-id` (they are **identifiers, not secrets**; store them as variables or secrets). Microsoft Learn recommends **environment secrets** in public repos, because a job can't read them until required reviewers approve ([OIDC with Azure (Learn)](https://learn.microsoft.com/en-us/azure/developer/github/connect-from-azure-openid-connect)).
- **Subject claim** = what the FIC must match. A job that references an `environment` gets `…:environment:NAME`; otherwise `…:ref:refs/heads/BRANCH`, `…:ref:refs/tags/TAG` or `…:pull_request` ([GitHub OIDC reference](https://docs.github.com/en/actions/reference/security/oidc)).
- **Immutable subject claims:** repositories **created after 15 July 2026** use `repo:OWNER@OWNER-ID/REPO@REPO-ID:…` (e.g. `repo:octo-org@123456/octo-repo@456789:ref:refs/heads/main`). Older repos keep `repo:OWNER/REPO:…` unless they **opt in** (org or repo level, UI or REST); renames and transfers after 15 July 2026 also switch. Not on GitHub Enterprise Server. You can't remove the IDs even with `include_claim_keys` customisation ([GitHub OIDC reference](https://docs.github.com/en/actions/reference/security/oidc), [changelog](https://github.blog/changelog/2026-04-23-immutable-subject-claims-for-github-actions-oidc-tokens/)). Read your repo's prefix with `GET /repos/{owner}/{repo}/actions/oidc/customization/sub` ([REST: OIDC](https://docs.github.com/en/rest/actions/oidc)). For `vijayraavi/az401-lab-app` (created 26 Nov 2026 IST) it reads `repo:vijayraavi@11045643/az401-lab-app@1473385359` (checked 5 Dec 2026).
- OIDC also now works for **Dependabot and code scanning** to reach private registries ([changelog](https://github.blog/changelog/2026-05-19-expanded-oidc-support-for-dependabot-and-code-scanning/)), and OIDC tokens can include **repository custom properties** as claims ([changelog](https://github.blog/changelog/2026-03-12-actions-oidc-tokens-now-support-repository-custom-properties/)).

### 1.6 GitHub: `GITHUB_TOKEN` vs GitHub App vs PATs

| | `GITHUB_TOKEN` | GitHub App installation token | Fine-grained PAT | PAT (classic) |
|---|---|---|---|---|
| Who it acts as | The workflow (an installation token for the repo) | The **app** (bot), not a user; doesn't use a seat; keeps working when people leave | **A user** | **A user** |
| Lifetime | Job end, max 6 h on GitHub-hosted runners (refresh ≤ 24 h on self-hosted) | **1 hour** | You choose 1–366 days (or none, unless a policy blocks it); unused tokens are removed after a year | Same; covers all repos you can access |
| Scope | This repo; per-job `permissions:` | Repos the installer selected; you can narrow per token (`permission-<name>`, `repositories`) | One owner (user/org), selected repos, fine-grained permissions; orgs can require approval | Broad scopes over **all** your repos and orgs |
| Cross-repo / triggers other workflows | No / events it creates don't start new runs (except `workflow_dispatch`/`repository_dispatch`; PR events start runs needing approval) | Yes / yes | Yes / yes | Yes / yes |
| Use when | Default for anything in the same repo | Cross-repo or org automation, long-lived integrations, higher rate limits | Short-lived scripts, API testing | Only the gaps fine-grained PATs can't cover yet (e.g. Packages, outside-collaborator access) |

Sources: [GITHUB_TOKEN](https://docs.github.com/en/actions/concepts/security/github_token), [when to build a GitHub App](https://docs.github.com/en/apps/creating-github-apps/about-creating-github-apps/deciding-when-to-build-a-github-app), [installation tokens](https://docs.github.com/en/apps/creating-github-apps/authenticating-with-a-github-app/generating-an-installation-access-token-for-a-github-app), [managing PATs](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens).

`GITHUB_TOKEN` hardening ([workflow syntax: permissions](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax), [REST: Actions permissions](https://docs.github.com/en/rest/actions/permissions)):
- Set the repo/org default to **read** (`default_workflow_permissions: read`), then grant per workflow/job: `permissions: {}` (none), `read-all`, or a list such as `contents: read`, `id-token: write`, `issues: write`.
- Permission keys include `actions`, `artifact-metadata`, `attestations`, `checks`, `code-quality`, `contents`, `copilot-requests` (write/none), `deployments`, `discussions`, `id-token` (write/none), `issues`, `packages`, `pages`, `pull-requests`, `security-events`, `statuses`, `vulnerability-alerts` (read/none).
- `pull_request_target` gets a read/write token even from forks, so treat it with care. Workflows from forks get read-only tokens unless an admin enables *Send write tokens to workflows from pull requests*.
- New: `copilot-requests: write` lets **Copilot CLI** and **GitHub Agentic Workflows** run with `GITHUB_TOKEN` instead of a PAT, billed to the org (org-owned repos, policy enabled) ([Copilot CLI changelog](https://github.blog/changelog/2026-07-02-copilot-cli-no-longer-needs-a-personal-access-token-in-github-actions/), [agentic workflows changelog](https://github.blog/changelog/2026-06-11-agentic-workflows-no-longer-need-a-personal-access-token/)).

```mermaid
flowchart TD
    S{"What does the automation need?"}:::q
    S -->|"Same repo, inside a workflow"| T["GITHUB_TOKEN<br/>least privilege via permissions:"]:::ok
    S -->|"Azure / cloud resources"| O["OIDC (id-token: write)<br/>+ federated credential"]:::ok
    S -->|"Other repos / org-wide / must trigger workflows"| A["GitHub App<br/>actions/create-github-app-token@v3<br/>1-hour token, narrowed permissions"]:::app
    S -->|"A person's quick script / API test"| F["Fine-grained PAT<br/>one owner, selected repos, short expiry"]:::pat
    F -. "only if a gap remains" .-> C["PAT (classic)<br/>broad scopes: avoid"]:::bad
    classDef q fill:#fdcb6e,stroke:#b38a1e,color:#2d3436
    classDef ok fill:#00b894,stroke:#006b56,color:#ffffff
    classDef app fill:#6c5ce7,stroke:#3d2f9e,color:#ffffff
    classDef pat fill:#0984e3,stroke:#074f8a,color:#ffffff
    classDef bad fill:#d63031,stroke:#7f1d1d,color:#ffffff
```

GitHub App details for the exam and the lab:
- In a workflow, mint the token with `actions/create-github-app-token@v3` (v3.4.0 on 18 Nov 2026 UTC): `client-id` (recommended over the legacy `app-id`), `private-key`, optional `owner`, `repositories`, `permission-<name>`. By default the token inherits **all** installation permissions, so list only what you need. The token is revoked in the action's post step unless `skip-token-revoke: true` ([actions/create-github-app-token](https://github.com/actions/create-github-app-token), [app auth in Actions](https://docs.github.com/en/apps/creating-github-apps/authenticating-with-a-github-app/making-authenticated-api-requests-with-a-github-app-in-a-github-actions-workflow)).
- Installation tokens are now **stateless** `ghs_APPID_JWT` tokens (~520 characters, not 40); permissions, repo scoping and the **one-hour** expiry are unchanged ([changelog](https://github.blog/changelog/2026-10-02-stateless-github-app-installation-tokens-rolled-out/)).
- New least-privilege permissions `repository_creation: write` and `installation_repositories: write` exist for apps and fine-grained PATs ([changelog](https://github.blog/changelog/2026-10-13-github-app-improvements-for-least-privilege-and-management/)).
- From **5 Jan 2027**, new GitHub Apps and OAuth apps can only issue **expiring user tokens** (8 hours + refresh token) ([changelog](https://github.blog/changelog/2026-12-04-require-expiring-user-tokens-for-new-github-apps-and-oauth-apps-ga-ga/)).

### 1.7 Azure DevOps: PATs, Microsoft Entra tokens and the job access token

| Topic | What to know | Source |
|---|---|---|
| Preferred | **Microsoft Entra tokens**, managed identities or service principals for apps and automation. PAT only if a tool can't do Entra auth: **organization-scoped**, minimum scopes, shortest lifetime | [use PATs](https://learn.microsoft.com/en-us/azure/devops/organizations/accounts/use-personal-access-tokens-to-authenticate?view=azure-devops) |
| Entra token from CLI | `az account get-access-token --resource 499b84ac-1321-427f-aa17-267ca6975798` (the Azure DevOps resource ID). Or `az rest --resource 499b84ac-…` | [Entra tokens with CLI](https://learn.microsoft.com/en-us/azure/devops/cli/entra-tokens?view=azure-devops) |
| Global PATs | Creation and regeneration blocked since **15 Mar 2026**. The original plan stopped existing global PATs on 1 Dec 2026 ([Sprint 270](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/sprint-270-update)); the current PAT page says they **stop working on 27 Jan 2027** | [use PATs](https://learn.microsoft.com/en-us/azure/devops/organizations/accounts/use-personal-access-tokens-to-authenticate?view=azure-devops) |
| PAT policies | Tenant (Azure DevOps Administrator): restrict **global** PATs, restrict **full-scoped** PATs, **maximum lifespan**, **auto-revoke leaked PATs** (on by default; PATs pushed to public GitHub repos are revoked). Org (Project Collection Administrator, Entra-backed orgs): **Restrict PAT creation** with allow list and a *packaging scope only* option. Use groups in allow lists | [PAT policies](https://learn.microsoft.com/en-us/azure/devops/organizations/accounts/manage-pats-with-policies-for-administrators?view=azure-devops) |
| Inactivity | In Entra-backed orgs, sign in with a new PAT within **90 days** or it becomes inactive | [use PATs](https://learn.microsoft.com/en-us/azure/devops/organizations/accounts/use-personal-access-tokens-to-authenticate?view=azure-devops) |
| Service principals as users | Add the SP/MI to the org (Project Collection Administrators, or project/team admins if the invitation policy allows), give it an **access level** and permissions; then it gets Entra tokens, no PAT | [SP and MI for Azure DevOps](https://learn.microsoft.com/en-us/azure/devops/integrate/get-started/authentication/service-principal-managed-identity?view=azure-devops) |
| Job access token | `$(System.AccessToken)` runs as *Project Build Service* (or *Project Collection Build Service*). Turn on **Limit job authorization scope to current project** (non-release and release) and **Protect access to repositories in YAML pipelines** | [job access tokens](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/access-tokens?view=azure-devops) |
| Legacy OAuth | Azure DevOps OAuth is deprecated; no new app registrations since April 2025. Use Microsoft Entra ID OAuth | [Entra auth for Azure DevOps](https://learn.microsoft.com/en-us/azure/devops/integrate/get-started/authentication/entra?view=azure-devops) |

### 1.8 Permissions, access levels and teams

**Azure DevOps** has two independent layers. **Access level** = which features you can see (licence). **Security group membership and permissions** = what you can do ([access levels](https://learn.microsoft.com/en-us/azure/devops/organizations/security/access-levels?view=azure-devops), [default permissions](https://learn.microsoft.com/en-us/azure/devops/organizations/security/permissions-access?view=azure-devops)).

```mermaid
flowchart TB
    U["User / service principal / managed identity"]:::u
    U --> L["ACCESS LEVEL (features)<br/>Stakeholder (free, unlimited) · Basic<br/>Basic + Test Plans · Visual Studio subscriber<br/>GitHub Enterprise users get Basic"]:::lvl
    U --> G["SECURITY GROUPS (permissions)<br/>Project: Readers · Contributors · Project Administrators<br/>Build Administrators · Endpoint Admins/Creators<br/>Org: Project Collection Administrators"]:::grp
    U --> T["TEAMS<br/>each team is also a group<br/>own backlog, boards, dashboards<br/>team administrators"]:::team
    T --> G
    G --> P["PERMISSION STATES<br/>Allow · Deny · Allow/Deny (inherited)<br/>Not set = no grant"]:::perm
    P --> E{"Effective result<br/>Deny from any group generally wins<br/>explicit child setting replaces inherited value"}:::eff
    L --> E
    classDef u fill:#2d3436,stroke:#fdcb6e,color:#ffffff
    classDef lvl fill:#0984e3,stroke:#074f8a,color:#ffffff
    classDef grp fill:#6c5ce7,stroke:#3d2f9e,color:#ffffff
    classDef team fill:#00b894,stroke:#006b56,color:#ffffff
    classDef perm fill:#e84393,stroke:#8e1f58,color:#ffffff
    classDef eff fill:#fdcb6e,stroke:#b38a1e,color:#2d3436
```

- **Basic + Contributors** gives most users what they need; **Stakeholder** is free and unlimited, with limited access to private projects. Assign **Visual Studio Subscriber** when someone has a subscription, so you aren't charged Basic before they sign in ([access levels](https://learn.microsoft.com/en-us/azure/devops/organizations/security/access-levels?view=azure-devops)).
- **Public projects are retired.** Existing public projects convert to private starting in 2027 ([access levels](https://learn.microsoft.com/en-us/azure/devops/organizations/security/access-levels?view=azure-devops)).
- Inheritance: **Deny** generally beats **Allow** across groups at the same scope. **Not set** neither grants nor denies. An explicit setting on a child object (for example one repo) replaces the inherited value for that identity ([about permissions](https://learn.microsoft.com/en-us/azure/devops/organizations/security/about-permissions?view=azure-devops)).
- **Teams:** each new project has a default team named after the project. Creating a team needs **Project Administrators**; adding members/configuring needs **team administrator** or Project Administrators. CLI: `az devops team create|list|list-member|update` ([add teams](https://learn.microsoft.com/en-us/azure/devops/organizations/settings/add-teams?view=azure-devops), [az devops team](https://learn.microsoft.com/en-us/cli/azure/devops/team?view=azure-cli-latest)).
- **CLI for groups and permissions:** `az devops security group create|list|membership add`, `az devops security permission namespace list|show`, `list`, `show`, `update --allow-bit/--deny-bit [--merge]`, `reset`, `reset-all`. `--subject` = user email or **group descriptor** ([az devops security group](https://learn.microsoft.com/en-us/cli/azure/devops/security/group?view=azure-cli-latest), [az devops security permission](https://learn.microsoft.com/en-us/cli/azure/devops/security/permission?view=azure-cli-latest)). Git Repositories namespace ID `2e9eb7ed-3c0a-47d4-87c1-0ffdd275fd87`, token `repoV2/PROJECT_ID/REPO_ID`; ServiceEndpoints namespace `49b48001-ca20-4adc-8111-5b60c903a50c` (Use, Administer, Create, ViewAuthorization, ViewEndpoint) ([namespace reference](https://learn.microsoft.com/en-us/azure/devops/organizations/security/namespace-reference?view=azure-devops)).
- Users: `az devops user add --email-id … --license-type {advanced, earlyAdopter, express, professional, stakeholder}`, `az devops user update`, `az devops user list` ([az devops user](https://learn.microsoft.com/en-us/cli/azure/devops/user?view=azure-cli-latest)).

**GitHub:**
- Organization repositories have five roles: **Read, Triage, Write, Maintain, Admin** (plus custom roles on Enterprise Cloud) ([repository roles](https://docs.github.com/en/organizations/managing-user-access-to-your-organizations-repositories/managing-repository-roles/repository-roles-for-an-organization)).
- A **personal-account** repo (like `vijayraavi/az401-lab-app`) has only the **owner** and **collaborators** ([personal repo permissions](https://docs.github.com/en/account-and-profile/reference/permission-levels-for-a-personal-account-repository)).
- **Environments** add deployment protection rules (required reviewers, wait timers, branch/tag rules) and environment-only secrets/variables. They're available in **public** repos on all current plans; on GitHub **Free** you can configure environments only in public repos (Pro/Team for private repos). In a personal-account repo only the **owner** can configure environments ([manage environments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)).

### 1.9 Agents and identity: Copilot cloud agent, MCP servers and Microsoft Foundry

- **Copilot cloud agent + Azure:** to let the agent use the Azure DevOps MCP server (or Azure), add an `azure/login` step to `.github/workflows/copilot-setup-steps.yml` with `permissions: id-token: write` and `environment: copilot`. So the FIC subject is `…:environment:copilot`. This applies when Copilot runs on GitHub Actions, not in a cloud sandbox ([extend cloud agent with MCP](https://docs.github.com/en/copilot/how-tos/use-copilot-agents/coding-agent/extend-coding-agent-with-mcp)).
- MCP secrets for the cloud agent must be **Agents** secrets/variables named `COPILOT_MCP_…`. Cloud agent and Copilot code review **don't support remote MCP servers that use OAuth** (repo settings/custom agents). The GitHub MCP server and Playwright MCP server are on by default. The agent uses MCP tools **without asking for approval**, so configure least-privilege credentials ([extend cloud agent with MCP](https://docs.github.com/en/copilot/how-tos/use-copilot-agents/coding-agent/extend-coding-agent-with-mcp)).
- **Azure DevOps remote MCP Server** authenticates with **Microsoft Entra ID (OAuth)** only and needs an Entra-backed org. The local server also accepts a PAT ([remote MCP Server](https://learn.microsoft.com/en-us/azure/devops/mcp-server/remote-mcp-server?view=azure-devops)).
- **Microsoft Foundry agents** get a Microsoft Entra **agent identity** (a specialised identity type for AI agents), provisioned under an **agent identity blueprint**. Grant it Azure RBAC with least privilege, the same way you would a managed identity ([Foundry agent identity](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/agent-identity)).

```yaml
# .github/workflows/copilot-setup-steps.yml: give Copilot cloud agent an Azure sign-in via OIDC (no secret).
on:
  workflow_dispatch:
permissions:
  id-token: write
  contents: read
jobs:
  copilot-setup-steps:
    runs-on: ubuntu-latest
    # The environment name puts ":environment:copilot" in the OIDC subject; create a FIC for it.
    environment: copilot
    permissions:
      id-token: write
      contents: read
    steps:
      # Same action as Lab B; IDs come from the copilot environment's variables.
      - name: Azure login
        uses: azure/login@v3
        with:
          client-id: ${{ vars.AZURE_CLIENT_ID }}
          tenant-id: ${{ vars.AZURE_TENANT_ID }}
          allow-no-subscriptions: true
```

### 1.10 What changed recently (teach current features only)

| When (IST) | Change | Source |
|---|---|---|
| 15 Mar 2026 | Azure DevOps: global PAT creation/regeneration blocked; existing global PATs stop on **27 Jan 2027** (current docs) | [Sprint 270](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/sprint-270-update), [use PATs](https://learn.microsoft.com/en-us/azure/devops/organizations/accounts/use-personal-access-tokens-to-authenticate?view=azure-devops) |
| 23 Apr 2026 → 15 Jul 2026 | GitHub OIDC **immutable subject claims**; default for repos created after 15 Jul 2026 | [changelog](https://github.blog/changelog/2026-04-23-immutable-subject-claims-for-github-actions-oidc-tokens/), [OIDC reference](https://docs.github.com/en/actions/reference/security/oidc) |
| 11 Jun / 2 Jul 2026 | Agentic workflows and Copilot CLI can use `GITHUB_TOKEN` (`copilot-requests: write`) instead of PATs | [changelog](https://github.blog/changelog/2026-06-11-agentic-workflows-no-longer-need-a-personal-access-token/), [changelog](https://github.blog/changelog/2026-07-02-copilot-cli-no-longer-needs-a-personal-access-token-in-github-actions/) |
| Aug–Sep 2026 | `azure/login@v3` (v3.1.0 on 10 Sep 2026 UTC); v2 maintenance only | [azure/login](https://github.com/Azure/login) |
| 2 Oct 2026 | Stateless GitHub App installation tokens (`ghs_APPID_JWT`) | [changelog](https://github.blog/changelog/2026-10-02-stateless-github-app-installation-tokens-rolled-out/) |
| 13 Oct 2026 | GitHub App/fine-grained PAT least-privilege permissions (`repository_creation`, `installation_repositories`) | [changelog](https://github.blog/changelog/2026-10-13-github-app-improvements-for-least-privilege-and-management/) |
| Now → 1 Jul 2027 | Azure DevOps WIF: Microsoft Entra issuer default; Azure DevOps issuer retires 1 Jul 2027 (roadmap 2027 Q2) | [connect to Azure](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/connect-to-azure?view=azure-devops), [roadmap](https://learn.microsoft.com/en-us/azure/devops/release-notes/features-timeline?view=azure-devops) |
| 5 Jan 2027 | New GitHub Apps/OAuth apps: expiring user tokens only | [changelog](https://github.blog/changelog/2026-12-04-require-expiring-user-tokens-for-new-github-apps-and-oauth-apps-ga-ga/) |
| 2027 | Azure DevOps public projects convert to private | [access levels](https://learn.microsoft.com/en-us/azure/devops/organizations/security/access-levels?view=azure-devops) |

---
## 2. Hands-on labs (about 1 h 50 min, ₹0 Azure spend)

| Lab | What you build | Where | Cost |
|---|---|---|---|
| A | WIF **ARM service connection built with the CLI** (app registration, or user-assigned managed identity as the option): identity → service connection (`creationMode: Manual`) → federated credential → **Reader** on one resource group → per-pipeline authorization via REST → YAML pipeline with `AzureCLI@2` (proves a write is blocked) and the job access token. Then a **team**, a **security group**, a repo-level **Deny** with `az devops security`, access levels and PAT policies | Azure DevOps + Azure | ₹0 |
| B | **User-assigned managed identity + environment-scoped federated credential** (immutable subject), `azure/login@v3` with OIDC, repo default `GITHUB_TOKEN` = read, per-job `permissions:`, a **GitHub App** token vs `GITHUB_TOKEN`, and a **fine-grained PAT** comparison | GitHub + Azure | ₹0 |

```mermaid
flowchart LR
    subgraph LA["Lab A · Azure DevOps"]
      A1["1 RG + IDs"]:::a --> A2["2 identity<br/>app reg OR UAMI"]:::a --> A3["3 service connection<br/>creationMode Manual"]:::a --> A4["4 federated credential<br/>issuer + subject"]:::a --> A5["5 Reader on RG"]:::a --> A6["6-7 YAML + authorize<br/>pipeline + run"]:::a --> A8["8 team · group<br/>Deny · access levels"]:::a
    end
    subgraph LB["Lab B · GitHub"]
      B1["1 RG + UAMI<br/>+ Reader"]:::b --> B2["2 environment +<br/>FIC (immutable sub)"]:::b --> B3["3 env variables<br/>default token = read"]:::b --> B4["4 GitHub App +<br/>env secret"]:::b --> B5["5 workflow: OIDC ·<br/>GITHUB_TOKEN · App"]:::b --> B6["6 fine-grained<br/>PAT compare"]:::b
    end
    classDef a fill:#0078d4,stroke:#004e8c,color:#ffffff
    classDef b fill:#24292f,stroke:#8b949e,color:#ffffff
```

How to read the commands: every shell block comes in a **PowerShell 7 (pwsh)** and an **Ubuntu (bash)** version, unless it's marked *works in both*. Each command has a comment line above it. YAML is shown once (it's the same on both). Run the blocks in order in **one** shell session, because later steps use the environment variables that earlier steps set.

---

### Lab A: Azure DevOps: WIF service connection with the CLI, a least-privilege pipeline, teams and permissions (60 min, ₹0)

#### Lab A prerequisites

**Accounts and plans**

| Item | Needed for |
|---|---|
| Azure subscription (your MCT subscription; ₹8,000/month limit, today ₹0) | Identity, role assignment |
| Microsoft Entra tenant that backs your Azure DevOps org (Day 1) | WIF uses the Entra issuer; Entra tokens for REST |
| Azure DevOps org with project `az401-lab` and Azure Repos repo `az401-lab` (Day 1), free Microsoft-hosted job (Day 6) | Service connection, pipeline, team, group |

**Tools and minimum versions**

| Tool | Minimum | Why |
|---|---|---|
| PowerShell | 7.4 (Windows) | `pwsh` commands |
| Azure CLI | **2.92.0** (the `azure-devops` extension needs it; 2.94.0 is current) | `az devops …`, `az ad …`, `az identity …` |
| `azure-devops` extension | 1.0.x (auto-installs) | `az devops service-endpoint create`, `az devops security …` |
| Git | 2.40+ | Push the YAML to Azure Repos |
| VS Code (`code`) | any | Edit the YAML |
| curl + jq (bash only) | curl 8+, jq 1.6+ | REST and JSON in bash |

Sources: [az devops service-endpoint](https://learn.microsoft.com/en-us/cli/azure/devops/service-endpoint?view=azure-cli-latest), [az devops security permission](https://learn.microsoft.com/en-us/cli/azure/devops/security/permission?view=azure-cli-latest).

**Required roles and permissions**

| Where | Role / permission | Why |
|---|---|---|
| Azure subscription | **Owner**, or **Contributor + User Access Administrator / Role Based Access Control Administrator**, on the lab resource group | Create the group/UAMI and assign **Reader** ([automate WIF](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/automate-service-connections?view=azure-devops)) |
| Microsoft Entra ID (option 1 only) | *Users can register applications* allowed, or **Application Developer** | Create the app registration ([automate WIF](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/automate-service-connections?view=azure-devops)) |
| Azure (option 2 only) | **Managed Identity Contributor** on the group | Create the UAMI and its FIC ([manual WIF](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/configure-workload-identity?view=azure-devops)) |
| Azure DevOps project | **Project Administrators** (service connection, pipeline, team, group) | ([add teams](https://learn.microsoft.com/en-us/azure/devops/organizations/settings/add-teams?view=azure-devops), [pipeline security](https://learn.microsoft.com/en-us/azure/devops/pipelines/policies/permissions?view=azure-devops)) |
| Azure DevOps org | **Project Collection Administrators** (you, as org owner) for `az devops security permission` and to view org policies | ([manage tokens and namespaces](https://learn.microsoft.com/en-us/azure/devops/organizations/security/manage-tokens-namespaces?view=azure-devops)) |

**Sign-in and defaults**
- `az login` (pick the MCT subscription), then `az account set --subscription <id>` if needed.
- `az devops configure --defaults organization=https://dev.azure.com/<org> project=az401-lab` (in the verify block). The `az devops` commands use your **Entra sign-in**; no PAT needed ([Entra tokens with CLI](https://learn.microsoft.com/en-us/azure/devops/cli/entra-tokens?view=azure-devops)).
- Git to Azure Repos uses Git Credential Manager (Entra sign-in), as on Days 10–11.

**Environment variables (Lab A)**

| PowerShell / bash | Value |
|---|---|
| `$env:ORG` / `ORG` | your Azure DevOps org name |
| `$env:PROJ` / `PROJ` | `az401-lab` |
| `$env:WORK` / `WORK` | `~/az401-day12` (work folder) |
| `$env:LOC` / `LOC` | `centralindia` |
| `$env:RG_ADO` / `RG_ADO` | `rg-az401-day12-ado` |
| `$env:APP_NAME` / `APP_NAME` | `app-az401-d12-ado` (option 1 app registration) |
| `$env:UAMI_ADO` / `UAMI_ADO` | `id-az401-d12-ado` (option 2 managed identity) |
| `$env:PIPE`, `$env:BRANCH` / `PIPE`, `BRANCH` | `az401-day12-wif`, `day12-auth` |
| `$env:TEAM`, `$env:GROUP` / `TEAM`, `GROUP` | `az401-d12-platform`, `az401-d12-repo-readers` |
| Set by the steps | `SUB_ID`, `SUB_NAME`, `TENANT_ID`, `PROJ_ID`, `CLIENT_ID`, `PRINCIPAL_ID`, `SC`, `SC_ID`, `WIF_ISSUER`, `WIF_SUBJECT`, `PIPE_ID`, `GROUP_DESC`, `TEAM_DESC`, `TEAM_ID` |

**Earlier labs this depends on:** Day 1 (org, project, repo, `az devops` defaults), Day 6 (hosted job works), Day 9 (runtime parameters in YAML). Days 7/10/11 created WIF connections in the portal; today's names are new, so there's no clash.

**Verify prerequisites**

**PowerShell**
```powershell
# Lab A variables. Replace <org> with your Azure DevOps org name.
$env:ORG = "<org>"; $env:PROJ = "az401-lab"; $env:WORK = "$HOME/az401-day12"; $env:LOC = "centralindia"
# Names created in Lab A (also used in cleanup).
$env:RG_ADO = "rg-az401-day12-ado"; $env:APP_NAME = "app-az401-d12-ado"; $env:UAMI_ADO = "id-az401-d12-ado"; $env:PIPE = "az401-day12-wif"; $env:BRANCH = "day12-auth"; $env:TEAM = "az401-d12-platform"; $env:GROUP = "az401-d12-repo-readers"
# Work folder for the JSON files and the clone.
New-Item -ItemType Directory -Force -Path $env:WORK | Out-Null
# Tool versions: expect PowerShell 7.4+, azure-cli 2.92+ (2.94.0 current) and git 2.40+.
$PSVersionTable.PSVersion; az version --query '{cli:"azure-cli", ext:extensions}' -o json; git --version
# Install or upgrade the Azure DevOps extension.
az extension add --name azure-devops --upgrade --only-show-errors
# Signed-in subscription and tenant (expect your MCT subscription).
az account show --query "{name:name, id:id, tenant:tenantId, user:user.name}" -o table
# Azure DevOps defaults, then the Day 1 project and repo.
az devops configure --defaults organization="https://dev.azure.com/$env:ORG" project="$env:PROJ"
# Confirm the Day 1 repo exists and its default branch.
az repos show --repository az401-lab --query "{name:name, defaultBranch:defaultBranch}" -o table
```

**Ubuntu (bash)**
```bash
# Lab A variables. Replace <org> with your Azure DevOps org name.
export ORG="<org>" PROJ=az401-lab WORK="$HOME/az401-day12" LOC=centralindia
# Names created in Lab A (also used in cleanup).
export RG_ADO=rg-az401-day12-ado APP_NAME=app-az401-d12-ado UAMI_ADO=id-az401-d12-ado PIPE=az401-day12-wif BRANCH=day12-auth TEAM=az401-d12-platform GROUP=az401-d12-repo-readers
# Work folder for the JSON files and the clone.
mkdir -p "$WORK"
# Tool versions: expect azure-cli 2.92+ (2.94.0 current), git 2.40+, jq 1.6+.
az version --query '{cli:"azure-cli", ext:extensions}' -o json; git --version; jq --version
# Install or upgrade the Azure DevOps extension.
az extension add --name azure-devops --upgrade --only-show-errors
# Signed-in subscription and tenant (expect your MCT subscription).
az account show --query "{name:name, id:id, tenant:tenantId, user:user.name}" -o table
# Azure DevOps defaults, then the Day 1 project and repo.
az devops configure --defaults organization="https://dev.azure.com/$ORG" project="$PROJ"
# Confirm the Day 1 repo exists and its default branch.
az repos show --repository az401-lab --query "{name:name, defaultBranch:defaultBranch}" -o table
```

**Expected result:** PowerShell 7.4+, `azure-cli` ≥ 2.92.0 with `azure-devops` listed, your MCT subscription and tenant ID, and repo `az401-lab` with default branch `refs/heads/main`.
**Common errors:** `az devops` asks for a PAT: your `az login` account isn't a member of the org or the org isn't Entra-backed; sign in with the account that owns the org ([Entra tokens with CLI](https://learn.microsoft.com/en-us/azure/devops/cli/entra-tokens?view=azure-devops)). `TF400813`: wrong org name in `$ORG`.

---

#### Step A1: Resource group and the IDs every later step needs

**Goal:** an empty resource group as the only scope the pipeline may touch, plus subscription, tenant and project IDs in variables.
**Why:** *Implement and manage Azure DevOps service connections*: the service connection JSON needs the subscription, tenant and **project ID**, and least privilege starts with a small scope ([automate WIF](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/automate-service-connections?view=azure-devops)).

**PowerShell**
```powershell
# Resource group for Lab A, tagged so you can find lab objects later.
az group create --name $env:RG_ADO --location $env:LOC --tags project=az401 day=12 --query "{name:name, state:properties.provisioningState}" -o table
# Subscription ID/name and tenant ID of the signed-in subscription.
$env:SUB_ID = az account show --query id -o tsv; $env:SUB_NAME = az account show --query name -o tsv; $env:TENANT_ID = az account show --query tenantId -o tsv
# Azure DevOps project ID (GUID), needed in the service connection's project reference.
$env:PROJ_ID = az devops project show --project $env:PROJ --query id -o tsv
# Print them to check none is empty.
"SUB=$env:SUB_ID TENANT=$env:TENANT_ID PROJ_ID=$env:PROJ_ID"
```

**Ubuntu (bash)**
```bash
# Resource group for Lab A, tagged so you can find lab objects later.
az group create --name "$RG_ADO" --location "$LOC" --tags project=az401 day=12 --query "{name:name, state:properties.provisioningState}" -o table
# Subscription ID/name and tenant ID of the signed-in subscription.
export SUB_ID=$(az account show --query id -o tsv) SUB_NAME=$(az account show --query name -o tsv) TENANT_ID=$(az account show --query tenantId -o tsv)
# Azure DevOps project ID (GUID), needed in the service connection's project reference.
export PROJ_ID=$(az devops project show --project "$PROJ" --query id -o tsv)
# Print them to check none is empty.
echo "SUB=$SUB_ID TENANT=$TENANT_ID PROJ_ID=$PROJ_ID"
```

**Expected result:** `rg-az401-day12-ado  Succeeded`, then three GUIDs.
**Portal path:** **Azure portal → Resource groups → rg-az401-day12-ado**.
**Common errors:** `AuthorizationFailed` on `az group create`: you aren't Owner/Contributor on the subscription. Empty `PROJ_ID`: the `az devops` defaults aren't set; rerun the verify block.

#### Step A2: Create the identity (choose **one** option)

**Goal:** an Entra identity with **no secret**, and its client ID and principal (object) ID in `CLIENT_ID` / `PRINCIPAL_ID`.
**Why:** *Choose between Microsoft Entra service principals and managed identities*: the app registration is the common default; the user-assigned managed identity needs no Entra directory permission and lives in your resource group ([automate WIF](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/automate-service-connections?view=azure-devops), [manual WIF](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/configure-workload-identity?view=azure-devops)).

**Option 1: app registration + service principal**

**PowerShell**
```powershell
# Create the app + service principal with NO password (--create-password false) and no role assignment.
$env:CLIENT_ID = az ad sp create-for-rbac --name $env:APP_NAME --create-password false --query appId -o tsv
# The service principal's object ID (principalId) is what role assignments use.
$env:PRINCIPAL_ID = az ad sp show --id $env:CLIENT_ID --query id -o tsv
# Name the service connection after the identity type.
$env:SC = "sc-az401-d12-app"; $env:ID_TYPE = "app registration"; "CLIENT_ID=$env:CLIENT_ID PRINCIPAL_ID=$env:PRINCIPAL_ID"
```

**Ubuntu (bash)**
```bash
# Create the app + service principal with NO password (--create-password false) and no role assignment.
export CLIENT_ID=$(az ad sp create-for-rbac --name "$APP_NAME" --create-password false --query appId -o tsv)
# The service principal's object ID (principalId) is what role assignments use.
export PRINCIPAL_ID=$(az ad sp show --id "$CLIENT_ID" --query id -o tsv)
# Name the service connection after the identity type.
export SC=sc-az401-d12-app ID_TYPE="app registration"; echo "CLIENT_ID=$CLIENT_ID PRINCIPAL_ID=$PRINCIPAL_ID"
```

**Option 2: user-assigned managed identity**

**PowerShell**
```powershell
# Create the user-assigned managed identity in the lab group; keep its client ID.
$env:CLIENT_ID = az identity create --name $env:UAMI_ADO --resource-group $env:RG_ADO --location $env:LOC --query clientId -o tsv
# Its service principal object ID (principalId) for the role assignment.
$env:PRINCIPAL_ID = az identity show --name $env:UAMI_ADO --resource-group $env:RG_ADO --query principalId -o tsv
# Name the service connection after the identity type.
$env:SC = "sc-az401-d12-mi"; $env:ID_TYPE = "managed identity"; "CLIENT_ID=$env:CLIENT_ID PRINCIPAL_ID=$env:PRINCIPAL_ID"
```

**Ubuntu (bash)**
```bash
# Create the user-assigned managed identity in the lab group; keep its client ID.
export CLIENT_ID=$(az identity create --name "$UAMI_ADO" --resource-group "$RG_ADO" --location "$LOC" --query clientId -o tsv)
# Its service principal object ID (principalId) for the role assignment.
export PRINCIPAL_ID=$(az identity show --name "$UAMI_ADO" --resource-group "$RG_ADO" --query principalId -o tsv)
# Name the service connection after the identity type.
export SC=sc-az401-d12-mi ID_TYPE="managed identity"; echo "CLIENT_ID=$CLIENT_ID PRINCIPAL_ID=$PRINCIPAL_ID"
```

**Expected result:** two different GUIDs. Option 1 prints no password (only `appId`), because `--create-password false` creates no secret ([az ad sp](https://learn.microsoft.com/en-us/cli/azure/ad/sp?view=azure-cli-latest)).
**Portal path:** option 1: **Microsoft Entra ID → App registrations → All applications → app-az401-d12-ado** (*Certificates & secrets* shows **0** client secrets). Option 2: **Managed Identities → id-az401-d12-ado → Overview** (Client ID, Object (principal) ID).
**Common errors:** `Insufficient privileges to complete the operation` (option 1): app registration is blocked in your tenant; use option 2. Using the **application object ID** instead of the service principal object ID in Step A5 makes the role assignment point at the wrong object ([SP and MI for Azure DevOps](https://learn.microsoft.com/en-us/azure/devops/integrate/get-started/authentication/service-principal-managed-identity?view=azure-devops)).

#### Step A3: Create the WIF service connection from a configuration file

**Goal:** service connection `$SC` with `scheme: WorkloadIdentityFederation`, created by the CLI, and its **issuer** and **subject** captured.
**Why:** *Implement and manage secretless authentication in Azure Pipelines*: in automation you must use `"creationMode": "Manual"` and create each object yourself, in order. `az devops service-endpoint azurerm create` only supports a secret or certificate, so the generic `create` with a config file is the WIF route ([automate WIF](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/automate-service-connections?view=azure-devops), [azurerm create](https://learn.microsoft.com/en-us/cli/azure/devops/service-endpoint/azurerm?view=azure-cli-latest)).

**PowerShell**
```powershell
# Build the request body: AzureRM type, WIF scheme, manual creation, client ID of the identity, not shared, one project reference.
$sc = @{
  data = @{ subscriptionId = $env:SUB_ID; subscriptionName = $env:SUB_NAME; environment = "AzureCloud"; scopeLevel = "Subscription"; creationMode = "Manual" }
  name = $env:SC; type = "AzureRM"; url = "https://management.azure.com/"
  authorization = @{ scheme = "WorkloadIdentityFederation"; parameters = @{ tenantid = $env:TENANT_ID; serviceprincipalid = $env:CLIENT_ID } }
  isShared = $false; isReady = $true
  serviceEndpointProjectReferences = @(@{ projectReference = @{ id = $env:PROJ_ID; name = $env:PROJ }; name = $env:SC; description = "Day 12 WIF ($env:ID_TYPE)" })
}
# Save it as JSON (depth 6 keeps the nested objects).
$sc | ConvertTo-Json -Depth 6 | Set-Content "$env:WORK/sc.json"
# Create the service connection and keep the response.
$out = az devops service-endpoint create --service-endpoint-configuration "$env:WORK/sc.json" -o json | ConvertFrom-Json
# Save the ID, issuer and subject for the federated credential and later steps.
$env:SC_ID = $out.id; $env:WIF_ISSUER = $out.authorization.parameters.workloadIdentityFederationIssuer; $env:WIF_SUBJECT = $out.authorization.parameters.workloadIdentityFederationSubject
# Show what Azure DevOps generated.
$out.authorization.parameters | Format-List
```

**Ubuntu (bash)**
```bash
# Build the request body: AzureRM type, WIF scheme, manual creation, client ID of the identity, not shared, one project reference.
cat > "$WORK/sc.json" <<JSON
{
  "data": { "subscriptionId": "$SUB_ID", "subscriptionName": "$SUB_NAME", "environment": "AzureCloud", "scopeLevel": "Subscription", "creationMode": "Manual" },
  "name": "$SC", "type": "AzureRM", "url": "https://management.azure.com/",
  "authorization": { "scheme": "WorkloadIdentityFederation", "parameters": { "tenantid": "$TENANT_ID", "serviceprincipalid": "$CLIENT_ID" } },
  "isShared": false, "isReady": true,
  "serviceEndpointProjectReferences": [ { "projectReference": { "id": "$PROJ_ID", "name": "$PROJ" }, "name": "$SC", "description": "Day 12 WIF ($ID_TYPE)" } ]
}
JSON
# Create the service connection and keep the response.
OUT=$(az devops service-endpoint create --service-endpoint-configuration "$WORK/sc.json" -o json)
# Save the ID, issuer and subject for the federated credential and later steps.
export SC_ID=$(jq -r .id <<<"$OUT") WIF_ISSUER=$(jq -r .authorization.parameters.workloadIdentityFederationIssuer <<<"$OUT") WIF_SUBJECT=$(jq -r .authorization.parameters.workloadIdentityFederationSubject <<<"$OUT")
# Show what Azure DevOps generated.
jq .authorization.parameters <<<"$OUT"
```

**Expected result:** `serviceprincipalid` (your client ID), `tenantid`, **`workloadIdentityFederationIssuer: https://login.microsoftonline.com/<tenant>/v2.0`**, **`workloadIdentityFederationIssuerType: EntraID`**, and a generated `workloadIdentityFederationSubject` ([automate WIF](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/automate-service-connections?view=azure-devops)).
**Portal path:** **Project settings → Pipelines → Service connections → sc-az401-d12-app** (or `-mi`). It shows *Workload identity federation*; **Edit** shows the issuer and subject identifier.
**Common errors:**
- Empty issuer/subject in the output: read them again with `az devops service-endpoint show --id <SC_ID> --query authorization.parameters` (*works in both* with your variable syntax).
- `A service connection with name … already exists`: pick another name or delete the old one.
- An issuer starting `https://vstoken.dev.azure.com`: that's the deprecated Azure DevOps issuer. New connections should get the Entra issuer; convert old ones before **1 July 2027** ([connect to Azure](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/connect-to-azure?view=azure-devops)).

#### Step A4: Add the federated credential to the identity (same option as Step A2)

**Goal:** a FIC on the identity that trusts exactly this service connection's issuer + subject, audience `api://AzureADTokenExchange`.
**Why:** *Implement and manage secretless authentication*: WIF is a two-way relationship, so the FIC can only be created **after** the service connection exists, using its issuer and subject ([automate WIF](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/automate-service-connections?view=azure-devops)).

**Option 1 (app registration)**

**PowerShell**
```powershell
# FIC body: name, the connection's issuer and subject, and the Entra token-exchange audience.
@{ name = "fic-$env:SC"; issuer = $env:WIF_ISSUER; subject = $env:WIF_SUBJECT; audiences = @("api://AzureADTokenExchange"); description = "Azure DevOps $env:ORG/$env:PROJ/$env:SC" } | ConvertTo-Json | Set-Content "$env:WORK/fic.json"
# Add it to the app registration (--id accepts the app/client ID).
az ad app federated-credential create --id $env:CLIENT_ID --parameters "$env:WORK/fic.json" --query "{name:name, issuer:issuer, subject:subject}" -o table
```

**Ubuntu (bash)**
```bash
# FIC body: name, the connection's issuer and subject, and the Entra token-exchange audience.
jq -n --arg n "fic-$SC" --arg i "$WIF_ISSUER" --arg s "$WIF_SUBJECT" --arg d "Azure DevOps $ORG/$PROJ/$SC" '{name:$n, issuer:$i, subject:$s, audiences:["api://AzureADTokenExchange"], description:$d}' > "$WORK/fic.json"
# Add it to the app registration (--id accepts the app/client ID).
az ad app federated-credential create --id "$CLIENT_ID" --parameters "$WORK/fic.json" --query "{name:name, issuer:issuer, subject:subject}" -o table
```

**Option 2 (user-assigned managed identity)**

**PowerShell**
```powershell
# Add the FIC directly with flags: issuer + subject from Step A3, standard audience.
az identity federated-credential create --name "fic-$env:SC" --identity-name $env:UAMI_ADO --resource-group $env:RG_ADO --issuer $env:WIF_ISSUER --subject $env:WIF_SUBJECT --audiences api://AzureADTokenExchange --query "{name:name, issuer:issuer, subject:subject}" -o table
```

**Ubuntu (bash)**
```bash
# Add the FIC directly with flags: issuer + subject from Step A3, standard audience.
az identity federated-credential create --name "fic-$SC" --identity-name "$UAMI_ADO" --resource-group "$RG_ADO" --issuer "$WIF_ISSUER" --subject "$WIF_SUBJECT" --audiences api://AzureADTokenExchange --query "{name:name, issuer:issuer, subject:subject}" -o table
```

**Expected result:** one row with name `fic-sc-az401-d12-…`, the Entra issuer and the subject ([az ad app federated-credential](https://learn.microsoft.com/en-us/cli/azure/ad/app/federated-credential?view=azure-cli-latest), [az identity federated-credential](https://learn.microsoft.com/en-us/cli/azure/identity/federated-credential?view=azure-cli-latest)).
**Portal path:** option 1: **App registrations → app-az401-d12-ado → Certificates & secrets → Federated credentials**. Option 2: **Managed Identities → id-az401-d12-ado → Settings → Federated credentials**.
**Common errors:** a mistyped issuer/subject shows up only at run time as `AADSTS700213` ([troubleshoot WIF](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/troubleshoot-workload-identity?view=azure-devops)). FIC changes can take a short time to propagate ([UAMI trust](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation-create-trust-user-assigned-managed-identity)); wait a minute before Step A7.

#### Step A5: Give the identity **Reader** on the lab resource group only

**Goal:** one role assignment: Reader at `rg-az401-day12-ado`.
**Why:** *Design and implement permissions*: the service connection's "scope" is just metadata; **Azure RBAC on the identity** decides what the pipeline can do. Reader lets it read but not change anything, which Step A7 proves ([automate WIF](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/automate-service-connections?view=azure-devops), [built-in roles](https://learn.microsoft.com/en-us/azure/role-based-access-control/built-in-roles)).

**PowerShell**
```powershell
# Scope = the lab resource group's ID.
$rgId = az group show --name $env:RG_ADO --query id -o tsv
# Assign Reader by object ID; --assignee-principal-type avoids a Graph lookup and replication errors.
az role assignment create --assignee-object-id $env:PRINCIPAL_ID --assignee-principal-type ServicePrincipal --role Reader --scope $rgId --query "{role:roleDefinitionName, scope:scope}" -o table
```

**Ubuntu (bash)**
```bash
# Scope = the lab resource group's ID.
RG_ID=$(az group show --name "$RG_ADO" --query id -o tsv)
# Assign Reader by object ID; --assignee-principal-type avoids a Graph lookup and replication errors.
az role assignment create --assignee-object-id "$PRINCIPAL_ID" --assignee-principal-type ServicePrincipal --role Reader --scope "$RG_ID" --query "{role:roleDefinitionName, scope:scope}" -o table
```

**Expected result:** `Reader  /subscriptions/…/resourceGroups/rg-az401-day12-ado` ([az role assignment](https://learn.microsoft.com/en-us/cli/azure/role/assignment?view=azure-cli-latest)).
**Portal path:** **Resource groups → rg-az401-day12-ado → Access control (IAM) → Role assignments**.
**Common errors:** `AuthorizationFailed … roleAssignments/write`: you need Owner, User Access Administrator or Role Based Access Control Administrator ([automate WIF](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/automate-service-connections?view=azure-devops)). `PrincipalNotFound`: the new principal hasn't replicated yet; wait a minute and retry.

#### Step A6: The pipeline YAML on branch `day12-auth`

**Goal:** `day12/azure-pipelines.yml` that signs in through the service connection, reads the group, proves a write is blocked, and calls Azure DevOps with the job access token.
**Why:** *Implement and manage secretless authentication in Azure Pipelines*: `AzureCLI@2` does the OIDC exchange for WIF connections; `addSpnToEnvironment` exposes `servicePrincipalId`, `tenantId` and `idToken` to the script (never print the token) ([AzureCLI@2](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/azure-cli-v2?view=azure-pipelines)). `System.AccessToken` is the **job access token** whose scope you limit in project settings ([job access tokens](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/access-tokens?view=azure-devops)).

**PowerShell**
```powershell
# Clone the Day 1 repo into the work folder and create the lab branch.
Set-Location $env:WORK; git clone "https://dev.azure.com/$env:ORG/$env:PROJ/_git/az401-lab" ado; Set-Location ado; git switch -c $env:BRANCH
# Create the folder and open the pipeline file in VS Code; paste the YAML below and save.
New-Item -ItemType Directory -Force -Path day12 | Out-Null; code day12/azure-pipelines.yml
```

**Ubuntu (bash)**
```bash
# Clone the Day 1 repo into the work folder and create the lab branch.
cd "$WORK" && git clone "https://dev.azure.com/$ORG/$PROJ/_git/az401-lab" ado && cd ado && git switch -c "$BRANCH"
# Create the folder and open the pipeline file in VS Code; paste the YAML below and save.
mkdir -p day12 && code day12/azure-pipelines.yml
```

```yaml
# Day 12: WIF service connection smoke test. No secret is stored anywhere.
# Manual runs only: no CI or PR trigger.
trigger: none
pr: none

# Runtime parameter: pick the connection you built (app registration or managed identity).
# Template expressions are resolved at compile time, so the service connection is authorized correctly.
parameters:
- name: serviceConnection
  displayName: Service connection
  type: string
  default: sc-az401-d12-app
  values:
  - sc-az401-d12-app
  - sc-az401-d12-mi

# Microsoft-hosted Ubuntu agent (free tier job).
pool:
  vmImage: ubuntu-latest

variables:
  # The only resource group the identity has a role on.
  rg: rg-az401-day12-ado

steps:
# No source needed for this test; saves time.
- checkout: none

# Sign in through the WIF connection; read, then try a write that Reader must block.
- task: AzureCLI@2
  displayName: 'WIF sign-in: read allowed, write blocked'
  inputs:
    azureSubscription: ${{ parameters.serviceConnection }}
    scriptType: bash
    scriptLocation: inlineScript
    # Expose servicePrincipalId, tenantId and idToken to the script (do not echo idToken).
    addSpnToEnvironment: true
    inlineScript: |
      set -euo pipefail
      echo "Client ID: $servicePrincipalId  Tenant: $tenantId"
      echo "OIDC idToken present: $([ -n "${idToken:-}" ] && echo yes || echo no) (never print it)"
      az account show --query "{subscription:name, signedInAs:user.name, type:user.type}" -o table
      az group show --name "$(rg)" --query "{name:name, location:location}" -o table
      if az group update --name "$(rg)" --set tags.day12=write-test -o none 2>/dev/null; then
        echo "##vso[task.logissue type=warning]Unexpected: the write succeeded, so the role is too broad"
      else
        echo "Write blocked as expected: Reader only"
      fi

# Call the Azure DevOps REST API with the job access token (Project Build Service identity).
- bash: |
    set -euo pipefail
    curl -sf -H "Authorization: Bearer $SYSTEM_ACCESSTOKEN" \
      "$(System.CollectionUri)$(System.TeamProjectId)/_apis/build/builds/$(Build.BuildId)?api-version=7.1" \
      | python3 -c "import sys,json; b=json.load(sys.stdin); print('Run', b['buildNumber'], 'requested for', b['requestedFor']['displayName'])"
  displayName: 'Job access token: read this run'
  env:
    # Secrets aren't mapped into scripts automatically; map the token explicitly.
    SYSTEM_ACCESSTOKEN: $(System.AccessToken)
```

**PowerShell**
```powershell
# Commit the pipeline and push the new branch to Azure Repos.
git add day12; git commit -m "Day 12: WIF service connection smoke test"; git push -u origin $env:BRANCH
```

**Ubuntu (bash)**
```bash
# Commit the pipeline and push the new branch to Azure Repos.
git add day12 && git commit -m "Day 12: WIF service connection smoke test" && git push -u origin "$BRANCH"
```

**Expected result:** branch `day12-auth` appears in **Repos → Branches**; nothing runs (`trigger: none`).
**Common errors:** YAML indentation errors appear only when you create the pipeline in Step A7; paste exactly. Push rejected by a Day 4 branch policy: you pushed to `main` by mistake; `git switch -c day12-auth` first.

#### Step A7: Create the pipeline, authorize it on the service connection (REST, not "all pipelines"), and run it

**Goal:** pipeline `az401-day12-wif` explicitly allowed to use `$SC`, one green run.
**Why:** *Implement and manage Azure DevOps service connections*: authorize **each pipeline** instead of *Grant access permission to all pipelines* ([manual WIF](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/configure-workload-identity?view=azure-devops)). The REST call uses a **Microsoft Entra token**, not a PAT ([Entra tokens with CLI](https://learn.microsoft.com/en-us/azure/devops/cli/entra-tokens?view=azure-devops), [Pipeline Permissions – Update](https://learn.microsoft.com/en-us/rest/api/azure/devops/approvalsandchecks/pipeline-permissions/update-pipeline-permisions-for-resource?view=azure-devops-rest-7.1)).

**PowerShell**
```powershell
# Create the pipeline from the YAML on the lab branch without running it.
$env:PIPE_ID = az pipelines create --name $env:PIPE --repository az401-lab --repository-type tfsgit --branch $env:BRANCH --yml-path day12/azure-pipelines.yml --skip-first-run true --query id -o tsv
# Short-lived Entra token for Azure DevOps (499b84ac-... is the Azure DevOps resource ID).
$adoTok = az account get-access-token --resource 499b84ac-1321-427f-aa17-267ca6975798 --query accessToken -o tsv; $h = @{ Authorization = "Bearer $adoTok" }
# Body: authorize just this pipeline on this service connection.
$body = @{ pipelines = @(@{ id = [int]$env:PIPE_ID; authorized = $true }) } | ConvertTo-Json -Depth 3
# PATCH Pipeline Permissions for resource type "endpoint" (= service connection).
Invoke-RestMethod -Method Patch -Uri "https://dev.azure.com/$env:ORG/$env:PROJ/_apis/pipelines/pipelinepermissions/endpoint/$($env:SC_ID)?api-version=7.1-preview.1" -Headers $h -ContentType "application/json" -Body $body | ConvertTo-Json -Depth 5
# Queue a run with your connection name as the runtime parameter, then open it.
$env:RUN_ID = az pipelines run --id $env:PIPE_ID --branch $env:BRANCH --parameters "serviceConnection=$env:SC" --query id -o tsv
# Open the run in the browser.
az pipelines runs show --id $env:RUN_ID --open -o none
```

**Ubuntu (bash)**
```bash
# Create the pipeline from the YAML on the lab branch without running it.
export PIPE_ID=$(az pipelines create --name "$PIPE" --repository az401-lab --repository-type tfsgit --branch "$BRANCH" --yml-path day12/azure-pipelines.yml --skip-first-run true --query id -o tsv)
# Short-lived Entra token for Azure DevOps (499b84ac-... is the Azure DevOps resource ID).
ADO_TOK=$(az account get-access-token --resource 499b84ac-1321-427f-aa17-267ca6975798 --query accessToken -o tsv)
# PATCH Pipeline Permissions for resource type "endpoint" (= service connection): authorize just this pipeline.
curl -s -X PATCH -H "Authorization: Bearer $ADO_TOK" -H "Content-Type: application/json" \
  -d "{\"pipelines\":[{\"id\":$PIPE_ID,\"authorized\":true}]}" \
  "https://dev.azure.com/$ORG/$PROJ/_apis/pipelines/pipelinepermissions/endpoint/$SC_ID?api-version=7.1-preview.1" | jq .
# Queue a run with your connection name as the runtime parameter, then open it.
export RUN_ID=$(az pipelines run --id "$PIPE_ID" --branch "$BRANCH" --parameters "serviceConnection=$SC" --query id -o tsv)
# Open the run in the browser.
az pipelines runs show --id "$RUN_ID" --open -o none
```

**Expected result:**
- The PATCH response lists your pipeline ID with `"authorized": true`.
- The run starts **without** a "needs permission" prompt. Step 1 log: your client ID, `OIDC idToken present: yes`, `type: servicePrincipal`, the group, then **`Write blocked as expected: Reader only`**. Step 2 log: `Run 2026…  requested for Vijay Raavi`.
**Portal path:** **Project settings → Service connections → sc-az401-d12-… → ⋯ → Security → Pipeline permissions** lists `az401-day12-wif`; **Usage history** shows the run.
**Common errors:**
- `AADSTS700213 … No matching federated identity record`: the FIC issuer/subject don't match Step A3's values; compare with `az ad app federated-credential list --id <CLIENT_ID>` or `az identity federated-credential list` ([troubleshoot WIF](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/troubleshoot-workload-identity?view=azure-devops)).
- `No subscriptions found`: the role assignment (Step A5) hasn't propagated; rerun after a few minutes.
- *"This pipeline needs permission to access a resource"*: the PATCH used the wrong `SC_ID` or pipeline ID; select **View → Permit** once, or rerun the PATCH.
- Step 2 `401/403`: the job token can't read the run, for example when **Limit job authorization scope** points the token at another project, or the build service identity lacks *View builds* ([job access tokens](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/access-tokens?view=azure-devops)).

#### Step A8: Team, security group, a repo-level Deny, access levels and PAT policies

**Goal:** team `az401-d12-platform` nested in project group `az401-d12-repo-readers`, which has **Allow Read / Deny Contribute** on the `az401-lab` repo; then read access levels and PAT policies.
**Why:** *Design and implement permissions and access levels in Azure DevOps* and *Configure projects… including ADO teams*: teams are also groups; Deny generally wins over Allow; permissions use **namespace + token + bit**; access levels are a separate layer ([add teams](https://learn.microsoft.com/en-us/azure/devops/organizations/settings/add-teams?view=azure-devops), [about permissions](https://learn.microsoft.com/en-us/azure/devops/organizations/security/about-permissions?view=azure-devops), [namespace reference](https://learn.microsoft.com/en-us/azure/devops/organizations/security/namespace-reference?view=azure-devops)).

**PowerShell**
```powershell
# Create the team (Project Administrators only); keep its ID for cleanup.
$env:TEAM_ID = az devops team create --name $env:TEAM --description "Day 12 platform team (a team is also a group)" --query id -o tsv
# Create a project-level security group.
az devops security group create --name $env:GROUP --description "Day 12: read but not contribute on az401-lab" --scope project --query "{name:displayName, descriptor:descriptor}" -o table
# Look up both descriptors (the security CLI identifies groups by descriptor, not name).
$env:GROUP_DESC = az devops security group list --scope project --query "graphGroups[?displayName=='$env:GROUP'].descriptor | [0]" -o tsv
# Same lookup for the team (each team is also a graph group).
$env:TEAM_DESC = az devops security group list --scope project --query "graphGroups[?displayName=='$env:TEAM'].descriptor | [0]" -o tsv
# Nest the team inside the security group: every team member inherits the group's permissions.
az devops security group membership add --group-id $env:GROUP_DESC --member-id $env:TEAM_DESC -o table
```

**Ubuntu (bash)**
```bash
# Create the team (Project Administrators only); keep its ID for cleanup.
export TEAM_ID=$(az devops team create --name "$TEAM" --description "Day 12 platform team (a team is also a group)" --query id -o tsv)
# Create a project-level security group.
az devops security group create --name "$GROUP" --description "Day 12: read but not contribute on az401-lab" --scope project --query "{name:displayName, descriptor:descriptor}" -o table
# Look up both descriptors (the security CLI identifies groups by descriptor, not name).
export GROUP_DESC=$(az devops security group list --scope project --query "graphGroups[?displayName=='$GROUP'].descriptor | [0]" -o tsv)
# Same lookup for the team (each team is also a graph group).
export TEAM_DESC=$(az devops security group list --scope project --query "graphGroups[?displayName=='$TEAM'].descriptor | [0]" -o tsv)
# Nest the team inside the security group: every team member inherits the group's permissions.
az devops security group membership add --group-id "$GROUP_DESC" --member-id "$TEAM_DESC" -o table
```

Now set the repository permissions. Bits are read from the namespace, so you don't hard-code numbers:

**PowerShell**
```powershell
# Git Repositories namespace ID and the repo-level token repoV2/<projectId>/<repoId>.
$ns = "2e9eb7ed-3c0a-47d4-87c1-0ffdd275fd87"; $repoId = az repos show --repository az401-lab --query id -o tsv; $tok = "repoV2/$env:PROJ_ID/$repoId"
# Look up the bit values for Read and Contribute in this namespace.
$readBit = az devops security permission namespace show --id $ns --query "[0].actions[?name=='GenericRead'].bit | [0]" -o tsv
# Same lookup for the Contribute bit.
$contribBit = az devops security permission namespace show --id $ns --query "[0].actions[?name=='GenericContribute'].bit | [0]" -o tsv
# Allow Read and Deny Contribute for the group on this one repo (--merge keeps other existing bits).
az devops security permission update --id $ns --subject $env:GROUP_DESC --token $tok --allow-bit $readBit --deny-bit $contribBit --merge true -o none
# Show the resolved permissions for the group on the repo.
az devops security permission show --id $ns --subject $env:GROUP_DESC --token $tok --query "[0].acesDictionary.*.resolvedPermissions[]" -o table
```

**Ubuntu (bash)**
```bash
# Git Repositories namespace ID and the repo-level token repoV2/<projectId>/<repoId>.
NS=2e9eb7ed-3c0a-47d4-87c1-0ffdd275fd87; REPO_ID=$(az repos show --repository az401-lab --query id -o tsv); TOK="repoV2/$PROJ_ID/$REPO_ID"
# Look up the bit values for Read and Contribute in this namespace.
READ_BIT=$(az devops security permission namespace show --id "$NS" --query "[0].actions[?name=='GenericRead'].bit | [0]" -o tsv)
# Same lookup for the Contribute bit.
CONTRIB_BIT=$(az devops security permission namespace show --id "$NS" --query "[0].actions[?name=='GenericContribute'].bit | [0]" -o tsv)
# Allow Read and Deny Contribute for the group on this one repo (--merge keeps other existing bits).
az devops security permission update --id "$NS" --subject "$GROUP_DESC" --token "$TOK" --allow-bit "$READ_BIT" --deny-bit "$CONTRIB_BIT" --merge true -o none
# Show the resolved permissions for the group on the repo.
az devops security permission show --id "$NS" --subject "$GROUP_DESC" --token "$TOK" --query "[0].acesDictionary.*.resolvedPermissions[]" -o table
```

Finally, look at access levels and PAT policies (read-only):

**PowerShell**
```powershell
# Access level of every user in the org (Stakeholder, Basic, Basic + Test Plans, Visual Studio subscriber).
az devops user list --query "members[].{user:user.principalName, accessLevel:accessLevel.licenseDisplayName}" -o table
# Members of the new group: expect the team.
az devops security group membership list --id $env:GROUP_DESC --relationship members -o table
```

**Ubuntu (bash)**
```bash
# Access level of every user in the org (Stakeholder, Basic, Basic + Test Plans, Visual Studio subscriber).
az devops user list --query "members[].{user:user.principalName, accessLevel:accessLevel.licenseDisplayName}" -o table
# Members of the new group: expect the team.
az devops security group membership list --id "$GROUP_DESC" --relationship members -o table
```

**Expected result:**
- The group lists **Read = Allow** and **Contribute = Deny**. Anyone in `az401-d12-platform` who is also in **Contributors** still can't push to `az401-lab`, because a Deny from any group generally wins ([about permissions](https://learn.microsoft.com/en-us/azure/devops/organizations/security/about-permissions?view=azure-devops)).
- `az devops user list` shows you with **Basic** (or Visual Studio subscriber).
**Portal paths:**
- **Project settings → Teams → az401-d12-platform** (members, team administrators, *Iterations and areas*).
- **Project settings → Permissions → az401-d12-repo-readers → Members / Member of**.
- **Project settings → Repositories → az401-lab → Security → az401-d12-repo-readers** (Contribute = Deny).
- **Organization settings → Users** (access levels).
- **Organization settings → Policies → Restrict personal access token (PAT) creation**, and **Organization settings → Microsoft Entra** (tenant policies: restrict global/full-scoped PATs, maximum lifespan, auto-revoke leaked PATs). Viewing and changing tenant policies needs the Entra **Azure DevOps Administrator** role ([PAT policies](https://learn.microsoft.com/en-us/azure/devops/organizations/accounts/manage-pats-with-policies-for-administrators?view=azure-devops)).
- **Project settings → Pipelines → Settings**: check that *Limit job authorization scope to current project* and *Protect access to repositories in YAML pipelines* are **On** ([job access tokens](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/access-tokens?view=azure-devops)).

**Common errors:**
- Empty `TEAM_DESC`: the team group may not show under that display name yet. Use **Project settings → Permissions → az401-d12-repo-readers → Members → Add → az401-d12-platform** instead.
- `--query` on `permission show` prints nothing: your CLI's output shape differs; run it with `-o jsonc` and read `resolvedPermissions` ([az devops security permission](https://learn.microsoft.com/en-us/cli/azure/devops/security/permission?view=azure-cli-latest)).
- `Access denied … needs Manage permissions`: you aren't a Project Collection Administrator ([manage tokens and namespaces](https://learn.microsoft.com/en-us/azure/devops/organizations/security/manage-tokens-namespaces?view=azure-devops)).

#### Verify Lab A

**PowerShell**
```powershell
# Service connection: WIF scheme, Entra issuer type, ready.
az devops service-endpoint show --id $env:SC_ID --query "{name:name, scheme:authorization.scheme, issuerType:authorization.parameters.workloadIdentityFederationIssuerType, ready:isReady, shared:isShared}" -o table
# Last run of the pipeline: completed + succeeded.
az pipelines runs show --id $env:RUN_ID --query "{status:status, result:result, branch:sourceBranch}" -o table
# The identity's only role: Reader on the lab group.
az role assignment list --assignee $env:PRINCIPAL_ID --all --query "[].{role:roleDefinitionName, scope:scope}" -o table
```

**Ubuntu (bash)**
```bash
# Service connection: WIF scheme, Entra issuer type, ready.
az devops service-endpoint show --id "$SC_ID" --query "{name:name, scheme:authorization.scheme, issuerType:authorization.parameters.workloadIdentityFederationIssuerType, ready:isReady, shared:isShared}" -o table
# Last run of the pipeline: completed + succeeded.
az pipelines runs show --id "$RUN_ID" --query "{status:status, result:result, branch:sourceBranch}" -o table
# The identity's only role: Reader on the lab group.
az role assignment list --assignee "$PRINCIPAL_ID" --all --query "[].{role:roleDefinitionName, scope:scope}" -o table
```

**Expected result:** `WorkloadIdentityFederation  EntraID  True  False`; `completed  succeeded  refs/heads/day12-auth`; exactly one row `Reader …/rg-az401-day12-ado`.

#### Cleanup Lab A (you run it; nothing was deleted for you)

**Why this order:** remove what *uses* the identity (pipeline, service connection) before the identity; deleting the resource group removes the UAMI, its FIC and the role assignment scoped to it ([az group delete](https://learn.microsoft.com/en-us/cli/azure/group?view=azure-cli-latest)).

**PowerShell**
```powershell
# Delete the pipeline (its runs go with it).
az pipelines delete --id $env:PIPE_ID --yes
# Delete the service connection (option 1 or 2, whichever you made).
az devops service-endpoint delete --id $env:SC_ID --yes
# Delete the security group (its ACEs on the repo go with it), then the team.
az devops security group delete --id $env:GROUP_DESC --yes
# Delete the team (its team group goes with it).
az devops team delete --id $env:TEAM_ID --yes
# Delete the lab branch in Azure Repos.
Set-Location "$env:WORK/ado"; git switch main; git push origin --delete $env:BRANCH
# Option 1 only: delete the app registration (its service principal and FIC go with it).
az ad app delete --id $env:CLIENT_ID
# Delete the resource group: the UAMI (option 2), its FIC and the Reader assignment. --no-wait returns at once.
az group delete --name $env:RG_ADO --yes --no-wait
```

**Ubuntu (bash)**
```bash
# Delete the pipeline (its runs go with it).
az pipelines delete --id "$PIPE_ID" --yes
# Delete the service connection (option 1 or 2, whichever you made).
az devops service-endpoint delete --id "$SC_ID" --yes
# Delete the security group (its ACEs on the repo go with it), then the team.
az devops security group delete --id "$GROUP_DESC" --yes
# Delete the team (its team group goes with it).
az devops team delete --id "$TEAM_ID" --yes
# Delete the lab branch in Azure Repos.
cd "$WORK/ado" && git switch main && git push origin --delete "$BRANCH"
# Option 1 only: delete the app registration (its service principal and FIC go with it).
az ad app delete --id "$CLIENT_ID"
# Delete the resource group: the UAMI (option 2), its FIC and the Reader assignment. --no-wait returns at once.
az group delete --name "$RG_ADO" --yes --no-wait
```

**Common errors:** `az ad app delete` "does not exist": you used option 2; skip it. The team delete fails because it's the default team: you passed the wrong ID; `az devops team list -o table` shows the right one.

#### Low-cost notes (Lab A)
- Identities, FICs, role assignments, resource groups, service connections, teams and groups cost nothing ([managed identities overview](https://learn.microsoft.com/en-us/entra/identity/managed-identities-azure-resources/overview)).
- One run uses about a minute of the free 1,800 Microsoft-hosted minutes ([parallel jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/licensing/concurrent-jobs?view=azure-devops)).
- The new team and group add no users, so no extra **Basic** licences are needed; Stakeholder is free ([access levels](https://learn.microsoft.com/en-us/azure/devops/organizations/security/access-levels?view=azure-devops)).

---
### Lab B: GitHub: OIDC to Azure with an environment-scoped federated credential, least-privilege `GITHUB_TOKEN`, a GitHub App token and a fine-grained PAT (50 min, ₹0)

#### Lab B prerequisites

**Accounts and plans**

| Item | Needed for |
|---|---|
| Azure subscription (MCT; today ₹0) | User-assigned identity, role assignment |
| GitHub account `vijayraavi` (Copilot Pro; GitHub Free plan features are enough; no GitHub Enterprise needed) | Environments, variables, secrets, GitHub App, PAT |
| **Public** repo `vijayraavi/az401-lab-app` (Day 1; immutable OIDC subject, Day 10) | Environments + environment secrets on the Free plan need a public repo ([manage environments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)) |

**Tools and minimum versions:** PowerShell 7.4 (Windows), Azure CLI 2.92+ (2.94.0 current), GitHub CLI **2.90+** (2.103.0 on 21 Oct 2026 UTC), Git 2.40+, VS Code, and jq 1.6+ for bash ([gh manual](https://cli.github.com/manual/)).

**Required roles and permissions**

| Where | Role / permission | Why |
|---|---|---|
| Azure | **Owner** (or Contributor + User Access Administrator / Role Based Access Control Administrator) on the lab group | UAMI, FIC, Reader assignment ([UAMI trust](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation-create-trust-user-assigned-managed-identity)) |
| GitHub repo | **Owner** of the personal repo (only the owner can configure environments) | Environments, variables, secrets, Actions settings ([manage environments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments), [REST: Actions permissions](https://docs.github.com/en/rest/actions/permissions)) |
| GitHub account | Can register a GitHub App and create a fine-grained PAT under **Settings → Developer settings** | Steps B4, B6 |

**Sign-in and defaults**
- `az login` (MCT subscription).
- `gh auth login --scopes repo,workflow` (or `gh auth refresh -s workflow`). The `workflow` scope lets you push workflow files; repo Actions-settings endpoints need `repo` (classic token) or Administration permission ([REST: Actions permissions](https://docs.github.com/en/rest/actions/permissions)).
- Same shell as Lab A, or re-run the variable lines below.

**Environment variables (Lab B)**

| PowerShell / bash | Value |
|---|---|
| `$env:GH_REPO` / `GH_REPO` | `vijayraavi/az401-lab-app` |
| `$env:WORK`, `$env:LOC` / `WORK`, `LOC` | `~/az401-day12`, `centralindia` |
| `$env:RG_GH` / `RG_GH` | `rg-az401-day12-gh` |
| `$env:UAMI_GH` / `UAMI_GH` | `id-az401-d12-gh` |
| `$env:GH_ENV`, `$env:APP_ENV` / `GH_ENV`, `APP_ENV` | `day12-azure` (OIDC job), `day12-app` (GitHub App job) |
| `$env:BRANCH` / `BRANCH` | `day12-auth` |
| `$env:APP_NAME_GH` / `APP_NAME_GH` | `az401-d12-vijayraavi` (GitHub App names are global) |
| Set by the steps | `GH_CLIENT_ID`, `GH_PRINCIPAL_ID`, `SUB_ID`, `TENANT_ID`, `PREFIX` |

**Earlier labs this depends on:** Day 1 (repo), Day 4 (if one of your rulesets targets **all** branches, add a bypass or the `day12-auth` push is rejected), Day 10 (immutable subject prefix, `azure/login@v3`), Day 11 cleanup done (no `day11-*` environments left).

**Verify prerequisites**

**PowerShell**
```powershell
# Lab B variables (WORK and LOC repeat Lab A's values in case this is a new shell).
$env:GH_REPO = "vijayraavi/az401-lab-app"; $env:WORK = "$HOME/az401-day12"; $env:LOC = "centralindia"; $env:RG_GH = "rg-az401-day12-gh"; $env:UAMI_GH = "id-az401-d12-gh"; $env:GH_ENV = "day12-azure"; $env:APP_ENV = "day12-app"; $env:BRANCH = "day12-auth"; $env:APP_NAME_GH = "az401-d12-vijayraavi"
# Work folder.
New-Item -ItemType Directory -Force -Path $env:WORK | Out-Null
# Tool versions: expect azure-cli 2.92+, gh 2.90+.
az version --query '{cli:"azure-cli"}' -o json; gh --version; git --version
# GitHub sign-in: look for the repo and workflow scopes.
gh auth status
# Repo must be PUBLIC (environments on the Free plan).
gh repo view $env:GH_REPO --json visibility,createdAt
# OIDC subject settings (immutable format expected).
gh api "repos/$env:GH_REPO/actions/oidc/customization/sub"
# Signed-in Azure subscription.
az account show --query "{name:name, id:id, tenant:tenantId}" -o table
```

**Ubuntu (bash)**
```bash
# Lab B variables (WORK and LOC repeat Lab A's values in case this is a new shell).
export GH_REPO=vijayraavi/az401-lab-app WORK="$HOME/az401-day12" LOC=centralindia RG_GH=rg-az401-day12-gh UAMI_GH=id-az401-d12-gh GH_ENV=day12-azure APP_ENV=day12-app BRANCH=day12-auth APP_NAME_GH=az401-d12-vijayraavi
# Work folder.
mkdir -p "$WORK"
# Tool versions: expect azure-cli 2.92+, gh 2.90+, jq 1.6+.
az version --query '{cli:"azure-cli"}' -o json; gh --version; git --version; jq --version
# GitHub sign-in: look for the repo and workflow scopes.
gh auth status
# Repo must be PUBLIC (environments on the Free plan).
gh repo view "$GH_REPO" --json visibility,createdAt
# OIDC subject settings (immutable format expected).
gh api "repos/$GH_REPO/actions/oidc/customization/sub"
# Signed-in Azure subscription.
az account show --query "{name:name, id:id, tenant:tenantId}" -o table
```

**Expected result:** `"visibility":"PUBLIC"` (created `2026-11-26T16:05:20Z`, i.e. 26 Nov 2026 21:35 IST) and `{"use_default":true,"use_immutable_subject":true,"sub_claim_prefix":"repo:vijayraavi@11045643/az401-lab-app@1473385359"}` (read on 5 Dec 2026) ([REST: OIDC](https://docs.github.com/en/rest/actions/oidc)).
**Common errors:** `gh auth status` lacks `workflow`: run `gh auth refresh -s workflow` (*works in both*). Empty `sub_claim_prefix`: build it as `repo:vijayraavi@<owner id>/az401-lab-app@<repo id>` from `gh api repos/vijayraavi/az401-lab-app --jq '.owner.id, .id'` (*works in both*) ([GitHub OIDC reference](https://docs.github.com/en/actions/reference/security/oidc)).

---

#### Step B1: Resource group, user-assigned managed identity, Reader

**Goal:** `id-az401-d12-gh` with **Reader** on `rg-az401-day12-gh` only.
**Why:** *Choose between service principals and managed identities*: for GitHub, Microsoft Learn offers an Entra app **or** a user-assigned managed identity; the UAMI needs no Entra app permissions and is cleaned up with its group ([OIDC with Azure (Learn)](https://learn.microsoft.com/en-us/azure/developer/github/connect-from-azure-openid-connect)).

**PowerShell**
```powershell
# Resource group for Lab B.
az group create --name $env:RG_GH --location $env:LOC --tags project=az401 day=12 -o none
# User-assigned managed identity; keep client ID and principal (object) ID.
$env:GH_CLIENT_ID = az identity create --name $env:UAMI_GH --resource-group $env:RG_GH --location $env:LOC --query clientId -o tsv
# Its principal (object) ID for the role assignment.
$env:GH_PRINCIPAL_ID = az identity show --name $env:UAMI_GH --resource-group $env:RG_GH --query principalId -o tsv
# Reader on the Lab B group only (object ID + principal type avoids Graph lookups).
az role assignment create --assignee-object-id $env:GH_PRINCIPAL_ID --assignee-principal-type ServicePrincipal --role Reader --scope (az group show --name $env:RG_GH --query id -o tsv) --query "{role:roleDefinitionName, scope:scope}" -o table
# Subscription and tenant IDs for the workflow variables.
$env:SUB_ID = az account show --query id -o tsv; $env:TENANT_ID = az account show --query tenantId -o tsv
```

**Ubuntu (bash)**
```bash
# Resource group for Lab B.
az group create --name "$RG_GH" --location "$LOC" --tags project=az401 day=12 -o none
# User-assigned managed identity; keep client ID and principal (object) ID.
export GH_CLIENT_ID=$(az identity create --name "$UAMI_GH" --resource-group "$RG_GH" --location "$LOC" --query clientId -o tsv)
# Its principal (object) ID for the role assignment.
export GH_PRINCIPAL_ID=$(az identity show --name "$UAMI_GH" --resource-group "$RG_GH" --query principalId -o tsv)
# Reader on the Lab B group only (object ID + principal type avoids Graph lookups).
az role assignment create --assignee-object-id "$GH_PRINCIPAL_ID" --assignee-principal-type ServicePrincipal --role Reader --scope "$(az group show --name "$RG_GH" --query id -o tsv)" --query "{role:roleDefinitionName, scope:scope}" -o table
# Subscription and tenant IDs for the workflow variables.
export SUB_ID=$(az account show --query id -o tsv) TENANT_ID=$(az account show --query tenantId -o tsv)
```

**Expected result:** `Reader  /subscriptions/…/resourceGroups/rg-az401-day12-gh`.
**Portal path:** **Managed Identities → id-az401-d12-gh → Azure role assignments**.
**Common errors:** `PrincipalNotFound`: replication delay; retry after a minute ([az role assignment](https://learn.microsoft.com/en-us/cli/azure/role/assignment?view=azure-cli-latest)).

#### Step B2: Environment with a branch rule, and the environment-scoped federated credential

**Goal:** environments `day12-azure` (deployable only from `day12-auth`) and `day12-app`; a FIC whose subject is `repo:vijayraavi@11045643/az401-lab-app@1473385359:environment:day12-azure`.
**Why:** *Implement and manage secretless authentication in GitHub Actions*: a job that references an environment gets `…:environment:NAME` as its subject, so only jobs that pass that environment's rules can get an Azure token ([GitHub OIDC reference](https://docs.github.com/en/actions/reference/security/oidc), [manage environments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)).

**PowerShell**
```powershell
# Create day12-azure with custom deployment-branch rules turned on (nested fields use key[subkey]=value).
gh api -X PUT "repos/$env:GH_REPO/environments/$env:GH_ENV" -F "deployment_branch_policy[protected_branches]=false" -F "deployment_branch_policy[custom_branch_policies]=true" --jq '{name, deployment_branch_policy}'
# Allow only the lab branch to deploy to day12-azure.
gh api -X POST "repos/$env:GH_REPO/environments/$env:GH_ENV/deployment-branch-policies" -f name=$env:BRANCH -f type=branch --jq '{name, type}'
# Create day12-app (holds the GitHub App's private key as an environment secret).
gh api -X PUT "repos/$env:GH_REPO/environments/$env:APP_ENV" --jq .name
# Read the repo's immutable subject prefix and add the environment suffix.
$env:PREFIX = gh api "repos/$env:GH_REPO/actions/oidc/customization/sub" --jq .sub_claim_prefix; $subject = "$($env:PREFIX):environment:$($env:GH_ENV)"; $subject
# Federated credential on the UAMI: GitHub issuer, exact subject, token-exchange audience.
az identity federated-credential create --name fic-gh-day12-azure --identity-name $env:UAMI_GH --resource-group $env:RG_GH --issuer https://token.actions.githubusercontent.com --subject $subject --audiences api://AzureADTokenExchange --query "{name:name, subject:subject}" -o table
```

**Ubuntu (bash)**
```bash
# Create day12-azure with custom deployment-branch rules turned on (nested fields use key[subkey]=value).
gh api -X PUT "repos/$GH_REPO/environments/$GH_ENV" -F "deployment_branch_policy[protected_branches]=false" -F "deployment_branch_policy[custom_branch_policies]=true" --jq '{name, deployment_branch_policy}'
# Allow only the lab branch to deploy to day12-azure.
gh api -X POST "repos/$GH_REPO/environments/$GH_ENV/deployment-branch-policies" -f name="$BRANCH" -f type=branch --jq '{name, type}'
# Create day12-app (holds the GitHub App's private key as an environment secret).
gh api -X PUT "repos/$GH_REPO/environments/$APP_ENV" --jq .name
# Read the repo's immutable subject prefix and add the environment suffix.
export PREFIX=$(gh api "repos/$GH_REPO/actions/oidc/customization/sub" --jq .sub_claim_prefix); SUBJECT="$PREFIX:environment:$GH_ENV"; echo "$SUBJECT"
# Federated credential on the UAMI: GitHub issuer, exact subject, token-exchange audience.
az identity federated-credential create --name fic-gh-day12-azure --identity-name "$UAMI_GH" --resource-group "$RG_GH" --issuer https://token.actions.githubusercontent.com --subject "$SUBJECT" --audiences api://AzureADTokenExchange --query "{name:name, subject:subject}" -o table
```

**Expected result:** `day12-azure` with `custom_branch_policies: true`; policy `day12-auth / branch`; `day12-app`; the subject `repo:vijayraavi@11045643/az401-lab-app@1473385359:environment:day12-azure` on `fic-gh-day12-azure` ([REST: environments](https://docs.github.com/en/rest/deployments/environments), [REST: deployment branch policies](https://docs.github.com/en/rest/deployments/branch-policies), [az identity federated-credential](https://learn.microsoft.com/en-us/cli/azure/identity/federated-credential?view=azure-cli-latest)).
**Portal path:** **GitHub → az401-lab-app → Settings → Environments → day12-azure** (*Deployment branches and tags: Selected branches and tags → day12-auth*). **Azure → Managed Identities → id-az401-d12-gh → Federated credentials** (scenario *GitHub Actions deploying Azure resources*, entity *Environment*).
**Common errors:** a subject written in the **old** format (`repo:vijayraavi/az401-lab-app:…`) never matches for this repo (created after 15 Jul 2026) and fails with `AADSTS700213` ([GitHub OIDC reference](https://docs.github.com/en/actions/reference/security/oidc), [azure/login](https://github.com/Azure/login)). `422` on the branch policy: custom branch policies weren't enabled on the environment; rerun the PUT.

#### Step B3: Environment variables for Azure IDs, and the repo default `GITHUB_TOKEN` = read

**Goal:** `AZURE_CLIENT_ID/TENANT_ID/SUBSCRIPTION_ID` as **environment variables** of `day12-azure`; repo default workflow permissions = **read**, and Actions can't approve PRs.
**Why:** *Implement and manage GitHub authentication… GITHUB_TOKEN*: start every workflow from read-only and grant per job. The IDs aren't secrets, and environment scoping keeps them away from jobs without the environment ([REST: Actions permissions](https://docs.github.com/en/rest/actions/permissions), [OIDC with Azure (Learn)](https://learn.microsoft.com/en-us/azure/developer/github/connect-from-azure-openid-connect), [gh variable set](https://cli.github.com/manual/gh_variable_set)).

**PowerShell**
```powershell
# Three environment-scoped variables (visible only to jobs that use environment day12-azure).
gh variable set AZURE_CLIENT_ID --env $env:GH_ENV --body $env:GH_CLIENT_ID --repo $env:GH_REPO
# Tenant ID variable.
gh variable set AZURE_TENANT_ID --env $env:GH_ENV --body $env:TENANT_ID --repo $env:GH_REPO
# Subscription ID variable.
gh variable set AZURE_SUBSCRIPTION_ID --env $env:GH_ENV --body $env:SUB_ID --repo $env:GH_REPO
# Save the current default workflow permissions so cleanup can restore them.
gh api "repos/$env:GH_REPO/actions/permissions/workflow" | Set-Content "$env:WORK/gh-workflow-perms-before.json"; Get-Content "$env:WORK/gh-workflow-perms-before.json"
# Default GITHUB_TOKEN = read; Actions may not create or approve pull requests.
gh api -X PUT "repos/$env:GH_REPO/actions/permissions/workflow" -f default_workflow_permissions=read -F can_approve_pull_request_reviews=false
```

**Ubuntu (bash)**
```bash
# Three environment-scoped variables (visible only to jobs that use environment day12-azure).
gh variable set AZURE_CLIENT_ID --env "$GH_ENV" --body "$GH_CLIENT_ID" --repo "$GH_REPO"
# Tenant ID variable.
gh variable set AZURE_TENANT_ID --env "$GH_ENV" --body "$TENANT_ID" --repo "$GH_REPO"
# Subscription ID variable.
gh variable set AZURE_SUBSCRIPTION_ID --env "$GH_ENV" --body "$SUB_ID" --repo "$GH_REPO"
# Save the current default workflow permissions so cleanup can restore them.
gh api "repos/$GH_REPO/actions/permissions/workflow" | tee "$WORK/gh-workflow-perms-before.json"
# Default GITHUB_TOKEN = read; Actions may not create or approve pull requests.
gh api -X PUT "repos/$GH_REPO/actions/permissions/workflow" -f default_workflow_permissions=read -F can_approve_pull_request_reviews=false
```

**Expected result:** three `✓ Created variable … for … in environment day12-azure` lines; the saved JSON (for example `{"default_workflow_permissions":"read","can_approve_pull_request_reviews":false}`); the PUT returns nothing (HTTP 204).
**Portal path:** **Settings → Actions → General → Workflow permissions** (*Read repository contents and packages permissions*; *Allow GitHub Actions to create and approve pull requests* unticked). **Settings → Environments → day12-azure → Environment variables**.
**Common errors:** `HTTP 403` on the PUT: your `gh` token lacks `repo` scope/Administration ([REST: Actions permissions](https://docs.github.com/en/rest/actions/permissions)).

#### Step B4: Register a GitHub App, install it on one repo, store its key as an environment secret

**Goal:** a private GitHub App with **Issues: write** only, installed on `az401-lab-app` only; `APP_CLIENT_ID` variable and `APP_PRIVATE_KEY` secret in environment `day12-app`.
**Why:** *Implement and manage GitHub authentication, including GitHub Apps*: an app acts as itself, isn't tied to a person or seat, gets **1-hour** installation tokens scoped to the repos and permissions the installer chose ([when to build a GitHub App](https://docs.github.com/en/apps/creating-github-apps/about-creating-github-apps/deciding-when-to-build-a-github-app), [installation tokens](https://docs.github.com/en/apps/creating-github-apps/authenticating-with-a-github-app/generating-an-installation-access-token-for-a-github-app)).

1. Open this pre-filled registration URL (query parameters set name, homepage, private, webhook off, `issues=write`) ([register with URL parameters](https://docs.github.com/en/apps/sharing-github-apps/registering-a-github-app-using-url-parameters)):
   `https://github.com/settings/apps/new?name=az401-d12-vijayraavi&description=AZ-401%20Day%2012%20lab&url=https://github.com/vijayraavi/az401-lab-app&public=false&webhook_active=false&issues=write`
   → check that **Repository permissions** shows *Issues: Read and write* (and *Metadata: Read-only*, which is mandatory) → *Only on this account* → **Create GitHub App**.
2. On the app's **General** page copy the **Client ID** (starts `Iv`). Under **Private keys** select **Generate a private key**; a `.pem` file downloads ([app auth in Actions](https://docs.github.com/en/apps/creating-github-apps/authenticating-with-a-github-app/making-authenticated-api-requests-with-a-github-app-in-a-github-actions-workflow)).
3. **Install App → Install** next to `vijayraavi` → **Only select repositories → az401-lab-app → Install**.

Then store the two values in environment `day12-app`. Replace the path and client ID:

**PowerShell**
```powershell
# Path to the downloaded key and the app's client ID (replace both).
$pem = "$HOME/Downloads/az401-d12-vijayraavi.2026-12-05.private-key.pem"; $appClientId = "<Iv... client ID>"
# Environment variable for the client ID (an identifier, not a secret).
gh variable set APP_CLIENT_ID --env $env:APP_ENV --body $appClientId --repo $env:GH_REPO
# Environment secret for the private key, piped from the file (never pasted into the terminal history).
Get-Content -Raw $pem | gh secret set APP_PRIVATE_KEY --env $env:APP_ENV --repo $env:GH_REPO
# Remove the local copy; GitHub now holds the only copy you need (you can generate a new key any time).
Remove-Item $pem
```

**Ubuntu (bash)**
```bash
# Path to the downloaded key and the app's client ID (replace both).
PEM="$HOME/Downloads/az401-d12-vijayraavi.2026-12-05.private-key.pem"; APP_CLIENT_ID="<Iv... client ID>"
# Environment variable for the client ID (an identifier, not a secret).
gh variable set APP_CLIENT_ID --env "$APP_ENV" --body "$APP_CLIENT_ID" --repo "$GH_REPO"
# Environment secret for the private key, read from the file (never pasted into the terminal history).
gh secret set APP_PRIVATE_KEY --env "$APP_ENV" --repo "$GH_REPO" < "$PEM"
# Remove the local copy; GitHub now holds the only copy you need (you can generate a new key any time).
rm -f "$PEM"
```

**Expected result:** `✓ Created variable APP_CLIENT_ID…` and `✓ Set Actions secret APP_PRIVATE_KEY for vijayraavi/az401-lab-app` (environment `day12-app`) ([gh secret set](https://cli.github.com/manual/gh_secret_set)).
**Portal path:** **GitHub → Settings (your profile) → Developer settings → GitHub Apps → az401-d12-vijayraavi**; **Settings → Applications → Installed GitHub Apps** (repository access = 1 repo).
**Common errors:** *Name is already in use*: app names are global; add a suffix and keep `APP_NAME_GH` in step. A key pasted without the `-----BEGIN/END … PRIVATE KEY-----` lines fails at run time; store the whole file ([app auth in Actions](https://docs.github.com/en/apps/creating-github-apps/authenticating-with-a-github-app/making-authenticated-api-requests-with-a-github-app-in-a-github-actions-workflow)).

#### Step B5: The workflow: OIDC to Azure, least-privilege `GITHUB_TOKEN`, and the GitHub App token

**Goal:** `.github/workflows/day12-auth.yml` on branch `day12-auth` with three jobs that each prove one point.
**Why:** *Implement and manage secretless authentication* and *GitHub authentication*: `permissions: {}` at the top, then each job asks only for what it needs; the OIDC claims you print are exactly what Entra matches ([workflow syntax: permissions](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax), [GitHub OIDC reference](https://docs.github.com/en/actions/reference/security/oidc), [azure/login](https://github.com/Azure/login), [actions/create-github-app-token](https://github.com/actions/create-github-app-token)).

**PowerShell**
```powershell
# Clone the GitHub repo into the work folder and create the lab branch.
Set-Location $env:WORK; gh repo clone $env:GH_REPO gh; Set-Location gh; git switch -c $env:BRANCH
# Create the workflows folder and open the file in VS Code; paste the YAML below and save.
New-Item -ItemType Directory -Force -Path .github/workflows | Out-Null; code .github/workflows/day12-auth.yml
```

**Ubuntu (bash)**
```bash
# Clone the GitHub repo into the work folder and create the lab branch.
cd "$WORK" && gh repo clone "$GH_REPO" gh && cd gh && git switch -c "$BRANCH"
# Create the workflows folder and open the file in VS Code; paste the YAML below and save.
mkdir -p .github/workflows && code .github/workflows/day12-auth.yml
```

```yaml
# Day 12: three ways a workflow authenticates, each with least privilege.
name: day12-auth

# Run on pushes to the lab branch that change this file.
on:
  push:
    branches: [day12-auth]
    paths: ['.github/workflows/day12-auth.yml']

# Default for every job: no GITHUB_TOKEN permissions at all.
permissions: {}

jobs:
  # 1) OIDC to Azure through the environment-scoped federated credential.
  oidc-azure:
    runs-on: ubuntu-latest
    # The environment name becomes part of the OIDC subject; its branch rule allows only day12-auth.
    environment: day12-azure
    permissions:
      # Required to request the OIDC token; nothing else (no checkout needed).
      id-token: write
    steps:
      # Decode and print the claims Entra will check; the token itself is never printed.
      - name: Show OIDC claims (iss, aud, sub)
        run: |
          set -euo pipefail
          TOKEN=$(curl -sf -H "Authorization: bearer $ACTIONS_ID_TOKEN_REQUEST_TOKEN" "$ACTIONS_ID_TOKEN_REQUEST_URL&audience=api://AzureADTokenExchange" | jq -r .value)
          echo "$TOKEN" | python3 -c "import sys,base64,json; p=sys.stdin.read().strip().split('.')[1]; p+='='*(-len(p)%4); c=json.loads(base64.urlsafe_b64decode(p)); print(json.dumps({k:c.get(k) for k in ['iss','aud','sub','environment','ref','repository_owner_id','repository_id']}, indent=2))"

      # Exchange the GitHub OIDC token for an Azure token (no client secret).
      - name: Azure login (OIDC)
        uses: azure/login@v3
        with:
          client-id: ${{ vars.AZURE_CLIENT_ID }}
          tenant-id: ${{ vars.AZURE_TENANT_ID }}
          subscription-id: ${{ vars.AZURE_SUBSCRIPTION_ID }}

      # Read works; a write must fail because the identity is only Reader.
      - name: Read allowed, write blocked
        run: |
          az account show --query "{subscription:name, signedInAs:user.name, type:user.type}" -o table
          az group show --name rg-az401-day12-gh --query "{name:name, location:location}" -o table
          if az group update --name rg-az401-day12-gh --set tags.day12=write-test -o none 2>/dev/null; then
            echo "::warning::Unexpected: the write succeeded, so the role is too broad"
          else
            echo "Write blocked as expected: Reader only"
          fi

  # 2) GITHUB_TOKEN with read-only scopes: reading works, writing a label is refused.
  github-token:
    runs-on: ubuntu-latest
    permissions:
      contents: read
      issues: read
    steps:
      - name: Read OK, write refused
        env:
          GH_TOKEN: ${{ github.token }}
        run: |
          gh api "repos/$GITHUB_REPOSITORY" --jq '"Repo: " + .full_name + " (" + .visibility + ")"'
          gh issue list --repo "$GITHUB_REPOSITORY" --state all --limit 3
          if gh label create day12-token-test --repo "$GITHUB_REPOSITORY" --color d93f0b 2>err.txt; then
            echo "::warning::Unexpected: label created with issues: read"
          else
            echo "Blocked as expected (issues: read):"; head -n 1 err.txt
          fi

  # 3) GitHub App installation token: acts as the app, 1-hour lifetime, narrowed to one repo and one permission.
  app-token:
    runs-on: ubuntu-latest
    # The private key is an environment secret, readable only by jobs that use this environment.
    environment: day12-app
    permissions: {}
    steps:
      - name: Mint an installation token
        id: app
        uses: actions/create-github-app-token@v3
        with:
          client-id: ${{ vars.APP_CLIENT_ID }}
          private-key: ${{ secrets.APP_PRIVATE_KEY }}
          # Narrow the token below what the installation allows.
          repositories: az401-lab-app
          permission-issues: write

      - name: Write as the app
        env:
          GH_TOKEN: ${{ steps.app.outputs.token }}
        run: |
          gh api /installation/repositories --jq '"App token can reach: " + ([.repositories[].full_name] | join(", "))'
          URL=$(gh issue create --repo "$GITHUB_REPOSITORY" --title "Day 12: created by the GitHub App token" --body "Workflow run $GITHUB_RUN_ID. Safe to close.")
          echo "Created $URL"
          gh issue close "$URL" --comment "Closed by the GitHub App installation token (1-hour lifetime)."
```

**PowerShell**
```powershell
# Commit the workflow and push the lab branch; the push starts the run.
git add .github/workflows/day12-auth.yml; git commit -m "Day 12: OIDC, GITHUB_TOKEN and GitHub App token demo"; git push -u origin $env:BRANCH
# Wait a few seconds, then follow the newest run of this workflow until it finishes.
Start-Sleep -Seconds 10; gh run watch (gh run list --repo $env:GH_REPO --workflow day12-auth.yml --branch $env:BRANCH --limit 1 --json databaseId --jq ".[0].databaseId") --repo $env:GH_REPO
```

**Ubuntu (bash)**
```bash
# Commit the workflow and push the lab branch; the push starts the run.
git add .github/workflows/day12-auth.yml && git commit -m "Day 12: OIDC, GITHUB_TOKEN and GitHub App token demo" && git push -u origin "$BRANCH"
# Wait a few seconds, then follow the newest run of this workflow until it finishes.
sleep 10; gh run watch "$(gh run list --repo "$GH_REPO" --workflow day12-auth.yml --branch "$BRANCH" --limit 1 --json databaseId --jq '.[0].databaseId')" --repo "$GH_REPO"
```

**Expected result (all three jobs green):**
- `oidc-azure`: claims `iss: https://token.actions.githubusercontent.com`, `aud: api://AzureADTokenExchange`, **`sub: repo:vijayraavi@11045643/az401-lab-app@1473385359:environment:day12-azure`**, `environment: day12-azure`; Azure login succeeds; `type: servicePrincipal`; **`Write blocked as expected: Reader only`**.
- `github-token`: the repo line and up to 3 issues, then **`Blocked as expected (issues: read)`** with an `HTTP 403` / *Resource not accessible by integration* line.
- `app-token`: `App token can reach: vijayraavi/az401-lab-app`, an issue created and closed **by the app**.
**Portal path:** **Actions → day12-auth → the run**; **Deployments** on the repo home page shows `day12-azure` and `day12-app`.
**Common errors:**
- `AADSTS700213` in *Azure login*: compare the printed `sub` with the FIC subject character by character ([azure/login](https://github.com/Azure/login)).
- `Unable to get ACTIONS_ID_TOKEN_REQUEST_URL`: `id-token: write` is missing on the job ([GitHub OIDC reference](https://docs.github.com/en/actions/reference/security/oidc)).
- `Branch "…" is not allowed to deploy to day12-azure`: you pushed from another branch; the environment rule is working ([manage environments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)).
- `app-token` fails with `Not Found` / `Integration not found`: the app isn't installed on the repo, or `APP_CLIENT_ID` is wrong ([actions/create-github-app-token](https://github.com/actions/create-github-app-token)).
- Azure login works but `az group show` fails: the Reader assignment is still propagating; `gh run rerun <run id> --failed` (*works in both*).

#### Step B6: Compare with a fine-grained PAT (local, short-lived)

**Goal:** a 7-day fine-grained PAT with **Contents: read** on `az401-lab-app` only; reading works, writing a label fails; then revoke it.
**Why:** *Implement and manage… personal access tokens*: a PAT always acts **as you**; fine-grained PATs limit owner, repos, permissions and expiry, but GitHub recommends a GitHub App for long-lived automation and `GITHUB_TOKEN` inside workflows ([managing PATs](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens), [when to build a GitHub App](https://docs.github.com/en/apps/creating-github-apps/about-creating-github-apps/deciding-when-to-build-a-github-app)).

1. Open the pre-filled token form (name, description, owner, 7-day expiry, `contents=read`) ([managing PATs](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens)):
   `https://github.com/settings/personal-access-tokens/new?name=az401-d12-readonly&description=Day%2012%20compare&target_name=vijayraavi&expires_in=7&contents=read`
2. **Repository access → Only select repositories → az401-lab-app** → **Generate token** → copy it.

**PowerShell**
```powershell
# Read the PAT without echoing it; GH_TOKEN overrides your normal gh login for this shell only.
$env:GH_TOKEN = Read-Host -MaskInput "Paste the fine-grained PAT"
# Reading repo contents works (Contents: read).
gh api "repos/$env:GH_REPO/contents/README.md" --jq '"README.md is " + (.size|tostring) + " bytes"'
# Writing fails: the token has no Issues permission.
gh label create day12-pat-test --repo $env:GH_REPO --color 0e8a16
# Drop the PAT from the session; gh falls back to your normal login.
Remove-Item Env:GH_TOKEN
```

**Ubuntu (bash)**
```bash
# Read the PAT without echoing it into a shell variable.
read -rs -p "Paste the fine-grained PAT: " FGPAT; echo
# Reading repo contents works (Contents: read); GH_TOKEN applies to this one command only.
GH_TOKEN="$FGPAT" gh api "repos/$GH_REPO/contents/README.md" --jq '"README.md is " + (.size|tostring) + " bytes"'
# Writing fails: the token has no Issues permission.
GH_TOKEN="$FGPAT" gh label create day12-pat-test --repo "$GH_REPO" --color 0e8a16
# Forget the PAT.
unset FGPAT
```

**Expected result:** `README.md is … bytes`, then `HTTP 403: Resource not accessible by personal access token`.
**Portal path:** **Settings → Developer settings → Personal access tokens → Fine-grained tokens → az401-d12-readonly** (expiry, repo, permissions).
**Common errors:** `HTTP 404` on the read: the repo wasn't selected for the token. If README.md doesn't exist in your repo, use any file name from `gh api repos/vijayraavi/az401-lab-app/contents --jq '.[].name'` (*works in both*).

| Same task: "comment on an issue in az401-lab-app" | `GITHUB_TOKEN` | GitHub App token | Fine-grained PAT |
|---|---|---|---|
| Shows as | `github-actions[bot]` | `az401-d12-vijayraavi[bot]` | **you** |
| Lifetime | job (≤ 6 h hosted) | 1 h | up to 366 days (7 here) |
| Secret to store | none | private key (environment secret) | the PAT itself |
| Other repos | no | only repos you installed it on | only repos you selected |
| Survives you leaving | n/a | yes | no |

Sources: [GITHUB_TOKEN](https://docs.github.com/en/actions/concepts/security/github_token), [installation tokens](https://docs.github.com/en/apps/creating-github-apps/authenticating-with-a-github-app/generating-an-installation-access-token-for-a-github-app), [when to build a GitHub App](https://docs.github.com/en/apps/creating-github-apps/about-creating-github-apps/deciding-when-to-build-a-github-app), [managing PATs](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens).

#### Verify Lab B

**PowerShell**
```powershell
# Latest run: each job's conclusion (expect three "success").
$run = gh run list --repo $env:GH_REPO --workflow day12-auth.yml --branch $env:BRANCH --limit 1 --json databaseId --jq ".[0].databaseId"; gh run view $run --repo $env:GH_REPO --json jobs --jq '.jobs[] | {name, conclusion}'
# The issue the app created: the author is the app, not you.
gh issue list --repo $env:GH_REPO --state closed --search "Day 12: created by the GitHub App token" --json number,author --jq '.[] | {number, author: .author.login}'
# The federated credential subject and the repo default token permission.
az identity federated-credential list --identity-name $env:UAMI_GH --resource-group $env:RG_GH --query "[].{name:name, subject:subject}" -o table; gh api "repos/$env:GH_REPO/actions/permissions/workflow"
```

**Ubuntu (bash)**
```bash
# Latest run: each job's conclusion (expect three "success").
RUN=$(gh run list --repo "$GH_REPO" --workflow day12-auth.yml --branch "$BRANCH" --limit 1 --json databaseId --jq '.[0].databaseId'); gh run view "$RUN" --repo "$GH_REPO" --json jobs --jq '.jobs[] | {name, conclusion}'
# The issue the app created: the author is the app, not you.
gh issue list --repo "$GH_REPO" --state closed --search "Day 12: created by the GitHub App token" --json number,author --jq '.[] | {number, author: .author.login}'
# The federated credential subject and the repo default token permission.
az identity federated-credential list --identity-name "$UAMI_GH" --resource-group "$RG_GH" --query "[].{name:name, subject:subject}" -o table; gh api "repos/$GH_REPO/actions/permissions/workflow"
```

**Expected result:** `oidc-azure`, `github-token`, `app-token` all `success`; the issue author is the app (`gh` prints `app/az401-d12-vijayraavi`; the web shows `az401-d12-vijayraavi[bot]`), not `vijayraavi`; subject `repo:vijayraavi@11045643/az401-lab-app@1473385359:environment:day12-azure`; `"default_workflow_permissions":"read"` ([gh run view](https://cli.github.com/manual/gh_run_view), [gh issue list](https://cli.github.com/manual/gh_issue_list)).

#### Cleanup Lab B (you run it; nothing was deleted for you)

**PowerShell**
```powershell
# Put the repo's default workflow permissions back to the values saved in Step B3.
$b = Get-Content "$env:WORK/gh-workflow-perms-before.json" | ConvertFrom-Json; gh api -X PUT "repos/$env:GH_REPO/actions/permissions/workflow" -f "default_workflow_permissions=$($b.default_workflow_permissions)" -F "can_approve_pull_request_reviews=$($b.can_approve_pull_request_reviews.ToString().ToLower())"
# Delete both environments: their variables, the APP_PRIVATE_KEY secret and the branch rule go with them.
foreach ($e in $env:GH_ENV, $env:APP_ENV) { gh api -X DELETE "repos/$env:GH_REPO/environments/$e" }
# Delete the lab branch (the workflow file exists only there).
Set-Location "$env:WORK/gh"; git switch main; git push origin --delete $env:BRANCH
# Optional: delete the closed test issue (needs repo admin; you're the owner).
gh issue delete (gh issue list --repo $env:GH_REPO --state closed --search "Day 12: created by the GitHub App token" --json number --jq ".[0].number") --repo $env:GH_REPO --yes
# Delete the resource group: the UAMI, its federated credential and the Reader assignment.
az group delete --name $env:RG_GH --yes --no-wait
```

**Ubuntu (bash)**
```bash
# Put the repo's default workflow permissions back to the values saved in Step B3.
gh api -X PUT "repos/$GH_REPO/actions/permissions/workflow" -f default_workflow_permissions="$(jq -r .default_workflow_permissions "$WORK/gh-workflow-perms-before.json")" -F can_approve_pull_request_reviews="$(jq -r .can_approve_pull_request_reviews "$WORK/gh-workflow-perms-before.json")"
# Delete both environments: their variables, the APP_PRIVATE_KEY secret and the branch rule go with them.
for e in "$GH_ENV" "$APP_ENV"; do gh api -X DELETE "repos/$GH_REPO/environments/$e"; done
# Delete the lab branch (the workflow file exists only there).
cd "$WORK/gh" && git switch main && git push origin --delete "$BRANCH"
# Optional: delete the closed test issue (needs repo admin; you're the owner).
gh issue delete "$(gh issue list --repo "$GH_REPO" --state closed --search "Day 12: created by the GitHub App token" --json number --jq '.[0].number')" --repo "$GH_REPO" --yes
# Delete the resource group: the UAMI, its federated credential and the Reader assignment.
az group delete --name "$RG_GH" --yes --no-wait
```

Then in the browser (no CLI/API for these):
1. **Settings → Developer settings → Personal access tokens → Fine-grained tokens → az401-d12-readonly → Delete** (it would expire in 7 days anyway) ([managing PATs](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens)).
2. **Settings → Developer settings → GitHub Apps → az401-d12-vijayraavi → Advanced → Delete GitHub App** (this also removes the installation and its private keys).
3. Optional, both labs: remove the local work folder: PowerShell `Set-Location $HOME; Remove-Item -Recurse -Force $env:WORK`, bash `cd "$HOME" && rm -rf "$WORK"` (each deletes only the clones and JSON files made today).

**Common errors:** `HTTP 422` restoring permissions: `can_approve_pull_request_reviews` must be `true`/`false`; check the saved JSON. `gh issue delete` "could not find": you skipped Step B5 or already deleted it.

#### Low-cost notes (Lab B)
- UAMI, FIC and role assignment cost nothing ([managed identities overview](https://learn.microsoft.com/en-us/entra/identity/managed-identities-azure-resources/overview)).
- Three short jobs on standard GitHub-hosted runners in a **public** repo are free ([Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions)).
- GitHub Apps, environments, variables and secrets have no charge on public repos ([manage environments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)).

---
### Optional (10 min, ₹0): ask Copilot and the MCP servers

With the Azure DevOps remote MCP Server (Entra sign-in) and the GitHub MCP server connected in VS Code agent mode (Day 3) ([remote MCP Server](https://learn.microsoft.com/en-us/azure/devops/mcp-server/remote-mcp-server?view=azure-devops), [GitHub MCP server](https://docs.github.com/en/copilot/how-tos/provide-context/use-mcp/use-the-github-mcp-server)):
1. *"List the service connections in project az401-lab and tell me which ones are not workload identity federation or still use the vstoken.dev.azure.com issuer."*
2. *"Review .github/workflows in vijayraavi/az401-lab-app: which jobs have no `permissions:` block, which use `pull_request_target`, and which actions aren't pinned to a major version or SHA?"*
3. *"Explain why the `sub` claim of a job with `environment: day12-azure` in a repo created after 15 July 2026 contains `@<id>` segments, and write the matching `az identity federated-credential create` command."*

Treat the answers as a draft: check them against the docs linked above. MCP tools run with **your** permissions, and Copilot cloud agent uses MCP tools without asking ([extend cloud agent with MCP](https://docs.github.com/en/copilot/how-tos/use-copilot-agents/coding-agent/extend-coding-agent-with-mcp)).

## 3. Exam traps

| Trap | Right answer | Source |
|---|---|---|
| "Use `az devops service-endpoint azurerm create` to create a WIF connection" | It only takes a secret or certificate. Use `az devops service-endpoint create --service-endpoint-configuration` with `scheme: WorkloadIdentityFederation`, `creationMode: Manual` | [azurerm create](https://learn.microsoft.com/en-us/cli/azure/devops/service-endpoint/azurerm?view=azure-cli-latest), [automate WIF](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/automate-service-connections?view=azure-devops) |
| Create the FIC first, then the connection | The FIC needs the connection's **issuer + subject**, so connection first (draft in the portal) | [automate WIF](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/automate-service-connections?view=azure-devops), [manual WIF](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/configure-workload-identity?view=azure-devops) |
| "Grant access permission to all pipelines" for convenience | Authorize pipelines individually; add approvals/checks on production connections | [manual WIF](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/configure-workload-identity?view=azure-devops) |
| A WIF connection broke after renaming the project | The subject changed → `AADSTS700213`; update the FIC subject | [troubleshoot WIF](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/troubleshoot-workload-identity?view=azure-devops) |
| GitHub FIC subject `repo:owner/repo:environment:prod` for a repo created in Nov 2026 | `repo:owner@OWNER_ID/repo@REPO_ID:environment:prod` (immutable) | [GitHub OIDC reference](https://docs.github.com/en/actions/reference/security/oidc) |
| `permissions: id-token: write` alone, then `actions/checkout` fails | Listing any permission sets the rest to `none`; add `contents: read` | [workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax) |
| Use a PAT so a workflow's push triggers another workflow | Prefer a **GitHub App** token: it triggers workflows, isn't tied to a person, lasts 1 h | [GITHUB_TOKEN](https://docs.github.com/en/actions/concepts/security/github_token), [when to build a GitHub App](https://docs.github.com/en/apps/creating-github-apps/about-creating-github-apps/deciding-when-to-build-a-github-app) |
| Use a **global** Azure DevOps PAT for a script across orgs | Global PATs can't be created and stop working 27 Jan 2027; use Entra tokens or org-scoped PATs | [use PATs](https://learn.microsoft.com/en-us/azure/devops/organizations/accounts/use-personal-access-tokens-to-authenticate?view=azure-devops) |
| A user with Basic can't see Test Plans | Access level (Basic + Test Plans), not a permission | [access levels](https://learn.microsoft.com/en-us/azure/devops/organizations/security/access-levels?view=azure-devops) |
| Allow in Contributors + Deny in another group | **Deny** generally wins | [about permissions](https://learn.microsoft.com/en-us/azure/devops/organizations/security/about-permissions?view=azure-devops) |
| System-assigned MI for an Azure DevOps pipeline | Pipelines run outside your resources: use a **user-assigned** MI or app registration with a FIC (agent-assigned MI is legacy) | [connect to Azure](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/connect-to-azure?view=azure-devops), [managed identities overview](https://learn.microsoft.com/en-us/entra/identity/managed-identities-azure-resources/overview) |

## 4. Key takeaways

1. **Managed identity** for Azure-hosted code; for pipelines, an **app registration or user-assigned MI + federated credential**; client secrets last ([SP and MI](https://learn.microsoft.com/en-us/azure/devops/integrate/get-started/authentication/service-principal-managed-identity?view=azure-devops)).
2. **FIC = issuer + subject + audience** (`api://AzureADTokenExchange`); max 20 per identity; flexible FICs (preview) add wildcards ([flexible FIC](https://learn.microsoft.com/en-us/entra/workload-id/workload-identities-flexible-federated-identity-credentials)).
3. **ADO WIF connection:** Entra issuer by default; Azure DevOps issuer retires **1 Jul 2027**; automate in order identity → connection (`creationMode: Manual`) → FIC → RBAC ([automate WIF](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/automate-service-connections?view=azure-devops)).
4. **Connection security:** roles Reader/User/Creator/Administrator, per-pipeline authorization, approvals and checks; unused ARM connections may be disabled after 100 days ([pipeline security](https://learn.microsoft.com/en-us/azure/devops/pipelines/policies/permissions?view=azure-devops), [connect to Azure](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/connect-to-azure?view=azure-devops)).
5. **GitHub OIDC:** `id-token: write`, `azure/login@v3`, subject from environment/branch/PR, **immutable** `OWNER@ID/REPO@ID` for repos created after 15 Jul 2026 ([GitHub OIDC reference](https://docs.github.com/en/actions/reference/security/oidc)).
6. **`GITHUB_TOKEN`:** default read; `permissions: {}` at the top, grant per job; it can't trigger new runs (except dispatch events) ([GITHUB_TOKEN](https://docs.github.com/en/actions/concepts/security/github_token)).
7. **GitHub App** for cross-repo/org automation: 1-hour, narrowed installation tokens via `actions/create-github-app-token@v3` ([installation tokens](https://docs.github.com/en/apps/creating-github-apps/authenticating-with-a-github-app/generating-an-installation-access-token-for-a-github-app)).
8. **PATs last:** GitHub fine-grained over classic; ADO org-scoped, minimal scopes, short life, policies + auto-revoke; prefer Entra tokens ([managing PATs](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens), [PAT policies](https://learn.microsoft.com/en-us/azure/devops/organizations/accounts/manage-pats-with-policies-for-administrators?view=azure-devops)).
9. **ADO permissions:** access level (features) + groups (permissions) + teams (also groups); Deny wins; CLI = namespace + token + bit ([about permissions](https://learn.microsoft.com/en-us/azure/devops/organizations/security/about-permissions?view=azure-devops)).
10. **Agents:** Copilot cloud agent uses OIDC via `copilot-setup-steps.yml` (`environment: copilot`) and `COPILOT_MCP_` secrets; Foundry agents get Entra **agent identities** ([extend cloud agent with MCP](https://docs.github.com/en/copilot/how-tos/use-copilot-agents/coding-agent/extend-coding-agent-with-mcp), [Foundry agent identity](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/agent-identity)).

## Sources

Every source below was read on 5 Dec 2026 (IST).

**Exam**
- [AZ-401 study guide](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/az-401)

**Identities and workload identity federation**
- [Workload identity federation](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation) · [Create a trust (app)](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation-create-trust) · [Create a trust (UAMI)](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation-create-trust-user-assigned-managed-identity) · [Flexible FIC (preview)](https://learn.microsoft.com/en-us/entra/workload-id/workload-identities-flexible-federated-identity-credentials) · [Managed identities overview](https://learn.microsoft.com/en-us/entra/identity/managed-identities-azure-resources/overview) · [Built-in roles](https://learn.microsoft.com/en-us/azure/role-based-access-control/built-in-roles) · [Foundry agent identity](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/agent-identity)

**Azure DevOps service connections and pipelines**
- [Connect to Azure (ARM service connection)](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/connect-to-azure?view=azure-devops) · [Manual WIF setup](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/configure-workload-identity?view=azure-devops) · [Automate WIF service connections](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/automate-service-connections?view=azure-devops) · [Troubleshoot WIF](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/troubleshoot-workload-identity?view=azure-devops) · [Azure DevOps service connection (Entra workload identity)](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/add-devops-entra-service-connection?view=azure-devops) · [Pipeline security](https://learn.microsoft.com/en-us/azure/devops/pipelines/policies/permissions?view=azure-devops) · [Job access tokens](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/access-tokens?view=azure-devops) · [AzureCLI@2](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/azure-cli-v2?view=azure-pipelines) · [Pipeline Permissions – Update](https://learn.microsoft.com/en-us/rest/api/azure/devops/approvalsandchecks/pipeline-permissions/update-pipeline-permisions-for-resource?view=azure-devops-rest-7.1) · [Parallel jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/licensing/concurrent-jobs?view=azure-devops) · [Roadmap](https://learn.microsoft.com/en-us/azure/devops/release-notes/features-timeline?view=azure-devops) · [Sprint 270](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/sprint-270-update)

**Azure DevOps auth, permissions and CLI**
- [Use PATs](https://learn.microsoft.com/en-us/azure/devops/organizations/accounts/use-personal-access-tokens-to-authenticate?view=azure-devops) · [PAT policies](https://learn.microsoft.com/en-us/azure/devops/organizations/accounts/manage-pats-with-policies-for-administrators?view=azure-devops) · [Entra auth for Azure DevOps](https://learn.microsoft.com/en-us/azure/devops/integrate/get-started/authentication/entra?view=azure-devops) · [SP and MI for Azure DevOps](https://learn.microsoft.com/en-us/azure/devops/integrate/get-started/authentication/service-principal-managed-identity?view=azure-devops) · [Entra tokens with CLI](https://learn.microsoft.com/en-us/azure/devops/cli/entra-tokens?view=azure-devops) · [Access levels](https://learn.microsoft.com/en-us/azure/devops/organizations/security/access-levels?view=azure-devops) · [Default permissions](https://learn.microsoft.com/en-us/azure/devops/organizations/security/permissions-access?view=azure-devops) · [About permissions](https://learn.microsoft.com/en-us/azure/devops/organizations/security/about-permissions?view=azure-devops) · [Namespace reference](https://learn.microsoft.com/en-us/azure/devops/organizations/security/namespace-reference?view=azure-devops) · [Manage tokens and namespaces](https://learn.microsoft.com/en-us/azure/devops/organizations/security/manage-tokens-namespaces?view=azure-devops) · [Add teams](https://learn.microsoft.com/en-us/azure/devops/organizations/settings/add-teams?view=azure-devops) · [Remote MCP Server](https://learn.microsoft.com/en-us/azure/devops/mcp-server/remote-mcp-server?view=azure-devops)
- CLI: [az devops service-endpoint](https://learn.microsoft.com/en-us/cli/azure/devops/service-endpoint?view=azure-cli-latest) · [az devops service-endpoint azurerm](https://learn.microsoft.com/en-us/cli/azure/devops/service-endpoint/azurerm?view=azure-cli-latest) · [az devops security permission](https://learn.microsoft.com/en-us/cli/azure/devops/security/permission?view=azure-cli-latest) · [az devops security group](https://learn.microsoft.com/en-us/cli/azure/devops/security/group?view=azure-cli-latest) · [az devops team](https://learn.microsoft.com/en-us/cli/azure/devops/team?view=azure-cli-latest) · [az devops user](https://learn.microsoft.com/en-us/cli/azure/devops/user?view=azure-cli-latest) · [az ad sp](https://learn.microsoft.com/en-us/cli/azure/ad/sp?view=azure-cli-latest) · [az ad app federated-credential](https://learn.microsoft.com/en-us/cli/azure/ad/app/federated-credential?view=azure-cli-latest) · [az identity federated-credential](https://learn.microsoft.com/en-us/cli/azure/identity/federated-credential?view=azure-cli-latest) · [az role assignment](https://learn.microsoft.com/en-us/cli/azure/role/assignment?view=azure-cli-latest) · [az group](https://learn.microsoft.com/en-us/cli/azure/group?view=azure-cli-latest)

**GitHub**
- [GitHub OIDC reference (immutable subject claims)](https://docs.github.com/en/actions/reference/security/oidc) · [OIDC concepts](https://docs.github.com/en/actions/concepts/security/openid-connect) · [OIDC in Azure (GitHub Docs)](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-azure) · [OIDC with Azure (Learn)](https://learn.microsoft.com/en-us/azure/developer/github/connect-from-azure-openid-connect) · [azure/login](https://github.com/Azure/login) · [REST: OIDC](https://docs.github.com/en/rest/actions/oidc) · [GITHUB_TOKEN](https://docs.github.com/en/actions/concepts/security/github_token) · [Workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax) · [REST: Actions permissions](https://docs.github.com/en/rest/actions/permissions) · [Manage environments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments) · [REST: environments](https://docs.github.com/en/rest/deployments/environments) · [REST: deployment branch policies](https://docs.github.com/en/rest/deployments/branch-policies) · [When to build a GitHub App](https://docs.github.com/en/apps/creating-github-apps/about-creating-github-apps/deciding-when-to-build-a-github-app) · [App auth in Actions](https://docs.github.com/en/apps/creating-github-apps/authenticating-with-a-github-app/making-authenticated-api-requests-with-a-github-app-in-a-github-actions-workflow) · [Installation tokens](https://docs.github.com/en/apps/creating-github-apps/authenticating-with-a-github-app/generating-an-installation-access-token-for-a-github-app) · [Register with URL parameters](https://docs.github.com/en/apps/sharing-github-apps/registering-a-github-app-using-url-parameters) · [actions/create-github-app-token](https://github.com/actions/create-github-app-token) · [Managing PATs](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens) · [Repository roles](https://docs.github.com/en/organizations/managing-user-access-to-your-organizations-repositories/managing-repository-roles/repository-roles-for-an-organization) · [Personal repo permissions](https://docs.github.com/en/account-and-profile/reference/permission-levels-for-a-personal-account-repository) · [Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions) · [Extend Copilot cloud agent with MCP](https://docs.github.com/en/copilot/how-tos/use-copilot-agents/coding-agent/extend-coding-agent-with-mcp) · [GitHub MCP server](https://docs.github.com/en/copilot/how-tos/provide-context/use-mcp/use-the-github-mcp-server) · CLI: [gh variable set](https://cli.github.com/manual/gh_variable_set) · [gh secret set](https://cli.github.com/manual/gh_secret_set) · [gh run view](https://cli.github.com/manual/gh_run_view) · [gh issue list](https://cli.github.com/manual/gh_issue_list) · [gh manual](https://cli.github.com/manual/)

**Changelogs**
- [Immutable subject claims (23 Apr 2026)](https://github.blog/changelog/2026-04-23-immutable-subject-claims-for-github-actions-oidc-tokens/) · [OIDC custom properties (12 Mar 2026)](https://github.blog/changelog/2026-03-12-actions-oidc-tokens-now-support-repository-custom-properties/) · [Expanded OIDC for Dependabot/code scanning (19 May 2026)](https://github.blog/changelog/2026-05-19-expanded-oidc-support-for-dependabot-and-code-scanning/) · [Agentic workflows without PAT (11 Jun 2026)](https://github.blog/changelog/2026-06-11-agentic-workflows-no-longer-need-a-personal-access-token/) · [Copilot CLI without PAT (2 Jul 2026)](https://github.blog/changelog/2026-07-02-copilot-cli-no-longer-needs-a-personal-access-token-in-github-actions/) · [Stateless installation tokens (2 Oct 2026)](https://github.blog/changelog/2026-10-02-stateless-github-app-installation-tokens-rolled-out/) · [GitHub App least privilege (13 Oct 2026)](https://github.blog/changelog/2026-10-13-github-app-improvements-for-least-privilege-and-management/) · [Expiring user tokens required (4 Dec 2026)](https://github.blog/changelog/2026-12-04-require-expiring-user-tokens-for-new-github-apps-and-oauth-apps-ga-ga/)
