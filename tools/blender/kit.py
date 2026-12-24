"""Shared modelling kit for component build scripts (units: mm, Z up).

A component's build.py does:
    import kit
    kit.start()
    ... boxes, cylinders, headers ...
    kit.pin_anchor("J2_13", x, y, z)     # one per pin in component.json
    kit.part_anchor("module", x, y, z)   # one per part in component.json
    kit.export()

Anchor names are the contract with the viewer and the checker:
    P__<pin id>   where the pin's label sits
    C__<part id>  where the part's numbered marker sits
"""
import bpy, sys, math

OUT = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "model.glb"
PITCH = 2.54

_mats = {}


def start():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _mats.clear()


def mat(name, rgb, metal=0.0, rough=0.5, alpha=1.0):
    if name in _mats:
        return _mats[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
    _mats[name] = m
    return m


# One palette for every component, so the whole library looks like one set.
def palette():
    return dict(
        pcb=mat("pcb", (0.012, 0.012, 0.016), 0, .55),
        pcb_blue=mat("pcb_blue", (0.01, 0.06, 0.16), 0, .5),
        pcb_teal=mat("pcb_teal", (0.0, 0.22, 0.26), 0, .5),
        gold=mat("gold", (0.9, 0.68, 0.32), 1, .28),
        tin=mat("tin", (0.8, 0.8, 0.82), 1, .3),
        steel=mat("steel", (0.72, 0.73, 0.75), 1, .38),
        ic=mat("ic", (0.03, 0.03, 0.035), 0, .4),
        plastic=mat("plastic", (0.015, 0.015, 0.015), 0, .6),
        white=mat("white_plastic", (0.86, 0.86, 0.83), 0, .55),
        silk=mat("silk", (0.92, 0.92, 0.9), 0, .7),
        ceramic=mat("ceramic", (0.55, 0.45, 0.32), 0, .6),
        red=mat("led_red", (0.9, 0.08, 0.05), 0, .2),
        green=mat("led_green", (0.1, 0.8, 0.2), 0, .2),
        amber=mat("led_amber", (1.0, 0.55, 0.05), 0, .2),
        mesh=mat("mesh", (0.16, 0.16, 0.17), 0.6, .75),
        crystal=mat("crystal", (0.75, 0.76, 0.78), 1, .25),
    )


def _finish(o, m, bevel=0.0):
    if bevel:
        bv = o.modifiers.new("b", "BEVEL")
        bv.width = bevel
        bv.segments = 3
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.modifier_apply(modifier="b")
    if m is not None:
        o.data.materials.append(m)
    return o


def box(name, w, h, d, x, y, z, m, bevel=0.0):
    """Box of size w x h x d whose bottom face sits at z."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z + d / 2))
    o = bpy.context.object
    o.name = name
    o.scale = (w, h, d)
    bpy.ops.object.transform_apply(scale=True)
    return _finish(o, m, bevel)


def cyl(name, r, d, x, y, z, m, verts=32, axis="Z"):
    """Cylinder of radius r and length d. Along Z its bottom sits at z; along X/Y it is centred."""
    rot = {"Z": (0, 0, 0), "X": (0, math.pi / 2, 0), "Y": (math.pi / 2, 0, 0)}[axis]
    loc = (x, y, z + d / 2) if axis == "Z" else (x, y, z)
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d, vertices=verts, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.data.materials.append(m)
    return o


def torus(name, R, r, x, y, z, m):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, location=(x, y, z))
    o = bpy.context.object
    o.name = name
    o.data.materials.append(m)
    return o


def text(s, size, x, y, z, m, rot=0.0, align="CENTER"):
    bpy.ops.object.text_add(location=(x, y, z))
    o = bpy.context.object
    o.data.body = s
    o.data.size = size
    o.data.align_x = align
    o.data.align_y = "CENTER"
    o.data.extrude = 0.01
    o.rotation_euler[2] = rot
    o.data.materials.append(m)
    bpy.ops.object.convert(target="MESH")
    o.name = "silk"
    return o


def drill(target, r, x, y, depth=20.0):
    """Cut a round hole straight through `target` at (x, y)."""
    h = cyl("drill", r, depth, x, y, -depth / 2, target.data.materials[0], 24)
    bm = target.modifiers.new("h", "BOOLEAN")
    bm.object = h
    bm.operation = "DIFFERENCE"
    bpy.context.view_layer.objects.active = target
    bpy.ops.object.modifier_apply(modifier="h")
    bpy.data.objects.remove(h)


def outline_board(name, pts, thickness, m):
    """A PCB from a closed 2D outline (list of (x, y)), bottom at z=0."""
    mesh = bpy.data.meshes.new(name)
    n = len(pts)
    verts = [(x, y, 0) for x, y in pts] + [(x, y, thickness) for x, y in pts]
    faces = [list(range(n))[::-1], list(range(n, 2 * n))]
    faces += [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    o = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(o)
    o.data.materials.append(m)
    return o


def male_pin(name, x, y, top, m_pin, m_plastic, below=True, length=11.0):
    """A straight header pin with its plastic spacer, under (below=True) or on top of a board."""
    if below:
        box(f"{name}_spacer", 2.5, 2.5, 2.5, x, y, -2.5, m_plastic, 0.15)
        box(f"{name}_pin", 0.64, 0.64, length, x, y, -length + 3.0, m_pin, 0.06)
    else:
        box(f"{name}_spacer", 2.5, 2.5, 2.5, x, y, top, m_plastic, 0.15)
        box(f"{name}_pin", 0.64, 0.64, length, x, y, top - 3.0, m_pin, 0.06)


def female_header(name, xs, y, top, m_plastic, m_pin):
    """A row of female header sockets standing on a board (Arduino style)."""
    x0, x1 = min(xs), max(xs)
    body = box(name, x1 - x0 + 2.54, 2.54, 8.5, (x0 + x1) / 2, y, top, m_plastic, 0.12)
    for x in xs:
        box(f"{name}_mouth", 1.0, 1.0, 0.05, x, y, top + 8.5, m_pin)
    return body


def side_pin(name, x, y, z, m_pin, m_plastic, direction=-1, length=8.0):
    """A pin lying in the board plane and sticking out past an edge (y direction)."""
    box(f"{name}_spacer", 2.5, 2.5, 2.5, x, y + direction * 1.25, z - 1.25, m_plastic, 0.15)
    o = box(f"{name}_pin", 0.64, length, 0.64, x, y + direction * length / 2, z - 0.32, m_pin, 0.06)
    return o


def anchor(name, x, y, z):
    bpy.ops.object.empty_add(type="PLAIN_AXES", location=(x, y, z))
    o = bpy.context.object
    o.name = name
    o.empty_display_size = 0.5
    return o


def pin_anchor(pin_id, x, y, z):
    return anchor(f"P__{pin_id}", x, y, z)


def part_anchor(part_id, x, y, z):
    return anchor(f"C__{part_id}", x, y, z)


def export(path=None):
    path = path or OUT
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", export_apply=True,
                              export_extras=False, use_selection=False)
    print("exported", path)
