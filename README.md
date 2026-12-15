# Seplos V3 Bluetooth reader

[Home Assistant installation screenshots](docs/install/README.md)

Read a complete battery stack from one Bluetooth Low Energy connection.
One run prints a JSON snapshot and disconnects.
No USB cable, MQTT broker or Home Assistant installation is required.

Tested on Linux with BlueZ and Bleak 3.0.2 against a Fogstar Energy Stackable system with four 5.12 kWh packs.
Compatibility with other firmware and models is unconfirmed.

For continuous reading, MQTT discovery and USB comparison, see the [Home Assistant Bluetooth app](https://github.com/mneveroff/home-assistant-apps/tree/main/seplos_ble).

## Home Assistant examples

The [Bluetooth app](https://github.com/mneveroff/home-assistant-apps/tree/main/seplos_ble) includes an eight-second scanner. Check the candidate against the phone app before copying its name.

![Bluetooth setup with an example name](docs/picker.png)

In primary mode the [four-pack dashboard](examples/dashboard.yaml) uses the same entity IDs as USB. Stop the USB publisher first.
In shadow mode use the [optional comparison sensors and view](https://github.com/mneveroff/home-assistant-apps/tree/main/examples). This preview uses a Bluetooth snapshot alongside the two other sources.

![Comparing USB, Bluetooth and inverter readings](docs/sources.png)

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
