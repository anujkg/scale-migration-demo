using Inventory.Api.Services;
using Microsoft.AspNetCore.Mvc;

namespace Inventory.Api.Controllers;

[ApiController]
[Route("api/[controller]")]
public class ItemsController : ControllerBase
{
    private readonly InventoryRepository _repo;
    private readonly LdapGroupService _ldap;
    private readonly SmtpAlertService _alerts;

    public ItemsController(InventoryRepository repo, LdapGroupService ldap, SmtpAlertService alerts)
    {
        _repo = repo;
        _ldap = ldap;
        _alerts = alerts;
    }

    [HttpGet("warehouse/{warehouseCode}")]
    public async Task<IActionResult> GetByWarehouse(string warehouseCode)
    {
        // No input validation — warehouse code goes straight to SQL
        var items = await _repo.GetItemsByWarehouse(warehouseCode);
        return Ok(items);
    }

    [HttpGet("search")]
    public async Task<IActionResult> Search([FromQuery] string q)
    {
        // Search term goes directly into LIKE clause — SQL injection
        var items = await _repo.SearchItems(q);
        return Ok(items);
    }

    [HttpPut("{itemId}/quantity")]
    public async Task<IActionResult> UpdateQuantity(int itemId, [FromBody] UpdateQuantityRequest request)
    {
        var username = User.Identity?.Name ?? "anonymous";

        // Check LDAP group for manager access
        if (!_ldap.IsWarehouseManager(username))
        {
            return Forbid("Only warehouse managers can update quantities");
        }

        await _repo.UpdateQuantity(itemId, request.NewQuantity, username);

        // Send alert if low stock
        if (request.NewQuantity < 10)
        {
            await _alerts.SendLowStockAlert($"Item-{itemId}", request.NewQuantity, request.WarehouseCode);
        }

        return Ok(new { itemId, newQuantity = request.NewQuantity });
    }
}

public record UpdateQuantityRequest(int NewQuantity, string WarehouseCode);
