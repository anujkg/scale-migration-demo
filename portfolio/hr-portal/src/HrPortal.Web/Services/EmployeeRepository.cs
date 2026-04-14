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
