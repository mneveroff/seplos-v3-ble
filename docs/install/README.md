# Install Seplos V3 Bluetooth

You need a local Bluetooth adapter on the Home Assistant host.
Remote Bluetooth proxies are unsupported.
Disconnect the phone app so the battery can advertise.

## 1. Open the app

Use **Home Assistant OS** with a running MQTT broker and the [MQTT integration](https://www.home-assistant.io/integrations/mqtt/).
If you need a broker, install **Mosquitto broker** from **Settings → Apps → Install app**, start it and confirm MQTT under **Settings → Devices & services**.

[![Open Seplos V3 Bluetooth in Home Assistant](https://my.home-assistant.io/badges/supervisor_app.svg)](https://my.home-assistant.io/redirect/supervisor_app/?app=b7fb3282_seplos_v3_ble&repository_url=https%3A%2F%2Fgithub.com%2Fmneveroff%2Fhome-assistant-apps)

Use the button to open **Seplos V3 Bluetooth**.
If Home Assistant asks to add the repository, select **Add**.
If the button does not work, follow the [manual steps](#manual-installation).

## 2. Install the app

Select **Install**.
The screenshots show local test builds, so the names and version numbers may differ.

![Install Seplos V3 Bluetooth](ble-1.png)

Wait for installation to finish. **Stopped** is expected at this point.
Leave **Start on boot** off until you have checked the readings.

![Installed app ready for configuration](ble-2.png)

## 3. Configure Seplos V3 Bluetooth

Leave **External MQTT broker** blank when using the Mosquitto app.
For an external broker, enter its host, port and credentials.

Leave **Bluetooth device name** blank and select **Start**.
This starts the scanner.
Choose **Open Web UI → Scan nearby devices** and match the master’s name against the one shown in the Seplos phone app.
Select **Copy name**.

![Scanner with an example battery name](../picker.png)

Paste the name into **Configuration → Bluetooth device name**.
If the stack is missing, disconnect any other Bluetooth reader and scan again, or enter the exact name manually.
The name may contain a serial number.

Set **Number of battery packs** to the physical count.
Choose **Publishing mode** and save.

- For **Bluetooth alone**, stop any USB publisher and disable its automatic restart before choosing **primary**.
  The two readers share device IDs.
- To **compare with USB**, keep the default **shadow** mode.
  The wired reader continues to supply existing devices.

![Configuration example for Seplos V3 Bluetooth](ble-3.png)

## 4. Restart and verify live readings

Select **Restart** and open **Log**.

![Running app and controls](ble-4.png)

- In **primary** mode, open **Settings → Devices & services → MQTT**.
  Check that **Battery** and each **Battery pack N** have fresh readings.
  Compare the pack count with the physical stack.
  [See a Bluetooth scan and a pack device](../../README.md#from-scan-to-pack-readings).
- In **shadow** mode, open the MQTT integration’s **Configure** page and listen to `seplos_ble_shadow/stack/state`.
  Check that `packs_reporting` matches the stack and `oldest_block_at` advances across messages.
  Shadow mode creates no Home Assistant devices.

If the app still shows scan-only mode, check that the copied name was saved and restart.
Stop the app before reconnecting the phone.

Once the checks pass, enable **Start on boot** and **Watchdog** if you want the app to keep running.

[Choose a dashboard](../../README.md#home-assistant-dashboard) · [Display shadow readings](../../examples/README.md#shadow-dashboard) · [Configuration reference](https://github.com/mneveroff/home-assistant-apps/blob/main/seplos_ble/DOCS.md)

## Manual installation

1. Open **Settings → Apps → Install app → ⋮ → Repositories**.
2. Paste `https://github.com/mneveroff/home-assistant-apps` and select **Add**.
   Skip this step if the repository is already listed.
3. Return to **Install app** and select **Seplos V3 Bluetooth** under **Apps by @mneveroff**.
4. Continue with [Install the app](#2-install-the-app).
