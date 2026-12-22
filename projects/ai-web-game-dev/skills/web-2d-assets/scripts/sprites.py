"""Cleans up AI-made sprites. Needs Python 3.10 or newer, with: python -m pip install pillow numpy

  python sprites.py cut SHEET OUT_FOLDER --grid 4x2 [--height 128] [--name walk] [--fps 10]
                    [--tolerance 90] [--trim 1] [--edges-only] [--jumps] [--pixel] [--colours 24]
      Removes the flat background, cuts the sheet into frames, gives every frame the SAME scale,
      lines up the feet, and writes a sheet, its data for Phaser or Three.js, and a preview.
      Several separate pictures work too: give a folder instead of a sheet, without --grid.

  python sprites.py tile IMAGE OUT.png
      Repeats a tile three by three and measures how visible the seams are.
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image


def fail(message):
    raise SystemExit(f"sprites.py: {message}")


def background(rgb):
    """The most common colour along the outside edge."""
    edge = np.concatenate([rgb[0], rgb[-1], rgb[:, 0], rgb[:, -1]])
    return np.median(edge, axis=0)


def reachable(mask):
    """The part of the mask that connects to the outside edge."""
    found = np.zeros_like(mask)
    found[0], found[-1], found[:, 0], found[:, -1] = mask[0], mask[-1], mask[:, 0], mask[:, -1]
    while True:
        before = found.sum()
        for flip in (False, True):  # sweep down and right, then up and left
            f, m = (found[::-1, ::-1], mask[::-1, ::-1]) if flip else (found, mask)
            for y in range(1, len(f)):
                f[y] |= f[y - 1] & m[y]
            for x in range(1, f.shape[1]):
                f[:, x] |= f[:, x - 1] & m[:, x]
        if found.sum() == before:
            return found


def cut_out(image, tolerance, trim, edges_only):
    """Returns the picture with a clear background."""
    pixels = np.asarray(image.convert("RGBA")).astype(np.float32)
    if (pixels[..., 3] < 128).mean() > 0.05:
        solid = pixels[..., 3] >= 128  # it already has a clear background
    else:
        clear = np.linalg.norm(pixels[..., :3] - background(pixels[..., :3]), axis=2) < tolerance
        solid = ~(reachable(clear) if edges_only else clear)
    for _ in range(trim):  # drop the outline where the background colour has mixed in
        inner = solid.copy()
        inner[1:] &= solid[:-1]
        inner[:-1] &= solid[1:]
        inner[:, 1:] &= solid[:, :-1]
        inner[:, :-1] &= solid[:, 1:]
        solid = inner
    pixels[..., 3] = np.where(solid, 255, 0)
    pixels[~solid] = 0
    return pixels.astype(np.uint8)


def box(alpha):
    # Ignore rows and columns with only a speck in them.
    rows, columns = np.nonzero((alpha > 0).sum(1) > 1)[0], np.nonzero((alpha > 0).sum(0) > 1)[0]
    if not len(rows) or not len(columns):
        return None
    return columns[0], rows[0], columns[-1] + 1, rows[-1] + 1


def shrink(pixels, scale, pixel):
    size = [max(1, round(n * scale)) for n in (pixels.shape[1], pixels.shape[0])]
    if pixel:
        return np.asarray(Image.fromarray(pixels).resize(size, Image.NEAREST))
    # Weight colours by opacity, so the cleared background cannot bleed back in.
    part = pixels.astype(np.float32)
    part[..., :3] *= part[..., 3:] / 255
    part = np.stack([np.asarray(Image.fromarray(part[..., c]).resize(size, Image.LANCZOS)) for c in range(4)], axis=2)
    alpha = np.clip(part[..., 3:], 0, 255)
    part[..., :3] = np.where(alpha > 1, part[..., :3] * 255 / np.maximum(alpha, 1), 0)
    part[..., 3:] = alpha
    return np.clip(part, 0, 255).round().astype(np.uint8)


def cmd_cut(args):
    source = Path(args.source)
    notes = []
    if source.is_dir():
        files = sorted(p for p in source.iterdir() if p.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp"))
        if not files:
            fail("there are no pictures in that folder")
        cells = [cut_out(Image.open(p), args.tolerance, args.trim, args.edges_only) for p in files]
        if len({c.shape for c in cells}) > 1:
            notes.append("the pictures have different sizes, so the character may differ in scale")
    else:
        try:
            across, down = (int(n) for n in args.grid.lower().split("x"))
        except (AttributeError, ValueError):
            fail("give the layout of the sheet, for example --grid 4x2 for 4 across and 2 down")
        whole = cut_out(Image.open(source), args.tolerance, args.trim, args.edges_only)
        wide, tall = whole.shape[1] / across, whole.shape[0] / down
        cells = [whole[round(r * tall):round((r + 1) * tall), round(c * wide):round((c + 1) * wide)] for r in range(down) for c in range(across)]

    boxes = [box(c[..., 3]) for c in cells]
    for n, (cell, b) in enumerate(zip(cells, boxes), 1):
        if b is None:
            fail(f"frame {n} is empty; check --grid, or lower --tolerance")
        if b[0] == 0 or b[1] == 0 or b[2] == cell.shape[1] or b[3] == cell.shape[0]:
            notes.append(f"frame {n} touches the edge of its cell, so it may be cut off or overlap the next one")
    heights = [b[3] - b[1] for b in boxes]
    if max(heights) > 1.15 * min(heights) and not args.jumps:
        notes.append(f"the character's height varies from {min(heights)} to {max(heights)} pixels; if the pose does not explain it, the frames do not match")

    # One scale for every frame. Scaling each to fit makes the character pulse.
    scale = args.height / max(heights)
    parts, anchors = [], []
    for cell, b in zip(cells, boxes):
        part = shrink(cell[b[1]:b[3], b[0]:b[2]], scale, args.pixel)
        upper = part[: max(1, len(part) // 2), :, 3] > 127  # legs swing, so line up on the upper body
        spots = np.nonzero(upper)[1]
        parts.append(part)
        anchors.append(int(round(np.median(spots))) if len(spots) else part.shape[1] // 2)
    left = max(anchors)
    right = max(p.shape[1] - a for p, a in zip(parts, anchors))
    half = max(left, right) + 2
    floor = max(b[3] for b in boxes)
    lift = [round((floor - b[3]) * scale) if args.jumps else 0 for b in boxes]
    width, height = half * 2, max(p.shape[0] + l for p, l in zip(parts, lift)) + 4
    frames = []
    for part, anchor, up in zip(parts, anchors, lift):
        frame = np.zeros((height, width, 4), np.uint8)
        top, start = height - 2 - up - part.shape[0], half - anchor
        frame[top:top + part.shape[0], start:start + part.shape[1]] = part
        frames.append(frame)

    if args.pixel or args.colours:  # one palette for all frames, or colours flicker
        strip = np.concatenate(frames, axis=1)
        colours = Image.fromarray(strip[..., :3][strip[..., 3] > 127].reshape(1, -1, 3))
        palette = colours.quantize(args.colours or 24, method=Image.MEDIANCUT)
        for frame in frames:
            frame[..., :3] = np.asarray(Image.fromarray(frame[..., :3]).quantize(palette=palette, dither=Image.NONE).convert("RGB"))
            if args.pixel:
                frame[..., 3] = np.where(frame[..., 3] > 127, 255, 0)
            frame[frame[..., 3] == 0] = 0

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    sheet = out / f"{args.name}.png"
    if sheet.resolve() == source.resolve():
        fail("the output would replace the original; use another folder or --name")
    pictures = [Image.fromarray(f) for f in frames]
    Image.fromarray(np.concatenate(frames, axis=1)).save(sheet)
    data = {"image": sheet.name, "frameWidth": width, "frameHeight": height, "frames": len(frames), "frameRate": args.fps,
            "origin": {"x": 0.5, "y": round((height - 2) / height, 4)}}
    (out / f"{args.name}.json").write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")
    zoom = max(1, round(256 / height))
    preview = []
    for picture in pictures:
        page = Image.new("RGBA", picture.size, (112, 122, 130, 255))
        page.alpha_composite(picture)
        preview.append(page.convert("RGB").resize((width * zoom, height * zoom), Image.NEAREST))
    preview[0].save(out / f"{args.name}-preview.gif", save_all=True, append_images=preview[1:], duration=round(1000 / args.fps), loop=0)
    print(json.dumps({**data, "source_heights": [int(h) for h in heights], "notes": notes}, indent=1))


def cmd_tile(args):
    if Path(args.out).resolve() == Path(args.source).resolve():
        fail("the output must be a new file")
    tile = Image.open(args.source).convert("RGB")
    page = Image.new("RGB", (tile.width * 3, tile.height * 3))
    for x in range(3):
        for y in range(3):
            page.paste(tile, (x * tile.width, y * tile.height))
    page.save(args.out)
    pixels = np.asarray(tile).astype(np.float32)

    def seam(p):  # how big the step across the join is, compared with ordinary steps inside
        return float(np.abs(p[0] - p[-1]).mean() / max(np.abs(np.diff(p, axis=0)).mean(), 0.5))

    result = {"top_to_bottom": round(seam(pixels), 2), "left_to_right": round(seam(pixels.transpose(1, 0, 2)), 2)}
    result["verdict"] = "the seams should not show" if max(result.values()) < 2 else "a seam will show; look at the picture"
    print(json.dumps(result, indent=1))


def main():
    parser = argparse.ArgumentParser(prog="sprites.py")
    commands = parser.add_subparsers(dest="command", required=True)
    cut = commands.add_parser("cut")
    cut.set_defaults(run=cmd_cut)
    cut.add_argument("source")
    cut.add_argument("out")
    cut.add_argument("--grid")
    cut.add_argument("--height", type=int, default=128)
    cut.add_argument("--name", default="sprite")
    cut.add_argument("--fps", type=float, default=10)
    cut.add_argument("--tolerance", type=float, default=90)
    cut.add_argument("--trim", type=int, default=1)
    cut.add_argument("--edges-only", action="store_true", help="keep areas of the background colour inside the character")
    cut.add_argument("--jumps", action="store_true", help="keep how high each frame is off the ground")
    cut.add_argument("--pixel", action="store_true", help="hard pixels and one small palette")
    cut.add_argument("--colours", type=int)
    tile = commands.add_parser("tile")
    tile.set_defaults(run=cmd_tile)
    tile.add_argument("source")
    tile.add_argument("out")
    args = parser.parse_args()
    args.run(args)


if __name__ == "__main__":
    sys.exit(main())
