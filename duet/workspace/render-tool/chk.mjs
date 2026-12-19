import chromium from '@sparticuz/chromium';
import puppeteer from 'puppeteer-core';
const exe = await chromium.executablePath();
console.log(exe);
const b = await puppeteer.launch({executablePath: exe, args:[...chromium.args,'--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'], headless: true});
const p = await b.newPage();
await p.setContent('<canvas id=c></canvas><script>const g=document.getElementById("c").getContext("webgl2");document.title=g?g.getParameter(g.VERSION):"nogl"</script>');
console.log(await p.title()); await b.close();
