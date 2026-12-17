# Seplos V3 battery monitoring for Home Assistant over Bluetooth (BLE)

[![HA apps release](https://img.shields.io/github/v/release/mneveroff/home-assistant-apps?include_prereleases&label=HA%20apps)](https://github.com/mneveroff/home-assistant-apps/releases)
[![Reader tests](https://img.shields.io/github/actions/workflow/status/mneveroff/seplos-v3-ble/test.yml?branch=main&event=push&label=tests)](https://github.com/mneveroff/seplos-v3-ble/actions/workflows/test.yml)
[![App image builds](https://img.shields.io/github/actions/workflow/status/mneveroff/home-assistant-apps/images.yml?event=push&label=app%20images)](https://github.com/mneveroff/home-assistant-apps/actions/workflows/images.yml)
[![MIT licence](https://img.shields.io/badge/licence-MIT-blue)](LICENSE)
[![Sponsor on GitHub](https://img.shields.io/badge/Sponsor-mneveroff-ea4aaa)](https://github.com/sponsors/mneveroff)

Check each pack’s charge, temperature and cell voltages over one Bluetooth Low Energy connection.
Use Bluetooth on the Home Assistant host and an MQTT broker.
Choose **primary** to create battery devices or **shadow** to compare with USB.

[![Open Seplos V3 Bluetooth in Home Assistant](https://my.home-assistant.io/badges/supervisor_app.svg)](https://my.home-assistant.io/redirect/supervisor_app/?app=b7fb3282_seplos_v3_ble&repository_url=https%3A%2F%2Fgithub.com%2Fmneveroff%2Fhome-assistant-apps)

[Installation](#installation) · [Dashboard](#home-assistant-dashboard) · [Compatibility](#battery-compatibility) · [Python snapshot](#run) · [HA Community](https://community.home-assistant.io/t/1039835) · [Support](#support-my-work)

[![Bluetooth readings for four packs with charge bars, power, temperature, balancing and cell voltages](docs/bluetooth.png)](examples/README.md#shadow-dashboard)

[Recreate this shadow view](examples/README.md#shadow-dashboard) · [Use Bluetooth alone](#home-assistant-dashboard)

**Tested on four Fogstar Energy Stackable 5.12 kWh batteries.**
One connection to the master returned all 64 cell voltages without a USB cable.

## Installation

Use Home Assistant OS with a running [MQTT broker and integration](docs/install/README.md#1-open-the-app).
[Open Seplos V3 Bluetooth in Home Assistant](https://my.home-assistant.io/redirect/supervisor_app/?app=b7fb3282_seplos_v3_ble&repository_url=https%3A%2F%2Fgithub.com%2Fmneveroff%2Fhome-assistant-apps) and select **Install**.
If prompted, add the repository first.

1. Disconnect the phone app and start with the device name blank.
   Choose **Open Web UI → Scan nearby devices** and confirm the name in the Seplos app.
2. Paste it into **Configuration**.
   For Bluetooth alone, stop any USB publisher and its automatic restart, select **primary** and set the pack count.
   To keep USB running, leave **shadow** selected.
3. Save, restart and check **Log** for a fresh reading.
   Only primary mode creates devices under **Settings → Devices & services → MQTT**.

[Setup with screenshots](docs/install/README.md) · [Manual installation](docs/install/README.md#manual-installation) · [All settings](https://github.com/mneveroff/home-assistant-apps/blob/main/seplos_ble/DOCS.md)

## Home Assistant dashboard

Choose a [card for an existing dashboard](#battery-stack-card) or a [complete dashboard with three views](#full-dashboard-with-built-in-cards).

### Battery Stack Card

To compare packs on an existing dashboard, install the optional [Battery Stack Card](https://github.com/mneveroff/battery-stack-card).
It finds the default pack sensors automatically in **primary** mode.
Select **Show cells** to compare individual voltages.

[<img src="https://raw.githubusercontent.com/mneveroff/battery-stack-card/main/docs/overview.png" alt="Battery Stack Card comparing charge, power and cell spread across four packs" width="640">](https://github.com/mneveroff/battery-stack-card#configure-sensors)

[![Open Battery Stack Card in Home Assistant Marketplace](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=mneveroff&repository=battery-stack-card&category=plugin)

[Add the card to a dashboard](https://github.com/mneveroff/battery-stack-card#installation) · [Choose sensors manually](https://github.com/mneveroff/battery-stack-card#configure-sensors)

### Full dashboard with built-in cards

The example gives you three views on a new dashboard.
**Packs** shows how the batteries share the load, **Cells** highlights voltage differences and **Trends** charts the last 24 hours.
The YAML uses built-in cards and expects four packs with Bluetooth in **primary** mode.

1. [Open the dashboard YAML](https://raw.githubusercontent.com/mneveroff/seplos-v3-ble/main/examples/dashboard.yaml) and copy the whole file.
2. [Open Dashboards in Home Assistant](https://my.home-assistant.io/redirect/lovelace_dashboards/) and create a new empty dashboard.
3. On that dashboard, select **Edit → ⋮ → Raw configuration editor**, paste the YAML and save.

[Setup and pack count adjustments](https://github.com/mneveroff/home-assistant-apps/tree/main/examples#battery-dashboard) · [Use the shadow view with USB](examples/README.md#shadow-dashboard)

## From scan to pack readings

One Bluetooth name can cover a whole stack.
In **primary** mode, MQTT creates a device for the stack and one for each pack.
This example uses a simulated Bluetooth advertisement and sample readings from four packs.

| Scan in the app | Pack 4 in Home Assistant |
| --- | --- |
| <img src="docs/picker.png" width="330" alt="Bluetooth scan with the example name DEMO-STACK and a Copy name button"> | <img src="docs/pack-sensors.png" width="330" alt="Battery pack 4 showing alarms, balancing, cell voltages and temperatures"> |

## Battery compatibility

Check the **Bluetooth interface on the master pack**.
A working RS485 cable or a device appearing in a phone scan does not establish BLE compatibility.

| Battery or board | Status | Evidence |
| --- | --- | --- |
| [Fogstar Energy Stackable 48 V 5.12 kWh](https://www.fogstar.co.uk/products/fogstar-energy-stackable-5kwh-battery) | **Verified** | One four-pack installation, tested with Linux, BlueZ and Bleak 3.0.2. Pack charge and cell readings were cross-checked against USB. |
| Seplos [B-48100-B](https://seplos.com/seplos-48v-100a-lifepo4-bms-3-b.html) or [B-48200-B](https://seplos.com/seplos-48v-200a-bms-3-b.html) in a 16S LiFePO4 pack | **Untested candidate** | Seplos documents V3 and Bluetooth monitoring. The exact Bluetooth services and replies need checking. |
| Seplos [Mason 280](https://seplos.com/seplos-mason-280ah-48v-diy-battery-kit.html) or [280L](https://seplos.com/seplos-mason-280ah-48v-diy-lifepo4-battery-kit.html) | **Check the board** | Look for a V3 board with Bluetooth enabled. The kit name alone is insufficient. |
| [NKON ESS Eco 51.2 V 16.1 kWh](https://www.nkon.nl/en/nkon-ess-eco-s-51-2v-16-1kwh-thuisbatterij.html) | **Bluetooth unconfirmed** | NKON lists Seplos V3 and RS485 but does not specify the Bluetooth interface. |

The reader expects a Seplos BMS 3.0 with 16 cells per pack (16S).
Other cell counts, Seplos V2 and V4, and direct connections to a JK balancer are outside the tested configuration.

<details>
<summary>What counts as a compatible Bluetooth connection?</summary>

The scanner looks for service `FFF0`.
The reader matches the exact name, sends Modbus read requests through `FFF2` and receives notifications through `FFF1`.
It needs the stack summary at `0x2000` and each pack’s status, cells and flags at `0x1000`, `0x1100` and `0x1200`.
The [aiobmsble Seplos driver](https://github.com/patman15/aiobmsble/blob/main/aiobmsble/bms/seplos_bms.py) uses several of the same register groups.
A complete snapshot still needs all four reads.

</details>

## Community reports

[Report your setup](https://github.com/mneveroff/home-assistant-apps/issues/new?template=seplos-ble.yml) · [Browse reports](https://github.com/mneveroff/home-assistant-apps/issues?q=is%3Aissue%20label%3Acompatibility%20label%3Aseplos-ble) · [HA Community](https://community.home-assistant.io/t/1039835)

I’ll add reviewed results to the [compatibility table](#battery-compatibility).
Partial results help too.
Leave out serial numbers, addresses, credentials and raw logs.

## Add inverter readings

Combine one primary Seplos reader with one inverter integration.
The screenshot uses USB for the battery readings.
Bluetooth in **primary** mode provides the same entities.

![Solar production, home demand, grid flow and four battery packs](docs/unified.png)

- For a **stock Sunsynk logger**, [install E-Linter Direct](https://github.com/mneveroff/sunsynk-elinter-local#installation) and [copy the combined YAML](https://raw.githubusercontent.com/mneveroff/sunsynk-elinter-local/main/examples/unified.yaml).
- For **wired Modbus**, [set up KellerZA Sunsynk](https://github.com/kellerza/sunsynk) and [copy the Modbus YAML](https://raw.githubusercontent.com/mneveroff/seplos-v3-rs485/main/examples/unified-modbus.yaml).
  Check the `ss_` prefix and the sign of `sensor.ss_grid_ct_power` against a known import or export.

[Install either dashboard](https://github.com/mneveroff/home-assistant-apps/tree/main/examples#install-a-dashboard) · [See all four demo views](https://github.com/mneveroff/home-assistant-apps/tree/main/examples/demo)

## Bluetooth setup

[Scan and select a stack](docs/install/README.md#3-configure-seplos-v3-bluetooth) · [Switch from USB](https://github.com/mneveroff/home-assistant-apps/blob/main/seplos_ble/DOCS.md#take-over-an-existing-usb-feed) · [Compare both readers](examples/README.md#shadow-dashboard)

## Run

For a one-off reading outside Home Assistant, [run the Python snapshot tool](docs/standalone.md).
Stop any active Bluetooth reader before connecting.

## Development

Run `python3 -m unittest -v` for hardware-free tests.
The register layout follows the Seplos V3 Modbus protocol.
The alarm labels and CRC routine come from my MIT-licensed Seplos passive MQTT reader.
The [community Seplos driver](https://github.com/piohei/seplos-bms-ble-ha/blob/main/custom_components/bms_ble/plugins/seplos_bms.py) helped identify the Bluetooth service and register groups.

## Support my work

If you found this useful, you can [sponsor me](https://github.com/sponsors/mneveroff), [buy me a pint](https://donate.stripe.com/dR6fZJ5Tu4yA2pq145) or [see other ways to help](https://github.com/mneveroff/home-assistant-apps/blob/main/SUPPORT.md).

## Licence

[MIT](LICENSE)
