import unittest
from eventwatch import parse_ical, parse_webinars, combine, merge

FEED = """BEGIN:VCALENDAR
VERSION:2.0
BEGIN:VEVENT
UID:abc
SUMMARY:IHE-Europe Connectathon Week 2027
DTSTART;VALUE=DATE:20270419
DTEND;VALUE=DATE:20270424
LOCATION:The Hague\\, Netherlands
URL:https://euridice.org/event/connectathon/
END:VEVENT
BEGIN:VEVENT
UID:xyz
SUMMARY:Webinar
DTSTART:20270112T100000Z
DTEND:20270112T110000Z
END:VEVENT
END:VCALENDAR
"""
HTML = """<html><h1>IHE-Europe Webinars</h1><blockquote><h2>Get ready for EHDS</h2>
<ul><li>8 July 2027, 12:00-14:15: Part I (English)</li><li>9 July 2027, 12:00-14:00: Part II</li></ul>
</blockquote><h2>Archive</h2><p>18 November 2023</p></html>"""

class TestEvents(unittest.TestCase):
    def test_ical_all_day_and_timezone(self):
        a,b=parse_ical(FEED)
        self.assertEqual(a["event_end"],"2027-04-23")
        self.assertEqual(a["venue"],"The Hague, Netherlands")
        self.assertEqual(b["event_time"],"11:00")
        self.assertEqual(b["external_url"],"https://euridice.org/events/")
    def test_cancel(self):
        self.assertEqual(len(parse_ical(FEED.replace("UID:abc","UID:abc\nSTATUS:CANCELLED"))),1)
    def test_bad_calendar(self):
        with self.assertRaises(ValueError): parse_ical("<html>blocked</html>")
    def test_webinars(self):
        r=parse_webinars(HTML)
        self.assertEqual([e["event_date"] for e in r],["2027-07-08","2027-07-09"])
        self.assertTrue(r[0]["title"].endswith("Part I"))
    def test_bad_html(self):
        with self.assertRaises(ValueError): parse_webinars("<h1>Forbidden</h1>")
    def test_merge(self):
        a,b=parse_ical(FEED)
        self.assertEqual(merge([a,b],[],"2027-02-01"),[b])
    def test_dedupe_and_reference(self):
        a,b=parse_ical(FEED)
        a2=dict(a,id="ihe:test",source="IHE Europe")
        result=combine({"EURIDICE":[a,b],"IHE Europe":[a2]})
        self.assertEqual(len(result),2)
        self.assertEqual(result[1]["editorial_url"],"/nyheter/arrangementer/connectathon-2027/")

if __name__=="__main__": unittest.main()
