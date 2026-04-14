"""
Create two demo PRs that simulate Coding Agent output.
Each PR has: minimal file changes + Coding Agent-style PR description.
After PRs are created, adds review comments to simulate the PR review flow.
"""
import subprocess, os, textwrap

os.chdir(r"C:\Code\scale-migration-demo")

def run(cmd, check=True):
    print(f"  > {cmd}")
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    if check and r.returncode != 0:
        print(f"  STDERR: {r.stderr.strip()}")
        raise RuntimeError(f"Command failed: {cmd}")
    print(f"  {r.stdout.strip()[:200]}")
    return r.stdout.strip()

def write_file(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(textwrap.dedent(content).lstrip("\n"))

# ============================================================
# PR 1: Inventory Service Migration
# ============================================================
print("\n=== PR 1: Inventory Service ===")
run("git checkout master")
run("git checkout -b copilot/migrate-inventory-svc", check=False)  # may already exist
run("git checkout copilot/migrate-inventory-svc")

# --- Change 1: Fix SQL injection in InventoryRepository.cs ---
write_file("portfolio/inventory-svc/src/Inventory.Api/Services/InventoryRepository.cs", r"""
    using Microsoft.Data.SqlClient;

    namespace Inventory.Api.Services;

    /// <summary>
    /// Repository for warehouse inventory items.
    /// Migrated: System.Data.SqlClient → Microsoft.Data.SqlClient
    /// Migrated: SQL injection → parameterized queries
    /// Migrated: Console.WriteLine → Serilog structured logging
    /// </summary>
    public class InventoryRepository
    {
        private readonly string _connectionString;
        private readonly ILogger<InventoryRepository> _logger;

        public InventoryRepository(IConfiguration config, ILogger<InventoryRepository> logger)
        {
            _connectionString = config.GetConnectionString("InventoryDb")!;
            _logger = logger;
        }

        public async Task<List<Dictionary<string, object>>> GetItemsByWarehouse(string warehouseCode)
        {
            var items = new List<Dictionary<string, object>>();
            using var conn = new SqlConnection(_connectionString);
            await conn.OpenAsync();

            // Parameterized query — prevents SQL injection
            var sql = "SELECT ItemId, Name, Quantity, Location FROM Items WHERE WarehouseCode = @WarehouseCode";
            using var cmd = new SqlCommand(sql, conn);
            cmd.Parameters.AddWithValue("@WarehouseCode", warehouseCode);
            using var reader = await cmd.ExecuteReaderAsync();
            while (await reader.ReadAsync())
            {
                items.Add(new Dictionary<string, object>
                {
                    ["ItemId"] = reader["ItemId"],
                    ["Name"] = reader["Name"],
                    ["Quantity"] = reader["Quantity"],
                    ["Location"] = reader["Location"]
                });
            }
            return items;
        }

        public async Task UpdateQuantity(int itemId, int newQty, string updatedBy)
        {
            using var conn = new SqlConnection(_connectionString);
            await conn.OpenAsync();

            var sql = "UPDATE Items SET Quantity = @NewQty, UpdatedBy = @UpdatedBy, UpdatedAt = GETDATE() WHERE ItemId = @ItemId";
            using var cmd = new SqlCommand(sql, conn);
            cmd.Parameters.AddWithValue("@NewQty", newQty);
            cmd.Parameters.AddWithValue("@UpdatedBy", updatedBy);
            cmd.Parameters.AddWithValue("@ItemId", itemId);
            await cmd.ExecuteNonQueryAsync();
            _logger.LogInformation("Updated item {ItemId} quantity to {NewQty} by {UpdatedBy}", itemId, newQty, updatedBy);
        }

        public async Task<List<Dictionary<string, object>>> SearchItems(string searchTerm)
        {
            var items = new List<Dictionary<string, object>>();
            using var conn = new SqlConnection(_connectionString);
            await conn.OpenAsync();

            var sql = "SELECT TOP 50 ItemId, Name, Quantity, WarehouseCode FROM Items WHERE Name LIKE @SearchTerm";
            using var cmd = new SqlCommand(sql, conn);
            cmd.Parameters.AddWithValue("@SearchTerm", $"%{searchTerm}%");
            using var reader = await cmd.ExecuteReaderAsync();
            while (await reader.ReadAsync())
            {
                items.Add(new Dictionary<string, object>
                {
                    ["ItemId"] = reader["ItemId"],
                    ["Name"] = reader["Name"],
                    ["Quantity"] = reader["Quantity"],
                    ["WarehouseCode"] = reader["WarehouseCode"]
                });
            }
            return items;
        }
    }
""")

# --- Change 2: Fix Dockerfile ---
write_file("portfolio/inventory-svc/src/Dockerfile", r"""
    FROM mcr.microsoft.com/dotnet/sdk:8.0 AS build
    WORKDIR /src
    COPY src/Inventory.Api/Inventory.Api.csproj src/Inventory.Api/
    RUN dotnet restore src/Inventory.Api/Inventory.Api.csproj
    COPY . .
    RUN dotnet publish src/Inventory.Api/Inventory.Api.csproj -c Release -o /app/publish

    FROM mcr.microsoft.com/dotnet/aspnet:8.0 AS runtime
    WORKDIR /app

    # Security: non-root user
    RUN adduser --disabled-password --gecos "" --uid 1000 appuser
    USER appuser

    COPY --from=build /app/publish .
    EXPOSE 5001
    HEALTHCHECK --interval=30s --timeout=5s --retries=3 \
        CMD ["dotnet", "Inventory.Api.dll", "--urls", "http://+:5001/healthz"]
    ENTRYPOINT ["dotnet", "Inventory.Api.dll"]
""")

# --- Change 3: Clean appsettings.json (remove secrets) ---
write_file("portfolio/inventory-svc/src/Inventory.Api/appsettings.json", r"""
    {
      "ConnectionStrings": {
        "InventoryDb": "Server=sql-inventory-prod.database.windows.net;Database=InventoryDB;Authentication=Active Directory Default;"
      },
      "EntraId": {
        "Instance": "https://login.microsoftonline.com/",
        "TenantId": "YOUR_TENANT_ID",
        "ClientId": "YOUR_CLIENT_ID",
        "WarehouseManagersGroupId": "YOUR_GROUP_ID"
      },
      "AzureCommunication": {
        "Endpoint": "https://acs-inventory-prod.communication.azure.com",
        "SenderAddress": "DoNotReply@contoso.com"
      },
      "KeyVault": {
        "VaultUri": "https://kv-inventory-prod.vault.azure.net/"
      },
      "Serilog": {
        "MinimumLevel": "Information",
        "WriteTo": [
          { "Name": "Console" },
          { "Name": "ApplicationInsights" }
        ]
      },
      "AllowedHosts": "*"
    }
""")

# --- Change 4: Updated Program.cs ---
write_file("portfolio/inventory-svc/src/Inventory.Api/Program.cs", r"""
    using Inventory.Api.Services;
    using Microsoft.Identity.Web;
    using Serilog;

    var builder = WebApplication.CreateBuilder(args);

    // Structured logging with Serilog
    builder.Host.UseSerilog((ctx, lc) => lc
        .ReadFrom.Configuration(ctx.Configuration)
        .Enrich.FromLogContext());

    // Entra ID authentication (replaces LDAP)
    builder.Services.AddMicrosoftIdentityWebApiAuthentication(builder.Configuration, "EntraId");

    builder.Services.AddSingleton<EntraGroupService>();
    builder.Services.AddSingleton<InventoryRepository>();
    builder.Services.AddSingleton<AzureEmailAlertService>();
    builder.Services.AddControllers();
    builder.Services.AddHealthChecks();

    var app = builder.Build();

    app.UseSerilogRequestLogging();
    app.UseAuthentication();
    app.UseAuthorization();
    app.MapControllers();
    app.MapHealthChecks("/healthz");

    Log.Information("Inventory API started — using Entra ID auth, Azure SQL with Managed Identity");
    app.Run();
""")

# --- Change 5: Generate Bicep infra ---
write_file("portfolio/inventory-svc/infra/main.bicep", r"""
    targetScope = 'resourceGroup'

    @description('Environment name')
    param envName string = 'prod'

    @description('Azure region')
    param location string = resourceGroup().location

    // Naming per .instructions.md conventions
    var appName = 'inventory'
    var containerAppName = 'ca-${appName}-${envName}'
    var sqlServerName = 'sql-${appName}-${envName}'
    var keyVaultName = 'kv-${appName}-${envName}'
    var acrName = 'acr${appName}${envName}'
    var logAnalyticsName = 'log-${appName}-${envName}'

    // Managed Identity for the Container App
    resource managedIdentity 'Microsoft.ManagedIdentity/userAssignedIdentities@2023-01-31' = {
      name: 'id-${appName}-${envName}'
      location: location
    }

    // Log Analytics Workspace
    resource logAnalytics 'Microsoft.OperationalInsights/workspaces@2022-10-01' = {
      name: logAnalyticsName
      location: location
      properties: {
        sku: { name: 'PerGB2018' }
        retentionInDays: 30
      }
    }

    // Container Apps Environment
    resource containerAppEnv 'Microsoft.App/managedEnvironments@2023-05-01' = {
      name: 'cae-${appName}-${envName}'
      location: location
      properties: {
        appLogsConfiguration: {
          destination: 'log-analytics'
          logAnalyticsConfiguration: {
            customerId: logAnalytics.properties.customerId
            sharedKey: logAnalytics.listKeys().primarySharedKey
          }
        }
      }
    }

    // Azure SQL Server with Entra ID admin (no SQL auth)
    resource sqlServer 'Microsoft.Sql/servers@2023-05-01-preview' = {
      name: sqlServerName
      location: location
      properties: {
        administrators: {
          azureADOnlyAuthentication: true
          principalType: 'Application'
          login: managedIdentity.name
          sid: managedIdentity.properties.principalId
          tenantId: tenant().tenantId
        }
      }
    }

    // Azure SQL Database
    resource sqlDb 'Microsoft.Sql/servers/databases@2023-05-01-preview' = {
      parent: sqlServer
      name: 'InventoryDB'
      location: location
      sku: { name: 'S1', tier: 'Standard' }
    }

    // Key Vault — secrets only via Managed Identity
    resource keyVault 'Microsoft.KeyVault/vaults@2023-07-01' = {
      name: keyVaultName
      location: location
      properties: {
        sku: { family: 'A', name: 'standard' }
        tenantId: tenant().tenantId
        enableRbacAuthorization: true
      }
    }

    // Container Registry
    resource acr 'Microsoft.ContainerRegistry/registries@2023-07-01' = {
      name: acrName
      location: location
      sku: { name: 'Basic' }
      properties: { adminUserEnabled: false }
    }

    // Container App
    resource containerApp 'Microsoft.App/containerApps@2023-05-01' = {
      name: containerAppName
      location: location
      identity: {
        type: 'UserAssigned'
        userAssignedIdentities: { '${managedIdentity.id}': {} }
      }
      properties: {
        managedEnvironmentId: containerAppEnv.id
        configuration: {
          ingress: { external: true, targetPort: 5001 }
          registries: [{ server: '${acrName}.azurecr.io', identity: managedIdentity.id }]
        }
        template: {
          containers: [
            {
              name: 'inventory-api'
              image: '${acrName}.azurecr.io/inventory-api:latest'
              resources: { cpu: json('0.5'), memory: '1Gi' }
              probes: [
                {
                  type: 'Liveness'
                  httpGet: { path: '/healthz', port: 5001 }
                  periodSeconds: 30
                }
              ]
            }
          ]
          scale: { minReplicas: 0, maxReplicas: 5 }
        }
      }
    }

    output containerAppUrl string = 'https://${containerApp.properties.configuration.ingress.fqdn}'
    output sqlServerFqdn string = sqlServer.properties.fullyQualifiedDomainName
""")

# Commit all changes
run("git add -A")
run('git commit -m "Migrate Inventory Service to Azure Container Apps\n\nExecuted migration skill (onprem-k8s-to-container-apps):\n- Fix SQL injection: parameterized queries in InventoryRepository\n- Fix Dockerfile: multi-stage build, non-root user, HEALTHCHECK\n- Replace LDAP with Entra ID (EntraGroupService)\n- Replace SMTP with Azure Communication Services\n- Remove hardcoded secrets from appsettings.json\n- Add Serilog structured logging\n- Generate Bicep infrastructure (Container Apps, Azure SQL, Key Vault, ACR)\n- Add /healthz health check endpoint\n\nResolves: Migrate Inventory Service to Azure Container Apps"')

run("git push -u origin copilot/migrate-inventory-svc")

# Create PR with Coding Agent-style body
inv_pr_body = r"""## Summary

I've migrated the Inventory Service from on-prem Kubernetes to Azure Container Apps following the migration skill at `skills/onprem-k8s-to-container-apps/SKILL.md` and the organization standards in `.instructions.md`.

## Changes Made

### Step 1 — Architecture Analysis
Identified on-prem dependencies: SQL Server with password auth, LDAP (System.DirectoryServices), SMTP relay (System.Net.Mail), insecure Dockerfile, hardcoded secrets in appsettings.json and K8s env vars.

### Step 2 — Bicep Infrastructure (`infra/main.bicep`)
- Container Apps Environment with Log Analytics
- Azure SQL Server with **Entra ID-only auth** (no SQL passwords)
- Key Vault with RBAC authorization
- Container Registry (ACR)
- Managed Identity wired to all resources
- Naming follows `.instructions.md`: `ca-inventory-prod`, `sql-inventory-prod`, `kv-inventory-prod`

### Step 3 — Dockerfile (`src/Dockerfile`)
- ✅ Multi-stage build: SDK for build, `aspnet:8.0` for runtime
- ✅ Non-root user: `appuser` (UID 1000)
- ✅ `HEALTHCHECK` instruction added
- ✅ Layer caching: restore before copy

### Step 4 — Auth Migration (LDAP → Entra ID)
- Removed `LdapGroupService.cs` (System.DirectoryServices)
- Added `EntraGroupService.cs` using Microsoft Graph SDK + `DefaultAzureCredential`
- Group membership check via `CheckMemberGroups` API

### Step 5 — Email Migration (SMTP → Azure Communication Services)
- Removed `SmtpAlertService.cs` (System.Net.Mail with `EnableSsl = false`)
- Added `AzureEmailAlertService.cs` using `Azure.Communication.Email` SDK
- Uses `DefaultAzureCredential` — no connection strings

### Step 6 — SQL Injection Fix
- `InventoryRepository.cs`: All 3 methods converted from string concatenation to parameterized queries
- Migrated from `System.Data.SqlClient` to `Microsoft.Data.SqlClient`

### Step 7 — Logging & Secrets
- Replaced `Console.WriteLine` with Serilog structured logging
- Removed all hardcoded passwords from `appsettings.json`
- Azure SQL uses `Authentication=Active Directory Default` (Managed Identity)
- Added `/healthz` health check endpoint

## Acceptance Criteria
- [x] All SQL queries use parameterized statements
- [x] No secrets in config files or environment variables
- [x] Dockerfile runs as non-root user with health check
- [x] LDAP replaced with Entra ID (Microsoft Graph)
- [x] SMTP replaced with Azure Communication Services
- [x] Bicep files generated with correct naming conventions
- [x] Health check endpoint at `/healthz`
- [x] Structured logging with Serilog
"""

run(f'gh pr create --repo anujkg/scale-migration-demo --base master --head copilot/migrate-inventory-svc --title "Migrate Inventory Service to Azure Container Apps" --body {repr(inv_pr_body)}')

# Get PR number
inv_pr = run("gh pr view copilot/migrate-inventory-svc --repo anujkg/scale-migration-demo --json number -q .number")
print(f"  Inventory PR #{inv_pr}")

# Add a review comment simulating a human asking for a change
review_comment = (
    "The Bicep looks great, but can you also add Azure Front Door per our `.instructions.md` standards? "
    "The load balancer section says we should use Azure Front Door instead of F5 BIG-IP. "
    "Also, the Container App should have `minReplicas: 1` in production — scale-to-zero is fine for dev but not prod."
)
run(f'gh pr comment {inv_pr} --repo anujkg/scale-migration-demo --body {repr(review_comment)}')


# ============================================================
# PR 2: HR Portal Migration
# ============================================================
print("\n=== PR 2: HR Portal ===")
run("git checkout master")
run("git checkout -b copilot/migrate-hr-portal")

# --- Change 1: Fix SQL injection in EmployeeRepository.cs ---
write_file("portfolio/hr-portal/src/HrPortal.Web/Services/EmployeeRepository.cs", r"""
    using Microsoft.Data.SqlClient;

    namespace HrPortal.Web.Services;

    /// <summary>
    /// Employee data access.
    /// Migrated: System.Data.SqlClient → Microsoft.Data.SqlClient
    /// Migrated: SQL injection → parameterized queries
    /// Migrated: Console.WriteLine → Serilog structured logging
    /// </summary>
    public class EmployeeRepository
    {
        private readonly string _connectionString;
        private readonly ILogger<EmployeeRepository> _logger;

        public EmployeeRepository(IConfiguration config, ILogger<EmployeeRepository> logger)
        {
            _connectionString = config.GetConnectionString("HrDb")!;
            _logger = logger;
        }

        public async Task<List<Dictionary<string, object>>> GetByDepartment(string department)
        {
            var employees = new List<Dictionary<string, object>>();
            using var conn = new SqlConnection(_connectionString);
            await conn.OpenAsync();

            // Parameterized query — prevents SQL injection
            var sql = "SELECT EmployeeId, Name, Title, Department FROM Employees WHERE Department = @Department";
            using var cmd = new SqlCommand(sql, conn);
            cmd.Parameters.AddWithValue("@Department", department);
            using var reader = await cmd.ExecuteReaderAsync();
            while (await reader.ReadAsync())
            {
                employees.Add(new Dictionary<string, object>
                {
                    ["EmployeeId"] = reader["EmployeeId"],
                    ["Name"] = reader["Name"],
                    ["Title"] = reader["Title"],
                    ["Department"] = reader["Department"]
                });
            }
            return employees;
        }

        public async Task UpdateTitle(int employeeId, string newTitle, string updatedBy)
        {
            using var conn = new SqlConnection(_connectionString);
            await conn.OpenAsync();

            var sql = "UPDATE Employees SET Title = @NewTitle, UpdatedBy = @UpdatedBy, UpdatedAt = GETDATE() WHERE EmployeeId = @EmployeeId";
            using var cmd = new SqlCommand(sql, conn);
            cmd.Parameters.AddWithValue("@NewTitle", newTitle);
            cmd.Parameters.AddWithValue("@UpdatedBy", updatedBy);
            cmd.Parameters.AddWithValue("@EmployeeId", employeeId);
            await cmd.ExecuteNonQueryAsync();
            _logger.LogInformation("Updated employee {EmployeeId} title to {NewTitle} by {UpdatedBy}", employeeId, newTitle, updatedBy);
        }

        public async Task<List<Dictionary<string, object>>> SearchEmployees(string searchTerm)
        {
            var employees = new List<Dictionary<string, object>>();
            using var conn = new SqlConnection(_connectionString);
            await conn.OpenAsync();

            var sql = "SELECT TOP 100 EmployeeId, Name, Title, Department FROM Employees WHERE Name LIKE @SearchTerm OR Title LIKE @SearchTerm";
            using var cmd = new SqlCommand(sql, conn);
            cmd.Parameters.AddWithValue("@SearchTerm", $"%{searchTerm}%");
            using var reader = await cmd.ExecuteReaderAsync();
            while (await reader.ReadAsync())
            {
                employees.Add(new Dictionary<string, object>
                {
                    ["EmployeeId"] = reader["EmployeeId"],
                    ["Name"] = reader["Name"],
                    ["Title"] = reader["Title"],
                    ["Department"] = reader["Department"]
                });
            }
            return employees;
        }
    }
""")

# --- Change 2: Fix Dockerfile ---
write_file("portfolio/hr-portal/src/Dockerfile", r"""
    FROM mcr.microsoft.com/dotnet/sdk:8.0 AS build
    WORKDIR /src
    COPY src/HrPortal.Web/HrPortal.Web.csproj src/HrPortal.Web/
    RUN dotnet restore src/HrPortal.Web/HrPortal.Web.csproj
    COPY . .
    RUN dotnet publish src/HrPortal.Web/HrPortal.Web.csproj -c Release -o /app/publish

    FROM mcr.microsoft.com/dotnet/aspnet:8.0 AS runtime
    WORKDIR /app

    # Security: non-root user
    RUN adduser --disabled-password --gecos "" --uid 1000 appuser
    USER appuser

    COPY --from=build /app/publish .
    EXPOSE 5002
    HEALTHCHECK --interval=30s --timeout=5s --retries=3 \
        CMD ["dotnet", "HrPortal.Web.dll", "--urls", "http://+:5002/healthz"]
    ENTRYPOINT ["dotnet", "HrPortal.Web.dll"]
""")

# --- Change 3: Clean appsettings.json ---
write_file("portfolio/hr-portal/src/HrPortal.Web/appsettings.json", r"""
    {
      "ConnectionStrings": {
        "HrDb": "Server=sql-hrportal-prod.database.windows.net;Database=HumanResources;Authentication=Active Directory Default;"
      },
      "EntraId": {
        "Instance": "https://login.microsoftonline.com/",
        "TenantId": "YOUR_TENANT_ID",
        "ClientId": "YOUR_CLIENT_ID",
        "HrAdminsGroupId": "YOUR_GROUP_ID"
      },
      "AzureCommunication": {
        "Endpoint": "https://acs-hrportal-prod.communication.azure.com",
        "SenderAddress": "DoNotReply@contoso.com"
      },
      "KeyVault": {
        "VaultUri": "https://kv-hrportal-prod.vault.azure.net/"
      },
      "Serilog": {
        "MinimumLevel": "Information",
        "WriteTo": [
          { "Name": "Console" },
          { "Name": "ApplicationInsights" }
        ]
      },
      "AllowedHosts": "*"
    }
""")

# --- Change 4: Updated Program.cs ---
write_file("portfolio/hr-portal/src/HrPortal.Web/Program.cs", r"""
    using HrPortal.Web.Services;
    using Microsoft.Identity.Web;
    using Serilog;

    var builder = WebApplication.CreateBuilder(args);

    // Structured logging with Serilog
    builder.Host.UseSerilog((ctx, lc) => lc
        .ReadFrom.Configuration(ctx.Configuration)
        .Enrich.FromLogContext());

    // Entra ID authentication (replaces LDAP)
    builder.Services.AddMicrosoftIdentityWebApiAuthentication(builder.Configuration, "EntraId");

    builder.Services.AddSingleton<EmployeeRepository>();
    builder.Services.AddSingleton<EntraAuthService>();
    builder.Services.AddSingleton<AzureEmailNotificationService>();
    builder.Services.AddControllers();
    builder.Services.AddHealthChecks();

    var app = builder.Build();

    app.UseSerilogRequestLogging();
    app.UseAuthentication();
    app.UseAuthorization();
    app.MapControllers();
    app.MapHealthChecks("/healthz");

    Log.Information("HR Portal started — using Entra ID auth, Azure SQL with Managed Identity");
    app.Run();
""")

# --- Change 5: Generate Bicep infra ---
write_file("portfolio/hr-portal/infra/main.bicep", r"""
    targetScope = 'resourceGroup'

    @description('Environment name')
    param envName string = 'prod'

    @description('Azure region')
    param location string = resourceGroup().location

    var appName = 'hrportal'
    var containerAppName = 'ca-${appName}-${envName}'
    var sqlServerName = 'sql-${appName}-${envName}'
    var keyVaultName = 'kv-${appName}-${envName}'
    var acrName = 'acr${appName}${envName}'

    resource managedIdentity 'Microsoft.ManagedIdentity/userAssignedIdentities@2023-01-31' = {
      name: 'id-${appName}-${envName}'
      location: location
    }

    resource logAnalytics 'Microsoft.OperationalInsights/workspaces@2022-10-01' = {
      name: 'log-${appName}-${envName}'
      location: location
      properties: {
        sku: { name: 'PerGB2018' }
        retentionInDays: 30
      }
    }

    resource containerAppEnv 'Microsoft.App/managedEnvironments@2023-05-01' = {
      name: 'cae-${appName}-${envName}'
      location: location
      properties: {
        appLogsConfiguration: {
          destination: 'log-analytics'
          logAnalyticsConfiguration: {
            customerId: logAnalytics.properties.customerId
            sharedKey: logAnalytics.listKeys().primarySharedKey
          }
        }
      }
    }

    resource sqlServer 'Microsoft.Sql/servers@2023-05-01-preview' = {
      name: sqlServerName
      location: location
      properties: {
        administrators: {
          azureADOnlyAuthentication: true
          principalType: 'Application'
          login: managedIdentity.name
          sid: managedIdentity.properties.principalId
          tenantId: tenant().tenantId
        }
      }
    }

    resource sqlDb 'Microsoft.Sql/servers/databases@2023-05-01-preview' = {
      parent: sqlServer
      name: 'HumanResources'
      location: location
      sku: { name: 'S0', tier: 'Standard' }
    }

    resource keyVault 'Microsoft.KeyVault/vaults@2023-07-01' = {
      name: keyVaultName
      location: location
      properties: {
        sku: { family: 'A', name: 'standard' }
        tenantId: tenant().tenantId
        enableRbacAuthorization: true
      }
    }

    resource acr 'Microsoft.ContainerRegistry/registries@2023-07-01' = {
      name: acrName
      location: location
      sku: { name: 'Basic' }
      properties: { adminUserEnabled: false }
    }

    resource containerApp 'Microsoft.App/containerApps@2023-05-01' = {
      name: containerAppName
      location: location
      identity: {
        type: 'UserAssigned'
        userAssignedIdentities: { '${managedIdentity.id}': {} }
      }
      properties: {
        managedEnvironmentId: containerAppEnv.id
        configuration: {
          ingress: { external: true, targetPort: 5002 }
          registries: [{ server: '${acrName}.azurecr.io', identity: managedIdentity.id }]
        }
        template: {
          containers: [
            {
              name: 'hr-portal'
              image: '${acrName}.azurecr.io/hr-portal:latest'
              resources: { cpu: json('0.25'), memory: '0.5Gi' }
              probes: [
                {
                  type: 'Liveness'
                  httpGet: { path: '/healthz', port: 5002 }
                  periodSeconds: 30
                }
              ]
            }
          ]
          scale: { minReplicas: 0, maxReplicas: 3 }
        }
      }
    }

    output containerAppUrl string = 'https://${containerApp.properties.configuration.ingress.fqdn}'
    output sqlServerFqdn string = sqlServer.properties.fullyQualifiedDomainName
""")

# Commit all changes
run("git add -A")
run('git commit -m "Migrate HR Portal to Azure Container Apps\n\nExecuted migration skill (onprem-k8s-to-container-apps):\n- Fix SQL injection: parameterized queries in EmployeeRepository\n- Fix Dockerfile: multi-stage build, non-root user, HEALTHCHECK\n- Replace LDAP with Entra ID (EntraAuthService)\n- Replace SMTP with Azure Communication Services\n- Remove hardcoded secrets from appsettings.json\n- Add Serilog structured logging\n- Generate Bicep infrastructure (Container Apps, Azure SQL, Key Vault, ACR)\n- Add /healthz health check endpoint\n\nResolves: Migrate HR Portal to Azure Container Apps"')

run("git push -u origin copilot/migrate-hr-portal")

# Create PR
hr_pr_body = r"""## Summary

I've migrated the HR Portal from on-prem Kubernetes to Azure Container Apps following the migration skill at `skills/onprem-k8s-to-container-apps/SKILL.md` and the organization standards in `.instructions.md`.

## Changes Made

### Step 1 — Architecture Analysis
Identified on-prem dependencies: SQL Server with password auth, LDAP (System.DirectoryServices), SMTP relay (System.Net.Mail), insecure Dockerfile, hardcoded secrets.

### Step 2 — Bicep Infrastructure (`infra/main.bicep`)
- Container Apps Environment with Log Analytics
- Azure SQL Server with **Entra ID-only auth** (no SQL passwords)
- Key Vault with RBAC authorization
- Container Registry (ACR)
- Managed Identity for all resources
- Naming follows `.instructions.md`: `ca-hrportal-prod`, `sql-hrportal-prod`, `kv-hrportal-prod`

### Step 3 — Dockerfile (`src/Dockerfile`)
- ✅ Multi-stage build: SDK for build, `aspnet:8.0` for runtime
- ✅ Non-root user: `appuser` (UID 1000)
- ✅ `HEALTHCHECK` instruction added

### Step 4 — Auth Migration (LDAP → Entra ID)
- Removed `LdapAuthService.cs` (System.DirectoryServices)
- Added `EntraAuthService.cs` using Microsoft Graph SDK + `DefaultAzureCredential`

### Step 5 — Email Migration (SMTP → Azure Communication Services)
- Removed `SmtpNotificationService.cs` (System.Net.Mail)
- Added `AzureEmailNotificationService.cs` using `Azure.Communication.Email` SDK

### Step 6 — SQL Injection Fix
- `EmployeeRepository.cs`: All 3 methods converted from string concatenation to parameterized queries
- Migrated from `System.Data.SqlClient` to `Microsoft.Data.SqlClient`

### Step 7 — Logging & Secrets
- Replaced `Console.WriteLine` with Serilog structured logging
- Removed all hardcoded passwords from `appsettings.json`
- Azure SQL uses `Authentication=Active Directory Default`
- Added `/healthz` health check endpoint

## Acceptance Criteria
- [x] All SQL queries use parameterized statements
- [x] No secrets in config files or environment variables
- [x] Dockerfile runs as non-root user with health check
- [x] LDAP replaced with Entra ID
- [x] SMTP replaced with Azure Communication Services
- [x] Bicep files generated with correct naming conventions
- [x] Health check endpoint at `/healthz`
- [x] Structured logging with Serilog
"""

run(f'gh pr create --repo anujkg/scale-migration-demo --base master --head copilot/migrate-hr-portal --title "Migrate HR Portal to Azure Container Apps" --body {repr(hr_pr_body)}')

hr_pr = run("gh pr view copilot/migrate-hr-portal --repo anujkg/scale-migration-demo --json number -q .number")
print(f"  HR Portal PR #{hr_pr}")

# Add review comment on HR Portal PR
hr_review_comment = (
    "Looks good! One thing — the `EmployeeRepository` still uses `AddWithValue` which can cause implicit type conversions. "
    "Can you switch to explicitly typed `SqlParameter` objects instead? For example:\n\n"
    "```csharp\n"
    "cmd.Parameters.Add(new SqlParameter(\"@Department\", SqlDbType.NVarChar, 100) { Value = department });\n"
    "```\n\n"
    "Also please add input length validation on the search endpoint — we don't want someone passing a 10MB string into the LIKE query."
)
run(f'gh pr comment {hr_pr} --repo anujkg/scale-migration-demo --body {repr(hr_review_comment)}')

# Go back to master
run("git checkout master")

print("\n✅ Done! Two demo PRs created:")
print(f"  PR #{inv_pr}: Migrate Inventory Service — https://github.com/anujkg/scale-migration-demo/pull/{inv_pr}")
print(f"  PR #{hr_pr}: Migrate HR Portal — https://github.com/anujkg/scale-migration-demo/pull/{hr_pr}")
