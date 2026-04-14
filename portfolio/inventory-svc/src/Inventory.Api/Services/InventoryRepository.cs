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
