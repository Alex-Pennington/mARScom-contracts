"""An independent client of the mARScom core API, as its acceptance test (mARScom-contracts#3, audit claim 3.2).

Claim 3.2: the screen talks only to the core API, and another interface could use the same API. This client is that
other interface. It knows the core only from the contract text:

- v1/interfaces.json, profile operator: the transport (loopback TCP, one JSON object per line);
- v1/core-api.json: every command, its class (read or change), change_when, declared requests and declared replies,
  and the rules of its doc for reading a reply;
- the prose that core-api.json's doc names for fields it does not declare yet (mARScom-apps docs/api.md). Each such
  field is in PROSE_FIELDS below with its section, so that the gap stays visible.

It imports only the Python standard library and reads no source of mARScom-apps or mARScom-web.

It runs only against a core it starts itself: appliance-core with --loopback-pair, two stations wired back to back in
one process, no modem and no radio. It gives the operator's y itself, to that pair only. It never talks to a station.

Environment:
  GALE_REHEARSE_CORE or PNA_CORE_BIN   the appliance-core binary of the candidate (required)
  GALE_CLIENT_SERVICES_DIR             directory of synthetic fixture tables (default: contract/services beside this file)
  MARSCOM_CONTRACT_DIR                 the contract files (default: contract/ beside this file, else ../v1)

A missing core or service directory is a failure, never a skip. Any reply outside the contract is a failure.
"""
import contextlib
import json
import os
import secrets
import shutil
import socket
import subprocess
import tempfile
import time
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent

# Request fields this client sends that core-api.json does not declare yet, and where the contract's prose gives them.
PROSE_FIELDS = {
    ('emcon', 'on'): 'mARScom-apps docs/api.md, emcon',
    ('emcon', 'prepare_id'): 'mARScom-apps docs/api.md, emcon (a release has two steps)',
    ('emcon', 'confirm'): 'mARScom-apps docs/api.md, emcon',
    ('net_open', 'name'): 'mARScom-apps docs/api.md, Nets',
    ('net_open', 'roster'): 'mARScom-apps docs/api.md, The station book / Nets',
    ('get', 'id'): 'mARScom-apps docs/api.md, list, get',
}

PAIR_ID = 'TEST-' + secrets.token_hex(3).upper()
STATIONS = (PAIR_ID + 'A', PAIR_ID + 'B')
CALL_TIMEOUT_S = 15
START_TIMEOUT_S = 30
ARRIVAL_TIMEOUT_S = 60


def contract_dir():
    default = HERE / 'contract' if (HERE / 'contract').is_dir() else HERE.parent / 'v1'
    return Path(os.environ.get('MARSCOM_CONTRACT_DIR', default))


def load_contract():
    directory = contract_dir()
    interfaces = json.loads((directory / 'interfaces.json').read_text())
    operator = interfaces['operator']
    if operator['commands'] != 'core-api.json' or 'loopback TCP 4100 JSON lines' not in operator['transports']:
        raise AssertionError('the operator profile does not declare the loopback JSON lines API')
    return json.loads((directory / operator['commands']).read_text()), interfaces


# ---- reading a reply by the rules of core-api.json's doc ----
# "A reply lists its fields; a field not listed is a contract break, and so is a required one missing. Type strings:
# string, number, bool, any, a name from types, T[] and T|null." A type with "open" allows fields it does not list.

def split_alternatives(t):
    t = t.strip()
    if t.startswith('(') and t.endswith(')') and depth_ok(t[1:-1]):
        t = t[1:-1]
    out, depth, cur = [], 0, ''
    for ch in t:
        if ch == '(':
            depth += 1
        elif ch == ')':
            depth -= 1
        if ch == '|' and depth == 0:
            out.append(cur.strip())
            cur = ''
        else:
            cur += ch
    out.append(cur.strip())
    return out


def depth_ok(s):
    depth = 0
    for ch in s:
        depth += ch == '('
        depth -= ch == ')'
        if depth < 0:
            return False
    return depth == 0


def conform(types, value, t, path):
    """The contract breaks of one value against one type string, [] when it conforms."""
    alts = split_alternatives(t)
    if len(alts) > 1:
        results = [conform(types, value, a, path) for a in alts]
        return [] if any(not r for r in results) else min(results, key=len)
    t = alts[0]
    if t.endswith('[]'):
        if not isinstance(value, list):
            return [f'{path}: not a list ({t})']
        errs = []
        for i, v in enumerate(value):
            errs += conform(types, v, t[:-2], f'{path}[{i}]')
        return errs
    if t == 'any':
        return []
    if t == 'null':
        return [] if value is None else [f'{path}: not null']
    if t == 'string':
        return [] if isinstance(value, str) else [f'{path}: not a string']
    if t == 'bool':
        return [] if isinstance(value, bool) else [f'{path}: not a bool']
    if t == 'number':
        return [] if isinstance(value, (int, float)) and not isinstance(value, bool) else [f'{path}: not a number']
    if t in types:
        return conform_object(types, value, types[t], path)
    return [f'{path}: type {t} is not in the contract']


def conform_object(types, value, spec, path):
    if not isinstance(value, dict):
        return [f'{path}: not an object']
    fields, optional = spec.get('fields', {}), set(spec.get('optional', []))
    errs = []
    for k, v in value.items():
        if k not in fields:
            if not spec.get('open'):
                errs.append(f'{path}.{k}: a field the contract does not declare')
            continue
        errs += conform(types, v, fields[k], f'{path}.{k}')
    errs += [f'{path}.{k}: required by the contract, missing' for k in fields if k not in optional and k not in value]
    return errs


def check_reply(api, cmd, reply):
    spec = api['commands'][cmd].get('reply')
    return conform_object(api['types'], reply, spec, cmd) if spec else []


def check_request(api, request, change=False):
    """Also check the fields actually sent, including change_when by presence (even a false value)."""
    cmd = request['cmd']
    spec = api['commands'][cmd]
    fields = {k: v for k, v in request.items() if k != 'cmd'}
    if spec['class'] != ('change' if change else 'read') or fields.keys() & set(spec.get('change_when', [])):
        raise AssertionError(f'{cmd}: unexpected change classification')
    declared = spec.get('request', {})
    for key in fields:
        if key not in declared.get('fields', {}) and (cmd, key) not in PROSE_FIELDS:
            raise AssertionError(f'{cmd}.{key}: undeclared request field')
    # The no-argument probes deliberately omit required fields. A real operation must supply them.
    if fields or change:
        values = {k: v for k, v in fields.items() if (cmd, k) not in PROSE_FIELDS}
        errors = conform_object(api['types'], values, declared, cmd)
        if errors:
            raise AssertionError(errors)


# No station controller, scanner or help runner is attached. Other reads here need an argument or stored data.
# A refusal outside these cases, an unknown command or a malformed refusal always fails.
MAY_REFUSE_EMPTY = {
    'ale_calls', 'audio_status', 'help_ask', 'key_status', 'scanner_plan', 'steps',
    'book_get', 'capture_audio', 'compose_form', 'form_check', 'form_get', 'form_template_get', 'get', 'get_file',
    'guide_get', 'guide_help', 'guide_page_get', 'net_status', 'parse_acp127', 'parse_traffic', 'reply_draft',
    'report', 'tape_seal', 'voice_audio',
}


# ---- the core, started here ----

def free_pair():
    """Two consecutive free loopback ports: the pair answers on P and P+1."""
    for _ in range(50):
        with socket.socket() as a, socket.socket() as b:
            a.bind(('127.0.0.1', 0))
            port = a.getsockname()[1]
            if port < 65535:
                try:
                    b.bind(('127.0.0.1', port + 1))
                    return port
                except OSError:
                    pass
    raise AssertionError('no two free consecutive loopback ports')


def stop_core(proc):
    if proc.poll() is None:
        proc.terminate()
        try:
            proc.wait(10)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()


class Line:
    """One connection: a JSON object per line, as interfaces.json's operator profile says."""

    def __init__(self, port):
        self.sock = socket.create_connection(('127.0.0.1', port), timeout=CALL_TIMEOUT_S)
        self.file = self.sock.makefile('rwb')

    def call(self, request):
        self.file.write(json.dumps(request).encode() + b'\n')
        self.file.flush()
        line = self.file.readline()
        if not line.endswith(b'\n'):
            raise AssertionError(f'{request["cmd"]}: incomplete reply')
        reply = json.loads(line)
        if not isinstance(reply, dict) or not isinstance(reply.get('ok'), bool):
            raise AssertionError(f'{request["cmd"]}: a reply without a bool ok')
        if reply.get('store_mode') != 'real':
            raise AssertionError(f'{request["cmd"]}: expected the fresh core store')
        if not reply['ok']:
            error = reply.get('error')
            if not isinstance(error, str) or not error.strip() or error.lower().startswith(('unknown cmd', 'not done:')):
                raise AssertionError(f'{request["cmd"]}: missing error, unknown command or core error')
        return reply

    def close(self):
        self.file.close()
        self.sock.close()


class CoreClient(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.api, cls.interfaces = load_contract()
        core = os.environ.get('GALE_REHEARSE_CORE') or os.environ.get('PNA_CORE_BIN')
        if not core or not Path(core).is_file() or not os.access(core, os.X_OK):
            raise AssertionError('no core: set GALE_REHEARSE_CORE (or PNA_CORE_BIN) to the candidate appliance-core')
        services = Path(os.environ.get('GALE_CLIENT_SERVICES_DIR', contract_dir() / 'services'))
        tables = list(services.glob('*.json'))
        if not tables:
            raise AssertionError(f'no service tables in {services}: set GALE_CLIENT_SERVICES_DIR')

        # Class cleanups also run on startup failure. Stop the child before removing its private home and store.
        stack = contextlib.ExitStack()
        cls.addClassCleanup(stack.close)
        work = Path(stack.enter_context(tempfile.TemporaryDirectory(prefix='core-client-')))
        copies = work / 'services'
        copies.mkdir()
        for table in tables:
            shutil.copyfile(table, copies / table.name)
        db = work / 'db'
        db.mkdir()
        port = free_pair()
        proc = subprocess.Popen(
            [str(Path(core).resolve()), '--loopback-pair', ','.join(STATIONS), '--loopback-bps', '0',
             '--api-port', str(port), '--db-dir', str(db), '--services-dir', str(copies), '--services-unlocked'],
            cwd=work, env={'HOME': str(work), 'TMPDIR': str(work), 'PATH': os.defpath},
            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        stack.callback(stop_core, proc)
        deadline = time.monotonic() + START_TIMEOUT_S
        for name, number, station in zip(('a', 'b'), (port, port + 1), STATIONS):
            while time.monotonic() < deadline:
                if proc.poll() is not None:
                    raise AssertionError(f'core stopped during startup (exit {proc.returncode})')
                try:
                    line = Line(number)
                except ConnectionRefusedError:
                    time.sleep(0.1)
                    continue
                stack.callback(line.close)
                # A port can be taken between bind and launch. Verify both fresh identities before any changes.
                status = line.call({'cmd': 'status'})
                if (not status['ok'] or status.get('station') != station or status.get('emcon') is not True
                        or status.get('store_mode') != 'real' or status.get('modem') != 'loopback'
                        or status.get('emcon_cause') != 'restart' or proc.poll() is not None):
                    raise AssertionError('expected the new loopback pair in restart EMCON')
                errors = check_reply(cls.api, 'status', status)
                if errors:
                    raise AssertionError(errors)
                setattr(cls, name, line)
                break
            else:
                raise AssertionError(f'core did not start within {START_TIMEOUT_S} s')

    def request(self, line, cmd, *, change=False, allow_refusal=False, **fields):
        request = dict(cmd=cmd, **fields)
        check_request(self.api, request, change)
        reply = line.call(request)
        if reply['ok']:
            self.assertEqual(check_reply(self.api, cmd, reply), [])
        elif not allow_refusal:
            self.fail(f'{cmd}: core refused the request')
        return reply

    def test_1_transport(self):
        """Two distinct, fresh loopback stores answer on the operator JSON lines transport."""
        self.assertEqual(self.interfaces['operator']['commands'], 'core-api.json')
        for line, station in zip((self.a, self.b), STATIONS):
            self.assertEqual(self.request(line, 'status')['station'], station)
            self.assertEqual(self.request(line, 'list')['messages'], [])

    def test_2_every_read(self):
        """Ask every read, without change_when fields. Report all failures in the sweep."""
        reads = {name for name, spec in self.api['commands'].items() if spec['class'] == 'read'}
        checked, refused = set(), set()
        for cmd in sorted(reads):
            with self.subTest(cmd=cmd):
                reply = self.request(self.a, cmd, allow_refusal=cmd in MAY_REFUSE_EMPTY)
                if not reply['ok']:
                    refused.add(cmd)
                elif 'reply' in self.api['commands'][cmd]:
                    checked.add(cmd)
        self.assertIn('status', checked)
        self.assertIn('services_list', checked)
        print(f'{len(reads)} reads, {len(refused)} structured refusals, {len(checked)} declared success replies checked')

    def test_3_guide(self):
        """Replay guide cases which need no changes to the built-in cards or screen profile."""
        data = json.loads((contract_dir() / 'guide-vectors.json').read_text())
        vectors = {v['name']: v for v in data['vectors']}
        for name in ('embedded-en', 'embedded-ste', 'not-found-ste', 'start-ste', 'generated-form-en', 'generated-form-ste'):
            with self.subTest(vector=name):
                case = vectors[name]
                reply = self.request(self.a, **case['request'])
                page, = case['expect']
                self.assertEqual(reply['page']['id'], page)
                self.assertEqual({k: reply[k] for k in case['expect'][page]}, case['expect'][page])
                if name == 'not-found-ste':
                    self.assertIs(reply['found'], False)
        refused = self.request(self.a, 'guide_get', id='MAIN', language='invalid', allow_refusal=True)
        self.assertIs(refused['ok'], False)

    def release(self):
        """The first answer must be a question, never a one-step release."""
        self.assertIs(self.request(self.a, 'status')['emcon'], True)
        ask = self.request(self.a, 'emcon', change=True, on='N')
        self.assertIs(ask['emcon'], True)
        self.assertIs(ask['released'], False)
        self.assertIsInstance(ask['prepare_id'], str)
        self.assertTrue(ask['prepare_id'])
        self.assertEqual(ask['confirm']['waiting'], 0)
        self.assertIs(self.request(self.a, 'status')['emcon'], True)
        answer = self.request(self.a, 'emcon', change=True, on='N', prepare_id=ask['prepare_id'], confirm='Y')
        self.assertIs(answer['emcon'], False)
        self.assertIs(self.request(self.a, 'status')['emcon'], False)

    def test_4_operate(self):
        """Open a rostered net, confirm release at A only, and match this call-up in B's store."""
        for cmd, field in PROSE_FIELDS:
            self.assertNotIn(field, self.api['commands'][cmd].get('request', {}).get('fields', {}),
                             f'{cmd}.{field} is now declared: drop it from PROSE_FIELDS')
        services = self.request(self.a, 'services_list')['services']
        sending = [s['service'] for s in services if s['worked'] and s['transmit'] and not s['listen_only']]
        self.assertTrue(sending, 'the fixture needs a worked service able to send')
        net = self.request(self.a, 'net_open', change=True, name='TEST NET', roster=STATIONS[1])
        self.assertTrue(net['id'])
        self.assertEqual(len(net['net']), 1)
        summary = net['net'][0]
        self.assertEqual(summary['id'], net['id'])
        self.assertIs(summary['open'], True)
        self.assertEqual(summary['roster'], [STATIONS[1]])
        self.assertEqual(self.request(self.a, 'net_status')['net'][0]['id'], net['id'])
        before = self.request(self.b, 'status')['received']
        self.assertEqual(before, 0)
        self.release()
        text = 'CONTRACT CLIENT'
        sent = self.request(self.a, 'net_callup', change=True, net=net['id'], service=sending[0], text=text)
        self.assertTrue(sent['id'])
        self.assertEqual(sent['net'], net['id'])
        self.assertEqual(sent['to_station'], 'ALL')
        self.assertEqual(sent['called'], [STATIONS[1]])
        self.assertIn(text, sent['message'])
        out = self.request(self.a, 'list')['messages']
        self.assertEqual([m['id'] for m in out], [sent['id']])
        self.assertEqual(out[0]['direction'], 'out')
        self.assertEqual(out[0]['service'], sending[0])
        self.assertEqual(out[0]['body'], sent['message'])

        deadline = time.monotonic() + ARRIVAL_TIMEOUT_S
        while time.monotonic() < deadline:
            status = self.request(self.b, 'status')
            self.assertIs(status['emcon'], True)
            if status['received'] > before:
                break
            time.sleep(0.5)
        else:
            self.fail(f'station B received nothing within {ARRIVAL_TIMEOUT_S} s of the net call-up')

        # A counter alone could have counted a different message. Verify both list and get, without marking it read.
        inbox = self.request(self.b, 'list')['messages']
        self.assertEqual([m['id'] for m in inbox], [sent['id']])
        detail = self.request(self.b, 'get', id=sent['id'])['messages']
        self.assertEqual(len(detail), 1)
        for row in (inbox[0], detail[0]):
            self.assertEqual(row['id'], sent['id'])
            self.assertEqual(row['direction'], 'in')
            self.assertEqual(row['state'], 'received')
            self.assertEqual(row['from'], STATIONS[0])
            self.assertEqual(row['to'], sent['to_station'])
            self.assertEqual(row['body'], sent['message'])
            self.assertEqual(row['prec'], out[0]['prec'])
        print('Two-step release at A, B stayed in EMCON. Matched call-up ID, source, destination, precedence and body.')


if __name__ == '__main__':
    unittest.main()
