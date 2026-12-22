# Gemini prompts for 3D reference pictures

Fill in every [bracket] before giving one to the user. Advice for the user goes in the card, not in the prompt.

- To fix a picture, stay in the same chat, change one thing, and end with "Change nothing else."
- When attaching pictures, say what each is for: "Use image 1 for the style only."
- Describe colours with hex codes, so later pictures match.

## Character, front

```
A full-body character reference for 3D modelling: [who they are, age, build], wearing [clothes, with materials and hex colours]. Style: [style in a few words].
Pose: standing upright in a wide A-pose. Arms straight and held 40 degrees away from the body, palms facing the thighs, all fingers spread apart. Feet shoulder-width apart, toes forward. Neutral face, mouth closed.
View: exactly from the front at chest height, no perspective distortion, the whole body visible from hair to shoes with space all around.
Background: one flat light grey, no floor, no cast shadow. Soft even lighting with no strong shadows on the body.
Nothing in the hands. No cape, no loose straps, no floating parts. One character only, no text.
Aspect ratio 3:4.
```

Reject it if an arm touches the body, fingers are joined, a foot is cut off, or the pose is turned.

## Character, other views

Send in the same chat, once the front is approved. One view for each message.

```
Show the same character from [exactly behind / the character's own left side, exactly 90 degrees]. Keep the same pose, height, proportions, clothes, colours, lighting and background. Change nothing else.
```

## Prop sheet ("showroom floor")

```
A 3D asset reference sheet: [number, up to 9] separate props for [game or place]: [list them]. Style: [style], palette [hex colours].
Arrange them in a tidy grid on one plain, flat, neutral grey floor, like items in a showroom. Leave a wide empty gap around every prop. Nothing touches, overlaps, leans or stacks.
View: raised three-quarter view, all props fully visible. Soft light from directly above, only faint shadows.
Simple solid shapes, no thin wires, no transparent parts, no text, no labels.
Aspect ratio 4:3.
```

## Single prop

```
A single [prop] for a [style] game, made of [materials, hex colours]. Three-quarter view from slightly above, fully visible and centred. Isolated on a flat light grey background with no cast shadow. Soft even lighting. Solid closed shape, no thin or floating parts, no text. Aspect ratio 1:1.
```

These prompts combine advice from the sources in the project's guide and from Google's own prompting guide. Adjust them to what comes back.
