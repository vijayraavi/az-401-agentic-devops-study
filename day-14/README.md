# Day 14 | Mon 7 Dec 2026 (IST): Scanning (GitHub Advanced Security, GitHub Advanced Security for Azure DevOps, Dependabot and dependency review, Copilot Autofix, Defender for Cloud DevOps security connectors)

- [lesson.md](lesson.md): concepts and labs.
  - **Concepts:**
    - Strategy: prevent (push protection, dependency review, PR status checks) → detect (secret, code, dependency scanning) → fix (Dependabot security updates, Copilot Autofix) → govern (Defender for Cloud DevOps security).
    - GitHub: **Secret Protection ($19) / Code Security ($30)** per active committer (Team/Enterprise), what's free on public repos, push protection and bypass reasons, CodeQL default vs advanced setup (`codeql-action@v4`), SARIF upload with `category`, Copilot Autofix (REST autofix + commits), Dependabot alerts/security updates, `dependency-review-action@v5`, REST enablement APIs.
    - GHAzDO: products and **active-committer billing** (90 days, deduplicated per subscription; INR retail prices; spending-limit subscriptions can't pay), repo/project/org enablement, permissions, push protection + `skip-secret-scanning:true`, dependency scanning, CodeQL **default setup** (no Go/Swift) vs **advanced** (`AdvancedSecurity-Codeql-Init@1`/`Autobuild@1`/`Analyze@1`), `AdvancedSecurity-Publish@1`, PR status checks `NewHighAndCritical`/`AllHighAndCritical`, Autofix (preview), REST on `advsec.dev.azure.com`.
    - Defender for Cloud: ADO/GitHub/GitLab connectors, permissions (PCA + Basic, OAuth policy, Organization Owner), regions (no India), foundational (free) vs Defender CSPM (paid), MSDO, agentless code scanning (preview), `az security security-connector` (preview).
    - Agents: Copilot cloud agent security validation (CodeQL, advisory DB, secret scanning, no GHAS license), GitHub MCP server `run_secret_scanning`, recent changes table.
  - Mermaid diagrams.
  - **Labs 0, A–C:**
    - 0: intentionally vulnerable Flask sample (shell + SQL injection, debug mode, old Flask/requests/urllib3).
    - A (optional, paid ≈ ₹150/day for 1 committer on both products): Azure DevOps. Billing gate (spending limit) → repo `az401-day14-ghazdo` → enable Secret Protection + Code Security → push protection demo → pipeline with CodeQL Init/Analyze, Dependency-Scanning, Bandit SARIF via Publish → alerts via REST → `NewHighAndCritical` PR check with PyYAML 5.3.1.
    - B (₹0): GitHub public repo `vijayraavi/az401-day14-scanning`. REST enablement → GH013 push block with GitHub's dummy token → CodeQL default setup + Copilot Autofix PR → Bandit SARIF upload → Dependabot alerts/PRs → dependency review fails a PR adding PyYAML 5.3.1 → optional MCP/agent secret scanning.
    - C (₹0, foundational CSPM): Defender for Cloud Azure DevOps connector (portal OAuth, Central US) + CLI verification; optional GitHub connector.
  - User-run cleanup (disable GHAzDO products first to stop billing; PRs, branches, pipeline, policy, repos; connectors and `rg-az401-day14`) and cost notes.
- [cheatsheet.md](cheatsheet.md): one-page summary
- [infographic.png](infographic.png): visual summary (regenerate with `python3 make_infographic.py`)
- [practice-questions.md](practice-questions.md): 5 exam-style questions with answers
