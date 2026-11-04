# X-LocalSend

[English](README.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [日本語](README.ja.md) · [한국어](README.ko.md)

[LocalSend](https://github.com/localsend/localsend) 的公开 fork，为 macOS 定制文件接收流程。其他设备可使用标准版 LocalSend。

## 改动

- 每批接收的文件存入独立的时间戳文件夹，并单独保存接收记录。
- 可在接收完成后打开文件夹。
- 通过登录时启动的守护程序，让接收端在后台运行。

## 开始使用

按照 [macOS 指南](support/xlocalsend/README.md)（英文）构建、安装、配置并验证接收端。需要 Apple Silicon、Xcode、Flutter、Rust 和 CocoaPods；这里未提供发行版二进制文件。快速保存会自动接受局域网请求，请使用可信网络。

## 上游

基于 [LocalSend v1.18.2](https://github.com/localsend/localsend/releases/tag/v1.18.2) · [`af0416be`](https://github.com/localsend/localsend/commit/af0416be50770a97760f7070684bc667b759a15c) · 2026-08-21。上游更新须人工审查和整合，不会自动安装。

[上游其他语言版本](support/readme/)介绍的是原版 LocalSend。

## 许可证

[Apache License 2.0](LICENSE)。另见 [LocalSend 上游](https://github.com/localsend/localsend)及其声明。
