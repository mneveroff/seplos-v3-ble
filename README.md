# Seplos V3 Bluetooth reader

One Bluetooth connection shows all four packs and 64 cell voltages in Home Assistant.

![Bluetooth readings for four packs with charge bars, power, temperature, balancing and cell voltages](docs/bluetooth.png)

[Primary dashboard YAML](examples/dashboard.yaml) · [Bluetooth view shown above](examples/shadow-dashboard.yaml) · [Installation screenshots](docs/install/README.md)

The [Home Assistant Bluetooth app](https://github.com/mneveroff/home-assistant-apps/tree/main/seplos_ble) provides continuous readings over MQTT.
The screenshot uses only Bluetooth data from the app's shadow topics and [optional MQTT sensors](https://github.com/mneveroff/home-assistant-apps/blob/main/examples/demo/bluetooth.yaml).
For a Bluetooth-only installation, select primary mode with a fixed pack count and use the primary dashboard.
No USB cable or inverter integration is needed.

## Add inverter readings

![Unified dashboard with solar production, household demand, grid flow and four battery packs](docs/unified.png)

[Unified dashboard YAML](examples/unified.yaml) · [All four demo views](https://github.com/mneveroff/home-assistant-apps/tree/main/examples/demo)

Choose one source for the inverter readings.
The battery cards stay the same.

- **[E-Linter Local](https://github.com/mneveroff/elinter-local)** supplies the solar, house and grid readings shown here using a compatible Ethernet logger.
  The example uses its default entity IDs.
- **[KellerZA Sunsynk](https://github.com/kellerza/sunsynk)** reads a compatible inverter over RS485 Modbus and publishes to MQTT.
  Use the [Modbus dashboard YAML](examples/unified-modbus.yaml) for a single signed grid reading.
  It uses the `ss_` prefix and `sensor.ss_grid_ct_power` from the tested setup.
  Match the entity IDs to your installation and verify the sign against a known import or export.

The Unified screenshot uses Seplos USB.
For the same view over Bluetooth, use primary mode.
It supplies the same battery entity IDs as [Seplos USB](https://github.com/mneveroff/seplos-v3-passive-mqtt).
Stop the USB publisher before switching to Bluetooth primary.

## Bluetooth setup

The app includes an eight-second scanner.
Check the candidate against the phone app before copying its name.

![Bluetooth setup with an example name](docs/picker.png)

For a one-off diagnostic, the standalone Python reader prints a JSON snapshot and disconnects.
It runs without Home Assistant or an MQTT broker.

Tested on Linux with BlueZ and Bleak 3.0.2 against a Fogstar Energy Stackable system with four 5.12 kWh packs.
Compatibility with other firmware and models is unconfirmed.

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

To list nearby candidates, run `.venv/bin/python picker.py` after installing the requirements. The scan only observes advertisements for eight seconds. FFF0 is shared with unrelated devices. Confirm the name and avoid ambiguous duplicates.
