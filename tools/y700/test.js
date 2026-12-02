// SPDX-License-Identifier: GPL-2.0-or-later
const proof=document.createElement('pre');document.body.append(proof);
function check(condition,label){if(!condition)throw Error(label);}
try{
 const testStyle=document.createElement('style');testStyle.textContent='.cap{transition:none!important}';document.head.append(testStyle);
 const clearances={};
 const initial=location.hash==='#mode=physical'?'physical':'proportional';
 check(mode===initial && document.getElementById(initial).getAttribute('aria-pressed')==='true','initial mode '+initial);
 const panelAtOpen=frame.getBoundingClientRect();
 for(const [selector,ref] of [['.upper',[80,108,1445,867]],['.lens',[62,90,1481,903]],['.lower',[392,1256,816,612]],['.touch',[392,1256,816,612]]]){
  const rect=frame.querySelector(selector).getBoundingClientRect();
  const actual=[(rect.left-panelAtOpen.left)*1600/panelAtOpen.width,(rect.top-panelAtOpen.top)*2560/panelAtOpen.height,rect.width*1600/panelAtOpen.width,rect.height*2560/panelAtOpen.height];
  actual.forEach((value,idx)=>check(Math.abs(value-ref[idx])<.25,selector+' aperture '+idx));
 }
 const lens=frame.querySelector('.lens').getBoundingClientRect(),upper=frame.querySelector('.upper').getBoundingClientRect();
 const seam=frame.querySelector('.seam').getBoundingClientRect();
 check(Math.abs((upper.top-lens.top)-(lens.bottom-upper.bottom))<.08,'equal glass top and bottom borders');
 for(const m of ['proportional','physical','proportional','physical']){
  document.getElementById(m).click();check(Object.keys(views).length===14 && !views.power,'14 game controls');
  const panel=frame.getBoundingClientRect(); const boxes=[];
  const deck=frame.querySelector('.touch-deck').getBoundingClientRect(),home=views.home.cap.getBoundingClientRect(),lower=touch.getBoundingClientRect();
  const lowerSeam=frame.querySelector('.lower-seam').getBoundingClientRect();
  check(Math.abs((lowerSeam.top-deck.bottom)-(seam.top-upper.bottom))<.12,'matching divider gaps');
  check(lowerSeam.top>home.bottom && lowerSeam.bottom<quickPause.getBoundingClientRect().top,'clear divider');
  check(Math.abs(deck.width*1600/panel.width-(m==='physical'?860:944))<.2,'mode-specific touch deck');
  if(m==='physical'){
   for(const margin of [lower.left-deck.left,deck.right-lower.right]){
    check(Math.abs(margin*1600/panel.width-22)<.25,'equal 22 px side ramps');
   }
  }
  check(deck.top<lower.top && deck.left<lower.left && deck.right>lower.right && deck.bottom>home.bottom,'touch deck surrounds screen and HOME');
  for(const id of ['l','zl','zr','r']){
   const {node,cap}=views[id];
   const rect=cap.getBoundingClientRect();
   check(Math.abs(rect.top-seam.bottom)<.06 && seam.top>lens.bottom,id+' meets the seam');
   check(Math.abs(rect.width*1600/panel.width-256)<.2 && Math.abs(rect.height*2560/panel.height-76)<.2,id+' equal visible size');
   check(node.querySelector('.seat') && cap.classList.contains('shoulder-cap'),'molded shoulder '+id);
  }
  const shoulders=['l','zl','zr','r'].map(id=>views[id].cap.getBoundingClientRect());
  const [l,zl,zr,r]=shoulders;
  check(Math.abs(l.left-panel.left)<.04 && Math.abs(r.right-panel.right)<.04,'edge-to-edge shoulder caps');
  check(Math.abs(l.right-zl.left)<.04 && Math.abs(zr.right-r.left)<.04,'paired caps meet');
  const keyAt=(x,y)=>document.elementFromPoint(x,y)?.closest('.control');
  const midY=l.top+l.height/2;
  for(const [x,id] of [[panel.left+.6,'l'],[l.right-1,'l'],[zl.left+1,'zl'],[zr.right-1,'zr'],[r.left+1,'r'],[panel.right-.6,'r']]){
   const target=keyAt(x,midY);
   check(target===views[id].node,'edge or joint hit '+id);
   pointer(target,'pointerdown',7,(x-target.getBoundingClientRect().left)/l.width);
   check(target.dataset.pressed==='true',id+' edge press');
   pointer(target,'pointerup',7);
  }
  for(const [outer,inner] of [['l','zl'],['r','zr']]){
   pointer(views[outer].node,'pointerdown',1);
   pointer(views[inner].node,'pointerdown',2);
   check(views[outer].node.dataset.pressed==='true' && views[inner].node.dataset.pressed==='true','paired presses');
   pointer(views[outer].node,'pointerup',1);
   check(views[inner].node.dataset.pressed==='true','independent shoulder release');
   pointer(views[inner].node,'pointerup',2);
  }
  function pointer(n,type,id,x=.5,y=.5){const r=n.getBoundingClientRect();n.setPointerCapture=()=>{};n.dispatchEvent(new PointerEvent(type,{button:0,pointerId:id,clientX:r.left+r.width*x,clientY:r.top+r.height*y}));}
  function checkClearance(id,rect){
   const horizontal=Math.max(0,rect.left-deck.right,deck.left-rect.right)*1600/panel.width;
   const vertical=Math.max(0,rect.top-deck.bottom,deck.top-rect.bottom)*2560/panel.height;
   const gap=Math.hypot(horizontal,vertical);
   check(gap >= (m==='physical'?12:4),m+' '+id+' slope gap '+gap.toFixed(2));
   clearances[m]=Math.min(clearances[m]??Infinity,gap);
  }
  for(const [id,g] of Object.entries(groups[m])){
   const {node,cap}=views[id], br=node.getBoundingClientRect(),cr=cap.getBoundingClientRect();
   check(Math.abs(cr.width/panel.width*1600-g.w)<.2,id+' visible width');
   check(Math.abs(cr.height/panel.height*2560-g.h)<.2,id+' visible height');
   check(Math.abs((br.left+br.width/2-panel.left)/panel.width*1600-g.x)<.25,id+' centre x');
   check(Math.abs((br.top+br.height/2-panel.top)/panel.height*2560-g.y)<.25,id+' centre y');
   if(id==='home'){
    const inset=60*panel.width/1600;
    check(br.left>deck.left+inset && br.right<deck.right-inset && br.top>deck.top+inset && br.bottom<deck.bottom-inset,'HOME hitbox on the flat');
   }else{
    checkClearance(id,br);
    for(const part of node.children)checkClearance(id,part.getBoundingClientRect());
   }
   pointer(node,'pointerdown',5,.91,.16); check(node.dataset.pressed==='true',id+' presses');
   if(id!=='home'){
    for(const [x,y] of [[0,0],[.5,0],[1,0],[1,.5],[1,1],[.5,1],[0,1],[0,.5]]){
     pointer(node,'pointermove',5,x,y);
     checkClearance(id,cap.getBoundingClientRect());
    }
   }
   check(cap.style.getPropertyValue('--move')!=='none',id+' feedback');pointer(node,'pointerup',5);
   check(node.dataset.pressed==='false',id+' reset');boxes.push(br);
  }
  pointer(views.a.node,'pointerdown',1);pointer(views.stick.node,'pointerdown',2,.9,.1);pointer(touch,'pointerdown',3);
  check(views.a.node.dataset.pressed==='true'&&views.stick.node.dataset.pressed==='true'&&!touch.firstElementChild.hidden,'multi');
  pointer(views.a.node,'pointerup',1);check(views.stick.node.dataset.pressed==='true'&&!touch.firstElementChild.hidden,'independent');
  window.dispatchEvent(new Event('blur'));check(status.value==='等待输入','reset');
  check(document.documentElement.scrollWidth<=innerWidth,'page width');
 }
 proof.textContent='PASS all 14 game controls, eight press directions, multitouch and flat HOME. Minimum slope clearances (native px) '+JSON.stringify(clearances);
}catch(err){proof.textContent='FAIL '+err.message;}
