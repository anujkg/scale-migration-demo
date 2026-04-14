using Microsoft.Graph;
using Azure.Identity;

namespace Inventory.Api.Services;

/// <summary>
/// Entra ID group membership for warehouse access control.
/// Migrated from: LdapGroupService (System.DirectoryServices)
/// Migrated to: Microsoft Graph SDK with DefaultAzureCredential
/// </summary>
public class EntraGroupService
{
    private readonly GraphServiceClient _graphClient;
    private readonly string _warehouseManagersGroupId;
    private readonly ILogger<EntraGroupService> _logger;

    public EntraGroupService(IConfiguration config, ILogger<EntraGroupService> logger)
    {
        _logger = logger;
        _warehouseManagersGroupId = config["EntraId:WarehouseManagersGroupId"]!;

        var credential = new DefaultAzureCredential();
        _graphClient = new GraphServiceClient(credential);
    }

    public async Task<List<string>> GetUserGroupsAsync(string userPrincipalName)
    {
        var groups = new List<string>();
        try
        {
            var memberOf = await _graphClient.Users[userPrincipalName].MemberOf.GetAsync();
            if (memberOf?.Value != null)
            {
                foreach (var directoryObject in memberOf.Value)
                {
                    if (directoryObject is Microsoft.Graph.Models.Group group)
                    {
                        groups.Add(group.DisplayName ?? group.Id ?? "");
                    }
                }
            }
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Error querying Entra ID groups for {User}", userPrincipalName);
        }
        return groups;
    }

    public async Task<bool> IsWarehouseManagerAsync(string userPrincipalName)
    {
        try
        {
            var result = await _graphClient.Users[userPrincipalName]
                .CheckMemberGroups
                .PostAsCheckMemberGroupsPostResponseAsync(
                    new Microsoft.Graph.Users.Item.CheckMemberGroups.CheckMemberGroupsPostRequestBody
                    {
                        GroupIds = new List<string> { _warehouseManagersGroupId }
                    });

            return result?.Value?.Contains(_warehouseManagersGroupId) == true;
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Error checking warehouse manager membership for {User}", userPrincipalName);
            return false;
        }
    }
}
