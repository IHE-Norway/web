import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from lxml import html
import profilecheck as p

class ProfileCheckTests(unittest.TestCase):
    def test_exact_profile_not_option(self):
        self.assertTrue(p.exact_code("Basic Audit Log Patterns (BALP) Release 1.1.4","BALP"))
        self.assertFalse(p.exact_code("Cross-Community Patient Discovery (XCPD) Health Data Locator and Revoke Option","XCPD"))
        self.assertFalse(p.exact_code("Cross-Enterprise Document Sharing for Imaging (XDS-I) - Deprecated and replaced with XDS-I.b","XDS-I.b"))

    def test_eu_exact_card_not_neighbour(self):
        content = html.fromstring("""<div><div class="spec-button"><p>🟡Ballot</p><a href="https://euridice.org/one/">One</a></div><div class="spec-button"><p>🟢Published</p><a href="https://euridice.org/two/">Two</a></div></div>""")
        self.assertEqual(p.eu_status(content,"one")["status"],"Ballot")
        self.assertEqual(p.eu_status(content,"two")["status"],"Published")
        with self.assertRaises(ValueError): p.eu_status(content,"missing")

    def test_conflicting_domain_status(self):
        content=html.fromstring("""<div><div class="callout"><h2>Public Comment</h2><ul><li><a href="https://profiles.ihe.net/RAD/A/">Test (A)</a></li></ul></div><div class="callout"><h2>Supplements for Trial Implementation</h2><ul><li><a href="https://profiles.ihe.net/RAD/A/">Test (A)</a></li></ul></div></div>""")
        with self.assertRaisesRegex(ValueError,"Motstridende"): p.domain_status(content,"A","https://profiles.ihe.net/RAD/A/","RAD")

    def test_final_text_from_profile_list(self):
        content=html.fromstring('<div class="callout"><h2>Technical Framework (Revision 23)</h2><ul><li>Test (A) - Added 2025-01-01</li></ul></div>')
        self.assertEqual(p.domain_status(content,"A","https://profiles.ihe.net/RAD/","RAD")["status"],"Final Text")

    def test_package_ci_not_published(self):
        package={"package-id":"hl7.fhir.eu.example","canonical":"http://hl7.eu/fhir/example","list":[{"version":"current","status":"ci-build","current":True},{"version":"1.0.0","status":"trial-use","date":"2026-01-01","path":"http://hl7.eu/fhir/example/1.0.0","current":True}]}
        with patch.object(p,"get",return_value=json.dumps(package).encode()):
            row=p.package_info("https://hl7.eu/fhir/example/","hl7.fhir.eu.")
        self.assertEqual(row["version"],"1.0.0")
        self.assertEqual(row["package_status"],"trial-use")

    def test_unavailable_retains_prior(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);(root/"_profiles").mkdir();(root/"_data").mkdir()
            (root/"_profiles/a.md").write_text('---\nshort: A\ndomain: RAD\nsource_url: "https://profiles.ihe.net/RAD/A/"\n---\n')
            (root/"_data/eu_guides.json").write_text(json.dumps({"guides":[{"id":"patient-summary"}]}))
            old={"ihe":{"a":{"status":"Trial Implementation"}},"eu":{"patient-summary":{"status":"Ballot"}}}
            with patch.object(p,"get",side_effect=OSError("unavailable")):
                current,warnings,_,_=p.collect(root,old)
            self.assertEqual(current,old)
            self.assertEqual(len(warnings),2)

if __name__=="__main__":
    unittest.main()
