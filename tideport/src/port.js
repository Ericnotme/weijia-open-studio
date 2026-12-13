/* Tideport. Integer satoshi ledger and deterministic harbor simulation.
   This module has no I/O, signing, address handling or blockchain connection. */
const Port = (() => {
  "use strict";
  const DAYS = 14, TARGET = 34, MAX = 2100000000000000;
  const goods = [
    { name:"灯油", place:"灯塔", unit:"桶", action:"补充灯油", price:1200, size:4, cap:8, gift:"油", icon:"oil", tint:"#ffbd58" },
    { name:"船材", place:"船坞", unit:"份", action:"修理拖船", price:2100, size:6, cap:12, gift:"木", icon:"wood", tint:"#f7a174" },
    { name:"口粮", place:"集市", unit:"袋", action:"购入口粮", price:1500, size:6, cap:12, gift:"粮", icon:"fish", tint:"#7edcce" }
  ];
  const names = "白鹭 青鸟 海盐 晚星 琥珀 银湾 浪花 鲸歌 南风 远山 绯帆 云雀 晨露 逐月 北辰 云雀岛 灯鱼 金桂 雪松 信风 苍梧 星螺 月见 素帆".split(" ");
  const ship = id => names[id]+"号";
  const sum = a=>a.reduce((n,x)=>n+x,0);
  const values = coins => sum(coins.map(c=>c.v));
  const free = s => s.coins.filter(c=>c.until<=s.day);
  const clone = s => JSON.parse(JSON.stringify(s));
  function hash(n) {
    n = Math.imul(n ^ n >>> 16, 0x7feb352d);
    n = Math.imul(n ^ n >>> 15, 0x846ca68b);
    return (n ^ n >>> 16) >>> 0;
  }
  function weather(seed,day) {
    const r=hash(seed*73+day*119);
    const kind=day===1?1:day===2?0:day===3?2:[0,0,1,0,2,1,0,0][r%8];
    const rate=day===1?2:day===2?4:day===3?19:day%5===0?1:[2,3,6,8,13,17,22,3,2,4][(r>>>5)%10];
    return {kind, title:["晴朗","晨雾","大风"][kind], oil:kind===1?2:1, wood:kind===2?2:1, rate};
  }
  function spawn(s){
    // Vessels turned away wait once. Regulars return after three days.
    const line=s.queue.filter(b=>!b.wait).map(b=>({id:b.id,wait:true}));
    const due=s.visits.map((_,id)=>id).filter(i=>s.due[i]>0&&s.due[i]<=s.day).sort((a,b)=>s.due[a]-s.due[b]||a-b);
    for (const id of due) {
      if(line.length>=5) break;
      line.push({id,wait:false}); s.due[id]=0;
    }
    const fresh = s.day===1 ? 3 : 1+hash(s.seed*31+s.day)%3;
    const start=s.day===1?0:hash(s.seed+s.day*91)%names.length;
    for (let k=0,j=0;k<names.length&&j<fresh&&line.length<5;k++){
      const id=(start+k)%names.length;
      if(!s.due[id]&&!line.some(b=>b.id===id)&&!s.visits[id]){
        line.push({id,wait:false}); j++;
      }
    }
    s.queue=line;
  }

  // Only captains who have actually shared a queue can talk to one another.
  // A letter replaces one cargo slot. No new goods or money are created.
  function messages(s,missed,need) {
    const sent=[],day=s.day;
    if(!s.social)return sent;
    for(const {id:a} of s.queue)for(const {id:b} of s.queue){
      if(a!==b)s.ties[a][b]=(s.ties[a][b]||0)+1;
    }
    for(const {id:from} of missed){
      const friends=Object.keys(s.ties[from]).map(Number)
        .filter(to=>s.due[to]>day&&s.due[to]<=day+4&&!s.mail[to]&&to%3!==need)
        .sort((a,b)=>s.ties[from][b]-s.ties[from][a]||s.due[a]-s.due[b]||a-b);
      if(friends.length){
        const to=friends[0],letter={day,from,to,need,expires:day+4,met:s.ties[from][to]};
        sent.push(letter);s.mail[to]=letter;
      }
    }
    return sent;
  }
  // Append-only coin origins survive spends. Never used for snapshots.
  function ancestry(s,id){
    const reached=new Set(),stack=[id];
    while(stack.length){
      const k=stack.pop(),c=s.origins?.[k];
      if(!c||reached.has(k))continue;
      reached.add(k);stack.push(...c.parents);
    }
    return [...reached].map(k=>s.origins[k]).sort((a,b)=>b.id-a.id);
  }
  function mint(s,v,source,until=0,parents=[],fee=0,paid=0) {
    if(!Number.isSafeInteger(v)||v<=0||v>MAX||!Number.isSafeInteger(until)) throw Error("金额或日期不合法");
    const c={id:s.serial++,v,source,until,day:s.day};
    s.coins.push(c);
    if(s.origins)s.origins[c.id]={...c,parents:[...parents],fee,paid};
  }
  function init(seed=137,social=false) {
    let s={seed,day:1,stock:[0,0,3],serial:1,coins:[],queue:[],visits:names.map(()=>0),due:names.map(()=>0),
      served:0,lost:0,fees:0,receipts:0,aid:0,spent:0,extra:0,log:[],custom:false,batch:true,smart:false};
    if(social)Object.assign(s,{social:true,ties:names.map(()=>({})),mail:{},origins:{}});
    [10000,6500,4500,2000,1000].forEach(v=>mint(s,v,"港务金"));
    mint(s,8000,"钟楼",5); mint(s,10000,"钟楼",10);
    spawn(s);
    return s;
  }
  // P2WPKH-like model: fixed overhead + per-input + per-output. A change
  // policy of 300 sats is part of the game, not a relay rule or a quote.
  const bytes=(ins,outs)=>11+68*ins+31*outs;
  function quote(coins,payments,rate) {
    if(!payments.length) return {ok:true,fee:0,change:0,ids:[],value:0,bytes:0};
    const value=sum(payments);
    const ordered=coins.slice().sort((a,b)=>b.v-a.v||a.id-b.id);
    let pool=0, ids=[];
    for(const c of ordered){
      if(c.v<=68*rate) break;
      pool+=c.v; ids.push(c.id);
      const change=pool-value-rate*bytes(ids.length,payments.length+1);
      if(change>=300) return {ok:true,fee:pool-value-change,change,ids,value,bytes:bytes(ids.length,payments.length+1)};
      if(pool>=value+rate*bytes(ids.length,payments.length)) return {ok:true,fee:pool-value,change:0,ids,value,bytes:bytes(ids.length,payments.length)};
    }
    const gap=Math.max(0,value+rate*bytes(ids.length,payments.length)-pool);
    return {ok:false,ids:[],fee:0,change:0,value,gap,uneconomic:coins.filter(c=>c.v<=68*rate).length};
  }
  function deduct(s,q){
    if(!q.ok)throw Error("预算不足");
    s.coins=s.coins.filter(c=>!q.ids.includes(c.id));
    if(q.change) mint(s,q.change,"找零",0,q.ids,q.fee,q.value);
    s.fees+=q.fee;s.spent+=q.value;
  }
  function plan(s,choices,batch=s.batch,rate=weather(s.seed,s.day).rate) {
    const items=goods.map((g,i)=>i).filter(i=>choices.includes(i)&&s.stock[i]<goods[i].cap);
    const n={...s,coins:s.coins.slice(),origins:null},parts=[];
    const costs=items.map(i=>goods[i].price);
    const rows=batch&&costs.length?[costs]:costs.map(v=>[v]);
    for(const row of rows){
      const q=quote(free(n),row,rate);
      if(!q.ok) return {ok:false,items,value:sum(costs),fee:0,blocked:q,rate,parts:[]};
      parts.push(q);deduct(n,q);
    }
    return {ok:true,items,value:sum(costs),fee:sum(parts.map(p=>p.fee)),rate,parts,total:sum(costs)+sum(parts.map(p=>p.fee))};
  }
  function consolidate(s,ids){
    const coins=free(s).filter(c=>ids.includes(c.id)), rate=weather(s.seed,s.day).rate;
    const fee=rate*bytes(coins.length,1);
    const v=values(coins)-fee;
    return {ok:coins.length===ids.length&&ids.length>=2&&v>=300,fee,v};
  }
  function transaction(state,op) {
    const s=clone(state),d=s.day,rate=weather(s.seed,d).rate, ids=op.ids||[];
    const old=values(s.coins);
    const coins=free(s).filter(c=>ids.includes(c.id));
    if(d>DAYS) throw Error("本季已结束");
    let title,detail,fee=0;
    if(op.kind==="receive"){
      if(!Number.isSafeInteger(op.v)||op.v<300||op.v>10000000||![1,4,12,24].includes(op.count)||op.v<op.count*300||s.coins.length+op.count>400)throw Error("请检查金额和笔数，每笔至少 300 聪，最多持有 400 笔");
      const v=Math.floor(op.v/op.count);
      for(let i=0;i<op.count;i++)mint(s,v+(i<op.v%op.count?1:0),"模拟收款");
      title="模拟收款"; detail="收到 "+op.count+" 笔模拟资金。";s.custom=true;s.extra+=op.v;
    } else if(op.kind==="send"){
      if(!Number.isSafeInteger(op.v)||op.v<300||op.v>MAX) throw Error("请输入至少 300 聪的整数");
      const q=quote(free(s),[op.v],rate);
      deduct(s,q);fee=q.fee;
      title="模拟转出";detail="城外支出 "+op.v+" 聪，动用 "+q.ids.length+" 笔，找零 "+q.change+" 聪。";
    } else if(op.kind==="combine"){
      const q=consolidate(s,ids);if(!q.ok)throw Error("归集后至少保留 300 聪");
      s.coins=s.coins.filter(c=>!ids.includes(c.id));s.fees+=q.fee;mint(s,q.v,"归集",0,ids,q.fee);
      fee=q.fee;title="归集零钱";detail="将 "+ids.length+" 笔合为一笔 "+q.v+" 聪的余额。";
    } else if(op.kind==="lock"){
      if(!coins.length||coins.length!==ids.length||!Number.isSafeInteger(op.until)||op.until<=d||op.until>DAYS)throw Error("请选可用资金和有效到期日");
      for(const c of coins)c.until=op.until;
      title="钟楼封存";detail=values(coins)+" 聪将在第 "+op.until+" 天开始时可用。";
    } else throw Error("无法识别操作");
    s.log.unshift({day:d,title,detail,fee,delta:values(s.coins)-old,close:values(s.coins)});
    return s;
  }
  function next(state,choices,batch=state.batch,forcedRate){
    if(state.day>DAYS)throw Error("本季已结束");
    const s=clone({...state,log:[]}), d=s.day, w=weather(s.seed,d);
    const old=values(s.coins),p=plan(s,choices,batch,forcedRate);
    if(!p.ok)throw Error("可用金额不足，请调整补给");
    for(const part of p.parts)deduct(s,part);
    for(const i of p.items)s.stock[i]=Math.min(goods[i].cap,s.stock[i]+goods[i].size);
    const light=s.stock[0]>=w.oil;
    if(light&&s.queue.length)s.stock[0]-=w.oil;
    const limit=light?s.queue.length:w.kind===0?1:0;
    let served=[],gifts=[],lost=[],answered=[],expired=[],cause="",need=-1;
    if(s.social)for(const m of Object.values(s.mail)){
      if(m.expires<d){expired.push(m);delete s.mail[m.to]}
    }
    for(const b of s.queue){
      if(served.length>=limit){need=0;cause="灯油不足";break}
      if(s.stock[1]<w.wood){need=1;cause="船材不足";break}
      if(!s.stock[2]){need=2;cause="口粮不足";break}
      s.stock[1]-=w.wood;s.stock[2]--;
      s.served++;served.push(b.id);
      const note=s.mail?.[b.id],i=note?note.need:b.id%3;
      if(note){
        answered.push({...note,unloaded:s.stock[i]<goods[i].cap});
        delete s.mail[b.id];
      }
      if(s.visits[b.id]>0&&s.stock[i]<goods[i].cap) {
        // A returning ship unloads its cargo before the next tow starts.
        s.stock[i]++;s.aid++;gifts.push({id:b.id,i});
      }
      s.visits[b.id]++;s.due[b.id]=d+3;
      mint(s,1000,ship(b.id));s.receipts+=1000;
    }
    const missed=s.queue.slice(served.length);
    lost=missed.filter(b=>b.wait).map(b=>b.id);
    const sent=messages(s,missed,need);
    s.lost+=lost.length;
    s.queue=missed.filter(b=>!b.wait);
    s.day++;
    const unlock=values(s.coins.filter(c=>c.until===s.day));
    const record={day:d,sent,answered,expired,title:"接待 "+served.length+" / "+state.queue.length+" 艘",served,gifts,light,missed:missed.length,lost,cause,
      unlock,items:p.items,fee:p.fee,rate:p.rate,batch,value:p.value,delta:values(s.coins)-old,close:values(s.coins),
      inputs:sum(p.parts.map(k=>k.ids.length)),change:sum(p.parts.map(k=>k.change))};
    s.log=[record,...state.log];
    if(s.day<=DAYS)spawn(s);
    return s;
  }
  // Choose a minimal restock from this morning's publicly visible conditions.
  function suggest(s) {
    const w=weather(s.seed,s.day),n=s.queue.length, need=[w.oil,w.wood*n,n];
    const items=[0,1,2].filter(i=>s.stock[i]<need[i]&&s.stock[i]<goods[i].cap);
    if(plan(s,items).ok) return items;
    let best=[],count=next(s,[]).served,cost=0;
    for(let mask=1;mask<8;mask++) {
      const use=items.filter(i=>mask&(1<<i)),q=plan(s,use);
      if(q.ok){const v=next(s,use).served; if(v>count||v===count&&q.total<cost){count=v;cost=q.total;best=use}}
    }
    return best;
  }
  function factorial(s,a=0,b=1,days=1){
    const runs=[[],[a],[b],[a,b]].map(items=>{
      const q=plan(s,items);
      if(!q.ok)return {items,ok:false};
      let n=next(s,items);
      for(let i=1;i<days&&n.day<=DAYS;i++)n=next(n,suggest(n));
      return {items,ok:true,count:n.served-s.served,cost:q.total,fee:n.fees-s.fees,delta:values(n.coins)-values(s.coins),gifts:n.aid-s.aid};
    });
    return {runs,interaction:runs.every(r=>r.ok)?runs[3].count-runs[1].count-runs[2].count+runs[0].count:null};
  }
  function splitTest(k,rate){
    const s=init();s.coins=[];
    for(let i=0;i<k;i++)mint(s,24000/k,"实验");
    const q=plan(s,[0,1],true,rate);
    const n=next(s,q.ok?[0,1]:[],true,rate);
    return {q,count:n.served,after:values(n.coins)};
  }
  function parseSnapshot(txt) {
    if(typeof txt!=="string"||txt.length>4000000)throw Error("请选择小于 4 MB 的 JSON 文件");
    let raw;
    try{raw=JSON.parse(txt)}catch{throw Error("请使用有效的 JSON 数组，不要选择钱包备份文件")}
    if(!Array.isArray(raw)||!raw.length||raw.length>5000)throw Error("需要 1 至 5,000 笔未花费输出");
    const seen=new Set(),confirmed=[],pending=[];let total=0;
    const core=Object.hasOwn(raw[0]||{},"amount");
    for(const row of raw) {
      if(!row||typeof row!=="object"||typeof row.txid!=="string"||!/^[0-9a-f]{64}$/i.test(row.txid)||!Number.isSafeInteger(row.vout)||row.vout<0||row.vout>4294967295)throw Error("交易编号或输出序号有误，请只选未花费输出列表");
      const key=row.txid.toLowerCase()+":"+row.vout;
      if(seen.has(key))throw Error("文件包含重复的输出，已停止读取");seen.add(key);
      if(core===Object.hasOwn(row,"value")||core!==Object.hasOwn(row,"amount"))throw Error("缺少金额或金额单位不统一");
      let sat,ok;
      if(core){
        const a=row.amount;
        if(typeof a!=="number"||!Number.isFinite(a)||a<0||a>21000000||!Number.isSafeInteger(row.confirmations)||row.confirmations<0) throw Error("请检查 Bitcoin Core 金额或确认数");
        sat=Math.round(a*1e8);
        if(sat/1e8!==a)throw Error("比特币金额超出聪的精度");
        ok=row.confirmations>0;
      } else {
        sat=row.value;
        if(typeof row.status?.confirmed!=="boolean")throw Error("缺少 Esplora 确认状态");
        ok=row.status.confirmed;
      }
      if(!Number.isSafeInteger(sat)||sat<0||sat>MAX-total)throw Error("金额超出范围");
      total+=sat;(ok?confirmed:pending).push(sat);
    }
    return {confirmed,pending,kind:core?"Bitcoin Core":"Esplora"};
  }
  function stress(vals,rate) {
    const threshold=rate*68,large=vals.filter(v=>v>threshold),stuck=vals.filter(v=>v<=threshold);
    return {threshold,n:large.length,stuck:sum(stuck),net:Math.max(0,sum(large)-rate*bytes(large.length,1))};
  }

  // A replay changes one decision only, then both policies react to their own
  // holdings. Snapshot amounts are used by value, never as keys or game saves.
  function season(mergeDay=0,amounts=null) {
    let s=init(137),rows=[];
    if(amounts!==null){
      s.coins=[];s.serial=1;
      for(const v of amounts)if(v>0)mint(s,v,"副本");
    }
    let merge=null;
    for(let d=1;d<=DAYS;d++){
      const rate=weather(s.seed,d).rate;
      const morning=free(s);
      if(mergeDay===d){
        const ids=morning.filter(c=>c.v<3000).map(c=>c.id);
        const trial=consolidate(s,ids);
        merge={...trial,n:ids.length,rate};
        if(trial.ok)s=transaction(s,{kind:"combine",ids});
      }
      const stock=[...s.stock],available=free(s);
      const costs=stress(available.map(c=>c.v),rate),items=suggest(s),n=next(s,items),log=n.log[0];
      rows.push({day:d,open:values(morning),sats:values(available),net:costs.net,n:available.length,stuck:available.length-costs.n,
        served:log.served.length,arrivals:s.queue.length,cum:n.served,cost:log.fee+(mergeDay===d&&merge?.ok?merge.fee:0),
        stock,choices:items,rate,close:values(n.coins),lost:n.lost,aid:n.aid});
      s=n;
    }
    return {merge,rows,served:s.served,fees:s.fees,final:values(s.coins)};
  }


  // Hold the morning order fixed across branches. If unaffordable,
  // skip the basket and expose the skip, never borrow silently.
  function signalTrial(seed=137,skip=4,good=1,policy) {
    let a=init(seed,false),b=init(seed,true);
    const rows=[];
    for(let d=1;d<=DAYS;d++){
      let use=policy?policy[d-1]:suggest(a);
      if(!policy&&d===skip)use=use.filter(i=>i!==good);
      const settle=s=>{
        const ok=plan(s,use).ok;
        const nextState=next(s,ok?use:[]);
        const r=nextState.log[0];
        return [nextState,{...r,ok,total:nextState.served,stock:[...nextState.stock]}];
      };
      let silent,letters;
      [a,silent]=settle(a);[b,letters]=settle(b);
      rows.push({day:d,use,silent,letters});
    }
    return {rows,a,b};
  }
  return {ancestry,signalTrial,season,init,weather,plan,quote,free,values,sum,next,suggest,transaction,consolidate,factorial,splitTest,goods,ship,DAYS,TARGET,parseSnapshot,stress};
})();
if(typeof module!=="undefined"&&module.exports)module.exports=Port;
