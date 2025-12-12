// Resend Email Integration
import { Resend } from 'resend';

async function getCredentials() {
  const hostname = process.env.REPLIT_CONNECTORS_HOSTNAME;
  const xReplitToken = process.env.REPL_IDENTITY 
    ? 'repl ' + process.env.REPL_IDENTITY 
    : process.env.WEB_REPL_RENEWAL 
    ? 'depl ' + process.env.WEB_REPL_RENEWAL 
    : null;

  if (!xReplitToken) {
    throw new Error('X_REPLIT_TOKEN not found for repl/depl');
  }

  const connectionSettings = await fetch(
    'https://' + hostname + '/api/v2/connection?include_secrets=true&connector_names=resend',
    {
      headers: {
        'Accept': 'application/json',
        'X_REPLIT_TOKEN': xReplitToken
      }
    }
  ).then(res => res.json()).then(data => data.items?.[0]);

  if (!connectionSettings || (!connectionSettings.settings.api_key)) {
    throw new Error('Resend not connected');
  }
  return { apiKey: connectionSettings.settings.api_key, fromEmail: connectionSettings.settings.from_email };
}

// Always create a fresh client per request to avoid token expiry issues
export async function getResendClient() {
  const { apiKey, fromEmail } = await getCredentials();
  return {
    client: new Resend(apiKey),
    fromEmail
  };
}

export async function sendContactEmail(name: string, email: string) {
  const { client, fromEmail } = await getResendClient();
  
  console.log("Sending email via Resend...");
  console.log("From:", fromEmail);
  console.log("To: fcore2407@gmail.com");
  
  const result = await client.emails.send({
    from: fromEmail,
    to: 'fcore2407@gmail.com',
    subject: 'Neue Luna Interessentenanmeldung',
    html: `
      <h2>Neue Interessentenanmeldung</h2>
      <p><strong>Name:</strong> ${name}</p>
      <p><strong>E-Mail:</strong> ${email}</p>
      <hr>
      <p>Diese Person hat sich über das Kontaktformular auf der Luna Landing Page angemeldet.</p>
    `
  });
  
  console.log("Resend response:", JSON.stringify(result, null, 2));
  
  if (result.error) {
    throw new Error(result.error.message || "E-Mail konnte nicht gesendet werden");
  }
  
  return result;
}
