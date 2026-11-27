import 'dart:convert';
import 'dart:io';

import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:localsend_app/model/state/server/receive_session_state.dart';
import 'package:localsend_app/model/state/server/receiving_file.dart';
import 'package:localsend_app/util/native/receive_batch.dart';
import 'package:localsend_isolates/model/device.dart';
import 'package:localsend_isolates/model/dto/file_dto.dart';
import 'package:localsend_isolates/model/file_type.dart';
import 'package:localsend_isolates/model/session_status.dart';

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  test('separate batches retain their own completed receipts', () async {
    final temp = await Directory.systemTemp.createTemp('xlocalsend-batch-test-');
    addTearDown(() => temp.delete(recursive: true));
    final support = Directory('${temp.path}/support')..createSync();
    final destination = Directory('${temp.path}/received')..createSync();
    await File('${support.path}/receive.json').writeAsString(jsonEncode({'outputRoot': destination.path, 'openOnComplete': false}));
    const channel = MethodChannel('plugins.flutter.io/path_provider');
    final messenger = TestDefaultBinaryMessengerBinding.instance.defaultBinaryMessenger;
    messenger.setMockMethodCallHandler(channel, (call) async => support.path);
    addTearDown(() => messenger.setMockMethodCallHandler(channel, null));

    final first = await createReceiveBatch('first', destination.path);
    final second = await createReceiveBatch('second', destination.path);
    expect(first, isNot(second));
    expect(Directory(first).existsSync(), isTrue);
    expect(Directory(second).existsSync(), isTrue);

    const file = FileDto(id: 'file', fileName: 'sample.txt', size: 3, fileType: FileType.text, hash: null, preview: null, metadata: null);
    final session = ReceiveSessionState(
      sessionId: 'first',
      status: SessionStatus.finished,
      sender: Device.empty,
      senderAlias: 'test',
      files: {
        'file': ReceivingFile(
          file: file,
          token: null,
          desiredName: file.fileName,
          path: '$first/sample.txt',
          savedToGallery: false,
          errorMessage: null,
        ),
      },
      startTime: null,
      endTime: null,
      destinationDirectory: first,
      cacheDirectory: temp.path,
      saveToGallery: false,
      createdDirectories: {},
    );
    await finishReceiveBatch(session, false);
    final firstReceipt = jsonDecode(await File('${support.path}/BatchReceipts/first.json').readAsString());
    final secondReceipt = jsonDecode(await File('${support.path}/BatchReceipts/second.json').readAsString());
    expect(firstReceipt['state'], 'complete');
    expect(firstReceipt['directory'], first);
    expect(firstReceipt['files'][0]['path'], '$first/sample.txt');
    expect(secondReceipt['state'], 'receiving');
    expect(secondReceipt['directory'], second);
  }, skip: !Platform.isMacOS);
}
