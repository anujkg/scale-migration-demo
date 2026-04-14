using System.Data.SqlClient;
using System.DirectoryServices;
using Inventory.Api.Services;

var builder = WebApplication.CreateBuilder(args);

// LDAP auth — same pattern as DOA
builder.Services.AddSingleton<LdapGroupService>();
builder.Services.AddSingleton<InventoryRepository>();
builder.Services.AddSingleton<SmtpAlertService>();

// SQL connection — password in config, same anti-pattern
var connStr = builder.Configuration.GetConnectionString("InventoryDb");
Console.WriteLine($"[STARTUP] Connecting to SQL: {connStr}");

var app = builder.Build();

app.MapControllers();

Console.WriteLine("[STARTUP] Inventory API started on port 5001");
app.Run();
