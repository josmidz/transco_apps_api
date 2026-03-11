
from typing import Optional
import uuid
from app.modules.core.enums.type_enum import EGLOBAL_DATA_TYPE, EGLOBAL_DATA_TYPE_CONSTRAINTS, EGLOBAL_EXTRA_METAS
from pydantic import Field
from app.modules.core.utils.model.field_decorator import translation_meta
from beanie import PydanticObjectId
from app.modules.core.utils.model.base_document import BaseDocument
from app.modules.core.models.mapping_keys import CollectionKey
from app.modules.core.enums.type_enum import EExpenseVerificatorType
 
class OpsExpenseVerificatorModel(BaseDocument):
    """
    This collection defines the relationship between user and expense account for expense verificator.
    """
    id: Optional[PydanticObjectId] = Field(
        default_factory=PydanticObjectId,
        alias="_id",
        description="MongoDB ObjectId",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING.value}": True},
            extra_metas={
                "upsert_if_exist_with_props":"sys_user_id,ops_expense_account_id,verificator_type",
                f"{EGLOBAL_EXTRA_METAS.EXCLUDED_FIELDS.value}":"ops_expense_account_id,created_by_id,id,is_activated,created_at,updated_at",

            }
        )
    )

    identifier: str = Field(
        default_factory=lambda: f"{uuid.uuid4().hex[:8]}",
        description="Unique identifier for the expense verificator",
        json_schema_extra=translation_meta(may_have_translation=False, to_be_translated_in_front=False, data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING.value}": True})
    ) 
    
    sys_user_id: PydanticObjectId = Field(
        default=None,
        description="User id",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_SELECT.value}": True, f"{EGLOBAL_DATA_TYPE_CONSTRAINTS.IS_NULLABLE.value}": True},
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.SKIP_ON_VIEW.value}":True
            }
        )
    )

    verificator_type : EExpenseVerificatorType = Field(
        default=EExpenseVerificatorType.ASSOCIATED_TO_ACCOUNT,
        description="Verificator type",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_ENUM.value}": True},
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.ENUM_DATA_SOURCE.value}":"EExpenseVerificatorType",
                f"{EGLOBAL_EXTRA_METAS.DISPLAY_ON_OVERVIEW.value}":True,
                f"{EGLOBAL_EXTRA_METAS.STATUS_COLORS.value}":"<associated_to_account,4CAF50,E8F5E9>,<global,2196F3,E3F2FD>"
            }
        )
    )

    ops_expense_account_id: Optional[PydanticObjectId] = Field(
        default=None,
        description="Expense account id",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_SELECT.value}": True, f"{EGLOBAL_DATA_TYPE_CONSTRAINTS.IS_NULLABLE.value}": True},
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.SKIP_ON_VIEW.value}":True
            }
        )
    )
    
    sys_organization_id: PydanticObjectId = Field(
        default=None,
        description="Organization id",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_SELECT.value}": True, f"{EGLOBAL_DATA_TYPE_CONSTRAINTS.IS_NULLABLE.value}": True},
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.SKIP_ON_VIEW.value}":True
            }
        )
    )
    
    
    class Settings:
        name = f"{CollectionKey.OPS_EXPENSE_VERIFICATOR.model_name}"
        validate_on_save = True
 
