# Day 6 (Sun 29 Nov 2026): Package management: Azure Artifacts feeds, views & upstream sources vs GitHub Packages; SemVer vs CalVer; pipeline artifact versioning

**Domain 3: Design and implement build and release pipelines (35–40%)**
Study-guide bullets covered today, under *Design and implement a package management strategy* ([source](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/az-401)):
- Recommend package management tools including Azure Artifacts and GitHub Packages
- Design and implement package feeds and views for local and upstream sources
- Design and implement a dependency versioning strategy for code assets and packages, including semantic versioning (SemVer) and date-based (CalVer)
- Design and implement a versioning strategy for pipeline artifacts

Plus a preview of one bullet under *Maintain Azure DevOps pipelines and GitHub Actions*: *Design and implement a retention strategy for pipeline artifacts and dependencies* (same source). Day 11 goes deeper on it.

Time box: about 3 h (35 min concepts, 2 h labs, 25 min cheat sheet + questions).
Lab assets reused from Days 1–5: Azure DevOps project **`az401-lab`** (Agile process, Azure Repos repo `az401-lab`) in your Entra-backed org, and GitHub repo **`vijayraavi/az401-lab-app`** with the `main-traceability` ruleset ([Day 1 lesson](../day-01/lesson.md), [Day 4 lesson](../day-04/lesson.md)). Today everything is pushed to a **`day6-packages` branch**, so `main` and its PR rules stay untouched. The only new cloud objects are one Azure Artifacts feed, one pipeline, packages inside that feed, and one GitHub Packages npm package. Cleanup deletes exactly those.

> **Note on the exam.** The study guide says most questions cover generally available features, with preview features possible if commonly used ([study guide](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/az-401)). Today's only preview item: GitHub Actions workflows deleting or restoring packages through the REST API with `GITHUB_TOKEN` is **public preview** ([npm registry](https://docs.github.com/en/packages/working-with-a-github-packages-registry/working-with-the-npm-registry)). Also note: Azure DevOps **public projects are being retired**. From 2027 existing public projects convert to private, so public feeds stop being public ([feeds](https://learn.microsoft.com/en-us/azure/devops/artifacts/concepts/feeds?view=azure-devops)). For public packages, Microsoft recommends GitHub.

---

## 1. Concepts

### 1.1 Today's skills on one map

```mermaid
flowchart LR
    R["Package management<br/>strategy"]:::root
    R --> T["TOOLS<br/>Azure Artifacts: NuGet, npm, Maven, Python, Cargo, Universal<br/>GitHub Packages: npm, NuGet, Maven, Gradle, RubyGems, ghcr.io"]:::tool
    R --> F["FEEDS & VIEWS<br/>project vs org scope · 4 feed roles<br/>@Local → promote → @Prerelease / @Release"]:::feed
    R --> U["UPSTREAM SOURCES<br/>npmjs, nuget.org, PyPI, Maven Central, other feeds<br/>saved copies · fixed search order"]:::up
    R --> V["DEPENDENCY VERSIONING<br/>SemVer MAJOR.MINOR.PATCH-pre+build<br/>CalVer YYYY.M.D · no zero padding in npm"]:::ver
    R --> P["PIPELINE ARTIFACT VERSIONING<br/>run number · counter() · run_number<br/>PublishPipelineArtifact · upload-artifact · attestations"]:::art
    R --> RT["RETENTION<br/>feed retention policy · views exempt<br/>run retention ≠ package retention · retention-days"]:::ret
    classDef root fill:#2d3436,stroke:#000,color:#fff,stroke-width:2px
    classDef tool fill:#0984E3,stroke:#064f8a,color:#fff,stroke-width:2px
    classDef feed fill:#00B894,stroke:#006b56,color:#fff,stroke-width:2px
    classDef up fill:#6C5CE7,stroke:#2d1f8f,color:#fff,stroke-width:2px
    classDef ver fill:#FDCB6E,stroke:#a07800,color:#222,stroke-width:2px
    classDef art fill:#e17055,stroke:#8a3a22,color:#fff,stroke-width:2px
    classDef ret fill:#d63031,stroke:#7a1414,color:#fff,stroke-width:2px
```

### 1.2 Recommending a tool: Azure Artifacts vs GitHub Packages

```mermaid
flowchart TB
    Q{"Where does the code<br/>and CI live?"}:::q
    Q -->|"Azure Repos + Azure Pipelines"| AA["AZURE ARTIFACTS<br/>feeds + views + upstreams<br/>build service identity auth"]:::ado
    Q -->|"GitHub repos + Actions"| GP["GITHUB PACKAGES<br/>package linked to repo<br/>GITHUB_TOKEN auth"]:::gh
    Q -->|"Mixed / enterprise proxy<br/>for public registries"| MX{"Need a caching proxy<br/>for npmjs / nuget.org?"}:::q
    MX -->|yes| AA
    MX -->|"no, only own packages"| GP
    AA --> AA2["Also: Universal Packages up to 4 TiB<br/>Python, Cargo · quality views<br/>2 GiB free per org"]:::ado
    GP --> GP2["Also: Container registry ghcr.io<br/>RubyGems · granular package permissions<br/>free for public packages"]:::gh
    classDef q fill:#2d3436,stroke:#000,color:#fff,stroke-width:2px
    classDef ado fill:#0078D4,stroke:#004578,color:#fff,stroke-width:2px
    classDef gh fill:#24292f,stroke:#000,color:#fff,stroke-width:2px
```

| | **Azure Artifacts** | **GitHub Packages** |
|---|---|---|
| Package types | NuGet, npm, Maven/Gradle, Python, Cargo, **Universal Packages** ([what is Azure Artifacts](https://learn.microsoft.com/en-us/azure/devops/artifacts/start-using-azure-artifacts?view=azure-devops)) | npm, NuGet, Maven, Gradle, RubyGems, **Container registry** ([permissions](https://docs.github.com/en/packages/learn-github-packages/about-permissions-for-github-packages)) |
| Container | **Feed** (project- or org-scoped). One feed holds many package types ([feeds](https://learn.microsoft.com/en-us/azure/devops/artifacts/concepts/feeds?view=azure-devops)) | Personal account or organization namespace. npm names **must be scoped** `@OWNER/name` ([npm registry](https://docs.github.com/en/packages/working-with-a-github-packages-registry/working-with-the-npm-registry)) |
| Quality channels | **Views** `@Local`, `@Prerelease`, `@Release` + promotion ([views](https://learn.microsoft.com/en-us/azure/devops/artifacts/concepts/views?view=azure-devops)) | No views. Use SemVer prereleases and npm **dist-tags** (`npm publish --tag next`) ([npm dist-tag](https://docs.npmjs.com/cli/v12/commands/npm-dist-tag/)) |
| Public registry proxy | **Upstream sources** (npmjs, nuget.org, PyPI, Maven Central, other feeds), copies saved in the feed ([upstreams](https://learn.microsoft.com/en-us/azure/devops/artifacts/concepts/upstream-sources?view=azure-devops)) | None. The `.npmrc` routes only your scope to GitHub, everything else goes to npmjs ([npm registry](https://docs.github.com/en/packages/working-with-a-github-packages-registry/working-with-the-npm-registry)) |
| CI auth | Pipeline **build service identity** (no secret), via `npmAuthenticate@0` / `NuGetAuthenticate@1`. Cross-org: an **Azure DevOps service connection** with workload identity federation, no PAT ([npmAuthenticate](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/npm-authenticate-v0?view=azure-pipelines), [Azure DevOps service connection](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/add-devops-entra-service-connection?view=azure-devops)) | **`GITHUB_TOKEN`** with `packages: write` for the workflow's repo. Other repos' private packages need a PAT (classic) ([publish Node.js packages](https://docs.github.com/en/actions/tutorials/publish-packages/publish-nodejs-packages)) |
| Developer auth | Windows `vsts-npm-auth`. macOS/Linux: PAT with *Packaging (Read & write)* ([npm quickstart](https://learn.microsoft.com/en-us/azure/devops/artifacts/get-started-npm?view=azure-devops)) | PAT (classic) only: `read:packages`, `write:packages`, `delete:packages` ([permissions](https://docs.github.com/en/packages/learn-github-packages/about-permissions-for-github-packages)) |
| Free allowance | **2 GiB storage per organization**. After that, publishing is blocked until billing is set up. Pipeline artifacts and caching aren't billed as Artifacts storage ([delete & recover](https://learn.microsoft.com/en-us/azure/devops/artifacts/how-to/delete-and-recover-packages?view=azure-devops), [pipeline artifacts](https://learn.microsoft.com/en-us/azure/devops/pipelines/artifacts/pipeline-artifacts?view=azure-devops)) | **Public packages free.** Private: Free 500 MB / 1 GB transfer, Pro 2 GB / 10 GB, Team 2 GB / 10 GB, Enterprise Cloud 50 GB / 100 GB. Storage is **shared with Actions artifacts**. Downloads by Actions with `GITHUB_TOKEN` are free ([billing](https://docs.github.com/en/billing/concepts/product-billing/github-packages)) |

**Rule of thumb for the exam:** packages built and consumed by Azure Pipelines, a need for **quality views**, **Universal Packages** or a **cached proxy of public registries** → Azure Artifacts. Code and CI on GitHub, container images, or packages that should follow repository permissions → GitHub Packages.

### 1.3 Feeds: scope, visibility and permissions

- **Project-scoped feed:** visible only in its project. **Organization-scoped feed:** visible from every project. You can't convert an org-scoped feed to project-scoped. **Public feed** = project-scoped feed in a (retiring) public project ([feeds](https://learn.microsoft.com/en-us/azure/devops/artifacts/concepts/feeds?view=azure-devops)).
- Feed names: max 64 characters, no spaces, can't start with `_` or `.` ([REST Create Feed](https://learn.microsoft.com/en-us/rest/api/azure/devops/artifacts/feed-management/create-feed?view=azure-devops-rest-7.1)).
- Deleted feeds sit in a **feed recycle bin for 30 days** (name reserved, packages unavailable, still uses storage). Permanently deleting frees the name about 15 minutes later ([feeds](https://learn.microsoft.com/en-us/azure/devops/artifacts/concepts/feeds?view=azure-devops)).

**Feed roles** ([manage permissions](https://learn.microsoft.com/en-us/azure/devops/artifacts/feeds/feed-permissions?view=azure-devops)):

| Permission | Feed Reader | Feed and Upstream Reader (**Collaborator**) | Feed Publisher (**Contributor**) | Feed Owner |
|---|---|---|---|---|
| List, download, restore | ✔️ | ✔️ | ✔️ | ✔️ |
| **Save packages from upstream sources** | | ✔️ | ✔️ | ✔️ |
| **Publish**, **promote to a view**, deprecate/unlist/yank | | | ✔️ | ✔️ |
| Delete/unpublish, add/remove upstreams, edit settings, delete feed | | | | ✔️ |

- **Pipeline identities:** project-level `[Project] Build Service ([Org])` and org-level `Project Collection Build Service ([Org])`. By default both get **Collaborator** (they can restore and save from upstreams, but **can't publish**). To publish from a pipeline, give **both** identities **Feed Publisher (Contributor)** ([manage permissions](https://learn.microsoft.com/en-us/azure/devops/artifacts/feeds/feed-permissions?view=azure-devops), [publish npm with Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/artifacts/npm?view=azure-devops)).
- **Project Collection Administrators** and **Azure Artifacts Administrators** are automatically Feed Owners. A pipeline using the project-level identity against a feed in **another project** also needs that other project to grant the identity *Edit project-level information* ([manage permissions](https://learn.microsoft.com/en-us/azure/devops/artifacts/feeds/feed-permissions?view=azure-devops)).
- **Views have their own visibility.** People who can access a view can download through it even without feed access, so restrict both if you need to lock packages down ([manage permissions](https://learn.microsoft.com/en-us/azure/devops/artifacts/feeds/feed-permissions?view=azure-devops)).

**GitHub Packages permissions** ([about permissions](https://docs.github.com/en/packages/learn-github-packages/about-permissions-for-github-packages)): npm, NuGet, RubyGems and the Container registry support **granular** (user/org-scoped) permissions. Maven and Gradle are **repository-scoped**. A package published with a `repository` field is **linked** and **inherits that repo's permissions**, and that repo's workflows get access automatically. New packages are **private** by default ([npm registry](https://docs.github.com/en/packages/working-with-a-github-packages-registry/working-with-the-npm-registry)). In new personal-account repos, `GITHUB_TOKEN` is **read-only for `contents` and `packages`** by default, so a publishing job must declare `permissions: packages: write` ([Actions settings](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/enabling-features-for-your-repository/managing-github-actions-settings-for-a-repository)).

### 1.4 Views: communicating quality

```mermaid
flowchart LR
    CI["CI pipeline<br/>npm publish / dotnet nuget push"]:::ci --> L["@Local (default view)<br/>everything published + everything saved from upstreams"]:::local
    UP["Upstream source<br/>npmjs.com · nuget.org · other feed@view"]:::up -->|"saved on first install<br/>by Collaborator+"| L
    L -->|"Promote (Contributor+)<br/>portal or REST PATCH /views/-"| PR["@Prerelease<br/>passed integration tests"]:::pre
    PR -->|"Promote"| RE["@Release<br/>passed validation, safe to consume"]:::rel
    L -.->|"no demotion<br/>promotion is one-way"| X["❌"]:::no
    RE --> C1["Consumers' .npmrc:<br/>…/_packaging/FEED@Release/npm/registry/"]:::cons
    RE --> C2["Other feeds' upstream source<br/>pointing at FEED@Release"]:::cons
    classDef ci fill:#2d3436,stroke:#000,color:#fff,stroke-width:2px
    classDef local fill:#74b9ff,stroke:#0984E3,color:#111,stroke-width:2px
    classDef up fill:#6C5CE7,stroke:#2d1f8f,color:#fff,stroke-width:2px
    classDef pre fill:#FDCB6E,stroke:#a07800,color:#222,stroke-width:2px
    classDef rel fill:#00B894,stroke:#006b56,color:#fff,stroke-width:2px
    classDef no fill:#d63031,stroke:#7a1414,color:#fff,stroke-width:2px
    classDef cons fill:#dfe6e9,stroke:#636e72,color:#111,stroke-width:1px
```

- Every feed gets **`@Local`**, **`@Prerelease`** and **`@Release`**. `@Prerelease` and `@Release` are suggestions you can rename or delete. You can add more views ([views concept](https://learn.microsoft.com/en-us/azure/devops/artifacts/concepts/views?view=azure-devops)).
- **You always publish to the base feed (`@Local`).** Changing the default view doesn't enable publishing to it ([promote packages](https://learn.microsoft.com/en-us/azure/devops/artifacts/feeds/views?view=azure-devops)).
- Views are **read-only** and support NuGet, npm, Maven, Python, Cargo and Universal Packages. Promotion needs **Feed Publisher (Contributor)** or Owner and **can't be undone** ([promote packages](https://learn.microsoft.com/en-us/azure/devops/artifacts/feeds/views?view=azure-devops)).
- **Why views and not version numbers?** SemVer expresses the *nature and risk* of a change, which you know when you start coding. *Quality* is only known after validation, so you signal it by promoting the immutable package into `@Release` instead of rebuilding it with a new number ([views concept](https://learn.microsoft.com/en-us/azure/devops/artifacts/concepts/views?view=azure-devops)).
- REST promotion (npm): `PATCH https://pkgs.dev.azure.com/{org}/{project}/_apis/packaging/feeds/{feed}/npm/{package}/versions/{version}?api-version=7.1` with body `{"views":{"op":"add","path":"/views/-","value":"Release"}}` (scope `vso.packaging_manage`) ([REST npm Update Package](https://learn.microsoft.com/en-us/rest/api/azure/devops/artifactspackagetypes/npm/update-package?view=azure-devops-rest-7.1)).
- npm **dist-tags are not views.** A Microsoft engineer confirmed that views and upstreams don't carry dist-tags; only `latest` is maintained there ([azure-pipelines-tasks #9743](https://github.com/microsoft/azure-pipelines-tasks/issues/9743)). Use views for quality gates in Azure Artifacts and dist-tags for channel names in GitHub Packages.

### 1.5 Upstream sources: one feed for everything

```mermaid
flowchart TB
    REQ["npm install express<br/>(.npmrc has ONE registry = your feed)"]:::req --> S1{"1 Published directly<br/>to the feed?"}:::q
    S1 -->|yes| HIT["Serve it"]:::ok
    S1 -->|no| S2{"2 Already SAVED<br/>from an upstream?"}:::q
    S2 -->|yes| HIT
    S2 -->|no| S3["3 Ask upstream sources<br/>in the configured order"]:::up
    S3 --> SAVE["Copy saved into the feed<br/>(needs Collaborator or higher)<br/>dependencies saved too"]:::save --> HIT
    NOTE["Can't publish a version that already exists upstream<br/>Override: disable upstream → publish → re-enable"]:::warn
    classDef req fill:#2d3436,stroke:#000,color:#fff,stroke-width:2px
    classDef q fill:#0078D4,stroke:#004578,color:#fff,stroke-width:2px
    classDef ok fill:#00B894,stroke:#006b56,color:#fff,stroke-width:2px
    classDef up fill:#6C5CE7,stroke:#2d1f8f,color:#fff,stroke-width:2px
    classDef save fill:#FDCB6E,stroke:#a07800,color:#222,stroke-width:2px
    classDef warn fill:#d63031,stroke:#7a1414,color:#fff,stroke-width:2px
```

Key facts ([upstream sources](https://learn.microsoft.com/en-us/azure/devops/artifacts/concepts/upstream-sources?view=azure-devops)):
- Benefits: **simplicity** (one feed in `nuget.config` / `.npmrc`), **consistent builds** (deterministic search order), **integrity** (metadata about the original source is kept), **reliability** (saved copies keep working if the public registry is down).
- Use **a single feed** in the config file. npm supports only one `registry` line, so use upstreams or scopes for more sources ([npm quickstart](https://learn.microsoft.com/en-us/azure/devops/artifacts/get-started-npm?view=azure-devops)). NuGet: add `<clear />` so higher-level configs don't add sources.
- **Order:** with only public registries, order doesn't matter. Mixing feeds and public registries: put public registries first, unless you rebuild patched OSS internally, in which case that feed goes first.
- **Saved package versions are immutable** and stay even if the upstream is removed. **Custom upstream sources** (any registry URL) are supported **for npm only**.
- Upstream health: **Feed settings → Upstream sources** shows *Failed* status. A failing upstream blocks metadata refresh for that protocol. Public registry packages take **3–6 hours** to appear. Another Azure Artifacts feed takes minutes.
- To use another feed as an upstream, the source feed's view must be visible to the org or the Entra tenant ([views concept](https://learn.microsoft.com/en-us/azure/devops/artifacts/concepts/views?view=azure-devops)).

**GitHub Packages has no upstream proxy.** Your `.npmrc` sends `@OWNER` packages to `https://npm.pkg.github.com` and everything else to npmjs.org ([npm registry](https://docs.github.com/en/packages/working-with-a-github-packages-registry/working-with-the-npm-registry)).

### 1.6 Dependency versioning: SemVer vs CalVer

```mermaid
flowchart LR
    subgraph SV["SemVer 2.0.0: MAJOR.MINOR.PATCH[-pre][+build]"]
      direction TB
      S1["MAJOR: incompatible API change"]:::sem
      S2["MINOR: backward-compatible feature<br/>(also when deprecating)"]:::sem
      S3["PATCH: backward-compatible fix"]:::sem
      S4["-ci.42 / -rc.1: pre-release,<br/>LOWER precedence than 1.0.0"]:::pre
      S5["+sha.5114f85: build metadata,<br/>IGNORED for precedence"]:::meta
    end
    subgraph CV["CalVer: date-based"]
      direction TB
      C1["YYYY.M.D → 2026.11.29<br/>YY.0M → 26.04 (Ubuntu)"]:::cal
      C2["Multiple per day: YYYY.M.D.MICRO"]:::cal
      C3["Pad only for filenames/tags<br/>2026.11.09 is INVALID SemVer"]:::warn
    end
    SV -->|"libraries with a public API<br/>(npm, NuGet consumers use ranges ^1.2.0)"| USE1["Pick SemVer"]:::pick
    CV -->|"apps, configs, OS images, large or<br/>time-boxed scope (yt-dlp, Ubuntu)"| USE2["Pick CalVer"]:::pick
    classDef sem fill:#0984E3,stroke:#064f8a,color:#fff,stroke-width:2px
    classDef pre fill:#FDCB6E,stroke:#a07800,color:#222,stroke-width:2px
    classDef meta fill:#b2bec3,stroke:#636e72,color:#111,stroke-width:2px
    classDef cal fill:#00B894,stroke:#006b56,color:#fff,stroke-width:2px
    classDef warn fill:#d63031,stroke:#7a1414,color:#fff,stroke-width:2px
    classDef pick fill:#2d3436,stroke:#000,color:#fff,stroke-width:2px
    style SV fill:#e6f2fb,stroke:#0984E3
    style CV fill:#e8f8f3,stroke:#00B894
```

| Topic | SemVer ([semver.org](https://semver.org/)) | CalVer ([calver.org](https://calver.org/)) |
|---|---|---|
| Format | `X.Y.Z`, non-negative integers, **no leading zeros**. A released version's contents **must not change** | Tokens `YYYY`, `YY`, `0Y`, `M`, `0M`, `W`, `0W`, `D`, `0D`, optional `MICRO` and modifier (`dev`, `rc1`). Calver.org spec 26.0 (2026) deprecated the doubled `MM`/`DD` short forms |
| What it tells consumers | Compatibility: breaking (MAJOR), feature (MINOR), fix (PATCH). `0.y.z` = anything may change | **When** it was released. Breaking changes are tied to a time-based policy (Twisted removes deprecated APIs after one year and two releases) |
| Pre-release | `1.0.0-alpha < 1.0.0-alpha.1 < 1.0.0-beta < 1.0.0-rc.1 < 1.0.0` | Modifier segment, e.g. `2026.11.29rc1` (but use `-rc.1` to stay SemVer-valid in npm) |
| Build metadata | `+…` is ignored for precedence (`1.0.0+a` = `1.0.0+b`) | n/a |
| Padding | Leading zeros are invalid | "Unpadded is the sensible default." Padding breaks strict SemVer tools (npm, Cargo, Go). Pad only when versions live in lexically sorted filenames or image tags |
| Best for | Libraries and APIs consumed through version ranges | Apps, OS images, config bundles, large or fast-changing scope. "If third parties use your project, use a serious version" |

Package-manager rules to remember:
- **npm** treats every `name@version` as reserved forever, even after `npm unpublish` ([npm publish](https://docs.npmjs.com/cli/v11/commands/npm-publish)). **npm 11 refuses to publish a pre-release without an explicit `--tag`** ([npm/cli #7910](https://github.com/npm/cli/pull/7910)), so CI pre-releases need `npm publish --tag next`.
- **Azure Artifacts versions are immutable.** Even a deleted version number stays reserved. Re-running a job that already published fails with a conflict ([delete & recover](https://learn.microsoft.com/en-us/azure/devops/artifacts/how-to/delete-and-recover-packages?view=azure-devops), [pipeline artifacts](https://learn.microsoft.com/en-us/azure/devops/pipelines/artifacts/pipeline-artifacts?view=azure-devops)).
- **Universal Packages:** lowercase names, and the version **can't contain `+` build metadata** ([Universal Packages](https://learn.microsoft.com/en-us/azure/devops/artifacts/quickstarts/universal-packages?view=azure-devops)).
- **Run number zero-padding** (`$(Rev:rr)`) gets stripped by tools like NuGet, causing version mismatches ([run numbers](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/run-number?view=azure-devops)). Same lesson as CalVer padding.

### 1.7 Versioning pipeline artifacts (and how they differ from packages)

```mermaid
flowchart LR
    subgraph ADO["AZURE PIPELINES"]
      direction TB
      A1["name: / ##vso[build.updatebuildnumber]<br/>default $(Date:yyyyMMdd).$(Rev:r) · UTC"]:::ado
      A2["counter(prefix, seed)<br/>e.g. patch = counter('1.0', 0)"]:::ado
      A3["publish: / PublishPipelineArtifact@1<br/>tied to the RUN · deleted with the run"]:::ado
      A4["npmAuthenticate@0 → npm publish --tag next<br/>to a FEED · immutable · own retention"]:::pkg
      A1 --> A3
      A2 --> A4
      A3 -->|"download: current<br/>later stage"| A4
    end
    subgraph GH["GITHUB ACTIONS"]
      direction TB
      G1["github.run_number · run_attempt<br/>GITHUB_REF_NAME (tag v1.2.3)"]:::gh
      G2["actions/upload-artifact@v7<br/>retention-days 1–90 (public) / 1–400 (private)"]:::gh
      G3["actions/attest@v4<br/>SLSA provenance · gh attestation verify"]:::sec
      G4["setup-node registry-url + GITHUB_TOKEN<br/>npm publish → npm.pkg.github.com"]:::pkg
      G1 --> G2 --> G4
      G2 --> G3
    end
    classDef ado fill:#0078D4,stroke:#004578,color:#fff,stroke-width:2px
    classDef gh fill:#24292f,stroke:#000,color:#fff,stroke-width:2px
    classDef pkg fill:#00B894,stroke:#006b56,color:#fff,stroke-width:2px
    classDef sec fill:#6C5CE7,stroke:#2d1f8f,color:#fff,stroke-width:2px
    style ADO fill:#e6f2fb,stroke:#0078D4
    style GH fill:#eaeef2,stroke:#24292f
```

| Concern | Azure Pipelines | GitHub Actions |
|---|---|---|
| Run identity | `name:` sets the run number. Default `$(Date:yyyyMMdd).$(Rev:r)`. `$(Rev:r)` resets when the rest of the number changes. Date tokens use **UTC** in Azure DevOps Services. Set it at run time with `##vso[build.updatebuildnumber]` ([run numbers](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/run-number?view=azure-devops)) | `github.run_number` (per workflow), `github.run_attempt` (re-runs), `GITHUB_REF_NAME` for tag-driven releases ([publish Node.js packages](https://docs.github.com/en/actions/tutorials/publish-packages/publish-nodejs-packages)) |
| Auto-increment | `counter(prefix, seed)`: separate counter per prefix, so changing `major`/`minor` restarts it. Only valid in a variable definition. Daily reset: `counter(format('{0:yyyyMMdd}', pipeline.startTime), 100)` ([expressions](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/expressions?view=azure-devops)) | Build from `run_number`, or derive from the Git tag |
| Pass build output between stages/jobs | **Pipeline artifacts**: `publish:` keyword = `PublishPipelineArtifact@1`, `download:` = `DownloadPipelineArtifact@2`. They're the **next generation of build artifacts** (`PublishBuildArtifacts`), and recommended. `.artifactignore` filters files. **Deleting a run deletes its artifacts.** Pipeline artifacts aren't billed as Artifacts storage ([pipeline artifacts](https://learn.microsoft.com/en-us/azure/devops/pipelines/artifacts/pipeline-artifacts?view=azure-devops)) | **Workflow artifacts**: `actions/upload-artifact@v7` / `download-artifact@v8`. Use caching for dependencies, artifacts for outputs. Deleting a run deletes its artifacts ([workflow artifacts](https://docs.github.com/en/actions/concepts/workflows-and-actions/workflow-artifacts), [upload-artifact](https://github.com/actions/upload-artifact)) |
| Share with consumers long-term | **Feed package** (immutable, versioned, own retention). **Universal Packages** for arbitrary files: `az artifacts universal publish` or `UniversalPackages@1` (supports a workload-identity Azure DevOps service connection) ([Universal Packages](https://learn.microsoft.com/en-us/azure/devops/artifacts/quickstarts/universal-packages?view=azure-devops), [UniversalPackages@1](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/universal-packages-v1?view=azure-pipelines)) | **GitHub Packages** or release assets |
| Prove where it came from | Run number + commit linked to the package version | **Artifact attestations** (`actions/attest@v4`, permissions `id-token: write`, `attestations: write`) give **SLSA v1.0 Build Level 2**. Free on **public** repos. Private repos need **GitHub Enterprise Cloud**. Verify with `gh attestation verify` ([attestations concept](https://docs.github.com/en/actions/concepts/security/artifact-attestations), [how-to](https://docs.github.com/en/actions/how-tos/secure-your-work/use-artifact-attestations/use-artifact-attestations), [actions/attest](https://github.com/actions/attest)) |

A good versioning strategy ties these together: **one version per run** (computed once, set as the run number, stamped into the package and the artifact name). **Pre-releases from branches** (`1.0.3-ci.812`, dist-tag `next`). **Stable from tags or a `release` parameter** (`1.0.3`, `latest`). **Quality signalled by promotion** (`@Release`), never by rebuilding.

### 1.8 Retention for pipeline artifacts and dependencies

```mermaid
flowchart TB
    subgraph RUNS["Run-scoped (deleted with the run)"]
      direction TB
      R1["ADO: Project settings → Pipelines → Settings<br/>days to keep artifacts/symbols/attachments, runs, PR runs,<br/>recent runs per pipeline · retention leases"]:::run
      R2["GitHub: Settings → Actions → General<br/>default 90 days · public 1–90 · private 1–400<br/>per artifact: retention-days"]:::run
    end
    subgraph PKGS["Package-scoped (feeds and registries)"]
      direction TB
      P1["Azure Artifacts: Feed settings → Feed details → retention<br/>Max versions per package + Days to keep recently downloaded<br/>runs daily · views are EXEMPT"]:::pkg
      P2["Recycle bin 30 days, still billed<br/>→ Permanently delete to free storage"]:::pkg
      P3["GitHub Packages: delete versions manually / REST<br/>restore within 30 days"]:::pkg
    end
    X["ADO run retention does NOT govern<br/>Universal, NuGet, npm or other packages"]:::warn
    RUNS -.-> X -.-> PKGS
    classDef run fill:#0984E3,stroke:#064f8a,color:#fff,stroke-width:2px
    classDef pkg fill:#00B894,stroke:#006b56,color:#fff,stroke-width:2px
    classDef warn fill:#d63031,stroke:#7a1414,color:#fff,stroke-width:2px
    style RUNS fill:#e6f2fb,stroke:#0984E3
    style PKGS fill:#e8f8f3,stroke:#00B894
```

- **Azure Pipelines:** per-pipeline retention rules are gone. Configure retention at the **project** level. Only succeeded and partially succeeded runs count toward "recent runs". Deleting a run removes logs, **all pipeline and build artifacts**, symbols, test results and auto-created Git tags. Use **retention leases** (Lease API or *Retain* in the run menu) to keep production runs longer ([retention policies](https://learn.microsoft.com/en-us/azure/devops/pipelines/policies/retention?view=azure-devops)).
- **Azure Artifacts:** a version is deleted only when **both** conditions hold: the package exceeds *Maximum number of versions per package* **and** that version wasn't downloaded within *Days to keep recently downloaded packages*. **Promote** versions you must keep, because views are exempt. Soft-deleted versions stay in the recycle bin for **30 days** and still count toward storage ([delete & recover](https://learn.microsoft.com/en-us/azure/devops/artifacts/how-to/delete-and-recover-packages?view=azure-devops)).
- **GitHub Actions:** artifacts, logs, checks and runs are kept **90 days** by default. From 1 Oct 2026 the retention setting also covers checks, workflow runs and commit statuses ([Actions settings](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/enabling-features-for-your-repository/managing-github-actions-settings-for-a-repository)). `retention-days` on `upload-artifact` overrides it per artifact (max 90 unless the repo setting allows more) ([upload-artifact](https://github.com/actions/upload-artifact)).
- **GitHub Packages:** delete package versions in the UI or REST (`delete:packages` scope). Deleted packages can be restored for **30 days** if the namespace and version weren't reused ([REST packages](https://docs.github.com/en/rest/packages/packages)).

### 1.9 Copilot and MCP angle (checked 29 Nov 2026)

- **Azure DevOps remote MCP Server:** the `pipelines` toolset includes **`pipelines_artifact`** (`list`, `download` build artifacts), `pipelines_build`, `pipelines_run`, and `pipelines_write` (`run_pipeline`, `create_pipeline`). The toolsets are `repos`, `advsec`, `wit`, `pipelines`, `wiki`, `work`, `testplan`, `elm`. There's **no Azure Artifacts feed or package toolset**. The local server's domains don't include one either ([remote MCP Server](https://learn.microsoft.com/en-us/azure/devops/mcp-server/remote-mcp-server?view=azure-devops), [azure-devops-mcp README](https://github.com/microsoft/azure-devops-mcp)). So an agent can find and download a run's pipeline artifact and queue a run with a `release=true` parameter, but feed creation, permissions and promotion stay REST/portal.
- **GitHub MCP server:** `actions_get` supports `list_workflow_run_artifacts` and `download_workflow_run_artifact`, and `github_support_docs_search` covers GitHub Packages questions. There are **no package-management tools** ([github-mcp-server README](https://github.com/github/github-mcp-server)).
- **Copilot** is good at drafting the YAML in today's labs: least-privilege `permissions:`, `counter()` versioning, `--tag next` logic. Always check the result against the docs above. Lab D shows read-only prompts.

### 1.10 What changed recently (teach current features only)

- **npm 11:** publishing a pre-release needs an explicit `--tag` ([npm/cli #7910](https://github.com/npm/cli/pull/7910)). `actions/setup-node` v6 removed the `always-auth` input (deprecated in npm), and v7 removed the dummy `NODE_AUTH_TOKEN` fallback ([setup-node](https://github.com/actions/setup-node)).
- **Current action majors (29 Nov 2026):** `actions/checkout@v7`, `actions/setup-node@v7`, `actions/upload-artifact@v7`, `actions/download-artifact@v8`, `actions/attest@v4`, which replaces `attest-build-provenance` in GitHub's docs ([attestations how-to](https://docs.github.com/en/actions/how-tos/secure-your-work/use-artifact-attestations/use-artifact-attestations), [upload-artifact](https://github.com/actions/upload-artifact), [setup-node](https://github.com/actions/setup-node)).
- **Azure DevOps service connection (workload identity)** for feeds across organizations without PATs: `npmAuthenticate@0` `azureDevOpsServiceConnection` + `feedUrl`, `NuGetAuthenticate@1`, `UniversalPackages@1` ([Azure DevOps service connection](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/add-devops-entra-service-connection?view=azure-devops), [devblog](https://devblogs.microsoft.com/devops/you-can-now-use-the-azure-devops-service-connection-instead-of-a-pat-or-build-session-token/)).
- **`Npm@1` is no longer under active development.** Use `npmAuthenticate@0` + `npm` scripts ([Npm@1](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/npm-v1?view=azure-pipelines)). Use `UseNode@1` to install Node ([UseNode@1](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/use-node-v1?view=azure-pipelines)).
- **Public projects retirement** (2027): public feeds go private ([feeds](https://learn.microsoft.com/en-us/azure/devops/artifacts/concepts/feeds?view=azure-devops)).
- **GitHub Actions retention** now also applies to checks, runs and commit statuses (from 1 Oct 2026) ([Actions settings](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/enabling-features-for-your-repository/managing-github-actions-settings-for-a-repository)).

---

## 2. Hands-on labs (about 2 h, about ₹0)

Four labs. **A** builds a tiny npm package locally and practises SemVer and CalVer rules with `npm version` (no accounts). **B** Azure DevOps: create a project-scoped feed with the npmjs upstream, give the build service **Feed Publisher (Contributor)**, publish a **pre-release** and a **stable** version from a multi-stage YAML pipeline (pipeline artifact in between), **promote to `@Release`**, prove an **upstream save**, publish a CalVer **Universal Package**, and set a **feed retention policy**. **C** GitHub: publish the same package to the **GitHub Packages npm registry** from Actions with `GITHUB_TOKEN` (`packages: write`), with a workflow artifact (`retention-days`), an **artifact attestation**, a consumer job and a tag-driven stable release. **D** (optional) read-only Copilot + MCP prompts. Nothing creates an Azure subscription resource. Cleanup removes only the feed, pipeline, branch, tag, package and local folder created today. You run it yourself.

### Prerequisites

#### Accounts and licences

| Account / plan | What you need | Used in |
|---|---|---|
| **Azure DevOps** | Your Entra-backed org from Day 1, **Basic** access (Azure Artifacts is included in Basic), project `az401-lab` with Azure Repos repo `az401-lab`. Microsoft-hosted agents need a parallel job. A brand-new org may first need the **free grant** requested ([parallel jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/licensing/concurrent-jobs?view=azure-devops)). | Lab B |
| **Azure Artifacts storage** | Free **2 GiB per organization**. Today's packages are a few KB ([what is Azure Artifacts](https://learn.microsoft.com/en-us/azure/devops/artifacts/start-using-azure-artifacts?view=azure-devops)). | Lab B |
| **GitHub account** | `vijayraavi`. `vijayraavi/az401-lab-app` is **public**, so Actions minutes, attestations and transfer are free. The package itself is private by default and uses a few KB of the 2 GB Pro storage ([billing](https://docs.github.com/en/billing/concepts/product-billing/github-packages), [attestations](https://github.com/actions/attest)). | Lab C |
| **Azure subscription** | Not needed. `az login` only gets an Entra token for Azure DevOps. | Lab B |
| **GitHub Copilot** (optional) | Any Copilot plan with agent mode in VS Code, plus the Day 3 MCP configuration. | Lab D |

#### Tools and minimum versions

| Tool | Minimum | Check |
|---|---|---|
| **Node.js** | **24.x LTS** (ships with npm 11). npm 11 enforces `--tag` for pre-releases ([npm/cli #7910](https://github.com/npm/cli/pull/7910)) | `node --version`, `npm --version` |
| **Git** | 2.30+ (Git Credential Manager from Day 1 for Azure Repos) | `git --version` |
| **Azure CLI** | 2.10.1+ with the **`azure-devops` extension 0.14.0+** (needed for `az artifacts universal`). It installs on first use ([Universal Packages](https://learn.microsoft.com/en-us/azure/devops/artifacts/quickstarts/universal-packages?view=azure-devops)) | `az version` |
| **GitHub CLI** | **2.49+** (has `gh attestation verify`). Use a current release | `gh --version` |
| **PowerShell** | 7.x (`pwsh`) on Windows | `$PSVersionTable.PSVersion` |
| **Ubuntu** | bash, `curl`, `jq` | `jq --version` |
| **VS Code** | Current, to paste the two YAML files (`code` on PATH) | `code --version` |

#### Permissions and roles

| Where | Role | Needed for |
|---|---|---|
| ADO project `az401-lab` | **Contributor** or higher (create feed, create pipeline, push a branch). Feed creators become **Feed Owner** | Lab B steps 1–4 |
| ADO feed `az401-day6-feed` | You: **Feed Owner** (promote, retention, delete). `az401-lab Build Service (<org>)` and `Project Collection Build Service (<org>)`: **Feed Publisher (Contributor)** ([manage permissions](https://learn.microsoft.com/en-us/azure/devops/artifacts/feeds/feed-permissions?view=azure-devops)) | Lab B steps 2, 7, 10 |
| ADO branch policies on `main` (Day 4) | Not touched. You push only `day6-packages` | Lab B step 3 |
| GitHub `vijayraavi/az401-lab-app` | **Admin** (owner). The ruleset protects `main` only, so a branch push is allowed | Lab C |
| `GITHUB_TOKEN` in the workflow | `contents: read` + `packages: write` (publish job), `packages: read` (consume job), `id-token: write` + `attestations: write` (attest step) ([publish Node.js packages](https://docs.github.com/en/actions/tutorials/publish-packages/publish-nodejs-packages), [attestations](https://docs.github.com/en/actions/how-tos/secure-your-work/use-artifact-attestations/use-artifact-attestations)) | Lab C |
| `gh` token on your machine | Add `read:packages` (Lab C verify). Add `delete:packages` only for cleanup ([REST packages](https://docs.github.com/en/rest/packages/packages)) | Lab C, Cleanup |

#### Sign-in and environment

- `az login` with the Entra identity that's a member of the org, then `az devops configure --defaults organization="https://dev.azure.com/<org>" project=az401-lab` so `az pipelines` / `az repos` commands can omit `--organization` and `--project` ([az pipelines](https://learn.microsoft.com/en-us/cli/azure/pipelines?view=azure-cli-latest)).
- REST calls use a short-lived **Microsoft Entra token** from `az account get-access-token --resource 499b84ac-1321-427f-aa17-267ca6975798` (Azure DevOps resource ID), not a PAT ([Entra OAuth](https://learn.microsoft.com/en-us/azure/devops/integrate/get-started/authentication/entra-oauth?view=azure-devops)). You never need an Azure Artifacts PAT today, because the pipeline authenticates with its build identity.
- `gh auth login` (github.com) and `gh auth setup-git` from Day 1.

| Variable (PowerShell / bash) | Set in | Meaning |
|---|---|---|
| `$org` / `ORG` | Verify block | Azure DevOps org name (replace `<org>`). |
| `$proj` / `PROJ` | Verify block | `az401-lab`. |
| `$me` / `ME` | Verify block | `vijayraavi`. |
| `$feed` / `FEED` | Verify block | `az401-day6-feed` (project-scoped feed). |
| `$pkg` / `PKG` | Verify block | `az401-day6-greet` (unscoped npm package in Azure Artifacts). |
| `$ghPkg` / `GH_PKG` | Verify block | `az401-greet`, published as `@vijayraavi/az401-greet` in GitHub Packages. |
| `$ghRepo` / `GH_REPO` | Verify block | `vijayraavi/az401-lab-app`. |
| `$branch` / `BRANCH` | Verify block | `day6-packages` (used in both repos). |
| `$pipe` / `PIPE` | Verify block | `az401-day6-npm` (pipeline name). |
| `$work` / `WORK` | Verify block | `~/az401-day6` (all local files). |
| `$adoTok` / `ADO_TOK` | Lab B step 1 (refresh as needed) | Entra access token for Azure DevOps REST (about 1 h, never saved). |
| `$runId` / `RUN_ID` | Lab B steps 4, 6 | Pipeline run ID. |
| `$ver` / `VER` | Lab B steps 4, 6 | Package version computed by the pipeline (= run number). |
| `$ghRun` / `GH_RUN` | Lab C steps 3, 5 | Workflow run ID. |

#### Earlier lab outputs this day depends on

| From | Used today |
|---|---|
| Day 1: project **`az401-lab`** + Azure Repos repo **`az401-lab`**, Git Credential Manager sign-in | Lab B (feed, branch, pipeline) |
| Day 1: **`vijayraavi/az401-lab-app`**, `gh auth login`, `gh auth setup-git` | Lab C |
| Day 4: branch policies on ADO `main`, ruleset `main-traceability` on GitHub `main` | Why every push today goes to `day6-packages` |
| Day 3: MCP configuration for Azure DevOps and GitHub | Lab D (optional) |
| Day 5: annotated tags | Lab C step 5 tags the stable release |

#### Verify prerequisites

Replace `<org>` first.

**PowerShell**
```powershell
# Lab-wide variables. Replace <org> with your Entra-backed Azure DevOps org name.
$org = "<org>"; $proj = "az401-lab"; $me = "vijayraavi"; $feed = "az401-day6-feed"; $pkg = "az401-day6-greet"
$ghPkg = "az401-greet"; $ghRepo = "$me/az401-lab-app"; $branch = "day6-packages"; $pipe = "az401-day6-npm"; $work = "$HOME/az401-day6"
# Tool versions: Node 24 / npm 11, Git, Azure CLI + azure-devops extension, GitHub CLI 2.49+, PowerShell 7.
node --version; npm --version; git --version; az version --query '{cli:"azure-cli", ext:extensions}' -o json; gh --version; $PSVersionTable.PSVersion
# Default org/project for az pipelines and az repos, then confirm the Day 1 project and repo exist.
az devops configure --defaults organization="https://dev.azure.com/$org" project=$proj
az repos show --repository az401-lab --query '{name:name, defaultBranch:defaultBranch}' -o table
# The feed and pipeline must NOT exist yet (expect no rows).
az pipelines list --name $pipe -o table
# gh is signed in, and the lab repo is reachable (visibility should be PUBLIC).
gh auth status
gh repo view $ghRepo --json visibility,defaultBranchRef
```

**Ubuntu (bash)**
```bash
# Lab-wide variables. Replace <org> with your Entra-backed Azure DevOps org name.
ORG="<org>"; PROJ=az401-lab; ME=vijayraavi; FEED=az401-day6-feed; PKG=az401-day6-greet
GH_PKG=az401-greet; GH_REPO="$ME/az401-lab-app"; BRANCH=day6-packages; PIPE=az401-day6-npm; WORK="$HOME/az401-day6"
# Tool versions: Node 24 / npm 11, Git, Azure CLI + azure-devops extension, GitHub CLI 2.49+, jq.
node --version; npm --version; git --version; az version --query '{cli:"azure-cli", ext:extensions}' -o json; gh --version; jq --version
# Default org/project for az pipelines and az repos, then confirm the Day 1 project and repo exist.
az devops configure --defaults organization="https://dev.azure.com/$ORG" project="$PROJ"
az repos show --repository az401-lab --query '{name:name, defaultBranch:defaultBranch}' -o table
# The feed and pipeline must NOT exist yet (expect no rows).
az pipelines list --name "$PIPE" -o table
# gh is signed in, and the lab repo is reachable (visibility should be PUBLIC).
gh auth status
gh repo view "$GH_REPO" --json visibility,defaultBranchRef
```

**Expected result:** Node `v24.x`, npm `11.x`, `azure-devops` in the extension list (or it installs on first use), the `az401-lab` repo with `refs/heads/main`, an empty pipeline list, `Logged in to github.com account vijayraavi`, and `"visibility":"PUBLIC"`.
**Common errors:** `az devops` "Please run 'az login'": sign in, then re-run. Node 20/22: install Node 24 LTS (`winget install OpenJS.NodeJS.LTS` on Windows, or NodeSource/nvm on Ubuntu). Older npm doesn't enforce `--tag`, but the labs still pass it.

---

### Lab A: Build the package locally and practise SemVer vs CalVer (20 min, no accounts)

**Lab-specific prerequisites:** Node 24 / npm 11. Everything lives in `~/az401-day6/greet-src`. Nothing is published.

#### Step 1: Create the package source

**Goal:** A minimal, dependency-free npm package with one function and one test.
**Why:** You need something real to version, pack and publish. `files` limits what goes into the tarball, which is part of designing a clean package ([npm publish: files included](https://docs.npmjs.com/cli/v11/commands/npm-publish)).

**PowerShell**
```powershell
# Create the working folder and the package folder, then enter it.
New-Item -ItemType Directory -Force -Path "$work/greet-src" | Out-Null
Set-Location "$work/greet-src"
# package.json: name/version identify the package; "files" whitelists index.js; "test" uses Node's built-in test runner.
Set-Content -Path package.json -Value @'
{
  "name": "az401-day6-greet",
  "version": "1.0.0",
  "description": "AZ-401 Day 6 demo package",
  "main": "index.js",
  "files": ["index.js"],
  "scripts": { "test": "node --test" },
  "license": "MIT"
}
'@
# index.js: the library code (one exported function).
Set-Content -Path index.js -Value @'
exports.greet = (name) => `Hello, ${name}! Packaged for AZ-401 Day 6.`;
'@
# test.js: node:test + assert; picked up by "node --test".
Set-Content -Path test.js -Value @'
const test = require('node:test');
const assert = require('node:assert');
const { greet } = require('./index.js');
test('greets by name', () => assert.match(greet('Vijay'), /Hello, Vijay/));
'@
```

**Ubuntu (bash)**
```bash
# Create the working folder and the package folder, then enter it.
mkdir -p "$WORK/greet-src" && cd "$WORK/greet-src"
# package.json: name/version identify the package; "files" whitelists index.js; "test" uses Node's built-in test runner.
cat > package.json <<'JSON'
{
  "name": "az401-day6-greet",
  "version": "1.0.0",
  "description": "AZ-401 Day 6 demo package",
  "main": "index.js",
  "files": ["index.js"],
  "scripts": { "test": "node --test" },
  "license": "MIT"
}
JSON
# index.js: the library code (one exported function).
cat > index.js <<'JS'
exports.greet = (name) => `Hello, ${name}! Packaged for AZ-401 Day 6.`;
JS
# test.js: node:test + assert; picked up by "node --test".
cat > test.js <<'JS'
const test = require('node:test');
const assert = require('node:assert');
const { greet } = require('./index.js');
test('greets by name', () => assert.match(greet('Vijay'), /Hello, Vijay/));
JS
```

**Expected result:** three files in `~/az401-day6/greet-src`.
**Common errors:** In PowerShell, keep `'@` at the very start of its line, otherwise the here-string doesn't close.

#### Step 2: Test and pack

**Goal:** Run the test and see exactly what would be published.
**Why:** `npm pack --dry-run` shows the tarball contents. The `.tgz` from `npm pack` is the **immutable build output** you'll later pass between pipeline stages as a pipeline artifact ([npm publish](https://docs.npmjs.com/cli/v11/commands/npm-publish), [pipeline artifacts](https://learn.microsoft.com/en-us/azure/devops/pipelines/artifacts/pipeline-artifacts?view=azure-devops)).

**Works in both**
```bash
# Run the unit test (node --test discovers test.js).
npm test
# Show the files and size of the tarball without creating it (test.js must NOT be listed).
npm pack --dry-run
# Create az401-day6-greet-1.0.0.tgz in the current folder.
npm pack
```

**Expected result:** `✔ greets by name` and `ℹ pass 1`. The dry run lists `index.js`, `package.json` (always included) and no `test.js`. The file `az401-day6-greet-1.0.0.tgz` is created.
**Common errors:** "Could not find test files": you're not in `greet-src`.

#### Step 3: SemVer and CalVer rules with `npm version`

**Goal:** See which version strings npm accepts and how pre-releases are formed.
**Why:** The exam skill is *design a dependency versioning strategy (SemVer and CalVer)*. npm enforces SemVer 2.0.0, so CalVer must be **unpadded** to be valid there ([semver.org](https://semver.org/), [calver.org](https://calver.org/)). `--no-git-tag-version` stops npm from committing or tagging.

**Works in both**
```bash
# PATCH bump: 1.0.0 -> 1.0.1 (backward-compatible fix).
npm version patch --no-git-tag-version
# Pre-release of the next patch with identifier "ci": 1.0.1 -> 1.0.2-ci.0 (lower precedence than 1.0.2).
npm version prepatch --preid ci --no-git-tag-version
# Bump only the pre-release counter: 1.0.2-ci.0 -> 1.0.2-ci.1.
npm version prerelease --preid ci --no-git-tag-version
# CalVer YYYY.M.D, unpadded: valid SemVer, accepted.
npm version 2026.11.29 --no-git-tag-version
# CalVer YYYY.0M.0D for 9 Nov: npm silently normalises the padded "09" to "9" (prints v2026.11.9), so the published version differs from the one you asked for.
npm version 2026.11.09 --no-git-tag-version
# Ubuntu-style YY.0M has only two segments: not SemVer, so npm rejects it.
npm version 26.04 --no-git-tag-version
# Reset to 1.0.0 for the labs.
npm version 1.0.0 --no-git-tag-version
# Print the current version to confirm the reset.
node -e "console.log(require('./package.json').version)"
```

**Expected result:** `v1.0.1`, `v1.0.2-ci.0`, `v1.0.2-ci.1`, `v2026.11.29`, then **`v2026.11.9`** (zero padding stripped), then **`npm error Invalid version: 26.04`**, then `v1.0.0` and `1.0.0`. Takeaway: in npm, NuGet or Cargo, CalVer must be unpadded `YYYY.M.D` with three segments, which is exactly what calver.org recommends ([calver.org](https://calver.org/), [run numbers: padding stripped](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/run-number?view=azure-devops)).
**Common errors:** "Git working directory not clean": you forgot `--no-git-tag-version` inside a Git repo (this folder isn't one, so it shouldn't happen).

#### Verify Lab A

**Works in both**
```bash
# The tarball from step 2 exists and package.json is back at 1.0.0.
npm pack --dry-run --json | node -e "let s='';process.stdin.on('data',d=>s+=d).on('end',()=>{const p=JSON.parse(s)[0];console.log(p.name,p.version,p.files.map(f=>f.path).join(','))})"
```

**Expected result:** `az401-day6-greet 1.0.0 index.js,package.json` (README or LICENSE would also appear if present).

---

### Lab B: Azure Artifacts feed, views, upstream and pipeline publishing (60 min, ₹0)

**Lab-specific prerequisites:** Verify block done, Lab A finished (`~/az401-day6/greet-src`), `az login` done. Everything runs in project `az401-lab` on branch `day6-packages`.

#### Step 1: Create the project-scoped feed with upstream sources

**Goal:** Feed `az401-day6-feed`, scoped to `az401-lab`, with the public upstream sources enabled.
**Why:** The skill is *design and implement package feeds and views for local and upstream sources*. A project-scoped feed keeps the lab isolated. The upstream checkbox adds npmjs.com, nuget.org and the other public registries. The creator becomes Feed Owner, and the project Build Service gets Collaborator by default ([npm quickstart](https://learn.microsoft.com/en-us/azure/devops/artifacts/get-started-npm?view=azure-devops), [feeds](https://learn.microsoft.com/en-us/azure/devops/artifacts/concepts/feeds?view=azure-devops)). There's no `az artifacts feed` command. Use the portal (or `POST https://feeds.dev.azure.com/{org}/{project}/_apis/packaging/feeds?api-version=7.1`, [REST Create Feed](https://learn.microsoft.com/en-us/rest/api/azure/devops/artifacts/feed-management/create-feed?view=azure-devops-rest-7.1)).

**Portal path:** `https://dev.azure.com/<org>/az401-lab` → **Artifacts → + Create Feed** → Name `az401-day6-feed` → Visibility **Members of <org>** → tick **Include packages from common public sources** → Scope **Project: az401-lab** → **Create**.

Then read the feed and its views back through REST:

**PowerShell**
```powershell
# Short-lived Entra token for Azure DevOps (resource 499b84ac-...). Re-run this line if a later call returns 401.
$adoTok = (az account get-access-token --resource 499b84ac-1321-427f-aa17-267ca6975798 --query accessToken -o tsv).Trim()
$h = @{ Authorization = "Bearer $adoTok" }
# Feed details: ID, upstream sources (name + protocol). Project-scoped feeds need the project in the URL.
$f = Invoke-RestMethod -Uri "https://feeds.dev.azure.com/$org/$proj/_apis/packaging/feeds/$($feed)?api-version=7.1" -Headers $h
$f.id; $f.upstreamSources | Select-Object name, protocol, upstreamSourceType | Format-Table
# Views on the feed: expect Local (implicit), Prerelease and Release.
(Invoke-RestMethod -Uri "https://feeds.dev.azure.com/$org/$proj/_apis/packaging/feeds/$feed/views?api-version=7.1" -Headers $h).value | Select-Object name, type, visibility
```

**Ubuntu (bash)**
```bash
# Short-lived Entra token for Azure DevOps (resource 499b84ac-...). Re-run this line if a later call returns 401.
ADO_TOK=$(az account get-access-token --resource 499b84ac-1321-427f-aa17-267ca6975798 --query accessToken -o tsv)
# Feed details: ID, upstream sources (name + protocol). Project-scoped feeds need the project in the URL.
curl -s -H "Authorization: Bearer $ADO_TOK" "https://feeds.dev.azure.com/$ORG/$PROJ/_apis/packaging/feeds/$FEED?api-version=7.1" \
  | jq '{id, upstreams: [.upstreamSources[] | "\(.name) (\(.protocol), \(.upstreamSourceType))"]}'
# Views on the feed: expect Local (implicit), Prerelease and Release.
curl -s -H "Authorization: Bearer $ADO_TOK" "https://feeds.dev.azure.com/$ORG/$PROJ/_apis/packaging/feeds/$FEED/views?api-version=7.1" \
  | jq -r '.value[] | "\(.name)  \(.type)  \(.visibility)"'
```

**Expected result:** A feed GUID. Upstreams including **npmjs** (`npm`, `public`), NuGet Gallery, PyPI, Maven Central and others. Views **Local** (`implicit`), **Prerelease** and **Release** (`release`) ([views](https://learn.microsoft.com/en-us/azure/devops/artifacts/feeds/views?view=azure-devops), [REST Get Feed Views](https://learn.microsoft.com/en-us/rest/api/azure/devops/artifacts/feed-management/get-feed-views?view=azure-devops-rest-7.1)).
**Common errors:** `404 Feed doesn't exist`: you created an **organization-scoped** feed. Then drop `/$proj` from the URLs, or delete it and recreate it as project-scoped. `401`: refresh the token.

#### Step 2: Give the pipeline identities Feed Publisher (Contributor)

**Goal:** The pipeline's build identities can publish to and promote within the feed.
**Why:** By default both build identities are only **Collaborators** (restore and save from upstream). Publishing needs **Feed Publisher (Contributor)** on **both** the project Build Service and the Project Collection Build Service ([manage permissions](https://learn.microsoft.com/en-us/azure/devops/artifacts/feeds/feed-permissions?view=azure-devops), [publish npm](https://learn.microsoft.com/en-us/azure/devops/pipelines/artifacts/npm?view=azure-devops)). It's least privilege compared with Owner (no delete, no settings).

**Portal path:** **Artifacts → az401-day6-feed → ⚙ Feed settings → Permissions → + Add users/groups** → `az401-lab Build Service (<org>)` → Role **Feed Publisher (Contributor)** → **Save**. Repeat for `Project Collection Build Service (<org>)`. If they're already listed as Collaborator, select the row → **Edit** → change the role.

Verify:

**PowerShell**
```powershell
# List feed permissions: who has which role (administrator = Owner, contributor = Publisher, collaborator = Upstream Reader, reader).
(Invoke-RestMethod -Uri "https://feeds.dev.azure.com/$org/$proj/_apis/packaging/feeds/$feed/permissions?api-version=7.1" -Headers $h).value | Select-Object displayName, role, isInheritedRole | Format-Table
```

**Ubuntu (bash)**
```bash
# List feed permissions: who has which role (administrator = Owner, contributor = Publisher, collaborator = Upstream Reader, reader).
curl -s -H "Authorization: Bearer $ADO_TOK" "https://feeds.dev.azure.com/$ORG/$PROJ/_apis/packaging/feeds/$FEED/permissions?api-version=7.1" \
  | jq -r '.value[] | "\(.displayName // .identityDescriptor.identifier)  \(.role)  inherited=\(.isInheritedRole)"'
```

**Expected result:** You (and Project Administrators) as `administrator`, **both Build Service identities as `contributor`**, and possibly project groups as `reader` ([REST Get Feed Permissions](https://learn.microsoft.com/en-us/rest/api/azure/devops/artifacts/feed-management/get-feed-permissions?view=azure-devops-rest-7.1)).
**Common errors:** The Build Service doesn't appear in the picker: type the exact name `az401-lab Build Service` and wait for the search. Skipping this step makes step 4's publish fail with **`403 ... does not have permissions to perform 'AddPackage'`**.

#### Step 3: Add the package, `.npmrc` and pipeline to the Azure Repos repo on a branch

**Goal:** Branch `day6-packages` in repo `az401-lab` containing `day6/greet/` (package + `.npmrc`) and `day6/azure-pipelines.yml`.
**Why:** `npmAuthenticate@0` adds the build's credentials to the `.npmrc` you commit, so **no secret lives in the repo**. A project-scoped feed URL **must include the project** ([npmAuthenticate@0](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/npm-authenticate-v0?view=azure-pipelines)). Azure Artifacts doesn't support overriding the registry with `publishConfig`, so the `.npmrc` is the way to target the feed ([npm quickstart](https://learn.microsoft.com/en-us/azure/devops/artifacts/get-started-npm?view=azure-devops)). Pushing to a branch keeps Day 4's `main` policies intact.

**PowerShell**
```powershell
# Clone the Day 1 repo (Git Credential Manager signs you in) into the Day 6 folder and enter it.
git clone "https://dev.azure.com/$org/$proj/_git/az401-lab" "$work/ado"
Set-Location "$work/ado"
# New branch from main (main requires PRs since Day 4; we never push to it today).
git switch -c $branch
# Copy the Lab A sources (not the .tgz) into day6/greet.
New-Item -ItemType Directory -Force -Path day6/greet | Out-Null
Copy-Item "$work/greet-src/package.json", "$work/greet-src/index.js", "$work/greet-src/test.js" -Destination day6/greet/
# Project .npmrc with ONE registry = the project-scoped feed (no credentials; npmAuthenticate adds them at run time).
Set-Content -Path day6/greet/.npmrc -Value "registry=https://pkgs.dev.azure.com/$org/$proj/_packaging/$feed/npm/registry/"
# Open the pipeline file in VS Code; paste the YAML below and save.
code day6/azure-pipelines.yml
```

**Ubuntu (bash)**
```bash
# Clone the Day 1 repo (Git Credential Manager signs you in) into the Day 6 folder and enter it.
git clone "https://dev.azure.com/$ORG/$PROJ/_git/az401-lab" "$WORK/ado" && cd "$WORK/ado"
# New branch from main (main requires PRs since Day 4; we never push to it today).
git switch -c "$BRANCH"
# Copy the Lab A sources (not the .tgz) into day6/greet.
mkdir -p day6/greet && cp "$WORK"/greet-src/{package.json,index.js,test.js} day6/greet/
# Project .npmrc with ONE registry = the project-scoped feed (no credentials; npmAuthenticate adds them at run time).
echo "registry=https://pkgs.dev.azure.com/$ORG/$PROJ/_packaging/$FEED/npm/registry/" > day6/greet/.npmrc
# Open the pipeline file in VS Code; paste the YAML below and save.
code day6/azure-pipelines.yml
```

`day6/azure-pipelines.yml` (paste as is; it reads the feed from `.npmrc`):

```yaml
# Day 6: version, test and pack an npm package, then publish it to the Azure Artifacts feed in day6/greet/.npmrc.
# Manual runs only (no CI/PR triggers), so nothing publishes by accident.
trigger: none
pr: none

# Runtime parameter: false = pre-release 1.0.N-ci.<BuildId> with dist-tag "next"; true = stable 1.0.N with dist-tag "latest".
parameters:
- name: release
  displayName: Publish a stable (non-prerelease) version
  type: boolean
  default: false

variables:
  # Package name, used to find the tarball that npm pack creates (<name>-<version>.tgz).
  pkgName: az401-day6-greet
  # SemVer MAJOR and MINOR: edit by hand when the public API changes.
  major: '1'
  minor: '0'
  # PATCH: counter() keeps a separate counter per prefix "major.minor", so bumping minor restarts PATCH at 0.
  patch: $[counter(format('{0}.{1}', variables['major'], variables['minor']), 0)]
  # Compile-time insertion: choose the pre-release suffix and npm dist-tag from the parameter.
  ${{ if eq(parameters.release, true) }}:
    suffix: ''
    distTag: latest
  ${{ else }}:
    suffix: '-ci.$(Build.BuildId)'
    distTag: next

stages:
# Stage 1 builds ONE immutable tarball and stores it as a pipeline artifact.
- stage: Build
  displayName: Version, test and pack
  jobs:
  - job: Pack
    pool:
      vmImage: ubuntu-latest
    steps:
    # Install Node 24 LTS on the agent (adds node and npm to PATH).
    - task: UseNode@1
      inputs:
        version: '24.x'
    # Append the build identity's credentials to day6/greet/.npmrc for this job only (reverted at job end).
    - task: npmAuthenticate@0
      inputs:
        workingFile: day6/greet/.npmrc
    # Compute the version once, stamp it into package.json, expose it as an output variable and make it the run number.
    - bash: |
        set -euo pipefail
        VER="$(major).$(minor).$(patch)$(suffix)"
        npm version "$VER" --no-git-tag-version
        echo "##vso[task.setvariable variable=pkgVersion;isOutput=true]$VER"
        echo "##vso[build.updatebuildnumber]$VER"
      name: setver
      displayName: Compute version
      workingDirectory: day6/greet
    # Upstream demo: install a public package THROUGH the feed; the npmjs upstream saves a copy (build identity is at least Collaborator).
    - script: npm install --no-save is-number@7.0.0
      displayName: Restore a public dependency via the feed upstream
      workingDirectory: day6/greet
    # Unit tests gate everything that follows.
    - script: npm test
      displayName: Test
      workingDirectory: day6/greet
    # Pack the tarball into the staging directory (node_modules is never packed).
    - script: npm pack --pack-destination "$(Build.ArtifactStagingDirectory)"
      displayName: Pack
      workingDirectory: day6/greet
    # Pipeline artifact (shortcut for PublishPipelineArtifact@1): kept with this run, deleted with the run.
    - publish: $(Build.ArtifactStagingDirectory)
      artifact: npm-tgz
      displayName: Publish pipeline artifact npm-tgz

# Stage 2 publishes the exact tarball that stage 1 tested.
- stage: Publish
  displayName: Publish to Azure Artifacts
  dependsOn: Build
  condition: succeeded()
  jobs:
  - job: Push
    pool:
      vmImage: ubuntu-latest
    variables:
      # Version computed in stage 1: stageDependencies.<stage>.<job>.outputs['<step>.<variable>'].
      pkgVersion: $[ stageDependencies.Build.Pack.outputs['setver.pkgVersion'] ]
    steps:
    # Checkout again: npm needs day6/greet/.npmrc to know the target registry.
    - checkout: self
    # Download the npm-tgz artifact of THIS run to $(Pipeline.Workspace)/npm-tgz.
    - download: current
      artifact: npm-tgz
    # Same Node version as the build stage.
    - task: UseNode@1
      inputs:
        version: '24.x'
    # Credentials for the feed again (each job starts clean).
    - task: npmAuthenticate@0
      inputs:
        workingFile: day6/greet/.npmrc
    # Publish to @Local of the feed. --tag is mandatory for pre-releases in npm 11.
    - script: npm publish "$(Pipeline.Workspace)/npm-tgz/$(pkgName)-$(pkgVersion).tgz" --tag $(distTag)
      displayName: npm publish $(pkgVersion) --tag $(distTag)
      workingDirectory: day6/greet
```

Sources for the YAML: `UseNode@1` ([doc](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/use-node-v1?view=azure-pipelines)), `npmAuthenticate@0` ([doc](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/npm-authenticate-v0?view=azure-pipelines)), `counter()` ([expressions](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/expressions?view=azure-devops)), `updatebuildnumber` and run numbers ([run numbers](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/run-number?view=azure-devops)), `publish:`/`download:` ([pipeline artifacts](https://learn.microsoft.com/en-us/azure/devops/pipelines/artifacts/pipeline-artifacts?view=azure-devops)), output variables across stages ([set variables in scripts](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/set-variables-scripts?view=azure-devops)), conditional insertion and `${{ else }}` ([template expressions](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/template-expressions?view=azure-devops)), npm 11 `--tag` rule ([npm/cli #7910](https://github.com/npm/cli/pull/7910)).

Commit and push the branch:

**Works in both**
```bash
# Stage the day6 folder (package, .npmrc, pipeline YAML) and commit it.
git add day6
git commit -m "Day 6: npm package and Azure Artifacts publishing pipeline"
# Publish the branch to Azure Repos and set upstream tracking (-u).
git push -u origin day6-packages
```

**Expected result:** `* [new branch] day6-packages -> day6-packages`.
**Common errors:** `TF402455: Pushes to this branch are not permitted`: you're on `main`. Run `git switch -c day6-packages` and push again.

#### Step 4: Create the pipeline and publish a pre-release

**Goal:** Pipeline `az401-day6-npm` runs on `day6-packages` and publishes `1.0.0-ci.<BuildId>` with dist-tag `next`.
**Why:** It covers *versioning strategy for pipeline artifacts* (counter + run number = package version), *multi-stage pipelines* and *publishing from Azure Pipelines YAML* ([az pipelines](https://learn.microsoft.com/en-us/cli/azure/pipelines?view=azure-cli-latest), [publish npm](https://learn.microsoft.com/en-us/azure/devops/pipelines/artifacts/npm?view=azure-devops)).

**PowerShell**
```powershell
# Create the YAML pipeline from the branch; --skip-first-run true so the first run is the one we queue next.
az pipelines create --name $pipe --repository az401-lab --repository-type tfsgit --branch $branch --yml-path day6/azure-pipelines.yml --skip-first-run true --query '{id:id, name:name}' -o table
# Queue a pre-release run (parameter release defaults to false) and keep the run ID.
$runId = az pipelines run --name $pipe --branch $branch --query id -o tsv
# Poll every 15 seconds until the run finishes.
do { Start-Sleep 15; $s = az pipelines runs show --id $runId --query status -o tsv; Write-Host $s } while ($s -ne "completed")
# Result and run number; the run number IS the package version.
az pipelines runs show --id $runId --query '{result:result, version:buildNumber}' -o table
$ver = az pipelines runs show --id $runId --query buildNumber -o tsv
```

**Ubuntu (bash)**
```bash
# Create the YAML pipeline from the branch; --skip-first-run true so the first run is the one we queue next.
az pipelines create --name "$PIPE" --repository az401-lab --repository-type tfsgit --branch "$BRANCH" \
  --yml-path day6/azure-pipelines.yml --skip-first-run true --query '{id:id, name:name}' -o table
# Queue a pre-release run (parameter release defaults to false) and keep the run ID.
RUN_ID=$(az pipelines run --name "$PIPE" --branch "$BRANCH" --query id -o tsv)
# Poll every 15 seconds until the run finishes.
until [ "$(az pipelines runs show --id "$RUN_ID" --query status -o tsv)" = "completed" ]; do sleep 15; echo waiting; done
# Result and run number; the run number IS the package version.
az pipelines runs show --id "$RUN_ID" --query '{result:result, version:buildNumber}' -o table
VER=$(az pipelines runs show --id "$RUN_ID" --query buildNumber -o tsv)
```

**Expected result:** `result: succeeded`, `version: 1.0.0-ci.<BuildId>` (for example `1.0.0-ci.57`).
**Portal path:** **Pipelines → az401-day6-npm → the run**. Stage *Version, test and pack* shows *Restore a public dependency via the feed upstream* and *Publish pipeline artifact npm-tgz*. Stage *Publish to Azure Artifacts* shows `npm publish 1.0.0-ci.57 --tag next`. **Artifacts → az401-day6-feed** lists `az401-day6-greet`.
**Common errors:**
- `No hosted parallelism has been purchased or granted`: request the free grant ([parallel jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/licensing/concurrent-jobs?view=azure-devops)) or use a self-hosted agent.
- `403 ... 'AddPackage'` or `E403`: step 2 wasn't done for **both** build identities.
- `E409 / conflict: the version already exists`: versions are immutable. **Re-running only the failed Publish job** after a partial publish hits this. Queue a **new** run instead, which gets a new counter value ([pipeline artifacts](https://learn.microsoft.com/en-us/azure/devops/pipelines/artifacts/pipeline-artifacts?view=azure-devops)).
- `npm error You must specify a tag using --tag when publishing a prerelease version`: the `--tag $(distTag)` part is missing.
- `npm warn Unknown project config "always-auth"`: harmless. It means an older `.npmrc` template was used. Remove the line.

#### Step 5: Inspect the pipeline artifact

**Goal:** See the run-scoped artifact and download the tarball.
**Why:** Pipeline artifacts move build output between stages and are deleted with the run. Feed packages are long-lived and governed by feed retention. Knowing which is which is a common exam distinction ([pipeline artifacts](https://learn.microsoft.com/en-us/azure/devops/pipelines/artifacts/pipeline-artifacts?view=azure-devops), [retention](https://learn.microsoft.com/en-us/azure/devops/pipelines/policies/retention?view=azure-devops)).

**PowerShell**
```powershell
# List artifacts of the run (type PipelineArtifact).
az pipelines runs artifact list --run-id $runId --query "[].{name:name, type:resource.type}" -o table
# Download the npm-tgz artifact to a local folder and list it.
az pipelines runs artifact download --run-id $runId --artifact-name npm-tgz --path "$work/dl-ado"
Get-ChildItem "$work/dl-ado"
```

**Ubuntu (bash)**
```bash
# List artifacts of the run (type PipelineArtifact).
az pipelines runs artifact list --run-id "$RUN_ID" --query "[].{name:name, type:resource.type}" -o table
# Download the npm-tgz artifact to a local folder and list it.
az pipelines runs artifact download --run-id "$RUN_ID" --artifact-name npm-tgz --path "$WORK/dl-ado"
ls -l "$WORK/dl-ado"
```

**Expected result:** `npm-tgz  PipelineArtifact`, then `az401-day6-greet-1.0.0-ci.<BuildId>.tgz` locally.
**Portal path:** run summary → **Related: 1 published** → `npm-tgz`.

#### Step 6: Publish a stable version

**Goal:** A second run with `release=true` publishes `1.0.1` with dist-tag `latest`.
**Why:** It shows the full strategy: pre-releases from every run, stable versions only on purpose. The counter counts **every** run of prefix `1.0`, so the stable gets patch `1` ([expressions: counter](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/expressions?view=azure-devops)). The `release` parameter is a runtime parameter passed with `--parameters` ([az pipelines run](https://learn.microsoft.com/en-us/cli/azure/pipelines?view=azure-cli-latest)).

**PowerShell**
```powershell
# Queue a stable run: --parameters sets the runtime parameter release=true (no -ci suffix, dist-tag latest).
$runId = az pipelines run --name $pipe --branch $branch --parameters release=true --query id -o tsv
# Wait for completion, then capture the stable version.
do { Start-Sleep 15; $s = az pipelines runs show --id $runId --query status -o tsv; Write-Host $s } while ($s -ne "completed")
$ver = az pipelines runs show --id $runId --query buildNumber -o tsv; $ver
```

**Ubuntu (bash)**
```bash
# Queue a stable run: --parameters sets the runtime parameter release=true (no -ci suffix, dist-tag latest).
RUN_ID=$(az pipelines run --name "$PIPE" --branch "$BRANCH" --parameters release=true --query id -o tsv)
# Wait for completion, then capture the stable version.
until [ "$(az pipelines runs show --id "$RUN_ID" --query status -o tsv)" = "completed" ]; do sleep 15; echo waiting; done
VER=$(az pipelines runs show --id "$RUN_ID" --query buildNumber -o tsv); echo "$VER"
```

**Expected result:** `1.0.1`. The feed now has two versions of `az401-day6-greet`: `1.0.0-ci.<id>` and `1.0.1`.
**Common errors:** `--parameters` ignored: the parameter name must match exactly (`release`), and the YAML on `day6-packages` must contain the `parameters:` block.

#### Step 7: Promote the stable version to `@Release` and verify the views

**Goal:** `1.0.1` is in `@Release`, and the pre-release stays only in `@Local`.
**Why:** *Views* are how Azure Artifacts communicates **quality** without changing the immutable package. Promotion needs Contributor or Owner and is one-way ([views concept](https://learn.microsoft.com/en-us/azure/devops/artifacts/concepts/views?view=azure-devops), [promote](https://learn.microsoft.com/en-us/azure/devops/artifacts/feeds/views?view=azure-devops), [REST npm Update Package](https://learn.microsoft.com/en-us/rest/api/azure/devops/artifactspackagetypes/npm/update-package?view=azure-devops-rest-7.1)).

**Portal path (alternative):** **Artifacts → az401-day6-feed → az401-day6-greet → version 1.0.1 → Promote → @Release → Promote**.

**PowerShell**
```powershell
# Fresh token, then a JSON Patch body that appends "Release" to the version's views array.
$adoTok = (az account get-access-token --resource 499b84ac-1321-427f-aa17-267ca6975798 --query accessToken -o tsv).Trim(); $h = @{ Authorization = "Bearer $adoTok" }
$body = @{ views = @{ op = "add"; path = "/views/-"; value = "Release" } } | ConvertTo-Json
# PATCH the npm package version on pkgs.dev.azure.com (project-scoped feed URL).
Invoke-RestMethod -Method Patch -Uri "https://pkgs.dev.azure.com/$org/$proj/_apis/packaging/feeds/$feed/npm/$pkg/versions/$($ver)?api-version=7.1" -Headers $h -ContentType "application/json" -Body $body
# Verify: every version of the package with the views it belongs to.
$r = Invoke-RestMethod -Uri "https://feeds.dev.azure.com/$org/$proj/_apis/packaging/feeds/$feed/packages?protocolType=npm&packageNameQuery=$pkg&includeAllVersions=true&api-version=7.1" -Headers $h
$r.value.versions | Select-Object version, @{ n = "views"; e = { ($_.views.name) -join "," } }
```

**Ubuntu (bash)**
```bash
# Fresh token, then PATCH the npm package version with a JSON Patch body that appends "Release" to its views array.
ADO_TOK=$(az account get-access-token --resource 499b84ac-1321-427f-aa17-267ca6975798 --query accessToken -o tsv)
curl -s -X PATCH -H "Authorization: Bearer $ADO_TOK" -H "Content-Type: application/json" \
  -d '{"views":{"op":"add","path":"/views/-","value":"Release"}}' \
  "https://pkgs.dev.azure.com/$ORG/$PROJ/_apis/packaging/feeds/$FEED/npm/$PKG/versions/$VER?api-version=7.1"
# Verify: every version of the package with the views it belongs to.
curl -s -H "Authorization: Bearer $ADO_TOK" \
  "https://feeds.dev.azure.com/$ORG/$PROJ/_apis/packaging/feeds/$FEED/packages?protocolType=npm&packageNameQuery=$PKG&includeAllVersions=true&api-version=7.1" \
  | jq -r '.value[].versions[] | "\(.version)  views=\([.views[]?.name] | join(","))"'
```

**Expected result:** The PATCH returns nothing or an empty body (HTTP 200). The listing shows `1.0.1  views=Release` and `1.0.0-ci.<id>  views=` (empty: it's only in the implicit `@Local`) ([REST Get Packages](https://learn.microsoft.com/en-us/rest/api/azure/devops/artifacts/artifact-details/get-packages?view=azure-devops-rest-7.1)). Consumers who should only get validated versions point their `.npmrc` at `https://pkgs.dev.azure.com/<org>/az401-lab/_packaging/az401-day6-feed@Release/npm/registry/`.
**Common errors:** `404 ... package version not found`: `$ver`/`VER` is empty (re-run step 6's last line). `403`: only Contributor or Owner can promote. A promotion **can't be undone**, so don't promote pre-releases to `@Release`.

#### Step 8: Prove the upstream save

**Goal:** See `is-number@7.0.0` saved in your feed from npmjs.
**Why:** Upstream sources copy every package a Collaborator-or-higher installs **through** the feed, including dependencies, so builds keep working if npmjs is down. Your own packages are searched first, then saved copies, then the upstreams in order ([upstream sources](https://learn.microsoft.com/en-us/azure/devops/artifacts/concepts/upstream-sources?view=azure-devops)).

**PowerShell**
```powershell
# List all npm packages in the feed: your package + the one saved from the npmjs upstream.
(Invoke-RestMethod -Uri "https://feeds.dev.azure.com/$org/$proj/_apis/packaging/feeds/$feed/packages?protocolType=npm&api-version=7.1" -Headers $h).value | Select-Object name, @{ n = "latest"; e = { $_.versions[0].version } }
```

**Ubuntu (bash)**
```bash
# List all npm packages in the feed: your package + the one saved from the npmjs upstream.
curl -s -H "Authorization: Bearer $ADO_TOK" "https://feeds.dev.azure.com/$ORG/$PROJ/_apis/packaging/feeds/$FEED/packages?protocolType=npm&api-version=7.1" \
  | jq -r '.value[] | "\(.name)  \(.versions[0].version)"'
```

**Expected result:** `az401-day6-greet 1.0.1` and **`is-number 7.0.0`**.
**Portal path:** **Artifacts → az401-day6-feed → filter Source = npmjs** shows `is-number` with source *npmjs*. **Feed settings → Upstream sources** shows each upstream's health.
**Common errors:** `is-number` missing: the restore step ran before you created the feed with upstreams, or the build identity was set to Reader (Readers can't save from upstreams).

#### Step 9: Publish a CalVer Universal Package

**Goal:** A config bundle `az401-day6-config` with version `YYYY.M.D` (for example `2026.11.29`) in the same feed.
**Why:** Universal Packages store **any files** (up to 4 TiB) with a name and version. Date versions suit config and tooling drops. The version must be lowercase with **no `+` build metadata**. Unpadded CalVer stays SemVer-valid ([Universal Packages](https://learn.microsoft.com/en-us/azure/devops/artifacts/quickstarts/universal-packages?view=azure-devops), [az artifacts universal](https://learn.microsoft.com/en-us/cli/azure/artifacts/universal?view=azure-cli-latest), [calver.org](https://calver.org/)). In a pipeline you'd use `UniversalPackages@1` ([doc](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/universal-packages-v1?view=azure-pipelines)).

**PowerShell**
```powershell
# A tiny "config bundle" folder to package.
New-Item -ItemType Directory -Force -Path "$work/upack" | Out-Null
Set-Content -Path "$work/upack/appsettings.json" -Value '{ "feature": "day6", "retentionDays": 7 }'
# Unpadded CalVer from today's date: yyyy.M.d gives e.g. 2026.11.29.
$calver = Get-Date -Format "yyyy.M.d"
# Publish to the project-scoped feed (--scope project needs --project). Uses your az login identity.
az artifacts universal publish --organization "https://dev.azure.com/$org" --project $proj --scope project --feed $feed --name az401-day6-config --version $calver --path "$work/upack" --description "Day 6 CalVer config bundle"
# Download it back into another folder to prove the round trip.
az artifacts universal download --organization "https://dev.azure.com/$org" --project $proj --scope project --feed $feed --name az401-day6-config --version $calver --path "$work/upack-dl"
Get-Content "$work/upack-dl/appsettings.json"
```

**Ubuntu (bash)**
```bash
# A tiny "config bundle" folder to package.
mkdir -p "$WORK/upack" && echo '{ "feature": "day6", "retentionDays": 7 }' > "$WORK/upack/appsettings.json"
# Unpadded CalVer from today's date: %-m and %-d drop leading zeros (e.g. 2026.11.29).
CALVER=$(date +%Y.%-m.%-d)
# Publish to the project-scoped feed (--scope project needs --project). Uses your az login identity.
az artifacts universal publish --organization "https://dev.azure.com/$ORG" --project "$PROJ" --scope project --feed "$FEED" \
  --name az401-day6-config --version "$CALVER" --path "$WORK/upack" --description "Day 6 CalVer config bundle"
# Download it back into another folder to prove the round trip.
az artifacts universal download --organization "https://dev.azure.com/$ORG" --project "$PROJ" --scope project --feed "$FEED" \
  --name az401-day6-config --version "$CALVER" --path "$WORK/upack-dl"
cat "$WORK/upack-dl/appsettings.json"
```

**Expected result:** JSON output of the publish with `"version": "2026.11.29"` (today's date), then the file content after download.
**Common errors:** First use downloads the ArtifactTool (takes a minute). `The feed with ID 'az401-day6-feed' doesn't exist`: `--scope project` and `--project` are missing (the default scope is `organization`). `Version is invalid`: you used a padded date or a `+` suffix.

#### Step 10: Set a feed retention policy and look at pipeline retention

**Goal:** The feed keeps at most 5 versions per package unless they were downloaded in the last 7 days. Promoted versions are exempt.
**Why:** The skill is *design a retention strategy for pipeline artifacts and dependencies*. Feed retention and **run** retention are separate. Run retention never deletes packages ([delete & recover](https://learn.microsoft.com/en-us/azure/devops/artifacts/how-to/delete-and-recover-packages?view=azure-devops), [retention policies](https://learn.microsoft.com/en-us/azure/devops/pipelines/policies/retention?view=azure-devops), [REST Set Retention Policy](https://learn.microsoft.com/en-us/rest/api/azure/devops/artifacts/retention-policies/set-retention-policy?view=azure-devops-rest-7.1)).

**PowerShell**
```powershell
# countLimit = max versions per package; daysToKeepRecentlyDownloadedPackages = keep anything downloaded within N days.
$body = @{ countLimit = 5; daysToKeepRecentlyDownloadedPackages = 7 } | ConvertTo-Json
# PUT the policy on the feed (Feed Owner only) and show what was stored.
Invoke-RestMethod -Method Put -Uri "https://feeds.dev.azure.com/$org/$proj/_apis/packaging/feeds/$feed/retentionpolicies?api-version=7.1" -Headers $h -ContentType "application/json" -Body $body
```

**Ubuntu (bash)**
```bash
# countLimit = max versions per package; daysToKeepRecentlyDownloadedPackages = keep anything downloaded within N days.
# PUT the policy on the feed (Feed Owner only) and show what was stored.
curl -s -X PUT -H "Authorization: Bearer $ADO_TOK" -H "Content-Type: application/json" \
  -d '{"countLimit":5,"daysToKeepRecentlyDownloadedPackages":7}' \
  "https://feeds.dev.azure.com/$ORG/$PROJ/_apis/packaging/feeds/$FEED/retentionpolicies?api-version=7.1" | jq
```

**Expected result:** `countLimit: 5`, `daysToKeepRecentlyDownloadedPackages: 7`.
**Portal paths:** **Feed settings → Feed details → Enable package retention** (same two fields). Run retention is in **Project settings → Pipelines → Settings** (days to keep artifacts, symbols and attachments; days to keep runs; PR runs; recent runs per pipeline). Just look, and don't change project-wide values for the lab.
**Common errors:** `401/403`: only a Feed Owner can set retention. Refresh the token if more than an hour has passed.

#### Verify Lab B

**PowerShell**
```powershell
# One call: every package in the feed (npm + Universal), with versions and views.
$adoTok = (az account get-access-token --resource 499b84ac-1321-427f-aa17-267ca6975798 --query accessToken -o tsv).Trim(); $h = @{ Authorization = "Bearer $adoTok" }
(Invoke-RestMethod -Uri "https://feeds.dev.azure.com/$org/$proj/_apis/packaging/feeds/$feed/packages?includeAllVersions=true&api-version=7.1" -Headers $h).value | ForEach-Object { $p = $_; $_.versions | ForEach-Object { "{0} [{1}] {2} views={3}" -f $p.name, $p.protocolType, $_.version, (($_.views.name) -join ",") } }
```

**Ubuntu (bash)**
```bash
# One call: every package in the feed (npm + Universal), with versions and views.
ADO_TOK=$(az account get-access-token --resource 499b84ac-1321-427f-aa17-267ca6975798 --query accessToken -o tsv)
curl -s -H "Authorization: Bearer $ADO_TOK" "https://feeds.dev.azure.com/$ORG/$PROJ/_apis/packaging/feeds/$FEED/packages?includeAllVersions=true&api-version=7.1" \
  | jq -r '.value[] | .name as $n | .protocolType as $t | .versions[] | "\($n) [\($t)] \(.version) views=\([.views[]?.name] | join(","))"'
```

**Expected result:** `az401-day6-greet [Npm] 1.0.1 views=Release`, `az401-day6-greet [Npm] 1.0.0-ci.<id> views=`, `is-number [Npm] 7.0.0 views=`, `az401-day6-config [UPack] 2026.11.29 views=`.

**Low-cost notes (Lab B):** about 1 MB of Artifacts storage, against the free 2 GiB per org. Two hosted-agent runs of about 2 minutes each, inside the free parallel-job minutes. No Azure subscription resources.

---

### Lab C: Publish to GitHub Packages from GitHub Actions (40 min, ₹0)

**Lab-specific prerequisites:** Lab A finished. `gh` signed in as `vijayraavi` with `repo` + `workflow` scopes (Day 1). The repo is public, so Actions minutes are free. You push only branch `day6-packages` and tag `greet-v1.0.0`. `main` and its `main-traceability` ruleset aren't touched.

#### Step 1: Add the scoped package to `az401-lab-app` on a branch

**Goal:** `packages/greet/` named `@vijayraavi/az401-greet`, with a `repository` field pointing at the repo.
**Why:** GitHub Packages accepts **only scoped** npm names (`@OWNER/name`, lowercase). The `repository` field **links** the package to the repo, so it inherits the repo's permissions and its workflows can use `GITHUB_TOKEN` ([npm registry](https://docs.github.com/en/packages/working-with-a-github-packages-registry/working-with-the-npm-registry), [publish Node.js packages](https://docs.github.com/en/actions/tutorials/publish-packages/publish-nodejs-packages)).

**PowerShell**
```powershell
# Clone the lab repo into the Day 6 folder and enter it.
gh repo clone $ghRepo "$work/gh"
Set-Location "$work/gh"
# Work on a branch: the ruleset on main requires PRs + the require-ab-link check.
git switch -c $branch
# Copy the Lab A sources into packages/greet.
New-Item -ItemType Directory -Force -Path packages/greet | Out-Null
Copy-Item "$work/greet-src/package.json", "$work/greet-src/index.js", "$work/greet-src/test.js" -Destination packages/greet/
```

**Ubuntu (bash)**
```bash
# Clone the lab repo into the Day 6 folder and enter it.
gh repo clone "$GH_REPO" "$WORK/gh" && cd "$WORK/gh"
# Work on a branch: the ruleset on main requires PRs + the require-ab-link check.
git switch -c "$BRANCH"
# Copy the Lab A sources into packages/greet.
mkdir -p packages/greet && cp "$WORK"/greet-src/{package.json,index.js,test.js} packages/greet/
```

**Works in both**
```bash
# npm pkg set edits package.json in place: scoped name (required by GitHub Packages) and the repository link.
cd packages/greet
npm pkg set name=@vijayraavi/az401-greet
npm pkg set repository.type=git repository.url=https://github.com/vijayraavi/az401-lab-app.git
# Show the result, then go back to the repo root.
npm pkg get name repository
cd ../..
```

**Expected result:** `"name": "@vijayraavi/az401-greet"` and the repository object.
**Common errors:** `Invalid name`: scopes and names must be lowercase.

#### Step 2: Add the publishing workflow

**Goal:** `.github/workflows/day6-npm-publish.yml` that tests, versions, packs, **attests**, uploads a **workflow artifact**, **publishes** with `GITHUB_TOKEN`, and **consumes** the package.
**Why:** It covers *GitHub Packages*, a *versioning strategy for pipeline artifacts* (run number + attempt for pre-releases, Git tag for stable) and least-privilege `GITHUB_TOKEN`. Only the publish job gets `packages: write` ([publish Node.js packages](https://docs.github.com/en/actions/tutorials/publish-packages/publish-nodejs-packages), [attestations](https://docs.github.com/en/actions/how-tos/secure-your-work/use-artifact-attestations/use-artifact-attestations), [upload-artifact](https://github.com/actions/upload-artifact)).

**Works in both**
```bash
# Open the new workflow file in VS Code; paste the YAML below and save.
code .github/workflows/day6-npm-publish.yml
```

```yaml
# Day 6: test, version, pack, attest and publish @vijayraavi/az401-greet to the GitHub Packages npm registry.
name: day6-npm-publish

on:
  push:
    # Branch pushes publish a pre-release <base>-ci.<run_number>.<run_attempt> with dist-tag "next".
    branches: [day6-packages]
    # Tag pushes like greet-v1.0.0 publish that exact stable version with dist-tag "latest".
    tags: ['greet-v*']
    # Run only when the package or this workflow changes (path filters are ignored for tag pushes).
    paths: ['packages/greet/**', '.github/workflows/day6-npm-publish.yml']

# Default for every job: read-only token. Each job adds only what it needs.
permissions:
  contents: read

jobs:
  build:
    runs-on: ubuntu-latest
    permissions:
      contents: read
      # id-token: OIDC token used by Sigstore to sign the attestation; attestations: store it in the repo.
      id-token: write
      attestations: write
    # Hand the computed version and dist-tag to later jobs.
    outputs:
      version: ${{ steps.ver.outputs.version }}
      tag: ${{ steps.ver.outputs.tag }}
    defaults:
      run:
        working-directory: packages/greet
    steps:
      # Source at the triggering commit.
      - uses: actions/checkout@v7
      # Node 24 LTS. No dependency cache in a job that signs artifacts.
      - uses: actions/setup-node@v7
        with:
          node-version: '24.x'
          package-manager-cache: false
      # One version per run: tag = stable; branch = pre-release with run number AND attempt (re-runs never collide).
      - id: ver
        run: |
          BASE=$(node -p "require('./package.json').version")
          if [[ "$GITHUB_REF" == refs/tags/greet-v* ]]; then
            VERSION="${GITHUB_REF_NAME#greet-v}"; TAG=latest
          else
            VERSION="${BASE}-ci.${GITHUB_RUN_NUMBER}.${GITHUB_RUN_ATTEMPT}"; TAG=next
          fi
          npm version "$VERSION" --no-git-tag-version
          echo "version=$VERSION" >> "$GITHUB_OUTPUT"
          echo "tag=$TAG" >> "$GITHUB_OUTPUT"
      # Unit tests gate the package.
      - run: npm test
      # Build the immutable tarball vijayraavi-az401-greet-<version>.tgz.
      - run: npm pack
      # Signed SLSA build provenance for the tarball (free on public repos; private repos need Enterprise Cloud).
      - uses: actions/attest@v4
        with:
          subject-path: packages/greet/*.tgz
      # Workflow artifact: passes the exact tarball to the publish job; expires after 5 days instead of the 90-day default.
      - uses: actions/upload-artifact@v7
        with:
          name: greet-tgz
          path: packages/greet/*.tgz
          retention-days: 5
          if-no-files-found: error

  publish:
    needs: build
    runs-on: ubuntu-latest
    permissions:
      contents: read
      # Lets GITHUB_TOKEN publish packages linked to this repository.
      packages: write
    steps:
      # Download the tested tarball into the workspace root.
      - uses: actions/download-artifact@v8
        with:
          name: greet-tgz
      # Writes an .npmrc that maps @vijayraavi to npm.pkg.github.com and reads auth from NODE_AUTH_TOKEN.
      - uses: actions/setup-node@v7
        with:
          node-version: '24.x'
          registry-url: 'https://npm.pkg.github.com'
          scope: '@vijayraavi'
          package-manager-cache: false
      # Publish the exact tarball. --tag next|latest (npm 11 requires --tag for pre-releases). Values come via env, not inline.
      - run: npm publish ./vijayraavi-az401-greet-*.tgz --tag "$DIST_TAG"
        env:
          NODE_AUTH_TOKEN: ${{ secrets.GITHUB_TOKEN }}
          DIST_TAG: ${{ needs.build.outputs.tag }}

  consume:
    needs: [build, publish]
    runs-on: ubuntu-latest
    permissions:
      contents: read
      # Read-only access is enough to install the package.
      packages: read
    steps:
      # Same registry mapping as publish; everything not under @vijayraavi still comes from npmjs.
      - uses: actions/setup-node@v7
        with:
          node-version: '24.x'
          registry-url: 'https://npm.pkg.github.com'
          scope: '@vijayraavi'
          package-manager-cache: false
      # Install the version just published into a throwaway project and call it.
      - run: |
          mkdir consumer && cd consumer && npm init -y > /dev/null
          npm install "@vijayraavi/az401-greet@${VERSION}"
          node -e "console.log(require('@vijayraavi/az401-greet').greet('AZ-401'))"
        env:
          NODE_AUTH_TOKEN: ${{ secrets.GITHUB_TOKEN }}
          VERSION: ${{ needs.build.outputs.version }}
```

Sources for the YAML: `setup-node` `registry-url`/`scope`/`NODE_AUTH_TOKEN` and `permissions: packages: write` ([publish Node.js packages](https://docs.github.com/en/actions/tutorials/publish-packages/publish-nodejs-packages), [setup-node](https://github.com/actions/setup-node)), path filters ignored for tags ([workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax)), `retention-days` ([upload-artifact](https://github.com/actions/upload-artifact)), `download-artifact@v8` ([download-artifact](https://github.com/actions/download-artifact)), `actions/attest@v4` + permissions ([attestations](https://docs.github.com/en/actions/how-tos/secure-your-work/use-artifact-attestations/use-artifact-attestations)), npm 11 `--tag` ([npm/cli #7910](https://github.com/npm/cli/pull/7910)).

#### Step 3: Push the branch and watch the run

**Goal:** The push triggers `day6-npm-publish`, which publishes `1.0.0-ci.<run>.1` with dist-tag `next`.
**Why:** It shows branch-driven pre-releases and a three-job flow (build → publish → consume) with separate token permissions per job ([GITHUB_TOKEN permissions](https://docs.github.com/en/actions/tutorials/authenticate-with-github_token)).

**Works in both**
```bash
# Commit the package and the workflow, then push the branch (allowed: the ruleset protects main only).
git add packages/greet .github/workflows/day6-npm-publish.yml
git commit -m "Day 6: publish @vijayraavi/az401-greet to GitHub Packages"
git push -u origin day6-packages
```

**PowerShell**
```powershell
# Give GitHub a few seconds to register the run, then grab the newest run of this workflow on the branch.
Start-Sleep 10
$ghRun = gh run list --repo $ghRepo --workflow day6-npm-publish.yml --branch $branch --limit 1 --json databaseId --jq '.[0].databaseId'
# Stream progress; --exit-status makes the command fail if the run fails.
gh run watch $ghRun --repo $ghRepo --exit-status
```

**Ubuntu (bash)**
```bash
# Give GitHub a few seconds to register the run, then grab the newest run of this workflow on the branch.
sleep 10
GH_RUN=$(gh run list --repo "$GH_REPO" --workflow day6-npm-publish.yml --branch "$BRANCH" --limit 1 --json databaseId --jq '.[0].databaseId')
# Stream progress; --exit-status makes the command fail if the run fails.
gh run watch "$GH_RUN" --repo "$GH_REPO" --exit-status
```

**Expected result:** Jobs `build`, `publish` and `consume` all ✓. The consume log prints `Hello, AZ-401! Packaged for AZ-401 Day 6.`.
**Portal path:** **github.com/vijayraavi/az401-lab-app → Actions → day6-npm-publish → run**. The run summary shows the **greet-tgz** artifact and an **attestation**. The repo home page's **Packages** sidebar shows `az401-greet`.
**Common errors:**
- `403 Forbidden ... permission_denied: write_package`: the `packages: write` line is missing in the publish job.
- `404 ... npm package "az401-greet" does not exist under owner`: wrong scope, or the `scope` input doesn't match `@vijayraavi`.
- `Unable to get ACTIONS_ID_TOKEN_REQUEST_URL`: the build job lacks `id-token: write`.
- `gh run list` returns nothing: wait a few more seconds. Push events with path filters only run when `packages/greet/**` or the workflow changed.

#### Step 4: Verify the package, the artifact and the attestation

**Goal:** See the package version through the REST API, download the workflow artifact and verify its provenance.
**Why:** Verification is where attestations pay off. Generating them alone gives no security benefit ([attestations concept](https://docs.github.com/en/actions/concepts/security/artifact-attestations)). The packages API needs `read:packages` ([REST packages](https://docs.github.com/en/rest/packages/packages)).

**PowerShell**
```powershell
# Add read:packages to your gh token (opens a browser for consent).
gh auth refresh -h github.com -s read:packages
# Package summary: visibility (private by default), linked repo, version count. npm package names in the API omit the scope.
gh api "/user/packages/npm/$ghPkg" --jq '{name, visibility, repo: .repository.full_name, versions: .version_count}'
gh api "/user/packages/npm/$ghPkg/versions" --jq '.[] | {id, version: .name, created_at}'
# Download the workflow artifact and verify the attestation against this repo.
gh run download $ghRun --repo $ghRepo --name greet-tgz --dir "$work/dl-gh"
gh attestation verify (Get-ChildItem "$work/dl-gh/*.tgz").FullName --repo $ghRepo
```

**Ubuntu (bash)**
```bash
# Add read:packages to your gh token (opens a browser for consent).
gh auth refresh -h github.com -s read:packages
# Package summary: visibility (private by default), linked repo, version count. npm package names in the API omit the scope.
gh api "/user/packages/npm/$GH_PKG" --jq '{name, visibility, repo: .repository.full_name, versions: .version_count}'
gh api "/user/packages/npm/$GH_PKG/versions" --jq '.[] | {id, version: .name, created_at}'
# Download the workflow artifact and verify the attestation against this repo.
gh run download "$GH_RUN" --repo "$GH_REPO" --name greet-tgz --dir "$WORK/dl-gh"
gh attestation verify "$WORK"/dl-gh/*.tgz --repo "$GH_REPO"
```

**Expected result:** `visibility: private`, `repo: vijayraavi/az401-lab-app`, one version `1.0.0-ci.<run>.1`, then `✓ Verification succeeded!` with the workflow `.github/workflows/day6-npm-publish.yml@refs/heads/day6-packages`.
**Common errors:** `HTTP 403: You need at least read:packages scope` means the refresh didn't complete. `no attestations found` means you're verifying a different file (for example one rebuilt locally). Only the CI-built tarball has an attestation.

#### Step 5: Release a stable version from a tag

**Goal:** Tag `greet-v1.0.0` publishes `1.0.0` with dist-tag `latest`.
**Why:** Tag-driven releases make the **Git tag the source of truth** for the stable version. Annotated tags (Day 5) carry who and when. `1.0.0` has higher precedence than every `1.0.0-ci.*` pre-release ([semver.org](https://semver.org/), [workflow syntax: tags](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax)).

**Works in both**
```bash
# Annotated tag on the current commit, pushed on its own (triggers the tags: filter).
git tag -a greet-v1.0.0 -m "@vijayraavi/az401-greet 1.0.0"
git push origin greet-v1.0.0
```

**PowerShell**
```powershell
# For tag pushes the run's "branch" is the tag name.
Start-Sleep 10
$ghRun = gh run list --repo $ghRepo --workflow day6-npm-publish.yml --branch greet-v1.0.0 --limit 1 --json databaseId --jq '.[0].databaseId'
gh run watch $ghRun --repo $ghRepo --exit-status
# The version list now includes 1.0.0.
gh api "/user/packages/npm/$ghPkg/versions" --jq '.[].name'
```

**Ubuntu (bash)**
```bash
# For tag pushes the run's "branch" is the tag name.
sleep 10
GH_RUN=$(gh run list --repo "$GH_REPO" --workflow day6-npm-publish.yml --branch greet-v1.0.0 --limit 1 --json databaseId --jq '.[0].databaseId')
gh run watch "$GH_RUN" --repo "$GH_REPO" --exit-status
# The version list now includes 1.0.0.
gh api "/user/packages/npm/$GH_PKG/versions" --jq '.[].name'
```

**Expected result:** `1.0.0` and `1.0.0-ci.<run>.1`.
**Common errors:** The run doesn't start: check that the tag pattern matches `greet-v*`. A second push of the **same** tag can't republish `1.0.0`, because versions are immutable ([npm publish](https://docs.npmjs.com/cli/v11/commands/npm-publish)).

#### Step 6: Review package access settings (read-only)

**Goal:** Know where package visibility and Actions access live.
**Why:** The npm registry supports **granular permissions**. A linked package inherits repo permissions until you change that. Other repos' workflows need explicit **Manage Actions access** ([about permissions](https://docs.github.com/en/packages/learn-github-packages/about-permissions-for-github-packages)).

**Portal path:** `https://github.com/users/vijayraavi/packages/npm/package/az401-greet` → **Package settings**: *Manage Actions access* (az401-lab-app is listed because it published the package), *Inherited access* (from the repo), *Danger Zone → Change visibility / Delete this package*. Don't change anything. Cleanup deletes the package.

#### Verify Lab C

**Works in both**
```bash
# Latest runs of the workflow (both should be success) and the package's linked repo.
gh run list --repo vijayraavi/az401-lab-app --workflow day6-npm-publish.yml --limit 3
gh api /user/packages/npm/az401-greet --jq '.repository.full_name'
```

**Expected result:** two `completed success` runs (branch `day6-packages` and `greet-v1.0.0`) and `vijayraavi/az401-lab-app`.

**Low-cost notes (Lab C):** Actions minutes on public repos are free. The package is private by default, so it counts a few KB against the **2 GB** Pro storage (shared with Actions artifacts). Downloads by Actions with `GITHUB_TOKEN` don't count toward transfer ([billing](https://docs.github.com/en/billing/concepts/product-billing/github-packages)). The artifact expires in 5 days.

---

### Lab D (optional): Copilot + MCP, read-only (10 min)

**Lab-specific prerequisites:** VS Code with GitHub Copilot agent mode and the Day 3 `mcp.json` (Azure DevOps remote MCP Server `https://mcp.dev.azure.com/<org>` and the GitHub MCP server). For least privilege today, add the headers `"X-MCP-Toolsets": "pipelines"` and `"X-MCP-Readonly": "true"` to the Azure DevOps entry ([remote MCP Server](https://learn.microsoft.com/en-us/azure/devops/mcp-server/remote-mcp-server?view=azure-devops)). No shell commands in this lab.

**Goal:** Use agents to inspect what the labs produced, and see where MCP stops.
**Why:** The study guide mixes Copilot and MCP into the pipeline skills. Knowing which tools really exist (pipeline artifacts yes, Artifacts feeds no) avoids wrong answers ([azure-devops-mcp](https://github.com/microsoft/azure-devops-mcp), [github-mcp-server](https://github.com/github/github-mcp-server)).

Prompts to try in Copilot Chat (agent mode):
1. `In Azure DevOps project az401-lab, list the last two runs of pipeline az401-day6-npm and the pipeline artifacts of each run.` → uses `pipelines_run` and `pipelines_artifact` (`list`). **Expected:** two runs with build numbers `1.0.0-ci.<id>` and `1.0.1`, each with artifact `npm-tgz`.
2. `In vijayraavi/az401-lab-app, list the artifacts of the latest day6-npm-publish run and their expiry dates.` → GitHub MCP `actions_get` with `list_workflow_run_artifacts`. **Expected:** `greet-tgz`, expiring 5 days after the run.
3. `Promote az401-day6-greet 1.0.1 to the Release view of feed az401-day6-feed.` → **Expected:** Copilot reports there's no MCP tool for Azure Artifacts feeds and proposes the REST `PATCH …/npm/{package}/versions/{version}` call from Lab B step 7. That's the correct behaviour. Don't let it guess a tool.
4. `Review .github/workflows/day6-npm-publish.yml for least-privilege GITHUB_TOKEN permissions and re-run safety.` → **Expected:** it confirms per-job permissions and notes that `run_attempt` in the version prevents re-run collisions.

**Common errors:** Tools missing: the `X-MCP-Toolsets` header excludes `pipelines`, or the org isn't Entra-backed. Remote MCP supports only Entra-backed orgs ([remote MCP Server](https://learn.microsoft.com/en-us/azure/devops/mcp-server/remote-mcp-server?view=azure-devops)).

---

### Cleanup (run these yourself; this removes only what today's labs created)

Nothing today created an Azure subscription resource. Every item below was created by these labs: the GitHub package `@vijayraavi/az401-greet`, branch `day6-packages` and tag `greet-v1.0.0` in `az401-lab-app`, pipeline `az401-day6-npm`, branch `day6-packages` in Azure Repos `az401-lab`, feed `az401-day6-feed` (with its packages), and `~/az401-day6`. **None of these commands touches `main`, the `az401-lab` project, the `az401-lab-app` repo itself, or any of your other feeds, pipelines or packages.** If you want to keep the feed for Day 7+ revision, skip step 2's feed deletion. The retention policy limits growth.

#### Step 1: GitHub: delete the package, the tag and the branch

**PowerShell**
```powershell
# Deleting packages needs delete:packages (+ read:packages); this opens a browser to add the scopes.
gh auth refresh -h github.com -s read:packages,delete:packages
# Delete ONLY the az401-greet npm package (all its versions). Restorable for 30 days.
gh api -X DELETE "/user/packages/npm/$ghPkg"
# Remove the lab tag and branch from GitHub (main is untouched).
Set-Location "$work/gh"
git push origin --delete greet-v1.0.0
git push origin --delete $branch
```

**Ubuntu (bash)**
```bash
# Deleting packages needs delete:packages (+ read:packages); this opens a browser to add the scopes.
gh auth refresh -h github.com -s read:packages,delete:packages
# Delete ONLY the az401-greet npm package (all its versions). Restorable for 30 days.
gh api -X DELETE "/user/packages/npm/$GH_PKG"
# Remove the lab tag and branch from GitHub (main is untouched).
cd "$WORK/gh"
git push origin --delete greet-v1.0.0
git push origin --delete "$BRANCH"
```

Optional: the two workflow runs remain in Actions history (their artifacts expire after 5 days). To remove them, use **Actions → day6-npm-publish → … → Delete workflow run**. Deleting a run also deletes its artifacts ([workflow artifacts](https://docs.github.com/en/actions/concepts/workflows-and-actions/workflow-artifacts)).

#### Step 2: Azure DevOps: delete the pipeline, the branch and the feed

**PowerShell**
```powershell
# Find the Day 6 pipeline by its exact name and delete it (its runs and their pipeline artifacts go with it).
$pipeId = az pipelines show --name $pipe --query id -o tsv
az pipelines delete --id $pipeId --yes
# Remove the lab branch from Azure Repos (main and its policies are untouched).
Set-Location "$work/ado"
git push origin --delete $branch
# Fresh Entra token; read the feed ID first (the recycle bin call needs the GUID).
$adoTok = (az account get-access-token --resource 499b84ac-1321-427f-aa17-267ca6975798 --query accessToken -o tsv).Trim(); $h = @{ Authorization = "Bearer $adoTok" }
$feedId = (Invoke-RestMethod -Uri "https://feeds.dev.azure.com/$org/$proj/_apis/packaging/feeds/$($feed)?api-version=7.1" -Headers $h).id
# Soft-delete ONLY az401-day6-feed (moves to the feed recycle bin for 30 days; Feed Owner only).
Invoke-RestMethod -Method Delete -Uri "https://feeds.dev.azure.com/$org/$proj/_apis/packaging/feeds/$($feedId)?api-version=7.1" -Headers $h
# Optional: permanently delete it now so it stops counting toward storage (irreversible).
Invoke-RestMethod -Method Delete -Uri "https://feeds.dev.azure.com/$org/$proj/_apis/packaging/feedrecyclebin/$($feedId)?api-version=7.1" -Headers $h
```

**Ubuntu (bash)**
```bash
# Find the Day 6 pipeline by its exact name and delete it (its runs and their pipeline artifacts go with it).
PIPE_ID=$(az pipelines show --name "$PIPE" --query id -o tsv)
az pipelines delete --id "$PIPE_ID" --yes
# Remove the lab branch from Azure Repos (main and its policies are untouched).
cd "$WORK/ado" && git push origin --delete "$BRANCH"
# Fresh Entra token; read the feed ID first (the recycle bin call needs the GUID).
ADO_TOK=$(az account get-access-token --resource 499b84ac-1321-427f-aa17-267ca6975798 --query accessToken -o tsv)
FEED_ID=$(curl -s -H "Authorization: Bearer $ADO_TOK" "https://feeds.dev.azure.com/$ORG/$PROJ/_apis/packaging/feeds/$FEED?api-version=7.1" | jq -r .id)
# Soft-delete ONLY az401-day6-feed (moves to the feed recycle bin for 30 days; Feed Owner only).
curl -s -X DELETE -H "Authorization: Bearer $ADO_TOK" "https://feeds.dev.azure.com/$ORG/$PROJ/_apis/packaging/feeds/$FEED_ID?api-version=7.1"
# Optional: permanently delete it now so it stops counting toward storage (irreversible).
curl -s -X DELETE -H "Authorization: Bearer $ADO_TOK" "https://feeds.dev.azure.com/$ORG/$PROJ/_apis/packaging/feedrecyclebin/$FEED_ID?api-version=7.1"
```

Sources: [REST Delete Feed](https://learn.microsoft.com/en-us/rest/api/azure/devops/artifacts/feed-management/delete-feed?view=azure-devops-rest-7.1), [REST Permanent Delete Feed](https://learn.microsoft.com/en-us/rest/api/azure/devops/artifacts/feed-recycle-bin/permanent-delete-feed?view=azure-devops-rest-7.1), [feeds: restore / permanently delete](https://learn.microsoft.com/en-us/azure/devops/artifacts/concepts/feeds?view=azure-devops). Portal alternative: **Feed settings → Delete feed**, then **feed picker → Deleted Feeds → Permanently Delete Feed**. If you skip the permanent delete, the feed name stays reserved and the feed keeps using storage for 30 days.

#### Step 3: Remove local files

**PowerShell**
```powershell
# Leave the folder first, then delete the whole Day 6 tree (package source, both clones, downloads, upack folders). -Recurse -Force removes .git folders too.
Set-Location ~
Remove-Item -Recurse -Force "$work"
```

**Ubuntu (bash)**
```bash
# Leave the folder first, then delete the whole Day 6 tree (package source, both clones, downloads, upack folders). -r recursive, -f no prompts.
cd ~
rm -rf "$WORK"
```

Your `az devops configure` defaults stay in place for tomorrow (works in both: `az devops configure --list` shows them). The extra `gh` token scopes (`read:packages`, `delete:packages`) can stay, or you can sign in again with `gh auth login` to reset them.

**Low-cost notes:** Azure Artifacts gives 2 GiB free per organization. Pipeline artifacts and pipeline caching don't count toward it. Deleted packages and feeds **do** count until the 30-day recycle bin empties, so permanently delete them if you're near the limit ([what is Azure Artifacts](https://learn.microsoft.com/en-us/azure/devops/artifacts/start-using-azure-artifacts?view=azure-devops), [pipeline artifacts](https://learn.microsoft.com/en-us/azure/devops/pipelines/artifacts/pipeline-artifacts?view=azure-devops), [delete & recover](https://learn.microsoft.com/en-us/azure/devops/artifacts/how-to/delete-and-recover-packages?view=azure-devops)). GitHub Packages is free for public packages. Private packages share the plan's storage with Actions artifacts, so short `retention-days` keeps that low ([billing](https://docs.github.com/en/billing/concepts/product-billing/github-packages)). Today's total: **₹0**.

---

## 3. Key takeaways

- **Pick the tool:** Azure Artifacts for Azure Pipelines, **views**, **upstream caching** of public registries and **Universal Packages**. GitHub Packages for GitHub-hosted code and CI, **ghcr.io**, and repo-linked permissions with `GITHUB_TOKEN`.
- **Feeds:** project-scoped (default) vs org-scoped. Roles are Reader → **Collaborator** (save from upstream) → **Contributor** (publish, promote) → Owner (delete, settings, upstreams). Pipelines publish only after **both** build identities get **Feed Publisher (Contributor)**.
- **Views:** publish only to **`@Local`**. **Promote** (one-way) to `@Prerelease`/`@Release` to signal quality without rebuilding. Consumers and downstream feeds point at `feed@Release`. Promoted versions are exempt from retention.
- **Upstreams:** one feed in `.npmrc`/`nuget.config`. Search order is local → saved → upstreams in order. Collaborator+ installs save immutable copies. You can't publish a version that already exists upstream.
- **Versioning:** SemVer for libraries (pre-release `-ci.N` < stable, `+build` ignored). CalVer for apps and config, **unpadded** `YYYY.M.D` to stay SemVer-valid. npm 11 needs `--tag` for pre-releases. Versions are immutable everywhere.
- **Pipeline artifacts:** compute **one version per run** (`counter()` + `updatebuildnumber`, or `run_number` + `run_attempt`/Git tag). Pass the tested tarball with `publish:`/`upload-artifact`. Publish that exact file. Attest it (`actions/attest@v4`, free on public repos). Run retention deletes artifacts with runs but **never packages**. Feed retention = max versions **and** not recently downloaded.
- **MCP reality check:** Azure DevOps MCP has `pipelines_artifact` but no feed tools. GitHub MCP has run-artifact methods but no package tools. Feed and package operations go through REST/CLI.

---

## Sources

- AZ-401 study guide: https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/az-401
- Azure Artifacts overview (2 GiB free): https://learn.microsoft.com/en-us/azure/devops/artifacts/start-using-azure-artifacts?view=azure-devops · feeds: https://learn.microsoft.com/en-us/azure/devops/artifacts/concepts/feeds?view=azure-devops · views concept: https://learn.microsoft.com/en-us/azure/devops/artifacts/concepts/views?view=azure-devops · promote packages: https://learn.microsoft.com/en-us/azure/devops/artifacts/feeds/views?view=azure-devops · upstream sources: https://learn.microsoft.com/en-us/azure/devops/artifacts/concepts/upstream-sources?view=azure-devops · feed permissions: https://learn.microsoft.com/en-us/azure/devops/artifacts/feeds/feed-permissions?view=azure-devops · delete/recover & retention: https://learn.microsoft.com/en-us/azure/devops/artifacts/how-to/delete-and-recover-packages?view=azure-devops · npm quickstart: https://learn.microsoft.com/en-us/azure/devops/artifacts/get-started-npm?view=azure-devops · Universal Packages: https://learn.microsoft.com/en-us/azure/devops/artifacts/quickstarts/universal-packages?view=azure-devops
- Azure Pipelines: publish npm: https://learn.microsoft.com/en-us/azure/devops/pipelines/artifacts/npm?view=azure-devops · npmAuthenticate@0: https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/npm-authenticate-v0?view=azure-pipelines · NuGetAuthenticate@1: https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/nuget-authenticate-v1?view=azure-pipelines · UniversalPackages@1: https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/universal-packages-v1?view=azure-pipelines · UseNode@1: https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/use-node-v1?view=azure-pipelines · Npm@1: https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/npm-v1?view=azure-pipelines · pipeline artifacts: https://learn.microsoft.com/en-us/azure/devops/pipelines/artifacts/pipeline-artifacts?view=azure-devops · run numbers: https://learn.microsoft.com/en-us/azure/devops/pipelines/process/run-number?view=azure-devops · expressions (counter): https://learn.microsoft.com/en-us/azure/devops/pipelines/process/expressions?view=azure-devops · retention: https://learn.microsoft.com/en-us/azure/devops/pipelines/policies/retention?view=azure-devops · Azure DevOps service connection (WIF): https://learn.microsoft.com/en-us/azure/devops/pipelines/library/add-devops-entra-service-connection?view=azure-devops · parallel jobs: https://learn.microsoft.com/en-us/azure/devops/pipelines/licensing/concurrent-jobs?view=azure-devops
- Azure DevOps REST 7.1: Create Feed https://learn.microsoft.com/en-us/rest/api/azure/devops/artifacts/feed-management/create-feed?view=azure-devops-rest-7.1 · npm Update Package (promote) https://learn.microsoft.com/en-us/rest/api/azure/devops/artifactspackagetypes/npm/update-package?view=azure-devops-rest-7.1 · Get Packages https://learn.microsoft.com/en-us/rest/api/azure/devops/artifacts/artifact-details/get-packages?view=azure-devops-rest-7.1 · Set Retention Policy https://learn.microsoft.com/en-us/rest/api/azure/devops/artifacts/retention-policies/set-retention-policy?view=azure-devops-rest-7.1 · Permanent Delete Feed https://learn.microsoft.com/en-us/rest/api/azure/devops/artifacts/feed-recycle-bin/permanent-delete-feed?view=azure-devops-rest-7.1
- Azure CLI: az artifacts universal https://learn.microsoft.com/en-us/cli/azure/artifacts/universal?view=azure-cli-latest · az pipelines https://learn.microsoft.com/en-us/cli/azure/pipelines?view=azure-cli-latest
- GitHub Packages npm registry: https://docs.github.com/en/packages/working-with-a-github-packages-registry/working-with-the-npm-registry · permissions: https://docs.github.com/en/packages/learn-github-packages/about-permissions-for-github-packages · billing: https://docs.github.com/en/billing/concepts/product-billing/github-packages · REST packages: https://docs.github.com/en/rest/packages/packages · publish Node.js packages with Actions: https://docs.github.com/en/actions/tutorials/publish-packages/publish-nodejs-packages
- GitHub Actions: workflow artifacts https://docs.github.com/en/actions/concepts/workflows-and-actions/workflow-artifacts · artifact attestations https://docs.github.com/en/actions/concepts/security/artifact-attestations and https://docs.github.com/en/actions/how-tos/secure-your-work/use-artifact-attestations/use-artifact-attestations · actions/attest https://github.com/actions/attest · upload-artifact https://github.com/actions/upload-artifact · download-artifact https://github.com/actions/download-artifact · setup-node https://github.com/actions/setup-node · repo Actions settings (retention, GITHUB_TOKEN defaults) https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/enabling-features-for-your-repository/managing-github-actions-settings-for-a-repository · workflow syntax https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax
- Versioning: https://semver.org/ · https://calver.org/ · npm publish https://docs.npmjs.com/cli/v11/commands/npm-publish · npm dist-tag https://docs.npmjs.com/cli/v12/commands/npm-dist-tag/ · npm 11 pre-release tag rule https://github.com/npm/cli/pull/7910
- MCP: Azure DevOps remote MCP Server https://learn.microsoft.com/en-us/azure/devops/mcp-server/remote-mcp-server?view=azure-devops · azure-devops-mcp https://github.com/microsoft/azure-devops-mcp · github-mcp-server https://github.com/github/github-mcp-server
