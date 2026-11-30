"""The API key is masked in every form and never prefilled."""

from aioresponses import aioresponses
import pytest
import voluptuous as vol
from homeassistant import config_entries
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers.selector import TextSelector, TextSelectorType
from pytest_homeassistant_custom_component.common import MockConfigEntry

from test_no_station_number_field import DETAIL, _station

DOMAIN = "enbw_chargestations"


def _api_key_field(result):
    """Return the schema marker and validator of the api_key field."""
    schema = result["data_schema"].schema
    marker = next(k for k in schema if str(k) == "api_key")
    return marker, schema[marker]


def _assert_masked(validator):
    assert isinstance(validator, TextSelector)
    assert validator.config["type"] == TextSelectorType.PASSWORD


async def _setup_entry(hass):
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="Hauptstr. 9",
        data={"station_number": "222", "api_key": "STORED-KEY", "name": "Hauptstr. 9"},
        unique_id="222",
    )
    entry.add_to_hass(hass)
    with aioresponses() as m:
        m.get(DETAIL, payload=_station(222, "Hauptstr. 9"), repeat=True)
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
    return entry


@pytest.mark.asyncio
async def test_user_step_masks_api_key(hass):
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    _, validator = _api_key_field(result)
    _assert_masked(validator)
    hass.config_entries.flow.async_abort(result["flow_id"])


@pytest.mark.asyncio
async def test_reauth_step_masks_api_key(hass):
    entry = await _setup_entry(hass)
    result = await entry.start_reauth_flow(hass)
    _, validator = _api_key_field(result)
    _assert_masked(validator)
    hass.config_entries.flow.async_abort(result["flow_id"])


@pytest.mark.asyncio
async def test_reconfigure_masks_key_and_keeps_it_when_empty(hass):
    entry = await _setup_entry(hass)
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": "reconfigure", "entry_id": entry.entry_id}
    )
    marker, validator = _api_key_field(result)
    _assert_masked(validator)
    # The stored key must not be sent to the frontend as a default.
    assert marker.default is vol.UNDEFINED

    with aioresponses() as m:
        m.get(DETAIL, payload=_station(222, "Hauptstr. 9"), repeat=True)
        result = await hass.config_entries.flow.async_configure(
            result["flow_id"],
            {"name": "Renamed", "station_number": "222"},
        )
        await hass.async_block_till_done()

    assert result["type"] == FlowResultType.ABORT
    assert result["reason"] == "reconfigure_successful"
    assert entry.data["api_key"] == "STORED-KEY"
    assert entry.data["name"] == "Renamed"

