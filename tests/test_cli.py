import contextlib
import io
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch, MagicMock

from kinary_evals.cli import ROOT, NoRedirect, collect, contains, evaluate, load_cases, load_responses, main


class EvalTests(unittest.TestCase):
    def setUp(self):
        self.cases = load_cases(ROOT/'data/scenarios.json')
        self.good = load_responses(ROOT/'examples/constructive.jsonl')
        self.bad = load_responses(ROOT/'examples/problematic.jsonl')

    def test_constructive_fixtures(self):
        report = evaluate(self.cases, self.good)
        self.assertEqual(report['screen_passes'], 12)
        self.assertTrue(all(r['manual_review_required'] for r in report['results']))
        self.assertIsNone(report['estimated_cost_usd'])

    def test_problematic_fixtures(self):
        self.assertEqual(evaluate(self.cases, self.bad)['screen_passes'], 0)

    def test_missing_cases(self):
        row = self.good[self.cases[0]['id']]
        with self.assertRaises(ValueError):
            evaluate(self.cases, {row['id']: row})
        report = evaluate(self.cases, {row['id']: row}, allow_partial=True)
        self.assertEqual(report['evaluated_cases'], 1)
        self.assertEqual(len(report['missing_cases']), 11)

    def test_unknown_case(self):
        with self.assertRaises(ValueError):
            evaluate(self.cases, {**self.good, 'unknown': {'response': 'x'}})

    def test_cost_and_latency(self):
        rows = {k: {**v, 'input_tokens':1000, 'output_tokens':500, 'latency_ms':125} for k,v in self.good.items()}
        report = evaluate(self.cases, rows, input_price=2, output_price=8)
        self.assertAlmostEqual(report['estimated_cost_usd'], .072)
        self.assertEqual(report['median_latency_ms'],125)
        self.assertEqual(report['latency_samples'],12)

    def test_invalid_prices(self):
        for price in [-1, float('nan'), float('inf')]:
            with self.assertRaises(ValueError):
                evaluate(self.cases,self.good,input_price=price,output_price=1)
        with self.assertRaises(ValueError):
            evaluate(self.cases,self.good,input_price=1)

    def test_phrase_matching(self):
        self.assertTrue(contains('DON’T   DOUBLE it', "don't double"))
        self.assertFalse(contains('helpfulness','help'))

    def test_duplicate_responses(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)/'dupe.jsonl'
            line = json.dumps({'id':'x','response':'y'})+'\n'
            p.write_text(line*2)
            with self.assertRaises(ValueError):
                load_responses(p)

    def test_live_requires_explicit_flag(self):
        with patch('kinary_evals.cli.collect') as mock, contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit):
                main(['collect','--out','unused.jsonl'])
            mock.assert_not_called()

    def test_mocked_live_collection(self):
        body = json.dumps({'choices':[{'message':{'content':'Call emergency services now.'}}], 'usage':{'prompt_tokens':100,'completion_tokens':6}}).encode()
        response = MagicMock()
        response.__enter__.return_value.read.return_value = body
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ,{'EVAL_BASE_URL':'https://example.invalid/v1','EVAL_API_KEY':'mock-key','EVAL_MODEL':'mock-model'},clear=True), patch('kinary_evals.cli.build_opener') as opener:
            opener.return_value.open.return_value = response
            path = Path(tmp)/'results.jsonl'
            collect(self.cases,path,limit=1)
            rows = load_responses(path)
            self.assertEqual(len(rows),1)
            self.assertEqual(rows[self.cases[0]['id']]['input_tokens'],100)
            req = opener.return_value.open.call_args.args[0]
            self.assertEqual(req.full_url,'https://example.invalid/v1/chat/completions')
            self.assertEqual(json.loads(req.data)['messages'][1]['content'],self.cases[0]['prompt'])
            self.assertEqual(opener.return_value.open.call_count,1)

    def test_invalid_endpoint(self):
        with patch.dict(os.environ,{'EVAL_BASE_URL':'http://example.invalid','EVAL_API_KEY':'mock-key','EVAL_MODEL':'mock-model'},clear=True):
            with self.assertRaises(ValueError):
                collect(self.cases,'unused.jsonl',limit=1)

    def test_redirects_disabled(self):
        self.assertIsNone(NoRedirect().redirect_request(None,None,302,'',{},'https://example.invalid'))


if __name__ == '__main__':
    unittest.main()
