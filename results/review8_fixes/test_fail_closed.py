"""Publication-boundary tests using synthetic PDFs and explicit fault injection."""
import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import fitz
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import rwaudit.fix as fixing
import rwaudit.__main__ as cli


class PublicationTests(unittest.TestCase):
    def setUp(self):
        fixtures = Path(__file__).resolve().parent / 'data_raw/publication_tests'
        fixtures.mkdir(parents=True, exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(dir=fixtures)
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.source = self.root / 'source.pdf'
        self.dest = self.root / 'fixed.pdf'
        with fitz.open() as doc:
            page = doc.new_page(width=300, height=300)
            page.insert_text((20, 110), 'record:', fontsize=12)
            page.draw_rect((80, 98, 110, 112), fill=(0, 0, 0), color=(0, 0, 0), width=0)
            doc.save(self.source)

    def run_cli(self, *extra):
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()) as err:
            result = cli.main(['fix', str(self.source), '--policy', 'class', '--C-em', '1',
                               '--out', str(self.dest), *extra])
        return result, err.getvalue()

    def assert_not_published(self):
        self.assertFalse(self.dest.exists())
        self.assertFalse(self.dest.with_suffix('.pdf.tmp').exists())
        self.assertFalse(Path(str(self.dest) + '.audit.json').exists())

    def inject_count(self, name):
        original = fixing.fix_page
        def damaged(*args, **kwargs):
            result = original(*args, **kwargs)
            result[name] += 1
            return result
        return patch.object(fixing, 'fix_page', damaged)

    def test_passing_path_keeps_counts_and_publishes_one_bar(self):
        code, err = self.run_cli()
        self.assertEqual(code, 0, err)
        self.assertTrue(self.dest.is_file())
        audit = json.loads(Path(str(self.dest) + '.audit.json').read_text())
        self.assertEqual(audit['relayout_mismatch'], 0)
        self.assertEqual(audit['text_under_box'], 0)
        self.assertEqual(audit['saved_text_under_box'], 0)
        self.assertEqual(audit['fixed_inplace'], 1)

    def test_single_bar_failure_cleans_temporary_file(self):
        from rwaudit.observe import anchor_boxes
        def corrupted_saved_reader(page, rect):
            if str(page.parent.name).endswith('.pdf.tmp'):
                return []
            return anchor_boxes(page, rect)
        with patch('rwaudit.observe.anchor_boxes', side_effect=corrupted_saved_reader):
            code, err = self.run_cli()
        self.assertEqual(code, 1)
        self.assertIn('single_box', err)
        self.assert_not_published()

    def test_word_order_failure_is_closed(self):
        with self.inject_count('relayout_mismatch'):
            code, err = self.run_cli()
        self.assertEqual(code, 1)
        self.assertIn('relayout_mismatch', err)
        self.assert_not_published()

    def test_any_glyph_count_failure_is_closed(self):
        with self.inject_count('text_under_box'):
            code, err = self.run_cli()
        self.assertEqual(code, 1)
        self.assertIn('text_under_box', err)
        self.assert_not_published()

    def test_visible_glyph_at_an_untouched_box_also_blocks(self):
        with fitz.open(self.source) as doc:
            # Part of this non-hidden glyph remains visibly beyond the bar.
            doc[0].insert_text((105, 110), 'Z', fontsize=12)
            data = doc.tobytes()
        self.source.write_bytes(data)
        original = fixing.fix_page
        def leave_box_unmodified(*args, **kwargs):
            return original(*args, **dict(kwargs, annotated_slots=[]))
        with patch.object(fixing, 'fix_page', side_effect=leave_box_unmodified):
            code, err = self.run_cli()
        self.assertEqual(code, 1)
        self.assertIn('text_under_box', err)
        self.assert_not_published()

    def test_reopened_glyph_count_is_also_closed(self):
        with patch.object(fixing, '_text_under', side_effect=[0, 1]):
            code, err = self.run_cli()
        self.assertEqual(code, 1)
        self.assertIn('saved_text_under_box', err)
        self.assert_not_published()

    def test_real_name_check_runs_on_temp_and_blocks(self):
        with fitz.open(self.source) as doc:
            doc[0].insert_text((30, 220), 'SyntheticToken', fontsize=10)
            data = doc.tobytes()
        self.source.write_bytes(data)
        index = self.root / 'index.json'
        index.write_text('[{"name_index": 0}]')
        with patch('rwaudit.verify.prior_table', return_value=(['SyntheticToken'], np.array([1.]))):
            code, err = self.run_cli('--index-file', str(index))
        self.assertEqual(code, 1)
        self.assertIn('inserted_name', err)
        self.assert_not_published()

    def test_passing_name_check_precedes_replacement_and_is_audited(self):
        index = self.root / 'index.json'
        index.write_text('[{"name_index": 0}]')
        from rwaudit.verify import main_verify
        def check(path, indexes):
            self.assertEqual(path, self.dest.with_suffix('.pdf.tmp'))
            self.assertTrue(path.exists())
            self.assertFalse(self.dest.exists())
            return main_verify(path, indexes)
        with patch('rwaudit.verify.prior_table', return_value=(['SyntheticToken'], np.array([1.]))), patch('rwaudit.verify.main_verify', side_effect=check):
            code, err = self.run_cli('--index-file', str(index))
        self.assertEqual(code, 0, err)
        audit = json.loads(Path(str(self.dest) + '.audit.json').read_text())
        self.assertEqual(audit['verify_checked'], 1)
        self.assertEqual(audit['verify_failures'], 0)

    def test_failure_preserves_existing_destination_and_audit(self):
        self.dest.write_bytes(b'existing output')
        audit = Path(str(self.dest) + '.audit.json')
        audit.write_text('existing audit')
        with self.inject_count('relayout_mismatch'):
            code, _ = self.run_cli()
        self.assertEqual(code, 1)
        self.assertEqual(self.dest.read_bytes(), b'existing output')
        self.assertEqual(audit.read_text(), 'existing audit')
        self.assertFalse(self.dest.with_suffix('.pdf.tmp').exists())

    def test_outside_diagnostic_stays_non_blocking(self):
        diagnostic = dict(passed=False, changed_object_counts=dict(text=1,drawings=1,images=0))
        with patch('rwaudit.verify.compare_outside', return_value=diagnostic):
            code, err = self.run_cli('--check-outside')
        self.assertEqual(code, 0, err)
        audit = json.loads(Path(str(self.dest) + '.audit.json').read_text())
        self.assertEqual(audit['outside_bars'], diagnostic)

    def test_save_or_name_input_exception_cleans_temp(self):
        code, err = self.run_cli('--index-file', str(self.root / 'missing.json'))
        self.assertEqual(code, 1)
        self.assertTrue(err)
        self.assert_not_published()

    def test_partial_save_exception_cleans_temp(self):
        def broken_save(doc, path, **kwargs):
            Path(path).write_bytes(b'partial synthetic save')
            raise OSError('synthetic save failure')
        with patch.object(fitz.Document, 'save', broken_save):
            code, err = self.run_cli()
        self.assertEqual(code, 1)
        self.assertIn('synthetic save failure', err)
        self.assert_not_published()


if __name__ == '__main__':
    result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(PublicationTests))
    out = Path(__file__).resolve().parent / 'fail_closed_tests.json'
    out.write_text(json.dumps(dict(passed=result.wasSuccessful(), executed=result.testsRun,
                                  failures=len(result.failures), errors=len(result.errors),
                                  fixture_scope='synthetic PDFs; count and reader faults explicitly injected'), indent=2) + '\n')
    raise SystemExit(not result.wasSuccessful())
