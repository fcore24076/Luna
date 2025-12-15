// Resend Email Integration
import { Resend } from 'resend';

export function getResendClient() {
  const apiKey = process.env.RESEND_API_KEY;
  
  if (!apiKey) {
    throw new Error('RESEND_API_KEY nicht konfiguriert');
  }
  
  return {
    client: new Resend(apiKey),
    fromEmail: 'onboarding@resend.dev'
  };
}

export async function sendContactEmail(name: string, email: string) {
  const { client, fromEmail } = getResendClient();
  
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

export async function sendSpotifyAccessRequest(email: string) {
  const { client, fromEmail } = getResendClient();
  
  console.log("Sending Spotify access request email...");
  
  const result = await client.emails.send({
    from: fromEmail,
    to: 'fcore2407@gmail.com',
    subject: 'Luna: Spotify-Freischaltungsanfrage',
    html: `
      <h2>Neue Spotify-Freischaltungsanfrage</h2>
      <p>Ein Benutzer möchte Zugriff auf die Luna App erhalten.</p>
      <p><strong>Spotify E-Mail-Adresse:</strong> ${email}</p>
      <hr>
      <p>Bitte füge diese E-Mail-Adresse im Spotify Developer Dashboard unter "User Management" hinzu:</p>
      <p><a href="https://developer.spotify.com/dashboard">Spotify Developer Dashboard öffnen</a></p>
    `
  });
  
  console.log("Resend response:", JSON.stringify(result, null, 2));
  
  if (result.error) {
    throw new Error(result.error.message || "E-Mail konnte nicht gesendet werden");
  }
  
  return result;
}
