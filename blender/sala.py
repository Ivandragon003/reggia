"""La sala di REGGIA: architettura con luce cotta (Cycles) per il web.
blender -b -P sala.py -- <risorse> <uscita> <prova|cuoci|sonde>     metri, y = avanti, z = su"""
import bpy, bmesh, math, sys, os, json, time
import numpy as np
from mathutils import Vector, Matrix
RIS, OUT, MODO = sys.argv[sys.argv.index('--') + 1:][:3]; bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; C = S.collection; L, H, Y0, Y1 = 6.5, 7.6, -2., 46.

def mat(n, col=(.5, .5, .5), ro=.5, me=0., img=None, em=None, k=0.):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = ro; b.inputs['Metallic'].default_value = me
    if img: t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{RIS}/{img}'); m.node_tree.links.new(t.outputs[0], b.inputs['Base Color'])
    if em: b.inputs['Emission Color'].default_value = (*em, 1); b.inputs['Emission Strength'].default_value = k
    return m
M = {'marmo': mat('Marmo', ro=.16, img='portoro.png'), 'pavimento': mat('Pavimento', ro=.14, img='portoro.png'), 'damasco': mat('Damasco', ro=.8, img='damasco.png'), 'avorio': mat('Avorio', (.60, .51, .39), .62), 'nero': mat('Nero', (.016, .013, .014), .45), 'oro': mat('Oro', (1., .60, .20), .24, 1.),
     'ledrosso': mat('LedRosso', em=(1, .02, .06), k=9), 'ledoro': mat('LedOro', em=(1, .55, .18), k=9), 'ledviola': mat('LedViola', em=(.45, .06, 1), k=9), 'schermo': mat('Schermo', em=(1, .55, .32), k=2.2)}
pezzi = []
def nuovo(n, bm, m, liscio=False):
    uv = bm.loops.layers.uv.verify() if not n.startswith('Col') else bm.loops.layers.uv.verify()
    if not n.startswith('Col'):
        for f in bm.faces:                                         # UV in metri, secondo la direzione della faccia
            a = max(range(3), key=lambda i: abs(f.normal[i])); p = [i for i in range(3) if i != a]
            for l in f.loops: l[uv].uv = (l.vert.co[p[0]] / 2.5, l.vert.co[p[1]] / 2.5)
    me = bpy.data.meshes.new(n); bm.to_mesh(me); bm.free(); me.materials.append(M[m]); me.polygons.foreach_set('use_smooth', [liscio] * len(me.polygons)); o = bpy.data.objects.new(n, me); C.objects.link(o); pezzi.append((o, m)); return o
def cubo(n, x0, x1, y0, y1, z0, z1, m, sm=0.):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)) @ Matrix.Diagonal((x1 - x0, y1 - y0, z1 - z0, 1)))
    if sm: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=sm, segments=2, affect='EDGES', profile=.7)
    return nuovo(n, bm, m)
def piano(n, v, m, taglia=1):
    bm = bmesh.new(); bm.faces.new([bm.verts.new(q) for q in v]); bm.normal_update()
    return nuovo(n, bm, m)
def tornito(n, prof, x, y, m, seg=40, rip=1.):
    bm = bmesh.new(); uv = bm.loops.layers.uv.verify(); an = [[bm.verts.new((x + r * math.cos(2 * math.pi * i / seg), y + r * math.sin(2 * math.pi * i / seg), z)) for r, z in prof] for i in range(seg)]
    for i in range(seg):
        for k in range(len(prof) - 1):
            j = (i + 1) % seg; f = bm.faces.new((an[i][k], an[j][k], an[j][k + 1], an[i][k + 1]))
            for l, (a, b) in zip(f.loops, ((i, k), (i + 1, k), (i + 1, k + 1), (i, k + 1))): l[uv].uv = (a / seg * rip, prof[b][1] / 2.5)
    bm.normal_update(); return nuovo('Col' + n, bm, m, True)

# ---- guscio
piano('Pav', [(-13, -20, 0), (13, -20, 0), (13, Y0 - .5, 0), (-13, Y0 - .5, 0)], 'pavimento'); piano('Pav', [(-L, Y0 - .5, 0), (L, Y0 - .5, 0), (L, Y1, 0), (-L, Y1, 0)], 'pavimento'); piano('Soff', [(-L, Y1, H), (L, Y1, H), (L, Y0, H), (-L, Y0, H)], 'nero')
def muro(s, a, b, z0, z1): piano('Muro', [(s * L, a, z0), (s * L, b, z0), (s * L, b, z1), (s * L, a, z1)][::-s], 'damasco')
muro(1, Y0, Y1, 0, H); VA, VB, VH = 13.1, 15.9, 3.9; muro(-1, Y0, VA, 0, H); muro(-1, VB, Y1, 0, H); muro(-1, VA, VB, VH, H)
piano('Fondo', [(L, Y1, 0), (-L, Y1, 0), (-L, Y1, H), (L, Y1, H)][::-1], 'marmo')
for x0, x1, z0, z1 in ((-13, -1.75, 0, H), (1.75, 13, 0, H), (-1.75, 1.75, 5.2, H)): cubo('Facciata', x0, x1, Y0 - .5, Y0, z0, z1, 'marmo')
for s in (-1, 1):
    for a, b in ([(Y0, Y1)] if s > 0 else [(Y0, VA), (VB, Y1)]): cubo('Zoccolo', *sorted((s * L, s * (L - .12))), a, b, 0, 1., 'marmo'); cubo('Filo', *sorted((s * L, s * (L - .15))), a, b, 1., 1.06, 'oro'); cubo('Led', *sorted((s * (L - .13), s * (L - .10))), a, b, .02, .06, 'ledrosso')
    cubo('Trave', *sorted((s * 4.55, s * 3.45))[:], Y0, Y1, 6.1, 6.9, 'nero'); cubo('Cornice', *sorted((s * 3.38, s * 3.46)), Y0, Y1, 6.1, 6.22, 'oro'); cubo('Cornice', *sorted((s * 3.38, s * 3.46)), Y0, Y1, 6.78, 6.9, 'oro')
    cubo('Led', *sorted((s * 3.43, s * 3.45)), Y0, Y1, 6.44, 6.50, 'ledoro'); cubo('Led', *sorted((s * 4.6, s * 4.63)), Y0, Y1, 6.86, 6.9, 'ledviola')
CY = [2 + 5 * i for i in range(9)]
for y in CY:
    for s in (-1, 1):
        x = s * 4; cubo('Dado', x - .55, x + .55, y - .55, y + .55, 0, .42, 'marmo', .02)
        tornito('Fusto', [(.40, .66), (.41, 2.2), (.39, 4.2), (.355, 5.5)], x, y, 'marmo', rip=1); tornito('Base', [(.52, .42), (.54, .47), (.52, .53), (.45, .56), (.44, .60), (.48, .63), (.47, .67), (.40, .69)], x, y, 'oro'); tornito('Capitello', [(.36, 5.46), (.40, 5.50), (.36, 5.54), (.37, 5.72), (.46, 5.92), (.56, 6.0), (.56, 6.1)], x, y, 'oro')
    cubo('Travetto', -3.46, 3.46, y - .22, y + .22, 7.05, H, 'nero'); cubo('Bordo', -3.46, 3.46, y - .24, y + .24, 7.02, 7.07, 'oro')
SCH = {'camere': (1, 14.5), 'antipasti': (-1, 19.5), 'carne': (1, 24.5), 'mare': (-1, 24.5)}; NO = {(-1, 14.5)}; NY = [4.5 + 5 * i for i in range(8)]
for y in NY:
    for s in (-1, 1):
        if (s, y) in NO: continue
        x = s * 5.72; cubo('Plinto', x - .36, x + .36, y - .36, y + .36, 0, 1.25, 'marmo', .015); cubo('Orlo', x - .39, x + .39, y - .39, y + .39, 1.25, 1.30, 'oro', .01)
        bm = bmesh.new(); prev = None                                 # arco dorato attorno alla nicchia
        for i in range(29):
            t = math.pi * i / 28; pt = [(s * (L - .02), y + (1.0 + d) * math.cos(t), 3.1 + (1.0 + d) * math.sin(t)) for d in (0, .11)]; q = [bm.verts.new((p[0] - s * e, p[1], p[2])) for p in pt for e in (0, .09)]
            if prev: [bm.faces.new((prev[a], q[a], q[b], prev[b])) for a, b in ((0, 1), (1, 3), (3, 2), (2, 0))]
            prev = q
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); nuovo('Arco', bm, 'oro')
        for e in (-1, 1): cubo('Stipite', *sorted((s * L, s * (L - .11))), y + e * 1.055 - .055, y + e * 1.055 + .055, 1.06, 3.1, 'oro')
for n, (s, y) in SCH.items():
    x = s * 4.; cubo('Sch_' + n, *sorted((x, x - s * .05)), y - 1.92, y + 1.92, 1.25, 3.41, 'schermo')
    for a in ((y - 2.02, y + 2.02, 1.13, 1.25), (y - 2.02, y + 2.02, 3.41, 3.53), (y - 2.02, y - 1.92, 1.13, 3.53), (y + 1.92, y + 2.02, 1.13, 3.53)): cubo('Corn', *sorted((x + s * .06, x - s * .1)), *a, 'oro', .02)
    cubo('Mobile', *sorted((x + s * .3, x - s * .18)), y - 1.95, y + 1.95, 0, 1.13, 'marmo', .01)
# ---- reception: banco di marmo tra due colonne, a destra
cubo('Banco', 3.55, 4.35, 7.75, 11.25, 0, 1.08, 'marmo', .02); cubo('Top', 3.42, 4.45, 7.62, 11.38, 1.08, 1.15, 'oro', .015); cubo('Led', 3.50, 3.53, 7.8, 11.2, .03, .07, 'ledoro')
for y in (8.4, 9.5, 10.6):
    for a in ((y - .46, y + .46, .22, .26), (y - .46, y + .46, .86, .90), (y - .46, y - .42, .22, .90), (y + .42, y + .46, .22, .90)): cubo('Quadro', 3.51, 3.56, *a, 'oro')
# ---- suite: si apre dalla parete sinistra
X0, X1, SY0, SY1, SH = -13.6, -L - .3, 10.9, 18.1, 4.7
piano('Pav', [(X0, SY0, 0), (-L, SY0, 0), (-L, SY1, 0), (X0, SY1, 0)], 'pavimento'); piano('Soff', [(X0, SY1, SH), (X1, SY1, SH), (X1, SY0, SH), (X0, SY0, SH)], 'nero')
piano('Muro', [(X0, SY1, 0), (X0, SY0, 0), (X0, SY0, SH), (X0, SY1, SH)][::-1], 'avorio'); piano('Muro', [(X0, SY0, 0), (X1, SY0, 0), (X1, SY0, SH), (X0, SY0, SH)][::-1], 'avorio'); piano('Muro', [(X0, SY1, 0), (X1, SY1, 0), (X1, SY1, SH), (X0, SY1, SH)], 'avorio')
for a, b, z0, z1 in ((SY0, VA, 0, SH), (VB, SY1, 0, SH), (VA, VB, VH, SH)): piano('Muro', [(X1, a, z0), (X1, b, z0), (X1, b, z1), (X1, a, z1)][::-1], 'avorio')
for a, b in ((VA - .16, VA + .04), (VB - .04, VB + .16)): cubo('Stipite', -L - .36, -L + .1, a, b, 0, VH, 'oro', .015)
cubo('Stipite', -L - .36, -L + .1, VA - .16, VB + .16, VH - .04, VH + .18, 'oro', .015)
for a in ((X0, X0 + .1, SY0, SY1), (X0, X1, SY0, SY0 + .1), (X0, X1, SY1 - .1, SY1)): cubo('Zoccolo', *a, 0, .22, 'marmo'); cubo('Cornice', *a, SH - .16, SH, 'oro')
for a in ((X0 + .5, X0 + .56, SY0 + .5, SY1 - .5), (X1 - .56, X1 - .5, SY0 + .5, SY1 - .5), (X0 + .5, X1 - .5, SY0 + .5, SY0 + .56), (X0 + .5, X1 - .5, SY1 - .56, SY1 - .5)): cubo('Led', *a, SH - .05, SH - .02, 'ledoro')
cubo('Testata', X0, X0 + .06, 12.55, 16.45, .22, 3.7, 'damasco')
def cornice_x(x, a, b, z0, z1, g=.05): [cubo('Pann', *sorted((x, x + d)), *q, 'oro') for d in (.05 if x < -10 else -.05,) for q in ((a, b, z0, z0 + g), (a, b, z1 - g, z1), (a, a + g, z0, z1), (b - g, b, z0, z1))]
def cornice_y(y, a, b, z0, z1, d, g=.05): [cubo('Pann', q[0], q[1], *sorted((y, y + d)), q[2], q[3], 'oro') for q in ((a, b, z0, z0 + g), (a, b, z1 - g, z1), (a, a + g, z0, z1), (b - g, b, z0, z1))]
cornice_x(X0, 12.45, 16.55, .22, 3.8, .12); cornice_x(X0, 11.1, 12.2, .5, 3.8); cornice_x(X0, 16.8, 17.9, .5, 3.8); cornice_y(SY0, -13.2, -11.8, .5, 3.8, .05); cornice_y(SY0, -11.5, -8.9, .5, 3.8, .05); cornice_y(SY0, -8.6, -7.1, .5, 3.8, .05); cornice_x(X1, 11.2, 12.7, .5, 3.8); cornice_x(X1, 16.3, 17.8, .5, 3.8)
cubo('Tappeto', -12.9, -8.6, 12.3, 16.7, 0, .03, 'damasco', .01); cubo('Pedana', -13.55, -10.9, 12.9, 16.1, .0, .12, 'marmo', .02)
FX, FY = -10.2, SY1                                                    # la finestra su Napoli, con le tende
cubo('Sch_napoli', FX - 1.5, FX + 1.5, FY - .06, FY - .03, .75, 3.45, 'schermo')
for a in ((FX - 1.6, FX + 1.6, .63, .75), (FX - 1.6, FX + 1.6, 3.45, 3.57), (FX - 1.6, FX - 1.5, .63, 3.57), (FX + 1.5, FX + 1.6, .63, 3.57), (FX - .03, FX + .03, .75, 3.45)): cubo('Corn', a[0], a[1], FY - .14, FY, a[2], a[3], 'oro', .01)
for c0 in (FX - 2.05, FX + 2.05):
    bm = bmesh.new(); pr = None
    for i in range(61):
        t = i / 60; x = c0 - .5 + t; y = FY - .20 + .055 * math.sin(t * math.pi * 14) + .02 * math.sin(t * 31); q = [bm.verts.new((x, y, z)) for z in (.03, 4.1)]
        if pr: bm.faces.new((pr[0], q[0], q[1], pr[1]))
        pr = q
    bm.normal_update(); nuovo('Tenda', bm, 'damasco', True)
cubo('Bastone', FX - 2.75, FX + 2.75, FY - .24, FY - .19, 4.1, 4.16, 'oro')
tornito('Piede', [(2.15, 0), (2.15, .16), (2.05, .20), (1.62, .22), (1.55, .30), (1.5, .95), (1.62, 1.03), (1.62, 1.10), (0, 1.10)], 0, 29.5, 'marmo', 72, 3); tornito('Anello', [(2.17, .06), (2.19, .08), (2.17, .11)], 0, 29.5, 'ledoro', 72); tornito('Cerchio', [(1.64, 1.04), (1.68, 1.07), (1.64, 1.10)], 0, 29.5, 'oro', 72)
cubo('Pedana', -3.3, 3.3, 35.2, 41.6, 0, .16, 'marmo', .02); cubo('Led', -3.32, 3.32, 35.17, 35.2, .03, .07, 'ledviola')
for i, (w, z) in enumerate(((2.9, 6.1), (2.5, 5.7))):                  # portale di fondo
    for e in (-1, 1): cubo('Portale', *sorted((e * w, e * (w - .22))), Y1 - .25 + i * .06, Y1, 0, z, 'oro', .015)
    cubo('Portale', -w, w, Y1 - .25 + i * .06, Y1, z, z + .22, 'oro', .015)
cubo('Velo', -2.28, 2.28, Y1 - .1, Y1 - .05, 0, 5.7, 'damasco')
def scritta(t, dim, loc, rot, m):
    cu = bpy.data.curves.new('T', 'FONT'); cu.body = t; cu.font = bpy.data.fonts.load(f'{RIS}/cinzel.ttf'); cu.size = dim; cu.extrude = .05; cu.bevel_depth = .012; cu.bevel_resolution = 1; cu.resolution_u = 5; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; o = bpy.data.objects.new('T', cu); C.objects.link(o); o.location = loc; o.rotation_euler = rot; bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); me.transform(o.matrix_world); bpy.data.objects.remove(o); me.materials.clear(); me.materials.append(M[m]); q = bpy.data.objects.new('Scritta', me); C.objects.link(q)
    if not me.uv_layers: me.uv_layers.new(name='UVMap')
    pezzi.append((q, m))
scritta('REGGIA', 1.15, (0, Y0 - .58, 6.35), (math.pi / 2, 0, 0), 'oro'); scritta('REGGIA', 1.0, (0, Y1 - .2, 4.2), (math.pi / 2, 0, 0), 'oro')

# ---- arredi: (modello, x, y, z, giro, scala). Il sito legge lo stesso elenco
A = []
for i, y in enumerate(NY):
    for s in (-1, 1):
        if (s, y) not in NO: A.append(('marble_bust_01' if (i + (s > 0)) % 2 == 0 else 'lion_head', s * 5.72, y, 1.30, -s * math.pi / 2, 2.5 if (i + (s > 0)) % 2 == 0 else 2.7))
A.append(('horse_statue_01', 0, 29.5, 1.10, math.pi * .12, 15.))
for y in (9.5, 19.5, 39.5): A.append(('Chandelier_03', 0, y, 7.45, 0, 2.7))
A += [('sofa_02', -2.15, 38.4, .16, math.pi / 2, 1.18), ('sofa_02', 2.15, 38.4, .16, -math.pi / 2, 1.18), ('sofa_02', 0, 40.7, .16, 0, 1.18), ('coffee_table_round_01', 0, 38.4, .16, 0, 1.05), ('brass_goblets', -.22, 38.15, .675, .4, 1.), ('wine_bottles_01', .02, 38.62, .675, .3, 1.)]
for s in (-1, 1): A.append(('brass_candleholders', s * 2.75, 35.9, .16, 0 if s > 0 else math.pi, 1.7))
A += [('GothicBed_01', -12.2, 14.5, .12, math.pi / 2, 1.42), ('ClassicNightstand_01', -13.1, 12.95, .12, math.pi / 2, 1.05), ('ClassicNightstand_01', -13.1, 16.05, .12, math.pi / 2, 1.05), ('vintage_oil_lamp', -13.1, 12.95, .85, 0, .85), ('vintage_oil_lamp', -13.1, 16.05, .85, .6, .85),
      ('ArmChair_01', -8.3, 16.9, 0, -math.pi * .22, 1.12), ('ArmChair_01', -8.3, 12.1, 0, -math.pi * .78, 1.12), ('ornate_mirror_01', -10.2, SY0 + .05, 2.3, math.pi, 3.2), ('ClassicConsole_01', -10.2, SY0 + .33, 0, math.pi, 1.15), ('brass_vase_03', 3.95, 8.15, 1.15, 0, 2.6), ('brass_vase_03', 3.95, 10.85, 1.15, 1, 2.6)]
json.dump(A, open(OUT + '/arredi.json', 'w')); cache = {}
def metti(n, x, y, z, r, k):
    if n not in cache:
        pr = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{RIS}/m/{n}/{n}.gltf'); ns = [o for o in bpy.data.objects if o not in pr]; bpy.context.view_layer.update(); cache[n] = [(o.data, o.matrix_world.copy()) for o in ns if o.type == 'MESH']
        if n in ('horse_statue_01', 'lion_head'):
            for d, _ in cache[n]: d.materials.clear(); d.materials.append(M['oro'])
        for o in ns: bpy.data.objects.remove(o)
    T = Matrix.Translation((x, y, z)) @ Matrix.Rotation(r, 4, 'Z') @ Matrix.Diagonal((k, k, k, 1))
    for d, w in cache[n]: o = bpy.data.objects.new('Arredo', d); C.objects.link(o); o.matrix_world = T @ w
for q in A: metti(*q)

# ---- luci
def punto(x, y, z, e, c, r=.12): d = bpy.data.lights.new('P', 'POINT'); d.energy = e * 1.7; d.color = c; d.shadow_soft_size = r; o = bpy.data.objects.new('P', d); C.objects.link(o); o.location = (x, y, z)
def faro(p, t, e, c, ang=50, r=.05): d = bpy.data.lights.new('F', 'SPOT'); d.energy = e * 1.7; d.color = c; d.spot_size = math.radians(ang); d.spot_blend = .6; d.shadow_soft_size = r; o = bpy.data.objects.new('F', d); C.objects.link(o); o.location = p; o.rotation_euler = (Vector(t) - Vector(p)).to_track_quat('-Z', 'Y').to_euler()
def area(p, t, e, c, a, b): d = bpy.data.lights.new('A', 'AREA'); d.shape = 'RECTANGLE'; d.size = a; d.size_y = b; d.energy = e; d.color = c; o = bpy.data.objects.new('A', d); C.objects.link(o); o.location = p; o.rotation_euler = (Vector(t) - Vector(p)).to_track_quat('-Z', 'Y').to_euler()
for y in (12.95, 16.05): punto(-12.95, y, 1.72, 34, (1, .62, .30), .07)
faro((-9.2, 14.5, 4.55), (-12.3, 14.5, .7), 260, (1, .80, .58), 62); area((-10.2, 14.5, 4.6), (-10.2, 14.5, 0), 120, (1, .70, .42), 4.5, 4.5); area((FX, FY - .3, 2.1), (FX, 14, 1), 60, (.45, .58, 1), 2.8, 2.5); faro((-10.2, 13.6, 4.5), (-10.2, 10.9, 2.2), 110, (1, .76, .5), 50)
faro((1.6, 9.5, 6.6), (4., 9.5, .9), 330, (1, .80, .56), 40)
for y in (9.5, 19.5, 39.5):
    for i in range(5): a = 2 * math.pi * i / 5; punto(.75 * math.cos(a), y + .75 * math.sin(a), 5.35, 62, (1, .66, .34))
for y in NY:
    for s in (-1, 1): faro((s * 4.75, y, 5.9), (s * 5.85, y, 1.9), 190, (1, .80, .56), 38); faro((s * 5.2, y - .0, .25), (s * 6.5, y, 3.6), 60, (1, .10, .10), 80)
for y in CY:
    for s in (-1, 1): faro((s * 3.25, y, .12), (s * 3.75, y, 5), 75, (1, .62, .28), 42)
for a in range(4): t = a * math.pi / 2 + .6; faro((3. * math.cos(t), 29.5 + 3. * math.sin(t), 6.9), (0, 29.5, 2.6), 420, (1, .84, .60) if a % 2 else (1, .5, .75), 34)
area((0, 43.2, 6.8), (0, 46, 3), 520, (1, .72, .40), 4, .4)
for s in (-1, 1): faro((s * 3.4, 36.6, 6.6), (s * 1.9, 38.6, .5), 330, (1, .74, .48), 52); faro((s * 3.1, -4.6, .1), (s * 3.3, -2.5, 4.5), 330, (1, .66, .34), 60)
faro((0, 36.5, 6.8), (0, 40.6, .6), 330, (1, .72, .46), 46); [faro((s * 6.5, -4.4, .1), (s * 6.8, -2.5, 5), 300, (1, .10, .14), 70) for s in (-1, 1)]; area((0, -4.6, 8.2), (0, -2.5, 5.6), 700, (1, .76, .46), 4, .4)
for n, (s, y) in SCH.items(): area((s * 3.9, y, 2.33), (0, y, 1.6), 110, (1, .56, .34), 3.8, 2.1)
W = bpy.data.worlds.new('W'); S.world = W; W.use_nodes = True; W.node_tree.nodes['Background'].inputs[0].default_value = (.010, .007, .012, 1)
S.render.engine = 'CYCLES'; cy = S.cycles; cy.device = 'CPU'; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .05; cy.max_bounces = 5; cy.diffuse_bounces = 4; cy.sample_clamp_indirect = 4; cy.caustics_reflective = cy.caustics_refractive = False; S.render.threads_mode = 'FIXED'; S.render.threads = 14; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'
cd = bpy.data.cameras.new('C'); cam = bpy.data.objects.new('C', cd); C.objects.link(cam); S.camera = cam

if MODO == 'prova':
    cy.samples = 40; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; S.render.resolution_x, S.render.resolution_y = 800, 450; cd.lens = 20
    for i, (p, t) in list(enumerate((((0, -8, 1.9), (0, 0, 3.2)), ((0, 1.5, 1.8), (0, 20, 2.4)), ((-7.5, 11.7, 2.15), (-12., 15.6, .95)), ((-5.2, 14.2, 1.7), (-12, 14.7, 1.5)))))[int(os.environ.get('DA', 0)):]: cam.location = p; cam.rotation_euler = (Vector(t) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); S.render.filepath = f'{OUT}/prova{i}.png'; t0 = time.time(); bpy.ops.render.render(write_still=True); print('FATTO', i, round(time.time() - t0, 1), flush=True)
elif MODO == 'sonde':
    cy.samples = 90; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; cd.type = 'PANO'; cd.panorama_type = 'EQUIRECTANGULAR'; S.render.resolution_x, S.render.resolution_y = 1024, 512; S.render.image_settings.file_format = 'HDR'; S.view_settings.view_transform = 'Raw'; S.view_settings.look = 'None'
    for n, p in (('sala', (0, 17, 1.9)), ('prive', (0, 36.6, 1.7)), ('suite', (-9.6, 14.5, 1.6))): cam.location = p; cam.rotation_euler = (math.pi / 2, 0, 0); S.render.filepath = f'{OUT}/sonda-{n}.hdr'; t0 = time.time(); bpy.ops.render.render(write_still=True); print('FATTO', n, round(time.time() - t0, 1), flush=True)
else:
    t0 = time.time(); fuori = {}
    for o, m in pezzi: fuori.setdefault('cotto' if m in ('marmo', 'pavimento', 'damasco', 'nero', 'avorio') else 'vivo', []).append((o, m))
    def unisci(l, n):
        for o in S.objects: o.select_set(False)
        for o in l: o.select_set(True)
        for o in l: o.data.uv_layers[0].name = 'UVMap'
        bpy.context.view_layer.objects.active = l[0]; bpy.ops.object.join(); l[0].name = n; return l[0]
    gr = {}
    for o, m in fuori['vivo']:
        gr.setdefault(('Schermo_' + o.name[4:].split('.')[0]) if o.name.startswith('Sch_') else m, []).append(o)
    vivi = [unisci(v, k if k.startswith('Schermo') else 'Vivo_' + k) for k, v in gr.items()]; a = unisci([o for o, _ in fuori['cotto']], 'Cotto')
    lm = a.data.uv_layers.new(name='Luce'); a.data.uv_layers.active = lm; bpy.context.view_layer.objects.active = a
    for o in S.objects: o.select_set(o == a)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=.0016, area_weight=0.); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(margin=.0016, rotate=True); bpy.ops.object.mode_set(mode='OBJECT')
    DIM = 2048; im = bpy.data.images.new('luce', DIM, DIM, float_buffer=True); im.colorspace_settings.name = 'Non-Color'
    for ms in a.data.materials: t = ms.node_tree.nodes.new('ShaderNodeTexImage'); t.image = im; ms.node_tree.nodes.active = t
    cy.samples = 110; S.render.bake.margin = 6; S.render.bake.use_pass_direct = S.render.bake.use_pass_indirect = True; S.render.bake.use_pass_color = False
    bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}); px = np.empty(DIM * DIM * 4, np.float32); im.pixels.foreach_get(px); np.save(OUT + '/luce.npy', px.reshape(DIM, DIM, 4)); print('FATTO cottura', round(time.time() - t0, 1), flush=True)
    a.data.uv_layers.active_index = 0; a.data.uv_layers[0].active_render = True
    for ms in bpy.data.materials:                                    # al sito bastano i nomi: le texture le carica lui
        if ms.use_nodes:
            for nd in [q for q in ms.node_tree.nodes if q.type == 'TEX_IMAGE']: ms.node_tree.nodes.remove(nd)
    for o in S.objects: o.select_set(o == a or o in vivi)
    bpy.ops.export_scene.gltf(filepath=OUT + '/sala.glb', export_format='GLB', use_selection=True, export_apply=True, export_yup=True); print('FATTO glb', flush=True)
