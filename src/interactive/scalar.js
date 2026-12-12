function response(l,x,slope=false) {
  if(x<0)return 0;
  const [k,m]=meta.gains[l], p=x*x;
  const exponent=-k*x**m-(2+p)*Math.log1p(p);
  if(!slope)return -Math.expm1(exponent);
  return Math.exp(exponent)*(k*m*x**(m-1)+2*x*Math.log1p(p)+2*x*(2+p)/(1+p));
}
function scalarPortrait(){
  const svg=$("instrument"), derivative=$("view").selectedIndex===1;
  const X=x=>48+362*(x+.6)/2.8;
  const Y=y=>294-234*y/(derivative?2.25:1.08);
  const grid="#b6d4e8", gold="#ffda86";
  const text=(x,y,t,anchor="middle",c=grid)=>'<text x="'+x+'" y="'+y+'" text-anchor="'+anchor+'" fill="'+c+'" font-size="14">'+t+'</text>';
  const gridLine=(d,strong=false)=>'<path d="'+d+'" stroke="'+grid+'" opacity="'+(strong?.48:.16)+'" stroke-dasharray="'+(strong?"4 4":"none")+'"/>';
  let html=text(46,31,derivative?"Derivative  u′(x)":"Feedback  u(x)","start","#eef7ff");
  if(!derivative)html+='<path d="M219 26H250" stroke="'+gold+'" stroke-width="2.3" stroke-dasharray="4 4"/>'+
    text(259,31,"Saturated minimizer","start",gold);
  else html+=text(410,31,"One-sided limits at zero","end",gold);
  for(const x of [-.5,0,.5,1,1.5,2]){
    html+=gridLine("M"+X(x)+" 52V302",x===0)+text(X(x),324,axisLabel(x));
  }
  for(const y of derivative?[0,.5,1,1.5,2]:[0,.25,.5,.75,1]){
    html+=gridLine("M48 "+Y(y)+"H410")+text(39,Y(y)+5,axisLabel(y),"end");
  }
  html+=text(421,324,"x");
  if(!derivative){
    html+='<path d="M'+X(-.6)+' '+Y(0)+'H'+X(0)+' M'+X(0)+' '+Y(1)+'H410" stroke="'+gold+'" stroke-width="2.5" stroke-dasharray="4 4"/>';
  }
  for(const l of layerOrder(4)){
    const d="M48 "+Y(0)+"H"+X(0)+" "+linePath(500,i=>X(2.2*i/500),i=>Y(response(l,2.2*i/500,derivative)));
    html+='<path d="'+d+'" fill="none" stroke="'+accents[l]+'" stroke-width="'+(l===law?3.4:2)+'" stroke-dasharray="'+dash[l]+'" opacity="'+(l===law?1:.66)+'"/>';
  }
  const open=derivative?accents[3]:gold;
  html+='<circle cx="'+X(0)+'" cy="'+Y(1)+'" r="5.5" fill="#122e46" stroke="'+open+'" stroke-width="2.4"/>'+
    '<circle cx="'+X(0)+'" cy="'+Y(0)+'" r="5" fill="'+(derivative&&law===3?"#122e46":"#fff")+'" stroke="'+(derivative&&law===3?open:"#fff")+'" stroke-width="1.8"/>'+
    '<path id="guide" stroke="var(--accent)" opacity=".76" stroke-dasharray="3 4"/>'+
    '<g id="spot"><circle r="15" fill="var(--accent)" opacity=".18"/><circle r="6" fill="var(--accent)" stroke="#061b2c" stroke-width="2"/></g>';
  svg.innerHTML=html;
  return i=>{
    const x=get(law,0,i), val=derivative?response(law,x,true):get(law,1,i);
    $("guide").setAttribute("d","M"+X(x)+" 54V296");
    $("spot").setAttribute("transform","translate("+X(x)+" "+Y(val)+")");
  };
}
const scene={
  starts:["1.8","−0.5"],startLabel:"Initial state",law:1,
  tabs:["k = 0.5","k = 1","k = 4","m = 1, k = 1"],
  source:"Figure 1  ·  4 laws  ·  2 illustrative starts",
  eyebrow:"Scalar feedback",alt:"The four feedback laws or their derivatives, with the current state marked on the selected curve.",
  help:"Select a gain or switch the left plot to the derivative. The first three laws have m = 2.",
  details:[
    "For φ(x) = x² the equation is x′ = x²/(1 + x²) − u with 0 ≤ u ≤ 1. All four laws give u = 0 for x ≤ 0. For x > 0, u(x) = 1 − exp(−kxᵐ − (2 + x²) log(1 + x²)).",
    "The dotted gold step in the feedback view is the saturated minimizer. It is zero for x ≤ 0 and one for x > 0. The state and input charts compare the four continuous feedbacks.",
    "The derivative view uses the analytic formula on each side. The purple curve has left and right limits 0 and 1 at the origin. For m = 2 the derivative is continuous there and vanishes at zero.",
    "The initial states 1.8 and −0.5 illustrate the dynamics on either side of zero. On the negative half-line all four trajectories coincide."
  ],
  setup(){
    options("view",["Feedback","Derivative"]);
    options("scale",["State · x","Log scale · |x|"]);
    param("caption2","0 ≤ u ≤ 1");
  },
  create(){
    const [k,m]=meta.gains[law];
    diagram(m===1?"Linear damping":"Quadratic damping","k = "+k+"   ·   m = "+m+"   ·   φ(x) = x²",
            ["State · x","Slope · u′(x)","Input · u"]);
    const portrait=scalarPortrait();
    const ticks={xticks:[0,3,6,9,12,15]};
    const upper=$("scale").selectedIndex===0?
      chart("lyap","State",start?[-.55,0]:[0,1.9],start?[-.5,-.4,-.3,-.2,-.1,0]:[0,.5,1,1.5],(l,i)=>get(l,0,i),4,ticks):
      chart("lyap","State magnitude",[-5.5,.5],[[0,"1"],[-1,"10⁻¹"],[-2,"10⁻²"],[-3,"10⁻³"],[-4,"10⁻⁴"],[-5,"10⁻⁵"]],
            (l,i)=>Math.log10(Math.abs(get(l,0,i))),4,ticks);
    const lower=chart("input","Control input",[-.035,1.035],[0,.25,.5,.75,1],(l,i)=>get(l,1,i),4,ticks);
    if(start)note("All four laws vanish on the negative half-line. The state approaches zero with no applied control.",
      "Start at 1.8",()=>{start=0;$("start").selectedIndex=0;reset();});
    else note(m===1?"For k = m = 1 the left and right derivatives at zero are 0 and 1. The feedback has a corner.":
      "For m = 2 the derivative is continuous and vanishes at zero. Compare the one-sided slopes for m = 1.",
      m===1?"Set m = 2":"Set m = 1",()=>{law=m===1?1:3;$("view").selectedIndex=1;rebuild();});
    return i=>{
      upper(i);lower(i);portrait(i);
      const x=get(law,0,i);
      status("x(0) = "+this.starts[start],m===1?"Corner at zero":"C¹ at zero",m!==1);
      measurements(numeric(x),numeric(response(law,x,true)),inputNumber(get(law,1,i)));
    };
  }
};
