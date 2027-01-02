import ast
import hashlib
import importlib.util
import json
import sys
import unittest
from pathlib import Path
from jsonschema import Draft202012Validator as Validator


def read(name):
    return json.loads((Path(__file__).parent / name).read_text())


def guide_members(cards, vector, page):
    """The rules of v1/guide.md for one page of one vector."""
    request = vector['request']
    asked = request.get('language') or ('ste' if vector['profile'].endswith(':ste') else 'en')
    served = dict(language='en', fallback=asked == 'ste', stale=False)
    ste = vector['builtin'].get('ste/' + page)
    if asked != 'ste' or page.startswith(('FORM-', 'TYPE-')) or ste is None:
        return served
    english = cards[vector['local'].get('en/' + page) or vector['builtin']['en/' + page]]
    mark = '; EN_SHA256 ' + hashlib.sha256(english.encode()).hexdigest()
    if cards[ste].split('\n')[0] != mark:
        return served | dict(stale=True)
    return dict(language='ste', fallback=False, stale=False)


CLIENT = Path(__file__).parent / 'client/test_core_client.py'


def load_client():
    spec = importlib.util.spec_from_file_location('core_client', CLIENT)
    client = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(client)
    return client


def ale_call(to):
    """The call that ale_call_prepare's to names, by the rules of its doc in v1/core-api.json, or None."""
    alnum = set('ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789')
    def one(a):
        if a and len(a) <= 15 and set(a) <= alnum:
            return 'individual'
        if len(a) == 3 and a[0] == '@':
            if a == '@?@' or (a[1] in alnum and a[2] == '@'):
                return 'allcall' if a != '@?@' else 'allcall-global'
            if a == '@@?' or (a[1] == '@' and a[2] in alnum) or (a[1] in alnum and a[2] in alnum):
                return 'anycall' if a != '@@?' else 'anycall-global'
        return None
    parts = to.split(',')
    if len(parts) == 1:
        kind = one(to)
        return kind.split('-')[0] if kind else None
    kinds = [one(a) for a in parts]
    if None in kinds or any(k.endswith('-global') for k in kinds) or len(set(kinds)) > 1:
        return None
    if len(set(parts)) < len(parts):
        return None
    words = sum((len(a) + 2) // 3 for a in parts)
    firsts = {a[:3].ljust(3, '@') for a in parts}
    if words > 12 or len(firsts) > 5:
        return None
    return 'group' if kinds[0] == 'individual' else kinds[0]


class Contracts(unittest.TestCase):
    def test_guide_contract(self):
        api = read('v1/core-api.json')
        members = dict(language='string', fallback='bool', stale='bool')
        asks = dict(guide_get=['id', 'language'], guide_help=['screen', 'type', 'language'],
                    guide_list=['language'], guide_start=['language'])
        for name, fields in asks.items():
            command = api['commands'][name]
            self.assertEqual(command['class'], 'read')
            self.assertEqual(list(command['request']['fields']), fields)
            self.assertIn('language', command['request']['optional'])
            self.assertTrue(command['reply']['open'])
        entry = api['types']['GuidePageEntry']
        self.assertTrue(entry['open'])
        replies = [api['commands'][name]['reply'] for name in ('guide_get', 'guide_help', 'guide_start')]
        for spec in replies + [entry]:
            self.assertEqual(spec['fields'], members)
            self.assertEqual(sorted(spec['optional']), sorted(members))
        self.assertEqual(api['commands']['guide_list']['reply']['fields'], dict(pages='GuidePageEntry[]'))
        for name in ('guide_page_get', 'guide_page_put', 'guide_page_reset'):
            self.assertEqual(set(api['commands'][name]), {'class'})

    def test_guide_vectors(self):
        data = read('v1/guide-vectors.json')
        cards, names, seen = data['cards'], set(), set()
        for vector in data['vectors']:
            names.add(vector['name'])
            for card in [*vector['builtin'].values(), *vector['local'].values()]:
                self.assertIn(card, cards)
            for page, expect in vector['expect'].items():
                self.assertEqual(expect, guide_members(cards, vector, page), (vector['name'], page))
                seen.add((bool(vector['local']), expect['language'], expect['fallback'], expect['stale']))
        self.assertEqual(len(names), len(data['vectors']))
        # Embedded and local override, served in each language and fallen back to English.
        for local in (False, True):
            for language, fallback in (('en', False), ('ste', False), ('en', True)):
                self.assertIn((local, language, fallback), {s[:3] for s in seen})
        self.assertIn((True, 'en', True, True), seen)
        for case in data['absent']:
            asked = case['request'].get('language') or case['profile'].split(':')[1]
            self.assertEqual(case['reply'], {})
            self.assertEqual(case['read'], dict(language='en', fallback=asked == 'ste', stale=False))

    def test_observation(self):
        schema = read('observation.schema.json')
        Validator.check_schema(schema)
        self.assertEqual(set(schema['properties']['scenario']['enum']), set(read('scenarios.json')))
        row = dict(version=1, run_id='a'*32, scenario='decode', mode='75S',
                   duration_ms=1.2, trial=1, result='pass', bytes=64)
        valid = Validator(schema).is_valid
        self.assertTrue(valid(row))
        for change in [dict(trial=0), dict(duration_ms=-1), dict(body='private'),
                       dict(scenario='arq'), dict(result='unknown')]:
            self.assertFalse(valid(row | change))

    def test_recording_sidecar(self):
        # The values that recorded_decode.py process() requires, mARScom-station 16ee8b5c4f.
        schema = read('offline/recording-sidecar.schema.json')
        Validator.check_schema(schema)
        good = dict(closed=True, decode_pending='a' * 64, radio='rx', start_utc='2026-01-01T00:00:00Z')
        valid = Validator(schema).is_valid
        self.assertTrue(valid(good))
        for change in [dict(closed=False), dict(closed=1), dict(decode_pending='A' * 64),
                       dict(decode_pending='a' * 63), dict(decode_pending='g' * 64), dict(decode_pending=None)]:
            self.assertFalse(valid(good | change), change)
        for key in ('closed', 'decode_pending'):
            self.assertFalse(valid({k: v for k, v in good.items() if k != key}), key)

    def test_usage(self):
        schema = read('usage.schema.json')
        Validator.check_schema(schema)
        source = dict(source='test', active=True, used=1)
        block = dict(used=1, covers=['test'], sources=[source])
        self.assertTrue(Validator(schema).is_valid(block))
        source['used'] = '1'
        self.assertFalse(Validator(schema).is_valid(block))

    def test_evidence(self):
        vectors = read('delivery.json')
        self.assertEqual(len({v['evidence'] for v in vectors}), len(vectors))
        self.assertEqual({v['event'] for v in vectors if v['evidence']=='receipt'}, {'qsl_received'})

    def test_independent_client(self):
        """The acceptance client must stay independent of both the core and the screen."""
        tree = ast.parse(CLIENT.read_text())
        names = {a.name.split('.')[0] for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names}
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom):
                self.assertEqual(node.level, 0, 'no relative imports')
                names.add(node.module.split('.')[0])
        self.assertLessEqual(names, set(sys.stdlib_module_names))

    def test_client_types(self):
        client = load_client()
        types = dict(R={'fields': {'a': 'number', 'b': 'string|null', 'c': '(R|S)[]'}, 'optional': ['c']},
                     S={'open': True, 'fields': {'x': 'bool'}})
        self.assertEqual(client.conform(types, {'a': 1, 'b': None}, 'R', 'r'), [])
        self.assertEqual(client.conform(types, {'a': 1, 'b': 'x', 'c': [{'x': True, 'y': 2}]}, 'R', 'r'), [])
        self.assertTrue(client.conform(types, {'a': True, 'b': None}, 'R', 'r'))
        self.assertTrue(client.conform(types, {'a': 1}, 'R', 'r'))
        self.assertTrue(client.conform(types, {'a': 1, 'b': None, 'z': 0}, 'R', 'r'))
        self.assertTrue(client.conform(types, {'a': 1, 'b': 'ok', 'c': [{'x': 1}]}, 'R', 'r'))
        self.assertTrue(client.conform(types, {}, 'Unknown', 'r'))

    def test_client_requests(self):
        client = load_client()
        api, _ = client.load_contract()
        expected = {'emcon': ('on', 'prepare_id', 'confirm'), 'net_open': ('name', 'roster'), 'get': ('id',)}
        supplement = read('v1/core-requests.json')
        self.assertEqual(set(supplement['requests']), set(expected))
        original = read('v1/core-api.json')
        for cmd, fields in expected.items():
            request = api['commands'][cmd]['request']
            self.assertEqual(request['fields'], dict.fromkeys(fields, 'string'))
            values = dict.fromkeys(fields, 'example')
            for name in fields:
                with self.subTest(cmd=cmd, name=name), self.assertRaises(AssertionError):
                    client.check_request(api, dict(cmd=cmd, **(values | {name: False})), cmd != 'get')
                with self.subTest(cmd=cmd, absent=name), self.assertRaises(AssertionError):
                    client.check_request(original, dict(cmd=cmd, **{name: 'example'}), cmd != 'get')

        for cmd in client.MAY_REFUSE_EMPTY:
            self.assertEqual(api['commands'][cmd]['class'], 'read')
        client.check_request(api, dict(cmd='get', id='example'))
        client.check_request(api, dict(cmd='net_open', name='TEST NET', roster='example'), change=True)
        client.check_request(api, dict(cmd='net_open', name='TEST NET'), change=True)
        client.check_request(api, dict(cmd='emcon', on='N'), change=True)
        client.check_request(api, dict(cmd='emcon', on='N', prepare_id='example', confirm='Y'), change=True)
        for request, change in [
            (dict(cmd='get', read=False), False),    # change_when is by presence
            (dict(cmd='emcon', on='N'), False),       # no changes during the read sweep
            (dict(cmd='net_open', name='net', extra='x'), True),
            (dict(cmd='net_open', roster='example'), True),
            (dict(cmd='net_callup', text='x'), True), # missing required service
            (dict(cmd='net_callup', service=1), True),
            (dict(cmd='guide_get', id='MAIN', language=True), False),
        ]:
            with self.subTest(request=request), self.assertRaises(AssertionError):
                client.check_request(api, request, change)


    def test_ale_addresses(self):
        """contracts#2: the four calls of ale_call_prepare's to, and its refusals, agree with the doc's rules."""
        prepare = read('v1/core-api.json')['commands']['ale_call_prepare']
        self.assertEqual(prepare['class'], 'change')
        request = prepare['request']
        self.assertEqual(set(request['fields']) - set(request['optional']), {'service', 'to'})
        for word in ('individual', 'group', 'allcall', 'anycall', '@?@', '@@?', 'ale-addresses.json',
                     'voice or data', 'N passes'):
            self.assertIn(word, request['doc'])
        cases = read('v1/ale-addresses.json')
        self.assertEqual({c['call'] for c in cases['accepted']}, {'individual', 'group', 'allcall', 'anycall'})
        for case in cases['accepted']:
            self.assertEqual(ale_call(case['to']), case['call'], case['to'])
        for case in cases['refused']:
            self.assertIsNone(ale_call(case['to']), case['to'])
        tos = [c['to'] for c in cases['accepted'] + cases['refused']]
        self.assertEqual(len(set(tos)), len(tos))

    def test_log_replay(self):
        """contracts#30: log is a read after a cursor; its lines carry seq and id apart from their words."""
        api = read('v1/core-api.json')
        log = api['commands']['log']
        self.assertEqual(log['class'], 'read')
        self.assertNotIn('change_when', log)
        request = log['request']
        self.assertEqual(sorted(request['fields']), sorted(request['optional']))
        self.assertEqual(request['fields']['after'], 'number')
        self.assertIn('Reading changes nothing', request['doc'])
        self.assertNotIn('reply', log)  # declared once apps and web sample an ok log reply
        for words in ('Not promised', 'last', 'LogEvent[]', 'Without stream, the same read'):
            self.assertIn(words, request['doc'])
        line = api['types']['LogEvent']
        self.assertFalse(line.get('open', False))
        self.assertEqual({k: v for k, v in line['fields'].items() if k not in line['optional']},
                         dict(seq='number', ts='number', id='string', text='string'))
        self.assertEqual(sorted(line['optional']), ['dir', 'route'])
        # get's events stay as they were: an older reader of get sees no change.
        self.assertEqual(api['types']['Event'], {'fields': {'seq': 'number', 'ts': 'number', 'text': 'string'}})


if __name__ == '__main__':
    unittest.main()
