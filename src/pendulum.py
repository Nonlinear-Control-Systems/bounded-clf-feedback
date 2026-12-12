"""Exact-angle mechanical illustration and phase portrait for §7.3."""
from math import cos, sin, pi, radians

import numpy as np
import skia as sk

from dynamics import Pendulum, table
from studio import (BLUE, DARK, FAINT, GOLD, GREEN, GRID, ICE, INK, LIGHT, MINT, NIGHT,
                    ORANGE, PAPER, PEACH, RGB, SLATE, STYLES, TITLES, WHITE, Plot,
                    arc, arrow, background, blend, disk, footer, gradient, heading, line,
                    mark, number, path, pointvalues, radial, rect, smooth, sup, text)


def bearing(c,x,y,r):
    for scale, colors in [(1,["DFEAF0","7992A2","122D41","5D8299"]),
                          (.93,["385264","0A1B2A"]),(.78,["ACC9D8","2D495F"]),
                          (.71,["102738","527187"]),(.52,["091C2B","1B384D"])]:
        disk(c,x,y,r*scale,gradient((x-r*.55,y-r*.82),(x+r*.54,y+r*.75),colors))
    for b in np.arange(8)*pi/4:
        xx,yy=x+r*.85*cos(b),y+r*.85*sin(b)
        disk(c,xx,yy,2.1,"081C27")
        line(c,(xx-1.4,yy),(xx+1.4,yy),"94A8BE",.8)
    disk(c,x,y,r*.33,radial(x-6,y-6,27,["DBEAF1","728D9E","183047"]))
    disk(c,x,y,r*.13,"0F2432")
    disk(c,x,y,r*.38,ICE,1.5,.72)


def mechanism(c,theta,u):
    # x1 = pi + theta, measured counterclockwise from the downward vertical.
    x,y,L = 430.,748.,394.
    for i in range(0,37):
        for j in (-1,1) if i else (1,):
            e=-pi/2-radians(i*j)
            def tick(r):
                return (x+r*cos(e),y+r*sin(e))
            line(c,tick(474),tick(474+(19 if i%5==0 else 8)),LIGHT,
                 2.2 if i%5==0 else 1.1, .87 if i%5==0 else .5)
            if i%10==0:
                label=f"{i*j:+d}°".replace("-","−") if i else "0°"
                text(c,*tick(518),label,21,LIGHT,"mono","center")
            if i%10==0:
                line(c,tick(74),tick(463),LIGHT,1.25,.38 if i==0 else .12,(4,8))
    arc(c,x,y,466,-pi/2-radians(36),-pi/2+radians(36),FAINT,2)
    arc(c,x,y,L,-pi/2-radians(36),-pi/2+radians(36),LIGHT,1,.22)
    arc(c,x,y,466,-pi/2,-pi/2-theta,ICE,5)
    b=-pi/2-theta
    arrow(c,(x+466*cos(b),y+466*sin(b)),b,15,ICE)
    disk(c,x,y,96,FAINT,1.2)
    for rr in (123,145):
        arc(c,x,y,rr,-pi/2-radians(36),-pi/2+radians(36),LIGHT,1,.43)
    if abs(theta)>.004:
        arc(c,x,y,133,-pi/2,b,ICE,3)
    # The actuator is fixed to the base. The rod and bob rotate about its axle.
    rect(c,x-155,y+53,310,18,gradient((x,y+53),(x,y+72),["5F8297","152D45","091E2C"]),radius=4)
    rect(c,x-134,y+46,268,8,gradient((x-125,y),(x+135,y),["1C425C","ADC6D1","274A63"]),radius=4)
    for i in (-1,1):
        rect(c,x+104*i-8,y+41,16,6,"8099AE",radius=2)
    c.save()
    c.translate(x,y)
    c.rotate(-np.degrees(theta))
    rect(c,-13,-L,26,L,gradient((-13,0),(13,0),
         ["496D86","C1D4E1","EDF6F8","839FB1","466277","254359"],[0,.12,.27,.58,.87,1]),radius=5)
    rect(c,-5,-L+40,8,L-88,"123147",.92,4)
    rect(c,-3,-L+41,2.3,L-95,ICE,.8,2)
    for yy in (-L+46,-63):
        rect(c,-18,yy-12,36,24,gradient((-18,0),(18,0),
             ["132E47","87AFC3","233D54","0A1E2C"]),radius=4)
        rect(c,-17,yy-7,34,2,ICE,.8)
    disk(c,0,-L,56,gradient((-39,-L-51),(35,-L+51),["EBFCFF","578099","163348","96ACB7"]))
    disk(c,0,-L,52,"091C2B")
    disk(c,0,-L,49,radial(-15,-L-22,80,
         ["E7FCFF","91E8FF","24A5DC","08649B","053459","0087BA"],[0,.14,.34,.64,.87,1]))
    arc(c,0,-L,43,3.43,5.00,"D9F9FF",2.1,.64)
    arc(c,0,-L,44,.39,1.48,"4BE3FF",1.4,.65)
    c.restore()
    bearing(c,x,y,56)
    # u < 0 is a clockwise torque in the screen projection.
    if abs(u)>.018:
        start = -pi/2+.34 if u < 0 else -pi/2-.34
        end=start-2.35*u
        arc(c,x,y,83,start,end,ICE,5.8)
        arrow(c,(x+83*cos(end),y+83*sin(end)),end+(pi/2 if u<0 else -pi/2),
              min(17,abs(u)*175),ICE)


def live(c,q):
    theta,vel,u,_=q
    mechanism(c,theta,u)
    for x,lab,s in [(61,"ANGLE   /   rad",number(theta,4,True)),
                    (320,"ANGULAR RATE",number(vel,4,True)),(590,"INPUT   u",number(u,4,True))]:
        text(c,x,866,lab,19,LIGHT,"bold")
        text(c,x,915,s,36,ICE if x>500 else WHITE,"mono")


def phase(c,t,T,tr):
    text(c,57,245,"Phase portrait",35,WHITE,"heavy")
    text(c,800,244,"K    V ≤ 0.08",23,LIGHT,"sans","right")
    p=Plot((135,294,765,806),(-.5,.5),(-.65,.65),True)
    p.grid(c,[-.4,-.2,0,.2,.4],[-.6,-.3,0,.3,.6],"y₁")
    text(c,133,278,"y₂",25,LIGHT)
    phi=np.linspace(0,2*pi,400)
    h=.4*np.cos(phi)
    z=.4*np.sin(phi)-h
    p.plot(c,h,z,LIGHT,2.4)
    p.plot(c,[-.48,.48],[.48,-.48],LIGHT,1.5,.65,(8,8))
    n=np.searchsorted(T,t,side="right")
    for y in tr[:-1,0]:
        p.plot(c,y[0,:n:3],y[1,:n:3],ICE,3,.5)
        mark(c,*p.pt(*y[:2,0]),LIGHT,r=5,border=DARK)
    for i in [1,2,0]:
        y=tr[-1,i]
        p.plot(c,y[0,:n:2],y[1,:n:2],NIGHT[i],4,1.,STYLES[i])
        mark(c,*p.pt(*pointvalues(T,y[:2],t)),NIGHT[i],i,5,DARK)
    mark(c,*p.pt(.10,.28),WHITE,2,7,DARK)
    text(c,61,888,"The square marks the shared initial state.",24,WHITE)
    text(c,61,924,"Four other recentred trajectories start at the dots.",23,LIGHT)


def summary(c,data):
    heading(c,628,"Terminal state norm","5 starts    /    t = 20")
    batch=table("pendulum",data)
    for i,k in enumerate([-8,-3,-8]):
        y=709+i*76
        row=[a[4]/10**k for a in batch if a[2]==TITLES[i].lower()]
        line(c,(930,y-40),(1845,y-40),GRID,1.5)
        line(c,(934,y-9),(996,y-9),RGB[i],4.5,dash=STYLES[i])
        text(c,1028,y,TITLES[i],27,INK,"sans")
        text(c,1843,y,f"[{min(row):.2f}, {max(row):.2f}]  ×  10"+sup(k),29,RGB[i],"bold","right")


def film(c,d,s):
    T,tr=d["t"],d["traces"]
    t=np.interp(s,[0,1.5,11.5,19.5,26.5,31],[0,0,2,8,20,20])
    vals=pointvalues(T,tr[-1],t)
    background(c,"7.3    /    Bounded feedback","The inverted pendulum",
               "Recentred law     ·     k = 1     m = 2     κ = 2",
               "Three laws from the same state",TITLES[:3],RGB[:3])
    # Repaint the stage behind the phase portrait during the dissolve.
    def second():
        c.save()
        c.clipRect(sk.Rect.MakeLTRB(0,199,859,947))
        rect(c,0,0,860,1080,radial(430,503,720,["1B3C53","102B40","091D30"]))
        phase(c,t,T,tr)
        c.restore()
    blend(c,smooth((s-18.7)/1.0),lambda:live(c,vals[0]),second)

    def early():
        heading(c,242,"Lyapunov function  V","Initial transient    /    0 ≤ t ≤ 2")
        p=Plot((1020,283,1815,507),(0,2),(.015,.090))
        rect(c,p.l,p.u,p.r-p.l,p.Y(.08)-p.u,"F9EADF")
        p.grid(c,[0,.5,1.,1.5,2.],[.02,.04,.06,.08],"t")
        line(c,(p.l,p.Y(.08)),(p.r,p.Y(.08)),ORANGE,2.2,.84,(5,7))
        text(c,1804,p.Y(.08)-8,"V = 0.08",20,"994015","bold","right")
        p.cursor(c,t)
        for i in (1,2,0):
            p.trace(c,T,tr[-1,i,-1],t,i,shape=i)
        if t>=.725:
            j=tr[-1,2,-1].argmax()
            mark(c,*p.pt(T[j],tr[-1,2,-1,j]),GREEN,2,5)
    def late():
        rect(c,890,201,1005,350,PAPER)
        heading(c,242,"Lyapunov function  V","Logarithmic scale    /    0 ≤ t ≤ 20")
        p=Plot((1020,283,1815,507),(0,20),(-16,0))
        p.grid(c,[0,5,10,15,20],[-16,-12,-8,-4,0],"t",yformat=lambda v:"10"+sup(v))
        p.cursor(c,t)
        for i in (1,0,2):
            p.trace(c,T,np.log10(tr[-1,i,-1]),t,i,w=5 if i==0 else 3.3,shape=i)
    blend(c,smooth((s-11.5)/.8),early,late)

    def inputs():
        heading(c,628,"Control input  u","U = [−0.5, 1]    /    0 ≤ t ≤ 8")
        p=Plot((1020,669,1815,876),(0,8),(-.535,.04))
        p.grid(c,[0,2,4,6,8],[-.5,-.4,-.3,-.2,-.1,0],"t")
        line(c,(p.l,p.Y(-.5)),(p.r,p.Y(-.5)),SLATE,2,.7,(4,6))
        p.cursor(c,t)
        for i in (1,0,2):
            p.trace(c,T,tr[-1,i,-2],t,i,w=5 if i==0 else 3.2,shape=i)
    def finish():
        rect(c,890,563,1005,380,PAPER)
        summary(c,d)
    blend(c,smooth((s-23.1)/.9),inputs,finish)
    if t<.725 and vals[2,-1]<=.08:
        note=("The upright position is the origin in shifted coordinates.",
              "All three runs start at y = (0.10, 0.28), with V = 0.0772.")
    elif vals[2,-1]>.08:
        note=("The nominal trajectory leaves K, where V ≤ 0.08.",
              "The recentred and basic laws keep V decreasing.")
    elif t<=2.48:
        note=("The nominal trajectory has returned to K.",
              "Its sampled maximum was V = 0.08395 at t = 0.725.")
    elif t<7.8:
        note=("Recentring preserves the nominal gain near the origin.",
              "The exponential decay is local. The input stays within its bounds.")
    elif t<15.8:
        note=("The ellipse is the boundary of K. The dashed line is y₁ + y₂ = 0.",
              "The nominal path briefly crosses the ellipse near the square.")
    else:
        note=("The ranges below the plot cover all five initial states in Table 1.",
              "The upper plot compares the three laws from the square.")
    footer(c,t,20,note)
