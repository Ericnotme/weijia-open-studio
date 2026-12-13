(()=>{
"use strict";
const $=s=>document.querySelector(s), fmt=n=>Number(n).toLocaleString("en-US"), diff=n=>(n>0?"+":"")+fmt(n), P=Port, G=P.goods;
const art={
  mark:`.........k..........
........kyk.........
......kkyyykk.......
.....kotrttrok......
....krrtttttrrk.....
.....kkkkkkkkk......
......kmwwwmk.......
......kmwywmk.......
....kkkkkkkkkkk.....
.....knwwwwnk.......
.....knnwwwmk.......
....kkrrrtttrk......
....krrrrtttrk......
....knwwkkwwmk......
...kknwwkkwwmkk.....
...kyyyyyyyyyyk.....
..kkkbbbkkkbbbkkk...
.bbbmmmbbbmmmbbbc...
...ccbbbcccbbbcc....
.....cc...ccc.......`,
  coin:`.....oooooo.....
...ooyyyyyyoo...
..oyywwwwwyyyo..
.oywwyyyyyyytto.
.oywyyokokyytto.
oywyykkkkkyyttto
oywyyykyyykyytto
oywyyykkkkkyytto
oywyyykyyykyytto
oywyyykyyykyytto
oyyyykkkkkyyytto
.oyyyyokokyytoo.
.otyyyyyytywtoo.
..ottttyyyttoo..
...ootttoooot...
.....oooooo.....`,
  oil:`.......kkkk.....
......kggggk....
......kgwwgk....
.......kggk.....
.......kyyk.....
......kywwwk....
.....kywwmmmk...
....kywwmmmmmk..
...kwwmmmmmmmgk.
...kwwyyyyyyygk.
...kwyyyyyyttgk.
...kyyyyyytttgk.
...kyyyytttttok.
....kttttttook..
.....kooooook...
......kkkkkk....`,
  wood:`..........kkk...
.........kyyykk.
........kytttook
......kkyttokyok
.....kyyyttokyok
....kyttokttkok.
..kkytttorkkok..
.kyyyttorokkyyk.
kytttookkyytttok
kttokyokytttokok
krtokyokttokyyok
.kortorkrtokyyok
..kkkkkkrrokook.
.......korkkkk..
........kk......
................`,
  fish:`................
................
........rrr.....
.....krrrrtkk..k
...kkbbbbbbmmkkm
..kmmmbmmmbbbkmb
.kmkwmbwmbbcbmmm
kmmkkmmmmbcbccbk
.kmmmmwwwbbbbkbb
..kwwwwwwwwkk.kc
...kkkkttkk....k
.......rrr......
................
................
................
................`,
  face:`......kkkkkk........
....kkwwwwwwkk......
...kwwwwyywwwwkk....
..kwwwwyyyywwwwwk...
..knnnnnnnnnnnnnk...
...kkkbbbbbbbbbbbk..
..krokkkbbbbbbkkkk..
..korrppkkkkkkpkk...
...krpppppppppppk...
...kpppppkppppkpk...
...nkppppkppppkpk...
...kwwppppppptppk...
....kwwpwwwwwwwk....
....knwwwnnnwwwk....
..kkbnmwwwwwwwkkk...
.kbbbnnmwwwwwnbbbk..
kbbbbnnnmmwwnnbbbbk.
kbbbybnnnnnnnbybbbbk
kbbbnbbnnnnnbbnbbbbk
knnnnnbbbnnbbnnnnnnk`};
const pal={k:"#121d30",w:"#fff3cd",y:"#ffce54",o:"#ad5726",t:"#f79539",r:"#d44a36",n:"#243751",m:"#95e6cf",b:"#328ba6",c:"#226187",g:"#598786",p:"#ffb779"};
function sprite(id,size){
 let colors={},rows=art[id].split("\n");rows.forEach((r,y)=>[...r].forEach((ch,x)=>{if(pal[ch])colors[ch]=(colors[ch]||"")+`M${x} ${y}h1v1h-1Z`}));
 return `<svg width="${size}" height="${size}" viewBox="0 0 ${rows.length} ${rows.length}" aria-hidden="true" shape-rendering="crispEdges">${Object.entries(colors).map(([ch,d])=>`<path fill="${pal[ch]}" d="${d}"/>`).join("")}</svg>`;
}
const paths={
  port:"M12 9v12M5 12H2c0 5 5 9 10 9s10-4 10-9h-3M6 11h12M15 5a3 3 0 1 1-6 0 3 3 0 0 1 6 0Z",
  wallet:"M19 7H5a2 2 0 0 1-.3-4H18v4M3 5v13a2 2 0 0 0 2 2h15V7M21 11h-6v5h6zM17 13.5h.1",
  lab:"M5 21v-8a5 5 0 0 1 5-5h6M14 5l3 3-3 3M5 15h6a5 5 0 0 1 5 5M5 10V5M7.5 4.5a2.5 2.5 0 1 1-5 0 2.5 2.5 0 0 1 5 0ZM21 8a2 2 0 1 1-4 0 2 2 0 0 1 4 0ZM19 20a2 2 0 1 1-4 0 2 2 0 0 1 4 0Z",
  log:"M4 4.5C6 3 10 3 12 5v16c-2-2-6-2-9-1V4.5ZM12 5c2-2 6-2 9-1v16c-3-1-7-1-9 1",
  mute:"M11 4 5 9H2v6h3l6 5zM16 9l6 6m-6 0 6-6",
  sound:"M11 4 5 9H2v6h3l6 5zM15 9q3 3 0 6M18 5q7 7 0 14",
  help:"M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0ZM9 9a3 3 0 1 1 5 2l-2 2v1M12 17h.01",
  flag:"M5 22V3M5 4c5-5 8 4 15-1v11c-7 5-10-4-15 1",
  ship:"M2 16h20l-4 5H6zM11 2v12H4zM14 5v9h6z",
  lock:"M5 10h14v11H5zM8 10V7a4 4 0 0 1 8 0v3M12 14v3",
  plus:"M4 12h16M12 4v16",minus:"M4 12h16",check:"m4 12 5 5L20 6",
  close:"m6 6 12 12M6 18 18 6",time:"M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0ZM12 6v6l4 3",
  undo:"M4 4v7h7M4 11a8.5 8.5 0 1 1 2 8", reset:"M20 4v6h-6M20 10a8.5 8.5 0 1 0-2 8",
  fog:"M3 16h18M6 20h11M5 12h14a3 3 0 1 0-2-5A5.5 5.5 0 0 0 6 7a2.5 2.5 0 0 0-1 5Z",
  sun:"M17 12a5 5 0 1 1-10 0 5 5 0 0 1 10 0ZM12 2v2M12 20v2M2 12h2M20 12h2M5 5l1.5 1.5M17.5 17.5 19 19M5 19l1.5-1.5M17.5 6.5 19 5",
  wind:"M2 8h12a3 3 0 1 0-3-3M3 12h16a2 2 0 1 0-2-2M5 16h9a3 3 0 1 1-3 3",
  bag:"M6 7l3 2 6 0 3-2 2 13H4zM9 9 6 3h12l-3 6M12 12v5M10 14h4",
  file:"M5 3h9l5 5v13H5zM14 3v5h5M9 12h6M9 16h4",
  layers:"m3 7 9-5 9 5-9 5zM3 12l9 5 9-5M3 17l9 5 9-5"
};
const icon=(id,n=19)=>`<svg width="${n}" height="${n}" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linejoin="round" stroke-linecap="round"><path d="${paths[id]}"/></svg>`;
const btn=(a,b,cls="secondary",disable=false,extra="")=>`<button type="button" class="${cls}" data-act="${a}" ${disable?"disabled":""} ${extra}>${b}</button>`;
const top=(a,b)=>`<div class="team">${a}${b}</div>`;
const stat=(a,b,color="")=>`<div class="tile"><small>${a}</small><strong class="num ${color}">${b}</strong></div>`;
const bill=(name,val)=>top(`<span class="bill">${name}</span>`,`<b class="num">${val}</b>`);
const mask=[0,1,2];
const screens={port:"港湾",wallet:"钱包",lab:"平行实验",log:"航海日志"};
let screen="port",s=P.init(137,true),bag=[],selected=[],audio=false,context,timer,redraw,lab=0,pair=0,horizon=1,rate=18,snapshot=null,snapshotRate=18;
const key="tideport.mini.2";
let canSave=true;
const main=$("#main"),modal=$("#modal"),content=$("#content"),reduced=matchMedia("(prefers-reduced-motion: reduce)").matches;
const w=()=>P.weather(s.seed,s.day),end=()=>s.day>P.DAYS;
const labelList=ids=>ids.map(i=>G[i].name).join("、")||"不补给";
const coins=n=>fmt(n)+" 聪";
let steps=[];
function replay(seed,events){
  let v=P.init(seed,true);
  for(const a of events){
    if(a.kind==="day"){v.batch=!!a.batch;v=P.next(v,a.items.filter(i=>mask.includes(i)))}
    else v=P.transaction(v,a);
  }
  return v;
}
try{
  const back=JSON.parse(localStorage.getItem(key)||"null");
  if(back&&Number.isInteger(back.seed)&&Array.isArray(back.steps)&&back.steps.length<501){
    s=replay(back.seed,back.steps);steps=back.steps;s.batch=!!back.batch;
  }
}catch{canSave=false}
function save(){
  try{localStorage.setItem(key,JSON.stringify({seed:s.seed,steps,batch:s.batch}));canSave=true}catch{canSave=false}
}
function record(op){
  if(steps.length>=500)throw Error("本季记录已满，可回退或重开");
  if(op.kind==="day")s=P.next(s,op.items,op.batch);
  else s=P.transaction(s,op);
  steps.push(op);save();bag=[];selected=[];
}
function beep(type=0){
  if(!audio)return;
  try{
    context ||= new (window.AudioContext||window.webkitAudioContext)();
    if(context.state==="suspended")context.resume();
    const notes=[[523],[392,523],[523,659,784],[392,330]][type]||[440];
    notes.forEach((hz,i)=>{
      let start=context.currentTime+i*.095,osc=context.createOscillator(),g=context.createGain();
      osc.type="sine";osc.frequency.value=hz;g.gain.setValueAtTime(.001,start);g.gain.exponentialRampToValueAtTime(.095,start+.016);g.gain.exponentialRampToValueAtTime(.001,start+.3);osc.connect(g);g.connect(context.destination);osc.start(start);osc.stop(start+.32);
    });
  }catch{}
}
function toast(t){clearTimeout(timer);const z=$("#toast");z.textContent=t;z.className="show";timer=setTimeout(()=>{z.className=""},3300)}
function popup(title,html){
  content.innerHTML=top(`<h2>${title}</h2>`,btn("close",icon("close",22),"icon",false,'aria-label="关闭"'))+html+'<div id="err" role="alert"></div>';
  if(!modal.open)modal.showModal();modal.scrollTop=0;
}
function close(){if(modal.open)modal.close();content.innerHTML="";snapshot=null}
modal.addEventListener("cancel",()=>{snapshot=null;content.innerHTML=""});
modal.addEventListener("click",e=>{if(e.target===modal)close()});
function nav(){
  $("#nav").innerHTML=Object.keys(screens).map(id=>btn("page:"+id,icon(id,20)+screens[id],id===screen?"active":"",false,id===screen?'aria-current="page"':"")).join("");
  $("#sound").innerHTML=icon(audio?"sound":"mute",20);
  $("#sound").setAttribute("aria-pressed",String(audio));
}
function footer(){
 return `<footer class="foot"><span>${s.custom?"自定义模拟":"模拟币"} · 1 sat = 1 聪 · ${canSave?"进度保存在本机":"仅本次会话"} · 无真实收付</span><div class="row">${btn("undo",icon("undo",16)+"撤销上一步","link",!steps.length)}${btn("restart",icon("reset",16)+"重新开局","link")}</div></footer>`;
}
function funds(){
  const total=P.values(s.coins),available=P.values(P.free(s)),locked=total-available,percent=total?100*available/total:0;
  return `<section class="balance panel pad">
  ${top(`<h2 class="row">${sprite("coin",24)}钱包余额</h2>`,btn(screen==="wallet"?"import":"page:wallet",screen==="wallet"?icon("file",16)+"只读快照":icon("layers",16)+s.coins.length+" 笔资金","link"))}
  <div class="amt ${total>999999?"long":""}">${fmt(total)}<small>sats</small></div>
  <div class="track">${available?`<i style="background:var(--aqua);width:${percent}%"></i>`:""}${locked?`<i style="background:#9299f9;width:${100-percent}%"></i>`:""}</div>
  <div class="distrib"><div><small>可用</small><b class="num">${fmt(available)}</b></div><div><small>已锁定</small><b class="num">${fmt(locked)}</b></div></div>
  <div class="actions">${btn("receive",icon("plus",17)+"收款","secondary",end())}${btn("send",icon("minus",17)+"转出","secondary",end())}${btn("locks",icon("lock",16)+"时间锁","secondary",end())}</div>
  </section>`;
}
function words(){
  let last=s.log.find(l=>l.served);
  if(end())return "航季已结束。查看日志，找出让局面改变的那一天。";
  if(!last)return "雾里有 3 艘船，灯塔没油，拖船也坏了。今天要给哪几处补货？";
  if(last.answered.length)return replyText(last.answered[0])+"。点「航海日志」查看来龙去脉。";
  if(last.sent.length)return letterText(last.sent[0])+"。口信有效四天，点「航海日志」追踪。";
  let low=G.filter((g,i)=>s.stock[i]<[w().oil,w().wood*s.queue.length,s.queue.length][i]).map(g=>g.name);
  let a=last.gifts.length?`${P.ship(last.gifts[0].id)}送来${G[last.gifts[0].i].name}。`:last.cause?`昨天${last.cause}，${last.missed} 艘没进港。`:`昨天接到 ${last.served.length} 艘，入账 ${fmt(1000*last.served.length)} 聪。`;
  if(last.unlock)a+=`${fmt(last.unlock)} 聪已解锁。`;
  return a+(low.length?"按今天的船数，还缺"+low.join("、")+"。":"今天的物资够用，可以留意明天的费率。");
}
function world(){
  const z=w();
  return `<section class="world" aria-label="潮汐港动态地图">
    <canvas id="sea" aria-label="灯塔、船坞、集市与今日船队"></canvas>
    <div class="team hud"><span>${icon(["sun","fog","wind"][z.kind],19)}第 ${s.day} / 14 天<i></i>${z.title}</span>
    ${btn("goal",icon("flag",16)+`靠港 <b>${s.served} / ${P.TARGET}</b>`,"overlay")}</div>
    <div id="pins"></div>
    ${btn("queue",icon("ship",19)+s.queue.length+" 艘待靠港","overlay seaBtn")}
  </section>`;
}
function pins(){
 return G.map((g,i)=>btn("item:"+i,`${g.place}<b class="${bag.includes(i)?"mint":s.stock[i]===0?"warn":"gold"}">${bag.includes(i)?"+":""}${bag.includes(i)?Math.min(g.size,g.cap-s.stock[i]):s.stock[i]}</b>`,"label location"+i+(bag.includes(i)?" on":""),s.stock[i]>=g.cap,`aria-label="选择或取消${g.name}" aria-pressed="${bag.includes(i)}"`)).join("");
}
function supplies(){
  return `<section class="panel supply grow">
    <div class="speaker"><div class="avatar">${sprite("face",52)}</div>
    <div class="txt"><h2>港务长 · 老林</h2><p>${words()}</p></div>
    ${btn("rules",icon("help",16)+"补给规则","link")}</div>
    <div class="cards" id="cards"></div></section>`;
}
function choice(){
 return G.map((g,i)=>{
   const on=bag.includes(i),inc=Math.min(g.size,g.cap-s.stock[i]);
   return btn("item:"+i,`<div class="team"><span class="pic">${sprite(g.icon,37)}<strong>${g.name}</strong></span><span class="box">${icon(on?"check":"plus",17)}</span></div>
     <div class="cost"><span>库存 ${s.stock[i]} <strong class="${on?"gold":"mint"}">${inc?"+"+inc:"已满"}</strong></span><b>${fmt(g.price)} 聪</b></div>`,"card"+(on?" on":""),!inc,`aria-pressed="${on}" aria-label="${g.action}，${g.price} 聪"`);
 }).join("");
}
function check(){
 const z=w(),q=P.plan(s,bag),notEnough=!q.ok;
 const next=s.day<P.DAYS?P.weather(s.seed,s.day+1):null;
 const n=q.ok?P.next(s,bag):null;
 expected=n?n.log[0].served.length:0;
 const msg=notEnough?`可用资金不够，${q.blocked.uneconomic} 笔小额资金抵不过输入费用。`:n.log[0].cause?`预计${n.log[0].cause}，有 ${n.log[0].missed} 艘无法靠港。`:`预计入账 ${coins(n.log[0].served.length*1000)}，每艘一笔。`;
 const per=notEnough||!s.batch?null:P.plan(s,bag,false);
 return `${top(`<h2 class="row">${icon("wallet",20)}今日支付</h2>`,btn("batch",`合并支付<i></i>`,"switch"+(s.batch?" on":""),false,`role="switch" aria-checked="${s.batch}"`))}
 <div class="next">
 ${top(`<span class="row">${icon("ship",17)}预计靠港</span>`,`<b class="${n&&n.log[0].served.length?"mint":"warn"} num">${n?n.log[0].served.length:"—"} / ${s.queue.length} 艘</b>`)}
 <div class="note">${msg}</div></div>
 <div class="detail">
 ${bill("补给款 · "+bag.length+" 项",coins(q.value))}
 ${bill(btn("fee",`手续费 · ${z.rate} sat/vB ${icon("help",15)}`,"link"),q.ok?coins(q.fee):"—")}
 ${per&&per.ok&&per.fee>q.fee?`<small class="mint">合并支付少花 ${coins(per.fee-q.fee)}</small>`:""}
 <hr><div class="team total"><span>合计支出</span><span class="gold num">${q.ok?coins(q.total):"余额不足"}</span></div>
 </div>
 ${btn("advance",icon(end()?"flag":"sun",21)+(s.day===P.DAYS?"结束航季":bag.length?"支付并结束今天":"不补给，结束今天"),"primary wide",!q.ok)}
 ${next?`<div class="team note"><span class="row">${icon(["sun","fog","wind"][next.kind],16)}明日${next.title}</span><span>预计费率 ${next.rate} sat/vB</span></div>`:`<small>最后一天 · 今日结束后结算靠港总数</small>`}`;
}
function adjust(){
  const active=document.activeElement?.dataset?.act,cc=document.activeElement?.className;
  $("#pins").innerHTML=pins();$("#cards").innerHTML=choice();$("#bill").innerHTML=check();redraw?.();
  if(active&&typeof cc==="string"){
    const a=[...main.querySelectorAll("[data-act]")].find(t=>t.dataset.act===active&&t.className.split(" ")[0]===cc.split(" ")[0]);if(a)a.focus({preventScroll:true});
  }
}
let expected=0;
function sceneState(){
  const stocks=s.stock.map((v,i)=>v+(bag.includes(i)?G[i].size:0));
  return {expected,kind:w().kind,light:stocks[0]>=w().oil,stocks,queue:s.queue};
}
function show(where=screen,scroll=false){
  close();screen=where;nav();redraw=null;
  if(where==="port"&&!end()){
    main.innerHTML=`<div class="board"><div class="column">${world()}${supplies()}</div><div class="column right">${funds()}<section class="panel pad check grow" id="bill"></section></div></div>${footer()}`;
    adjust();redraw=Harbor.mount($("#sea"),sceneState,reduced);
  }else{
    main.innerHTML=`<div class="sheet">${where==="wallet"?wallet():where==="lab"?laboratory():where==="log"?logbook():finish()}${footer()}</div>`;
    if(where==="lab"){if(lab===1)split();if(lab===2)updateStory()}
  }
  if(scroll)window.scrollTo(0,0);
}

function wallet(){
  let list=s.coins.slice().sort((a,b)=>a.until-b.until||b.v-a.v);
  let locked=list.filter(c=>c.until>s.day);
  return `<div class="between"><h1>模拟钱包</h1>${btn("import",icon("file")+"分析只读快照","outline")}</div>
    <div class="twin">${funds()}
    <section class="panel pad section"><h2 class="row">${icon("time")}钟楼解锁日历</h2>
    <div class="list">${locked.length?[...new Set(locked.map(c=>c.until))].map(d=>bill("第 "+d+" 天 · 还需 "+(d-s.day)+" 天",coins(P.values(locked.filter(c=>c.until===d))))).join(""):`<p class="dim">没有待解锁的资金。</p>`}</div>
    <p class="note">时间锁只约束本局支出，没有利息。第 ${Math.min(s.day,P.DAYS)} 天的模拟费率为 ${w().rate} sat/vB。</p>
    ${btn("pressure","查看零钱的手续费压力","secondary")}</section></div>
    <section class="panel pad">
    <div class="between"><h2>未花费输出 <small>UTXO · ${s.coins.length} 笔</small></h2>${btn("all",selected.length&&selected.length===P.free(s).length?"清空选择":"全选可用资金","link",end()||!P.free(s).length)}</div>
    <div class="note">每张卡代表一笔独立的资金。选中一笔可查来历，选中两笔以上可以归集，选中一笔以上可以封存。低费率时归集可能省下日后的开支，也可能让不同来源更容易被关联。</div>
    <div class="ledger">${list.map(c=>{const lock=c.until>s.day,on=selected.includes(c.id);return btn("coin:"+c.id,`${lock?icon("lock",23):on?icon("check",23):sprite("coin",23)}<div><b class="num">${coins(c.v)}</b><small>#${c.id} · ${c.source} · ${lock?`第 ${c.until} 天解锁`:c.v<=68*w().rate?"输入成本过高":"可用"}</small></div>`,"coin secondary"+(on?" on":""),lock||end(),`aria-pressed="${on}"`)}).join("")||`<p>暂无未花费输出</p>`}</div>
    <hr><div class="between"><b>已选 ${selected.length} 笔 · ${coins(P.values(list.filter(c=>selected.includes(c.id))))}</b><div class="legend">${btn("origin:"+selected[0],"查来历","secondary",selected.length!==1)}${btn("combine",icon("layers",17)+"归集","secondary",selected.length<2||end())}${btn("lock",icon("lock",17)+"封存所选","primary",!selected.length||end()||s.day===P.DAYS)}</div></div>
    </section>`;
}

let combineDay=10,dayLook=12,pathsCache=null;
function replayPanel(){
 pathsCache=[P.season(),P.season(combineDay)];
 return `<section class="panel pad">
 <div class="between"><h2>为什么钱少的港口反而能开工？</h2>
 <label class="legend">乙港尝试归集的日期<select id="mergeDay">${Array.from({length:14},(_,j)=>`<option value="${j+1}" ${j+1===combineDay?"selected":""}>第 ${j+1} 天 · ${P.weather(137,j+1).rate} sat/vB</option>`).join("")}</select></label></div>
 <p class="dim">关闭船长口信，从同样的 42,000 聪出发。每天都按船数补缺，优先接到更多的船。只有乙港会尝试一次归集，把可用资金里低于 3,000 聪的零钱合成一笔。</p>
 <div class="list tile">
  ${top('<label for="dayLook">回放进度</label>','<b id="dayTxt" class="gold"></b>')}
  <input type="range" id="dayLook" min="1" max="14" value="${dayLook}">
  <div class="team note"><span>第 1 天</span>${btn("keyDay","恢复默认回放","link")}<span>第 14 天</span></div>
 </div>
 <div class="section" id="story"></div>
 <div class="note">从默认海域重新模拟，独立于当前进度。小额输入按 68 vB 计，单次支付上限按只生成一个输出估算。若归集后不足 300 聪或能选的零钱不足两笔，就跳过归集。该实验不计隐私或现实中的交易确认风险。</div></section>`;
}
function updateStory(){
 const [first,second]=pathsCache,t=dayLook-1,x=first.rows[t],y=second.rows[t],m=second.merge;
 const enacted=dayLook>=combineDay;
 $("#dayTxt").textContent=`第 ${dayLook} 天 · ${x.rate} sat/vB`;
 const explain=!enacted?"此时还没分岔，两座港口的账本完全相同。":!m.ok?"乙港未达到归集条件，两边一直按同样的规则运行。":`第 ${combineDay} 天，乙港花了 ${coins(m.fee)}，把 ${m.n} 笔零钱合成一笔。`;
 const note=(x.served<y.served&&x.sats>y.sats&&x.net<2100&&x.stock[1]===0)?"甲港剩余资金更多，但一笔付款最多只够付 "+coins(x.net)+"，买不起 2,100 聪的船材。乙港可以补货，常客又带来了回礼。":x.served===y.served?"今天两港接船数量相同。拖动日期，观察手头能用的钱如何变化。":"今天两港接船数相差 "+Math.abs(y.served-x.served)+" 艘。之前的补货、回礼和手续费已经改变了库存与账本。";
 $("#story").innerHTML=`<div class="twin">${[x,y].map((r,i)=>`<div class="tile section">
 ${top(`<h3>${i?"乙港 · 尝试归集":"甲港 · 保留零钱"}</h3>`,`<b class="gold">${r.served} / ${r.arrivals} 艘靠港</b>`)}
 <div class="list">
 ${bill("采购前可用余额",coins(r.sats))}
 ${bill("不抵输入成本",r.stuck+" / "+r.n+" 笔")}
 ${bill("单次支付上限",coins(r.net))}
 <div class="track"><i style="width:${r.sats?100*r.net/r.sats:0}%;background:var(--aqua)"></i></div>
 <small>库存 · 灯油 ${r.stock[0]}　船材 ${r.stock[1]}　口粮 ${r.stock[2]}</small>
 ${bill("当天采购",labelList(r.choices))}
 ${bill("当天手续费",coins(r.cost))}
 ${bill("累计靠港",r.cum+" 艘")}
 </div></div>`).join("")}</div>
 <div class="highlight"><b>${explain}</b><span>${note}</span></div>
 <div class="info"><h3>第 14 天结算</h3><p>甲港累计接待 ${first.served} 艘，剩余 ${coins(first.final)}。乙港累计接待 ${second.served} 艘，剩余 ${coins(second.final)}。改变归集日可以重跑两条时间线。</p></div>`;
}
function quickTest(){
 if(!snapshot)return;
 const v=snapshot.confirmed,base=P.season(0,v),other=P.season(10,v),m=other.merge;
 const line=(title,a)=>`<div class="tile list"><b>${title}</b>${bill("靠港数",a.served+" 艘")}${bill("总手续费",coins(a.fees))}${bill("期末模拟余额",coins(a.final))}</div>`;
 popup("用这些面额试开港",`<p>用所选的 ${v.length} 笔金额替换初始资金。两座港口都没有额外的锁定金，在同一片海域自动经营 14 天。</p>
 ${line("甲港 · 保留零钱",base)}${line("乙港 · 第 10 天尝试归集",other)}
 <p class="note">${m.ok?`乙港用 ${coins(m.fee)} 把 ${m.n} 笔低于 3,000 聪的资金合成一笔。`:"当日可选零钱不足两笔或无法覆盖费用，乙港跳过了归集。"}所有金额仅用于虚拟环境。该模型假定所有确认项均可花费，未验证真实锁定条件，未计隐私代价。</p><div class="actions">${btn("backReport","回到压力测试","secondary")}${btn("close","清除并关闭","primary")}</div>`);
}

const pairs=[[0,1],[0,2],[1,2]];

let trialOrders=null,look=7;
const letterText=m=>`${P.ship(m.from)}请${P.ship(m.to)}改带${G[m.need].name}`;
const replyText=m=>`${P.ship(m.to)}听了${P.ship(m.from)}的口信，${G[m.to%3].name}换成了${G[m.need].name}${m.unloaded?"":"，但已满仓"}`;
function lettersFor(l){
 return [...l.sent.map(letterText),...l.answered.map(replyText),...l.expired.map(m=>P.ship(m.to)+"的口信过期了")].join("。");
}
function signalPanel(){
 if(!trialOrders)trialOrders=P.signalTrial().rows.map(r=>r.use);
 const {a,b,rows}=P.signalTrial(137,4,1,trialOrders);
 const r=rows[look-1],delta=b.served-a.served;
 const first=rows.find(x=>x.letters.served.length!==x.silent.served.length);
 const card=(x,name,color)=>`<div class="tile section"><h3 class="${color}">${name} · 靠港 ${x.served.length} 艘</h3>
 <div class="cargo">${G.map((g,i)=>`<span>${sprite(g.icon,23)} ${g.name} <b class="num">${x.stock[i]}</b></span>`).join("")}</div>
 <small>${!x.ok?"买不起，跳过本单。":""}${x.cause?x.cause+"，"+x.missed+" 艘未进港。":"船队已进港。"}日终余额 ${coins(x.close)}。</small></div>`;
 return `<section class="panel pad">
 <div class="between"><h2>一封口信，能改变几天后的结果？</h2>${btn("resetMail","恢复原局","link")}</div>
 <p class="dim">同一片海域，同一张采购表。原局中，第 4 天两港都少订了船材。只有乙港的船长能捎信，请熟人换货。按天查看，再改一笔订单试试。</p>
 <div class="statline">${stat("甲港 · 不捎信","全季 "+a.served+" 艘")}${stat("乙港 · 捎信","全季 "+b.served+" 艘","mint")}${stat("差额 · 乙减甲",diff(delta)+" 艘",delta<0?"warn":"gold")}</div>
 <div class="tides">${rows.map(x=>`<button data-act="inspect:${x.day}" aria-pressed="${look===x.day}" title="第 ${x.day} 天 · 甲乙各接 ${x.silent.served.length}、${x.letters.served.length} 艘">
 <b>${x.day}</b><span><i style="height:${x.silent.served.length*6+2}px"></i><i style="height:${x.letters.served.length*6+2}px"></i></span><small>${x.letters.answered.length?"回港":x.letters.sent.length?"捎信":x.letters.served.length!==x.silent.served.length?"分岔":"·"}</small></button>`).join("")}</div>
 <div class="between"><small>日靠港数　<span class="gold">▮ 甲港</span>　<span class="mint">▮ 乙港</span></small>${first?btn("inspect:"+first.day,"第 "+first.day+" 天首次出现差距 →","link"):"<small>每日靠港数相同</small>"}</div>
 <div class="between"><h3>第 ${look} 天 · ${P.weather(137,look).title} · ${P.weather(137,look).rate} sat/vB</h3>
 <div class="legend"><small>两港同步订货</small>${G.map((g,i)=>btn("order:"+i,(r.use.includes(i)?"✓ ":"＋ ")+g.name,"secondary"+(r.use.includes(i)?" on":""),false,`aria-pressed="${r.use.includes(i)}"`)).join("")}</div></div>
 <div class="twin">${card(r.silent,"甲港","gold")}${card(r.letters,"乙港","mint")}</div>
 <div class="tile"><p>${lettersFor(r.letters)||"今天没有新的口信"}。</p><p class="note">库存显示日终数量。各港满仓会跳过该项，预算不足会跳过整单。换货占用原本的回礼，灯塔点亮后才收到的油要留到次日。</p></div>
 <div class="between"><small>试着只补最后一天的灯油，观察全季差距。实验不会改写你的存档。</small>${btn("inspect:14","查看第 14 天","secondary")}</div>
 </section>`;
}
function captain(id){
 const peers=Object.keys(s.ties[id]).map(Number).sort((a,b)=>s.ties[id][b]-s.ties[id][a]);
 const timeline=s.log.filter(l=>l.served).map(l=>{
   const acts=[];
   if(l.served.includes(id))acts.push("入港，付给港口 1,000 聪");
   if(l.lost.includes(id))acts.push("等候两天后离开");
   const goods=l.gifts.find(g=>g.id===id);
   if(goods)acts.push("卸下了"+G[goods.i].name);
   acts.push(...l.sent.filter(m=>m.from===id||m.to===id).map(letterText),...l.answered.filter(m=>m.from===id||m.to===id).map(replyText));
   return acts.length?`<div class="tile"><small>第 ${l.day} 天</small><p>${acts.join("。")}。</p></div>`:"";
 }).join("");
 popup(P.ship(id)+" · 船长志",`<p>到港 ${s.visits[id]} 次，通常带回${G[id%3].name}。${s.mail[id]&&s.mail[id].expires>=s.day?letterText(s.mail[id])+"。":""}</p>
 <h3>同排过队的船长</h3><div class="legend">${peers.map(j=>btn("captain:"+j,P.ship(j)+" × "+s.ties[id][j],"secondary")).join("")||"还没认识别的船长"}</div>
 ${timeline||"<small>还没有记录</small>"}
 <div class="legend">${btn("queue","看今日船队")}${btn("page:log","航海日志")}</div>`);
}
function originView(id){
 const history=P.ancestry(s,id);
 if(!history.length)return;
 const roots=history.filter(c=>!c.parents.length);
 popup("资金来历 · #"+id,`<p>沿找零和归集往前，追到 ${roots.length} 笔初始收入。一笔找零可能关联多笔收入，无法据此分辨每一聪的去向。</p>
 ${history.map(c=>`<div class="tile"><small>第 ${c.day} 天 · #${c.id}</small>${top(`<b>${c.source}</b>`,`<b class="mint">${coins(c.v)}</b>`)}
 ${c.parents.length?`<p class="note">输入 ${c.parents.map(k=>"#"+k).join("、")}，支出 ${coins(c.paid)}，手续费 ${coins(c.fee)}。</p>`:""}
 ${c.source.endsWith("号")?btn("captain:"+s.visits.findIndex((_,i)=>P.ship(i)===c.source),"看船长志 →","link"):""}</div>`).join("")}`);
}
function film(){
 const online=typeof location!=="undefined"&&location.hostname==="weijia-lab.com";
 popup("潮汐港 · 预告片",online?`<video aria-label="潮汐港 28 秒预告片" controls playsinline autoplay src="./trailer.mp4" poster="./cover.jpg"></video><p class="note">影片采用模拟航季的回放数据。想知道结局能否改变？</p>${btn("lab:3","重放这封口信","primary")}`:`<p>游戏可离线运行。预告片在官网播放，打开后会联网。</p><a class="mint" href="https://weijia-lab.com/games/tideport/trailer.mp4" target="_blank" rel="noreferrer noopener">打开预告片 ↗</a>`);
}

function laboratory(){
  const start=end()?P.init(s.seed,true):s, days=Math.min(horizon,15-start.day);
  const [a,b]=pairs[pair], f=P.factorial(start,a,b,days);
  const runs=f.runs, y=f.interaction;
  const tabs=`<div class="between"><h1>平行实验</h1><div class="legend">${btn("lab:0","两项补给的合力","secondary"+(!lab?" on":""))}${btn("lab:1","同额双城","secondary"+(lab===1?" on":""))}${btn("lab:2","第 12 天悖论","secondary"+(lab===2?" on":""))}${btn("lab:3","船长的口信","secondary"+(lab===3?" on":""))}</div></div>`;
  if(lab===3)return tabs+signalPanel();
  if(lab===2)return tabs+replayPanel();
  if(lab)return tabs+`<section class="panel pad">
  <h2>同样有 24,000 聪，谁付得起今天的补给？</h2>
  <p class="dim">两个港口都要买灯油和船材，共 3,300 聪。只有钱包里每笔钱的大小不同。试着从 2 拖到 18 sat/vB。</p>
  ${top("<label for='compareRate'>模拟费率</label>",'<b id="rateTxt" class="gold num"></b>')}
  <input id="compareRate" type="range" min="1" max="40" value="${rate}">
  <div id="split" class="section"></div>
  <p class="note">独立实验，按第一天的库存、船队和合并付款规则计算。无法支付的一方当天不采购。两地均不包含锁定资金。这里的净额只含当天的收支。</p>
  </section>`;
  return tabs+`<section class="panel pad">
  <div class="between"><h2>从第 ${start.day} 天分出四条时间线</h2><div class="legend">
  <select aria-label="切换补给组合" id="choosePair">${pairs.map((p,i)=>`<option ${i===pair?"selected":""} value="${i}">${p.map(j=>G[j].name).join(" × ")}</option>`).join("")}</select>
  <select aria-label="推演天数" id="horizon"><option value="1">只看今天</option><option value="7" ${horizon===7?"selected":""}>最多七天</option></select>
  </div></div>
  <p class="dim">用${end()?"开局":`当前`}库存和同一份账本，分别试四种补给。${days>1?`第 2 天起，所有分支都按当天船数补缺，预算不足时优先接船。共推演 ${days} 天。`:"观察几艘船能进港。"}${start.batch?"支付已合并。":"各项分开付费。"}不改动你的钱包。</p>
  <div class="labs">${runs.map((r,j)=>`<section class="scenario">
  <b>${["都不补","只补"+G[a].name,"只补"+G[b].name,"两项都补"][j]}</b>
  ${r.ok?`<div class="big num ${j===3?"gold":""}">${r.count} <small>艘靠港</small></div>
  <div class="list"><div><small>首日支出</small><div class="num">${coins(r.cost)}</div></div><div><small>期间余额变化</small><div class="num ${r.delta>=0?"mint":"warn"}">${diff(r.delta)} 聪</div></div><small>收到 ${r.gifts} 份回礼</small></div>`:'<p class="warn">首日无法支付</p>'}
  ${end()?"":btn("use:"+j,"带回今日方案","secondary",!r.ok)}</section>`).join("")}</div>
  <div class="highlight">${y===null?"至少一组付不起，无法公平比较四组结果。":`<h2 class="mint">交互效应 ${diff(y)} 艘</h2><p>${runs[3].count} − ${runs[1].count} − ${runs[2].count} + ${runs[0].count} = ${y}。${y>0?"一起做比两项单独改善之和多接了 "+y+" 艘。":y<0?"两项效果有重叠，或一起做挤占了以后的预算。":"这一轮没有测出额外的靠港收益。"}</p>`}</div>
  <p class="note">交互效应（interaction effect）= 两项都补 − 只补第一项 − 只补第二项 + 都不补。该数字只描述本局的靠港数，与真实投资回报无关。若某项库存已满，自动跳过该项采购。</p>
  </section>`;
}
function split(){
  $("#rateTxt").textContent=rate+" sat/vB";
  let runs=[1,24].map(k=>P.splitTest(k,rate));
  $("#split").innerHTML=`<div class="twin">${runs.map(({q,count,after},i)=>`<div class="tile section"><h2>${i?"24 笔 × 1,000 聪":"1 笔 × 24,000 聪"}</h2>
    <div class="track" style="height:20px">${Array.from({length:i?24:1},()=>`<i style="background:${i?"var(--gold)":"var(--aqua)"};flex:1"></i>`).join("")}</div>
    <div class="big ${q.ok?"mint":"warn"}">${q.ok?"可以支付":"无法支付"}</div>
    ${bill("靠港",count+" 艘")}${bill("使用输入",q.ok?q.parts[0].ids.length+" 笔":"—")}${bill("手续费",q.ok?coins(q.fee):"—")}${bill("期末余额",coins(after))}</div>`).join("")}</div>
    <div class="highlight"><b>多用一笔钱，模拟手续费就多 ${coins(68*rate)}。</b><span>${68*rate>=1000?"小额港每笔只有 1,000 聪。加一笔输入，能用的钱反而更少。":runs[1].q.ok?`同一单采购，小额港多支付 ${coins(runs[1].q.fee-runs[0].q.fee)} 手续费。`:"小额资金还有效，但扣完手续费，余款已经不够买两项补给。"}</span></div>`;
}
function logbook(){
  const ids=s.visits.map((_,i)=>i).filter(i=>s.visits[i]||Object.keys(s.ties[i]).length).sort((a,b)=>s.visits[b]-s.visits[a]);
  return `<div class="between"><h1>航海日志</h1><div class="legend">${btn("queue",icon("ship")+"查看船队","secondary",end())}${btn("page:port","回到港湾","outline")}</div></div>
    <div class="statline">${stat("累计靠港",s.served+" 艘","mint")}${stat("回礼",s.aid+" 份","gold")}${stat("累计手续费",coins(s.fees))}</div>
    ${ids.length?`<section class="panel pad"><h2>船长志 · 点船名查看往来</h2><div class="legend">${ids.map(i=>btn("captain:"+i,P.ship(i)+" · "+s.visits[i]+" 次 · "+G[i%3].gift,"secondary")).join("")}</div><p class="note">常客回港会送一份物资，收到口信可能换货，存满为止。回礼可能让队伍里的下一艘也能进港。</p></section>`:""}
    <div class="list">${s.log.map(l=>`<section class="panel pad log">
      <div class="between"><h3>第 ${l.day} 天 · ${l.title}</h3><b class="num ${l.delta>=0?"mint":"warn"}">${diff(l.delta)} 聪</b></div>
      ${l.served?`<p>${l.served.length?l.served.map(P.ship).join("、")+"靠港。":""}${l.cause?l.cause+"，"+l.missed+" 艘没能进港。":""}${l.lost.length?l.lost.map(P.ship).join("、")+"离开了。":""}${l.unlock?`次日解锁 ${coins(l.unlock)}。`:""}</p>
      ${lettersFor(l)?`<p class="gold">${lettersFor(l)}。</p>`:""}${l.gifts.length?`<div class="mint">${l.gifts.map(g=>P.ship(g.id)+"送来 1 "+G[g.i].unit+G[g.i].name).join("，")}。</div>`:""}
      <small>${labelList(l.items)} · 补给 ${fmt(l.value)} · ${l.batch?"合并":"分笔"} · 输入 ${l.inputs} 笔 · 找零 ${fmt(l.change)} · 费率 ${l.rate} sat/vB · 船费收入 ${fmt(1000*l.served.length)} 聪</small>`:`<p>${l.detail}</p>`}
      <small>手续费 ${coins(l.fee)} · 结余 ${coins(l.close)}</small>
    </section>`).join("")}
    <div class="tile"><h3>第 1 天 · 抵达潮汐港</h3><p>接管港务金 42,000 聪。其中 18,000 聪由钟楼保管，分别在第 5、10 天解锁。三艘商船在雾中等待。</p></div></div>`;
}
function finish(){
  return `<section class="panel pad"><h1>${s.served>=P.TARGET?"航季目标已达成":"航季结束"} · ${s.served} / ${P.TARGET} 艘</h1>
  <p>14 天里，共有 ${s.visits.filter(Boolean).length} 位船长来访，带回 ${s.aid} 份物资。${s.lost} 艘船等待两天后离开。${s.custom?"本局含额外模拟收款。":""}</p>
  <div class="statline">${stat("船费收入",coins(s.receipts),"mint")}${stat("手续费",coins(s.fees))}${stat("最终余额",coins(P.values(s.coins)),"gold")}</div>
  <div class="actions">${btn("page:log","复盘本季","secondary")}${btn("restart","再来一局","primary")}</div></section>`;
}
function budget(a){
  const v=+($("#amount")?.value||0),count=+($("#count")?.value||1);
  const ok=Number.isSafeInteger(v)&&v>=300*count&&v<=10000000;
  const q=a==="send"&&ok?P.quote(P.free(s),[v],w().rate):null;
  const notice=!ok?"请填整数，每笔至少 300 聪，总计不超过 1,000 万聪。":a==="receive"?`会增加 ${count} 笔，共 ${coins(v)}。本局会标记为自定义。`:q.ok?`使用 ${q.ids.length} 笔，手续费 ${coins(q.fee)}，找零 ${coins(q.change)}。合计支出 ${coins(v+q.fee)}。`:"可用资金不足以覆盖支出及手续费。";
  $("#preview").textContent=notice;
  $("#proceed").disabled=!ok||!!(q&&!q.ok);
}
function pay(kind){
 const send=kind==="send";
 popup(send?"模拟转出":"模拟收款",`<p class="note">${send?"转到模拟城外账户。":"向港口添加模拟资金，试试不同面额。"} 不涉及真实地址或资产。</p>
 <label class="field">总金额（聪）<input id="amount" type="number" min="300" max="10000000" step="1" inputmode="numeric" value="${send?1000:12000}"></label>
 ${send?"":`<label class="field">拆成几笔<select id="count">${[1,4,12,24].map(k=>`<option value="${k}">${k} 笔</option>`).join("")}</select></label>`}
 <div class="tile" id="preview"></div>${btn("commit:"+kind,"确认模拟"+(send?"转出":"收款"),"primary",false,'id="proceed"')}`);
 budget(kind);
}
function feePanel(){
 const q=P.plan(s,bag);
 popup("手续费是怎么算的？",`<div class="highlight">今天的模拟费率是 ${w().rate} sat/vB，每多用一笔输入，费用约多 ${coins(68*w().rate)}。</div>
 <p>每次收款像拿到一枚独立的硬币。支付时从大到小挑选，找零会变成一笔新资金。合并支付让多项采购共用输入和找零。</p>
 <p class="note">按常见隔离见证交易近似，模拟体积为 11 + 68 × 输入笔数 + 31 × 输出笔数，单位为虚拟字节（vB）。若找零不足 300 聪且能付清，差额并入费用。分笔模式允许后续使用刚收到的找零。以上均为游戏假设。</p>
 <div class="tile list">${!bag.length?"今天还没有勾选补给。":!q.ok?"余额不足。":q.parts.map(k=>bill(k.ids.length+" 笔输入 · "+k.bytes+" vB",coins(k.fee))).join("")}</div>
 ${btn("lab:1","用同额双城试一试","secondary")}`);
}

function pickFile(){
 snapshot=null;
 popup("只读钱包快照",`<p>查看自己钱包里，哪些小额资金在高费率下不划算。分析只在当前页面进行，关闭窗口即清除本次结果。游戏进度不会改变。</p>
 <div class="tile list"><b>只选未花费输出（UTXO）的 JSON</b>
 <p>支持 Bitcoin Core 的 <code>listunspent</code> 结果数组和 Esplora 的地址 UTXO 数组。最多 5,000 笔，文件小于 4 MB。</p>
 <p class="warn" style="color:var(--orange)">不要选择钱包备份、私钥或助记词。快照本身也包含财务隐私，请保存在自己设备上。</p></div>
 <input id="snapshot" type="file" aria-label="选择 JSON 快照" accept=".json,application/json">
 ${btn("sample","用示例数据试一次","outline")}`);
}
const report=(arr)=>{
 const m=P.stress(arr,snapshotRate),n=arr.length-m.n;
 return `<div class="list">${bill("纳入分析的金额",coins(P.sum(arr)))}${bill("每笔输入成本",coins(m.threshold))}${bill("不抵输入成本",n+" / "+arr.length+" 笔")}${bill("这部分金额",coins(m.stuck))}</div>
 <div class="track"><i style="width:${100*m.n/Math.max(1,arr.length)}%;background:var(--aqua)"></i><i style="width:${100*n/Math.max(1,arr.length)}%;background:var(--orange)"></i></div>
 <div class="highlight"><small>剔除小额输入后，模拟合为一笔所剩</small><b class="mint num">${coins(m.net)}</b></div>`;
};
function risk(data){
 snapshot=data;
 popup(`${data.kind} · 手续费压力测试`,`${top('<label for="fees">模拟费率</label>','<b class="num gold" id="rateInfo"></b>')}
 <input id="fees" type="range" value="${snapshotRate}" min="1" max="120">
 <div id="report" class="section"></div>
 <p class="note">仅统计${data.kind==="港口可用资金"?"游戏可用资金":"快照确认项"}。另有 ${data.pending.length} 笔未确认，共 ${coins(P.sum(data.pending))}。输入统一按 68 vB 粗估，另计 42 vB。未核验链上状态、脚本、可花费性或交易体积上限，不代表可转出额度。</p>
 <p class="note">结果只保留在本窗口。合并不同来源可能影响隐私。</p>${btn("quick","用这些面额试开港","primary",!data.confirmed.length)}${btn("close","清除结果并返回","secondary")}`);
 updateRisk();
}
function updateRisk(){$("#report").innerHTML=report(snapshot.confirmed);$("#rateInfo").textContent=snapshotRate+" sat/vB"}
function rules(){
  const z=w();
  popup("进港规则",`<div class="highlight"><b>今天${z.title} · ${s.queue.length} 艘待靠港</b>
  <span>要全部接入，最多需要 ${z.oil} 桶灯油、${z.wood*s.queue.length} 份船材、${s.queue.length} 袋口粮。老船长带来的回礼能让你少买一些。</span></div>
  <div class="info"><h3>守灯人先点灯</h3><p>晨雾耗 2 桶油，其余天气耗 1 桶。油不够就不点灯，晴天最多还能进 1 艘，雾天和大风天都进不了。</p></div>
  <div class="info"><h3>拖船一艘一艘接</h3><p>每艘消耗 1 袋口粮和 1 份船材，大风时船材翻倍。每艘给港口 1,000 聪，用独立的一笔模拟收款支付。</p></div>
  <div class="info"><h3>常客把货交给下一艘</h3><p>三天后，老船长会争取再来。每次回访送 1 份自己的货，立刻入库。未靠港的船会多等一天。每天最多排 5 艘。</p></div>
  <div class="info"><h3>船长会捎口信</h3><p>没进港的船长会请同排过队、正在返航的熟人改带缺货。优先找碰面最多的熟人，一位船长只带一封口信，四天后失效。改带的货占掉原来的回礼。灯油在点灯后卸货，最早明天才有用。</p></div>
  <p class="note">每天每种补给只能订一包。灯油上限 8 桶，船材和口粮各 12 份。超额部分舍去，整包计费。</p>${btn("close","回到港口","primary")}`);
}
function queue(){
 popup("今日船队",`<p class="note">靠港按以下顺序处理。老船长给的回礼可以马上用，刚收到的船费要到下一天才能用于采购。</p>
 <div class="list">${(end()?[]:s.queue).map(b=>`<div class="tile">${top(`<h3 class="row">${sprite(G[b.id%3].icon,22)}${P.ship(b.id)}</h3>`,`<small class="${b.wait?"warn":"mint"}">${b.wait?"最后一天等待":s.visits[b.id]?"第 "+(s.visits[b.id]+1)+" 次到港":"初次来访"}</small>`)}<small>${s.visits[b.id]?"靠港回礼":"下次来访会送"} · ${G[s.mail[b.id]?.expires>=s.day?s.mail[b.id].need:b.id%3].name} × 1</small><div>${btn("captain:"+b.id,"船长志 →","link")}</div></div>`).join("")||"本季已结束。"}</div>${btn("rules","查看进港规则","secondary")}`);
}
function how(){
 popup("欢迎来到潮汐港",`<p>用一个比特币模拟钱包经营港口。你有 14 天，让至少 ${P.TARGET} 艘船靠港。每接一艘船就多一笔收入，也多一笔未来可能要付费花掉的零钱。</p>
 <div class="tile list"><h3 class="gold">第一次玩</h3><p>点灯塔和船坞，观察“预计靠港”。再取消其中一项，看看预测变了多少。点支付才会结束这一天。</p><p>打开“平行实验”，一次试四个选择，或比较相同余额在不同费率下的表现。可随时撤销上一步。</p></div>
 <p class="note">游戏使用模拟聪。时间锁是游戏预算规则。没有签名、广播、联网查询或真实托管功能。只读快照独立运行，关闭即清除。本机仅保存本局模拟操作，清空浏览器数据可能丢失进度。</p><div class="actions">${btn("import","只读快照","secondary")}${btn("rules","查看规则","primary")}</div>`);
}
function advance(){
 record({kind:"day",items:[...bag],batch:s.batch});let l=s.log[0];
 beep(l.served.length?2:3);show("port",true);
 toast(`第 ${l.day} 天 · ${l.title} · 余额 ${diff(l.delta)} 聪`);
}
function action(a){
 let [k,v]=a.split(":"),i=Number(v);
 if(k!=="sound"&&k!=="advance"&&k!=="commitDay")beep(0);
 switch(k){
 case "close":return close();
 case "film":return film();
 case "captain":return captain(i);
 case "origin":return originView(i);
 case "inspect":look=i;show("lab");break;
 case "order":{
   let list=trialOrders[look-1];
   trialOrders[look-1]=list.includes(i)?list.filter(j=>j!==i):[...list,i].sort();
   show("lab");break;
 }
 case "resetMail":look=7;trialOrders=null;show("lab");break;
 case "sound":audio=!audio;beep(1);nav();toast(audio?"音效已开":"音效已关");break;
 case "page":selected=[];return show(v,true);
 case "help":return how();
 case "rules":return rules();
 case "goal":return popup("本季任务",`<p>14 天内接待至少 ${P.TARGET} 艘商船。当前已接待 ${s.served} 艘，${s.lost} 艘等不到泊位而离开。</p><div class="track"><i style="background:var(--aqua);width:${Math.min(100,s.served/P.TARGET*100)}%"></i></div><p class="note">目标达成后可以继续到第 14 天。试试只用初始资金和船费收入，让更多常客回港。</p>${btn("rules","查看规则","primary")}`);
 case "queue":return queue();
 case "item":bag=bag.includes(i)?bag.filter(t=>t!==i):[...bag,i];adjust();break;
 case "batch":s.batch=!s.batch;save();adjust();break;
 case "fee":return feePanel();
 case "advance":{
   const l=P.next(s,bag).log[0];
   if(!l.served.length&&s.queue.length){
    return popup("今天没有船能靠港",`<p>${l.cause}。${bag.length?"现在支付会花掉 "+coins(l.value+l.fee)+"，未用完的库存留到明天。":"未添补给，不会扣款。"}${l.lost.length?l.lost.length+" 艘会离开。":"船队会再等一天。"}</p><div class="actions">${btn("close","调整补给","secondary")}${btn("commitDay","仍然结束今天","primary")}</div>`)
   }return advance()
 }
 case "commitDay":return advance();
 case "undo":{
   if(!steps.length)return;
   steps.pop();const batch=s.batch;s=replay(s.seed,steps);s.batch=batch;save();selected=[];bag=[];show(screen);toast("已回到上一步");break
 }
 case "restart":return popup("开启新航季",`<p>重新开局会替换本机的模拟进度。选同一片海域可以复盘原来的天气和费率，换海域会生成新的航程。</p><div class="actions">${btn("new:same","同一片海域","secondary")}${btn("new:other","新海域","primary")}</div>`);
 case "new":s=P.init(v==="same"?s.seed:Math.floor(Math.random()*999999)+1,true);steps=[];bag=[];selected=[];lab=0;pair=0;horizon=1;save();show("port",true);break;
 case "keyDay":combineDay=10;dayLook=12;show("lab");break;
 case "quick":return quickTest();
 case "backReport":return risk(snapshot);
 case "lab":lab=i;show("lab",true);break;
 case "use":{
   const a=pairs[pair];bag=[[],[a[0]],[a[1]],a][i].filter(j=>s.stock[j]<G[j].cap);show("port",true);toast("方案已带回，尚未支付");break
 }
 case "receive":case "send":return pay(k);
 case "all":case "coin":{
   selected=k==="all"?(selected.length===P.free(s).length?[]:P.free(s).map(c=>c.id)):selected.includes(i)?selected.filter(id=>id!==i):[...selected,i];
   const scroll=$(".ledger").scrollTop;show("wallet");$(".ledger").scrollTop=scroll;break
 }
 case "locks":selected=[];show("wallet",true);toast(s.day>=14?"没有剩余天数可以封存":"先选可用资金，再点「封存所选」");break;
 case "lock":return popup("送进钟楼",`<p>把 ${coins(P.values(s.coins.filter(c=>selected.includes(c.id))))} 暂时从可用资金中移出。到指定天早上自动解锁，不收费用、不生息。</p><label class="field">解锁日期<select id="until">${Array.from({length:14-s.day},(_,i)=>`<option value="${i+s.day+1}">第 ${s.day+i+1} 天 · ${i+1} 天后</option>`).join("")}</select></label><p class="note">仅模拟预算限制，不创建链上时间锁。</p>${btn("commit:lock","确认封存","primary")}`);
 case "combine":{
   const q=P.consolidate(s,selected);
   return popup("归集零钱",`<p>把选中的 ${selected.length} 笔资金合为一笔，付一次模拟手续费。</p><div class="tile list">${bill("手续费",coins(q.fee))}${bill("合并后",coins(q.v))}</div><p class="note">${q.ok?"以后花这笔钱只需一个输入。真实交易中，归集可能暴露资金之间的联系。":"合并后不足 300 聪，试试低费率的日子。"}</p>${btn("commit:combine","确认模拟归集","primary",!q.ok)}`);
 }
 case "commit":{
   record(v==="lock"?{kind:v,ids:[...selected],until:+$("#until").value}:v==="combine"?{kind:v,ids:[...selected]}:{kind:v,v:+$("#amount").value,count:+($("#count")?.value||1)});
   const first=s.log[0];beep(1);show(screen);toast(first.title+" · "+first.detail);break
 }
 case "import":return pickFile();
 case "sample":return risk({...P.parseSnapshot(JSON.stringify([1000,400,2000,1300,40000,800,800,9200].map((value,j)=>({txid:(j+1).toString(16).padStart(64,"0"),vout:0,value,status:{confirmed:j!==7}})))) ,kind:"示例数据"});
 case "pressure":snapshotRate=w().rate;return risk({confirmed:P.free(s).map(c=>c.v),pending:[],kind:"港口可用资金"});
 }
}
document.addEventListener("click",e=>{
 const b=e.target.closest("button[data-act]");if(!b||b.disabled)return;
 try{action(b.dataset.act)}catch(err){if(modal.open)$("#err").textContent=err.message;else toast(err.message)}
});
document.addEventListener("input",e=>{
 const a=e.target;
 if(a.id==="dayLook"){dayLook=+a.value;updateStory()}
 if(a.id==="compareRate"){rate=+a.value;split()}
 if(a.id==="fees"){snapshotRate=+a.value;updateRisk()}
 if(a.id==="amount"||a.id==="count")budget($("#count")?"receive":"send");
});
document.addEventListener("change",async e=>{
 const a=e.target;
 if(a.id==="mergeDay"){combineDay=+a.value;pathsCache=[P.season(),P.season(combineDay)];updateStory()}
 if(a.id==="choosePair"){pair=+a.value;show("lab")}
 if(a.id==="horizon"){horizon=+a.value;show("lab")}
 if(a.id==="count")budget("receive");
 if(a.id==="snapshot"){
   const file=a.files[0];if(!file)return;
   try{
     if(file.size>4000000||!/\.json$/i.test(file.name))throw Error("请使用 4 MB 以内的 .json 文件");
     const text=await file.text();if(a!==$("#snapshot")||!modal.open)return;
     const data=P.parseSnapshot(text);a.value="";risk(data);
   }catch(err){
     if(a!==$("#snapshot"))return;
     a.value="";$("#err").textContent=err instanceof DOMException?"无法读取所选文件，请检查权限。":err.message;
   }
 }
});
$("#mark").innerHTML=sprite("mark",46);$("#how").innerHTML=icon("help",21);
show();
})();
