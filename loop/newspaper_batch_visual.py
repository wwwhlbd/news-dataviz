"""Source-matched layouts added while resolving the three development batches."""
from collections import defaultdict
import math

from loop.container_chart import _curve
from loop.newspaper_visual import (
    BLUE, GOLD, INK, NAVY, WHITE, Figure, aperture, arc, barge,
    groups, polar,
)


def pins(title, points):
    f = Figure(7.9, 5.52, title, "FCF7EF", note="圆点面积表示对应省份的销量占比")
    positions = ((1.35,1.52),(5.75,1.80),(4.20,3.00),(2.40,4.50),(5.77,4.52))
    maximum = max(p["value"] for p in points)
    for p, (x,y) in zip(points,positions,strict=True):
        k=p["seq"]
        top=_curve((x,y+.51),((x-.14,y+.30),(x-.41,y+.11),(x-.41,y-.18)),
                   ((x-.41,y-.67),(x+.41,y-.67),(x+.41,y-.18)),
                   ((x+.41,y+.10),(x+.16,y+.29),(x,y+.51)))
        f.polygon(f"pin_{k}",top,"E6DCD0",p)
        f.disc(f"part_{k}",x,y-.15,.265*math.sqrt(p["value"]/maximum),"A982AD",p)
        f.label(p,x+.39,y-.29,1.02,h=.26,size=13)
        f.value(p,x+.39,y+.02,1.02,h=.27,size=15)
    return f


def crate(f,p,x,y):
    k=p["seq"]
    f.rect(f"crate_{k}",x-.37,y-.24,.67,.50,"517DA0",p)
    f.polygon(f"crate_side_{k}",[(x+.30,y-.24),(x+.52,y-.40),(x+.52,y+.10),(x+.30,y+.26)],"315775",p)
    f.polygon(f"crate_top_{k}",[(x-.37,y-.24),(x-.15,y-.40),(x+.52,y-.40),(x+.30,y-.24)],"7BABC4",p)
    for i in range(4):
        f.rect(f"crate_mark_{k}_{i}",x-.28+.15*i,y-.15,.027,.29,"BFDFEC",p)


def port_panels(title, points, *, cargo=False):
    f=Figure(8.75,3.84 if not cargo else 4.52,title,NAVY,title_color=WHITE,
             note="全国 · 万标箱（TEU）" if cargo else "全国 · 单位：个")
    if cargo:
        for i,p in enumerate(points):
            k=p["seq"]
            y=1.47+.96*i
            f.rect(f"port_row_{k}",.51,y-.50,7.73,.78,"DDEEF5",p)
            crate(f,p,4.18,y-.04)
            f.label(p,.84,y-.19,2.16,h=.31,size=17,color=NAVY)
            f.value(p,5.19,y-.19,2.72,h=.31,size=17,color=NAVY)
    else:
        for i,p in enumerate(points):
            k=p["seq"]
            x=.94+1.71*i
            f.rect(f"port_card_{k}",x-.72,1.01,1.46,2.25,"DCEAF1",p)
            barge(f,f"port_ship_{k}",x,2.06,.82,p)
            f.value(p,x-.60,1.17,1.20,h=.30,size=18,color=NAVY)
            f.label(p,x-.64,2.76,1.28,h=.28,size=15,color=NAVY)
    return f


def radiator(title,points,variant):
    kinds={
        "city": ("F4F9FA", "各区同比增速各自读值",5,1, (0,4,3,2,1), "668FA3"),
        "paper": ("F3F7FC","增速统一比较，1倍 = 100%",6,1,(4,3,0,1,2),"5896BC"),
        "office":("F3F7FC","各品类的同比增速共用刻度",1.2,1,(0,1,2,3,4),"5896BC"),
        "camera_share":("EBF4FA","各年龄段占比使用共同的 0–100% 刻度",1,1,(0,1,2,3,4),"639EBD"),
        "camera_growth":("EBF4FA","同比增速使用共同的 0–120% 刻度",1.2,1,(0,1,2,3,4),"508EB2"),
    }
    bg,note,maximum,_,order,accent=kinds[variant]
    if variant=="city":
        maximum=.20
    f=Figure(8.85,5.60,title,bg,note=note)
    semi=variant in ("paper","office")
    x,y,r=(4.43,4.15,1.77) if semi else (4.43,3.25,1.57)
    if semi:
        angles=[194+38*i for i in range(5)]
        positions=[(1.28,3.55),(2.39,2.03),(4.43,1.44),(6.50,2.03),(7.60,3.55)]
    else:
        angles=[-90+72*i for i in range(5)]
        positions=[(4.43,1.10),(7.41,2.31),(6.73,4.57),(2.13,4.57),(1.45,2.31)]
    half=18 if semi else 34.5
    inner=.57
    for index,a,(tx,ty) in zip(order,angles,positions,strict=True):
        p=points[index]
        k=p["seq"]
        c=("70ABC7","D18491","779FAD","85AF9B","9EBACD")[order.index(index)] if variant=="city" else accent
        f.ring(f"radial_track_{k}",x,y,r,inner,a-half,a+half,"D7E9F1")
        end=inner+(r-inner)*p["value"]/maximum
        f.ring(f"radial_mark_{k}",x,y,end,inner,a-half,a+half,c,p)
        start=polar(x,y,r+.025,a)
        tip=(tx,ty+.53) if tx==x else (tx+(.47 if tx<x else -.47),ty+.20)
        f.line(f"radial_guide_{k}",start,tip,"819FAC",.75,p)
        f.label(p,tx-1.02,ty,2.04,h=.23,size=13)
        f.value(p,tx-.60,ty+.29,1.2,h=.26,size=16)
    if variant.startswith("camera"):
        aperture(f,"camera",x,y,.45,accent)
    elif variant=="city":
        f.disc("city_pin",x,y-.07,.25,"DBB76C")
        f.polygon("city_tip",[(x-.205,y+.04),(x+.205,y+.04),(x,y+.32)],"DBB76C")
        f.disc("city_pin_hole",x,y-.06,.11,WHITE)
    else:
        f.rect("paper_body",x-.28,y-.54,.57,.66,WHITE)
        f.rect("paper_tray",x-.45,y+.06,.90,.27,accent)
        for i in range(3):
            f.line(f"paper_line_{i}",(x-.19,y-.40+.12*i),(x+.19,y-.40+.12*i),accent,1.15)
    return f


def swim_men(title,points):
    f=Figure(8.1,4.65,title,"F6FAFC",note="三项各自为男性消费者销量占比")
    x,y=4.05,3.68
    f.ring("swim_connector",x,y,1.59,1.562,180,360,"86AFC7")
    positions=((270,4.05,1.14),(180,1.21,3.00),(360,6.89,3.00))
    for p,(angle,tx,ty) in zip(points,positions,strict=True):
        a,b=polar(x,y,1.58,angle)
        f.disc(f"swim_tie_{p['seq']}",a,b,.073,"72A7C4",p)
        f.line(f"swim_lead_{p['seq']}",(a,b),(tx+(.48 if tx<x else -.48 if tx>x else 0),ty+.53),"90B3C9",1,p)
        f.label(p,tx-.90,ty,1.80,size=14)
        f.value(p,tx-.71,ty+.32,1.42,size=16)
    f.polygon("shorts",[(3.46,2.57),(4.60,2.57),(4.92,3.79),(4.19,3.88),
              (4.03,3.48),(3.87,3.88),(3.17,3.79)],"75ABC9")
    f.rect("shorts_waist",3.46,2.57,1.14,.11,"D6B86B")
    for i in range(4):
        y1=2.87+.17*i
        f.line(f"swim_texture_left_{i}",(3.43-.038*i,y1),(3.96,y1),"A6CAD9",.9)
        f.line(f"swim_texture_right_{i}",(4.11,y1),(4.62+.052*i,y1),"A6CAD9",.9)
    return f


def buildings(title,points):
    f=Figure(10.6,4.65,title,"EFF7FA",note="楼身高度随对应市场的成交额占比变化")
    for i,p in enumerate(points):
        k=p["seq"]
        x=1.08+2.10*i
        base=3.74
        height=2.22*p["value"]/.40
        top=base-height
        f.rect(f"building_{k}",x-.33,top,.52,height,"68AACA",p)
        f.rect(f"tower_{k}",x+.21,top+height*.40,.23,height*.60,"86BBCE",p)
        f.polygon(f"roof_{k}",[(x-.37,top),(x-.08,top-.17),(x+.24,top)],"70ACC1",p)
        for j in range(3):
            yy=top+.13*height+j*.22*height
            for m in range(2):
                f.rect(f"window_{k}_{j}_{m}",x-.24+.22*m,yy,.09,.10*height,"EAF4F8",p)
        f.value(p,x-.58,top-.45,1.16,h=.27,size=16)
        f.label(p,x-.90,3.90,1.80,h=.41,size=13,wrap=True)
    return f


def branches(title,points):
    growth_only=all(p["unit"]=="fraction" for p in points)
    note="标记长度采用共同刻度" if growth_only else "各地区用共同的倍数刻度"
    f=Figure(9.65,4.13,title,"FCF8EF",note=note)
    length=max(p["value"] for p in points)
    for i,p in enumerate(points):
        k=p["seq"]
        x=.99+i*1.92
        to=2.81
        start=to-.34-1.12*p["value"]/length
        shade="C77E45" if i%2==0 else "A97A42"
        t=1.02+.09*abs(i-2)
        f.line(f"link_v_{k}",(x,t),(x,start),"D5CABA",1,p)
        if i!=2:
            f.line(f"link_h_{k}",(x,t),(4.82+(i-2)*.11,t),"D5CABA",1,p)
        f.line(f"stem_{k}",(x,start),(x,to),shade,3,p)
        f.disc(f"pin_rim_{k}",x,to,.075,shade,p)
        f.disc(f"pin_clear_{k}",x,to,.037,"FFF7EC",p)
        f.value(p,x-.66,3.00,1.32,h=.30,size=17)
        f.label(p,x-.83,3.42,1.66,h=.30,size=13,wrap=True)
    return f


def landscape(title,points,variant):
    port=variant=="port"
    pale,mark=("234673","D9ECF6") if port else (
        ("F3F7ED","A8C08A") if variant=="green" else ("EAF4FC","75A5C6"))
    width=10.8
    f=Figure(width,3.83,title,pale,title_color=WHITE if port else INK,
             note="全国 · 单位：亿吨" if port else "各项共用零基线")
    maximum=max(p["value"] for p in points)
    pitch=(width-.58)/len(points)
    text_color=WHITE if port else INK
    f.line("hill_base",(.29,2.85),(width-.29,2.85),"8CA9BD",1.1)
    for i,p in enumerate(points):
        x=.29+(i+.5)*pitch
        h=1.47*p["value"]/maximum
        points_xy=[]
        for j in range(-30,31):
            u=j/30
            curve=(1-abs(u))**2.3 if port else max(0,1-u*u)**1.6
            points_xy.append((x+u*pitch*.42,2.85-h*curve))
        f.polygon(f"hill_{p['seq']}",points_xy,mark,p)
        f.value(p,x-pitch*.44,2.85-h-.33,pitch*.88,h=.28,size=16,color=text_color)
        f.label(p,x-pitch*.46,3.02,pitch*.92,h=.47,size=12,color=text_color,wrap=True)
    return f


def outdoor_icon(f,p,x,y,i):
    k=p["seq"]
    fill="E8F4F6"
    if i==0:
        f.polygon(f"mat_{k}",[(x-.26,y+.12),(x+.08,y-.25),(x+.29,y+.03),(x-.04,y+.30)],fill,p)
    elif i==1:
        f.polygon(f"wagon_{k}",[(x-.29,y-.17),(x+.24,y-.17),(x+.18,y+.09),(x-.22,y+.09)],fill,p)
        for j in (-1,1):
            f.disc(f"wheel_{k}_{j}",x+j*.15,y+.17,.077,fill,p)
    elif i==2:
        f.polygon(f"basket_{k}",[(x-.28,y-.10),(x+.28,y-.10),(x+.17,y+.21),(x-.17,y+.21)],fill,p)
        f.ring(f"basket_loop_{k}",x,y-.07,.17,.13,180,360,fill,p)
    elif i==3:
        f.rect(f"suitcase_{k}",x-.21,y-.12,.42,.36,fill,p)
        f.ring(f"suitcase_handle_{k}",x,y-.12,.095,.061,180,360,fill,p)
        for j in (-1,1):
            f.line(f"suitcase_rail_{k}_{j}",(x+j*.098,y-.078),(x+j*.098,y+.20),"74B2C6",1.3,p)
            f.disc(f"suitcase_wheel_{k}_{j}",x+j*.14,y+.27,.035,fill,p)
    else:
        f.rect(f"bag_{k}",x-.19,y-.14,.38,.41,fill,p)
        f.ring(f"bag_loop_{k}",x,y-.12,.102,.064,180,360,fill,p)
        f.rect(f"bag_pocket_{k}",x-.13,y+.073,.26,.11,"6FABC0",p)


def outdoor(title,points):
    f=Figure(8.65,5.46,title,"EDF7F9",note="浅蓝线长对应同比增速")
    for i,p in enumerate(points):
        k=p["seq"]
        y=1.24+.83*i
        f.disc(f"outdoor_badge_{k}",.98,y,.34,"70AEC7",p)
        outdoor_icon(f,p,.98,y,i)
        f.line(f"outdoor_growth_{k}",(1.38,y+.21),(1.38+4.92*p["value"]/1.30,y+.21),"81B5CC",3,p)
        f.label(p,1.48,y-.15,2.46,h=.27,size=14)
        f.value(p,6.91,y-.11,1.12,h=.27,size=17)
    return f


def industry_groups(title,points):
    f=Figure(13.0,4.4,title,"F8F4F0",note="每组保留原报的三个商品及其成交额同比增速")
    for j,(series,rows) in enumerate(groups(points)):
        left=.29+j*3.14
        colors=("7285A6","7E91A8","9C97AD","A58AA7")
        f.rect(f"unit_{j}",left,.97,2.98,3.09,"F3EBE7")
        f.text(f"series_{j}",series,left,1.10,2.98,.29,14,colors[j],bold=True)
        for i,p in enumerate(rows):
            k=p["seq"]
            y=1.74+i*.86
            x=left+.44
            if j==0:
                f.disc(f"group_mark_{k}",x,y+.14,.26,colors[j],p)
            else:
                sides=(0,6,7,4)[j]
                f.polygon(f"group_mark_{k}",[polar(x,y+.14,.27,-90+q*360/sides)
                          for q in range(sides)],colors[j],p)
            f.label(p,left+.79,y-.04,2.09,h=.27,size=12)
            f.value(p,left+.79,y+.26,2.09,h=.26,size=15)
    return f


def radar_index(title,points,*, trace=False, rate=False):
    f=Figure(8.5,6.18,title,"FAF7EE" if trace else "F4F8F6",
             note=("轮廓按原报位置复绘 · 五项沿用原单位，原报未明示共享尺" if trace else
                   "各轴共用零点和 0–1000% 同比增速刻度" if rate else "各轴共用零点和相同的刻度"))
    x,y,r=4.25,3.34 if rate else 3.19,1.55
    n=len(points)
    if trace:
        points=[points[i] for i in (0,2,3,4,1)]
    elif not rate and n==5:
        points=[points[i] for i in (0,2,3,4,1)]
    angles=[-90+360*i/n for i in range(n)]
    for fraction,color in ((1,"C6D5CE"),(.67,"D3E0D6"),(.33,"CFDCD3")):
        vertices=[polar(x,y,r*fraction,a) for a in angles]
        for j,(a,b) in enumerate(zip(vertices,vertices[1:]+vertices[:1],strict=True)):
            f.line(f"radar_band_{fraction}_{j}",a,b,color,1.1)
    for i,a in enumerate(angles):
        f.line(f"axis_{i}",(x,y),polar(x,y,r,a),"CBD8D0",.9)
    fractions=(.72,.51,.47,.34,.24) if trace else tuple(
        p["value"]/(10 if rate else 8 if max(p["value"] for p in points)>1 else 1) for p in points)
    vertices=[polar(x,y,r*f,a) for f,a in zip(fractions,angles,strict=True)]
    f.polygon("radar_outline",vertices,"E4C783" if trace else "A7C0AD")
    for i,(p,a,position) in enumerate(zip(points,angles,vertices,strict=True)):
        tx,ty=polar(x,y,2.42,a)
        ty=max(1.06,min(5.36,ty-.04))
        f.disc(f"radar_point_{p['seq']}",*position,.048,"9E7B43" if trace else "608A72",p)
        f.label(p,tx-1.03,ty,2.06,h=.37,size=12,wrap=True)
        f.value(p,tx-.68,ty+.415,1.36,h=.25,size=16)
    return f


def two_half_shares(title,points):
    parts=list(groups(points))
    if len(parts)!=2 or any(len(rows)!=5 for _,rows in parts):
        raise ValueError("The source marks require two groups of five shares")
    f=Figure(11.1,5.36,title,"FFF8F2",note="左组按年龄段，右组为原报列出的前五个省份")
    for j,(series,rows) in enumerate(parts):
        x=2.88+5.34*j
        y=3.89
        c=("DC967C","DBB069")[j]
        f.text(f"series_{j}",series,x-1.73,1.00,3.46,.34,16,INK,bold=True)
        for i,p in enumerate(rows):
            a=198+36*i
            k=p["seq"]
            f.ring(f"half_track_{k}",x,y,1.63,.66,a-17,a+17,"F2E2D5")
            f.ring(f"half_mark_{k}",x,y,.66+.97*p["value"]/.65,.66,a-17,a+17,c,p)
            tx,ty=polar(x,y,2.01,a)
            ty=max(1.40,ty-.13)
            f.label(p,tx-.67,ty,1.34,h=.25,size=11)
            f.value(p,tx-.52,ty+.29,1.04,h=.23,size=14)
    return f


def gender_panels(title,points):
    f=Figure(7.7,4.67,title,"F0F6FA",note="男性与女性分两列，分别列出增速和占比")
    for i,(series,rows) in enumerate(groups(points)):
        x=2.01+3.68*i
        c=("6797A3","CB8D87")[i]
        f.rect(f"gender_panel_{i}",x-1.57,1.02,3.14,3.24,"E6F0F3" if i==0 else "F5E8EA")
        f.text(f"series_{i}",series,x-1.22,1.18,2.44,.31,16,INK,bold=True)
        for j,p in enumerate(rows):
            k=p["seq"]
            y=2.40+1.02*j
            f.ring(f"gender_track_{k}",x,y,.57,.52,180,360,"BDCFD1")
            f.ring(f"gender_mark_{k}",x,y,.57,.51,180,180+180*p["value"],c,p)
            f.value(p,x-.54,y-.21,1.08,h=.26,size=15)
            f.label(p,x-1.18,y+.16,2.36,h=.23,size=13)
    return f


def flower_shares(title,points):
    f=Figure(16,8.62,title,"EEF6F9",note="六个行业分别计算构成，每个花瓣环加总为 100%")
    hues={"食品饮料":"86B7CE","数码":"A08BAA","礼品卡":"E8AA7F","日用品":"ABA4C8",
          "家用电器":"E9A58C","生鲜":"EDCE75","营养健康":"94C4B5"}
    for g,(series,rows) in enumerate(groups(points)):
        col,row=g%3,g//3
        x,y=.29+5.24*col,.99+3.73*row
        f.rect(f"flower_panel_{g}",x,y,5.11,3.55,"F9FCFD")
        f.text(f"series_{g}",series,x+.08,y+.12,4.98,.31,14,NAVY,bold=True)
        cx,cy=x+1.48,y+2.02
        angle=-90
        if not math.isclose(sum(p["value"] for p in rows),1,abs_tol=1e-7):
            raise ValueError(f"Source shares for {series} must sum to 100%")
        for i,p in enumerate(rows):
            k=p["seq"]
            end=angle+360*p["value"]
            count=max(3,math.ceil((end-angle)/4))
            outer=[polar(cx,cy,1.12+.125*math.cos(math.radians(8*a)),a)
                   for a in (angle+(end-angle)*j/count for j in range(count+1))]
            f.polygon(f"flower_mark_{k}",outer+arc(cx,cy,.63,end,angle),hues[p["label"]],p)
            line=y+.68+.355*i
            f.rect(f"legend_swatch_{k}",x+2.93,line+.028,.13,.16,hues[p["label"]],p)
            f.label(p,x+3.11,line,1.03,h=.22,size=11)
            f.value(p,x+4.25,line,.62,h=.22,size=12)
            angle=end
    return f


def growth_badges(title,points):
    f=Figure(11.0,5.8 if len(points)>5 else 4.1,title,"EDF6FA",
             note="增速按同一口径比较，1倍 = 100%")
    highest=max(p["value"] for p in points)
    count=min(5,len(points))
    for p in points:
        idx=p["seq"]-1
        j,k=divmod(idx,count)
        x=1.12+k*2.18
        y=2.07+j*2.04
        r=.55*math.sqrt(p["value"]/highest)
        f.disc(f"growth_title_{p['seq']}",x,y,r,"86B3C6",p)
        f.value(p,x-.57,y-r-.32,1.14,h=.24,size=15)
        f.label(p,x-1.02,y+.64,2.04,h=.37,size=12,wrap=True)
    return f


def market_stack(title,points):
    f=Figure(9.95,4.55,title,"F2F8FB",note="五段同属一个总体，长度按成交额占比绘制")
    if not math.isclose(sum(p["value"] for p in points),1):
        raise ValueError("Market composition must sum to 100%")
    start=.52
    colors=("5E9FC1","70A7CC","79B6CA","8DC1C6","A6CED5")
    for i,p in enumerate(points):
        k=p["seq"]
        w=(f.width-1.04)*p["value"]
        f.rect(f"market_{k}",start,3.22,w,.65,colors[i],p)
        x=1.03+i*1.97
        f.label(p,x-.88,1.49,1.76,h=.44,size=13,wrap=True)
        f.value(p,x-.57,2.03,1.14,h=.28,size=16)
        f.line(f"market_link_{k}",(x,2.41),(start+w*.5,3.18),"78A6B9",1,p)
        start+=w
    return f


LAYOUTS={
    "province_pins":pins, "cargo_panels":lambda t,p:port_panels(t,p,cargo=True),
    "berth_panels":port_panels, "regional_wheel":lambda t,p:radiator(t,p,"city"),
    "paper_fan":lambda t,p:radiator(t,p,"paper"), "office_fan":lambda t,p:radiator(t,p,"office"),
    "camera_share":lambda t,p:radiator(t,p,"camera_share"), "camera_growth":lambda t,p:radiator(t,p,"camera_growth"),
    "swim_men":swim_men, "market_buildings":buildings, "growth_branches":branches,
    "port_landscape":lambda t,p:landscape(t,p,"port"), "blue_landscape":lambda t,p:landscape(t,p,"blue"),
    "green_landscape":lambda t,p:landscape(t,p,"green"), "outdoor_icons":outdoor,
    "industrial_groups":industry_groups, "trace_index_radar":lambda t,p:radar_index(t,p,trace=True),
    "unit_index_radar":radar_index, "growth_radar":lambda t,p:radar_index(t,p,rate=True),
    "two_half_shares":two_half_shares, "gender_panels":gender_panels, "flower_shares":flower_shares,
    "growth_badges":growth_badges, "market_stack":market_stack,
}
