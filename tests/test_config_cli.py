from pathlib import Path
import io
import unittest
from unittest.mock import patch

from discord_rpc_switcher.cli import main
from discord_rpc_switcher.config import load_profile


FIXTURES = Path(__file__).parent / "fixtures"


class ConfigCliTests(unittest.TestCase):
    def test_load_named_profile(self) -> None:
        profile = load_profile(FIXTURES / "profiles.json", "coding")

        self.assertEqual(profile.client_id, "123456789012345678")
        self.assertEqual(profile.activity.details, "Working on Discord RPC")

    def test_switch_dry_run(self) -> None:
        stdout = io.StringIO()
        with patch("sys.stdout", stdout):
            code = main(["switch", "coding", "--config", str(FIXTURES / "profiles.json"), "--dry-run"])

        self.assertEqual(code, 0)
        self.assertIn("Working on Discord RPC", stdout.getvalue())

    def test_send_dry_run(self) -> None:
        stdout = io.StringIO()
        with patch("sys.stdout", stdout):
            code = main(
                [
                    "send",
                    "--client-id",
                    "123",
                    "--details",
                    "Testing",
                    "--state",
                    "dry run",
                    "--button-label",
                    "Repo",
                    "--button-url",
                    "https://example.com",
                    "--dry-run",
                ]
            )

        self.assertEqual(code, 0)
        self.assertIn("Testing", stdout.getvalue())


if __name__ == "__main__":
    unittest.main()
