# Ormo for Home Assistant

Your [Ormo](https://ormo.dev) machines in Home Assistant. Each machine becomes a device with:

| Entity | What it shows |
|---|---|
| Status | Connected while the machine reports to Ormo, Disconnected when it stops |
| CPU, RAM | Usage in percent |
| *Disk* used | How full each disk is, e.g. *Array used*, *Cache used*, *Disk used* (the root disk) |
| Temperature | CPU temperature, where the machine reports one |
| GPU | GPU usage, where the machine has one |
| Network | Traffic in and out together (separate *in* and *out* sensors are there, turned off) |
| Uptime | Time since the machine started |
| Package updates | Pending updates, where package checks are on |
| Ormo agent | Whether the machine's Ormo agent is up to date |

Once a machine stops reporting, its readings go unavailable instead of showing old values.
Status keeps working, so you can automate on a machine going down. New machines and disks
show up by themselves.

## Install

1. In HACS, open the menu → **Custom repositories**, add
   `https://github.com/liammews/ormo-home-assistant` as an **Integration**, then install **Ormo**.
2. Restart Home Assistant.
3. In Ormo, go to **Settings → API keys → Create key**, name it "Home Assistant" and leave
   it **Read-only**. Copy the key.
4. In Home Assistant, go to **Settings → Devices & services → Add integration → Ormo**,
   enter your Ormo address and paste the key.

A read-only key can only read your machines and containers. If you revoke it, Home Assistant
asks for a new one.

## How it works

The integration asks Ormo for your machines every 30 seconds, using the API key. Nothing is
sent from Home Assistant to Ormo apart from those requests.

## Monitoring the Home Assistant machine itself

That's what the **Ormo Agent** app is for: it reports the machine running Home Assistant OS
to Ormo, like the agent does on any other machine.

[![Add the repository to Home Assistant](https://my.home-assistant.io/badges/supervisor_add_addon_repository.svg)](https://my.home-assistant.io/redirect/supervisor_add_addon_repository/?repository_url=https%3A%2F%2Fgithub.com%2Fliammews%2Formo-home-assistant)

Or in Home Assistant: **Settings → Apps → App store → ⋮ → Repositories**, and add
`https://github.com/liammews/ormo-home-assistant`. Then install **Ormo Agent**, paste the
install code from Ormo → Add machine → Home Assistant, and start it. See
[ormo_agent/DOCS.md](ormo_agent/DOCS.md).

This repository holds both: HACS installs the integration, and Home Assistant's app store
installs the app.
