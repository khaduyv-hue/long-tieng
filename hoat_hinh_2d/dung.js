// node dung.js thu_muc_khung [giay,...]  : chụp từng khung 24 hình/giây
const {chromium}=require('playwright'),path=require('path');
(async()=>{const ra=process.argv[2],mau=process.argv[3];const b=await chromium.launch(),p=await b.newPage({viewport:{width:720,height:1280}});
await p.goto('file://'+path.join(__dirname,'canh.html'));await p.evaluate(()=>document.fonts.load('600 40px F'));
const L=mau?mau.split(',').map(Number):Array.from({length:240},(_,i)=>i/24);
for(let i=0;i<L.length;i++){await p.evaluate(t=>draw(t),L[i]);await p.screenshot({path:`${ra}/${String(i).padStart(4,'0')}.png`})}await b.close()})();
