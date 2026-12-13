"""Small vertex-painted sets for Fairy Unicorn Chase. Shared by the two art packs.

Artists work in metres, Y up, Z towards the viewer. Each prop is a single
editable mesh. The exported origins sit at ground level (or the moving pivot).
"""
import bpy
import bmesh
import math
from math import sin, cos, tau, pi
from mathutils import Vector, Euler

PROJECT_DIR = '.'
PACK = 'storybook'
scene = bpy.data.scenes.new('Fairy Unicorn Chase | '+PACK)
previous_scene = bpy.context.window.scene
bpy.context.window.scene = scene
palette = bpy.data.materials.new(PACK.title()+' | hand painted')
palette.use_nodes = True
nodes = palette.node_tree.nodes
shader = next(n for n in nodes if n.type == 'BSDF_PRINCIPLED')
shader.inputs['Roughness'].default_value = .78
swatch = nodes.new('ShaderNodeVertexColor')
swatch.layer_name = 'Pigment'
palette.node_tree.links.new(swatch.outputs[0], shader.inputs['Base Color'])
swatch.location = (-460, 300)

verts, faces, colors, models = [], [], [], []
cream, butter, honey, bark, moss = 'fff3c8', 'ffdb5a', 'f29639', '874631', '257d70'


def rgb(code):
    return tuple((int(code[i:i+2], 16)/255)**2.2 for i in (0, 2, 4))


def vertex(pos, color, shade=1):
    x, y, z = pos
    verts.append((x, -z, y))
    colors.append(tuple(min(1, channel * shade) for channel in rgb(color))+(1,))


def finish(name):
    data = bpy.data.meshes.new(name)
    data.from_pydata(verts, [], faces)
    data.update()
    layer = data.color_attributes.new(name='Pigment', type='FLOAT_COLOR', domain='POINT')
    for item, color in zip(layer.data, colors):
        item.color = color
    data.color_attributes.active_color = layer
    bm = bmesh.new()
    bm.from_mesh(data)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(data)
    bm.free()
    data.materials.append(palette)
    for poly in data.polygons:
        poly.use_smooth = True
    obj = bpy.data.objects.new(name, data)
    scene.collection.objects.link(obj)
    models.append(obj)
    verts.clear()
    faces.clear()
    colors.clear()


def rings(start, count, sides):
    for j in range(count-1):
        for i in range(sides):
            a = start + sides*j + i
            b = start + sides*j + (i+1)%sides
            faces.append((a, b, b+sides, a+sides))
    end = start + (count-1)*sides
    faces.append(tuple(reversed(range(start, start+sides))))
    faces.append(tuple(range(end, end+sides)))


def bud(center, scale, color, rot=(0,0,0), sides=8, rows=5, scallop=0):
    start = len(verts)
    x, y, z = scale
    matrix = Euler(rot).to_matrix()
    for j in range(rows):
        t = (j+.15)/(rows-.7)
        h = -cos(pi*t)
        for i in range(sides):
            a = tau*i/sides
            r = sin(pi*t)*(1+scallop*sin(5*a+h*2))
            point = Vector((x*cos(a)*r, y*h, z*sin(a)*r))
            vertex(Vector(center)+matrix@point, color, .83+.27*h)
    rings(start, rows, sides)


def lathe(center, profile, color, sides=16, flute=0):
    start = len(verts)
    for j, row in enumerate(profile):
        height, radius = row[:2]
        for i in range(sides):
            a = tau*i/sides
            r = radius*(1+flute*cos(a*8))
            tone = row[2] if len(row)>2 else color
            vertex(Vector(center)+Vector((r*cos(a),height,r*sin(a))),tone,
                   .78+.26*j/(len(profile)-1))
    rings(start, len(profile), sides)


def sweep(path, radius, color, sides=7):
    start = len(verts)
    points = [Vector(p) for p in path]
    for j, point in enumerate(points):
        tangent = (points[min(j+1,len(points)-1)]-points[max(0,j-1)]).normalized()
        if not j:
            guide = Vector((0,0,1)) if abs(tangent.z)<.88 else Vector((1,0,0))
        axis = tangent.cross(guide).normalized()
        guide = axis.cross(tangent).normalized()
        r = radius[j] if isinstance(radius, list) else radius
        for i in range(sides):
            a = tau*i/sides
            vertex(point+(cos(a)*axis+sin(a)*guide)*r, color, .77+.23*j/(len(path)-1))
    rings(start, len(path), sides)


def jewel(center, radius, color, points=5):
    start = len(verts)
    for z in [-.24,.24]:
        for i in range(points*2):
            a = pi*i/points
            r = radius*(.5 if i%2 else 1)
            vertex(Vector(center)+Vector((sin(a)*r,cos(a)*r,z*radius)),color)
    rings(start, 2, points*2)


def bloom(center, size, color, count=5, lean=-.42):
    matrix = Euler((lean,0,0)).to_matrix()
    for i in range(count):
        a = tau*i/count
        end = Vector(center)+matrix@Vector((-sin(a)*.53*size,cos(a)*.53*size,0))
        bud(end, (.39*size,.57*size,.22*size), color, (0,0,a), 5, 3)
    bud(Vector(center)+matrix@Vector((0,0,.16*size)), (.41*size,.41*size,.29*size), butter, (lean,0,0), 7, 4)


def tuft(x, z, scale, color):
    for j in range(7):
        a = j*2.4
        h = scale*(.77+.27*cos(a*4))
        # A folded pointed leaf with a raised centre vein.
        start = len(verts)
        for dist,y,width in [(0,-.12,0),(.36,.34,.18),(.75,.44,0)]:
            for k in [-1,0,1]:
                w = k*width
                vertex((x+(dist*cos(a)-w*sin(a))*h,(y+(k==0)*.055)*h,
                        z+(dist*sin(a)+w*cos(a))*h),color,.68+dist*.59)
        for k in [0,1,3,4]:
            n = start+k
            faces.append((n,n+1,n+4,n+3))


def arrange_catalog(objects,camera):
    # Keep authored sizes. Space the rows by their actual projected extents,
    # so the trees and castle roofs never obscure the small props behind them.
    models = {o.name:o for o in objects}
    assert set(models) == {name for row in rows for name in row}
    def extent(obj):
        x = [v.co.x for v in obj.data.vertices]
        h = [.6*v.co.y+.8*v.co.z for v in obj.data.vertices]
        return min(x),max(x),min(h),max(h)
    bottom = 0
    for row in rows:
        bounds = [extent(models[name]) for name in row]
        space = (84-sum(x2-x1 for x1,x2,y1,y2 in bounds))/(len(row)-1)
        x = -42
        for name,(x1,x2,y1,y2) in zip(row,bounds):
            models[name].location = (x-x1,(bottom-y1)/.6,0)
            x += x2-x1+space
        bottom += max(y2-y1 for x1,x2,y1,y2 in bounds)+4
    centre = Vector((0,(bottom-4)/1.2,0))
    camera.location=centre+Vector((0,-144,108))
    camera.rotation_euler=(centre-camera.location).to_track_quat('-Z','Y').to_euler()
    camera.data.type='ORTHO'
    camera.data.ortho_scale=max(93,bottom+3)
    camera.data.clip_end=350


def export():
    bpy.ops.object.select_all(action='DESELECT')
    for obj in models:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = models[0]
    bpy.ops.export_scene.gltf(filepath=PROJECT_DIR+'/public/assets/models/scenery/'+PACK+'.glb',
        export_format='GLB', use_selection=True, use_active_scene=True,
        export_vertex_color='ACTIVE', export_animations=False, export_yup=True, export_extras=False)
    # Lay out the editable models only after exporting their local pivots.
    camera = bpy.data.objects.new('Collection camera', bpy.data.cameras.new('Collection camera'))
    scene.collection.objects.link(camera)
    arrange_catalog(models, camera)
    scene.camera=camera
    scene.render.resolution_x=1800
    scene.render.resolution_y=1800
    scene.world=bpy.data.worlds.new('Porcelain')
    scene.world.use_nodes=True
    next(n for n in scene.world.node_tree.nodes if n.type=='BACKGROUND').inputs[0].default_value=(.63,.70,.84,1)
    for x,energy in [(-45,2.1),(48,.7)]:
        data=bpy.data.lights.new('Softbox','SUN')
        data.energy=energy
        light=bpy.data.objects.new('Softbox',data)
        light.location=(x,-60,91)
        light.rotation_euler=(Vector((0,30,0))-light.location).to_track_quat('-Z','Y').to_euler()
        scene.collection.objects.link(light)
    bpy.ops.object.select_all(action='DESELECT')
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            area.spaces.active.shading.color_type='VERTEX'
            area.spaces.active.overlay.show_overlays=False
            area.spaces.active.region_3d.view_perspective='CAMERA'
    print(PACK+' models:', len(models), 'vertices:', sum(len(o.data.vertices) for o in models))
