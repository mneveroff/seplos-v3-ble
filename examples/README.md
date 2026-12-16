# Seplos Bluetooth dashboards

## Primary dashboard

If Bluetooth is your only reader, [use primary mode](../docs/install/README.md#3-configure-seplos-v3-bluetooth).
Choose the [Battery Stack Card](../README.md#battery-stack-card) for an existing dashboard or [copy the three-view YAML](https://raw.githubusercontent.com/mneveroff/seplos-v3-ble/main/examples/dashboard.yaml) for a new one.
[Install the dashboard and adjust the pack count](https://github.com/mneveroff/home-assistant-apps/tree/main/examples#battery-dashboard).

## Shadow dashboard

Use this view to compare Bluetooth with a running USB reader.
It shows four packs and reads only the Bluetooth shadow topics.
In this mode the app skips MQTT discovery.

![Bluetooth readings for four packs and their cells](../docs/bluetooth.png)

1. Leave **Publishing mode** on **shadow**.
   Check for fresh messages on `seplos_ble_shadow/stack/state`.
2. [Add the nine MQTT sensors](https://github.com/mneveroff/home-assistant-apps/tree/main/examples/demo#bluetooth-shadow-sensors) from the demo.
   Skip any you already have.
3. [Copy the shadow dashboard YAML](https://raw.githubusercontent.com/mneveroff/seplos-v3-ble/main/examples/shadow-dashboard.yaml) and [install it in a new dashboard](https://github.com/mneveroff/home-assistant-apps/tree/main/examples#install-a-dashboard).
   Check that the cell readings update.
   The sample sensors expire after 90 seconds without a message.

[Combine batteries and inverter](../README.md#add-inverter-readings) · [Compare all three sources](https://github.com/mneveroff/home-assistant-apps/tree/main/examples#compare-three-readings)
