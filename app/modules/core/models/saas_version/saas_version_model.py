from typing import Annotated, List, Optional
import uuid
from app.modules.core.enums.type_enum import EGLOBAL_DATA_TYPE, EGLOBAL_DATA_TYPE_CONSTRAINTS, EGLOBAL_EXTRA_METAS
from pydantic import Field
from app.modules.core.utils.model.field_decorator import translation_meta
from beanie import PydanticObjectId
from app.modules.core.utils.model.base_document import BaseDocument
from app.modules.core.models.mapping_keys import CollectionKey
from beanie import  Indexed, PydanticObjectId
 
class SaasVersionModel(BaseDocument):
    """
    This collection defines the SaaS versions and their metadata.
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
        description="Unique identifier for the SaaS version",
        json_schema_extra=translation_meta(may_have_translation=False, to_be_translated_in_front=False, data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING.value}": True})
    )

    version_name: Annotated[str, Indexed(unique=True, name="ssaver_name_index")] = Field(
        ...,
        description="Name of the SaaS version (e.g., 1.0.0-alpha)",
        json_schema_extra=translation_meta(may_have_translation=True, to_be_translated_in_front=True, data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING.value}": True})
    )

    minor: str = Field(
        ...,
        description="Minor version of the SaaS (e.g., 1 in 1.x.x)",
        json_schema_extra=translation_meta(may_have_translation=False, to_be_translated_in_front=False, data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING.value}": True})
    )

    major: str = Field(
        ...,
        description="Major version of the SaaS (e.g., 2 in 2.x.x)",
        json_schema_extra=translation_meta(may_have_translation=False, to_be_translated_in_front=False, data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING.value}": True})
    )

    patch: str = Field(
        ...,
        description="Patch version of the SaaS (e.g., 3 in x.x.3)",
        json_schema_extra=translation_meta(may_have_translation=False, to_be_translated_in_front=False, data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING.value}": True})
    )

    url_segment: str = Field(
        ...,
        description="URL segment representing the API version (e.g., /v1)",
        json_schema_extra=translation_meta(may_have_translation=False, to_be_translated_in_front=False, data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING.value}": True})
    )

    is_current: bool = Field(
        default=False,
        description="Indicates whether this version is the current active version",
        json_schema_extra=translation_meta(may_have_translation=False, to_be_translated_in_front=False, data_type={f"{EGLOBAL_DATA_TYPE.IS_BOOLEAN.value}": True})
    )

    is_validated: bool = Field(
        default=False,
        description="Indicates whether this version has been validated",
        json_schema_extra=translation_meta(may_have_translation=False, to_be_translated_in_front=False, data_type={f"{EGLOBAL_DATA_TYPE.IS_BOOLEAN.value}": True})
    )

    developers: List[str] = Field(
        ...,
        description="List of developer names involved in the version",
        json_schema_extra=translation_meta(may_have_translation=False, to_be_translated_in_front=False, data_type={"is_array_of_strings": True})
    )

    release_notes_str: str = Field(
        default="Aucune note fournie.",
        description="Release notes in plain text",
        json_schema_extra=translation_meta(may_have_translation=True, to_be_translated_in_front=True, data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING.value}": True})
    )

    release_notes_html: str = Field(
        default="<p>Aucune note fournie.</p>",
        description="Release notes in HTML format",
        json_schema_extra=translation_meta(may_have_translation=True, to_be_translated_in_front=True, data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING.value}": True})
    )
     
    class Settings:
        name = f"{CollectionKey.SAAS_VERSION.model_name}"
        validate_on_save = True 
