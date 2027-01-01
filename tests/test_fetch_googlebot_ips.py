import importlib.util
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "fetch_googlebot_ips.py"
spec = importlib.util.spec_from_file_location("fetch_googlebot_ips", SCRIPT)
fetch_googlebot_ips = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fetch_googlebot_ips)


class FetchDataTest(unittest.TestCase):
    def test_fetch_data_uses_timeout_and_raises_for_http_errors(self):
        response = Mock()
        response.json.return_value = {"prefixes": []}
        with patch.object(fetch_googlebot_ips.requests, "get", return_value=response) as get:
            data = fetch_googlebot_ips.fetch_data(fetch_googlebot_ips.SOURCE_URL)

        get.assert_called_once_with(
            fetch_googlebot_ips.SOURCE_URL,
            timeout=fetch_googlebot_ips.REQUEST_TIMEOUT,
        )
        response.raise_for_status.assert_called_once_with()
        self.assertEqual(data, {"prefixes": []})


class ProcessIpsTest(unittest.TestCase):
    def test_process_ips_splits_address_families(self):
        data = {
            "prefixes": [
                {"ipv4Prefix": "66.249.64.0/27"},
                {"ipv6Prefix": "2001:4860:4801:10::/64"},
                {"service": "ignored"},
            ]
        }
        self.assertEqual(
            fetch_googlebot_ips.process_ips(data),
            (["66.249.64.0/27"], ["2001:4860:4801:10::/64"]),
        )

    def test_process_ips_rejects_invalid_prefixes(self):
        invalid_items = [
            {"ipv4Prefix": "not-a-cidr"},
            {"ipv4Prefix": "66.249.64.1/27"},
            {"ipv4Prefix": "2001:db8::/32"},
            {"ipv6Prefix": "192.0.2.0/24"},
            {"ipv6Prefix": "2001:db8::/129"},
            {"ipv4Prefix": 123},
        ]
        for item in invalid_items:
            with self.subTest(item=item):
                with self.assertRaises(ValueError):
                    fetch_googlebot_ips.process_ips({"prefixes": [item]})


if __name__ == "__main__":
    unittest.main()
