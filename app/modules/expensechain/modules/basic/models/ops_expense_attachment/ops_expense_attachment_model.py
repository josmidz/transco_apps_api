import uuid
from app.modules.core.enums.type_enum import ExpenseAttachmentFileStatusFlag, ExpenseChainAttachmentFileStatusFlag
from app.modules.core.enums.type_enum import EGLOBAL_DATA_TYPE, EGLOBAL_DATA_TYPE_CONSTRAINTS, EGLOBAL_EXTRA_METAS
from pydantic import Field
from app.modules.core.utils.model.field_decorator import translation_meta
from beanie import PydanticObjectId
from app.modules.core.utils.model.base_document import BaseDocument
from app.modules.core.models.mapping_keys import CollectionKey
from typing import   Optional
 
class OpsExpenseAttachmentModel(BaseDocument):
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
        json_schema_extra=translation_meta(may_have_translation=False, to_be_translated_in_front=False, data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING.value}": True})
    )
     
    # source_file
    sys_user_id: Optional[PydanticObjectId] = Field(
        default=None,
        description="ID of the associated user",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING.value}": True}
        )
    )
    
    source_file_flag:  ExpenseAttachmentFileStatusFlag = Field(
        default=ExpenseAttachmentFileStatusFlag.UPLOADED,
        json_schema_extra=translation_meta(
            may_have_translation=False, 
            to_be_translated_in_front=False, 
            data_type={f"{EGLOBAL_DATA_TYPE.IS_ENUM.value}": True},
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.ENUM_DATA_SOURCE.value}":"ExpenseAttachmentFileStatusFlag", 
            }
        )
    )
    
    ops_expense_amount_id: Optional[PydanticObjectId] = Field(
        default=None,
        description="ID of the associated expense amount id",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING.value}": True}
        )
    )

    ops_expense_operation_id: PydanticObjectId = Field(
        ...,
        description="ID of the associated expense operation",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING.value}": True}
        )
    )
    
    ops_expense_attachment_type_id: Optional[PydanticObjectId] = Field(
        default=None,
        description="ID of the associated expense attchment type",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_SELECT.value}": True},
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.MODEL_REFERENCE.value}":"expenseAttachments",
            }
        )
    )
     
    description: Optional[str] = Field(
        default="Aucune description fournie",
        description="description",
        json_schema_extra=translation_meta(
            may_have_translation=True, 
            to_be_translated_in_front=True, 
            data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING.value}": True}
        )
    )
    
    arch_file_id: PydanticObjectId = Field(
        ...,
        description="ID of the associated file",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            # data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING.value}": True}
            data_type={f"{EGLOBAL_DATA_TYPE.IS_SELECT.value}": True},
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.MODEL_REFERENCE.value}":"archFiles",
            }
        )
    )
    
    sys_organization_id: PydanticObjectId = Field(
        ...,
        description="ID of the associated organization",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING.value}": True}
        )
    ) 
    
    ref_basic_expense_step_id: Optional[PydanticObjectId] = Field(
        default=None,
        description="ID of the associated expense step",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING.value}": True}
        )
    )


    class Settings:
        name = f"{CollectionKey.OPS_EXPENSE_ATTACHMENT.model_name}"
        validate_on_save = True 
