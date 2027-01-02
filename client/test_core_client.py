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

    def conforming(self, line, request):
        reply = line.call(request)
        if reply['ok']:
            errs = check_reply(self.api, request['cmd'], reply)
            self.assertEqual(errs, [], f'contract break in the reply to {request}')
        return reply

    def test_1_transport(self):
        """The transport is the one interfaces.json names for the operator."""
        operator = self.interfaces['operator']
        self.assertEqual(operator['commands'], 'core-api.json')
        self.assertTrue(any('TCP' in t and 'JSON lines' in t for t in operator['transports']))

    def test_2_every_read(self):
        """Each read command, asked with no field, answers a JSON object with a bool ok; an ok reply conforms."""
        checked = []
        for name, spec in sorted(self.api['commands'].items()):
            if spec['class'] != 'read':
                continue
            reply = self.conforming(self.a, {'cmd': name})
            if reply['ok'] and 'reply' in spec:
                checked.append(name)
        self.assertIn('status', checked)
        self.assertIn('services_list', checked)

    def test_3_operate(self):
        """An operator act through the API alone: release EMCON with the y, send a net call-up, and see it arrive."""
        for request_field in PROSE_FIELDS:
            self.assertNotIn(request_field[1], self.api['commands'][request_field[0]].get('request', {}).get('fields', {}),
                             'core-api.json declares this field now: take it from there and drop it from PROSE_FIELDS')
        released = False
        for _ in range(3):
            ask = self.a.call({'cmd': 'emcon', 'on': 'N'})
            self.assertTrue(ask['ok'], ask)
            if ask.get('emcon') is False:
                released = True
                break
            answer = self.a.call({'cmd': 'emcon', 'on': 'N', 'prepare_id': ask['prepare_id'], 'confirm': 'Y'})
            self.assertTrue(answer['ok'], answer)
            if answer.get('emcon') is False:
                released = True
                break
        self.assertTrue(released, 'EMCON stayed on at station A')
        self.assertFalse(self.conforming(self.a, {'cmd': 'status'})['emcon'])

        services = self.conforming(self.a, {'cmd': 'services_list'})['services']
        sending = [s['service'] for s in services if s['transmit'] and not s['listen_only']]
        self.assertTrue(sending, 'no service that transmits in the service tables given')
        before = self.conforming(self.b, {'cmd': 'status'})['received']

        sent = self.conforming(self.a, {'cmd': 'net_callup', 'service': sending[0], 'text': 'CONTRACT CLIENT'})
        self.assertTrue(sent['ok'], sent)
        self.assertEqual(sent['to_station'], 'ALL')
        self.assertIn(sent['id'], [m['id'] for m in self.conforming(self.a, {'cmd': 'list'})['messages']])

        deadline = time.monotonic() + ARRIVAL_TIMEOUT_S
        while time.monotonic() < deadline:
            if self.conforming(self.b, {'cmd': 'status'})['received'] > before:
                return
            time.sleep(0.5)
        self.fail(f'station B received nothing within {ARRIVAL_TIMEOUT_S} s of the net call-up')


if __name__ == '__main__':
    unittest.main()
