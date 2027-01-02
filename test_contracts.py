import hashlib
import json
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
        """contracts#3: the client uses the standard library and the contract only, and reads replies by the doc."""
        import ast
        import importlib.util
        import sys
        path = Path(__file__).parent / 'client/test_core_client.py'
        tree = ast.parse(path.read_text())
        names = {a.name.split('.')[0] for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names}
        names |= {n.module.split('.')[0] for n in ast.walk(tree) if isinstance(n, ast.ImportFrom) and n.module}
        self.assertLessEqual(names, set(sys.stdlib_module_names))
        spec = importlib.util.spec_from_file_location('core_client', path)
        client = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(client)
        types = dict(R={'fields': {'a': 'number', 'b': 'string|null', 'c': '(R|S)[]'}, 'optional': ['c']},
                     S={'open': True, 'fields': {'x': 'bool'}})
        self.assertEqual(client.conform(types, {'a': 1, 'b': None}, 'R', 'r'), [])
        self.assertEqual(client.conform(types, {'a': 1, 'b': 'x', 'c': [{'x': True, 'y': 2}]}, 'R', 'r'), [])
        self.assertTrue(client.conform(types, {'a': True, 'b': None}, 'R', 'r'))
        self.assertTrue(client.conform(types, {'a': 1}, 'R', 'r'))
        self.assertTrue(client.conform(types, {'a': 1, 'b': None, 'z': 0}, 'R', 'r'))
        api = read('v1/core-api.json')
        self.assertEqual(client.PROSE_FIELDS, {})
        emcon = api['commands']['emcon']['request']
        self.assertEqual(set(emcon['fields']), {'on', 'prepare_id', 'confirm'})
        self.assertEqual(set(emcon['optional']), set(emcon['fields']))
        for cmd, field in client.PROSE_FIELDS:
            self.assertIn(cmd, api['commands'])
            self.assertNotIn(field, api['commands'][cmd].get('request', {}).get('fields', {}))

if __name__ == '__main__':
    unittest.main()
