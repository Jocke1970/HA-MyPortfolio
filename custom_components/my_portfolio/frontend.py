"""Public static card code only; private data stays behind the admin API."""
import logging
from pathlib import Path
from urllib.parse import urlsplit

_LOGGER=logging.getLogger(__name__)
CARD_PATH="/my_portfolio/my-portfolio-card.js"
CARD_URL=CARD_PATH


async def ensure_resource(resources):
    # HA resource collection is lazy. Never create an item before loading it.
    if not resources.loaded:
        await resources.async_load()
        resources.loaded = True
    existing=[item for item in resources.async_items() if urlsplit(item["url"]).path==CARD_PATH
              and not urlsplit(item["url"]).netloc]
    if len(existing)>1:
        return "duplicate_manual_review"
    if existing:
        row=existing[0]
        if row.get("type")!="module":
            return "manual_review"
        if row["url"]!=CARD_URL:
            await resources.async_update_item(row["id"],{"url":CARD_URL,"res_type":"module"})
        return "registered"
    await resources.async_create_item({"url":CARD_URL,"res_type":"module"})
    return "registered"


async def async_register_frontend(hass):
    from homeassistant.components.http import StaticPathConfig
    if not hass.data.get("my_portfolio_frontend_registered"):
        await hass.http.async_register_static_paths([
            StaticPathConfig(CARD_PATH,str(Path(__file__).parent/"www"/"my-portfolio-card.js"),False),
            StaticPathConfig("/my_portfolio/brand.png",str(Path(__file__).parent/"brand"/"icon.png"),True),
            StaticPathConfig("/my_portfolio/revolut.svg",str(Path(__file__).parent/"brand"/"revolut.svg"),True),
            StaticPathConfig("/my_portfolio/nordnet.webp",str(Path(__file__).parent/"brand"/"nordnet.webp"),True),
        ])
        hass.data["my_portfolio_frontend_registered"]=True
    try:
        from homeassistant.components.lovelace import LOVELACE_DATA
        lovelace=hass.data.get(LOVELACE_DATA)
        if lovelace is None or lovelace.resource_mode!="storage":
            return "manual_required"
        return await ensure_resource(lovelace.resources)
    except Exception:  # Resource registration is optional; do not break backend.
        _LOGGER.warning("Automatic My Portfolio resource registration unavailable; add %s as a JavaScript module", CARD_URL)
        return "manual_required"
