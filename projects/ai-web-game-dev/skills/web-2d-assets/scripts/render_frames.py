"""Turns one animated 3D model into matching 2D sprites. Runs inside Blender 5, without its window:

  blender -b --factory-startup --python-exit-code 1 --python render_frames.py -- MODEL.glb OUT_FOLDER
          [--clip walking] [--directions 8] [--frames 8] [--height 128] [--tilt 30] [--fps 10]

Every frame uses the same camera, scale and light, so the character cannot change between frames.
Writes one sheet (a row for each direction, a column for each frame) and its data. The first row
faces the camera; each row after it is turned further to the character's left.
--tilt is how far the camera looks down: 0 for a side view, 30 for a typical raised view.
"""
import argparse
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector


def fail(message):
    raise SystemExit(f"render_frames.py: {message}")


def points(shapes):
    graph = bpy.context.evaluated_depsgraph_get()
    found = []
    for o in shapes:
        shape = o.evaluated_get(graph)
        mesh = shape.to_mesh()
        co = np.empty(len(mesh.vertices) * 3)
        mesh.vertices.foreach_get("co", co)
        matrix = np.array(shape.matrix_world)
        found.append(co.reshape(-1, 3) @ matrix[:3, :3].T + matrix[:3, 3])
        shape.to_mesh_clear()
    return np.concatenate(found)


def main():
    parser = argparse.ArgumentParser(prog="render_frames.py")
    parser.add_argument("model")
    parser.add_argument("out")
    parser.add_argument("--clip")
    parser.add_argument("--directions", type=int, default=8)
    parser.add_argument("--frames", type=int, default=8)
    parser.add_argument("--height", type=int, default=128)
    parser.add_argument("--tilt", type=float, default=30)
    parser.add_argument("--fps", type=float, default=10)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    path = Path(args.model).resolve()
    if path.suffix.lower() != ".glb" or not path.exists():
        fail("give an existing .glb file")

    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(path))
    scene = bpy.context.scene
    rig = next((o for o in scene.objects if o.type == "ARMATURE"), None)
    helpers = {b.custom_shape for b in rig.pose.bones if b.custom_shape} if rig else set()
    shapes = [o for o in scene.objects if o.type == "MESH" and o not in helpers]
    if not shapes:
        fail("there is no visible shape in this file")
    for helper in helpers:
        helper.hide_render = True

    moments, name = [1.0], "still"
    if args.clip:
        action = bpy.data.actions.get(args.clip)
        if not action or not rig:
            fail(f"no clip called {args.clip}; this file has: {', '.join(a.name for a in bpy.data.actions) or 'none'}")
        data = rig.animation_data or rig.animation_data_create()
        for track in data.nla_tracks:
            track.mute = True
        data.action = action
        if action.slots:
            data.action_slot = action.slots[0]
        first, last = action.frame_range
        # The last frame of a loop repeats the first, so it is left out.
        moments, name = [first + (last - first) * i / args.frames for i in range(args.frames)], args.clip

    def at(moment):
        scene.frame_set(int(moment), subframe=moment % 1)

    # The largest reach over the whole clip fixes the scale once.
    reach = top = 0.0
    for moment in moments:
        at(moment)
        p = points(shapes)
        reach = max(reach, float(np.linalg.norm(p[:, :2], axis=1).max()))
        top = max(top, float(p[:, 2].max()))
    tilt = math.radians(args.tilt)
    up = top * math.cos(tilt) + reach * math.sin(tilt)
    down = reach * math.sin(tilt)
    tall, wide = (up + down) * 1.04, reach * 2 * 1.04
    rows_px = args.height
    columns_px = max(1, math.ceil(rows_px * wide / tall))

    pivot = bpy.data.objects.new("pivot", None)
    scene.collection.objects.link(pivot)
    for o in [o for o in scene.objects if o.parent is None and o is not pivot]:
        o.parent = pivot
    camera = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
    scene.collection.objects.link(camera)
    scene.camera = camera
    camera.data.type = "ORTHO"
    camera.data.sensor_fit = "VERTICAL"
    camera.data.ortho_scale = tall
    way = Vector((0, -math.cos(tilt), math.sin(tilt)))
    lift = Vector((0, math.sin(tilt), math.cos(tilt))) * (up - down) / 2
    camera.location = lift + way * (reach + top) * 4
    camera.rotation_euler = (-way).to_track_quat("-Z", "Y").to_euler()
    camera.data.clip_end = (reach + top) * 20
    for turn, power in (((50, 0, 35), 3.0), ((60, 0, -130), 1.2)):
        light = bpy.data.objects.new("light", bpy.data.lights.new("light", "SUN"))
        light.data.energy = power
        light.rotation_euler = [math.radians(a) for a in turn]
        scene.collection.objects.link(light)
    scene.world = bpy.data.worlds.new("studio")
    scene.world.use_nodes = True
    scene.world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.5, 0.5, 0.5, 1)
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.film_transparent = True
    scene.view_settings.view_transform = "Standard"
    scene.render.resolution_x, scene.render.resolution_y = columns_px, rows_px
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"

    out = Path(args.out).resolve()
    (out / "frames").mkdir(parents=True, exist_ok=True)
    sheet = np.zeros((rows_px * args.directions, columns_px * len(moments), 4), np.float32)
    touching = False
    for row in range(args.directions):
        pivot.rotation_euler.z = 2 * math.pi * row / args.directions
        for column, moment in enumerate(moments):
            at(moment)
            file = out / "frames" / f"{name}-{row}-{column:02d}.png"
            scene.render.filepath = str(file)
            bpy.ops.render.render(write_still=True)
            image = bpy.data.images.load(str(file))
            pixels = np.empty(columns_px * rows_px * 4, np.float32)
            image.pixels.foreach_get(pixels)
            bpy.data.images.remove(image)
            pixels = pixels.reshape(rows_px, columns_px, 4)[::-1]
            alpha = pixels[..., 3]
            touching |= bool(max(alpha[0].max(), alpha[-1].max(), alpha[:, 0].max(), alpha[:, -1].max()) > 0.5)
            sheet[row * rows_px:(row + 1) * rows_px, column * columns_px:(column + 1) * columns_px] = pixels

    whole = bpy.data.images.new("sheet", sheet.shape[1], sheet.shape[0], alpha=True)
    whole.pixels.foreach_set(sheet[::-1].ravel())
    whole.filepath_raw = str(out / f"{name}.png")
    whole.file_format = "PNG"
    whole.save()
    data = {"image": f"{name}.png", "frameWidth": columns_px, "frameHeight": rows_px, "frames": len(moments),
            "directions": args.directions, "frameRate": args.fps, "origin": {"x": 0.5, "y": round(up / (up + down), 4)}}
    (out / f"{name}.json").write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")
    print("REPORT " + json.dumps({**data, "cut_off": touching}))


main()
