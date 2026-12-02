import unittest
from core import (TripleClick, parse_lines, decode_answer, recognize, solve,
                  OCRError, ModelConnectionError, ModelResponseError)
from unittest.mock import patch, MagicMock
import io
import json
import urllib.error
B=(1,2,30,40)
class CoreTests(unittest.TestCase):
    def setUp(self):self.q=parse_lines([('Soru?',B),('A. Bir',B),('B. İki',B),('devam',B)])
    def test_parse(self):self.assertEqual(self.q.choices[1].text,'İki devam')
    def test_duplicate(self):
        with self.assertRaises(ValueError):parse_lines([('Soru?',B),('A. a',B),('A. b',B)])
    def test_missing(self):
        with self.assertRaises(ValueError):parse_lines([('Soru?',B),('A. a',B),('C. c',B)])
    def test_click(self):
        click=TripleClick();self.assertFalse(click.feed(0));self.assertFalse(click.feed(.2));self.assertTrue(click.feed(.5));self.assertFalse(click.feed(.6))
    def test_slow_click(self):
        click=TripleClick();self.assertFalse(click.feed(0));self.assertFalse(click.feed(1));self.assertFalse(click.feed(2))
    def test_valid_answer(self):self.assertEqual(decode_answer('{"choice":"B","explanation":"İki"}',self.q.choices).choice,'B')
    def test_unknown(self):self.assertIsNone(decode_answer('{"choice":null,"explanation":"Belirsiz"}',self.q.choices).choice)
    def test_invalid(self):
        with self.assertRaises(ValueError):decode_answer('{"choice":"E","explanation":"hata"}',self.q.choices)
    def test_missing_explanation(self):
        with self.assertRaises(ValueError):decode_answer('{"choice":"A"}',self.q.choices)
    def test_malformed(self):
        with self.assertRaises(ValueError):decode_answer('not json',self.q.choices)
    def test_wrapped_choice_box(self):
        q=parse_lines([('Soru?',B),('A. Bir',B),('B. İki',(5,50,25,65)),('devam',(2,68,40,84))])
        self.assertEqual(q.choices[1].box,(2,50,40,84))
    def test_missing_choice_is_not_uncertainty(self):
        with self.assertRaises(ValueError):
            decode_answer('{"explanation":"Eksik"}',self.q.choices)
    def test_extra_fields_rejected(self):
        with self.assertRaises(ValueError):
            decode_answer('{"choice":"A","explanation":"Bir","extra":true}',self.q.choices)
    def test_app_import(self):
        import app
        self.assertTrue(callable(app.App))
    @patch('pytesseract.image_to_data', side_effect=RuntimeError('OCR timeout'))
    def test_ocr_timeout(self, ocr):
        with self.assertRaises(OCRError):
            recognize(object())
        ocr.assert_called_once()
    @patch('pytesseract.image_to_data', return_value={'text':[]})
    def test_empty_ocr(self, ocr):
        with self.assertRaises(OCRError):
            recognize(object())
        ocr.assert_called_once()
    @patch('pytesseract.image_to_data', return_value={'text':['word']})
    def test_malformed_ocr(self, ocr):
        with self.assertRaises(OCRError):
            recognize(object())
        ocr.assert_called_once()
    @patch('core.time.sleep')
    @patch('core.urllib.request.build_opener')
    def test_transient_connection_retry(self, build, sleep):
        opener=build.return_value
        response=MagicMock()
        response.__enter__.return_value=io.BytesIO(json.dumps({'response':json.dumps({'choice':'B','explanation':'İki'})}).encode())
        opener.open.side_effect=[urllib.error.URLError('offline'), response]
        self.assertEqual(solve(self.q).choice,'B')
        self.assertEqual(opener.open.call_count,2)
        sleep.assert_called_once_with(1.0)
    @patch('core.time.sleep')
    @patch('core.urllib.request.build_opener')
    def test_connection_failure_is_bounded(self, build, sleep):
        build.return_value.open.side_effect=urllib.error.URLError('offline')
        with self.assertRaises(ModelConnectionError):
            solve(self.q,max_retries=2)
        self.assertEqual(build.return_value.open.call_count,2)
        sleep.assert_called_once()
    @patch('core.time.sleep')
    @patch('core.urllib.request.build_opener')
    def test_bad_model_response_not_retried(self, build, sleep):
        response=MagicMock()
        response.__enter__.return_value=io.BytesIO(b'[]')
        build.return_value.open.return_value=response
        with self.assertRaises(ModelResponseError):
            solve(self.q)
        build.return_value.open.assert_called_once()
        sleep.assert_not_called()
    def test_retry_bounds(self):
        for value in (0,4):
            with self.assertRaises(ValueError):
                solve(self.q,max_retries=value)
    def test_duplicate_json_fields_rejected(self):
        with self.assertRaises(ModelResponseError):
            decode_answer('{"choice":"A","choice":"B","explanation":"İki"}', self.q.choices)
    def test_oversized_answer_rejected(self):
        with self.assertRaises(ModelResponseError):
            decode_answer(json.dumps({'choice':'A','explanation':'x'*33000}), self.q.choices)
    @patch('core.urllib.request.build_opener')
    def test_oversized_transport_rejected(self, build):
        response=MagicMock()
        response.__enter__.return_value=io.BytesIO(b'x'*262145)
        build.return_value.open.return_value=response
        with self.assertRaises(ModelResponseError):
            solve(self.q)
        build.return_value.open.assert_called_once()
    def test_redirect_handler_does_not_forward(self):
        from core import _NoRedirect
        self.assertIsNone(_NoRedirect().redirect_request(None,None,307,'redirect',{},'https://example.invalid'))
if __name__=='__main__':unittest.main()

