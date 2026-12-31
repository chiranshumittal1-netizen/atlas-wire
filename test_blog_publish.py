import tempfile, unittest
from pathlib import Path
from blog_publish import publish
class PublishingTest(unittest.TestCase):
 def test_source_grounded_pages_and_hub_link_idempotent(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d); (p/'index.html').write_text('<html><head><title>Atlas</title></head><body><nav><a href="index.html">Front</a></nav><h1>Atlas</h1></body></html>'); (p/'Science.html').write_text('<h1>Science</h1>'); (p/'earth.html').write_text('<h1>Earth</h1>')
   self.assertEqual(publish(p,'https://atlas-wire-news.netlify.app'),2)
   article=(p/'explainer-earthquake-magnitude.html').read_text()
   self.assertIn('https://www.usgs.gov/',article); self.assertIn('"@type":"Article"',article); self.assertIn('href="earth.html"',article)
   self.assertEqual(publish(p,'https://atlas-wire-news.netlify.app'),2)
   self.assertEqual((p/'index.html').read_text().count('href="explainers.html"'),1)
   self.assertTrue((p/'explainers.html').is_file())
