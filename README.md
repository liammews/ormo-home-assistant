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

That's the Ormo agent's job, not this integration's. On Home Assistant OS, an Ormo Agent app
is on the way.
