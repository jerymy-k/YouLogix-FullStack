from app.modules.zone.models import Zone
from app.modules.zone.schemas import ZoneCreate, ZoneResponse


def to_zone_response(zone: Zone) -> ZoneResponse:
    return ZoneResponse.model_validate(zone)


def to_zone_model(data: ZoneCreate) -> Zone:
    return Zone(**data.model_dump())
