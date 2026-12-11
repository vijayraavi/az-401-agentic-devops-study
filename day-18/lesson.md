# Day 18 (Fri 11 Dec 2026): Mock day: two timed case-study mocks, an error log, and "verify-the-miss" re-drills

**Mock day.** Today you sit two timed, case-study-style mock exams ([mock-exam-1.md](mock-exam-1.md), [mock-exam-2.md](mock-exam-2.md)), log every miss in [error-log.md](error-log.md) against the exact study-guide bullet, and then re-drill the most-missed topics with short, ₹0 labs in Azure DevOps and GitHub. The labs target the weak areas from Day 17: **workload identity federation (WIF) / OIDC subjects**, **branch policies vs rulesets**, **`AB#` linking**, and **KQL for flaky runs**.

Study guide used for weights and bullets: [AZ-401 study guide](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/az-401), page "last updated 2026-10-13", re-fetched **11 Dec 2026**. Skills and weights haven't changed since Day 1.

Time box (about 3 h 30 min):

| Block | Time | What |
|---|---|---|
| 1 | 10 min | Read Section 1 (strategy) once |
| 2 | 50 min | **Mock 1** under exam conditions (timer, no notes) |
| 3 | 25 min | Mark Mock 1, log every miss and every lucky guess |
| 4 | 50 min | **Mock 2** under exam conditions |
| 5 | 25 min | Mark Mock 2, log misses, pick the top 3 re-drills |
| 6 | 45–60 min | Labs A–C (verify-the-miss) for the topics you missed |
| 7 | 10 min | Cheat sheet + 5 practice questions |

Lab assets reused:
- The Entra-backed Azure DevOps organization and project **`az401-lab`** (Day 1) with its Azure Repos repo `az401-lab` and the free Microsoft-hosted parallel job (Day 6).
- Your public GitHub lab repo **`vijayraavi/az401-lab-app`** (Day 1, created 26 Nov 2026, so it uses the **immutable** OIDC subject prefix `repo:vijayraavi@11045643/az401-lab-app@1473385359`, read again from the API on 11 Dec 2026).
- Optional: the Day 1 Azure Boards ↔ GitHub connection (only for Lab B's `AB#` step).

Today's **new, throwaway** resources (the cleanup sections remove only these):
- Azure: resource group `rg-az401-day18` and user-assigned managed identity `id-az401-d18` (Reader on that group only).
- Azure DevOps: service connection `sc-az401-d18-wif`, pipeline `az401-day18-wif`, branches `day18-redrill`, `day18-target`, `day18-source`, one approver-count policy on `day18-target`, one PR.
- GitHub (`az401-lab-app`): environment `day18-prod`, repository variables `D18_CLIENT_ID` / `D18_TENANT_ID` / `D18_SUB_ID`, branch `day18-redrill` with one workflow, two rulesets `day18-rs-one` / `day18-rs-two`, optionally one PR (closed, not merged).

> **Cost today (you run everything yourself; nothing was created, changed or deleted in your Azure subscription, Azure DevOps org or GitHub account while this lesson was written).**
> - **Azure: ₹0.** User-assigned managed identities have no charge ([managed identities overview](https://learn.microsoft.com/en-us/entra/identity/managed-identities-azure-resources/overview)) and a resource group is free.
> - **Azure DevOps: ₹0.** One short run on the free Microsoft-hosted job (1,800 min/month for private projects) ([parallel jobs](https://learn.microsoft.com/en-us/azure/devops/pipelines/licensing/concurrent-jobs?view=azure-devops)).
> - **GitHub: ₹0.** Standard GitHub-hosted runners are free in public repos ([Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions)); rulesets and environments are free on public repos.
> - **KQL drills: ₹0.** Microsoft's public demo workspace with the `DEMO_KEY` API key ([API access](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/api/access-api)).
>
> Expected total: **₹0** (well inside your ₹8,000/month limit).

> **Note on the exam.** "Most questions cover features that are general availability (GA). The exam may contain questions on Preview features if those features are commonly used" ([study guide](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/az-401)). The mocks label preview features where they appear.

---

## 1. Concepts: how to sit a case-study exam

### 1.1 Domain weights → how many questions to expect

Weights from the study guide's *Skills at a glance* ([study guide](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/az-401)). Microsoft says most exams have **40–60 questions** ([exam duration and experience](https://learn.microsoft.com/en-us/credentials/support/exam-duration-exam-experience)); the counts below are estimates for a 50-question exam, and they are how today's 25-question mocks are weighted.

| # | Domain | Weight | ~Qs in a 50-Q exam | Qs per 25-Q mock | Highest-yield sub-skills |
|---|---|---|---|---|---|
| 1 | Processes and communications | 15–20% | 8–10 | **4** | `AB#` traceability, lead/cycle time, DORA, MCP servers, agent requirements (instructions, `AGENTS.md`, custom agents, skills) |
| 2 | Source control strategy | 10–15% | 5–8 | **3** | branching models, branch policies vs rulesets, Copilot PR rules, GEI migration, purge data |
| 3 | Build and release pipelines | **35–40%** | 18–20 | **10** | runners/agents, triggers, templates, environments/checks, deployment strategies, Artifacts views, IaC, gh aw |
| 4 | Security and compliance | 15–20% | 8–10 | **4** | MI vs SP, WIF/OIDC, `GITHUB_TOKEN`/Apps/PATs, Key Vault, GHAS/GHAzDO, Defender for Cloud |
| 5 | Instrumentation | 15–20% | 8–10 | **4** | dashboards, Log Analytics, alerts, SRE Agent, Observability Agent, App Insights tracing, KQL |

```mermaid
flowchart LR
    EX["AZ-401<br/>100 min · ~40–60 Qs<br/>pass = 700 / 1000"]:::root
    EX --> D3["BUILD & RELEASE<br/>35–40%<br/>≈ 10 of 25 mock Qs"]:::big
    EX --> D1["PROCESSES & COMMS<br/>15–20% · ≈ 4"]:::mid
    EX --> D4["SECURITY & COMPLIANCE<br/>15–20% · ≈ 4"]:::sec
    EX --> D5["INSTRUMENTATION<br/>15–20% · ≈ 4"]:::ins
    EX --> D2["SOURCE CONTROL<br/>10–15% · ≈ 3"]:::small
    D3 --> T3["runners · triggers · templates<br/>checks · deploy strategies · IaC · gh aw"]:::detail
    D4 --> T4["WIF/OIDC subject · KV · GHAS"]:::detail
    D5 --> T5["KQL · SRE Agent · tracing"]:::detail
    D1 --> T1["AB# · DORA · MCP"]:::detail
    D2 --> T2["policies = target branch<br/>rulesets: strictest wins"]:::detail
    classDef root fill:#2d3436,stroke:#000000,color:#ffffff
    classDef big fill:#d63031,stroke:#7f1d1d,color:#ffffff
    classDef mid fill:#0984e3,stroke:#074f8a,color:#ffffff
    classDef sec fill:#6c5ce7,stroke:#3d2f9e,color:#ffffff
    classDef ins fill:#00b894,stroke:#006b56,color:#ffffff
    classDef small fill:#fdcb6e,stroke:#b38a1e,color:#2d3436
    classDef detail fill:#dfe6e9,stroke:#636e72,color:#2d3436
```

### 1.2 Exam mechanics that change your strategy

| Fact | What it means for you | Source |
|---|---|---|
| Role-based exams without labs: **100 min exam / 120 min seat**; with labs: **120 / 140** | Budget **~2 min per question**, less for one-liners, more for case studies | [exam duration and experience](https://learn.microsoft.com/en-us/credentials/support/exam-duration-exam-experience) |
| 5 minutes of break time are built in, but the clock keeps running, and **after a break you can't return to any question you've already seen** (including case-study questions) | Finish and review a section **before** you break | same page |
| You can open **Microsoft Learn** in a split screen on associate/expert exams; **no extra time** is added | Use it only for a specific lookup (an exact CLI flag, a limit), never to "browse" | same page |
| Scaled score **1–1,000, pass = 700**; partial credit on multi-part questions; **no penalty for guessing** | Never leave a question blank | [exam scoring and score reports](https://learn.microsoft.com/en-us/credentials/certifications/exam-scoring-reports) |
| Beta exams **aren't scored immediately**; no practice assessment yet for AZ-401 | Don't expect a result on Sunday | [AZ-401 exam page](https://learn.microsoft.com/en-us/credentials/certifications/exams/az-401/) |
| Question types include case studies, multiple choice, drag-and-drop/build list, hot area, mark-for-review and a review screen | Try the **exam sandbox** once (linked from the same page) to learn the UI | [exam duration and experience](https://learn.microsoft.com/en-us/credentials/support/exam-duration-exam-experience) |

### 1.3 Case-study technique (used in both mocks)

A case study gives you a company scenario split into tabs (overview, existing environment, requirements, technical constraints) and then several questions. Treat it as a **sealed section**: read, answer, review, and only then move on, because the exam's own overview screens tell you when a section can't be revisited ([exam sandbox and question types](https://learn.microsoft.com/en-us/credentials/support/exam-duration-exam-experience)).

1. **Read the question first, then the case.** You'll know which tab to scan (for example *Security requirements* for an OIDC question).
2. **Underline constraint words:** "minimize cost", "no stored secrets", "least privilege", "without changing YAML", "must not hold a parallel job", "GitHub Free", "private network". The right answer satisfies **every** constraint; the distractors usually satisfy all but one.
3. **Map each requirement to a study-guide bullet** (that's what the item writer did). If a requirement says "pipeline authors must not be able to bypass", think **resource-level checks** (Azure Pipelines) or **rulesets/environment protection** (GitHub), not YAML.
4. **Eliminate by platform fit:** classic release pipelines, client secrets, global PATs and `vstoken.dev.azure.com` issuers are almost always distractors in a current-features exam ([connect to Azure](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/connect-to-azure?view=azure-devops), [ADO PATs](https://learn.microsoft.com/en-us/azure/devops/organizations/accounts/use-personal-access-tokens-to-authenticate?view=azure-devops)).
5. **Mark, don't stall.** If you're past 3 minutes, pick the best remaining option, mark it for review, and move on.

```mermaid
flowchart TD
    Q["Read the QUESTION first"]:::step --> T["Open the tab it needs<br/>(requirements / constraints)"]:::step
    T --> C["Underline constraints:<br/>cost · no secrets · least privilege<br/>plan (Free/Pro) · private network"]:::warn
    C --> M["Map to a study-guide bullet"]:::map
    M --> E["Eliminate options that break<br/>ONE constraint or are legacy<br/>(classic release, secrets, global PAT)"]:::elim
    E --> A{"Confident?"}:::dec
    A -- yes --> N["Answer → next"]:::ok
    A -- "no, > 3 min" --> R["Best guess + Mark for review"]:::warn
    R --> N
    N --> S["End of case study:<br/>review marked items BEFORE leaving"]:::seal
    classDef step fill:#0984e3,stroke:#074f8a,color:#ffffff
    classDef warn fill:#fdcb6e,stroke:#b38a1e,color:#2d3436
    classDef map fill:#6c5ce7,stroke:#3d2f9e,color:#ffffff
    classDef elim fill:#e17055,stroke:#a04000,color:#ffffff
    classDef dec fill:#2d3436,stroke:#000000,color:#ffffff
    classDef ok fill:#00b894,stroke:#006b56,color:#ffffff
    classDef seal fill:#d63031,stroke:#7f1d1d,color:#ffffff
```

### 1.4 The timed-mock workflow (today)

Rules for each mock: one sitting, **50 minutes**, no notes, no browser except a single "Learn lookup" allowance (to rehearse the in-exam Microsoft Learn feature). Write your answer letter and a confidence mark (✓ sure, ? unsure) next to each number. Only then open the answer key.

```mermaid
flowchart LR
    S["Start timer<br/>50 min"]:::time --> P1["Pass 1 (35 min)<br/>answer all · mark ?"]:::pass
    P1 --> P2["Pass 2 (10 min)<br/>revisit ? items"]:::pass
    P2 --> P3["Last 5 min<br/>no blanks · guess"]:::time
    P3 --> K["Answer key"]:::key
    K --> L["error-log.md<br/>every ✗ and every lucky ?"]:::log
    L --> D["Re-drill lab<br/>(Labs A–C)"]:::lab
    D --> C["Cheat sheet line<br/>+ re-test tomorrow"]:::ok
    classDef time fill:#d63031,stroke:#7f1d1d,color:#ffffff
    classDef pass fill:#0984e3,stroke:#074f8a,color:#ffffff
    classDef key fill:#2d3436,stroke:#000000,color:#ffffff
    classDef log fill:#fdcb6e,stroke:#b38a1e,color:#2d3436
    classDef lab fill:#6c5ce7,stroke:#3d2f9e,color:#ffffff
    classDef ok fill:#00b894,stroke:#006b56,color:#ffffff
```

Scoring guide for the mocks (your own yardstick, not Microsoft's scale): **≥ 80%** (20/25) ready; **68–79%** fix the logged misses today; **< 68%** spend Day 19 morning on the two weakest domains' cheat sheets.

### 1.5 Error-log triage loop

A miss is only useful if you can name **why** you missed it. Use four root-cause codes in [error-log.md](error-log.md):

| Code | Meaning | Fix |
|---|---|---|
| **K** (knowledge) | You didn't know the fact | Read the source link, add one line to the cheat sheet |
| **R** (read) | You knew it but misread a constraint ("least privilege", "Free plan") | Re-do the question and underline the constraint words |
| **P** (platform mix-up) | You applied an Azure DevOps rule to GitHub or vice versa | Re-drill the twin lab (A ↔ B) |
| **T** (time) | You guessed because the clock ran out | Practise the 3-minute "mark and move" rule |

```mermaid
flowchart TD
    X["Missed or guessed<br/>question"]:::miss --> B["Find the study-guide bullet<br/>(answer key column)"]:::map
    B --> W{"Root cause?"}:::dec
    W -- "K: didn't know" --> K1["Read source link<br/>+1 cheat-sheet line"]:::k
    W -- "R: misread" --> R1["Underline constraints<br/>re-answer"]:::r
    W -- "P: ADO ↔ GitHub mix" --> P1["Run twin lab<br/>A (ADO) ↔ B (GitHub)"]:::p
    W -- "T: time" --> T1["3-min mark-and-move<br/>drill"]:::t
    K1 --> V["Verify-the-miss lab<br/>or KQL drill"]:::lab
    R1 --> V
    P1 --> V
    T1 --> V
    V --> RT["Re-test: same bullet,<br/>new question (Day 19)"]:::ok
    RT -. "still wrong" .-> B
    classDef miss fill:#d63031,stroke:#7f1d1d,color:#ffffff
    classDef map fill:#6c5ce7,stroke:#3d2f9e,color:#ffffff
    classDef dec fill:#2d3436,stroke:#000000,color:#ffffff
    classDef k fill:#0984e3,stroke:#074f8a,color:#ffffff
    classDef r fill:#fdcb6e,stroke:#b38a1e,color:#2d3436
    classDef p fill:#e17055,stroke:#a04000,color:#ffffff
    classDef t fill:#636e72,stroke:#2d3436,color:#ffffff
    classDef lab fill:#00cec9,stroke:#008080,color:#2d3436
    classDef ok fill:#00b894,stroke:#006b56,color:#ffffff
```

### 1.6 The four Day 17 weak areas, restated as "verify-the-miss" facts

| Weak area | The fact to remember | How Labs A–C prove it | Source |
|---|---|---|---|
| `AB#` linking | `AB#123` links from a **commit message, PR description or issue description**; a **PR title or comment doesn't link**. `Fixes AB#123` transitions the item only on merge to the **default branch** | Lab B, Step B6 (optional) | [link GitHub to Boards](https://learn.microsoft.com/en-us/azure/devops/boards/github/link-to-from-github?view=azure-devops) |
| Branch policies vs rulesets | Azure Repos policies are evaluated on the **target** branch of a PR. GitHub: rules from all rulesets that target a branch are **aggregated** and "the most restrictive version of the rule applies" | Lab A, Step A5; Lab B, Step B5 | [branch policies](https://learn.microsoft.com/en-us/azure/devops/repos/git/branch-policies?view=azure-devops), [about rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets) |
| OIDC / WIF subject | A GitHub job that references an environment gets `…:environment:<name>`; without one, `…:ref:refs/heads/<branch>`. Repos created after **15 Jul 2026** use `repo:OWNER@OWNER_ID/REPO@REPO_ID` as the prefix. Azure DevOps generates its own issuer/subject; read them from the service connection. A mismatch fails with `AADSTS700213` | Lab A, Steps A1–A4; Lab B, Steps B1–B4 | [GitHub OIDC reference](https://docs.github.com/en/actions/reference/security/oidc), [automate WIF service connections](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/automate-service-connections?view=azure-devops), [troubleshoot WIF](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/troubleshoot-workload-identity?view=azure-devops) |
| KQL for flaky runs | Flaky = the **same commit/test** both failed and passed; use `summarize make_set()` / `next()` on a sorted set, `countif()` for rates, `bin()` for trends, and `sum(ItemCount)` with sampled App Insights data | Lab C | [summarize](https://learn.microsoft.com/en-us/kusto/query/summarize-operator?view=microsoft-fabric), [next()](https://learn.microsoft.com/en-us/kusto/query/next-function?view=microsoft-fabric), [sampling](https://learn.microsoft.com/en-us/azure/azure-monitor/app/opentelemetry-sampling) |

---

## 2. Hands-on: verify-the-miss labs (45–60 min, ₹0)

Run only the labs that match your logged misses; Lab 0 is needed by both A and B.

```mermaid
flowchart LR
    L0["Lab 0 · Azure<br/>rg-az401-day18<br/>id-az401-d18 (Reader)"]:::az
    L0 --> A["Lab A · Azure DevOps<br/>WIF service connection<br/>issuer/subject → FIC → run<br/>+ policy on TARGET branch"]:::ado
    L0 --> B["Lab B · GitHub<br/>OIDC env subject vs ref subject<br/>(AADSTS700213 on purpose)<br/>+ 2 rulesets → strictest wins<br/>+ AB# title vs body"]:::gh
    C["Lab C · KQL<br/>flaky tests · daily failure %<br/>dependency failures (demo)"]:::kql
    A --> X["Cleanup A"]:::clean
    B --> Y["Cleanup B"]:::clean
    X --> Z["Cleanup Lab 0 (last)"]:::clean
    Y --> Z
    classDef az fill:#00b894,stroke:#006b56,color:#ffffff
    classDef ado fill:#0078d4,stroke:#004e8c,color:#ffffff
    classDef gh fill:#24292f,stroke:#8b949e,color:#ffffff
    classDef kql fill:#e17055,stroke:#a04000,color:#ffffff
    classDef clean fill:#636e72,stroke:#2d3436,color:#ffffff
```

How to read the commands: every shell block comes in a **Windows PowerShell 7 (pwsh)** and an **Ubuntu (bash)** version, unless it's marked *works in both*. Each command has a comment line above it. YAML is shown once (it's the same on both). Run the blocks in order in **one** shell session, because later steps use the environment variables that earlier steps set.

### Lab 0: Shared identity for Labs A and B (5 min, ₹0)

#### Lab 0 prerequisites

**Accounts and plans:** your MCT Azure subscription (₹8,000/month limit; today ₹0) in the Microsoft Entra tenant that also backs your Azure DevOps org (Day 1).

**Tools and minimum versions**

| Tool | Minimum | Why |
|---|---|---|
| PowerShell (Windows) | 7.4 | `pwsh` commands |
| Azure CLI | **2.92.0** (the `azure-devops` extension needs it) | `az group`, `az identity`, `az role assignment`, `az devops` |
| Ubuntu bash tools | jq 1.6+, curl 8+ | JSON handling in bash |

Source: [az devops service-endpoint](https://learn.microsoft.com/en-us/cli/azure/devops/service-endpoint?view=azure-cli-latest) (extension requirement), [az identity](https://learn.microsoft.com/en-us/cli/azure/identity?view=azure-cli-latest).

**Required roles and permissions:** **Owner**, or **Contributor + Role Based Access Control Administrator / User Access Administrator**, on the subscription (to create the group and assign **Reader** on it) ([automate WIF service connections](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/automate-service-connections?view=azure-devops)).

**Sign-in and defaults:** `az login`, then pick the MCT subscription (`az account set --subscription <id>` if it isn't the default).

**Environment variables:** `WORK` (`~/az401-day18`), `LOC` (`centralindia`), `RG` (`rg-az401-day18`), `UAMI` (`id-az401-d18`); set by the steps: `SUB_ID`, `SUB_NAME`, `TENANT_ID`, `CLIENT_ID`, `PRINCIPAL_ID`.

**Earlier labs this depends on:** none (Day 12 and Day 17 taught the same pattern).

**Verify prerequisites**

**PowerShell**
```powershell
# Lab 0 variables: work folder, region, and the two names this lab creates (cleanup uses the same names).
$env:WORK = "$HOME/az401-day18"; $env:LOC = "centralindia"; $env:RG = "rg-az401-day18"; $env:UAMI = "id-az401-d18"
# Work folder for JSON files and clones.
New-Item -ItemType Directory -Force -Path $env:WORK | Out-Null
# Tool versions: expect PowerShell 7.4+ and azure-cli 2.92.0 or later.
$PSVersionTable.PSVersion; az version --query '"azure-cli"' -o tsv
# Signed-in subscription and tenant (expect your MCT subscription).
az account show --query "{name:name, id:id, tenant:tenantId, user:user.name}" -o table
# Make sure the names are free: expect "false" (the group doesn't exist yet).
az group exists --name $env:RG
```

**Ubuntu (bash)**
```bash
# Lab 0 variables: work folder, region, and the two names this lab creates (cleanup uses the same names).
export WORK="$HOME/az401-day18" LOC=centralindia RG=rg-az401-day18 UAMI=id-az401-d18
# Work folder for JSON files and clones.
mkdir -p "$WORK"
# Tool versions: expect azure-cli 2.92.0 or later and jq 1.6+.
az version --query '"azure-cli"' -o tsv; jq --version
# Signed-in subscription and tenant (expect your MCT subscription).
az account show --query "{name:name, id:id, tenant:tenantId, user:user.name}" -o table
# Make sure the names are free: expect "false" (the group doesn't exist yet).
az group exists --name "$RG"
```

**Expected result:** a 7.4+ PowerShell version, an `azure-cli` version ≥ 2.92.0, your MCT subscription, and `false`. If `az group exists` prints `true`, a group with that name already exists: change `RG` to another name so cleanup never touches something you didn't create in this lab.

#### Step 0.1: Resource group, identity and a Reader role on the group only

**Goal:** an empty group, one user-assigned managed identity, and one Reader role assignment scoped to the group.
**Why:** *Choose between Microsoft Entra service principals and managed identities* and *Implement and manage secretless authentication*: a user-assigned managed identity has no secret at all, and RBAC on the identity (not the service connection's "scope" field) decides what a pipeline can do ([automate WIF service connections](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/automate-service-connections?view=azure-devops), [built-in roles](https://learn.microsoft.com/en-us/azure/role-based-access-control/built-in-roles)).

**PowerShell**
```powershell
# Create the lab group, tagged day=18 so you can recognise everything this lab created.
az group create --name $env:RG --location $env:LOC --tags project=az401 day=18 --query "{name:name, state:properties.provisioningState}" -o table
# Create the user-assigned managed identity and keep its client ID (used by both service connection and GitHub).
$env:CLIENT_ID = az identity create --name $env:UAMI --resource-group $env:RG --location $env:LOC --query clientId -o tsv
# Its service principal object ID, used for the role assignment.
$env:PRINCIPAL_ID = az identity show --name $env:UAMI --resource-group $env:RG --query principalId -o tsv
# Subscription and tenant IDs for later steps.
$env:SUB_ID = az account show --query id -o tsv; $env:SUB_NAME = az account show --query name -o tsv; $env:TENANT_ID = az account show --query tenantId -o tsv
# Reader on the lab group only; --assignee-principal-type avoids a Graph lookup and replication errors.
az role assignment create --assignee-object-id $env:PRINCIPAL_ID --assignee-principal-type ServicePrincipal --role Reader --scope (az group show --name $env:RG --query id -o tsv) --query "{role:roleDefinitionName, scope:scope}" -o table
```

**Ubuntu (bash)**
```bash
# Create the lab group, tagged day=18 so you can recognise everything this lab created.
az group create --name "$RG" --location "$LOC" --tags project=az401 day=18 --query "{name:name, state:properties.provisioningState}" -o table
# Create the user-assigned managed identity and keep its client ID (used by both service connection and GitHub).
export CLIENT_ID=$(az identity create --name "$UAMI" --resource-group "$RG" --location "$LOC" --query clientId -o tsv)
# Its service principal object ID, used for the role assignment.
export PRINCIPAL_ID=$(az identity show --name "$UAMI" --resource-group "$RG" --query principalId -o tsv)
# Subscription and tenant IDs for later steps.
export SUB_ID=$(az account show --query id -o tsv) SUB_NAME=$(az account show --query name -o tsv) TENANT_ID=$(az account show --query tenantId -o tsv)
# Reader on the lab group only; --assignee-principal-type avoids a Graph lookup and replication errors.
az role assignment create --assignee-object-id "$PRINCIPAL_ID" --assignee-principal-type ServicePrincipal --role Reader --scope "$(az group show --name "$RG" --query id -o tsv)" --query "{role:roleDefinitionName, scope:scope}" -o table
```

**Expected result:** `rg-az401-day18  Succeeded`, then `Reader  /subscriptions/…/resourceGroups/rg-az401-day18` ([az identity](https://learn.microsoft.com/en-us/cli/azure/identity?view=azure-cli-latest), [az role assignment](https://learn.microsoft.com/en-us/cli/azure/role/assignment?view=azure-cli-latest)).
**Portal path:** **Azure portal → Resource groups → rg-az401-day18 → Access control (IAM) → Role assignments**.
**Common errors:** `AuthorizationFailed … roleAssignments/write` = you lack Owner / RBAC Administrator. `PrincipalNotFound` = the new identity hasn't replicated; wait a minute and rerun the last command.

---

### Lab A: Azure DevOps: re-drill the WIF service connection and "policies apply to the target branch" (20 min, ₹0)

#### Lab A prerequisites

**Accounts and plans**

| Item | Needed for |
|---|---|
| Lab 0 done in this shell (`CLIENT_ID`, `SUB_ID`, `TENANT_ID` set) | The service connection uses the UAMI |
| Entra-backed Azure DevOps org with project `az401-lab` and Azure Repos repo `az401-lab` (Day 1) | Service connection, pipeline, branches, PR |
| Free Microsoft-hosted parallel job (Day 6) | One pipeline run |

**Tools and minimum versions**

| Tool | Minimum | Why |
|---|---|---|
| Azure CLI + `azure-devops` extension | CLI 2.92.0, extension 1.0.x | `az devops`, `az pipelines`, `az repos` |
| Git | 2.40+ | Push the YAML and the test branches |
| VS Code (`code`) | any | Edit the YAML |

**Required roles and permissions**

| Where | Role / permission | Why |
|---|---|---|
| Azure DevOps project | **Project Administrators** (or Endpoint Creators + Build Administrators + repo *Edit policies*) | Create the service connection, pipeline and branch policy ([pipeline security](https://learn.microsoft.com/en-us/azure/devops/pipelines/policies/permissions?view=azure-devops), [branch policies](https://learn.microsoft.com/en-us/azure/devops/repos/git/branch-policies?view=azure-devops)) |
| Azure | **Managed Identity Contributor** (or Owner) on `rg-az401-day18` | Add the federated credential to the UAMI ([manual WIF setup](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/configure-workload-identity?view=azure-devops)) |

**Sign-in and defaults:** the same `az login` as Lab 0. `az devops configure --defaults` (in the verify block) points the CLI at your org and project; `az devops` uses your **Entra sign-in**, so no PAT is needed ([Entra tokens with Azure CLI](https://learn.microsoft.com/en-us/azure/devops/cli/entra-tokens?view=azure-devops)). Git to Azure Repos uses Git Credential Manager (Entra sign-in).

**Environment variables (Lab A)**

| PowerShell / bash | Value |
|---|---|
| `$env:ORG` / `ORG` | your Azure DevOps org name |
| `$env:PROJ` / `PROJ` | `az401-lab` |
| `$env:SC` / `SC` | `sc-az401-d18-wif` |
| `$env:PIPE`, `$env:BRANCH` / `PIPE`, `BRANCH` | `az401-day18-wif`, `day18-redrill` |
| Set by the steps | `PROJ_ID`, `REPO_ID`, `SC_ID`, `WIF_ISSUER`, `WIF_SUBJECT`, `PIPE_ID`, `RUN_ID`, `POLICY_ID`, `PR_ID` |

**Earlier labs this depends on:** Day 1 (org, project, repo), Day 6 (hosted job), Day 12 (the same WIF pattern), Lab 0.

**Verify prerequisites**

**PowerShell**
```powershell
# Lab A variables. Replace <org> with your Azure DevOps org name.
$env:ORG = "<org>"; $env:PROJ = "az401-lab"; $env:SC = "sc-az401-d18-wif"; $env:PIPE = "az401-day18-wif"; $env:BRANCH = "day18-redrill"
# Lab 0 values must be present (each line should show a GUID).
"CLIENT_ID=$env:CLIENT_ID SUB_ID=$env:SUB_ID TENANT_ID=$env:TENANT_ID"
# Install or upgrade the Azure DevOps extension, then check git.
az extension add --name azure-devops --upgrade --only-show-errors; git --version
# Point az devops at your org and project.
az devops configure --defaults organization="https://dev.azure.com/$env:ORG" project="$env:PROJ"
# Project and repo IDs (the service connection and the policy need them).
$env:PROJ_ID = az devops project show --project $env:PROJ --query id -o tsv; $env:REPO_ID = az repos show --repository az401-lab --query id -o tsv; "PROJ_ID=$env:PROJ_ID REPO_ID=$env:REPO_ID"
# Names must be free: expect no output from both queries.
az devops service-endpoint list --query "[?name=='$env:SC'].id" -o tsv; az repos ref list --repository az401-lab --filter heads/day18 --query "[].name" -o tsv
```

**Ubuntu (bash)**
```bash
# Lab A variables. Replace <org> with your Azure DevOps org name.
export ORG="<org>" PROJ=az401-lab SC=sc-az401-d18-wif PIPE=az401-day18-wif BRANCH=day18-redrill
# Lab 0 values must be present (each should show a GUID).
echo "CLIENT_ID=$CLIENT_ID SUB_ID=$SUB_ID TENANT_ID=$TENANT_ID"
# Install or upgrade the Azure DevOps extension, then check git.
az extension add --name azure-devops --upgrade --only-show-errors; git --version
# Point az devops at your org and project.
az devops configure --defaults organization="https://dev.azure.com/$ORG" project="$PROJ"
# Project and repo IDs (the service connection and the policy need them).
export PROJ_ID=$(az devops project show --project "$PROJ" --query id -o tsv) REPO_ID=$(az repos show --repository az401-lab --query id -o tsv); echo "PROJ_ID=$PROJ_ID REPO_ID=$REPO_ID"
# Names must be free: expect no output from both queries.
az devops service-endpoint list --query "[?name=='$SC'].id" -o tsv; az repos ref list --repository az401-lab --filter heads/day18 --query "[].name" -o tsv
```

**Expected result:** three GUIDs from Lab 0, git 2.40+, two more GUIDs, and **no** output from the last line. If a `day18-*` branch or the service connection already exists, rename yours so cleanup only removes what this lab made.
**Common errors:** `az devops` asks for a PAT: your `az login` account isn't a member of the org or the org isn't Entra-backed ([Entra tokens with Azure CLI](https://learn.microsoft.com/en-us/azure/devops/cli/entra-tokens?view=azure-devops)). `TF400813`: wrong org name.

#### Step A1: Create the WIF service connection and read the issuer and subject it generated

**Goal:** service connection `sc-az401-d18-wif` (scheme `WorkloadIdentityFederation`) and its **issuer** and **subject** in variables.
**Why:** *Implement and manage Azure DevOps service connections* / *secretless authentication*: in automation you create the connection with `"creationMode": "Manual"` first, because the federated credential must use the **issuer and subject that Azure DevOps generates**; `az devops service-endpoint azurerm create` only supports a secret or certificate, so it's the wrong command for WIF ([automate WIF service connections](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/automate-service-connections?view=azure-devops), [azurerm create](https://learn.microsoft.com/en-us/cli/azure/devops/service-endpoint/azurerm?view=azure-cli-latest)).

**PowerShell**
```powershell
# Request body: AzureRM type, WIF scheme, manual creation, the UAMI's client ID, not shared, one project reference.
$sc = @{
  data = @{ subscriptionId = $env:SUB_ID; subscriptionName = $env:SUB_NAME; environment = "AzureCloud"; scopeLevel = "Subscription"; creationMode = "Manual" }
  name = $env:SC; type = "AzureRM"; url = "https://management.azure.com/"
  authorization = @{ scheme = "WorkloadIdentityFederation"; parameters = @{ tenantid = $env:TENANT_ID; serviceprincipalid = $env:CLIENT_ID } }
  isShared = $false; isReady = $true
  serviceEndpointProjectReferences = @(@{ projectReference = @{ id = $env:PROJ_ID; name = $env:PROJ }; name = $env:SC; description = "Day 18 WIF re-drill (UAMI)" })
}
# Save it as JSON (depth 6 keeps the nested objects).
$sc | ConvertTo-Json -Depth 6 | Set-Content "$env:WORK/sc.json"
# Create the service connection and keep the response.
$out = az devops service-endpoint create --service-endpoint-configuration "$env:WORK/sc.json" -o json | ConvertFrom-Json
# Save its ID, issuer and subject for the federated credential.
$env:SC_ID = $out.id; $env:WIF_ISSUER = $out.authorization.parameters.workloadIdentityFederationIssuer; $env:WIF_SUBJECT = $out.authorization.parameters.workloadIdentityFederationSubject
# Show what Azure DevOps generated (issuer type should be EntraID).
$out.authorization.parameters | Format-List
```

**Ubuntu (bash)**
```bash
# Request body: AzureRM type, WIF scheme, manual creation, the UAMI's client ID, not shared, one project reference.
cat > "$WORK/sc.json" <<JSON
{
  "data": { "subscriptionId": "$SUB_ID", "subscriptionName": "$SUB_NAME", "environment": "AzureCloud", "scopeLevel": "Subscription", "creationMode": "Manual" },
  "name": "$SC", "type": "AzureRM", "url": "https://management.azure.com/",
  "authorization": { "scheme": "WorkloadIdentityFederation", "parameters": { "tenantid": "$TENANT_ID", "serviceprincipalid": "$CLIENT_ID" } },
  "isShared": false, "isReady": true,
  "serviceEndpointProjectReferences": [ { "projectReference": { "id": "$PROJ_ID", "name": "$PROJ" }, "name": "$SC", "description": "Day 18 WIF re-drill (UAMI)" } ]
}
JSON
# Create the service connection and keep the response.
OUT=$(az devops service-endpoint create --service-endpoint-configuration "$WORK/sc.json" -o json)
# Save its ID, issuer and subject for the federated credential.
export SC_ID=$(jq -r .id <<<"$OUT") WIF_ISSUER=$(jq -r .authorization.parameters.workloadIdentityFederationIssuer <<<"$OUT") WIF_SUBJECT=$(jq -r .authorization.parameters.workloadIdentityFederationSubject <<<"$OUT")
# Show what Azure DevOps generated (issuer type should be EntraID).
jq .authorization.parameters <<<"$OUT"
```

**Expected result:** `workloadIdentityFederationIssuer` = `https://login.microsoftonline.com/<tenant>/v2.0`, `workloadIdentityFederationIssuerType` = `EntraID`, and a generated `workloadIdentityFederationSubject`. **Exam point:** with the Entra issuer you don't build the subject yourself; you **copy** it. The old `sc://<org>/<project>/<connection>` subject belongs to the deprecated `vstoken.dev.azure.com` issuer, which retires on **1 July 2027** ([connect to Azure](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/connect-to-azure?view=azure-devops)).
**Portal path:** **Project settings → Pipelines → Service connections → sc-az401-d18-wif → Edit** (shows *Issuer* and *Subject identifier*).
**Common errors:** empty issuer/subject: read them again with `az devops service-endpoint show --id <SC_ID> --query authorization.parameters` (*works in both* once you substitute your variable syntax). `already exists`: the name is taken; choose another.

#### Step A2: Add the federated credential to the UAMI (copy, don't type, the subject)

**Goal:** a federated identity credential (FIC) on `id-az401-d18` that trusts exactly this service connection.
**Why:** *Implement and manage secretless authentication in Azure Pipelines*: WIF is a two-way trust; the FIC must match the token's **issuer + subject + audience** (`api://AzureADTokenExchange`) exactly, or sign-in fails with `AADSTS700213` ([automate WIF service connections](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/automate-service-connections?view=azure-devops), [troubleshoot WIF](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/troubleshoot-workload-identity?view=azure-devops)).

**PowerShell**
```powershell
# Create the FIC from the values Azure DevOps generated in Step A1; audience is the Entra token-exchange audience.
az identity federated-credential create --name fic-ado-d18 --identity-name $env:UAMI --resource-group $env:RG --issuer $env:WIF_ISSUER --subject $env:WIF_SUBJECT --audiences api://AzureADTokenExchange --query "{name:name, issuer:issuer, subject:subject}" -o table
# Verify-the-miss: prove the FIC subject is byte-for-byte the service connection's subject (expect True).
(az identity federated-credential show --name fic-ado-d18 --identity-name $env:UAMI --resource-group $env:RG --query subject -o tsv) -ceq $env:WIF_SUBJECT
```

**Ubuntu (bash)**
```bash
# Create the FIC from the values Azure DevOps generated in Step A1; audience is the Entra token-exchange audience.
az identity federated-credential create --name fic-ado-d18 --identity-name "$UAMI" --resource-group "$RG" --issuer "$WIF_ISSUER" --subject "$WIF_SUBJECT" --audiences api://AzureADTokenExchange --query "{name:name, issuer:issuer, subject:subject}" -o table
# Verify-the-miss: prove the FIC subject is byte-for-byte the service connection's subject (expect "match").
[ "$(az identity federated-credential show --name fic-ado-d18 --identity-name "$UAMI" --resource-group "$RG" --query subject -o tsv)" = "$WIF_SUBJECT" ] && echo match || echo MISMATCH
```

**Expected result:** one row (`fic-ado-d18`, Entra issuer, subject), then `True` / `match` ([az identity federated-credential](https://learn.microsoft.com/en-us/cli/azure/identity/federated-credential?view=azure-cli-latest)).
**Portal path:** **Managed Identities → id-az401-d18 → Settings → Federated credentials**.
**Common errors:** the FIC can take a short time to propagate; wait a minute before Step A4 ([UAMI trust](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation-create-trust-user-assigned-managed-identity)). A user-assigned identity allows at most **20** FICs ([flexible FIC](https://learn.microsoft.com/en-us/entra/workload-id/workload-identities-flexible-federated-identity-credentials)).

#### Step A3: A one-step pipeline that signs in through the connection

**Goal:** `day18/azure-pipelines.yml` on branch `day18-redrill` that reads the lab group (allowed) and tries a tag write (must fail: Reader only).
**Why:** *Implement and manage secretless authentication in Azure Pipelines*: `AzureCLI@2` performs the token exchange for WIF connections; no secret exists anywhere ([AzureCLI@2](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/azure-cli-v2?view=azure-pipelines)).

**PowerShell**
```powershell
# Clone the Day 1 repo into the work folder and create the lab branch from main.
Set-Location $env:WORK; git clone "https://dev.azure.com/$env:ORG/$env:PROJ/_git/az401-lab" ado; Set-Location ado; git switch -c $env:BRANCH
# Create the folder and open the file in VS Code; paste the YAML below and save.
New-Item -ItemType Directory -Force -Path day18 | Out-Null; code day18/azure-pipelines.yml
```

**Ubuntu (bash)**
```bash
# Clone the Day 1 repo into the work folder and create the lab branch from main.
cd "$WORK" && git clone "https://dev.azure.com/$ORG/$PROJ/_git/az401-lab" ado && cd ado && git switch -c "$BRANCH"
# Create the folder and open the file in VS Code; paste the YAML below and save.
mkdir -p day18 && code day18/azure-pipelines.yml
```

```yaml
# Day 18: WIF re-drill. Manual runs only: no CI or PR trigger.
trigger: none
pr: none

# Free Microsoft-hosted Ubuntu agent.
pool:
  vmImage: ubuntu-latest

steps:
# No source needed: saves time.
- checkout: none

# Sign in through the WIF service connection; read is allowed, a write must be blocked (Reader only).
- task: AzureCLI@2
  displayName: 'WIF sign-in: read allowed, write blocked'
  inputs:
    azureSubscription: sc-az401-d18-wif
    scriptType: bash
    scriptLocation: inlineScript
    inlineScript: |
      set -euo pipefail
      az account show --query "{subscription:name, signedInAs:user.name, type:user.type}" -o table
      az group show --name rg-az401-day18 --query "{name:name, location:location}" -o table
      if az group update --name rg-az401-day18 --set tags.day18=write-test -o none 2>/dev/null; then
        echo "##vso[task.logissue type=warning]Unexpected: the write succeeded, so the role is too broad"
      else
        echo "Write blocked as expected: Reader only"
      fi
```

**PowerShell**
```powershell
# Commit the pipeline and push the new branch (not main) to Azure Repos.
git add day18; git commit -m "Day 18: WIF re-drill pipeline"; git push -u origin $env:BRANCH
```

**Ubuntu (bash)**
```bash
# Commit the pipeline and push the new branch (not main) to Azure Repos.
git add day18 && git commit -m "Day 18: WIF re-drill pipeline" && git push -u origin "$BRANCH"
```

**Expected result:** branch `day18-redrill` appears in **Repos → Branches**; nothing runs yet (`trigger: none`).
**Common errors:** a push rejected with `TF402455` means you're on `main` (Day 4 policies); run `git switch -c day18-redrill` first.

#### Step A4: Create the pipeline, authorize only this pipeline on the connection, run it

**Goal:** pipeline `az401-day18-wif` explicitly permitted to use `sc-az401-d18-wif`, and one green run.
**Why:** *Implement and manage Azure DevOps service connections*: authorize **each pipeline** rather than *Grant access permission to all pipelines*; the REST call uses a short-lived **Microsoft Entra token** instead of a PAT ([manual WIF setup](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/configure-workload-identity?view=azure-devops), [Pipeline Permissions – Update](https://learn.microsoft.com/en-us/rest/api/azure/devops/approvalsandchecks/pipeline-permissions/update-pipeline-permisions-for-resource?view=azure-devops-rest-7.1), [Entra tokens with Azure CLI](https://learn.microsoft.com/en-us/azure/devops/cli/entra-tokens?view=azure-devops)).

**PowerShell**
```powershell
# Create the pipeline from the YAML on the lab branch without running it.
$env:PIPE_ID = az pipelines create --name $env:PIPE --repository az401-lab --repository-type tfsgit --branch $env:BRANCH --yml-path day18/azure-pipelines.yml --skip-first-run true --query id -o tsv
# Short-lived Entra token for Azure DevOps (499b84ac-... is the Azure DevOps resource ID).
$h = @{ Authorization = "Bearer $(az account get-access-token --resource 499b84ac-1321-427f-aa17-267ca6975798 --query accessToken -o tsv)" }
# Body: authorize just this pipeline on this service connection.
$body = @{ pipelines = @(@{ id = [int]$env:PIPE_ID; authorized = $true }) } | ConvertTo-Json -Depth 3
# PATCH Pipeline Permissions for resource type "endpoint" (= service connection).
Invoke-RestMethod -Method Patch -Uri "https://dev.azure.com/$env:ORG/$env:PROJ/_apis/pipelines/pipelinepermissions/endpoint/$($env:SC_ID)?api-version=7.1-preview.1" -Headers $h -ContentType "application/json" -Body $body | ConvertTo-Json -Depth 5
# Queue a run on the lab branch and keep its ID.
$env:RUN_ID = az pipelines run --id $env:PIPE_ID --branch $env:BRANCH --query id -o tsv
# Wait about a minute, then read the result (expect completed / succeeded).
Start-Sleep -Seconds 60; az pipelines runs show --id $env:RUN_ID --query "{status:status, result:result}" -o table
```

**Ubuntu (bash)**
```bash
# Create the pipeline from the YAML on the lab branch without running it.
export PIPE_ID=$(az pipelines create --name "$PIPE" --repository az401-lab --repository-type tfsgit --branch "$BRANCH" --yml-path day18/azure-pipelines.yml --skip-first-run true --query id -o tsv)
# Short-lived Entra token for Azure DevOps (499b84ac-... is the Azure DevOps resource ID).
ADO_TOK=$(az account get-access-token --resource 499b84ac-1321-427f-aa17-267ca6975798 --query accessToken -o tsv)
# PATCH Pipeline Permissions for resource type "endpoint" (= service connection): authorize just this pipeline.
curl -s -X PATCH -H "Authorization: Bearer $ADO_TOK" -H "Content-Type: application/json" \
  -d "{\"pipelines\":[{\"id\":$PIPE_ID,\"authorized\":true}]}" \
  "https://dev.azure.com/$ORG/$PROJ/_apis/pipelines/pipelinepermissions/endpoint/$SC_ID?api-version=7.1-preview.1" | jq .
# Queue a run on the lab branch and keep its ID.
export RUN_ID=$(az pipelines run --id "$PIPE_ID" --branch "$BRANCH" --query id -o tsv)
# Wait about a minute, then read the result (expect completed / succeeded).
sleep 60; az pipelines runs show --id "$RUN_ID" --query "{status:status, result:result}" -o table
```

**Expected result:** the PATCH response lists your pipeline with `"authorized": true`; the run ends `completed  succeeded`, and its log shows `type: servicePrincipal`, the group, then **`Write blocked as expected: Reader only`**.
**Portal path:** **Pipelines → az401-day18-wif → run → job log**; **Project settings → Service connections → sc-az401-d18-wif → Usage history**.
**Common errors:**
- `AADSTS700213: No matching federated identity record found`: the FIC issuer/subject don't match Step A1; rerun the Step A2 check ([troubleshoot WIF](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/troubleshoot-workload-identity?view=azure-devops)).
- `No subscriptions found`: the Reader assignment hasn't propagated; rerun after a few minutes.
- *"This pipeline needs permission to access a resource"*: the PATCH used the wrong ID; select **View → Permit** once.
- Still `inProgress` after 60 s: rerun the `runs show` line.

#### Step A5: Prove that branch policies apply to the **target** branch

**Goal:** a required approver policy on `day18-target` only; a PR from `day18-source` into `day18-target` is evaluated against it, and a direct push to `day18-target` is rejected.
**Why:** *Design and implement pull request workflows by using branch policies* and *Implement branch merging restrictions*: the policy is configured on the branch a PR **merges into**; the source branch's policies don't matter, and a branch with a required policy can only be updated through a PR ([branch policies](https://learn.microsoft.com/en-us/azure/devops/repos/git/branch-policies?view=azure-devops), [az repos policy approver-count](https://learn.microsoft.com/en-us/cli/azure/repos/policy/approver-count?view=azure-cli-latest)).

**PowerShell**
```powershell
# Create two test branches from main: day18-target (gets the policy) and day18-source (has none).
git switch main; git pull; git push origin main:refs/heads/day18-target; git switch -c day18-source
# One harmless commit on the source branch, pushed.
Set-Content -Path day18-target-test.md -Value "Day 18 target-branch policy test"; git add day18-target-test.md; git commit -m "Day 18: policy target test"; git push -u origin day18-source
# Required policy on day18-target ONLY: 1 approver, the PR author's own vote doesn't count.
$env:POLICY_ID = az repos policy approver-count create --repository-id $env:REPO_ID --branch day18-target --blocking true --enabled true --minimum-approver-count 1 --creator-vote-counts false --allow-downvotes false --reset-on-source-push true --query id -o tsv
# Policies on each branch: expect one row for day18-target and nothing for day18-source.
az repos policy list --repository-id $env:REPO_ID --branch day18-target --query "[].{id:id, type:type.displayName, blocking:isBlocking}" -o table; az repos policy list --repository-id $env:REPO_ID --branch day18-source -o table
# Open the PR source -> target and list the policy evaluations attached to it.
$env:PR_ID = az repos pr create --source-branch day18-source --target-branch day18-target --title "Day 18 policy target test" --description "Policy lives on the target branch" --query pullRequestId -o tsv; az repos pr policy list --id $env:PR_ID --query "[].{policy:configuration.type.displayName, status:status}" -o table
```

**Ubuntu (bash)**
```bash
# Create two test branches from main: day18-target (gets the policy) and day18-source (has none).
git switch main && git pull && git push origin main:refs/heads/day18-target && git switch -c day18-source
# One harmless commit on the source branch, pushed.
echo "Day 18 target-branch policy test" > day18-target-test.md && git add day18-target-test.md && git commit -m "Day 18: policy target test" && git push -u origin day18-source
# Required policy on day18-target ONLY: 1 approver, the PR author's own vote doesn't count.
export POLICY_ID=$(az repos policy approver-count create --repository-id "$REPO_ID" --branch day18-target --blocking true --enabled true --minimum-approver-count 1 --creator-vote-counts false --allow-downvotes false --reset-on-source-push true --query id -o tsv)
# Policies on each branch: expect one row for day18-target and nothing for day18-source.
az repos policy list --repository-id "$REPO_ID" --branch day18-target --query "[].{id:id, type:type.displayName, blocking:isBlocking}" -o table; az repos policy list --repository-id "$REPO_ID" --branch day18-source -o table
# Open the PR source -> target and list the policy evaluations attached to it.
export PR_ID=$(az repos pr create --source-branch day18-source --target-branch day18-target --title "Day 18 policy target test" --description "Policy lives on the target branch" --query pullRequestId -o tsv); az repos pr policy list --id "$PR_ID" --query "[].{policy:configuration.type.displayName, status:status}" -o table
```

**Works in both**
```bash
# Direct push to day18-target from the source branch: expect rejection (TF402455, the branch requires a pull request).
git push origin day18-source:day18-target
```

**Expected result:**
- `Minimum number of reviewers  True` for `day18-target`, nothing for `day18-source`.
- The PR shows `Minimum number of reviewers  queued` (or `rejected`), so it's blocked until someone **other than you** approves (`--creator-vote-counts false`).
- The direct push fails with `TF402455: Pushes to this branch are not permitted; you must use a pull request to update this branch`.
**Portal path:** **Repos → Branches → day18-target → ⋯ → Branch policies**; **Repos → Pull requests → Day 18 policy target test** (*Required* section).
**Common errors:** the direct push **succeeds**: your account has *Bypass policies when pushing* (**Project settings → Repositories → az401-lab → Security**). `policy already exists`: a policy for that branch exists from an earlier attempt; list it and reuse its ID.

#### Verify Lab A

**PowerShell**
```powershell
# Service connection: WIF scheme, Entra issuer type, ready.
az devops service-endpoint show --id $env:SC_ID --query "{name:name, scheme:authorization.scheme, issuerType:authorization.parameters.workloadIdentityFederationIssuerType, ready:isReady}" -o table
# Pipeline run result, policy on the target branch and the PR's state.
az pipelines runs show --id $env:RUN_ID --query "{status:status, result:result}" -o table; az repos policy show --id $env:POLICY_ID --query "{type:type.displayName, branch:settings.scope[0].refName}" -o table; az repos pr show --id $env:PR_ID --query "{status:status, mergeStatus:mergeStatus}" -o table
```

**Ubuntu (bash)**
```bash
# Service connection: WIF scheme, Entra issuer type, ready.
az devops service-endpoint show --id "$SC_ID" --query "{name:name, scheme:authorization.scheme, issuerType:authorization.parameters.workloadIdentityFederationIssuerType, ready:isReady}" -o table
# Pipeline run result, policy on the target branch and the PR's state.
az pipelines runs show --id "$RUN_ID" --query "{status:status, result:result}" -o table; az repos policy show --id "$POLICY_ID" --query "{type:type.displayName, branch:settings.scope[0].refName}" -o table; az repos pr show --id "$PR_ID" --query "{status:status, mergeStatus:mergeStatus}" -o table
```

**Expected result:** `WorkloadIdentityFederation  EntraID  True`; `completed  succeeded`; `Minimum number of reviewers  refs/heads/day18-target`; PR `active`.

#### Cleanup Lab A (removes only what Lab A created)

Nothing pre-existing is touched: the Day 1 repo, `main`, your Day 4 policies on `main` and every other service connection stay. Each command targets an ID or name captured in this lab.

**PowerShell**
```powershell
# 1) Abandon the test PR (abandoned PRs can't merge and stop policy evaluation).
az repos pr update --id $env:PR_ID --status abandoned --query status -o tsv
# 2) Delete only the approver policy created in Step A5 (by its ID), so day18-target can be deleted.
az repos policy delete --id $env:POLICY_ID --yes
# 3) Delete the three day18 branches this lab pushed (main is untouched).
git push origin --delete day18-target day18-source $env:BRANCH
# 4) Delete the pipeline definition created in Step A4 (its runs go with it).
az pipelines delete --id $env:PIPE_ID --yes
# 5) Delete the service connection created in Step A1 (by ID, not by name pattern).
az devops service-endpoint delete --id $env:SC_ID --yes
# 6) Remove the ADO federated credential from the lab identity (Lab 0 cleanup deletes the identity itself).
az identity federated-credential delete --name fic-ado-d18 --identity-name $env:UAMI --resource-group $env:RG --yes
# 7) Remove the local clone (your copy only; the remote repo is unchanged apart from the deleted day18 branches).
Set-Location $env:WORK; Remove-Item -Recurse -Force ado
```

**Ubuntu (bash)**
```bash
# 1) Abandon the test PR (abandoned PRs can't merge and stop policy evaluation).
az repos pr update --id "$PR_ID" --status abandoned --query status -o tsv
# 2) Delete only the approver policy created in Step A5 (by its ID), so day18-target can be deleted.
az repos policy delete --id "$POLICY_ID" --yes
# 3) Delete the three day18 branches this lab pushed (main is untouched).
git push origin --delete day18-target day18-source "$BRANCH"
# 4) Delete the pipeline definition created in Step A4 (its runs go with it).
az pipelines delete --id "$PIPE_ID" --yes
# 5) Delete the service connection created in Step A1 (by ID, not by name pattern).
az devops service-endpoint delete --id "$SC_ID" --yes
# 6) Remove the ADO federated credential from the lab identity (Lab 0 cleanup deletes the identity itself).
az identity federated-credential delete --name fic-ado-d18 --identity-name "$UAMI" --resource-group "$RG" --yes
# 7) Remove the local clone (your copy only; the remote repo is unchanged apart from the deleted day18 branches).
cd "$WORK" && rm -rf ado
```

**Expected result:** `abandoned`, no errors, and `az devops service-endpoint list --query "[?name=='sc-az401-d18-wif']"` returns `[]` ([az repos pr](https://learn.microsoft.com/en-us/cli/azure/repos/pr?view=azure-cli-latest), [az pipelines](https://learn.microsoft.com/en-us/cli/azure/pipelines?view=azure-cli-latest), [az devops service-endpoint](https://learn.microsoft.com/en-us/cli/azure/devops/service-endpoint?view=azure-cli-latest)).
**Low-cost notes:** one ~1-minute hosted run (free tier). Service connections, policies and branches cost nothing; you delete them so the project stays tidy for Day 19.

---

### Lab B: GitHub: re-drill the OIDC environment subject (and break it on purpose), ruleset layering and `AB#` (25 min, ₹0)

#### Lab B prerequisites

**Accounts and plans**

| Item | Needed for |
|---|---|
| Lab 0 done (`CLIENT_ID`, `SUB_ID`, `TENANT_ID`, `RG`, `UAMI` set) | The FIC and the workflow variables |
| GitHub Free/Pro account `vijayraavi` and **public** repo `vijayraavi/az401-lab-app` (Day 1) | Environments with branch rules, rulesets and free standard runners on a public repo ([manage environments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments), [about rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets)) |
| Optional (Step B6): the Day 1 **Azure Boards app** connection between `az401-lab` and `az401-lab-app` | `AB#` linking test |

**Tools and minimum versions**

| Tool | Minimum | Why |
|---|---|---|
| GitHub CLI `gh` | 2.60+ (`gh ruleset check` needs 2.40+) | `gh api`, `gh variable`, `gh run`, `gh ruleset` ([gh ruleset check](https://cli.github.com/manual/gh_ruleset_check)) |
| Git | 2.40+ | Push the workflow branch |
| Azure CLI | 2.92.0+ | The FIC |
| VS Code (`code`) | any | Edit the workflow |

**Required roles and permissions:** repo **Admin** on `az401-lab-app` (you're the owner) for environments, variables and rulesets ([available rules](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets)); `gh` token scopes `repo` and `workflow` (pushing a workflow file needs `workflow`); Azure **Managed Identity Contributor** (or Owner) on `rg-az401-day18`.

**Sign-in and defaults:** `gh auth status` must show `vijayraavi` with `repo` and `workflow`; `az login` as in Lab 0.

**Environment variables (Lab B)**

| PowerShell / bash | Value |
|---|---|
| `$env:GH_REPO` / `GH_REPO` | `vijayraavi/az401-lab-app` |
| `$env:GH_ENV` / `GH_ENV` | `day18-prod` |
| `$env:BRANCH` / `BRANCH` | `day18-redrill` |
| Set by the steps | `PREFIX`, `RS_ONE`, `RS_TWO`, `GH_PR`, optional `WI` |

**Earlier labs this depends on:** Day 1 (repo, `main-traceability` ruleset on `main`), Day 10/12 (immutable subject prefix, `azure/login@v3`), Lab 0. If one of your rulesets targets **all** branches, add yourself as a bypass actor or the `day18-redrill` push is rejected.

**Verify prerequisites**

**PowerShell**
```powershell
# Lab B variables (Lab 0's WORK/RG/UAMI/CLIENT_ID must still be set in this shell).
$env:GH_REPO = "vijayraavi/az401-lab-app"; $env:GH_ENV = "day18-prod"; $env:BRANCH = "day18-redrill"
# Tool versions and GitHub sign-in (look for the repo and workflow scopes).
gh --version; git --version; gh auth status
# Repo must be PUBLIC; createdAt after 15 Jul 2026 means immutable OIDC subjects.
gh repo view $env:GH_REPO --json visibility,createdAt
# Existing rulesets and environments (expect main-traceability and no day18-* names).
gh api "repos/$env:GH_REPO/rulesets" --jq '.[] | {id, name, enforcement}'; gh api "repos/$env:GH_REPO/environments" --jq '.environments[].name'
# Lab 0 identity is still there (expect its client ID).
"CLIENT_ID=$env:CLIENT_ID"
```

**Ubuntu (bash)**
```bash
# Lab B variables (Lab 0's WORK/RG/UAMI/CLIENT_ID must still be set in this shell).
export GH_REPO=vijayraavi/az401-lab-app GH_ENV=day18-prod BRANCH=day18-redrill
# Tool versions and GitHub sign-in (look for the repo and workflow scopes).
gh --version; git --version; gh auth status
# Repo must be PUBLIC; createdAt after 15 Jul 2026 means immutable OIDC subjects.
gh repo view "$GH_REPO" --json visibility,createdAt
# Existing rulesets and environments (expect main-traceability and no day18-* names).
gh api "repos/$GH_REPO/rulesets" --jq '.[] | {id, name, enforcement}'; gh api "repos/$GH_REPO/environments" --jq '.environments[].name'
# Lab 0 identity is still there (expect its client ID).
echo "CLIENT_ID=$CLIENT_ID"
```

**Expected result:** `"visibility":"PUBLIC"`, `createdAt` `2026-11-26…`; one ruleset `main-traceability`; environments without any `day18-*` name (read on 11 Dec 2026: only `copilot`). If `day18-prod` already exists, pick another name so cleanup doesn't delete something older.

#### Step B1: Environment `day18-prod` that only `day18-redrill` may deploy from

**Goal:** environment `day18-prod` with a custom deployment-branch rule for `day18-redrill`.
**Why:** *Design and implement checks and approvals by using YAML-based environments* and *secretless authentication*: an environment-scoped OIDC subject is only as strong as the environment's protection rules; branch rules stop other branches from using that subject ([manage environments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments), [REST: environments](https://docs.github.com/en/rest/deployments/environments)).

**PowerShell**
```powershell
# Create the environment with custom deployment-branch rules switched on (nested fields use key[subkey]=value).
gh api -X PUT "repos/$env:GH_REPO/environments/$env:GH_ENV" -F "deployment_branch_policy[protected_branches]=false" -F "deployment_branch_policy[custom_branch_policies]=true" --jq '{name, deployment_branch_policy}'
# Allow only the lab branch to deploy to it.
gh api -X POST "repos/$env:GH_REPO/environments/$env:GH_ENV/deployment-branch-policies" -f name=$env:BRANCH -f type=branch --jq '{name, type}'
```

**Ubuntu (bash)**
```bash
# Create the environment with custom deployment-branch rules switched on (nested fields use key[subkey]=value).
gh api -X PUT "repos/$GH_REPO/environments/$GH_ENV" -F "deployment_branch_policy[protected_branches]=false" -F "deployment_branch_policy[custom_branch_policies]=true" --jq '{name, deployment_branch_policy}'
# Allow only the lab branch to deploy to it.
gh api -X POST "repos/$GH_REPO/environments/$GH_ENV/deployment-branch-policies" -f name="$BRANCH" -f type=branch --jq '{name, type}'
```

**Expected result:** `{"name":"day18-prod","deployment_branch_policy":{"protected_branches":false,"custom_branch_policies":true}}`, then `{"name":"day18-redrill","type":"branch"}`.
**Portal path:** **Repo → Settings → Environments → day18-prod** (*Deployment branches and tags: Selected branches*).
**Common errors:** `422` on the second call = custom branch policies aren't switched on; rerun the first call.

#### Step B2: Build the subject from the API (never by hand) and create the FIC

**Goal:** a FIC whose subject is `repo:vijayraavi@11045643/az401-lab-app@1473385359:environment:day18-prod`.
**Why:** *Implement and manage secretless authentication in GitHub Actions*: a job that references an environment gets `…:environment:<name>`; repos created after **15 July 2026** use the immutable `OWNER@ID/REPO@ID` prefix, so read it from `GET /repos/{owner}/{repo}/actions/oidc/customization/sub` instead of typing `repo:vijayraavi/az401-lab-app` ([GitHub OIDC reference](https://docs.github.com/en/actions/reference/security/oidc), [REST: OIDC](https://docs.github.com/en/rest/actions/oidc)).

**PowerShell**
```powershell
# Read the repo's subject prefix (immutable format) and append the environment suffix.
$env:PREFIX = gh api "repos/$env:GH_REPO/actions/oidc/customization/sub" --jq .sub_claim_prefix; $subject = "$($env:PREFIX):environment:$($env:GH_ENV)"; $subject
# FIC on the Lab 0 identity: GitHub issuer, exact subject, token-exchange audience.
az identity federated-credential create --name fic-gh-d18-prod --identity-name $env:UAMI --resource-group $env:RG --issuer https://token.actions.githubusercontent.com --subject $subject --audiences api://AzureADTokenExchange --query "{name:name, subject:subject}" -o table
# Identifiers (not secrets) as repository variables with day-specific names, so earlier days' variables aren't overwritten.
gh variable set D18_CLIENT_ID --repo $env:GH_REPO --body $env:CLIENT_ID; gh variable set D18_TENANT_ID --repo $env:GH_REPO --body $env:TENANT_ID; gh variable set D18_SUB_ID --repo $env:GH_REPO --body $env:SUB_ID
```

**Ubuntu (bash)**
```bash
# Read the repo's subject prefix (immutable format) and append the environment suffix.
export PREFIX=$(gh api "repos/$GH_REPO/actions/oidc/customization/sub" --jq .sub_claim_prefix); SUBJECT="$PREFIX:environment:$GH_ENV"; echo "$SUBJECT"
# FIC on the Lab 0 identity: GitHub issuer, exact subject, token-exchange audience.
az identity federated-credential create --name fic-gh-d18-prod --identity-name "$UAMI" --resource-group "$RG" --issuer https://token.actions.githubusercontent.com --subject "$SUBJECT" --audiences api://AzureADTokenExchange --query "{name:name, subject:subject}" -o table
# Identifiers (not secrets) as repository variables with day-specific names, so earlier days' variables aren't overwritten.
gh variable set D18_CLIENT_ID --repo "$GH_REPO" --body "$CLIENT_ID"; gh variable set D18_TENANT_ID --repo "$GH_REPO" --body "$TENANT_ID"; gh variable set D18_SUB_ID --repo "$GH_REPO" --body "$SUB_ID"
```

**Expected result:** `repo:vijayraavi@11045643/az401-lab-app@1473385359:environment:day18-prod`, then one FIC row with that subject, then three `✓ Created variable …` lines ([gh variable set](https://cli.github.com/manual/gh_variable_set)).
**Portal path:** **Managed Identities → id-az401-d18 → Federated credentials** (now two: `fic-ado-d18` from Lab A, if you ran it, and `fic-gh-d18-prod`); **Repo → Settings → Secrets and variables → Actions → Variables**.
**Common errors:** a prefix of `repo:vijayraavi/az401-lab-app` means the repo uses the old name-based format; use what the API returns, not this lesson's text.

#### Step B3: A workflow with one job **with** the environment and one **without**

**Goal:** `.github/workflows/day18-oidc.yml` on `day18-redrill`: job 1 signs in; job 2 has no environment, so its subject is `…:ref:refs/heads/day18-redrill`, which has no FIC, so its sign-in must fail with `AADSTS700213`.
**Why:** this is the exact exam trap: the subject changes when `environment:` is present ([GitHub OIDC reference](https://docs.github.com/en/actions/reference/security/oidc), [azure/login](https://github.com/Azure/login)). `permissions: id-token: write` is required to request the token, and setting any permission sets the unlisted ones to `none` ([workflow syntax: permissions](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax)).

**PowerShell**
```powershell
# Clone the GitHub repo into the work folder and create the lab branch.
Set-Location $env:WORK; gh repo clone $env:GH_REPO gh; Set-Location gh; git switch -c $env:BRANCH
# Create the workflows folder and open the file in VS Code; paste the YAML below and save.
New-Item -ItemType Directory -Force -Path .github/workflows | Out-Null; code .github/workflows/day18-oidc.yml
```

**Ubuntu (bash)**
```bash
# Clone the GitHub repo into the work folder and create the lab branch.
cd "$WORK" && gh repo clone "$GH_REPO" gh && cd gh && git switch -c "$BRANCH"
# Create the workflows folder and open the file in VS Code; paste the YAML below and save.
mkdir -p .github/workflows && code .github/workflows/day18-oidc.yml
```

```yaml
# Day 18: verify-the-miss. Same identity, two jobs, two different OIDC subjects.
name: day18-oidc

# Run on pushes to the lab branch that change this file.
on:
  push:
    branches: [day18-redrill]
    paths: ['.github/workflows/day18-oidc.yml']

# Default for every job: no GITHUB_TOKEN permissions.
permissions: {}

jobs:
  # 1) Uses the environment, so sub = <prefix>:environment:day18-prod (matches the FIC).
  with-environment:
    runs-on: ubuntu-latest
    environment: day18-prod
    permissions:
      # Required to request the OIDC token.
      id-token: write
    steps:
      # Print only the claims Entra checks (never the token).
      - name: Show sub claim
        run: |
          TOKEN=$(curl -sf -H "Authorization: bearer $ACTIONS_ID_TOKEN_REQUEST_TOKEN" "$ACTIONS_ID_TOKEN_REQUEST_URL&audience=api://AzureADTokenExchange" | jq -r .value)
          echo "$TOKEN" | python3 -c "import sys,base64,json; p=sys.stdin.read().strip().split('.')[1]; p+='='*(-len(p)%4); c=json.loads(base64.urlsafe_b64decode(p)); print(json.dumps({k:c.get(k) for k in ['sub','environment','ref']}, indent=2))"
      # Exchange the GitHub token for an Azure token (no secret).
      - name: Azure login (OIDC)
        uses: azure/login@v3
        with:
          client-id: ${{ vars.D18_CLIENT_ID }}
          tenant-id: ${{ vars.D18_TENANT_ID }}
          subscription-id: ${{ vars.D18_SUB_ID }}
      # Reader can read the lab group.
      - name: Read the lab group
        run: az group show --name rg-az401-day18 --query "{name:name, location:location}" -o table

  # 2) No environment, so sub = <prefix>:ref:refs/heads/day18-redrill (no FIC) -> AADSTS700213 expected.
  without-environment:
    runs-on: ubuntu-latest
    permissions:
      # Same OIDC permission; the only difference is the missing environment.
      id-token: write
    steps:
      # Print the claims: sub ends in :ref:refs/heads/day18-redrill here.
      - name: Show sub claim
        run: |
          TOKEN=$(curl -sf -H "Authorization: bearer $ACTIONS_ID_TOKEN_REQUEST_TOKEN" "$ACTIONS_ID_TOKEN_REQUEST_URL&audience=api://AzureADTokenExchange" | jq -r .value)
          echo "$TOKEN" | python3 -c "import sys,base64,json; p=sys.stdin.read().strip().split('.')[1]; p+='='*(-len(p)%4); c=json.loads(base64.urlsafe_b64decode(p)); print(json.dumps({k:c.get(k) for k in ['sub','environment','ref']}, indent=2))"
      # Expected to fail; continue-on-error keeps the job green so the next step can assert the failure.
      - name: Azure login (OIDC, expected to fail)
        id: login
        continue-on-error: true
        uses: azure/login@v3
        with:
          client-id: ${{ vars.D18_CLIENT_ID }}
          tenant-id: ${{ vars.D18_TENANT_ID }}
          subscription-id: ${{ vars.D18_SUB_ID }}
      # Pass the outcome through env (not inline ${{ }} in the script).
      - name: Assert the subject mismatch
        env:
          OUTCOME: ${{ steps.login.outcome }}
        run: |
          if [ "$OUTCOME" = "failure" ]; then
            echo "As expected: the ref subject has no federated credential (AADSTS700213)."
          else
            echo "::error::Login succeeded without an environment; a broader FIC exists on this identity."
            exit 1
          fi
```

**PowerShell**
```powershell
# Commit and push the lab branch; the push triggers the workflow.
git add .github/workflows/day18-oidc.yml; git commit -m "Day 18: OIDC subject re-drill"; git push -u origin $env:BRANCH
# Wait for the run to register, then follow it to completion.
Start-Sleep -Seconds 10; gh run watch (gh run list --repo $env:GH_REPO --branch $env:BRANCH --workflow day18-oidc.yml --limit 1 --json databaseId --jq '.[0].databaseId') --repo $env:GH_REPO --exit-status
```

**Ubuntu (bash)**
```bash
# Commit and push the lab branch; the push triggers the workflow.
git add .github/workflows/day18-oidc.yml && git commit -m "Day 18: OIDC subject re-drill" && git push -u origin "$BRANCH"
# Wait for the run to register, then follow it to completion.
sleep 10; gh run watch "$(gh run list --repo "$GH_REPO" --branch "$BRANCH" --workflow day18-oidc.yml --limit 1 --json databaseId --jq '.[0].databaseId')" --repo "$GH_REPO" --exit-status
```

**Expected result:** both jobs green. Job 1 prints `"sub": "repo:vijayraavi@11045643/az401-lab-app@1473385359:environment:day18-prod"` and the group. Job 2 prints `"sub": "repo:vijayraavi@11045643/az401-lab-app@1473385359:ref:refs/heads/day18-redrill"`, its login step shows a failure annotation containing **`AADSTS700213`**, and the assert step prints *As expected…*.
**Portal path:** **Repo → Actions → day18-oidc → run**; the **Deployments** sidebar shows `day18-prod`.
**Common errors:**
- Job 1 fails with `AADSTS700213`: the FIC subject doesn't match the printed `sub`; compare them character by character.
- `Branch "day18-redrill" is not allowed to deploy to day18-prod`: the branch-policy name in Step B1 differs from the branch.
- The push is rejected with `GH013`: a ruleset covers all branches; add a bypass or exclude `day18-*`.

#### Step B4: Prove the ruleset rule "strictest wins" without creating the branch

**Goal:** two active rulesets on `day18-target`: one requires **1** approval, the other **2**. The API shows both rules apply, and the effective requirement is **2**.
**Why:** *Implement branch merging restrictions by using branch policies and branch protection rules*: "If the same rule is defined in different ways across the aggregated rulesets, the most restrictive version of the rule applies" ([about rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets)). **Get rules for a branch** returns every active rule for a branch name, and "the branch does not need to exist" ([REST: rules](https://docs.github.com/en/rest/repos/rules)).

**PowerShell**
```powershell
# Ruleset JSON template: PR rule on refs/heads/day18-target only, approvals set per file. @'...'@ keeps it literal.
$tpl = @'
{ "name": "NAME", "target": "branch", "enforcement": "active", "bypass_actors": [],
  "conditions": { "ref_name": { "include": ["refs/heads/day18-target"], "exclude": [] } },
  "rules": [ { "type": "pull_request", "parameters": { "required_approving_review_count": COUNT, "dismiss_stale_reviews_on_push": false, "require_code_owner_review": false, "require_last_push_approval": false, "required_review_thread_resolution": false } } ] }
'@
# Write the two files (1 approval and 2 approvals).
$tpl.Replace("NAME", "day18-rs-one").Replace("COUNT", "1") | Set-Content "$env:WORK/rs-one.json" -Encoding utf8; $tpl.Replace("NAME", "day18-rs-two").Replace("COUNT", "2") | Set-Content "$env:WORK/rs-two.json" -Encoding utf8
# Create both rulesets and keep their IDs for cleanup.
$env:RS_ONE = gh api --method POST "repos/$env:GH_REPO/rulesets" --input "$env:WORK/rs-one.json" --jq .id; $env:RS_TWO = gh api --method POST "repos/$env:GH_REPO/rulesets" --input "$env:WORK/rs-two.json" --jq .id; "RS_ONE=$env:RS_ONE RS_TWO=$env:RS_TWO"
# Every active rule that would apply to day18-target (the branch doesn't exist): expect two pull_request rules, counts 1 and 2.
gh api "repos/$env:GH_REPO/rules/branches/day18-target" --jq '.[] | {type, ruleset_id, approvals: .parameters.required_approving_review_count}'
# The same view from the CLI.
gh ruleset check day18-target --repo $env:GH_REPO
```

**Ubuntu (bash)**
```bash
# Write the two ruleset files (PR rule on refs/heads/day18-target only; 1 and 2 approvals).
for spec in "one 1" "two 2"; do set -- $spec; cat > "$WORK/rs-$1.json" <<JSON
{ "name": "day18-rs-$1", "target": "branch", "enforcement": "active", "bypass_actors": [],
  "conditions": { "ref_name": { "include": ["refs/heads/day18-target"], "exclude": [] } },
  "rules": [ { "type": "pull_request", "parameters": { "required_approving_review_count": $2, "dismiss_stale_reviews_on_push": false, "require_code_owner_review": false, "require_last_push_approval": false, "required_review_thread_resolution": false } } ] }
JSON
done
# Create both rulesets and keep their IDs for cleanup.
export RS_ONE=$(gh api --method POST "repos/$GH_REPO/rulesets" --input "$WORK/rs-one.json" --jq .id) RS_TWO=$(gh api --method POST "repos/$GH_REPO/rulesets" --input "$WORK/rs-two.json" --jq .id); echo "RS_ONE=$RS_ONE RS_TWO=$RS_TWO"
# Every active rule that would apply to day18-target (the branch doesn't exist): expect two pull_request rules, counts 1 and 2.
gh api "repos/$GH_REPO/rules/branches/day18-target" --jq '.[] | {type, ruleset_id, approvals: .parameters.required_approving_review_count}'
# The same view from the CLI.
gh ruleset check day18-target --repo "$GH_REPO"
```

**Expected result:** two numeric IDs; two JSON lines `{"type":"pull_request","ruleset_id":<RS_ONE>,"approvals":1}` and `…<RS_TWO>…,"approvals":2}`; `gh ruleset check` lists both rulesets. **Exam answer:** a PR into `day18-target` would need **2** approvals (the most restrictive value), not 1 and not 3.
**Portal path:** **Repo → Settings → Rules → Rulesets** (both *Active*); **Insights → Rule insights** later shows evaluations.
**Common errors:** `422 Validation Failed` = a missing required `pull_request` parameter; compare with the [REST: rules](https://docs.github.com/en/rest/repos/rules) schema. `404` = not an admin on the repo.

#### Step B5: Contrast with Azure Repos in one line (no commands)

| Question | Azure Repos | GitHub |
|---|---|---|
| Two "minimum reviewers" settings on the same branch? | A branch has **one** policy of each type; the policy on the **target** branch of the PR applies (Lab A) | Rules from all matching rulesets **aggregate**; the most restrictive wins (Step B4) |
| Who can skip it? | *Bypass policies when completing pull requests / when pushing* permissions | Ruleset **bypass list** (roles, teams, apps); classic branch protection doesn't apply to admins unless you enforce it |

Sources: [branch policies](https://learn.microsoft.com/en-us/azure/devops/repos/git/branch-policies?view=azure-devops), [about rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets), [about protected branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches).

#### Step B6 (optional, needs the Day 1 Boards connection): `AB#` in the PR **title** vs the **description**

**Goal:** a PR whose title contains `AB#<id>` creates **no** link; adding `AB#<id>` to the **description** creates the link.
**Why:** *Design traceability, including repositories, bugs, and quality*: "Using AB#ID in a comment or in a pull request title doesn't create a link on the work item" ([link GitHub to Boards](https://learn.microsoft.com/en-us/azure/devops/boards/github/link-to-from-github?view=azure-devops)).

**PowerShell**
```powershell
# A throwaway work item in the Day 1 project (Lab A's az devops defaults must be set).
$env:WI = az boards work-item create --title "Day 18 AB# title test" --type "User Story" --query id -o tsv; "WI=$env:WI"
# PR from day18-redrill into main with AB# ONLY in the title; the body has no link.
gh pr create --repo $env:GH_REPO --base main --head $env:BRANCH --title "Day 18 test AB#$($env:WI)" --body "No link in the description yet"
# Keep the PR number for the next commands and cleanup.
$env:GH_PR = gh pr view $env:BRANCH --repo $env:GH_REPO --json number --jq .number; "GH_PR=$env:GH_PR"
# After about a minute: relations on the work item (expect none for this PR).
Start-Sleep -Seconds 60; az boards work-item relation show --id $env:WI --query "relations[].attributes.name" -o tsv
# Put AB# in the description through REST (not gh pr edit), wait, and check again (expect "GitHub Pull Request").
gh api --method PATCH "repos/$env:GH_REPO/pulls/$env:GH_PR" -f "body=Related to AB#$($env:WI)" --jq .body; Start-Sleep -Seconds 60; az boards work-item relation show --id $env:WI --query "relations[].attributes.name" -o tsv
```

**Ubuntu (bash)**
```bash
# A throwaway work item in the Day 1 project (Lab A's az devops defaults must be set).
export WI=$(az boards work-item create --title "Day 18 AB# title test" --type "User Story" --query id -o tsv); echo "WI=$WI"
# PR from day18-redrill into main with AB# ONLY in the title; the body has no link.
gh pr create --repo "$GH_REPO" --base main --head "$BRANCH" --title "Day 18 test AB#$WI" --body "No link in the description yet"
# Keep the PR number for the next commands and cleanup.
export GH_PR=$(gh pr view "$BRANCH" --repo "$GH_REPO" --json number --jq .number); echo "GH_PR=$GH_PR"
# After about a minute: relations on the work item (expect none for this PR).
sleep 60; az boards work-item relation show --id "$WI" --query "relations[].attributes.name" -o tsv
# Put AB# in the description through REST (not gh pr edit), wait, and check again (expect "GitHub Pull Request").
gh api --method PATCH "repos/$GH_REPO/pulls/$GH_PR" -f "body=Related to AB#$WI" --jq .body; sleep 60; az boards work-item relation show --id "$WI" --query "relations[].attributes.name" -o tsv
```

**Expected result:** first relation check prints nothing; the second prints `GitHub Pull Request` ([az boards work-item relation](https://learn.microsoft.com/en-us/cli/azure/boards/work-item/relation?view=azure-cli-latest)). In the portal: **Boards → work item → Development** shows the PR only after the description change. You won't merge, so `Fixes`/state transitions never happen (they need a merge to the default branch).
**Common errors:** no link even after the body change: the Boards connection doesn't include `az401-lab-app`, or the Azure Boards app lost access (**Project settings → GitHub connections**) ([connect to GitHub](https://learn.microsoft.com/en-us/azure/devops/boards/github/connect-to-github?view=azure-devops)). `relation show` errors: update the `azure-devops` extension.

#### Verify Lab B

**PowerShell**
```powershell
# Latest day18-oidc run: expect conclusion success (job 2 passes because it asserted the failure).
gh run list --repo $env:GH_REPO --workflow day18-oidc.yml --limit 1 --json conclusion,headBranch
# FICs on the identity created by this lab (expect fic-gh-d18-prod, plus fic-ado-d18 if Lab A cleanup hasn't run).
az identity federated-credential list --identity-name $env:UAMI --resource-group $env:RG --query "[].{name:name, subject:subject}" -o table
# Effective approvals required for day18-target (expect 2).
gh api "repos/$env:GH_REPO/rules/branches/day18-target" --jq '[.[] | .parameters.required_approving_review_count] | max'
```

**Ubuntu (bash)**
```bash
# Latest day18-oidc run: expect conclusion success (job 2 passes because it asserted the failure).
gh run list --repo "$GH_REPO" --workflow day18-oidc.yml --limit 1 --json conclusion,headBranch
# FICs on the identity created by this lab (expect fic-gh-d18-prod, plus fic-ado-d18 if Lab A cleanup hasn't run).
az identity federated-credential list --identity-name "$UAMI" --resource-group "$RG" --query "[].{name:name, subject:subject}" -o table
# Effective approvals required for day18-target (expect 2).
gh api "repos/$GH_REPO/rules/branches/day18-target" --jq '[.[] | .parameters.required_approving_review_count] | max'
```

**Expected result:** `[{"conclusion":"success","headBranch":"day18-redrill"}]`; the FIC list; `2`.

#### Cleanup Lab B (removes only what Lab B created)

`main`, the Day 1 `main-traceability` ruleset, the `copilot` environment and every earlier variable stay. Each delete uses an ID or a `day18`/`D18_` name created here.

**PowerShell**
```powershell
# 1) Optional Step B6: close the test PR without merging (and delete nothing else), then delete the throwaway work item.
if ($env:GH_PR) { gh pr close $env:GH_PR --repo $env:GH_REPO }; if ($env:WI) { az boards work-item delete --id $env:WI --yes }
# 2) Delete the two rulesets by the IDs captured in Step B4.
gh api --method DELETE "repos/$env:GH_REPO/rulesets/$env:RS_ONE"; gh api --method DELETE "repos/$env:GH_REPO/rulesets/$env:RS_TWO"
# 3) Delete the lab branch on GitHub (the workflow file only ever existed on this branch).
git push origin --delete $env:BRANCH
# 4) Delete the day18-prod environment (its deployment-branch rule and deployment history go with it).
gh api --method DELETE "repos/$env:GH_REPO/environments/$env:GH_ENV"
# 5) Delete the three D18_ repository variables.
gh variable delete D18_CLIENT_ID --repo $env:GH_REPO; gh variable delete D18_TENANT_ID --repo $env:GH_REPO; gh variable delete D18_SUB_ID --repo $env:GH_REPO
# 6) Remove the GitHub FIC from the lab identity (Lab 0 cleanup deletes the identity itself).
az identity federated-credential delete --name fic-gh-d18-prod --identity-name $env:UAMI --resource-group $env:RG --yes
# 7) Remove the local clone and the ruleset JSON files (local copies only).
Set-Location $env:WORK; Remove-Item -Recurse -Force gh, rs-one.json, rs-two.json
```

**Ubuntu (bash)**
```bash
# 1) Optional Step B6: close the test PR without merging (and delete nothing else), then delete the throwaway work item.
[ -n "${GH_PR:-}" ] && gh pr close "$GH_PR" --repo "$GH_REPO"; [ -n "${WI:-}" ] && az boards work-item delete --id "$WI" --yes
# 2) Delete the two rulesets by the IDs captured in Step B4.
gh api --method DELETE "repos/$GH_REPO/rulesets/$RS_ONE"; gh api --method DELETE "repos/$GH_REPO/rulesets/$RS_TWO"
# 3) Delete the lab branch on GitHub (the workflow file only ever existed on this branch).
git push origin --delete "$BRANCH"
# 4) Delete the day18-prod environment (its deployment-branch rule and deployment history go with it).
gh api --method DELETE "repos/$GH_REPO/environments/$GH_ENV"
# 5) Delete the three D18_ repository variables.
gh variable delete D18_CLIENT_ID --repo "$GH_REPO"; gh variable delete D18_TENANT_ID --repo "$GH_REPO"; gh variable delete D18_SUB_ID --repo "$GH_REPO"
# 6) Remove the GitHub FIC from the lab identity (Lab 0 cleanup deletes the identity itself).
az identity federated-credential delete --name fic-gh-d18-prod --identity-name "$UAMI" --resource-group "$RG" --yes
# 7) Remove the local clone and the ruleset JSON files (local copies only).
cd "$WORK" && rm -rf gh rs-one.json rs-two.json
```

**Expected result:** no errors; `gh api "repos/<repo>/rulesets" --jq '.[].name'` shows only `main-traceability`, and the environments list no longer has `day18-prod` ([REST: environments](https://docs.github.com/en/rest/deployments/environments), [REST: rules](https://docs.github.com/en/rest/repos/rules), [gh variable delete](https://cli.github.com/manual/gh_variable_delete)). The workflow run history stays in the Actions tab (harmless; delete it from the UI if you want).
**Low-cost notes:** two ~20-second jobs on free standard runners in a public repo; rulesets, environments and variables are free.

---

### Lab C: KQL flaky-run re-drill on the free demo workspace (10 min, ₹0)

Three queries, all **run successfully on 11 Dec 2026** against Microsoft's demo workspace while this lesson was written. F1 and F2 use a `datatable` stand-in for the pipeline/test tables you built on Day 15; F3 queries real `AppDependencies` telemetry.

#### Lab C prerequisites

**Accounts and plans:** none; the demo workspace accepts the public API key `DEMO_KEY` ([API access and authentication](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/api/access-api)).
**Tools and minimum versions:** PowerShell 7.4+ (`Invoke-RestMethod`) or bash with curl 8+ and jq 1.6+; VS Code.
**Required roles and permissions:** none.
**Sign-in and defaults:** none. Endpoint `https://api.loganalytics.azure.com/v1/workspaces/DEMO_WORKSPACE/query`, header `X-Api-Key: DEMO_KEY`.
**Environment variables:** `WORK` (re-set it if this is a new shell).
**Earlier labs this depends on:** none (Day 17 Lab C used the same helper).

**Verify prerequisites**

**PowerShell**
```powershell
# Work folder for the query files.
$env:WORK = "$HOME/az401-day18"; New-Item -ItemType Directory -Force "$env:WORK/kql" | Out-Null
# Helper: POST one .kql file to the demo workspace and print columns and rows separated by " | ".
function Invoke-DemoKql([string]$Path) { $body = @{ query = (Get-Content $Path -Raw) } | ConvertTo-Json; $r = Invoke-RestMethod -Method Post -Uri "https://api.loganalytics.azure.com/v1/workspaces/DEMO_WORKSPACE/query" -Headers @{ "X-Api-Key" = "DEMO_KEY" } -ContentType "application/json" -Body $body; ($r.tables[0].columns.name -join " | "); $r.tables[0].rows | ForEach-Object { $_ -join " | " } }
# Smoke test: one timestamp from AppRequests.
Set-Content "$env:WORK/kql/f0.kql" "AppRequests | take 1 | project TimeGenerated"; Invoke-DemoKql "$env:WORK/kql/f0.kql"
```

**Ubuntu (bash)**
```bash
# Work folder for the query files.
export WORK="$HOME/az401-day18"; mkdir -p "$WORK/kql"
# Helper: POST one .kql file to the demo workspace and print columns and rows separated by " | ".
demo_kql() { jq -Rs '{query: .}' "$1" | curl -s -X POST "https://api.loganalytics.azure.com/v1/workspaces/DEMO_WORKSPACE/query" -H "X-Api-Key: DEMO_KEY" -H "Content-Type: application/json" -d @- | jq -r '.tables[0] | ([.columns[].name] | join(" | ")), (.rows[] | map(tostring) | join(" | "))'; }
# Smoke test: one timestamp from AppRequests.
echo "AppRequests | take 1 | project TimeGenerated" > "$WORK/kql/f0.kql"; demo_kql "$WORK/kql/f0.kql"
```

**Expected result:** `TimeGenerated` and one recent timestamp. A `403` means a typo in the key or workspace ID.

#### Step C1: Create the three query files

**Goal:** `f1.kql`–`f3.kql` in `$WORK/kql`.
**Why:** *Monitor pipeline health, including failure rate, duration, and flaky tests* and *Interrogate logs by using … basic KQL queries* ([study guide](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/az-401)).

**PowerShell**
```powershell
# Open the three files in VS Code; paste each query below into its file and save.
code (1..3 | ForEach-Object { "$env:WORK/kql/f$_.kql" })
```

**Ubuntu (bash)**
```bash
# Open the three files in VS Code; paste each query below into its file and save.
code "$WORK"/kql/f{1..3}.kql
```

**F1: flaky tests** = the same test both passed and failed on the **same commit** ([make_set()](https://learn.microsoft.com/en-us/kusto/query/make-set-aggregation-function?view=microsoft-fabric), [set_has_element()](https://learn.microsoft.com/en-us/kusto/query/set-has-element-function?view=microsoft-fabric), [dcount()](https://learn.microsoft.com/en-us/kusto/query/dcount-aggregation-function?view=microsoft-fabric)):
```kusto
// F1: flaky tests = the same test both passed and failed on the SAME commit
let Tests = datatable(TimeGenerated:datetime, Pipeline:string, RunId:long, CommitSha:string, TestName:string, Outcome:string)
[
  datetime(2026-12-10 04:00), "az401-ci", 301, "a1", "Api.Health",     "Passed",
  datetime(2026-12-10 04:00), "az401-ci", 301, "a1", "Api.Orders",     "Failed",
  datetime(2026-12-10 04:20), "az401-ci", 302, "a1", "Api.Orders",     "Passed",
  datetime(2026-12-10 04:20), "az401-ci", 302, "a1", "Api.Health",     "Passed",
  datetime(2026-12-10 06:00), "az401-ci", 303, "b2", "Api.Payments",   "Failed",
  datetime(2026-12-10 06:30), "az401-ci", 304, "b2", "Api.Payments",   "Failed",
  datetime(2026-12-10 08:00), "az401-ci", 305, "c3", "Api.Orders",     "Failed",
  datetime(2026-12-10 08:15), "az401-ci", 306, "c3", "Api.Orders",     "Passed"
];
Tests
| summarize Outcomes = make_set(Outcome), Runs = dcount(RunId) by TestName, CommitSha
| extend Flaky = set_has_element(Outcomes, "Passed") and set_has_element(Outcomes, "Failed")
| summarize FlakyCommits = countif(Flaky), Commits = count() by TestName
| extend FlakyRatePct = round(100.0 * FlakyCommits / Commits, 1)
| order by FlakyRatePct desc
```

**F2: daily failure rate per pipeline** (the "pipeline health" dashboard tile) ([bin()](https://learn.microsoft.com/en-us/kusto/query/bin-function?view=microsoft-fabric), [countif()](https://learn.microsoft.com/en-us/kusto/query/countif-aggregation-function?view=microsoft-fabric)):
```kusto
// F2: daily failure rate per pipeline (bin + countif), the "pipeline health" dashboard tile
let Runs = datatable(TimeGenerated:datetime, Pipeline:string, Result:string)
[
  datetime(2026-12-09 04:00), "az401-ci", "succeeded",
  datetime(2026-12-09 06:00), "az401-ci", "failed",
  datetime(2026-12-09 09:00), "az401-ci", "succeeded",
  datetime(2026-12-10 04:00), "az401-ci", "failed",
  datetime(2026-12-10 05:00), "az401-ci", "failed",
  datetime(2026-12-10 07:00), "az401-ci", "succeeded",
  datetime(2026-12-10 08:00), "az401-ci", "succeeded"
];
Runs
| summarize Runs = count(), Failed = countif(Result == "failed") by Pipeline, Day = bin(TimeGenerated, 1d)
| extend FailureRatePct = round(100.0 * Failed / Runs, 1)
| order by Day asc
```

**F3: failing dependencies by target, sampling-aware** (`ItemCount` > 1 means one row stands for several calls) ([sampling](https://learn.microsoft.com/en-us/azure/azure-monitor/app/opentelemetry-sampling), [sumif()](https://learn.microsoft.com/en-us/kusto/query/sumif-aggregation-function?view=microsoft-fabric)):
```kusto
// F3: real telemetry: failing dependencies by target, sampling-aware (sum ItemCount)
AppDependencies
| where TimeGenerated > ago(1d)
| summarize Calls = sum(ItemCount), Failed = sumif(ItemCount, Success == false) by Target, DependencyType
| extend FailureRatePct = round(100.0 * Failed / Calls, 1)
| top 5 by Failed desc
```

#### Step C2: Run them and read the answer

**Goal:** three result tables.
**Why:** the exam shows a query and asks what it returns, or asks you to pick the operator; running them builds that instinct.

**PowerShell**
```powershell
# Run F1-F3 in order and print a header before each result.
1..3 | ForEach-Object { "== f$_"; Invoke-DemoKql "$env:WORK/kql/f$_.kql" }
```

**Ubuntu (bash)**
```bash
# Run F1-F3 in order and print a header before each result.
for i in 1 2 3; do echo "== f$i"; demo_kql "$WORK/kql/f$i.kql"; done
```

**Expected result (as run on 11 Dec 2026):**
- F1: `Api.Orders | 2 | 2 | 100` (flaky on both commits), `Api.Payments | 0 | 1 | 0` (consistently failing = a real bug, **not** flaky), `Api.Health | 0 | 1 | 0`.
- F2: `2026-12-09 … 3 | 1 | 33.3` and `2026-12-10 … 4 | 2 | 50`.
- F3: five dependency targets with call counts in the hundreds of thousands for blob/table storage; the numbers change daily because it's live demo data.
**Common errors:** `BadArgumentError` = a pasted query lost a line; F3 returns nothing only if the demo data is delayed (use `ago(3d)`).

#### Verify Lab C
*Works in both* (in the shell where the helper is defined): rerun F1 and confirm `Api.Payments` is **not** flagged. That's the trap: a test that fails every time is broken, not flaky.

#### Cleanup Lab C
Nothing was created outside your work folder. Delete the local query files when you no longer need them: PowerShell `Remove-Item -Recurse -Force "$env:WORK/kql"`; bash `rm -rf "$WORK/kql"`.
**Low-cost notes:** the demo workspace is free; no Log Analytics workspace of your own is used.

---

### Cleanup Lab 0 (last; run it after Labs A and B cleanup)

This deletes **only** the resource group `rg-az401-day18` that Lab 0 created, which contains only `id-az401-d18` (and its role assignment and FICs). No other resource group, identity or subscription setting is touched. First list what's inside, so you can confirm nothing else was added to the group.

**PowerShell**
```powershell
# 1) Show everything in the lab group: expect exactly one resource, id-az401-d18.
az resource list --resource-group $env:RG --query "[].{name:name, type:type}" -o table
# 2) Remove the Reader role assignment created in Step 0.1 (scope = the lab group only).
az role assignment delete --assignee $env:PRINCIPAL_ID --role Reader --scope (az group show --name $env:RG --query id -o tsv)
# 3) Delete the lab group created in Step 0.1; this deletes the identity inside it. --no-wait returns immediately.
az group delete --name $env:RG --yes --no-wait
# 4) Remove the local work folder (local files only).
Set-Location $HOME; Remove-Item -Recurse -Force $env:WORK
```

**Ubuntu (bash)**
```bash
# 1) Show everything in the lab group: expect exactly one resource, id-az401-d18.
az resource list --resource-group "$RG" --query "[].{name:name, type:type}" -o table
# 2) Remove the Reader role assignment created in Step 0.1 (scope = the lab group only).
az role assignment delete --assignee "$PRINCIPAL_ID" --role Reader --scope "$(az group show --name "$RG" --query id -o tsv)"
# 3) Delete the lab group created in Step 0.1; this deletes the identity inside it. --no-wait returns immediately.
az group delete --name "$RG" --yes --no-wait
# 4) Remove the local work folder (local files only).
cd "$HOME" && rm -rf "$WORK"
```

**Expected result:** step 1 lists only `id-az401-d18  Microsoft.ManagedIdentity/userAssignedIdentities`; if anything else is listed, **stop** and move it out or delete just the lab items by name instead. A few minutes later `az group exists --name rg-az401-day18` (*works in both*) prints `false` ([az group](https://learn.microsoft.com/en-us/cli/azure/group?view=azure-cli-latest)).
**Low-cost notes:** the group and identity cost nothing while they exist, so there's no rush, but deleting them keeps your subscription clean for Sunday.

---

## 3. Exam traps: rapid review (one line each, mapped to the mocks)

1. **`AB#`**: commit message, PR **description**, issue description link; PR **title**/comments don't; `Fixes AB#` transitions only on merge to the **default branch** ([link GitHub to Boards](https://learn.microsoft.com/en-us/azure/devops/boards/github/link-to-from-github?view=azure-devops)).
2. **Azure Repos policies** are evaluated on the PR's **target** branch; a required policy makes the branch **PR-only** ([branch policies](https://learn.microsoft.com/en-us/azure/devops/repos/git/branch-policies?view=azure-devops)).
3. **GitHub rulesets aggregate**; the **most restrictive** version of a rule wins; they also layer with classic branch protection ([about rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets)).
4. **OIDC subject** = `…:environment:<env>` when the job has `environment:`, else `…:ref:refs/heads/<branch>`; post-15-Jul-2026 repos use `OWNER@ID/REPO@ID`; mismatch = `AADSTS700213` ([GitHub OIDC reference](https://docs.github.com/en/actions/reference/security/oidc)).
5. **ADO WIF**: create the connection (`creationMode: Manual`) → copy its **issuer + subject** into the FIC → assign the role; Entra issuer is the default; `vstoken.dev.azure.com` issuer retires **1 Jul 2027** ([automate WIF](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/automate-service-connections?view=azure-devops), [connect to Azure](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/connect-to-azure?view=azure-devops)).
6. **Checks live on resources** (environments, service connections), not in YAML; a run waiting for approval holds **no** parallel job ([approvals and checks](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops)).
7. **Reusable workflows**: no `environment:` on the **calling** job; grant `id-token: write` on the caller ([reusable workflows](https://docs.github.com/en/actions/reference/workflows-and-actions/reusable-workflows)).
8. **Flaky ≠ failing**: flaky = same commit both failed and passed; consistently failing = a defect (Lab C F1).
9. **Sampling**: count App Insights rows with `sum(ItemCount)` and weighted percentiles with `percentilew()` ([sampling](https://learn.microsoft.com/en-us/azure/azure-monitor/app/opentelemetry-sampling)).
10. **Time**: ~2 min per question; after a **break** you can't return to anything you've seen ([exam duration and experience](https://learn.microsoft.com/en-us/credentials/support/exam-duration-exam-experience)).

---

## 4. Validation notes (how this lesson was checked on 11 Dec 2026)

- **Study guide** re-fetched on 11 Dec 2026: same five domains and weights; page date "2026-10-13". Exam-duration, scoring and AZ-401 exam pages re-read the same day.
- **Mermaid:** all five diagrams rendered with `mmdc` (Mermaid CLI) without errors.
- **YAML:** the GitHub workflow passed `actionlint` (with `shellcheck`); the Azure Pipelines YAML parsed as YAML and its inline script passed `shellcheck`.
- **Shell:** every PowerShell block parsed with the PowerShell 7 parser; every bash block passed `bash -n`.
- **KQL:** F1–F3 ran against the public demo workspace (`DEMO_WORKSPACE` / `DEMO_KEY`); the outputs above are the real results.
- **Live read-only checks:** `GET /repos/vijayraavi/az401-lab-app/actions/oidc/customization/sub` returned the immutable prefix `repo:vijayraavi@11045643/az401-lab-app@1473385359`; the repo's rulesets (`main-traceability` only) and environments (`copilot` only) were listed so the lab names don't clash.
- **Not run:** nothing was created, changed or deleted in Azure, Azure DevOps or GitHub while writing this lesson, so Labs 0, A and B are untested end to end. They reuse the patterns that worked on Days 4, 12 and 17.
- **Links:** all 113 public documentation links in the Day 18 files returned HTTP 200 on 11 Dec 2026; API endpoints and placeholder URLs weren't link-checked.
