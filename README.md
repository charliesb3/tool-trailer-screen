# tool-trailer-screen
tool trailer battery monitoring and tool check out software

Software for a solar-powered tool trailer:
- `tablet/`: the touchscreen app (power dashboard, tool check in/out by barcode and name, history). One HTML file; `python3 tablet/build.py` builds it.
- `esp32/`: ESPHome firmware for the bridge (LilyGO T-CAN485) that reads the EG4 inverter over RS485 (including the battery details the JK BMS reports to it).

Every push to `main` builds both and publishes them on GitHub Pages. The tablet and the bridge update themselves from there:
- **Tablet:** checks `app.html` every 4 hours when it has internet. Setup → Software → **Update now** checks right away.
- **Bridge:** installs the newest `firmware/` build when Update now is pressed on the tablet. It only reinstalls when `esp32/` changed.

This repo is public on purpose and holds **no passwords and no personal data**. The bridge gets its Wi-Fi from its own setup hotspot, and people, tools and checkouts live only on the tablet.

Fonts: Space Grotesk and IBM Plex Mono, SIL Open Font License (`tablet/fonts/README.txt`).
