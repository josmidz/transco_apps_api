# RowLevelSecurity
from app.modules.core.utils.model.field_decorator import translation_meta
from beanie import PydanticObjectId
from app.modules.core.utils.model.base_model_mixin import BaseModelMixin
from pydantic import BaseModel, Field
from typing import Optional
from app.modules.core.enums.type_enum import EGLOBAL_EXTRA_METAS
from app.modules.core.models.mapping_keys import CollectionKey

class RlsByPassedUsers(BaseModel):
    id: Optional[PydanticObjectId] = Field(
        default_factory=PydanticObjectId,
        alias="_id",
        description="MongoDB ObjectId",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            data_type={"is_string": True},
            extra_metas={
                "skip_on_view":True,
            }
        )
    )
    
    sys_user_id: PydanticObjectId = Field(
        default=None,
        description="User Account ID",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            exclude_from_head=True,
            data_type={"is_select": True},
            extra_metas={
                "select_source_model":"sysUsers",
            }
        )
    )

class RlsNeverAccessForUsers(BaseModel):
    id: Optional[PydanticObjectId] = Field(
        default_factory=PydanticObjectId,
        alias="_id",
        description="MongoDB ObjectId",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            data_type={"is_string": True},
            extra_metas={
                "skip_on_view":True,
            }
        )
    )
    
    sys_user_id: PydanticObjectId = Field(
        default=None,
        description="User Account ID",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            exclude_from_head=True,
            data_type={"is_select": True},
            extra_metas={
                "select_source_model":"sysUsers",
            }
        )
    )


class RlsByPassedGroups(BaseModel):
    id: Optional[PydanticObjectId] = Field(
        default_factory=PydanticObjectId,   
        alias="_id",
        description="MongoDB ObjectId",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            data_type={"is_string": True},
            extra_metas={
                "skip_on_view":True,
            }
        )
    )
    
    ref_sudo_rls_security_group_id: PydanticObjectId = Field(
        default=None,
        description="RLS Group ID",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            exclude_from_head=True,
            data_type={"is_select": True},
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.MODEL_REFERENCE.value}":f"{CollectionKey.REF_SUDO_RLS_SECURITY_GROUP.value}",
                # "select_source_model":f"{CollectionKey.REF_SUDO_RLS_SECURITY_GROUP.model_name}",
            }
        )
    )

class RlsNeverAccessForGroups(BaseModel):
    id: Optional[PydanticObjectId] = Field(
        default_factory=PydanticObjectId,   
        alias="_id",
        description="MongoDB ObjectId",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            data_type={"is_string": True},
            extra_metas={
                "skip_on_view":True,
            }
        )
    )
    
    ref_sudo_rls_security_group_id: PydanticObjectId = Field(
        default=None,
        description="RLS Group ID",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            exclude_from_head=True,
            data_type={"is_select": True},
            extra_metas={
                "select_source_model":"refSudoRlsSecurityGroups",
            }
        )
    )

class RowLevelSecurityUsersIncludedForCheck(BaseModel):
    id: Optional[PydanticObjectId] = Field(
        default_factory=PydanticObjectId,
        alias="_id",
        description="MongoDB ObjectId",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            data_type={"is_string": True},
            extra_metas={
                "skip_on_view":True,
            }
        )
    )
    
    sys_user_id: PydanticObjectId = Field(
        default=None,
        description="User Account ID",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            exclude_from_head=True,
            data_type={"is_select": True},
            extra_metas={
                "select_source_model":"sysUsers",
            }
        )
    )

class RlsByPassedRoles(BaseModel):
    id: Optional[PydanticObjectId] = Field(
        default_factory=PydanticObjectId,
        alias="_id",
        description="MongoDB ObjectId",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            data_type={"is_string": True},
            extra_metas={
                "skip_on_view":True,
            }
        )
    )
    
    rbac_role_id: PydanticObjectId = Field(
        default=None,
        description="User Role ID",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            exclude_from_head=True,
            data_type={"is_select": True},
            extra_metas={
                "select_source_model":"rbacRoles",
            }
        )
    )


