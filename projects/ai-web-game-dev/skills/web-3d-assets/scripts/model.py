"""Model tools for browser games. Runs inside Blender 5, without its window:

  blender -b --factory-startup --python-exit-code 1 --python model.py -- <command> ...

Commands
  check   MODEL [--max-triangles N]           size, triangles, parts, bones, clips, problems
                                              (with a limit, any problem gives exit code 1)
  views   MODEL OUT_FOLDER [--clip NAME]      pictures from four sides and at an angle. Left and
                                              right are the model's own
  prep    MODEL OUT.glb --height M            scale it, stand it on the floor, centre it
          [--triangles N] [--turn DEGREES] [--texture PIXELS]
  mixamo-out  MODEL OUT.fbx --height M        plain shape for Mixamo's rigger, no materials
  mixamo-in   CHARACTER.fbx OUT.glb           rigged character plus clips in one file
          [--clips FOLDER] [--materials PREPARED.glb]
  split   MODEL OUT_FOLDER [--gap M]          one file per prop, from a sheet of props on a floor

--python-exit-code must come before --python. After it, a crashed script reports success.
Never writes over its input.
"""
import argparse
import json
import math
import re
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

SMALL = 1e-6


def fail(message):
    raise SystemExit(f"model.py: {message}")


# --- reading and writing ---

def load(path):
    """Imports a file and returns the objects it added."""
    path = Path(path).resolve()
    if not path.exists():
        fail(f"no such file: {path}")
    before = set(bpy.data.objects)
    kind = path.suffix.lower()
    if kind in (".glb", ".gltf"):
        bpy.ops.import_scene.gltf(filepath=str(path))
    elif kind == ".fbx":
        bpy.ops.wm.fbx_import(filepath=str(path))
    elif kind == ".obj":
        bpy.ops.wm.obj_import(filepath=str(path))
    else:
        fail(f"cannot read {kind} files; use .glb, .gltf, .fbx or .obj")
    # The glTF importer adds a helper shape for drawing bones. It is not part of the model.
    added = [o for o in bpy.data.objects if o not in before]
    helpers = {b.custom_shape for o in added if o.type == "ARMATURE" for b in o.pose.bones if b.custom_shape}
    for helper in helpers:
        for rig in added:
            if rig.type == "ARMATURE":
                for bone in rig.pose.bones:
                    bone.custom_shape = None
        added = [o for o in added if o != helper]
        bpy.data.objects.remove(helper)
    bpy.context.view_layer.update()
    return added


def select(objects):
    for o in bpy.data.objects:
        o.select_set(False)
    for o in objects:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]


def new_file(path, source):
    path = Path(path).resolve()
    if path == Path(source).resolve():
        fail("the output must be a new file, so the original is kept")
    path.parent.mkdir(parents=True, exist_ok=True)
    return str(path)


def save_glb(path, objects, animations=False):
    select(objects)
    bpy.ops.export_scene.gltf(filepath=str(path), export_format="GLB", use_selection=True, export_yup=True,
                              export_animations=animations, export_animation_mode="ACTIONS")


def meshes(objects):
    found = [o for o in objects if o.type == "MESH" and len(o.data.polygons)]
    if not found:
        fail("there is no visible shape in this file")
    return found


def points(objects):
    """Every vertex in world space, as posed now."""
    for o in objects:
        o.data.update()  # otherwise Blender may answer with the shape from before the last change
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    parts = []
    for o in objects:
        shape = o.evaluated_get(graph)
        mesh = shape.to_mesh()
        co = np.empty(len(mesh.vertices) * 3)
        mesh.vertices.foreach_get("co", co)
        matrix = np.array(shape.matrix_world)
        parts.append(co.reshape(-1, 3) @ matrix[:3, :3].T + matrix[:3, 3])
        shape.to_mesh_clear()
    return np.concatenate(parts)


def triangles(objects):
    return sum(len(p.vertices) - 2 for o in objects for p in o.data.polygons)


def flatten(objects):
    """Drops parents and moves every position, turn and scale into the shape itself."""
    for o in objects:
        world = o.matrix_world.copy()
        o.parent = None
        if o.data.users > 1:
            o.data = o.data.copy()
        o.data.transform(world)
        if world.determinant() < 0:
            o.data.flip_normals()
        o.matrix_world = Matrix.Identity(4)


def apply_all(objects, matrix):
    for o in objects:
        o.data.transform(matrix)


# --- check ---

def cmd_check(args):
    objects = load(args.model)
    shapes = meshes(objects)
    rigs = [o for o in objects if o.type == "ARMATURE"]
    where = points(shapes)
    low, high = where.min(0), where.max(0)
    size = high - low
    count = triangles(shapes)
    images = [i for i in bpy.data.images if i.size[0]]
    problems = []
    if args.max_triangles and count > args.max_triangles:
        problems.append(f"{count} triangles is over the limit of {args.max_triangles}")
    aside = (low + high)[:2] / 2
    if abs(low[2]) > 0.01 * max(size):
        problems.append(f"the lowest point is {low[2]:.3f} m from the floor, not 0")
    if max(abs(aside)) > 0.1 * max(size[:2]):
        problems.append(f"the middle of the model is {max(abs(aside)):.3f} m away from its origin")
    if max(size) > 50 or max(size) < 0.02:
        problems.append(f"it is {max(size):.3f} m across, so the scale is probably wrong")
    if len(shapes) > 20:
        problems.append(f"{len(shapes)} separate parts; each one can cost a draw call")
    for image in images:
        if max(image.size) > 2048:
            problems.append(f"texture {image.name} is {image.size[0]} x {image.size[1]}; 1024 is usually enough")
    for o in shapes:
        if not o.data.uv_layers and any(m and m.node_tree and any(n.type == "TEX_IMAGE" for n in m.node_tree.nodes) for m in o.data.materials):
            problems.append(f"{o.name} has a texture but no UV map")
    if rigs:
        loose = sum(1 for o in shapes for v in o.data.vertices if not any(g.weight > 0 for g in v.groups))
        if loose:
            problems.append(f"{loose} vertices are not attached to any bone")
    print("REPORT " + json.dumps({
        "file": Path(args.model).name, "triangles": count, "parts": len(shapes),
        "size_m": {"width": round(size[0], 3), "depth": round(size[1], 3), "height": round(size[2], 3)},
        "lowest_point_m": round(float(low[2]), 4),
        "middle_from_origin_m": [round(float(n), 4) for n in aside],
        "materials": len({m for o in shapes for m in o.data.materials if m}),
        "textures": [f"{i.name} {i.size[0]}x{i.size[1]}" for i in images],
        "bones": sum(len(r.data.bones) for r in rigs),
        "clips": sorted(a.name for a in bpy.data.actions),
        "problems": problems,
    }, indent=1))
    if args.max_triangles and problems:
        raise SystemExit(1)


# --- views ---

def studio(shapes, pixels):
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = scene.render.resolution_y = pixels
    scene.view_settings.view_transform = "Standard"
    world = bpy.data.worlds.new("studio")
    scene.world = world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.55, 0.57, 0.6, 1)
    for name, turn, power in (("key", (50, 0, 35), 3.0), ("fill", (60, 0, -130), 1.2)):
        light = bpy.data.objects.new(name, bpy.data.lights.new(name, "SUN"))
        light.data.energy = power
        light.rotation_euler = [math.radians(a) for a in turn]
        scene.collection.objects.link(light)
    camera = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
    camera.data.type = "ORTHO"
    scene.collection.objects.link(camera)
    scene.camera = camera
    return scene, camera


def play(objects, name):
    """Puts the named clip on the skeleton and returns its first and last frame."""
    action = bpy.data.actions.get(name)
    rig = next((o for o in objects if o.type == "ARMATURE"), None)
    if not action or not rig:
        fail(f"no clip called {name}; this file has: {', '.join(a.name for a in bpy.data.actions) or 'none'}")
    data = rig.animation_data or rig.animation_data_create()
    for track in data.nla_tracks:
        track.mute = True
    data.action = action
    if action.slots:
        data.action_slot = action.slots[0]
    return action.frame_range


def cmd_views(args):
    objects = load(args.model)
    shapes = meshes(objects)
    scene, camera = studio(shapes, 768)
    if args.clip:
        first, last = play(objects, args.clip)
        scene.frame_set(round(first + (last - first) / 4))  # halfway is often a neutral pose
    where = points(shapes)
    low, high = Vector(where.min(0)), Vector(where.max(0))
    middle, reach = (low + high) / 2, (high - low).length
    camera.data.ortho_scale = reach * 1.05
    camera.data.clip_end = reach * 10
    out = Path(args.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    # Blender's front is -Y, which becomes +Z (towards the player) in the browser.
    for name, way in (("front", (0, -1, 0)), ("left", (1, 0, 0)), ("back", (0, 1, 0)), ("right", (-1, 0, 0)), ("angle", (0.7, -1, 0.6))):
        way = Vector(way).normalized()
        camera.location = middle + way * reach * 3
        camera.rotation_euler = (-way).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = str(out / f"{name}.png")
        bpy.ops.render.render(write_still=True)
        print(f"WROTE {scene.render.filepath}")


# --- prep and mixamo-out ---

def stand(shapes, height, turn):
    flatten(shapes)
    if turn:
        apply_all(shapes, Matrix.Rotation(math.radians(turn), 4, "Z"))
    where = points(shapes)
    low, high = where.min(0), where.max(0)
    if high[2] - low[2] < SMALL:
        fail("the model has no height")
    scale = height / (high[2] - low[2])
    middle = (low + high) / 2
    apply_all(shapes, Matrix.Scale(scale, 4) @ Matrix.Translation((-middle[0], -middle[1], -low[2])))


def weld(o):
    """GLB files store the points along every seam twice. Joining them stops reduction tearing holes."""
    mesh = bmesh.new()
    mesh.from_mesh(o.data)
    bmesh.ops.remove_doubles(mesh, verts=mesh.verts, dist=max(o.dimensions) * 1e-5)
    bmesh.ops.delete(mesh, geom=[v for v in mesh.verts if not v.link_faces], context="VERTS")
    mesh.to_mesh(o.data)
    mesh.free()


def reduce(shapes, target):
    if triangles(shapes) <= target:
        return
    for o in shapes:
        weld(o)
    # Parts that are already simple keep their shape. Only the dense ones pay.
    simple = [o for o in shapes if triangles([o]) <= 200]
    dense = [o for o in shapes if o not in simple]
    budget = target - (triangles(simple) if simple else 0)
    if not dense or budget < 0.02 * triangles(dense):
        fail(f"{target} triangles is too few for this model")
    ratio = min(1, budget / triangles(dense))
    for o in dense:
        modifier = o.modifiers.new("reduce", "DECIMATE")
        modifier.ratio = ratio
        modifier.use_collapse_triangulate = True
        select([o])
        bpy.ops.object.modifier_apply(modifier=modifier.name)
        if o.data.has_custom_normals:  # they describe the old surface
            bpy.ops.mesh.customdata_custom_splitnormals_clear()
        o.data.shade_smooth()
        o.data.set_sharp_from_angle(angle=math.radians(40))
        weld(o)


def static_only(objects):
    if any(o.type == "ARMATURE" for o in objects):
        fail("this model already has a skeleton; prepare it before rigging, not after")
    return meshes(objects)


def cmd_prep(args):
    out = new_file(args.out, args.model)
    shapes = static_only(load(args.model))
    before = triangles(shapes)
    if args.triangles:
        reduce(shapes, args.triangles)
    stand(shapes, args.height, args.turn)
    if args.texture:
        for image in bpy.data.images:
            if max(image.size) > args.texture:
                shrink = args.texture / max(image.size)
                image.scale(round(image.size[0] * shrink), round(image.size[1] * shrink))
    save_glb(out, shapes)
    print(f"WROTE {out}: {before} triangles before, {triangles(shapes)} after")


def cmd_mixamo_out(args):
    out = new_file(args.out, args.model)
    shapes = static_only(load(args.model))
    stand(shapes, args.height, args.turn)
    select(shapes)
    if len(shapes) > 1:
        bpy.ops.object.join()
    body = bpy.context.view_layer.objects.active
    # Material names travel through Mixamo, so mixamo-in can put the real ones back.
    bpy.ops.export_scene.fbx(filepath=out, use_selection=True, object_types={"MESH"}, path_mode="STRIP",
                             apply_scale_options="FBX_SCALE_ALL", bake_anim=False)
    print(f"WROTE {out}: {triangles([body])} triangles, {len(body.data.materials)} materials by name only")


# --- mixamo-in ---

def base_name(name):
    return re.sub(r"\.\d{3}$", "", name)


def cmd_mixamo_in(args):
    out = new_file(args.out, args.model)
    character = load(args.model)
    rig = next((o for o in character if o.type == "ARMATURE"), None)
    if not rig:
        fail("the character has no skeleton; download it from Mixamo with skin")
    body = meshes(character)
    own = list(bpy.data.actions)
    bones = {b.name for b in rig.data.bones}
    clips = []

    def keep(action, name):
        action.name = name
        action.use_fake_user = True
        clips.append(action)

    for action in own:
        if action.frame_range[1] - action.frame_range[0] > 1:
            keep(action, Path(args.model).stem)
        else:
            bpy.data.actions.remove(action)

    for file in sorted(Path(args.clips).resolve().glob("*.fbx")) if args.clips else []:
        if file == Path(args.model).resolve():
            continue
        known = set(bpy.data.actions)
        extra = load(file)
        other = next((o for o in extra if o.type == "ARMATURE"), None)
        found = [a for a in bpy.data.actions if a not in known]
        if not other or not found:
            fail(f"{file.name} has no animation in it")
        missing = {b.name for b in other.data.bones} - bones
        if missing:
            fail(f"{file.name} uses a different skeleton; bones not on the character: {', '.join(sorted(missing)[:5])}")
        ratio = rig.matrix_world.to_scale()[0] / other.matrix_world.to_scale()[0]
        if abs(ratio - 1) > 0.01:
            fail(f"{file.name} was saved at a different scale from the character; download both again with the same settings")
        name = re.sub(r"[^a-z0-9]+", "-", file.stem.lower()).strip("-")
        keep(max(found, key=lambda a: a.frame_range[1] - a.frame_range[0]), name)
        for o in extra:
            bpy.data.objects.remove(o)

    if args.materials:
        source = {base_name(m.name): m for o in meshes(load(args.materials)) for m in o.data.materials if m}
        lost = []
        for o in body:
            for slot in o.material_slots:
                name = base_name(slot.material.name) if slot.material else ""
                if name in source:
                    slot.material = source[name]
                elif len(source) == 1:
                    slot.material = next(iter(source.values()))
                else:
                    lost.append(name or "unnamed")
            if not o.material_slots and len(source) == 1:
                o.data.materials.append(next(iter(source.values())))
        if lost:
            fail(f"no match for these materials: {', '.join(lost)}; the prepared model has: {', '.join(source)}")

    data = rig.animation_data or rig.animation_data_create()
    data.action = None
    # Mixamo files are in centimetres with a hidden 1/100 scale. Left in, anything attached to a
    # hand in the game comes out 100 times too small. Build it into the skeleton and the clips.
    scale = rig.matrix_world.to_scale()[0]
    for clip in clips:
        for layer in clip.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for curve in list(bag.fcurves):
                        if not curve.data_path.startswith("pose.bones"):
                            bag.fcurves.remove(curve)
                        elif curve.data_path.endswith(".location"):
                            for key in curve.keyframe_points:
                                for point in (key.co, key.handle_left, key.handle_right):
                                    point[1] *= scale
    for bone in rig.pose.bones:
        bone.matrix_basis = Matrix.Identity(4)
    select([rig, *body])
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    for clip in clips:  # one muted track per clip makes the exporter write every one of them
        track = data.nla_tracks.new()
        track.name = clip.name
        track.strips.new(clip.name, int(clip.frame_range[0]), clip)
        track.mute = True
    save_glb(out, [rig, *body], animations=True)
    print(f"WROTE {out}: {len(bones)} bones, clips: {', '.join(c.name for c in clips) or 'none'}")


# --- split ---

def cmd_split(args):
    """Groups faces by where they stand on the floor. Generated meshes fall into thousands of
    fragments if they are separated by loose parts instead."""
    shapes = static_only(load(args.model))
    flatten(shapes)
    select(shapes)
    if len(shapes) > 1:
        bpy.ops.object.join()
    body = bpy.context.view_layer.objects.active
    mesh = body.data
    co = np.empty(len(mesh.vertices) * 3)
    mesh.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    low, high = co.min(0), co.max(0)
    span = high - low

    # Leave out the floor itself: flat faces that point up or down at the lowest level.
    count = len(mesh.polygons)
    centre, normal, area = np.empty(count * 3), np.empty(count * 3), np.empty(count)
    mesh.polygons.foreach_get("center", centre)
    mesh.polygons.foreach_get("normal", normal)
    mesh.polygons.foreach_get("area", area)
    centre, normal = centre.reshape(-1, 3), normal.reshape(-1, 3)
    level = (abs(normal[:, 2]) > 0.95) & (centre[:, 2] < low[2] + 0.02 * span[2])
    floor = level if area[level].sum() > 0.5 * span[0] * span[1] else np.zeros(count, bool)

    # Mark which squares of the floor are covered by something, then join squares that touch.
    cell = args.gap / 2
    wide, deep = (np.ceil(span[:2] / cell).astype(int) + 1)
    if wide * deep > 4_000_000:
        fail("--gap is too small for a model this size")
    covered = np.zeros((wide, deep), bool)
    for polygon in mesh.polygons:
        if floor[polygon.index]:
            continue
        spots = (co[list(polygon.vertices), :2] - low[:2]) / cell
        a, b = np.floor(spots.min(0)).astype(int), np.floor(spots.max(0)).astype(int)
        covered[a[0]:b[0] + 1, a[1]:b[1] + 1] = True
    label = np.zeros((wide, deep), int)
    groups = 0
    for start in zip(*np.nonzero(covered)):
        if label[start]:
            continue
        groups += 1
        label[start] = groups
        queue = [start]
        while queue:
            x, y = queue.pop()
            for i in range(max(0, x - 1), min(wide, x + 2)):
                for j in range(max(0, y - 1), min(deep, y + 2)):
                    if covered[i, j] and not label[i, j]:
                        label[i, j] = groups
                        queue.append((i, j))

    square = np.floor((centre[:, :2] - low[:2]) / cell).astype(int)
    owner = label[square[:, 0], square[:, 1]]
    owner[floor] = 0
    sizes = np.bincount(owner, minlength=groups + 1)
    # Scraps are judged by size, not by face count: a plain box has only 12 faces.
    def across(group):
        spots = centre[owner == group]
        return np.linalg.norm(spots.max(0) - spots.min(0)) if len(spots) else 0

    widths = {g: across(g) for g in range(1, groups + 1)}
    wanted = [g for g in widths if widths[g] > 0.05 * max(widths.values())]
    wanted.sort(key=lambda g: (-round(centre[owner == g][:, 1].mean() / max(span[1] / 6, SMALL)), centre[owner == g][:, 0].mean()))
    if not wanted:
        fail("nothing was found standing on the floor")
    out = Path(args.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    for number, group in enumerate(wanted, 1):
        part = bmesh.new()
        part.from_mesh(mesh)
        part.faces.ensure_lookup_table()
        bmesh.ops.delete(part, geom=[f for f in part.faces if owner[f.index] != group], context="FACES")
        data = bpy.data.meshes.new(f"prop-{number:02d}")
        part.to_mesh(data)
        part.free()
        for material in mesh.materials:
            data.materials.append(material)
        prop = bpy.data.objects.new(data.name, data)
        bpy.context.scene.collection.objects.link(prop)
        bpy.context.view_layer.update()
        where = points([prop])
        a, b = where.min(0), where.max(0)
        data.transform(Matrix.Translation((-(a[0] + b[0]) / 2, -(a[1] + b[1]) / 2, -a[2])))
        path = out / f"{data.name}.glb"
        save_glb(path, [prop])
        size = b - a
        print(f"WROTE {path}: {triangles([prop])} triangles, {size[0]:.2f} x {size[1]:.2f} x {size[2]:.2f} m")
    print(f"REPORT {len(wanted)} props, {int(sizes[1:].sum()) - sum(int(sizes[g]) for g in wanted)} faces in scraps left out")


def main():
    parser = argparse.ArgumentParser(prog="model.py")
    commands = parser.add_subparsers(dest="command", required=True)

    def add(name, run, *names):
        command = commands.add_parser(name)
        command.set_defaults(run=run)
        for n in names:
            command.add_argument(n)
        return command

    add("check", cmd_check, "model").add_argument("--max-triangles", type=int)
    add("views", cmd_views, "model", "out").add_argument("--clip")
    prep = add("prep", cmd_prep, "model", "out")
    prep.add_argument("--triangles", type=int)
    prep.add_argument("--texture", type=int)
    for command in (prep, add("mixamo-out", cmd_mixamo_out, "model", "out")):
        command.add_argument("--height", type=float, required=True)
        command.add_argument("--turn", type=float, default=0)
    back = add("mixamo-in", cmd_mixamo_in, "model", "out")
    back.add_argument("--clips")
    back.add_argument("--materials")
    split = add("split", cmd_split, "model", "out")
    split.add_argument("--gap", type=float, default=0.1)

    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    args.run(args)


main()
