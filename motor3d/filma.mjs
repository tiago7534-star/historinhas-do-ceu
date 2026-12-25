// node filma.mjs ver 0,5@.8,12 [pt|en]   -> q_<cena@fração>.jpg   | limpo = sem textos (capa)
// node filma.mjs bloco 0 500 pt,en        -> b_pt_0.mp4 b_en_0.mp4
import{chromium}from'playwright';import fs from'fs';import{spawn,execSync}from'child_process';
const[,,m,a,z,l]=process.argv;const cr=execSync('command -v google-chrome||command -v chromium||command -v chromium-browser').toString().trim();
const b=await chromium.launch({executablePath:cr,args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox']});const p=await b.newPage({viewport:{width:1920,height:1080}});let er=0;
p.on('pageerror',e=>{er=1;console.log('ERR',e.message,(e.stack||'').slice(0,300))});p.on('console',m=>{if(['error','warning'].includes(m.type())&&!/GL Driver|404/.test(m.text()))console.log(m.text().slice(0,900))});
await p.goto('http://127.0.0.1:8126/cena.html'+(process.env.CAPA?'#capa':''));try{await p.waitForFunction('window.ready===true',null,{timeout:180000});}catch(e){console.log('ERR a página não abriu');process.exit(1);}
const J=u=>Buffer.from(u.split(',')[1],'base64');
if(m==='ver'||m==='limpo'){if(z)await p.evaluate(l=>idioma(l),z);const TL=await p.evaluate(()=>TL);for(const s of a.split(',')){let[i,k]=s.split('@');const c=TL.cenas[+i],t=c.ini+c.len*(+(k??.5));try{fs.writeFileSync(`q_${s}.jpg`,J(await p.evaluate(([t,l])=>quadro(t,l),[t,m==='limpo'])));}catch(e){console.log('ERR',s,e.message.slice(0,400))}}}
else{const L=l.split(',');await p.evaluate(L=>{for(const k in TLS)if(!L.includes(k))delete TLS[k];},L);
 const ff=L.map(g=>spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-framerate','24','-c:v','mjpeg','-i','-','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',`b_${g}_${a}.mp4`],{stdio:['pipe','inherit','inherit']}));const t0=Date.now();
 for(let i=+a;i<+z;i++){const r=await p.evaluate(t=>quadros(t),i/24+.0005);for(let j=0;j<L.length;j++)if(!ff[j].stdin.write(J(r[j])))await new Promise(q=>ff[j].stdin.once('drain',q));if((i-a)%48===0)console.log(i,Date.now()-t0);}
 await Promise.all(ff.map(f=>new Promise(r=>{f.on('close',r);f.stdin.end();})));console.log('FIM');}
await b.close();
