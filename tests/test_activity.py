import unittest

from discord_rpc_switcher.activity import Activity, ActivityError, Button


class ActivityTests(unittest.TestCase):
    def test_minimal_activity_payload(self) -> None:
        payload = Activity(details="Writing tests", state="Python", activity_type="playing").to_payload()

        self.assertEqual(payload["details"], "Writing tests")
        self.assertEqual(payload["state"], "Python")
        self.assertEqual(payload["type"], 0)

    def test_activity_type_mapping(self) -> None:
        payload = Activity(details="Lo-fi", activity_type="listening").to_payload()

        self.assertEqual(payload["type"], 2)

    def test_party_validation(self) -> None:
        with self.assertRaises(ActivityError):
            Activity(details="Lobby", party_size=2).to_payload()

    def test_party_payload(self) -> None:
        payload = Activity(details="Lobby", party_id="abc", party_size=2, party_max=5).to_payload()

        self.assertEqual(payload["party"]["id"], "abc")
        self.assertEqual(payload["party"]["size"], [2, 5])

    def test_button_url_must_be_http(self) -> None:
        with self.assertRaises(ActivityError):
            Activity(details="Docs", buttons=(Button(label="Docs", url="file:///tmp/x"),)).to_payload()

    def test_empty_activity_is_rejected(self) -> None:
        with self.assertRaises(ActivityError):
            Activity().to_payload()


if __name__ == "__main__":
    unittest.main()
