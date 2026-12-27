import { request } from '@playwright/test';

const baseURL = process.env.JELLYFIN_URL ?? 'http://127.0.0.1:8096';
const username = process.env.JELLYFIN_TEST_USER ?? 'theme-ci';
const password = process.env.JELLYFIN_TEST_PASSWORD ?? 'theme-ci-password';
const cssUrl = process.env.THEME_CSS_URL ?? 'https://cdn.jsdelivr.net/gh/alexyle/jellyfin-theme@main/glassmorphism/theme.css';

async function waitForJellyfin() {
  const client = await request.newContext();
  for (let attempt = 0; attempt < 120; attempt += 1) {
    try {
      const response = await client.get(`${baseURL}/health`, { timeout: 2000 });
      if (response.ok()) {
        await client.dispose();
        return;
      }
    } catch {}
    await new Promise((resolve) => setTimeout(resolve, 1000));
  }
  await client.dispose();
  throw new Error(`Jellyfin n'est pas prêt sur ${baseURL}`);
}

async function postJson(client, path, body, headers = {}) {
  const response = await client.post(`${baseURL}${path}`, { data: body, headers });
  if (!response.ok()) {
    throw new Error(`${path} a répondu ${response.status()}: ${await response.text()}`);
  }
  return response;
}

export default async function setupJellyfin() {
  await waitForJellyfin();
  const client = await request.newContext({ extraHTTPHeaders: { 'Content-Type': 'application/json' } });
  const startup = await client.get(`${baseURL}/Startup/Configuration`);

  if (startup.ok()) {
    await postJson(client, '/Startup/Configuration', {
      UICulture: 'fr-FR', MetadataCountryCode: 'FR', PreferredMetadataLanguage: 'fr',
    });
    // Jellyfin 10.10 initializes the first-user record when this wizard step is read.
    const firstUser = await client.get(`${baseURL}/Startup/User`);
    if (!firstUser.ok()) throw new Error(`Lecture du premier utilisateur Jellyfin impossible (${firstUser.status()}).`);
    await postJson(client, '/Startup/User', { Name: username, Password: password });
    await postJson(client, '/Startup/Complete', {});
  }

  const identity = 'MediaBrowser Client="Glassmorphism CI", Device="Playwright", DeviceId="glassmorphism-ci", Version="1.0.0"';
  const auth = await postJson(client, '/Users/AuthenticateByName', { Username: username, Pw: password }, { Authorization: identity });
  const { AccessToken } = await auth.json();
  const apiHeaders = { Authorization: `${identity}, Token="${AccessToken}"` };

  const libraries = [
    ['Films', 'movies', '/media/Films'],
    ['Séries', 'tvshows', '/media/Series'],
    ['Musique', 'music', '/media/Musique'],
  ];
  for (const [name, collectionType, path] of libraries) {
    const url = new URL(`${baseURL}/Library/VirtualFolders`);
    url.searchParams.set('name', name);
    url.searchParams.set('collectionType', collectionType);
    url.searchParams.set('paths', path);
    url.searchParams.set('refreshLibrary', 'true');
    const response = await client.post(url.toString(), { headers: apiHeaders });
    if (!response.ok() && response.status() !== 409) {
      throw new Error(`Création de la bibliothèque ${name} impossible (${response.status()}): ${await response.text()}`);
    }
  }

  const brandingResponse = await client.get(`${baseURL}/Branding/Configuration`, { headers: apiHeaders });
  if (!brandingResponse.ok()) throw new Error('Lecture de la configuration Branding Jellyfin impossible.');
  const branding = await brandingResponse.json();
  branding.CustomCss = `@import url("${cssUrl}");`;
  await postJson(client, '/System/Configuration/Branding', branding, apiHeaders);
  const savedBrandingResponse = await client.get(`${baseURL}/Branding/Configuration`, { headers: apiHeaders });
  const savedBranding = await savedBrandingResponse.json();
  if (savedBranding.CustomCss !== branding.CustomCss) {
    throw new Error(`Le CSS personnalisé n'a pas été enregistré dans Jellyfin: ${JSON.stringify(savedBranding.CustomCss)}`);
  }
  await client.post(`${baseURL}/Library/Refresh`, { headers: apiHeaders });
  await client.dispose();
}
