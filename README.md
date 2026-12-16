# Seplos V3 battery monitoring over Bluetooth (BLE)

[![HA apps release](https://img.shields.io/github/v/release/mneveroff/home-assistant-apps?include_prereleases&label=HA%20apps)](https://github.com/mneveroff/home-assistant-apps/releases)
[![App image builds](https://img.shields.io/github/actions/workflow/status/mneveroff/home-assistant-apps/images.yml?event=push&label=app%20images)](https://github.com/mneveroff/home-assistant-apps/actions/workflows/images.yml)
[![MIT licence](https://img.shields.io/badge/licence-MIT-blue)](LICENSE)
[![Sponsor on GitHub](https://img.shields.io/badge/Sponsor-mneveroff-ea4aaa)](https://github.com/sponsors/mneveroff)

Check each pack’s charge, temperature and cell voltages over one Bluetooth Low Energy connection.
The Home Assistant app publishes readings continuously over MQTT.

[![Open Seplos V3 Bluetooth in Home Assistant](https://my.home-assistant.io/badges/supervisor_app.svg)](https://my.home-assistant.io/redirect/supervisor_app/?app=b7fb3282_seplos_v3_ble&repository_url=https%3A%2F%2Fgithub.com%2Fmneveroff%2Fhome-assistant-apps)

[Installation guide](#installation) · [Compatibility](#battery-compatibility) · [Dashboard YAML](examples/dashboard.yaml) · [Python snapshot](#run) · [HA Community](https://community.home-assistant.io/t/1039835)

![Bluetooth readings for four packs with charge bars, power, temperature, balancing and cell voltages](docs/bluetooth.png)

**Tested on four Fogstar Energy Stackable 5.12 kWh batteries.**
One connection to the master returned all 64 cell voltages without a USB cable.

If this helped you, you can [sponsor me on GitHub](https://github.com/sponsors/mneveroff) or [buy me a pint](https://donate.stripe.com/dR6fZJ5Tu4yA2pq145).

## Installation

[Step-by-step installation with screenshots](docs/install/README.md)

Use **Home Assistant OS** with a running MQTT broker and the [MQTT integration](https://www.home-assistant.io/integrations/mqtt/).
If you need a broker, install **Mosquitto broker** from **Settings → Apps → Install app**, start it and confirm MQTT under **Settings → Devices & services**.

1. [Open Seplos V3 Bluetooth in Home Assistant](https://my.home-assistant.io/redirect/supervisor_app/?app=b7fb3282_seplos_v3_ble&repository_url=https%3A%2F%2Fgithub.com%2Fmneveroff%2Fhome-assistant-apps).
   If asked to add the repository, select **Add**.
2. Select **Install**.
   Leave the MQTT host blank if you use the Mosquitto app.
3. Use a Bluetooth adapter on the Home Assistant host. Disconnect the phone app, start with the device name blank and [scan for the stack](#bluetooth-setup). Paste the confirmed name into **Configuration**.
4. For Bluetooth alone, stop any existing USB publisher, choose **primary** and set the pack count. To keep USB running, leave **shadow** selected. Shadow mode skips MQTT discovery.
5. Save and restart. Check **Log** for fresh readings. In primary mode, find the packs under **Settings → Devices & services → MQTT**.

[Manual installation](docs/install/README.md#manual-installation) · [Configuration guide](https://github.com/mneveroff/home-assistant-apps/blob/main/seplos_ble/DOCS.md) · [Dashboard YAML](examples/dashboard.yaml)

## From scan to pack readings

One Bluetooth name can cover a whole stack.
In **primary** mode, MQTT creates a device for the stack and one for each pack.
This example uses a simulated Bluetooth advertisement and sample readings from four packs.

| Scan in the app | Pack 4 in Home Assistant |
| --- | --- |
| <img src="docs/picker.png" width="330" alt="Bluetooth scan with the example name DEMO-STACK and a Copy name button"> | <img src="docs/pack-sensors.png" width="330" alt="Battery pack 4 showing alarms, balancing, cell voltages and temperatures"> |

## Battery Stack Card

[Compare packs side by side](https://github.com/mneveroff/battery-stack-card) and expand the cell voltages when needed.
[Open the card in Marketplace](https://my.home-assistant.io/redirect/marketplace_repository/?owner=mneveroff&repository=battery-stack-card&category=plugin) and add **Battery Stack Card** to your dashboard.
Use primary mode for automatic discovery.
The card finds the default pack sensors automatically.
The sample YAML dashboard also works without the card.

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

| Battery and BMS | Packs detected | Result | Report |
| --- | --- | --- | --- |
| No independent reports yet | | | |

[Report your setup](https://github.com/mneveroff/home-assistant-apps/issues/new?template=seplos-ble.yml) · [Browse all reports](https://github.com/mneveroff/home-assistant-apps/issues?q=is%3Aissue%20label%3Acompatibility%20label%3Aseplos-ble) · [Discuss on the HA forum](https://community.home-assistant.io/t/1039835)

I’ll add results here after checking the hardware details.
A report applies to the model and connection tested.

## Add inverter readings

![Unified dashboard with solar production, household demand, grid flow and four battery packs](docs/unified.png)

[Unified dashboard YAML](examples/unified.yaml) · [All four demo views](https://github.com/mneveroff/home-assistant-apps/tree/main/examples/demo)

Choose one source for the inverter readings.
The battery cards stay the same.

- **[E-Linter Direct](https://github.com/mneveroff/sunsynk-elinter-local)** supplies the solar, house and grid readings shown here through the stock logger on a Sunsynk SYNK-5K-SG04LP1.
  I tested the direct connection over Ethernet.
  The example uses its default entity IDs.
- **[KellerZA Sunsynk](https://github.com/kellerza/sunsynk)** reads a compatible inverter over RS485 Modbus and publishes to MQTT.
  Use the [Modbus dashboard YAML](examples/unified-modbus.yaml) for a single signed grid reading.
  It uses the `ss_` prefix and `sensor.ss_grid_ct_power` from the tested setup.
  Match the entity IDs to your installation and verify the sign against a known import or export.

The Unified screenshot uses [Seplos USB](https://github.com/mneveroff/seplos-v3-rs485).
Bluetooth in primary mode supplies the same battery entities.

## Bluetooth setup

Disconnect the phone before scanning.
In the Home Assistant app, choose **Open Web UI → Scan nearby devices**.
Confirm the name against the Seplos app before copying it.

- For **Bluetooth only**, stop any existing USB publisher first.
  Select primary mode and a fixed pack count.
- To keep **USB** running, leave the app in shadow mode.
  The [Bluetooth view above](examples/shadow-dashboard.yaml) uses only shadow readings through [optional MQTT sensors](https://github.com/mneveroff/home-assistant-apps/blob/main/examples/demo/bluetooth.yaml).

## Reporting another model

[Open the compatibility form](https://github.com/mneveroff/home-assistant-apps/issues/new?template=seplos-ble.yml) with the battery model, BMS revision, firmware if known and number of packs.
Say whether the scanner found a candidate, a complete snapshot arrived and the cell voltages agreed with the battery display.
Leave out Bluetooth names, addresses, serial numbers and raw logs.

## Run

Use Python 3.11 or newer on a machine with a working BLE adapter.
Close any phone app connected to the stack first.
Use the exact advertised device name confirmed in the manufacturer's app.
Keep it private because it may identify the battery.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
read -r -p 'Stack Bluetooth name: ' SEPLOS_NAME
export SEPLOS_NAME
.venv/bin/python seplos_ble.py
```

Run `.venv/bin/python picker.py` to list nearby candidates without connecting.
The eight-second scan can also find unrelated devices.
If the device is absent, check Bluetooth permissions and range.
The reader waits up to 25 seconds for an advertisement.
A missing or corrupt reply aborts the snapshot with a nonzero exit status.

## What the result means

The stack reports pack count, cycles, SOC and SOH in percent, voltage in volts and signed current in amps.
Negative current indicates discharge on the tested system.
The recommended currents are separate BMS readings at stack and pack level.
They do not establish what a connected inverter received over CAN.
The stack online and protected masks are raw unsigned integers.
Each pack includes capacity in Ah, 16 cell voltages in mV, spread, temperatures in °C, switch states and decoded flags.
Cell numbers start at one.
The raw PIC field preserves status bits that have no decoded label.
An empty alarm list means no recognised alarms in this sample.
Balancing flags come from the Seplos BMS and cannot establish what a separate active balancer is doing.

BLE writes carry only Modbus read requests for input registers and status bits.
There are no configuration commands.
Snapshots are sequential and can differ slightly from asynchronous RS485 observations.
This is a diagnostic tool. It provides no safety controls or continuous supervision.

## Development

Run `python3 -m unittest -v` for hardware-free tests.
The register layout follows the Seplos V3 Modbus protocol.
The alarm labels and CRC routine come from my MIT-licensed Seplos passive MQTT reader.
The [community Seplos driver](https://github.com/piohei/seplos-bms-ble-ha/blob/main/custom_components/bms_ble/plugins/seplos_bms.py) helped identify the Bluetooth service and register groups.

## Support my work

If this project has helped you, you can [sponsor me on GitHub](https://github.com/sponsors/mneveroff), [buy me a pint via Stripe](https://donate.stripe.com/dR6fZJ5Tu4yA2pq145) or [donate with crypto](https://neveroff.dev/blog/2024-03-12-stripe-payment-link-file-download-with-email#support-me-directly).

If you're in the UK and already planning to switch to Octopus Energy, you can use [my referral link](https://share.octopus.energy/vivid-trumpet-837).
If your switch qualifies, both you and I receive account credit.
