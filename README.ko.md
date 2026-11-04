# X-LocalSend

[English](README.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [日本語](README.ja.md) · [한국어](README.ko.md)

[LocalSend](https://github.com/localsend/localsend)의 공개 포크로, macOS 파일 수신 과정을 사용자화했습니다. 다른 기기에서는 일반 LocalSend를 사용할 수 있습니다.

## 변경 사항

- 수신 배치마다 시간 정보가 포함된 폴더를 만들고 수신 기록을 별도로 저장합니다.
- 수신이 끝나면 폴더를 열도록 선택할 수 있습니다.
- 로그인 시 시작되는 감독 프로세스로 수신 앱을 백그라운드에서 유지합니다.

## 시작하기

[macOS 안내서](support/xlocalsend/README.md)(영어)에 따라 수신 앱을 빌드, 설치, 설정하고 검증하세요. Apple Silicon, Xcode, Flutter, Rust, CocoaPods가 필요하며, 여기서는 릴리스 바이너리를 제공하지 않습니다. 빠른 저장은 로컬 네트워크의 요청을 자동으로 수락하므로 신뢰할 수 있는 네트워크에서 사용하세요.

## 업스트림

기반 버전: [LocalSend v1.18.2](https://github.com/localsend/localsend/releases/tag/v1.18.2) · [`af0416be`](https://github.com/localsend/localsend/commit/af0416be50770a97760f7070684bc667b759a15c) · 2026-08-21. 업스트림 업데이트는 수동으로 검토하고 통합하며 자동 설치하지 않습니다.

[업스트림의 다른 언어 문서](support/readme/)는 원본 LocalSend를 설명합니다.

## 라이선스

[Apache License 2.0](LICENSE). [업스트림 LocalSend](https://github.com/localsend/localsend)와 해당 고지도 참조하세요.
