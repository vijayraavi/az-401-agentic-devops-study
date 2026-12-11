# Day 18 Error Log (Mock 1 + Mock 2)

Log **every** wrong answer and every **lucky guess** (marked `?` but right). One row per question. The study-guide bullet comes from the answer-key column of each mock; quote it as written in the [AZ-401 study guide](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/az-401).

**Root-cause codes** (see [lesson.md](lesson.md) Section 1.5): **K** didn't know the fact · **R** misread a constraint · **P** platform mix-up (Azure DevOps ↔ GitHub) · **T** ran out of time.

**Re-drill options:** Lab A (ADO WIF + target-branch policy), Lab B (GitHub OIDC subject + rulesets + `AB#`), Lab C (KQL flaky runs), or the earlier day's lab named in the table.

## Template

| # | Mock / Q | My answer → correct | Domain | Study-guide bullet (quote) | Code | Why I got it wrong (one line) | Fix: source link | Re-drill lab | Re-tested (date, ✓/✗) |
|---|---|---|---|---|---|---|---|---|---|
| 1 |  |  |  |  |  |  |  |  |  |
| 2 |  |  |  |  |  |  |  |  |  |
| 3 |  |  |  |  |  |  |  |  |  |
| 4 |  |  |  |  |  |  |  |  |  |
| 5 |  |  |  |  |  |  |  |  |  |
| 6 |  |  |  |  |  |  |  |  |  |
| 7 |  |  |  |  |  |  |  |  |  |
| 8 |  |  |  |  |  |  |  |  |  |
| 9 |  |  |  |  |  |  |  |  |  |
| 10 |  |  |  |  |  |  |  |  |  |

## Pre-filled examples (from the Day 17 weak areas; replace with your own)

| # | Mock / Q | My answer → correct | Domain | Study-guide bullet (quote) | Code | Why I got it wrong (one line) | Fix: source link | Re-drill lab | Re-tested (date, ✓/✗) |
|---|---|---|---|---|---|---|---|---|---|
| E1 | Mock 2 / Q3 | C → **B** | D4 Security | "Implement and manage secretless authentication in Azure Pipelines and GitHub Actions" | K | Forgot that repos created after 15 Jul 2026 use the immutable `OWNER@ID/REPO@ID` prefix in the OIDC `sub` | [GitHub OIDC reference](https://docs.github.com/en/actions/reference/security/oidc) | Lab B, Steps B2–B3 (print `sub` with and without `environment:`) | 12 Dec ✓ |
| E2 | Mock 1 / Q11 | C → **B** | D2 Source control | "Implement branch merging restrictions by using branch policies and branch protection rules" | P | Added the approvals from two rulesets; GitHub applies the **most restrictive** rule, it doesn't sum them | [about rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets) | Lab B, Step B4 (`GET /rules/branches/day18-target`) | 12 Dec ✓ |
| E3 | Mock 1 / Q1 | A → **B** | D1 Processes | "Design traceability, including repositories, bugs, and quality" | R | Thought a PR comment links like a description; only commit messages and PR/issue **descriptions** link | [link GitHub to Boards](https://learn.microsoft.com/en-us/azure/devops/boards/github/link-to-from-github?view=azure-devops) | Lab B, Step B6 (`AB#` title vs body) | — |

## Domain tally (fill in after both mocks)

| Domain | Weight | Misses Mock 1 | Misses Mock 2 | Total misses | Action |
|---|---|---|---|---|---|
| D1 Processes and communications | 15–20% |  |  |  | Day 1–3 cheat sheets |
| D2 Source control strategy | 10–15% |  |  |  | Day 4–5 cheat sheets, Lab A Step A5 / Lab B Step B4 |
| D3 Build and release pipelines | 35–40% |  |  |  | Day 6–11 + Day 17 cheat sheets |
| D4 Security and compliance | 15–20% |  |  |  | Day 12–14 cheat sheets, Labs A/B |
| D5 Instrumentation | 15–20% |  |  |  | Day 15–16 cheat sheets, Lab C |

**Rule of thumb:** a domain with **≥ 3 misses** gets 30 minutes on Day 19 before the rapid-fire set; a domain with 0–1 misses gets only its cheat sheet.
