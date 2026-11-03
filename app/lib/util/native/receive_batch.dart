// Local-only LocalSend customization. One directory per protocol session.
import 'dart:convert';
import 'dart:io';

import 'package:localsend_app/model/state/server/receive_session_state.dart';
import 'package:localsend_app/util/native/open_folder.dart';
import 'package:path_provider/path_provider.dart';

Future<Map<String, dynamic>> _config() async {
  final support = await getApplicationSupportDirectory();
  return jsonDecode(await File('${support.path}/receive.json').readAsString()) as Map<String, dynamic>;
}

Future<String> createReceiveBatch(String sessionId, String fallback) async {
  if (!Platform.isMacOS) return fallback;
  final config = await _config();
  var root = config['outputRoot'] as String;
  if (!root.startsWith('/')) throw const FormatException('outputRoot must be absolute');
  await Directory(root).create(recursive: true);
  final now = DateTime.now();
  String pad(int n, [int width = 2]) => n.toString().padLeft(width, '0');
  final stamp = '${pad(now.year, 4)}${pad(now.month)}${pad(now.day)}at${pad(now.hour)}${pad(now.minute)}${pad(now.second)}';
  for (var id = 1; id <= 9999; id++) {
    final batch = '$root/LocalSend_${stamp}id${pad(id, 4)}';
    // The native server permits one active receive session: this is the sole writer.
    if (await Directory(batch).exists()) continue;
    await Directory(batch).create();
    await _writeReceipt(batch, {'sessionId': sessionId, 'state': 'receiving', 'createdAt': now.toIso8601String()});
    return batch;
  }
  throw const FileSystemException('All 9999 batch IDs used for this second');
}

Future<void> _writeReceipt(String batch, Map<String, dynamic> receipt) async {
  final support = await getApplicationSupportDirectory();
  final receipts = Directory('${support.path}/BatchReceipts');
  await receipts.create(recursive: true);
  final file = File('${receipts.path}/${receipt['sessionId']}.json');
  final temp = File('${file.path}.tmp');
  await temp.writeAsString('${const JsonEncoder.withIndent('  ').convert({...receipt, 'directory': batch})}\n', flush: true);
  await temp.rename(file.path);
}

Future<void> finishReceiveBatch(ReceiveSessionState session, bool hasError) async {
  if (!Platform.isMacOS || session.message != null) return;
  final config = await _config();
  final batch = session.destinationDirectory;
  await _writeReceipt(batch, {
    'sessionId': session.sessionId,
    'state': hasError ? 'finishedWithErrors' : 'complete',
    'senderAlias': session.senderAlias,
    'finishedAt': DateTime.now().toIso8601String(),
    'files': [
      for (final entry in session.files.entries)
        {
          'id': entry.key,
          'name': entry.value.file.fileName,
          'expectedSize': entry.value.file.size,
          'path': entry.value.path,
          'error': entry.value.errorMessage,
        },
    ],
  });
  if (config['openOnComplete'] == true) {
    await openFolder(folderPath: session.destinationDirectory);
  }
}
