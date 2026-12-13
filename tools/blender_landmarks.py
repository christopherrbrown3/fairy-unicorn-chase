"""Architecture, fairground machinery and reef life. Built with blender_scenery.py."""

from mathutils.bvhtree import BVHTree

rows = [
    ('turtle','jelly','ribbon-kelp','marigolds','cabin','berry-cabin'),
    ('winter-lodge','sugar-house','glasshouse','bell-tower'),
    ('night-bridge','wheel-base','wheel')
]

milk, pearl, cherry, peony = 'fff2d8', 'fffaff', 'd02449', 'fd8295'
teal, spruce, sea, sky = '127f89', '125563', '31bdaa', '81d6e0'
umber, toast, wine, slate = '572f39', 'bd6743', '8a2746', '363667'
lemon, lilac, gold = 'fff588', 'b481ea', 'fdb846'


def block(c,size,tone,r=.065,angle=0):
    # Bevel the horizontal and vertical edges; keep the board faces flat.
    x,y,z=[n*.5 for n in size]
    r=min(x*.75,y*.75,z*.75,r)
    m=Euler((0,0,angle)).to_matrix()
    start=len(verts)
    for dy,bevel,shade in [(-y,.94,.62),(-y+r,0,.84),(y-r,0,.96),(y,.94,1.08)]:
        for sx,sz in [(1,1),(-1,1),(-1,-1),(1,-1)]:
            for du,dv in [(bevel,1),(1,bevel)] if sx*sz==1 else [(1,bevel),(bevel,1)]:
                v=Vector((sx*(x-du*r),dy,sz*(z-dv*r)))
                vertex(Vector(c)+m@v,tone,shade)
    rings(start,4,8)


def gable(x,y,z,width,height,depth,wall,roof,trim):
    start=len(verts)
    w,d=width/2,depth/2
    for k in (-d,d):
        for u,v in [(-w,0),(w,0),(0,height)]:
            vertex((x+u,y+v,z+k),wall,.88 if v else .71)
    rings(start,2,3)
    a=math.atan2(height,w)
    for side in (-1,1):
        length=math.hypot(w,height)+.55
        block((x+side*w*.5,y+height*.5,z),(length,.35,depth+.92),roof,.11,-a*side)
        block((x+side*w*.5,y+height*.5-.11,z+d+.47),(length,.19,.144),trim,.05,-a*side)
    sweep([(x,y+height+.048,z-d-.46),(x,y+height+.048,z+d+.46)],.16,roof,9)


def wreath(x,y,z,r):
    for i in range(12):
        a=tau*i/12
        px,py=x+r*sin(a),y+r*cos(a)
        bud((px,py,z),(.39*r,.36*r,.28*r),spruce if i%2 else moss,sides=6,rows=4)
        if i%2:
            bud((px,py,z+.24*r),(.19*r,)*3,gold if i%3 else cherry,sides=6,rows=4)
    for s in (-1,1):
        bud((x+s*.38*r,y-.85*r,z+.29*r),(.52*r,.31*r,.2*r),cherry,(0,0,.24*s))
    bud((x,y-.84*r,z+.38*r),(.25*r,)*3,gold)


def casement(x,y,z,w,h,trim,night=False):
    block((x,y,z),(w+.26,h+.24,.18),trim,.055)
    block((x,y,z+.109),(w,h,.12),lemon if night else 'ffcf78',.055)
    block((x,y,z+.188),(.086,h+.11,.092),trim)
    block((x,y+.12*h,z+.185),(w+.12,.084,.09),trim)
    block((x,y-h*.5-.087,z+.073),(w+.44,.145,.37),trim)
    if night:
        for side in (-1,1):
            block((x+side*(w*.5+.282),y,z),(.293,h*.94,.119),'845097',.046,side*.055)


def round_window(x,y,z,r,trim):
    bud((x,y,z),(r,r,.11),lemon,sides=16,rows=9)
    sweep([(x+r*cos(tau*j/24),y+r*sin(tau*j/24),z+.051) for j in range(25)],.103,trim,7)
    for a,b in [(.92,0),(0,.92)]:
        sweep([(x-r*a,y-r*b,z+.114),(x+r*a,y+r*b,z+.114)],.053,trim)


def lodge(iced):
    wall='d88545' if iced else 'bf5943'
    roof='b03557' if iced else '18697e'
    trim='ffeac6' if iced else umber
    block((0,.38,0),(7.92,.93,5.89),toast if iced else '637086',.19)
    block((0,2.47,0),(7.52,4.04,5.47),wall,.21)
    for j in range(7):
        block((0,.79+j*.5,0),(7.58,.146,5.53),'ef995b' if iced else 'cc6547',.052)
    for s in (-1,1):
        for d in (-1,1):
            block((s*3.678,2.34,d*2.663),(.29,4.3,.31),trim)
        for z in (-1.22,1.22):
            block((s*3.777,2.46,z),(.153,1.78,1.65),trim)
            block((s*3.87,2.46,z),(.084,1.53,1.43),'ffcc69')
            block((s*3.93,2.46,z),(.083,1.55,.108),trim)
            block((s*3.93,2.53,z),(.083,.115,1.55),trim)
        casement(s*2.384,2.37,2.80,1.38,1.71,trim)
        block((s*2.38,1.348,3.0),(1.88,.28,.49),roof)
        for i in range(5):
            bud((s*2.38-.69+i*.342,1.578,3.068),(.214,.228,.207),
                [peony,lemon,sea,cherry,lilac][i] if iced else pearl)
    gable(0,4.427,0,8.37,2.88,5.89,wall,roof,trim)
    for s in (-1,1):
        block((s*2.07,6.132,0),(5.66,.37,7.12),pearl,.17,-s*.601)
        for i in range(10):
            x=.178+i*.44
            y=7.52-.691*x
            bud((s*x,y,3.547),(.331,.22+.175*(.5+.5*cos(i*11)),.215),pearl)
            if iced:
                bud((s*x,y+.22,3.51),(.208,)*3,[cherry,sea,butter,lilac][i%4])
        for j in range(7):
            bud((s*4.337,4.647,j-3),(.289,.25+.136*sin(j*7),.685),pearl)
    block((2.445,6.357,-.44),(1.0,2.865,1.015),wine if iced else bark)
    block((2.445,7.786,-.44),(1.338,.382,1.337),pearl,.135)
    # Little flared porch and step.
    block((0,.346,3.005),(2.71,.69,1.06),toast)
    block((0,.214,3.538),(2.961,.431,.68),bark)
    block((0,1.943,2.855),(1.996,2.74,.33),trim)
    block((0,1.921,3.051),(1.62,2.576,.182),teal if iced else wine)
    round_window(0,2.413,3.14,.356,cream)
    bud((.568,1.689,3.186),(.119,)*3,gold)
    for s in (-1,1):
        block((s*1.114,2.077,3.529),(.191,3.337,.196),trim)
        if iced:
            sweep([(s*1.114+.13*sin(.556*j),.52+.078*j,3.529+.13*cos(.556*j))
                   for j in range(41)],.064,cherry,6)
    gable(0,3.655,3.2,2.921,.973,1.42,wall,pearl,trim)
    if iced:
        # Candy dial above the porch.
        for i in range(12):
            a=tau*i/12
            bud((.485*sin(a),5.548+.485*cos(a),3.024),(.163,.459,.245),
                cherry if i%2 else pearl,(0,0,-a))
        bud((0,5.55,3.165),(.32,)*3,pearl)
    else:
        wreath(0,5.49,3.116,.68)
        for s in (-1,1):
            path=[]
            for j in range(15):
                t=j/14
                p=(s*(1.14+2.975*t),4.41-.618*sin(pi*t),3.248)
                path.append(p)
                if j%2:
                    bud((p[0],p[1]-.13,p[2]+.041),(.132,.151,.129),
                        [gold,cherry,sky,peony][j//2%4],sides=7,rows=4)
            sweep(path,.127,moss)
    finish('sugar-house' if iced else 'winter-lodge')


def haunt():
    # Tall asymmetrical gables, shuttered windows and an offset clock turret.
    plum,grape,iris='735284','412653','ae75ad'
    block((0,.476,0),(7.865,1,5.385),grape,.179)
    block((0,3.532,0),(7.236,5.907,5.1),plum,.22)
    for y in (1,3.998,6.27):
        block((0,y,0),(7.536,.236,5.267),grape)
    gable(0,6.359,0,7.921,3.285,5.571,'795982',slate,iris)
    for x in (-2.39,0,2.39):
        casement(x,5.213,2.587,1.009,1.583,grape,True)
        if x:
            casement(x,2.423,2.587,1.009,1.71,grape,True)
    round_window(0,7.581,2.87,.612,grape)
    sweep([(-.403,7.849,3.067),(0,7.581,3.067),(.176,7.838,3.067)],.037,slate)
    bud((0,7.581,3.082),(.078,)*3,gold)
    block((0,1.735,2.743),(1.94,3.107,.454),grape)
    block((0,1.587,2.979),(1.521,2.861,.159),wine)
    jewel((0,2.284,3.113),.407,butter,4)
    gable(0,3.26,2.982,2.782,.974,1.34,plum,slate,iris)
    for x in (-1.23,1.23):
        sweep([(x,.186,3.835),(.92*x,1.45,3.835),(x,3.285,3.835)],[.144,.105,.147],grape)
    for i in range(3):
        block((0,.466-i*.166,3.78+i*.437),(2.713,.395,.726),plum)
    for side in (-1,1):
        h=9.08 if side==1 else 6.717
        x=side*3.744
        z=.588 if side==1 else -.426
        lathe((x,0,z),[(0,1.56),(.633,1.63),(.851,1.528,grape),(h-.51,1.241,plum),
             (h-.35,1.421,iris),(h,1.629,grape)],'56416f',10)
        for j in (2.414,4.836,h-1.26):
            if j==4.836 and side<0: continue
            casement(x,j,z+1.329,.812,1.292,grape)
        for j in (2.422,4.885):
            block((x+side*1.409,j,z),(.209,1.483,.908),grape)
            block((x+side*1.529,j,z),(.048,1.265,.706),lemon)
            block((x+side*1.562,j,z),(.05,.088,.781),grape)
        lathe((x,h,z),[(0,1.841),(.156,1.897,iris),(.309,1.73),(.897,1.247),
             (1.107,1.241,plum),(1.218,1.37,iris),(1.425,1.153),(2.302,.631),
             (3.25,.327),(4.06,.022)],slate,12)
        bud((x,h+3.948,z),(.224,.246,.224),gold)
        jewel((x,h+4.482,z),.47,butter,4)
    # A few dark roof shingles and a tiny crooked chimney.
    for side in (-1,1):
        for j in range(3):
            u=1.23+j*1.055
            block((side*u,9.904-u*.826,0),(.263,.155,6.392),'544076',.057,-side*.693)
    block((-1.846,8.953,-1.344),(.785,3.549,.898),grape,.098,.12)
    block((-2.016,10.614,-1.344),(1.118,.433,1.189),plum,.054,.117)
    finish('bell-tower')


def bridge():
    # The arch spans the full road. Suspended amber stars hang at unequal lengths.
    for side in (-1,1):
        x=side*7.915
        lathe((x,0,0),[(0,1.422),(.7,1.431),(.981,1.01),(6.175,.885),
            (6.35,1.015,'945e96'),(6.743,1.138),(6.886,1.59,'6e4876'),
            (7.143,1.60),(8.112,1.108),(10.32,.035)],slate,10)
        bud((x,10.33,0),(.233,.296,.233),gold)
        casement(x,3.639,.968,.792,1.648,'602e60')
    for r,c,w in [(7.92,'673768',.344),(7.324,slate,.174),(7.674,gold,.077)]:
        sweep([(r*cos(pi*j/40),4.667+r*.718*sin(pi*j/40),0) for j in range(41)],w,c,10)
    for j in range(15):
        a=pi*(j+1)/16
        x,y=7.33*cos(a),4.667+5.23*sin(a)
        h=.485+.69*sin(j*4.16)**2
        sweep([(x,y,0),(x,y-h,0)],.036,'542c59',5)
        jewel((x,y-h,0),.265+(j%2)*.105,lemon if j%2 else gold)
    jewel((0,10.273,.423),1.021,gold,8)
    bud((0,10.273,.634),(.481,.481,.152),lemon)
    finish('night-bridge')


def glasshouse():
    # Orangery with painted glass, a central cupola and smaller side bays.
    for x in (-4.705,0,4.705):
        h,r=(4.78,3.06) if x==0 else (3.143,2.288)
        lathe((x,0,0),[(0,r+.101),(.38,r+.11),(.63,r-.15,teal),
              (.781,r-.194),(.849,r-.194,sea),(h-.215,r-.194,'7fdce0'),
              (h-.127,r,teal),(h+.09,r,teal)],milk,24)
        for j in range(16):
            a=tau*j/16
            u,v=sin(a),cos(a)
            m=r-.163
            sweep([(x+m*u,.671,m*v),(x+m*u,h,m*v)],.074,cream,6)
            if j%2==0 and x==0:
                bud((x+r*u,h+.186,r*v),(.132,.281,.132),gold)
        for y in (1.112,h-1.05,h-.377):
            lathe((x,y,0),[(0,r-.149),(.096,r-.143)],cream,32)
        roof_height=r*1.077
        lathe((x,h,0),[(0,r-.151),(.48,r-.18),(.49*roof_height,r*.872,'60cfb9'),
            (.781*roof_height,r*.63,'a5e5d8'),(.94*roof_height,.299*r),
            (roof_height,.062*r)],teal,24)
        for i in range(12):
            a=tau*i/12
            path=[]
            for j in range(13):
                b=j*pi/24
                w=(r-.112)*cos(b)
                path.append((x+w*cos(a),h+roof_height*sin(b),w*sin(a)))
            sweep(path,.058,cream)
        lathe((x,h+roof_height-.109,0),[(0,.418),(.174,.431),(.293,.205),(.965,.037)],gold,12)
        if x:
            for j in range(9):
                a=j*.76
                c=(x-1.526+.387*j,1.01+.203*cos(a),2.086)
                bud(c,(.51,.609,.509),moss if j%2 else sea)
                bloom((c[0],c[1]+.397,c[2]+.278),.263,peony if j%2 else cherry)
    jewel((0,9.195,0),.72,butter,8)
    for j in range(3):
        block((0,.691-.234*j,3.15+.38*j),(3.427+j*.27,.316,.561),cream)
    block((0,2.293,2.918),(2.568,3.367,.41),spruce)
    for side in (-1,1):
        block((side*.558,2.403,3.17),(.967,2.578,.146),sea)
        bud((side*.149,2.25,3.267),(.079,.146,.096),gold)
        lathe((side*1.414,.673,3.157),[(0,.317),(.343,.291),(.457,.157),(3.091,.157),
              (3.268,.27),(3.406,.276)],cream,10)
    gable(0,4.08,3.01,3.61,1.044,1.13,teal,gold,cream)
    bloom((0,4.44,3.676),.57,pearl)
    finish('glasshouse')


def ferris():
    # The axle, wheel, and two types of gondola have independent pivots.
    block((0,.407,0),(8.337,.986,5.425),cherry,.287)
    block((0,.961,0),(8.112,.364,5.173),cream,.134)
    for z in (-1.659,1.659):
        for s in (-1,1):
            sweep([(s*3.425,1.062,z),(0,8.738,z)],[.418,.25],teal,10)
            sweep([(s*3.425,1.062,z+.16),(0,8.738,z+.16)],[.292,.163],sky,10)
            block((s*3.423,1.383,z),(1.166,.783,1.083),gold)
        sweep([(-2.748,2.643,z),(2.748,2.643,z)],.138,teal)
    sweep([(0,8.74,-2),(0,8.74,1.96)],.517,gold,14)
    jewel((0,8.74,2.076),1.47,cherry,8)
    bud((0,8.74,2.426),(.648,.648,.234),gold,sides=16,rows=8)
    jewel((0,8.74,2.692),.457,milk,5)
    finish('wheel-base')
    for z in (-.784,.784):
        for r,c,w in [(5.62,cherry,.166),(5.184,gold,.087),(3.69,sky,.079)]:
            sweep([(r*cos(tau*i/60),r*sin(tau*i/60),z) for i in range(61)],w,c,7)
    for i in range(10):
        a=i*tau/10
        u,v=cos(a),sin(a)
        sweep([(5.62*u,5.62*v,-.984),(5.62*u,5.62*v,.984)],.136,gold,8)
        for z in (-.747,.747):
            sweep([(0,0,z),(5.62*u,5.62*v,z)],[.134,.073],milk,6)
        for j in (-1,1):
            b=a+j*pi/10
            sweep([(5.62*u,5.62*v,.734),(3.69*cos(b),3.69*sin(b),.734)],.074,peony,6)
        for j in range(4):
            b=a+j*pi/20
            bud((5.62*cos(b),5.62*sin(b),.944),(.14,)*3,lemon if j%2 else pearl,sides=6,rows=4)
        jewel((5.62*u,5.62*v,1.043),.322,lemon)
    finish('wheel')
    for color,name in [(teal,'cabin'),(cherry,'berry-cabin')]:
        lathe((0,0,0),[(-1.715,.371),(-1.615,.743),(-1.241,.993),(-1.184,1.018,gold),
             (-1.069,1.033,gold),(-1.043,.957),(-.431,.909,'a8e5ec'),
             (-.384,1.057,cream),(-.294,1.099),(-.125,.725),(.042,.272)],color,12)
        for j in range(6):
            a=tau*j/6
            sweep([(.964*cos(a),-1.116,.964*sin(a)),(.925*cos(a),-.351,.925*sin(a))],.051,cream,6)
        jewel((0,-1.358,.941),.262,milk,5)
        finish(name)


def turtle():
    # Broad leatherback with flippers swept into a slow underwater glide.
    shell='196761'
    bud((0,.15,0),(1.38,.664,1.591),'e6c36d',sides=18,rows=9)
    bud((0,.352,-.11),(1.44,.862,1.597),shell,sides=22,rows=11)
    sweep([(1.425*cos(i*tau/40),.248,-.096+1.58*sin(i*tau/40)) for i in range(41)],.096,'91c775')
    for j in range(-2,3):
        for i in range(-2,3):
            u,v=i*.631+(j%2)*.311,j*.586
            d=(u/1.411)**2+(v/1.55)**2
            if d>.86: continue
            y=.352+.862*math.sqrt(1-d)
            bud((u,y,v-.118),(.372,.113,.346),['308978','46a379','609d5f'][(j+i)%3],
                (.55*v,0,-.58*u),sides=6,rows=5)
    bud((0,.152,1.458),(.451,.422,.711),'6abb92')
    bud((0,.432,1.995),(.772,.656,.782),'6ecba2',sides=16,rows=9)
    bud((0,.195,2.19),(.705,.36,.688),'fde4ae',sides=16,rows=8)
    sweep([(u*.087,.222+.081*(u/5)**2,2.87-.18*(u/5)**2) for u in range(-5,6)],.024,spruce)
    for side in (-1,1):
        for back in (False,True):
            d=.582 if back else 1.0
            root=Vector((side*(1.012 if not back else .797),.116,-1.028 if back else .584))
            path=[(.001,0,0,.246),(.42,.12,-.038,.422),(.953,.176,-.289,.517),
                  (1.459,.096,-.65,.442),(1.807,-.006,-1.147,.252),(1.965,-.14,-1.741,.01)]
            start=len(verts)
            for j,(x,y,z,r) in enumerate(path):
                for k in range(10):
                    a=tau*k/10
                    v=Vector((side*(x+r*cos(a)*.113*j),y+r*.43*sin(a),z+r*cos(a)))
                    vertex(root+d*v,'68c492' if k<6 else 'e6d58e',.83+.21*sin(a))
            rings(start,len(path),10)
            for i in range(1,5):
                x,y,z,r=path[i]
                bud(root+d*Vector((side*x,y+.399*r,z)),(.12*d,.056*d,.158*d),'308677',sides=7,rows=4)
        bud((side*.463,.594,2.516),(.244,.262,.181),'26876e')
        bud((side*.462,.607,2.559),(.194,.213,.169),'153452',sides=12,rows=7)
        bud((side*.414,.683,2.699),(.07,.077,.042),pearl)
        bud((side*.623,.379,2.466),(.125,.065,.073),peony)
        bud((side*.117,.424,2.774),(.037,.052,.023),spruce)
        for i in range(4):
            bud((side*(.158+.113*i),1.071-.048*i,2.107-.013*i),(.081,.038,.069),teal)
    finish('turtle')


def reef_life():
    lathe((0,0,0),[(0,.982),(.11,1.164),(.255,1.159),(.38,1.113,'d779bd'),
          (.63,1.05,'eb839f'),(.869,.877,'fcaaae'),(1.141,.471),(1.196,.141)],peony,24,.036)
    for i in range(12):
        a=tau*i/12
        bud((1.026*cos(a),.106,1.026*sin(a)),(.301,.216,.285),lilac if i%2 else 'ffaaaf')
        if i%3:
            bud((.881*cos(a),.771,.881*sin(a)),(.078,)*3,cream,sides=6,rows=4)
        r=.49+.31*sin(2*a)
        path=[]
        for j in range(15):
            t=j/14
            path.append((r*cos(a)+.213*t*sin(t*10+i),.131-(1.659+.57*sin(4*a))*t,
                         r*sin(a)+.216*t*cos(t*9+i)))
        sweep(path,[.101-.083*j/14 for j in range(15)],'ef96bf' if i%2 else 'a088da',6)
    for side in (-1,1):
        bud((side*.398,.496,1.004),(.117,.142,.084),slate)
        bud((side*.372,.535,1.076),(.038,)*3,pearl)
    finish('jelly')
    for i in range(15):
        a=i*2.399
        r=math.sqrt(i/15)
        x,z=r*cos(a)*1.493,r*sin(a)*1.112
        h=1.773+1.353*(1-r)+.774*cos(a*5)
        start=len(verts)
        for j in range(13):
            t=j/12
            rad=.27*(.117+sin(pi*t)**.73)
            p=Vector((x*(1+t*.466)+.258*sin(8*t+a),t*h,z*(1+t*.468)))
            for k in range(6):
                b=k*tau/6
                v=Vector((rad*cos(b),0,rad*.315*sin(b)))
                vertex(p+Euler((0,a+.9*sin(7*t),0)).to_matrix()@v,
                       ['34b99b','77d092','259d9c'][i%3],.47+.61*t)
        rings(start,13,6)
        if i%2:
            bud((x,.31,z),(.402,.46,.47),'9c76ab',scallop=.11)
    finish('ribbon-kelp')
    for i in range(16):
        a=i*2.4
        x,z=1.569*cos(a)*math.sqrt(i/16),sin(a)*.72
        y=.44+.484*(1-i/16)+.263*sin(i*5)
        sweep([(x*.871,0,z),(x,y,z)],.032,spruce,5)
        bud((x,.308,z),(.208,.463,.096),'6cb24a',(0,a,.533*cos(i)),6,4)
        bloom((x,y,z),.265+.089*sin(a),[honey,butter,'ff715a'][i%3],6,-.549)
    finish('marigolds')


def shade_recesses(obj):
    # Bake local occlusion into the pigments, once, so detail under eaves
    # and between petals survives even with real-time shadows switched off.
    data=obj.data
    tree=BVHTree.FromPolygons([v.co for v in data.vertices],
                             [tuple(p.vertices) for p in data.polygons])
    paint=data.color_attributes['Pigment'].data
    directions=[]
    for i in range(16):
        z=(i+.5)/8-1
        a=i*2.399963
        r=math.sqrt(1-z*z)
        directions.append(Vector((r*cos(a),r*sin(a),z)))
    for v in data.vertices:
        n=v.normal
        start=v.co+n*.013
        weight,blocked=0,0
        for d in directions:
            light=d.dot(n)
            if light<=0: continue
            weight+=light
            hit,normal,index,dist=tree.ray_cast(start,d,1.089)
            if hit is not None:
                blocked+=light*(1-dist/1.09)
        f=1-.554*blocked/max(.001,weight)
        red,green,blue,alpha=paint[v.index].color
        paint[v.index].color=(red*f,green*f,blue*(.21+.79*f),alpha)


try:
    lodge(False)
    lodge(True)
    haunt()
    bridge()
    glasshouse()
    ferris()
    turtle()
    reef_life()
    for obj in models:
        shade_recesses(obj)
    export()
finally:
    bpy.context.window.scene = previous_scene
