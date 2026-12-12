const scene = {
  starts:["+0.15 vᵤ","−0.15 vᵤ","(0.09, −0.09, 0.18)"],startLabel:"Initial displacement",
  tabs:["Recentred","Basic","Nominal","Open loop"],tabsLabel:"Select a control law or the unforced system",
  eyebrow:"Phase portrait",alt:"Projection onto the first and third state coordinates.",
  source:"Figure 3  ·  Table 1  ·  3 initial states",
  help:"Choose Open loop to see the three equilibria. Click a chart to set the time.",
  details:[
    "The unforced model of the hypothalamic–pituitary–adrenal axis has three positive equilibria E₁, E₂ and E₃, listed in order of increasing third coordinate. Let y = x − E₂ denote the displacement from the target E₂. The first two initial displacements are ±0.15 vᵤ, where vᵤ is the unit unstable eigenvector at E₂ with positive first component.",
    "The Lyapunov function V(y) = (y₁² + y₂² + y₃²/4)/2 defines the sublevel set K = {y ∣ V(y) ≤ 0.015}. The ellipse bounds the projection of E₂ + K onto the (x₁, x₃) plane. The indicator uses all three coordinates to determine whether y lies in K. A faint line shows each complete trajectory.",
    "The input lies in [−2, 2]. The nominal law is u₀(y) = −2 tanh(2.5 y₃). All sampled inputs satisfy |u| < 1. The open loop has u = 0. Selecting it expands the portrait. The charts include all four runs. On the logarithmic chart the dashed line marks V = 0.015. The recentred and nominal traces almost coincide.",
    "The numerical comparison uses ‖y(15)‖ and the empirical decay rate over [10, 15]. The simulation runs to t = 30."
  ],
  setup(){
    options("scale",["State · x₃","Log scale · V"]);
    options("range",["Full run · 0–30","First 3 units"]);
  },
  autoView(i){
    if(i>300 && $("range").selectedIndex===1){$("range").selectedIndex=0;return true;}
  },
  onMode(id) {
    if(id==="range"&&index>300&&$("range").selectedIndex===1){pause();index=0;}
  },
  create() {
    const original=(l,d,i)=>get(l,d,i)+meta.eq[1][d];
    diagram(this.tabs[law]+(law===3?"":" law"),
      ["k = 1   ·   m = 2   ·   κ = 20","k = 1   ·   m = 2","κ = 20","Unforced dynamics   ·   u = 0"][law],
      ["State · x₁","State · x₃","Input · u"]);
    const portrait=createHpaPortrait($("instrument"),get,meta.eq,law);
    const upper=$("scale").selectedIndex===0?
      chart("lyap","Third coordinate",[.3,1.9],[.4,.8,1.2,1.6],(l,i)=>original(l,2,i),4,
        {xticks:[0,5,10,15,20,25,30],lines:[meta.eq[1][2]]}):
      chart("lyap","Lyapunov function",[-25,0],[[0,"1"],[-6,"10⁻⁶"],[-12,"10⁻¹²"],[-18,"10⁻¹⁸"],[-24,"10⁻²⁴"]],
          (l,i)=>Math.log10(get(l,4,i)),4,{xticks:[0,5,10,15,20,25,30],lines:[Math.log10(.015)]});
    const early=$("range").selectedIndex===1;
    const lower=chart("input","Control input",[-1.05,1.05],[-1,-.5,0,.5,1],(l,i)=>get(l,3,i),4,
        {last:early?300:maxIndex,xticks:early?[0,.5,1,1.5,2,2.5,3]:[0,5,10,15,20,25,30]});
    let exit=0;
    while(exit<maxIndex && get(3,4,exit)<=.015)exit++;
    const nearest=original(3,2,maxIndex)>meta.eq[1][2]?"E₃":"E₁";
    note("The first open-loop sample outside K occurs at t = "+fmt(instant(exit),2)+". At t = 30 the state is within 0.01 of "+nearest+".",
      "Show exit",()=>{pause();law=3;index=exit;rebuild();});
    return i=>{
      portrait(i);upper(i);lower(i);
      const v=get(law,4,i);
      measurements(fmt(original(law,0,i),4),fmt(original(law,2,i),4),numeric(get(law,3,i)));
      status("V = "+numeric(v,6),v<=.015?"Inside K":"Outside K",v<=.015);
    };
  }
};
