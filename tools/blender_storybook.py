"""Rainbow Meadow and shared props. Built after blender_scenery.py by npm run art:storybook."""

rows = [
    ('oak','birch','splash','poppies','daisies','lupines','hedge','heather','jellies'),
    ('rose-balloon','sky-balloon','moon','cloudlet','bell-lamp','snail','bunny','bluebird'),
    ('mesa','reef','palms','fir','frost-fir','apple','cherry','lantern'),
    ('toadstool','mill','sails','pennants','shortcake','swirl'),
    ('keep','alpine','sun-palace','geode'),
]


def flowers():
    for variant, (petal, second) in enumerate([('ff6279','ffb3a7'),('fff9da','ffb41a'),('9a77ed','f398ed')]):
        for i in range(5):
            x, z = sin(i*2.4)*.8, cos(i*2.4)*.41
            h = (.8+.34*cos(i*3.1+variant))*(1 if variant!=2 else 1.32)
            tuft(x,z,.70,moss if i%2 else '59b956')
            tip = (x+.19*sin(i*5),h,z)
            sweep([(x,-.07,z),(x-.07,h*.48,z),tip], [.034,.033,.021], '419349',5)
            color = petal if i%3 else second
            if variant==2:
                for j in range(3):
                    bud((tip[0]+.055*cos(j*3),h+j*.137,z),(.124-j*.021,.14,.125-j*.021),color,(0,0,.14*cos(j*3)),6,4)
            else:
                bloom(tip,.242 if i%2 else .197,color,5+variant)
        finish(['poppies','daisies','lupines'][variant])


def canopy(kind, tones):
    # A crooked trunk, spreading roots, sunward boughs and a skirt of leaves.
    sweep([(0,-.32,0),(-.16,.42,0),(.13,1.86,.05),(-.26,3.14,0),(-.18,4.8,.12)],
          [.78,.48,.33,.27,.15], '9a5b48',10)
    for i in range(5):
        a = tau*i/5
        sweep([(cos(a)*1.26,-.15,sin(a)*1.26),(cos(a)*.51,.19,sin(a)*.51),(0,.96,0)],
              [.08,.26,.23], '9a5b48')
        tuft(cos(a)*.75,sin(a)*.75,1.24,'3d9863')
    crowns = [(-1.86,3.86,.36,1.61),(1.66,3.55,.48,1.38),(.71,4.42,-1.13,1.9),
              (.09,4.36,1.06,1.37),(-.65,5.42,-.05,2.12),(.94,5.15,.37,1.52)]
    for i, (x,y,z,r) in enumerate(crowns):
        sweep([(0,1.32+i*.25,0),(.68*x,y-1,.56*z),(x,y,z)],[.23,.175,.09], '9a5b48')
        bud((x,y,z),(r,r*.79,r*.91),tones[i%3],(0,i,.18*sin(i)),14,8,.073)
        for j in range(7):
            a = tau*j/7+i
            px, pz = x+cos(a)*r*.83,z+sin(a)*r*.78
            py = y+sin(a*3+.35)*r*.28
            bud((px,py,pz),(r*.43,r*.38,r*.4),tones[(j+i)%3],sides=8,rows=5)
            if kind=='cherry' and j%2==0:
                bloom((px+r*.31*cos(a),py+.11,pz+r*.31*sin(a)),r*.155,'ffe6c9')
            elif kind=='apple' and j%3!=0:
                bud((px,py-r*.375,pz),(.175,.18,.168),'ff4c4f')
                bud((px+.073,py-r*.375+.178,pz),(.109,.05,.058),'93ce40',(0,0,.52),5,3)
            elif kind=='lantern' and j%3==0 and i<4:
                bottom=py-r*.42-.61-.19*sin(a)
                sweep([(px,py,pz),(px,bottom,pz)],.022,'deb477',4)
                lathe((px,bottom,pz),[(-.32,.073),(-.18,.194,'ff9243'),(.08,.17,cream),(.21,.056)],butter,8)
    finish(kind)


def pine(snow):
    sweep([(0,-.25,0),(0,5.2,0)],[.39,.14],bark)
    for i in range(4):
        r=1.95-.36*i
        y=1.18+1.33*i
        pos=(sin(i)*.15,y,0)
        color=['196457','268164','339c71','58b371'][i]
        lathe(pos,[(-.3,.62*r),(-.21,r),(.1,.97*r),(.73,.72*r),(2.31,.05)],color,24,.10)
        if snow:
            lathe(pos,[(.24,.86*r),(.36,.93*r),(.61,.82*r),(2.48,.06)],'e9f8ff',24,.11)
    finish('frost-fir' if snow else 'fir')


def shrub(heather):
    for i in range(7):
        a=i*2.4
        r=.69+.22*cos(a*2)
        x,y,z=1.29*cos(a),r*.48,.45*sin(a)
        bud((x,y,z),(r*1.22,r,r*.94),(['6a509a','a182df','864eac'] if heather else ['217961','60bd56','329d69'])[i%3],
            sides=10,rows=6,scallop=.09)
        for j in range(3):
            t=a+j*2.094
            bud((x+r*.84*cos(t),y+r*.69,z+r*.66*sin(t)),(.15,.136,.16),
                ['ffe693','f790b8','fff7dc'][j],sides=6,rows=4)
    finish('heather' if heather else 'hedge')


def windows(radius, y, count, size):
    for i in range(count):
        a = tau*(i+.5)/count
        def pane(r, w, h, color):
            bud((r*sin(a),y,r*cos(a)),(w*size,h*size,.096*size),color,(0,a,0),12,7)
        pane(radius,.56,.62,bark)
        pane(radius+.076*size,.47,.54,'ffcf58')
        pane(radius+.151*size,.044,.58,bark)
        pane(radius+.151*size,.52,.041,bark)


def door(z):
    for step, color in enumerate([bark,'38a5ab']):
        r, d = .74-step*.134, z+step*.07
        bud((0,1.19,d),(r,r,.128),color,sides=16)
        start=len(verts)
        for offset in [-.13,.13]:
            for x,y in [(-r,-.08),(r,-.08),(r,1.19),(-r,1.19)]:
                vertex((x,y,d+offset),color)
        rings(start,2,4)
    for x in [-.42,-.21,0,.21,.42]:
        sweep([(x,.035,z+.21),(x,1.12,z+.21)],.022,'23738a',5)
    bud((0,1.46,z+.21),(.24,.24,.072),honey)
    bud((0,1.46,z+.235),(.181,.181,.07),butter)
    bud((.28,.75,z+.26),(.104,.103,.088),butter)
    for i in range(2):
        bud((0,.11-i*.085,z+.21+i*.29),(1.01+.16*i,.167,.48),'db9571',sides=12)


def cottage():
    lathe((0,0,0),[(-.25,1.7),(0,1.86),(.31,1.89),(.49,1.73),(1.6,1.47),(2.56,1.65),(2.84,1.93)],'ffe5a6',24)
    windows(1.56,1.61,4,1.19)
    door(1.63)
    lathe((0,2.65,0),[(-.27,1.6),(-.24,2.45),(0,2.74),(.18,2.68)],cream,32,.025)
    cap=[(-.11,2.66),(.08,2.93),(.37,2.79),(.94,2.46),(1.51,1.94),(1.98,1.26),(2.21,.62),(2.3,.06)]
    lathe((0,2.75,0),cap,'ed4d5b',32,.019)
    for row,(y,r,n,angle) in enumerate([(.57,2.675,10,.55),(1.41,2.01,7,.77),(2.09,.94,4,1.25)]):
        for i in range(n):
            a=tau*(i+.36*row)/n
            scale=.28+.084*sin(i*5)
            bud((r*sin(a),2.75+y,r*cos(a)),(scale,scale,.091),cream,(-angle,a,0))
    sweep([(1.43,3.71,-.37),(1.58,5.21,-.37)],.27,'995047',10)
    lathe((1.58,5.16,-.37),[(-.1,.35),(.15,.36),(.21,.32)],cream,10)
    for side in [-1,1]:
        tuft(side*1.33,1.41,1.73,'419d68')
        bloom((side*1.42,.77,1.53),.41,'ec578a')
        bloom((side*1.9,.48,1.29),.28,cream)
    finish('toadstool')


def mill():
    lathe((0,0,0),[(-.15,2.35),(.33,2.38),(.55,2.17),(5.86,1.52),(6.44,1.72)],'fff0c9',24)
    for y,r in [(.35,2.36),(3.2,1.99),(6.27,1.93)]:
        lathe((0,y,0),[(-.17,r),(-.15,r+.13),(.12,r+.13),(.21,r)],'b76147',24)
    windows(2.06,1.95,6,1.25)
    windows(1.72,4.38,6,1.06)
    door(2.09)
    lathe((0,6.32,0),[(0,2.25),(.22,2.4),(.51,2.06),(1.55,.89),(2.51,.1)],'329aa7',32,.04)
    bud((0,8.83,0),(.27,.27,.27),butter)
    sweep([(0,6.06,1.29),(0,6.06,2.75)],.32,bark,12)
    finish('mill')
    for i in range(4):
        a=i*pi*.5
        def sail(x,y,z=0):
            return (x*cos(a)-y*sin(a),x*sin(a)+y*cos(a),z)
        sweep([sail(0,0),sail(0,4.88)],[.15,.095],bark)
        for j in range(7):
            y=1.03+.52*j
            w=.68+j*.064
            start=len(verts)
            for z in [-.076,.076]:
                for x,t in [(0,0),(w,0),(w+.064,.52),(0,.52)]:
                    vertex(sail(x,y+t,z), 'fa6e65' if j in (0,4,6) else cream)
            rings(start,2,4)
        sweep([sail(.67,1),sail(1.122,4.67)],.047,'d88252')
    bud((0,0,.12),(.52,.52,.34),honey,sides=14)
    jewel((0,0,.42),.39,cream)
    finish('sails')


def balloon(name, tones):
    # Individual gores, a scalloped gold cord, suspension lines and a basket.
    lathe((0,0,0),[(0,.49),(.14,.58),(.87,.67),(.94,.71),(1.05,.71)],'ba6642',16,.04)
    for y in [.14,.86]:
        lathe((0,y,0),[(0,.63+y*.125),(.11,.63+y*.125)],butter)
    for i in range(4):
        a=tau*i/4+pi/4
        sweep([(.6*cos(a),.88,.6*sin(a)),(.91*cos(a),2.39,.91*sin(a))],.044,bark,5)
    bud((0,2.115,0),(1.03,.24,1.03),honey,sides=16)
    profile=[(2.22,.87),(2.5,1.16),(3.64,1.97),(4.68,2.51),(5.88,2.79),
             (6.83,2.71),(7.69,2.3),(8.33,1.68),(8.76,.78),(8.9,.02)]
    for i in range(12):
        start=len(verts)
        for y,r in profile:
            for j in range(5):
                a=tau*(i+j/4)/12
                radius = r*(1+.047*sin(pi*j/4))
                vertex((cos(a)*radius,y,sin(a)*radius),tones[i%len(tones)],.73+.36*(y-2.2)/6.7)
        for n in range(len(profile)-1):
            for j in range(4):
                k=start+5*n+j
                faces.append((k,k+1,k+6,k+5))
        points=[]
        for j in range(7):
            a=tau*(i+j/6)/12
            sag=sin(pi*j/6)
            points.append((cos(a)*(2.77+.04*sag),5.9-.77*sag,sin(a)*(2.77+.04*sag)))
        sweep(points,.055,butter,5)
        a=tau*i/12
        bud((2.84*cos(a),5.82,2.84*sin(a)),(.16,.2,.16),butter)
    bud((0,8.92,0),(.33,.13,.33),honey)
    finish(name)


def moon():
    points, widths = [], []
    for i in range(33):
        t=i/32
        a=t*1.36*pi-.68*pi
        points.append((-cos(a)*2.28,sin(a)*2.28,0))
        widths.append(.04+.94*sin(t*pi)**1.46)
    sweep(points,widths,'ffce4a',12)
    for x,y,r in [(-.25,.56,.98),(1.19,.25,.42),(.96,1.92,.36),(-.57,1.62,.19)]:
        jewel((x,y,.17),r,cream)
    for x,y in [(-1.3,-2.2),(-2.42,-1.06),(-.18,-2.59)]:
        sweep([(x,y,0),(x,y-1.66,0)],.033,butter,5)
        jewel((x,y-1.69,0),.32,'ffed98')
    finish('moon')


def confectionery():
    for i in range(3):
        y,r = 2.06*i, 3.81-i*.95
        lathe((0,y,0),[(-.18,r*.89),(0,r),(.72,r),(.78,r,cream),(1.12,r,cream),
              (1.18,r),(1.98,r)],'f1a45f' if i%2==0 else '9c504f',24)
        icing=['ff619a','57d6c0','eb477c'][i]
        lathe((0,y+2,0),[(-.32,r+.046),(-.19,r+.13),(.11,r+.18),(.24,r+.11),(.29,r-.04)],icing,32)
        for j in range(16):
            a=tau*j/16
            h=.52+.19*cos(j*3.14)
            bud((cos(a)*r,y+1.71,sin(a)*r),(.27,h,.27),icing, sides=7,rows=5)
            bud((cos(a)*(r-.23),y+2.31,sin(a)*(r-.23)),(.31,.29,.31),cream,sides=7,rows=4)
    bud((0,6.96,0),(.82,.87,.82),'ed1b49',sides=16,rows=9)
    sweep([(0,7.55,0),(.12,8.18,0),(.47,8.53,0)],.08,bark)
    bud((.53,8.39,0),(.56,.22,.24),'5ac160',(0,0,.38))
    finish('shortcake')

    for i in range(4):
        x,y,z = (i-1.5)*.85,1.78+sin(i*4)*.55,.41*cos(i*4)
        color = ['f5527e','f9ad35','a572ee','62ddc4'][i]
        lathe((x,0,z),[(-.13,.49),(.18,.57),(y-.46,.48),(y-.16,.36),(y,.14)],color,10)
        for j in range(9):
            a=tau*j/9
            bud((x+.49*cos(a),.26+((j*4)%9)/9*(y-.74),z+.49*sin(a)),
                (.11,.061,.11),cream,(0,0,j),5,3)
    finish('jellies')

    sweep([(0,-.18,0),(0,4.39,0)],.129,cream,10)
    bud((0,4.36,0),(1.62,1.62,.34),'f24876',sides=20,rows=12)
    for side in [-1,1]:
        curl=[]
        for j in range(81):
            a = j/80*tau*2.57
            r = .092+1.39*j/80
            curl.append((cos(a)*r,4.36+sin(a)*r,side*(.36-.16*(j/80)**2)))
        sweep(curl,.142,cream,7)
        bud((.51*side,2.63,0),(.68,.32,.24),'37caba',(0,0,.45*side))
    bud((0,2.66,.12),(.313,.32,.24),'44acbb')
    finish('swirl')


def cloudlet():
    for x,y,z,r in [(0,1.1,0,1.43),(-1.38,.74,0,1.06),(1.36,.58,0,1.19),
                    (-.66,.21,.33,.84),(.61,.25,.33,.87)]:
        bud((x,y,z),(r,r*.87,r),'fffaff',sides=14,rows=9)
    for side in [-1,1]:
        bud((side*.52,1.13,1.337),(.124,.199,.103),'493258')
        bud((side*.54,1.19,1.426),(.038,.057,.025),'fffafa')
        bud((side*.77,.879,1.19),(.177,.096,.065),'ffa5aa',(0,side*.49,0))
    sweep([(-.24,.95,1.421),(-.14,.83,1.407),(0,.807,1.41),(.14,.83,1.407),(.24,.95,1.421)],.039,'663954')
    jewel((-1.02,2.05,.54),.54,butter)
    for i in range(3):
        x=(i-1)*1.23
        y=-1.87+.68*abs(i-1)
        sweep([(x,0,0),(x,y,0)],.025,'e9ae6e',5)
        jewel((x,y,0),.326, ['ff90b1',butter,'7ae1fc'][i])
    finish('cloudlet')


def geode():
    for i in range(9):
        x,z=cos(i*2.4),sin(i*2.4)
        height=9.5 if i==0 else 3.1+3.2*(.5+.5*sin(i*3.75))
        d=0 if i==0 else 2.37
        pivot=Vector((x*d,-.34,z*d))
        rotation=Euler((z*.49 if i else .1,0,-x*.44 if i else .12)).to_matrix()
        color=['bc8ef9','49cfe6','f9a0ec'][i%3]
        for j in range(6):
            a,b=tau*j/6,tau*(j+1)/6
            start=len(verts)
            for h,r,c in [(0,1.03,'493485'),(.75,1.04,color),(1,.018,'fff3fc')]:
                for angle in [a,b]:
                    vertex(pivot+rotation@Vector((r*cos(angle),h*height,r*sin(angle))),c,1 if j%2 else .72)
            faces.extend([(start,start+1,start+3,start+2),(start+2,start+3,start+5,start+4)])
        bud((x*3,.20,z*3),(1.52,1.3,1.46),'5c558f',sides=6,rows=4)
    finish('geode')


def rocks(name, palette):
    for i in range(5):
        x,z=cos(i*2.4),sin(i*2.4)
        h=6.7-1.13*i
        r=2.16-.21*i
        lathe((x*i,-.47,z*i),[(0,r*1.47),(.35*h,r),(.39*h,r*1.08,palette[1]),
              (.76*h,r*.96,palette[1]),(.80*h,r*1.04,palette[2]),(h,r*.92,palette[2]),
              (h+.34,r*.74,palette[2])],palette[0],9,.093)
    finish(name)


def palms():
    for side in [-1,1]:
        h = 7.4 if side==1 else 5.3
        x = side*1.58
        sweep([(side*.46,-.41,0),(side*.72,h*.35,0),(side*1.44,h*.76,0),(x,h,0)],
              [.47,.343,.28,.26],'a76646',9)
        for i in range(10):
            a=i*2.4
            # A spine and offset leaflets, lifted at the base and drooping at the tips.
            def frond(t,w=0):
                d=t*3.46
                return (x+d*cos(a)-w*sin(a),h+sin(t*3)*.94-t*t*(.57+sin(i*2))-.43*abs(w),d*sin(a)+w*cos(a))
            color=['28826a','4cbe76','81cb45'][i%3]
            sweep([frond(t/5) for t in range(6)],[.13,.12,.1,.08,.07,.025],color,5)
            for j in range(7):
                t=j/8
                w=.49*sin(t*2.8)+.17
                for k in [-1,1]:
                    start=len(verts)
                    for point in [frond(t),frond(t+.144),frond(t+.26,w*k),frond(t+.084,w*k)]:
                        vertex(point,color,.79+.28*t)
                    faces.append((start,start+1,start+2,start+3))
        for i in range(3):
            bud((x+.45*sin(i*2.1),h-.36,.45*cos(i*2.1)),(.34,.46,.33),'b77539')
        tuft(x*.46,0,2.14,moss)
    finish('palms')


def festival():
    for side in [-1,1]:
        sweep([(side*7.45,-.29,0),(side*7.45,9,0)],[.196,.143], '277891',10)
        bud((side*7.45,9,0),(.32,.37,.32),butter)
        jewel((side*7.45,9.64,0),.52,butter)
        lathe((side*7.45,0,0),[(-.11,.45),(.3,.46),(.39,.31),(.69,.29)],honey)
    def cord(x):
        return 6.73+1.96*(x/7.45)**2
    sweep([(x/2,cord(x/2),0) for x in range(-15,16)],.051,honey)
    for j in range(17):
        x=.84*(j-8)
        start=len(verts)
        color=['fc547e','ffcc41','3bc492','4cadf3','af7fda'][j%5]
        for point in [(x-.39,cord(x-.39),0),(x+.39,cord(x+.39),0),(x+.08,cord(x)-1.08,.20)]:
            vertex(point,color)
        faces.append((start,start+1,start+2))
    finish('pennants')


def lookout(palace):
    # Towers have independent roofs and galleries, with a high central keep.
    glaze = '9960d0' if not palace else 'e88648'
    trim = 'ef7696' if not palace else '27b9c1'
    wall = 'ffe7dc' if not palace else 'fff2bf'
    for x,z,h,r in [(-2.4,-1.42,7,1.39),(2.35,-1.59,8.65,1.39),(0,-1,10,2.23),
                    (0,1.24,4.75,2.78),(-3.57,1.18,5.7,1.33),(3.61,1.27,6.28,1.36)]:
        base = (x,0,z)
        lathe(base,[(-.39,r*1.14),(.36,r*1.11),(.8,r), (h-.82,r),
                    (h-.46,r*1.09),(h-.14,r*1.09)],wall,16)
        for y in [.67,h-1.14,h-.15]:
            lathe((x,y,z),[(-.096,r*1.09),(-.037,r*1.14),(.11,r*1.09)],honey,16)
        for i in range(7):
            a=tau*i/7
            if not i and x==0 and z>0:
                continue
            for y in [h-2.3] if h<7 else [h-2.45,h-4.93]:
                for width, height, offset, color in [(.313,.727,0,honey),(.243,.625,.054,'36579d'),(.058,.56,.114,cream)]:
                    bud((x+(r+offset)*sin(a),y,z+(r+offset)*cos(a)),
                        (width,height,.082),color,(0,a,0),7,5)
        for i in range(13):
            a=tau*i/13
            bud((x+r*cos(a),h-.46,z+r*sin(a)),(.204,.34,.204),trim,sides=6,rows=4)
        roof = [(0,r*1.19),(.35,r*1.12),(.82,r*.82),(2.94,r*.18),(3.56,.018)]
        if palace:
            roof=[(0,r*1.12),(.62,r*1.21),(1.46,r),(2.32,r*.48),(2.74,.051)]
        if x==0 and z>0:
            roof=[(0,r*1.19),(.34,r*1.07),(1.62,1.03)]
        lathe((x,h, z),roof,glaze,32,.055)
        if x!=0 or z<0:
            y=h+roof[-1][0]
            sweep([(x,y-.28,z),(x,y+1.49,z)],.066,honey)
            bud((x,y+.14,z),(.23,.23,.23),butter)
            if x==0:
                jewel((x,y+1.17,z),.86,butter)
            else:
                start=len(verts)
                for j in range(7):
                    t=j/6
                    for k in [-1,1]:
                        vertex((x+t*1.53,y+.95+.16*sin(t*6)+k*.426*(1-t*.71),z+.35*sin(t*5)),trim)
                    if j:
                        n=start+2*j
                        faces.append((n-2,n-1,n+1,n))
    for y,r,w,color in [(1.34,1.32,.13,'784768'),(1.29,1.073,.20,'4289ad')]:
        start=len(verts)
        for i in range(15):
            a=pi*i/14
            for height in [0,y+r*sin(a)]:
                vertex((r*cos(a),height,4.13+w),color)
            if i:
                n=start+2*i
                faces.append((n-2,n-1,n+1,n))
    jewel((0,1.55,4.42),.445,butter)
    for i in range(3):
        bud((0,.24-i*.12,4.27+i*.37),(1.57+i*.32,.21,.577),'f0afa0')
    finish('sun-palace' if palace else 'keep')


def alpine():
    # Irregular crests. The snowline follows the same profile as the lower rock.
    for k,(x,y,z,base) in enumerate([(-6,13,-1,6.5),(1,21,-2,8.2),(6,11,3,5.7),(-2,8,5,5.1)]):
        start=len(verts)
        for row,(h,r,color) in enumerate([(-.25,1.14,'565e8c'),(.21,.88,'7c7faf'),
                (.48,.59,'9991b7'),(.64,.48,'aca6c1'),(.65,.49,'edf7ff'),(.81,.286,'fbfcff'),(1,.034,'fffcf9')]):
            for i in range(14):
                a=tau*i/14
                off=sin(i*7.49+k*2)*.146 if row in (3,4) else 0
                radius=base*(r-off)*(1+.174*cos(a*5+k)+.11*sin(a*2))
                vertex((x+radius*cos(a)+sin(k+h*3)*1.49,(h+off)*y,z+radius*sin(a)),
                       color,.88+.12*sin(a*5+k))
        rings(start,7,14)
    finish('alpine')


def forest_friend(bird):
    # Two tiny spectators sit outside the lane. Each has a different silhouette.
    fur = '539ce7' if bird else 'ffc696'
    base = 'ecd5c9' if bird else 'fff2de'
    if not bird:
        for side in [-1,1]:
            tilt=-side*(.19 if side==1 else .54)
            bud((side*.31,2.038,-.071),(.202,.695,.159),fur,(0,0,tilt),12,9)
            bud((side*.323,2.06,.039),(.125,.523,.094),'fa8c95',(0,0,tilt),10,7)
        bud((.57,.485,-.35),(.299,.29,.29),base)
    else:
        for i in range(2):
            bud((i*.164-.1,1.862,.032),(.117,.331,.143),'2671b7',(0,0,.23+i*.41))
    bud((0,.581,0),(.586,.633,.508),fur,sides=14, rows=9)
    bud((0,.514,.289),(.478,.497,.299),base,sides=12,rows=8)
    bud((0,1.313,.067),(.779,.696,.65),fur,sides=18,rows=12)
    for side in [-1,1]:
        bud((side*.286,.116,.25),(.215,.17,.324),honey if bird else base)
        bud((side*.58,.732,.144),(.19,.382,.22),'346fd5' if bird else fur,
            (0,0,-side*(1.18 if bird else .51)))
        bud((side*.273,1.337,.671),(.084,.126,.057),'32203e',(0,side*.38,0))
        bud((side*.27-.015,1.384,.724),(.029,.035,.023),'ffffff')
        bud((side*.392,1.181,.607),(.113,.063,.041),'ff8692',(0,side*.5,0))
    if bird:
        bud((0,1.177,.751),(.164,.087,.16),honey)
    else:
        for side in [-1,1]:
            bud((.092*side,1.149,.687),(.14,.117,.064),base)
            sweep([(0,1.167,.768),(.063*side,1.107,.761),(.123*side,1.122,.751)],.012,'70224a',5)
        bud((0,1.211,.756),(.072,.046,.042),'944e53')
        bloom((-.423,1.82,.40),.203,'eb5275')
    finish('bluebird' if bird else 'bunny')


def fallen_branch(birch):
    # Separate heartwood cores, bark ridges, saw cuts and a new shoot.
    wood = 'ffe9ad' if birch else 'ac5430'
    ringshade = 'af6741' if birch else '71353a'
    axis = [-1.29,-1.23,-.76,.03,.64,1.15,1.23]
    heights = [.32,.32,.35,.33,.31,.31,.31]
    radii = [.299,.354,.329,.34,.311,.331,.292]
    sweep([(x,h,0) for x,h in zip(axis,heights)],radii,wood,14)
    for side in [-1,1]:
        x = 1.23 if side>0 else -1.29
        y = .31 if side>0 else .32
        for j, (r,tone) in enumerate([(.272,'ffdb91'),(.184,ringshade),(.164,'ffd28a'),(.071,'bf6d47')]):
            u=x+j*side*.006
            sweep([(u,y,0),(u+.008*side,y,0)],r,tone,14)
    for i in range(11):
        a = i*2.4
        if birch:
            x = -1.08+2.06*(i/11)
            path = [(x+.024*sin(k),.33+.338*cos(a+k*.25),.337*sin(a+k*.25)) for k in range(4)]
        else:
            x = -.98+.41*sin(a*3)
            path = [(x+k*.29,.329+.329*cos(a+k*.04),.329*sin(a+k*.04)) for k in range(6)]
        sweep(path,[.004]+[.027]*(len(path)-2)+[.004],ringshade if i%3 else 'ee9951',5)
    sweep([(-.41,.51,.04),(-.54,.80,.07),(-.81,1.06,.04)],[.126,.059,.015],wood)
    for x,y,a in [(-.89,.91,1.33),(-.64,1.14,-.75),(-.424,.847,-1.27)]:
        bud((x,y,.08),(.102,.236,.066),'8ac930',(0,0,a))
    if birch:
        bloom((-.64,.94,.15),.174,'ff637e')
    else:
        for x,h in [(.61,.24),(.83,.157)]:
            sweep([(x,.55,.09),(x,h+.56,.12)],.052,cream)
            bud((x,h+.59,.12),(.155,.12,.155),'ff5831')
            bud((x,h+.643,.239),(.036,.036,.021),cream)
    finish('birch' if birch else 'oak')


def splash():
    # The low bank sits over the road with a free-form shallow turquoise pool.
    start = len(verts)
    profile = [(.003,1,'6396b9'),(.053,.95,'91e6ed'),(.072,.87,'d9ffff'),
               (.075,.79,'58dce6'),(.081,.52,'38b9dc'),(.086,.26,'318ccd')]
    for y,r,tone in profile:
        for i in range(32):
            a = tau*i/32
            d = r*(1+.09*sin(3*a)+.08*cos(5*a))
            vertex((1.57*d*cos(a),y,.946*d*sin(a)),tone)
    rings(start,len(profile),32)
    for x,z,r in [(-.38,.15,.47),(.44,-.28,.327),(-.51,.162,.29)]:
        sweep([(x+r*cos(.39*k),.098,z+r*.67*sin(.39*k)) for k in range(12)],.019,'c4fbff',4)
    for x,z,r in [(.91,.29,.266),(-.77,-.364,.187),(.65,.524,.16)]:
        bud((x,.119,z),(r,.047,r*.91),'65c168',(0,0,.047),10,4)
    bloom((.926,.163,.28),.221,'ff9dcc',7,-1.11)
    finish('splash')


def snail():
    # Keep the spiral readable from both banks of the road.
    lemon, shell = 'ffd576', 'ed588a'
    bud((-.07,.226,0),(1.23,.247,.54),lemon,sides=15,rows=7)
    bud((.72,.734,.06),(.56,.593,.526),lemon,(0,0,-.23),16,9)
    bud((-.342,.907,0),(.868,.874,.63),shell,sides=16,rows=10)
    for side in [-1,1]:
        path = []
        for k in range(38):
            a,r = k*.3,.022+.0176*k
            path.append((-.342+cos(a)*r,.907+sin(a)*r,side*.624*math.sqrt(1-(r/.87)**2)))
        sweep(path,.057,'ffc790',6)
        x = .76+side*.214
        bud((x,.82,.545),(.071,.114,.054),'41233b')
        bud((x-.014,.864,.592),(.025,.034,.02),'ffffff')
        bud((x+.086*side,.689,.502),(.103,.065,.042),'ff9182')
        sweep([(x,1.12,.08),(x+.065*side,1.48,.12),(x+.24*side,1.629,.15)],.044,'e68642')
        bud((x+.24*side,1.629,.15),(.106,.106,.106),honey)
    sweep([(.66,.697,.586),(.722,.653,.591),(.802,.656,.591),(.872,.71,.577)],.017,'6f285a')
    bloom((-.65,1.685,.18),.242,cream)
    finish('snail')


def lantern_post():
    # A bent fern unfurls into a hanging bell. Its light is added in Three.
    lathe((0,0,0),[(0,.63),(.22,.62),(.33,.43),(.66,.32),(.76,.26)],'286763',12)
    sweep([(0,.55,0),(-.12,2.04,0),(-.31,3.25,0),(-.192,4.31,0),(.248,4.68,0),
           (.84,4.74,0),(1.26,4.45,0),(1.28,4.09,0)],[.24,.142,.129,.131,.132,.118,.077,.052],'1e635c',9)
    for i in range(4):
        bud((-.1-.29*(i%2),2+i*.57,0),(.21,.639,.169),'46b586',(0,0,-.83 if i%2==0 else .74))
    for i in [0,1]:
        lathe((0,.62+i*.23,0),[(0,.31),(.064,.32),(.09,.282)],butter,10)
    lathe((1.28,3.93,0),[(-1.32,.061),(-1.21,.294),(-1.13,.383),(-1.05,.364),
                      (-.91,.407,cream),(-.5,.313,'fff88c'),(-.42,.41),(-.24,.245),(-.11,.112),(.173,.058)],honey,10)
    for k in range(5):
        a=k*tau/5
        bud((1.28+sin(a)*.293,3.58,cos(a)*.293),(.183,.259,.221),'e95874',(0,a,0))
    jewel((1.28,2.46,.014),.22,butter)
    tuft(0,0,1.1,'4caf58')
    finish('bell-lamp')


try:
    flowers()
    shrub(False)
    shrub(True)
    canopy('apple',['328958','63ae42','9dca4a'])
    canopy('cherry',['f686a3','ffb6bb','eb6387'])
    canopy('lantern',['17505e','227a74','519e88'])
    pine(False)
    pine(True)
    cottage()
    mill()
    balloon('rose-balloon',['ed4375','ffb354',cream,'f66e76'])
    balloon('sky-balloon',['3381cb','54d2d1',cream,'9872ea'])
    moon()
    confectionery()
    cloudlet()
    geode()
    rocks('mesa', ['a5584b', 'd67952', 'f1b773'])
    rocks('reef', ['284c73', '376f87', '6ca8aa'])
    palms()
    festival()
    lookout(False)
    lookout(True)
    alpine()
    forest_friend(False)
    forest_friend(True)
    fallen_branch(False)
    fallen_branch(True)
    splash()
    snail()
    lantern_post()
    export()
finally:
    bpy.context.window.scene = previous_scene
