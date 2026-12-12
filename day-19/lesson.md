# Day 19 (Sat 12 Dec 2026): Final revision, exam logistics and 30-question rapid fire

**Domain: Revision across all five domains** (weights from the [study guide](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/az-401), re-fetched 12 Dec 2026; the page still says *Last updated 2026-10-13*, so **nothing in the skills measured changed** since you started).

Today's plan (PLAN.md Day 19): light review of all cheat sheets, exam logistics (ID, Pearson VUE check-in), early night, final 30-question rapid fire. **Time box: about 3 h in total, finished by early evening.**

| Block | Time | What |
|---|---|---|
| Concepts (this file, sections 1–5) | 30 min | Skim only. Don't learn anything new |
| Labs 0, A, B, C (final smoke drills) | 30–45 min | ₹0, read-only, run only if you feel like a warm-up |
| [practice-questions.md](practice-questions.md) | 45 min | 30 questions, **no notes**, then read only the explanations of the misses |
| [cheatsheet.md](cheatsheet.md) | 20 min | One read, then put it away |
| Logistics + early night | rest of the evening | ID in the bag, route planned, **sleep** |

---

## 0. What the exam is (re-checked 12 Dec 2026)

| Fact | Value | Source |
|---|---|---|
| Exam | **AZ-401** (beta), *Designing and Implementing Microsoft Agentic DevOps Solutions*; counts toward *Microsoft Certified: Agentic DevOps Engineer Expert (beta)* | [exam page](https://learn.microsoft.com/en-us/credentials/certifications/exams/az-401/) |
| Your slot | **Sun 13 Dec 2026, 1:30 PM IST**, VAST Technologies (Pearson VUE test centre) | your booking (check the confirmation email) |
| Pass mark | **700 on a 1–1,000 scaled score** (not 70 %) | [scoring](https://learn.microsoft.com/en-us/credentials/certifications/exam-scoring-reports) |
| Beta result | **No score on the day.** Beta exams are scored after the exam goes live (about 10 days after it goes live, which is about 10–12 weeks after the beta period starts; can be up to about 14 weeks) | [beta exams](https://learn.microsoft.com/en-us/credentials/certifications/beta-exams), [scoring](https://learn.microsoft.com/en-us/credentials/certifications/exam-scoring-reports) |
| Practice assessment | **Not available** for AZ-401 | [exam page](https://learn.microsoft.com/en-us/credentials/certifications/exams/az-401/) |
| Preview features | Most questions are GA; commonly used Preview features can appear | [study guide](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/az-401) |
| Languages you must read | YAML, KQL, Bicep, on both Azure DevOps and GitHub, with AI tools | [study guide](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/az-401) |

### 0.1 Domain weights → expected questions

Most exams have 40–60 questions ([exam duration](https://learn.microsoft.com/en-us/credentials/support/exam-duration-exam-experience)); the number can vary, so treat the table as an estimate, not a promise.

```mermaid
flowchart LR
    T["AZ-401<br/>5 domains"]:::root
    T --> P["BUILD & RELEASE PIPELINES<br/>35–40 %<br/>about 15–23 Qs"]:::pipe
    T --> PR["PROCESSES & COMMS<br/>15–20 %<br/>about 6–12 Qs"]:::proc
    T --> S["SECURITY & COMPLIANCE<br/>15–20 %<br/>about 6–12 Qs"]:::sec
    T --> I["INSTRUMENTATION<br/>15–20 %<br/>about 6–12 Qs"]:::inst
    T --> SC["SOURCE CONTROL<br/>10–15 %<br/>about 4–9 Qs"]:::src
    classDef root fill:#2d3436,stroke:#FDCB6E,color:#fff,stroke-width:3px
    classDef pipe fill:#d63031,stroke:#7a1010,color:#fff,stroke-width:3px
    classDef proc fill:#0984e3,stroke:#064f8a,color:#fff,stroke-width:2px
    classDef sec fill:#6c5ce7,stroke:#2d1f8f,color:#fff,stroke-width:2px
    classDef inst fill:#00b894,stroke:#006b56,color:#fff,stroke-width:2px
    classDef src fill:#fdcb6e,stroke:#a07800,color:#222,stroke-width:2px
```

Spend your **last-day energy where the points are**: pipelines (more than a third of the exam), then the three 15–20 % domains equally, then source control.

---

## 1. Concepts

### 1.1 Final-day review strategy (what to do and what NOT to do)

```mermaid
flowchart TD
    A["TODAY (Sat)"]:::day --> B["1. Skim cheatsheet.md once<br/>(20 min)"]:::do
    B --> C["2. 30-Q rapid fire, closed book<br/>(45 min, about 90 s per Q)"]:::do
    C --> D{"Score?"}:::dec
    D -- "24+ right" --> E["Read only the explanations<br/>of the misses"]:::ok
    D -- "under 24" --> F["Re-read the cheat-sheet lines<br/>of the 2 weakest domains ONLY"]:::warn
    E --> G["Labs 0/A/B/C as a warm-up<br/>(optional, read-only)"]:::do
    F --> G
    G --> H["Pack ID, check route,<br/>stop studying by 8 PM"]:::stop
    H --> I["Sleep 7–8 h"]:::ok
    classDef day fill:#2d3436,stroke:#FDCB6E,color:#fff,stroke-width:3px
    classDef do fill:#0984e3,stroke:#064f8a,color:#fff,stroke-width:2px
    classDef dec fill:#fdcb6e,stroke:#a07800,color:#222,stroke-width:2px
    classDef ok fill:#00b894,stroke:#006b56,color:#fff,stroke-width:2px
    classDef warn fill:#e17055,stroke:#8a3a26,color:#fff,stroke-width:2px
    classDef stop fill:#d63031,stroke:#7a1010,color:#fff,stroke-width:2px
```

- **Don't** start new topics, new features or new labs that create resources. Recall beats re-reading, and sleep beats both.
- **Do** re-test traps (they cost the most points): WIF vs secret, environment checks vs `ManualValidation`, ruleset vs branch protection, ADO vs GitHub vocabulary.
- **Beta exam attitude:** some beta questions are unscored and you can't tell which ones ([scoring](https://learn.microsoft.com/en-us/credentials/certifications/exam-scoring-reports)), so answer every question as if it counts and never burn 6 minutes on one.

### 1.2 One-screen recap of every domain (distilled from Days 1–18)

**D1 Processes and communications (15–20 %)** ([study guide](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/az-401))
- Flow of work = plan → build → deploy → operate, with feedback loops (notifications, service hooks). Boards process template: Basic / Agile / Scrum / CMMI ([choose a process](https://learn.microsoft.com/en-us/azure/devops/boards/work-items/guidance/choose-process?view=azure-devops)).
- Traceability: `AB#123` in a commit message, **PR description** or issue description (not the PR title or comments); `Fixes AB#123` moves the item only when merged to the **default branch** ([link GitHub to Boards](https://learn.microsoft.com/en-us/azure/devops/boards/github/link-to-from-github?view=azure-devops)).
- Metrics: **lead time** = created → completed; **cycle time** = first In Progress → completed ([cycle and lead time](https://learn.microsoft.com/en-us/azure/devops/report/dashboards/cycle-time-and-lead-time?view=azure-devops)); DORA *change lead time* = commit → production ([DORA metrics](https://dora.dev/guides/dora-metrics/)).
- MCP: Azure DevOps remote MCP at `https://mcp.dev.azure.com/{org}` (Entra-backed org, headers `X-MCP-Toolsets`, `X-MCP-Readonly`) ([ADO MCP](https://learn.microsoft.com/en-us/azure/devops/mcp-server/remote-mcp-server?view=azure-devops)); GitHub remote MCP `https://api.githubcopilot.com/mcp/` ([GitHub MCP](https://github.com/github/github-mcp-server/blob/main/docs/remote-server.md)); Copilot cloud agent MCP is set in the repo's settings as JSON with a required `tools` list and secrets named `COPILOT_MCP_*`, **no OAuth remote servers** ([configure MCP](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/configure-mcp-servers)).
- Agent guardrails: instructions *guide*, custom-agent `tools` *restrict*, skills live in `.github/skills/<name>/SKILL.md` ([custom agents](https://docs.github.com/en/copilot/reference/custom-agents-configuration), [skills](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/customize-cloud-agent/add-skills)). CODEOWNERS: **last matching pattern wins** ([code owners](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners)).

**D2 Source control (10–15 %)**
- Branching: trunk-based, feature, release, GitHub flow, Git flow, **Git worktree** (several working folders from one repo) ([git worktree](https://git-scm.com/docs/git-worktree)).
- Azure Repos **branch policies** apply to the PR's **target** branch; a required policy makes the branch PR-only (`TF402455`) ([branch policies](https://learn.microsoft.com/en-us/azure/devops/repos/git/branch-policies?view=azure-devops)).
- GitHub **rulesets** aggregate, the **most restrictive** rule wins, only **Active** rulesets enforce, rulesets can also target **tags**; check the result with `GET /repos/{o}/{r}/rules/branches/{branch}` ([about rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets), [REST rules](https://docs.github.com/en/rest/repos/rules)).
- Copilot agent PRs: the person who asked for the PR **can't approve it**, workflows wait for **Approve and run** ([cloud agent risks](https://docs.github.com/en/copilot/concepts/agents/cloud-agent/risks-and-mitigations)).
- Migration ADO → GitHub: **GitHub Enterprise Importer** (`gh ado2gh`) ([GEI](https://docs.github.com/en/migrations/using-github-enterprise-importer/migrating-repositories-with-github-enterprise-importer/migrating-repositories-from-azure-devops-to-github-enterprise-cloud)). Remove leaked data from history with `git filter-repo`/BFG, force-push, and **rotate the secret** ([remove sensitive data](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository)).

**D3 Build and release pipelines (35–40 %)**
- **YAML only** (no classic release). Triggers: `trigger`/`pr` with `branches` + `paths`; templates: `extends`, `steps`, `jobs`, `stages`; typed `parameters`; a custom `condition` **replaces** `succeeded()` ([pipeline triggers](https://learn.microsoft.com/en-us/azure/devops/pipelines/build/triggers?view=azure-devops), [conditions](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/conditions?view=azure-devops)).
- Environments: **approvals and checks** (Approvals, Branch control, Business hours, Required template, Exclusive lock, Invoke Azure Function/REST API, Query Azure Monitor) are configured on the *environment* and apply to every pipeline that deploys there; `ManualValidation@1` is a **task** in one pipeline, agentless job only ([approvals and checks](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops), [ManualValidation](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/manual-validation-v1?view=azure-pipelines)).
- Agents: Microsoft-hosted, self-hosted, VM scale set, **Managed DevOps Pools** (managed, can join your VNet) ([Managed DevOps Pools](https://learn.microsoft.com/en-us/azure/devops/managed-devops-pools/overview?view=azure-devops)); GitHub: hosted, larger, self-hosted runners.
- Deployment strategies: blue-green, canary, ring, progressive exposure, feature flags, A/B; **slot swap** = near-zero downtime with fast rollback ([deployment strategies](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/deployment-jobs?view=azure-devops), [App Service slots](https://learn.microsoft.com/en-us/azure/app-service/deploy-staging-slots)).
- Packages: Azure Artifacts feeds with **upstream sources** and **views** (`@Local`, `@Prerelease`, `@Release`); SemVer vs CalVer ([feed views](https://learn.microsoft.com/en-us/azure/devops/artifacts/concepts/views?view=azure-devops), [upstream sources](https://learn.microsoft.com/en-us/azure/devops/artifacts/concepts/upstream-sources?view=azure-devops)).
- IaC: Bicep + `what-if` before approval ([what-if](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deploy-what-if)). Hotfix: branch from the release, **out-of-order stage execution** needs the *Manage stage run order* permission ([sprint 281 notes](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/sprint-281-update)).
- **GitHub Agentic Workflows (`gh aw`)**: Markdown workflow in `.github/workflows/*.md` → `gh aw compile` → `*.lock.yml`; the agent job is **read-only by default**, writes go through **safe outputs** ([gh-aw](https://github.github.com/gh-aw/)).
- Maintenance: monitor failure rate, duration and flaky tests; optimise with caching (`Cache@2`), parallelism, right-sized agents; retention policies for runs and artifacts ([caching](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/caching?view=azure-devops), [retention](https://learn.microsoft.com/en-us/azure/devops/pipelines/policies/retention?view=azure-devops)).

**D4 Security and compliance (15–20 %)**
- **Secretless** = workload identity federation (WIF) / OIDC. ADO: create the service connection first (`creationMode: Manual` when automating), then copy its **issuer + subject** into the federated credential, then assign a role ([automate WIF](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/automate-service-connections?view=azure-devops)). GitHub: federated credential subject is `…:environment:<env>` if the job uses an environment, else `…:ref:refs/heads/<branch>`; new repos can use `repo:OWNER@ID/REPO@ID` ([GitHub OIDC](https://docs.github.com/en/actions/reference/security/oidc)). A mismatch gives `AADSTS700213`.
- Workflow needs `permissions: id-token: write` for OIDC; `GITHUB_TOKEN` should be least-privilege; GitHub **Apps** beat PATs for cross-repo automation ([GITHUB_TOKEN](https://docs.github.com/en/actions/security-for-github-actions/security-guides/automatic-token-authentication)).
- Managed identity vs service principal: **managed identity** has no secret to rotate (user-assigned = reusable across resources); service principal = secret/cert to manage ([managed identities](https://learn.microsoft.com/en-us/entra/identity/managed-identities-azure-resources/overview)).
- Key Vault in pipelines: `AzureKeyVault@2` (ADO) or login + CLI (Actions); secure files, secret variables, GitHub secrets; never echo secrets ([Key Vault task](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/azure-key-vault-v2?view=azure-pipelines), [secrets in pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/secrets?view=azure-devops)).
- Scanning: **GHAS** (GitHub) and **GitHub Advanced Security for Azure DevOps** (secret scanning + push protection, dependency scanning, CodeQL code scanning via pipeline tasks); **Defender for Cloud DevOps security** connects ADO and GitHub ([GHAzDO](https://learn.microsoft.com/en-us/azure/devops/repos/security/configure-github-advanced-security-features?view=azure-devops), [Defender for Cloud](https://learn.microsoft.com/en-us/azure/defender-for-cloud/defender-for-devops-introduction)).
- Azure DevOps PATs are the weakest option: prefer Entra tokens / WIF; **global PATs stop working 27 Jan 2027** ([PAT refresh](https://devblogs.microsoft.com/devops/reduce-pat-usage-in-azure-devops-2026-refresh/)).

**D5 Instrumentation (15–20 %)**
- Dashboards: flow of work, cycle time, lead time, time to recovery (Analytics widgets) ([dashboard widgets](https://learn.microsoft.com/en-us/azure/devops/report/dashboards/widget-catalog?view=azure-devops)).
- Azure Monitor + Log Analytics + App Insights; alerts on log queries with an **action group** ([log search alerts](https://learn.microsoft.com/en-us/azure/azure-monitor/alerts/alerts-create-log-alert-rule)).
- **Sampling:** use `sum(ItemCount)` (not `count()`) and `percentilew` on sampled telemetry ([sampling](https://learn.microsoft.com/en-us/azure/azure-monitor/app/sampling-classic-api)). Distributed tracing: OpenTelemetry (Azure Monitor distro) → Application Map and end-to-end transaction view ([Application Map](https://learn.microsoft.com/en-us/azure/azure-monitor/app/app-map)).
- AI agents for ops: **Azure SRE Agent** (investigates and resolves incidents; run modes *Review* vs *Autonomous*) and **Azure Copilot Observability Agent** ([SRE Agent](https://learn.microsoft.com/en-us/azure/sre-agent/overview)); Copilot cloud agent **session logs** show what the agent did ([agent sessions](https://docs.github.com/en/copilot/how-tos/use-copilot-agents/cloud-agent/track-copilot-sessions)).
- KQL staples: `where`, `summarize … by bin()`, `countif`, `sumif`, `extend`, `project`, `top`, `render`, `make-series`, `join`.

### 1.3 Exam logistics and time management (test centre)

```mermaid
flowchart TD
    W["7:00 AM<br/>wake, light breakfast"]:::calm --> R["9:00–11:00<br/>skim cheatsheet.md only<br/>(no new topics)"]:::study
    R --> L["11:30 AM<br/>early lunch (you eat gluten-free:<br/>nothing new or heavy)"]:::calm
    L --> B["12:00 PM<br/>bag: original photo ID,<br/>booking confirmation, water outside"]:::bag
    B --> T["Leave with buffer<br/>(traffic, parking)"]:::go
    T --> A["12:30 PM target arrival<br/>Pearson guidance: 30 min before = 1:00 PM"]:::go
    A --> C["Check-in: appointment, rules,<br/>ID + signature pad, photo,<br/>maybe palm scan, locker, pat-down"]:::check
    C --> X["1:30 PM IST<br/>EXAM STARTS<br/>(100 min, seat time about 120)"]:::exam
    X --> Z["about 3:15–3:30 PM<br/>raise hand, leave, collect items"]:::calm
    classDef calm fill:#00b894,stroke:#006b56,color:#fff,stroke-width:2px
    classDef study fill:#0984e3,stroke:#064f8a,color:#fff,stroke-width:2px
    classDef bag fill:#fdcb6e,stroke:#a07800,color:#222,stroke-width:2px
    classDef go fill:#e17055,stroke:#8a3a26,color:#fff,stroke-width:2px
    classDef check fill:#6c5ce7,stroke:#2d1f8f,color:#fff,stroke-width:2px
    classDef exam fill:#d63031,stroke:#7a1010,color:#fff,stroke-width:3px
```

The clock times above are **a suggested schedule** built from the rules below; the official numbers are in the table.

| Topic | What the official pages say | Source |
|---|---|---|
| **ID** | **One** original (no photocopy), valid (unexpired) **government-issued ID with name, photo and signature**; the first and last name must match your booking **exactly** | [Microsoft exam security policy](https://learn.microsoft.com/en-us/credentials/support/exam-and-assessment-lab-security-policies), [Pearson VUE Global ID Policy 2](https://www.pearsonvue.com/content/dam/VUE/vue/global/documents/global-id-policy/Pearson-VUE-ID-Policies-2-English.pdf) |
| **ID in India** | In India you must be a legitimate resident and show original valid government ID; **Aadhaar** is accepted for most exams only as a **physical UIDAI PVC card** (laminated paper or photocopy is rejected). A **passport or plastic driving licence** is the safest | [security policy](https://learn.microsoft.com/en-us/credentials/support/exam-and-assessment-lab-security-policies), [Pearson Aadhaar ID policy](https://www.pearsonvue.com/content/dam/VUE/vue/global/documents/global-id-policy/Aadhaar-ID-Policy-English.pdf) |
| **Name on booking** | Must match the ID exactly; ID exceptions must be pre-approved by Pearson VUE at least 3 business days before the exam (so on Sunday it is too late: bring the right ID) | [security policy](https://learn.microsoft.com/en-us/credentials/support/exam-and-assessment-lab-security-policies) |
| **Arrival** | Your **confirmation email says how early to arrive**. Pearson's usual guidance is 30 minutes before the appointment, and arriving 15+ minutes late can mean refusal and a lost fee (written for other Pearson programs, so the confirmation email wins) | [Pearson check-in process](https://www.pearsonvue.com/content/dam/VUE/vue/en/documents/pearson-professional-center-exam-check-in-process.pdf), [Pearson general guidelines](https://www.pearsonvue.com/content/dam/VUE/vue/en/documents/publications/General-Examination-Guidelines-(updated-on-15th-Apr).pdf) |
| **Check-in steps** | Confirm appointment → accept testing rules → ID check → **digital signature** compared to ID → maybe **palm-vein scan** → **photo** → belongings in a locker → screening (empty pockets, show sleeves, glasses inspected, maybe handheld scanner) → **erasable note board** → escorted to workstation | [Pearson check-in process](https://www.pearsonvue.com/content/dam/VUE/vue/en/documents/pearson-professional-center-exam-check-in-process.pdf) |
| **What you can bring in** | Nothing electronic: **phone, watch, wallet, smart devices and other personal items go in the locker**; zero tolerance for devices (you can be asked to leave and lose the fee). Notes, books and AI tools are banned | [Pearson check-in process](https://www.pearsonvue.com/content/dam/VUE/vue/en/documents/pearson-professional-center-exam-check-in-process.pdf), [security policy](https://learn.microsoft.com/en-us/credentials/support/exam-and-assessment-lab-security-policies) |
| **Duration** | Expert role-based exams: **100 min** (no labs) or **120 min** (may contain labs); seat time 120 / 140 min. Most exams have 40–60 questions. Your launch screen states your exact time | [exam duration](https://learn.microsoft.com/en-us/credentials/support/exam-duration-exam-experience) |
| **Breaks** | Unscheduled breaks allowed without asking; **5 minutes are built into the exam time**, but **the clock keeps running**; after a break you **can't go back to questions you saw earlier**; not allowed mid-lab or inside a problem-solution set. In a test centre you raise your hand, and re-entry needs your ID or palm scan | [exam duration](https://learn.microsoft.com/en-us/credentials/support/exam-duration-exam-experience), [Pearson check-in process](https://www.pearsonvue.com/content/dam/VUE/vue/en/documents/pearson-professional-center-exam-check-in-process.pdf) |
| **Microsoft Learn in the exam** | Role-based (associate/expert) exams give a **Microsoft Learn button** in the left pane: all of `learn.microsoft.com` except Q&A, practice assessments and your profile; **no extra time**, the timer keeps running; `Ctrl+F` works inside Learn; not on Fundamentals or GitHub-branded exams | [exam duration](https://learn.microsoft.com/en-us/credentials/support/exam-duration-exam-experience) |
| **Scoring** | 700/1,000; **no penalty for guessing**; some questions are unscored; multi-part questions give partial credit | [scoring](https://learn.microsoft.com/en-us/credentials/certifications/exam-scoring-reports) |
| **Beta results** | No immediate score; see section 0 | [beta exams](https://learn.microsoft.com/en-us/credentials/certifications/beta-exams) |
| **Sandbox** | Try the real exam interface and question types before the day (the secure browser is not enabled in it) | [exam duration and experience](https://learn.microsoft.com/en-us/credentials/support/exam-duration-exam-experience), [study guide](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/az-401) |
| **Reschedule / cancel** | At least **24 hours** before the appointment, through your Learn profile → Credentials → Certifications; later = **fee forfeited** (so a change for Sunday 1:30 PM had to be made by Saturday 1:30 PM IST) | [reschedule and cancellation](https://learn.microsoft.com/en-us/credentials/support/reschedule-and-cancellation-policy) |
| **Accommodations** | Must be requested **before you schedule**; processing can take up to 20 days (so none can be added now) | [request accommodations](https://learn.microsoft.com/en-us/credentials/certifications/request-accommodations) |
| **Online check-in (contrast only)** | OnVUE: check in 30 min early, phone photos of you and your ID, 360° room scan, clear desk. At a test centre the centre does this for you | [OnVUE requirements](https://www.pearsonvue.com/us/en/microsoft/onvue.html), [online exams](https://learn.microsoft.com/en-us/credentials/certifications/online-exams) |

**Time management (use the 100-minute case; adapt if your screen says 120):**

| Phase | Budget | Rule |
|---|---|---|
| Read the instruction screens | 2–3 min | They are part of seat time, not the clock |
| Pass 1 | about 75 min | ~**1.5–2 min per question**; **mark for review and move on after about 3 min** |
| Case study | read the **questions first**, then the tabs | Finish and review a case study **before** a break or you lose it |
| Pass 2 (review) | about 20 min | Marked questions first, then the longest ones |
| Last 3 min | — | **Never leave an answer blank** (no guessing penalty) |

### 1.4 Question-type tactics

```mermaid
flowchart LR
    Q["Read the<br/>QUESTION line first"]:::q --> K["Underline constraints:<br/>no secrets, least privilege,<br/>cost, private network,<br/>existing tool"]:::k
    K --> M["Map to a<br/>study-guide bullet"]:::m
    M --> E["Eliminate: classic release,<br/>client secret, PAT, global<br/>admin, 'manual' when a<br/>built-in exists"]:::e
    E --> D{"Two left?"}:::d
    D -- "yes" --> S["Pick the one that is<br/>more specific, more secure,<br/>more managed"]:::s
    D -- "no" --> A["Answer"]:::a
    S --> A
    classDef q fill:#0984e3,stroke:#064f8a,color:#fff,stroke-width:2px
    classDef k fill:#6c5ce7,stroke:#2d1f8f,color:#fff,stroke-width:2px
    classDef m fill:#00b894,stroke:#006b56,color:#fff,stroke-width:2px
    classDef e fill:#d63031,stroke:#7a1010,color:#fff,stroke-width:2px
    classDef d fill:#fdcb6e,stroke:#a07800,color:#222,stroke-width:2px
    classDef s fill:#e17055,stroke:#8a3a26,color:#fff,stroke-width:2px
    classDef a fill:#2d3436,stroke:#FDCB6E,color:#fff,stroke-width:3px
```

- **Single answer / multiple choice:** the distractor is usually the *older* way (secret instead of WIF, classic release instead of YAML, PAT instead of Entra) or the *wrong platform's* term (Azure DevOps vs GitHub).
- **Case studies:** read the *questions* first, note the constraint words (plan, region, compliance, "must not store secrets"), then scan the tabs only for those words.
- **Drag and drop / build list / hot area:** order matters. Typical sequences: WIF = *create connection → copy issuer + subject → create federated credential → assign role*; agentic workflow = *write `.md` → `gh aw compile` → commit `.lock.yml`*.
- **Problem-solution sets:** the same scenario is repeated with different solutions and you can't go back, so decide each one on its own merits.
- **Use Microsoft Learn sparingly:** it costs exam time; look up *syntax* (a YAML key, a KQL function), never a concept you should know.

### 1.5 Trap decision tree (the five coin-flips of this exam)

```mermaid
flowchart TD
    S["Exam trap?"]:::root --> T1{"Azure auth from a pipeline<br/>or workflow?"}:::dec
    T1 -- "yes" --> W["WIF / OIDC with managed identity<br/>or app. NO client secret, NO PAT"]:::good
    W --> W2{"GitHub job uses<br/>an environment?"}:::dec
    W2 -- "yes" --> W3["subject ...:environment:NAME"]:::good
    W2 -- "no" --> W4["subject ...:ref:refs/heads/BRANCH"]:::good
    S --> T2{"Approval before deploying<br/>to prod?"}:::dec
    T2 -- "applies to every pipeline<br/>that targets the env" --> E["Environment approvals and checks<br/>(YAML environment)"]:::good
    T2 -- "one step in one pipeline,<br/>agentless job" --> MV["ManualValidation@1 task"]:::warn
    S --> T3{"Protect a branch?"}:::dec
    T3 -- "GitHub, layered, tags,<br/>Evaluate mode" --> RS["Rulesets: aggregate,<br/>strictest wins, only Active enforce"]:::good
    T3 -- "classic single rule set" --> BP["Branch protection rule"]:::warn
    T3 -- "Azure Repos" --> AP["Branch POLICY on the TARGET branch"]:::good
    S --> T4{"Sampled App Insights data?"}:::dec
    T4 -- "yes" --> K["sum(ItemCount), percentilew<br/>NOT count()"]:::good
    S --> T5{"Agent infra with VNet access,<br/>low maintenance?"}:::dec
    T5 -- "Azure Pipelines" --> MDP["Managed DevOps Pools"]:::good
    classDef root fill:#2d3436,stroke:#FDCB6E,color:#fff,stroke-width:3px
    classDef dec fill:#fdcb6e,stroke:#a07800,color:#222,stroke-width:2px
    classDef good fill:#00b894,stroke:#006b56,color:#fff,stroke-width:2px
    classDef warn fill:#e17055,stroke:#8a3a26,color:#fff,stroke-width:2px
```

### 1.6 What changed lately (checked 12 Dec 2026)

> **"What changed lately" box.** Nothing below changes a fact you were taught on Days 1–18; these are *additions* and *dates* worth knowing. All are from official changelogs.

| Date | Change | Exam relevance | Source |
|---|---|---|---|
| 2 Dec 2026 | GitHub Actions **blocks `pull_request_target` by default** in affected public repos unless an **Actions event policy** allows it (private/internal repos not affected) | Security: never run untrusted fork code with secrets | [changelog](https://github.blog/changelog/2026-12-02-github-actions-will-block-pull-request-target-by-default-in-affected-public-repo/) |
| 3 Dec 2026 | **Azure DevOps connector** for Copilot (a GitHub-verified MCP server, **public preview**): work items, boards, repos, pipelines | MCP + Boards integration | [changelog](https://github.blog/changelog/2026-12-03-connect-azure-devops-trello-cypress-and-more-to-copilot/) |
| 3 Dec 2026 | **Copilot server-to-server authentication GA** (short-lived GitHub App installation tokens, billed to the org) | Auth: GitHub Apps over user credentials | [changelog](https://github.blog/changelog/2026-12-03-github-copilot-server-to-server-authentication-is-now-generally-available/) |
| 3 Dec 2026 | Copilot code review: **dependency vulnerability and license scans** (public preview) | Scanning in PRs | [changelog](https://github.blog/changelog/2026-12-03-copilot-code-review-dependency-scans/) |
| 4 Dec 2026 | **Code coverage view** in GitHub Code Quality (public preview; target is display-only, doesn't block merges; Cobertura XML) | Code coverage | [changelog](https://github.blog/changelog/2026-12-04-repository-code-coverage-view-is-now-in-public-preview/) |
| 4 Dec 2026 | New GitHub Apps / OAuth apps **must use expiring user tokens from 5 Jan 2027** (8-hour tokens + refresh token) | Auth hygiene | [changelog](https://github.blog/changelog/2026-12-04-require-expiring-user-tokens-for-new-github-apps-and-oauth-apps-ga-ga/) |
| 8 Dec 2026 | **Secret scanning for Actions workflow logs GA** (alerts only; doesn't remove the secret, so **rotate**) | Preventing leakage | [changelog](https://github.blog/changelog/2026-12-08-secret-scanning-alerts-for-github-actions-workflow-logs/) |
| 11 Dec 2026 | Azure DevOps: **global PATs stop working 27 Jan 2027**; admins can block PAT creation by policy; use Entra / WIF | PAT vs WIF | [devblog](https://devblogs.microsoft.com/devops/reduce-pat-usage-in-azure-devops-2026-refresh/) |
| 23 Nov 2026 | **Agentic Autofix** for GHAzDO (public preview), uses the Copilot coding agent, honours `.github/copilot-instructions.md` and skills | GHAzDO + agents | [devblog](https://devblogs.microsoft.com/devops/agentic-autofix-for-advanced-security-for-azure-devops-public-preview/) |
| 20 Nov 2026 | **Copilot Code Review for Azure Repos GA** (enable per org; automatic review via a **branch policy**; Copilot doesn't approve or block merges) | Source control + Copilot | [devblog](https://devblogs.microsoft.com/devops/copilot-code-reviews-for-azure-repos-is-generally-available/) |
| Sprint 281 | Azure Pipelines: **out-of-order stage execution**, **abandon** and **force-cancel** a run (new permissions) | Hotfix path | [sprint 281](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/sprint-281-update) |
| 5 Dec 2026 | `gh aw` v1.4.8 released (frontmatter errors now fail compilation; `tools.github.repos` renamed `allowed-repos`; `gh aw fix` migrates) | Agentic workflows syntax | [gh-aw release](https://github.com/github/gh-aw/releases/tag/v1.4.8) |

Things that did **not** change (still true): YAML pipelines only, no classic release; WIF/OIDC is the secretless answer; the Copilot cloud agent and MCP rules in the cheat sheet; the vstoken issuer for ADO WIF retires 1 Jul 2027 ([connect to Azure](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/connect-to-azure?view=azure-devops)).

---

## 2. Labs: final smoke drills (30–45 min, ₹0, read-only)

**Rules for today's labs**
- **Nothing here creates an Azure resource.** Lab 0 creates a local folder only; Lab A's *optional* step queues one run of a pipeline that already exists; Labs B, C and D only **read**.
- **Never delete anything that Days 1–18 created.** Every cleanup step below removes only what *this* lab created (a local folder, an environment variable, one local query file).
- If anything fails and you're tired, **skip the labs**: they're a warm-up, not required for the exam.

| Lab | Where | Time | Skill (study guide) |
|---|---|---|---|
| 0 | Local | 5 min | Toolchain and sign-in sanity check |
| A | Azure DevOps | 12 min | *Implement and manage Azure DevOps service connections*, *secretless authentication*, *checks and approvals by using YAML-based environments*, *branch policies* |
| B | GitHub | 10 min | *Secretless authentication in GitHub Actions*, *branch protection rules*, *GitHub Actions permissions*, *environments* |
| C | Free demo Log Analytics workspace | 5 min | *Interrogate logs by using … basic KQL queries* |
| D (optional) | Azure subscription, list only | 3 min | Cost hygiene: leftover `az401` groups (**list only**) |

### Lab 0: Toolchain and sign-in check (5 min)

#### Lab 0 prerequisites

**Accounts and plans:** your Azure subscription (personal MCT benefit, ₹8,000 monthly limit), your Entra-backed Azure DevOps organization with project `az401-lab` (Day 1), GitHub user `vijayraavi` with Copilot Pro (no GitHub Enterprise needed).
**Tools and minimum versions:**

| Tool | Minimum | Check |
|---|---|---|
| PowerShell 7 (`pwsh`) | 7.4 | `$PSVersionTable.PSVersion` |
| Ubuntu bash | any | `bash --version` |
| Azure CLI | 2.92.0 | `az version` |
| Azure DevOps extension | 1.0.x | `az extension list` |
| GitHub CLI | 2.60 | `gh --version` |
| Git | 2.40 | `git --version` |
| jq (bash only) | 1.6 | `jq --version` |

**Required roles and permissions:** none beyond membership of your Azure DevOps project and read access on your GitHub repo `az401-lab-app` (Day 1).
**Sign-in and defaults:** `az login` (the same Entra identity that is a member of the Azure DevOps org) and `gh auth login`.
**Environment variables:** `WORK` (local scratch folder), `ORG` (your Azure DevOps organization name), `PROJ`.
**Earlier days this depends on:** Day 1 (org, project, repo `az401-lab`, GitHub repo `az401-lab-app`).

**Verify prerequisites**

**PowerShell 7**
```powershell
# Show PowerShell, CLI and Git versions in one go (compare with the table above).
$PSVersionTable.PSVersion.ToString(); az --version | Select-Object -First 1; gh --version | Select-Object -First 1; git --version
# Check which account each CLI is signed in as (expect your Entra user and 'vijayraavi').
az account show --query "{user:user.name, sub:name}" -o table; gh auth status
```

**Ubuntu (bash)**
```bash
# Show bash, CLI, Git and jq versions in one go (compare with the table above).
bash --version | head -1; az --version | head -1; gh --version | head -1; git --version; jq --version
# Check which account each CLI is signed in as (expect your Entra user and 'vijayraavi').
az account show --query "{user:user.name, sub:name}" -o table; gh auth status
```

**Expected result:** versions at or above the table, `az account show` lists your subscription, `gh auth status` says *Logged in to github.com account vijayraavi*.

#### Step 0.1: Set variables and make the scratch folder

**Goal:** one place for today's files and the three variables every lab uses.
**Why:** *Exam skill: design repeatable automation.* Parameterised scripts are how you avoid hard-coded org names in pipelines.

**PowerShell 7**
```powershell
# Set your organization (replace <org>), the project, and a local scratch folder; -Force makes the folder if it's missing.
$env:ORG = "<org>"; $env:PROJ = "az401-lab"; $env:WORK = "$HOME/az401-day19"; New-Item -ItemType Directory -Force $env:WORK | Out-Null
# Make az devops use your org and project by default so later commands can omit --organization/--project.
az extension add --name azure-devops --upgrade --only-show-errors; az devops configure --defaults organization="https://dev.azure.com/$env:ORG" project="$env:PROJ"
```

**Ubuntu (bash)**
```bash
# Set your organization (replace <org>), the project, and a local scratch folder; -p makes the folder if it's missing.
export ORG="<org>" PROJ="az401-lab" WORK="$HOME/az401-day19"; mkdir -p "$WORK"
# Make az devops use your org and project by default so later commands can omit --organization/--project.
az extension add --name azure-devops --upgrade --only-show-errors; az devops configure --defaults organization="https://dev.azure.com/$ORG" project="$PROJ"
```

**Expected result:** no output (or a short *extension already installed* note). **Common errors:** `az: command not found` → install Azure CLI; `ORG` left as `<org>` → later calls return 404 or `TF400813`.

**Optional (both shells, works in both):** your local `gh aw` may be older than the latest release (today's is v1.4.8); upgrading only changes your local tool.
```bash
# Upgrade the gh-aw extension (local tool only); skip it if everything works.
gh extension upgrade aw
```

#### Verify Lab 0

`az devops project show --project $PROJ --query name -o tsv` (bash) or `az devops project show --project $env:PROJ --query name -o tsv` (PowerShell) prints `az401-lab`.

#### Cleanup Lab 0 (run last, after Labs A–D)

**PowerShell 7**
```powershell
# Remove ONLY the local scratch folder created in Step 0.1 (nothing in Azure, Azure DevOps or GitHub).
Remove-Item -Recurse -Force $env:WORK
# Clear the variables from this shell session.
Remove-Item Env:ORG, Env:PROJ, Env:WORK -ErrorAction SilentlyContinue
```

**Ubuntu (bash)**
```bash
# Remove ONLY the local scratch folder created in Step 0.1 (nothing in Azure, Azure DevOps or GitHub).
rm -rf "$WORK"
# Clear the variables from this shell session.
unset ORG PROJ WORK
```

**Low-cost notes:** ₹0. No cloud resources.

---

### Lab A: Azure DevOps smoke drill: pipeline, WIF service connection, environment checks, branch policies (12 min, ₹0)

#### Lab A prerequisites

**Accounts and plans:** Azure DevOps org with project `az401-lab`; free Microsoft-hosted parallel job (Day 6) if you run the optional re-run.
**Tools and minimum versions:** Azure CLI 2.92.0 + `azure-devops` extension; PowerShell 7.4 (`Invoke-RestMethod`) or bash with curl 8+ and jq 1.6+.
**Required roles and permissions:** *Reader*-level project membership is enough for A1–A5 (they only read); **Queue builds** on the pipeline for the optional re-run ([pipeline permissions](https://learn.microsoft.com/en-us/azure/devops/pipelines/policies/permissions?view=azure-devops)).
**Sign-in and defaults:** `az login`; `az devops configure --defaults …` from Step 0.1.
**Environment variables:** `ORG`, `PROJ`, `WORK` from Lab 0; `PIPE` (a pipeline name, chosen in A1), `SC_ID`, `ENV_ID`, `REPO_ID` (set by the steps).
**Earlier days this depends on:** Day 6 (a YAML pipeline), Day 12/18 (a WIF service connection), Day 4/5 (an environment with checks) and Day 14 (branch policies). **If you don't have one of these any more, skip that step**; the lab never creates them.

**Verify prerequisites**

**PowerShell 7**
```powershell
# Confirm the variables are set and that az devops can reach the project (expects the project name).
"ORG=$env:ORG PROJ=$env:PROJ"; az devops project show --query name -o tsv
```

**Ubuntu (bash)**
```bash
# Confirm the variables are set and that az devops can reach the project (expects the project name).
echo "ORG=$ORG PROJ=$PROJ"; az devops project show --query name -o tsv
```

#### Step A1: List your pipelines and pick one

**Goal:** see which YAML pipelines exist and choose the one you want to inspect.
**Why:** *Develop pipelines in YAML*: the exam is YAML-only; this proves your pipelines are YAML-backed definitions in a repo.
**Portal path:** Azure DevOps → Pipelines → Pipelines.

**PowerShell 7**
```powershell
# List pipelines (id, name, folder); -o table prints a readable table.
az pipelines list --query "[].{id:id, name:name, folder:path}" -o table
# Pick one pipeline name from the list above (replace the text) and keep it for A2.
$env:PIPE = "<pipeline name>"
```

**Ubuntu (bash)**
```bash
# List pipelines (id, name, folder); -o table prints a readable table.
az pipelines list --query "[].{id:id, name:name, folder:path}" -o table
# Pick one pipeline name from the list above (replace the text) and keep it for A2.
export PIPE="<pipeline name>"
```

**Expected result:** a table with your earlier pipelines. **Common errors:** an empty table means a different project (`az devops configure --list`); `TF400813` means the CLI user isn't a member of the org.

#### Step A2: Inspect recent runs (and optionally re-run once)

**Goal:** read the last runs and, if you want, queue one fresh run on `main`.
**Why:** *Monitor pipeline health, including failure rate, duration, and flaky tests*: result, branch and finish time are the raw data behind those metrics.
**Portal path:** Pipelines → *your pipeline* → Runs.

**PowerShell 7**
```powershell
# Show the last 5 runs across the project with result and branch (read-only).
az pipelines runs list --top 5 --query "[].{id:id, pipeline:definition.name, result:result, branch:sourceBranch, finished:finishTime}" -o table
# OPTIONAL: queue ONE run of the chosen pipeline on main; this creates one run record (no Azure resources) that ages out under normal retention.
az pipelines run --name $env:PIPE --branch main --query "{id:id, status:status}" -o table
```

**Ubuntu (bash)**
```bash
# Show the last 5 runs across the project with result and branch (read-only).
az pipelines runs list --top 5 --query "[].{id:id, pipeline:definition.name, result:result, branch:sourceBranch, finished:finishTime}" -o table
# OPTIONAL: queue ONE run of the chosen pipeline on main; this creates one run record (no Azure resources) that ages out under normal retention.
az pipelines run --name "$PIPE" --branch main --query "{id:id, status:status}" -o table
```

**Expected result:** a table of runs; the optional command prints a new run id with status `notStarted` or `inProgress`. **Common errors:** *pipeline not found* → the name must match exactly (case-sensitive); *no hosted parallelism* → the free grant isn't available in this org, so skip the re-run (it isn't needed for the exam).

#### Step A3: Inspect the service connections (secretless or not?)

**Goal:** see whether each Azure connection uses **WorkloadIdentityFederation** or a secret (`ServicePrincipal`), then read the generated issuer and subject of one WIF connection.
**Why:** *Implement and manage secretless authentication in Azure Pipelines* and *Implement and manage Azure DevOps service connections*: the answer to almost every auth question is the WIF scheme; the **issuer + subject** are generated by Azure DevOps and **copied** into the federated credential ([connect to Azure](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/connect-to-azure?view=azure-devops)).
**Portal path:** Project settings → Pipelines → Service connections.

**PowerShell 7**
```powershell
# List Azure Resource Manager connections and their auth scheme (expect WorkloadIdentityFederation; ServicePrincipal = a secret to rotate).
az devops service-endpoint list --query "[?type=='azurerm'].{name:name, scheme:authorization.scheme, ready:isReady}" -o table
# Save the id of the first WIF connection (empty output = you have none; skip the next command).
$env:SC_ID = az devops service-endpoint list --query "[?authorization.scheme=='WorkloadIdentityFederation'] | [0].id" -o tsv
# Show its issuer and subject (read-only); the issuer type should be EntraID.
az devops service-endpoint show --id $env:SC_ID --query "{name:name, issuerType:authorization.parameters.workloadIdentityFederationIssuerType, issuer:authorization.parameters.workloadIdentityFederationIssuer, subject:authorization.parameters.workloadIdentityFederationSubject}" -o json
```

**Ubuntu (bash)**
```bash
# List Azure Resource Manager connections and their auth scheme (expect WorkloadIdentityFederation; ServicePrincipal = a secret to rotate).
az devops service-endpoint list --query "[?type=='azurerm'].{name:name, scheme:authorization.scheme, ready:isReady}" -o table
# Save the id of the first WIF connection (empty output = you have none; skip the next command).
export SC_ID=$(az devops service-endpoint list --query "[?authorization.scheme=='WorkloadIdentityFederation'] | [0].id" -o tsv)
# Show its issuer and subject (read-only); the issuer type should be EntraID.
az devops service-endpoint show --id "$SC_ID" --query "{name:name, issuerType:authorization.parameters.workloadIdentityFederationIssuerType, issuer:authorization.parameters.workloadIdentityFederationIssuer, subject:authorization.parameters.workloadIdentityFederationSubject}" -o json
```

**Expected result:** `scheme` = `WorkloadIdentityFederation`; issuer `https://login.microsoftonline.com/<tenant>/v2.0`; a generated subject. **Exam point:** the old `sc://org/project/name` subject belongs to the deprecated `vstoken.dev.azure.com` issuer (retires 1 Jul 2027). **Common errors:** `--id` is empty → you have no WIF connection (earlier labs were cleaned up); that's fine, read the table.

#### Step A4: Inspect environments and their checks (REST, read-only)

**Goal:** list the environments and print the checks attached to one.
**Why:** *Design and implement checks and approvals by using YAML-based environments*: checks live on the **environment** (so every pipeline that targets it is gated); `ManualValidation@1` would live in one pipeline.
**Portal path:** Pipelines → Environments → *env* → Approvals and checks.

**PowerShell 7**
```powershell
# Get an Entra access token for Azure DevOps (resource id 499b84ac-... is the Azure DevOps app) and use it as a Bearer header.
$h = @{ Authorization = "Bearer $(az account get-access-token --resource 499b84ac-1321-427f-aa17-267ca6975798 --query accessToken -o tsv)" }
# List environments (read-only GET).
(Invoke-RestMethod -Uri "https://dev.azure.com/$env:ORG/$env:PROJ/_apis/distributedtask/environments?api-version=7.1" -Headers $h).value | Select-Object id, name
# Pick an environment id from the list above (replace the number) and print its checks (type name + settings).
$env:ENV_ID = "<environment id>"; (Invoke-RestMethod -Uri "https://dev.azure.com/$env:ORG/$env:PROJ/_apis/pipelines/checks/configurations?resourceType=environment&resourceId=$env:ENV_ID&api-version=7.1-preview.1" -Headers $h).value | ForEach-Object { "$($_.type.name): $($_.settings | ConvertTo-Json -Depth 3 -Compress)" }
```

**Ubuntu (bash)**
```bash
# Get an Entra access token for Azure DevOps (resource id 499b84ac-... is the Azure DevOps app) for the Bearer header.
ADO_TOK=$(az account get-access-token --resource 499b84ac-1321-427f-aa17-267ca6975798 --query accessToken -o tsv)
# List environments (read-only GET); -s silences progress, jq prints id and name.
curl -s -H "Authorization: Bearer $ADO_TOK" "https://dev.azure.com/$ORG/$PROJ/_apis/distributedtask/environments?api-version=7.1" | jq -r '.value[] | "\(.id)  \(.name)"'
# Pick an environment id from the list above (replace the number) and print its checks (type name + settings).
export ENV_ID="<environment id>"; curl -s -H "Authorization: Bearer $ADO_TOK" "https://dev.azure.com/$ORG/$PROJ/_apis/pipelines/checks/configurations?resourceType=environment&resourceId=$ENV_ID&api-version=7.1-preview.1" | jq -r '.value[] | "\(.type.name): \(.settings | tostring)"'
```

**Expected result:** environment names and, for the chosen one, lines such as `Approval: {...}` (type names like *Approval*, *Branch Control*, *Business Hours*, *ExtendsCheck* for Required template). An empty list means the environment has no checks (a deployment to it would be **ungated**). **Common errors:** `401` → token expired, re-run the first command; `203`/HTML sign-in page → wrong org name.

#### Step A5: List the branch policies on `main`

**Goal:** print the policies Azure Repos enforces on the target branch.
**Why:** *Design and implement pull request workflows by using branch policies*: policies belong to the **target branch**, and any required one makes it PR-only.
**Portal path:** Project settings → Repos → Repositories → `az401-lab` → Policies → Branch policies → `main`.

**PowerShell 7**
```powershell
# Get the repo id (read-only) because policy list needs it.
$env:REPO_ID = az repos show --repository az401-lab --query id -o tsv
# List policies on main: type, whether it is on, and whether it blocks the merge.
az repos policy list --repository-id $env:REPO_ID --branch main --query "[].{type:type.displayName, enabled:isEnabled, blocking:isBlocking}" -o table
```

**Ubuntu (bash)**
```bash
# Get the repo id (read-only) because policy list needs it.
export REPO_ID=$(az repos show --repository az401-lab --query id -o tsv)
# List policies on main: type, whether it is on, and whether it blocks the merge.
az repos policy list --repository-id "$REPO_ID" --branch main --query "[].{type:type.displayName, enabled:isEnabled, blocking:isBlocking}" -o table
```

**Expected result:** rows such as *Minimum number of reviewers*, *Work item linking*, *Build* with `blocking` true/false; an empty table means `main` accepts direct pushes. **Common errors:** `repository not found` → the repo isn't called `az401-lab` in this project.

#### Verify Lab A

- You can say from the output: (1) which connections are secretless, (2) which environment checks gate prod, (3) what blocks a merge to `main`.
- Self-check: *Which one gates every pipeline that targets an environment, an environment check or `ManualValidation@1`?* → the **environment check**.

#### Cleanup Lab A

Nothing was created except (optionally) one pipeline run record and local shell variables.

**PowerShell 7**
```powershell
# Clear the Lab A variables from this shell session (no cloud resources were created).
Remove-Item Env:PIPE, Env:SC_ID, Env:ENV_ID, Env:REPO_ID -ErrorAction SilentlyContinue
```

**Ubuntu (bash)**
```bash
# Clear the Lab A variables from this shell session (no cloud resources were created).
unset PIPE SC_ID ENV_ID REPO_ID ADO_TOK
```

**Low-cost notes:** ₹0. The optional run uses the free Microsoft-hosted parallel job; it creates no Azure resources. Don't delete the run, because deleting history is not needed and retention removes it later.

---

### Lab B: GitHub smoke drill: OIDC subject, rulesets, environments, workflow permissions (10 min, ₹0)

#### Lab B prerequisites

**Accounts and plans:** GitHub account `vijayraavi`; repo `vijayraavi/az401-lab-app` (Day 1; public, free plan is enough for everything read here).
**Tools and minimum versions:** GitHub CLI 2.60+ (`gh api`), jq 1.6+ for bash, PowerShell 7.4.
**Required roles and permissions:** **admin** on the repo for rulesets, environments and the OIDC customization endpoint (you're the owner) ([REST: OIDC](https://docs.github.com/en/rest/actions/oidc)).
**Sign-in and defaults:** `gh auth login` (scopes `repo`; the default scopes are enough).
**Environment variables:** none (the repo `vijayraavi/az401-lab-app` is written into each command so the same line works in both shells).
**Earlier days this depends on:** Day 1/18 (repo exists). If a ruleset or environment doesn't exist any more, the command just returns an empty list.

**Verify prerequisites**

**Works in both (PowerShell 7 and bash)**
```bash
# Confirm gh can read the repo (prints the default branch, expect: main).
gh api "repos/vijayraavi/az401-lab-app" --jq .default_branch
```

#### Step B1: Read the OIDC subject-claim customization

**Goal:** see how GitHub builds the `sub` claim for this repo.
**Why:** *Implement and manage secretless authentication in GitHub Actions*: the Azure federated credential must match this `sub` exactly, or you get `AADSTS700213` ([GitHub OIDC](https://docs.github.com/en/actions/reference/security/oidc)).
**Portal path:** Repo → Settings → Actions → General (OIDC subject customization is API-driven).

**Works in both (PowerShell 7 and bash)**
```bash
# Print the repo's OIDC sub-claim settings (read-only GET); expect use_default/sub_claim_prefix, and repo:OWNER@ID/REPO@ID for new repos.
gh api "repos/vijayraavi/az401-lab-app/actions/oidc/customization/sub"
```

**Expected result:** JSON such as `{"use_default":true,"use_immutable_subject":true,"sub_claim_prefix":"repo:vijayraavi@11045643/az401-lab-app@…"}`. Reading it: with environment → `<prefix>:environment:<name>`; without → `<prefix>:ref:refs/heads/<branch>`. **Common errors:** `404` → you lack admin on the repo.

#### Step B2: List rulesets and the effective rules on `main`

**Goal:** see which rulesets exist and which rules **actually apply** to `main`.
**Why:** *Implement branch merging restrictions by using … branch protection rules* and *for GitHub Copilot*: rulesets aggregate, the strictest wins, and only **Active** ones enforce.
**Portal path:** Repo → Settings → Rules → Rulesets.

**Works in both (PowerShell 7 and bash)**
```bash
# List rulesets with id, name and enforcement (active/evaluate/disabled).
gh api "repos/vijayraavi/az401-lab-app/rulesets" --jq '.[] | "\(.id)  \(.name)  \(.enforcement)"'
# Show the effective rules GitHub applies to main (type + the ruleset each comes from).
gh api "repos/vijayraavi/az401-lab-app/rules/branches/main" --jq '.[] | "\(.type)  from \(.ruleset_source)"'
```

**Expected result:** e.g. `main-traceability  active` and the rule types `deletion`, `non_fast_forward`, `pull_request`, `required_status_checks`. **Common errors:** an empty second list = nothing enforced on `main`; `--jq` quoting in PowerShell: keep the single quotes around the filter.

#### Step B3: Inspect environments and their protection rules

**Goal:** list environments and their rules (required reviewers, wait timer, branch policy).
**Why:** *Secretless authentication*: an environment changes the OIDC subject and can require reviewers before a job gets its token.
**Portal path:** Repo → Settings → Environments.

**Works in both (PowerShell 7 and bash)**
```bash
# List environments with the types of protection rules on each (empty rules = unprotected).
gh api "repos/vijayraavi/az401-lab-app/environments" --jq '.environments[] | {name: .name, rules: [.protection_rules[]?.type]}'
```

**Expected result:** one JSON object per environment (for example `copilot` with `rules: []`). **Common errors:** none; an empty list is valid.

#### Step B4: Check the default workflow permissions and secret protection

**Goal:** confirm `GITHUB_TOKEN` defaults to read-only and whether secret scanning / push protection are on.
**Why:** *Implement and manage GitHub authentication, including GitHub Apps, GITHUB_TOKEN, and personal access tokens* and *Configure … secret scanning*: least privilege starts with the default token permission ([GITHUB_TOKEN](https://docs.github.com/en/actions/security-for-github-actions/security-guides/automatic-token-authentication)).
**Portal path:** Repo → Settings → Actions → General → Workflow permissions; Settings → Advanced Security.

**Works in both (PowerShell 7 and bash)**
```bash
# Default GITHUB_TOKEN permission for workflows (expect "read") and whether workflows may approve PRs (expect false).
gh api "repos/vijayraavi/az401-lab-app/actions/permissions/workflow"
# Secret scanning and push protection status as GitHub reports it for this repo.
gh api "repos/vijayraavi/az401-lab-app" --jq '.security_and_analysis | {secret_scanning: .secret_scanning.status, push_protection: .secret_scanning_push_protection.status}'
```

**Expected result:** `"default_workflow_permissions":"read"`, `"can_approve_pull_request_reviews":false`; the second command prints `enabled`/`disabled` per feature. **Exam point:** a workflow still has to ask for `permissions: id-token: write` explicitly to use OIDC.

#### Verify Lab B

Self-check: *(1) What does the `sub` look like for a job with `environment: prod`? (2) Two rulesets both match `main`: which approval count applies? (3) Default `GITHUB_TOKEN` permission?* → (1) `…:environment:prod` (2) the **higher** one among **Active** rulesets (3) **read**.

#### Cleanup Lab B

Nothing was created and no variables were set, so there is nothing to clean up.

**Low-cost notes:** ₹0, API reads only (counts against your normal API rate limit, which is far above 10 calls).

---

### Lab C: KQL five-minute drill on the free demo workspace (5 min, ₹0)

#### Lab C prerequisites

**Accounts and plans:** none; the demo workspace accepts the public key `DEMO_KEY` ([API access](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/api/access-api)).
**Tools and minimum versions:** PowerShell 7.4 (`Invoke-RestMethod`) or bash with curl 8+ and jq 1.6+.
**Required roles and permissions:** none.
**Sign-in and defaults:** none. Endpoint `https://api.loganalytics.azure.com/v1/workspaces/DEMO_WORKSPACE/query`, header `X-Api-Key: DEMO_KEY`.
**Environment variables:** `WORK` (from Lab 0; re-set it in a new shell).
**Earlier days this depends on:** none (same helper as Days 17/18).

**Verify prerequisites**

**PowerShell 7**
```powershell
# Re-set the scratch folder if this is a new shell, and make the kql sub-folder.
$env:WORK = "$HOME/az401-day19"; New-Item -ItemType Directory -Force "$env:WORK/kql" | Out-Null
# Helper: POST one .kql file to the demo workspace and print column names, then rows separated by " | ".
function Invoke-DemoKql([string]$Path) { $body = @{ query = (Get-Content $Path -Raw) } | ConvertTo-Json; $r = Invoke-RestMethod -Method Post -Uri "https://api.loganalytics.azure.com/v1/workspaces/DEMO_WORKSPACE/query" -Headers @{ "X-Api-Key" = "DEMO_KEY" } -ContentType "application/json" -Body $body; ($r.tables[0].columns.name -join " | "); $r.tables[0].rows | ForEach-Object { $_ -join " | " } }
# Smoke test: one timestamp from AppRequests.
Set-Content "$env:WORK/kql/c0.kql" "AppRequests | take 1 | project TimeGenerated"; Invoke-DemoKql "$env:WORK/kql/c0.kql"
```

**Ubuntu (bash)**
```bash
# Re-set the scratch folder if this is a new shell, and make the kql sub-folder.
export WORK="$HOME/az401-day19"; mkdir -p "$WORK/kql"
# Helper: POST one .kql file to the demo workspace and print column names, then rows separated by " | ".
demo_kql() { jq -Rs '{query: .}' "$1" | curl -s -X POST "https://api.loganalytics.azure.com/v1/workspaces/DEMO_WORKSPACE/query" -H "X-Api-Key: DEMO_KEY" -H "Content-Type: application/json" -d @- | jq -r '.tables[0] | ([.columns[].name] | join(" | ")), (.rows[] | map(tostring) | join(" | "))'; }
# Smoke test: one timestamp from AppRequests.
echo "AppRequests | take 1 | project TimeGenerated" > "$WORK/kql/c0.kql"; demo_kql "$WORK/kql/c0.kql"
```

**Expected result:** `TimeGenerated` and one recent timestamp. A `403` means a typo in the key or workspace id.

#### Step C1: Failure rate per 6 hours with sampling-aware counts

**Goal:** failure percentage using `sum(ItemCount)` and `sumif`.
**Why:** *Interrogate logs by using … basic KQL queries*: sampled telemetry stores **one row for many events**, so `count()` under-counts and `sum(ItemCount)` is right ([sampling](https://learn.microsoft.com/en-us/azure/azure-monitor/app/sampling-classic-api), [summarize](https://learn.microsoft.com/en-us/kusto/query/summarize-operator?view=microsoft-fabric)).

**PowerShell 7**
```powershell
# Write the query file: total vs failed requests per 6-hour bin, then the failure percentage.
Set-Content "$env:WORK/kql/c1.kql" "AppRequests | where TimeGenerated > ago(1d) | summarize Total=sum(ItemCount), Failed=sumif(ItemCount, Success == false) by bin(TimeGenerated, 6h) | extend FailPct=round(100.0 * Failed / Total, 2) | order by TimeGenerated asc"
# Run it with the helper from the prerequisites.
Invoke-DemoKql "$env:WORK/kql/c1.kql"
```

**Ubuntu (bash)**
```bash
# Write the query file: total vs failed requests per 6-hour bin, then the failure percentage.
echo "AppRequests | where TimeGenerated > ago(1d) | summarize Total=sum(ItemCount), Failed=sumif(ItemCount, Success == false) by bin(TimeGenerated, 6h) | extend FailPct=round(100.0 * Failed / Total, 2) | order by TimeGenerated asc" > "$WORK/kql/c1.kql"
# Run it with the helper from the prerequisites.
demo_kql "$WORK/kql/c1.kql"
```

**Expected result:** four rows with `Total`, `Failed`, `FailPct` (demo data shows roughly 30 % failures).

#### Step C2: Weighted p95 duration per role

**Goal:** the 95th percentile duration weighted by `ItemCount`.
**Why:** *Analyze application performance by using telemetry*: `percentilew(value, weight, percentile)` respects sampling; plain `percentile()` doesn't ([percentilew](https://learn.microsoft.com/en-us/kusto/query/percentiles-aggregation-function?view=microsoft-fabric)).

**PowerShell 7**
```powershell
# Write the query: weighted p95 request duration (ms) per app role, top 5 slowest.
Set-Content "$env:WORK/kql/c2.kql" "AppRequests | where TimeGenerated > ago(1d) | summarize p95Ms=percentilew(DurationMs, ItemCount, 95) by AppRoleName | top 5 by p95Ms desc"
# Run it.
Invoke-DemoKql "$env:WORK/kql/c2.kql"
```

**Ubuntu (bash)**
```bash
# Write the query: weighted p95 request duration (ms) per app role, top 5 slowest.
echo "AppRequests | where TimeGenerated > ago(1d) | summarize p95Ms=percentilew(DurationMs, ItemCount, 95) by AppRoleName | top 5 by p95Ms desc" > "$WORK/kql/c2.kql"
# Run it.
demo_kql "$WORK/kql/c2.kql"
```

**Expected result:** five rows (`AppRoleName | p95Ms`). **Common error:** swapping the argument order (`percentilew(DurationMs, 95, ItemCount)`) is a *different, wrong* call: the weight comes **second**.

#### Step C3: Failing dependencies

**Goal:** which downstream targets fail most.
**Why:** *Analyze distributed tracing by using Azure Monitor Application Insights*: `AppDependencies` rows are the outgoing calls that Application Map draws as edges.

**PowerShell 7**
```powershell
# Write the query: failed dependency calls by target and type (sampling-aware), top 5.
Set-Content "$env:WORK/kql/c3.kql" "AppDependencies | where TimeGenerated > ago(1d) and Success == false | summarize Failures=sum(ItemCount) by Target, Type | top 5 by Failures desc"
# Run it.
Invoke-DemoKql "$env:WORK/kql/c3.kql"
```

**Ubuntu (bash)**
```bash
# Write the query: failed dependency calls by target and type (sampling-aware), top 5.
echo "AppDependencies | where TimeGenerated > ago(1d) and Success == false | summarize Failures=sum(ItemCount) by Target, Type | top 5 by Failures desc" > "$WORK/kql/c3.kql"
# Run it.
demo_kql "$WORK/kql/c3.kql"
```

**Expected result:** up to five rows `Target | Type | Failures` (the demo data's top targets are storage endpoints).

#### Verify Lab C

All three return rows. Self-check: *Why `sum(ItemCount)` and not `count()`?* → sampling stores one row for many events.

#### Cleanup Lab C

**PowerShell 7**
```powershell
# Delete ONLY the query files this lab wrote (c0-c3.kql); the helper function disappears when the shell closes.
Remove-Item "$env:WORK/kql/c*.kql" -ErrorAction SilentlyContinue
```

**Ubuntu (bash)**
```bash
# Delete ONLY the query files this lab wrote (c0-c3.kql); the helper function disappears when the shell closes.
rm -f "$WORK"/kql/c?.kql; unset -f demo_kql
```

**Low-cost notes:** ₹0, the demo workspace is free and read-only.

---

### Lab D (optional): leftover resource audit, LIST ONLY (3 min, ₹0)

#### Lab D prerequisites

**Accounts and plans:** your Azure subscription.
**Tools and minimum versions:** Azure CLI 2.92.0.
**Required roles and permissions:** **Reader** on the subscription (reading groups and resources).
**Sign-in and defaults:** `az login`; correct subscription selected (`az account show`).
**Environment variables:** none.
**Earlier days this depends on:** none. **This lab only lists. It never deletes**; if you find leftovers, decide on a cleanup *after* the exam.

**Verify prerequisites**

**Works in both (PowerShell 7 and bash)**
```bash
# Confirm which subscription you're in (name and state).
az account show --query "{name:name, state:state}" -o table
```

#### Step D1: List resource groups whose name starts with az401 or rg-az401

**Goal:** see if any lab group is still alive (it could cost money).
**Why:** cost hygiene against the ₹8,000 monthly limit; *Optimize a pipeline for cost* starts with knowing what's running.
**Portal path:** Azure portal → Resource groups.

**PowerShell 7**
```powershell
# List groups that look like course labs (read-only); -o table for readability.
az group list --query "[?starts_with(name,'rg-az401') || starts_with(name,'az401')].{name:name, location:location}" -o table
```

**Ubuntu (bash)**
```bash
# List groups that look like course labs (read-only); -o table for readability.
az group list --query "[?starts_with(name,'rg-az401') || starts_with(name,'az401')].{name:name, location:location}" -o table
```

**Expected result:** an empty table (all earlier labs cleaned up) or a short list. **Common errors:** `Please run 'az login'` → sign in first.

#### Step D2: Count what is inside each (only if D1 listed something)

**Goal:** know whether a leftover group is empty or holds billable resources.
**Why:** an empty group costs nothing; a VM, Log Analytics workspace or AKS cluster does.

**PowerShell 7**
```powershell
# For each lab group found, print how many resources it holds (read-only).
az group list --query "[?starts_with(name,'rg-az401')].name" -o tsv | ForEach-Object { "$_ : " + (az resource list -g $_ --query "length(@)" -o tsv) }
```

**Ubuntu (bash)**
```bash
# For each lab group found, print how many resources it holds (read-only).
for g in $(az group list --query "[?starts_with(name,'rg-az401')].name" -o tsv); do echo "$g : $(az resource list -g "$g" --query 'length(@)' -o tsv)"; done
```

#### Verify and cleanup Lab D

Verify: you know which `rg-az401*` groups exist and whether they hold resources. **Cleanup: none, nothing was created.** Do **not** delete anything on exam eve; review after the exam.

**Low-cost notes:** listing is free.

---

## 3. Exam traps: last look (one line each)

1. **WIF/OIDC beats any secret.** ADO: connection → copy issuer + subject → federated credential → role. GitHub: `id-token: write`, subject `environment` vs `ref`.
2. **Environment checks (YAML) ≠ `ManualValidation@1`**: checks gate every pipeline using the environment; the task gates one pipeline and needs an agentless job.
3. **Ruleset ≠ branch protection**: rulesets stack (strictest wins), have Evaluate mode (Enterprise), cover tags; ADO uses **branch policies on the target branch**.
4. **`AB#` goes in the PR description or commit message, not the PR title.**
5. **Sampled telemetry → `sum(ItemCount)` / `percentilew(value, weight, pct)`.**
6. **A custom `condition` replaces `succeeded()`.**
7. **Cloud agent MCP: no OAuth remote servers; secrets named `COPILOT_MCP_*`; `tools` is required.**
8. **Agentic workflows are read-only by default; writes via safe outputs; `gh aw compile` creates the `.lock.yml`.**
9. **Beta exam: no score on the day, Learn is available but the clock runs, breaks lock earlier questions.**
10. **Name on ID must match the booking exactly.**

## 4. Validation notes (12 Dec 2026)

- Study guide and exam page re-fetched: unchanged (*Last updated 2026-10-13*); practice assessment still unavailable.
- Logistics checked against the Microsoft Learn and Pearson VUE pages linked in section 1.3.
- Changelog items checked against github.blog (changelog feed, 20 Nov–11 Dec 2026), the Azure DevOps DevBlog and sprint 281 release notes.
- Lab commands: GitHub (`gh api`) reads in Lab B and the three KQL queries in Lab C were run read-only on 12 Dec 2026 against `vijayraavi/az401-lab-app` and the demo workspace. The `az`-based steps (Labs 0, A, D) were **not** run (no Azure CLI on the authoring machine); they reuse commands from Days 14, 17 and 18.
- Nothing was created in Azure, Azure DevOps or GitHub while writing this.
