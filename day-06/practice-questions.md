# Day 6 Practice Questions (exam style)

### Q1
You create a project-scoped Azure Artifacts feed with default settings. A YAML pipeline in the same project runs `npmAuthenticate@0` and then `npm publish`. The publish step fails with a 403 error, but `npm install` from the same feed works. What should you do?

- **A.** Create a PAT with *Packaging (Read & write)* scope and store it as a secret pipeline variable.
- **B.** In the feed's permissions, give the project's build service identity (`[Project] Build Service ([Org])`, and `Project Collection Build Service` if used) the **Feed Publisher (Contributor)** role.
- **C.** Add the build service identity to the **Project Administrators** group.
- **D.** Change the feed's default view from `@Local` to `@Release`.

**Answer: B.** By default the build service identities are **Feed and Upstream Reader (Collaborator)**. They can restore and save packages from upstream sources but can't publish. Publishing needs Feed Publisher (Contributor) or higher. A PAT is unnecessary (and a long-lived secret), and changing the default view doesn't let anyone publish to it. [Source](https://learn.microsoft.com/en-us/azure/devops/artifacts/feeds/feed-permissions?view=azure-devops)

### Q2
Your team publishes every CI build of an internal npm library to an Azure Artifacts feed. Downstream application teams must consume **only** versions that passed integration testing, without changing the package versions and without a second feed. What should you implement?

- **A.** Publish tested versions directly to the `@Release` view from the release stage.
- **B.** Rebuild the library with a `-release` suffix after testing and publish it again.
- **C.** Publish to the feed (`@Local`), promote tested versions to the `@Release` view, and point consumers' `.npmrc` at `…/_packaging/<feed>@Release/npm/registry/`.
- **D.** Configure the `@Release` view as an upstream source of `@Local`.

**Answer: C.** You always publish to the base feed (`@Local`). Promoting a version adds it to a view without changing or rebuilding it, and consumers (or other feeds' upstreams) reference the view. You can't publish directly into a view, and promotion is one-way. [Source](https://learn.microsoft.com/en-us/azure/devops/artifacts/feeds/views?view=azure-devops)

### Q3
Developers' `.npmrc` files list both npmjs.org and an internal feed, and builds sometimes resolve different versions on different machines. Security also wants copies of public packages kept even if npmjs.org removes them. What should you recommend?

- **A.** Keep one `registry=` line pointing at an Azure Artifacts feed that has npmjs.org configured as an **upstream source**.
- **B.** Commit `node_modules` to the repository.
- **C.** Add a second `registry=` line so npm falls back to npmjs.org.
- **D.** Move the packages to GitHub Packages and configure it as a proxy for npmjs.org.

**Answer: A.** Upstream sources give one feed with a deterministic search order. Packages installed through an upstream are **saved** in the feed, so they keep working if the public registry is unavailable, and saved versions are immutable. npm supports only one `registry` line, and GitHub Packages has no upstream proxy. [Source](https://learn.microsoft.com/en-us/azure/devops/artifacts/concepts/upstream-sources?view=azure-devops)

### Q4
A platform team publishes an internal npm configuration bundle on every release. Consumers care about **when** a bundle was released, not API compatibility. The team proposes `YYYY.0M.0D` versions (for example `2026.11.09`). What should you recommend?

- **A.** Use `YYYY.0M.0D`, because npm keeps zero-padded versions exactly as written.
- **B.** Use CalVer without zero padding, `YYYY.M.D` (for example `2026.11.9`), because SemVer-based tools like npm don't allow leading zeros.
- **C.** Use `YY.0M` (for example `26.11`), like Ubuntu.
- **D.** Use SemVer `1.0.0+20261109`, because build metadata sets precedence.

**Answer: B.** CalVer fits time-based releases, and calver.org recommends unpadded versions as the default because padding breaks strict SemVer tools. SemVer forbids leading zeros (npm silently rewrites `2026.11.09` to `2026.11.9`), a two-part `26.11` isn't valid SemVer, and build metadata is ignored for precedence. [Source](https://calver.org/) · [SemVer](https://semver.org/)

### Q5
A GitHub Actions workflow in a personal-account repository publishes `@contoso/lib` to GitHub Packages using `GITHUB_TOKEN`. It fails with `403 Forbidden` even though the `.npmrc` is correct. The organization forbids storing PATs as secrets. What should you change?

- **A.** Create a fine-grained PAT with Packages write permission.
- **B.** Add `permissions: packages: write` (and `contents: read`) to the publishing job.
- **C.** Make the repository public.
- **D.** Set `always-auth: true` on `actions/setup-node`.

**Answer: B.** The `GITHUB_TOKEN` in new personal-account repos is read-only for `contents` and `packages` by default, so the publishing job must request `packages: write`. GitHub Packages doesn't accept fine-grained PATs for npm, and `always-auth` was removed from `setup-node` v6. [Source](https://docs.github.com/en/actions/tutorials/publish-packages/publish-nodejs-packages) · [Actions settings](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/enabling-features-for-your-repository/managing-github-actions-settings-for-a-repository)
