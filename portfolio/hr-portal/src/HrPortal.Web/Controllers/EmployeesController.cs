using HrPortal.Web.Services;
using Microsoft.AspNetCore.Mvc;

namespace HrPortal.Web.Controllers;

[ApiController]
[Route("api/[controller]")]
public class EmployeesController : ControllerBase
{
    private readonly EmployeeRepository _repo;
    private readonly LdapAuthService _ldap;
    private readonly SmtpNotificationService _notifications;

    public EmployeesController(EmployeeRepository repo, LdapAuthService ldap, SmtpNotificationService notifications)
    {
        _repo = repo;
        _ldap = ldap;
        _notifications = notifications;
    }

    [HttpGet("department/{department}")]
    public async Task<IActionResult> GetByDepartment(string department)
    {
        var employees = await _repo.GetByDepartment(department);
        return Ok(employees);
    }

    [HttpGet("search")]
    public async Task<IActionResult> Search([FromQuery] string q)
    {
        var employees = await _repo.SearchEmployees(q);
        return Ok(employees);
    }

    [HttpPut("{employeeId}/title")]
    public async Task<IActionResult> UpdateTitle(int employeeId, [FromBody] UpdateTitleRequest request)
    {
        var username = User.Identity?.Name ?? "anonymous";

        if (!_ldap.IsHrAdmin(username))
        {
            return Forbid("Only HR Administrators can update employee titles");
        }

        await _repo.UpdateTitle(employeeId, request.NewTitle, username);
        await _notifications.SendPromotionNotification($"Employee-{employeeId}", request.NewTitle, "hr-team@contoso.com");

        return Ok(new { employeeId, newTitle = request.NewTitle });
    }
}

public record UpdateTitleRequest(string NewTitle);
