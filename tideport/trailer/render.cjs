
// Original art and simulation, replayed with the same orders used in the lab.
// Run from tideport/ after installing @napi-rs/canvas. See DESIGN.md.
const {createCanvas,GlobalFonts}=require('@napi-rs/canvas'),fs=require('node:fs'),{spawn}=require('node:child_process'),{once}=require('node:events');
const P=require('../src/port.js'),A=require('../src/harbor.js');
if(!GlobalFonts.registerFromPath(process.env.TIDE_FONT||'/System/Library/Fonts/STHeiti Medium.ttc','HarborHei'))throw Error("Set TIDE_FONT to a Chinese font file");
const W=1280,H=720,F=24,canvas=createCanvas(W,H),c=canvas.getContext('2d'),base=createCanvas(540,264),small=createCanvas(540,264);
A.paintBase(base.getContext('2d'));c.imageSmoothingEnabled=false;
const gold='#FFCF69',white='#FFF9EB',mint='#80F3D4',dim='#B3CDDE',ink='#0B192D',red='#FF9676';
const clamp=x=>Math.max(0,Math.min(1,x)),ease=x=>clamp(x)**2*(3-2*clamp(x));
function box(x,y,w,h,col,r=0){c.fillStyle=col;c.beginPath();c.roundRect(x,y,w,h,r);c.fill()}
function label(str,x,y,size,col=white,align='left',latin=false){
 c.fillStyle=col;c.font=latin?`bold ${size}px Menlo, monospace`:`${size}px HarborHei`;
 c.textAlign=align;c.textBaseline='middle';c.fillText(str,x,y);
}
const trial=P.signalTrial(137,4,1),days=[[],[]];
for(let i=0;i<2;i++){
 let s=P.init(137,Boolean(i));
 for(const r of trial.rows){
   const n=P.next(s,r.use);
   days[i].push({s,n,log:n.log[0]});
   s=n;
 }
}
const replay=(d,i=1)=>days[i][d-1];
function harbor(d,i,x,y,w,h,t,u,frac=1){
 const {s,n,log}=replay(d,i);
 const stocks=s.stock.map((v,j)=>v+(log.items.includes(j)?P.goods[j].size:0));
 const approach=s.queue.map((b,j)=>j>=log.served.length?0:ease((u-.35-.22*j)/1.28)*frac);
 const light=log.light&&u>.22;
 A.frame(small.getContext('2d'),base,t,{kind:P.weather(s.seed,d).kind,stocks,queue:s.queue,light,approach});
 c.drawImage(small,x,y,w,h);
}
function letter(x,y,scale){
 c.save();c.translate(Math.round(x),Math.round(y));c.scale(scale,scale);
 box(-37,-25,74,50,ink);box(-33,-21,66,42,gold);
 for(let i=0;i<8;i++){box(-32+i*4,-19+i*3,5,4,ink);box(28-i*4,-19+i*3,5,4,ink)}
 box(-6,-3,12,11,'#bd5947');c.restore()
}
function fade(y1,y2,a,b){
 const f=c.createLinearGradient(0,y1,0,y2);f.addColorStop(0,a);f.addColorStop(1,b);box(0,Math.min(y1,y2),1280,Math.abs(y2-y1),f)
}
function render(t,cover=false){
 const k=cover?6:Math.min(6,Math.floor(t/4)),u=cover?2.5:t-4*k,dy=Math.round(17*(1-ease(u*3.3)));
 box(0,0,W,H,ink);
 if(k===4||k===5){
   const d=k===4?11:14;
   label(`DAY ${d}    /    同步采购`,60,67,28,gold);
   label(k===4?'换来的船材，多接了一艘船。':'晨雾来了。灯塔需要两桶油。',60,144+dy,53);
   for(let i=0;i<2;i++){
     const x=56+596*i,{log,n,s}=replay(d,i);
     harbor(d,i,x,211,572,280,t,u);
     box(x,491,572,142,'#182B42',8);
     label(i?'乙港   捎口信':'甲港   不捎信',x+22,530,27,i?mint:gold);
     label(k===4?'日终余额  '+P.values(n.coins).toLocaleString('en-US')+' 聪':`清晨有 ${s.stock[0]} 桶灯油`,x+22,586,25,dim);
     label(`${log.served.length} 艘`,x+540,565,61,i&&k===5?red:i?mint:gold,'right');
   }
   label(k===4?'多了一笔 1,000 聪的模拟收入。':'十天前的那封信，让五艘船停在了港外。',640,673,30,k===4?mint:red,'center');
 }else{
   const d=[1,1,4,7,11,14,1][k];
   harbor(d,1,0,0,W,626,t,u,k===0?.35:1);
   fade(0,138,'#071526c9','#07152600');fade(390,606,'#0B192D00',ink);box(0,605,1280,115,ink);
   box(48,36,310,52,'#0B192DEB',9);
   label(k===0||k===6?'WEIJIA LAB  /  TIDEPORT':`DAY 0${d}  /  ${['','','求助','回航'][k]||'开港'}`,66,63,21,gold,'left',k===0||k===6);
   box(960,36,268,52,'#0B192DEB',9);label('模拟钱包  ·  无真实收付',1094,63,21,mint,'center');
   if(k===0){
     label('潮汐港',58,528+dy,93,gold);
     label('一个比特币钱包，能养活一座港口吗？',62,642+dy,46);
   }
   if(k===1){
     let count=[.8,1.38,1.98].filter(j=>j<u).length;
     label('每接一艘船，钱包就多一笔零钱。',56,540+dy,52);
     for(let i=0;i<3;i++){
       const y=613+12*(1-ease((u-.78-.59*i)*5));
       box(58+251*i,y,233,60,i<count?'#174545':'#1B2E45',10);
       label((i<count?'+1,000':'  等候')+'  '+P.ship(i),175+251*i,y+30,23,i<count?mint:dim,'center')
     }
     label('模拟余额   '+(42000-replay(1).log.fee-replay(1).log.value+1000*count).toLocaleString('en-US')+' 聪',1220,644,29,gold,'right');
   }
   if(k===2){
     let p=ease((u-.38)/2.5);letter(837-545*p,310-151*Math.sin(Math.PI*p),1.08);
     label('青鸟号没能靠港。船长想起了一个熟人。',55,530+dy,48);
     label('“白鹭号，下次能捎一份船材吗？”',55,634+dy,44,gold);
   }
   if(k===3){
     label('白鹭号答应了。船上只有一个货位。',55,529+dy,49);
     const p=ease((u-.5)/1.5);
     box(57,601,274,69,'#243147',10);label('灯油  ×  1',194,636,33,red,'center');
     box(356,631,207*p,8,gold);if(p>.95)label('▶',569,635,36,gold);
     if(p>.45){box(621,601,274,69,'#174545',10);label('船材  ×  1',758,636,33,mint,'center')}
   }
   if(k===6){
     label('潮汐港',58,526+dy,84,gold);label('TIDEPORT',373,546+dy,37,mint,'left',true);
     label(cover?'一个会记住你的比特币模拟钱包':'你能让这五艘船进港吗？',1220,537+dy,cover?34:40,white,'right');
     label('weijia-lab.com/games/tideport/',61,640,39,white,'left',true);
     label('免费试玩   /   源码开放',1210,643,28,mint,'right');
   }
 }
 if(!cover){
   box(0,714,1280*(t/28),6,mint);
   if(t>27.62)box(0,0,W,H,`rgba(6,17,28,${ease((t-27.62)/.38)})`);
 }
}
async function main(){
 render(2,true);fs.writeFileSync('dist/cover.jpg',canvas.toBuffer('image/jpeg',92));
 if(process.argv.includes('--sample')){
   for(let i=0;i<7;i++){render(i*4+2.8);fs.writeFileSync(`trailer/still${i}.jpg`,canvas.toBuffer('image/jpeg',90))}return;
 }
 const proc=spawn('ffmpeg',['-loglevel','error','-y','-f','rawvideo','-vcodec','rawvideo','-pix_fmt','rgba','-s','1280x720','-r',String(F),'-i','-','-i','trailer/score.wav','-c:v','libx264','-pix_fmt','yuv420p','-preset','fast','-crf','19','-threads','4','-g','48','-c:a','aac','-b:a','128k','-ar','44100','-movflags','+faststart','-shortest','dist/trailer.mp4'],{stdio:['pipe','inherit','inherit']});
 const finish=once(proc,'exit');
 for(let i=0;i<28*F;i++){
   render(i/F);
   if(!proc.stdin.write(Buffer.from(c.getImageData(0,0,W,H).data)))await once(proc.stdin,'drain');
 }
 proc.stdin.end();const [code]=await finish;if(code)throw Error("ffmpeg failed "+code);
}
main().catch(e=>{console.error(e);process.exitCode=1});
