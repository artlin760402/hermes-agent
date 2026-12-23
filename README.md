# Hermes Desktop Linux x86_64 — part 11 of 11

This `x86-11` branch contains **one part** of the Hermes Desktop
Linux x86_64 AppImage, split because of per-branch download size
limits. It contains no source code.

- App: Hermes Agent **v1.0.8** (stable, released 2026-12-19), Linux x64
- File: `images/HermesBundled-1.0.8-linux-x86_64.tar.part-ak` (18872320 bytes)
- Part: 11 of 11 (branches `x86-1` to `x86-11` on
  [artlin760402/hermes-agent](https://github.com/artlin760402/hermes-agent))
- Whole AppImage: `HermesBundled-1.0.8-linux-x86_64.AppImage`,
  1,015,016,675 bytes
- AppImage SHA-256:
  `18fc300e18feef16305ad5203b8d037f7073311ca215060fb8a71d3f0289b7f0`

The same parts are also together on the `desktop` branch. Upstream
download: https://hermes-assets.nousresearch.com/releases/tag/rc.1-v1.0.8/HermesBundled-1.0.8-linux-x86_64.AppImage

## Reassemble (needs all 11 branches)

```bash
mkdir hermes-x86-parts && cd hermes-x86-parts
for i in $(seq 1 11); do
  git clone --branch "x86-$i" --single-branch --depth 1 \
    https://github.com/artlin760402/hermes-agent.git "x86-$i"
  cp x86-$i/images/HermesBundled-1.0.8-linux-x86_64.tar.part-* .
done
cat HermesBundled-1.0.8-linux-x86_64.tar.part-* | tar -xf -
sha256sum HermesBundled-1.0.8-linux-x86_64.AppImage
# 18fc300e18feef16305ad5203b8d037f7073311ca215060fb8a71d3f0289b7f0
chmod +x HermesBundled-1.0.8-linux-x86_64.AppImage
./HermesBundled-1.0.8-linux-x86_64.AppImage
```

If launching fails with a FUSE error, install FUSE
(`sudo apt install libfuse2` on Ubuntu/Debian) or run with
`--appimage-extract-and-run` and `TMPDIR` pointing at a
disk-backed directory.
