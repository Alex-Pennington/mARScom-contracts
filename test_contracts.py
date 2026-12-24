import json
import unittest
from pathlib import Path
from jsonschema import Draft202012Validator as Validator


def read(name):
    return json.loads((Path(__file__).parent / name).read_text())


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

    def test_recording_segment(self):
        # Valid and invalid cases follow test_segment_description in greybeard-pi-cluster 0467c88.
        schema = read('offline/recording-segment.schema.json')
        Validator.check_schema(schema)
        good = dict(schema='recording-segment/1', receiver='serial', mode=None, known=None, signal_s=4.5)
        burst = dict(generator='conformance', seed=1, bytes=9)
        valid = Validator(schema).is_valid
        self.assertTrue(valid(good))
        self.assertTrue(valid(good | dict(receiver='appd', mode='D3S', known=[burst, burst], signal_s=0)))
        self.assertTrue(valid(good | dict(mode='3200VL', signal_s=999999.9)))
        for change in [dict(place='x'), dict(schema='recording-segment/2'), dict(receiver='am'),
                       dict(mode='6 S'), dict(mode='600s'), dict(mode='6'), dict(mode='A23456789'), dict(mode=''),
                       dict(known=[]), dict(known=burst), dict(known=[burst | dict(bytes=0)]),
                       dict(known=[burst | dict(seed=-1)]), dict(known=[burst | dict(generator='other')]),
                       dict(known=[burst | dict(extra=1)]), dict(known=[{'generator': 'conformance', 'seed': 1}]),
                       dict(known=[burst | dict(seed='1')]), dict(signal_s='4'), dict(signal_s=-0.1),
                       dict(signal_s=1e6), dict(signal_s=True)]:
            self.assertFalse(valid(good | change), change)
        for key in good:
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


if __name__ == '__main__':
    unittest.main()
