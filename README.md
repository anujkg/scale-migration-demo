# Agentic App Modernization at Scale — Demo Workspace

> **Demo Script:** See [DEMO-SCRIPT.md](DEMO-SCRIPT.md) for the full step-by-step walkthrough.
> **Duration:** ~20 minutes | **Theme:** "One Skill, Three Apps, One Engineer, 30 Minutes"

---

## Quick Start

1. **Open this folder** in VS Code → `File → Open Folder`
2. Open [DEMO-SCRIPT.md](DEMO-SCRIPT.md) and follow the 6-act script
3. Set Chat to **Agent Mode** (Ctrl+Shift+I → mode dropdown)

---

## The 3-App Portfolio

| # | App | Location | Complexity | Demo Mode |
|---|-----|----------|-----------|-----------|
| 1 | **DOA Order System** | `src/` | 🔴 High | Sequential — VS Code Agent Mode |
| 2 | **Inventory Service** | `portfolio/inventory-svc/` | 🟡 Medium | Parallel — Coding Agent |
| 3 | **HR Portal** | `portfolio/hr-portal/` | 🟢 Low | Parallel — Coding Agent |

All three apps share the **same anti-patterns** (intentional for demo):
- SQL injection via string concatenation
- Hardcoded secrets in `appsettings.json` and K8s env vars
- LDAP auth via `System.DirectoryServices`
- SMTP relay with `EnableSsl = false`
- Dockerfile using SDK image, running as root, no health check
- `Console.WriteLine` instead of structured logging

## Shared Artifacts (The Scale Enablers)

| File | Purpose | Locations |
|------|---------|-----------|
| `.instructions.md` | Org-wide migration standards | Workspace root + each portfolio app |
| `skills/onprem-k8s-to-container-apps/SKILL.md` | 7-step migration playbook | Workspace root + each portfolio app |

**Key insight:** These 2 markdown files are all you need. Copy them to any repo with the same pattern, and Copilot knows exactly what to do — whether in Agent Mode or as the Coding Agent.

## Workspace Structure

```
demo/                                  ← Open THIS folder in VS Code
├── DEMO-SCRIPT.md                     ← Full step-by-step demo script
├── README.md                          ← This file
├── .instructions.md                   ← Org standards (Copilot auto-reads)
├── demo.sln                           ← DOA solution
├── DOA Architecture_CurrentState.pdf  ← Architecture diagram
│
├── skills/                            ← Migration skill
│   └── onprem-k8s-to-container-apps/
│       └── SKILL.md                   ← 7-step migration playbook
│
├── src/                               ← DOA Order System (the complex app)
│   ├── DOA.WebApp/                    ← Web API — LDAP, SMTP, SQL injection
│   ├── DOA.BatchJobs/                 ← Batch jobs — NFS, SQL, cron
│   ├── Dockerfile                     ← ⚠️ Single-stage, root, no HEALTHCHECK
│   ├── k8s/                           ← K8s manifests with plain-text secrets
│   ├── docs/                          ← Architecture & strategy docs
│   └── .github/workflows/             ← CI/CD (self-hosted → Harbor)
│
└── portfolio/                         ← Parallel apps (Coding Agent targets)
    ├── README.md                      ← 3-app portfolio overview with math
    ├── github-issues/                 ← Pre-written issues for @copilot
    ├── inventory-svc/                 ← Inventory Service (simulates repo)
    │   ├── .instructions.md
    │   ├── skills/
    │   └── src/Inventory.Api/
    └── hr-portal/                     ← HR Portal (simulates repo)
        ├── .instructions.md
        ├── skills/
        └── src/HrPortal.Web/
```

## Why `src/` and `portfolio/` Are Separate

- **`src/`** is DOA — the app you migrate live in **Agent Mode** (Act 3 of demo). It needs to be at the workspace root so Copilot reads it as the current project.
- **`portfolio/`** contains Inventory + HR Portal — these simulate **separate repos** that the **Coding Agent** processes autonomously via GitHub Issues (Act 4 of demo). Each has its own `.instructions.md` and `skills/` to mimic what a real repo would look like.

## Build Verification

All three apps compile:
```powershell
dotnet build demo.sln                                    # DOA
dotnet build portfolio/inventory-svc/inventory-svc.sln   # Inventory
dotnet build portfolio/hr-portal/hr-portal.sln           # HR Portal
```

## Important Note

This source code is **intentionally insecure and anti-pattern-heavy**. It represents typical
enterprise on-prem applications. The purpose is to demonstrate how Copilot + Skills can
identify and fix these issues during migration.

**Do not deploy this code.** It contains hardcoded credentials (for demo purposes only).
