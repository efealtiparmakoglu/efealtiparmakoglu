"""Run with python3 -m unittest discover -s scripts."""
from datetime import date
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import update_catalog as catalog


class CatalogTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        self.data = root / 'repositories.json'
        self.stamp = root / 'repositories.date'
        self.index = root / 'PROJECTS.md'
        self.assets = root / 'assets' / 'bananas'
        self.assets.mkdir(parents=True)
        self.records = [dict(name='demo', url='https://github.com/owner/demo',
                             language='Python', description='Test project')]
        self.data.write_text(json.dumps(self.records))
        self.stamp.write_text('2020-01-01\n')
        paths = patch.multiple(catalog, ROOT=root, DATA=self.data, SNAPSHOT_DATE=self.stamp)
        paths.start()
        self.addCleanup(paths.stop)

    def run_catalog(self, *args):
        with patch('sys.argv', ['update_catalog.py', *args]):
            catalog.main()

    def test_offline_render_preserves_snapshot_date(self):
        with patch.object(catalog, 'fetch', side_effect=AssertionError('network access')):
            self.run_catalog()
        self.assertIn('2020-01-01', self.index.read_text())
        self.assertTrue((self.assets / 'languages.tr.svg').is_file())

    def test_refresh_and_offline_render_match(self):
        with patch.object(catalog, 'fetch', return_value=self.records):
            self.run_catalog('--refresh')
        self.assertEqual(self.stamp.read_text().strip(), date.today().isoformat())
        refreshed = self.index.read_bytes()
        self.run_catalog()
        self.assertEqual(self.index.read_bytes(), refreshed)

    def test_rejected_refresh_preserves_snapshot(self):
        old_data = self.data.read_bytes()
        for bad in ([], self.records * 2, [dict(self.records[0], url='https://example.org')]):
            with self.subTest(records=bad), patch.object(catalog, 'fetch', return_value=bad):
                with self.assertRaises(ValueError):
                    self.run_catalog('--refresh')
                self.assertEqual(self.stamp.read_text(), '2020-01-01\n')
                self.assertEqual(self.data.read_bytes(), old_data)
