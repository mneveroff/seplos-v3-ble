# Seplos Bluetooth snapshot

From the repository root, follow these steps.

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
This is a diagnostic tool.
It provides no safety controls or continuous supervision.
