# Day 10 | Thu 3 Dec 2026 (IST): Deployment strategies (blue-green, canary, ring, progressive exposure, feature flags, A/B), dependency ordering, slots and swap, rolling deployments, hotfix path, resiliency, and deploying containers/binaries/scripts/DB tasks

- [lesson.md](lesson.md): concepts and labs.
  - **Concepts:**
    - Strategy comparison and a decision flow: blue-green, canary, rings, progressive exposure, feature flags (Switch / Rollout / Experiment), A/B testing, rolling.
    - Azure Pipelines deployment jobs: `runOnce` / `rolling` (VM only, `maxParallel`) / `canary` (`increments`), lifecycle hooks, output-variable syntax, Exclusive lock + `lockBehavior`.
    - App Service slots: tiers and slot counts, swap sequence, swapped vs sticky settings, swap with preview, auto swap (not on Linux), warm-up settings, Traffic % canary, rollback by swap.
    - Container Apps revisions: single / multiple / labels (preview), traffic weights, pinning the stable revision, label URLs.
    - Dependency ordering (DB before app), hotfix path (out-of-order stage execution, Sprint 281), resiliency (Health check, Azure Monitor alert checks, `on: failure`).
    - Tasks for containers, binaries, scripts and databases; secretless identity (WIF with the Entra issuer, `azure/login@v3` OIDC, **immutable subject claims**).
    - Copilot and GitHub Agentic Workflows around deployments, plus what changed recently.
  - Mermaid diagrams.
  - **Labs A–C:**
    - A: Azure DevOps on Azure. Linux **S1** web app + `staging` slot (sticky `SLOT_LABEL`, health check, swap warm-up), WIF service connection scoped to the resource group, 3-stage YAML (Build → DB script → Deploy) with a `runOnce` deployment job: deploy to staging → route canary % → probe `/health` → swap on success / clear routing on failure. Then a broken release and its rollback, a warm-up-blocked swap, swap with preview + reset, rollback by swap, and a hotfix run.
    - B: GitHub on Azure. Image to GHCR, Azure Container Apps (multiple revisions) via `azure/login@v3` **OIDC** with a user-assigned managed identity and immutable-format federated credentials; 20% canary → health probes → required-reviewer promotion → 100%; automatic rollback on a bad release.
    - C (optional): App Configuration Free-tier kill switch and Copilot prompts.
  - User-run cleanup (delete `rg-az401-day10` the same day) and cost notes: S1 Linux ≈ ₹8.18/hour, Container Apps ≈ ₹0 in the free grant.
- [cheatsheet.md](cheatsheet.md): one-page summary
- [infographic.png](infographic.png): visual summary (regenerate with `python3 make_infographic.py`)
- [practice-questions.md](practice-questions.md): 5 exam-style questions with answers
