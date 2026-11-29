# EnBw Charge Stations Custom Component for Home Assistant

[![HACS Custom](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://hacs.xyz/) [![Downloads](https://img.shields.io/github/downloads/mKenfenheuer/enbw_chargestations/total?label=downloads)](https://github.com/mKenfenheuer/enbw_chargestations/releases) [![Latest release downloads](https://img.shields.io/github/downloads/mKenfenheuer/enbw_chargestations/latest/total?label=latest%20release)](https://github.com/mKenfenheuer/enbw_chargestations/releases/latest) [![HACS validation](https://github.com/mKenfenheuer/enbw_chargestations/actions/workflows/hacs.yml/badge.svg)](https://github.com/mKenfenheuer/enbw_chargestations/actions/workflows/hacs.yml) [![hassfest](https://github.com/mKenfenheuer/enbw_chargestations/actions/workflows/hassfest.yml/badge.svg)](https://github.com/mKenfenheuer/enbw_chargestations/actions/workflows/hassfest.yml)
This custom component integrates the status of EnBw charge stations into Home Assistant, allowing users to search for hot charge stations in their area and track their status.

## Notice of Non-Affiliation and Disclaimer

We are not affiliated, associated, authorized, endorsed by, or in any way officially connected with EnBW Energie Baden-Württemberg, or any of its subsidiaries or its affiliates. The official EnBW Energie Baden-Württemberg website can be found at [https://www.enbw.com/](https://www.enbw.com/). The map to find nearby charge stations can be found [here](https://www.enbw.com/elektromobilitaet/unterwegs-laden#ladestations-finder)

## Description

The EnBw charge stations component for Home Assistant makes it possible to act based on the status of nearby ev charge stations. This can be used in automations, assistants, scripts,or anything else.

## Features

- Status of the charge point, including detailed information using attributes
- Sensor counter to display the number of total, free and unknown state charge points
- A diagnostic sensor showing the operator of the charge station, also shown
  when picking a station from the search results
- Opening hours: a sensor showing whether the station is currently open, plus
  diagnostics for 24/7 operation, holiday closures, human-readable opening
  hours, and the next opening/closing time
- A device tracker per station exposing its location, so stations can be shown on the Home Assistant map and used with the Proximity integration
- Easy integration using the search feature

### Monitoring multiple charging stations

Each charge station is configured as its own entry. To monitor several stations,
add the integration multiple times — once per station. Every station becomes its
own device with its own set of entities.


## Setup

1. Ensure you have [HACS installed ](https://hacs.xyz/docs/setup/download/)
2. Add the repo as a custom repository
3. Install the integration
4. Restart HomeAssistant
5. Acquire an API Key (This can be done using the developer tools of your browser)
    
    * Open the [charge station finder](https://www.enbw.com/elektromobilitaet/unterwegs-laden#ladestations-finder) to find nearby charge stations.
    * Open the development tools and network monitor of your browser
        * Firefox Network Monitor — [Firefox Source Docs documentation](https://firefox-source-docs.mozilla.org/devtools-user/network_monitor/)
        * Chrome Network features reference - [Chrome Developers](https://developer.chrome.com/docs/devtools/network/reference/)
    * Search for a charge station and open the detail pane
    * Search in the network requests for a request to the api, looking like this:
      ```
      https://api.emp.emob-enbw.com/emobility-public-api/api/v1/chargestations/{STATION_NUMBER}
      ```
    * Open the request and search for the API Key in the headers. It is a hexadecimal value and will look like this:
      ```
      Ocp-Apim-Subscription-Key: {API_KEY}
      ```
6. Add the Integration from the HomeAssistant UI
7. Provide the API-Key (this can be left empty once a first charge station is set up — the stored key is reused)
8. Move the marker on the map to the area you want to search, and set the radius around it
9. Select a station from the list of results
10. Enjoy

If the station you want does not show up in the results, enlarge the search
radius or move the marker closer to it. A specific station number can also be
set afterwards via **Configure** on the integration entry.

## Removing the integration

Remove the charge station device (or its config entry) from
**Settings → Devices & Services → ENBW Charge Stations**. No additional cleanup
is required.

## Troubleshooting

- **Entities are unavailable:** the integration polls the EnBW cloud API every
  60 seconds. Temporary API outages mark entities as *unavailable* until the next
  successful update; they recover automatically.
- **API key rejected:** if the API key expires, Home Assistant raises a
  re-authentication prompt. Provide a fresh key obtained from the EnBW charge
  station finder as described above.

## Development

The test suite runs against a real Home Assistant core via
[pytest-homeassistant-custom-component](https://github.com/MatthewFlamm/pytest-homeassistant-custom-component):

```bash
pip install -r requirements-test.txt
pytest
```

The pinned `pytest-homeassistant-custom-component` version determines which
Home Assistant release the tests run against — bump it to test against a newer
core.

## Screenshots

Multiple stations at a glance:
![image](screenshots/screen1.png)

All entities for a single station:
![image](screenshots/screen2.png)

Diagnostic details, including opening hours:
![image](screenshots/screen3.png)

Opening hours attributes for a closed station:
![image](screenshots/screen4.png)

Opening hours attributes for 24/7 stations:
![image](screenshots/screen5.png)


