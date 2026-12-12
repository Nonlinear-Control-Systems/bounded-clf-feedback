"""Figure 1 with moving markers at the state of each closed loop."""
from functools import lru_cache

import numpy as np

from dynamics import GAINS, Scalar
from studio import (BLUE, DARK, GOLD, GREEN, ICE, INK, LIGHT, MINT, ORANGE, PEACH,
                    VIOLET, WHITE, Plot, background, disk, footer, heading, line,
                    mark, pointvalues, text)

DAY=[BLUE,ORANGE,GREEN,VIOLET]
NIGHT=[ICE,PEACH,MINT,"D2B6FF"]
STYLE=[None,(12,6),(13,6,2,6),(4,7)]


def right_slope(x,k,m):
    p=x*x
    return (np.exp(-k*x**m-(2+p)*np.log1p(p)) *
            (k*m*x**(m-1)+2*x*np.log1p(p)+2*x*(2+p)/(1+p)))


@lru_cache(None)
def curves():
    x=np.linspace(0,2.2,881)
    return [(x, Scalar.u_closed_form(x,k,m), right_slope(x,k,m)) for k,m in GAINS]


def film(c,d,s):
    t=np.interp(s,[0,1.25,9,20,23],[0,0,4,15,15])
    T,tr=d["t"],d["traces"]
    background(c,"7.1    /    One-sided input","A scalar system",
               "dx/dt = x²/(1 + x²) − u       ·       0 ≤ u ≤ 1",
               "Feedback from either side of zero",
               ["k = 0.5","k = 1","k = 4","m = 1, k = 1"],DAY,STYLE)
    text(c,56,246,"Feedback",35,WHITE,"heavy")
    text(c,800,245,"m = 2 for the first three laws",22,LIGHT,"sans","right")
    line(c,(267,237),(313,237),GOLD,2.8,1.,(4,6))
    text(c,326,245,"Minimizer",22,GOLD,"sans")
    p=Plot((123,283,768,502),(-.6,2.2),(-.05,1.08),True)
    p.grid(c,[-.5,0,.5,1.,1.5,2.],[0,.5,1.],"x")
    text(c,56,615,"Derivative of the feedback",34,WHITE,"heavy")
    r=Plot((123,658,768,884),(-.6,2.2),(-.08,2.2),True)
    r.grid(c,[-.5,0,.5,1.,1.5,2.],[0,.5,1.,1.5,2.],"x")
    for plot in [p,r]:
        plot.plot(c,[-.6,0],[0,0],WHITE,3)
        plot.plot(c,[0,0],[0,plot.y1],LIGHT,1.4,.65,(4,5))
    # The saturated minimizer is zero on x <= 0 and one on x > 0.
    p.plot(c,[-.6,0],[0,0],GOLD,2.8,1.,(4,6))
    p.plot(c,[0,2.2],[1,1],GOLD,2.8,1.,(4,6))
    disk(c,*p.pt(0,1),5.1,DARK)
    disk(c,*p.pt(0,1),5.1,GOLD,2.3)
    disk(c,*p.pt(0,0),4.6,GOLD)
    xneg=pointvalues(T,d["negative"],t)
    for i,(k,m) in enumerate(GAINS):
        x,f,df=curves()[i]
        p.plot(c,x,f,NIGHT[i],3.6,1.,STYLE[i])
        r.plot(c,x,df,NIGHT[i],3.6,1.,STYLE[i])
        xi,ui=pointvalues(T,tr[i],t)
        mark(c,*p.pt(xi,ui),NIGHT[i],i,6.2,DARK)
        mark(c,*r.pt(xi,right_slope(xi,k,m)),NIGHT[i],i,6.2,DARK)
    for plot in [p,r]:
        mark(c,*plot.pt(xneg,0),GOLD,0,6,DARK)
    disk(c,*r.pt(0,1),6,DARK)
    disk(c,*r.pt(0,1),6,NIGHT[3],2.6)
    disk(c,*r.pt(0,0),4.8,WHITE)
    text(c,931,244,"State  x",35,INK,"heavy")
    text(c,1846,243,"Illustrative starts at 1.8 and −0.5",22,"455E70","sans","right")
    a=Plot((1021,283,1815,508),(0,15),(-.6,1.91))
    a.grid(c,[0,3,6,9,12,15],[-.5,0,.5,1.,1.5],"t")
    heading(c,625,"Control input  u","The negative branch uses u = 0")
    b=Plot((1021,669,1815,878),(0,15),(-.055,1.06))
    b.grid(c,[0,3,6,9,12,15],[0,.25,.5,.75,1.],"t")
    for plot in (a,b):
        plot.cursor(c,t)
    for i,trace in enumerate(tr):
        a.trace(c,T,trace[0],t,i,DAY[i],STYLE[i],shape=i)
        b.trace(c,T,trace[1],t,i,DAY[i],STYLE[i],shape=i)
    a.trace(c,T,d["negative"],t,0,"9F6600",None)
    b.trace(c,T,0*d["negative"],t,0,"9F6600",None)
    if t<2.6:
        note=("Each marker on the left follows the current state of its own run.",
              "The gold trace starts below zero and evolves with no control.")
    elif t<7.5:
        note=("All four positive trajectories move towards zero.",
              "The exponent changes the right derivative at zero.")
    else:
        note=("For m = 1 and k = 1 the limiting slopes are 0 and 1.",
              "For m = 2 the feedback is continuously differentiable with slope 0.")
    footer(c,t,15,note)
