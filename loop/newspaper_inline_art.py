"""Source-aware motifs connected to editable data marks."""
import math

from loop.container_chart import _curve, clip_fill
from loop.newspaper_batch_visual import buildings, crate, landscape
from loop.newspaper_visual import BLUE, INK, NAVY, WHITE, Figure, aperture, barge, groups, polar


def title_anchor(f, x, y, color):
    f.ring("anchor_eye",x,y,.072,.038,0,359.95,color)
    f.line("anchor_shank",(x,y+.071),(x,y+.25),color,1.4)
    f.line("anchor_stock",(x-.102,y+.115),(x+.102,y+.115),color,1.25)
    f.ring("anchor_flukes",x,y+.101,.174,.139,10,170,color)


def berth_peaks(title,points):
    f=landscape(title,points,"port")
    next(e for e in f.elements if e.id=="note").text="全国 · 单位：个"
    title_anchor(f,3.98,.226,WHITE)
    return f


def topic_radar(title,points):
    f=Figure(8.78,5.9,title,"F7F4FA",note="五个省份的增速使用同一刻度")
    x,y,r=4.39,3.26,1.60
    angle=[-90+i*72 for i in range(5)]
    for i,rr in enumerate((r,r*.67,r*.33)):
        f.ring(f"grid_rim_{i}",x,y,rr,rr-.012,0,359.96,"D7CFE1")
    coords=[]
    for i,(a,p) in enumerate(zip(angle,points,strict=True)):
        f.line(f"spoke_{i}",(x,y),polar(x,y,r,a),"D2C8DE",.93)
        coords.append(polar(x,y,r*p["value"]/1.40,a))
    f.polygon("growth_radar_surface",coords,"BCA8CC")
    for i,(p,theta,c) in enumerate(zip(points,angle,coords,strict=True)):
        seq=p["seq"]
        tx,ty=polar(x,y,2.43,theta)
        ty=max(1.10,min(5.40,ty))
        f.disc(f"inline_mark_{seq}",*c,.055,"816FA0",p)
        f.label(p,tx-.78,ty,1.56,h=.24,size=14)
        f.value(p,tx-.69,ty+.31,1.38,h=.27,size=16)
    f.disc("grape_medallion",x,y,.35,"FAF7FD")
    for i,(dx,dy) in enumerate(((-.091,-.060),(.091,-.060),(0,.064))):
        f.disc(f"grape_{i}",x+dx,y+dy,.080,"B1BA71")
    f.line("grape_stem",(x,y-.12),(x+.065,y-.21),"708946",1.3)
    return f


def cargo_cards(title,points):
    f=Figure(7.7,3.85,title,"E8F3F8",title_color=NAVY,note="全国 · 单位：亿吨")
    for i,p in enumerate(points):
        x=1.31+2.54*i
        k=p["seq"]
        f.rect(f"cargo_panel_{k}",x-1.02,1.03,2.04,2.48,"DCECF4",p)
        crate(f,p,x,2.24)
        f.value(p,x-.79,1.25,1.58,h=.3,size=17,color=NAVY)
        f.label(p,x-.74,2.97,1.48,h=.27,size=14,color=NAVY)
    return f


def grapes(title,points):
    f=Figure(8.0,5.95,title,"F9FBEF",note="葡萄果粒面积按年龄段销量占比绘制")
    positions=((4.50,1.96,5.95,1.65),(2.75,3.08,1.36,2.68),(5.06,3.59,6.56,3.57),
               (3.35,4.41,1.82,4.34),(4.69,5.09,6.03,5.00))
    ordering=sorted(points,key=lambda p:p["value"],reverse=True)
    f.line("vine_stem",(3.87,1.74),(3.97,1.00),"789054",3)
    f.polygon("vine_leaf",_curve((3.88,1.52),((3.47,1.61),(3.24,1.27),(3.16,1.06)),
              ((3.49,.98),(3.75,1.18),(3.88,1.52))),"6C9A56")
    for i,(p,(x,y,tx,ty)) in enumerate(zip(ordering,positions,strict=True)):
        k=p["seq"]
        radius=.85*math.sqrt(p["value"]/ordering[0]["value"])
        f.disc(f"inline_mark_{k}",x,y,radius,"B8C451" if i%2==0 else "B0BD4A",p)
        f.disc(f"grape_light_{k}",x+radius*.26,y-radius*.30,radius*.226,"DDE4A1",p)
        f.label(p,tx-.82,ty,1.64,h=.24,size=13)
        f.value(p,tx-.55,ty+.29,1.10,h=.27,size=15)
    return f


NURSERY=((.23,0),(.77,0),(.85,.11),(.89,.89),(.77,1),(.23,1),(.11,.89),(.15,.11))
BAG=((.17,0),(.83,0),(1,1),(0,1))
HOME=((.5,0),(1,.39),(1,1),(0,1),(0,.39))
SCREEN=((0,0),(1,0),(1,1),(0,1))


def wrap_product(label,max_chars):
    return "\n".join(label[i:i+max_chars] for i in range(0,len(label),max_chars))


def theme_vessels(title,points,variant):
    themed={"milk":(NURSERY,"C4D8DD","E6CAA2"),"bag":(BAG,"B9CFDF","7FAFD0"),
            "screen":(SCREEN,"ADCADB","8BBAD4"),"house_blue":(HOME,"C8D8DD","79AECE"),
            "house_orange":(HOME,"E2D1C6","E7A66F")}
    profile,edge,accent=themed[variant]
    n=len(points)
    columns=5 if n>7 else n
    lines=math.ceil(n/columns)
    pitch=1.81 if columns>5 else 2.11
    w=.51+columns*pitch
    f=Figure(w,1.05+3.04*lines,title,"F4F9FB",note="每项使用独立的 0–100% 尺度")
    for i,p in enumerate(points):
        row,col=divmod(i,columns)
        x=.255+(col+.5)*pitch
        y=1.45+row*3.04
        k=p["seq"]
        width,height=(1.12,1.16) if variant!="screen" else (1.31,.92)
        mesh=lambda vertices,dx=0,dy=0,dw=0,dh=0:[
            (x-(width+dw)/2+u*(width+dw)+dx,y+v*(height+dh)+dy) for u,v in vertices]
        f.polygon(f"vessel_outer_{k}",mesh(profile,dy=-.035,dw=.076,dh=.079),edge,p)
        f.polygon(f"vessel_inside_{k}",mesh(profile),"F4FAFC",p)
        if p["value"]:
            f.polygon(f"inline_mark_{k}",mesh(clip_fill(profile,1,p["value"])),accent,p)
        if variant=="milk":
            f.rect(f"bottle_ring_{k}",x-.35,y-.096,.70,.066,edge,p)
            f.ring(f"bottle_cap_{k}",x,y-.119,.157,0,180,360,edge,p)
        elif variant=="bag":
            f.ring(f"bag_handle_{k}",x,y+.015,.23,.178,180,360,edge,p)
        elif variant=="screen":
            f.polygon(f"laptop_base_{k}",[(x-.66,y+height+.057),(x+.66,y+height+.057),
                       (x+.79,y+height+.16),(x-.79,y+height+.16)],edge,p)
        f.value(p,x-.55,y+height*.51,1.10,h=.27,size=16)
        label=wrap_product(p["label"],9 if pitch>=2 else 7)
        f.text(f"label_{k}",label,x-pitch*.48,y+1.38,pitch*.96,.67,11,point=p)
    return f


def ship_columns(title,points):
    f=Figure(9.95,5.01,title,"F7F3E9",note="柱高表示出口量，船形标记与对应年份共用位置 · 单位：万吨")
    maximum=max(p["value"] for p in points)
    for i,p in enumerate(points):
        k=p["seq"]
        x=1.03+1.96*i
        y=3.57
        height=2.41*p["value"]/maximum
        w=.64
        outline=[(x-w/2,y),(x-w/2,y-height+.20),*[(x+a,y-height+.20+b) for a,b in _curve(
            (-w/2,0),((-.25,-.20),(.25,-.20),(w/2,0)))],(x+w/2,y)]
        f.polygon(f"inline_mark_{k}",outline,"E5AB5E",p)
        f.value(p,x-.67,y-height-.29,1.34,h=.25,size=14)
        barge(f,f"carrier_{k}",x,y,.86,p)
        f.label(p,x-.64,4.29,1.28,h=.28,size=14)
    return f


def lens_row(title,points):
    f=Figure(9.96,4.07,title,"EAF4FA",note="每款摄影品类各用一枚镜头，外圈表示原报成交量占比")
    for i,p in enumerate(points):
        k=p["seq"]
        x=1.03+i*1.96
        y=2.02
        aperture(f,f"lens_{k}",x,y,.60,"71A5C1")
        f.ring(f"lens_track_{k}",x,y,.77,.689,0,359.95,"CDDFEB")
        if p["value"]:
            f.ring(f"inline_mark_{k}",x,y,.77,.689,-90,-90+360*p["value"],"527F9E",p)
        f.value(p,x-.59,2.94,1.18,h=.27,size=17)
        f.label(p,x-.82,3.29,1.64,h=.30,size=13)
    return f


def map_stems(title,points):
    f=Figure(9.45,4.1,title,"FAF8F4",note="定位标记连在对应省份的数据端点")
    f.line("pin_zero",(.37,3.31),(9.09,3.31),"C9D7E1",1)
    max_val=max(p["value"] for p in points)
    for i,p in enumerate(points):
        k=p["seq"]
        x=.98+1.86*i
        y=3.30-1.90*p["value"]/max_val
        f.line(f"inline_mark_{k}",(x,y),(x,3.31),"BFA881",1.3,p)
        f.disc(f"pin_{k}",x,y-.064,.114,"DF9078",p)
        f.polygon(f"pin_tip_{k}",[(x-.083,y),(x+.083,y),(x,y+.10)],"DF9078",p)
        f.disc(f"pin_center_{k}",x,y-.071,.047,WHITE,p)
        f.value(p,x-.62,y-.46,1.24,h=.25,size=15)
        f.label(p,x-.62,3.51,1.24,h=.27,size=14)
    return f


def house_orbit(title,points):
    f=Figure(8.2,6.1,title,"F4F8FB",note="按原报保留左右两列，圆点面积对应各省份占比")
    max_value=max(p["value"] for p in points)
    f.polygon("home_base",[(2.65,4.45),(4.68,4.45),(5.68,3.73),(3.62,3.73)],"AFCCD9")
    f.rect("refrigerator",3.41,1.53,.77,2.06,"7DA3B6")
    f.rect("refrigerator_top",3.48,1.66,.59,.91,"A2BBCB")
    f.rect("refrigerator_bottom",3.48,2.64,.59,.84,"ACC2CE")
    f.line("fridge_handle",(3.98,2.22),(3.98,2.5),"476F87",2)
    f.rect("washer",4.31,2.75,1.01,1.04,"E0EBEF")
    f.disc("washer_port",4.81,3.30,.319,"517B95")
    f.disc("washer_glass",4.81,3.30,.245,"8DB1C6")
    for i,p in enumerate(points):
        k=p["seq"]
        side,i=divmod(i,5)
        x=2.16 if side==0 else 6.05
        tx=.81 if side==0 else 7.38
        y=1.47+i*.87
        radius=.30*math.sqrt(p["value"]/max_value)
        f.disc(f"inline_mark_{k}",x,y,radius,"DA9387",p)
        f.disc(f"orbit_glint_{k}",x+radius*.18,y-radius*.27,radius*.34,"F4C2B3",p)
        f.line(f"orbit_link_{k}",(x+(.22 if side else -.22),y),
               (tx+(-.29 if side else .29),y),"CCB9B8",.74,p)
        f.label(p,tx-.49,y-.23,.98,h=.21,size=13)
        f.value(p,tx-.44,y+.047,.88,h=.22,size=14)
    return f


def growth_arrows(title,points):
    f=Figure(13.0,5.9,title,"F5FAFB",note="箭头高度表示增速，空心箭头保留下限 · 1倍 = 100%")
    shades=("74A978","70A7BC","DEA05D","CB696F","AD87B3","CB778F")
    order=[4,1,2,0,3,5]
    base=4.42
    maximum=max(p["value"] for p in points)
    for i,index in enumerate(order):
        p=points[index]
        k=p["seq"]
        x=1.17+i*2.14
        top=base-2.58*p["value"]/maximum
        c=shades[i]
        f.polygon(f"inline_mark_{k}",[(x-.115,base),(x+.115,base),(x+.115,top+.18),
                  (x+.25,top+.18),(x,top),(x-.25,top+.18),(x-.115,top+.18)],c,p)
        if p["relation"]=="lower_bound":
            f.polygon(f"arrow_hole_{k}",[(x-.126,top+.151),(x+.126,top+.151),(x,top+.061)],"F5FAFB",p)
            f.chevron(f"bound_{k}",(x,top-.04),-90,c,p)
        f.value(p,x-.63,top-.36,1.26,h=.25,size=15)
        f.label(p,x-.96,4.58,1.92,h=.51,size=12,wrap=True)
    f.line("growth_baseline",(.33,base),(12.67,base),"A9C1C1",1.5)
    return f


def trees(title,points):
    f=Figure(7.4,5.47,title,"E5F1FC",title_color="395B3C",note="平方米/人")
    positions=((1.26,1.98),(3.70,1.98),(6.14,1.98),(2.48,4.04),(4.92,4.04))
    for p,(x,y) in zip(points,positions,strict=True):
        k=p["seq"]
        for j,(a,b,r,c) in enumerate(((x-.18,y-.09,.33,"6B9E62"),(x+.29,y+.11,.23,"9BB855"))):
            f.disc(f"tree_crown_{k}_{j}",a,b,r,c,p)
            f.disc(f"tree_lobe_{k}_{j}",a-r*.42,b+.06,r*.68,c,p)
            f.line(f"tree_trunk_{k}_{j}",(a,b+.14),(a,b+.55),"3C7650",1.5,p)
        f.rect(f"inline_mark_{k}",x-.62,y+.48,1.24,.45,"F4D28E",p)
        f.value(p,x-.57,y+.56,1.14,h=.27,size=17)
        f.label(p,x-.63,y+1.01,1.26,h=.27,size=14)
    return f


def clouds(title,points):
    f=Figure(7.92,1.13+.52*len(points),title,"FBFAEF",note="云朵大小随对应项占比变化")
    maximum=max(p["value"] for p in points)
    for i,p in enumerate(points):
        k=p["seq"]
        y=1.12+i*.52
        x=6.14
        r=.222*math.sqrt(p["value"]/maximum)
        f.line(f"cloud_connector_{k}",(4.09,y+.15),(x-.03,y+.15),"C0C9B5",.67,p)
        f.disc(f"inline_mark_{k}",x,y+.12,r,"91BCA6",p)
        f.disc(f"cloud_left_{k}",x-.74*r,y+.12+.25*r,r*.70,"9CC5A9",p)
        f.disc(f"cloud_right_{k}",x+.74*r,y+.12+.33*r,r*.60,"9CC5A9",p)
        f.ring(f"cloud_swirl_{k}",x,y+.12,r*.54,r*.451,30,322,"E1D6A0",p)
        f.text(f"label_{k}",wrap_product(p["label"],16),.29,y-.012,3.78,.34,11,point=p)
        f.value(p,6.85,y+.034,.84,h=.26,size=14)
    return f


def springs(title,points):
    f=Figure(7.21,4.46,title,"F7F2EF",note="弹簧高度对应同比增速")
    base=3.65
    maximum=max(p["value"] for p in points)
    for i,p in enumerate(points):
        k=p["seq"]
        x=1.25+2.34*i
        height=2.43*p["value"]/maximum
        y=base-height
        for j in range(6):
            dy=height/6
            zig=y+(j+.8)*dy
            f.polygon(f"coil_turn_{k}_{j}",[(x-.44,zig-.13*dy),(x+.44,zig-.57*dy),
                      (x+.44,zig-.09*dy),(x-.44,zig+.34*dy)],"80A8AE",p)
        f.rect(f"inline_mark_{k}",x-.53,y-.034,1.06,.105,"65929D",p)
        f.rect(f"spring_base_{k}",x-.53,base-.047,1.06,.105,"65929D",p)
        for j in (-1,1):
            f.disc(f"spring_hole_{k}_{j}",x+j*.414,y+.019,.033,WHITE,p)
        f.value(p,x-.70,y-.34,1.40,h=.25,size=17)
        f.label(p,x-.65,3.98,1.30,h=.27,size=15)
    return f


def podium(title,points):
    f=Figure(6.35,5.35,title,"ECF4E3",title_color="537340",note="单位：件")
    order=sorted(points,key=lambda p:p["value"],reverse=True)
    base=4.49
    for i,(p,rank) in enumerate(zip((order[1],order[0],order[2]),(2,1,3),strict=True)):
        k=p["seq"]
        x=.53+i*1.79
        h=2.75*p["value"]/order[0]["value"]
        y=base-h
        f.rect(f"inline_mark_{k}",x,y,1.48,h,"CEDA70",p)
        f.polygon(f"podium_top_{k}",[(x,y),(x+.17,y-.17),(x+1.66,y-.17),(x+1.48,y)],"B1C258",p)
        f.polygon(f"podium_side_{k}",[(x+1.48,y),(x+1.66,y-.17),(x+1.66,base-.17),(x+1.48,base)],"A7BA52",p)
        f.label(p,x-.15,y-.71,1.82,h=.23,size=14)
        f.value(p,x-.16,y-.40,1.83,h=.23,size=16)
        f.text(f"rank_{k}",f"第{rank}名",x+.14,4.13,1.19,.23,14,"4C623D",bold=True,point=p)
    return f


def tripods(title,points):
    f=Figure(11.1,6.56,title,"EAF4F9",note="每个省份一台相机，镜头彩色弧段使用同一占比刻度")
    if len(points)!=10:
        raise ValueError("Expected two rows of five provinces")
    for i,p in enumerate(points):
        row,col=divmod(i,5)
        x=1.17+2.19*col
        y=1.90+2.67*row
        k=p["seq"]
        f.rect(f"camera_{k}",x-.38,y-.31,.76,.51,"669CBF",p)
        f.disc(f"camera_lens_{k}",x,y-.058,.19,"F2F8FA",p)
        f.ring(f"track_{k}",x,y-.058,.156,.116,0,359.96,"C8DDE8",p)
        f.ring(f"inline_mark_{k}",x,y-.058,.156,.110,-90,-90+360*p["value"],"315E82",p)
        f.rect(f"camera_support_{k}",x-.12,y+.25,.24,.125,"5786AB",p)
        for j in (-1,0,1):
            f.line(f"tripod_{k}_{j}",(x,y+.31),(x+j*.43,y+1.04),"739DBA",1.8,p)
        f.value(p,x-.57,y-.63,1.14,h=.23,size=14)
        f.label(p,x-.59,y+1.17,1.18,h=.25,size=14)
    return f


def paired_badges(title,points):
    f=Figure(10.7,4.91,title,"F5F3F8",note="两组独立显示；彩色弧段统一使用 0–400% 增速尺度")
    for panel,(series,rows) in enumerate(groups(points)):
        x=.34+panel*5.20
        f.rect(f"panel_{panel}",x,.96,4.99,3.34,"ECEBF4",)
        f.text(f"series_{panel}",series,x+.1,1.17,4.8,.32,17,"5C6781",bold=True)
        for i,p in enumerate(rows):
            k=p["seq"]
            cx=x+.87+1.61*i
            cy=2.61
            if panel==0:
                f.disc(f"theme_{k}",cx,cy,.53,"BDC2D5",p)
            else:
                f.polygon(f"theme_{k}",[polar(cx,cy,.58,30+60*j) for j in range(6)],"B6BCD0",p)
            f.ring(f"inline_mark_{k}",cx,cy,.463,.410,-90,-90+360*p["value"]/4,"6B7D9E",p)
            f.value(p,cx-.56,cy-.12,1.12,h=.27,size=15)
            f.label(p,cx-.69,3.45,1.38,h=.27,size=13)
    return f


def loan_capsules(title,points):
    f=Figure(8.7,4.25,title,"E7EFF8",title_color=NAVY,note="五年期统计 · 条长表示年均增速")
    f.disc("credit_check",1.26,.72,.098,"699689")
    f.line("credit_check_1",(1.207,.721),(1.244,.755),WHITE,1.15)
    f.line("credit_check_2",(1.244,.755),(1.316,.681),WHITE,1.15)
    for i,p in enumerate(points):
        y=1.39+i*.94
        k=p["seq"]
        left=4.42
        width=3.33*p["value"]/.30
        h=.38
        end=left+width-h/2
        top=[(left,y-.19)]+[polar(end,y,.19,a) for a in range(-90,91,10)]+[(left,y+.19)]
        f.polygon(f"inline_mark_{k}",top,"658BB3",p)
        f.text(f"label_{k}",wrap_product(p["label"],10),.36,y-.21,3.79,.49,14,point=p)
        f.value(p,left+.10,y-.146,min(width-.08,1.33),h=.27,size=16,color=WHITE)
    return f


def track(title,points):
    f=Figure(10.76,5.9,title,"FCF4EB",note="跨栏的高度表示对应省份的成交额同比增速")
    maximum=max(p["value"] for p in points)
    for i,p in enumerate(points):
        k=p["seq"]
        x=1.17+2.10*i
        y=4.22
        h=2.55*p["value"]/maximum
        tone="EED4C6" if i%2==0 else "F2DDD0"
        f.polygon(f"lane_{k}",[(x-.79,5.34),(x+.79,5.34),(x+.56,2.17),(x-.56,2.17)],tone,p)
        f.line(f"hurdle_leg_{k}_l",(x-.41,y),(x-.41,y-h),"BC7B5F",2,p)
        f.line(f"hurdle_leg_{k}_r",(x+.41,y),(x+.41,y-h),"BC7B5F",2,p)
        f.rect(f"inline_mark_{k}",x-.58,y-h,1.20,.14,"CF8E69",p)
        for mark in range(4):
            f.rect(f"hurdle_stripe_{k}_{mark}",x-.53+mark*.277,y-h,.118,.14,"F3D99F",p)
        f.value(p,x-.67,y-h-.39,1.34,h=.25,size=16)
        f.label(p,x-.60,4.58,1.20,h=.24,size=15)
        f.text(f"lane_number_{k}",str(i+1),x-.45,4.99,.90,.34,21,"B9765B",bold=True,point=p)
    return f


def signal_columns(title,points):
    f=Figure(10.39,4.48,title,"EEF7FA",title_color=NAVY,note="单位：亿元人民币")
    maximum=max(p["value"] for p in points)
    f.line("signal_base",(1.13,3.69),(10.04,3.69),"668CA5",1.4)
    for j,r in enumerate((.18,.34,.50)):
        f.ring(f"wifi_{j}",.72,3.52,r,r-.056,226,314,"7595B2")
    f.disc("wifi_core",.72,3.50,.077,"7595B2")
    for i,p in enumerate(points):
        k=p["seq"]
        x=1.78+1.84*i
        h=2.41*p["value"]/maximum
        y=3.69-h
        f.polygon(f"inline_mark_{k}",[(x-.35,3.69),(x+.35,3.69),(x+.35,y+.335),
                  *[polar(x,y+.335,.35,a) for a in range(0,-181,-8)],(x-.35,3.69)],"6AA3B3",p)
        f.value(p,x-.66,y-.28,1.32,h=.24,size=14)
        f.label(p,x-.62,3.92,1.24,h=.24,size=14)
    return f


def age_dial(title,points):
    f=Figure(8.85,5.22,title,"F2F5FC",note="每个圆点面积表示对应年龄段的成交额占比")
    x,y=4.44,3.94
    f.ring("age_dial",x,y,2.55,2.527,180,360,"ACBFD4")
    maximum=max(p["value"] for p in points)
    colors=("ABA7C7","88BBCF","9691BB","78A8CC","BACAD2")
    for i,p in enumerate(points):
        k=p["seq"]
        a=196+i*37
        px,py=polar(x,y,1.79,a)
        rr=.437*math.sqrt(p["value"]/maximum)
        f.disc(f"inline_mark_{k}",px,py,rr,colors[i],p)
        f.value(p,px-.46,py-.12,.92,h=.23,size=13)
        tx=.99+i*1.72
        f.label(p,tx-.80,4.48,1.60,h=.39,size=11)
        f.rect(f"swatch_{k}",tx-.065,4.31,.13,.09,colors[i],p)
    f.disc("age_person_head",x,3.47,.16,"7F9EBB")
    f.ring("age_person_shoulder",x,3.89,.29,0,180,360,"7F9EBB")
    return f


def skyline_growth(title,points):
    normalized=[dict(p,value=p["value"]*.34) for p in points]
    f=buildings(title,normalized)
    next(e for e in f.elements if e.id=="note").text="以楼形高低对照各级市场成交额同比增速"
    original={p["seq"]:p for p in points}
    for e in f.elements:
        if e.binding:
            e.binding=original[e.binding["seq"]]
    return f


def food_marks(title,points):
    f=Figure(9.72,4.38,title,"F0F8FA",note="不同食品图标分别绑定原报的品类和购买比例")
    maximum=max(p["value"] for p in points)
    bg="78ABBF"
    for i,p in enumerate(points):
        k=p["seq"]
        x=1.01+1.91*i
        y=2.14
        rr=.63*math.sqrt(p["value"]/maximum)
        f.disc(f"inline_mark_{k}",x,y,rr,"D4E8F0",p)
        if i==0:
            f.polygon(f"glass_{k}",[(x-.233,y-.15),(x+.233,y-.15),
                      (x+.158,y+.27),(x-.158,y+.27)],bg,p)
            f.line(f"straw_{k}",(x+.063,y+.083),(x+.207,y-.29),bg,2,p)
        elif i==1:
            f.rect(f"snack_{k}",x-.20,y-.184,.40,.41,bg,p)
            f.disc(f"snack_dot_{k}",x,y+.04,.064,"D4E8F0",p)
        elif i==2:
            f.disc(f"sweet_{k}",x,y,.129,bg,p)
            for side in (-1,1):
                f.polygon(f"wrapper_{k}_{side}",[(x+side*.08,y),(x+side*.247,y-.112),
                          (x+side*.247,y+.12)],bg,p)
        elif i==3:
            f.polygon(f"fish_{k}",[(x-.25,y),(x-.075,y-.13),(x+.115,y-.105),
                      (x+.24,y-.16),(x+.24,y+.158),(x+.105,y+.084),(x-.08,y+.12)],bg,p)
            f.disc(f"fish_eye_{k}",x-.128,y-.022,.027,WHITE,p)
        else:
            f.polygon(f"oil_{k}",_curve((x,y-.24),((x-.16,y-.08),(x-.22,y+.03),(x-.19,y+.13)),
                      ((x-.12,y+.26),(x+.14,y+.23),(x+.18,y+.12)),
                      ((x+.21,y+.02),(x+.111,y-.10),(x,y-.24))),bg,p)
        f.label(p,x-.88,3.07,1.76,h=.35,size=13,wrap=True)
        f.value(p,x-.60,3.53,1.20,h=.27,size=16)
    return f


LAYOUTS = {
    "berth_peaks":berth_peaks, "grape_radar":topic_radar, "cargo_cards":cargo_cards,
    "grape_cluster":grapes, "milk_vessels":lambda t,p:theme_vessels(t,p,"milk"),
    "bag_vessels":lambda t,p:theme_vessels(t,p,"bag"), "screen_vessels":lambda t,p:theme_vessels(t,p,"screen"),
    "blue_house_vessels":lambda t,p:theme_vessels(t,p,"house_blue"),
    "orange_house_vessels":lambda t,p:theme_vessels(t,p,"house_orange"),
    "ship_columns":ship_columns, "lens_row":lens_row, "map_stems":map_stems, "house_orbit":house_orbit,
    "growth_arrows":growth_arrows, "tree_cards":trees, "cloud_rows":clouds, "spring_marks":springs,
    "podium":podium, "camera_tripods":tripods, "paired_badges":paired_badges, "loan_capsules":loan_capsules,
    "hurdle_track":track, "signal_columns":signal_columns, "age_dial":age_dial,
    "skyline_growth":skyline_growth, "food_marks":food_marks,
}
