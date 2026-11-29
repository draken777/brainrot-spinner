# 3D brainrot models

Original low-poly models, built by script in Blender (no hand modeling, no outside art).

- `kit.py`: shape helpers (spheres, tubes, cones, boxes, rings) and `Kit` (cartoon face, legs).
- `chars_*.py`: one function per brainrot id, grouped by rarity.
- `make_models.py`: builds characters, cuts tinted parts into 7 rainbow stripes, exports FBX.
- `gen_import.py`: writes `import_<batch>.luau`, the Studio script that sets up an imported batch.
- `gen_gallery.py` + `gallery_template.html`: the preview page (`gallery.html`).

```
blender -b --python assets/models/make_models.py -- batch2           # FBX + colors JSON for a batch
blender -b --python assets/models/make_models.py -- previews batch2  # previews/<id>.png
python assets/models/gen_import.py batch2                             # import_batch2.luau
python assets/models/gen_gallery.py                                   # gallery.html
```

Blender is at `C:\Program Files\Blender Foundation\Blender 5.0\blender.exe`.

## Getting a batch into the game

1. Kamran: File > Import 3D, pick `batchN.fbx`, Import (uploads the meshes to his account).
   It lands in Workspace as a flat Model of MeshParts named `<id>__<Part>_<n>`, all grey.
2. Run `import_batchN.luau` in Studio. It groups the parts per brainrot, colors them, stands each
   on the origin, sets the PrimaryPart and puts it in `ReplicatedStorage.BrainrotMeshes.<id>`.
3. Save the place.

`BrainrotModel.buildPreview` uses the mesh when one exists for the id and falls back to the
old part-built look otherwise.

## Color variants

No textures. Parts named Eye, Pupil, Mouth, Brow and Teeth keep their color; every other part
is tinted (Gold, Emerald...). Tinted parts are cut into 7 horizontal bands named `<Part>_<n>`
(1 = top), so Rainbow paints real rainbow stripes and RainbowController slowly cycles them.
One import covers all 7 variants. Parts with transparency (the giraffe's helmet) get it from the
batch JSON.

## Shop buildings

`shops.py` holds the four market buildings (dice_shop, potion_shop, pet_shop, fusion_machine), built
by `make_shops.py` into `shops.fbx`, `shops.json`, `import_shops.luau` and `previews/shop_<id>.png`:

```
blender -b --python assets/models/make_shops.py                          # everything
blender -b --python assets/models/make_shops.py -- previews dice_shop    # one preview
```

Import `shops.fbx` (File > Import 3D), then run `import_shops.luau`. It makes
`ServerStorage.ShopMeshes.<id>`, pivoted on the building's ground point (the `Anchor` part) with the
front facing -Z. Part name hints: `Glow*` = Neon, `Glass*` = Glass, `Collider` = the invisible solid
part (everything else has no collision). `World/ShopModels.luau` places them; without a template the
market and Fusion Machine fall back to the old part-built look.
