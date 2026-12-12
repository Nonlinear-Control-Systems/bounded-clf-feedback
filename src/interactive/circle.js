function polarPortrait() {
  const dial=$("instrument"), gold="#ffda86", light="#b7d3e5";
  const at=(rho,theta)=>(rho*Math.cos(theta))+" "+(-rho*Math.sin(theta));
  let html='<defs><clipPath id="aperture"><circle r="145"/></clipPath>';
  for(let j=0;j<3;j++)html+='<radialGradient id="orb'+j+'" cx=".32" cy=".2" r=".82"><stop stop-color="#fff"/><stop offset=".32" stop-color="'+accents[j]+'"/><stop offset="1" stop-color="#153348"/></radialGradient>';
  html+='</defs><g transform="translate(215 163)"><circle r="145" fill="#0d253b" fill-opacity=".5"/>';
  for(let j=0;j<72;j++){
    const a=j*Math.PI/36;
    html+='<path d="M'+at(149,a)+' L'+at(j%6?152:156,a)+'" stroke="'+light+'" opacity=".7"/>';
    if(j%6===0)html+='<path d="M0 0L'+at(145,a)+'" stroke="'+light+'" opacity=".17"/>';
  }
  html+='<g clip-path="url(#aperture)"><g id="radials">';
  for(const r of [.5,1,1.5,2,2.5]){
    html+='<circle r="'+r+'" fill="none" vector-effect="non-scaling-stroke" stroke="'+(r===1?gold:light)+'" opacity="'+(r===1?1:.25)+'" stroke-width="'+(r===1?2:.9)+'"/>';
  }
  for(const l of layerOrder(3)){
    const path=linePath(419,i=>get(l,0,i),i=>-get(l,1,i));
    html+='<path d="'+path+'" fill="none" vector-effect="non-scaling-stroke" stroke="'+accents[l]+'" opacity=".18"/>';
  }
  html+='</g><path id="ray" stroke="var(--accent)" opacity=".56" stroke-dasharray="4 4"/>';
  for(const l of layerOrder(3)) {
    for(let k=0;k<6;k++)html+='<path id="trail'+l+k+'" fill="none" stroke-linejoin="round" stroke-linecap="round" stroke="'+accents[l]+'" stroke-width="'+(l===law?3:1.6)+'" opacity="'+((k+1)/6*(l===law?1:.64))+'"/>';
  }
  html+='</g><circle r="2.8" fill="#ecf8ff"/>';
  for(const l of layerOrder(3)){
    html+='<g id="ball'+l+'">';
    if(l===law)html+='<circle r="15" fill="'+accents[l]+'" opacity=".14"/><circle r="10" fill="none" stroke="'+accents[l]+'" opacity=".68"/>';
    html+='<circle r="'+(l===law?7:4.8)+'" fill="url(#orb'+l+')" stroke="'+accents[l]+'" stroke-width="1.3"/></g>';
  }
  html+='</g><g font-size="14"><path d="M16 26H39" stroke="'+gold+'" stroke-width="2"/><text x="46" y="31" fill="'+gold+'">ρ = 1</text>'+
    '<text x="412" y="31" text-anchor="end" fill="'+light+'">θ′ = 1</text>'+
    '<path id="ruler" stroke="'+light+'"/><text x="15" y="307" fill="'+light+'">0.5</text>'+
    '<text x="413" y="319" text-anchor="end" fill="'+light+'">x₁, x₂</text></g>';
  dial.innerHTML=html;
  return i=>{
    const radius=start===0 ? 55+72*(1-Math.exp(-instant(i)/3.2)) : 55;
    $("radials").setAttribute("transform","scale("+radius+")");
    $("ruler").setAttribute("d","M16 313v8m0 -4h"+(radius/2)+"m0 -4v8");
    for(let l=0;l<3;l++){
      const x=j=>get(l,0,j)*radius, y=j=>-get(l,1,j)*radius;
      const tail=Math.max(0,i-418);
      for(let k=0;k<6;k++){
        const a=tail+Math.floor((i-tail)*k/6), b=tail+Math.floor((i-tail)*(k+1)/6);
        $("trail"+l+k).setAttribute("d",linePath(b-a,j=>x(a+j),j=>y(a+j),2));
      }
      $("ball"+l).setAttribute("transform","translate("+x(i)+" "+y(i)+")");
      if(l===law)$("ray").setAttribute("d","M0 0L"+x(i)+" "+y(i));
    }
  };
}

const scene={
  law:1, starts:["Follow the motion","Fixed scale"],startLabel:"View",keepPosition:true,
  tabs:["(0.2, 0)","(2.5, 0)","(0, −1.7)"],tabsLabel:"Follow an initial state",
  eyebrow:"Planar motion",alt:"Three trajectories moving counterclockwise toward the unit circle.",
  source:"Section 7.2  ·  3 initial states",
  help:"Select a starting point to follow its position. The gold circle has radius one.",
  details:[
    "Let ρ = ‖x‖ denote the radius and set s = ρ − 1. Then ρ′ = ρ[s²/(1 + s²) − u]. For every nonzero initial state, the angular speed is one radian per unit of time and the radius tends to one. The origin remains an equilibrium.",
    "The target and the two spatial coordinates use the same scale. A faint line shows the first revolution. The brighter trail follows the latest revolution. The moving view gradually zooms in, and the lower left scale bar measures 0.5 spatial units.",
    "The input vanishes for ρ ≤ 1. For ρ > 1, the input lies strictly between zero and one and reverses the outward radial drift."
  ],
  setup(){
    options("scale",["Linear scale","Log scale"]);
    options("range",["Full run · 0–60","First 4 units"]);
  },
  onMode(id){
    if(id==="range"&&index>267&&$("range").selectedIndex===1){pause();index=0;}
  },
  autoView(i){
    if(i>267&&$("range").selectedIndex===1){$("range").selectedIndex=0;return true;}
  },
  create(){
    diagram(law===0?"Inside the circle":"Outside the circle","x(0) = "+this.tabs[law]+"   ·   k = 1   ·   m = 2",
            ["Radius · ρ","Distance · |ρ − 1|","Input · u"]);
    const portrait=polarPortrait();
    const distance=(l,i)=>Math.abs(get(l,3,i)-1);
    const upper=$("scale").selectedIndex===0?
      chart("lyap","Distance to the circle",[0,1.55],[0,.5,1,1.5],distance,3):
      chart("lyap","Distance to the circle",[-2.25,.3],[[0,"1"],[-1,"0.1"],[-2,"0.01"]],(l,i)=>Math.log10(distance(l,i)),3);
    const early=$("range").selectedIndex===1;
    const lower=chart("input","Control input",[-.035,1.035],[0,.25,.5,.75,1],(l,i)=>get(l,2,i),3,
      early?{last:267,xticks:[0,1,2,3,4]}:{});
    note(law===0?"The radius increases to one under zero input. The origin is a separate equilibrium.":
      "The input opposes the outward drift. After 60 time units the radius is "+fmt(get(law,3,maxIndex),6)+".",
      "One turn",()=>jump(Math.round(2*Math.PI/instant(1))));
    return i=>{
      portrait(i);upper(i);lower(i);
      const rho=get(law,3,i);
      measurements(fmt(rho,5),fmt(distance(law,i),5),inputNumber(get(law,2,i)));
      status("x₁ = "+fmt(get(law,0,i),4),"x₂ = "+fmt(get(law,1,i),4));
    };
  }
};
