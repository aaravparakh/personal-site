/* soft settle: once scrolling stops near a section, glide the rest of the way. Any new input cancels it. */
(()=>{
  if(matchMedia('(prefers-reduced-motion: reduce)').matches)return;
  const secs=[...document.querySelectorAll('section')];
  let timer=0,raf=0,last=scrollY,dir=0,held=false;
  const stop=()=>{cancelAnimationFrame(raf);raf=0;clearTimeout(timer)};
  const later=()=>{clearTimeout(timer);timer=setTimeout(settle,140)};
  function glide(to){
    going=aimed(to);const from=scrollY,d=to-from,ms=380+Math.min(320,Math.abs(d))+Math.min(500,Math.abs(d)/6);let t0;
    const step=now=>{t0??=now;const k=Math.min(1,(now-t0)/ms);
      scrollTo({top:from+d*(1-Math.pow(1-k,3)),behavior:'instant'});
      last=scrollY;raf=k<1?requestAnimationFrame(step):0};
    raf=requestAnimationFrame(step);
  }
  function settle(){
    if(held||raf)return;
    const y=scrollY,h=innerHeight,max=document.documentElement.scrollHeight-h;
    let best=null,bd=1e9;
    for(const s of secs){
      const top=Math.min(s.offsetTop,max),d=top-y,ahead=Math.sign(d)===dir;
      if(d<0&&s.offsetHeight>h+4)continue;
      /* reach further in the direction you were already going */
      if(Math.abs(d)<h*(ahead?.5:.22)&&Math.abs(d)<bd){bd=Math.abs(d);best=top}
    }
    if(best!==null&&bd>1){menu=false;glide(best)}
  }
  addEventListener('scroll',()=>{
    if(raf)return;
    if(scrollY!==last)dir=Math.sign(scrollY-last);
    last=scrollY;later();
  },{passive:true});
  for(const e of ['wheel','keydown'])addEventListener(e,ev=>{if(menu&&raf&&e==='wheel'&&Math.abs(ev.deltaY)<12)return;stop();if(ev.deltaY)dir=Math.sign(ev.deltaY);later()},{passive:true});
  addEventListener('pointerdown',()=>{held=true;stop()},{passive:true});
  addEventListener('touchstart',()=>{held=true;stop()},{passive:true});
  for(const e of ['pointerup','pointercancel','touchend','touchcancel'])addEventListener(e,()=>{held=false;later()},{passive:true});
  /* keep the reader's place when the window changes size or a phone rotates */
  var going=-1,menu=false;
  function aimed(to){const max=document.documentElement.scrollHeight-innerHeight;return secs.findIndex(s=>Math.abs(Math.min(s.offsetTop,max)-to)<3)}
  let tops=secs.map(s=>s.offsetTop);
  addEventListener('resize',()=>{
    const now=secs.map(s=>s.offsetTop);
    if(now.every((v,j)=>v===tops[j]))return;
    /* mid-glide: finish at the section it was heading for */
    const to=raf?going:-1;
    if(to>=0){stop();tops=now;scrollTo({top:now[to],behavior:'instant'});last=scrollY;return}
    let i=0;while(i<tops.length-1&&scrollY>=tops[i+1]-2)i++;
    const f=i<tops.length-1?Math.max(0,scrollY-tops[i])/(tops[i+1]-tops[i]):0;
    stop();tops=now;
    scrollTo({top:now[i]+(i<now.length-1?f*(now[i+1]-now[i]):0),behavior:'instant'});last=scrollY;
  });
  document.addEventListener('click',e=>{
    const a=e.target.closest('a[href^="#"]');
    if(!a||e.metaKey||e.ctrlKey||e.shiftKey||e.button)return;
    e.preventDefault();stop();history.pushState(null,'',a.hash);menu=true;
    glide(Math.min(document.querySelector(a.hash).offsetTop,document.documentElement.scrollHeight-innerHeight));
  });
})();
