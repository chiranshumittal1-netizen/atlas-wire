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

TOPICS['post-quantum-cryptography']={
 'title':'What is post-quantum cryptography, and why does it matter?',
 'aliases':('post quantum','post-quantum','quantum cryptography','quantum-resistant','pqc'),
 'description':'Understand why post-quantum cryptography is being standardized, how it differs from quantum technology itself, and what the transition means for digital trust.',
 'sources':{'NIST: Post-quantum cryptography explained':'https://www.nist.gov/cybersecurity-and-privacy/what-post-quantum-cryptography','NIST: Finalized standards announcement':'https://www.nist.gov/news-events/news/2024/08/nist-releases-first-3-finalized-post-quantum-encryption-standards','NIST NCCoE: Migration questions':'https://pages.nist.gov/nccoe-migration-post-quantum-cryptography/FAQ/'},
 'facts':{
 'meaning':('What the term actually means','Post-quantum cryptography, or PQC, describes new approaches to protecting digital communications from the capabilities of future quantum computers. The phrase is a label for cryptographic methods rather than a claim that every computer using them must itself be quantum. The purpose is to keep ordinary digital communication trustworthy as computer capabilities develop. It is a field of security engineering, not a separate kind of internet.','NIST: Post-quantum cryptography explained'),
 'why':('Why computer advances change the security picture','Many widely deployed public-key methods depend on mathematical problems that are difficult for conventional computers to solve. A sufficiently capable future quantum computer could challenge some of these methods. Researchers are therefore developing alternatives that depend on different mathematical assumptions. This is a reason to prepare for a possible future capability, not evidence that today’s encrypted messages have all suddenly become insecure.','NIST NCCoE: Migration questions'),
 'distinction':('Confidentiality is different from authenticity','A protected conversation and a verified digital signature address different questions. The first asks whether someone who is not intended to read the information can understand it. The second asks whether a message or document can be authenticated. NIST’s finalized post-quantum standards cover both key establishment and signatures. Neither function alone guarantees that every aspect of a system or organization is secure.','NIST: Finalized standards announcement'),
 'time':('Why the transition is not just about tomorrow','Consider information that needs to remain confidential for a long period, such as records that will still matter years from now. The security question includes not only the strength of protection today, but how that protection holds up over the information’s useful life. This is why the transition is being discussed before a sufficiently powerful quantum computer has appeared.','NIST: Post-quantum cryptography explained'),
 'adoption':('What a standard does — and does not do','NIST announced its first three finalized post-quantum encryption standards in August 2024. A standardized algorithm gives technology developers a common reference, but publication of a standard is not the same as all existing devices adopting it. Migration involves changes to software, products and systems that rely on cryptography. Adoption timelines can differ by organization, product and the kind of data being protected.','NIST: Finalized standards announcement'),
 'example':('How to read a post-quantum technology announcement','If news coverage says a service adopted a post-quantum method, look for what the announcement actually describes: protection of communications, verification of signatures, or a wider migration plan. Those are different achievements. The most useful reporting identifies which part of the system has changed rather than implying the label guarantees absolute security. NIST’s explanations and migration references provide context for interpreting such news.','NIST NCCoE: Migration questions')},
 'related':'Technology.html'}

TOPICS['new-year-time-zones']={
 'title':'Why New Year arrives at different times around the world',
 'aliases':('new year count','new year calendar','2027 calendar','time zone','date line','new year arrives'),
 'description':'Why midnight and New Year arrive at different moments worldwide, how UTC offsets work, and how the International Date Line separates calendar dates.',
 'sources':{'NIST: Local time and daylight saving':'https://www.nist.gov/pml/time-and-frequency-division/local-time-faqs','US Naval Observatory: International Date Line':'https://aa.usno.navy.mil/faq/international_date','IANA: Time Zone Database':'https://www.iana.org/time-zones'},
 'facts':{
 'midnight':('Midnight is local, not a global instant','When a clock reaches midnight on December 31, its calendar rolls forward to January 1. Clocks in other time zones need not show midnight at the same moment. The basic idea of time zones reflects the rotation of Earth: dividing a full turn into 24 hours gives a starting point of 15 degrees of longitude per hour. Actual civil time boundaries are more complicated than this geometric model.','NIST: Local time and daylight saving'),
 'offset':('Read the UTC offset before comparing times','An offset indicates how far a local clock is ahead of or behind Coordinated Universal Time. For example, take 14:00 UTC on December 31. A clock set to UTC+10 reads midnight on January 1; a clock set to UTC−5 reads 09:00 on December 31. These are two readings at one instant, not two successive events. By 05:00 UTC on January 1, the UTC−5 clock reaches midnight as well.','NIST: Local time and daylight saving'),
 'dateline':('Why the date changes across the Pacific','The International Date Line is a conventional boundary for the calendar date. It lies broadly opposite Greenwich, but bends to account for local circumstances. A traveler crossing the line westward advances the calendar date by a day; crossing eastward moves it back a day. The date change is a convention, not an abrupt physical change in sunlight or Earth’s rotation.','US Naval Observatory: International Date Line'),
 'rules':('Time zones are not identical strips on a map','Governments can choose civil time rules, including the borders between zones and the dates when seasonal clock changes apply. This means it is not safe to assume a city’s time from its longitude alone or infer its offset from a neighboring country. A place may use different offsets at different times of year.','NIST: Local time and daylight saving'),
 'devices':('How devices keep local time consistent','The IANA Time Zone Database maintains location-specific time rules and their history. When civil authorities revise those rules, software and operating systems can receive updated data. A calendar appointment stored with the correct location-based zone can therefore be converted to local time using the rules for the relevant date. An offset alone describes the relationship to UTC at a particular moment.','IANA: Time Zone Database'),
 'news':('A practical guide to international news timestamps','For a countdown, event announcement or breaking-news update, look for the complete date, time and UTC offset. If a report supplies only a time of day, find the location and date before comparing it with other reports. This avoids confusing a single event with multiple events just because different countries label the same instant with different calendar dates.','IANA: Time Zone Database')},
 'related':'World.html'}

TOPICS['aurora-forecast']={
 'title':'How to read an aurora forecast and the Kp index',
 'aliases':('aurora forecast','northern lights','southern lights','geomagnetic storm','kp index'),
 'description':'Learn why the northern and southern lights occur, how to interpret the Kp index and forecast maps, and why a high index cannot promise a local sighting.',
 'sources':{'NASA: Aurora science':'https://science.nasa.gov/sun/auroras/','NASA: Finding and photographing auroras':'https://science.nasa.gov/feature/nasas-guide-to-finding-and-photographing-auroras/','NOAA: Short-term aurora forecast':'https://www.spaceweather.gov/products/aurora-30-minute-forecast'},
 'facts':{
 'meaning':('Why the sky glows','Energy from the solar wind can build up in the region controlled by Earth’s magnetic field. When energetic particles eventually reach the upper atmosphere, collisions transfer some of that energy to gases. Those gases give off light as they return to lower energy levels. Auroras are therefore part of the interaction between Earth and the Sun, not reflections of sunlight on clouds.','NASA: Aurora science'),
 'colour':('What the colours tell us','Light from excited oxygen can appear green or red, depending partly on altitude and the energy of the interaction. Nitrogen can contribute blue or pink tones. The combined colours visible from a particular place depend on the emissions along the observer’s line of sight. A green photograph alone does not reveal how strong a geomagnetic storm was.','NASA: Aurora science'),
 'index':('Kp: a broad indicator, not a local timetable','The Kp index summarizes geomagnetic activity on a scale running from zero to nine. Larger values generally point toward a greater chance that auroral displays could extend farther from the poles. But Kp is not a clock predicting exactly when light will appear above one town. Treat it as context for the overall space-weather conditions and use location-specific information for viewing.','NASA: Finding and photographing auroras'),
 'map':('Read the forecast map and its timestamp','NOAA publishes maps for both hemispheres based on a model of expected auroral activity. The usual short-term outlook extends roughly half an hour to an hour and a half, depending on solar-wind travel time; when actual upstream data are unavailable, the substitute calculation has no advance lead time. The shaded area is a model estimate. Check the hemisphere, time and map legend before interpreting its colours.','NOAA: Short-term aurora forecast'),
 'conditions':('An aurora can be present but hard to see','A bright aurora may be visible near the horizon even if the active area is not directly overhead. Daylight, cloud cover and the brightness of the surroundings make local visibility a separate question from geomagnetic activity. Use a safe, dark viewing location with a clear horizon, and check the local weather as well as the space-weather forecast.','NASA: Finding and photographing auroras'),
 'example':('A simple way to interpret tonight’s headlines','Suppose a report announces elevated geomagnetic activity. Before assuming you will see northern lights, check when the notice was issued and whether the updated forecast map shows activity near your part of the world. Then consider whether it will be dark and clear there. These checks help you distinguish a promising opportunity from a prediction that applies to some other place or time.','NOAA: Short-term aurora forecast')},
 'related':'Science.html'}

TOPICS['tornado-watch-warning']={
 'title':'Tornado watch vs warning: how to read US weather alerts',
 'aliases':('tornado watch','tornado warning','tornado emergency','tornado alerts'),
 'description':'Understand what a tornado watch, warning and emergency mean in the United States, how their areas differ, and why local official warnings take priority.',
 'sources':{'NWS: Understand tornado alerts':'https://www.weather.gov/safety/tornado-ww','NWS: Severe weather questions':'https://www.weather.gov/rnk/FAQSevereWx','NOAA: Staying ahead of storms':'https://www.noaa.gov/jetstream/thunderstorms/staying-ahead-of-storms','NSSL: Tornado questions':'https://www.nssl.noaa.gov/education/svrwx101/tornadoes/faq/'},
 'facts':{
 'watch':('A watch describes conditions that could produce tornadoes','In the United States, the Storm Prediction Center identifies areas where the atmosphere may support tornado development. A watch can span multiple counties because the potential threat is regional rather than a confirmed single storm path. Its purpose is to put people on notice to prepare for possible severe weather. A watch does not predict a tornado at every location inside its boundary.','NOAA: Staying ahead of storms'),
 'warning':('A warning calls for immediate action','Local National Weather Service offices issue warnings when evidence from radar or observers indicates a tornado threat. A warning covering your location is a reason to shelter immediately, not to wait for visual confirmation. Follow the official local instructions; move away from windows to an interior space on the lowest level of a robust building. If in a mobile home, vehicle or outdoors, seek the nearest substantial shelter.','NWS: Understand tornado alerts'),
 'area':('Why the areas can look different on a map','A warning may focus on a much smaller area than a watch because forecasters are assessing the path of a particular storm. Radar evidence can support a warning even when no observer has confirmed a funnel on the ground. Warning boundaries represent an assessment of a threat, not a precise promise about the location of damage.','NSSL: Tornado questions'),
 'sequence':('There does not have to be a watch first','Watch and warning are separate alert products, not mandatory steps in a countdown. A local storm can become dangerous even when widespread conditions have not supported issuance of a watch. An official warning can therefore appear without a prior watch covering that location. The warning still warrants the same urgency.','NWS: Severe weather questions'),
 'emergency':('A tornado emergency is a particularly serious warning','The National Weather Service reserves its highest tornado alert for an exceptionally dangerous situation involving a violent tornado and a severe threat to people and property. It is not a routine part of every storm. Never wait for this highest designation before taking shelter under a tornado warning.','NWS: Understand tornado alerts'),
 'example':('Check the original alert, not a screenshot','If a news report mentions a watch or a warning, use the official alert to establish the affected locations and valid period. An old screenshot may not reflect the present situation. This article explains US alert terminology; it is not a live warning or a local forecast. For current alerts and instructions, consult your local National Weather Service office and https://www.weather.gov/.','NOAA: Staying ahead of storms')},
 'related':'earth.html'}

TOPICS['quadrantid-meteor-shower']={
 'title':'Quadrantid meteor shower: why the peak is so brief',
 'aliases':('quadrantid','meteor shower peak','zenithal hourly rate','meteor radiant'),
 'description':'Understand the Quadrantid meteor shower, its short early-January peak, apparent radiant and the difference between an ideal hourly rate and what you may see.',
 'sources':{'NASA: Quadrantids':'https://science.nasa.gov/solar-system/meteors-meteorites/quadrantids/','NASA: Meteor showers':'https://science.nasa.gov/solar-system/meteors-meteorites/meteor-showers/','IMO: Observing major meteor showers':'https://www.imo.net/observations/methods/visual-observation/major/'},
 'facts':{
 'origin':('A streak of light, not a falling star','A meteor shower takes place when Earth moves through the trail of small particles left by an object in the solar system. When a particle enters the atmosphere, its intense interaction with the air produces a visible streak. Some of the dust trails that give rise to showers originate from asteroids rather than comets. Repeated encounters with a trail explain why many named showers return each year.','NASA: Meteor showers'),
 'peak':('Why the Quadrantids peak for only a few hours','The Quadrantids arrive annually around the beginning of January and are associated with asteroid 2003 EH1. Earth crosses the relatively narrow particle stream at a steep angle, which results in a brief period of maximum activity. For comparison, a wider stream can keep Earth encountering elevated numbers of particles for longer. A peak date is therefore more useful when understood alongside the expected duration of the maximum.','NASA: Quadrantids'),
 'radiant':('The radiant is a direction, not the source','Tracing the apparent paths of the Quadrantid meteors backward leads toward a common region near the modern constellation Boötes. Their name comes from a historical constellation no longer on the modern list. The stars in that region are not shedding the particles; the apparent convergence is a perspective effect. Meteor streaks can appear in other parts of the sky too.','NASA: Quadrantids'),
 'rate':('What an ideal hourly rate measures','Astronomers use the zenithal hourly rate, or ZHR, to compare shower activity under standardized viewing conditions. It describes an idealized hourly count for dark, clear skies with the radiant directly overhead. A particular observer may count much less, especially if the radiant is low. Moonlight, haze and artificial lighting can hide fainter meteors, even when the actual shower activity is strong.','IMO: Observing major meteor showers'),
 'conditions':('A good observing window is local','The Quadrantids generally favor observers in the Northern Hemisphere during nighttime and the hours before dawn. However, a short maximum may occur at a time when a particular location is already in daylight. A weather forecast and the expected elevation of the radiant can help distinguish the global peak from an opportunity that is realistically visible locally.','NASA: Quadrantids'),
 'example':('Read the date and conditions together','NASA lists the 2027 Quadrantid peak night as January 3–4. That is a dated annual estimate, not a guarantee of local visibility. For later years, refer to the updated annual calendar rather than reusing this date. When assessing a meteor-shower headline, compare the published peak with your location, sky darkness and weather.','NASA: Meteor showers')},
 'related':'Science.html'}

TOPICS['ramadan-moon-calendar']={
 'title':'Why Ramadan changes dates: the Moon, calendar and 2027 estimate',
 'aliases':('ramadan','islamic calendar','lunar calendar','crescent moon','moon sighting','eid date'),
 'description':'Why Ramadan shifts earlier on the Gregorian calendar each year, how the crescent is observed, and why February 8, 2027 is an estimate rather than a universal start date.',
 'sources':{'US Naval Observatory: Islamic calendar':'https://aa.usno.navy.mil/faq/islamic','Royal Observatory Greenwich: New crescent Moon':'https://www.rmg.co.uk/stories/space-astronomy/how-sight-new-crescent-moon','US Naval Observatory: Crescent visibility':'https://aa.usno.navy.mil/faq/crescent','US Naval Observatory: 2027 calculated observances':'https://aa.usno.navy.mil/calculated/observances/islamic?year=2027'},
 'facts':{
 'answer':('Why the dates move','Ramadan is month nine of the Islamic calendar. Because twelve lunar months total roughly 354 days, rather than the approximately 365 days of a solar year, the month generally arrives about eleven days earlier in the Gregorian calendar each year. The religious month itself has not moved within the Islamic calendar.','US Naval Observatory: Islamic calendar'),
 'phases':('New Moon and visible crescent are not the same event','The astronomical New Moon marks a particular Sun–Moon alignment. The first slender waxing crescent becomes visible later, as the Moon moves away from the Sun in the sky. From Earth we see reflected sunlight on a changing portion of the lunar face. Observing the crescent is a different question from calculating the alignment.','Royal Observatory Greenwich: New crescent Moon'),
 'length':('Why the month may be 29 or 30 days','The cycle of lunar phases lasts about 29.5 days, but calendars count whole days. In communities that establish months by observation, the search for the next crescent on the twenty-ninth evening helps determine whether the current month finishes after 29 or 30 days. This explains why Ramadan does not always have the same number of days.','Royal Observatory Greenwich: New crescent Moon'),
 'visibility':('The same Moon can be harder to see in different places','Imagine two observers on the same evening. One has a clear view toward the western horizon after sunset; another has low clouds or a shallower lunar angle above the horizon. The second observer may be unable to see the crescent even though the astronomical phase is the same. Predicting lunar visibility requires more than knowing the exact time of New Moon.','US Naval Observatory: Crescent visibility'),
 'communities':('Why local calendars can differ','Some communities follow local observations; others follow a calendar announced elsewhere or use a different calculation method. A published date for one city or country therefore does not settle the date for everyone, even within the same country. Check the organization whose calendar applies to your community rather than interpreting a different date as a mistake.','Royal Observatory Greenwich: New crescent Moon'),
 'estimate':('What the 2027 calendar estimate means','The U.S. Naval Observatory’s tabular calendar gives February 8, 2027 as the first day of Ramadan 1448 AH, with the preceding sunset marking the beginning of that calendar day. This is a calculated reference date, not a confirmation of a local crescent sighting. Treat February 8 as an estimate and consult the relevant local announcement closer to the observance.','US Naval Observatory: 2027 calculated observances')},
 'related':'Science.html'}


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
