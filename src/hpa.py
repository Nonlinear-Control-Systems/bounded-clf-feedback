"""The three initial states of Figure 3, shown in original coordinates."""
from math import pi

import numpy as np

from dynamics import E2, EQUILIBRIA
from studio import (DARK, FAINT, GOLD, GRID, ICE, INK, LIGHT, NIGHT, PAPER, RGB, SLATE,
                    STYLES, TITLES, WHITE, Plot, background, disk, footer, heading,
                    line, mark, pointvalues, polygon, rect, sup, text)


def portrait(c,T,tr,t):
    text(c,57,242,"Controlled trajectories",34,WHITE,"heavy")
    text(c,795,242,"Projection of E₂ + K",22,LIGHT,"sans","right")
    p=Plot((131,290,774,589),(.02,.42),(.40,1.21),True)
    phi=np.linspace(0,2*pi,340)
    x=E2[0]+np.sqrt(.03)*np.cos(phi)
    y=E2[2]+np.sqrt(.12)*np.sin(phi)
    polygon(c,list(zip(p.X(x),p.Y(y))),ICE,.065)
    p.grid(c,[.1,.2,.3,.4],[.4,.6,.8,1.,1.2],"x₁")
    text(c,60,287,"x₃",24,LIGHT)
    p.plot(c,x,y,LIGHT,2.4,.85)
    p.plot(c,[E2[0],E2[0]],[.4,1.21],LIGHT,1,.6,(4,7))
    p.plot(c,[.02,.42],[E2[2],E2[2]],LIGHT,1,.6,(4,7))
    n=np.searchsorted(T,t)
    for j,start in enumerate(tr):
        for i in [1,0,2]:
            z=start[i]
            pos=pointvalues(T,z,t)
            x=E2[0]+np.append(z[0,:n:2],pos[0])
            y=E2[2]+np.append(z[2,:n:2],pos[2])
            p.plot(c,x,y,NIGHT[i],[6,3.6,2.8][i],1.,STYLES[i])
            mark(c,*p.pt(x[-1],y[-1]),NIGHT[i],j,4.5,DARK)
        mark(c,*p.pt(E2[0]+start[0,0,0],E2[2]+start[0,2,0]),WHITE,j,6.5,DARK)
    x,y=p.pt(E2[0],E2[2])
    disk(c,x,y,10,GOLD,2)
    disk(c,x,y,4,GOLD)
    text(c,x+19,y+29,"E₂",23,GOLD,"bold")
    text(c,57,696,"Control inputs",34,WHITE,"heavy")
    text(c,795,696,"U = [−2, 2]     /     first 10 time units",22,LIGHT,"sans","right")
    p=Plot((131,734,774,892),(0,10),(-1.12,1.12),True)
    p.grid(c,[0,2,4,6,8,10],[-1,0,1],"t")
    p.cursor(c,t)
    for j,start in enumerate(tr):
        for i in (1,0,2):
            p.trace(c,T,start[i,-2],t,i,w=[5.6,3.4,2.4][i],r=4,shape=j)


def film(c,d,s):
    T,tr=d["t"],d["traces"]
    t=np.interp(s,[0,1.3,8.3,16.3,26.3,30],[0,0,1,10,30,30])
    background(c,"7.4    /    Bounded feedback","The HPA axis model",
               "Middle equilibrium E₂     ·     k = 1     m = 2     κ = 20",
               "Stabilising the middle equilibrium",TITLES,RGB)
    portrait(c,T,tr,t)
    heading(c,242,"Third state coordinate","x₃     /     three initial conditions")
    p=Plot((1020,284,1792,509),(0,30),(.27,1.86))
    p.grid(c,[0,5,10,15,20,25,30],[.4,.8,1.2,1.6],"t")
    for j,eq in enumerate(EQUILIBRIA):
        y=p.Y(eq[2])
        line(c,(p.l,y),(p.r,y),SLATE,1.5,.8,(5,5))
        text(c,p.r+20,y+7,("E₁","E₂","E₃")[j],21,SLATE,"bold")
    p.cursor(c,t)
    for j,start in enumerate(tr):
        for i in (3,1,0,2):
            p.trace(c,T,start[i,2]+E2[2],t,i,w=[5.7,3.4,2.5,3.8][i],r=4.8,shape=j)
    heading(c,630,"Lyapunov function  V","Controlled runs    /    logarithmic scale")
    p=Plot((1020,672,1792,878),(0,30),(-25,-1))
    p.grid(c,[0,5,10,15,20,25,30],[-24,-18,-12,-6,-2],"t",yformat=lambda i:"10"+sup(i))
    p.cursor(c,t)
    for j,start in enumerate(tr):
        for i in (1,0,2):
            p.trace(c,T,np.log10(start[i,-1]),t,i,w=[5.5,3.3,2.4][i],r=4.5,shape=j)
    if t<.6:
        note=("The circle and triangle start at ±0.15 times the unstable eigenvector.",
              "The square starts at y = (0.09, −0.09, 0.18) in shifted coordinates.")
    elif t<4:
        note=("Each controlled trajectory starts inside the ellipsoid V ≤ 0.015.",
              "The blue and green curves almost coincide.")
    elif t<15:
        note=("Without control the trajectories move towards E₁ or E₃.",
              "All three feedback laws drive the simulated states towards E₂.")
    else:
        note=("Over [10, 15] the nominal and recentred rates both round to 0.782.",
              "The basic law gives rates between 0.039 and 0.044 in these runs.")
    footer(c,t,30,note)
