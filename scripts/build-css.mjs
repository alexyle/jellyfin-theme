import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import CleanCSS from 'clean-css';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const checkMode = process.argv.includes('--check');

const targets = [
  {
    entry: 'glassmorphism/theme.css',
    output: 'glassmorphism/theme.min.css',
    requiredTokens: [
      ':has(',
      '@supports selector(::-webkit-scrollbar)',
      '-webkit-mask-composite',
      'mask-composite',
    ],
  },
  {
    entry: 'glassmorphism/liquid-glass.css',
    output: 'glassmorphism/liquid-glass.min.css',
    requiredTokens: [
      ':has(',
      '@supports selector(::-webkit-scrollbar)',
      '-webkit-mask-composite',
      'mask-composite',
      'data:image/svg+xml',
      '#liquidGlass',
      '--jf-liquid-glass',
    ],
  },
];

const importPattern = /^\s*@import\s+(?:url\(\s*["']?([^"')]+)["']?\s*\)|["']([^"']+)["'])\s*;?\s*$/gm;
const remainingRelativeImportPattern = /@import\s+(?:url\()?["']?\.\.?\//;

function isLocalImport(specifier) {
  return !/^(?:[a-z][a-z0-9+.-]*:|\/\/|\/)/i.test(specifier);
}

async function bundle(entry, seen = new Set(), stack = new Set()) {
  const normalized = entry.replaceAll('\\', '/');
  if (stack.has(normalized)) {
    throw new Error(`Circular @import detected: ${[...stack, normalized].join(' -> ')}`);
  }

  const fullPath = join(root, normalized);
  const source = await readFile(fullPath, 'utf8');
  stack.add(normalized);

  let output = '';
  let cursor = 0;

  for (const match of source.matchAll(importPattern)) {
    const specifier = (match[1] ?? match[2] ?? '').trim();
    if (!isLocalImport(specifier)) continue;

    output += source.slice(cursor, match.index);
    const imported = join(dirname(normalized), specifier).replaceAll('\\', '/');
    if (!seen.has(imported)) {
      seen.add(imported);
      output += await bundle(imported, seen, stack);
    }
    cursor = match.index + match[0].length;
  }

  output += source.slice(cursor);
  stack.delete(normalized);
  return `${output}\n`;
}

const minifier = new CleanCSS({
  level: { 1: { all: true, specialComments: 0 } },
  rebase: false,
});

let hasMismatch = false;

for (const target of targets) {
  const bundled = await bundle(target.entry, new Set([target.entry]));
  const result = minifier.minify(bundled);

  if (result.errors.length > 0) {
    throw new Error(`${target.entry}: ${result.errors.join('; ')}`);
  }
  for (const warning of result.warnings) {
    console.warn(`Warning (${target.entry}): ${warning}`);
  }
  if (!result.styles.trim()) {
    throw new Error(`${target.entry}: minified output is empty`);
  }
  if (remainingRelativeImportPattern.test(result.styles)) {
    throw new Error(`${target.entry}: unresolved relative @import remains in minified output`);
  }
  for (const token of target.requiredTokens) {
    if (!result.styles.includes(token)) {
      throw new Error(`${target.entry}: required token missing from minified output: ${token}`);
    }
  }

  const expected = `${result.styles}\n`;
  const outputPath = join(root, target.output);

  if (checkMode) {
    let current;
    try {
      current = await readFile(outputPath, 'utf8');
    } catch {
      console.error(`Missing generated file: ${target.output}`);
      hasMismatch = true;
      continue;
    }
    if (current !== expected) {
      console.error(`Out-of-date generated file: ${target.output}`);
      hasMismatch = true;
    } else {
      console.log(`OK ${target.output} (${result.styles.length} bytes)`);
    }
  } else {
    await mkdir(dirname(outputPath), { recursive: true });
    await writeFile(outputPath, expected, 'utf8');
    console.log(`${target.entry} -> ${target.output} (${result.styles.length} bytes)`);
  }
}

if (checkMode && hasMismatch) {
  process.exit(1);
}
