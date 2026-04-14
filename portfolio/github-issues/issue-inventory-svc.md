## Migrate Inventory Service to Azure Container Apps

### Context
The Inventory Service is a .NET 8 API currently running on on-prem Kubernetes.
It needs to be migrated to Azure Container Apps following our organization's standards.

### Migration Scope
Using the skill at `skills/onprem-k8s-to-container-apps/SKILL.md`, perform the full migration:

1. **Analyze** the current architecture (K8s manifests, code dependencies)
2. **Generate Bicep** infrastructure (`infra/main.bicep`) for Container Apps, Azure SQL, Key Vault, ACR
3. **Fix Dockerfile** — multi-stage build, non-root user, HEALTHCHECK
4. **Migrate LDAP → Entra ID** — replace `System.DirectoryServices` with `Microsoft.Identity.Web`
5. **Replace SMTP → Azure Communication Services** — replace `SmtpClient` with `Azure.Communication.Email`
6. **Fix SQL injection** — parameterized queries everywhere
7. **Add structured logging** — replace `Console.WriteLine` with Serilog
8. **Remove secrets** from `appsettings.json` — use Key Vault references

### Standards
Follow the custom instructions in `.instructions.md` for naming, security, and coding conventions.

### Acceptance Criteria
- [ ] All SQL queries use parameterized statements
- [ ] No secrets in config files or environment variables
- [ ] Dockerfile runs as non-root user with health check
- [ ] LDAP replaced with Entra ID (Microsoft.Identity.Web)
- [ ] SMTP replaced with Azure Communication Services
- [ ] Bicep files generated with correct naming conventions
- [ ] Health check endpoint at `/healthz`
- [ ] Structured logging with Serilog
