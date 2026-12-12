const $ = id => document.getElementById(id);
const set = (id, value) => { $(id).textContent = value; };
const A = (() => {
  const bytes = Uint8Array.from(atob(encoded), c => c.charCodeAt(0));
  const data = new DataView(bytes.buffer);
  return Float64Array.from({length: bytes.length / 8}, (_, i) => data.getFloat64(8*i, true));
})();
const colors = ["#006bce", "#bb4c0c", "#007768", "#7845ac"];
const accents = ["#61d7ff", "#ffbd77", "#68ebc4", "#d8b4ff"];
const fills = ["#ebf6ff", "#fff5ed", "#e7f8f6", "#f5eefe"];
const dash = ["", "9 5", "10 4 2 4", "3 4"];
const fmt = (v, digits=3) => (Math.abs(v)<.5*10**-digits ? 0 : v).toFixed(digits).replace("-","−");
const numeric = (v, digits=4) => {
  if (v !== 0 && Math.abs(v) < .5*10**-digits)
    return v.toExponential(1).replaceAll("-", "−");
  return fmt(v,digits);
};
const inputNumber = v => v<1 && v>.99995 ? "1−"+(1-v).toExponential(1).replace("-","−") : numeric(v);
const clamp = (x,a=0,b=1) => Math.min(b,Math.max(a,x));
const maxIndex = (meta.shape ? meta.shape[3] : A.length) - 1;
const duration = meta.horizon || 16;
const instant = i => i*duration/maxIndex;
let start, law, index=0, running=false, origin, raf, update, buttons;
const get = (l,d,i) => {
  const [starts,laws,dim,count] = meta.shape;
  return A[(((starts===1?0:start)*laws+l)*dim+d)*count+i];
};
const layerOrder = n => Array.from({length:n},(_,j)=>j).filter(j=>j!==law).concat(law);
const param = (id, text) => {set(id,text); $(id).hidden=false;};
function options(id, items, initial=0) {
  const box=$(id);
  box.replaceChildren();
  items.forEach((item,i)=>box.add(Array.isArray(item) ? new Option(item[1],item[0]) : new Option(item,String(i))));
  box.selectedIndex=initial;
  box.hidden=false;
}
function status(left,right,ok=true) {
  set("currentV",left);set("level",right);
  $("level").style.color=ok?"#84f4d1":"#ffbd77";
}
function measurements(a,b,c) {
  set("angle",a);set("omega",b);set("control",c);
}
function note(text, name, action) {
  set("note",text);
  $("peak").hidden=!action;
  $("peak").onclick=action || null;
  set("peak",name||"");
}
function diagram(title,unit,labels) {
  set("law",title);set("unit",unit);
  labels.forEach((label,j)=>set("label"+j,label));
}
function activate(j) {
  law=j;
  $("panel").style.setProperty("--accent",accents[law]);
  buttons.forEach((b,i)=>b.setAttribute("aria-pressed",String(j===i)));
}
function linePath(n,x,y,step=1) {
  let d="";
  for(let i=0;i<=n;i+=step)d+=(i?"L":"M")+x(i).toFixed(2)+" "+y(i).toFixed(2);
  if(n%step)d+="L"+x(n).toFixed(2)+" "+y(n).toFixed(2);
  return d;
}
function axisLabel(t) {return typeof t==="number" ? String(t).replace("-","−") : t[1];}
function frame(id, title, xlim, ylim, xticks, yticks, symbol="t") {
  const svg=$(id), left=58, right=584, top=11, bottom=124;
  const X=x=>left+(right-left)*(x-xlim[0])/(xlim[1]-xlim[0]);
  const Y=y=>bottom-(bottom-top)*(y-ylim[0])/(ylim[1]-ylim[0]);
  set(id==="lyap"?"title1":"title2",title);
  svg.setAttribute("aria-label",title+" as a function of "+symbol);
  let s='<g font-size="15" fill="#455f75">';
  for(const tick of yticks){
    const y=Y(Array.isArray(tick)?tick[0]:tick);
    s+=`<path d="M${left} ${y}H${right}" stroke="#d7e2e7"/><text x="46" y="${y+5}" text-anchor="end">${axisLabel(tick)}</text>`;
  }
  for(const tick of xticks){
    const x=X(Array.isArray(tick)?tick[0]:tick);
    s+=`<path d="M${x} ${top}V${bottom}" stroke="#d7e2e7"/><text x="${x}" y="147" text-anchor="middle">${axisLabel(tick)}</text>`;
  }
  s+=`<text x="607" y="143" text-anchor="end" font-style="italic">${symbol}</text></g>`;
  svg.innerHTML=s;
  function seek(fn) {
    svg.onclick=e=>{
      const p=new DOMPoint(e.clientX,e.clientY).matrixTransform(svg.getScreenCTM().inverse());
      fn(xlim[0]+clamp((p.x-left)/(right-left))*(xlim[1]-xlim[0]));
    };
  }
  return {svg,X,Y,seek,add:html=>svg.insertAdjacentHTML("beforeend",html)};
}
function chart(id, title, ylim, yticks, value, n, options={}) {
  const last=options.last ?? maxIndex, end=instant(last);
  const ticks=options.xticks || Array.from({length:5},(_,i)=>+(end*i/4).toFixed(3));
  const f=frame(id,title,[0,end],ylim,ticks,yticks);
  const X=i=>f.X(instant(i)), Y=(l,i)=>f.Y(value(l,i));
  let s="";
  for(const level of options.lines||[]){
    const y=f.Y(level);
    s+='<path d="M58 '+y+'H584" stroke="#97532b" stroke-width="1.5" stroke-dasharray="3 4"/>';
  }
  const order=layerOrder(n);
  for(const l of order) {
    const d=linePath(last,X,i=>Y(l,i),Math.max(1,Math.floor(last/1750)));
    s+='<path d="'+d+'" fill="none" stroke="'+colors[l]+'" stroke-width="'+(law===l?3:2.1)+'" stroke-dasharray="'+dash[l]+'" opacity="'+(law===l?1:.78)+'"/>';
  }
  s+='<g id="'+id+'cursor"><path d="M0 10V125" stroke="#496477" stroke-dasharray="3 2"/>';
  for(const l of order)s+='<circle id="'+id+l+'" r="'+(law===l?5.7:4.5)+'" fill="'+colors[l]+'" stroke="white" stroke-width="1.5"/>';
  f.add(s+"</g>");
  f.seek(t=>jump(Math.round(t/duration*maxIndex)));
  return i=>{
    const j=Math.min(i,last);
    $(id+"cursor").setAttribute("transform","translate("+X(j)+" 0)");
    for(let l=0;l<n;l++)$(id+l).setAttribute("cy",Y(l,j));
  };
}
function draw() {
  $("seek").value=index;
  const label=scene.readTime?scene.readTime(index):"t = "+fmt(instant(index),3);
  set("time",label);
  $("seek").setAttribute("aria-valuetext",label);
  update(index);
}
function rebuild() {
  activate(law);
  update=scene.create();
  draw();
}
function change(i) {
  index=clamp(i,0,maxIndex);
  if(scene.autoView && scene.autoView(index))rebuild();
  else draw();
}
function pause() {
  running=false;cancelAnimationFrame(raf);set("play","Play");
}
function jump(i){pause();change(i);}
function sync(){origin=performance.now()-instant(index)*1000/Number($("speed").value);}
function tick(now) {
  if(!running)return;
  const j=clamp(Math.round((now-origin)*Number($("speed").value)*maxIndex/(duration*1000)),0,maxIndex);
  if(index!==j)change(j);
  if(j===maxIndex)pause();
  else raf=requestAnimationFrame(tick);
}
function reset() {
  pause();index=0;
  if(scene.reset)scene.reset();
  rebuild();
}
function initialize(s) {
  start=s.start||0;law=s.law||0;
  options("start",s.starts,start);
  set("startLabel",s.startLabel);
  $("start").setAttribute("aria-label",s.startLabel);
  set("eyebrow",s.eyebrow);set("source",s.source);
  $("instrument").setAttribute("aria-label",s.alt);
  $("tabs").setAttribute("aria-label",s.tabsLabel||"Select a feedback law");
  $("tabs").classList.toggle("four",s.tabs.length===4);
  buttons=s.tabs.map((label,j)=>{
    const b=document.createElement("button");
    b.style.setProperty("--ink",colors[j]);b.style.setProperty("--fill",fills[j]);
    b.innerHTML='<svg viewBox="0 0 25 10" aria-hidden="true"><path d="M0 5H25" stroke-dasharray="'+dash[j]+'"/></svg>'+label;
    b.onclick=()=>{law=j;if(s.onTab)s.onTab(j);rebuild();};
    $("tabs").appendChild(b);
    return b;
  });
  set("help",s.help||"Select a curve to follow it. Click a graph or drag the time slider to inspect a sample.");
  $("details").innerHTML=s.details.map(p=>"<p>"+p+"</p>").join("");
  if(meta.horizon){
    const p=document.createElement("p");
    p.textContent="DOP853 integration with relative tolerance 10⁻¹¹, absolute tolerance 10⁻¹³ and maximum step 0.02. The controls step through "+(maxIndex+1).toLocaleString("en-US")+" samples at intervals of "+Number(instant(1).toPrecision(5))+" in model time.";
    $("details").appendChild(p);
  }
  $("seek").max=maxIndex;
  $("seek").oninput=()=>jump(+$("seek").value);
  $("start").onchange=()=>{
    start=+$("start").value;
    if(s.keepPosition)rebuild();else reset();
  };
  for(const id of ["scale","range","view"])$(id).onchange=()=>{
    if(s.onMode)s.onMode(id);rebuild();
  };
  $("play").onclick=()=>{
    if(running)return pause();
    if(index===maxIndex)reset();
    running=true;set("play","Pause");sync();raf=requestAnimationFrame(tick);
  };
  $("reset").onclick=reset;
  $("speed").onchange=sync;
  if(s.setup)s.setup();
  rebuild();
}
