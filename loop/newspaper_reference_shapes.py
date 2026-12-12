"""Editable layouts for the development cases still falling back to generic charts."""
from math import ceil, sqrt

from loop.newspaper_inline_art import podium, wrap_product
from loop.newspaper_visual import Figure, WHITE, arc, groups, polar


BLUE = "4D89A4"
PALE = "DCEAF0"
GREEN = "719E63"
ORANGE = "B16C35"


def grid_labels(figure, point, x, y, width=1.66, size=13):
    figure.text(f"label_{point['seq']}", wrap_product(point["label"], 8),
                x-width/2, y, width, .47, size, point=point)


def capsule(figure, name, x, y, width, height, fill, point=None):
    r = min(width, height)/2
    if width >= height:
        path = arc(x+width-r, y+r, r, -90, 90) + arc(x+r, y+r, r, 90, 270)
    else:
        path = arc(x+r, y+r, r, 180, 360) + arc(x+r, y+height-r, r, 0, 180)
    figure.polygon(name, path, fill, point)


def measure_columns(title, points, theme):
    color, background = {
        "capsule": ("778EB4", "F2F5FB"), "service": ("4F8FA6", "EBF5FA"),
        "stripe": ("6194A9", "FAF1E6"), "screw": ("BE873F", "FCF5E9"),
    }[theme]
    note="螺纹杆高度按原报标注的百分比绘制" if theme=="screw" else "柱高从同一零点起算"
    figure = Figure(10.85, 5.20 if theme=="screw" else 4.95, title, background, note=note)
    baseline, full = 3.97, 2.65
    if theme=="screw":
        baseline-=.12
    maximum = max(p["value"] for p in points)
    figure.line("baseline", (.38, baseline), (10.47, baseline), "9DB6BE", 1)
    for i, p in enumerate(points):
        k, x = p["seq"], 1.25+2.09*i
        h = full*p["value"]/maximum
        y = baseline-h
        if theme in {"capsule", "service"}:
            capsule(figure, f"mark_{k}", x-.36, y, .72, h, color, p)
            if theme == "service":
                capsule(figure, f"wall_{k}", x-.30, y+.057, .60, h-.114, "8BB6C4", p)
                capsule(figure, f"center_{k}", x-.26, y+.092, .52, h-.184, color, p)
        elif theme=="stripe":
            figure.rect(f"mark_{k}", x-.32, y, .64, h, color, p)
            for j in range(1, ceil(h/.10)):
                dy = j*.10
                figure.line(f"thread_{k}_{j}", (x-.32,y+dy), (x+.32,y+dy), PALE, .75,p)
        else:
            figure.polygon(f"mark_{k}",[(x-.32,y+.06),(x-.25,y),(x+.25,y),(x+.32,y+.06),
                           (x+.32,baseline),(x-.32,baseline)],"AE7033",p)
            figure.rect(f"shaft_light_{k}",x-.27,y+.07,.20,h-.07,"C88D42",p)
            for j in range(1,ceil((h-.08)/.081)):
                dy=j*.081
                figure.line(f"thread_{k}_{j}",(x-.315,y+dy),(x+.315,y+dy+.062),"F7D794",1.15,p)
            figure.rect(f"nut_collar_{k}",x-.39,baseline,.78,.065,"E7BC71",p)
            figure.polygon(f"nut_top_{k}",[(x-.39,baseline+.065),(x+.39,baseline+.065),
                           (x+.57,baseline+.15),(x-.57,baseline+.15)],"F1CC86",p)
            for j,(left,width,color) in enumerate(((-.57,.24,"EABB68"),(-.33,.66,"F3D698"),(.33,.24,"DDA65D"))):
                figure.rect(f"nut_facet_{k}_{j}",x+left,baseline+.15,width,.26,color,p)
        figure.value(p, x-.85, y-.32, 1.70, size=16)
        if theme=="screw":
            name=p["label"]
            figure.text(f"label_{k}",f"{name[:4]}\n{name[4:]}",x-.99,4.43,1.98,.51,14,point=p)
        else:
            grid_labels(figure,p,x,4.15,1.95)
    return figure


def route_rows(title, points):
    figure = Figure(8.8, 4.82, title, "EDF6F6",
                    note="路线长度对应里程 · 共用零点")
    maximum=max(p["value"] for p in points)
    for i,p in enumerate(points):
        k, y = p["seq"], 1.16+i*.67
        width=5.52*p["value"]/maximum
        capsule(figure,f"mark_{k}",1.80,y,width,.44,"A9C9C5",p)
        capsule(figure,f"route_inside_{k}",1.825,y+.026,width-.05,.388,"F5FAF9",p)
        for j in range(int((width-1.53)/.15)):
            x=1.96+.15*j
            figure.line(f"route_dash_{k}_{j}",(x,y+.22),(x+.09,y+.22),"8DAEAB",1.1,p)
        figure.label(p,.34,y+.10,1.30,size=15)
        figure.value(p,1.80+width-1.35,y+.09,1.2,size=15)
    return figure


def checkbox_rows(title, points):
    figure=Figure(9.2,5.0,title,"FAF3E9",note="多选调查 · 同一行显示时段和选择比例")
    for i,p in enumerate(points):
        k,y=p["seq"],1.12+i*.69
        figure.rect(f"row_{k}",.48,y,8.24,.57,"FDFBF6",p)
        figure.rect(f"mark_{k}",.75,y+.145,.24,.24,ORANGE,p)
        figure.rect(f"box_inside_{k}",.776,y+.171,.188,.188,"FDFBF6",p)
        figure.label(p,1.21,y+.16,5.57,h=.27,size=15)
        figure.value(p,6.84,y+.16,1.57,size=17)
    return figure


def purchase_marks(title, points, rings=False):
    figure=Figure(12.20,6.15,title,"FDF7EE",note="各选项独立使用 0–100% 刻度")
    for i,p in enumerate(points):
        k=p["seq"]
        x,y=1.40+(i%5)*2.34,1.10+(i//5)*2.38
        fraction=p["value"]
        if rings:
            figure.ring(f"track_{k}",x,y+.66,.55,.47,-90,270,"EDD8C5")
            figure.ring(f"mark_{k}",x,y+.66,.55,.47,-90,-90+fraction*360,ORANGE,p)
            figure.value(p,x-.51,y+.53,1.02,size=17)
        else:
            figure.rect(f"track_{k}",x-.15,y+.23,.30,1.03,"E9DCC5")
            h=1.03*fraction
            figure.rect(f"mark_{k}",x-.15,y+1.26-h,.30,h,ORANGE,p)
            figure.disc(f"cap_{k}",x,y+1.26-h,.15,ORANGE,p)
            figure.disc(f"cap_inner_{k}",x,y+1.26-h,.087,"FDF7EE",p)
            figure.value(p,x-.58,y,1.16,size=16)
        grid_labels(figure,p,x,y+1.42,2.17)
    return figure


def vineyard_bubbles(title,points):
    magnitudes=[p["value"] for p in points]  # Both '倍' and normalized '%' use the same ratio.
    maximum=max(magnitudes)
    figure=Figure(8.35,5.70,title,"F8F8EB",note="圆面积按同比增速绘制 · 空心箭头标出已知下限")
    figure.polygon("distant_ridge",[(0,3.74),(1.58,2.28),(2.42,2.72),(3.58,1.53),(5.20,3.48),
                      (6.75,2.99),(8.35,3.89),(8.35,4.94),(0,4.94)],"DFE9E9")
    figure.polygon("snowline",[(2.65,2.60),(3.58,1.53),(4.51,2.64),(4.01,2.40),
                      (3.72,2.53),(3.39,2.22),(3.08,2.48)],"F7FAF6")
    figure.polygon("foothills",[(0,4.15),(1.28,3.86),(2.90,4.20),(4.77,3.93),(6.39,4.02),
                      (8.35,3.55),(8.35,5.70),(0,5.70)],"E6D8B4")
    figure.polygon("slope",[(0,4.86),(1.24,4.46),(2.85,5.06),(4.47,4.80),(5.90,5.10),
                      (7.20,4.96),(8.35,4.62),(8.35,5.70),(0,5.70)],"D5BB8D")
    for p,magnitude,(x,y) in zip(points,magnitudes,((4.48,3.02),(1.46,2.92),(7.25,4.20)),strict=True):
        k=p["seq"]
        radius=1.35*sqrt(magnitude/maximum)
        figure.disc(f"mark_{k}",x,y,radius,"81963A",p)
        for j,(fraction,offset,color) in enumerate(((.945,.025,"AEC25F"),(.80,.065,"C2D17A"),
                                                    (.64,.105,"DBE399"),(.45,.15,"E9EDAF"))):
            figure.disc(f"grape_skin_{k}_{j}",x-offset*radius,y-offset*radius,radius*fraction,color,p)
        if p["relation"]=="lower_bound":
            figure.ring(f"bound_circle_{k}",x,y,radius+.07,radius+.044,0,360,"617638",p)
            figure.chevron(f"bound_{k}",(x,y-radius-.14),-90,"617638",p)
            figure.label(p,x-.96,y-.35,1.92,h=.30,size=18)
            figure.value(p,x-.96,y+.05,1.92,h=.33,size=21)
        else:
            figure.label(p,x-.88,y+radius+.10,1.76,h=.25,size=15)
            figure.value(p,x-.88,y+radius+.41,1.76,h=.30,size=17)
    return figure


def half_discs(title,points,peaks=False,inside=False):
    figure=Figure(11,4.52,title,"F2F7FA",
                  note="丘峰高度对应同比增速" if peaks else "半圆面积与各项的数值成比例")
    maximum=max(p["value"] for p in points)
    baseline=3.44
    figure.line("baseline",(.4,baseline),(10.6,baseline),"ABC3CC")
    for i,p in enumerate(points):
        k,x=p["seq"],1.26+i*2.12
        ratio=p["value"]/maximum
        if peaks:
            h=1.6*ratio
            coords=[(x+offset/30,baseline-h*(1-(offset/30)**2)**2) for offset in range(-30,31)]
            figure.polygon(f"mark_{k}",coords,BLUE,p)
        else:
            h=.98*sqrt(ratio)
            figure.ring(f"mark_{k}",x,baseline,h,0,180,360,"79AD81" if "生活电器" in title else "83B6CC",p)
        value_y=baseline-h*.60-.13 if inside else baseline-h-.35
        figure.value(p,x-.79,value_y,1.58,size=15 if inside else 16)
        grid_labels(figure,p,x,3.64,1.97)
    return figure


def half_fan(title,points,mode):
    colors=["79ACC6","89B8CD","94BFC9","90B9A3","7FA994"]
    if mode in {"office","appliance"}:
        metric="同比增速" if mode=="office" else "成交额占比"
        figure=Figure(10.4,6.65,title,"F0F7FA",note=f"彩色扇区的径向长度表示{metric}")
        x,y,r,inner,start=5.2,5.28,2.94,.57,180
        if mode=="appliance":
            inner=0
        headroom=max(p["value"] for p in points)
    else:
        figure=Figure(9.2,5.65,title,"F3F8F5",note="五项按统一刻度绘制 · 扇区径向长度表示占比")
        x,y,r,inner,start = (5.37,3.34,2.03,.66,90) if mode=="left" else (3.24,3.34,2.03,.66,-90)
        headroom=max(p["value"] for p in points)
    for i,p in enumerate(points):
        k=p["seq"]
        slot=len(points)-1-i if mode=="left" else i
        a,b=start+slot*36+1,start+(slot+1)*36-1
        middle=(a+b)/2
        end=inner+(r-inner)*p["value"]/headroom
        figure.ring(f"track_{k}",x,y,r,inner,a,b,"DFEBE9")
        figure.ring(f"mark_{k}",x,y,end,inner,a,b,colors[i],p)
        if mode in {"office","appliance"}:
            tx,ty=polar(x,y,r+.72,middle)
            ty=max(1.19,ty)
            figure.value(p,tx-.55,ty+.28,1.10,size=15)
            label_half_width=.93 if mode=="appliance" else .68
            figure.label(p,tx-label_half_width,ty-.02,2*label_half_width,size=13)
        else:
            tx,ty=(1.94,1.84+i*.74) if mode=="left" else (7.10,1.84+i*.74)
            lead=polar(x,y,r+.05,middle)
            edge=tx+(1.15 if mode=="left" else -1.15)
            figure.line(f"leader_{k}",lead,(edge,ty+.13),"A2BDB5",.85,p)
            figure.label(p,tx-1.1,ty-.04,2.2,size=14)
            figure.value(p,tx-.58,ty+.25,1.16,size=15)
    if mode=="office":
        figure.rect("cartridge",x-.39,y-.46,.78,.29,BLUE)
        figure.rect("cartridge_top",x-.20,y-.52,.40,.12,"A0C6D3")
        figure.disc("cartridge_hub",x,y-.32,.08,"D8EDF4")
    return figure


def linked_breakdown(title,points,age=False):
    color="AF8642" if age else "97779C"
    note="分年龄看 · 消费额同比增长" if age else "分地区显示各项同比增速"
    figure=Figure(10.75,4.48,title,"F7F7FB",note=note)
    for i,p in enumerate(points):
        k,x=p["seq"],1.19+i*2.09
        rail=2.76+abs(i-2)*.24 if age else 1.40+abs(i-2)*.17
        y=2.00 if age else 3.10
        figure.line(f"mark_{k}",(x,y),(x,rail),color,2,p)
        if i!=2:
            target=5.37+(.19+.12*abs(i-2))*(1 if i>2 else -1)
            figure.line(f"trace_{k}",(x,rail),(target,rail),"B8B4C6",.85,p)
        figure.disc(f"terminal_{k}",x,y,.091,color,p)
        figure.disc(f"terminal_inside_{k}",x,y,.05,"F7F7FB",p)
        figure.label(p,x-.93,1.11 if age else 3.79,1.86,h=.31,size=15)
        figure.value(p,x-.70,1.56 if age else 3.31,1.40,size=16)
    return figure


def percent_stems(title,points):
    figure=Figure(10.45,4.23,title,"F6F8F4",note="细线长度表示同比增速 · 各年龄段共用零点")
    maximum=max(p["value"] for p in points)
    for i,p in enumerate(points):
        k,y=p["seq"],1.26+i*.66
        x=2.66+5.69*p["value"]/maximum
        figure.line(f"mark_{k}",(2.66,y+.10),(x,y+.10),"C69F4D",2.2,p)
        figure.disc(f"terminal_{k}",x,y+.10,.093,"C69F4D",p)
        figure.label(p,.32,y-.04,2.16,h=.25,size=15)
        figure.value(p,x+.15,y-.05,1.07,size=16)
    return figure


def service_timeline(title,points):
    figure=Figure(8.78,5.72,title,"F1F7FA",
                  note="单位：亿元人民币 · 线段长度对应金额")
    colors=["476D96","CD7A4D","579EAA","496779","7D8783"]
    max_value=max(p["value"] for p in points)
    figure.line("timeline",(7.12,1.05),(7.12,5.26),"89A2AE",1.4)
    for i,p in enumerate(points):
        k,y=p["seq"],1.45+i*.88
        length=4.26*p["value"]/max_value
        x=7.12-length
        color=colors[i]
        figure.line(f"mark_{k}",(x,y),(7.12,y),color,1.7,p)
        figure.disc(f"timeline_ball_{k}",x,y,.13,color,p)
        figure.disc(f"timeline_pin_{k}",7.12,y,.085,color,p)
        figure.label(p,7.35,y-.14,1.05,h=.28,size=15)
        figure.value(p,x-1.61,y-.14,1.43,h=.28,size=16)
    return figure


def tire_cards(title,points):
    figure=Figure(10.12,6.98,title,"F5F2EE",note="轮胎大小随同比增速变化")
    maximum=max(p["value"] for p in points)
    slots=((3.24,1.77),(6.92,1.77),(1.78,4.46),(5.06,4.46),(8.34,4.46))
    for p,(x,y) in zip(points,slots,strict=True):
        k=p["seq"]
        r=.86*sqrt(p["value"]/maximum)
        upper=[(a,y+(b-y)*.47) for a,b in arc(x,y,r,0,360)]
        lower=[(a,b+.44*r) for a,b in upper]
        front_count=len(upper)//2+1
        figure.polygon(f"tire_wall_{k}",upper[:front_count]+lower[:front_count][::-1],"534D4A",p)
        for j in range(10):
            first=3+3*j
            a,b=upper[first]
            c,d=lower[first+2]
            figure.line(f"tread_{k}_{j}",(a,b+.05*r),(c,d-.06*r),"B7ADAA",1.05,p)
        figure.polygon(f"mark_{k}",upper,"817673",p)
        hole=[(a,y+(b-y)*.47) for a,b in arc(x,y,.58*r,0,360)]
        figure.polygon(f"tire_empty_{k}",hole,"F5F2EE",p)
        figure.label(p,x-.92,y+.99,1.84,h=.25,size=15)
        figure.value(p,x-.69,y+1.32,1.38,size=18)
    return figure


def patent_branches(title,points):
    figure=Figure(11.5,5.57,title,"F2F7E9",note="圆内标示各类别的专利有效量 · 单位：万件")
    xs=(1.25,3.50,5.75,8.0,10.25)
    ys=(3.07,2.39,1.98,2.20,2.66)
    for p,x,y in zip(points,xs,ys,strict=True):
        k=p["seq"]
        figure.line(f"branch_{k}",(5.75,5.04),(x,y),"88A75D",1.7,p)
        figure.disc(f"mark_{k}",x,y,.95,GREEN,p)
        figure.text(f"label_{k}",wrap_product(p["label"],6),x-.79,y-.44,1.58,.47,12,WHITE,point=p)
        figure.value(p,x-.67,y+.14,1.34,h=.30,size=16,color=WHITE)
    figure.disc("branch_origin",5.75,5.04,.08,"5D823E")
    return figure


def twin_radar(title,points):
    figure=Figure(7.45,10.96,title,"F6F9FB",note="两组共用 0–50% 刻度")
    x,r=3.725,1.45
    for (name,rows),y,color in zip(groups(points),(3.26,8.14),(GREEN,BLUE),strict=True):
        k0=rows[0]["seq"]
        figure.rect(f"radar_panel_{k0}",.24,y-2.34,6.97,4.82,"F1F5EA" if name=="主力品类" else "EBF4F8")
        figure.text(f"group_{k0}",name,x-1.25,y+2.14,2.50,.30,17,color,bold=True)
        for i in range(1,6):
            radius=r*i/5
            figure.ring(f"radar_grid_{name}_{i}",x,y,radius,radius-.012,0,360,"D8E3E7")
        coords=[]
        for i,p in enumerate(rows):
            k=p["seq"]
            angle=-90+i*72
            tip=polar(x,y,r,angle)
            point=polar(x,y,r*p["value"]/.50,angle)
            tx,ty=polar(x,y,2.30,angle)
            ty=max(.98,ty)
            figure.line(f"radar_axis_{k}",(x,y),tip,"BDCDD3",1,p)
            coords.append((k,p,point))
            figure.label(p,tx-.72,ty,1.44,size=14)
            figure.value(p,tx-.62,ty+.31,1.24,size=17)
        figure.polygon(f"radar_fill_{name}",[point for _,_,point in coords],"C8DABB" if name=="主力品类" else "B3D3E6")
        for i,(k,p,point) in enumerate(coords):
            figure.line(f"radar_side_{k}",point,coords[(i+1)%len(coords)][2],color,1.6,p)
            figure.disc(f"mark_{k}",*point,.064,color,p)
    return figure


def pool_seats(title,points):
    figure=Figure(11.6,4.76,title,"F2F7FB",note="每张泳池座椅对应一类泳装或装备")
    figure.rect("pool_edge",.28,3.70,11.04,.075,"86B8CC")
    for i,p in enumerate(points):
        k,x=p["seq"],1.44+i*2.18
        figure.polygon(f"chair_back_{k}",[(x-.40,2.59),(x-.11,1.57),(x+.57,1.70),(x+.35,2.65)],"DABFC5",p)
        figure.polygon(f"mark_{k}",[(x-.68,2.77),(x-.40,2.59),(x+.35,2.65),(x+.14,2.91)],"E9D7DB",p)
        for j,(a,b) in enumerate(((x-.61,2.78),(x+.13,2.88),(x+.30,2.68))):
            figure.line(f"seat_leg_{k}_{j}",(a,b),(a-.09,b+.36),"83AFC6",2.5,p)
        figure.value(p,x-.78,1.04,1.56,size=17)
        grid_labels(figure,p,x,3.95,2.0)
    return figure



LAYOUTS = {
    "vineyard_bubbles": vineyard_bubbles, "route_rows": route_rows, "checkbox_rows": checkbox_rows,
    "capsule_columns": lambda t,p: measure_columns(t,p,"capsule"),
    "service_columns": lambda t,p: measure_columns(t,p,"service"),
    "striped_columns": lambda t,p: measure_columns(t,p,"stripe"),
    "screw_columns": lambda t,p: measure_columns(t,p,"screw"),
    "office_half_fan": lambda t,p: half_fan(t,p,"office"),
    "left_half_fan": lambda t,p: half_fan(t,p,"left"),
    "right_half_fan": lambda t,p: half_fan(t,p,"right"),
    "appliance_half_fan": lambda t,p: half_fan(t,p,"appliance"),
    "purchase_tabs": purchase_marks, "purchase_rings": lambda t,p: purchase_marks(t,p,True),
    "half_discs": half_discs, "growth_hills": lambda t,p: half_discs(t,p,True),
    "labelled_half_discs": lambda t,p: half_discs(t,p,inside=True),
    "age_circuit": lambda t,p: linked_breakdown(t,p,True),
    "region_circuit": linked_breakdown, "percent_stems": percent_stems,
    "tire_cards": tire_cards, "patent_branches": patent_branches, "service_timeline": service_timeline,
    "podium": podium, "twin_radar": twin_radar, "pool_seats": pool_seats,
}
