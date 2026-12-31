import unittest,json,tempfile
from pathlib import Path
from war_room_policy import plan,apply,run,article_record,protected
BASE='https://atlas-wire-news.netlify.app'; NAME='story-1234567890abcdef.html'
PAGE='<title>True headline</title><script type="application/ld+json">{"@type":"NewsArticle","headline":"True headline"}</script><article><small>Science &nbsp; / &nbsp; Atlas Wire briefing</small><h1>True headline</h1><p>Important facts.</p><figcaption>AI illustration</figcaption><a href="https://example.com">Source</a></article>'
class Test(unittest.TestCase):
 def test_apply(self):
  pages={NAME:PAGE,'Science.html':'<h1>Science</h1>'};r,a=apply(pages,BASE,plan(pages,BASE))
  self.assertEqual(len(a),3);self.assertEqual(protected(r[NAME]),protected(PAGE));self.assertIn('BreadcrumbList',r[NAME]);self.assertEqual(article_record(r[NAME])[1]['headline'],'True headline');self.assertEqual(plan(r,BASE),[])
 def test_noindex(self):
  pages={NAME:PAGE.replace('</title>','</title><meta name="robots" content="noindex">'),'Science.html':'x'}
  self.assertEqual(plan(pages,BASE),[])
 def test_preserve_restrictive_robot(self):
  pages={NAME:PAGE.replace('</title>','</title><meta name="robots" content="max-image-preview:none">'),'Science.html':'x'}
  self.assertNotIn('allow_large_image_preview',[a['action'] for a in plan(pages,BASE)])
 def test_no_missing_section(self):
  self.assertNotIn('add_breadcrumb',[a['action'] for a in plan({NAME:PAGE},BASE)])
 def test_no_unsafe_file(self):
  self.assertEqual(plan({'other.html':PAGE,'Science.html':'x'},BASE),[])
if __name__=='__main__':unittest.main()
