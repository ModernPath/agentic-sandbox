# Blender: model a suitcase and luggage items for the X-ray game, export items.glb.
# Every mesh carries extras m = o (organic) | a (light metal / mixed) | s (steel / heavy metal), d = density factor.
# Every item is an empty with extras kind, label, target. Units are metres (Blender Z up).
import bpy, bmesh, math, sys, os
from mathutils import Vector

out = sys.argv[sys.argv.index('--') + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
C = bpy.context
MATS = {}

def mat(col):
    key = tuple(round(c, 3) for c in col)
    if key in MATS: return MATS[key]
    m = bpy.data.materials.new('c%d' % len(MATS)); m.diffuse_color = (*col, 1)
    m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*col, 1)
    m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.55
    MATS[key] = m; return m

def finish(ob, parent, m, d, col, bevel=0.0, solid=0.0, sub=0):
    C.view_layer.objects.active = ob; ob.select_set(True)
    if solid:
        md = ob.modifiers.new('s', 'SOLIDIFY'); md.thickness = solid; md.offset = -1; md.use_even_offset = True
    if bevel:
        md = ob.modifiers.new('b', 'BEVEL'); md.width = bevel; md.segments = 3; md.limit_method = 'ANGLE'
    if sub:
        md = ob.modifiers.new('u', 'SUBSURF'); md.levels = sub; md.render_levels = sub
    for md in list(ob.modifiers): bpy.ops.object.modifier_apply(modifier=md.name)
    bpy.ops.object.shade_smooth() if (sub or bevel) else None
    ob.select_set(False)
    ob.data.materials.clear(); ob.data.materials.append(mat(col))
    ob['m'] = m; ob['d'] = d; ob.parent = parent
    return ob

def box(parent, size, loc=(0, 0, 0), rot=(0, 0, 0), m='o', d=1.0, col=(.6, .6, .6), bevel=0.0, solid=0.0, sub=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    ob = C.active_object; ob.scale = size; bpy.ops.object.transform_apply(scale=True)
    return finish(ob, parent, m, d, col, bevel, solid, sub)

def cyl(parent, r, h, loc=(0, 0, 0), rot=(0, 0, 0), m='o', d=1.0, col=(.6, .6, .6), v=32, bevel=0.0, solid=0.0):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, vertices=v, location=loc, rotation=rot)
    return finish(C.active_object, parent, m, d, col, bevel, solid)

def torus(parent, R, r, loc=(0, 0, 0), rot=(0, 0, 0), m='o', d=1.0, col=(.6, .6, .6)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, location=loc, rotation=rot, major_segments=40, minor_segments=12)
    return finish(C.active_object, parent, m, d, col)

def sphere(parent, r, loc=(0, 0, 0), scale=(1, 1, 1), m='o', d=1.0, col=(.6, .6, .6)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=24, ring_count=14)
    ob = C.active_object; ob.scale = scale; bpy.ops.object.transform_apply(scale=True)
    return finish(ob, parent, m, d, col)

def item(name, kind, label, target=False):
    e = bpy.data.objects.new(name, None); C.scene.collection.objects.link(e)
    e['kind'] = kind; e['label'] = label; e['target'] = 1 if target else 0
    return e

def blade(parent, pts, thick, z, m='s', d=1.0, col=(.75, .77, .8)):
    me = bpy.data.meshes.new('blade'); bm = bmesh.new()
    vs = [bm.verts.new((x, y, z - thick / 2)) for x, y in pts]
    f = bm.faces.new(vs); bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in bm.verts:
        if v not in vs: v.co.z += thick
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new('blade', me); C.scene.collection.objects.link(ob)
    return finish(ob, parent, m, d, col)

# ---------------- suitcase (shell, handle tubes, wheels) ----------------
S = item('suitcase', 'bag', 'Suitcase')
box(S, (0.70, 0.46, 0.24), (0, 0, 0.12), m='o', d=1.15, col=(.5, .5, .5), bevel=0.03, solid=0.004)
for y in (-0.08, 0.08):  # telescopic handle tubes along one end, inside the shell
    cyl(S, 0.011, 0.62, (0, y, 0.012), (0, math.pi / 2, 0), m='a', d=1.0, col=(.7, .7, .72), v=16, solid=0.0016)
box(S, (0.03, 0.2, 0.025), (0.37, 0, 0.12), m='o', d=1.0, col=(.1, .1, .1), bevel=0.008)  # top carry handle
for x in (-0.31, 0.31):
    for y in (-0.19, 0.19):
        cyl(S, 0.028, 0.025, (x, y, -0.01), (math.pi / 2, 0, 0), m='o', d=1.1, col=(.08, .08, .08), v=24)
        cyl(S, 0.004, 0.04, (x, y, -0.01), (math.pi / 2, 0, 0), m='s', d=1.0, col=(.7, .7, .7), v=12)
box(S, (0.66, 0.008, 0.012), (0, 0.23, 0.12), m='s', d=0.35, col=(.3, .3, .3))  # zipper
box(S, (0.66, 0.008, 0.012), (0, -0.23, 0.12), m='s', d=0.35, col=(.3, .3, .3))

# ---------------- targets ----------------
P = item('powerbank', 'powerbank', 'Power bank', True)
box(P, (0.145, 0.072, 0.024), m='o', d=1.1, col=(.15, .15, .17), bevel=0.006, solid=0.0025)
for i in range(3):
    cyl(P, 0.0092, 0.066, (-0.03 + i * 0.0, (i - 1) * 0.0205, 0), (0, math.pi / 2, 0), m='s', d=1.25, col=(.2, .4, .8), v=24)
box(P, (0.04, 0.05, 0.003), (0.05, 0, 0), m='a', d=1.0, col=(.1, .5, .2))  # charge board
B = item('bottle', 'bottle', 'Water bottle (over 100 ml)', True)
cyl(B, 0.034, 0.2, (0, 0, 0), (0, math.pi / 2, 0), m='o', d=1.0, col=(.4, .7, 1), v=32)            # water
cyl(B, 0.036, 0.215, (0, 0, 0), (0, math.pi / 2, 0), m='o', d=1.35, col=(.7, .85, 1), v=32, solid=0.0008)
cyl(B, 0.016, 0.03, (0.12, 0, 0), (0, math.pi / 2, 0), m='o', d=1.0, col=(.1, .3, .9), v=20)
X = item('scissors', 'scissors', 'Scissors', True)
blade(X, [(0.0, -0.004), (0.13, 0.0), (0.0, 0.012)], 0.0022, 0.0)
blade(X, [(0.0, 0.004), (0.13, 0.0), (0.0, -0.012)], 0.0022, 0.0024)
cyl(X, 0.004, 0.008, (0.0, 0.0, 0.001), m='s', d=1.0, col=(.6, .6, .6), v=12)
torus(X, 0.022, 0.006, (-0.04, 0.03, 0.001), m='o', d=1.1, col=(.9, .2, .3))
torus(X, 0.022, 0.006, (-0.04, -0.03, 0.001), m='o', d=1.1, col=(.9, .2, .3))
blade(X, [(-0.02, 0.012), (0.0, 0.004), (0.0, 0.012), (-0.022, 0.025)], 0.0022, 0.0)
blade(X, [(-0.02, -0.012), (0.0, -0.004), (0.0, -0.012), (-0.022, -0.025)], 0.0022, 0.0024)

# ---------------- allowed items ----------------
L = item('laptop', 'laptop', 'Laptop')
box(L, (0.32, 0.22, 0.018), m='a', d=1.0, col=(.75, .76, .78), bevel=0.004, solid=0.0012)
box(L, (0.26, 0.07, 0.007), (0, -0.065, -0.002), m='a', d=1.4, col=(.3, .3, .3))  # pouch battery
box(L, (0.12, 0.08, 0.002), (0.05, 0.04, 0), m='o', d=1.8, col=(.1, .5, .2))       # board
for i in range(4): box(L, (0.012, 0.012, 0.002), (0.0 + i * 0.022, 0.045, 0.002), m='s', d=1.0, col=(.4, .4, .4))
F = item('phone', 'phone', 'Phone')
box(F, (0.15, 0.072, 0.008), m='a', d=0.9, col=(.1, .1, .12), bevel=0.004)
box(F, (0.08, 0.055, 0.004), (-0.02, 0, 0), m='a', d=1.4, col=(.3, .3, .3))
for i in range(3): cyl(F, 0.006, 0.006, (0.05, -0.018 + i * 0.012, 0.002), m='s', d=0.8, col=(.4, .4, .4), v=16)
K = item('keys', 'keys', 'Keys')
torus(K, 0.016, 0.0018, m='s', d=1.0, col=(.7, .7, .7))
for i, a in enumerate((0.3, -0.4, 1.2)):
    k = blade(K, [(0.0, -0.007), (0.05, -0.005), (0.05, 0.004), (0.035, 0.007), (0.0, 0.007)], 0.002, 0.0)
    k.rotation_euler = (0, 0, a); k.location = (0.016 * math.cos(a), 0.016 * math.sin(a), 0.003 * i)
    cyl(K, 0.012, 0.003, (0.012 * math.cos(a), 0.012 * math.sin(a), 0.003 * i), m='s', d=1.0, col=(.75, .7, .4), v=20)
N = item('coins', 'coins', 'Coins')
for i, (x, y) in enumerate([(0, 0), (0.025, 0.006), (0.008, 0.024), (-0.02, 0.015), (0.03, -0.02)]):
    cyl(N, 0.012 - 0.001 * (i % 2), 0.0022, (x, y, 0.0025 * i), m='s', d=0.9, col=(.8, .7, .35), v=24)
U = item('umbrella', 'umbrella', 'Umbrella')
cyl(U, 0.004, 0.28, (0, 0, 0), (0, math.pi / 2, 0), m='s', d=1.0, col=(.4, .4, .4), v=12)
cyl(U, 0.028, 0.22, (0.01, 0, 0), (0, math.pi / 2, 0), m='o', d=0.35, col=(.1, .1, .3), v=24)
for i in range(6):
    a = i * math.pi / 3
    cyl(U, 0.0015, 0.21, (0.015, 0.016 * math.cos(a), 0.016 * math.sin(a)), (0, math.pi / 2, 0), m='s', d=1.0, col=(.5, .5, .5), v=8)
box(U, (0.06, 0.02, 0.02), (-0.16, 0, 0), m='o', d=1.0, col=(.3, .15, .05), bevel=0.008)
H = item('headphones', 'headphones', 'Headphones')
torus(H, 0.075, 0.009, (0, 0, 0), m='o', d=1.0, col=(.15, .15, .15))
for y in (-0.075, 0.075):
    cyl(H, 0.035, 0.03, (0, y, 0), m='o', d=0.8, col=(.2, .2, .2), v=32)
    cyl(H, 0.016, 0.006, (0, y, 0), m='s', d=1.0, col=(.5, .5, .5), v=24)  # driver magnet
G = item('charger', 'charger', 'Charger and cable')
box(G, (0.06, 0.05, 0.03), m='o', d=1.1, col=(.95, .95, .95), bevel=0.005)
box(G, (0.02, 0.02, 0.015), (0.0, 0, 0), m='s', d=1.0, col=(.5, .3, .1))  # transformer
for i in range(3): torus(G, 0.045 + i * 0.004, 0.0022, (0.09, 0, 0.003 * i), m='a', d=1.0, col=(.95, .95, .95))
O = item('book', 'book', 'Book')
box(O, (0.22, 0.15, 0.03), m='o', d=0.9, col=(.8, .3, .2), bevel=0.002)
T = item('shoe', 'shoe', 'Shoe')
box(T, (0.28, 0.1, 0.025), (0, 0, -0.03), m='o', d=1.0, col=(.9, .9, .9), bevel=0.01)
sphere(T, 0.05, (0.06, 0, 0.0), (1.9, 0.95, 0.7), m='o', d=0.55, col=(.2, .3, .6))
box(T, (0.08, 0.02, 0.003), (-0.04, 0, -0.03), m='s', d=1.0, col=(.4, .4, .4))  # shank
J = item('jeans', 'jeans', 'Folded jeans')
box(J, (0.33, 0.24, 0.05), m='o', d=0.55, col=(.2, .3, .55), bevel=0.015)
box(J, (0.006, 0.07, 0.003), (0.1, 0.03, 0.026), m='s', d=0.8, col=(.7, .6, .3))
for x, y in [(0.12, -0.03), (0.06, 0.1)]: cyl(J, 0.008, 0.003, (x, y, 0.026), m='s', d=0.9, col=(.7, .6, .3), v=16)
W = item('sweater', 'sweater', 'Rolled sweater')
cyl(W, 0.06, 0.3, (0, 0, 0), (0, math.pi / 2, 0), m='o', d=0.25, col=(.7, .2, .3), v=32, bevel=0.02)
Y = item('toiletries', 'toiletries', 'Toiletry bag (small bottles)')
box(Y, (0.2, 0.12, 0.07), m='o', d=0.4, col=(.3, .6, .5), bevel=0.02, solid=0.002)
for i, x in enumerate((-0.06, -0.01, 0.045)):
    cyl(Y, 0.016, 0.07, (x, 0.02 * (i - 1), 0), (math.pi / 2, 0, 0), m='o', d=1.0, col=(.9, .9, .6), v=20)
box(Y, (0.09, 0.025, 0.02), (0.0, -0.035, 0.01), m='a', d=0.5, col=(.8, .8, .8))  # toothpaste tube

bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_extras=True, export_apply=True, export_yup=True)
print('exported', out, os.path.getsize(out))
