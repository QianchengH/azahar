# SPDX-License-Identifier: GPL-2.0-or-later
"""Parametric graphite controls and the lower LCD's recessed surround."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont

def rounded_distance(x,y,hx,hy,radius):
    dx,dy=np.abs(x)-hx+radius,np.abs(y)-hy+radius
    return np.hypot(np.maximum(dx,0),np.maximum(dy,0))+np.minimum(np.maximum(dx,dy),0)-radius

def ease(t):
    u=np.clip(t,0,1)
    return u*u*(3-2*u)

def keycap(name,shape,marked=True):
    # Four samples per native design pixel. Manufacture the profile before applying engraved details.
    w=round(shape['w']*16);h=round(shape['h']*16)
    y,x=np.mgrid[:h,:w].astype(float)
    x=(x+.5-w/2)/(h/2);y=(y+.5-h/2)/(h/2)
    r=np.hypot(x,y)
    if name=='home':
        d=rounded_distance(x,y,w/h-.009,.99,.86)
    elif name=='dpad':
        arm=shape['arm']/shape['w']
        horizontal=rounded_distance(x,y,.994,arm,.059)
        vertical=rounded_distance(x,y,arm,.994,.059)
        d=np.minimum(horizontal,vertical)-.045*np.maximum(1-np.abs(horizontal-vertical)/.18,0)**2
    else:
        d=r-.993
    bevel=ease(-d/(.12 if name=='stick' else .115))
    top=.094*bevel
    base=65
    if name=='stick':
        top+=.105*ease((r-.29)/.53)*bevel
        base=110
    elif name=='c':
        top+=.15*(1-np.minimum(r,1)**2)*bevel
        base=130
    elif name=='dpad':
        top+=.055*np.minimum(r,1)**1.8*bevel
        base=55
    else:
        top+=.055*(1-np.minimum(r,1)**2)*bevel
        base=62 if name in ('start','select','home') else 70
    sy,sx=np.gradient(top,2/h)
    diffuse=(.56*sx+.56*sy+.65)/np.sqrt(1+sx*sx+sy*sy)
    light=base+74*(diffuse-.65)+8*bevel-4*x-5*y
    if name=='c':
        light+=1.5*np.sin((x+y)*144)*np.sin((x-y)*144)
    rng=np.random.default_rng(19+sum(map(ord,name)))
    # Fine matte grain follows the surface and stays finer than letters and bevels.
    light+=rng.normal(0,2 if name=='stick' else 1.8,light.shape)
    rgb=np.stack((light-2,light,light+3),axis=-1)
    alpha=np.clip(.5-d*h/2,0,1)
    cap=Image.fromarray(np.dstack((np.uint8(np.clip(rgb,0,255)),np.uint8(np.rint(255*alpha)))))
    draw=ImageDraw.Draw(cap)
    if marked and name in ('a','b','x','y'):
        inks={'a':(218,123,130),'b':(210,186,99),'x':(108,168,210),'y':(110,178,148)}
        font=ImageFont.load_default(size=round(h*.55))
        glyph=name.upper();l,t,rr,b=font.getbbox(glyph)
        pen=((w-l-rr)/2,(h-t-b)/2)
        draw.text((pen[0],pen[1]-h*.009),glyph,fill=(41,43,45),font=font)
        draw.text(pen,glyph,fill=inks[name],font=font)
    elif name=='dpad':
        for vx,vy in ((0,-1),(0,1),(-1,0),(1,0)):
            cx=(.5+.328*vx)*w;cy=(.5+.328*vy)*h
            a,b=(w*.066,h*.009) if vx else (w*.009,h*.066)
            draw.rounded_rectangle((cx-a,cy-b,cx+a,cy+b+h*.008),radius=h*.007,fill=(107,111,112))
            draw.rounded_rectangle((cx-a,cy-b,cx+a,cy+b),radius=h*.007,fill=(33,35,37))
    elif name=='home':
        path=[(.323,.49),(.5,.24),(.677,.49),(.643,.49),(.643,.733),(.53,.733),(.53,.58),(.466,.58),(.466,.733),(.357,.733),(.357,.49),(.323,.49)]
        pts=[(int(px*w),int(py*h)) for px,py in path]
        draw.line([(px,py+h*.015) for px,py in pts],fill=(120,124,124),width=round(.044*h),joint='curve')
        draw.line(pts,fill=(35,38,40),width=round(.044*h),joint='curve')
    # Two times the physical presentation resolution is sufficient for full-size and pressed states.
    return cap.resize((round(w/2),round(h/2)),Image.Resampling.LANCZOS)

def lcd_surround():
    # Unlike the convex deck, the top and left inside walls face away from the light.
    w,h,pad=816,612,18
    y,x=np.mgrid[:h+2*pad,:w+2*pad]
    xx=x+.5-(w/2+pad);yy=y+.5-(h/2+pad)
    d=rounded_distance(xx,yy,w/2,h/2,4)
    t=np.clip(d/16,0,1)
    depth=12*ease(t)
    sy,sx=np.gradient(depth)
    lighting=(.47*sx+.55*sy+.76)/np.sqrt(1+sx*sx+sy*sy)
    # At the outside the wall dissolves into the underlying deck. At the inside
    # the gasket is charcoal. The panel casts a transparent shadow onto the LCD.
    grey=42+61*(lighting-.76)+31*t
    wall=np.clip(ease((16-d)/5),0,1)
    wall_rgb=np.stack((grey-1,grey+1,grey+3),axis=-1)
    inside=d<=0
    left_or_top=np.minimum(x+.5-pad,y+.5-pad)
    right_or_bottom=np.minimum(w+pad-x-.5,h+pad-y-.5)
    soft=np.maximum(.33*np.exp(-np.maximum(left_or_top,0)/2.8),.16*np.exp(-np.maximum(right_or_bottom,0)/1.5))
    soft=np.where(d < -12,0,soft)
    alpha=np.where(inside,soft,wall)
    rgb=np.where(inside[...,None],np.array([5,7,10]),wall_rgb)
    return Image.fromarray(np.uint8(np.clip(np.dstack((rgb,alpha*255)),0,255)))
