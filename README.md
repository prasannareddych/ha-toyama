# Toyama Smart Switches for Home Assistant

[![Validate](https://github.com/prasannareddych/ha-toyama/actions/workflows/validate.yml/badge.svg)](https://github.com/prasannareddych/ha-toyama/actions/workflows/validate.yml)
[![HACS Custom](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://github.com/hacs/integration)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## Overview

The **Toyama Smart Switches** custom integration connects **Toyama TouchArt Smart Switches and Fans** (configured via the WizHom app) to Home Assistant over your **local network**.

After initial setup, all device state updates and control happen locally via **local push**—no cloud polling required.

## Features

- **Local Push Control**: Real-time state updates directly from your Toyama gateway on the local network.
- **Automatic Discovery & Manual Setup**: Discovers Toyama gateways automatically via Zeroconf (`_toyama._tcp.local.`), or lets you enter the gateway IP manually.
- **Switch Control**: Exposes TouchArt switches as standard Home Assistant `switch` entities.
- **Fan Speed Control**: Exposes TouchArt fans as Home Assistant `fan` entities with percentage speed control (`25%`, `50%`, `75%`, `100%`).
- **Automatic IP Tracking**: Detects gateway IP changes via Zeroconf and reloads automatically.
- **Easy Reconfiguration**: Sync newly added or renamed WizHom devices anytime via **Reconfigure** without deleting the integration.

## Prerequisites

- A working **Home Assistant** installation.
- **Toyama TouchArt Smart Switches and Fans** already set up in Toyama's **WizHom** app.
- Home Assistant and the **Toyama gateway** on the **same local network** (with mDNS/Zeroconf enabled for auto-discovery).

## Installation

### HACS (Recommended)

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=prasannareddych&repository=ha-toyama&category=integration)

1. Open **HACS** in Home Assistant.
2. Click the three-dots menu (`⋮`) in the top-right corner and select **Custom repositories** (or click the badge above).
3. Add `https://github.com/prasannareddych/ha-toyama` with category **Integration**.
4. Search for **Toyama Smart Switches** in HACS and click **Download**.
5. Restart Home Assistant.

### Manual Installation

1. Download the latest release from [GitHub Releases](https://github.com/prasannareddych/ha-toyama/releases).
2. Copy the `custom_components/toyama` folder into your Home Assistant `config/custom_components/` directory.
3. Restart Home Assistant.

## Configuration & Usage

### Initial Setup

1. If your Toyama gateway is discovered automatically, click **Configure** on the discovered integration in **Settings → Devices & Services**.
   Otherwise, go to **Settings → Devices & Services → Add Integration** and search for **Toyama Smart Switches**.
2. Enter your **WizHom** email ID and password (and the gateway IP address if not auto-discovered).
3. Once verified, your switches and fans will appear in Home Assistant grouped by room.

> **Privacy note:** Your WizHom password is only used during login to fetch an access token and your device list; the password itself is not stored in Home Assistant.

### Refreshing Devices or Updating Gateway IP

If you add, remove, or rename devices in the WizHom app (or change your gateway IP):

1. Go to **Settings → Devices & Services → Toyama Smart Switches**.
2. Click the three-dots menu (`⋮`) and select **Reconfigure**.
3. Confirm or update the gateway IP (if your saved token has expired, you'll be prompted to sign in again) and submit to refresh your devices.

## Troubleshooting

- **Gateway not discovered automatically**: Add the integration manually via **Add Integration → Toyama Smart Switches** and enter the gateway's local IP address.
- **Devices unresponsive**: Ensure the Toyama gateway and Home Assistant are on the same local network/VLAN and check **Settings → System → Logs** for `toyama` entries.
- **New/renamed WizHom devices missing**: Use **Reconfigure** on the integration entry to pull the latest device list from WizHom.

## Contributing

Issues and pull requests are welcome on the [GitHub repository](https://github.com/prasannareddych/ha-toyama).

## License

This project is licensed under the [MIT License](LICENSE).
