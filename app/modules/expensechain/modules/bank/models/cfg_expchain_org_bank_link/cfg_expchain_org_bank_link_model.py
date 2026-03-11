
import uuid
from app.modules.core.schemas.user_schema import OthersInfo
from app.modules.core.enums.type_enum import EGLOBAL_DATA_TYPE, EGLOBAL_DATA_TYPE_CONSTRAINTS, EGLOBAL_EXTRA_METAS
from pydantic import Field
from beanie import PydanticObjectId
from app.modules.core.utils.model.field_decorator import translation_meta

from app.modules.core.utils.model.base_document import BaseDocument
from app.modules.core.models.mapping_keys import CollectionKey
from typing import   Annotated, List, Optional
from app.modules.expensechain.modules.bank.enums.bank_enum import EBankAndOrgContractValidationStatus
 
# PERMET A UNE ORGANISATION ET A UNE BANQUE D'ETRE LIÉE POUR ETRE UTILISEE DANS LA CHAINE DE PENSE
class CfgExpchainOrgBankLinkModel(BaseDocument):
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
                f"{EGLOBAL_EXTRA_METAS.FIELD_ORDERING.value}":"id,identifier,contract_validation_status,ref_bank_id,client_organization_id,bank_organization_id,created_at,cfg_expchain_org_bank_contract_id",
                # "delete_if_not_used_in":"cfg_expchain_org_bank_contract",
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

    contract_validation_status: Optional[EBankAndOrgContractValidationStatus] = Field(
        default=EBankAndOrgContractValidationStatus.PENDING,
        description="Status of the contract validation",
        json_schema_extra=translation_meta(
            may_have_translation=False, 
            exclude_from_head=True,
            to_be_translated_in_front=False, 
            data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING.value}": True}
        )
    )

    ref_bank_id: PydanticObjectId = Field(
        ...,
        description="ID of the bank",
        json_schema_extra=translation_meta(
            may_have_translation=False, 
            to_be_translated_in_front=False, 
            data_type={f"{EGLOBAL_DATA_TYPE.IS_SELECT.value}": True},
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.MODEL_REFERENCE.value}":"refBanks",
            }
        )
    )

    bank_organization_id: Optional[PydanticObjectId] = Field(
        default=None,
        description="ID of the bank organization",
        json_schema_extra=translation_meta(
            may_have_translation=False, 
            to_be_translated_in_front=False, 
            data_type={f"{EGLOBAL_DATA_TYPE.IS_SELECT.value}": True},
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.MODEL_REFERENCE.value}":"sysOrganizations",
            }
        )
    )
 
    client_organization_id: PydanticObjectId = Field(
        ...,
        description="ID of the client organization",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_SELECT.value}": True},
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.MODEL_REFERENCE.value}":"sysOrganizations",
            }
        )
    )  
     
    class Settings:
        name = f"{CollectionKey.CFG_EXPCHAIN_ORG_BANK_LINK.model_name}"
        validate_on_save = True
 
