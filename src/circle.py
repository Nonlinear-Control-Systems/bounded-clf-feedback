"""Convergence to a circle with nonnegative control and unit angular speed."""
from math import pi

import numpy as np
import skia
from studio import (BLUE, DARK, FAINT, GOLD, GREEN, ICE, INK, LIGHT, MINT,
                    ORANGE, PEACH, WHITE, Plot, background, disk,
                    footer, heading, line, mark, path, pointvalues, text)

STYLES=[None,(14,7),(14,7,3,7)]
DAY=[BLUE,ORANGE,GREEN]
NIGHT=[ICE,PEACH,MINT]


def film(c,d,s):
    T,tr=d["t"],d["traces"]
    t=np.interp(s,[0,1,6,12,24.5,27],[0,0,2,10,60,60])
    background(c,"7.2    /    One-sided input","Attraction to a circle",
               "Target radius 1     ·     k = 1     m = 2     U = [0, 1]",
               "Radial convergence",["(0.2, 0)","(2.5, 0)","(0, −1.7)"],DAY,STYLES)
    x,y=426,548
    # A continuous camera zoom preserves the aspect ratio and displays its own scale.
    scale=131+133*(1-np.exp(-t/3.2))
    for phi in np.arange(0,2*pi,pi/6):
        line(c,(x,y),(x+332*np.cos(phi),y+332*np.sin(phi)),FAINT,1.5,.84)
    for radius in (.5,1.,1.5,2.,2.5):
        rr=scale*radius
        if rr>352:
            continue
        disk(c,x,y,rr,GOLD if radius==1 else LIGHT,2.8 if radius==1 else 1.4,
             1. if radius==1 else .3*min(1,(352-rr)/20))
        if radius==1:
            text(c,x-rr*.71-15,y-rr*.71-13,"ρ = 1",23,GOLD,"bold","right")
    for theta in np.arange(0,360,5):
        angle=np.deg2rad(theta)
        pt=lambda r:(x+r*np.cos(angle),y-r*np.sin(angle))
        line(c,pt(336),pt(341+(theta%30==0)*6),LIGHT,1.7,.65)
    disk(c,x,y,4,WHITE)
    text(c,x,y+32,"0",21,LIGHT,"mono","center")
    for j,trace in enumerate(tr):
        first=np.searchsorted(T,max(0.,t-2*pi))
        last=np.searchsorted(T,t)
        pos=pointvalues(T,trace,t)
        X=np.append(trace[0,first:last],pos[0])
        Y=np.append(trace[1,first:last],pos[1])
        # Only show the part of the trail inside the instantaneous camera aperture.
        c.save()
        c.clipPath(skia.Path().addCircle(x,y,332),doAntiAlias=True)
        for k in range(20):
            lo=k*(len(X)-1)//20
            hi=(k+1)*(len(X)-1)//20+1
            path(c,list(zip(x+scale*X[lo:hi],y-scale*Y[lo:hi])),
                 NIGHT[j],4.7,.08+.045*k)
        c.restore()
        xx,yy=pos[:2]
        end=(x+scale*xx,y-scale*yy)
        line(c,(x,y),end,NIGHT[j],1.4,.5,(3,6))
        disk(c,*end,18,NIGHT[j],alpha=.15)
        mark(c,*end,NIGHT[j],j,8,DARK)
    line(c,(62,912),(62+.5*scale,912),LIGHT,2)
    for xx in (62,62+.5*scale):
        line(c,(xx,906),(xx,918),LIGHT,2)
    text(c,73+.5*scale,919,"0.5",20,LIGHT)
    text(c,800,918,"Angular speed   1 rad / time unit",21,LIGHT,"sans","right")
    heading(c,240,"Distance to the circle","|ρ − 1|")
    p=Plot((1021,282,1815,510),(0,60),(-.02,1.55))
    p.grid(c,[0,10,20,30,40,50,60],[0,.5,1,1.5],"t")
    p.cursor(c,t)
    for j,trace in enumerate(tr):
        p.trace(c,T,abs(trace[3]-1),t,j,DAY[j],STYLES[j],shape=j)
    heading(c,626,"Control input  u","First four time units")
    q=Plot((1021,669,1815,879),(0,4),(-.045,1.045))
    q.grid(c,[0,1,2,3,4],[0,.25,.5,.75,1.],"t")
    q.cursor(c,t)
    for j,trace in enumerate(tr):
        q.trace(c,T,trace[2],t,j,DAY[j],STYLES[j],shape=j)
    if t<1.1:
        note=("Three starting points rotate counterclockwise.",
              "Only points outside the target circle require a positive input.")
    elif t<7.5:
        note=("The inner trajectory approaches the circle with u = 0.",
              "The feedback reverses the outward radial drift of the other two.")
    else:
        note=("The distance to the circle decreases along each trajectory.",
              "The origin remains an equilibrium and is outside the basin of attraction.")
    footer(c,t,60,note)
