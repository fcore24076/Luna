// Spotify Integration - Replit Connector
import { SpotifyApi } from "@spotify/web-api-ts-sdk";

async function getAccessToken() {
  const hostname = process.env.REPLIT_CONNECTORS_HOSTNAME;
  const xReplitToken = process.env.REPL_IDENTITY 
    ? 'repl ' + process.env.REPL_IDENTITY 
    : process.env.WEB_REPL_RENEWAL 
    ? 'depl ' + process.env.WEB_REPL_RENEWAL 
    : null;

  console.log('Debug: hostname =', hostname);
  console.log('Debug: xReplitToken exists =', !!xReplitToken);

  if (!xReplitToken) {
    throw new Error('X_REPLIT_TOKEN not found for repl/depl');
  }

  const response = await fetch(
    'https://' + hostname + '/api/v2/connection?include_secrets=true&connector_names=spotify',
    {
      headers: {
        'Accept': 'application/json',
        'X_REPLIT_TOKEN': xReplitToken
      }
    }
  );
  
  const data = await response.json();
  console.log('Debug: Connection response items count =', data.items?.length);
  
  const connectionSettings = data.items?.[0];
  
  if (connectionSettings) {
    console.log('Debug: Has settings =', !!connectionSettings.settings);
    console.log('Debug: Has oauth =', !!connectionSettings.settings?.oauth);
    console.log('Debug: Has credentials =', !!connectionSettings.settings?.oauth?.credentials);
    console.log('Debug: Has access_token (top level) =', !!connectionSettings.settings?.access_token);
    console.log('Debug: Has access_token (oauth) =', !!connectionSettings.settings?.oauth?.credentials?.access_token);
  }
  
  const refreshToken = connectionSettings?.settings?.oauth?.credentials?.refresh_token;
  const accessToken = connectionSettings?.settings?.access_token || connectionSettings?.settings?.oauth?.credentials?.access_token;
  const clientId = connectionSettings?.settings?.oauth?.credentials?.client_id;
  const expiresIn = connectionSettings?.settings?.oauth?.credentials?.expires_in;
  
  console.log('Debug: accessToken exists =', !!accessToken);
  console.log('Debug: clientId exists =', !!clientId);
  console.log('Debug: refreshToken exists =', !!refreshToken);
  
  if (!connectionSettings || (!accessToken || !clientId || !refreshToken)) {
    throw new Error('Spotify not connected - please reconnect your Spotify account');
  }
  
  return { accessToken, clientId, refreshToken, expiresIn };
}

// WARNING: Never cache this client.
// Access tokens expire, so a new client must be created each time.
export async function getUncachableSpotifyClient() {
  const { accessToken, clientId, refreshToken, expiresIn } = await getAccessToken();

  const spotify = SpotifyApi.withAccessToken(clientId, {
    access_token: accessToken,
    token_type: "Bearer",
    expires_in: expiresIn || 3600,
    refresh_token: refreshToken,
  });

  return spotify;
}
