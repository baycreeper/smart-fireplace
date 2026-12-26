"""Compact, pin-down XIAO ESP32-C6 and single relay housing.
Open the STEP in Fusion or run this source with Python and CadQuery 2.7.
All lengths in mm. Run from a writable folder. Outputs go beside this script.
The model is for indoor low-voltage prototypes away from appliance heat.
"""
from pathlib import Path
import cadquery as cq
from cadquery import exporters
OUT = Path(__file__).resolve().parent

# Primary sizing parameters. Widen at the relay side, keeping the USB at Y = 13.
length, width, height = 92., 50., 38.
corner, wall, floor, lid_thick = 5.4, 2.4, 2.4, 2.6
inset, boss_r, pilot, bore = 5.4, 4., 2.6, 3.5
lip_gap, lip_thick, lip_depth = .35, 1.2, 1.8
stand_clear, tape = 25., 1.
usb_d, usb_y, usb_above_pcb = 5.8, 13., 3.
out_w, out_h, out_z = 7.6, 4.4, 13.
relay_y, out_y = width-14.5, width-15.6
relay_x, xiao_x = length/2, length/2+12.
relay_rail_z, rail_offset = 6.4, 6.8
top = height-lid_thick
board_z = floor + stand_clear
usb_z = board_z + usb_above_pcb
mounts = [(x,y) for x in (inset,length-inset) for y in (inset,width-inset)]
assert length >= 92 and width >= 50
assert top-usb_z >= 4.8 and usb_d <= 6.4
assert stand_clear > 17 and pilot < bore

def block(x,y,z,X,Y,Z):
    return cq.Workplane('XY').box(X-x,Y-y,Z-z,centered=False).translate((x,y,z))

def oblong(x,y,z,X,Y,Z,r):
    return block(x,y,z,X,Y,Z).edges('|Z').fillet(r)

def outline(m,z,h):
    return oblong(m,m,z,length-m,width-m,h,max(.6,corner-m))

def rod(x,y,z,r,h):
    return cq.Workplane('XY',origin=(x,y,z)).circle(r).extrude(h)

def across(x,y,z,r,d):
    return cq.Workplane('YZ',origin=(x,y,z)).circle(r).extrude(d)

def funnel(x,y,z,r1,r2,h):
    return cq.Solid.makeCone(r1,r2,h,cq.Vector(x,y,z),cq.Vector(0,0,1))

def cleat(x,y,z,span):
    """Internal tension anchor. Thread the tie across Y. No open floor slots."""
    solid = oblong(x-3.8,y-span/2,floor-.1,x+3.8,y+span/2,z,.8)
    slot = block(x-1.9,y-span/2-1,z-4.2,x+1.9,y+span/2+1,z-2.)
    return solid.cut(slot).faces('>Z').edges().chamfer(.35)

def relay_rail(y):
    r = oblong(relay_x-21,y-1.25,floor-.1,relay_x+21,y+1.25,relay_rail_z,.8)
    for off in [-15,-7,1,9,17]:
        x=relay_x+off
        r=r.cut(block(x-1.9,y-2,floor-.4,x+1.9,y+2,floor+2.))
    return r

def bottom():
    b=outline(0,0,top).faces('<Z').edges().chamfer(.8).faces('>Z').edges().chamfer(.28)
    b=b.cut(outline(wall,floor,top+1.))
    for x,y in mounts:
        b=b.union(rod(x,y,floor-.1,boss_r,top-floor+.1))
        b=b.cut(rod(x,y,top-10,pilot/2,11)).cut(funnel(x,y,top-.5,pilot/2,pilot/2+.6,.6))
    # Drop the USB cord into this open cradle before closing the cover.
    r=usb_d/2
    b=b.cut(across(-1,usb_y,usb_z,r,wall+2))
    b=b.cut(block(-1,usb_y-r,usb_z,wall+1,usb_y+r,top+1))
    # Low-voltage wire exit, short bridge between two rounded ends.
    end=out_h/2
    a=(out_w-out_h)/2
    for d in (-a,a):
        b=b.cut(across(length-wall-1,out_y+d,out_z,end,wall+2))
    b=b.cut(block(length-wall-1,out_y-a,out_z-end,length+1,out_y+a,out_z+end))
    for y in (relay_y-rail_offset,relay_y+rail_offset):
        b=b.union(relay_rail(y))
    # A narrow table fits between the two rows of 2.54 mm jumper housings.
    table=oblong(xiao_x-7,usb_y-4.6,floor-.1,xiao_x+7,usb_y+4.6,board_z-tape,1.2)
    # Access through the table for routing wires between the two sides.
    table=table.cut(block(xiao_x-3,usb_y-6,floor-.3,xiao_x+3,usb_y+6,floor+10))
    b=b.union(table)
    b=b.union(cleat(11.6,usb_y,usb_z-2.2,6.4))
    b=b.union(cleat(length-6.2,out_y,out_z-2.0,7.4))
    return b.clean()

def cover():
    c=outline(0,top,height).faces('>Z').edges().chamfer(.65).faces('<Z').edges().chamfer(.28)
    for x,y in mounts:
        c=c.cut(rod(x,y,top-1,bore/2,lid_thick+2))
        # 90 degree conical recess. Opening diameter 6.6 mm.
        dep=(6.6-bore)*.5
        c=c.cut(funnel(x,y,height-dep,bore/2,3.4,dep+.1))
    m=wall+lip_gap
    lip=outline(m,top-lip_depth,top+.1).cut(outline(m+lip_thick,top-lip_depth-.1,top+.2))
    for x,y in mounts:
        lip=lip.cut(rod(x,y,top-3,boss_r+.55,4))
    lip=lip.cut(block(-1,usb_y-4.9,top-3,wall+2,usb_y+4.9,top+.3))
    # Two-stage plug closes the drop-in slot above the cable.
    r=usb_d/2
    tongue=block(.28,usb_y-r+lip_gap,usb_z+.1,m+.2,usb_y+r-lip_gap,top+.1)
    flap=block(m,usb_y-4.1,usb_z+.15,m+1.2,usb_y+4.1,top+.1)
    tongue=tongue.union(flap).cut(across(-1,usb_y,usb_z,r+.15,wall+4))
    tongue=tongue.cut(rod(inset,inset,usb_z-1,boss_r+.55,height-usb_z+1))
    return c.union(lip).union(tongue).clean()

def export(b,c):
    for name,part in [('Base',b),('Lid',c)]:
        assert part.val().isValid() and len(part.solids().vals())==1, name
        print(name, 'solid volume in mm^3', round(part.val().Volume(),1),flush=True)
    common=b.val().intersect(c.val()).Volume()
    assert common<1e-5, 'Check lid clearance'
    assembly=cq.Assembly(name='XIAO Compact')
    assembly.add(b,name='Base',color=cq.Color(.21,.27,.31))
    assembly.add(c,name='Lid',color=cq.Color(.38,.48,.54))
    assembly.export(str(OUT/'XIAO-Compact.step'))
    flat=c.rotate((0,0,0),(1,0,0),180).translate((0,width,height))
    for name,part in [('Base',b),('Lid',flat)]:
        part.val().exportStl(str(OUT/('XIAO-'+name+'.stl')), tolerance=.012, angularTolerance=.08,relative=False)
    print("Both parts in print orientation. Assembled size", length,width,height)

if __name__=='__main__':
    export(bottom(),cover())
