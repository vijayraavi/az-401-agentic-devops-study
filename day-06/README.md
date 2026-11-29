# Day 6 | Sun 29 Nov 2026 (IST): Package management: Azure Artifacts feeds, views, upstream sources vs GitHub Packages; SemVer vs CalVer; pipeline artifact versioning

- [lesson.md](lesson.md): concepts (choosing between Azure Artifacts and GitHub Packages, feed scope and the four feed roles, views `@Local`/`@Prerelease`/`@Release` and one-way promotion, upstream sources and saved packages, SemVer vs CalVer and npm's rules, pipeline artifact versioning with run numbers, `counter()`, `publish:`/`upload-artifact` and attestations, retention for runs vs feeds, Copilot/MCP angle), Mermaid diagrams, labs A–D (local npm package with SemVer and CalVer bumps; Azure Artifacts feed, permissions, YAML pipeline publish with `npmAuthenticate@0`, promotion to `@Release`, upstream save, Universal Package and retention policy; GitHub Actions publish to GitHub Packages with `GITHUB_TOKEN`, attestation and artifact download; MCP prompts), cleanup, cost notes
- [cheatsheet.md](cheatsheet.md): one-page summary
- [infographic.png](infographic.png): visual summary (regenerate with `python3 make_infographic.py`)
- [practice-questions.md](practice-questions.md): 5 exam-style questions with answers
