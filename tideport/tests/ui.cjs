
const fs=require("node:fs"),vm=require("node:vm"),assert=require("node:assert/strict");
const pack="";
const {parseHTML}=require(pack+"linkedom"),{createCanvas}=require(pack+"@napi-rs/canvas");
const store={};
function session(){
 const {window,document}=parseHTML(fs.readFileSync('dist/index.html','utf8'));
 const $=s=>document.querySelector(s);
 Object.assign($("#modal"), {showModal(){this.open=true},close(){this.open=false}});
 const prototype=Object.getPrototypeOf(document.createElement("canvas"));
 prototype.getContext=function(){
   const can=this._context||(this._context=createCanvas(this.width||540,this.height||264).getContext('2d'));
   if(!can._orig){
     can._orig=can.drawImage.bind(can);
     can.drawImage=(a,...args)=>can._orig(a._context?a._context.canvas:a,...args)
   }
   return can;
 };
 const ctx={document,console,window:{scrollTo(){}},setTimeout(){return 1},clearTimeout(){},matchMedia(){return {matches:false}},requestAnimationFrame(){},localStorage:{getItem(k){return store[k]||null},setItem(k,v){store[k]=v}}};
 const context=vm.createContext(ctx);
 for(const el of document.querySelectorAll('script'))vm.runInContext(el.textContent,context);
 function tap(a){
   const e=$('[data-act="'+a+'"]');assert(e,'Missing '+a);assert(!e.disabled,"disabled "+a);e.click();assert(!$("#err")?.textContent,$("#err")?.textContent)
 }
 return {$,tap,window,document};
}
const {$,tap,document,window}=session();
const txt=() => $("#main").textContent;

assert(txt().includes("42,000"));
tap("film");assert($("#content").textContent.includes("预告片"));tap("close");
tap("lab:3");assert(txt().includes("白鹭号"));assert(txt().includes("全季 47 艘"));
tap("inspect:4");assert(txt().includes("青鸟号请白鹭号改带船材"));
tap("inspect:14");assert(txt().includes("灯油不足"));tap("order:0");assert(!txt().includes("全季 47 艘"));tap("resetMail");tap("page:port");
tap("item:0");tap("item:1");assert(txt().includes("3,644 聪"));
tap("batch");assert(txt().includes("3,864 聪"));tap("batch");
tap("rules");tap("close");tap("queue");tap("close");tap("goal");tap("close");tap("fee");tap("lab:1");assert($("#split").textContent.includes("无法支付"));
$("#compareRate").value=2;$("#compareRate").dispatchEvent(new window.Event("input",{bubbles:true}));assert(!$("#split").textContent.includes("无法支付"));
tap("lab:2");assert(txt().includes("51,735"));assert(txt().includes("48,905"));$("#dayLook").value=10;$("#dayLook").dispatchEvent(new window.Event("input",{bubbles:true}));assert(txt().includes("第 10 天 · 1 sat/vB"));tap("keyDay");tap("lab:0");assert(txt().includes("交互效应 +3 艘"));tap("use:3");tap("advance");assert(txt().includes("41,356"));
tap("page:log");assert(txt().includes("白鹭号"));tap("captain:0");assert($("#content").textContent.includes("青鸟号"));tap("close");tap("page:wallet");
tap("coin:8");tap("origin:8");assert($("#content").textContent.includes("#1"));tap("close");tap("coin:8");
tap("coin:2");tap("coin:3");tap("combine");tap("commit:combine");assert(txt().includes("40,644"));
tap("undo");assert(txt().includes("41,356"));
tap("coin:2");tap("lock");$('#until option').setAttribute('selected','selected');tap("commit:lock");assert(txt().includes("第 3 天解锁"));tap("undo");tap("pressure");tap("close");tap("import");tap("sample");assert($("#report").textContent.includes("46,300"));tap("quick");assert($("#content").textContent.includes("试开港"));tap("backReport");tap("close");assert(!JSON.stringify(store).includes("46300"));
tap("send");tap("commit:send");tap("undo");
tap("receive");tap("commit:receive");assert(txt().includes("53,356"));tap("undo");
tap("page:port");tap("undo");assert(txt().includes("42,000"));
tap("advance");tap("commitDay");assert(txt().includes("第 2 / 14 天"));
const newSession=session();assert(newSession.$("#main").textContent.includes("第 2 / 14 天"));
for(let i=0;i<13;i++){tap("advance");if($("#modal").open)tap("commitDay")}
assert(txt().includes("航季结束"));tap("page:log");tap("page:lab");tap("page:port");tap("restart");tap("new:same");assert(txt().includes("42,000"));
console.log('UI smoke checks passed',JSON.stringify(store).length);
