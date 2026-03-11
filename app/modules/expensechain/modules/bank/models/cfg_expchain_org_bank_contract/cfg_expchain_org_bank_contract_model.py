
import uuid
from app.modules.core.enums.type_enum import EGLOBAL_DATA_TYPE, EGLOBAL_DATA_TYPE_CONSTRAINTS, EGLOBAL_EXTRA_METAS
from pydantic import Field
from beanie import PydanticObjectId
from app.modules.core.utils.model.field_decorator import translation_meta

from app.modules.core.utils.model.base_document import BaseDocument
from app.modules.core.models.mapping_keys import CollectionKey
from typing import   Annotated, List, Optional
 
# PERMET DE GERER LES CONTRATS(DOCUMENTS) QUI LIE UNE ORGANISATION ET UNE BANQUE POUR ETRE UTILISEE DANS LA CHAINE DE PENSE
class CfgExpchainOrgBankContractModel(BaseDocument):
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
                f"{EGLOBAL_EXTRA_METAS.FIELD_ORDERING.value}":"id,identifier,cfg_org_to_expchain_bank_id,bank_organization_signed_file_id,client_organization_signed_file_id,created_at",
                "delete_if_not_used_in":"cfg_expchain_org_bank_contract",
                f"{EGLOBAL_EXTRA_METAS.EXCLUDED_FIELDS.value}":"others,created_by_id,id,is_activated,created_at,updated_at,sys_organization_id",
                f"{EGLOBAL_EXTRA_METAS.UPPERCASED_FIELD_VALUES.value}":"identifier,name"
            }
        )
    )

    identifier: str = Field(
        default_factory=lambda: f"{uuid.uuid4().hex[:8]}",
        description="Unique identifier for the document",
        json_schema_extra=translation_meta(may_have_translation=False, to_be_translated_in_front=False, data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING.value}": True})
    )  

     
    cfg_org_to_expchain_bank_id: PydanticObjectId = Field(
        ...,
        description="ID of the cfg_org_to_expchain_bank",
        json_schema_extra=translation_meta(
            may_have_translation=False, 
            to_be_translated_in_front=False, 
            data_type={f"{EGLOBAL_DATA_TYPE.IS_SELECT.value}": True},
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.MODEL_REFERENCE.value}":"cfg_org_to_expchain_bank",
            }
        )
    )

    bank_organization_signed_file_id: Optional[PydanticObjectId] = Field(
        default=None,
        description="ID of the bank organization signed file",
        json_schema_extra=translation_meta(
            may_have_translation=False, 
            to_be_translated_in_front=False, 
            data_type={f"{EGLOBAL_DATA_TYPE.IS_SELECT.value}": True},
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.MODEL_REFERENCE.value}":"archFiles",
            }
        )
    )
    bank_organization_signed_date: Optional[str] = Field(
        default=None,
        description="Date of the bank organization signed",
        json_schema_extra=translation_meta(
            may_have_translation=False, 
            to_be_translated_in_front=False, 
            data_type={f"{EGLOBAL_DATA_TYPE.IS_DATE.value}": True}
        )
    )
    
    bank_organization_signed_by_id: Optional[PydanticObjectId] = Field(
        default=None,
        description="ID of the bank organization signed by",
        json_schema_extra=translation_meta(
            may_have_translation=False, 
            to_be_translated_in_front=False, 
            data_type={f"{EGLOBAL_DATA_TYPE.IS_SELECT.value}": True},
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.MODEL_REFERENCE.value}":"sysUsers",
            }
        )
    )
 
    client_organization_signed_file_id: PydanticObjectId = Field(
        ...,
        description="ID of the client organization signed file",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_SELECT.value}": True},
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.MODEL_REFERENCE.value}":"archFiles",
            }
        )
    )  
    
    client_organization_signed_date: Optional[str] = Field(
        default=None,
        description="Date of the client organization signed",
        json_schema_extra=translation_meta(
            may_have_translation=False, 
            to_be_translated_in_front=False, 
            data_type={f"{EGLOBAL_DATA_TYPE.IS_DATE.value}": True}
        )
    )
    
    client_organization_signed_by_id: PydanticObjectId = Field(
        ...,
        description="ID of the client organization signed by",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_SELECT.value}": True},
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.MODEL_REFERENCE.value}":"sysUsers",
            }
        )
    )  
     
    class Settings:
        name = f"{CollectionKey.CFG_EXPCHAIN_ORG_BANK_CONTRACT.model_name}"
        validate_on_save = True
 
