# X-LocalSend for macOS

This fork adds one timestamped folder per received file batch, a private JSON receipt, and an option to open the folder on completion. It incorporates LocalSend 1.19.0. It uses a separate app identity and does not import or replace LocalSend's settings, certificates, history, or files. The Android sender does not need a custom build.

## Upstream baseline

- Source: [localsend/localsend](https://github.com/localsend/localsend); this repository is a public fork.
- Fork baseline: LocalSend `v1.18.2`, commit [`af0416be50770a97760f7070684bc667b759a15c`](https://github.com/localsend/localsend/commit/af0416be50770a97760f7070684bc667b759a15c), dated 2026-08-21. Fork-specific development started on 2026-11-04 (Asia/Taipei).
- Current upstream: LocalSend `v1.19.0` and subsequent commit [`44f48f18a5503c43873570ff489d27ff1983e198`](https://github.com/localsend/localsend/commit/44f48f18a5503c43873570ff489d27ff1983e198), dated 2026-11-24 (Asia/Taipei). Later upstream changes are not included automatically.

## Why this fork exists

The upstream app did not provide this macOS receiving workflow: keep each batch's files directly in its own timestamped folder, retain a separate receipt, open the completed folder, and keep the receiver available in the background. X-LocalSend adds these behaviors while retaining LocalSend interoperability. It has a separate app identity and installation; do not replace it with the upstream Homebrew cask.

## Optional upstream review

There is no automatic upstream pull, build, or installation. Periodically, or when a security issue matters, a maintainer may review upstream releases and decide whether an update is worthwhile. Skipping or deferring an update is valid; the installed version then retains any unfixed vulnerabilities.

1. Preserve the current fork, installed app, settings, receipts, and rollback copy. In a separate branch or worktree, fetch from the configured official `upstream` (`https://github.com/localsend/localsend.git`); `origin` identifies the fork (`https://github.com/codingEzio/X-LocalSend.git`). Then inspect the selected release, commit history, changes, dependency and lockfile changes, build scripts, and security advisories. A release tag or successful CI alone does not prove safety.
2. Decide whether to adopt that specific upstream revision. Review suspicious or unexplained changes before executing upstream code or fetching build dependencies. A review reduces supply-chain risk; it cannot eliminate it.
3. Integrate upstream into the isolated candidate and reapply or adapt the fork changes. AI may assist, but a maintainer reviews the resulting diff and verifies the intended behavior. Record the upstream revision, fork revision, decisions, and unresolved risks.
4. Build using the pinned tools and lockfiles for the candidate. Run relevant checks for the changed paths and verify receiving, discovery, supervision, and rollback at the appropriate scope. A build alone does not prove device interoperability.
5. Install only after the candidate is reviewed and installation is authorized. Keep the previous app and its data for rollback; do not automatically deploy or replace the working receiver.

## Build

Build host: Apple Silicon macOS, Xcode, CocoaPods 1.17.0, Rust toolchain 1.97.1, Flutter 3.41.9 at commit `00b0c91f06209d9e4a41f71b7a512d6eb3b9c694`, Python 3 and git. Network access is needed to fetch dependencies. The build has been checked on macOS 27.2 and Xcode 27.2. The Flutter checkout must already exist. `rustup` must have toolchain 1.97.1. Pub, Cargo and CocoaPods dependencies use the repository lockfiles. Xcode/macOS versions can affect linking; this is a functional rebuild, not a bit-identical build guarantee.

```sh
FLUTTER_ROOT=/path/to/flutter support/xlocalsend/build.sh
```

The script checks the Flutter revision and CocoaPods version, selects Rust 1.97.1, runs analysis, builds and signs the app locally with ad hoc signatures, and verifies it. It does not install or start anything. `XLOCALSEND_RUST_TARGET` optionally selects a separate Rust build directory; the default is `app/build/xlocalsend-rust`. Ad hoc signatures are not notarization.

## Install and configure

```sh
python3 support/xlocalsend/xlocalsend.py install --port 53317 --alias X-LocalSend
open "$HOME/Applications/X-LocalSend.app"
```

In Settings, select the desired receiving folder with the system folder picker, then quit the app. The picker grants the sandbox access and stores a security-scoped bookmark. Complete setup with the exact selected folder:

```sh
python3 support/xlocalsend/xlocalsend.py configure --root "$HOME/Documents" --port 53317
python3 support/xlocalsend/xlocalsend.py start
python3 support/xlocalsend/xlocalsend.py status
```

Install uses `~/Applications/X-LocalSend.app` and `~/Library/Application Support/X-LocalSend/`. The LaunchAgent is installed only when the configured service is started, so an unfinished setup will not launch at login. It refuses to overwrite an existing app, support directory or service; it is for a fresh installation. For an existing installation, stop the service, quit the app, rebuild, and run `python3 support/xlocalsend/xlocalsend.py update`; the previous signed bundle is retained beside the app as a rollback copy. Existing settings and received files are never removed. If installation fails partway, inspect these paths before recovery. `--app` chooses a different app path; `--port` accepts 1–65535 and sets the HTTP receiving port; macOS multicast discovery and fallback subnet scanning use the standard LocalSend port 53317 so default peers can find it. Favorites retain their saved peer ports. `--alias` sets the advertised name. Configure preserves other native preferences. Changing the receiving root requires selecting it again in the app before re-running configure.

Quick Save accepts file requests automatically from senders on the local network; choose a trusted network. The supervisor starts the app in the menu bar at GUI login and restarts it there after it exits. It checks that the receiver is listening and confirms that the app is hidden. It cannot bypass sleep, logout, firewall or network isolation. The start command refuses a listener owned by another process and reports an error if its receiver is not ready within the configured timeout. A launchd job being loaded alone is not proof of a working receiver.

```sh
python3 support/xlocalsend/xlocalsend.py stop
```

Stop unloads the supervisor until the next login but leaves the app running; quit the app separately if desired. Do not start two receivers on the same port. Logs are in the X-LocalSend Application Support directory. The batch receipts are in the app's sandbox Application Support `BatchReceipts` directory. A `receiving` receipt is not confirmation of completion; inspect error entries in completed receipts. Retrying or cancelling uses LocalSend's native behavior; interrupted transfers are not cross-session resumable.

## Verify

First run the isolated CLI safety checks with `python3 support/xlocalsend/test_cli.py`. With the configured receiver running, OpenSSL and Python 3 installed:

```sh
python3 support/xlocalsend/verify.py --port 53317 --root "$HOME/Documents" --output /tmp/xlocalsend-verification.json
```

This sends 35 synthetic files in one batch and one in another, rejects concurrent offers, and then sends two more batches immediately one after the other. It reads receipts and compares all 38 saved files byte-for-byte. It creates real synthetic test files in the configured receiving directory and opens Finder. It does not test Android discovery, sleep, or a different device. Retain or remove the test batches according to your own policy.

Upstream LocalSend is distributed under the Apache License 2.0; see the repository LICENSE and upstream notices. This fork is independent of the upstream project.
