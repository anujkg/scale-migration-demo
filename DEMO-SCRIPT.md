# Scale Migration Demo Script — Step by Step

> **Duration:** ~20 minutes
> **Audience:** CSU leadership & CSAs
> **Theme:** "One Skill, Three Apps, One Engineer, 30 Minutes"
> **Workspace:** Open this folder as VS Code workspace

---

## Pre-Demo Setup (5 min before presenting)

1. Close all VS Code windows
2. Open fresh VS Code → **File → Open Folder** → select this demo folder
3. Verify Copilot icon is active in the status bar
4. Open Chat panel: **Ctrl+Shift+I**
5. Set Chat to **Agent Mode** (click mode dropdown at top)
6. Keep all files closed — you will open them live
7. **Optional:** Have browser tabs pre-loaded for Act 4 (GitHub Issues)

---

## ACT 1: Meet the Portfolio (~3 min)

**What you're showing:** Three real apps that share the same on-prem pattern.

### Step 1 — Open the portfolio overview

Open: `portfolio/README.md`

**SAY:**
> "We're not migrating one app today. We're migrating three.
> This is a real-world portfolio — three .NET apps all running on
> on-prem Kubernetes with the same problems: LDAP auth, SMTP relay,
> SQL injection, hardcoded secrets, insecure Dockerfiles."

**POINT OUT** the table:
| App | Complexity | Migration Mode |
|-----|-----------|----------------|
| DOA Order System | High | Sequential (VS Code Agent Mode) |
| Inventory Service | Medium | Parallel (Coding Agent) |
| HR Portal | Low | Parallel (Coding Agent) |

> "The complex app gets a human in the loop. The simpler ones?
> Copilot handles them autonomously."

### Step 2 — Show the anti-patterns are identical

Open side-by-side (Ctrl+\ to split editor):
- `src/DOA.WebApp/Services/OrderRepository.cs`
- `portfolio/inventory-svc/src/Inventory.Api/Services/InventoryRepository.cs`

**POINT OUT:**
- Both have string concatenation in SQL queries
- Both use the same ADO.NET pattern
- Both connect to SQL with hardcoded passwords

**SAY:**
> "Same pattern, different business domain. This is what we see
> everywhere — 10, 20, 50 apps all built the same way by the same
> team with the same anti-patterns."

### Step 3 — Show the other shared problems

Quick-open (Ctrl+P) these files and briefly flash each:
- `portfolio/hr-portal/src/HrPortal.Web/appsettings.json` — hardcoded SQL password
- `portfolio/inventory-svc/src/Inventory.Api/Services/LdapGroupService.cs` — LDAP auth
- `portfolio/hr-portal/src/HrPortal.Web/Dockerfile` — SDK runtime, root user

**SAY:**
> "LDAP, SMTP, hardcoded secrets, insecure Dockerfiles — all three
> apps have the exact same problems. This is the key insight:
> if the pattern is the same, the fix can be the same."

---

## ACT 2: The Reusable Toolkit (~2 min)

**What you're showing:** Two files that encode all migration expertise.

### Step 4 — Show Custom Instructions

Open: `.instructions.md` (workspace root)

**HIGHLIGHT:**
- Target Platform section (Container Apps, Azure SQL, Entra ID)
- Security Requirements (Key Vault, Managed Identity, parameterized SQL)
- Naming Conventions

**SAY:**
> "This is the org's migration playbook — our standards. It's a markdown
> file committed to each repo. Copilot reads it automatically in every
> interaction. Whether it's me at VS Code or the Coding Agent in the cloud,
> same standards apply."

### Step 5 — Show the Migration Skill

Open: `skills/onprem-k8s-to-container-apps/SKILL.md`

Scroll to the 7 migration steps. Pause on the Component Mapping Rules.

**SAY:**
> "This is the skill — the migration expertise captured as a step-by-step
> playbook. Step 1: analyze. Step 2: generate Bicep. Step 3: fix Dockerfile.
> All the way through auth, services, batch jobs, and CI/CD.
>
> The critical thing: this same skill is copied into all three repos.
> Same instructions, same skill, different apps. That's how we scale."

### Step 6 — Show the skill is in each repo

Open the Explorer panel and expand:
- `skills/onprem-k8s-to-container-apps/SKILL.md`
- `portfolio/inventory-svc/skills/onprem-k8s-to-container-apps/SKILL.md`
- `portfolio/hr-portal/skills/onprem-k8s-to-container-apps/SKILL.md`

**SAY:**
> "Three repos, same skill. Copy a markdown file — that's the deployment
> model for expertise at scale. No training sessions, no runbooks,
> no 50-page Word docs. Markdown in the repo, read by the agent."

---

## ACT 3: Sequential Mode — Agent Mode on DOA (~8 min)

**What you're showing:** Interactive migration of the complex app with human in the loop.

### Step 7 — Analyze the architecture

In Chat (Agent Mode), **TYPE:**

```
Analyze this application's architecture. Read the K8s manifests,
source code, Dockerfile, and appsettings.json. Identify all on-prem
dependencies that need to change for Azure migration. Use the
migration skill at skills/onprem-k8s-to-container-apps/SKILL.md
for guidance. Produce a Current → Target mapping table.
```

**WHILE WAITING, SAY:**
> "Watch the file list on the left — it's reading everything.
> The skill tells it what to look for: LDAP imports, SMTP usage,
> SQL connection strings with passwords, K8s manifest patterns.
> This is Step 1 of the skill executing."

**WHEN IT RESPONDS:**
> "A full component map in 30 seconds. LDAP → Entra ID,
> SMTP → Azure Communication Services, secrets → Key Vault.
> These targets come from our Custom Instructions — not hallucination."

### Step 8 — Generate Bicep infrastructure

**TYPE:**

```
Now execute Step 2 of the migration skill: generate Bicep
infrastructure. Follow the Custom Instructions for naming
conventions. Include Container Apps, Azure SQL, Key Vault, ACR,
and Front Door.
```

**WHEN IT RESPONDS, POINT OUT:**
- Resource names follow `.instructions.md` naming convention
- Managed Identity wired up (Security Requirements)
- Container Apps Jobs for batch (from SKILL.md component mapping)

**SAY:**
> "This isn't generic — it's following OUR naming conventions,
> OUR security model. Custom Instructions + Skill = opinionated,
> consistent output."

### Step 9 — Fix Dockerfile and SQL injection

**TYPE:**

```
Execute Steps 3-5 of the migration skill: fix the Dockerfile
(multi-stage, non-root, HEALTHCHECK), migrate LDAP to Entra ID,
and fix all SQL injection vulnerabilities with parameterized queries.
```

**WHILE WAITING:**
> "This is the multi-file transformation. Watch it edit Program.cs,
> the auth service, the Dockerfile, the repository classes — all
> following the skill's playbook."

**WHEN IT RESPONDS:**
Open `src/Dockerfile` (show the diff if possible):
> "Multi-stage build, ASP.NET runtime image, non-root user,
> health check. Every security scan passes now."

Open `src/DOA.WebApp/Services/OrderRepository.cs`:
> "Parameterized queries. No more string concatenation. The skill
> told it exactly what to look for and how to fix it."

**SAY:**
> "That's the complex app — DOA — done with human guidance.
> I reviewed each step, approved the changes, asked for adjustments.
> This is the **Sequential** mode.
>
> But what about the other two apps? Do I sit here and do them one
> at a time? No. This is where scale kicks in."

---

## ACT 4: Parallel Mode — Coding Agent (~5 min)

**What you're showing:** Autonomous migration of the simpler apps via GitHub Issues.

### Step 10 — Show the GitHub Issues

Open: `portfolio/github-issues/issue-inventory-svc.md`

**SAY:**
> "This is a GitHub Issue. It says: 'Migrate Inventory Service to
> Azure Container Apps using the skill.' It has acceptance criteria:
> parameterized SQL, no secrets in config, Entra ID auth, Serilog logging.
>
> In a real workflow, I'd paste this into a GitHub Issue and assign it
> to @copilot. Copilot Coding Agent picks it up — no laptop, no VS Code,
> no human — creates a branch, reads the skill and custom instructions,
> makes all the changes, opens a PR."

Open: `portfolio/github-issues/issue-hr-portal.md`

> "Same issue template for HR Portal. Same skill reference.
> I create both issues at 9 AM. By 9:30, I have two PRs."

### Step 11 — Show what the PRs would contain

**SAY:**
> "Let me show you what the Coding Agent would produce. It's the
> exact same changes we just watched Agent Mode make on DOA —
> because it's the same skill."

Open `portfolio/inventory-svc/src/Inventory.Api/Services/InventoryRepository.cs`:

**POINT OUT** the SQL injection:
> "String concatenation — same problem as DOA. The skill finds this
> and converts to parameterized queries."

Open `portfolio/inventory-svc/src/Inventory.Api/Dockerfile`:

**POINT OUT** the issues:
> "SDK as runtime, root user, no health check — same as DOA.
> The skill's Step 3 fixes all of these."

**SAY:**
> "The Coding Agent reads the same skill, follows the same steps,
> produces the same quality output. The difference: no human sat
> at a keyboard. I was reviewing DOA's Bicep while Copilot was
> autonomously fixing these two repos."

---

## ACT 5: The Math (~2 min)

**What you're showing:** The exponential value proposition.

### Step 12 — The numbers

Open: `portfolio/README.md` and scroll to the "The Math" section.

**SAY:**
> "Let's do the math.
>
> **Today's demo:**
> - DOA: 1 engineer, ~30 minutes in Agent Mode (the complex one)
> - Inventory + HR Portal: 0 engineers, ~15 minutes each (automated)
> - **3 apps migrated, 1 person, 30 minutes**
>
> **Traditional approach:**
> - 3 apps × 2 weeks × 1 engineer = 6 engineer-weeks
>
> **Now scale it:**
> - 30 apps in a customer's portfolio
> - 20 are low/medium complexity → 20 GitHub Issues → 20 PRs in a day
> - 10 are high complexity → 5 engineers × 2 days in Agent Mode
> - **30 apps migrated in under 1 week**
>
> Traditional: 30 apps × 2 weeks = 60 engineer-weeks.
> With agentic: under 1 week, same 5 engineers."

---

## ACT 6: Close (~1 min)

### Step 13 — The takeaway

**SAY:**
> "Three things to remember:
>
> **1. Skills are portable.** Write the migration playbook once,
> copy it to every repo with the same pattern.
>
> **2. Custom Instructions enforce standards.** Naming, security,
> target platform — every migration follows the same rules.
>
> **3. Two modes, one skill.** Agent Mode for complex apps with
> a human. Coding Agent for everything else — autonomous, parallel,
> no keyboard required.
>
> The bottleneck isn't AI capability anymore. It's how fast you
> can write your first Skill."

---

## Troubleshooting

### Copilot doesn't find the Skill
- Ensure `skills/onprem-k8s-to-container-apps/SKILL.md` exists in the workspace root
- Reference it explicitly: "Use the skill at skills/onprem-k8s-to-container-apps/SKILL.md"

### Agent Mode produces generic output
- Check that `.instructions.md` is in the workspace root
- The file must be named exactly `.instructions.md` (with the leading dot)

### Build errors in portfolio apps
- Run `dotnet build portfolio/inventory-svc/inventory-svc.sln` — should succeed
- Run `dotnet build portfolio/hr-portal/hr-portal.sln` — should succeed
- Run `dotnet build demo.sln` — should succeed

### Coding Agent demo (GitHub Issues)
- The issue templates in `portfolio/github-issues/` are pre-written
- In a real demo, you'd create these as actual GitHub Issues on the repo
- Assign to `@copilot` — the Coding Agent picks them up automatically
- For a dry run, walk through the issue template and describe the workflow

---

## Workspace Structure Reference

```
demo/                                  ← Open THIS folder in VS Code
├── DEMO-SCRIPT.md                     ← This file
├── README.md                          ← Full demo overview
├── .instructions.md                   ← Org standards (Copilot auto-reads)
├── demo.sln                           ← DOA solution
├── DOA Architecture_CurrentState.pdf  ← Architecture diagram
│
├── skills/                            ← Migration skill (shared across all apps)
│   └── onprem-k8s-to-container-apps/
│       └── SKILL.md
│
├── src/                               ← DOA Order System (Agent Mode target)
│   ├── DOA.WebApp/                    ← Web API with anti-patterns
│   ├── DOA.BatchJobs/                 ← Batch jobs with anti-patterns
│   ├── Dockerfile                     ← Insecure (intentional)
│   ├── k8s/                           ← K8s manifests with secrets
│   └── docs/                          ← Architecture docs
│
└── portfolio/                         ← Parallel apps (Coding Agent targets)
    ├── README.md                      ← 3-app portfolio overview
    ├── github-issues/                 ← Pre-written issues for @copilot
    │   ├── issue-inventory-svc.md
    │   └── issue-hr-portal.md
    ├── inventory-svc/                 ← Simulates separate repo
    │   ├── .instructions.md
    │   ├── inventory-svc.sln
    │   ├── skills/
    │   └── src/Inventory.Api/
    └── hr-portal/                     ← Simulates separate repo
        ├── .instructions.md
        ├── hr-portal.sln
        ├── skills/
        └── src/HrPortal.Web/
```
