# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

import textwrap
import tomllib
from functools import lru_cache
from pathlib import Path

import bpy
from bpy.props import BoolProperty, EnumProperty, IntProperty, StringProperty

from .core.presets import DEFAULT_PRESET, PRESETS

PACKAGE = __package__


@lru_cache(maxsize=1)
def _license():
    root = Path(__file__).parent
    manifest = tomllib.loads((root / "blender_manifest.toml").read_text(encoding="utf-8"))
    return manifest, (root / "LICENSE").read_text(encoding="utf-8")


class RPOM_Preferences(bpy.types.AddonPreferences):
    bl_idname = PACKAGE

    cache_dir: StringProperty(name="Cache Folder", subtype="DIR_PATH", default="",
                              description="Empty = //rpom_cache next to the .blend")
    data_resolution: IntProperty(name="Max Data Resolution", min=64, max=16384, default=4096)
    default_preset: EnumProperty(name="Default Preset", items=[(k, p.label, "") for k, p in PRESETS.items()],
                                 default=DEFAULT_PRESET)
    compact_threshold: IntProperty(name="Compact Frame Threshold (million corners)", min=1, max=1000, default=2)

    licenses_open: BoolProperty(default=False, options={"SKIP_SAVE"})
    reading_license: BoolProperty(default=False, options={"SKIP_SAVE"})

    def draw(self, context):
        col = self.layout.column()
        col.prop(self, "cache_dir")
        col.prop(self, "data_resolution")
        col.prop(self, "default_preset")
        col.prop(self, "compact_threshold")
        box = self.layout.box()
        box.prop(self, "licenses_open", text="Licenses (1)", emboss=False,
                 icon="TRIA_DOWN" if self.licenses_open else "TRIA_RIGHT")
        if not self.licenses_open:
            return
        manifest, license_text = _license()
        row = box.row()
        title = f"{manifest['name']} {manifest['version']}  ·  {manifest['license'][0].removeprefix('SPDX:')}"
        if not self.reading_license:
            row.label(text=title)
            row.prop(self, "reading_license", text="Read", toggle=True)
            return
        row.prop(self, "reading_license", text="Back", icon="BACK", toggle=True)
        row.label(text=title)
        box.label(text="Copyright " + ", ".join(manifest["copyright"]))
        box.label(text="The extension ZIP contains the full Python source for this version.")
        box.label(text="External, supplied by Blender: Python, bpy, mathutils, NumPy and OpenImageIO.")
        ui_scale = context.preferences.system.ui_scale or 1.0
        width = max(28, int((context.region.width / ui_scale - 120) / 8))
        col = box.column(align=True)
        for line in license_text.splitlines():
            for part in textwrap.wrap(line, width=width) or [""]:
                col.label(text=part, translate=False)
        box.prop(self, "reading_license", text="Back", icon="BACK", toggle=True)


def get(context=None) -> RPOM_Preferences | None:
    ctx = context or bpy.context
    addon = ctx.preferences.addons.get(PACKAGE)
    return addon.preferences if addon else None


def register() -> None:
    bpy.utils.register_class(RPOM_Preferences)


def unregister() -> None:
    bpy.utils.unregister_class(RPOM_Preferences)
