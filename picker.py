"""List named FFF0 advertisements without connecting to any device."""
import asyncio
from collections import Counter


async def candidates():
    from bleak import BleakScanner
    from bleak.uuids import normalize_uuid_str

    results = await BleakScanner.discover(timeout=8, return_adv=True)
    names = Counter()
    for device, adv in results.values():
        name = adv.local_name or device.name
        if (name and name.isprintable() and name == name.strip()
                and normalize_uuid_str("fff0") in adv.service_uuids):
            names[name] += 1
    return sorted(names.items())


if __name__ == "__main__":
    try:
        found = asyncio.run(candidates())
    except Exception as exc:
        raise SystemExit(f"Scan failed ({type(exc).__name__})") from None
    print("Confirm the exact name in the manufacturer's app. Names may contain serials.")
    for name, count in found:
        print(name, "(ambiguous)" if count > 1 else "")
    if not found:
        print("No named FFF0 devices found. Disconnect the phone and retry.")
