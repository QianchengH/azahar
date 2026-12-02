# SPDX-License-Identifier: GPL-2.0-or-later
"""Rasterize the approved XL preview into native shell and input sprites.

Pass the self-contained preview, a scratch directory, and 'prepare' or 'apply'.
The prepare step emits two HTML files for Chromium screenshots (1600 by 2560).
"""
import base64
from io import BytesIO
import json
import re
import sys
from pathlib import Path

preview, scratch = map(Path, sys.argv[1:3])
root = Path(__file__).resolve().parents[2]
res = root / 'src/android/app/src/main/res/drawable-nodpi'
overlay = root / 'src/android/app/src/main/java/org/citra/citra_emu/overlay'
html = preview.read_text()
controls = json.loads(re.search(r',groups=(\{[^\n]+\});', html).group(1))['physical']
screens = {'top': [80,108,1445,867], 'bottom': [392,1256,816,612]}
sprites = []
boxes = {}
stamps = []
column = row = row_height = 0
buttons = {'a':'BUTTON_A','b':'BUTTON_B','x':'BUTTON_X','y':'BUTTON_Y','l':'TRIGGER_L','r':'TRIGGER_R','zl':'BUTTON_ZL','zr':'BUTTON_ZR','start':'BUTTON_START','select':'BUTTON_SELECT','home':'BUTTON_HOME'}
for key, g in controls.items():
    hit_scale = 1 if g['kind']=='shoulder' else 1.12
    w, h = g.get('well', g['w'] * hit_scale), g.get('well', g['h'] * hit_scale)
    left, top = round(g['x']-w/2), round(g['y']-h/2)
    width, height = round(g['x']+w/2)-left, round(g['y']+h/2)-top
    boxes[key] = [left, top, width, height]
    if key in ('stick','c'):
        variants = [('ring',0,0), ('up',0,0), ('down',0,0)]
    elif key == 'dpad':
        variants = [(str(mask),x,y) for mask,x,y in [(mask,int(bool(mask&2))-int(bool(mask&8)),int(bool(mask&4))-int(bool(mask&1))) for mask in (0,1,2,3,4,6,8,9,12)]]
    else:
        variants = [('up',0,0), ('down',0,0)]
    for variant,x,y in variants:
        if column+width>1600:
            column,row,row_height=0,row+row_height+8,0
        assert row+height<=2560
        name=f'graphite_{key}_{variant}'
        sprites.append((name,column,row,width,height))
        stamps.append([key,variant,x,y,column,row,width,height])
        column+=width+8
        row_height=max(row_height,height)

if sys.argv[3]=='prepare':
    scratch.mkdir(parents=True,exist_ok=True)
    base_style='''.quick-key,.quick-pop{display:none!important}html,body,main{margin:0;padding:0;background:transparent;color-scheme:light;width:1600px;height:2560px;overflow:hidden}main{display:block;max-width:none}section{display:none}.stage,.frame{margin:0;width:1600px;height:2560px;max-height:none}.stage{background:transparent}.cap{transition:none}'''
    def page(name, css, js):
        rendered=html.replace('</head>','<style>'+base_style+css+'</style></head>')
        (scratch/(name+'.html')).write_text(rendered.replace('</body>','<script>selectMode("physical");'+js+'</script></body>'))
    page('shell','.control{visibility:hidden}.glass{visibility:hidden}.lens{visibility:visible}','')
    # Keep game artwork out of the native shell. Draw the screen-edge shadows using blank elements.
    shell=scratch/'shell.html'
    shell.write_text(shell.read_text().replace('</body>', '''<script>for(const screen of document.querySelectorAll('.glass')){const hole=document.createElement('div');hole.className=screen.className;hole.style.visibility='visible';screen.replaceWith(hole);}</script></body>'''))
    page('atlas','.frame,.stage{background:transparent!important}.frame::before,.lens,.glass,.lower-recess,.touch-deck,.print,.seam,.touch{display:none!important}', '''
        for(const [id,variant,x,y,left,top,w,h] of STAMPS){
            active.clear();
            if(variant==='down'||(id==='dpad'&&variant!=='0'))active.set(1,{id,x,y});
            render();
            const clone=views[id].node.cloneNode(true);
            if(id==='stick'||id==='c'){
                if(variant==='ring')clone.querySelector('.cap').remove();
                else clone.querySelectorAll('.well,.seat').forEach(el=>el.remove());
            }
            Object.assign(clone.style,{left:left+'px',top:top+'px',width:w+'px',height:h+'px'});
            frame.append(clone);
        }
        Object.values(views).forEach(({node})=>node.remove());
    '''.replace('STAMPS',json.dumps(stamps)))
elif sys.argv[3]=='apply':
    from PIL import Image, ImageDraw
    shell=Image.open(scratch/'shell.png').convert('RGBA')
    atlas=Image.open(scratch/'atlas.png').convert('RGBA')
    assert shell.size==atlas.size==(1600,2560)
    assert shell.getpixel((20,20))[3]==255 and atlas.getpixel((1599,2559))[3]==0
    for x,y,w,h in screens.values():
        ImageDraw.Draw(shell).rectangle((x,y,x+w-1,y+h-1),fill=(0,0,0,0))
    # Restore only the translucent inner-wall shadow into the live touchscreen.
    # This keeps the game image and the touch coordinate origin independent of the artwork.
    src=re.search(r'<img class="lower-recess" src="data:image/png;base64,([^"]+)"',html).group(1)
    surround=Image.open(BytesIO(base64.b64decode(src))).convert('RGBA')
    x,y,w,h=screens['bottom']
    px,py=(surround.width-w)//2,(surround.height-h)//2
    shadow=surround.crop((px,py,px+w,py+h))
    # The four rounded corners include an opaque gasket outside the curved glass.
    assert shadow.getchannel('A').crop((14,14,w-14,h-14)).getextrema()==(0,0)
    shell.paste(shadow,(x,y))
    shell.save(res/'graphite_shell.png', optimize=True)
    blank_cap = re.search(r'\.quick-key \.face\{[^}]*?url\("data:image/png;base64,([^"]+)"\)', html).group(1)
    (res/'graphite_shortcut_cap.png').write_bytes(base64.b64decode(blank_cap))
    for name,x,y,w,h in sprites:
        sprite=atlas.crop((x,y,x+w,y+h))
        assert sprite.getchannel('A').getextrema()[1]>230,name
        sprite.save(res/(name+'.png'),optimize=True)
    data={'viewport':[1600,2560],'screens':screens,'controls':controls}
    (root/'tools/y700/layout.json').write_text(json.dumps(data,indent=2)+'\n')
    def bounds(key):
        return 'Bounds('+', '.join(map(str,boxes[key]))+')'
    specs=[]
    for key,button in buttons.items():
        code='ButtonType.'+button if button else 'VISUAL_ONLY'
        specs.append(f'        Button({code}, {bounds(key)}, R.drawable.graphite_{key}_up, R.drawable.graphite_{key}_down)')
    geometry='''// Licensed under GPLv2 or any later version.
// Generated by tools/y700/export_xl.py.
package org.citra.citra_emu.overlay

import org.citra.citra_emu.NativeLibrary.ButtonType
import org.citra.citra_emu.R

internal object Y700Geometry {
    const val WIDTH = 1600
    const val HEIGHT = 2560
    const val VISUAL_ONLY = -1
    data class Bounds(val x: Int, val y: Int, val width: Int, val height: Int)
    data class Button(val id: Int, val bounds: Bounds, val normal: Int, val pressed: Int)
'''
    for key in ['stick','c','dpad']:
        geometry+=f'    val {key} = {bounds(key)}\n'
    geometry+='    val buttons = listOf(\n'+',\n'.join(specs)+'\n    )\n}\n'
    (overlay/'Y700Geometry.kt').write_text(geometry)
    header=root/'src/core/frontend/y700_layout_data.h'
    header.write_text(re.sub(r'(Aperture Top)\{[^}]+\}',r'\1{'+', '.join(map(str,screens['top']))+'}',header.read_text()))
else:
    raise SystemExit('Expected prepare or apply')
