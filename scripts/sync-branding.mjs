import { readFile, writeFile } from "node:fs/promises";
import { fileURLToPath } from "node:url";
import { dirname, resolve } from "node:path";

const root = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const brandingPath = resolve(root, "branding.json");
const configPath = resolve(root, "src-tauri/tauri.conf.json");
const htmlPath = resolve(root, "index.html");
const branding = JSON.parse(await readFile(brandingPath, "utf8"));
const config = JSON.parse(await readFile(configPath, "utf8"));

if (!branding.companyName || !branding.applicationName || !branding.bundleIdentifier) {
  throw new Error("branding.json must define companyName, applicationName, and bundleIdentifier");
}

config.productName = branding.applicationName;
config.identifier = branding.bundleIdentifier;
for (const window of config.app.windows ?? []) window.title = branding.applicationName;
await writeFile(configPath, `${JSON.stringify(config, null, 2)}\n`);

const escapeHtml = (value) => value.replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;").replaceAll('"', "&quot;");
const html = await readFile(htmlPath, "utf8");
const brandedHtml = html
  .replace(/<title>[^<]*<\/title>/, `<title>${escapeHtml(branding.applicationName)}</title>`)
  .replace(/<meta name="description" content="[^"]*"\s*\/>/, `<meta name="description" content="${escapeHtml(`${branding.applicationName} — ${branding.tagline}`)}" />`);
await writeFile(htmlPath, brandedHtml);
