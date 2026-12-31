<p align="center">
<h1 align="center">POM Shader</h1>
<p align="center"><strong>Height-map relief for Blender materials, with parallax occlusion mapping.</strong><br>
Works in EEVEE and Cycles. Uses native nodes only, so your files render without the extension.</p>
<p align="center">
<img alt="Blender 5.1+" src="https://img.shields.io/badge/Blender-5.1%2B-orange?style=flat-square">
<img alt="macOS, Windows, Linux" src="https://img.shields.io/badge/macOS%20%C2%B7%20Windows%20%C2%B7%20Linux-blue?style=flat-square">
<img alt="License GPL-3.0-or-later" src="https://img.shields.io/badge/license-GPL--3.0--or--later-green?style=flat-square">
</p>
<p align="center"><a href="#features">Features</a> · <a href="#under-the-hood">Under the hood</a> ·
<a href="#quick-start">Quick start</a> · <a href="#download">Download</a> · <a href="#license">License</a></p>
</p>

<table>
<tr><td width="50%"><img src="docs/images/relief-off.png" alt="Flat plane" width="100%"></td>
<td width="50%"><img src="docs/images/relief-on.png" alt="Same plane with relief" width="100%"></td></tr>
<tr><td><sub>Flat material.</sub></td><td><sub>Same plane with POM Shader relief.</sub></td></tr>
</table>

<table>
<tr>
<td width="25%" valign="top"><h3>Live</h3>Paint or replace the height image and the relief follows.</td>
<td width="25%" valign="top"><h3>Portable</h3>Only native Blender nodes are saved in your file.</td>
<td width="25%" valign="top"><h3>Clean</h3>One node group per material. Your textures stay editable.</td>
<td width="25%" valign="top"><h3>Reversible</h3>Remove puts the material back as it was.</td>
</tr>
</table>

## Features

- **Relief**: depth in meters, reference plane, directional self-shadow and crevice shading.
- **Borders**: repeating, single island, clip and unwrapped atlas.
- **Distance fade**: full up to 50 m, gone at 100 m.
- **Anti-tiling**: hex-tiling of the textures, with or without relief.
- **Photogrammetry**: bake height in meters from high-poly to low-poly and export a metric error report
  (HTML, JSON, CSV).

## Under the hood

- **Pure Python extension**: no binaries, no downloads, no network access.
- **Ray march in nodes**: linear search plus bisection, built with Repeat Zones and Closures.
- **One zip for every system**, built reproducibly.

## Quick start

1. Drag `pom_shader-<version>.zip` into the Blender window, or use Preferences → Extensions →
   **Install from Disk…**.
2. Select a material that has a height map.
3. Press **Apply** in the POM Shader panel.

Full guide: [docs/USER_GUIDE.md](docs/USER_GUIDE.md). Changes: [CHANGELOG.md](CHANGELOG.md).

Build the zip from source:

```bash
python3 tools/pacchetto.py dist
```

## Download

[Latest release](https://github.com/TrismegistoOpenSource/PomShader/releases/latest) ·
[All releases](https://github.com/TrismegistoOpenSource/PomShader/releases)

| System | File |
|---|---|
| macOS, Windows, Linux | `pom_shader-<version>.zip` |

Check the file against `SHA256SUMS.txt` (signature: `SHA256SUMS.txt.sig`):

```bash
shasum -a 256 pom_shader-<version>.zip
```

On Windows use `Get-FileHash`.

## License

GPL-3.0-or-later. See [LICENSE](LICENSE).
