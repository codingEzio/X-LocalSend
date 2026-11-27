# X-LocalSend

[English](README.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [日本語](README.ja.md) · [한국어](README.ko.md)

[LocalSend](https://github.com/localsend/localsend) 的公開 fork，為 macOS 客製檔案接收流程。其他裝置可使用標準版 LocalSend。

## 改動

- 每批接收的檔案存入獨立的時間戳記資料夾，並另存接收紀錄。
- 可在接收完成後開啟資料夾。
- 透過登入時啟動的守護程式，讓接收端在背景運作。

## 開始使用

依照 [macOS 指南](support/xlocalsend/README.md)（英文）建置、安裝、設定並驗證接收端。需要 Apple Silicon、Xcode、Flutter、Rust 和 CocoaPods；此處未提供發行版執行檔。快速儲存會自動接受區域網路請求，請使用可信任的網路。

## 上游

基於 [LocalSend v1.19.0](https://github.com/localsend/localsend/releases/tag/v1.19.0) · [`44f48f18`](https://github.com/localsend/localsend/commit/44f48f18a5503c43873570ff489d27ff1983e198) · 2026-11-24。上游更新須人工審查與整合，不會自動安裝。


## 授權

[Apache License 2.0](LICENSE)。另見 [LocalSend 上游](https://github.com/localsend/localsend)及其聲明。
