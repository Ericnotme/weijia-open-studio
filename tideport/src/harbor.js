/* Hand-drawn pixel scenery. Logical pixels are never smoothed. */
const Harbor = (() => {
  "use strict";
  const W=540,H=264, sea=144;
  let c,R;
  const pos=n=>Math.round(n);
  const rect=(x,y,w,h,color)=>{if(w<=0||h<=0)return;c.fillStyle=color;c.fillRect(pos(x),pos(y),pos(w),pos(h))};
  const dot=(x,y,col)=>rect(x,y,1,1,col);
  const line=(x,y,a,b,col,w=1)=>{
    let d=Math.max(Math.abs(a-x),Math.abs(b-y),1);for(let i=0;i<=d;i++)rect(x+(a-x)*i/d,y+(b-y)*i/d,w,w,col)
  };
  const disc=(x,y,r,col,ratio=1)=>{
    for(let j=-Math.floor(r*ratio);j<=Math.floor(r*ratio);j++){
      let n=Math.round(Math.sqrt(Math.max(0,r*r-j*j/(ratio*ratio))));
      rect(x-n,y+j,2*n+1,1,col);
    }
  };
  const poly=(points,col)=>{
    let yy=points.map(p=>p[1]);
    for(let y=Math.min(...yy);y<=Math.max(...yy);y++){
      const xs=[];
      for(let i=0;i<points.length;i++){
        const [x1,y1]=points[i],[x2,y2]=points[(i+1)%points.length];
        if((y1<=y&&y2>y)||(y2<=y&&y1>y))xs.push(x1+(x2-x1)*(y-y1)/(y2-y1))
      }
      xs.sort((a,b)=>a-b);
      for(let i=0;i<xs.length;i+=2)rect(pos(xs[i]),y,pos(xs[i+1])-pos(xs[i])+1,1,col)
    }
  };
  const ink="#192542",dark="#22365a",bark="#523448",wood="#a66042",oak="#d78646",gold="#ffd674",foil="#fff4b9",red="#dc5036";
  function rand(seed){let z=seed;return n=>{z=(Math.imul(z,1664525)+1013904223)>>>0;return Math.floor(z*n/4294967296)}}
  const pick=a=>a[R(a.length)];
  function bands(y,h,colors){
    for(let i=0;i<h;i++){
      let idx=i/h*(colors.length-1), k=Math.floor(idx),u=idx-k;
      let channel=j=>parseInt(colors[k].slice(j,j+2),16)*(1-u)+parseInt(colors[k+1].slice(j,j+2),16)*u;
      rect(0,y+i,W,1,'rgb('+[0,2,4].map(j=>pos(channel(j))).join(',')+')')
    }
  }
  function cloud(x,y,size){
    const pts=[];
    for(let i=0;i<14;i++){
      const t=i/13, r=2+Math.floor((size/6+R(6))*Math.sin(Math.PI*t));
      pts.push([x+pos(t*size),y-R(3)-pos(r*.5),r]);
    }
    for(const [dy,col] of [[-2,"#fff2bf"],[0,"#ffcf9b"],[4,"#f4abab"]]){
      for(const [a,b,r] of pts)disc(a,b+dy,r,col,.65);
      rect(x-7+R(11),y+dy,size+5,2,col);
    }
    for(let i=0;i<12;i++)rect(x+R(size+24)-15,y+R(8)+2,R(22)+3,1,pick(["#ffd397","#ffe3a9","#fff2bd"]))
  }
  function ridge(y,amp,phase,front,edge,shine) {
    let last=y;
    for(let x=0;x<W;x++){
      let yy=Math.floor(y+amp*(Math.sin(x/23+phase)*.49+Math.cos(x/13+phase*2)*.3+Math.sin(x/54)*.44+Math.sin(x/6)*.12)+R(3)/2);
      rect(x,yy,1,sea-yy+1,front);
      if(yy<last)rect(x,yy,1,R(5)+1,edge);
      if(R(7)===0)line(x,yy+R(4),x-6,yy+7,shine);
      last=yy;
    }
  }
  function sky(){
    bands(0,sea+1,["357db1","68becf","ffd79c","ffbb7d","ffde99"]);
    for(let i=0;i<55;i++)rect(R(W),R(98)+13,R(38)+2,1,"#ffedbd36");
    for(const p of [[-15,42,76],[48,65,38],[84,32,35],[217,47,45],[241,41,92],[303,50,44],[370,31,105],[448,53,135],[2,98,94],[122,94,73],[364,86,67]])cloud(...p);
    for(let r=51;r>16;r-=3)disc(165,77,r,"#ffdd6a17");
    disc(165,77,17,"#ffe997");disc(165,77,16,"#fffdd1");
    for(let i=0;i<9;i++)rect(103+R(103),77+R(25),5+R(32),1,"#ffec9d94");
    ridge(110,24,5,"#cf8690","#ffc58e","#e29996");
    ridge(122,18,2,"#956f91","#f9a48a","#b57791");
    for(let i=0;i<26;i++){let x=R(540);rect(x,112+R(21),R(53)+6,1,"#ffc5a16e")}
    ridge(135,13,1,"#496581","#bc8188","#836d88");
    for(let i=0;i<175;i++){
      let x=R(540),y=141-R(6);
      if(x>109&&x<191)continue;
      let h=1+R(6);rect(x,y-h,3,h+9,"#556583");rect(x,y-h,3,1,"#d8917d");
      if(R(8)===0){rect(x,y-h-7,3,8,"#5b5e79");line(x+1,y-h-14,x+1,y-h-6,"#5b5e79")}
    }
    rect(0,sea-2,W,2,"#ffdc97");
    bands(sea,H-sea,["87d2c3","3fadd0","2384ad","126297","103568"]);
    for(let i=0;i<1750;i++){
      const x=R(W),y=sea+R(H-sea),l=2+R(y<180?10:20);
      const col=pick(["#66efdf54","#ace8d65a","#00376240","#02377060","#227dac","#06558f60"]);
      rect(x,y,l,1,col);
      if(i%6===0)rect(x+2,y+1,l*.45,1,col);
    }
    for(let i=0;i<210;i++){
      let y=sea+R(100),x=165+R(Math.floor((y-120)*.86))-Math.floor((y-120)*.43);
      rect(x,y,2+R(14),1,pick(["#fffdc3","#ffd57ab0","#ffb16c91","#ffe39870"]));
    }
  }
  function bush(x,y,r,bright=false){
    let p=bright?["#233e4a","#19705d","#689950","#acc856","#f3d16b"]:["#132d48","#154759","#16675c","#469653","#9cbd57"];
    disc(x,y,r,p[0],.74);
    for(let i=0;i<11;i++){
      let a=x+R(2*r)-r,b=y-R(r);
      disc(a,b,R(Math.ceil(r/2))+2,p[1]);disc(a-1,b-2,2+R(3),p[2]);
      if(i%3)disc(a-2,b-3,2,p[3]);
      rect(a-2,b-5,2,1,p[4]);
    }
  }
  function pine(x,y,h) {
    rect(x-1,y-h,2,h,bark);
    for(let i=h-5;i>0;i--){
      let w=pos(i/5+Math.sin(i*.65)+1);
      rect(x-w,y-h+i,2*w+1,1,"#174157");
      rect(x-w,y-h+i,w,1,"#216156");
      rect(x-w,y-h+i,1+R(2),1,"#82a353");
    }
  }
  function cliff(x,y,w,h){
    const rock=["#203657","#374363","#535273","#81627a","#bb8278"];
    for(let i=0;i<12;i++)rect(x-3+R(15),y+h+R(15),w-9+R(20),1,pick(["#204067aa","#153766a9","#19486caa"]));
    for(let j=h;j>=0;j--){
      const b=Math.floor(Math.sin(j*.38)*2+j*.12);
      rect(x-b,y+j,w+b*2,1,rock[0])
    }
    for(let a=x;a<x+w;){
      const l=R(8)+4,t=y+R(6),height=h-R(8);
      rect(a,t,l,height,rock[1]);rect(a,t,l-2,R(height),rock[2]);
      rect(a,t,2,height,rock[3]);rect(a,t,l,3,rock[4]);
      for(let k=0;k<5;k++)rect(a+R(l),t+R(height),1,R(6)+1,pick(rock));
      a+=l;
    }
    for(let a=x-7;a<x+w+6;a+=3){
      let b=y+h+R(4)-4;disc(a,b,R(4)+2,rock[0]);rect(a-2,b-3,3,1,rock[3]);
      if(R(3))rect(a-2,b+4,3+R(6),1,"#87ded3");
    }
    rect(x-3,y-2,w+6,6,"#344d47");
    for(let j=0;j<w+6;j++){
      let a=x+j-3,b=y-R(3);
      rect(a,b,1,R(8)+2,pick(["#166456","#506f3b","#324f41"]));
      rect(a,b,1,2,pick(["#ffdb71","#8cba4c","#bfd45c"]));
    }
  }
  function tile(x,y,w,h,teal,shift=0){
    const colors=teal?["#152845","#21466a","#186076","#258b87","#70c39a"]:["#52293f","#8e363b","#c34a37","#e9703b","#ffb34e"];
    for(let j=h+1;j>=0;j--){
      const left=x+Math.round((h-j)*shift/h),end=w-Math.round((h-j)*shift*.45/h);
      rect(left-1,y+j,end+3,1,colors[0]);
      if(j>=h)continue;
      rect(left,y+j,end,1,colors[j%4===3?1:2]);
      for(let i=0;i<end-3;i+=4)rect(left+i+j%2,y+j,3,1,colors[j%4===3?1:2+R(2)]);
      rect(left,y+j,1,1,colors[4]);
    }
    rect(x+shift-1,y-1,w-pos(shift*.4)+2,2,colors[4]);
  }
  function windowAt(x,y,lit=true){
    rect(x-1,y-1,6,8,bark);rect(x,y,4,6,lit?gold:dark);rect(x,y,1,6,lit?foil:"#3e6991");
    rect(x,y+2,4,1,bark);rect(x+2,y,1,6,bark);rect(x-1,y+6,6,1,oak);
  }
  function cottage(x,y,w,h,teal=false,floors=1){
    const top=y-h;
    rect(x-1,top,w+2,h+1,ink);rect(x,top,w,h,"#cf7953");rect(x,top,pos(w*.56),h,"#f4b872");
    rect(x,top,2,h,wood);rect(x+w-3,top,3,h,bark);
    rect(x+pos(w*.56),top,2,h,bark);rect(x,top,w,4,bark);
    for(let j=0;j<floors;j++){
      const b=y-j*12-10;
      rect(x,b-2,w,2,bark);
      for(let a=x+4;a<x+w-5;a+=9)windowAt(a,b,j%2||a%3!==1);
    }
    rect(x+4,y-10,7,10,ink);rect(x+5,y-8,5,8,wood);rect(x+6,y-6,1,1,gold);
    rect(x+w-10,top-15,5,13,bark);rect(x+w-10,top-14,2,9,oak);
    rect(x+w-11,top-16,7,2,ink);
    tile(x-3,top-12,w+6,13,teal,7);
    rect(x-4,top+1,w+7,2,ink);
    for(let a=x;a<x+w;a+=6)rect(a,top+2,2,2,bark);
  }
  function spire(x,y,w,h,teal){
    const col=teal?["#102845","#1d4666","#246d78","#4cad99","#abd480"]:["#492339","#942e3c","#dd4936","#ff8843","#ffd271"];
    for(let j=0;j<h;j++){
      const k=Math.ceil(Math.pow(j/h,1.5)*w);
      rect(x-k-1,y+j,2*k+3,1,col[0]);rect(x-k,y+j,2*k,1,col[1]);
      rect(x-k,y+j,k+1,1,col[2]);rect(x-k,y+j,Math.floor(k/2),1,col[3]);
      dot(x-k,y+j,col[4]);if(j%5===0)rect(x-k,y+j,k*2,1,col[0]+"88");
    }
    rect(x-w-1,y+h,w*2+3,2,ink);
  }
  function flag(x,y,col=red){
    rect(x,y,1,16,ink);rect(x-1,y-1,3,2,gold);
    rect(x+1,y+1,6,5,col);rect(x+7,y+2,6,5,col);rect(x+13,y+1,2,2,col);
    rect(x+13,y+6,2,1,col);rect(x+1,y+1,6,1,"#ffcc71");
  }
  function lightHouse(x,y){
    for(let j=0;j<58;j++){
      const w=9+Math.floor(j*.105);
      let colors= Math.floor((j+2)/13)%2?["#952f43","#db4637","#ff6e41","#ff9d59"]:["#906778","#e5af98","#ffe2b0","#fff5ca"];
      rect(x-w-1,y-58+j,2*w+3,1,ink);
      rect(x-w,y-58+j,2*w+1,1,colors[0]);
      rect(x-w,y-58+j,w+4,1,colors[1]);rect(x-w,y-58+j,w,1,colors[2]);rect(x-w+2,y-58+j,3,1,colors[3]);
    }
    for(let i=0;i<3;i++){let b=y-49+i*14;rect(x-3+i,b,4,7,ink);rect(x-2+i,b+1,2,4,"#357292");rect(x-4+i,b+6,6,1,oak)}
    rect(x-5,y-12,11,12,ink);rect(x-3,y-10,7,10,wood);rect(x-3,y-10,2,10,oak);dot(x+2,y-5,gold);
    rect(x-17,y-2,35,3,ink);rect(x-16,y-3,33,2,wood);
    rect(x-13,y-58,27,4,ink);rect(x-16,y-60,33,3,bark);
    rect(x-10,y-76,21,17,ink);rect(x-8,y-74,17,13,"#407990");rect(x-7,y-74,6,13,"#7cd5cf");
    for(let i=-15;i<=15;i+=5)rect(x+i,y-65,1,6,ink);
    rect(x-15,y-65,31,1,ink);rect(x-15,y-60,31,1,gold);
    rect(x-12,y-77,25,2,ink);spire(x,y-90,13,13,false);flag(x,y-100)
  }
  function clock(x,y) {
    rect(x-14,y-52,29,52,ink);rect(x-13,y-51,25,51,"#ae6052");rect(x-12,y-51,17,51,"#f5b265");
    rect(x-10,y-51,2,51,"#ffdf87");rect(x+6,y-51,2,51,wood);
    for(let i=1;i<=3;i++)rect(x-15,y-14*i,30,3,bark);
    rect(x-17,y-47,35,3,ink);rect(x-16,y-47,33,1,gold);
    for(let i=-1;i<=1;i++)windowAt(x-2+8*i,y-23);
    disc(x,y-36,11,ink);disc(x,y-36,9,wood);disc(x,y-36,8,foil);
    for(let i=0;i<12;i++){const r=i*Math.PI/6;dot(x+Math.cos(r)*7,y-36+Math.sin(r)*7,bark)}
    line(x,y-36,x+4,y-40,bark);line(x,y-36,x-3,y-38,bark);rect(x-1,y-37,2,2,ink);
    spire(x,y-81,16,30,true);flag(x,y-90);
  }
  function awning(x,y,w,col){
    for(let i=0;i<w;i+=6){
      const k=i%12?col:"#ffe8aa";
      for(let j=0;j<8;j++)rect(x+i+4-Math.floor(j*.6),y+j,6,1,k);
      disc(x+i+2,y+8,3,k);rect(x+i,y+8,6,1,"#722d433d");
    }
    rect(x+4,y-1,w,1,bark)
  }
  function pier(x,y,w,h=11) {
    for(let a=x+2;a<x+w;a+=11){
      rect(a-1,y,5,h+4,ink);rect(a,y+4,2,h-2,wood);rect(a+1,y+h+4,3,6,"#0a4569aa");
      rect(a-1,y+h+3,7,1,"#8fd9c7");
    }
    rect(x-2,y-1,w+3,8,ink);rect(x-1,y+2,w+1,3,wood);
    for(let a=x;a<x+w-2;a+=4){
      rect(a,y-1,4,3,pick([oak,"#f6b65b","#e59945"]));rect(a,y-1,4,1,gold);
      rect(a+3,y,1,2,wood);
    }
    for(let a=x+4;a<x+w-3;a+=19){
      rect(a,y-4,4,11,ink);rect(a+1,y-4,2,10,wood);rect(a,y-4,4,2,gold);
    }
  }
  function crane(x,y){
    rect(x-4,y-38,9,38,ink);rect(x-3,y-37,6,37,wood);
    rect(x-3,y-37,2,37,oak);
    line(x-1,y-19,x+16,y-34,bark,3);line(x+1,y-19,x+16,y-34,oak);
    line(x-7,y-40,x+31,y-40,ink,5);line(x-6,y-39,x+31,y-39,oak,2);
    rect(x-2,y-48,4,11,bark);line(x,y-48,x+29,y-40,ink);
    rect(x+30,y-38,1,18,bark);rect(x+28,y-22,5,4,ink);rect(x+30,y-19,1,4,bark);rect(x+28,y-15,3,1,bark);
    rect(x-6,y-7,13,7,bark);rect(x-5,y-6,8,6,wood);
  }
  function cargo(x,y,type=0){
    if(!type){rect(x,y-7,8,7,ink);rect(x+1,y-6,6,5,oak);line(x+1,y-6,x+6,y-2,bark);line(x+1,y-2,x+6,y-6,bark);rect(x,y-7,8,1,gold)}
    else {rect(x,y-8,6,8,bark);rect(x+1,y-8,3,7,oak);rect(x,y-6,6,1,ink);rect(x,y-3,6,1,ink);rect(x,y-8,6,1,gold)}
  }
  function ropes(a,y,b,h){
    for(let i=0;i<=b-a;i++){
      let t=i/(b-a),k=y+Math.round(t*(h-y)+Math.sin(t*Math.PI)*6);
      dot(a+i,k,ink);
      if(i%7===2){const col=pick([red,foil,gold,"#41b8b4"]);rect(a+i,k+1,4,2,col);rect(a+i+1,k+3,2,2,col)}
    }
  }
  function shore(){
    // Two headlands, a shipwright's quay, and the settlement above the bazaar.
    for(let i=0;i<16;i++)pine(R(66),130+R(18),15+R(24));
    cliff(-8,132,72,29);cliff(27,143,74,22);
    for(let i=0;i<9;i++)bush(R(53),144+R(8),6+R(6));
    lightHouse(77,143);cottage(29,154,29,18,true);bush(14,156,10);bush(53,150,5,true);
    bush(96,149,6,true);bush(70,156,4);bush(84,155,4);
    cliff(-6,163,71,26);
    for(let i=0;i<8;i++)bush(R(55),166,4+R(7),i%3===1);
    pier(29,175,84,11);cargo(48,174);cargo(55,174,1);
    for(let i=0;i<24;i++)pine(329+R(218),131+R(12),R(28)+22);
    cliff(399,111,160,49);
    for(let i=0;i<12;i++)pine(475+R(79),109+R(7),20+R(26));
    cottage(421,114,26,22,false,1); clock(475,124); cottage(496,122,28,26,true,2);
    cliff(354,130,186,36);
    for(let i=0;i<9;i++)bush(360+R(182),130,6+R(5),i%3===0);
    cottage(355,135,28,16,true);cottage(383,136,27,25,false,2);cottage(412,139,34,18,true);
    cottage(451,138,26,17,false,1);cottage(480,141,28,19,true,1);
    cliff(325,149,218,35);
    for(let i=0;i<10;i++)bush(321+R(224),152+R(5),6+R(4),i%3===0);
    cottage(504,157,37,30,false,2);
    cottage(407,164,46,25,false,2);cottage(367,165,35,17,true);cottage(454,163,34,24,true,2);
    awning(407,146,48,red);awning(362,148,36,"#19788b");awning(456,147,36,red);
    for(let i=0;i<11;i++){const x=365+R(110);cargo(x,164,R(2));rect(x+2,155,4,2,pick([red,gold,"#72bd5b"]))}
    ropes(351,132,408,144);ropes(446,137,500,129);
    pier(344,165,166,15);pier(429,182,106,14);
    for(let i=0;i<12;i++)cargo(448+R(70),181,R(2));
    for(let i=0;i<7;i++)bush(499+R(49),182,7+R(5),true);
    // Dry dock
    cliff(214,159,91,22);bush(226,154,9);bush(286,155,10);
    cottage(218,164,32,19,true);
    cottage(243,165,42,28,false,2);
    poly([[238,138],[255,116],[273,138]],ink);
    poly([[241,138],[255,120],[269,138]],"#ffb25b");
    line(239,137,255,117,bark,2);line(256,117,273,138,bark,2);
    disc(255,131,5,bark);disc(255,131,3,gold);rect(254,128,2,7,wood);rect(252,130,7,2,wood);
    rect(247,147,19,18,ink);rect(249,149,14,15,"#503146");cargo(249,164,1);
    flag(255,104);crane(291,164);ropes(211,140,239,136);
    pier(201,166,129,13);pier(232,181,71,9);
    for(let i=0;i<8;i++)cargo(271+R(34),165,R(2));
    cargo(210,165,1);cargo(215,165,1);cargo(235,180);cargo(241,180,1);
    // Foreground pilings
    pier(-3,225,44,16);cargo(6,224);cargo(11,224);cargo(9,217,1);cargo(24,224,1);
    for(let i=0;i<6;i++){
      let x=487+i*10,y=239+i*4;
      pier(x,y,20,15);if(i%2)cargo(x+5,y-1,1)
    }
    for(let i=0;i<11;i++){bush(500+R(55),260+R(12),12,i%3===1);bush(R(39)-4,260+R(9),8+R(5),i%4===2)}
  }
  function boat(x,y,k=0,small=false){
    const col=["#e34a36","#267d8e","#e78b37","#c83c52","#40a885"][k%5];
    x=pos(x);y=pos(y);
    const p=(a,b,w,h,d)=>rect(x+a,y+b,w,h,d);
    if(small){
      p(-6,0,14,2,bark);p(-4,2,9,1,ink);p(0,-13,1,13,ink);
      for(let i=1;i<9;i++)p(-Math.ceil(i*.6),i-11,Math.ceil(i*.6),1,foil);
      p(1,-13,4,2,col);p(0,4,6,1,"#ffe2ac");return
    }
    for(let i=0;i<9;i++){
      const u=pos(Math.sin(i*1.6)*3);
      p(-15+u+i,2+i,31-i*2,1,i%3?"#143f6996":"#06284860");
      if(i%2)p(-4+u,i+2,7,1,"#f59c5687");
    }
    p(-3,-40,2,32,ink);p(-2,-39,1,31,oak);
    p(-1,-40,10,3,col);p(2,-37,6,1,col);
    line(x-3,y-35,x-17,y-10,ink);
    for(let j=0;j<23;j++){
      const l=pos(j*.65+Math.sin(j/7)*4);
      p(-3-l,j-34,l,1,j<3||j>=19||j>=10&&j<13?col:foil);
      if(l>1)p(-3-l,j-34,1,1,"#f6b762");
      if(j>2)p(0,j-34,Math.ceil((j-2)*.61),1,j>18?col:"#ffe2a7");
    }
    p(-18,-12,33,2,bark);p(9,-12,8,5,bark);p(11,-11,3,2,foil);p(-16,-10,8,3,oak);
    for(let i=0;i<9;i++){p(-22+i,-8+i,42-i*2,1,ink);if(i>0&&i<6)p(-20+i,-8+i,38-i*2,1,i===1?gold:i===4?wood:bark)}
    p(-1,-5,2,2,foil);p(-8,-5,2,2,foil);p(6,-5,2,2,foil);
    p(-24,0,10,1,"#d1f7db");p(12,1,13,1,"#99eaeb");p(9,3,10,1,"#a2f3ef");
  }
  function person(x,y,col,t) {
    const step=Math.floor(t*5)%2;
    rect(x-2,y-8,5,7,ink);rect(x-1,y-6,3,4,col);rect(x-2,y-10,5,4,ink);rect(x-1,y-9,3,3,"#ffb772");
    rect(x+1,y-9,1,1,ink);rect(x-2,y-11,4,2,col);rect(x-3,y-10,7,1,gold);
    rect(x-1-step,y-2,1,3,ink);rect(x+2,y-2,1,2+step,ink)
  }
  function paintBase(context) {
    c=context;c.imageSmoothingEnabled=false;R=rand(1312);sky();shore()
  }
  function frame(context,base,t,state){
    c=context;c.imageSmoothingEnabled=false;c.drawImage(base,0,0);
    const kind=state.kind||0;
    R=rand(411);
    for(let i=0;i<98;i++){
      let x=R(W),y=sea+R(H-sea);
      if(y<190&&(x<115||x>200&&x<335||x>=344)||x>480&&y>229||x<50&&y>210) continue;
      let z=Math.sin(t*2+x+y);
      if(z>-.1)rect(x+z*2,y,1+z*5,1,z>.6?foil:"#aaffdf99");
      if(z>.97)rect(x+3,y-1,1,3,"#feffc2")
    }
    for(let i=0;i<6;i++){
      const x=111+(i*49+t*(kind===2?12:5))%203,y=43+Math.sin(.03*x+i)*13+i*6,dy=pos(Math.sin(t*4+i)*1.4);
      line(pos(x)-3,pos(y)+dy,pos(x),pos(y)+1,"#43536d");line(pos(x),pos(y)+1,pos(x)+3,pos(y)+dy,"#43536d")
    }
    if(state.light){
      const height=8*Math.sin(t*.9);
      poly([[78,69],[193,62+pos(height)],[193,93+pos(height)],[78,74]],"#fff69040");
      for(let i=19;i>=7;i-=3)disc(77,72,i,"#ffb74720");
      rect(69,69,17,9,"#ffbf47");rect(71,69,11,9,"#fff5a5");
    }
    for(const a of [73,81])rect(a,67,1,11,ink);
    for(let i=0;i<8;i++){
      const v=(i*3+t*5)%24;
      disc(277+v*.54+Math.sin(v*.5)*2,119-v,2+pos(v*.14),"#ffe4b640")
    }
    person(50+Math.sin(t*.9)*15,174,red,t);
    person(261+Math.sin(t*.63)*12,179,"#4ccaaa",t);
    person(408+Math.sin(t*.7)*17,163,red,t+2);person(379+Math.sin(t*.44)*12,164,"#37b8c8",t);
    person(304+Math.sin(t*.49)*13,164,gold,t+3);
    for(let i=0;i<3;i++)if(state.stocks[i]>0){
      const a=[86,280,440][i],y=[174,180,181][i];
      for(let j=0;j<Math.min(4,Math.ceil(state.stocks[i]/2));j++)cargo(a+(j%2)*7,y-Math.floor(j/2)*7,i===0?1:0)
    }
    boat(146+Math.sin(t*.4)*22,152,0,true);boat(337+Math.cos(t*.2)*9,158,0,true);
    const moor=[[95,214],[188,235],[358,213],[276,245],[442,239]];
    const berths=[[112,195],[223,204],[362,190],[283,212],[429,209]];
    for(let i=0;i<state.queue.length;i++){
      let [x,y]=moor[i];let b=state.queue[i];
      const a=state.approach?.[i]||0, f=a*a*(3-2*a);
      x=pos(x+(berths[i][0]-x)*f+Math.sin(t*.43+i)*(5-3*f));
      y=pos(y+(berths[i][1]-y)*f+Math.sin(t*1.8+i)*(kind===2?2:1));
      if(a>.04&&a<.96){
        for(let j=0;j<6;j++)rect(x-6+Math.sin(t*6+j)*5,y+5+j*2,13-j,1,"#b4ffeb83")
      }
      boat(x,y,b.id);
      if(b.wait){rect(x-1,y-51,2,4,gold);rect(x-1,y-46,2,1,gold)}
    }
    if(kind===1){
      for(let i=0;i<14;i++)rect((690+i*131+t*4)%690-126,99+i*4,97,2,"#ffedf421");
    }
    if(kind===2){
      rect(0,0,W,H,"#073c6950");
      for(let i=0;i<55;i++){
        const x=R(W),y=(R(H)+t*95)%H;
        line(x-y*.22,y,x-y*.22-1,y+4,"#bdeeff9c")
      }
    }
  }
  function mount(canvas,get,quiet){
    const bg=document.createElement("canvas");
    canvas.width=bg.width=W;canvas.height=bg.height=H;
    paintBase(bg.getContext("2d"));
    // Animation time is local. A slow or hidden tab never advances a day,
    // moves coins, or forces the render loop to catch up on missed frames.
    let last=-500,visual=0;
    const approach=Array(5).fill(0);
    function animate(ms){
      if(!canvas.isConnected)return;
      if(ms-last>76){
        if(last>=0)visual+=Math.min(120,Math.max(0,ms-last));
        last=ms;const data=get();
        for(let i=0;i<5;i++)approach[i]=quiet?Number(i<data.expected):Math.min(1,Math.max(0,approach[i]+(i < data.expected ? .095 : -.11)));
        frame(canvas.getContext("2d"),bg,quiet?0:visual/1000,{...data,approach});
      }
      if(!quiet)requestAnimationFrame(animate);
    }
    animate(0);return ()=>{last=-500;if(quiet)animate(0)}
  }
  return {paintBase,frame,mount};
})();
if(typeof module!=="undefined"&&module.exports)module.exports=Harbor;
