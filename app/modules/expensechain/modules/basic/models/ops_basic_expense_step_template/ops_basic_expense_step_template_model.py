from datetime import datetime
from typing import Optional
from app.modules.core.utils.model.field_decorator import translation_meta
from beanie import PydanticObjectId
from app.modules.core.enums.type_enum import EGLOBAL_DATA_TYPE, EGLOBAL_DATA_TYPE_CONSTRAINTS, EGLOBAL_EXTRA_METAS
from pydantic import BaseModel, Field
from app.modules.core.utils.model.base_document import BaseDocument
from app.modules.core.models.mapping_keys import CollectionKey
from app.modules.core.enums.type_enum import ETemplateEngineType


class OpsBasicExpenseStepTemplateModel(BaseDocument):
    id: Optional[PydanticObjectId] = Field(
        default_factory=PydanticObjectId,
        alias="_id",
        description="MongoDB ObjectId",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING.value}": True},
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.SKIP_ON_VIEW.value}":True,
            }
        )
    )
    
    template_content: Optional[str] = Field(
        ...,
        description="Plain-Text contening html content",
        json_schema_extra=translation_meta(
            may_have_translation=False, 
            to_be_translated_in_front=False, 
            data_type={"is_html_editor": True},
            extra_metas={
                "is_required":True,

            },
            
        )
    )

    template_engine_type: ETemplateEngineType = Field(
        default=ETemplateEngineType.HTML,
        description="Template engine",
        json_schema_extra=translation_meta(
            may_have_translation=False, 
            to_be_translated_in_front=False, 
            # exclude_from_head=True,
            exclude_from_update_head=True,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_ENUM.value}": True},
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.ENUM_DATA_SOURCE.value}":"ETemplateEngineType", 
                f"{EGLOBAL_EXTRA_METAS.DISPLAY_ON_OVERVIEW.value}":True,
                f"{EGLOBAL_EXTRA_METAS.STATUS_COLORS.value}":"<html,4CAF50,E8F5E9>,<jinja,2196F3,E3F2FD>,<markdown,FF9800,FFF3E0>"
            }
        )
    )
    
    ref_basic_expense_step_id: PydanticObjectId = Field(
        ...,
        description="ID of the associated expense step",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_SELECT.value}": True},
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.MODEL_REFERENCE.value}":"refBasicExpenseChainSteps",
                "upsert_if_exist_with_props":"ref_basic_expense_step_id,sys_organization_id"
            }
        )
    ) 

    # ORGANIZATION ID
    sys_organization_id: PydanticObjectId = Field(
        ...,
        description="ID of the associated organization",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING.value}": True}
        )
    )

    class Settings:
        name = f"{CollectionKey.OPS_BASIC_EXPENSE_STEP_TEMPLATE.model_name}"
        validate_on_save = True
