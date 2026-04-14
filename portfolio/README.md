# Portfolio Overview — Scale Migration Demo

## 3-App Portfolio

This portfolio demonstrates how **one Skill + one set of Custom Instructions** migrates an entire portfolio of apps that share the same on-prem Kubernetes → Azure Container Apps pattern.

| # | App | Repo | Complexity | On-Prem Dependencies | Migration Mode |
|---|-----|------|-----------|---------------------|----------------|
| 1 | **DOA Order System** | `demo/` | 🔴 High | K8s, LDAP, SMTP, SSRS, SQL, NFS, Batch Jobs | Sequential (VS Code Agent Mode) |
| 2 | **Inventory Service** | `portfolio/inventory-svc/` | 🟡 Medium | K8s, LDAP, SMTP, SQL | Parallel (Coding Agent) |
| 3 | **HR Portal** | `portfolio/hr-portal/` | 🟢 Low | K8s, LDAP, SMTP, SQL | Parallel (Coding Agent) |

## Shared Anti-Patterns (Same Across All 3 Apps)

Every app has the **exact same problems** — which is why one Skill fixes them all:

- ❌ SQL Injection via string concatenation in ADO.NET
- ❌ Secrets hardcoded in `appsettings.json` and K8s env vars
- ❌ LDAP auth via `System.DirectoryServices`
- ❌ SMTP relay with `EnableSsl = false`
- ❌ Dockerfile using SDK image, running as root, no health check
- ❌ K8s manifests with no health probes or resource limits
- ❌ `Console.WriteLine` instead of structured logging

## Shared Artifacts (Copied to Each Repo)

```
.instructions.md          ← Org standards (naming, security, target platform)
skills/
  onprem-k8s-to-container-apps/
    SKILL.md              ← 7-step migration playbook
```

**Key insight:** These 2 files are the only things needed. Copy them into any repo with the same pattern, and Copilot knows exactly what to do.

## Demo Flow

### Act 1: Show the Portfolio (2 min)
- Open this README
- Show the 3 apps side-by-side: DOA, Inventory, HR Portal
- Point out: same patterns, same anti-patterns, different business domains

### Act 2: Show Shared Artifacts (2 min)
- Open `.instructions.md` — "These are our org standards"
- Open `skills/onprem-k8s-to-container-apps/SKILL.md` — "This is the migration playbook"
- "These same 2 files exist in all 3 repos"

### Act 3: Sequential — Agent Mode on DOA (5 min)
- Open DOA in VS Code
- Agent Mode → invoke the skill
- Show it analyzing, generating Bicep, fixing code
- "This is for the complex app — human guides the process"

### Act 4: Parallel — Coding Agent on Inventory + HR Portal (5 min)
- Show pre-created GitHub Issues assigned to @copilot
- Show the PRs that were generated
- Open a PR → show the diff: same quality, same patterns, zero human effort
- "While we were working on DOA, Copilot was doing these two in parallel"

### Act 5: The Math (1 min)
- DOA: 1 engineer, ~30 min in Agent Mode
- Inventory + HR Portal: 0 engineers, ~15 min each (automated)
- **3 apps migrated in 30 minutes, 1 person**
- Traditional: 3 apps × 2 weeks × 1 engineer = 6 weeks
- "Now imagine 30 apps. Same skill. Same instructions. 30 Issues → 30 PRs."
