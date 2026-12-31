# Changelog

## [1.1.0] - 2026-12-31

### Added
- **Live height sampling**: painting, reloading or replacing the height image changes the relief at once.
- **Precompute Maps** (`Advanced` panel): optional, writes static EXR maps as 1.0.0 did.
- **Licenses**: the full license text can be read offline in the add-on preferences.

### Changed
- **Apply** no longer writes any texture file unless `Precompute Maps` is on.
- **Camera distance**: relief stays full up to 50 m, is at half strength at 75 m and is gone at 100 m, in meters
  according to the scene unit scale. Self-shadow and crevice shading fade with it.
- **Unwrapped Atlas**: the UV border mask is packed inside the `.blend` file.

### Fixed
- **Upgrade Groups** keeps the links of nested node groups.
- **Groups linked from a library** are left untouched by the upgrade.

### Upgrade notes
- In files made with 1.0.0, press **Update** once on each material.

## [1.0.0] - 2026-11-01

### Added
- Parallax occlusion mapping from a height map, in EEVEE and Cycles, with native nodes only.
- Self-shadow, crevice shading, border modes, non-destructive Apply, Update and Remove.
- Hex-tiling anti-repetition, photogrammetry bake and metric error report.

[1.1.0]: https://github.com/TrismegistoOpenSource/PomShader/compare/v1.0.0...v1.1.0
[1.0.0]: https://github.com/TrismegistoOpenSource/PomShader/releases/tag/v1.0.0
