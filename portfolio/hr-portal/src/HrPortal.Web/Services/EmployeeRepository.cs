using System.Data.SqlClient;

namespace HrPortal.Web.Services;

/// <summary>
/// Employee data access — same ADO.NET anti-patterns as DOA and Inventory.
/// This demonstrates the SAME skill fixes the SAME issues across different apps.
/// </summary>
public class EmployeeRepository
{
    private readonly string _connectionString;

    public EmployeeRepository(IConfiguration config)
    {
        _connectionString = config.GetConnectionString("HrDb")!;
    }

    public async Task<List<Dictionary<string, object>>> GetByDepartment(string department)
    {
        var employees = new List<Dictionary<string, object>>();
        using var conn = new SqlConnection(_connectionString);
        await conn.OpenAsync();

        // SQL INJECTION: same pattern — string concat in WHERE
        var sql = $"SELECT EmployeeId, Name, Title, Department FROM Employees WHERE Department = '{department}'";
        using var cmd = new SqlCommand(sql, conn);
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

        // SQL INJECTION: string interpolation
        var sql = $"UPDATE Employees SET Title = '{newTitle}', UpdatedBy = '{updatedBy}', UpdatedAt = GETDATE() WHERE EmployeeId = {employeeId}";
        using var cmd = new SqlCommand(sql, conn);
        await cmd.ExecuteNonQueryAsync();
        Console.WriteLine($"[HR] Updated employee {employeeId} title to '{newTitle}'");
    }

    public async Task<List<Dictionary<string, object>>> SearchEmployees(string searchTerm)
    {
        var employees = new List<Dictionary<string, object>>();
        using var conn = new SqlConnection(_connectionString);
        await conn.OpenAsync();

        // SQL INJECTION: LIKE with string concat
        var sql = $"SELECT TOP 100 EmployeeId, Name, Title, Department FROM Employees WHERE Name LIKE '%{searchTerm}%' OR Title LIKE '%{searchTerm}%'";
        using var cmd = new SqlCommand(sql, conn);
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
