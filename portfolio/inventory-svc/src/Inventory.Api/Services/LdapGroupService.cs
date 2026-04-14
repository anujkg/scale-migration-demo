using System.DirectoryServices;

namespace Inventory.Api.Services;

/// <summary>
/// LDAP-based group membership for warehouse access control.
/// Same LDAP pattern as DOA — migrates to Entra ID with the same skill.
/// </summary>
public class LdapGroupService
{
    private readonly string _server;
    private readonly string _baseDn;
    private readonly string _bindUser;
    private readonly string _bindPassword;

    public LdapGroupService(IConfiguration config)
    {
        _server = config["Ldap:Server"]!;
        _baseDn = config["Ldap:BaseDn"]!;
        _bindUser = config["Ldap:BindUser"]!;
        _bindPassword = config["Ldap:BindPassword"]!;
    }

    public List<string> GetUserGroups(string username)
    {
        var groups = new List<string>();
        try
        {
            using var entry = new DirectoryEntry(_server + "/" + _baseDn, _bindUser, _bindPassword);
            using var searcher = new DirectorySearcher(entry)
            {
                Filter = $"(&(objectClass=user)(sAMAccountName={username}))",
                PropertiesToLoad = { "memberOf" }
            };
            var result = searcher.FindOne();
            if (result != null)
            {
                foreach (var group in result.Properties["memberOf"])
                {
                    groups.Add(group?.ToString() ?? "");
                }
            }
        }
        catch (Exception ex)
        {
            Console.WriteLine($"[LDAP] Error querying groups for {username}: {ex.Message}");
        }
        return groups;
    }

    public bool IsWarehouseManager(string username)
    {
        var groups = GetUserGroups(username);
        return groups.Any(g => g.Contains("WarehouseManagers"));
    }
}
