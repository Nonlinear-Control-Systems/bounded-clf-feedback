"""Vector artwork shared by the five films. All dimensions refer to a 1920 × 1080 canvas."""
from functools import lru_cache
from math import cos, sin, pi
from pathlib import Path

import matplotlib
import numpy as np
import skia as sk

PAPER, INK, SLATE, GRID = "F8F9F6", "10283D", "455E70", "D6E0E2"
DARK, WHITE, LIGHT, FAINT = "0D2236", "F9FAF6", "AECDDC", "35556A"
BLUE, ORANGE, GREEN, GREY, VIOLET = "0064C4", "CE4A15", "00806B", "6C7585", "7352B8"
ICE, PEACH, MINT, GOLD = "53D0FF", "FF995F", "62E2B1", "FFCF73"
RGB = [BLUE, ORANGE, GREEN, GREY]
NIGHT = [ICE, PEACH, MINT, "B3C5D6"]
STYLES = [None, (14, 8), (16, 7, 3, 7), (3, 9)]
TITLES = ["Recentred", "Basic", "Nominal", "Open loop"]


@lru_cache(None)
def col(c, alpha=1.0):
    return (round(255 * max(0., min(alpha, 1.))) << 24) | int(c, 16)


@lru_cache(None)
def pen(c, w=0, a=1., dash=None):
    p = sk.Paint(Color=col(c, a), AntiAlias=True)
    if w:
        p.setStyle(sk.Paint.kStroke_Style)
        p.setStrokeWidth(w)
        p.setStrokeCap(sk.Paint.kRound_Cap)
        p.setStrokeJoin(sk.Paint.kRound_Join)
    if dash:
        p.setPathEffect(sk.DashPathEffect.Make(dash, 0))
    return p


@lru_cache(None)
def face(key):
    names = {"serif": "STIXGeneral", "heavy": "STIXGeneralBol", "italic": "STIXGeneralItalic",
             "sans": "DejaVuSans", "bold": "DejaVuSans-Bold", "mono": "DejaVuSansMono"}
    name = names[key] + ".ttf"
    path = Path(matplotlib.get_data_path()) / "fonts" / "ttf" / name
    return sk.Typeface.MakeFromFile(str(path))


@lru_cache(None)
def font(size, key="sans"):
    f = sk.Font(face(key), size)
    f.setSubpixel(True)
    f.setHinting(sk.FontHinting.kNone)
    f.setEdging(sk.Font.Edging.kAntiAlias)
    return f


def width(s, size, key):
    return font(size, key).measureText(s)


def text(c, x, y, s, size=23, color=INK, key="sans", align="left", limit=None, opacity=1):
    f = font(size, key)
    length = f.measureText(s)
    if limit and length > limit:
        f = font(round(size*limit/length, 1), key)
        length = f.measureText(s)
    x -= {"left": 0, "center": .5, "right": 1}[align]*length
    c.drawString(s, float(x), float(y), f, pen(color, a=opacity))


def line(c, a, b, color=GRID, w=2, opacity=1., dash=None):
    c.drawLine(*a, *b, pen(color, w, opacity, dash))


def rect(c, x, y, w, h, color, alpha=1., radius=0):
    p = pen(color, a=alpha) if isinstance(color, str) else color
    c.drawRoundRect(sk.Rect.MakeXYWH(x,y,w,h), radius, radius, p)


def disk(c, x, y, r, color, w=0, alpha=1):
    c.drawCircle(x, y, r, pen(color,w,alpha) if isinstance(color, str) else color)


def mark(c, x, y, color, shape=0, r=7.5, border=PAPER):
    for rr, cc in [(r+2.5, border), (r, color)]:
        if shape == 1:
            polygon(c, [(x,y-rr*1.22),(x+rr*1.18,y+rr*.85),(x-rr*1.18,y+rr*.85)], cc)
        elif shape == 2:
            rect(c, x-rr, y-rr, rr*2, rr*2, cc, 1., 1)
        else:
            disk(c, x, y, rr, cc)


def polygon(c, points, color, a=1.):
    path = sk.Path()
    path.addPoly(points, True)
    c.drawPath(path, pen(color,a=a) if isinstance(color,str) else color)


def path(c, points, color, w=3, a=1., dash=None):
    if len(points) < 2:
        return
    p = sk.Path()
    p.addPoly(points, False)
    c.drawPath(p, pen(color,w,a,dash))


def gradient(p1, p2, colors, stops=None):
    return sk.Paint(Shader=sk.GradientShader.MakeLinear([p1,p2], [col(s) for s in colors], stops),
                    AntiAlias=True)


def radial(x, y, r, colors, stops=None):
    return sk.Paint(Shader=sk.GradientShader.MakeRadial((x,y),r,[col(s) for s in colors],stops),
                    AntiAlias=True)


def arc(c, x, y, radius, start, end, color, w=3, a=1.):
    box = sk.Rect.MakeXYWH(x-radius, y-radius, radius*2, radius*2)
    c.drawArc(box, np.degrees(start), np.degrees(end-start), False, pen(color,w,a))


def arrow(c, xy, angle, length, color):
    x,y = xy
    p = [(x,y)]
    for sign in (-1,1):
        b = angle + sign*.44
        p.append((x-length*cos(b), y-length*sin(b)))
    polygon(c,p,color)


def number(x, digits=3, signed=False):
    if abs(x) < .5*10**(-digits):
        x = 0
    return (f"{x:+.{digits}f}" if signed else f"{x:.{digits}f}").replace("-", "−")


def sup(i):
    return str(i).translate(str.maketrans("-0123456789","⁻⁰¹²³⁴⁵⁶⁷⁸⁹"))


def exponent(x):
    if x == 0:
        return "0"
    base, power = f"{x:.2e}".split("e")
    return base + " × 10" + sup(int(power))


def smooth(t):
    s = max(0, min(1, t))
    return s*s*(3-2*s)


def blend(c, fraction, first, second):
    if fraction < 1:
        first()
    if fraction > 0:
        if fraction < 1:
            c.saveLayerAlpha(None, round(255 * fraction))
        second()
        if fraction < 1:
            c.restore()


def pointvalues(t, series, clock):
    # Piecewise linear display interpolation, no rescaling of the state.
    i = int(np.clip(np.searchsorted(t,clock), 1, len(t)-1))
    f = (clock-t[i-1])/(t[i]-t[i-1])
    return series[...,i-1]*(1-f) + series[...,i]*f


class Plot:
    def __init__(self, box, xr, yr, night=False):
        self.l,self.u,self.r,self.b = box
        self.x0,self.x1 = xr
        self.y0,self.y1 = yr
        self.night = night

    def X(self,x):
        return self.l + (x-self.x0)*(self.r-self.l)/(self.x1-self.x0)

    def Y(self,y):
        return self.b - (y-self.y0)*(self.b-self.u)/(self.y1-self.y0)

    def pt(self,x,y):
        return (self.X(x),self.Y(y))

    def grid(self,c,xt,yt,xlabel="",yformat=None,xformat=None,size=21):
        ink = LIGHT if self.night else SLATE
        grid = FAINT if self.night else GRID
        for v in xt:
            x = self.X(v)
            line(c,(x,self.u),(x,self.b),grid,1.3)
            label = xformat(v) if xformat else f"{v:g}".replace("-","−")
            text(c,x,self.b+32,label,size,ink,align="center")
        for v in yt:
            y = self.Y(v)
            line(c,(self.l,y),(self.r,y),grid,1.3)
            label = yformat(v) if yformat else f"{v:g}".replace("-","−")
            text(c,self.l-16,y+7,label,size,ink,align="right")
        line(c,(self.l,self.b),(self.r,self.b),ink,1.5,.65)
        line(c,(self.l,self.b),(self.l,self.u),ink,1.5,.65)
        if xlabel:
            text(c,self.r+22,self.b+7,xlabel,25,ink,"italic" if len(xlabel)==1 else "sans")

    def clip(self,c):
        c.save()
        c.clipRect(sk.Rect.MakeLTRB(self.l-1,self.u-1,self.r+1,self.b+1))

    def plot(self,c,x,y,color,w=4,alpha=1.,dash=None):
        self.clip(c)
        points = list(zip(self.X(np.asarray(x)).tolist(),self.Y(np.asarray(y)).tolist()))
        path(c,points,color,w,alpha,dash)
        c.restore()

    def cursor(self,c,x):
        if self.x0 <= x <= self.x1:
            line(c,(self.X(x),self.u),(self.X(x),self.b),LIGHT if self.night else SLATE,1.6,.8,(4,6))

    def trace(self,c,t,q,clock,i=0,color=None,style="law",alpha=1.,r=6.,shape=0,w=4.2):
        color = color or (NIGHT if self.night else RGB)[i]
        dash = STYLES[i] if style=="law" else style
        stop = min(self.x1,clock)
        y = pointvalues(t,q,stop)
        j = np.searchsorted(t,stop)
        skip = max(1,int(len(t)*(self.x1-self.x0)/t[-1]/840))
        self.plot(c,np.append(t[:j:skip],stop),np.append(q[:j:skip],y),color,w,alpha,dash)
        if r and clock <= self.x1 and self.y0 <= y <= self.y1:
            mark(c,self.X(stop),self.Y(y),color,shape,r,DARK if self.night else PAPER)


def heading(c,y,title,tag=""):
    text(c,931,y,title,34,INK,"heavy")
    text(c,1843,y,tag,22,SLATE,"sans","right",limit=490)


def legend(c,labels,colors,ys=141,x1=931,x2=1846,styles=STYLES):
    widths=[width(s,23,"sans")+78 for s in labels]
    gap=(x2-x1-sum(widths))/max(len(labels)-1,1)
    x=x1
    for i,(s,color) in enumerate(zip(labels,colors)):
        line(c,(x,ys-7),(x+55,ys-7),color,4.5,dash=styles[i])
        text(c,x+70,ys,s,23,INK)
        x+=widths[i]+gap


def background(c,section,title,subtitle,right,labels,colors,styles=STYLES):
    c.clear(col(PAPER))
    rect(c,0,0,860,1080,radial(430,503,720,["1B3C53","102B40","091D30"]))
    rect(c,55,48,42,5,ICE)
    text(c,114,57,section.upper(),21,LIGHT,"bold")
    text(c,54,132,title,65,WHITE,"heavy",limit=760)
    text(c,57,180,subtitle,27,LIGHT,"sans",limit=751)
    text(c,931,83,right,49,INK,"heavy",limit=914)
    legend(c,labels,colors,styles=styles)
    line(c,(931,179),(1845,179),GRID,2)


def footer(c,t,duration,note,quantity="t",tail=None):
    line(c,(57,954),(803,954),FAINT,2)
    text(c,56,1008,"H. Leyva   /   J. F. Espinoza",23,LIGHT)
    text(c,56,1042,"Control Lyapunov functions",21,LIGHT)
    text(c,800,1015,quantity+" = "+number(t,3 if quantity!="t" else 2),34,WHITE,"mono","right")
    text(c,800,1045,tail or "MODEL TIME",17,LIGHT,"bold","right")
    line(c,(931,954),(1845,954),GRID,2)
    if isinstance(note,str):
        note=(note,)
    for j,s in enumerate(note):
        text(c,932,1004+36*j,s,25,INK,"sans",limit=915)
    rect(c,0,1072,1920,8,"B2C7D1")
    rect(c,0,1072,1920*min(1,max(0,t/duration)),8,BLUE)
