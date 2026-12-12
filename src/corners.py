"""Controller slices for Remark 5.7(iv). The parameter is not time."""
import numpy as np

from dynamics import corners
from studio import (BLUE, DARK, FAINT, GOLD, GRID, ICE, INK, LIGHT, MINT, ORANGE, PEACH,
                    PAPER, SLATE, WHITE, Plot, background, disk, heading, line, mark,
                    number, polygon, rect, smooth, text)


def film(c,d,s):
    frac=smooth((s-1.2)/13.8)
    p=np.interp(frac,np.linspace(0,1,len(d["p"])),d["p"])
    slope=4*p*np.exp(-p*p)
    background(c,"5.7 (iv)    /    Regularity","A corner near the origin",
               "a = x⁴ − y²      b = x      ·      k = 1     m = 2",
               "A vertical slice through (t, t²)",
               ["Below the curve","Above the curve"],[BLUE,ORANGE],[None,(13,7)])
    text(c,56,247,"Zero set of the drift derivative",35,WHITE,"heavy")
    a=Plot((137,297,780,716),(-.54,.54),(-.3,.3),True)
    x=np.linspace(-.54,.54,621)
    polygon(c,list(zip(a.X(x),a.Y(x*x)))+list(zip(a.X(x[::-1]),a.Y(-x[::-1]**2))),ICE,.11)
    a.grid(c,[-.5,-.25,0,.25,.5],[-.3,-.15,0,.15,.3],"x")
    text(c,103,277,"y",26,LIGHT,"italic")
    a.plot(c,x,x*x,ICE,4)
    a.plot(c,x,-x*x,ICE,4)
    text(c,*a.pt(-.305,.21),"a < 0",24,LIGHT,"sans","center")
    text(c,*a.pt(-.391,.04),"a > 0",23,WHITE,"sans","center")
    px,py=a.pt(p,p*p)
    line(c,(px,a.u),(px,a.b),GOLD,2,.75,(5,5))
    line(c,(a.X(0),py),(px,py),GOLD,1.5,.65,(4,5))
    disk(c,*a.pt(0,0),7,WHITE)
    disk(c,px,py,21,GOLD,alpha=.15)
    mark(c,px,py,GOLD,r=8,border=DARK)
    text(c,57,813,"Parabolas     y = ±x²",30,WHITE,"sans")
    text(c,57,866,"The marked point is a transverse zero of a.",23,LIGHT)
    text(c,57,905,"The vertical line fixes x while y varies.",23,LIGHT)
    heading(c,240,"Magnified change in the input","z = (y − t²) / t²")
    text(c,933,286,"[u(t, t² + t²z) − u(t, t²)] / t³",24,SLATE)
    g=Plot((1021,328,1815,535),(-.8,.8),(-2.1,.28))
    g.grid(c,[-.8,-.4,0,.4,.8],[-2,-1.5,-1,-.5,0],"z")
    for j,(z,color) in enumerate([(np.linspace(-.8,0,201),BLUE),(np.linspace(0,.8,201),ORANGE)]):
        values=(corners(p,p*p*(1+z))-corners(p,p*p))/(p**3)
        g.plot(c,z,values,color,5,1.,(13,7) if j else None)
    g.plot(c,[-.34,0],[-.34*slope/p,0],INK,2.1,.8,(4,5))
    mark(c,*g.pt(0,0),INK,0,6,PAPER)
    heading(c,641,"One-sided slopes in y","Original scale")
    h=Plot((1021,686,1815,881),(0,.5),(-.08,1.67))
    h.grid(c,[0,.1,.2,.3,.4,.5],[0,.5,1.,1.5],"t")
    x=np.linspace(0,.5,500)
    h.plot(c,x,4*x*np.exp(-x*x),BLUE,4.6)
    h.plot(c,x,np.zeros_like(x),ORANGE,4,1.,(13,7))
    h.cursor(c,p)
    mark(c,*h.pt(p,slope),BLUE)
    mark(c,*h.pt(p,0),ORANGE,2)
    text(c,1799,812,"4t exp(−t²)   =   "+number(slope,5),24,BLUE,"bold","right")
    line(c,(57,954),(803,954),FAINT,2)
    text(c,56,1008,"H. Leyva   /   J. F. Espinoza",23,LIGHT)
    text(c,56,1042,"Control Lyapunov functions",21,LIGHT)
    text(c,800,1015,"t = "+number(p,4),34,WHITE,"mono","right")
    text(c,800,1045,"CURVE PARAMETER",17,LIGHT,"bold","right")
    line(c,(931,954),(1845,954),GRID,2)
    if s<6:
        note=("The upper graph rescales both coordinates to keep the corner visible.",
              "The lower graph shows the true limiting slopes at (t, t²).")
    elif s<12:
        note=("The left slope is positive and the right slope is zero for each t > 0 shown.",
              "Their difference tends to zero as the point approaches the origin.")
    else:
        note=("At the origin the feedback has derivative zero.",
              "Every neighbourhood still contains points of nondifferentiability.")
    for j,v in enumerate(note):
        text(c,932,1004+36*j,v,25,INK,"sans",limit=915)
    rect(c,0,1072,1920,8,"B2C7D1")
    rect(c,0,1072,1920*frac,8,BLUE)
