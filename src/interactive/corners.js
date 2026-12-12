// t parametrizes the upper parabola. z moves independently along the vertical slice.
const tValue=i=>(start===0?1:-1)*A[i];
const lowerSlope=t=>4*t*Math.exp(-t*t);
function scaled(t,z) {
  const cube=Math.abs(t)**3;
  const h=cube*Math.max(0,-2*z-z*z);
  return Math.exp(-t*t)*Math.expm1((1+1/(1-h))*Math.log1p(-h))/cube;
}
function cornerPortrait(){
  const svg=$("instrument"), X=x=>226+344*x, Y=y=>192-344*y;
  const text=(x,y,t,c="#bfd9e6",anchor="middle")=>'<text x="'+x+'" y="'+y+'" text-anchor="'+anchor+'" fill="'+c+'" font-size="14">'+t+'</text>';
  const line=d=>'<path d="'+d+'" stroke="#b6d4e8" opacity=".2"/>';
  let html=text(40,26,"a = x⁴ − y²","#e7f5fc","start")+text(410,26,"y = ±x²","#61d7ff","end");
  for(const x of [-.5,-.25,0,.25,.5]){
    html+=line("M"+X(x)+" 48V297")+text(X(x),318,axisLabel(x));
  }
  for(const y of [-.30,-.15,0,.15,.30,.40]){
    html+=line("M40 "+Y(y)+"H412")+text(34,Y(y)+4,axisLabel(y),"#bfd9e6","end");
  }
  const x=i=>.54*(i/160-1);
  const upper=linePath(320,i=>X(x(i)),i=>Y(x(i)**2));
  const lower=linePath(320,i=>X(-x(i)),i=>Y(-(x(i)**2)));
  const other=start===0?-1:1;
  html+='<path d="'+upper+lower.replace("M","L")+'Z" fill="#61d7ff" opacity=".13"/>'+
    '<path d="'+upper+lower+'" stroke="#61d7ff" stroke-width="2.6" fill="none"/>'+
    text(X(.32*other),Y(.28),"a < 0")+text(X(.405*other),Y(-.02),"a > 0","#ebfbff")+
    text(421,316,"x")+text(29,43,"y")+
    '<circle cx="'+X(0)+'" cy="'+Y(0)+'" r="4.4" fill="white"/>'+
    '<path id="sliceLine" stroke="#ffda86" stroke-dasharray="4 4" opacity=".9"/>'+
    '<path id="probeLine" stroke="var(--accent)" stroke-width="3"/>'+
    '<g id="cornerPoint"><circle r="14" fill="#ffda86" opacity=".22"/><circle r="6.6" fill="#ffda86" stroke="#081d30" stroke-width="1.8"/></g>'+
    '<circle id="probePoint" r="4.3" fill="var(--accent)" stroke="#081d30" stroke-width="1.4"/>';
  svg.innerHTML=html;
  return (t,z)=>{
    const px=X(t), py=Y(t*t), qy=Y(t*t*(1+z));
    $("sliceLine").setAttribute("d","M"+px+" 43V298 M226 "+py+"H"+px);
    $("probeLine").setAttribute("d","M"+px+" "+py+"V"+qy);
    $("cornerPoint").setAttribute("transform","translate("+px+" "+py+")");
    $("probePoint").setAttribute("cx",px);$("probePoint").setAttribute("cy",qy);
    $("probePoint").setAttribute("opacity",Math.abs(qy-py)>8?1:0);
  };
}
function selectProbe(value) {
  $("probe").value=Math.round(value*100);
  const side=+$("probe").value>0?1:0;
  activate(side);
  if(+$("probe").value===0)buttons.forEach(b=>b.setAttribute("aria-pressed","false"));
  draw();
}
function sliceChart(){
  const f=frame("lyap","Scaled change in u",[-.8,.8],[-2.1,.25],[-.8,-.4,0,.4,.8],[-2,-1.5,-1,-.5,0],"z");
  f.add('<path id="belowCurve" fill="none" stroke="'+colors[0]+'" stroke-width="3"/>'+
    '<path d="M'+f.X(0)+' '+f.Y(0)+'H'+f.X(.8)+'" fill="none" stroke="'+colors[1]+'" stroke-dasharray="9 5" stroke-width="3"/>'+
    '<path id="tangent" stroke="#2a4e68" stroke-dasharray="3 4" stroke-width="1.6"/>'+
    '<circle cx="'+f.X(0)+'" cy="'+f.Y(0)+'" r="4.5" fill="#172e40"/>'+
    '<path id="zLine" stroke="#496477" stroke-dasharray="3 3"/><circle r="5.4" id="zMarker" stroke="white" stroke-width="1.5"/>');
  f.seek(z=>selectProbe(clamp(z,-.8,.8)));
  let lastT;
  return (t,z)=>{
    if(lastT!==t){
      const arg=j=>-.8+j/200;
      $("belowCurve").setAttribute("d",linePath(160,j=>f.X(arg(j)),j=>f.Y(scaled(t,arg(j)))));
      $("tangent").setAttribute("d",$("scale").selectedIndex===0?
        "M"+f.X(-.39)+" "+f.Y(-.39*4*Math.exp(-t*t))+"L"+f.X(0)+" "+f.Y(0):"");
      lastT=t;
    }
    const v=scaled(t,z);
    $("zLine").setAttribute("d","M"+f.X(z)+" 11V124");
    $("zMarker").setAttribute("transform","translate("+f.X(z)+" "+f.Y(v)+")");
    $("zMarker").setAttribute("fill",z===0?"#142f44":colors[law]);
    set("probeLabel","z = "+fmt(z,2));
    set("formula","[u(t, t² + t²z) − u(t, t²)] / t³ = "+fmt(v,5));
  };
}
function slopeChart(){
  const f=frame("input","One-sided slopes in y",[-.5,.5],[-1.72,1.72],[-.5,-.25,0,.25,.5],[-1.5,-.75,0,.75,1.5],"t");
  const t=i=>(i-200)/400;
  f.add('<path d="'+linePath(400,i=>f.X(t(i)),i=>f.Y(lowerSlope(t(i))))+'" fill="none" stroke="'+colors[0]+'" stroke-width="3"/>'+
    '<path d="M58 '+f.Y(0)+'H584" stroke="'+colors[1]+'" stroke-width="2.8" stroke-dasharray="9 5"/>'+
    '<g id="slopeCursor"><path d="M0 11V124" stroke="#496477" stroke-dasharray="3 2"/>'+
    '<circle id="leftSlope" r="5" fill="'+colors[0]+'" stroke="white"/><circle cy="'+f.Y(0)+'" r="4.5" fill="'+colors[1]+'" stroke="white"/></g>');
  f.seek(t=>{
    const mag=clamp(Math.abs(t),A[maxIndex],A[0]);
    const i=Math.round(maxIndex*Math.log(mag/A[0])/Math.log(A[maxIndex]/A[0]));
    pause();start=t<0?1:0;$("start").selectedIndex=start;index=clamp(i,0,maxIndex);rebuild();
  });
  return t=>{
    $("slopeCursor").setAttribute("transform","translate("+f.X(t)+" 0)");
    $("leftSlope").setAttribute("cy",f.Y(lowerSlope(t)));
  };
}
const scene={
  starts:["Positive t","Negative t"],startLabel:"Curve parameter",keepPosition:true,
  tabs:["Below y = t²","Above y = t²"],tabsLabel:"Inspect either side of the upper parabola",
  eyebrow:"Zero set of the drift derivative",source:"Remark 5.7(iv)  ·  k = 1  ·  m = 2",
  alt:"The curves y = x² and y = −x². A moving vertical line intersects the upper parabola at (t, t²).",
  help:"Play moves along the parabola. Click the upper chart to set z and the lower chart to set t.",
  details:[
    "On the open unit disc the system is ẋ = x³ + u, ẏ = −y, with −1 ≤ u ≤ 1 and V = (x² + y²)/2. The Lie derivatives of V along the drift and input vector fields are a = x⁴ − y² and b = x, respectively. The gold marker follows the point (t, t²). Here t is a curve parameter. No differential equation is integrated.",
    "The vertical slice fixes x = t and sets y = t²(1 + z). The upper plot divides the change in feedback by t³ to keep the corner visible. Its limiting slopes with respect to z are 4 exp(−t²) and 0. The dotted line is the tangent from below.",
    "The lower graph uses the original coordinates. At (t, t²) the limiting slopes in y are 4t exp(−t²) from below and 0 from above. The feedback has zero derivative at the origin, yet every neighbourhood of the origin contains points where differentiability fails.",
    "The slider uses 1,001 logarithmically spaced magnitudes from 0.46 down to 0.02. Choose either sign of t. Clicking the lower graph selects the nearest available parameter on that side. The rescaled slice is undefined at t = 0."
  ],
  setup(){
    options("scale",["With tangent","Curve only"]);
    param("caption2","Original scale");
    set("summary","Equations and scaling");
    $("reset").setAttribute("aria-label","Return to the initial slice");
    $("seek").setAttribute("aria-label","Position on the parabola");
    $("formula").hidden=false;$("probeBox").hidden=false;
    $("probe").oninput=()=>selectProbe(+$("probe").value/100);
  },
  onTab(j){$("probe").value=(j===0?-1:1)*(Math.abs(+$("probe").value)||30);},
  reset(){law=0;$("probe").value=-30;},
  readTime(i){return "t = "+fmt(tValue(i),4);},
  create(){
    diagram("A vertical slice","x = t   ·   y = t²(1 + z)   ·   k = 1   ·   m = 2",["Height · t²","Slope below","Slope above"]);
    const portrait=cornerPortrait(),upper=sliceChart(),lower=slopeChart();
    note("The slopes differ for every displayed t. Both approach zero as the marked point approaches the origin.",
      "Near zero",()=>jump(maxIndex));
    if(+$("probe").value===0)buttons.forEach(b=>b.setAttribute("aria-pressed","false"));
    return i=>{
      const t=tValue(i), z=+$("probe").value/100;
      portrait(t,z);upper(t,z);lower(t);
      status("t = "+fmt(t,4),"u(t, t²) = "+fmt(Math.sign(t)*Math.expm1(-t*t),5));
      measurements(fmt(t*t,5),fmt(lowerSlope(t),5),"0");
    };
  }
};
