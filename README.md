# X-LocalSend

[English](README.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [日本語](README.ja.md) · [한국어](README.ko.md)

A public fork of [LocalSend](https://github.com/localsend/localsend) with a custom macOS receiving workflow. Other devices can use standard LocalSend.

## What changes

- Save each received batch in its own timestamped folder, with a separate receipt.
- Optionally open the folder when the batch completes.
- Keep the receiver running in the background with a login supervisor.

## Get started

Build, install, configure and verify the macOS receiver using the [macOS guide](support/xlocalsend/README.md) (English). It requires Apple Silicon, Xcode, Flutter, Rust and CocoaPods; no release binary is provided here. Quick Save automatically accepts requests on the local network, so use a trusted network.

## Upstream

Based on [LocalSend v1.18.2](https://github.com/localsend/localsend/releases/tag/v1.18.2) · [`af0416be`](https://github.com/localsend/localsend/commit/af0416be50770a97760f7070684bc667b759a15c) · 2026-08-21. Upstream updates are reviewed and integrated manually; they are not installed automatically.

[Other upstream translations](support/readme/) describe the original LocalSend app.

## License

[Apache License 2.0](LICENSE). See [upstream LocalSend](https://github.com/localsend/localsend) and its notices.
