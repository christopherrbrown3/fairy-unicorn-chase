"""Original Fairy Unicorn Chase character masters, authored with Blender.

Run with Blender 5.x: blender --background --factory-startup --python this_file
Set PROJECT_DIR below to build in another checkout.
The live MCP run creates its own scene and restores the user's active scene.
The character master can be saved separately from the exported GLBs.
Game coordinates are X right, Y up, Z forward; the exporter converts to glTF.
"""
import bpy
import bmesh
import math
from math import sin, cos, pi
from mathutils import Vector, Euler

PROJECT_DIR = '.'
previous_scene = bpy.context.window.scene
scene = bpy.data.scenes.new('Fairy Unicorn Chase | character atelier')
bpy.context.window.scene = scene
scene.unit_settings.scale_length = 1
TAU = math.tau


def xyz(p):
    return Vector((p[0], -p[2], p[1]))


def game(p):
    return Vector((p[0], p[2], -p[1]))


def linear(v):
    return v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4


def rgb(hex_color):
    return tuple(linear(int(hex_color[i:i+2], 16) / 255) for i in (1, 3, 5))


def material(name, color, roughness=.45, metalness=0, alpha=1):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    shader = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    shader.inputs['Base Color'].default_value = (*rgb(color), alpha)
    shader.inputs['Roughness'].default_value = roughness
    shader.inputs['Metallic'].default_value = metalness
    shader.inputs['Alpha'].default_value = alpha
    mat.diffuse_color = (*rgb(color), alpha)
    if alpha < 1:
        mat.use_nodes = True
        mat.surface_render_method = 'DITHERED'
    return mat


coat = material('Coat | velvet', '#ffffff', .53)
hair = [material('Hair | strand ' + str(i), c, .32, .08) for i, c in enumerate(
    ['#ffd45d', '#f4bc36', '#ffe393', '#dca02b', '#fff1bd'])]
gold = material('Gold | brushed champagne', '#e9bd68', .29, .72)
cream = material('Ivory | embroidered silk', '#f9e9bf', .48)
leather = material('Leather | saddle and bridle', '#7d4c3b', .51)
blue = material('Dress | cornflower silk', '#448fce', .48)
blue_dark = material('Dress | indigo piping', '#245a99', .47)
blue_light = material('Dress | sky organza', '#a6d8ed', .49)
skin = material('Skin | peach', '#f7cfb0', .51)
blush = material('Blush | rose', '#eb8281', .6)
lip = material('Smile | rosewood', '#863743', .52)
eye_white = material('Eyes | warm porcelain', '#fff9ec', .25)
iris = material('Eyes | iris', '#ffffff', .31)
limbal = material('Eyes | limbal ring', '#342539', .34)
ink = material('Eyes | midnight', '#221727', .22)
shine = material('Eyes | catchlight', '#ffffff', .12)
hoof = material('Hooves | polished horn', '#78564e', .32)
nostril = material('Nostrils | soft umber', '#80535b', .7)
wing_mat = material('Wings | opal membrane', '#b8dfef', .27, .15, .43)
wing_vein = material('Wings | pearl veins', '#ddedf1', .36, .15)

parts = []


def mesh(name, vertices, faces, mat, bone=None, uv=None):
    data = bpy.data.meshes.new(name)
    data.from_pydata([xyz(v) for v in vertices], [], faces)
    data.update()
    obj = bpy.data.objects.new(name, data)
    scene.collection.objects.link(obj)
    if mat:
        data.materials.append(mat)
    for poly in data.polygons:
        poly.use_smooth = True
    if uv:
        layer = data.uv_layers.new(name='UVMap')
        for poly in data.polygons:
            for loop_index in poly.loop_indices:
                layer.data[loop_index].uv = uv[data.loops[loop_index].vertex_index]
    if bone:
        obj.vertex_groups.new(name=bone).add(list(range(len(vertices))), 1, 'REPLACE')
    parts.append(obj)
    return obj


def ellipsoid(name, center, radii, mat, bone=None, rotation=(0, 0, 0), sides=16, rings=12):
    matrix = Euler(rotation).to_matrix()
    vertices, uv = [], []
    for j in range(rings + 1):
        a = math.pi * j / rings
        for i in range(sides + 1):
            b = TAU * i / sides
            v = matrix @ Vector((radii[0] * math.sin(a) * math.cos(b), radii[1] * math.cos(a), radii[2] * math.sin(a) * math.sin(b)))
            vertices.append(Vector(center) + v)
            uv.append((i / sides, j / rings))
    faces = []
    for j in range(rings):
        for i in range(sides):
            a = j * (sides + 1) + i
            faces.append((a, a+1, a+sides+2, a+sides+1))
    return mesh(name, vertices, faces, mat, bone, uv)


def sample(points, t):
    points = [Vector(p) for p in points]
    u = min(t, .999999) * (len(points)-1)
    i = int(u)
    f = u-i
    a, b, c, d = points[max(i-1, 0)], points[i], points[min(i+1, len(points)-1)], points[min(i+2, len(points)-1)]
    return .5 * ((2*b) + (-a+c)*f + (2*a-5*b+4*c-d)*f*f + (-a+3*b-3*c+d)*f*f*f)


def strand(name, points, radius, mat, bone, flat=1, segments=24, sides=10, taper=True, grooves=0):
    vertices, uv = [], []
    previous_right = None
    for j in range(segments+1):
        t = j/segments
        p = sample(points, t)
        direction = (sample(points, min(1, t+.002)) - sample(points, max(0, t-.002))).normalized()
        guide = Vector((0, 0, 1)) if abs(direction.z) < .94 else Vector((0, 1, 0))
        # Parallel transport prevents the cross section snapping when a curl
        # passes the guide axis (which otherwise creates visible ribbon spikes).
        right = direction.cross(guide).normalized() if previous_right is None else (previous_right-direction*previous_right.dot(direction)).normalized()
        previous_right = right
        normal = direction.cross(right).normalized()
        r = radius * (max(.025, (math.sin(math.pi*(.1+.9*t)))**.5) if taper else 1)
        if mat in hair:
            r*=.91+.15*sin(pi*t)
            r*=min(1,((1-t)*3.15)**.59+.013)
        for i in range(sides+1):
            a = TAU*i/sides
            relief = 1 + grooves*math.cos(a*5)
            vertices.append(p + r*relief*(right*math.cos(a) + normal*math.sin(a)*flat))
            uv.append((i/sides, t))
    faces = []
    for j in range(segments):
        for i in range(sides):
            a = j*(sides+1)+i
            faces.append((a, a+1, a+sides+2, a+sides+1))
    faces.extend([tuple(range(sides, -1, -1)), tuple(segments*(sides+1)+i for i in range(sides+1))])
    lock = mesh(name, vertices, faces, mat, bone, uv)
    if mat in hair:
        # Velvet roots and a lighter bend, without a separate texture per mane.
        shades = []
        for u,t in uv:
            shine_band = math.exp(-((t - .4) / .13)**2)
            value=.78+.16*shine_band+.06*cos(6*TAU*u+2*t)+.09*t
            shades.append((value,value*(.74+.24*t),value*(.68+.32*t)))
        paint(lock, shades)
    return lock


def line(name, points, radius, mat, bone, segments=24):
    return strand(name, points, radius, mat, bone, segments=segments, sides=6, taper=False)


def star(name, center, size, mat, bone, normal=(0, 0, 1)):
    n = Vector(normal).normalized()
    u = Vector((0, 1, 0)).cross(n).normalized()
    v = n.cross(u)
    verts = [Vector(center) + n*.008]
    for i in range(10):
        a = math.pi/2+math.pi*i/5
        r = size if i%2 == 0 else size*.43
        verts.append(Vector(center)+u*math.cos(a)*r+v*math.sin(a)*r)
    return mesh(name, verts, [(0, i+1, (i+1)%10+1) for i in range(10)], mat, bone)


def rigid_weights(obj, bone):
    obj.vertex_groups.clear()
    obj.vertex_groups.new(name=bone).add(list(range(len(obj.data.vertices))), 1, 'REPLACE')


def join(objects, name):
    bpy.ops.object.select_all(action='DESELECT')
    for obj in objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.object.join()
    obj = bpy.context.object
    obj.name = name
    return obj


def sculpt(objects, name, voxel=.038):
    obj = join(objects, name)
    obj.data.remesh_voxel_size = voxel
    bpy.ops.object.voxel_remesh()
    smooth = obj.modifiers.new('Hand smoothed organic silhouette', 'SMOOTH')
    smooth.factor, smooth.iterations = 1.15, 6
    bpy.ops.object.modifier_apply(modifier=smooth.name)
    decimate = obj.modifiers.new('Mobile topology', 'DECIMATE')
    decimate.ratio = .56
    bpy.ops.object.modifier_apply(modifier=decimate.name)
    for poly in obj.data.polygons:
        poly.use_smooth = True
    return obj


def paint(obj, values):
    colors = obj.data.color_attributes.new(name='Color', type='FLOAT_COLOR', domain='POINT')
    for value, color in zip(values, colors.data):
        color.color = (*value, 1)
    obj.data.color_attributes.active_color = colors


def blend(a, b, t):
    return tuple(x*(1-t)+y*t for x, y in zip(a, b))


def eye(surface, center, normal, size, fairy=False, unicorn=False):
    # Both lids and the cornea follow the actual socket. The limbus darkens
    # into the upper lid and has a narrow band of colour at the waterline.
    first = len(parts)
    side = 1 if center[0] > 0 else -1
    n = Vector(normal).normalized()
    tangent = Vector((n.z,0,-n.x)).normalized()
    up = n.cross(tangent)
    center = Vector(center)
    tall = .675 if fairy else .715
    def point(x,y,lift=0):
        dy = tall*y*(1-.28*x*x)+.085*x*side
        base = center+(x*tangent+dy*up)*size
        hit, co, _, _ = surface.ray_cast(xyz(base+n*.28), xyz(-n))
        if not hit:
            raise ValueError('Socket missed '+surface.name)
        dome=max(0,1-(x*x+y*y)*.91)*size*(.109 if fairy else .168)
        return game(co)+n*(.003+dome+lift)
    def color_at(mode,r,y,a):
        if mode=='iris': return flecks(r,y,a)
        if mode=='sclera': return white(r,y,a)
        return (1,1,1)
    def disc(name, material, w, h, cx, cy, lift, color=None, rings=4, seg=28):
        verts, shades = [point(cx,cy,lift)], [color_at(color,0,0,0)]
        faces=[]
        for j in range(1,rings+1):
            r=j/rings
            for i in range(seg):
                a=TAU*i/seg
                x, y=cos(a)*r,sin(a)*r
                verts.append(point(cx+w*x,cy+h*y,lift))
                shades.append(color_at(color,r,y,a))
                k,l=(j-1)*seg+i+1,(j-1)*seg+(i+1)%seg+1
                faces.append((0,k,l) if j==1 else (k-seg,k,l,l-seg))
        obj = mesh(name,verts,faces,material,'head')
        paint(obj,shades)
    def flecks(r,y,a):
        tone=rgb('#428aae') if fairy else (1,1,1) if unicorn else rgb('#dc9142')
        value=(1-.65*max(0,y+.13))*(1-.76*r**10)*(.93+.12*sin(13*a+2*r)+.11*sin(19*a))
        return blend((.025,.015,.037),tone,max(0,value))
    def white(r,y,a):
        return blend((1,.986,.968),(.44,.37,.46),.32*r*r+.48*max(0,y))
    disc('Tear film',eye_white if fairy else limbal,1.055,1.015,0,0,0,'sclera')
    x=-side*(.088 if fairy else .108)
    w=.643 if fairy else .86
    disc('Limbal edge',limbal,w,.984,x,.02,.0016)
    disc('Radial iris',iris,w-.082,.907,x,.012,.0033,'iris',6,40)
    disc('Pupil',ink,.382 if fairy else .623,.567 if fairy else .48,x,.09,.005,seg=24)
    disc('Sky reflection',shine,.144,.18,x-.231,.35,.008,rings=2,seg=14)
    disc('Ground bounce',shine,.058,.071,x+.282,-.41,.007,rings=2,seg=10)
    for lid in [1,-1]:
        line_points=[point(1.034*cos(a),lid*.989*sin(a),.0038)
                     for a in [pi*j/20 for j in range(21)]]
        strand('Upper eyelashes' if lid==1 else 'Waterline',line_points,
               size*(.094 if lid==1 else .039),ink if lid==1 else lip,
               'head',flat=.76,segments=22,sides=6)
    for i in range(4):
        a=.19+i*.18
        start=point(side*1.012*cos(a),.96*sin(a),.004)
        strand('Lash',[start,start+tangent*(side*.011)+up*.003+n*.006,
               start+tangent*(side*(.022-.002*i))+up*(.014+.003*i)+n*.015],
               .0036,ink,'head',segments=5,sides=5)
    for obj in parts[first:]:
        obj.vertex_groups.new(name='blink').add(list(range(len(obj.data.vertices))),1,'REPLACE')
    # Lid folds remain on the face during a blink.
    fold=[point(1.095*cos(a),1.14*sin(a)+.046) for a in [pi*j/18 for j in range(2,17)]]
    strand('Lid fold',fold,.0022 if fairy else .0049,blush if fairy else nostril,'head',segments=16,sides=5)


def fairy_face():
    vertices, faces, shades = [], [], []
    base, warm, blush_tone = rgb('#ffdab8'),rgb('#c58066'),rgb('#f78e80')
    sides,rows=104,72
    def gauss(x,y,u,v):
        return math.exp(-((x/u)**2+(y/v)**2))
    for j in range(rows+1):
        a=(.002+.996*j/rows)*pi
        h=cos(a)
        for i in range(sides):
            b=i*TAU/sides
            jaw=max(0,-h-.21)
            x=.355*sin(a)*sin(b)*(1-.25*jaw**1.5)
            y=3.274+.411*h
            z=-.04+.331*sin(a)*cos(b)-.036*jaw
            c=blend(warm,base,.92-.52*abs(h)**3)
            if cos(b)>0:
                d=abs(x)
                cheek=gauss(d-.18,y-3.156,.088,.058)
                socket=gauss(d-.136,y-3.251,.081,.053)
                brow=gauss(d-.14,y-3.325,.093,.032)
                nose=gauss(x,y-3.165,.040,.031)
                bridge=gauss(x,y-3.223,.033,.091)
                ala=gauss(d-.035,y-3.151,.021,.018)
                lips=gauss(x,y-3.071,.094,.061)
                chin=gauss(x,y-2.975,.09,.046)
                dimple=gauss(d-.099,y-3.083,.022,.023)
                z+=.054*nose+.023*bridge+.025*ala+.021*cheek+.009*brow-.012*socket
                z+=.021*lips+.028*chin-.009*dimple
                c=blend(c,warm,.34*socket+.21*dimple+.51*gauss(x,y-3.132,.045,.015))
                c=blend(c,blush_tone,.55*cheek+.28*nose+.32*lips+.14*ala)
            vertices.append((x,y,z))
            shades.append(c)
            if j<rows:
                k=j*sides+i
                l=j*sides+(i+1)%sides
                faces.append((k,l,l+sides,k+sides))
    face=mesh('Mia | cheekbones and sculpted smile',vertices,faces,coat,'head')
    paint(face,shades)
    def skin_point(x,y,depth=.002):
        hit,co,_,_=face.ray_cast(xyz((x,y,.65)),xyz((0,0,-1)))
        return game(co)+Vector((0,0,depth))
    for side in [-1,1]:
        ellipsoid('Fairy ear',(side*.341,3.213,-.022),(.062,.108,.049),skin,'head',(0,0,-side*.36))
        ellipsoid('Ear interior',(side*.361,3.219,.013),(.030,.067,.022),blush,'head',(0,0,-side*.36))
        eye(face,(side*.137,3.245,.243),(side*.35,0,1),.068,True)
        brow = [skin_point(side*x,y) for x,y in [(.063,3.34),(.103,3.349),(.163,3.352),(.218,3.326)]]
        strand('Honey brow',brow,.008,leather,'head',flat=.61,segments=14,sides=6)
        pts=[skin_point(side*x,y) for x,y in [(.019,3.141),(.031,3.144),(.042,3.14)]]
        strand('Nostril shadow',pts,.0031,nostril,'head',flat=.6,segments=6,sides=5)
        for i in range(7):
            x=.131+i*.016
            y=3.159+.016*sin(i*3.84+side)+.013*cos(i)
            r=.0027+.0012*cos(i*5)
            ellipsoid('Sun freckle',skin_point(side*x,y,.0007),(r,r,r*.53),nostril,'head',sides=6,rings=4)
    # Sculpt a bowed top lip, the parting of the lips and a little ivory smile.
    def lip_strip(part, mat):
        verts,faces,shades=[],[],[]
        for i in range(33):
            t=i/16-1
            x=.092*t
            w=1-t*t
            line_y=3.091-.020*w
            top=line_y+.002*w
            bottom=line_y-.021*w
            low,high=bottom,top
            color=(1,1,1)
            if part=='Upper lip':
                low,high=top-.001,top+w*(.009+.006*math.exp(-((abs(t)-.33)/.21)**2))
                color=(.86,.49,.52)
            if part=='Lower lip':
                low,high=bottom-.016*w,bottom+.001
            if part=='Teeth':
                low,high=top-.009*w,top-.0003
            for k in range(5):
                f=k/4
                extra=(.009*sin(pi*f) if mat==blush else .002 if mat==eye_white else 0)
                verts.append(skin_point(x,low+(high-low)*f,.003+extra*w))
                shades.append(tuple(v*(.77+.22*w) for v in color))
                n=len(verts)-1
                if i and k:
                    faces.append((n-6,n-1,n,n-5))
        paint(mesh(part,verts,faces,mat,'head'),shades)
    for part,mat in [('Warm smile',lip),('Teeth',eye_white),('Upper lip',blush),('Lower lip',blush)]:
        lip_strip(part,mat)
    return face


def make_rig(name, bones):
    armature = bpy.data.armatures.new(name+' skeleton')
    rig = bpy.data.objects.new(name+' rig', armature)
    scene.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for name, pos, parent in bones:
        bone = armature.edit_bones.new(name)
        bone.head = xyz(pos)
        bone.tail = bone.head + Vector((0, 0, .16))
        if parent:
            bone.parent = armature.edit_bones[parent]
    bpy.ops.object.mode_set(mode='OBJECT')
    return rig


def groom_shapes(obj):
    # Each haircut modifies the same combed strands, leaving the dock,
    # enamel accessories and hairline fixed. Preview with Blender shape keys.
    plume=obj.shape_key_add(name='Plume',from_mix=False)
    bob=obj.shape_key_add(name='Bob',from_mix=False)
    bob.value=plume.value=0
    mane=obj.vertex_groups['mane'].index
    tail=obj.vertex_groups['tail_tip'].index
    for v in obj.data.vertices:
        x,y,z=game(v.co)
        for group in v.groups:
            if group.group==mane:
                h=group.weight*min(1,max(0,(abs(x)-.084)/.212))
                curl=.058*sin(9*y+2*z)
                plume.data[v.index].co+=xyz((x*.44*h,(-.167+curl)*h,(-.118+curl)*h))
                bob.data[v.index].co+=xyz((-.09*x*h,.218*h,.208*h))
            elif group.group==tail:
                h=group.weight
                flare=max(0,1.048-y)
                plume.data[v.index].co+=xyz((h*(.288*x-.147*sin(4.8*y-.78)),
                    h*.286*flare**2,-h*(.309+.124*sin(4.78*y-.66))))
                bob.data[v.index].co+=xyz((h*(.206+.16*x),h*(1.545-y)*.428,h*.316))


def finish(name, bones, start, output):
    objects = [obj for obj in list(scene.objects) if obj.type == 'MESH' and obj.get('finished') is None]
    # Transparent wings stay separate for correct depth sorting.
    opaque, transparent, options = [], [], {}
    for obj in objects:
        if name=='Mia' and obj.data.materials[0] in (leather,nostril):
            # Paint warm face accents into the existing vertex-colour layer.
            shade=rgb('#975834' if obj.data.materials[0]==leather else '#a86558')
            obj.data.materials[0]=coat
            paint(obj,[shade]*len(obj.data.vertices))
        # Only silk and hair sample textures. Remove auto-generated voxel UVs
        # and unused detail seams before joining the painted parts.
        if obj.data.materials[0] not in hair+[blue,blue_light,blue_dark]:
            for layer in list(obj.data.uv_layers):
                obj.data.uv_layers.remove(layer)
        if not obj.data.color_attributes.get('Color'):
            paint(obj, [(1, 1, 1)] * len(obj.data.vertices))
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
        bm.to_mesh(obj.data)
        bm.free()
        if obj.data.materials[0].name.startswith('Finery |'):
            options.setdefault(obj.data.materials[0].name, []).append(obj)
        else:
            (transparent if wing_mat in obj.data.materials[:] else opaque).append(obj)
    merged = [join(opaque, name+' | sculpt and wardrobe')]
    for obj in merged:
        if obj.vertex_groups.get('blink'):
            obj.shape_key_add(name='Basis')
            blink = obj.shape_key_add(name='Blink')
            blink.value = 0
            index = obj.vertex_groups['blink'].index
            eye_height = 2.92+.89*(3.245-2.92) if name=='Mia' else 2.513
            for vertex in obj.data.vertices:
                if any(g.group==index for g in vertex.groups):
                    blink.data[vertex.index].co.z = eye_height+(vertex.co.z-eye_height)*.04
            if name=='Unicorn':
                groom_shapes(obj)
    for obj in transparent:
        merged.append(obj)
    merged.extend(join(items, style) for style,items in options.items())
    rig = make_rig(name, bones)
    for obj in merged:
        obj.parent = rig
        mod = obj.modifiers.new('Character deformation', 'ARMATURE')
        mod.object = rig
        obj['finished'] = True
    bpy.ops.object.select_all(action='DESELECT')
    rig.select_set(True)
    for obj in merged:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.export_scene.gltf(filepath=PROJECT_DIR+'/public/assets/models/'+output, export_format='GLB', use_selection=True, use_active_scene=True, export_vertex_color='ACTIVE', export_animations=False, export_yup=True, export_extras=False)
    triangles = sum(sum(len(p.vertices)-2 for p in obj.data.polygons) for obj in merged)
    print(name, 'exported:', triangles, 'triangles;', len(bones), 'bones')
    return rig


def bow(name, origin, size, fabric, bone):
    def point(x,y,z):
        return Vector(origin) + Vector((x,y,z))*size
    for side in [-1,1]:
        strand(name+' silk loop', [point(0,0,0), point(.16*side,.10,-.024),
               point(.26*side,.094,-.035), point(.235*side,-.055,-.05),
               point(.045*side,-.015,-.018)], .066*size, fabric, bone, flat=.68, segments=18, sides=8)
        strand(name+' trailing sash', [point(.03*side,-.02,0), point(.12*side,-.13,-.075),
               point(.17*side,-.29,-.09), point(.27*side,-.34,-.03)],
               .062*size, fabric, bone, flat=.46, segments=14, sides=8)
    ellipsoid(name+' knot',origin,(.083*size,.087*size,.073*size),gold,bone)
    star(name+' star clasp',point(0,0,-.075),.069*size,cream,bone,(0,0,-1))


def finery():
    # Alternative headpieces share the head joint. Each becomes one primitive,
    # so the game can select one style per friend while sharing the rig.
    def enamel(style):
        return material('Finery | '+style,'#ffffff',.33,.16)

    def bead(center, radii, color, angle=0):
        obj = ellipsoid('Enamel', center, radii, finish_mat, 'head', (0,0,angle), sides=10, rings=7)
        paint(obj, [rgb(color)] * len(obj.data.vertices))

    def wire(points, radius, color):
        obj = line('Gilt filigree', points, radius, finish_mat, 'head', 12)
        paint(obj, [rgb(color)] * len(obj.data.vertices))

    gilt, pearl, mint, coral = '#efa641', '#fff0bd', '#67dcca', '#fa547d'
    finish_mat=enamel('garden')
    for x,y,z,r in [(-.28,2.87,1.134,.15),(-.13,2.92,1.224,.11),(.045,2.90,1.245,.090)]:
        for j in range(5):
            a=TAU*j/5
            bead((x-r*.57*math.sin(a),y+r*.57*math.cos(a),z),(r*.38,r*.59,.044),coral if r==.15 else pearl,a)
        bead((x,y,z+.046),(r*.44,r*.44,.037),gilt)
    finish_mat=enamel('royal')
    wire([(-.34,2.81,1.07),(-.18,2.83,1.223),(0,2.86,1.287),(.18,2.83,1.223),(.34,2.81,1.07)],.035,gilt)
    for i in range(-2,3):
        x=i*.14
        z=1.278-x*x*2
        h=.23-.051*abs(i)
        wire([(x-.071,2.85,z+x*.25),(x,2.85+h,z),(x+.071,2.85,z-x*.25)],.027,gilt)
        bead((x,2.85+h,z),(.047,.055,.046),mint if i%2==0 else pearl)
    finish_mat=enamel('butterfly')
    for side in [-1,1]:
        bead((-.263+side*.093,2.978,1.15),(.083,.156,.055),mint,-side*.59)
        bead((-.263+side*.083,2.797,1.15),(.070,.098,.053),'#ae66cd',side*.69)
        bead((-.263+side*.122,3.026,1.203),(.027,.032,.016),pearl)
    bead((-.263,2.893,1.209),(.039,.116,.036),gilt)
    finish_mat=enamel('comet')
    for i in range(3):
        x=-.31+i*.128
        obj=star('Star pin',(x,2.932-i*.063,1.125+i*.085),.162-i*.038,finish_mat,'head',(-.35,.16,1))
        paint(obj,[rgb(gilt if i!=1 else pearl)]*len(obj.data.vertices))
    for i in range(3):
        wire([(-.32,2.87,1.068),(-.383,2.79,.952),(-.405,2.65-i*.04,.76-i*.045)],.017,gilt)
        bead((-.405,2.65-i*.04,.76-i*.045),(.033,.046,.033),pearl)
    finish_mat=enamel('frost')
    for side in [-1,1]:
        for i in range(3):
            x=side*(.173+i*.08)
            bead((x,2.96-.058*i,1.19-.045*i),(.057,.174,.055),[mint,'#87c2ff',pearl][i],-side*(.32+i*.36))
            bead((x,2.834-.022*i,1.228-.04*i),(.051,.05,.043),pearl)
    finish_mat=enamel('orchard')
    for side in [-1,1]:
        bead((side*.265,2.953,1.116),(.084,.163,.035),'#46ae83',-side*.94)
        bead((side*.175,2.938,1.202),(.058,.138,.035),mint,side*.42)
        for i in range(3):
            bead((side*(.13+i*.073),2.834+.027*(i%2),1.24-i*.039),(.058,.059,.060),coral if i!=1 else '#ae365c')


def flank_star(body, side, y, z, radius, mat, lift):
    # Conform the embroidery to the curved coat, including the points.
    obj=star('Embroidered flank',(side*.54,y,z),radius,mat,'root',(side,0,0))
    for vertex in obj.data.vertices:
        hit, point, _, _=body.ray_cast(Vector((side,vertex.co.y,vertex.co.z)), Vector((-side,0,0)))
        if hit:
            vertex.co.x=point.x+side*lift
    return obj


def section_solid(name, sections, mat, vertical=False, bone=None, sides=20):
    # Each station gives its centre and the width and depth of the cross
    # section. Offsetting successive centres defines the line of a limb.
    verts,faces=[],[]
    for j,(x,y,z,rx,ry) in enumerate(sections):
        for i in range(sides):
            a=TAU*i/sides
            verts.append((x+rx*cos(a), y if vertical else y+ry*sin(a),
                          z+ry*sin(a) if vertical else z))
            if j:
                k=j*sides+i
                l=j*sides+(i+1)%sides
                faces.append((k-sides,l-sides,l,k))
    faces.append(tuple(range(sides-1,-1,-1)))
    faces.append(tuple(range(len(verts)-sides,len(verts))))
    return mesh(name,verts,faces,mat,bone)


def listening_ear(side, light, base):
    # A cupped pinna with a warm velvet recess and a darker pointed tip.
    verts,faces,colors=[],[],[]
    profile=[(2.686,.189,.842,.091,.058),(2.77,.202,.866,.111,.076),
             (2.86,.229,.893,.108,.072),(2.965,.253,.921,.087,.072),
             (3.061,.276,.957,.045,.042),(3.129,.278,.996,.007,.009)]
    for j,(y,cx,cz,w,d) in enumerate(profile):
        for i in range(24):
            a=TAU*i/24
            opening=max(0,sin(a))**5
            cup=opening*sin(pi*j/5)
            x=w*cos(a)
            z=d*sin(a)-.095*cup
            verts.append((side*(cx+x*.96+z*.27),y,cz+z*.96-x*.27))
            c=blend(light,base,.34+.54*j/5)
            c=blend(c,(.17,.081,.072),.45*max(0,(j-3)/2))
            colors.append(blend(c,rgb('#c26c67'),min(1,cup*1.68)))
            if j:
                k=j*24+i
                l=j*24+(i+1)%24
                faces.append((k-24,l-24,l,k))
    faces.append(tuple(range(len(verts)-24,len(verts))))
    paint(mesh('Listening ear',verts,faces,coat,'head'),colors)


def muzzle_detail(body,side,light,base):
    # Project the lip crease and the flared, comma-shaped nostril onto the
    # living surface, including after voxel remeshing.
    n=Vector((.724*side,.15,.69)).normalized()
    u=Vector((.69*side,0,-.724))
    v=Vector((0,1,0))
    def point(a,b,lift):
        p=Vector((side*.153,2.07,1.747))+u*a+v*b
        hit,co,_,_=body.ray_cast(xyz(p+n*.32),xyz(-n))
        if not hit:
            raise ValueError('Missed muzzle')
        return game(co)+n*lift
    verts=[point(0,0,.002)]
    colors=[rgb('#301e26')]
    faces=[]
    runs=[(.66,.004),(.92,.009),(1.04,.016),(1.24,.022),(1.45,.012),(1.62,.002)]
    for j,(r,lift) in enumerate(runs):
        for i in range(24):
            a=TAU*i/24
            x=.041*cos(a)*r+.015*r*sin(a)
            y=.056*sin(a)*r+.011*cos(a)**2*r
            verts.append(point(x,y,lift))
            colors.append([rgb('#402639'),rgb('#5e3c47'),rgb('#ac756c'),
                           blend(light,rgb('#f3aca8'),.56),blend(base,light,.79),light][j])
            k,l=j*24+1+i,j*24+1+(i+1)%24
            faces.append((0,k,l) if j==0 else (k-24,k,l,l-24))
    paint(mesh('Nostril and alar fold',verts,faces,coat,'head'),colors)
    crease=[]
    for i in range(17):
        t=i/16
        a=t*1.66
        n_lip=Vector((side*sin(a),0,cos(a)))
        p=Vector((0,1.941+.044*t**4,1.613))
        hit,co,_,_=body.ray_cast(xyz(p+n_lip*.44),xyz(-n_lip))
        if hit: crease.append(game(co)+n_lip*.004)
    strand('Lower lip',crease,.008,nostril,'head',segments=15,sides=6)


def make_hoof(name,side,z,unicorn):
    # Narrower coronet, broad heel, slanted outer wall and a rounded toe.
    bone=name+'_hoof'
    x=side*.312
    levels=[(.228,.047,.095,.101),(.19,.063,.116,.126),(.149,.069,.122,.147),
            (.054,.101,.142,.184),(.023,.103,.142,.183),(.009,.104,.13,.172)]
    foot=section_solid('Hoof wall',[(x,y,z+dz,w,d) for y,dz,w,d in levels],hoof,True,bone,20)
    paint(foot,[(.5+.10*j,.44+.104*j,.39+.12*j) for j in (4,5,5,3,1,0) for _ in range(20)])
    if unicorn:
        band=[(x+cos(a)*.141,.066,z+.097+sin(a)*.18) for a in [TAU*i/24 for i in range(25)]]
        strand('Gold hoof band',band,.008,gold,bone,segments=24,sides=5,taper=False)


def two_joint_weights(obj,base,tip,axis,start,length):
    obj.vertex_groups.clear()
    a,b=(obj.vertex_groups.new(name=name) for name in [base,tip])
    for v in obj.data.vertices:
        pos=game(v.co)[axis]
        w=min(1,max(0,((abs(pos) if axis==0 else pos)-start)/length))
        w=w*w*(3-2*w)
        if w<1: a.add([v.index],1-w,'REPLACE')
        if w>0: b.add([v.index],w,'REPLACE')


def saddlery(body):
    # Drape the pad over the actual ribs. A curved back edge wraps the flank.
    def pad(a,t):
        theta=a*(1.34-.24*abs(t*2-1)**4)
        z=-.605+t*.895+.09*a*a*(.55-.85*t)
        n=Vector((sin(theta),cos(theta),0))
        p=Vector((0,1.435,z))
        hit,co,_,_=body.ray_cast(xyz(p+n*1.15),xyz(-n))
        return game(co)+n*(.022+.005*cos(12*theta+15*t)*cos(12*theta-15*t))
    cells,rows=40,24
    verts,faces,colors=[],[],[]
    for j in range(rows+1):
        t=j/rows
        for i in range(cells+1):
            a=2*i/cells-1
            verts.append(pad(a,t))
            quilt=(cos(a*17+t*15)*cos(a*17-t*15)+1)/2
            colors.append((.62+.30*quilt,.74+.23*quilt,.80+.2*quilt))
            if j<rows and i<cells:
                v=j*(cells+1)+i
                faces.append((v,v+1,v+cells+2,v+cells+1))
    paint(mesh('Quilted cornflower saddle cloth',verts,faces,blue_dark,'root'),colors)
    for side in [-1,1]:
        for a,mat,r in [(1,gold,.012),(.94,blue_light,.005)]:
            line('Rolled braid',[pad(side*a,i/rows) for i in range(rows+1)],r,mat,'root')
        line('Pad piping',[pad(i/20-1,0 if side<0 else 1) for i in range(41)],.012,gold,'root',40)
        # Leather and brass stirrup lies against the instep.
        line('Stirrup leather',[(side*.345,1.88,-.023),(side*.531,1.806,.065),
             (side*.578,1.70,.246)],.016,leather,'root')
        line('Stirrup iron',[(side*.563,1.705,.246),(side*.602,1.62,.246),
             (side*.591,1.54,.246),(side*.495,1.527,.246),(side*.418,1.543,.246)],.015,gold,'root')
        rivet=pad(side*.78,.13)
        star('Gilt embroidery',rivet,.07,gold,'root',(side,.26,0))
        ellipsoid('Saddle stud',rivet,(.017,.021,.021),cream,'root',sides=10,rings=6)
    ellipsoid('Leather cantle',(0,1.928,-.353),(.331,.042,.132),leather,'root')
    ellipsoid('Leather seat',(0,1.927,-.112),(.331,.056,.327),leather,'root')
    # Rotate the noseband perpendicular to the sloping nasal bridge.
    up=Vector((0,.752,.659))
    def band(a):
        n=Vector((sin(a),0,0))+up*cos(a)
        c=Vector((0,2.196,1.485))
        hit,co,_,_=body.ray_cast(xyz(c+n*.55),xyz(-n))
        return game(co)+n*.011
    line('Fitted noseband',[band(TAU*i/56) for i in range(57)],.019,leather,'head',56)
    for side in [-1,1]:
        near=band(side*1.47)
        cheek=[]
        for y,z in [(2.736,.888),(2.603,.927),(2.466,.972),(2.321,1.043),
                    (2.271,1.119),(2.246,1.207),(2.219,1.311),(2.211,1.41)]:
            hit,co,_,_=body.ray_cast(xyz((side*.66,y,z)),xyz((-side,0,0)))
            if hit: cheek.append(game(co)+Vector((side*.014,0,0)))
        line('Leather bridle cheekpiece',cheek+[near],.019,leather,'head',32)
        for i,p in enumerate((cheek[2],near)):
            ellipsoid('Brass boss',p,(.025,.041,.041),gold,'head',sides=14,rings=8)
            ellipsoid('Enamel inset',p+Vector((side*.022,0,0)),(.009,.024,.024),
                      blue,'head',sides=10,rings=6)
        ring=Vector((side*.231,2.103,1.481))
        line('Brass snaffle',[ring+Vector((0,.058*cos(i*TAU/24),.058*sin(i*TAU/24)))
             for i in range(25)],.012,gold,'head')
        rein=line('Soft riding rein',[ring,(side*.318,2.045,1.278),(side*.377,2.02,1.027),
                  (side*.414,2.076,.785),(side*.396,2.21,.53),(side*.318,2.389,.374)],
                  .011,leather,'head',32)
        two_joint_weights(rein,'root','head',2,.37,1.06)
    strand('Rein loop',[(-.31,2.392,.379),(-.158,2.316,.273),
           (.11,2.354,.283),(.31,2.392,.379)],.014,leather,'root',taper=False)


def horse_hair(unicorn):
    # A soft central ridge follows the nape, under the parting.
    for i in range(4):
        x=(i-1.5)*.052
        strand('Nape',[(x*.36,2.769,.853),(x*.9,2.844,.724),
               (x,2.736,.557),(x+.01,2.554,.396),
               (x-.022,2.378,.288),(x+.006,2.162,.206),
               (x+.026,2.042,.135)],.081,hair[(i+1)%5],'neck',
               segments=19,sides=9,flat=.94)
    # Alternate short, fine crest hairs with long windswept locks, favouring one side.
    for i in range(16):
        t=i/15
        side=-1 if i in (1,4,6,10,13) else 1
        length=(.84+.14*cos(4*i))*(1 if side==1 else .74)*(1-.46*t*t)
        y,z=2.803-.64*t,.815-.50*t
        x=.30+.04*cos(8*t)
        points=[(0,y-.066,z+.04),(side*.095,y+.073,z-.011),
                (side*(x-.073),y+.018,z-.07),
                (side*x,y-.154*length,z-.149),
                (side*(x+.015),y-.351*length,z-.204),
                (side*(x+.074),y-.545*length,z-.302),
                (side*(x+.085+.038*sin(i)),y-.579*length,z-.39-.055*sin(i)+.132*t),
                (side*(x+.05),y-.54*length+.064*cos(i),z-.49+.179*t)]
        lock=strand('Crest lock',points,.086+(i%3)*.006,hair[(i*3)%5],'mane',
                    flat=.83,grooves=.015,segments=28,sides=12)
        two_joint_weights(lock,'neck','mane',0,.062,.281)
    for i in range(8):
        t=i/7
        x=t*.29-.145
        side=1 if i>1 else -1
        strand('Feathered forelock',[(x*.46,2.798,.854),(x-.046,2.864+.04*t,1.04),
               (x*.85-.056,2.822+.022*t,1.181),(.033*side+x,2.734+.069*t,1.247-.031*t),
               (side*(.129+.108*t),2.652+.057*t,1.289-.078*t),
               (side*(.18+.091*t),2.63+.091*t,1.256-.114*t),
               (side*(.199+.059*t),2.652+.139*t,1.219-.113*t)],
               .057+.02*t,hair[(i*3)%5],'head',flat=.82,grooves=.014,sides=12)
    # The dock stays close to the croup. Weighting down the length lets the
    # brush trail the dock on turns and carry through after a change of pace.
    for i in range(17):
        a=2.4*i
        r=math.sqrt((i+1)/17)
        x,z=r*cos(a),r*sin(a)
        y=.342+.207*r+.108*sin(i*5)
        points=[(.061*x,1.737,-1.129),(.112*x,1.853+.075*z,-1.369),
                (.135*x,1.786+.085*z,-1.56),(.176*x+.041,1.477,-1.718+.133*z),
                (.22*x+.084,1.093+.053*x,-1.759+.174*z),
                (.242*x+.038*cos(i*2)+.01,.813+.087*z,-1.824+.198*z),
                (.251*x-.117+.036*cos(i),y+.094,-1.97+.216*z),
                (.246*x-.195+.059*cos(i),y+.018+.043*x,-2.142+.204*z),
                (.228*x-.206+.107*cos(i),y+.153+.091*cos(i),-2.218+.231*z)]
        lock=strand('Combed tail',points,.094+r*.022,hair[(2*i)%5],'tail',flat=.96,
                    grooves=.014,segments=32,sides=12)
        two_joint_weights(lock,'tail','tail_tip',1,1.595,-.854)
    bow('Tail', (0,1.864,-1.674), .86, hair[1] if unicorn else blue, 'tail')


def pony(unicorn):
    start = len(parts)
    label = 'Unicorn' if unicorn else 'Glender'
    bones = [('root',(0,0,0),None),('neck',(0,1.67,.42),'root'),('head',(0,2.365,.91),'neck'),
             ('mane',(0,2.53,.62),'neck'),('tail',(0,1.716,-1.125),'root'),
             ('tail_tip',(0,1.135,-1.79),'tail')]
    legs = []
    for side in [-1,1]:
        for front in [False,True]:
            name = ('front' if front else 'back')+('_L' if side<0 else '_R')
            z = .678 if front else -.887
            knee_z = z+.044 if front else z-.126
            bones.extend([(name,(side*.303,1.396,z),'root'),
                          (name+'_shin',(side*.308,.726,knee_z),name),
                          (name+'_hoof',(side*.312,.306,z-.014),name+'_shin')])
            legs.append((name,side,z,knee_z))
    volumes=[]
    def volume(pos,scale,rot=(0,0,0)):
        volumes.append(ellipsoid('Anatomy volume',pos,scale,coat,rotation=rot))
    # A rounded croup, back sloping into the saddle, arched ribs and withers.
    barrel=[(-1.315,1.56,.066,.108),(-1.26,1.538,.273,.278),
            (-1.09,1.534,.448,.427),(-.885,1.53,.507,.502),
            (-.676,1.49,.501,.501),(-.468,1.438,.47,.456),
            (-.21,1.412,.49,.493),(.058,1.421,.501,.535),
            (.326,1.47,.466,.556),(.552,1.506,.431,.559),
            (.767,1.453,.384,.425),(.909,1.418,.281,.309),(.972,1.42,.13,.165)]
    volumes.append(section_solid('Barrel',[(0,y,z,w,d) for z,y,w,d in barrel],coat,sides=32))
    neck=[(1.446,.602,.359,.292),(1.68,.557,.377,.447),
          (1.925,.571,.313,.457),(2.114,.607,.261,.404),
          (2.361,.673,.219,.325),(2.547,.714,.225,.278),
          (2.709,.818,.222,.257),(2.779,.887,.147,.14)]
    volumes.append(section_solid('Crest and throat',[(0,y,z,w,d) for y,z,w,d in neck],coat,True))
    # Long, tapering nasal bridge with a slight dish and a softer lower lip.
    head=[(.717,2.464,.17,.167),(.809,2.48,.249,.289),(.968,2.47,.319,.373),
          (1.095,2.454,.325,.359),(1.22,2.406,.286,.308),(1.337,2.318,.235,.247),
          (1.472,2.204,.195,.209),(1.58,2.098,.202,.211),(1.7,2.052,.237,.201),
          (1.784,2.044,.204,.155),(1.845,2.06,.12,.089)]
    volumes.append(section_solid('Face',[(0,y,z,w,d) for z,y,w,d in head],coat,sides=28))
    volume((0,1.932,1.625),(.197,.12,.196),(.09,0,0))
    for side in [-1,1]:
        volume((side*.173,2.318,1.026),(.153,.199,.212),(.28,0,0))
        volume((side*.203,2.533,1.174),(.133,.106,.155),(.46,0,0))
        volume((side*.203,1.773,.601),(.224,.376,.221),(-.43,0,0))
    for name,side,z,knee_z in legs:
        if name.startswith('front'):
            profile=[(1.6,.589,.279,.164,.218),(1.364,.631,.289,.171,.215),
                     (1.147,.579,.297,.144,.159),(.948,.633,.301,.122,.143),
                     (.797,.693,.306,.095,.103),(.708,.712,.306,.108,.122),
                     (.626,.688,.308,.081,.085),(.418,.662,.312,.071,.084)]
        else:
            # The stifle points forward and the hock folds back. The rear
            # cannon slopes toward the fetlock, unlike the upright foreleg.
            profile=[(1.777,-.929,.286,.177,.276),(1.505,-.957,.32,.206,.322),
                     (1.319,-.864,.32,.207,.33),(1.133,-.743,.313,.185,.265),
                     (1.023,-.77,.304,.141,.185),(.868,-.915,.307,.111,.147),
                     (.748,-.995,.306,.113,.13),(.679,-.99,.305,.099,.106),
                     (.591,-.951,.307,.076,.093),(.421,-.918,.312,.069,.084)]
        profile += [(.334,z-.028,.312,.091,.107),(.289,z-.012,.312,.103,.108),
                    (.222,z+.018,.312,.087,.097),(.146,z+.061,.312,.104,.109)]
        volumes.append(section_solid('Limb',[(x*side,y,lz,w,d) for y,lz,x,w,d in profile],coat,True))
    body = sculpt(volumes,label+' continuous anatomy',.029)
    body.data.materials.clear()
    body.data.materials.append(coat)
    base = rgb('#e6dfe6' if unicorn else '#a64a29')
    light = rgb('#fffef9' if unicorn else '#e9a661')
    muzzle = rgb('#dcaeb6' if unicorn else '#66505a')
    def color(p):
        x,y,z=p
        d=abs(x)
        c=blend(base,light,min(1,max(.05,(y-.5)/1.8+.13*cos(4*z))))
        flank=math.exp(-((z+.63)**2/.41+(y-1.52)**2/.142))
        dapple=max(0,cos(z*35+y*12)*sin(y*34)+.22)**2
        c=blend(c,light,flank*dapple*.19)
        c=blend(c,muzzle,max(0,min(1,(z-1.449)/.245))*.80)
        orbit=math.exp(-((y-2.513)**2/.009+(z-1.2)**2/.018))
        c=blend(c,rgb('#8d645a' if unicorn else '#602f25'),orbit*.72)
        cheek=math.exp(-((y-2.34)**2/.008+(z-1.107)**2/.016))
        c=blend(c,rgb('#fdab9d'),cheek*(.31 if unicorn else .155))
        # Vary the white markings on each leg.
        sock=.52+.098*sin(z*3+x*4)+.046*cos(23*x+16*z)
        c=blend(c,rgb('#fff6e6'),min(1,max(0,(sock-y)*17))*.96)
        if not unicorn:
            w=.039+.018*math.cos(12*y)+.062*math.exp(-((y-2.627)/.077)**2)
            stripe=max(0,min(1,(w-abs(x-.009*sin(y*23)))*39))
            c=blend(c,rgb('#fff5d7'),stripe*max(0,min(1,(z-1.105)/.11))*max(0,min(1,(y-2.07)/.14)))
        return c
    paint(body,[color(game(v.co)) for v in body.data.vertices])
    def ease(value):
        t=max(0,min(1,value))
        return t*t*(3-2*t)
    groups={name:body.vertex_groups.new(name=name) for name,_,_ in bones}
    for v in body.data.vertices:
        x,y,z=game(v.co)
        weights={'root':1}
        if y>1.632 and z>.11:
            head=min(1,max(0,(y-1.94)/.29),max(0,(z-.658)/.275))
            head=max(head,min(1,max(0,(z-.985)/.3)))
            neck=max(head,min(1,(y-1.632)/.5)*min(1,(z-.11)/.43))
            weights={'root':1-neck,'neck':neck-head,'head':head}
        if y<1.51 and abs(x)>.078:
            # The lowest ribs are below the top of each leg. Height alone
            # would pull a strip of the belly along with the extending knee.
            leg=legs[(2 if x>0 else 0)+(1 if z>0 else 0)]
            name,side,lz,kz=leg
            blend_in=ease((1.10-y)/.215)
            outer=ease((abs(x)-.078)/.175)
            along=ease((abs(z)-(.31 if z>0 else .395))/.304)
            inner=ease((abs(z)-.342)/.149)
            flex=ease((1.51-y)/.551)*((1-blend_in)*outer*along+blend_in*inner)
            knee=min(1,max(0,(.844-y)/.247))
            ankle=min(1,max(0,(.386-y)/.16))
            weights={'root':1-flex,name:flex*(1-knee),name+'_shin':flex*(knee-ankle),name+'_hoof':flex*ankle}
        for name,w in weights.items():
            if w>.00001: groups[name].add([v.index],w,'REPLACE')
    for side in [-1,1]:
        listening_ear(side,light,base)
        eye(body,(side*.288,2.513,1.207),(side*.807,.058,.589),.103,False,unicorn)
        muzzle_detail(body,side,light,base)
    horse_hair(unicorn)
    for name,side,z,knee_z in legs:
        make_hoof(name,side,z,unicorn)
    if unicorn:
        finery()
        horn_points=[(0,2.78,1.04),(0,3.05,1.11),(0,3.31,1.18),(0,3.52,1.23)]
        horn=strand('Ivory spiral horn',horn_points,.093,cream,'head',flat=1,segments=32,sides=16)
        for v in horn.data.vertices:
            t=(v.index//17)/32
            center=sample(horn_points,t)
            factor=max(.012,(1-t)**.8)/max(.025,math.sin(math.pi*(.1+.9*t))**.5)
            v.co=xyz(center+(game(v.co)-center)*factor)
        points=[]
        for i in range(121):
            t=i/120; a=t*TAU*5; r=.095*(1-t)**.8
            points.append((math.cos(a)*r,2.80+t*.69,1.045+t*.18+math.sin(a)*r))
        strand('Golden horn helix',points,.011,gold,'head',segments=120,sides=6)
        for side in [-1,1]:
            for j in range(3):
                flank_star(body,side,1.59-j*.095,-.68+j*.18,.115-j*.022,gold,.015)
    else:
        for side in [-1,1]:
            for z,y,r in [(-.62,1.63,.16),(-.31,1.40,.11),(-.75,1.27,.075)]:
                flank_star(body,side,y,z,r,gold,.021)
                flank_star(body,side,y,z,r*.76,cream,.025)
        saddlery(body)
    return finish(label,bones,start,'unicorn.glb' if unicorn else 'glender.glb')


def mia():
    start=len(parts)
    bones=[('root',(0,0,0),None),('spine',(0,2.12,-.12),'root'),('head',(0,3.009,-.06),'spine'),('hair',(0,3.294,-.19),'head'),('arm_L',(-.265,2.69,.015),'spine'),('arm_R',(.265,2.69,.015),'spine'),('wing_L',(-.15,2.72,-.27),'spine'),('wing_R',(.15,2.72,-.27),'spine')]
    fairy_face()
    ellipsoid('Neck',(0,2.94,-.04),(.092,.16,.10),skin,'spine')
    # Fitted bodice with a waist, shoulder shaping, and a physically folded skirt.
    ellipsoid('Silk bodice',(0,2.58,-.06),(.256,.32,.185),blue,'spine')
    ellipsoid('Waist sash',(0,2.405,-.047),(.268,.044,.196),blue_dark,'spine')
    for layer in [0,1]:
        verts,uv=[],[]; sides=96; rings=14
        for j in range(rings+1):
            t=j/rings
            for i in range(sides+1):
                a=TAU*i/sides
                fold=math.cos(a*10)*.025*t*t
                r=.235+t**.75*(.36-layer*.024)+fold
                y=2.41-t*(.46+layer*.025)+math.cos(a*5)*.038*t**4-abs(math.sin(a))*.06*t
                verts.append((math.sin(a)*r,y,-.08+math.cos(a)*r*.80))
                uv.append((i/sides,t))
        faces=[]
        for j in range(rings):
            for i in range(sides):
                a=j*(sides+1)+i
                faces.append((a,a+sides+1,a+sides+2,a+1))
        skirt=mesh('Scalloped silk overskirt' if layer==0 else 'Pale underskirt',verts,faces,blue if layer==0 else blue_light,'spine',uv)
        # Both sides are visible when Glender jumps.
        skirt.data.materials[0].use_backface_culling=False
        hem=[verts[rings*(sides+1)+i] for i in range(sides+1)]
        line('Embroidered scalloped hem',hem,.010,cream,'spine',96)
    for i in range(10):
        a=TAU*(i+.5)/10
        points=[]
        for j in range(12):
            t=.2+j/11*.72; r=.235+t**.75*.36+math.cos(a*10)*.025*t*t
            points.append((math.sin(a)*r,2.41-t*.46,-.08+math.cos(a)*r*.80))
        line('Dress tailored seam',points,.0045,blue_light,'spine',16)
        star('Hem embroidered star',(math.sin(a)*.536,2.04-abs(math.sin(a))*.04,-.08+math.cos(a)*.43),.026,cream,'spine',(math.sin(a),.3,math.cos(a)))
    line('Sweetheart neckline',[(-.21,2.78,.036),(-.12,2.77,.105),(0,2.71,.137),(.12,2.77,.105),(.21,2.78,.036)],.010,cream,'spine')
    star('Mia star brooch',(0,2.64,.136),.061,gold,'spine')
    ellipsoid('Brooch sapphire',(0,2.64,.15),(.021,.025,.015),blue_light,'spine',sides=12,rings=10)
    for side in [-1,1]:
        arm='arm_L' if side<0 else 'arm_R'
        ellipsoid('Puffed silk sleeve',(side*.28,2.682,.012),(.137,.154,.139),blue,arm,(0,0,side*.25))
        line('Sleeve cuff',[(side*(.28+math.cos(a)*.087),2.565,.045+math.sin(a)*.09) for a in [TAU*i/24 for i in range(25)]],.009,cream,arm)
        fore='forearm_L' if side<0 else 'forearm_R'
        palm='palm_L' if side<0 else 'palm_R'
        bones.extend([(fore,(side*.351,2.383,.115),arm),
                      (palm,(side*.313,2.394,.377),fore)])
        arm_mesh=sculpt([
            ellipsoid('Upper arm',(side*.325,2.506,.073),(.064,.173,.073),skin,rotation=(-.32,0,side*.18)),
            ellipsoid('Elbow',(side*.35,2.379,.126),(.060,.065,.072),skin),
            ellipsoid('Forearm',(side*.338,2.38,.211),(.055,.053,.132),skin,rotation=(0,-side*.122,0)),
            ellipsoid('Palm',(side*.316,2.391,.342),(.060,.049,.079),skin),
        ],'Mia gently bent arm',.014)
        two_joint_weights(arm_mesh,arm,fore,2,.063,.103)
        ellipsoid('Thumb',(side*.261,2.401,.367),(.022,.024,.052),skin,palm,
                  rotation=(.32,side*.159,0),sides=10,rings=7)
        for j in range(4):
            x=.275+j*.026
            z=.42-.008*(j-1)**2
            strand('Curled finger',[(side*x,2.411,.36),(side*(x+.002),2.405,z-.021),
                   (side*x,2.385,z),(side*x,2.361,z-.005),(side*x,2.349,z-.019)],
                   .016,skin,palm,segments=10,sides=7)
        line('Gold bracelet',[(side*.327+.057*cos(a),2.385+.058*sin(a),.293)
             for a in [TAU*i/24 for i in range(25)]],.011,gold,fore)
        ellipsoid('Aquamarine',(side*.377,2.41,.291),(.023,.023,.021),blue_light,fore,sides=12,rings=8)
        ellipsoid('Seated knee',(side*.46,1.925,.16),(.094,.114,.116),skin,'spine')
        ellipsoid('Blue riding boot',(side*.475,1.741,.19),(.108,.188,.12),blue_dark,'spine')
        ellipsoid('Pointed fairy boot',(side*.475,1.62,.29),(.111,.086,.20),blue_dark,'spine')
        line('Boot cuff',[(side*.475+math.cos(a)*.109,1.86,.19+math.sin(a)*.12) for a in [TAU*i/24 for i in range(25)]],.012,gold,'spine')
        star('Boot star',(side*.475,1.65,.475),.035,gold,'spine')
    # Hair cap follows the skull; a variable hairline leaves the face open.
    verts,faces,uv=[],[],[]
    for j in range(17):
        for i in range(49):
            a=TAU*i/48; back=(1-math.cos(a))*.5
            polar=(1.05+back*1.38)*j/16
            verts.append((math.sin(a)*math.sin(polar)*.409,3.275+math.cos(polar)*.455,-.035+math.cos(a)*math.sin(polar)*.366))
            uv.append((i/48,j/16))
    for j in range(16):
        for i in range(48):
            a=j*49+i;faces.append((a,a+49,a+50,a+1))
    mesh('Tailored blonde hair cap',verts,faces,hair[1],'head',uv)
    # A full underlayer closes the silhouette below the crown. Part the outer
    # layer asymmetrically, then let the ends fan and wind around the ribbon.
    for side in (-1,1):
        for i in range(5):
            a=.20+i*.301
            x=side*.328*cos(a)
            z=-.048-.308*sin(a)
            points=[(x*.4,3.64,-.09),(x*.9,3.50,z*.83),(x,3.26,z),
                    (x*1.036,3.04,z-.039),(x*1.04,2.85,z-.115),
                    (x*.966,2.704+cos(a)*.15,z-.182)]
            strand('Silken underlayer',points,.123,hair[1], 'head',flat=.86,sides=10,segments=16)
    for i in range(13):
        t=(i-6)/6
        x=.346*t
        flip=1 if t<.15 else -1
        curl=.063+.041*sin(i*3)
        end=2.473+.205*t*t+.063*sin(i*8)
        points=[(x*.33-.064,3.69,-.152),(x*.81-.028,3.56,-.32+.091*t*t),
                (x,3.291,-.39+.135*t*t),(x*.96+.014,3.102,-.443+.119*t*t),
                (x*1.12-.035,2.879,-.487+.124*t*t),(x*1.1,2.759+.082*t*t,-.565+.08*t*t),
                (x*1.105+curl*flip,end+.058,-.582+.047*t*t+.042*sin(5*i)),
                (x*1.074+.014*flip,end,-.644+.048*cos(3*i)),
                (x*1.032-.055*flip,end+.098,-.649+.062*sin(i))]
        strand('Honey waves',points,.077+.011*sin(i),hair[(i*3)%5],'hair',flat=.89,grooves=.01,sides=12,segments=29)
    bow('Mia', (0,3.188,-.492), .94, blue, 'hair')
    for side in [-1,1]:
        for i in range(4):
            x=.302+.024*i
            twist=.04*i
            y=2.851+.041*i+.036*side
            points=[(-.09,3.667,-.038),(side*x,3.515,.185-twist),
                    (side*(x+.037),3.258,.114-twist),
                    (side*(x+.026),3.07,.126-twist),
                    (side*(x+.09),y+.058,.066-twist),(side*(x+.087),y,-.016-twist),
                    (side*(x+.024),y+.035,-.083-twist),
                    (side*(x+.015),y+.16,-.104-twist)]
            strand('Loose corkscrew',points,.064,hair[(i+1)%5],'head',flat=.78,grooves=.014,sides=12)
    for i in range(6):
        t=i/5
        strand('Side swept fringe',[(-.22+t*.037,3.589,.093),(-.163+t*.060,3.541+t*.101,.221),
               (-.052+t*.13,3.439+t*.116,.312-t*.033),(.157+t*.106,3.426+t*.043,.287-t*.077),
               (.28+t*.056,3.357+t*.057,.208-t*.085),(.346,3.255+t*.039,.137-t*.054),
               (.361,3.21,.056-t*.082)],.059,hair[(2*i)%5],'head',flat=.78,grooves=.013,sides=12)
    for i in range(3):
        strand('Parted fringe',[(-.136,3.62,.087),(-.204,3.533+.038*i,.245-.042*i),
               (-.273-.022*i,3.389,.229-.054*i),(-.327-.025*i,3.29,.14-.037*i),
               (-.358,3.201,.056)],.063,hair[i],'head',flat=.82,grooves=.014,sides=12,segments=18)
    # Enamel daisies, turquoise leaves and a tiny star between the flowers.
    crown=[]
    for i in range(49):
        a=-1.32+2.64*i/48
        crown.append((math.sin(a)*.398,3.562+math.cos(a)*.035,-.03+math.cos(a)*.365))
    line('Gold circlet',crown,.015,gold,'head',48)
    for i in range(5):
        a=(i-2)*.443
        n=Vector((math.sin(a),.22,math.cos(a)))
        center=Vector((math.sin(a)*.398,3.589+.035*math.cos(a),-.025+math.cos(a)*.365))
        tangent=Vector((math.cos(a),0,-math.sin(a)))
        for j in range(5):
            b=TAU*j/5
            ellipsoid('Daisy petal',center+tangent*(math.cos(b)*.039)+Vector((0,math.sin(b)*.042,0)),
               (.028,.041,.019),cream if i%2==0 else blue_light,'head',(0,a,b-math.pi/2),sides=10,rings=7)
        ellipsoid('Flower heart',center+n*.022,(.026,.027,.023),gold,'head',sides=10,rings=7)
    star('Morning star',(0,3.734,.263),.073,gold,'head')
    # Scalloped swallowtail wings. Paint the membrane from root to rim and
    # follow its camber with the veins so both sides read in flight.
    for side in [-1,1]:
        bone='wing_L' if side<0 else 'wing_R'
        def p(x,y):
            return (side*(.15+x*1.16), 2.72+y*1.09, -.27-.20*x*x-.08*x)
        outlines = [
            [(0,0),(.14,.42),(.39,.76),(.85,1.02),(1.12,1.08),(1.15,.89),
             (1.01,.61),(1.03,.52),(.92,.39),(.77,.32),(.73,.21),(.42,.10),(0,0)],
            [(.03,-.02),(.34,.036),(.76,.0),(.91,-.14),(.87,-.29),(.80,-.36),
             (.77,-.5),(.60,-.56),(.47,-.76),(.405,-.56),(.26,-.44),(.03,-.02)]]
        for lobe,outline in enumerate(outlines):
            boundary=[sample([(x,y,0) for x,y in outline],j/80) for j in range(80)]
            center=sum(boundary,Vector())/len(boundary)
            samples=[center]
            rings=6
            for ring in range(1,rings+1):
                samples.extend(center.lerp(v,ring/rings) for v in boundary)
            verts=[p(v.x,v.y) for v in samples]
            faces=[(0,1+i,1+(i+1)%80) for i in range(80)]
            for ring in range(rings-1):
                inner=1+ring*80;outer=inner+80
                faces.extend((inner+i,outer+i,outer+(i+1)%80,inner+(i+1)%80) for i in range(80))
            wing=mesh('Opal upper wing' if lobe==0 else 'Opal lower wing',verts,faces,wing_mat,bone,[(v.x*.79,.43+v.y*.5) for v in samples])
            colors=[]
            for i,v in enumerate(samples):
                edge=max(0,(math.ceil(i/80)-4)/2)
                pigment=blend(rgb('#4571ce' if lobe else '#3061bf'),rgb('#e990fc' if lobe else '#45f6fd'),min(1,v.length*1.05))
                colors.append(blend(pigment,rgb('#9160d6' if lobe else '#5546be'),edge**2*.94))
            paint(wing,colors)
            edge=[p(v.x,v.y) for v in boundary]
            line('Pearl wing margin',edge+[edge[0]],.012,wing_vein,bone,80)
        branches=[[(.02,.0),(.35,.28),(.72,.68),(1.1,1.055)],[(.2,.16),(.29,.51),(.46,.80)],
                  [(.38,.31),(.67,.30),(.93,.4)],[(.54,.47),(.76,.54),(1.01,.61)],
                  [(.05,-.03),(.29,-.20),(.75,-.47)],[(.30,-.20),(.56,-.20),(.87,-.26)],
                  [(.30,-.20),(.42,-.39),(.47,-.69)]]
        for index,branch in enumerate(branches):
            strand('Feathered vein',[p(x,y) for x,y in branch],.009 if index in (0,4) else .006,
                   wing_vein,bone,segments=20,sides=6)
        for x,y,x1,y1 in [(.276,.473,.155,.432),(.339,.61,.332,.696),(.467,.407,.51,.87),
                          (.585,.506,.714,.954),(.718,.683,.952,.639),(.827,.566,.915,.428),
                          (.674,.30,.744,.273),(.26,-.178,.448,.02),(.439,-.197,.692,-.007),
                          (.504,-.32,.767,-.393),(.427,-.433,.572,-.561),(.34,-.271,.272,-.414)]:
            strand('Lattice',[p(x,y),p(.39*x+.61*x1,.5*(y+y1)),p(x1,y1)],.004,
                   wing_vein,bone,segments=10,sides=4)
        for x,y,r in [(.52,.74,.043),(.645,.82,.032),(.77,.885,.023),(.92,.82,.039),(.96,.51,.023),
                      (.66,.19,.028),(.55,.15,.018),(.79,-.14,.039),(.69,-.1,.027),(.57,-.09,.019),(.55,-.47,.026)]:
            ellipsoid('Pearl inlay',p(x,y),(r,r*1.08,r*.58),cream,bone,sides=8,rings=5)
        for x,y,r in [(.77,.43,.088),(.575,-.315,.073),(.31,.34,.066)]:
            point=Vector(p(x,y))
            normal=Vector((side*(.4*x+.08),0,1)).normalized()
            for face in (-1,1):
                star('Wishing star', point+normal*.008*face,r,cream,bone,normal*face)
    # Keep the crown, curls and individual blink meshes in proportion to the neck.
    pivot=xyz((0,2.92,-.04))
    for obj in scene.objects:
        if obj.type=='MESH' and not obj.get('finished') and any(b in obj.vertex_groups for b in ('head','hair')):
            for v in obj.data.vertices:
                v.co=pivot+.89*(v.co-pivot)
    return finish('Mia',bones,start,'mia.glb')


# Match the runtime vertex tints in Blender as well. Add the preview nodes
# after glTF export, where the vertex colour and base pigment travel separately.
def preview_pigments():
    materials=set()
    for obj in scene.objects:
        if obj.type=='MESH':
            for mat in obj.data.materials:
                materials.add(mat)
    for mat in materials:
        nodes=mat.node_tree.nodes
        links=mat.node_tree.links
        shader=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
        base=shader.inputs['Base Color']
        tint=nodes.new('ShaderNodeVertexColor')
        tint.layer_name='Color'
        tint.location=(-790,205)
        mix=nodes.new('ShaderNodeMixRGB')
        mix.location=(-551,278)
        mix.blend_type='MULTIPLY'
        mix.inputs[0].default_value=1
        mix.inputs[1].default_value=base.default_value
        if mat.name.startswith('Wings | opal'):
            mix.inputs[1].default_value=(1,1,1,1)
            shader.inputs['Alpha'].default_value=.74
        links.new(tint.outputs['Color'],mix.inputs[2])
        links.new(mix.outputs[0],base)

try:
    glender=pony(False)
    unicorn=pony(True)
    rider=mia()
    preview_pigments()
    # The saved master is a turntable-ready lineup, while each GLB is at game origin.
    glender.location.x=rider.location.x=-1.65
    unicorn.location.x=1.67
    glender.rotation_euler.z=rider.rotation_euler.z=.155
    unicorn.rotation_euler.z=-.372
    # Preview Blossom in the master. Copy her tints only after export so
    # the runtime can give every other friend its own palette and haircut.
    pink=['#fc82bb','#dc699c','#ffb1ca','#d45886','#ffbfd2']
    for obj in unicorn.children:
        if obj.type!='MESH' or not obj.data.shape_keys:
            continue
        obj.data.shape_keys.key_blocks['Plume'].value=.32
        for i,mat in enumerate(obj.data.materials):
            if mat.name.startswith('Hair |'):
                tone=pink[int(mat.name.split('strand ')[1][0])]
            elif mat.name.startswith('Eyes | iris'):
                tone='#7854b2'
            elif mat.name.startswith('Hooves |'):
                tone='#ba8eae'
            else:
                continue
            tint=mat.copy()
            tint.name='Blossom | '+mat.name
            pigment=next(n for n in tint.node_tree.nodes if n.type=='MIX_RGB')
            pigment.inputs[1].default_value=(*rgb(tone),1)
            obj.data.materials[i]=tint
    # Show one of the six options in the editable lineup.
    for part in unicorn.children:
        if part.name.startswith('Finery |') and not part.name.endswith('garden'):
            part.hide_set(True)
            part.hide_render=True
    scene.world=bpy.data.worlds.new('Character atelier world')
    scene.world.use_nodes=True
    next(n for n in scene.world.node_tree.nodes if n.type=='BACKGROUND').inputs[0].default_value=(.22,.28,.36,1)
    print('Editable masters are in the isolated character atelier scene.')
finally:
    bpy.context.window.scene=previous_scene
    print('Restored original scene:',previous_scene.name)
