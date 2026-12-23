"""Regression checks for live route failure semantics."""
import io
import unittest
from unittest.mock import patch
from urllib.error import HTTPError
import coursewide_audit as audit

class Response(io.BytesIO):
    status = 200
    def geturl(self):
        return audit.BASE + 'example.html'

class LiveProbeTests(unittest.TestCase):
    @patch.object(audit, 'sleep')
    @patch.object(audit, 'urlopen')
    def test_transient_503_retries_and_retains_failure(self, request, wait):
        request.side_effect = [HTTPError(audit.BASE,503,'Unavailable',{},None),
                               Response(b'<html><title>Example</title></html>')]
        result = audit.live('example.html')
        self.assertEqual(result['status'], 'PASS')
        self.assertEqual(result['attempts'], 2)
        self.assertIn('503', result['prior_errors'][0])
        wait.assert_called_once()
    @patch.object(audit, 'sleep')
    @patch.object(audit, 'urlopen')
    def test_missing_route_fails_without_retry(self, request, wait):
        request.side_effect = HTTPError(audit.BASE,404,'Not Found',{},None)
        result = audit.live('missing.pdf')
        self.assertEqual(result['status'], 'FAIL')
        self.assertEqual(result['attempts'], 1)
        wait.assert_not_called()
    @patch.object(audit, 'sleep')
    @patch.object(audit, 'urlopen')
    def test_revision_mismatch_is_not_a_pass(self, request, wait):
        request.side_effect = [Response(b'{"commit":"old"}') for _ in range(6)]
        result = audit.live('release-revision.json', 'a'*40)
        self.assertEqual(result['status'], 'FAIL')
        self.assertEqual(result['attempts'], 6)
    @patch.object(audit, 'sleep')
    @patch.object(audit, 'urlopen')
    def test_revision_convergence_is_recorded(self, request, wait):
        request.side_effect = [Response(b'{"commit":"old"}'),
                               Response(('{"commit":"'+'a'*40+'"}').encode())]
        result = audit.live('release-revision.json', 'a'*40)
        self.assertEqual(result['status'], 'PASS')
        self.assertEqual(result['attempts'], 2)
        self.assertEqual(len(result['prior_errors']), 1)
