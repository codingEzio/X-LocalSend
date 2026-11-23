// GUI-session supervisor. Idle work is event-driven; readiness probes are bounded.
import AppKit
import Foundation

struct Config: Decodable {
    let bundleId: String
    let appPath: String
    let port: Int
    let restartDelaySeconds: Int
    let maxRestartDelaySeconds: Int
    let readinessTimeoutSeconds: Int
}
guard CommandLine.arguments.count == 2 else { fatalError("Usage: localsend_guard <receive.json>") }
let policy = try JSONDecoder().decode(Config.self, from: Data(contentsOf: URL(fileURLWithPath: CommandLine.arguments[1])))
precondition((1...65535).contains(policy.port) && policy.restartDelaySeconds > 0 && policy.maxRestartDelaySeconds >= policy.restartDelaySeconds && policy.readinessTimeoutSeconds > 0)
let bundleID = policy.bundleId
let appURL = URL(fileURLWithPath: policy.appPath)
let workspace = NSWorkspace.shared
var pending: DispatchWorkItem?
var readiness: DispatchSourceTimer?
var failures = 0
func log(_ message: String) { print("\(ISO8601DateFormatter().string(from: Date())) \(message)"); fflush(stdout) }
func checkReady(_ app: NSRunningApplication) {
    readiness?.cancel()
    var attempts = 0
    let timer = DispatchSource.makeTimerSource(queue: .main)
    readiness = timer
    timer.schedule(deadline: .now(), repeating: 1)
    timer.setEventHandler {
        attempts += 1
        if app.isTerminated { timer.cancel(); return }
        let probe = Process()
        probe.executableURL = URL(fileURLWithPath: "/usr/sbin/lsof")
        probe.arguments = ["-a", "-p", String(app.processIdentifier), "-iTCP:\(policy.port)", "-sTCP:LISTEN", "-t"]
        probe.standardOutput = FileHandle.nullDevice; probe.standardError = FileHandle.nullDevice
        do { try probe.run(); probe.waitUntilExit() } catch { log("ERROR readiness probe: \(error)"); timer.cancel(); return }
        if probe.terminationStatus == 0 {
            if !app.isHidden { _ = app.hide() }
            if app.isHidden {
                failures = 0
                log("receiver ready, hidden, pid=\(app.processIdentifier)")
                timer.cancel()
            } else if attempts >= policy.readinessTimeoutSeconds {
                log("ERROR receiver listening but hidden state was not confirmed")
                timer.cancel()
            }
        } else if attempts >= policy.readinessTimeoutSeconds {
            log("ERROR no listener after \(policy.readinessTimeoutSeconds) checks; app retained for diagnosis")
            timer.cancel()
        }
    }
    timer.resume()
}
func launch() {
    pending?.cancel()
    if let app = NSRunningApplication.runningApplications(withBundleIdentifier: bundleID).first {
        checkReady(app); return
    }
    let config = NSWorkspace.OpenConfiguration()
    config.activates = false
    // Let Flutter initialize normally while taking its startup-to-tray path.
    config.hides = false
    config.arguments = ["--hidden"]
    workspace.openApplication(at: appURL, configuration: config) { app, error in
        DispatchQueue.main.async {
            if let app { log("launch accepted pid=\(app.processIdentifier)"); checkReady(app) }
            else { log("ERROR launch failed: \(String(describing: error))"); scheduleLaunch() }
        }
    }
}
func scheduleLaunch() {
    failures += 1
    let delay = min(policy.maxRestartDelaySeconds, policy.restartDelaySeconds * failures)
    let work = DispatchWorkItem { launch() }
    pending = work
    DispatchQueue.main.asyncAfter(deadline: .now() + .seconds(delay), execute: work)
    log("restart scheduled in \(delay)s")
}
let observer = workspace.notificationCenter.addObserver(forName: NSWorkspace.didTerminateApplicationNotification, object: nil, queue: .main) { notification in
    guard let app = notification.userInfo?[NSWorkspace.applicationUserInfoKey] as? NSRunningApplication,
          app.bundleIdentifier == bundleID else { return }
    log("receiver exited; restarting")
    scheduleLaunch()
}
launch()
RunLoop.main.run()
