// node render.mjs  -> code screenshots (figures/code_*.png) and the PDF
import { createRequire } from 'node:module';
const puppeteer = createRequire(process.env.NODE_PATH + '/x.js')('puppeteer-core');
import path from 'node:path'; import url from 'node:url';
const here = path.dirname(url.fileURLToPath(import.meta.url));
const out = process.argv[2];
const browser = await puppeteer.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless:'new'});
const p = await browser.newPage();
await p.setViewport({width:1040, height:900, deviceScaleFactor:2});
await p.goto('file://'+path.join(here,'_code.html'), {waitUntil:'networkidle0'});
for (const h of await p.$$('.shot')) { const id = await h.evaluate(e=>e.id); await h.screenshot({path:path.join(here,'figures',`code_${id}.png`)}); console.log('code', id); }
const r = await browser.newPage();
await r.goto('file://'+path.join(here,'_report.html'), {waitUntil:'networkidle0'});
await r.pdf({path:out, format:'A4', printBackground:true, preferCSSPageSize:true});
console.log('pdf', out);
await browser.close();
