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
