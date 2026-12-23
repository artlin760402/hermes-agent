# Hermes Agent source code (tar split)

This `source-tar` branch contains **no checked-in source tree**. It
holds the source code of the `main` branch as a split tar.gz archive
in `source/`, for readers who want the code as downloadable parts.

Source code lives on the `main` branch of
[artlin760402/hermes-agent](https://github.com/artlin760402/hermes-agent)
(fork of [NousResearch/hermes-agent](https://github.com/NousResearch/hermes-agent)).

## Snapshot

- Source branch: `main`
- Source commit: `c3800547dd4b8cef4eb73fe68ea2e60e6210e39b`
- Archive: `hermes-agent-source.tar.gz` (117821933 bytes)
- SHA-256: `51d60e7be9e4a36bba58c9b0965161466ec4bbe958ec2b6ebef5ddd569b81a48`
- Parts: `source/hermes-agent-source.tar.gz.part-*`, split at 40 MiB
- The archive contains a top-level `hermes-agent/` folder with the
  full folder structure of the source tree.

## Reassemble and extract

```bash
git clone --branch source-tar --single-branch https://github.com/artlin760402/hermes-agent.git hermes-source-tar
cd hermes-source-tar
cat source/hermes-agent-source.tar.gz.part-* > hermes-agent-source.tar.gz
sha256sum hermes-agent-source.tar.gz
# 51d60e7be9e4a36bba58c9b0965161466ec4bbe958ec2b6ebef5ddd569b81a48
tar -xzf hermes-agent-source.tar.gz
ls hermes-agent/
```

Extracting restores the complete `hermes-agent/` folder structure
exactly as in the source commit above.
