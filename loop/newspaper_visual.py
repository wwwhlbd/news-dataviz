"""Editable layouts for manually source-checked newspaper graphics."""
from collections import defaultdict
import math

from loop.container_chart import HEART, _curve, clip_fill
from loop.models import ElementSpec, PageSpec, Scale


INK, BLUE, ICE, WHITE = "253844", "396483", "EAF5FA", "FFFFFF"
GOLD, ORANGE, PINK, RUBY = "F2C653", "DA8B46", "ED8A84", "AB304B"
TEAL, NAVY = "8CBEC0", "234673"


def polar(x, y, radius, angle):
    return x + radius * math.cos(math.radians(angle)), y + radius * math.sin(math.radians(angle))


def arc(x, y, radius, start, end):
    count = max(2, math.ceil(abs(end - start) / 5))
    return [polar(x, y, radius, start + (end - start) * i / count) for i in range(count + 1)]


def groups(points):
    result = defaultdict(list)
    for point in points:
        result[point["series"]].append(point)
    return result.items()


class Figure:
    def __init__(self, width, height, title, background=WHITE, *, title_color=INK, note=""):
        self.width, self.height = width, height
        self.elements = []
        self.rect("background", 0, 0, width, height, background)
        self.text("title", title, .25, .14, width - .5, .38, 20, title_color, bold=True)
        if note:
            self.text("note", note, .25, .57, width - .5, .24, 11, title_color)

    def rect(self, name, x, y, w, h, color, point=None):
        self.elements.append(ElementSpec(name, "rect", "mark", x, y, w, h, color, binding=point))

    def polygon(self, name, coordinates, color, point=None):
        xs, ys = zip(*coordinates)
        x, y = min(xs), min(ys)
        w, h = max(xs) - x, max(ys) - y
        vertices = [[(a - x) / w, (b - y) / h] for a, b in coordinates]
        self.elements.append(ElementSpec(name, "polygon", "mark", x, y, w, h, color,
                                         binding=point, geometry={"vertices": vertices}))

    def ring(self, name, x, y, outer, inner, start, end, color, point=None):
        outer_path = arc(x, y, outer, start, end)
        inner_path = arc(x, y, inner, end, start) if inner else [(x, y)]
        self.polygon(name, outer_path + inner_path, color, point)

    def disc(self, name, x, y, radius, color, point=None):
        self.polygon(name, arc(x, y, radius, 0, 360), color, point)

    def line(self, name, start, end, color, weight=1.3, point=None):
        (x1, y1), (x2, y2) = sorted((start, end))
        self.elements.append(ElementSpec(name, "line", "mark", x1, min(y1,y2), x2-x1,
                                         abs(y2-y1), color, binding=point,
                                         geometry={"weight_pt": weight, "rising": y1 > y2}))

    def text(self, name, text, x, y, w, h, size=14, color=INK, *, bold=False, point=None):
        style = dict(font_pt=size, bold=bold, color=color, halo=color, halo_pt=0)
        self.elements.append(ElementSpec(name, "text", "label", x, y, w, h, text=text, binding=point,
                                         geometry={"align": "center", "chart_label": style}))

    def value(self, p, x, y, w, h=.26, size=15, color=INK):
        self.text(f"value_{p['seq']}", p["display"], x, y, w, h, size, color, bold=True, point=p)

    def label(self, p, x, y, w, h=.23, size=13, color=INK, *, wrap=False):
        category = p["label"]
        if wrap and len(category) > 6:
            split = (len(category) + 1) // 2
            category = category[:split] + "\n" + category[split:]
        self.text(f"label_{p['seq']}", category, x, y, w, h, size, color, point=p)

    def chevron(self, name, tip, angle, color, point):
        for side in (-1, 1):
            self.line(f"{name}_{side}", tip, polar(*tip, .10, angle + side * 146), color, 1.8, point)


def sun_cards(title, points):
    f = Figure(6.7, 5.2, title, "E2F1FC", title_color="325929")
    positions = ((1.15,1.77),(3.35,1.77),(5.55,1.77),(2.25,3.76),(4.45,3.76))
    for p, (x, y) in zip(points, positions, strict=True):
        i = p["seq"]
        for angle in range(180, 361, 45):
            f.line(f"ray_{i}_{angle}", polar(x,y,.42,angle), polar(x,y,.56,angle), "225D63", 2.4)
        f.disc(f"sun_outline_{i}", x, y, .36, "245B5E",p)
        f.disc(f"sun_{i}", x, y, .328, "F4AB43",p)
        f.ring(f"sun_shine_{i}",x,y,.285,.24,198,255,"F9C85B",p)
        for inset,color,role in ((0,"245B5E","edge"),(.035,"FCDEA4","face")):
            left,right=x-.69+inset,x+.69-inset
            top,bottom=y+.13+inset,y+.75-inset
            shoulder=top+.23
            contour=_curve((left,shoulder),((left,top+.08),(left+.11,top),(left+.29,top)))
            contour+=_curve((right-.29,top),((right-.11,top),(right,top+.08),(right,shoulder)))
            f.polygon(f"badge_{role}_{i}",[*contour,(right,bottom),(left,bottom)],color,p)
        f.value(p, x-.63, y+.34, 1.26, size=20)
        f.label(p, x-.63, y+.83, 1.26, size=15)
    return f


def steel_coil(title, points):
    f = Figure(8, 7.1, title, "E7EEEA", title_color=NAVY,
               note="五圈从外到内对应各年 · 单位：万吨")
    cx, cy, start = 4.53, 4.15, -90
    maximum = max(p["value"] for p in points)
    for j,color in enumerate(("356175","548193","6F9EAA","81ACB3","9BBCBF","B2CBCD")):
        f.disc(f"coil_shell_{j}",cx-.80+j*.127,cy+.10-j*.012,2.71,color)
    f.disc("coil_rim", cx, cy, 2.75, "4E7583")
    f.disc("coil_behind", cx, cy, 2.71, "F3F5F2")
    for index, p in enumerate(points):
        r = 2.68 - index * .27
        end = start + 269 * p["value"] / maximum
        f.ring(f"coil_track_{p['seq']}", cx,cy,r,r-.232,start,start+285,"D4DDDC")
        f.ring(f"mark_{p['seq']}", cx,cy,r,r-.232,start,end,
               ["243F4D","335360","476874","577988","668892"][index],p)
        year_y=1.41+index*.27
        if index==0:
            f.rect(f"coil_year_readout_{p['seq']}",3.59,year_y-.019,.90,.247,"F3F5F2",p)
        f.label(p,3.61,year_y,.87,h=.21,size=13)
        x,y=polar(cx,cy,r-.116,end)
        rail=4.64+index*.28
        f.line(f"coil_leader_{p['seq']}",(x,y),(1.50,rail),"476874",1)
        f.rect(f"coil_readout_{p['seq']}",.18,rail-.122,1.31,.244,"EDF2EE",p)
        f.value(p,.22,rail-.115,1.25,h=.23,size=13)
    f.disc("coil_opening",cx,cy,1.31,"204752")
    f.ring("coil_bore",cx,cy,1.31,1.13,68,271,"346375")
    f.ring("coil_shine",cx,cy,1.27,1.23,57,170,"9EC4C6")
    f.ring("coil_reflection",cx,cy,1.22,1.17,76,142,"69A2AE")
    return f


def steel_product(f, base, x, y, s, kind, point):
    if kind == 0:
        for side in range(2):
            a=x+side*.48*s
            f.polygon(f"{base}_{side}",[(a,y+.21*s),(a+.26*s,y),
                      (a+.68*s,y),(a+.68*s,y+.20*s),(a+.42*s,y+.41*s),(a,y+.41*s)],"3D5969",point)
            f.polygon(f"{base}_top_{side}",[(a,y+.21*s),(a+.26*s,y),
                      (a+.68*s,y),(a+.42*s,y+.21*s)],"71919A",point)
            f.rect(f"{base}_cut_{side}",a+.03*s,y+.25*s,.22*s,.12*s,"D4E0DA",point)
    elif kind == 1:
        cx,cy=x+.51*s,y+.22*s
        f.disc(base+"_side",cx-.105*s,cy+.035*s,.284*s,"7998A0",point)
        f.disc(base,cx,cy,.28*s,"3D5969",point)
        for i in (1,2,3):
            radius=.074*i*s
            f.ring(f"{base}_ring_{i}",cx,cy,radius+.009*s,radius,-78,262,"B8D0CC",point)
        f.disc(base+"_hole",cx,cy,.062*s,"BCD4CD",point)
    else:
        f.polygon(base,[(x,y+.38*s),(x+.16*s,y+.12*s),(x+.83*s,y+.12*s),
                  (x+1.02*s,y+.38*s)],"3D5969",point)
        f.polygon(base+"_face",[(x,y+.38*s),(x+1.02*s,y+.38*s),
                  (x+.98*s,y+.46*s),(x+.04*s,y+.46*s)],"2A4758",point)
        for k in range(3):
            f.line(f"{base}_{k}",(x+(.23+k*.20)*s,y+.22*s),
                   (x+(.33+k*.20)*s,y+.22*s),"A9C7C3",1.4,point)


def steel_table(title, points):
    f = Figure(9.4, 4.8, title, "E5ECE2", title_color="284957",note="数据来源：中经数据 CEIdata")
    for j, (series, rows) in enumerate(groups(points)):
        left=.28+j*3.0
        f.rect(f"group_{j}",left,.82,2.84,.43,"DAE4D6")
        f.text(f"series_{j}",series,left,.85,2.84,.34,17,bold=True)
        for k,p in enumerate(rows):
            y=1.50+k*1.01
            f.rect(f"steel_plate_{p['seq']}",left,y-.12,2.84,.79,"EFF3ED",p)
            steel_product(f,f"steel_{p['seq']}",left+.10,y+.10,1,j,p)
            f.label(p,left+1.31,y,1.43,size=14)
            f.value(p,left+1.31,y+.29,1.43,size=16)
    return f


def city_lollipops(title, points):
    f=Figure(14,4.2,title,"F0F6FB",note="指数越高表示偏好度越强 · 各组共用零基线")
    end=3.12
    for j,(series,rows) in enumerate(groups(points)):
        left=.23+4.54*j
        c=["5F9BB7","C49642","C4776A"][j]
        f.rect(f"city_{j}",left,.97,4.40,2.98,"E4EFF6" if j!=1 else "F3F2E9")
        f.text(f"series_{j}",series,left,1.08,4.4,.28,15,NAVY,bold=True)
        sky_color=["D5E5EE","E7E4D7","DCE8ED"][j]
        heights=[(.32,.63,.47,.77,.29,.56,.41),(.32,.44,.28,.54,.44,.37,.24),(.21,.34,.19,.29,.37,.20,.26)][j]
        for k,height in enumerate(heights):
            bx=left+.25+k*.57
            f.rect(f"skyline_{j}_{k}",bx,end-height,.47,height,sky_color)
            if j==2:
                roof=end-height
                f.polygon(f"roof_{j}_{k}",[(bx-.025,roof),(bx+.23,roof-.11),
                          (bx+.50,roof)],sky_color)
        f.line(f"base_{j}",(left+.18,end),(left+4.20,end),c)
        for k,p in enumerate(rows):
            x=left+.46+.87*k
            top=end-1.36*p["value"]/180
            f.line(f"mark_{p['seq']}",(x,top),(x,end),c,1.6,p)
            f.disc(f"outline_{p['seq']}",x,top,.064,c)
            f.disc(f"dot_{p['seq']}",x,top,.040,WHITE)
            f.value(p,x-.40,top-.29,.80,size=11)
            f.label(p,x-.422,3.27,.844,h=.48,size=10,wrap=True)
    return f


def data_bubbles(title, points, *, kitchen=False):
    note="圆面积按数值缩放"
    if kitchen:
        note+=" · 箭头标出下限，1倍 = 100%"
    f=Figure(8.6,5.05 if kitchen else 4.1,title,"FFF0E5" if kitchen else "F0F7FC",note=note)
    maximum=max(p["value"] for p in points)
    colors=["6CA9CA","74A3C2","7895C0","7C89B6","7B80AD"]
    for j,p in enumerate(points):
        x=(1.62+2.68*j) if kitchen else (.93+1.68*j)
        y=2.32 if kitchen else 2.75-j*.22
        r=(.87 if kitchen else .73)*math.sqrt(p["value"]/maximum)
        f.disc(f"mark_{p['seq']}",x,y,r,PINK if kitchen else colors[j],p)
        if kitchen:
            i=p["seq"]
            f.ring(f"bubble_shade_{i}",x,y,r,r*.84,16,161,"DF746F",p)
            f.disc(f"glint_{i}",x-r*.23,y-r*.27,r*.19,"F8B9A9",p)
            f.line(f"appliance_link_{i}",(x,y+r),(x,3.36),"D39E90",1.3,p)
            f.rect(f"appliance_panel_{i}",x-1.06,3.35,2.12,1.38,"FCE6D6",p)
            f.label(p,x-1.25,3.42,2.50,size=14)
            kitchen_icon(f,j,x,4.25,p)
        else:
            f.label(p,x-.70,y+r+.08,1.40,size=15)
        f.value(p,x-.72,y-r-.32,1.44,h=.25,size=16)
        if p["relation"]=="lower_bound":
            f.chevron(f"bound_{p['seq']}",(x+r+.12,y),0,RUBY,p)
    return f


def kitchen_icon(f,kind,x,y,point):
    first=len(f.elements)
    if kind==0:
        f.rect("steamer_base",x-.62,y-.20,1.24,.62,"F8D79B")
        for i in range(2):
            f.rect(f"steamer_tier_{i}",x-.54,y-.23+i*.27,1.08,.19,"FFFAEF")
        f.rect("steamer_lid",x-.63,y-.36,1.26,.11,"E4AE68")
        f.rect("steamer_handle",x-.19,y-.44,.38,.08,"E4AE68")
    elif kind==1:
        f.rect("cooktop",x-.61,y-.39,1.22,.83,"413D42")
        f.disc("cooktop_ring",x,y+.01,.31,"9D5961")
        f.disc("cooktop_centre",x,y+.01,.15,"CF8D92")
    else:
        f.rect("robot_pot",x-.54,y-.12,1.08,.53,"8DA9B0")
        f.rect("robot_control",x-.63,y-.28,1.26,.17,"506975")
        f.rect("robot_lid",x-.48,y-.36,.96,.08,"F1B878")
        f.rect("robot_handle",x-.17,y-.44,.34,.08,"F1B878")
    for element in f.elements[first:]:
        element.binding=point


ARCH = ["80B6BF","A0CBD1","C5E0DF","DFEBED","F7F9F6"]


def arches(title, points, *, paired=False):
    offset=.85 if paired else 0
    f=Figure(14.9 if paired else 9.15,4.87+offset,title,"456C9A",title_color=WHITE,
             note="各年份共用角度比例尺 · 右侧色块对应各圈")
    if paired:
        harbor(f)
    maximum=max(p["value"] for p in points)
    populations=list(groups(points))
    for panel,(series,rows) in enumerate(populations):
        cx=2.78+7.39*panel if paired else 3.45
        cy=4.24+offset
        divisor=.80 if paired else 1
        radius=2.93*divisor
        f.ring(f"arch_frame_{panel}",cx,cy,radius+.19,radius+.03,180,360,TEAL)
        by_year=sorted(rows,key=lambda p:p["label"],reverse=True)
        for j,p in enumerate(by_year):
            r=radius-j*(.34 if paired else .39)
            thickness=.24 if paired else .29
            end=180+160*p["value"]/maximum
            f.ring(f"mark_{p['seq']}",cx,cy,r,r-thickness,180,end,ARCH[4-j],p)
            rail=1.51+j*.53+offset
            label_x=(5.36+7.39*panel) if paired else 6.81
            f.rect(f"year_swatch_{p['seq']}",label_x,rail+.01,.17,.19,ARCH[4-j])
            f.label(p,label_x+.23,rail,.70,h=.22,size=12,color=WHITE)
            f.value(p,label_x+1.01,rail,1.03,h=.22,size=13,color=WHITE)
        if series:
            f.text(f"series_{panel}",series,cx-.82,3.93+offset,1.64,.28,17,WHITE,bold=True)
    return f


def harbor(f):
    x,y=2.24,2.00
    f.polygon("harbor_hull",[(x-.98,y-.40),(x-.27,y-.49),(x+3.90,y-.49),
              (x+4.51,y-.68),(x+4.30,y-.25),(x+4.02,y-.08),(x-.71,y-.08)],"365C80")
    f.polygon("harbor_hull_band",[(x-.83,y-.21),(x+4.23,y-.21),(x+4.02,y-.08),
              (x-.71,y-.08)],"73909C")
    f.rect("harbor_wheelhouse",x-.18,y-.99,.71,.49,"A9C4CD")
    f.rect("harbor_mast",x+.12,y-1.12,.05,.13,"B9D4DB")
    for i in range(3):
        f.rect(f"harbor_window_{i}",x-.10+i*.16,y-.88,.10,.07,"486C88")
    colors=("8DA6AB","A4BAC1","79A3B4","B49A87","96B5BD")
    for i,c in enumerate(colors):
        for j in range(2 if i<4 else 1):
            a,b=x+.68+.61*i,y-.71-.20*j
            f.rect(f"container_{i}_{j}",a,b,.56,.18,c)
            f.line(f"container_seam_{i}_{j}",(a+.12,b+.03),(a+.12,b+.15),"587A8F",.65)
    for i,(a,b,width) in enumerate(((.64,2.13,7.45),(1.52,2.28,5.30),(8.47,1.97,5.3),(9.29,2.19,4.85))):
        wave=_curve((a,b),((a+width*.24,b-.19),(a+width*.48,b+.15),(a+width*.68,b-.025)),
                    ((a+width*.80,b-.08),(a+width*.94,b-.04),(a+width,b)))
        f.polygon(f"water_{i}",[*wave,*[(u,v+.061) for u,v in reversed(wave)]],"668DA6")


def leaf(f,name,x,y,width,height,color):
    vertices=_curve((x-width/2,y+height*.20),((x-width*.20,y-height*.65),
                    (x+width*.20,y-height*.50),(x+width/2,y-height*.20)),
                    ((x+width*.12,y+height*.62),(x-width*.27,y+height*.38),(x-width/2,y+height*.20)))
    f.polygon(name,vertices,color)


def loquat_fruit(f,name,x,y,rx,ry):
    contour=_curve((x,y-ry),((x+rx*.72,y-ry*.95),(x+rx,y-ry*.34),(x+rx,y+ry*.20)),
                   ((x+rx,y+ry*.75),(x+rx*.45,y+ry),(x,y+ry)),
                   ((x-rx*.63,y+ry),(x-rx,y+ry*.57),(x-rx,y+ry*.11)),
                   ((x-rx,y-ry*.43),(x-rx*.61,y-ry),(x,y-ry)))
    f.polygon(name,contour,"E6AB36")
    f.disc(name+"_light",x-rx*.31,y-ry*.34,rx*.24,"F6D36C")


def loquats(f, name, x, y, s, *, tree=False):
    if tree:
        f.line(name+"_base",(x-.30*s,y+.58*s),(x+.31*s,y+.58*s),"E1CD92",1.6)
        f.polygon(name+"_trunk",[(x-.09*s,y+.59*s),(x+.11*s,y+.59*s),(x+.04*s,y-.40*s),
                  (x-.04*s,y-.40*s)],"87683F")
        foliage=((-.40,-.23),(.38,-.25),(-.30,-.37),(.27,-.42),(-.11,-.52),(.13,-.55),
                 (-.42,-.06),(.40,-.06),(-.24,-.13),(.21,-.16))
        for i,(dx,dy) in enumerate(foliage):
            f.line(f"{name}_branch_{i}",(x,y+.15*s),(x+dx*s,y+dy*s),"87683F",1.65)
        for i,(dx,dy) in enumerate(foliage):
            leaf(f,f"{name}_leaf_{i}",x+dx*s,y+dy*s,.27*s,.21*s,
                 ["5A823B","7A9D41","94A850"][i%3])
            if i in (0,1,2,3,6,7):
                loquat_fruit(f,f"{name}_fruit_{i}",x+dx*s,y+(dy+.105)*s,.055*s,.080*s)
    else:
        f.line(name+"_stem",(x-.25*s,y+.16*s),(x+.08*s,y-.33*s),"708445",2.4)
        f.line(name+"_stem_right",(x+.20*s,y+.19*s),(x+.08*s,y-.33*s),"708445",2.25)
        leaf(f,name+"_leaf_left",x-.17*s,y-.26*s,.38*s,.16*s,"819C4E")
        leaf(f,name+"_leaf",x+.26*s,y-.31*s,.53*s,.21*s,"607C38")
        loquat_fruit(f,name+"_fruit_1",x-.23*s,y+.13*s,.17*s,.24*s)
        loquat_fruit(f,name+"_fruit_2",x+.18*s,y+.20*s,.21*s,.27*s)


def loquat_wheel(title, points, *, provinces=False):
    note="偏好指数 · 各扇区用同一径向比例尺" if provinces else "各扇区按同一刻度径向填充"
    if any(p["relation"]=="lower_bound" for p in points):
        note="各扇区用径向填充量比较 · 箭头标出下限"
    f=Figure(8.9,6.1,title,"FFFAEC",note=note)
    x,y,outer,inner=4.45,3.40,1.65,.65
    maximum=max(p["value"] for p in points)
    step=60 if provinces else 72
    positions=[(4.45,1.05),(7.50,2.42),(6.91,5.03),(1.99,5.03),(1.40,2.42)]
    if provinces:
        by_id={p["series"]:p for p in points}
        points=[by_id[name] for name in ("上海","山东","广东","江苏","北京")]
        positions=[(4.45,1.05),(7.55,2.51),(7.47,4.84),(1.43,4.84),(1.35,2.51)]
    for i,(p,(tx,ty)) in enumerate(zip(points,positions,strict=True)):
        angle=([-90,-30,30,150,210][i] if provinces else -90+i*step)
        start,end=angle-step/2+1.2,angle+step/2-1.2
        r=inner+(outer-inner)*p["value"]/maximum
        f.ring(f"track_{p['seq']}",x,y,outer,inner,start,end,"F5E5B9")
        f.ring(f"mark_{p['seq']}",x,y,r,inner,start,end,GOLD,p)
        if p["relation"]=="lower_bound":
            f.chevron(f"bound_{p['seq']}",polar(x,y,outer+.14,angle),angle,"AD6531",p)
        if i==0:
            endpoint=(tx,ty+.50)
        else:
            endpoint=(tx+(.58 if tx<x else -.58),ty+.24)
        sx,sy=polar(x,y,outer+(.21 if p["relation"]=="lower_bound" else .045),angle)
        f.line(f"wheel_leader_{p['seq']}",(sx,sy),endpoint,"BA9A5C",.9,p)
        f.label(p,tx-1.28,ty,2.56,h=.24,size=13)
        f.value(p,tx-1,ty+.27,2,size=16)
        if provinces:
            sx,sy=polar(x,y,1.40,angle)
            f.text(f"series_{p['seq']}",p["series"],sx-.34,sy-.10,.68,.20,12,NAVY,bold=True,point=p)
    loquats(f,"loquat",x,y,.90,tree=provinces)
    return f


def swim_share(title, points):
    f=Figure(8.1,4.65,title,"F7FAFC",note="三个品类分别计算女性消费者销量占比")
    x,y=4.05,3.80
    f.ring("swim_arc",x,y,1.60,1.565,180,360,"8EB6CE")
    for p,(angle,tx,ty) in zip(points,[(270,4.05,1.17),(180,1.25,3.08),(360,6.85,3.08)],strict=True):
        dx,dy=polar(x,y,1.58,angle)
        tx_edge=tx+(.66 if tx<x else -.66 if tx>x else 0)
        f.line(f"swim_link_{p['seq']}",(dx,dy),(tx_edge,ty+.68 if tx==x else ty+.48),
               "8EB6CE",1,p)
        f.disc(f"point_{p['seq']}",dx,dy,.097,"699DBF",p)
        f.disc(f"point_glint_{p['seq']}",dx-.018,dy-.019,.05,"C7E0EE",p)
        f.label(p,tx-1.03,ty,2.06,size=15)
        f.value(p,tx-.65,ty+.37,1.30,size=16)
    shorts=_curve((3.50,2.80),((3.83,2.90),(4.26,2.92),(4.60,2.79)),
                   ((4.66,3.21),(4.86,3.48),(4.98,3.80)),
                   ((4.86,3.96),(4.60,4.00),(4.39,4.01)),
                   ((4.31,3.94),(4.23,3.70),(4.14,3.61)),
                   ((4.06,3.77),(4.00,3.96),(3.91,4.02)),
                   ((3.68,4.02),(3.34,3.97),(3.14,3.80)),
                   ((3.26,3.47),(3.42,3.20),(3.50,2.80)))
    f.polygon("swim_skirt",shorts,"E8A0BD")
    waist=_curve((3.50,2.80),((3.83,2.90),(4.26,2.92),(4.60,2.79)),
                  ((4.61,2.85),(4.63,2.90),(4.64,2.95)),
                  ((4.28,3.09),(3.82,3.07),(3.47,2.97)))
    f.polygon("swim_waist",waist,"BA7598")
    for i,(sx,ey) in enumerate(((3.66,3.88),(4.43,3.86))):
        f.line(f"swim_seam_{i}",(sx,3.15),(sx+(-.15 if i==0 else .15),ey),"B7779B",1.8)
    return f


def plug_groups(title, points):
    f=Figure(6.1,6.2,title,"F8FAF3",note="指数越高表示偏好度越强")
    for j,(series,rows) in enumerate(groups(points)):
        y=1.04+j*2.45
        f.text(f"series_{j}",series+"消费者",.44,y,5.22,.28,16,BLUE,bold=True)
        f.line(f"group_rule_{j}",(.48,y+.35),(5.55,y+.35),"C6D5B6")
        for i,p in enumerate(rows):
            k=p["seq"]
            x=.49+2.72*p["value"]/200
            cy=y+.76+i*.57
            f.line(f"mark_{k}",(.49,cy),(x,cy),"719A64",2,p)
            shell=_curve((x,cy+.099),((x-.195,cy+.10),(x-.198,cy-.097),(x,cy-.099)))
            f.polygon(f"plug_{k}",[*shell,(x+.037,cy-.099),(x+.037,cy+.099)],"A3B974",p)
            f.rect(f"plug_face_{k}",x-.035,cy-.115,.077,.23,"748E59",p)
            for i,dy in enumerate((-.052,.052)):
                f.line(f"prong_{k}_{i}",(x+.041,cy+dy),(x+.147,cy+dy),"748E59",1.7,p)
            f.line(f"plug_guide_{k}",(x+.161,cy),(3.49,cy),"D5DED0",.75,p)
            f.label(p,3.53,cy-.20,2.14,size=13)
            f.value(p,3.53,cy+.05,2.14,h=.19,size=13)
    return f


def aperture(f,name,x,y,r,color):
    f.disc(name+"_rim",x,y,r+.050,"466B86")
    f.disc(name,x,y,r,"FFFFFF")
    for k in range(6):
        a=k*60-90
        vertices=arc(x,y,r*.89,a,a+55)
        vertices.extend([polar(x,y,r*.41,a+88),polar(x,y,r*.40,a+56)])
        f.polygon(f"{name}_blade_{k}",vertices,color)
    f.disc(name+"_iris",x,y,r*.31,"254861")
    f.ring(name+"_glint",x,y,r*.22,r*.14,204,289,"ADCFDD")


def camera_wheels(title, points):
    f=Figure(12.6,5.5,title,"EAF4FA",note="每个镜头分区对应一个品类 · 共用指数比例尺")
    maximum=max(p["value"] for p in points)
    for j,(series,rows) in enumerate(groups(points)):
        x=3.20+6.18*j
        y=3.15
        c="7BB6D7" if j==0 else "5D9FC3"
        f.text(f"series_{j}",series+"消费者",x-1,.99,2,.28,17,NAVY,bold=True)
        f.disc(f"lens_rim_{j}",x,y,1.255,"6A93AC")
        f.disc(f"lens_bevel_{j}",x,y,1.221,"EFF7FB")
        for k,p in enumerate(rows):
            angle=-90+k*72
            i=p["seq"]
            f.ring(f"track_{i}",x,y,1.18,.35,angle-35,angle+35,"D1E6F1")
            extent=.35+.83*p["value"]/maximum
            f.ring(f"mark_{i}",x,y,extent,.35,angle-35,angle+35,c,p)
            lx,ly=polar(x,y,1.94,angle)
            ly=max(1.55,ly)
            origin=polar(x,y,1.259,angle)
            if k==0:
                f.line(f"lens_guide_{i}",origin,(lx,ly+.39),"89AAC0",.85,p)
            else:
                adj=-.44 if lx>x else .44
                f.line(f"lens_guide_{i}",origin,(lx+adj,ly+.12),"89AAC0",.85,p)
            f.label(p,lx-.83,ly-.14,1.66,h=.24,size=13)
            f.value(p,lx-.72,ly+.13,1.44,h=.24,size=14)
        aperture(f,f"aperture_{j}",x,y,.355,"6895B0" if j==0 else "4C799A")
    return f


def peaks(title, points, *, port=False):
    f=Figure(10.9,3.62 if port else 4.14,title,NAVY if port else "FFF3F1",
             title_color=WHITE if port else INK,
             note="全国 · 单位：个" if port else "箭头标出下限 · 1倍 = 100%")
    maximum = max(p["value"] for p in points)
    base = 2.86 if port else 3.16
    gap = (f.width-.48)/len(points)
    text_color=WHITE if port else INK
    f.line("baseline",(.24,base),(f.width-.24,base),"7597B5" if port else "DCAEA9")
    for i,p in enumerate(points):
        x=.24+(i+.5)*gap
        height=1.55*p["value"]/maximum
        function=(lambda t: (1-abs(t))**2.3) if port else (lambda t: math.cos(t*math.pi/2)**1.6)
        peak=[(x+j*gap*.43/20,base-height*function(j/20)) for j in range(-20,21)]
        f.polygon(f"mark_{p['seq']}",peak,"E0EFF6" if port else "EDA7A0",p)
        if p["relation"]=="lower_bound":
            f.chevron(f"bound_{p['seq']}",(x,base-height-.06),-90,RUBY,p)
        f.value(p,x-gap/2,base-height-.46,gap,size=15,color=text_color)
        f.label(p,x-gap*.48,base+.13,gap*.96,h=.43,size=12,color=text_color,wrap=True)
    return f


def budget_pie(title, points):
    f=Figure(8.6,5.4,title,"FFF9F1")
    order=[0,3,4,5,2,1]
    labels=[(1.80,1.40),(6.55,1.31),(7.14,2.43),(6.82,4.38),(1.94,4.48),(1.27,2.95)]
    start=-121
    x,y=4.32,2.95
    for index,(tx,ty) in zip(order,labels,strict=True):
        p=points[index]
        end=start+p["value"]*360
        f.ring(f"mark_{p['seq']}",x,y,1.44,0,start,end,"CA5C47",p)
        f.line(f"pie_divider_{p['seq']}",(x,y),polar(x,y,1.44,start),"FFF9F1",2.4)
        mid=(start+end)/2
        sx,sy=polar(x,y,1.44,mid)
        elbow=tx+(.46 if tx<x else -.46)
        f.line(f"leader_{p['seq']}",(sx,sy),(elbow,ty+.08),"AE796B",.85)
        f.line(f"rule_{p['seq']}",(elbow,ty+.08),(tx,ty+.08),"AE796B",.85)
        f.label(p,tx-1.18,ty-.21,2.36,size=13)
        f.value(p,tx-.72,ty+.23,1.44,size=17)
        start=end
    return f


def two_columns(title, points, *, patents=False):
    f=Figure(5.7,5.05,title,"FFF9F4",title_color=RUBY if patents else INK,
             note="单位："+points[0]["unit"])
    f.rect("chart_frame",.49,.92,4.72,3.64,"F8EBE3")
    f.rect("chart_base",.56,.99,4.58,3.50,"FFF8EE")
    if patents:
        f.rect("patent_heading",.33,.11,5.04,.48,RUBY)
        f.elements[1].geometry["chart_label"]["color"]=WHITE
    else:
        f.rect("industry_header",.40,.10,4.90,.46,"F5E6CD")
        f.elements[1].x_in=.95
        f.elements[1].w_in=4.27
        f.polygon("industry_cube",[(.61,.31),(.80,.189),(.99,.31),(.80,.43)],GOLD)
        f.polygon("industry_cube_side",[(.61,.31),(.80,.43),(.80,.57),(.61,.45)],"D89A43")
        f.polygon("industry_cube_face",[(.80,.43),(.99,.31),(.99,.45),(.80,.57)],"EABB63")
    f.line("baseline",(.72,3.97),(4.98,3.97),"BA8C80")
    maximum=max(p["value"] for p in points)
    for j,p in enumerate(points):
        height=2.72*p["value"]/maximum
        x=1.77+2.14*j
        f.rect(f"mark_{p['seq']}",x-.87,3.97-height,1.74,height,GOLD if j==0 else PINK,p)
        f.value(p,x-.80,3.97-height/2-.18,1.60,h=.40,size=29)
        f.label(p,x-.93,4.12,1.86,size=15)
    return f


def prices(title, points):
    f=Figure(8.1,6.15,title+"基本平稳","FCEDEE",title_color=RUBY,
             note="同比增长 · %")
    zero=4.2
    amplitude=max(abs(p["value"]) for p in points)
    scale=2.70/amplitude
    f.line("zero_axis",(zero,1.04),(zero,5.76),"A76E7B",1.35)
    f.text("zero_label","0",zero-.14,.83,.28,.20,11,RUBY)
    for i,p in enumerate(points):
        y=1.15+i*.51
        offset=p["value"]*scale
        left=min(zero,zero+offset)
        if offset:
            f.rect(f"mark_{p['seq']}",left,y,abs(offset),.26,RUBY,p)
        f.label(p,.30,y,2.40,h=.25,size=14)
        x=max(zero,zero+offset)+.10
        f.value(p,x,y-.016,.93,h=.27,size=15,color=RUBY)
    return f


def orange_sliders(title, points):
    f=Figure(6.9,1.60+.83*len(points),title,"FFFAF3",
             note="橙色箭头表示下限；实心点表示确切值")
    maximum=max(p["value"] for p in points) * 1.09
    for i,p in enumerate(points):
        k=p["seq"]
        y=1.40+.83*i
        x=1.09+4.70*p["value"]/maximum
        f.line(f"track_{k}",(1.09,y),(5.79,y),"E5DCD1",4)
        f.line(f"mark_{k}",(1.09,y),(x,y),ORANGE,3.2,p)
        f.disc(f"dot_{k}",x,y,.081,ORANGE)
        if p["relation"]=="lower_bound":
            f.disc(f"open_{k}",x,y,.047,"FFFAF3")
            f.chevron(f"bound_{k}",(x+.23,y),0,ORANGE,p)
        f.label(p,.40,y-.37,2.58,size=14)
        f.value(p,4.30,y-.37,1.88,size=15)
    return f


def barge(f,name,x,y,s,point):
    hull=_curve((x-.65*s,y-.015*s),((x-.60*s,y+.10*s),(x-.48*s,y+.26*s),(x-.37*s,y+.28*s)))
    hull+=_curve((x+.43*s,y+.28*s),((x+.54*s,y+.25*s),(x+.63*s,y+.08*s),(x+.68*s,y-.04*s)))
    f.polygon(name+"_hull",hull,"254E7B",point)
    f.rect(name+"_deck",x-.51*s,y-.15*s,1.02*s,.13*s,"527CA1",point)
    f.rect(name+"_cabin",x-.30*s,y-.34*s,.59*s,.16*s,"466F96",point)
    f.rect(name+"_roof",x-.34*s,y-.372*s,.67*s,.034*s,"244C78",point)
    f.rect(name+"_stack",x+.055*s,y-.48*s,.13*s,.108*s,"254E7B",point)
    f.line(name+"_rail",(x-.50*s,y-.054*s),(x+.55*s,y-.054*s),"B5CEDA",1.2,point)
    for k in range(5):
        f.rect(f"{name}_window_{k}",x+(-.40+k*.16)*s,y+.08*s,.091*s,.042*s,"DCECF4",point)
    for k in range(3):
        f.rect(f"{name}_bridge_{k}",x+(-.23+k*.16)*s,y-.29*s,.108*s,.053*s,"C2DAE6",point)
    for i in range(2):
        a,b=x-.74*s+i*.09,y+(.34+i*.062)*s
        f.line(f"{name}_wake_{i}",(a,b),(a+1.45*s-i*.16,b),"91B4C6",1.1,point)


def ship_cards(title, points):
    f=Figure(5.8,5.3,title,"EFF1E6",title_color=NAVY,note="全国 · 单位：万艘")
    for i,p in enumerate(points):
        y=1.28+i*1.17
        f.rect(f"ship_panel_{i}",.38,y-.28,5.04,.98,"FCF6E7",p)
        f.rect(f"ship_port_{i}",1.95,y-.25,1.90,.91,"E4ECEA",p)
        barge(f,f"ship_{i}",2.90,y+.255,1.10,p)
        f.label(p,.52,y+.075,1.36,size=17,color=NAVY)
        f.value(p,3.94,y+.066,1.34,size=21,color=NAVY)
    return f


def hearts(title,points):
    f=Figure(7.7,6.1,title,"FFFAF5",note="指数越高表示偏好度越强 · 共用 0–160 填充刻度")
    for j,(series,rows) in enumerate(groups(points)):
        y=1.42+j*2.30
        f.text(f"series_{j}",series+"消费者",.49,y-.42,6.72,.27,16,BLUE,bold=True)
        c,bg=(GOLD,"F5E7BB") if j==0 else (PINK,"F5D3CD")
        for i,p in enumerate(rows):
            k=p["seq"]
            x=.44+i*2.30
            w,h=2.16,1.82
            border="D8A33C" if j==0 else "CA7565"
            f.polygon(f"heart_rim_{k}",[(x-.017+u*(w+.034),y-.02+v*(h+.034)) for u,v in HEART],border,p)
            f.polygon(f"heart_{k}",[(x+u*w,y+v*h) for u,v in HEART],bg,p)
            fill=p["value"]/160
            f.polygon(f"mark_{k}",[(x+u*w,y+v*h) for u,v in clip_fill(HEART,1,fill)],c,p)
            shades=("F2CA60","F3CE6A","F4D373","F5D77C","F6DC86","F7E095") if j==0 else (
                    "EE9289","EF9B90","F0A396","F1AC9E","F2B5A6","F3BEAE")
            for layer,color in enumerate(shades,1):
                sub_fill=fill*(1-layer/8)
                f.polygon(f"heart_tone_{k}_{layer}",[(x+u*w,y+v*h) for u,v in clip_fill(HEART,1,sub_fill)],color,p)
            f.label(p,x+.09,y+.51,w-.18,size=14)
            f.value(p,x+.46,y+.88,w-.92,size=20)
    return f


def radar(title, points, *, industrial=False, industrial_max=6):
    f=Figure(8.2,6.1,title,"F6F7F0" if industrial else "F7FBFD",
             note=f"各轴采用 0–{industrial_max*100}% 的同一比例尺" if industrial else "箭头标出下限 · 下限点以虚线相连 · 1倍 = 100%")
    x,y,r=4.15,3.32,1.52
    maximum=industrial_max if industrial else 15
    step=(1 if industrial_max==4 else 2) if industrial else 5
    if industrial:
        points=[points[i] for i in (0,1,3,4,2)]
        teeth=[]
        for i in range(12):
            for angle,rad in ((0,1.77),(6,1.93),(19,1.93),(25,1.77)):
                teeth.append(polar(x,y,rad,i*30+angle))
        f.polygon("radar_gear",teeth,"98A89A")
        f.disc("radar_gear_edge",x,y,1.69,"61746A")
        f.disc("radar_gear_face",x,y,1.59,"F6F7F0")
    angles=[(-126 if industrial else -90)+72*i for i in range(5)]
    for ring in range(maximum,0,-step):
        rr=r*ring/maximum
        f.disc(f"radar_band_{ring}",x,y,rr,"E8F0F5" if ring==10 else "F2F7FB")
        f.ring(f"radar_ring_{ring}",x,y,rr,rr-.015,0,360,"C4D7E2")
        if industrial:
            tx,ty=polar(x,y,rr,42 if industrial_max==4 else 54)
            f.text(f"tick_{ring}",f"{ring*100}%",tx-.15,ty-.095,.38,.20,9,BLUE)
        else:
            f.text(f"tick_{ring}",f"{ring}倍",x+rr+.05,y-.10,.50,.20,9,BLUE)
    for j,angle in enumerate(angles):
        f.line(f"spoke_{j}",(x,y),polar(x,y,r,angle),"D3E0E8",.9)
    coords=[polar(x,y,r*p["value"]/maximum,angle) for angle,p in zip(angles,points,strict=True)]
    if industrial and industrial_max==4:
        f.polygon("radar_surface",coords,"BCD0C0")
    for i,p in enumerate(points):
        a,b=coords[i],coords[(i+1)%len(points)]
        if industrial:
            f.line(f"radar_edge_{i}",a,b,"587A64",2.1)
        else:
            for dash in range(4):
                f.line(f"radar_edge_{i}_{dash}",
                       tuple(q+(s-q)*dash/4 for q,s in zip(a,b)),
                       tuple(q+(s-q)*(dash+.57)/4 for q,s in zip(a,b)),"4E93B9",1.6)
        f.disc(f"mark_{p['seq']}",*a,.047,"4E93B9",p)
        angle=angles[i]
        if p["relation"]=="lower_bound":
            f.chevron(f"bound_{p['seq']}",polar(*a,.13,angle),angle,"376887",p)
        lx,ly=polar(x,y,2.56,angle)
        ly=min(5.52,max(1.05,ly)) if industrial else max(1.05,ly)
        f.label(p,lx-.95,ly,1.90,size=14)
        f.value(p,lx-.81,ly+.27,1.62,size=15)
    return f


def gdp_composition(title,points):
    rows=list(groups_by_label(points).items())
    if [title for title,_ in rows]!=["GDP","第一产业","第二产业","第三产业"]:
        raise ValueError("Expected the GDP total and the three industry categories in order")
    values=[row["绝对额"] for _,row in rows]
    rates=[row["同比增长"] for _,row in rows]
    if any(p["unit"]!="亿元" or p["value"]<=0 or p["relation"]!="exact" for p in values):
        raise ValueError("GDP composition requires exact positive industry amounts in 亿元")
    if any(p["unit"]!="fraction" or p["relation"]!="exact" for p in rates):
        raise ValueError("GDP rates require exact percentages")
    total=values[0]["value"]
    if not math.isclose(sum(p["value"] for p in values[1:]),total,abs_tol=.5):
        raise ValueError("GDP parts do not add up to the published total")
    f=Figure(10.70,4.95,title,"F7F4ED",title_color=NAVY)
    f.text("note","圆环为三次产业绝对额构成，右侧列出各项同比增长",.25,.58,10.2,.30,12,BLUE)
    f.text("column_amount","绝对额（亿元）",6.24,1.02,2.16,.34,16,NAVY,bold=True)
    f.text("column_growth","同比增长（%）",8.47,1.02,1.78,.34,16,NAVY,bold=True)
    colors=["507DA6","EABF5A","E88D63","D96555"]
    backdrops=["DAE8F2","F9EBC5","F9DFCE","F4D5CB"]
    x,y=2.32,2.91
    f.text("gdp_center","GDP",x-.81,y-.32,1.62,.56,34,NAVY,bold=True)
    start=-90
    for i,(amount,growth) in enumerate(zip(values,rates,strict=True)):
        k=amount["seq"]
        if i:
            end=start+360*amount["value"]/total
            f.ring(f"gdp_sector_{k}",x,y,1.71,.92,start,end,colors[i],amount)
            start=end
        row_y=1.47+i*.77
        f.rect(f"gdp_row_{k}",4.38,row_y,5.90,.59,backdrops[i],amount)
        f.rect(f"gdp_swab_{k}",4.38,row_y,1.77,.59,colors[i],amount)
        f.label(amount,4.45,row_y+.135,1.62,h=.305,size=16,color=WHITE if i in {0,3} else INK)
        f.value(amount,6.28,row_y+.12,2.05,h=.35,size=18)
        f.value(growth,8.47,row_y+.12,1.78,h=.35,size=19)
    return f


def groups_by_label(points):
    by_label=defaultdict(dict)
    for point in points:
        by_label[point["label"]][point["series"]]=point
    if sum(len(row) for row in by_label.values())!=len(points):
        raise ValueError("Duplicate category and series")
    return by_label


def paired_transport(title,points):
    series=list(groups(points))
    definitions=(("客运量","万人次"),("货运量","亿吨"))
    if [name for name,_ in series]!=[name for name,_ in definitions]:
        raise ValueError("Water transport requires separate passenger and freight series")
    years=[p["label"] for p in series[0][1]]
    if len(years)!=3 or years!=sorted(set(years)) or years!=[p["label"] for p in series[1][1]]:
        raise ValueError("Water transport requires three matching years in order")
    f=Figure(7.62,6.3,title,"DDEFF4",title_color=NAVY)
    f.rect("card",.28,.86,7.06,5.21,"FAF3DF")
    f.ring("anchor_eye",1.43,.43,.118,.072,0,359.9,NAVY)
    f.line("anchor_stem",(1.43,.53),(1.43,.76),NAVY,2.5)
    f.line("anchor_crosspiece",(1.31,.58),(1.55,.58),NAVY,2.1)
    f.ring("anchor_flukes",1.43,.55,.230,.177,12,168,NAVY)
    for j,((name,rows),(_,unit)) in enumerate(zip(series,definitions,strict=True)):
        y=1.00+j*2.51
        if any(p["unit"]!=unit or p["relation"]!="exact" for p in rows):
            raise ValueError(f"Unexpected unit or qualifier for {name}")
        f.text(f"transport_series_{j}",f"水路{name}（全国，{unit}）",.61,y,6.40,.32,17,NAVY,bold=True)
        f.rect(f"transport_panel_{j}",.57,y+.44,6.47,1.92,"FCF7E9",)
        for i,p in enumerate(rows):
            x=1.67+2.14*i
            f.value(p,x-.94,y+.65,1.88,h=.34,size=19,color=NAVY)
            f.label(p,x-.73,y+1.88,1.46,h=.29,size=15,color=NAVY)
            k=p["seq"]
            if j==0:
                for side in (-1,1):
                    a=x+side*.165
                    f.disc(f"people_head_{k}_{side}",a,y+1.35,.128,"3A6A92",p)
                    f.ring(f"people_torso_{k}_{side}",a,y+1.67,.174,0,180,360,"315D85",p)
                    f.rect(f"people_base_{k}_{side}",a-.172,y+1.63,.344,.12,"315D85",p)
            else:
                f.rect(f"freight_{k}",x-.40,y+1.19,.80,.48,"315D85",p)
                f.rect(f"freight_rail_{k}",x-.43,y+1.71,.86,.043,NAVY,p)
                for rib in range(6):
                    f.rect(f"freight_rib_{k}_{rib}",x-.32+rib*.12,y+1.245,.028,.36,"ABC9D4",p)
    return f


def factor_ring(title,points):
    if len(points)!=5 or any(p["unit"]!="fraction" or p["relation"]!="exact" or not 0<p["value"]<=1 for p in points):
        raise ValueError("The five factors require independent percentages from 0% to 100%")
    f=Figure(8.2,6.0,title,"F4FAFC",note="每项使用独立的 0–100% 刻度 · 填充从内向外")
    x,y,inner,outer=4.10,3.36,.65,1.69
    colors=("85B9CB","72ADC8","5A9ABC","538EB6","7AB1C6")
    ordered=[points[i] for i in (0,3,4,2,1)]
    labels=((2.06,1.44),(6.14,1.44),(6.72,3.65),(4.10,5.33),(1.40,3.65))
    for i,(p,(lx,ly)) in enumerate(zip(ordered,labels,strict=True)):
        angle=-126+i*72
        k=p["seq"]
        f.ring(f"factor_track_{k}",x,y,outer,inner,angle-34.5,angle+34.5,"DDEDF3")
        fill=inner+(outer-inner)*p["value"]
        f.ring(f"factor_fill_{k}",x,y,fill,inner,angle-34.5,angle+34.5,colors[i],p)
        dx,dy=polar(x,y,outer+.04,angle)
        f.line(f"factor_leader_{k}",(dx,dy),(lx,ly-.06 if i==3 else ly+.18),"9BBBC8",.9,p)
        f.label(p,lx-.80,ly-.13,1.60,size=15,color=NAVY)
        f.value(p,lx-.64,ly+.20,1.28,size=17,color=NAVY)
    return f


AGE_GROWTH_MAX = 6


def age_group_rings(title, points):
    age_groups = list(groups(points))
    if len(age_groups) != 5 or any(not age or len(rows) != 2 for age, rows in age_groups):
        raise ValueError("Age comparison requires five labelled groups and two products in each group")
    if any(p["unit"] != "fraction" or p["relation"] != "exact" or not 0 <= p["value"] <= AGE_GROWTH_MAX
           for p in points):
        raise ValueError("Growth rings require exact rates from 0% to 600%")
    f = Figure(12.2, 5.8, title, "FCFDFD",
               note="十枚圆环共用 0–600% 刻度，彩色弧段表示消费额同比增速")
    colors = ("547997", "538879", "AB6D54", "997528", "806589")
    for col, (age, rows) in enumerate(age_groups):
        x = 1.34 + col * 2.38
        color = colors[col]
        f.rect(f"group_panel_{col}", x - 1.04, .99, 2.08, 4.47, "F2F7F8" if col % 2 == 0 else "F8FAFB")
        f.text(f"group_age_{col}", age, x - .95, 1.14, 1.90, .30, 16, color, bold=True)
        for row, p in enumerate(rows):
            k = p["seq"]
            y = 2.54 + row * 1.98
            angle = 360 * p["value"] / AGE_GROWTH_MAX
            for tick in range(60):
                offset = 6 * tick + 3
                direction = -90 - offset
                f.line(f"age_tick_{k}_{tick}", polar(x, y, .725, direction), polar(x, y, .89, direction),
                       color if offset <= angle else "D8E3E6", 1.12)
            if angle:
                f.ring(f"age_progress_{k}", x, y, .704, .688, -90 - angle, -90, color, p)
            f.disc(f"age_zero_{k}", x, y - .807, .038, color)
            f.disc(f"age_zero_clear_{k}", x, y - .807, .021, "FFFFFF")
            f.value(p, x - .60, y - .32, 1.20, h=.29, size=17)
            product = p["label"]
            if len(product) > 6:
                product = f"{product[:5]}\n{product[5:]}"
            f.text(f"label_{k}", product, x - .65, y - .005, 1.30, .44, 12, point=p)
    return f


LAYOUTS={
    "sun_cards":sun_cards, "loquat_wheel":loquat_wheel, "steel_coil":steel_coil, "steel_table":steel_table,
    "city_lollipops":city_lollipops, "trade_bubbles":data_bubbles, "kitchen_bubbles":lambda t,p:data_bubbles(t,p,kitchen=True),
    "archives_arches":arches, "swim_share":swim_share, "plug_groups":plug_groups, "camera_wheels":camera_wheels,
    "port_peaks":lambda t,p:peaks(t,p,port=True), "budget_pie":budget_pie,
    "patent_columns":lambda t,p:two_columns(t,p,patents=True), "industry_columns":two_columns,
    "growth_peaks":peaks, "prices":prices, "orange_sliders":orange_sliders,
    "paired_arches":lambda t,p:arches(t,p,paired=True), "provincial_wheel":lambda t,p:loquat_wheel(t,p,provinces=True),
    "ship_cards":ship_cards, "hearts":hearts, "radar":radar, "gdp_composition":gdp_composition,
    "paired_transport":paired_transport, "factor_ring":factor_ring,
    "industrial_radar":lambda title,points:radar(title,points,industrial=True),
    "age_group_rings":age_group_rings,
}


def build_reference(key,title,points,style,coverage):
    from loop.newspaper_batch_visual import LAYOUTS as batch_layouts
    from loop.newspaper_inline_art import LAYOUTS as inline_layouts
    from loop.newspaper_reference_shapes import LAYOUTS as additional_layouts
    from loop.newspaper_new_samples import LAYOUTS as new_sample_layouts

    layouts=LAYOUTS | batch_layouts | inline_layouts | additional_layouts | new_sample_layouts
    if style not in layouts:
        raise ValueError(f"Unknown reference layout {style}")
    if style=="budget_pie" and (len(points)!=6 or any(p["unit"]!="fraction" or p["relation"]!="exact"
            or p["value"]<=0 for p in points) or not math.isclose(sum(p["value"] for p in points),1)):
        raise ValueError("A six-slice pie requires exact positive shares totaling 100%")
    f=layouts[style](title,points)
    actual_max=max(abs(p["value"]) for p in points)
    scale = (Scale(AGE_GROWTH_MAX, 360, "fraction", factor=360/AGE_GROWTH_MAX, domain=[0, AGE_GROWTH_MAX])
             if style=="age_group_rings" else Scale(actual_max,f.height,points[0]["unit"]))
    return PageSpec(f.width,f.height,key,title,scale,
                    f.elements,layout={"template":"reference_layout","reference_style":style,"native_subject":True,
                                        "newspaper":{"coverage":coverage,"points":points}})


def validate_reference(spec,elements,points):
    for p in points:
        k=p["seq"]
        shared_label=spec.layout["reference_style"]=="gdp_composition" and p["series"]=="同比增长"
        label_seq=k-1 if shared_label else k
        for name, expected in ((f"label_{label_seq}",p["label"]),(f"value_{k}",p["display"])):
            label=elements.get(name)
            binding_ok = label and (label.binding==p or shared_label and name.startswith("label_")
                                    and label.binding["label"]==p["label"] and label.binding["series"]=="绝对额")
            if label is None or label.text.replace("\n","")!=expected or not binding_ok:
                raise ValueError(f"Missing or changed source text {name}")
        if p["relation"]=="lower_bound":
            for side in (-1,1):
                if elements[f"bound_{k}_{side}"].binding!=p:
                    raise ValueError(f"Wrong bound endpoint for {k}")
