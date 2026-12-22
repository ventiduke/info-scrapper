# Tripo and Mixamo cards

Both sites change their labels often. If the user says something looks different, ask what they see instead of insisting. Checked on 22 December 2026, from their help pages and recent tutorials, not by signing in.

## Tripo: picture to model

> **Your turn: Tripo**
> 1. Open https://studio.tripo3d.ai and choose **3D Workspace**.
> 2. Choose the model type:
>    - Free plan: **HD Model**, version **H2.5** (15 credits). It is the only version the free plan can export.
>    - Paid plan: **Smart Mesh** for a low triangle count. It makes the shape only, so add the texture afterwards.
> 3. Upload `art/reference/[name].png`. With several views, check that each picture is in the slot with the right name. Swapped sides ruin the model.
> 4. Set **Privacy** to Private if the plan allows it.
> 5. Look at the cost shown on the button, then **Generate**.
> 6. Turn it round and look at the back, hands and feet.
> 7. **Export** as **GLB** with textures. **Save it as** `art/tripo/[name].glb`.

- An HD model is far too dense for a game. That is expected, and `prep --triangles` reduces it.
- For Smart Mesh, ask for triangles, at about the budget. The real count is often higher, so run `check`.
- Making a new model costs credits each time. Fix the picture first.
- Studio credits do not cover Tripo's API.
- **Rights:** Tripo's own pages disagree about the free plan, and its price page says the free plan leaves the rights with Tripo. For a game the user will release, advise a paid plan with models set to Private. Record the plan in `ASSETS.md`.

## Mixamo: skeleton and animations

> **Your turn: Mixamo**
> 1. Sign in at https://www.mixamo.com with a free Adobe account.
> 2. **Upload Character** and choose `art/mixamo/[name].fbx`. It will look plain grey. That is right: the colours go back on later.
> 3. Turn it to face you, then **Next**.
> 4. Drag the circles onto the chin, wrists, elbows, knees and groin. Keep **Use Symmetry** on.
> 5. **Skeleton LOD:** Standard Skeleton, or No Fingers for a small or distant character.
> 6. When the preview moves properly, pick a standing idle and choose **Download**: FBX Binary, **With Skin**, 30 frames per second, no keyframe reduction. **Save it as** `art/mixamo/[name]-idle.fbx`.
> 7. For each other animation: tick **In Place** for walks and runs, then download it **Without Skin**, with the same settings. **Save them in** `art/mixamo/clips/` as `walk.fbx`, `run.fbx` and so on.

Download everything in one visit, because Mixamo keeps only the last character uploaded.

| Problem | Try |
|---|---|
| Upload stops or fails | Another browser, no VPN, fewer triangles |
| "Unable to map skeleton" | The file has bones already. Upload the one from `mixamo-out` |
| Fingers stick together | A picture with fingers spread, or No Fingers |
| Arms pull the body with them | The arms were too close to the body. Make the picture again |

Mixamo is free for games, including commercial ones. Do not publish its files on their own. It only handles people-shaped characters. For animals, use Tripo's **Rig**, or animate in Blender.
