# Day 10 Practice Questions (exam style)

### Q1
A Linux web app runs on an App Service plan in the **Standard** tier. You deploy each release to a `staging` slot and swap it into production. The app reads a connection string `PaymentsDb`. Staging must always point to the test database, and production must always point to the live database, before and after every swap. The deployment must also be stopped automatically if the new build doesn't return HTTP 200 from `/health` during warm-up. What should you configure?

- **A.** Mark `PaymentsDb` as a **deployment slot setting** in each slot, and add the app settings `WEBSITE_SWAP_WARMUP_PING_PATH=/health` and `WEBSITE_SWAP_WARMUP_PING_STATUSES=200`.
- **B.** Enable **auto swap** from `staging` to production, and set `WEBSITE_HEALTHCHECK_MAXPINGFAILURES=2`.
- **C.** Store `PaymentsDb` only in the production slot, and use **swap with preview** for every release.
- **D.** Scale the plan to Premium v3, and configure Health check on the `/health` path.

**Answer: A.** Settings marked as **slot settings** (sticky) stay with their slot during a swap, so each slot keeps its own database. With the warm-up app settings, App Service pings `/health` on the source slot before switching routing, and stops the swap if the status code isn't in the list. Auto swap **isn't supported on Linux** web apps. Swap with preview applies production's settings to the source temporarily, but on its own doesn't keep a value pinned to a slot. Premium isn't needed: Standard already supports 5 slots. Health check removes unhealthy instances from the load balancer; it doesn't gate a swap. [Source](https://learn.microsoft.com/en-us/azure/app-service/deploy-staging-slots), [health check](https://learn.microsoft.com/en-us/azure/app-service/monitor-instances-health-check)

### Q2
Your Azure Pipelines YAML deploys a web app with a deployment job using `strategy: runOnce`. After traffic is routed to the new version, the pipeline must probe it for five minutes. If any probe fails, it must run steps that send all traffic back to the previous version. Where should you put the probe steps and the rollback steps?

- **A.** Probes in `preDeploy`; rollback in `on: success`.
- **B.** Probes in `postRouteTraffic`; rollback in `on: failure`.
- **C.** Probes in `routeTraffic`; rollback in a separate stage with `condition: always()`.
- **D.** Probes in `deploy`; rollback in `postRouteTraffic`.

**Answer: B.** The lifecycle hooks are `preDeploy` (initialize), `deploy`, `routeTraffic` (serve traffic to the new version), `postRouteTraffic` (typically monitor health for a defined interval after routing), and `on: failure` / `on: success` (rollback or clean-up). Health checks after routing go in `postRouteTraffic`. If that hook fails, `on: failure` runs the rollback. A separate `always()` stage would run even when everything succeeded. [Source](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/deployment-jobs?view=azure-devops)

### Q3
A team ships a new recommendation engine. They need to: release it first to internal staff and 5% of customers, raise the percentage over a week, and switch it off for everyone within seconds if error rates spike, **without redeploying**. Which approach meets all the requirements with the least effort?

- **A.** Blue-green deployment with App Service deployment slots.
- **B.** A rolling deployment job with `maxParallel: 5%`.
- **C.** An Azure App Configuration **Rollout** feature flag with targeting (internal group + default percentage), turned off as a kill switch when needed.
- **D.** A canary deployment job with `increments: [5, 100]`.

**Answer: C.** A Rollout flag supports percentage-based gradual release and targeted access for specific users or groups. Turning a flag off disables the feature instantly without redeploying code (the Switch / kill-switch use case). Blue-green switches **all** users at once. Rolling and canary deployment jobs change which *servers or traffic* get new *code*, and rolling back still means another deployment action rather than a configuration flip. [Source](https://learn.microsoft.com/en-us/azure/azure-app-configuration/concept-feature-management), [safe deployment practices](https://learn.microsoft.com/en-us/devops/operate/safe-deployment-practices)

### Q4
A container app runs in **multiple** revision mode. Revision `api--v7` serves 100% of traffic through the default rule that sends traffic to the latest revision. You deploy image `v8` with `az containerapp update --revision-suffix v8`, and want only **10%** of requests on `api--v8` until it's verified. Users report they're all on v8 a few seconds after the update. What should you have done before the update?

- **A.** Switch the app to **single** revision mode.
- **B.** Pin traffic by revision name, e.g. `az containerapp ingress traffic set --revision-weight api--v7=100`, then after the update set `api--v7=90 api--v8=10`.
- **C.** Add the label `canary` to `api--v8` and set `--label-weight canary=10` without changing anything else.
- **D.** Set `--min-replicas 0` so that the new revision starts cold.

**Answer: B.** By default ingress sends all traffic to the latest revision. In multiple revision mode you split traffic by **revision weight** (or label weight), and the weights must total 100%. Pinning the stable revision by name first means a new revision starts with no traffic until you route to it. Single mode switches 100% to the new revision once it's ready. A label weight alone, applied after the latest-revision rule has already moved the traffic, doesn't restore v7. Scaling settings don't affect routing. [Source](https://learn.microsoft.com/en-us/azure/container-apps/traffic-splitting), [revisions](https://learn.microsoft.com/en-us/azure/container-apps/revisions)

### Q5
A GitHub Actions job in repository `contoso/shop` (created in **September 2026**) deploys to Azure with `azure/login@v3` and uses `environment: production`. Sign-in fails with `AADSTS700213: No matching federated identity record found`. The Microsoft Entra app's federated credential has the subject `repo:contoso/shop:ref:refs/heads/main`. What should the federated credential's subject be?

- **A.** `repo:contoso/shop:environment:production`
- **B.** `repo:contoso@<owner-id>/shop@<repo-id>:environment:production`
- **C.** `repo:contoso@<owner-id>/shop@<repo-id>:ref:refs/heads/main`
- **D.** `https://token.actions.githubusercontent.com`

**Answer: B.** When a job references an environment, the token's `sub` claim uses `…:environment:<name>` instead of the branch ref. Repositories created after **15 July 2026** use **immutable subject claims**, which add the numeric owner and repository IDs: `repo:OWNER@OWNER-ID/REPO@REPO-ID:…`. Both sides must use the same format. Option A has the old name-only format, C has the wrong claim type for an environment job, and D is the issuer, not the subject. [Source](https://docs.github.com/en/actions/reference/security/oidc), [azure/login](https://github.com/Azure/login)
