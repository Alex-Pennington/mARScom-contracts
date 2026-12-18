import json
import unittest
from pathlib import Path
from jsonschema import Draft202012Validator as Validator


def read(name):
    return json.loads(Path(__file__).with_name(name).read_text())


class Contracts(unittest.TestCase):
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


if __name__ == '__main__':
    unittest.main()
