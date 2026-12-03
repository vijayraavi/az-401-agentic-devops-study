# Day 10 Cheat Sheet: Deployment strategies, slots & swap, deployment jobs, hotfix, resiliency (Domain: Pipelines)

**Strategies** ([safe deployment](https://learn.microsoft.com/en-us/devops/operate/safe-deployment-practices), [feature management](https://learn.microsoft.com/en-us/azure/azure-app-configuration/concept-feature-management))
- **Blue-green**: two environments, switch **all** traffic, rollback = switch back → slot **swap**, ACA **labels** (`--label-weight blue=0 green=100`).
- **Canary**: small % of real traffic, watch, increase → slot **Traffic %**, ACA **revision weights**, deployment job `canary: increments`.
- **Rings/tiers**: internal → early adopters → broad; one stage/environment per ring with checks between.
- **Progressive exposure**: umbrella for rings + % + flags + user opt-in.
- **Feature flags** (App Configuration): **Switch** = kill switch, no redeploy; **Rollout** = % / targeting / time window; **Experiment** = variants → **A/B testing** with telemetry.
- **Rolling**: batches on a fixed VM set → `strategy: rolling` + `maxParallel` (number or %), **VM environments only**.

**Deployment jobs** ([deployment jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/deployment-jobs?view=azure-devops))
- `- deployment:` + `environment:` = deployment history. **No auto checkout**. Artifacts are auto-downloaded **only in `deploy`** (`- download: none` to skip). A missing environment is auto-created.
- Hooks: `preDeploy` → `deploy` → `routeTraffic` → `postRouteTraffic` → `on: failure | success`. Each hook is its own job (`pool: server` possible).
- `runOnce` = each hook once. `rolling` = per batch. `canary` = `preDeploy` once, then deploy/route/postRoute **per increment**; vars `strategy.name`, `strategy.action`, `strategy.increment`.
- Outputs: runOnce `<job>.<step>.<var>`, canary `<hook>_<increment>.…`, rolling `<hook>_<resource>.…`.
- One at a time: **Exclusive lock** check + `lockBehavior: sequential | runLatest` (default runLatest) ([checks](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops)). GitHub: `concurrency:` + `cancel-in-progress: false`.

**App Service slots** ([slots](https://learn.microsoft.com/en-us/azure/app-service/deploy-staging-slots), [limits](https://learn.microsoft.com/en-us/azure/azure-resource-manager/management/azure-subscription-service-limits))
- Tiers: **Standard 5**, **Premium/Isolated 20**, Free/Basic **none**. Slots are free and share the plan's instances. Can't scale down below the slot count in use.
- Swap: apply target's **slot settings** to source → restart + **warm up** → switch routing. The target stays online. A failed restart reverts.
- Swapped: app settings/conn strings (unless sticky), framework, WebSockets, handler mappings, public certs. **Not swapped**: custom domains, TLS/private certs, **scale**, Always On, IP restrictions, CORS, **managed identity**, VNet, `*_EXTENSION_VERSION`.
- Sticky: **Deployment slot setting** / `--slot-settings KEY=VALUE`.
- **Swap with preview**: `--action preview` → `swap` | `reset`. Not with site auth enabled. Task: `AzureAppServiceManage@0` Start Swap With Preview / Complete Swap / Cancel Swap.
- **Auto swap**: not on **Linux** or Web App for Containers.
- Warm-up: `WEBSITE_SWAP_WARMUP_PING_PATH`, `WEBSITE_SWAP_WARMUP_PING_STATUSES` (code not listed → **swap stopped**).
- Canary: `az webapp traffic-routing set --distribution staging=20`; cookie `x-ms-routing-name` pins clients **1 h**; `?x-ms-routing-name=staging|self`. **Rollback = swap again.**

**Container Apps** ([revisions](https://learn.microsoft.com/en-us/azure/container-apps/revisions), [traffic](https://learn.microsoft.com/en-us/azure/container-apps/traffic-splitting))
- Modes: **Single** (default; a failed revision never gets traffic), **Multiple** (split), **Labels** (preview). Weights total **100**.
- Pin stable **by name** before a canary (the default rule sends traffic to the latest revision). `--revision-suffix <sha>` → `<app>--<sha>`. Label URL `<app>---<label>.<domain>`.

**Order · hotfix · resiliency**
- `dependsOn: [Build, DB]` / `needs:`. Additive DB change **before** the app, because swap-back must still work ([stages](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/stages?view=azure-devops)).
- Hotfix: `hotfix/*` branch → **same** pipeline and gates, shorter canary via runtime parameter. **Out-of-order stage execution** (Sprint 281) needs **Manage stage run order**; blocked by `isSkippable: false` ([Sprint 281](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/sprint-281-update)).
- Health check: 1-min pings, 10 failures (2–10 via `WEBSITE_HEALTHCHECK_MAXPINGFAILURES`) → out of LB; unhealthy 1 h → replaced (max 1/h, 3/day/plan) ([health check](https://learn.microsoft.com/en-us/azure/app-service/monitor-instances-health-check)).
- Gates: **Query Azure Monitor alerts** check (ADO); custom deployment protection rules, max **6** per environment (GitHub) ([GitHub envs](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments)).

**Artifacts & tasks**: `AzureWebApp@1` (zip, `deployToSlotOrASE`/`slotName`) · `AzureContainerApps@1` · `KubernetesManifest@1` (canary) · `AzureCLI@2` (scripts) · `SqlAzureDacpacDeployment@1` (DACPAC/SQLCMD) · GitHub: `azure/login@v3` + `az`, `azure/webapps-deploy`.

**Secretless** ([WIF](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/connect-to-azure?view=azure-devops), [Sprint 276](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/sprint-276-update), [GitHub OIDC](https://docs.github.com/en/actions/reference/security/oidc), [azure/login](https://github.com/Azure/login))
- ADO: ARM service connection + **workload identity federation**. Entra issuer is the default; the Azure DevOps issuer (`vstoken.dev.azure.com`) retires **1 Jul 2027**.
- GitHub: `permissions: id-token: write` + `azure/login@v3` (`client-id`, `tenant-id`, `subscription-id`). v2 = maintenance only.
- Subject: `…:environment:<env>` when the job uses an environment, else `…:ref:refs/heads/<branch>`. Repos created after **15 Jul 2026** use the immutable `repo:OWNER@ID/REPO@ID:…` format. A mismatch gives `AADSTS700213`.

**Lab costs**: S1 Linux ≈ **₹8.18/h** (P0v3 ₹7.62/h, B1 has no slots) → delete the RG the same day. ACA Consumption free grant (180k vCPU-s, 360k GiB-s, 2M requests/month) → ₹0 ([ACA pricing](https://azure.microsoft.com/en-us/pricing/details/container-apps/)).
