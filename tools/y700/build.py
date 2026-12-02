# SPDX-License-Identifier: GPL-2.0-or-later
from pathlib import Path
import base64, io, json
from PIL import Image, ImageDraw
import numpy as np
from caps import keycap, lcd_surround

P=Path(__file__).resolve().parent
measurements=json.loads((P/'measurements.json').read_text())
front=measurements['front']
ref_px_per_mm=measurements['reference_pixels_per_mm']
tablet_px_per_mm=measurements['tablet_pixels_per_mm']
def uri(image,fmt='PNG'):
    stream=io.BytesIO(); image.save(stream,fmt,**({'quality':92} if fmt=='JPEG' else {}))
    return 'data:image/'+fmt.lower()+';base64,'+base64.b64encode(stream.getvalue()).decode()

imgs={name:uri(keycap(name,front[name])) for name in front if name!='well'}
def demo_screen(width, height, lower=False):
    """Original geometric artwork marking the live display areas in the preview."""
    y,x=np.mgrid[:height,:width]
    nx,ny=x/width,y/height
    glow=np.maximum(0,1-1.4*np.hypot(nx-.75,ny-.28))
    rgb=np.stack((12+17*glow,23+53*glow,30+66*glow),axis=-1)
    image=Image.fromarray(rgb.astype(np.uint8))
    draw=ImageDraw.Draw(image)
    color=(47,79,89) if lower else (59,104,108)
    if lower:
        for gx in range(24,width,24):
            for gy in range(24,height,24):
                draw.ellipse((gx-1,gy-1,gx+1,gy+1),fill=color)
    else:
        for radius in range(72,320,23):
            cx,cy=width*.75,height*.61
            draw.ellipse((cx-radius,cy-radius,cx+radius,cy+radius),outline=color,width=1)
    return image

screens={'top':uri(demo_screen(720,432)), 'lower':uri(demo_screen(480,360,lower=True))}
rng=np.random.default_rng(320)
grain=Image.fromarray(rng.normal(128,32,(144,144)).clip(0,255).astype(np.uint8))
# Separate deterministic noise gives shoulder caps their own matte finish.
cap_grain=Image.fromarray(rng.normal(128,18,(60,60)).clip(0,255).astype(np.uint8))

def deck_relief(physical=False):
    # Light a rounded plateau. The ramp has zero slope at both ends, so the
    # outer pixels blend into the same continuous matte material as the grips.
    width,height=(860,888) if physical else (944,882)
    y,x=np.mgrid[:height,:width]
    radius=78
    # The full-size layout has narrower side slopes and a broad lower palm
    # rest. End both side slopes before the active display aperture.
    side_run=22 if physical else 60
    vertical_run=np.where(y<height/2,48,60) if physical else 60
    dx=radius-np.minimum(x+.5,width-.5-x)*60/side_run
    dy=radius-np.minimum(y+.5,height-.5-y)*60/vertical_run
    distance=np.hypot(np.maximum(dx,0),np.maximum(dy,0))+np.minimum(np.maximum(dx,dy),0)-radius
    t=np.clip(-distance/60,0,1)
    lift=t**3*(10+t*(-15+6*t))
    slope_y,slope_x=np.gradient((8.5 if physical else 19)*lift)
    light=(.46*slope_x+.50*slope_y+.74)/np.sqrt(1+slope_x**2+slope_y**2)
    # Encode the lighting only. The underlying graphite grain shows through.
    # Ambient fill keeps the shaded flank graphite-colored at its steepest point.
    diffuse=light-.74
    delta=np.where(diffuse<0,62,84)*diffuse+(11-3*y/height)*lift
    color=np.where(delta>=0,255,0).astype(np.uint8)
    alpha=np.clip(np.where(delta>=0,delta/189,-delta/66)*255,0,255).round().astype(np.uint8)
    return Image.fromarray(np.dstack((color,color,color,alpha)))

groups={}
face_keys=('a','b','x','y')
cluster_x=sum(front[name]['x'] for name in face_keys)/4
cluster_y=sum(front[name]['y'] for name in face_keys)/4
for physical in (False,True):
    unit=tablet_px_per_mm/ref_px_per_mm if physical else 816/292
    mode='physical' if physical else 'proportional'
    g={}
    def add(name,x,y,w,h,kind):
        g[name]=dict(x=round(x,3),y=round(y,3),w=round(w,3),h=round(h,3),kind=kind)
    for name,v in front.items():
        if name=='well':continue
        rx,ry,w,h=(v[a] for a in ('x','y','w','h'))
        if physical and name in face_keys:
            rx=cluster_x+.92*(rx-cluster_x)
            ry=cluster_y+.92*(ry-cluster_y)
            w*=.92
            h*=.92
        if not physical:
            x=392+(rx-482)*unit;y=1256+(ry-366)*unit
        elif name=='home':
            x=800;y=1868+(ry-585)*unit
        elif name in ('stick','dpad'):
            x=198+(rx-front['stick']['x'])*unit;y=1388+(ry-front['stick']['y'])*unit
        else:
            x=1393+(rx-front['x']['x'])*unit;y=1388+(ry-front['x']['y'])*unit
        # Preserve the offset that keeps the right-hand inputs clear of the deck.
        if name in face_keys or (physical and name in ('c','start','select')):
            x+=20
        add(name,x,y,w*unit,h*unit,'stick' if name=='stick' else name if name in ('c','dpad','home') else 'face')
    g['stick']['well']=front['well']['w']*unit
    # Two equal keys on either side share the top edge with the panel seam.
    shoulder_width,shoulder_height=256,76
    for name,left in (('l',0),('zl',shoulder_width),('zr',1600-2*shoulder_width),('r',1600-shoulder_width)):
        add(name,left+shoulder_width/2,1086+shoulder_height/2,shoulder_width,shoulder_height,'shoulder')
    groups[mode]=g
html=(P/'template.html').read_text()
for key,value in {'IMAGES':imgs,'GROUPS':groups,'TOP':screens['top'], 'LOWER':screens['lower'], 'GRAIN':uri(grain),'CAP_GRAIN':uri(cap_grain),'DECK':uri(deck_relief()),'PHYSICAL_DECK':uri(deck_relief(True)),'SURROUND':uri(lcd_surround()),'SHORTCUT_CAP':uri(keycap('x',front['x'],marked=False))}.items():
    html=html.replace('%%'+key+'%%',value if isinstance(value,str) else json.dumps(value,separators=(',',':')))
if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description='Generate a self-contained Graphite preview.')
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    args.output.write_text(html,encoding='utf-8')
