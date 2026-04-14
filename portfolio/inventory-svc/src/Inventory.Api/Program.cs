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
