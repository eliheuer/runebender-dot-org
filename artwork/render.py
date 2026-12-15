"""Generate the editable Runebender icon and one turn for the header (Blender 4.5)."""

import math
from pathlib import Path

import bpy
import numpy as np

import geometry

artwork = Path(__file__).resolve().parent
output = artwork / "build"
frames = output / "frames"
frames.mkdir(parents=True, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.samples = 48
scene.cycles.use_denoising = False
scene.cycles.max_bounces = 4
scene.render.threads_mode = "FIXED"
scene.render.threads = 3
scene.render.film_transparent = True
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"
scene.render.image_settings.color_depth = "8"
scene.view_settings.view_transform = "Standard"
scene.render.fps = 40
scene.frame_start, scene.frame_end = 1, 73

# Orthographic camera aligned to the face. Positions are in 1/100 grid units.
bpy.ops.object.camera_add(location=(0, -16.5, 0), rotation=(math.pi / 2, 0, 0))
cam = scene.camera = bpy.context.object
cam.data.type = "ORTHO"
cam.data.ortho_scale = 5.12
cam.data.clip_start = 0.05

bpy.ops.object.empty_add(type="PLAIN_AXES")
root = bpy.context.object
root.name = "Runebender • Turn"
chrome = bpy.data.materials.new("Polished periwinkle")
chrome.use_nodes = True
shader = chrome.node_tree.nodes.get("Principled BSDF")
shader.inputs["Metallic"].default_value = 0.645
shader.inputs["Roughness"].default_value = 0.285
shader.inputs["Base Color"].default_value = (0.92, 0.92, 1, 1)
chrome.diffuse_color = (0.34, 0.37, 0.85, 1)
# Tint the edge reflections to define the spiral where it crosses the stem.
mt = chrome.node_tree
facing = mt.nodes.new("ShaderNodeLayerWeight")
facing.location = (-920, 340)
tint = mt.nodes.new("ShaderNodeValToRGB")
tint.location = (-680, 340)
colors = tint.color_ramp.elements
colors[0].color = (0.72, 0.76, 0.97, 1)
colors[0].position = 0.29
colors[1].color = (0.18, 0.21, 0.37, 1)
colors[1].position = 0.66
mt.links.new(facing.outputs["Facing"], tint.inputs[0])
coords = mt.nodes.new("ShaderNodeTexCoord")
coords.location = (-1120, -80)
axis = mt.nodes.new("ShaderNodeSeparateXYZ")
axis.location = (-930, -80)
falloff = mt.nodes.new("ShaderNodeValToRGB")
falloff.location = (-680, -80)
falloff.color_ramp.elements[0].color = (0.64, 0.68, 0.81, 1)
falloff.color_ramp.elements[1].color = (1.15, 1.17, 1, 1)
layer = mt.nodes.new("ShaderNodeMixRGB")
layer.location = (-340, 280)
layer.blend_type = "MULTIPLY"
layer.inputs[0].default_value = 1
mt.links.new(coords.outputs["Generated"], axis.inputs[0])
mt.links.new(axis.outputs["Y"], falloff.inputs[0])
mt.links.new(tint.outputs[0], layer.inputs[1])
mt.links.new(falloff.outputs[0], layer.inputs[2])
mt.links.new(layer.outputs[0], shader.inputs["Base Color"])


stock = bpy.data.materials.new("Satin tool steel")
stock.use_nodes = True
metal = stock.node_tree.nodes.get("Principled BSDF")
metal.inputs["Metallic"].default_value = 0.78
metal.inputs["Roughness"].default_value = 0.27
metal.inputs["Base Color"].default_value = (0.29, 0.32, 0.54, 1)
stock.diffuse_color = (0.13, 0.15, 0.33, 1)
# A very fine directional, machined surface on the type body only.
sn = stock.node_tree.nodes
link = stock.node_tree.links.new
tex = sn.new("ShaderNodeTexCoord")
tex.location = (-1280, 100)
scale = sn.new("ShaderNodeVectorMath")
scale.operation = "MULTIPLY"
scale.inputs[1].default_value = (2, 3, 55)
scale.location = (-1070, 100)
link(tex.outputs["Object"], scale.inputs[0])
noise = sn.new("ShaderNodeTexNoise")
noise.inputs["Scale"].default_value = 1.6
noise.inputs["Detail"].default_value = 1
noise.location = (-840, 100)
link(scale.outputs[0], noise.inputs[0])
bump = sn.new("ShaderNodeBump")
bump.location = (-560, 100)
bump.inputs["Strength"].default_value = 0.042
bump.inputs["Distance"].default_value = 0.004
link(noise.outputs["Fac"], bump.inputs["Height"])
link(bump.outputs[0], metal.inputs["Normal"])

# Soft light along the top of the brushed surface.
height = sn.new("ShaderNodeSeparateXYZ")
height.location = (-870, 460)
link(tex.outputs["Generated"], height.inputs[0])
gradient = sn.new("ShaderNodeValToRGB")
gradient.location = (-590, 510)
gradient.color_ramp.elements[0].color = (0.22, 0.24, 0.4, 1)
gradient.color_ramp.elements[1].color = (0.56, 0.59, 0.78, 1)
link(height.outputs[2], gradient.inputs[0])
link(gradient.outputs[0], metal.inputs["Base Color"])

# Prismatic stem. All dimensions below are on the same 512-unit grid.
left, right, top, foot = 26, 174, 26, 486
depth = 1.08
bpy.ops.mesh.primitive_cube_add(
    location=(((left + right) / 2 - 256) / 100, 0, (256 - (top + foot) / 2) / 100)
)
stem = bpy.context.object
stem.name = "Block"
stem.parent = root
stem.dimensions = ((right - left) / 100, depth, (foot - top) / 100)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
for face in stem.data.polygons:
    face.use_smooth = True
bevel = stem.modifiers.new("Edge radius", "BEVEL")
bevel.width = 0.125
bevel.segments = 20
bevel.harden_normals = True
stem.modifiers.new("Face normals", "WEIGHTED_NORMAL")
stem.data.materials.append(stock)

spiral = bpy.data.objects.new("Spiral", geometry.make_surface())
scene.collection.objects.link(spiral)
spiral.parent = root
spiral.rotation_euler.x = math.pi / 2
spiral.location.y = -depth / 2 - 0.19
spiral.data.materials.append(chrome)

# Only the two cut rims meet the angle threshold. The dense rings in the
# coil would otherwise clamp the bevel to a fraction of the available room.
rim = spiral.modifiers.new("Rim radius", "BEVEL")
rim.limit_method = "ANGLE"
rim.angle_limit = math.radians(45)
rim.use_clamp_overlap = False
rim.width = 0.05
rim.segments = 16
rim.harden_normals = True
assert 100 * rim.width < min(geometry.tip_length, geometry.width)


# A continuous studio environment with strip lights at the horizon.
world = scene.world = bpy.data.worlds.new("Lilac studio")
world.use_nodes = True
tree = world.node_tree


def node(kind, x, y=0):
    n = tree.nodes.new("ShaderNode" + kind)
    n.location = (x, y)
    return n


bg = tree.nodes.get("Background")
coord = node("TexCoord", -1350)
sep = node("SeparateXYZ", -1150)
tree.links.new(coord.outputs["Generated"], sep.inputs[0])


def ramp(axis, stops, y):
    mapping = node("Math", -950, y)
    mapping.operation = "MULTIPLY_ADD"
    mapping.inputs[1].default_value = mapping.inputs[2].default_value = 0.5
    tree.links.new(sep.outputs[axis], mapping.inputs[0])
    r = node("ValToRGB", -730, y)
    r.color_ramp.elements.remove(r.color_ramp.elements[-1])
    for i, (pos, rgb) in enumerate(stops):
        v = (pos + 1) / 2
        e = r.color_ramp.elements.new(v) if i else r.color_ramp.elements[0]
        e.position = v
        e.color = (*rgb, 1)
    tree.links.new(mapping.outputs[0], r.inputs[0])
    return r.outputs[0]


sky = ramp(
    "Z",
    [
        (-1, (0.09, 0.11, 0.25)),
        (-0.6, (0.12, 0.15, 0.33)),
        (-0.45, (0.44, 0.47, 0.92)),
        (-0.35, (0.055, 0.065, 0.135)),
        (0, (0.66, 0.68, 0.96)),
        (0.45, (0.60, 0.64, 1.18)),
        (0.6, (2.15, 2.30, 2.95)),
        (0.74, (0.36, 0.4, 0.8)),
        (1, (0.125, 0.14, 0.25)),
    ],
    260,
)
dark = (0, 0, 0)
strips = ramp(
    "X",
    [
        (-1, (0.015, 0.01, 0.1)),
        (-0.94, dark),
        (-0.85, (0.24, 0.32, 1.38)),
        (-0.72, dark),
        (-0.60, dark),
        (-0.48, (0.66, 0.7, 0.82)),
        (-0.32, dark),
        (0.50, dark),
        (0.70, (0.11, 0.16, 0.72)),
        (0.81, dark),
        (0.95, (0.83, 0.92, 1.6)),
        (1, dark),
    ],
    -80,
)
mix = node("MixRGB", -390)
mix.blend_type = "ADD"
mix.inputs[0].default_value = 1
tree.links.new(sky, mix.inputs[1])
tree.links.new(strips, mix.inputs[2])
tree.links.new(mix.outputs[0], bg.inputs[0])

for i in range(73):
    t = i / 72
    phi = math.tau * t
    root.rotation_mode = "AXIS_ANGLE"
    root.rotation_axis_angle = (phi - 0.56 * math.sin(phi), 0, 0, 1)
    root.keyframe_insert(data_path="rotation_axis_angle", index=0, frame=i + 1)
scene.frame_set(1)


def frame_bounds():
    # Follow the projected silhouette through the turn, with periodic smoothing.
    deps = bpy.context.evaluated_depsgraph_get()
    verts = []
    for obj in (stem, spiral):
        evaluated = obj.evaluated_get(deps)
        mesh = evaluated.to_mesh()
        geom = [
            root.matrix_world.inverted() @ evaluated.matrix_world @ v.co
            for v in mesh.vertices
        ]
        verts.extend(geom)
        evaluated.to_mesh_clear()
    vertices = np.array(verts)
    bounds = []
    for f in range(1, 73):
        scene.frame_set(f)
        transform = np.array(cam.matrix_world.inverted() @ root.matrix_world)
        camera = vertices @ transform[:3, :3].T + transform[:3, 3]
        bounds.append((camera[:, :2].min(axis=0), camera[:, :2].max(axis=0)))
    boxes = np.array(bounds)
    centers = boxes.mean(axis=1)
    size = (boxes[:, 1] - boxes[:, 0]).max(axis=1)

    def smooth(series, radius):
        k = np.arange(-radius, radius + 1)
        w = np.exp(-0.5 * (k / (radius * 0.45)) ** 2)
        return sum(a * np.roll(series, b, axis=0) for a, b in zip(w / w.sum(), k))

    shifts = smooth(centers, 6)
    scales = smooth(size, 6)
    for i in range(73):
        j = i % 72
        weight = (0.5 + 0.5 * math.cos(i * math.tau / 72)) ** 9
        scale = scales[j] * (5.12 / 4.60) - (scales[0] * 5.12 / 4.60 - 5.12) * weight
        delta = (shifts[j] + weight * (centers[0] - shifts[0])) / scale
        cam.data.ortho_scale = scale
        cam.data.shift_x, cam.data.shift_y = delta
        for k in ("shift_x", "shift_y", "ortho_scale"):
            cam.data.keyframe_insert(data_path=k, frame=i + 1)
    for f in range(1, 73):
        scene.frame_set(f)
        camera = boxes[f - 1]
        screen = camera[:, :2] / cam.data.ortho_scale + (
            0.5 - cam.data.shift_x,
            0.5 - cam.data.shift_y,
        )
        if screen.min() <= 0 or screen.max() >= 1:
            raise ValueError(f"Icon clipped at frame {f}")
    scene.frame_set(1)


frame_bounds()
scene.render.resolution_x = scene.render.resolution_y = 224
scene.render.filepath = "//frames/"
notes = bpy.data.texts.new("Block + Spiral")
notes.write((artwork / "README.md").read_text())
bpy.data.texts.new("geometry.py").write((artwork / "geometry.py").read_text())
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type == "VIEW_3D":
            v = area.spaces.active
            v.region_3d.view_perspective = "CAMERA"
            v.shading.color_type = "MATERIAL"
            v.overlay.show_overlays = False
for o in scene.objects:
    o.select_set(False)
bpy.context.view_layer.objects.active = bpy.data.objects["Spiral"]
bpy.context.view_layer.objects.active.select_set(True)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(output / "Runebender.blend"), compress=True)

# Frame 73 closes the turn and duplicates the resting pose.
scene.render.resolution_x = scene.render.resolution_y = 512
for frame in range(1, scene.frame_end):
    scene.frame_set(frame)
    scene.render.filepath = str(frames / f"{frame:04}.png")
    bpy.ops.render.render(write_still=True)

scene.frame_set(1)
scene.render.resolution_x = scene.render.resolution_y = 1024
scene.cycles.samples = 160
scene.render.filepath = str(output / "still.png")
bpy.ops.render.render(write_still=True)
