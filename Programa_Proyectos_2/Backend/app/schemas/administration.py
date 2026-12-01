from pydantic import Field

from app.schemas.base import InputModel
from app.schemas.order import OrderUpdate


class AdministrativeReason(InputModel):
    reason: str = Field(min_length=1, max_length=500)


class AdministrativeOrderUpdate(AdministrativeReason):
    changes: OrderUpdate
