import unittest
from blog_agent import candidates, validate_draft

class BlogAgentTests(unittest.TestCase):
 def test_candidates_rank_only_allowed_original_topics(self):
  rows=[{'keyword':'earthquake magnitude','impressions':150,'position':9},{'keyword':'best loan rates','impressions':900,'position':8}]
  self.assertEqual(candidates(rows,[])[0]['id'],'earthquake-magnitude')
  self.assertNotIn('loan',str(candidates(rows,[])).lower())
 def test_unsupported_fact_is_held(self):
  self.assertFalse(validate_draft('earthquake-magnitude',{'fact_ids':['made-up'],'title':'Read the earthquake map'})['eligible'])
 def test_valid_source_grounded_structure(self):
  self.assertTrue(validate_draft('earthquake-magnitude',{'fact_ids':['meaning','local','scale','map','example'],'title':'How to read earthquake magnitude and shaking'})['eligible'])
 def test_duplicate_facts_are_held(self):
  self.assertFalse(validate_draft('earthquake-magnitude',{'fact_ids':['meaning']*5,'title':'How to read earthquake magnitude and shaking'})['eligible'])
 def test_misleading_title_is_held(self):
  self.assertFalse(validate_draft('earthquake-magnitude',{'fact_ids':['meaning','local','scale','map','example'],'title':'Earthquake predicted tomorrow'})['eligible'])
