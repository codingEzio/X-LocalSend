#!/usr/bin/env python3
"""Synthetic Mac-only E2E. Creates four small batches; never reads source content."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import re
import ssl
import shutil
import subprocess
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid

parser = argparse.ArgumentParser()
parser.add_argument('--root', type=Path, default=Path.home() / 'Documents')
parser.add_argument('--output', type=Path, required=True)
parser.add_argument('--port', type=int, default=53317)
parser.add_argument('--receipts', type=Path, default=Path.home() / 'Library/Containers/org.xlocalsend.app/Data/Library/Application Support/org.xlocalsend.app/BatchReceipts')
args = parser.parse_args()
base = f'https://127.0.0.1:{args.port}/api/localsend/v2/'
results = []

with tempfile.TemporaryDirectory(prefix='delete_after_use_localsend_') as temp:
    cert, key = Path(temp) / 'client.crt', Path(temp) / 'client.key'
    openssl = shutil.which('openssl')
    assert openssl and subprocess.check_output([openssl, 'version']).startswith(b'OpenSSL '), 'Homebrew OpenSSL is required for the v3 test certificate'
    subprocess.run([openssl, 'req', '-x509', '-sha256', '-newkey', 'rsa:2048', '-nodes', '-keyout', str(key), '-out', str(cert), '-days', '1', '-subj', '/CN=XLocalSend-Synthetic-Loopback'], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    context = ssl._create_unverified_context()
    context.load_cert_chain(cert, key)
    http = urllib.request.build_opener(urllib.request.ProxyHandler({}), urllib.request.HTTPSHandler(context=context))

    def request(route, data, content_type='application/json'):
        req = urllib.request.Request(base + route, data=data, headers={'Content-Type': content_type})
        with http.open(req, timeout=15) as response:
            return response.status, response.read()

    def prepare(files):
        info = {'alias': 'XLocalSend Synthetic Loopback', 'version': '2.2', 'deviceType': 'desktop', 'fingerprint': 'synthetic', 'port': 53318, 'protocol': 'https', 'download': False}
        payload = {'info': info, 'files': {fid: {'id': fid, 'fileName': name, 'size': len(data), 'fileType': mime, 'sha256': hashlib.sha256(data).hexdigest()} for fid, (name, data, mime) in files.items()}}
        status, data = request('prepare-upload', json.dumps(payload).encode())
        assert status == 200
        return json.loads(data)

    for count in [35, 1]:
        # A valid 1x1 PNG proves the image-receive path. Other files are tiny text.
        png = base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+aT1sAAAAASUVORK5CYII=')
        files = {str(uuid.uuid4()): ('delete_after_use_loopback.png', png, 'image/png')}
        for i in range(count - 1):
            files[str(uuid.uuid4())] = (f'delete_after_use_nested/file_{i:02d}.txt', f'synthetic loopback file {i}\n'.encode(), 'text/plain')
        session = prepare(files)
        # The active protocol session must reject a concurrent offer.
        try:
            prepare(files)
            raise AssertionError('Concurrent offer was accepted')
        except urllib.error.HTTPError as error:
            assert error.code == 409, error.code
        for fid, (_, data, _) in files.items():
            query = urllib.parse.urlencode({'sessionId': session['sessionId'], 'fileId': fid, 'token': session['files'][fid]})
            assert request('upload?' + query, data, 'application/octet-stream')[0] == 200
        deadline = time.monotonic() + 20
        receipt = None
        while time.monotonic() < deadline:
            try:
                candidate = json.loads((args.receipts / (session['sessionId'] + '.json')).read_text())
                if candidate.get('state') == 'complete':
                    receipt = candidate
                    folder = Path(candidate['directory']).resolve()
                    if folder.parent != args.root.expanduser().resolve():
                        raise AssertionError(f'Receipt outside requested root: {folder}')
                    break
            except (OSError, ValueError):
                pass
            time.sleep(0.1)  # Bounded wait for the observable completion receipt.
        assert receipt, 'No completed batch receipt within 20 seconds'
        assert re.fullmatch(r'LocalSend_\d{8}at\d{6}id\d{4}', folder.name), folder.name
        assert len(receipt['files']) == count
        assert not (folder / 'files').exists(), 'Unexpected files subdirectory'
        assert not (folder / 'receipt.json').exists(), 'Receipt leaked into received content'
        for fid, (name, data, _) in files.items():
            actual = folder / name
            assert actual.read_bytes() == data, actual
            entry = next(item for item in receipt['files'] if item['id'] == fid)
            assert Path(entry['path']) == actual and not entry['error']
        results.append({'sessionId': session['sessionId'], 'folder': str(folder), 'count': count, 'allBytesVerified': True, 'concurrentOfferStatus': 409})


    # Start the next batch as soon as the previous upload returns, without
    # waiting for its receipt. This exercises overlapping completion work.
    immediate = []
    for n in range(2):
        fid = str(uuid.uuid4())
        name, data = f'delete_after_use_immediate_{n}.txt', f'immediate batch {n}\n'.encode()
        files = {fid: (name, data, 'text/plain')}
        deadline = time.monotonic() + 5
        while True:
            try:
                session = prepare(files)
                break
            except urllib.error.HTTPError as error:
                if error.code != 409 or time.monotonic() >= deadline:
                    raise
                time.sleep(0.05)  # Wait only while the server reports busy.
        query = urllib.parse.urlencode({'sessionId': session['sessionId'], 'fileId': fid, 'token': session['files'][fid]})
        assert request('upload?' + query, data, 'application/octet-stream')[0] == 200
        immediate.append((session['sessionId'], name, data))
    for session_id, name, data in immediate:
        deadline = time.monotonic() + 20
        while time.monotonic() < deadline:
            try:
                receipt = json.loads((args.receipts / (session_id + '.json')).read_text())
                if receipt.get('state') == 'complete':
                    break
            except (OSError, ValueError):
                pass
            time.sleep(0.05)
        else:
            raise AssertionError(f'No complete receipt for immediate batch {session_id}')
        folder = Path(receipt['directory']).resolve()
        assert folder.parent == args.root.expanduser().resolve()
        assert (folder / name).read_bytes() == data
        assert len(receipt['files']) == 1 and not receipt['files'][0]['error']
        results.append({'sessionId': session_id, 'folder': str(folder), 'count': 1, 'allBytesVerified': True, 'immediate': True})

assert len({result['folder'] for result in results}) == len(results)
args.output.parent.mkdir(parents=True, exist_ok=True)
args.output.write_text(json.dumps({'scope': 'Mac loopback only; synthetic fixtures', 'batches': results}, indent=2) + '\n')
print(json.dumps({'passed': True, 'filesVerified': 38, 'batchCount': 4, 'evidence': str(args.output)}))
