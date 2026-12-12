"""Editable layouts for the next source-reviewed newspaper charts."""
from math import pi, sin

from loop.newspaper_inline_art import wrap_product
from loop.newspaper_visual import Figure, groups, polar, radar


def lock_mark(figure, point, x, y, color):
    seq=point["seq"]
    figure.disc(f"mark_{seq}",x,y,.078,color,point)
    figure.disc(f"mark_center_{seq}",x,y,.042,"F8FAFC",point)


def waterway_cards(title, points):
    figure=Figure(8.5,3.44,title,"E0EFF6",note="全国 · 单位：公里")
    for i,p in enumerate(points):
        k=p["seq"]
        x=1.48+i*2.77
        figure.rect(f"card_{k}",x-1.18,1.00,2.36,2.10,"D3EAF4",p)
        figure.value(p,x-.9,1.22,1.8,size=23)
        for row in range(3):
            y=1.87+row*.13
            for j in range(24):
                a=x-.47+j*.94/24
                b=x-.47+(j+1)*.94/24
                figure.line(f"wave_{k}_{row}_{j}",(a,y+.046*sin(j*pi/4)),(b,y+.046*sin((j+1)*pi/4)),
                            "396983",1.8,p)
        figure.label(p,x-.85,2.56,1.7,size=16)
    return figure


SOLE=[(-.96,.04),(-.83,-.14),(-.44,-.23),(-.02,-.14),(.22,-.12),(.63,-.32),(.93,-.28),
      (1.06,-.14),(.97,.01),(.60,.14),(.12,.26),(-.33,.31),(-.70,.27),(-.94,.18)]


def shoe_layers(title,points):
    figure=Figure(9.05,6.51,title,"F8F1EB",note="指数越高，表示关注度越高")
    colors=("DDAD57","CBBDB4","C8C0A6","7F9B9E","D6845F")
    for i in range(len(points)-1,-1,-1):
        p=points[i]
        k=p["seq"]
        x,y=2.36,1.94+i*.85
        figure.polygon(f"mark_{k}",[(x+a*1.28,y+b*1.24) for a,b in SOLE],colors[i],p)
        if i==0:
            figure.polygon("shoe_upper",[(x-1,y+.17),(x-.67,y-.14),(x-.30,y-.27),(x+.29,y-.56),
                           (x+.65,y-.61),(x+1.04,y-.47),(x+1.28,y-.32),(x+1.20,y-.11),
                           (x+.66,y+.06),(x+.08,y+.32),(x-.64,y+.29)],"E7BE6A",p)
            figure.polygon("shoe_collar",[(x+.38,y-.45),(x+.69,y-.54),(x+.94,y-.45),
                           (x+.80,y-.38),(x+.45,y-.34)],"986444",p)
            for j in range(4):
                figure.line(f"laces_{j}",(x-.12+j*.17,y-.12-j*.045),(x+.02+j*.17,y+.02-j*.045),"FFF7DA",2.3,p)
        tx=4.43
        figure.line(f"leader_rise_{k}",(x+1.29,y-.12),(tx,y-.36),"9B8877",1.1,p)
        figure.line(f"leader_end_{k}",(tx,y-.36),(5.24,y-.36),"9B8877",1.1,p)
        figure.label(p,5.25,y-.52,2.07,h=.32,size=16)
        figure.value(p,7.48,y-.52,1.05,h=.32,size=18)
    return figure


def survey_lollipops(title,points):
    figure=Figure(13.2,5.22,title,"FFF4D6",note="多选 · 各选项共用 0–100% 刻度")
    color="AE5239"
    lines=("更多品类加入\n即时零售","以旧换新\n更省钱","零食不爱吃\n能退款","电子产品\n能试用",
           "保健品无用\n可退货","偏远地区\n能包邮")
    line_by_label={line.replace("\n",""):line for line in lines}
    for i,p in enumerate(points):
        k=p["seq"]
        x=1.19+i*2.164
        bottom=4.02
        y=bottom-3.58*p["value"]
        figure.line(f"stem_{k}",(x,y),(x,bottom),color,4.0,p)
        figure.disc(f"mark_{k}",x,y,.159,color,p)
        figure.value(p,x-.66,y-.49,1.32,size=17)
        label=line_by_label.get(p["label"],wrap_product(p["label"],6))
        figure.text(f"label_{k}",label,x-.99,4.24,1.98,.59,14,point=p)
    return figure


def jersey_callouts(title,points):
    figure=Figure(9.4,6.31,title,"F9F0E9",note="指数越高，表示关注度越高")
    figure.polygon("jersey_body",[(3.94,2.27),(4.25,1.99),(5.15,1.85),(5.66,2.05),(6.06,2.76),
                  (5.60,3.04),(5.39,2.89),(5.49,4.59),(5.28,4.79),(4.02,4.95),
                  (3.83,4.69),(4.02,2.98),(3.73,3.15),(3.32,2.84)],"E2AD69")
    figure.polygon("jersey_bib",[(4.52,3.22),(5.20,3.13),(5.29,3.87),(4.50,3.98)],"FFF6DD")
    figure.ring("jersey_collar",4.73,2.29,.39,.30,0,360,"B77F49")
    dots=((3.79,2.53),(4.02,3.26),(4.11,4.74),(5.38,2.02),(5.46,4.54))
    captions=((1.77,1.61),(1.62,3.34),(1.87,5.19),(7.80,1.47),(7.74,4.75))
    for p,(x,y),(tx,ty) in zip(points,dots,captions,strict=True):
        k=p["seq"]
        end=tx+(.84 if tx<4.7 else -.84)
        figure.line(f"guide_{k}",(x,y),(end,ty+.20),"AF8F72",1.1,p)
        figure.disc(f"mark_{k}",x,y,.055,"987353",p)
        figure.label(p,tx-.87,ty,1.74,size=15)
        figure.value(p,tx-.54,ty+.30,1.08,size=17)
    return figure


def nursery_dots(title,points):
    figure=Figure(10.9,4.91,title,"EFF7FA",note="各标记共用 0–5 的指数刻度")
    base=3.64
    for i,p in enumerate(points):
        k=p["seq"]
        x=1.23+2.11*i
        y=base-2.75*p["value"]/5
        figure.disc(f"pacifier_bulb_{k}",x+.09,y-.11,.11,"E3AD56",p)
        figure.ring(f"pacifier_rim_{k}",x,y,.21,.15,4,185,"DCAC61",p)
        figure.ring(f"mark_{k}",x-.035,y+.12,.135,.090,0,360,"C99340",p)
        for j in range(7):
            fraction=j/7
            figure.disc(f"dots_{k}_{j}",x,y+.40+(base-y-.40)*fraction,.078-.047*fraction,"DDB671",p)
        figure.label(p,x-.91,3.81,1.82,h=.29,size=16)
        figure.value(p,x-.67,4.22,1.34,size=19)
    return figure


def waveform_pc(title,points):
    figure=Figure(10.85,5.30,title,"F7F7FA",note="分年龄看 · 消费额同比增长")
    tone="99759A" if "家用电脑" in title else "BD795B"
    base=2.12
    for i,p in enumerate(points):
        k=p["seq"]
        x=1.26+i*2.08
        tip=base+1.88*p["value"]
        level=4.13+abs(i-2)*.13
        figure.line(f"stem_{k}",(x,base),(x,tip),tone,2.9,p)
        figure.line(f"trace_down_{k}",(x,tip),(x,level),"BFBFC8",1.1,p)
        if i!=2:
            inner=5.43+(.12+.10*abs(i-2))*(-1 if i<2 else 1)
            figure.line(f"trace_side_{k}",(x,level),(inner,level),"BFBFC8",1.1,p)
            figure.line(f"trace_tail_{k}",(inner,level),(inner,4.70),"BFBFC8",1.1,p)
        lock_mark(figure,p,x,base,tone)
        figure.label(p,x-.91,1.15,1.82,h=.29,size=15)
        figure.value(p,x-.65,1.55,1.30,size=18)
    return figure


def accessible_share_fan(title,points):
    figure=Figure(9.85,5.58,title,"F0F7FA",note="总计 100% · 扇区角度按各年龄段成交额占比绘制")
    x,y,r,inner=4.92,4.73,2.61,1.00
    colors=("72A1B6","A0CBDE","8CBBD5","7AB1CE","6A9EB8")
    start=180
    for i,p in enumerate(points):
        k=p["seq"]
        end=start+180*p["value"]
        figure.ring(f"mark_{k}",x,y,r,inner,start+.30,end-.30,colors[i],p)
        tx,ty=polar(x,y,1.88,(start+end)/2)
        if p["value"]<.10:
            tx,ty=polar(x,y,2.16,(start+end)/2)
        figure.value(p,tx-.43,ty-.15,.86,h=.24,size=12 if p["value"]<.10 else 16)
        lx=.98+i*1.97
        tip=polar(x,y,r+.025,(start+end)/2)
        joint=(lx,1.63+i*.09)
        figure.line(f"label_path_{k}",tip,joint,"8BA9B6",.9,p)
        figure.disc(f"label_dot_{k}",*joint,.035,"8BA9B6",p)
        figure.label(p,lx-.93,1.14,1.86,h=.24,size=14)
        start=end
    return figure


def mini_pc_groups(title,points):
    figure=Figure(10.65,6.94,title,"F8F6F0",note="两列为性别 · 同一行共用刻度")
    xmid=5.325
    figure.disc("device_backdrop",xmid,4.05,1.05,"F3DF9F")
    figure.rect("device_body",xmid-.62,3.65,1.24,.59,"3E505B")
    figure.rect("device_top",xmid-.62,3.65,1.24,.18,"76868E")
    figure.disc("device_led",xmid+.37,4.07,.042,"C3DBD2")
    for i,(gender,rows) in enumerate(groups(points)):
        x=(2.12,8.53)[i]
        color=("589497","CB8079")[i]
        figure.text(f"series_{i}",gender,x-1.45,1.02,2.90,.31,17,color,bold=True)
        for j,p in enumerate(rows):
            k=p["seq"]
            y=3.09+2.68*j
            max_value=5 if j==0 else 1
            figure.ring(f"track_{k}",x,y,1.22,.97,180,360,"E3DFD3",p)
            figure.ring(f"mark_{k}",x,y,1.22,.97,180,180+180*p["value"]/max_value,color,p)
            figure.value(p,x-.75,y-.48,1.50,h=.31,size=23)
            figure.label(p,x-1.48,y+.15,2.96,h=.27,size=15)
            figure.text(f"scale_{k}",f"0–{max_value*100}%",x-.72,y+.51,1.44,.23,11,color,point=p)
    return figure


def reasons_fan(title,points):
    figure=Figure(9.8,6.14,title,"EFF7FA",note="三个比例各用 0–100% 刻度 · 扇区径向填充表示大小")
    x,y,inner,outer=4.9,4.15,.71,2.42
    positions=((1.89,4.38),(4.9,1.01),(7.79,4.38))
    lines=("被折扣/\n促销活动吸引","达人/博主种草","独特/新颖的\n产品介绍")
    line_by_label={line.replace("\n",""):line for line in lines}
    for i,(p,(tx,ty)) in enumerate(zip(points,positions,strict=True)):
        k=p["seq"]
        angle=180+i*60
        end=inner+(outer-inner)*p["value"]
        figure.ring(f"track_{k}",x,y,outer,inner,angle+1,angle+59,"D9EBF1",p)
        figure.ring(f"mark_{k}",x,y,end,inner,angle+1,angle+59,("6BA7C6","80B5CF","8FBCD0")[i],p)
        a=polar(x,y,(inner+end)/2,angle+30)
        figure.value(p,a[0]-.45,a[1]-.12,.90,h=.22,size=15)
        end_y=ty+.12 if i!=1 else ty+.55
        figure.line(f"lead_{k}",polar(x,y,outer,angle+30),(tx,end_y),"7FAABD",1.1,p)
        label=line_by_label.get(p["label"],wrap_product(p["label"],7))
        figure.text(f"label_{k}",label,tx-1.04,ty+.20,2.08,.57,14,point=p)
    return figure


def two_column_choices(title,points):
    figure=Figure(11.84,6.31,title,"F8F0E6",note="多选 · 条长表示各选项的比例")
    for i,p in enumerate(points):
        k=p["seq"]
        x,y=.48+(i//4)*5.69,1.18+(i%4)*1.17
        figure.rect(f"panel_{k}",x,y,5.18,.94,"FFFBF4",p)
        figure.rect(f"checkbox_{k}",x+.17,y+.24,.29,.29,"A9503B",p)
        figure.rect(f"checkbox_center_{k}",x+.201,y+.271,.228,.228,"FFFBF4",p)
        figure.label(p,x+.54,y+.13,3.16,h=.30,size=15)
        figure.value(p,x+4.08,y+.16,.89,h=.29,size=16)
        figure.rect(f"progress_track_{k}",x+.65,y+.64,3.90,.066,"E6DCD1",p)
        figure.rect(f"mark_{k}",x+.65,y+.64,3.90*p["value"],.066,"B45742",p)
    return figure


LAYOUTS={
    "waterway_cards":waterway_cards,
    "industrial_compact":lambda t,p:radar(t,p,industrial=True,industrial_max=4),
    "shoe_layers":shoe_layers,
    "survey_lollipops":survey_lollipops,
    "jersey_callouts":jersey_callouts,
    "nursery_dots":nursery_dots,
    "pc_age_waveform":waveform_pc,
    "accessible_share_fan":accessible_share_fan,
    "mini_pc_groups":mini_pc_groups,
    "reasons_fan":reasons_fan,
    "two_column_choices":two_column_choices,
}
