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

ベース: [LocalSend v1.18.2](https://github.com/localsend/localsend/releases/tag/v1.18.2) · [`af0416be`](https://github.com/localsend/localsend/commit/af0416be50770a97760f7070684bc667b759a15c) · 2026-08-21。上流の更新は手動で確認・統合し、自動インストールしません。

[上流の他言語版](support/readme/)は元の LocalSend について説明しています。

## ライセンス

[Apache License 2.0](LICENSE)。[上流の LocalSend](https://github.com/localsend/localsend) とその通知も参照してください。
