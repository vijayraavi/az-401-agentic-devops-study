# Day 12 | Sat 5 Dec 2026 (IST): Authentication & authorization (service principal vs managed identity, workload identity federation service connections, GitHub OIDC, GitHub Apps vs `GITHUB_TOKEN` vs PATs, Azure DevOps permissions, access levels and teams)

- [lesson.md](lesson.md): concepts and labs.
  - **Concepts:**
    - Service principal vs managed identity (system- vs user-assigned), and when a pipeline should use an app registration or a user-assigned managed identity with a federated credential.
    - Workload identity federation: issuer + subject + audience `api://AzureADTokenExchange`, 20 FICs per identity, flexible FICs (preview), `AADSTS700213`.
    - Azure DevOps ARM service connections with WIF: Entra issuer (Azure DevOps issuer retires 1 Jul 2027, `convert`), automation order (`creationMode: Manual` → FIC → RBAC), service connection roles, per-pipeline authorization, approvals and checks, `addSpnToEnvironment`, the Azure DevOps (Entra) service connection.
    - GitHub Actions OIDC: `id-token: write`, `azure/login@v3`, subject claims (environment, branch, tag, PR) and **immutable** `OWNER@ID/REPO@ID` subjects for repos created after 15 Jul 2026.
    - GitHub credentials: `GITHUB_TOKEN` (permissions, defaults, trigger rules, `copilot-requests`), GitHub Apps (1-hour installation tokens, `actions/create-github-app-token@v3`), fine-grained vs classic PATs.
    - Azure DevOps credentials: Microsoft Entra tokens over PATs, global PAT retirement, PAT policies (tenant and org), auto-revoke of leaked PATs, `System.AccessToken` and job authorization scope.
    - Permissions: access levels (Stakeholder, Basic, Basic + Test Plans), security groups, Allow/Deny/Not set, teams, security namespaces and tokens; GitHub repository roles and environments.
    - Agents and identity: Copilot cloud agent OIDC (`copilot-setup-steps.yml`, `environment: copilot`), `COPILOT_MCP_` secrets, Azure DevOps remote MCP server (Entra), Microsoft Foundry agent identities, and what changed recently.
  - Mermaid diagrams.
  - **Labs A–B:**
    - A: Azure DevOps. App registration (or user-assigned managed identity) → WIF ARM service connection created with `az devops service-endpoint create` (config file) → federated credential from the returned issuer/subject → **Reader** on one resource group → per-pipeline authorization via REST → YAML pipeline with `AzureCLI@2` (a write is blocked, proving least privilege) and `System.AccessToken`. Then a team, a security group, a repo-level **Deny Contribute** with `az devops security permission update`, access levels and PAT policies.
    - B: GitHub (`vijayraavi/az401-lab-app`). User-assigned managed identity + environment-scoped federated credential with the immutable subject, `azure/login@v3` OIDC, repo default `GITHUB_TOKEN` = read with per-job `permissions:`, a GitHub App installation token vs `GITHUB_TOKEN`, and a 7-day read-only fine-grained PAT comparison.
  - User-run cleanup (pipeline, service connection, team and group, app registration, GitHub App, environments, PAT, branches, restore default workflow permissions, then both resource groups) and cost notes: ₹0.
- [cheatsheet.md](cheatsheet.md): one-page summary
- [infographic.png](infographic.png): visual summary (regenerate with `python3 make_infographic.py`)
- [practice-questions.md](practice-questions.md): 5 exam-style questions with answers
