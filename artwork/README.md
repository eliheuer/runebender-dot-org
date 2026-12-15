# Runebender icon

Open [Runebender.blend](Runebender.blend) in Blender 4.5 and render frame 1 with Cycles to see the resting pose.
The scene includes the meshes, procedural materials, studio lighting, orthographic camera and animation.
The Blender text blocks `Block + Spiral` and `geometry.py` contain this guide and the curve construction.
No scripts need to run when opening the file.

## Design intent

The R combines a plain rectangular block inspired by a metal type sort with a cylindrical spiral inspired by Raph Levien’s work on curves.
Keep the block abstract and unmarked.
The spiral should sit visibly on the block, with enough reflected light along the crossing to keep the two shapes distinct.
The space between turns should itself read as a spiral, even at header size.

- Work on a 512-unit grid with y increasing downward. The block spans x = 26–174 and y = 26–486. The coil overlaps it by 64 units.
- Keep the foot level with the block at y = 486 and aligned with the outer turn at x = 422. The silhouette is intentionally narrower than it is tall.
- Keep the rod circular and 40 units in diameter all the way to both flat cuts. The circle involute has an 80-unit pitch, leaving a 40-unit gap between its turns.
- A 138-unit Euler spiral joins the leg to the involute. All joins on the centerline match position, tangent and curvature (G2).
- At the center, an abrupt change in curvature can look pinched even with a G2 join. Over 120° the rate of change of the curvature radius eases to zero. Over the final 15° curvature eases to zero with zero slope. A 6-unit horizontal extension fills the gap and ends in a vertical cut.

## Edge treatment

Both bevels are live modifiers in Blender.
The block’s `Edge radius` is 0.125 Blender units (12.5 grid units) with 20 segments.
The spiral’s `Rim radius` is 0.05 (5 grid units) with 16 segments.
It rounds the two end rims while preserving a flat circular face on each end.
Keep this radius shorter than the straight tip so it stays clear of the curved section.
Check frames 16 and 51 for a close look at the inner cut and foot as they turn toward the light.

## Edit and render

[geometry.py](geometry.py) defines the profile and checks the joins, clearance of the inner offset and pitch.
Start with `tip_length` for the inner extension and `ease_angle` for the transition into it.
[render.py](render.py) builds a fresh scene, checks camera framing through the turn and renders it.
Keep changes made interactively in Blender in sync with these scripts so they survive a rebuild.

Run from the website root with uv and the site's pnpm dependencies installed.
The first command checks the curves without Blender.
The second uses Blender's Python package and writes the scene, 72 frames at 512 px and a transparent 1024 px still under the ignored `artwork/build/` directory.

```sh
python3 artwork/geometry.py
uv run --no-project --python 3.11 --with bpy==4.5.3 python artwork/render.py
```

Review `artwork/build/still.png` and the turn before replacing the tracked files.
Frame 73 duplicates frame 1 and is omitted from the sprite sheets.
To update the site after review, run the following from the same directory.

```sh
cp artwork/build/Runebender.blend artwork/Runebender.blend
node artwork/pack-icon.mjs artwork/build/frames artwork/build/still.png
pnpm run build
```

The [1024 px transparent PNG](runebender-icon-1024.png) is the source artwork for future app-icon exports.
The site uses a 768 px WebP in the homepage masthead and a 192 px PNG for the smaller header and favicon.
The small WebP uses an 88 px frame strip. The large WebP uses a grid of 512 px frames with eight columns and nine rows.
[Header.astro](../src/components/Header.astro) loads the appropriate sprite sheet on hover or keyboard focus and plays the 72 frames once over 1.8 seconds.
Check the resting icon against both the gray and orange backgrounds and confirm reduced motion keeps it still.
Blender is only needed to change the artwork.
