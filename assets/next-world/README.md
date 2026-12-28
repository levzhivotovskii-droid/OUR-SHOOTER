# NEXT WORLD — Blender model pack

Original stylized 3D assets modeled in Blender and saved in two formats: editable native Blender projects (.blend) and game-ready GLB exports for Unity or a browser-based 3D prototype.

## Models

- `next-world-explorer.glb` — friendly player explorer with layered clothing, backpack, boots, cap and face details.
- `next-world-cottage.glb` — timber-framed cottage with roof seams, chimney, windows, lanterns and flower boxes.
- `next-world-tree.glb` — layered stylized tree with branches, hanging lantern, blossoms, stones and mushrooms.
- `next-world-portal.glb` — stone gateway with brass trim, glowing energy rim and runic details.
- `next-world-floating-island.glb` — faceted floating rock island with meadow, crystals, flowers, mushrooms and a small tree.
- `next-world-airship.glb` — whimsical balloon airship with gondola, ropes, cabin and tail fins.

## Rebuild

From the repository root:

```bash
blender --background --python tools/blender/next_world_assets.py
```

Files are written to `assets/next-world/models/`. Each object has both a `.blend` project to edit in Blender and a `.glb` export to import into Unity. The GitHub Actions workflow builds and commits all twelve files automatically when the generator changes.
