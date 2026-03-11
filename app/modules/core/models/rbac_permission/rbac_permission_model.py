
from typing import List, Optional
import uuid
from pydantic import Field, model_validator
import re

from app.modules.core.utils.model.field_decorator import translation_meta
from app.modules.core.schemas.rbac_schema import EndpointRestrictedPlatformInfo, EndpointRestrictedProfilInfo
from beanie import PydanticObjectId
from app.modules.core.enums.type_enum import AppGeneratorType, EGLOBAL_DATA_TYPE, EGLOBAL_DATA_TYPE_CONSTRAINTS, EGLOBAL_EXTRA_METAS
from app.modules.core.utils.model.base_document import BaseDocument
from app.modules.core.models.mapping_keys import CollectionKey

class RbacPermissionModel(BaseDocument):
    """
    This collection defines RBAC permissions, grouping permissions within profiles.
    Generic permissions are grouped under the "FULL" or "*" profile.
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
                f"{EGLOBAL_EXTRA_METAS.DELETE_IF_NOT_USED_IN.value}": f"{CollectionKey.RBAC_PERMISSION_TARGET.value},{CollectionKey.RBAC_PERMISSION_ROLE.value}"
            }
        )
    )

    identifier: str = Field(
        default_factory=lambda: f"{uuid.uuid4().hex[:8]}",
        description="Unique identifier for the permission",
        json_schema_extra=translation_meta(may_have_translation=False, to_be_translated_in_front=False, data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING.value}": True})
    )

    label: str = Field(
        ...,
        description="Label of the permission, if targeted_id is given, name can correspond to module,or app name [eg: cores, users]",
        json_schema_extra=translation_meta(
            may_have_translation=True,
            to_be_translated_in_front=True,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING.value}": True},
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.DISPLAY_VALUE_ON_TREE.value}": True,
                f"{EGLOBAL_EXTRA_METAS.DISPLAY_VALUE_ON_INPUT_SELECT.value}": True,
            }
        )
    )

    rbac_title_id: PydanticObjectId = Field(
        default=None,
        description="ID of the rbac title",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            exclude_from_update_head=True,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_SELECT.value}": True},
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.MODEL_REFERENCE.value}": f"{CollectionKey.RBAC_TITLE.value}",
            }
        )
    )

    is_sudo_delegated_action: Optional[bool] = Field(
        default=False,
        description="if true Indicates the accessing this endpoint  OTP validation (true: requires OTP)",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_BOOLEAN.value}": True},
            overview_data_type={f"{EGLOBAL_DATA_TYPE.IS_BOOLEAN.value}": True},
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.DISPLAY_ON_OVERVIEW.value}": True
            }
        )
    )

    is_available_for_rls: Optional[bool] = Field(
        default=False,
        description="if true Indicates the accessing this endpoint  OTP validation (true: requires OTP)",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_BOOLEAN.value}": True},
            overview_data_type={f"{EGLOBAL_DATA_TYPE.IS_BOOLEAN.value}": True},
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.DISPLAY_ON_OVERVIEW.value}": True
            }
        )
    )

    is_sudo_cross_organization_validation_action: Optional[bool] = Field(
        default=False,
        description="if true Indicates the accessing this endpoint  OTP validation (true: requires OTP)",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_BOOLEAN.value}": True},
            overview_data_type={f"{EGLOBAL_DATA_TYPE.IS_BOOLEAN.value}": True},
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.DISPLAY_ON_OVERVIEW.value}": True
            }
        )
    )
    
    is_sudo_inter_connected_organization_validation_action: Optional[bool] = Field(
        default=False,
        description="if true Indicates the accessing this endpoint  OTP validation (true: requires OTP)",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_BOOLEAN.value}": True},
            overview_data_type={f"{EGLOBAL_DATA_TYPE.IS_BOOLEAN.value}": True},
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.DISPLAY_ON_OVERVIEW.value}": True
            }
        )
    )

    description_str: Optional[str] = Field(
        default="Aucune description fournie.",
        description="Plain-text description of the permission",
        json_schema_extra=translation_meta(
            may_have_translation=True,
            to_be_translated_in_front=True,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_LONG_STRING.value}": True},
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.DISPLAY_ON_OVERVIEW.value}": True,
                f"{EGLOBAL_EXTRA_METAS.SECONDARY_DISPLAY_VALUE_ON_INPUT_SELECT.value}": True,
            }
        )
    )

    description_html: Optional[str] = Field(
        default="<p>Aucune description fournie.</p>",
        description="HTML-formatted description of the permission",
        json_schema_extra=translation_meta(
            may_have_translation=True,
            exclude_from_head=True,
            to_be_translated_in_front=True,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_LONG_STRING.value}": True}
        )
    )

    flag: str = Field(
        ...,
        description="Unique key for hard-coded references",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            exclude_from_head=True,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING.value}": True}
        )
    )

    is_default: Optional[bool] = Field(
        default=False,
        description="if default == true, its means it cannot be fetch when creating a custom role, it has to be added automatically Ex= loading own notification, reset password,",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            exclude_from_head=True,
            to_be_translated_in_front=False,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_BOOLEAN.value}": True}
        )
    )

    is_sudo_action: Optional[bool] = Field(
        default=False,
        description="if is_sudo_action == true, its required totp validation",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_BOOLEAN.value}": True}
        )
    )
    is_sudo_group_action: Optional[bool] = Field(
        default=False,
        description="if is_sudo_action == true, its required totp validation of many validators",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_BOOLEAN.value}": True}
        )
    )
    is_system_sudo_group_action: Optional[bool] = Field(
        default=False,
        description="if is_system_sudo_group_action == true, its required totp validation or many validators from system org even data is submitted by other organizations",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            exclude_from_head=True,
            to_be_translated_in_front=False,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_BOOLEAN.value}": True}
        )
    )

    is_accessible_to_all_profil: Optional[bool] = Field(
        default=False,
        description="Indicates if the permission is accessible to all profil",
        json_schema_extra=translation_meta(may_have_translation=False, to_be_translated_in_front=False, data_type={f"{EGLOBAL_DATA_TYPE.IS_BOOLEAN.value}": True})
    )

    menu_accessible_to_all_profil_flag: Optional[str] = Field(
        default=None,
        description="Unique key for hard-coded references",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            exclude_from_head=True,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING.value}": True}
        )
    )
    app_accessible_to_all_profil_flag: Optional[str] = Field(
        default=None,
        description="Unique key for hard-coded references",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            exclude_from_head=True,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING.value}": True}
        )
    )

    action_accessible_to_all_profil_flag: Optional[str] = Field(
        default=None,
        description="Unique key for hard-coded references",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            exclude_from_head=True,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING.value}": True}
        )
    )

    component_accessible_to_all_profil_flag: Optional[str] = Field(
        default=None,
        description="Unique key for hard-coded references",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            exclude_from_head=True,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING.value}": True}
        )
    )

    @model_validator(mode='before')
    def generate_flag_if_not_provided(cls, values):
        """
        Custom validator to generate the 'flag' field if not provided.
        """
        if "flag" not in values or not values["flag"]:
            name = values.get("label")
            if name:
                sanitized_name = re.sub(r"[^a-zA-Z0-9]", "_", name).lower()
                values["flag"] = f"{sanitized_name}_{len(name)}"
        return values

    class Settings:
        name = f"{CollectionKey.RBAC_PERMISSION.model_name}"
        validate_on_save = True
        
        
        