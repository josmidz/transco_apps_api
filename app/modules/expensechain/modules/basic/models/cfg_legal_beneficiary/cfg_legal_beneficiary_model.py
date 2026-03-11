
import uuid
from app.modules.core.schemas.user_schema import OthersInfo
from pydantic import Field
from beanie import PydanticObjectId
from app.modules.core.utils.model.field_decorator import translation_meta

from app.modules.core.utils.model.base_document import BaseDocument
from app.modules.core.models.mapping_keys import CollectionKey
from typing import   Annotated, List, Optional
from app.modules.core.enums.type_enum import EGLOBAL_DATA_TYPE, EGLOBAL_DATA_TYPE_CONSTRAINTS, EGLOBAL_EXTRA_METAS
 
class CfgLegalBeneficiaryModel(BaseDocument):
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
                f"{EGLOBAL_EXTRA_METAS.FIELD_ORDERING.value}":"id,identifier,name_or_company_name,id_nat,bank_account_number,phone_number,email_address,ref_bank_id",
                f"{EGLOBAL_EXTRA_METAS.EXCLUDED_FIELDS.value}":"others,created_by_id,id,is_activated,created_at,updated_at,sys_organization_id",
                f"{EGLOBAL_EXTRA_METAS.UPPERCASED_FIELD_VALUES.value}":"identifier,name_or_company_name"
            }
        )
    )

    identifier: str = Field(
        default_factory=lambda: f"{uuid.uuid4().hex[:8]}",
        description="Unique identifier for the document",
        json_schema_extra=translation_meta(may_have_translation=False, to_be_translated_in_front=False, data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING.value}": True})
    )

    ref_bank_id: Optional[PydanticObjectId] = Field(
        default=None,
        description="bank",
        json_schema_extra=translation_meta(
            may_have_translation=False, 
            to_be_translated_in_front=False, 
            data_type={f"{EGLOBAL_DATA_TYPE.IS_SELECT.value}": True},
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.MODEL_REFERENCE.value}":"refBanks",
                # f"{EGLOBAL_EXTRA_METAS.JOIN_ORGANIZATION_QUERY.value}":True
            }
        )
    )

    name_or_company_name: str = Field(
        ...,
        description="Name of the company",
        json_schema_extra=translation_meta(
            may_have_translation=True, 
            to_be_translated_in_front=True, 
            data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING.value}": True}
        )
    )
    id_nat: str = Field(
        ...,
        description="National identification",
        json_schema_extra=translation_meta(
            may_have_translation=False, 
            to_be_translated_in_front=False, 
            data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING.value}": True}
        )
    )
    bank_account_number: str = Field(
        ...,
        description="Bank account number",
        json_schema_extra=translation_meta(
            may_have_translation=False, 
            to_be_translated_in_front=False, 
            data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING.value}": True},
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.DISPLAY_VALUE_ON_INPUT_SELECT.value}":True,
                f"{EGLOBAL_EXTRA_METAS.DISPLAY_VALUE_ON_TREE.value}":True,
                f"{EGLOBAL_EXTRA_METAS.DISPLAY_VALUE_ON_CASCADE.value}":True,
                "is_required":True,
                "minLength":12, # 12 for RIB, 15 for IBAN
                "maxLength":30,
                # "regex":"^[0-9]{12,30}$",
                # "input_format":"00000-00000-00000000000-00"
                "has_input_format":True,
                "external_input_format_from_selected__ref_bank_id__on_field__rib_account_number_format_str":True
            },
        )
    )
    
    phone_number: str = Field(
        ...,
        description="Phone number",
        json_schema_extra=translation_meta(
            may_have_translation=False, 
            to_be_translated_in_front=False, 
            data_type={f"{EGLOBAL_DATA_TYPE.IS_PHONE_NUMBER.value}": True}
        )
    )
    email_address: Optional[str] = Field(
        default=None,
        description="Email address",
        json_schema_extra=translation_meta(
            may_have_translation=False, 
            to_be_translated_in_front=False, 
            data_type={f"{EGLOBAL_DATA_TYPE.IS_EMAIL.value}": True}
        )
    )
    
    address: Optional[str] = Field(
        default='',
        description="Address",
        json_schema_extra=translation_meta(
            may_have_translation=True, 
            to_be_translated_in_front=True, 
            data_type={f"{EGLOBAL_DATA_TYPE.IS_LONG_STRING.value}": True}
        )
    )
    

    # description_str: Optional[str] = Field(
    #     default="aucune description fournie",
    #     description="Descriptive note in plain text",
    #     json_schema_extra=translation_meta(
    #         may_have_translation=True, 
    #         to_be_translated_in_front=True, data_type={f"{EGLOBAL_DATA_TYPE.IS_LONG_STRING.value}": True})
    # )

    # description_html: Optional[str] = Field(
    #     default="<p>aucune description fournie</p>",
    #     description="Descriptive note in HTML format",
    #     json_schema_extra=translation_meta(may_have_translation=True, to_be_translated_in_front=True, data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING.value}": True})
    # )
    
    sys_organization_id: PydanticObjectId = Field(
        default=None,
        description="System organization ID",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING.value}": True, f"{EGLOBAL_DATA_TYPE_CONSTRAINTS.IS_NULLABLE.value}": True},
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.SKIP_ON_VIEW.value}":True
            }
        )
    )
    
    others: Optional[List["OthersInfo"]] = Field(
        default=[], 
        description="List of dynamic beneficiary others informations",
        json_schema_extra=translation_meta(
            may_have_translation=False,  
            to_be_translated_in_front=False, 
            data_type={f"{EGLOBAL_DATA_TYPE.IS_ARRAY_OF_OBJECT.value}": True},
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.SKIP_ON_VIEW.value}":True
            }
        )
    )  
     
    class Settings:
        name = f"{CollectionKey.CFG_LEGAL_BENEFICIARY.model_name}"
        validate_on_save = True
 
