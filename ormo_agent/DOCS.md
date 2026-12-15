# Ormo Agent

Reports this Home Assistant machine to [Ormo](https://ormo.dev): CPU, memory, load,
temperature, network, uptime and how full the data disk is.

## Set up

1. In Ormo, go to **Add machine → Home Assistant** and follow the steps there to get an
   install code.
2. On this app's **Configuration** tab, paste the install code and check the Ormo address,
   then **Save**.
3. **Start** the app. The machine shows up in Ormo within a few seconds.

The install code is used once, to connect this machine. After that the app keeps the
machine's token in its own storage, so the code can stay in the configuration.

## Options

- **Ormo address**: where you open Ormo, e.g. `https://stage.ormo.dev`.
- **Install code**: from Ormo → Add machine → Home Assistant.
- **Name**: how the machine appears in Ormo. Leave empty to use its hostname.

## Reconnecting

If you rotate this machine's token in Ormo, or remove and add it again, Ormo gives you a
new install code. Paste it on the Configuration tab, Save, and restart the app.

## What it can't see

Apps run in their own container, so a few things aren't reported:

- **Processes**: the app only sees itself, so there's no process list.
- **Other apps as containers**: that needs Docker access, which Home Assistant only gives
  apps with protection mode turned off.
- **Disks** other than the data disk, where Home Assistant keeps everything.

## Privacy

The app sends the readings above to your Ormo server, and nothing else. It uses Home
Assistant's API only to read the Home Assistant OS version.
