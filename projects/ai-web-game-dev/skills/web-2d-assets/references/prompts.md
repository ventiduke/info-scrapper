# Gemini prompts for 2D art

Fill in every [bracket] first. Use one chat per character. Change one thing per message, and end with "Change nothing else."

Ask for magenta, not a clear background. Gemini can make clear backgrounds, but a flat colour is easier to check and the script removes it the same way every time. If the character is pink or purple, use bright green `#00FF00`.

## The approved character

```
A 2D game character, side view facing right: [who they are, clothes, hex colours]. Style: [style, for example "clean cartoon with a dark outline" or "16-bit pixel art with large visible pixels"]. Proportions: [for example "three heads tall"].
Neutral standing pose, whole body visible, feet flat on an invisible line, wide empty space all round.
Background: completely flat pure magenta #FF00FF. No floor, no shadow, no gradient, and no magenta anywhere on the character.
One character only, no text, no border. Aspect ratio 1:1.
```

## A key pose

Attach the approved picture to every message.

```
Image 1 is the approved character. Draw exactly the same character: same face, clothes, colours, outline, proportions and size in the picture. Still facing right, not mirrored.
New pose: [for example "walking, contact position: the character's own right leg is forward with the heel touching the ground, their own left leg is behind with the toe on the ground, the left arm swings forward"].
Feet on the same invisible line as in image 1. Same flat magenta #FF00FF background, no shadow. Change nothing except the pose.
```

Walk cycle, in order:
1. Contact: own right leg forward, heel down. Left arm forward.
2. Passing: right leg straight under the body, left knee bent and passing it.
3. Opposite contact: own left leg forward, heel down. Right arm forward.
4. Opposite passing: left leg straight under the body, right knee bent and passing it.

## A tile

```
A seamless repeating ground tile for a [top-down / side-view] game: [material]. Style and palette: [style, hex colours]. The left edge must continue into the right edge, and the top into the bottom. Even detail everywhere, no single feature that stands out, no border, no shadow, flat lighting. Fill the whole picture. Aspect ratio 1:1.
```

For the next tile, attach this one: "Image 1 sets the style, palette and scale. Make a tile of [material] that belongs next to it."

## A background

```
A [far / middle / near] background layer for a side-scrolling game: [place]. Style and palette: [style, hex colours], [paler and less detailed for far layers]. No characters, no text. The left edge must continue into the right edge. Aspect ratio 16:9.
```

These prompts combine advice from the sources in the project's guide and from Google's own prompting guide. Adjust them to what comes back.
