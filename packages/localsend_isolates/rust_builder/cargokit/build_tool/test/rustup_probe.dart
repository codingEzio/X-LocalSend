import 'package:build_tool/src/rustup.dart';
import 'package:build_tool/src/util.dart';

void main() {
  final calls = <String>[];
  testRunCommandOverride = (a) {
    calls.add(a.arguments.join(' '));
    if (a.arguments.join(' ') == 'toolchain list') {
      return TestRunCommandResult(
          stdout:
              'stable-aarch64-apple-darwin (default)\n1.97.1-aarch64-apple-darwin\ncustom-name\n');
    }
    if (a.arguments.take(2).join(' ') == 'target list') {
      return TestRunCommandResult(stdout: 'aarch64-apple-darwin\n');
    }
    throw StateError('Unexpected command: ${a.arguments}');
  };
  final installed = Rustup().installedTargets('1.97.1');
  if (installed == null || !installed.contains('aarch64-apple-darwin')) {
    throw StateError('Installed pinned toolchain was not recognized');
  }
  if (calls.any((call) =>
      call.startsWith('toolchain install') || call.startsWith('target add'))) {
    throw StateError('Unexpected install request');
  }
  print('Pinned installed toolchain detected without install');
}
