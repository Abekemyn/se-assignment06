// Screenshot the code demo (accepted + rejected) via headless Chrome.
const puppeteer = require("/home/programmer/.npm-global/lib/node_modules/puppeteer-core");
const path = require("path");
const OUT = path.join(__dirname, "assets");
const URL = process.env.A6_URL || "https://a6.systeam.kz/";

(async () => {
  const b = await puppeteer.launch({ executablePath: "/usr/bin/google-chrome-stable", headless: "new", args: ["--no-sandbox"] });
  const p = await b.newPage();
  await p.setViewport({ width: 900, height: 1000, deviceScaleFactor: 2 });

  // accepted (defaults are valid)
  await p.goto(URL, { waitUntil: "networkidle0" });
  await p.click("button[type=submit]");
  await p.waitForFunction(() => document.querySelector("#out pre") !== null, { timeout: 8000 });
  await p.screenshot({ path: path.join(OUT, "code_demo_accepted.png"), fullPage: true });

  // rejected (weekend date + bad email)
  await p.evaluate(() => { document.getElementById("date").value = "2026-12-05"; document.getElementById("email").value = "bad"; });
  await p.click("button[type=submit]");
  await p.waitForFunction(() => /Rejected/.test(document.querySelector("#out")?.textContent || ""), { timeout: 8000 });
  await p.screenshot({ path: path.join(OUT, "code_demo_rejected.png"), fullPage: true });

  await b.close();
  console.log("code demo screenshots saved");
})().catch(e => { console.error(e); process.exit(1); });
