export default function render({parentElement:root,data}) {
 const $=sel=>root.querySelector(sel),all=sel=>[...root.querySelectorAll(sel)];
 const el=$('.place');
 if(!el)return;
 if(el.destroy)el.destroy();
 const cv=$('canvas'), ctx=cv.getContext("2d"), points=data.points, N=points.length,
       T=data.topics, tau=Math.PI*2, sin=Math.sin,cos=Math.cos,clamp=(x,a,b)=>Math.min(b,Math.max(a,x));
 const fmt=n=>n.toLocaleString('id-ID');
 const reduced=matchMedia('(prefers-reduced-motion: reduce)').matches;
 let mode=0,group=0,topic=-1,w=0,h=0,auto=!reduced,turn=null,theta=.34,phi=.24,zoom=1,drag=null,
     hover=-1,chosen=0,prev=0,frame=0,morph=null,inside=true,visible=[],drawing=[],dirty=true;
 const rank=rating=>rating<3?1:rating===3?2:3, colors=['','#ff8868','#fad273','#7ee7e5'];
 el.style.setProperty('--tone',data.tone);
 const opt=$('select');
 opt.length=1;
 T.forEach((t,k)=>opt.add(new Option(t,k)));
 opt.value='-1';
 const yCount=[0,0,0,0,0], tCount=T.map(()=>0);
 points.forEach(p=>{yCount[p[4]-1]++;tCount[p[3]]++});
 const nStar=[0,0,0,0,0],nTopic=T.map(()=>0),perTopic=T.length;
 const topicAnchor=j=>[.705*cos(j*tau/perTopic-.5),.38*sin(j*tau/perTopic-.5),.62*sin(j*tau/perTopic-.5)];
 const stars=[],clusters=[];
 points.forEach(p=>{
   const j=p[4]-1, k=p[3], a=nStar[j]++, b=nTopic[k]++,r=.118*Math.sqrt(((a*.618)%1)),s=a*2.39996;
   stars.push([.338*(j-2)+r*cos(s),-.5+1.1*(a+.5)/Math.max(...yCount),r*sin(s)]);
   const cen=topicAnchor(k),u=(b+.5)/tCount[k],v=1-2*u,rr=.23*Math.sqrt(1-v*v),q=b*2.39996;
   clusters.push([cen[0]+rr*cos(q),cen[1]+.23*v,cen[2]+rr*sin(q)]);
 });
 const layouts=[points,stars,clusters], lerp=(a,b,t)=>a+(b-a)*t;
 let xyz=points;
 function highlight(){
   all('[data-mode]').forEach(b=>b.setAttribute('aria-pressed',+b.dataset.mode===mode));
   all('[data-range]').forEach(b=>b.setAttribute('aria-pressed',+b.dataset.range===group));
   $('#auto').setAttribute('aria-pressed',auto);
   $('#auto').textContent=auto?'Ⅱ   Jeda':'▶   Putar otomatis';
   $('#spin').textContent=turn?'Ⅱ   Hentikan':'⟳   Putar 360°';
   $('#spin').setAttribute('aria-label',turn?'Hentikan putaran':'Putar satu putaran penuh');
 }
 function read(){
   const p=points[chosen];
   $('#count').textContent=fmt(visible.length)+' dari '+fmt(N)+' titik sampel';
   $('#title').textContent=p?T[p[3]]:'Tidak ada ulasan yang cocok';
   $('#item').textContent=p?'Nomor '+fmt(p[5])+'   /   '+p[4]+' bintang':'Pilihan kosong';
   $('#item').style.color=p?colors[rank(p[4])]:'';
   $('#text').textContent=p?'“'+data.texts[chosen]+'”':'Ganti kelompok bintang atau pilih semua topik.';
   $('#back').disabled=$('#forward').disabled=visible.length<2;
   $('#text').scrollTop=0;
   dirty=true;
 }
 function filter(){
   visible=[];
   points.forEach((p,k)=>{if((!group||group===rank(p[4]))&&(topic===-1||p[3]===topic))visible.push(k)});
   if(!visible.includes(chosen))chosen=visible.length?visible[0]:-1;
   hover=-1;$('.tip').hidden=true;read();highlight();
 }
 function toggle(next){
   if(next===mode)return;
   mode=next;
   morph=reduced?null:{original:xyz,t0:performance.now()};
   if(!morph)xyz=layouts[mode];
   $('#ket').textContent=data.notes[mode];
   dirty=true;highlight();
 }
 $('#ket').textContent=data.notes[0];
 function setSize(){
   const dpr=Math.min(devicePixelRatio||1,2);
   w=cv.clientWidth;h=cv.clientHeight;
   cv.width=Math.round(w*dpr);cv.height=Math.round(h*dpr);
   ctx.setTransform(dpr,0,0,dpr,0,0);dirty=true;
 }
 const resize=new ResizeObserver(setSize);resize.observe(cv);
 const obs=new IntersectionObserver(ev=>{inside=ev[0].isIntersecting;dirty=true});obs.observe(cv);
 setSize();
 function paint(){
   if(!w||!h)return;
   ctx.clearRect(0,0,w,h);
   const scale=.466*Math.min(w,h)*zoom,C=cos(theta),D=sin(theta),A=cos(phi),B=sin(phi);
   function proj([a,b,c]){
      const x=a*C+c*D,z=c*C-a*D,depth=z*A+b*B,q=3.3/(3.3-depth);
      return [w*.5+x*scale*q,h*.486-(b*A-z*B)*scale*q,depth,q];
   }
   const base=mode===1?-.51:-.73;
   function line(a,b,alpha){
     ctx.strokeStyle='rgba(183,230,233,'+alpha+')';ctx.lineWidth=1;ctx.beginPath();
     const s=proj(a),e=proj(b);ctx.moveTo(s[0],s[1]);ctx.lineTo(e[0],e[1]);ctx.stroke()
   }
   for(let j=-4;j<=4;j++){
      const k=j*.205;
      line([k,base,-.82],[k,base,.82],j===0?.22:.105);
      line([-.82,base,k],[.82,base,k],j===0?.22:.105)
   }
   if(mode===0){
      for(let a of [-.82,.82])for(let c of [-.82,.82])line([a,base,c],[a,.7,c],.09)
   }
   drawing=visible.map(idx=>[...proj(xyz[idx]),idx]).sort((p,q)=>p[2]-q[2]);
   const R=clamp(.008*Math.min(w,h),2.15,4.4)*Math.sqrt(zoom);
   let active=null;
   for(const v of drawing){
      const [x,y,z,q,idx]=v,p=points[idx],cat=rank(p[4]),is=idx===chosen||idx===hover;
      if(x<0||x>w||y<0||y>h)continue;
      const r=(is?1.63:1)*q*R;
      ctx.globalAlpha=is?1:clamp(.76+z*.49,.28,1);
      ctx.fillStyle=colors[cat];ctx.beginPath();
      if(cat===1){ctx.moveTo(x,y-r*1.28);ctx.lineTo(x+r*1.2,y);ctx.lineTo(x,y+r*1.28);ctx.lineTo(x-r*1.2,y);ctx.closePath()}
      else if(cat===2){ctx.moveTo(x,y-r*1.35);ctx.lineTo(x+r*1.25,y+r);ctx.lineTo(x-r*1.25,y+r);ctx.closePath()}
      else ctx.arc(x,y,r,0,tau);
      ctx.fill();ctx.strokeStyle='#051d2938';ctx.lineWidth=.7;ctx.stroke();
      ctx.beginPath();ctx.fillStyle='#FFFFFF85';ctx.arc(x-r*.22,y-r*.28,.28*r,0,tau);ctx.fill();
      if(is&&(idx===hover||!active))active=v;
   }
   ctx.globalAlpha=1;
   if(!morph && mode!==0){
     const names=mode===1?yCount.map((v,k)=>({s:String(k+1)+' ★',p:[(k-2)*.338,-.59,0]})):
                  T.map((v,k)=>({s:'T'+(k+1),p:topicAnchor(k)}));
     ctx.font='600 12px Segoe UI, sans-serif';ctx.textAlign='center';
     for(const [j,item] of names.entries()){
       if(mode===2&&topic>=0&&j!==topic)continue;
       const [x,y]=proj(item.p);
       ctx.fillStyle='#0a1c29e6';ctx.fillRect(x-15,y-12,30,21);
       ctx.fillStyle='white';ctx.fillText(item.s,x,y+3)
     }
   }
   if(active){
     const [x,y]=active;
     ctx.lineWidth=2;ctx.strokeStyle='white';ctx.beginPath();ctx.arc(x,y,11,0,tau);ctx.stroke();
     ctx.lineWidth=1;ctx.strokeStyle='#ffffff5c';ctx.beginPath();ctx.arc(x,y,16,0,tau);ctx.stroke()
   }
   const deg=Math.round((theta/tau%1+1)%1*360);
   $('.angle').textContent=deg+'°';
   $('output').textContent=deg+'°';$('input').value=deg;
 }
 function loop(now){
   const dt=prev?Math.min(now-prev,66):0;prev=now;
   if(inside){
      if(turn){
        const t=Math.min(1,(now-turn.t0)/6500);
        theta=turn.start+tau*t*t*(3-2*t);dirty=true;
        if(t===1){turn=null;highlight()}
      }else if(auto&&!drag&&hover<0){theta+=dt*tau/22000;dirty=true}
      if(morph){
        const t=clamp((now-morph.t0)/970,0,1),a=t*t*t*(10-15*t+6*t*t);
        xyz=t===1?layouts[mode]:morph.original.map((p,k)=>[0,1,2].map(j=>lerp(p[j],layouts[mode][k][j],a)));
        if(t===1)morph=null;
        dirty=true;
      }
      if(dirty){paint();dirty=false}
   }
   frame=requestAnimationFrame(loop)
 }
 function stop(){auto=false;turn=null;hover=-1;$('.tip').hidden=true;dirty=true;highlight()}
 function shift(k){if(!visible.length)return;stop();chosen=visible[(visible.indexOf(chosen)+visible.length+k)%visible.length];read()}
 function zoomBy(x){zoom=clamp(zoom*x,.65,2.55);dirty=true}
 all('[data-mode]').forEach(b=>b.onclick=()=>toggle(+b.dataset.mode));
 all('[data-range]').forEach(b=>b.onclick=()=>{group=+b.dataset.range;filter()});
 opt.onchange=()=>{topic=+opt.value;filter()};
 $('#auto').onclick=()=>{turn=null;auto=!auto;highlight()};
 $('#spin').onclick=()=>{if(turn){stop();return}stop();turn={start:theta,t0:performance.now()};highlight()};
 $('#home').onclick=()=>{stop();zoom=1;theta=0;phi=.24};
 $('#plus').onclick=()=>zoomBy(1.17);$('#minus').onclick=()=>zoomBy(1/1.17);
 $('#back').onclick=()=>shift(-1);$('#forward').onclick=()=>shift(1);
 $('input').oninput=e=>{stop();theta=+e.target.value*tau/360};
 cv.onkeydown=e=>{
   if(!['ArrowRight','ArrowLeft','ArrowUp','ArrowDown','+','-','Home'].includes(e.key))return;
   e.preventDefault();stop();
   if(e.key==='ArrowRight')theta+=tau/36;if(e.key==='ArrowLeft')theta-=tau/36;
   if(e.key==='ArrowUp')phi=clamp(phi+.1,-1.3,1.3);if(e.key==='ArrowDown')phi=clamp(phi-.1,-1.3,1.3);
   if(e.key==='+')zoomBy(1.17);if(e.key==='-')zoomBy(1/1.17);if(e.key==='Home')$('#home').click()
 };
 function hit(e){
    const b=cv.getBoundingClientRect(),x=e.clientX-b.left,y=e.clientY-b.top;
    let best=130,idx=-1;
    for(const a of drawing){const d=(a[0]-x)**2+(a[1]-y)**2;if(d<best){idx=a[4];best=d}}
    return {idx,x,y};
 }
 cv.onpointerdown=e=>{stop();cv.setPointerCapture(e.pointerId);drag={x:e.clientX,y:e.clientY,a:theta,p:phi}};
 cv.onpointermove=e=>{
   if(drag){theta=drag.a+(e.clientX-drag.x)*.009;phi=clamp(drag.p+(e.clientY-drag.y)*.007,-1.22,1.22);dirty=true;return}
   if(turn||e.pointerType==='touch')return;
   const {idx,x,y}=hit(e),tip=$('.tip');hover=idx;dirty=true;tip.hidden=idx<0;
   if(idx>=0){
      const p=points[idx];tip.textContent=p[4]+' ★  ·  '+T[p[3]];
      tip.style.left=clamp(x+12,4,w-225)+'px';tip.style.top=clamp(y-45,4,h-60)+'px'
   }
 };
 cv.onpointerup=e=>{
   if(drag&&Math.hypot(e.clientX-drag.x,e.clientY-drag.y)<6){const {idx}=hit(e);if(idx>=0){chosen=idx;read()}}
   drag=null;
 };
 cv.onpointerleave=()=>{hover=-1;$('.tip').hidden=true;dirty=true};
 cv.onpointercancel=cv.onlostpointercapture=()=>{drag=null};
 for(const [j,o] of [...opt.options].entries())if(j)o.textContent='T'+j+' · '+T[j-1];
 filter();frame=requestAnimationFrame(loop);
 const destroy=()=>{cancelAnimationFrame(frame);resize.disconnect();obs.disconnect()};
 el.destroy=destroy;
 return destroy;
}
