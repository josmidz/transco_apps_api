
from typing import Dict, List, Optional
import uuid
from pydantic import Field
from beanie import PydanticObjectId

from app.modules.core.utils.model.base_document import BaseDocument
from app.modules.core.utils.model.field_decorator import translation_meta
from app.modules.core.enums.type_enum import EGLOBAL_DATA_TYPE, EGLOBAL_DATA_TYPE_CONSTRAINTS, EGLOBAL_EXTRA_METAS
from app.modules.core.models.mapping_keys import CollectionKey
from app.modules.core.types.saas import CurrencyExchangeSetupScope, SaasConfigContactInfo

class CfgSaasConfigModel(BaseDocument):
    """
    This collection defines the SaaS configuration and settings.
    """
    id: Optional[PydanticObjectId] = Field(
        default_factory=PydanticObjectId,
        alias="_id",
        description="MongoDB ObjectId",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING.value}": True}
        )
    )

    identifier: str = Field(
        default_factory=lambda: f"{uuid.uuid4().hex[:8]}",
        description="Unique identifier for the SaaS configuration",
        json_schema_extra=translation_meta(may_have_translation=False, to_be_translated_in_front=False, data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING.value}": True})
    )

    sms_sender_name: str = Field(
        default="Transco",
        description="SMS sender ID",
        json_schema_extra=translation_meta(may_have_translation=False, to_be_translated_in_front=False, data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING.value}": True})
    )
    theme_id: Optional[PydanticObjectId] = Field(
        default=None,
        description="ID of the theme used for the SaaS configuration",
        json_schema_extra=translation_meta(may_have_translation=False, to_be_translated_in_front=False, data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING.value}": True})
    )

    contact_info: List["SaasConfigContactInfo"] = Field(
        ...,
        description="List of contact email addresses, contact phone numbers, or addresses",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_ARRAY_OF_OBJECT.value}": True}
        )
    )

    currency_exchange_setup_scope: Optional[CurrencyExchangeSetupScope] = Field(
        default=CurrencyExchangeSetupScope.SYSTEM,
        description="Scope of the currency exchange setup (e.g., SYSTEM or CUSTOM)",
        json_schema_extra=translation_meta(may_have_translation=False, to_be_translated_in_front=False, data_type={f"{EGLOBAL_DATA_TYPE.IS_ENUM.value}": True})
    )

    class Settings:
        name = f"{CollectionKey.CFG_SAAS_CONFIG.model_name}"
        validate_on_save = True
