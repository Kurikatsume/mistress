import unittest
from audit import build_report

class AuditTests(unittest.TestCase):
    def setUp(self):
        self.devices = [
            {"id":"a", "name":"Panel", "config_entries":["c1"]},
            {"id":"b", "name":"Panel", "config_entry_id":"c2"},
            {"id":"z", "name":"Zigbee", "config_entries":["cz"]},
        ]
        self.entries = [
            {"entry_id":"c1", "domain":"tuya_local",
             "data":{"host":"192.0.2.1","local_key":"MUST_NOT_APPEAR"}},
            {"entry_id":"c2","domain":"tuya"},
            {"entry_id":"cz","domain":"zha"},
        ]
        self.entities = [
            {"entity_id":"light.panel", "device_id":"a", "config_entry_id":"c1"},
            {"entity_id":"light.panel_old", "device_id":"b", "config_entry_id":"c2"},
            {"entity_id":"sensor.optional", "device_id":"a", "disabled_by":"integration"},
            {"entity_id":"light.zigbee", "device_id":"z", "config_entry_id":"cz"},
            {"entity_id":"light.stale", "device_id":"missing", "config_entry_id":"missing"},
        ]
    def report(self, states=None):
        return build_report(self.devices, self.entities, self.entries, states)
    def test_off_is_available(self):
        r = self.report([{"entity_id":"light.panel","state":"off"}])
        self.assertTrue(r["devices"][0]["has_available_entity"])
    def test_missing_is_not_unavailable(self):
        self.assertEqual(self.report()["devices"][0]["entities"][0]["status"],"not_observed")
    def test_disabled_is_not_deleted(self):
        r = self.report()
        self.assertEqual(r["devices"][0]["entities"][1]["status"],"disabled")
        self.assertFalse(r["automatic_deletion_allowed"])
    def test_duplicates_are_hints(self):
        self.assertEqual(self.report()["duplicate_name_hints"][0]["device_ids"],["a","b"])
    def test_orphan(self):
        self.assertEqual(self.report()["inconsistent_entities"][0]["issues"],["missing_config_entry","missing_device"])
    def test_no_credentials(self):
        r = self.report()
        self.assertNotIn("MUST_NOT_APPEAR", str(r))
        self.assertEqual(r["devices"][0]["stored_ips"],["192.0.2.1"])
    def test_unavailable_distinct(self):
        r = self.report([{"entity_id":"light.panel_old","state":"unavailable"}])
        self.assertEqual(r["devices"][1]["entities"][0]["status"],"unavailable")
    def test_zigbee_preserved(self):
        self.assertEqual(self.report()["devices"][2]["integrations"],["zha"])

if __name__ == "__main__":
    unittest.main()
