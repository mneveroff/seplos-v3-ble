import unittest
from types import SimpleNamespace as NS
from unittest.mock import AsyncMock, patch

import picker


class PickerTests(unittest.IsolatedAsyncioTestCase):
    @patch("bleak.BleakScanner.discover", new_callable=AsyncMock)
    async def test_service_and_ambiguity(self, scan):
        from bleak.uuids import normalize_uuid_str
        scan.return_value = {
            i: (NS(name=None), NS(local_name=n, service_uuids=[normalize_uuid_str(u)]))
            for i, (n, u) in enumerate([("demo", "fff0"), ("other", "180f"),
                                        ("demo", "fff0"), (None, "fff0"), ("bad\n", "fff0")])
        }
        self.assertEqual(await picker.candidates(), [("demo", 2)])
