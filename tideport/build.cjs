const fs = require('node:fs');
const read=f=>fs.readFileSync('src/'+f,'utf8');
const html=read('index.template').replace("/*CSS*/",()=>read("game.css")).replace("/*PORT*/",()=>read("port.js")).replace("/*ART*/",()=>read("harbor.js")).replace("/*UI*/",()=>read("ui.js"));
fs.mkdirSync('dist',{recursive:true});
fs.writeFileSync('dist/index.html',html);
console.log('Tideport built',Buffer.byteLength(html),'bytes');
