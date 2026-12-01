import unittest
from core import TripleClick, parse_lines, decode_answer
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
if __name__=='__main__':unittest.main()

