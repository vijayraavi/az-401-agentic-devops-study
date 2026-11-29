# Day 6 Cheat Sheet: Package management: Azure Artifacts feeds, views, upstreams vs GitHub Packages; SemVer vs CalVer; pipeline artifact versioning (Domain 3, 35–40%)

**Pick the tool** ([Azure Artifacts](https://learn.microsoft.com/en-us/azure/devops/artifacts/start-using-azure-artifacts?view=azure-devops), [GitHub Packages permissions](https://docs.github.com/en/packages/learn-github-packages/about-permissions-for-github-packages), [npm registry](https://docs.github.com/en/packages/working-with-a-github-packages-registry/working-with-the-npm-registry), [GitHub billing](https://docs.github.com/en/billing/concepts/product-billing/github-packages))

| | Azure Artifacts | GitHub Packages |
|---|---|---|
| Types | NuGet, npm, Maven/Gradle, Python, Cargo, **Universal** (≤ 4 TiB) | npm, NuGet, Maven, Gradle, RubyGems, **ghcr.io** |
| Container | **Feed**, project- or org-scoped | User/org namespace. npm **must be scoped** `@owner/pkg` |
| Quality | **Views** `@Local` → `@Prerelease` → `@Release` | No views. Use prereleases + **dist-tags** |
| Public proxy | **Upstream sources** (npmjs, nuget.org, PyPI, Maven Central, feeds) | None. `.npmrc` sends only `@owner` to `npm.pkg.github.com` |
| CI auth | Build service identity via `npmAuthenticate@0` / `NuGetAuthenticate@1`. Cross-org: Azure DevOps service connection (WIF) | `GITHUB_TOKEN` + `permissions: packages: write`. Developers: PAT (classic) only |
| Free | **2 GiB per org**, then publishing blocked until billing | Public free. Private: Free 500 MB, Pro/Team 2 GB, GHEC 50 GB (shared with Actions artifacts) |

**Feeds & roles** ([feeds](https://learn.microsoft.com/en-us/azure/devops/artifacts/concepts/feeds?view=azure-devops), [permissions](https://learn.microsoft.com/en-us/azure/devops/artifacts/feeds/feed-permissions?view=azure-devops))
- **Reader** (download) < **Feed and Upstream Reader / Collaborator** (+ save from upstream) < **Feed Publisher / Contributor** (+ publish, **promote**, deprecate) < **Owner** (+ delete, upstreams, settings).
- `[Project] Build Service` and `Project Collection Build Service` default to **Collaborator** → grant **Contributor** to publish from a pipeline. PCA and Artifacts Admins are automatically Owners.
- Deleted feed → **recycle bin 30 days**. Name reusable ~15 min after permanent delete. Public projects retire in 2027.

**Views** ([concept](https://learn.microsoft.com/en-us/azure/devops/artifacts/concepts/views?view=azure-devops), [promote](https://learn.microsoft.com/en-us/azure/devops/artifacts/feeds/views?view=azure-devops))
- Always **publish to `@Local`**. Promote = Contributor+, **one-way** (no demotion). Consume via `…/_packaging/FEED@Release/npm/registry/`.
- REST promote (npm): `PATCH pkgs.dev.azure.com/{org}/{proj}/_apis/packaging/feeds/{feed}/npm/{pkg}/versions/{ver}?api-version=7.1` body `{"views":{"op":"add","path":"/views/-","value":"Release"}}`.

**Upstream sources** ([upstreams](https://learn.microsoft.com/en-us/azure/devops/artifacts/concepts/upstream-sources?view=azure-devops))
- **One feed** in `.npmrc` / `nuget.config` (`<clear />`). Search order: published → saved → upstreams in listed order.
- Saved copies are **immutable** and survive upstream removal. **Custom upstreams = npm only**. Public packages appear in 3–6 h. You can't publish a version that already exists upstream.

**SemVer vs CalVer** ([semver.org](https://semver.org/), [calver.org](https://calver.org/), [npm/cli #7910](https://github.com/npm/cli/pull/7910))
- SemVer `MAJOR.MINOR.PATCH-pre+build`: breaking / feature / fix. `1.0.0-alpha < -alpha.1 < -beta < -rc.1 < 1.0.0`. `+build` ignored in precedence. No leading zeros.
- CalVer `YYYY.M.D[.MICRO]` says **when**. **Unpadded** default: npm rewrites `2026.11.09` → `2026.11.9`. `26.04` is not SemVer → rejected.
- npm/Azure Artifacts versions are **immutable**, even after delete. npm 11: prerelease publish needs `--tag next`.

**Pipeline artifact versioning** ([run number](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/run-number?view=azure-devops), [expressions](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/expressions?view=azure-devops), [pipeline artifacts](https://learn.microsoft.com/en-us/azure/devops/pipelines/artifacts/pipeline-artifacts?view=azure-devops), [attestations](https://docs.github.com/en/actions/concepts/security/artifact-attestations))
- ADO `name:` default `$(Date:yyyyMMdd).$(Rev:r)` (UTC). `counter('$(major).$(minor)', 0)` restarts per prefix. `$(Rev:rr)` padding gets stripped by NuGet.
- `publish:` = `PublishPipelineArtifact@1`, `download:` = `DownloadPipelineArtifact@2`: next gen of build artifacts, **not billed**, **deleted with the run**.
- GitHub: `run_number`/tag → version. `upload-artifact@v7` (`retention-days`), `download-artifact@v8`. `actions/attest@v4` (`id-token: write`, `attestations: write`) = SLSA Build L2, free on public repos. Check with `gh attestation verify`.
- Pattern: **one version per run**, prerelease on branches (`1.0.3-ci.812`, `next`), stable on tag/`release` param (`latest`), **promote, never rebuild**.

**Retention** ([ADO retention](https://learn.microsoft.com/en-us/azure/devops/pipelines/policies/retention?view=azure-devops), [delete & recover](https://learn.microsoft.com/en-us/azure/devops/artifacts/how-to/delete-and-recover-packages?view=azure-devops), [Actions settings](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/enabling-features-for-your-repository/managing-github-actions-settings-for-a-repository), [REST packages](https://docs.github.com/en/rest/packages/packages))
- ADO run retention is **project-level**, keeps leases, and does **not** govern feed packages.
- Feed retention deletes a version only if the package is **over the max versions AND** the version wasn't downloaded in N days. **Promoted (view) versions are exempt.** Recycle bin 30 days, still billed.
- GitHub Actions: default **90 days** (public 1–90, private 1–400). Packages: delete via UI/REST (`delete:packages`), restore within 30 days.

**MCP** ([ADO remote MCP](https://learn.microsoft.com/en-us/azure/devops/mcp-server/remote-mcp-server?view=azure-devops), [GitHub MCP](https://github.com/github/github-mcp-server)): `pipelines_artifact` list/download and `actions_get` artifacts. **No feed/package tools**, so promotion stays REST/portal.
