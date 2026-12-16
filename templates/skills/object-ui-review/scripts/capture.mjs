// Captures every view of a views file at each viewport and colour scheme with Playwright,
// and writes manifest.json with the SHA-256 of each screenshot and the measured widths.
// Usage: node capture.mjs <views.json> <output folder>
// Playwright is resolved from the current folder, so run it from the project that has
// "playwright" or "@playwright/test" installed. The application must already be running.
import { createHash } from 'node:crypto';
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { join, resolve } from 'node:path';

const [viewsPath, outDir] = process.argv.slice(2);
if (!viewsPath || !outDir) {
  console.error('usage: node capture.mjs <views.json> <output folder>');
  process.exit(2);
}

const config = JSON.parse(readFileSync(viewsPath, 'utf8'));
const viewports = config.viewports ?? [
  { name: 'phone', width: 390, height: 844, isMobile: true, hasTouch: true },
  { name: 'desktop', width: 1440, height: 900 },
];
const schemes = config.colorSchemes ?? ['light', 'dark'];
const safeName = /^[A-Za-z0-9._-]+$/;
const names = new Set();
for (const view of config.views ?? []) {
  if (!safeName.test(view.name ?? '') || names.has(view.name)) {
    console.error(`view name missing, not allowed or repeated: ${view.name}`);
    process.exit(2);
  }
  names.add(view.name);
}

const require = createRequire(join(process.cwd(), 'package.json'));
function loadChromium() {
  for (const name of ['playwright', '@playwright/test']) {
    try {
      return require(name).chromium;
    } catch {
      // try the next package
    }
  }
  console.error('Playwright not found: install "playwright" or "@playwright/test" in this project.');
  process.exit(2);
}

const chromium = loadChromium();
mkdirSync(join(outDir, 'shots'), { recursive: true });
const browser = await chromium.launch();
const entries = [];
let failed = 0;

try {
  for (const viewport of viewports) {
    for (const scheme of schemes) {
      const context = await browser.newContext({
        viewport: { width: viewport.width, height: viewport.height },
        isMobile: viewport.isMobile ?? false,
        hasTouch: viewport.hasTouch ?? false,
        colorScheme: scheme,
        reducedMotion: 'reduce',
        storageState: config.storageState ? resolve(config.storageState) : undefined,
      });
      const page = await context.newPage();
      for (const view of config.views) {
        const key = `${view.name}--${viewport.name}--${scheme}`;
        const file = join('shots', `${key}.png`);
        try {
          const requested = new URL(view.path, config.baseUrl);
          const response = await page.goto(requested.href, { waitUntil: config.waitUntil ?? 'networkidle' });
          if (response && response.status() >= 400) throw new Error(`HTTP ${response.status()}`);
          if (new URL(page.url()).pathname !== requested.pathname) throw new Error(`redirected to ${new URL(page.url()).pathname}`);
          if (view.waitFor) await page.locator(view.waitFor).first().waitFor();
          const widths = await page.evaluate(() => ({
            scrollWidth: document.documentElement.scrollWidth,
            clientWidth: document.documentElement.clientWidth,
          }));
          const png = await page.screenshot({ fullPage: view.fullPage ?? true, animations: 'disabled', caret: 'hide' });
          writeFileSync(join(outDir, file), png);
          entries.push({
            key,
            view: view.name,
            viewport: viewport.name,
            colorScheme: scheme,
            file,
            sha256: createHash('sha256').update(png).digest('hex'),
            ...widths,
            overflowX: widths.scrollWidth > widths.clientWidth,
          });
        } catch (error) {
          failed++;
          entries.push({ key, view: view.name, viewport: viewport.name, colorScheme: scheme, error: String(error.message ?? error) });
        }
      }
      await context.close();
    }
  }
} finally {
  await browser.close();
}

const manifest = {
  baseUrl: config.baseUrl,
  capturedAt: new Date().toISOString(),
  animations: 'disabled',
  reducedMotion: 'reduce',
  entries,
};
writeFileSync(join(outDir, 'manifest.json'), JSON.stringify(manifest, null, 2) + '\n');
const overflow = entries.filter((e) => e.overflowX).map((e) => e.key);
console.log(`${entries.length - failed} views captured, ${failed} failed, ${overflow.length} with horizontal overflow`);
for (const key of overflow) console.log(`overflow: ${key}`);
process.exit(failed ? 1 : 0);
