"""One connection, one complete Seplos V3 stack snapshot."""

import asyncio
import datetime
import json
import os
import struct
import sys
from contextlib import asynccontextmanager

# Only these four read operations are supported. Coil counts are in bits.
BLOCKS = {
    "stack": (4, 0x2000, 26),
    "status": (4, 0x1000, 17),
    "cells": (4, 0x1100, 26),
    "flags": (1, 0x1200, 144),
}

TB02 = [
    "cell high voltage alarm",
    "cell over voltage protection",
    "cell low voltage alarm",
    "cell under voltage protection",
    "pack high voltage alarm",
    "pack over voltage protection",
    "pack low voltage alarm",
    "pack under voltage protection",
]
TB03 = [
    "charge high temp alarm",
    "charge over temp protection",
    "charge low temp alarm",
    "charge under temp protection",
    "discharge high temp alarm",
    "discharge over temp protection",
    "discharge low temp alarm",
    "discharge under temp protection",
]
TB04 = [
    "high ambient temp alarm",
    "over ambient temp protection",
    "low ambient temp alarm",
    "under ambient temp protection",
    "high power temp alarm",
    "over power temp protection",
    None,
    None,
]  # bit6 = cell low-temp heating (state, not a problem)
TB05 = [
    "charge current alarm",
    "charge over current protection",
    "charge 2nd-level current protection",
    "discharge current alarm",
    "discharge over current protection",
    "discharge 2nd-level over current protection",
    "output short circuit protection",
    None,
]
TB16 = [
    "output short latch-up",
    None,
    "2nd charge latch-up",
    "2nd discharge latch-up",
    None,
    None,
    None,
    None,
]
TB06 = [
    None,
    None,
    "SOC alarm",
    "SOC protection",
    "cell difference alarm",
    None,
    None,
    None,
]
TB15 = [
    "NTC fault",
    "AFE fault",
    "charge MOSFET fault",
    "discharge MOSFET fault",
    "cell fault",
    "break line fault",
    "key fault",
    "aerosol alarm",
]
STATES = [
    "discharging",
    "charging",
    "floating",
    "full",
    "standby",
    "off",
]  # TB09 bit order


def bits(byte, names):
    return [n for i, n in enumerate(names) if n and byte >> i & 1]


def crc16(b):
    c = 0xFFFF
    for x in b:
        c ^= x
        for _ in range(8):
            c = (c >> 1) ^ 0xA001 if c & 1 else c >> 1
    return c


def request(index, block):
    if not (index == 0 if block == "stack" else 1 <= index <= 16):
        raise ValueError("Invalid pack address")
    fn, start, count = BLOCKS[block]
    body = struct.pack(">BBHH", index, fn, start, count)
    return body + struct.pack("<H", crc16(body))


async def read(send, queue, index, block):
    msg = request(index, block)
    fn, _, count = BLOCKS[block]
    size = count * 2 if fn == 4 else count // 8
    await asyncio.sleep(0.35)
    if not queue.empty():
        raise ValueError("Unexpected data between requests")
    await send(msg)
    frame = bytearray()
    async with asyncio.timeout(6):
        while len(frame) < 5 + size:
            frame.extend(await queue.get())
            if len(frame) >= 3:
                if frame[:2] == bytes([index, fn | 128]):
                    raise ValueError(f"{block} read exception {frame[2]}")
                if frame[:3] != bytes([index, fn, size]):
                    raise ValueError(f"Unexpected {block} header")
    if len(frame) != size + 5 or crc16(frame):
        raise ValueError(f"Invalid {block} length or checksum")
    return bytes(frame[3:-2])


def stack(body):
    r = struct.unpack(">26H", body)
    if not 1 <= r[22] <= 16:
        raise ValueError("Unexpected pack count")
    return {
        "pack_count": r[22],
        "recommended_charge_a": (r[18] + 65536 * r[19]) / 10,
        "recommended_discharge_a": (r[16] + 65536 * r[17]) / 10,
        "online_mask": r[12] + 65536 * r[13],
        "protected_mask": r[14] + 65536 * r[15],
        "cycles": r[23],
        "soc": r[24] / 10,
        "soh": r[25] / 10,
        "voltage": (r[0] + 65536 * r[1]) / 100,
        "current": struct.unpack(">i", body[6:8] + body[4:6])[0] / 10,
    }


def pack(index, status, cells, flags):
    r = struct.unpack(">Hh15H", status)
    v = struct.unpack(">26H", cells)
    c = struct.unpack("18B", flags)

    def marked(offset):
        mask = int.from_bytes(flags[offset : offset + 2], "little")
        return [i + 1 for i in range(16) if mask & (1 << i)]

    def temp(raw):
        return round((raw * 10 - 27315) / 100, 1) if raw not in (0, 65535) else None

    alarms = [
        name
        for i, table in [
            (9, TB02),
            (10, TB03),
            (11, TB04),
            (12, TB05),
            (13, TB16),
            (14, TB06),
            (17, TB15),
        ]
        for name in bits(c[i], table)
    ]
    return {
        "pack": index,
        "voltage": r[0] / 100,
        "current": r[1] / 100,
        "remaining_ah": r[2] / 100,
        "capacity_ah": r[3] / 100,
        "recommended_charge_a": r[16],
        "recommended_discharge_a": r[15],
        "soc": r[5] / 10,
        "soh": r[6] / 10,
        "cycles": r[7],
        "cell_mv": list(v[:16]),
        "spread_mv": max(v[:16]) - min(v[:16]),
        "cell_temps_c": [temp(t) for t in v[16:20]],
        "ambient_c": temp(v[24]),
        "mosfet_c": temp(v[25]),
        "cells_low": marked(0),
        "cells_high": marked(2),
        "balancing_cells": marked(6),
        "states": bits(c[8], STATES),
        "charge_fet": bool(c[15] & 2),
        "discharge_fet": bool(c[15] & 1),
        "alarms": alarms,
        "raw_pic": flags.hex(),
    }


@asynccontextmanager
async def connection():
    """Yield a callable that reads one validated stack, then disconnect on exit."""
    from bleak import BleakClient, BleakScanner
    from bleak.uuids import normalize_uuid_str as uuid

    target = os.environ.get("SEPLOS_NAME", "").strip()
    if not target:
        raise ValueError("Set SEPLOS_NAME to your stack's exact advertised name")
    dev = await BleakScanner.find_device_by_filter(
        lambda d, a: (
            (a.local_name or d.name) == target and uuid("fff0") in a.service_uuids
        ),
        timeout=25,
    )
    if not dev:
        raise TimeoutError("Stack not advertising")
    async with BleakClient(dev, pair=False, timeout=15) as client:
        q = asyncio.Queue()
        await client.start_notify(uuid("fff1"), lambda _, b: q.put_nowait(bytes(b)))

        async def send(msg):
            await client.write_gatt_char(uuid("fff2"), msg, response=False)

        async def collect():
            started = datetime.datetime.now(datetime.UTC)
            data = stack(await read(send, q, 0, "stack"))
            blocks = {}
            for i in range(1, data["pack_count"] + 1):
                blocks[i] = [
                    await read(send, q, i, key) for key in ("status", "cells", "flags")
                ]
            data["completed_utc"] = datetime.datetime.now(datetime.UTC).isoformat()
            return started.timestamp(), data, blocks

        yield collect


async def snapshot():
    async with connection() as collect:
        _, data, blocks = await collect()
        data["packs"] = [pack(i, *values) for i, values in blocks.items()]
        return data


if __name__ == "__main__":
    try:
        print(json.dumps(asyncio.run(snapshot())))
    except Exception as exc:  # noqa: BLE001 - BLE errors may expose device identifiers
        reason = str(exc) if type(exc) is ValueError else type(exc).__name__
        sys.exit(
            f"Snapshot failed ({reason}). Check Bluetooth, device name and other connections."
        )
