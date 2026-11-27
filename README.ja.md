# X-LocalSend

[English](README.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [日本語](README.ja.md) · [한국어](README.ko.md)

[LocalSend](https://github.com/localsend/localsend) の公開フォークです。macOS のファイル受信フローをカスタマイズしています。他の端末では標準の LocalSend を使えます。

## 変更点

- 受信したバッチごとに日時付きフォルダを作成し、受信記録を別に保存します。
- 受信完了時にフォルダを開くか選べます。
- ログイン時に起動する監視プロセスで受信アプリをバックグラウンドで維持します。

## はじめに

[macOS ガイド](support/xlocalsend/README.md)（英語）に従って受信アプリをビルド、インストール、設定、検証してください。Apple Silicon、Xcode、Flutter、Rust、CocoaPods が必要です。ここではリリースバイナリを提供していません。クイック保存はローカルネットワークからの要求を自動承認するため、信頼できるネットワークで使用してください。

## 上流

ベース: [LocalSend v1.19.0](https://github.com/localsend/localsend/releases/tag/v1.19.0) · [`44f48f18`](https://github.com/localsend/localsend/commit/44f48f18a5503c43873570ff489d27ff1983e198) · 2026-11-24。上流の更新は手動で確認・統合し、自動インストールしません。


## ライセンス

[Apache License 2.0](LICENSE)。[上流の LocalSend](https://github.com/localsend/localsend) とその通知も参照してください。
