using System.Data.SqlClient;

namespace Inventory.Api.Services;

/// <summary>
/// Repository for warehouse inventory items.
/// Same ADO.NET + SQL injection patterns found across the portfolio.
/// </summary>
public class InventoryRepository
{
    private readonly string _connectionString;

    public InventoryRepository(IConfiguration config)
    {
        _connectionString = config.GetConnectionString("InventoryDb")!;
    }

    public async Task<List<Dictionary<string, object>>> GetItemsByWarehouse(string warehouseCode)
    {
        var items = new List<Dictionary<string, object>>();
        using var conn = new SqlConnection(_connectionString);
        await conn.OpenAsync();

        // SQL INJECTION: string concatenation — same pattern as DOA OrderRepository
        var sql = $"SELECT ItemId, Name, Quantity, Location FROM Items WHERE WarehouseCode = '{warehouseCode}'";
        using var cmd = new SqlCommand(sql, conn);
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

        // SQL INJECTION: string interpolation in UPDATE
        var sql = $"UPDATE Items SET Quantity = {newQty}, UpdatedBy = '{updatedBy}', UpdatedAt = GETDATE() WHERE ItemId = {itemId}";
        using var cmd = new SqlCommand(sql, conn);
        await cmd.ExecuteNonQueryAsync();
        Console.WriteLine($"[INVENTORY] Updated item {itemId} qty to {newQty} by {updatedBy}");
    }

    public async Task<List<Dictionary<string, object>>> SearchItems(string searchTerm)
    {
        var items = new List<Dictionary<string, object>>();
        using var conn = new SqlConnection(_connectionString);
        await conn.OpenAsync();

        // SQL INJECTION: LIKE with string concat
        var sql = $"SELECT TOP 50 ItemId, Name, Quantity, WarehouseCode FROM Items WHERE Name LIKE '%{searchTerm}%'";
        using var cmd = new SqlCommand(sql, conn);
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
