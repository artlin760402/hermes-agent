# Hermes Desktop for Linux

This `desktop` branch contains **no source code**. It is only for readers who
want the Linux desktop builds: this README plus the AppImage files in
`images/`, stored with Git LFS.

Source code lives on the `main` branch of
[artlin760402/hermes-agent](https://github.com/artlin760402/hermes-agent)
(fork of [NousResearch/hermes-agent](https://github.com/NousResearch/hermes-agent)).

## Version

Hermes Agent **v1.0.8** (stable, released 2026-12-19), Linux builds only,
taken from the "Desktop downloads" section of the upstream
[Releases page](https://github.com/NousResearch/hermes-agent/releases).

| File | Architecture | Size (bytes) | SHA-256 |
| --- | --- | ---: | --- |
| `images/HermesBundled-1.0.8-linux-x86_64.AppImage` | Linux x64 (`x86_64`) | 1,015,016,675 | `18fc300e18feef16305ad5203b8d037f7073311ca215060fb8a71d3f0289b7f0` |
| `images/HermesBundled-1.0.8-linux-arm64.AppImage` | Linux ARM64 (`aarch64`) | 943,587,290 | `4e8ac297420be73df7463d3df73a1fba2ae810f1b98c08a14b122da3bc64ac89` |

Upstream download links for the same files:

- Linux x64: https://hermes-assets.nousresearch.com/releases/tag/rc.1-v1.0.8/HermesBundled-1.0.8-linux-x86_64.AppImage
- Linux ARM64: https://hermes-assets.nousresearch.com/releases/tag/rc.1-v1.0.8/HermesBundled-1.0.8-linux-arm64.AppImage

## 1. Get this branch (Git LFS required)

The AppImages are Git LFS objects, so install Git LFS first, otherwise you
only get small pointer files:

```bash
git lfs install
git clone --branch desktop --single-branch https://github.com/artlin760402/hermes-agent.git hermes-desktop
cd hermes-desktop
git lfs pull
ls -lh images/
```

## 2. Pick the build for your CPU

```bash
uname -m
# x86_64  -> HermesBundled-1.0.8-linux-x86_64.AppImage
# aarch64 -> HermesBundled-1.0.8-linux-arm64.AppImage
```

## 3. Verify the download

```bash
sha256sum images/HermesBundled-1.0.8-linux-x86_64.AppImage
# 18fc300e18feef16305ad5203b8d037f7073311ca215060fb8a71d3f0289b7f0

sha256sum images/HermesBundled-1.0.8-linux-arm64.AppImage
# 4e8ac297420be73df7463d3df73a1fba2ae810f1b98c08a14b122da3bc64ac89
```

## 4. Install and launch (normal Linux desktop)

An AppImage needs no installer; "installing" is copying it somewhere stable
and making it executable:

```bash
mkdir -p ~/.local/bin
cp images/HermesBundled-1.0.8-linux-x86_64.AppImage ~/.local/bin/hermes-desktop
chmod +x ~/.local/bin/hermes-desktop
~/.local/bin/hermes-desktop
```

Use the `arm64` file instead on ARM64 machines. On first launch the app
creates its config under `~/.config/Hermes/`.

If launching fails with a FUSE error (`fusermount: command not found` or
similar), either install FUSE (`sudo apt install libfuse2` on Ubuntu/Debian)
or run it without FUSE:

```bash
~/.local/bin/hermes-desktop --appimage-extract-and-run
```

Note: `--appimage-extract-and-run` extracts the app (well over 512 MB) into
`$TMPDIR` on every launch. If `/tmp` is a small tmpfs, point `TMPDIR` at a
disk-backed directory first:

```bash
mkdir -p ~/tmp
TMPDIR=~/tmp ~/.local/bin/hermes-desktop --appimage-extract-and-run
```

## 5. Verified test launch (headless)

These steps were actually run and verified on 2026-12-23:

- Host: Ubuntu 24.04.5 LTS, `x86_64`, headless (no display, no `/dev/fuse`),
  Xvfb available.
- Downloaded the Linux x64 AppImage into `images/`, `chmod +x`, verified the
  SHA-256 above; `file` reports an x86-64 ELF executable.
- First launch attempt failed because `/tmp` was a 512 MB tmpfs and
  extract-and-run filled it. Setting `TMPDIR` to a disk-backed directory
  fixed it.
- Working launch command:

```bash
mkdir -p ~/hermes-test-home/tmp
timeout 75 xvfb-run -a -s '-screen 0 1280x800x24' \
  env HOME=~/hermes-test-home TMPDIR=~/hermes-test-home/tmp \
  ./images/HermesBundled-1.0.8-linux-x86_64.AppImage \
  --appimage-extract-and-run --no-sandbox --disable-gpu
```

- Result: the app started and kept running until the 75-second timeout
  stopped it (exit code 124 from `timeout`, i.e. it did not crash). The log
  printed `[hermes] install stamp: a6a705983d77 (v1.0.8) from ci`, and the
  app created `~/.config/Hermes/` (here under the test `HOME`), including
  `desktop-installation.json` and `desktop-run-state.json`.
- D-Bus errors in the log (`Failed to connect to socket
  /run/dbus/system_bus_socket`) are expected on a headless machine without
  D-Bus and did not stop the app.
- `--no-sandbox` and `--disable-gpu` were only needed for this root,
  headless container test. On a normal desktop, launch without them.
- The ARM64 build was not launched on this x86_64 host; it was verified by
  size, SHA-256, and `file` reporting an ARM `aarch64` ELF executable.

## If Git LFS is unavailable

Each AppImage is about 0.9–1.0 GB, above GitHub's 100 MiB limit for normal
Git files, which is why this branch uses Git LFS. If LFS cannot be used,
split a tar archive into parts under the limit and reassemble it like this:

```bash
# Create parts (maintainer side)
tar -cf - -C images HermesBundled-1.0.8-linux-x86_64.AppImage \
  | split -b 95M - HermesBundled-1.0.8-linux-x86_64.tar.part-

# Reassemble (reader side), then verify with sha256sum as in step 3
cat HermesBundled-1.0.8-linux-x86_64.tar.part-* | tar -xf -
chmod +x HermesBundled-1.0.8-linux-x86_64.AppImage
```

> Note: Git LFS push was unavailable for this branch, so the
> AppImages are stored as split tar parts in `images/`
> (`*.tar.part-*`, each under 95 MiB). Reassemble the build for
> your architecture, then verify it with the SHA-256 sums above:
>
> ```bash
> cat images/HermesBundled-1.0.8-linux-x86_64.tar.part-* | tar -xf -
> # or: cat images/HermesBundled-1.0.8-linux-arm64.tar.part-* | tar -xf -
> chmod +x HermesBundled-1.0.8-linux-*.AppImage
> ```
