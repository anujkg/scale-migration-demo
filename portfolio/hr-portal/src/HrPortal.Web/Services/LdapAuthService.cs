using System.DirectoryServices;

namespace HrPortal.Web.Services;

/// <summary>
/// LDAP auth for HR portal — identical pattern to DOA and Inventory.
/// Demonstrates: one skill migration pattern works for all three.
/// </summary>
public class LdapAuthService
{
    private readonly string _server;
    private readonly string _baseDn;
    private readonly string _bindUser;
    private readonly string _bindPassword;

    public LdapAuthService(IConfiguration config)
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
            Console.WriteLine($"[LDAP] Error for {username}: {ex.Message}");
        }
        return groups;
    }

    public bool IsHrAdmin(string username)
    {
        var groups = GetUserGroups(username);
        return groups.Any(g => g.Contains("HRAdministrators"));
    }
}
