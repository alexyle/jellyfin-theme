import { readdir } from 'node:fs/promises';
import { dirname, posix, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const owner = process.env.GITHUB_REPOSITORY_OWNER || 'alexyle';
const repository = process.env.GITHUB_REPOSITORY?.split('/')[1] || 'jellyfin-theme';
const branch = process.env.PURGE_BRANCH || process.env.GITHUB_REF_NAME || 'main';
const dryRun = process.env.DRY_RUN === '1' || process.argv.includes('--dry-run');
const explicitFiles = process.argv.slice(2).filter((arg) => !arg.startsWith('--'));

async function findCss(directory) {
  const entries = await readdir(join(root, directory), { withFileTypes: true });
  const files = [];
  for (const entry of entries) {
    const relPath = posix.join(directory, entry.name);
    if (entry.isDirectory()) {
      files.push(...(await findCss(relPath)));
    } else if (entry.isFile() && entry.name.endsWith('.css')) {
      files.push(relPath);
    }
  }
  return files;
}

const files = (explicitFiles.length > 0 ? explicitFiles : await findCss('glassmorphism'))
  .map((file) => file.replaceAll('\\', '/').replace(/^\/+/, '').replace(/\/+$/, ''))
  .sort();

if (files.length === 0) {
  console.log('No CSS files found to purge.');
  process.exit(0);
}

const delay = (ms) => new Promise((resolvePromise) => setTimeout(resolvePromise, ms));

let purged = 0;
let throttled = 0;
const failures = [];

for (let i = 0; i < files.length; i++) {
  const file = files[i];
  const url = `https://purge.jsdelivr.net/gh/${owner}/${repository}@${branch}/${file}`;

  if (dryRun) {
    console.log(`[dry-run] GET ${url}`);
    purged++;
    continue;
  }

  try {
    const response = await fetch(url);
    const body = await response.text();
    let json = null;
    try {
      json = JSON.parse(body);
    } catch {
      // Non-JSON response handled below via status code.
    }

    const pathThrottled =
      json?.paths &&
      Object.values(json.paths).some((entry) => entry && entry.throttled === true);

    if (response.status === 429 || pathThrottled) {
      console.warn(`::warning::jsDelivr purge throttled for ${file}`);
      throttled++;
    } else if (!response.ok) {
      failures.push(`${file}: HTTP ${response.status} ${body.slice(0, 300)}`);
    } else {
      console.log(`Purged ${file} (status=${json?.status || 'ok'})`);
      purged++;
    }
  } catch (error) {
    failures.push(`${file}: ${error.message}`);
  }

  if (i < files.length - 1) {
    await delay(250);
  }
}

if (dryRun) {
  console.log(`[dry-run] Would purge ${purged}/${files.length} files for ${owner}/${repository}@${branch}`);
  process.exit(0);
}

console.log(`Purged ${purged}/${files.length} files (${throttled} throttled)`);
if (failures.length > 0) {
  for (const failure of failures) {
    console.error(`Error: ${failure}`);
  }
  process.exit(1);
}
