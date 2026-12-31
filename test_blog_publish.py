import tempfile, unittest
from pathlib import Path
from blog_publish import publish
class PublishingTest(unittest.TestCase):
 def test_source_grounded_pages_and_hub_link_idempotent(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d); (p/'index.html').write_text('<html><head><title>Atlas</title></head><body><nav><a href="index.html">Front</a></nav><h1>Atlas</h1></body></html>'); (p/'Science.html').write_text('<h1>Science</h1>'); (p/'earth.html').write_text('<h1>Earth</h1>')
   self.assertEqual(publish(p,'https://atlas-wire-news.netlify.app'),3)
   article=(p/'explainer-earthquake-magnitude.html').read_text()
   self.assertIn('https://www.usgs.gov/',article); self.assertIn('"@type":"Article"',article); self.assertIn('href="earth.html"',article)
   self.assertEqual(publish(p,'https://atlas-wire-news.netlify.app'),3)
   self.assertEqual((p/'index.html').read_text().count('href="explainers.html"'),1)
   self.assertTrue((p/'explainers.html').is_file())
 def test_original_art_and_safe_blog_layout(self):
  import os
  from unittest.mock import patch
  with tempfile.TemporaryDirectory() as d:
   p=Path(d);(p/'index.html').write_text('<html><head><title>Atlas</title></head><body><nav></nav><h1>Atlas</h1></body></html>');(p/'Science.html').write_text('<nav></nav><h1>Science</h1>');(p/'earth.html').write_text('<h1>Earth</h1>')
   with patch.dict(os.environ,{'ENABLE_ADS':'yes','BLOG_ADS_APPROVED':'no','BLOG_CONSENT_READY':'no','ADSENSE_CLIENT':'ca-pub-1234567890123456'}):
    self.assertEqual(publish(p,'https://atlas-wire-news.netlify.app'),3)
   article=(p/'explainer-earthquake-magnitude.html').read_text();hub=(p/'explainers.html').read_text()
   self.assertTrue((p/'explainer-earthquake-magnitude.svg').is_file());self.assertTrue((p/'explainer-solar-lunar-eclipse.svg').is_file());self.assertNotEqual((p/'explainer-earthquake-magnitude.svg').read_text(),(p/'explainer-solar-lunar-eclipse.svg').read_text())
   self.assertIn('alt=',article);self.assertIn('width="1200"',article);self.assertIn('prefers-reduced-motion',article);self.assertIn('Atlas Lens',hub);self.assertNotIn('adsbygoogle.js',article);self.assertIn('preload="none"',article);self.assertIn('lens-earthquake-magnitude.mp4',article);self.assertTrue((p/'lens-earthquake-magnitude.mp4').is_file());self.assertTrue((p/'favicon.png').is_file());self.assertIn('rel="icon"', (p/'index.html').read_text());self.assertIn('href="explainers.html">Atlas Lens</a>',(p/'Science.html').read_text())
