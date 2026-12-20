"""Consume existing HA state snapshots only; never request refreshes or write data."""
from datetime import datetime
from decimal import Decimal, InvalidOperation


def _time(value):
    dt = datetime.fromisoformat(value)
    if dt.utcoffset() is None:
        raise ValueError
    return dt


def select_quote(states, instrument, now):
    """Match exact canonical identity; reject ambiguity and invalid timestamps."""
    candidates = []
    for state in states:
        attrs = state.attributes
        if attrs.get("instrument_id") != instrument:
            continue
        if state.state in ("unknown", "unavailable"):
            continue
        try:
            price = Decimal(state.state)
            currency = attrs["unit_of_measurement"]
            observed = _time(attrs["observed_at"])
            received = _time(attrs["received_at"])
            if not price.is_finite() or price <= 0 or not observed <= received <= now:
                continue
            if len(currency) != 3 or not currency.isascii() or not currency.isupper() or not currency.isalpha():
                continue
            source = attrs["source"]
            if not isinstance(source, str) or not source:
                continue
            candidates.append({"price": str(price), "currency": currency, "source": source,
                               "observed_at": observed.isoformat(), "received_at": received.isoformat(),
                               "age_seconds": (now - observed).total_seconds(),
                               "session": attrs.get("market_session_state", "unknown")})
        except (KeyError, ValueError, InvalidOperation, TypeError, OverflowError):
            continue
    if len(candidates) != 1:
        return {"status": "ambiguous" if candidates else "missing"}
    return {"status": "observed", **candidates[0]}


def snapshot(hass, instruments, now):
    # Entity registry identifies origin; matching arbitrary entity state is unsafe.
    from homeassistant.helpers import entity_registry as er
    registry = er.async_get(hass)
    states = []
    for item in registry.entities.values():
        if item.platform == "market_insights" and item.domain == "sensor" and item.disabled_by is None:
            state = hass.states.get(item.entity_id)
            if state is not None:
                states.append(state)
    return {i: select_quote(states, i, now) for i in sorted(set(instruments))}
