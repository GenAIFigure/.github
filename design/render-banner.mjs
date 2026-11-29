// Renders the profile banner in both themes:
//   profile/assets/banner-light.png and profile/assets/banner-dark.png
//
// Usage (from the repository root):
//   NODE_PATH=<node_modules with playwright or @playwright/test> node design/render-banner.mjs --fonts <geist-sans font dir> [--out <dir>]
//
// --fonts  folder with Geist-Regular.woff2, Geist-Medium.woff2 and Geist-SemiBold.woff2
//          (dist/fonts/geist-sans of the `geist` npm package). Also read from GEIST_FONT_DIR.
// --out    output folder, default profile/assets next to this design folder.
//
// The page is served from a local origin through request routing, so the
// template, logo and fonts load as same-origin files and nothing is fetched
// from the network.
import { createRequire } from "node:module";
import { readFile, mkdir, writeFile } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";

const require = createRequire(import.meta.url);
function loadChromium() {
  for (const name of ["playwright", "@playwright/test", "playwright-core"]) {
    try {
      return require(name).chromium;
    } catch {}
  }
  console.error("Playwright not found. Set NODE_PATH to a node_modules folder that has playwright or @playwright/test.");
  process.exit(1);
}
const chromium = loadChromium();

const here = path.dirname(fileURLToPath(import.meta.url));

function arg(name, fallback) {
  const i = process.argv.indexOf(`--${name}`);
  return i > -1 && process.argv[i + 1] ? process.argv[i + 1] : fallback;
}

const fontDir = arg("fonts", process.env.GEIST_FONT_DIR);
if (!fontDir) {
  console.error("Pass --fonts <dir> (or GEIST_FONT_DIR): the geist-sans folder of the `geist` npm package.");
  process.exit(1);
}
const outDir = path.resolve(arg("out", path.join(here, "..", "profile", "assets")));

const ORIGIN = "http://banner.local";
const TYPES = { ".html": "text/html", ".png": "image/png", ".woff2": "font/woff2" };

async function serve(route) {
  const url = new URL(route.request().url());
  if (url.origin !== ORIGIN) return route.abort();
  const rel = decodeURIComponent(url.pathname).replace(/^\/+/, "");
  const file = rel.startsWith("fonts/")
    ? path.join(path.resolve(fontDir), path.basename(rel))
    : path.join(here, path.basename(rel));
  try {
    const body = await readFile(file);
    return route.fulfill({ status: 200, body, contentType: TYPES[path.extname(file)] ?? "application/octet-stream" });
  } catch {
    console.error(`Not found: ${rel}`);
    return route.fulfill({ status: 404, body: "" });
  }
}

const browser = await chromium.launch();
try {
  await mkdir(outDir, { recursive: true });
  for (const theme of ["light", "dark"]) {
    const page = await browser.newPage({ viewport: { width: 1000, height: 260 }, deviceScaleFactor: 2 });
    await page.route("**/*", serve);
    await page.goto(`${ORIGIN}/banner.html?theme=${theme}`);
    const crop = await page.evaluate(() => window.bannerReady);
    const fonts = await page.evaluate(() => [...document.fonts].filter((f) => f.status === "loaded").map((f) => f.weight));
    if (fonts.length < 3) throw new Error(`Geist did not load (loaded weights: ${fonts.join(", ") || "none"})`);
    const png = await page.locator("#banner").screenshot({ omitBackground: true, animations: "disabled" });
    const file = path.join(outDir, `banner-${theme}.png`);
    await writeFile(file, png);
    console.log(`${theme}: ${file} (${png.length} bytes), logo crop ${crop.x0},${crop.y0} to ${crop.x1},${crop.y1}, scale ${crop.scale.toFixed(4)}`);
    await page.close();
  }
} finally {
  await browser.close();
}
