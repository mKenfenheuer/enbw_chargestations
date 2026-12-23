"""Verify that polling unchanged data does not write new states (issue #38)."""

from copy import deepcopy
from datetime import datetime, timedelta, timezone

from aioresponses import aioresponses
from homeassistant.const import EVENT_STATE_CHANGED
import pytest
from pytest_homeassistant_custom_component.common import (
    MockConfigEntry,
    async_capture_events,
    async_fire_time_changed,
)

URL = "https://api.emp.emob-enbw.com/emobility-public-api/api/v1/chargestations/1157303"
CHARGE_POINT = "binary_sensor.test_station_charge_point_1_300_kw"

PAYLOAD = {
    "stationId": 1157303,
    "shortAddress": "Jakobstraße 57, 51465 Bergisch Gladbach, DE",
    "lat": 50.99265,
    "lon": 7.11857,
    "maxPowerInKw": 300,
    "numberOfChargePoints": 1,
    "availableChargePoints": 1,
    "unknownStateChargePoints": 0,
    "alwaysOpen": True,
    "openingTimes": {"regularHours": [], "twentyFourSeven": True},
    "plugTypeNames": ["CCS (Typ 2)"],
    "chargePoints": [
        {
            "evseId": "DE*EBW*E910608*1",
            "status": "AVAILABLE",
            "state": {"value": "AVAILABLE", "updatedAt": 1790772966901},
            "connectors": [
                {"plugTypeName": "CCS (Typ 2)", "cableAttached": True, "maxPowerInKw": 300}
            ],
        }
    ],
}


async def _setup(hass, payload):
    entry = MockConfigEntry(
        domain="enbw_chargestations",
        title="Test Station",
        data={"station_number": "1157303", "api_key": "dummy", "name": "Test Station"},
        unique_id="1157303",
    )
    entry.add_to_hass(hass)
    with aioresponses() as m:
        m.get(URL, payload=payload)
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()


async def _poll(hass, freezer, payload):
    """Advance time past the update interval and answer the poll with payload."""
    freezer.tick(timedelta(seconds=61))
    with aioresponses() as m:
        m.get(URL, payload=payload)
        async_fire_time_changed(hass)
        await hass.async_block_till_done(wait_background_tasks=True)
        assert sum(len(calls) for calls in m.requests.values()) == 1


async def test_unchanged_poll_writes_no_state(hass, freezer):
    """Polling identical data must not fire any state_changed event."""
    await _setup(hass, PAYLOAD)
    events = async_capture_events(hass, EVENT_STATE_CHANGED)

    await _poll(hass, freezer, PAYLOAD)

    assert [event.data["entity_id"] for event in events] == []


async def test_charge_point_reports_status_change_time(hass, freezer):
    """The charge point's updatedAt follows the time reported by the API."""
    await _setup(hass, PAYLOAD)
    assert hass.states.get(CHARGE_POINT).attributes["updatedAt"] == datetime(
        2026, 9, 30, 12, 56, 6, 901000, tzinfo=timezone.utc
    )

    occupied = deepcopy(PAYLOAD)
    occupied["availableChargePoints"] = 0
    occupied["chargePoints"][0]["status"] = "OCCUPIED"
    occupied["chargePoints"][0]["state"] = {
        "value": "OCCUPIED",
        "updatedAt": 1790772966901 + 60_000,
    }
    await _poll(hass, freezer, occupied)

    state = hass.states.get(CHARGE_POINT)
    assert state.state == "on"
    assert state.attributes["updatedAt"] == datetime(
        2026, 9, 30, 12, 57, 6, 901000, tzinfo=timezone.utc
    )


@pytest.mark.parametrize("api_state", [None, {}, {"updatedAt": None}])
async def test_missing_status_change_time(hass, api_state):
    """A payload without a change time leaves updatedAt empty."""
    payload = deepcopy(PAYLOAD)
    payload["chargePoints"][0]["state"] = api_state
    await _setup(hass, payload)

    state = hass.states.get(CHARGE_POINT)
    assert state.state == "off"
    assert state.attributes["updatedAt"] is None
