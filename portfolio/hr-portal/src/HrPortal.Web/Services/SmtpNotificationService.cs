using System.Net.Mail;

namespace HrPortal.Web.Services;

/// <summary>
/// Sends HR notifications (onboarding, promotions, etc.) via on-prem SMTP.
/// Same pattern as DOA and Inventory — migrates to Azure Communication Services.
/// </summary>
public class SmtpNotificationService
{
    private readonly string _host;
    private readonly int _port;
    private readonly string _from;

    public SmtpNotificationService(IConfiguration config)
    {
        _host = config["Smtp:Host"]!;
        _port = config.GetValue<int>("Smtp:Port");
        _from = config["Smtp:From"]!;
    }

    public async Task SendOnboardingEmail(string employeeName, string managerEmail)
    {
        using var client = new SmtpClient(_host, _port)
        {
            EnableSsl = false,  // Internal relay — no TLS
            DeliveryMethod = SmtpDeliveryMethod.Network,
        };

        var message = new MailMessage(
            _from,
            managerEmail,
            $"New Employee Onboarding: {employeeName}",
            $"A new employee '{employeeName}' has been added to the system.\n\n" +
            "Please complete the onboarding checklist in the HR Portal.\n\n" +
            "— HR System"
        );

        await client.SendMailAsync(message);
        Console.WriteLine($"[SMTP] Onboarding email sent for {employeeName}");
    }

    public async Task SendPromotionNotification(string employeeName, string newTitle, string hrEmail)
    {
        using var client = new SmtpClient(_host, _port)
        {
            EnableSsl = false,
            DeliveryMethod = SmtpDeliveryMethod.Network,
        };

        var message = new MailMessage(
            _from,
            hrEmail,
            $"Promotion Processed: {employeeName}",
            $"Employee '{employeeName}' has been promoted to '{newTitle}'.\n\n" +
            "Records have been updated in the HR database.\n\n" +
            "— HR System"
        );

        await client.SendMailAsync(message);
        Console.WriteLine($"[SMTP] Promotion notification sent for {employeeName}");
    }
}
