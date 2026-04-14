using System.Data.SqlClient;
using System.DirectoryServices;
using HrPortal.Web.Services;

var builder = WebApplication.CreateBuilder(args);

builder.Services.AddSingleton<EmployeeRepository>();
builder.Services.AddSingleton<LdapAuthService>();
builder.Services.AddSingleton<SmtpNotificationService>();

var connStr = builder.Configuration.GetConnectionString("HrDb");
Console.WriteLine($"[STARTUP] HR Portal connecting to: {connStr}");

var app = builder.Build();

app.MapControllers();

Console.WriteLine("[STARTUP] HR Portal started on port 5002");
app.Run();
