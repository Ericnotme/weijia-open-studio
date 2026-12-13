
// Tideport • original 28s score, synthesized locally. 120 BPM, D major.
const fs=require("node:fs"),hz=44100,N=hz*28,out=new Float32Array(N*2);
const tau=2*Math.PI,rand=(()=>{let n=97;return ()=>((n=Math.imul(n,16807)>>>0)/2147483648)-1})();
function add(i,v,p=0){out[2*i]+=v*(1-p);out[2*i+1]+=v*(1+p)}
function note(t,key,vol,dur,pan=0,kind=0){
 const hz0=440*2**((key-69)/12),start=Math.round(t*hz),len=dur*hz;
 for(let j=0;j<len&&start+j<N;j++){
   const a=j/hz,x=tau*a*hz0,g=Math.min(1,a*125)*Math.exp(-(kind===1?2:4)*j/len)*Math.min(1,(len-j)/2000);
   const v=Math.sin(x+.5*Math.sin(2*x)*Math.exp(-a*8))+.21*Math.sin(2.01*x)+.1*Math.sin(3*x)+.095*Math.sin(1.003*x);
   add(start+j,vol*g*v,pan);
 }
}
const chords=[[50,57,62,66],[45,52,57,61],[47,54,59,62],[43,50,55,59],[50,57,62,66],[45,52,57,61],[43,50,55,59],[45,52,57,61],[47,54,59,62],[43,50,55,59],[40,47,52,55],[45,52,57,61],[50,57,62,66],[50,57,62,69]];
const tune=[[78,76,74,69],[73,76,81,0],[78,74,71,74],[79,78,76,0],[74,78,81,83],[81,76,73,0],[71,74,79,78],[76,73,69,0],[71,74,78,83],[86,83,79,0],[76,0,71,0],[73,0,0,0],[78,76,74,81],[86,0,0,0]];
chords.forEach((c,k)=>{
 const t=k*2;
 note(t,c[0]-12,.145,1.95,0,1);
 for(let j=0;j<8;j++){
   if(k===11&&j>2||k===13&&j>3)continue;
   note(t+j*.25,c[[0,1,2,3,2,1,3,1][j]]+12,.064,.52,j%2?.26:-.26);
   if(k>=2&&k<=9) for(let u=0;u<1600;u++) add(Math.round((t+j*.25)*hz)+u,.016*rand()*Math.exp(-u/320),.14);
 }
 tune[k].forEach((n,i)=>{if(n){note(t+.5*i,n,.122,i===3?.92:1.16,-.08);note(t+.5*i+.366,n,.027,.8,.38)}});
});
for(let t of [0,4,8,12,16,20,24])for(let j=0;j<3;j++)note(t+j*.078,[81,86,90][j]-(t===20?12:0),.05,.7,j*.24-.24);
const buf=Buffer.alloc(44+4*N);
buf.write('RIFF');buf.writeUInt32LE(36+4*N,4);buf.write('WAVEfmt ',8);buf.writeUInt32LE(16,16);buf.writeUInt16LE(1,20);buf.writeUInt16LE(2,22);buf.writeUInt32LE(hz,24);buf.writeUInt32LE(hz*4,28);buf.writeUInt16LE(4,32);buf.writeUInt16LE(16,34);buf.write("data",36);buf.writeUInt32LE(4*N,40);
let wind=0;
for(let i=0;i<2*N;i++){
 wind=.976*wind+.024*rand();
 const s=i/(2*hz);
 buf.writeInt16LE(Math.round(31500*Math.tanh(1.55*(out[i]+wind*(.051+.045*Math.sin(3*s))))*Math.min(1,s*24,28-s)),44+2*i);
}
fs.writeFileSync('trailer/score.wav',buf);
