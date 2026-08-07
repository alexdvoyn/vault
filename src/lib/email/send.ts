import { Resend } from "resend";

let _resend: Resend | null = null;

function getResendClient() {
  if (!_resend) {
    if (!process.env.RESEND_API_KEY) {
      throw new Error("RESEND_API_KEY environment variable is not set");
    }
    _resend = new Resend(process.env.RESEND_API_KEY);
  }
  return _resend;
}

interface SendAssessmentEmailParams {
  to: string;
  vendorName: string;
  companyName: string;
  assessmentUrl: string;
  expiresAt: string;
}

export async function sendAssessmentEmail({
  to,
  vendorName,
  companyName,
  assessmentUrl,
  expiresAt,
}: SendAssessmentEmailParams) {
  const { data, error } = await getResendClient().emails.send({
    from: "LemonVault <noreply@lemonvault.io>",
    to: [to],
    subject: `${companyName} — Vendor Security Assessment Request`,
    html: `
      <div style="font-family: sans-serif; max-width: 600px; margin: 0 auto;">
        <div style="background: #fef3c7; padding: 24px; border-radius: 8px; margin-bottom: 24px;">
          <h1 style="color: #92400e; margin: 0 0 8px 0; font-size: 24px;">🍋 LemonVault</h1>
          <p style="color: #78350f; margin: 0;">Vendor Risk Assessment</p>
        </div>
        
        <p>Hello ${vendorName} team,</p>
        
        <p><strong>${companyName}</strong> has requested that you complete a vendor security assessment as part of their supply chain risk management process.</p>
        
        <p>This assessment helps ensure compliance with EU regulations (NIS2/DORA) and takes approximately 10-15 minutes to complete.</p>
        
        <div style="text-align: center; margin: 32px 0;">
          <a href="${assessmentUrl}" style="background: #f59e0b; color: #000; padding: 14px 32px; border-radius: 6px; text-decoration: none; font-weight: bold; display: inline-block;">
            Complete Assessment →
          </a>
        </div>
        
        <p style="color: #6b7280; font-size: 14px;">
          This link expires on ${new Date(expiresAt).toLocaleDateString("en-IE")}. 
          No account or login is required.
        </p>
        
        <hr style="border: none; border-top: 1px solid #e5e7eb; margin: 24px 0;" />
        
        <p style="color: #9ca3af; font-size: 12px;">
          Powered by LemonVault — Vendor Risk Management for EU SMEs
        </p>
      </div>
    `,
  });

  if (error) {
    throw new Error(`Failed to send assessment email: ${error.message}`);
  }

  return data;
}

interface SendReminderEmailParams {
  to: string;
  vendorName: string;
  reviewDate: string;
  vendorUrl: string;
}

export async function sendReviewReminderEmail({
  to,
  vendorName,
  reviewDate,
  vendorUrl,
}: SendReminderEmailParams) {
  const { data, error } = await getResendClient().emails.send({
    from: "LemonVault <noreply@lemonvault.io>",
    to: [to],
    subject: `Vendor review due: ${vendorName}`,
    html: `
      <div style="font-family: sans-serif; max-width: 600px; margin: 0 auto;">
        <div style="background: #fef3c7; padding: 24px; border-radius: 8px; margin-bottom: 24px;">
          <h1 style="color: #92400e; margin: 0 0 8px 0; font-size: 24px;">🍋 LemonVault</h1>
          <p style="color: #78350f; margin: 0;">Review Reminder</p>
        </div>
        
        <p>A vendor review is due:</p>
        
        <div style="background: #f9fafb; padding: 16px; border-radius: 6px; margin: 16px 0;">
          <p style="margin: 0;"><strong>Vendor:</strong> ${vendorName}</p>
          <p style="margin: 8px 0 0;"><strong>Review due:</strong> ${new Date(reviewDate).toLocaleDateString("en-IE")}</p>
        </div>
        
        <div style="text-align: center; margin: 32px 0;">
          <a href="${vendorUrl}" style="background: #f59e0b; color: #000; padding: 14px 32px; border-radius: 6px; text-decoration: none; font-weight: bold; display: inline-block;">
            Review Vendor →
          </a>
        </div>
        
        <hr style="border: none; border-top: 1px solid #e5e7eb; margin: 24px 0;" />
        <p style="color: #9ca3af; font-size: 12px;">
          Powered by LemonVault — Vendor Risk Management for EU SMEs
        </p>
      </div>
    `,
  });

  if (error) {
    throw new Error(`Failed to send reminder email: ${error.message}`);
  }

  return data;
}
