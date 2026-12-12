const rad=x=>x*Math.PI/180;
const pt=(r,a)=>[-r*Math.sin(a),-r*Math.cos(a)].join(" ");
const arc=(r,a,b)=>"M"+pt(r,a)+" A"+r+" "+r+" 0 0 "+(a>b?1:0)+" "+pt(r,b);
let face="";
for(let i=-40;i<=40;i++){
 const a=rad(i);
 face+='<path d="M'+pt(244,a)+' L'+pt(i%5?250:257,a)+'" stroke="#9bb7cb" opacity="'+(i%5?.48:.93)+'"/>';
 if(i%10===0){
 face+='<path d="M'+pt(42,a)+' L'+pt(242,a)+'" stroke="#aad6f1" opacity="'+(i===0?.6:.17)+'" stroke-dasharray="3 5"/>';
 face+='<text x="'+(-270*Math.sin(a))+'" y="'+(-270*Math.cos(a)+4)+'" fill="#c5d9ea" text-anchor="middle" font-size="13">'+(i>0?"+":"")+fmt(i,0)+'°</text>';
 }}
for(const r of [112,206,242])face+='<path d="'+arc(r,rad(-40),rad(40))+'" fill="none" stroke="#7895a9" opacity=".42"/>';
$("dial").innerHTML=face;
const scene = {
  start:4,
  starts: Array.from({length:5},(_,i)=>(i+1)+"  ·  ("+fmt(A[i*12*4001],2)+", "+fmt(A[(i*12+1)*4001],2)+")"),
  startLabel:"Initial state", tabs:["Recentred","Basic","Nominal"],
  eyebrow:"True angular scale",source:"Table 1  ·  5 initial states  ·  3 laws",
  alt:"Angle measured counterclockwise from the upward vertical.",
  help:"Switch laws to compare the same instant. Click a graph or drag the time slider.",
  details:[
    "In shifted coordinates y₁ = x₁ − π, the equations are ẏ₁ = y₂ and ẏ₂ = sin(y₁) + u. Positive angles are measured counterclockwise from the upward vertical.",
    "The Lyapunov function V(y) = [y₁² + (y₁ + y₂)²]/2 defines the sublevel set K = {y ∣ V(y) ≤ 0.08}. Set s = exp(−6(y₁ + y₂)). The recentred law uses the nominal feedback u₀(y) = (s − 1)/(s + 2). The basic law takes u₀ = 0.",
    "The dashed horizontal line marks the boundary value V = 0.08. After t = 2, the upper chart switches to a logarithmic scale for the full interval. The peak is the largest sampled value."
  ],
  setup() {
    options("scale",[["early","First 2 units"],["log","Log scale · 0–20"]]);
    param("caption2","−0.5 ≤ u ≤ 1");
  },
  reset() {$("scale").value="early";},
  autoView(i) {
    if(i>400 && $("scale").value==="early"){$("scale").value="log";return true;}
  },
  onMode(){
    if(index>400 && $("scale").value==="early"){pause();index=0;}
  },
  create() {
    diagram(this.tabs[law]+" law",["k = 1   ·   m = 2   ·   κ = 2","k = 1   ·   m = 2","κ = 2"][law],
            ["Angle · rad","Angular rate · y₂","Input · u"]);
    const log=$("scale").value==="log";
    const upper=log?
      chart("lyap","Lyapunov function",[-18,0],[[0,"1"],[-4,"10⁻⁴"],[-8,"10⁻⁸"],[-12,"10⁻¹²"],[-16,"10⁻¹⁶"]],
            (l,i)=>Math.log10(get(l,3,i)),3,{lines:[Math.log10(.08)]}):
      chart("lyap","Lyapunov function",[0,.09],[0,.02,.04,.06,.08],(l,i)=>get(l,3,i),3,{last:400,lines:[.08]});
    const lower=chart("input","Control input",[-.5,1],[-.5,0,.5,1],(l,i)=>get(l,2,i),3);
    let peak=0;
    for(let i=1;i<=maxIndex;i++)if(get(2,3,i)>get(2,3,peak))peak=i;
    const maximum=fmt(get(2,3,peak),5);
    if(get(2,3,peak)>.08){
      note("Under nominal feedback, the sampled maximum of V is "+maximum+" at t = "+fmt(instant(peak),3)+", above the level 0.08.",
           "Show peak",()=>{pause();law=2;index=peak;this.reset();rebuild();});
    }else note("All three trajectories stay in K at the sampled times. The sampled maximum under nominal feedback is "+maximum+".");
    return i=>{
      upper(i);lower(i);
      const theta=get(law,0,i), v=get(law,3,i);
      $("arm").setAttribute("transform","rotate("+(-theta*180/Math.PI)+")");
      $("span").setAttribute("d",arc(242,0,theta));
      measurements(numeric(theta),numeric(get(law,1,i)),numeric(get(law,2,i)));
      status("V = "+numeric(v,6),v>.08?"Outside K":"Inside K",v<=.08);
    };
  }
};
