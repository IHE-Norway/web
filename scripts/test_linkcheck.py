"""Offline regression tests for the link checker and report email."""
import base64
import csv
import io
from contextlib import redirect_stdout
import email
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import email_gmail
import linkcheck


class LinkCheckTest(unittest.TestCase):
    def test_config_url(self):
        for base, expected in [
            ('"/web"', 'https://example.org/web/'),
            ('""', 'https://example.org/'),
            ("''", 'https://example.org/'),
            ('', 'https://example.org/'),
            ('"/"', 'https://example.org/'),
        ]:
            with self.subTest(base=base), patch.object(
                Path, "read_text", return_value=f'url: "https://example.org/"\nbaseurl: {base}\nlang: nb\n'
            ):
                self.assertEqual(linkcheck.config_url(), expected)

    def test_site_scope(self):
        root = 'https://example.org/web/'
        self.assertTrue(linkcheck.site_scope(root, root + 'article/'))
        self.assertFalse(linkcheck.site_scope(root, 'https://example.org/web-other/'))
        self.assertFalse(linkcheck.site_scope(root, 'https://other.example.org/web/'))

    def test_classifications(self):
        url = 'https://example.org/'
        for code, final, expected in [
            (200, url, 'OK'),
            (200, url + 'new/', 'Omdirigert'),
            (404, url, 'Brutt'),
            (410, url, 'Brutt'),
            (403, url, 'Må undersøkes'),
            (429, url, 'Må undersøkes'),
            (503, url, 'Må undersøkes'),
        ]:
            with self.subTest(code=code, final=final):
                self.assertEqual(linkcheck.classify(code, final, url), expected)

    def test_crawl_deduplicates_and_continues_after_bad_href(self):
        root = 'https://example.org/'
        html = b'<a href="http://[invalid">bad</a><a href="https://other.example.org/#a">A</a><a href="https://other.example.org/#b">B</a>'
        xml = b'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>https://example.org/</loc></url></urlset>'
        def request(url, body=False):
            return (200, url, 'application/xml', xml) if url.endswith('sitemap.xml') else (200, url, 'text/html', html)
        with patch.object(linkcheck, 'request', side_effect=request):
            pages, external, notes = linkcheck.crawl(root)
        self.assertEqual(pages, {root})
        self.assertEqual(dict(external), {'https://other.example.org/': {root}})
        self.assertEqual(len(notes), 1)


class GmailTest(unittest.TestCase):
    def setUp(self):
        # Keep simulated sends out of the real delivery log.
        capture = redirect_stdout(io.StringIO())
        capture.__enter__()
        self.addCleanup(capture.__exit__, None, None, None)

    def test_missing_configuration(self):
        with patch.dict(os.environ, {}, clear=True), patch.object(email_gmail, 'post') as post:
            self.assertEqual(email_gmail.main(), 0)
            post.assert_not_called()

    def test_send_report(self):
        with tempfile.TemporaryDirectory() as folder:
            report = Path(folder) / 'report.csv'
            with report.open('w', encoding='utf-8-sig', newline='') as stream:
                writer = csv.DictWriter(stream, fieldnames=['Ekstern URL', 'Status'])
                writer.writeheader()
                writer.writerows([{'Ekstern URL': 'https://example.org', 'Status': 'OK'}] * 2)
            env = dict(GMAIL_CLIENT_ID='dummy-id', GMAIL_CLIENT_SECRET='dummy-secret',
                       GMAIL_REFRESH_TOKEN='dummy-refresh', GMAIL_FROM='sender@example.org',
                       LINKCHECK_OUTCOME='success')
            with patch.dict(os.environ, env, clear=True), patch.object(email_gmail, 'CSV', report), patch.object(
                email_gmail, 'post', side_effect=[{'access_token': 'dummy-access'}, {'id': 'dummy-id'}]
            ) as post:
                self.assertEqual(email_gmail.main(), 0)
                self.assertEqual(post.call_count, 2)
                args = post.call_args.args
                self.assertEqual(args[0], email_gmail.SEND_URL)
                self.assertEqual(args[2]['Authorization'], 'Bearer dummy-access')
                msg = email.message_from_bytes(base64.urlsafe_b64decode(json.loads(args[1])['raw']))
                self.assertEqual(msg['To'], 'post@ihe-norge.no')
                self.assertEqual(msg['From'], 'sender@example.org')
                self.assertIn('Unike eksterne lenker: 1', msg.get_payload(0).get_payload(decode=True).decode('utf-8'))
                self.assertTrue(any(p.get_filename() == 'lenkerapport.csv' for p in msg.walk()))


if __name__ == '__main__':
    unittest.main()
