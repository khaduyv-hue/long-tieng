"""Dựng người 3D trong Blender từ dữ liệu CC0 của MakeHuman (chỉ đọc dữ liệu, không cần add-on)."""
import bpy, gzip, json, os, math
import numpy as np
from mathutils import Vector

DATA = os.environ.get("MH_DATA", "/home/user/makehumancommunity/mpfb2/src/mpfb/data")

def load_obj():
    v, vt, faces, groups, g = [], [], [], {}, None
    for line in open(f"{DATA}/3dobjs/base.obj"):
        p = line.split()
        if not p: continue
        if p[0] == "v": v.append([float(x) for x in p[1:4]])
        elif p[0] == "vt": vt.append([float(x) for x in p[1:3]])
        elif p[0] == "g": g = p[1]
        elif p[0] == "f":
            c = [tuple(int(i) - 1 for i in x.split("/")[:2]) for x in p[1:]]
            groups.setdefault(g, []).append(len(faces)); faces.append(c)
    return np.array(v), np.array(vt), faces, groups

def target(co, name, w):
    if abs(w) < 1e-6: return
    for line in gzip.open(f"{DATA}/targets/{name}.target.gz", "rt"):
        if line.startswith("#"): continue
        p = line.split()
        if len(p) == 4: co[int(p[0])] += w * np.array([float(x) for x in p[1:]])

def vgroups():
    raw = json.load(open(f"{DATA}/mesh_metadata/basemesh_vertex_groups.json"))
    return {k: [i for a, b in r for i in range(a, b + 1)] for k, r in raw.items()}

def morph(co, macro, details):
    for n, w in macro.items(): target(co, "macrodetails/" + n, w)
    for n, w in details.items():
        if n.split("/")[1].startswith("*"):
            d, s = n.split("/*")
            for side in "lr": target(co, f"{d}/{side}{s}", w)
        else: target(co, n, w)
    out = np.empty_like(co)                       # Y-up decimét -> Z-up mét
    out[:, 0], out[:, 1], out[:, 2] = co[:, 0] * .1, -co[:, 2] * .1, co[:, 1] * .1
    return out

def submesh(name, co, vt, faces, idx, weights=None, coll=None):
    """Tạo object từ một phần lưới, giữ UV, trọng số xương và chỉ số đỉnh gốc."""
    used = sorted({c[0] for i in idx for c in faces[i]})
    m = {o: n for n, o in enumerate(used)}
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(co[o]) for o in used], [], [[m[c[0]] for c in faces[i]] for i in idx])
    uv = me.uv_layers.new(name="UVMap")
    uv.data.foreach_set("uv", np.array([vt[c[1]] for i in idx for c in faces[i]]).ravel())
    me.attributes.new("orig", "INT", "POINT").data.foreach_set("value", used)
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    ob = bpy.data.objects.new(name, me); (coll or bpy.context.scene.collection).objects.link(ob)
    if weights:
        for bone, pairs in weights.items():
            pr = [(m[i], w) for i, w in pairs if i in m and w > 0]
            if pr:
                vg = ob.vertex_groups.new(name=bone)
                for i, w in pr: vg.add([i], w, "REPLACE")
    return ob

def armature(co, vg, coll=None):
    bones = json.load(open(f"{DATA}/rigs/standard/rig.default.json"))
    bones = bones.get("bones", bones)
    def pos(s):
        st = s["strategy"]
        if st == "CUBE": return co[vg[s["cube_name"]]].mean(0)
        if st == "VERTEX": return co[s["vertex_index"]]
        if st == "MEAN": return co[s["vertex_indices"]].mean(0)
        raise ValueError(st)
    arm = bpy.data.armatures.new("Xuong"); ob = bpy.data.objects.new("Xuong", arm)
    (coll or bpy.context.scene.collection).objects.link(ob)
    bpy.context.view_layer.objects.active = ob; ob.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    for n, b in bones.items():
        e = arm.edit_bones.new(n); e.head = Vector(pos(b["head"])); e.tail = Vector(pos(b["tail"])); e.roll = b.get("roll", 0)
    for n, b in bones.items():
        if b.get("parent"): arm.edit_bones[n].parent = arm.edit_bones[b["parent"]]
    bpy.ops.object.mode_set(mode="OBJECT"); ob.select_set(False)
    ob.show_in_front = True
    return ob

def weights():
    return json.load(open(f"{DATA}/rigs/standard/weights.default.json"))["weights"]
