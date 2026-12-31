# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

from dataclasses import dataclass, replace

import bpy

from .builder import Builder
from .signature import BIG_UV, COLOR_OUTPUTS, SOURCE_INPUTS, SOURCE_OUTPUTS


@dataclass
class SourceSpec:
    march: bpy.types.Image
    shade: bpy.types.Image | None
    extension: str = "REPEAT"
    interpolation: str = "Linear"
    mapping: bpy.types.Node | None = None
    uniform_scale: object = 1.0
    pre: object = None
    origin: str = ""
    live_channel: str = ""
    live_source: object = None
    height_min: float = 0.0
    height_span: float = 1.0
    border: bpy.types.Image | None = None


def _scale(value):
    return value if isinstance(value, bpy.types.NodeSocket) else (float(value) or 1.0)


def _texture(b: Builder, image: bpy.types.Image, spec: SourceSpec, vector, label: str):
    n = b.node("ShaderNodeTexImage", label, image=image, interpolation=spec.interpolation,
               extension=spec.extension, projection="FLAT")
    b.link(vector, n.inputs["Vector"])
    return b.separate_color(n.outputs["Color"])


def _copy_mapping(b: Builder, src: bpy.types.Node, vector):
    n = b.node("ShaderNodeMapping", "Height Mapping", vector_type=src.vector_type)
    for name in ("Location", "Rotation", "Scale"):
        if name in src.inputs:
            s_in = src.inputs[name]
            if s_in.is_linked:
                b.link(s_in.links[0].from_socket, n.inputs[name])
            else:
                n.inputs[name].default_value = s_in.default_value
    b.link(vector, n.inputs["Vector"])
    return n.outputs[0]


def _zone(b: Builder, label: str):
    zin = b.node("NodeClosureInput", label)
    zout = b.node("NodeClosureOutput", label)
    zin.pair_with_output(zout)
    zout.input_items.clear()
    zout.output_items.clear()
    for name, kind in SOURCE_INPUTS:
        zout.input_items.new(kind, name)
    for name, kind in SOURCE_OUTPUTS:
        zout.output_items.new(kind, name)
    return zin, zout


def _hex_weights0(b: Builder, bary, exponent):
    comps = [b.math("POWER", b.math("MAXIMUM", c, 0.0), exponent) for c in b.separate(bary)]
    vec = b.combine(*comps)
    return b.scale(vec, b.div(1.0, b.math("MAXIMUM", b.dot(vec, (1.0, 1.0, 1.0)), 1e-20)))


def build_hex_source(b: Builder, spec: SourceSpec, hexs: dict, base_uv: bpy.types.NodeSocket,
                     hex_groups: dict) -> bpy.types.NodeSocket:
    from .groups import hextile

    plain = build_source(b, replace(spec, mapping=None, uniform_scale=1.0, pre=None))
    st0 = spec.pre(base_uv) if spec.pre is not None else base_uv
    if spec.mapping is not None:
        st0 = _copy_mapping(b, spec.mapping, st0)
    tile_in = {"Scale": hexs["scale"], "Rotation": hexs["rotation"], "Seed": hexs["seed"]}
    grid0 = b.group(hex_groups[hextile.TILE], {"Grid UV": st0, "Eval UV": st0, **tile_in}, label="Hex: grid at uv0")
    w0 = _hex_weights0(b, grid0.outputs["Bary"], hexs["exponent"])
    zin, zout = _zone(b, "POM Shader: hex source")
    st = zin.outputs["uv"]
    if spec.pre is not None:
        st = spec.pre(st)
    if spec.mapping is not None:
        st = _copy_mapping(b, spec.mapping, st)
    tile = b.group(hex_groups[hextile.TILE], {"Grid UV": st0, "Eval UV": st, **tile_in}, label="Hex: taps along the ray")
    hh = b.group(hex_groups[hextile.HEIGHT], {
        "Source": plain, **{f"Tap {i}": tile.outputs[f"Tap {i}"] for i in (1, 2, 3)},
        "Angles": tile.outputs["Angles"], "Weights": w0, "Fast": 1.0 if hexs.get("fast") else 0.0,
    }, label="Hex: blended height")
    s = _scale(spec.uniform_scale)
    for name, _ in SOURCE_OUTPUTS:
        val = hh.outputs[name]
        if name == "grad" and s != 1.0:
            val = b.scale(val, s)
        elif name in {"cone", "sdf"} and s != 1.0:
            val = b.div(val, s)
        b.link(val, zout.inputs[name])
    return zout.outputs["Closure"]


def live_height(b: Builder, spec: SourceSpec, uv):
    if spec.live_source is not None:
        pixel = b.evaluate(spec.live_source, [("uv", "VECTOR", uv)], COLOR_OUTPUTS, label="Live height")
        color, alpha = pixel["color"], pixel["alpha"]
    else:
        tex = b.node("ShaderNodeTexImage", "Live height", image=spec.march, extension=spec.extension)
        b.link(uv, tex.inputs["Vector"])
        color, alpha = tex.outputs["Color"], tex.outputs["Alpha"]
    if spec.live_channel == "A":
        h = alpha
    elif spec.live_channel in {"R", "G", "B"}:
        h = b.separate_color(color)["RGB".index(spec.live_channel)]
    else:
        h = b.dot(color, (0.2126, 0.7152, 0.0722))
    if spec.height_min != 0.0 or spec.height_span != 1.0:
        h = b.div(b.sub(h, spec.height_min), spec.height_span)
    return b.clamp(h)


def _live_outputs(b, spec, uv, scale, zout):
    h = live_height(b, spec, uv)
    width, height = spec.march.size

    def neighbor(u, v):
        return live_height(b, spec, b.vmath("ADD", uv, (u / width, v / height, 0.0)))

    left, right = neighbor(-1, 0), neighbor(1, 0)
    down, up = neighbor(0, -1), neighbor(0, 1)
    du = b.mul(b.sub(right, left), width * 0.5)
    dv = b.mul(b.sub(up, down), height * 0.5)
    mean = b.mul(b.add(b.add(left, right), b.add(up, down)), 0.25)
    cavity = b.sub(1.0, b.mul(b.sub(mean, h), 4.0, clamp=True))
    b.link(h, zout.inputs["height"])
    b.link(b.scale(b.combine(du, dv), scale), zout.inputs["grad"])
    b.link(cavity, zout.inputs["cavity"])
    if spec.border is not None:
        distance = _texture(b, spec.border, spec, uv, "UV island borders")[0]
        b.link(b.div(distance, scale), zout.inputs["sdf"])
    else:
        zout.inputs["sdf"].default_value = BIG_UV


def build_source(b: Builder, spec: SourceSpec) -> bpy.types.NodeSocket:
    zin, zout = _zone(b, "POM Shader: source")
    uv = zin.outputs["uv"]
    if spec.pre is not None:
        uv = spec.pre(uv)
    if spec.mapping is not None:
        uv = _copy_mapping(b, spec.mapping, uv)
    s = _scale(spec.uniform_scale)
    if spec.live_channel:
        _live_outputs(b, spec, uv, s, zout)
        return zout.outputs["Closure"]
    src = f"from {spec.origin}: change it outside, then Update" if spec.origin else "POM Shader"
    h, cone, sdf = _texture(b, spec.march, spec, uv, f"Height data {src}")
    b.link(h, zout.inputs["height"])
    b.link(cone if s == 1.0 else b.div(cone, s), zout.inputs["cone"])
    b.link(sdf if s == 1.0 else b.div(sdf, s), zout.inputs["sdf"])
    if spec.shade is not None:
        gu, gv, cav = _texture(b, spec.shade, spec, uv, f"Slope data {src}")
        grad = b.combine(gu, gv, 0.0)
        b.link(grad if s == 1.0 else b.scale(grad, s), zout.inputs["grad"])
        b.link(cav, zout.inputs["cavity"])
    else:
        zout.inputs["cavity"].default_value = 1.0
    zout.inputs["has_maps"].default_value = 1.0
    return zout.outputs["Closure"]
