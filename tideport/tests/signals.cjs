
const assert=require('node:assert/strict'),P=require('../src/port.js');
const {a,b,rows}=P.signalTrial();
assert.deepEqual([a.served,b.served],[52,47]);
assert.deepEqual(rows[3].letters.sent,[{day:4,from:1,to:0,need:1,expires:8,met:2}]);
assert.equal(rows[6].letters.answered[0].unloaded,true);
assert.deepEqual(rows[6].letters.stock,[2,3,3]);
assert.deepEqual(rows[6].silent.stock,[3,2,3]);
assert.deepEqual(rows.filter(r=>r.silent.served.length!==r.letters.served.length).map(r=>[r.day,r.silent.served.length,r.letters.served.length]),[[11,3,4],[12,4,3],[14,5,0]]);
assert.equal(rows[13].letters.cause,"灯油不足");
assert(rows.every(r=>r.letters.ok&&r.silent.ok&&String(r.letters.items)===String(r.silent.items)));
const orders=rows.map(r=>r.use);
orders[13]=[0,2];
const fix=P.signalTrial(137,4,1,orders);
assert.deepEqual([fix.a.served,fix.b.served],[52,52]);
const alt=P.signalTrial(137,4,2);
assert.deepEqual([alt.a.served,alt.b.served],[52,53]);
let s=P.next(P.init(137,true),[0,1]);
const join=s.coins.filter(c=>c.source==="找零"||c.source==="白鹭号").map(c=>c.id);
s=P.transaction(s,{kind:'combine',ids:join});
assert.equal(P.ancestry(s,s.serial-1).length,4);
let sent=0,replies=0,expired=0;
for(let seed=1;seed<=250;seed++){
  let s=P.init(seed,true);
  for(let d=1;d<=14;d++){
    const saved=JSON.stringify(s),use=[0,1,2].filter(i=>(d*13+i*17+seed*7)%11<5);
    const n=P.next(s,P.plan(s,use).ok?use:[]),r=n.log[0];
    assert.equal(saved,JSON.stringify(s));
    assert.equal(P.values(n.coins),42000+n.receipts-n.spent-n.fees);
    assert.equal(n.receipts,n.served*1000);
    assert.equal(new Set(r.gifts.map(x=>x.id)).size,r.gifts.length);
    for(const m of r.sent){
      assert(n.ties[m.from][m.to]&&m.to!==m.from&&m.to%3!==m.need);
      assert(s.queue.some(x=>x.id===m.from)&&!r.served.includes(m.from));
      assert.equal(m.day,d);assert.equal(m.expires,d+4);sent++;
    }
    for(const m of r.answered){
      assert(s.mail[m.to]?.day===m.day&&d<=m.expires&&d>m.day);
      assert(r.served.includes(m.to));
      if(m.unloaded)assert(r.gifts.some(g=>g.id===m.to&&g.i===m.need));
      replies++;
    }
    for(const m of r.expired){assert(d>m.expires);expired++}
    for(const c of Object.values(n.origins))if(c.parents.length){
      assert(c.parents.every(k=>k<c.id));
      assert.equal(c.v+c.fee+c.paid,P.sum(c.parents.map(i=>n.origins[i].v)));
    }
    s=n;
  }
}
assert(sent>0&&replies>0&&expired>0);
console.log("Mail and coin provenance tests passed.",{sent,replies,expired});
