"""Source-grounded evergreen explainer planner. No live search metrics are invented.
Publication prose is assembled only from approved fact records, never unchecked model text.
"""
import re
from datetime import datetime, timezone
TOPICS={
 'earthquake-magnitude': {
  'title':'How to read earthquake magnitude and shaking',
  'aliases':('earthquake','magnitude','seismic','mercalli','shaking'),
  'description':'Understand earthquake magnitude, local shaking intensity and how to interpret a seismic map without confusing the two measures.',
  'sources':{
   'USGS magnitude and intensity':'https://www.usgs.gov/faqs/what-difference-between-earthquake-magnitude-and-earthquake-intensity-what-modified-mercalli',
   'USGS earthquake measurements':'https://www.usgs.gov/programs/earthquake-hazards/earthquake-magnitude-energy-release-and-shaking-intensity'},
  'facts':{
   'meaning':('One earthquake, one size estimate','Magnitude describes the size of an earthquake. Different measurement methods may initially report slightly different values, so a revised magnitude on a news map does not necessarily mean another earthquake has occurred.','USGS magnitude and intensity'),
   'local':('Why shaking varies from place to place','The intensity of shaking can vary within a single event. Two communities can report very different experiences of the same earthquake; local ground conditions and the event’s location help explain that difference.','USGS earthquake measurements'),
   'scale':('The scale is not linear','A change from magnitude 5 to 6 represents a tenfold change in recorded signal amplitude on a comparable magnitude scale. It is not simply one more unit of shaking felt by every observer.','USGS earthquake measurements'),
   'map':('Read the map legend first','A map of shaking intensity and a map of earthquake epicentres answer different questions. The first describes observed or estimated local shaking; the second identifies where the recorded events originated. Check which measure the legend uses before comparing colours or symbols.','USGS magnitude and intensity'),
   'example':('A practical reading example','Imagine that two cities see the same magnitude on a news map, but one reports stronger shaking. Both reports can be consistent: magnitude refers to the event, while intensity refers to conditions at a location. Compare the local intensity information rather than treating the magnitude as a city-level measurement.','USGS magnitude and intensity')},
  'related':'earth.html'},
 'solar-lunar-eclipse':{
  'title':'Solar and lunar eclipses: how they differ',
  'aliases':('solar eclipse','lunar eclipse','eclipse','moon shadow','astronomy'),
  'description':'Understand how the Sun, Earth and Moon line up during solar and lunar eclipses, and why the view differs by location.',
  'sources':{'NASA eclipse overview':'https://science.nasa.gov/eclipses/','NASA solar eclipse types':'https://science.nasa.gov/eclipses/types/','NASA Moon eclipses':'https://science.nasa.gov/moon/eclipses/'},
  'facts':{
   'solar':('Solar eclipse: the Moon in front','A solar eclipse occurs when the Moon moves between Earth and the Sun. Observers in the relevant part of the Moon’s shadow see some or all of the visible solar disk obscured.','NASA solar eclipse types'),
   'lunar':('Lunar eclipse: the Earth in front','A lunar eclipse occurs at full Moon when the alignment allows Earth’s shadow to cross the Moon. During some eclipses the normally bright lunar surface appears much darker or reddish.','NASA Moon eclipses'),
   'types':('Total, partial and annular are not interchangeable','In a total solar eclipse the lunar disk blocks the visible solar disk for observers in a narrow region. In an annular eclipse a bright outer ring remains visible. A partial eclipse covers only a portion of the solar disk.','NASA solar eclipse types'),
   'location':('Why the view depends on your location','Solar eclipses are visible from different geographical regions according to the path of the shadow. A headline announcing an eclipse does not establish what an observer at any particular location will see.','NASA eclipse overview'),
   'example':('A quick way to distinguish the events','When reading a report, identify which object is entering a shadow. If Earth’s shadow darkens the Moon, the report concerns a lunar eclipse. If the Moon blocks the Sun from a viewpoint on Earth, it concerns a solar eclipse. For local forecasts and observing guidance, start with NASA’s eclipse resources.','NASA eclipse overview')},
  'related':'Science.html'},
}
def candidates(query_rows,trend_rows):
 result=[]
 for slug,t in TOPICS.items():
  matches=[r for r in query_rows if isinstance(r,dict) and any(a in str(r.get('keyword',r.get('query',''))).lower() for a in t['aliases'])]
  trends=[str(r.get('topic',''))[:140] for r in trend_rows if isinstance(r,dict) and any(a in str(r.get('topic','')).lower() for a in t['aliases'])]
  score=sum(max(0,r.get('impressions',0)) for r in matches if isinstance(r.get('impressions'),(int,float)))
  result.append({'id':slug,'topic':t['title'],'impressions':score if matches else None,'trend_matches':len(trends),'source_count':len(t['sources']),'status':'Source-backed explainer ready','evidence':'Measured query' if matches else ('Trend match' if trends else 'Editorial evergreen candidate')})
 return sorted(result,key=lambda r:(-(r['impressions'] or 0),-r['trend_matches'],r['id']))
def validate_draft(slug,draft):
 t=TOPICS.get(slug); issues=[]
 if not t or not isinstance(draft,dict):return {'eligible':False,'issues':['Unknown topic or draft']}
 ids=draft.get('fact_ids',[])
 if draft.get('title')!=t['title']:issues.append('Title not in approved factual topic')
 if not isinstance(ids,list) or any(not isinstance(k,str) or k not in t['facts'] for k in ids) or len(ids)!=len(set(ids)) or set(ids)!=set(t['facts']):issues.append('Missing, repeated or unverified factual sections')
 if len(t['sources'])<2:issues.append('Too few primary source references')
 return {'eligible':not issues,'issues':issues}
def assemble(slug,draft=None):
 t=TOPICS[slug]
 d=draft or {'title':t['title'],'fact_ids':list(t['facts'])}
 gate=validate_draft(slug,d)
 if not gate['eligible']:return {'eligible':False,'issues':gate['issues']}
 return {'eligible':True,'id':slug,'title':t['title'],'description':t['description'],'sources':t['sources'],'sections':[{'heading':t['facts'][k][0],'text':t['facts'][k][1],'source':t['facts'][k][2]} for k in d['fact_ids']],'related':t['related']}
def report(query_rows,trend_rows):
 rows=candidates(query_rows,trend_rows)
 return {'checked_at':datetime.now(timezone.utc).isoformat(timespec='seconds'),'rows':rows,'ready':sum(assemble(x['id'])['eligible'] for x in rows),'policy':'Only source-grounded factual sections; editorial topic coverage, no manual approval per article, no paid model calls. Unverified or duplicate sections are held.'}
