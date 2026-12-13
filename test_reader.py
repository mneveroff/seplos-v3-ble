import asyncio
import struct
import unittest
from unittest.mock import AsyncMock, patch

import seplos_ble as b


class Decoder(unittest.TestCase):
    def test_requests(self):
        for i, key, expected in [
            (0, "stack", "00042000001a7bd0"),
            (1, "status", "01041000001134c6"),
            (1, "cells", "01041100001a74fd"),
            (1, "flags", "010112000090391e"),
        ]:
            self.assertEqual(b.request(i, key).hex(), expected)
        for index, key in [(0, "cells"), (1, "stack"), (17, "status")]:
            with self.assertRaises(ValueError):
                b.request(index, key)

    def test_stack(self):
        body = struct.pack(">26H", 5310, 0, 65458, 65535, *([0] * 18), 4, 2, 852, 1000)
        self.assertEqual(b.stack(body)["current"], -7.8)
        self.assertEqual(b.stack(body)["soc"], 85.2)
        with self.assertRaises(ValueError):
            b.stack(bytes(52))

    def test_current_recommendations(self):
        data = [0] * 26
        data[12:20] = [15, 0, 8, 0, 3200, 0, 135, 0]
        data[22] = 4
        result = b.stack(struct.pack(">26H", *data))
        self.assertEqual(result["recommended_charge_a"], 13.5)
        self.assertEqual(result["recommended_discharge_a"], 320)
        self.assertEqual(result["protected_mask"], 8)
        status = struct.pack(">17H", *([0] * 15), 80, 0)
        p = b.pack(4, status, bytes(52), bytes(18))
        self.assertEqual(p["recommended_charge_a"], 0)
        self.assertEqual(p["recommended_discharge_a"], 80)

    def test_pack(self):
        flags = bytearray(18)
        flags[2] = 8
        flags[6] = 8
        flags[7] = 128
        flags[9] = 2
        flags[15] = 1
        status = struct.pack(">Hh15H", 5311, -197, *([0] * 15))
        cells = struct.pack(">26H", 3320, *([3319] * 15), 3082, *([0] * 9))
        p = b.pack(4, status, cells, flags)
        self.assertEqual(p["balancing_cells"], [4, 16])
        self.assertEqual(p["cells_high"], [4])
        self.assertFalse(p["charge_fet"])
        self.assertTrue(p["discharge_fet"])
        self.assertEqual(p["alarms"], ["cell over voltage protection"])
        self.assertEqual(p["spread_mv"], 1)
        self.assertEqual(p["current"], -1.97)
        self.assertIsNone(p["cell_temps_c"][1])


class Transport(unittest.IsolatedAsyncioTestCase):
    async def reply(self, frame):
        queue = asyncio.Queue()

        async def send(_msg):
            for part in (frame[:1], frame[1:11], frame[11:]):
                queue.put_nowait(part)

        with patch.object(asyncio, "sleep", new=AsyncMock()):
            return await b.read(send, queue, 1, "flags")

    async def test_fragmented(self):
        raw = bytes([1, 1, 18]) + bytes(18)
        frame = raw + struct.pack("<H", b.crc16(raw))
        self.assertEqual(await self.reply(frame), bytes(18))
        for invalid in (
            frame + b"x",
            frame[:-1] + bytes([frame[-1] ^ 1]),
            b"\x02" + frame[1:],
            b"\x01\x81\x02",
        ):
            with self.assertRaises(ValueError):
                await self.reply(invalid)

    async def test_missing_reply(self):
        with (
            patch.object(asyncio, "timeout", lambda _: asyncio.timeout_at(0)),
            self.assertRaises(TimeoutError),
        ):
            await self.reply(b"")
