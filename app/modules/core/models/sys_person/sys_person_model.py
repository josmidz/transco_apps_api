
from datetime import datetime
import uuid
from pydantic import Field,field_validator
from typing import Optional
from beanie import PydanticObjectId
from app.modules.core.utils.model.field_decorator import translation_meta
from app.modules.core.schemas.organization import format_date_of_birth_datetime
from app.modules.core.enums.type_enum import EGender
from app.modules.core.utils.model.base_document import BaseDocument
from app.modules.core.models.mapping_keys import CollectionKey
from app.modules.core.enums.type_enum import EGLOBAL_DATA_TYPE
from app.modules.core.enums.type_enum import EGLOBAL_DATA_TYPE_CONSTRAINTS
from app.modules.core.enums.type_enum import EGLOBAL_EXTRA_METAS
 
class SysPersonModel(BaseDocument):
    id: Optional[PydanticObjectId] = Field(
        default_factory=PydanticObjectId,
        alias="_id",
        description="MongoDB ObjectId",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING}": True}
        )
    )

    identifier: str = Field(
        default_factory=lambda: f"{uuid.uuid4().hex[:8]}",
        description="Unique identifier for the person",
        json_schema_extra=translation_meta(
            may_have_translation=False, 
            to_be_translated_in_front=False, 
            data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING}": True}
        )
    )
    # cfg_photo_id: Optional[PydanticObjectId] = Field(
    #     default=None,
    #     description="Photo URL for profile picture",
    #     json_schema_extra=translation_meta(
    #         may_have_translation=False, 
    #         to_be_translated_in_front=False, 
    #         data_type={"is_profile_file": True}
    #     )
    # )

    # Personal Information
    first_name: str = Field(
        ...,
        description="First name of the person",
        json_schema_extra=translation_meta(
            may_have_translation=True, 
            to_be_translated_in_front=True, 
            data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING}": True},
            extra_metas={
                f"{EGLOBAL_DATA_TYPE_CONSTRAINTS.IS_REQUIRED}":True,
                f"{EGLOBAL_DATA_TYPE_CONSTRAINTS.MIN_LENGTH}":3,
                f"{EGLOBAL_DATA_TYPE_CONSTRAINTS.MAX_LENGTH}":255,
                f"{EGLOBAL_EXTRA_METAS.DISPLAY_VALUE_ON_INPUT_SELECT.value}":True,
                f"{EGLOBAL_EXTRA_METAS.DISPLAY_VALUE_ON_TREE.value}":True,
                f"{EGLOBAL_EXTRA_METAS.DISPLAY_VALUE_ON_CASCADE.value}":True,
                f"{EGLOBAL_EXTRA_METAS.DISPLAY_ON_OVERVIEW.value}":True
            }
        )
    )

    last_name: str = Field(
        ...,
        description="Last name of the person",
        json_schema_extra=translation_meta(
            may_have_translation=True, 
            to_be_translated_in_front=True, 
            data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING}": True},
            extra_metas={
                f"{EGLOBAL_DATA_TYPE_CONSTRAINTS.IS_REQUIRED}":True,
                f"{EGLOBAL_DATA_TYPE_CONSTRAINTS.MIN_LENGTH}":3,
                f"{EGLOBAL_DATA_TYPE_CONSTRAINTS.MAX_LENGTH}":255,
                f"{EGLOBAL_EXTRA_METAS.DISPLAY_VALUE_ON_INPUT_SELECT.value}":True,
                f"{EGLOBAL_EXTRA_METAS.DISPLAY_VALUE_ON_TREE.value}":True,
                f"{EGLOBAL_EXTRA_METAS.DISPLAY_VALUE_ON_CASCADE.value}":True,
                f"{EGLOBAL_EXTRA_METAS.DISPLAY_ON_OVERVIEW.value}":True
            }
        )
    )

    sur_name: Optional[str] = Field(
        default=None,
        description="Middle or surname of the person",
        json_schema_extra=translation_meta(
            may_have_translation=True, 
            to_be_translated_in_front=True, 
            data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING}": True},
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.DISPLAY_ON_OVERVIEW.value}":True
            }
        )
    )

    gender: EGender = Field(
        default=EGender.MALE,
        description="Gender of the person",
        json_schema_extra=translation_meta(
            may_have_translation=False, 
            to_be_translated_in_front=False, 
            data_type={f"{EGLOBAL_DATA_TYPE.IS_ENUM}": True},
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.ENUM_DATA_SOURCE}":"EGender", 
                f"{EGLOBAL_EXTRA_METAS.DISPLAY_ON_OVERVIEW.value}":True
            }
        )
    )

    birth_date: Optional[datetime] = Field(
        default=None,
        description="date",
        json_schema_extra=translation_meta(
            may_have_translation=False, 
            to_be_translated_in_front=False, 
            data_type={f"{EGLOBAL_DATA_TYPE.IS_DATE.value}": True,f"{EGLOBAL_DATA_TYPE_CONSTRAINTS.IS_OPTIONAL.value}":True},
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.DISPLAY_ON_OVERVIEW.value}":True,
                f"{EGLOBAL_DATA_TYPE_CONSTRAINTS.IS_REQUIRED}":True,
                "only_future_date":False,
                "only_past_date":False,
                "only_future_date_and_today":False,
                "only_past_date_and_today":False,
                "only_today_date":False,
                "only_minor_age":False,
                "only_major_age":True,
            }
        )
    )

    birth_city: Optional[str] = Field(
        default=None,
        description="City of birth",
        json_schema_extra=translation_meta(
            may_have_translation=True, 
            to_be_translated_in_front=True, 
            data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING.value}": True,f"{EGLOBAL_DATA_TYPE_CONSTRAINTS.IS_OPTIONAL.value}":True},
             extra_metas={
                f"{EGLOBAL_EXTRA_METAS.DISPLAY_ON_OVERVIEW.value}":True
            }
        )
    )

    ref_birth_country_id: Optional[PydanticObjectId] = Field(
        default=None,
        description="Country of birth",
        json_schema_extra=translation_meta(
            may_have_translation=False, 
            to_be_translated_in_front=False, 
            data_type={f"{EGLOBAL_DATA_TYPE.IS_SELECT.value}": True,f"{EGLOBAL_DATA_TYPE_CONSTRAINTS.IS_OPTIONAL.value}":True},
            overview_data_type={f"{EGLOBAL_DATA_TYPE.IS_SELECT.value}": True,f"{EGLOBAL_DATA_TYPE_CONSTRAINTS.IS_OPTIONAL.value}":True},
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.MODEL_REFERENCE.value}":f"{CollectionKey.REF_COUNTRY.value}",
                f"{EGLOBAL_EXTRA_METAS.DISPLAY_ON_OVERVIEW.value}":True
                # f"{EGLOBAL_EXTRA_METAS.JOIN_ORGANIZATION_QUERY.value}":True
            }
            
        )
    )

    ref_nationality_id: Optional[PydanticObjectId] = Field(
        default=None,
        description="Nationality of the person",
        json_schema_extra=translation_meta(
            may_have_translation=True, 
            to_be_translated_in_front=True, 
            data_type={f"{EGLOBAL_DATA_TYPE.IS_SELECT.value}": True},
            overview_data_type={f"{EGLOBAL_DATA_TYPE.IS_SELECT.value}": True,f"{EGLOBAL_DATA_TYPE_CONSTRAINTS.IS_OPTIONAL.value}":True},
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.MODEL_REFERENCE.value}":f"{CollectionKey.REF_COUNTRY.value}",
                f"{EGLOBAL_EXTRA_METAS.DISPLAY_ON_OVERVIEW.value}":True
                # f"{EGLOBAL_EXTRA_METAS.JOIN_ORGANIZATION_QUERY.value}":True
            }
        )
    )

    ref_marital_status_id: Optional[PydanticObjectId] = Field(
        default=None,
        description="Marital status of the person",
        json_schema_extra=translation_meta(
            may_have_translation=False, 
            to_be_translated_in_front=False, 
            data_type={f"{EGLOBAL_DATA_TYPE.IS_SELECT.value}": True,f"{EGLOBAL_DATA_TYPE_CONSTRAINTS.IS_OPTIONAL.value}":True},
            overview_data_type={f"{EGLOBAL_DATA_TYPE.IS_SELECT.value}": True,f"{EGLOBAL_DATA_TYPE_CONSTRAINTS.IS_OPTIONAL.value}":True},
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.MODEL_REFERENCE.value}":f"{CollectionKey.REF_MARITAL_STATUS.value}",
                f"{EGLOBAL_EXTRA_METAS.DISPLAY_ON_OVERVIEW.value}":True
                # f"{EGLOBAL_EXTRA_METAS.JOIN_ORGANIZATION_QUERY.value}":True
            }
        )
    )

    number_of_children: Optional[int] = Field(
        default=0,
        description="Number of children",
        json_schema_extra=translation_meta(
            may_have_translation=False, 
            to_be_translated_in_front=False, 
            data_type={f"{EGLOBAL_DATA_TYPE.IS_INT.value}": True,f"{EGLOBAL_DATA_TYPE_CONSTRAINTS.IS_OPTIONAL.value}":True},
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.DISPLAY_ON_OVERVIEW.value}":True
            }
        )
    )

    ref_religion_id: Optional[PydanticObjectId] = Field(
        default=None,
        description="Religion of the person",
        json_schema_extra=translation_meta(
            may_have_translation=True, 
            to_be_translated_in_front=True, 
            data_type={f"{EGLOBAL_DATA_TYPE.IS_SELECT.value}": True,f"{EGLOBAL_DATA_TYPE_CONSTRAINTS.IS_OPTIONAL.value}":True},
            overview_data_type={f"{EGLOBAL_DATA_TYPE.IS_SELECT.value}": True,f"{EGLOBAL_DATA_TYPE_CONSTRAINTS.IS_OPTIONAL.value}":True},
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.MODEL_REFERENCE.value}":f"{CollectionKey.REF_RELIGION.value}",
                f"{EGLOBAL_EXTRA_METAS.DISPLAY_ON_OVERVIEW.value}":True
                # f"{EGLOBAL_EXTRA_METAS.JOIN_ORGANIZATION_QUERY.value}":True
            }, 
        )
    )

    # Address Information
    address_line1: Optional[str] = Field(
        default=None,
        description="Address line 1",
        json_schema_extra=translation_meta(
            may_have_translation=True, 
            to_be_translated_in_front=True, 
            data_type={f"{EGLOBAL_DATA_TYPE.IS_LONG_STRING.value}": True,f"{EGLOBAL_DATA_TYPE_CONSTRAINTS.IS_OPTIONAL.value}":True},
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.DISPLAY_ON_OVERVIEW.value}":True
            }, 
        )
    )

    address_line2: Optional[str] = Field(
        default=None,
        description="Address line 2",
        json_schema_extra=translation_meta(
            may_have_translation=True, 
            to_be_translated_in_front=True, 
            data_type={f"{EGLOBAL_DATA_TYPE.IS_LONG_STRING.value}": True,f"{EGLOBAL_DATA_TYPE_CONSTRAINTS.IS_OPTIONAL.value}":True},
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.DISPLAY_ON_OVERVIEW.value}":True
            }, 
        )
    ) 
    
    sys_organization_id: Optional[PydanticObjectId] = Field(
        default=None,
        description="System organization ID",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING}": True, f"{EGLOBAL_DATA_TYPE_CONSTRAINTS.IS_NULLABLE}": True},
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.SKIP_ON_VIEW}":True
            }
        )
    )

    postal_code: Optional[str] = Field(
        default=None,
        description="Postal code",
        json_schema_extra=translation_meta(
            may_have_translation=False, 
            exclude_from_head=True,
            to_be_translated_in_front=False, 
            data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING}": True, f"{EGLOBAL_DATA_TYPE_CONSTRAINTS.IS_NULLABLE}": True}
        )
    )

    home_town: str = Field(
        default=None,
        description="City of residence",
        json_schema_extra=translation_meta(
            may_have_translation=True, 
            to_be_translated_in_front=True, 
            data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING}": True}
        )
    )

    ref_home_country_id: Optional[PydanticObjectId] = Field(
        default=None,
        description="Country of residence",
        json_schema_extra=translation_meta(
            may_have_translation=True, 
            to_be_translated_in_front=True, 
            data_type={f"{EGLOBAL_DATA_TYPE.IS_SELECT}": True},
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.MODEL_REFERENCE.value}":f"{CollectionKey.REF_COUNTRY.value}",
                # f"{EGLOBAL_EXTRA_METAS.JOIN_ORGANIZATION_QUERY.value}":True
            }
        )
    )

    # Contact Information
    phone_number: Optional[str] = Field(
        default=None,
        description="Phone number in international format",
        json_schema_extra=translation_meta(
            may_have_translation=False, 
            to_be_translated_in_front=False, 
            data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING.value}": True,f"{EGLOBAL_DATA_TYPE_CONSTRAINTS.IS_OPTIONAL.value}":True}
        )
    )

    # email: Optional[EmailStr] = Field(
    email: Optional[str] = Field(
        default=None,
        description="Email address",
        json_schema_extra=translation_meta(
            may_have_translation=False, 
            to_be_translated_in_front=False, 
            data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING.value}": True,f"{EGLOBAL_DATA_TYPE_CONSTRAINTS.IS_OPTIONAL.value}":True}
        )
    )

    # Identification
    national_id_number: Optional[str] = Field(
        default=None,
        description="National ID number",
        json_schema_extra=translation_meta(
            may_have_translation=False, 
            to_be_translated_in_front=False, 
            data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING.value}": True,f"{EGLOBAL_DATA_TYPE_CONSTRAINTS.IS_OPTIONAL.value}":True}
        )
    )

    passport_number: Optional[str] = Field(
        default=None,
        description="Passport number",
        json_schema_extra=translation_meta(
            may_have_translation=False, 
            to_be_translated_in_front=False, 
            data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING.value}": True,f"{EGLOBAL_DATA_TYPE_CONSTRAINTS.IS_OPTIONAL.value}":True}
        )
    )

    driving_license_number: Optional[str] = Field(
        default=None,
        description="Driving license number",
        json_schema_extra=translation_meta(
            may_have_translation=False, 
            to_be_translated_in_front=False, 
            data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING.value}": True,f"{EGLOBAL_DATA_TYPE_CONSTRAINTS.IS_OPTIONAL.value}":True}
        )
    )

    # Employment Information
    # occupation: Optional[str] = Field(
    #     default=None,
    #     description="Occupation or job title",
    #     json_schema_extra=translation_meta(may_have_translation=True, to_be_translated_in_front=True, data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING.value}": True})
    # )

    # employer_name: Optional[str] = Field(
    #     default=None,
    #     description="Employer name",
    #     json_schema_extra=translation_meta(may_have_translation=True, to_be_translated_in_front=True, data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING.value}": True})
    # )

    # employment_status: Optional[str] = Field(
    #     default=None,
    #     description="Employment status (e.g., employed, self-employed, unemployed)",
    #     json_schema_extra=translation_meta(may_have_translation=True, to_be_translated_in_front=True, data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING.value}": True})
    # )

    # Biometric Information
    ref_eye_color_id: Optional[PydanticObjectId] = Field(
        default=None,
        description="Reference ID for eye color",
        json_schema_extra=translation_meta(
            may_have_translation=False, 
            to_be_translated_in_front=False, 
            data_type={f"{EGLOBAL_DATA_TYPE.IS_SELECT.value}": True,f"{EGLOBAL_DATA_TYPE_CONSTRAINTS.IS_OPTIONAL.value}":True},
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.MODEL_REFERENCE.value}":"eyeColors",
            }
        )
    )

    ref_blood_type_id: Optional[PydanticObjectId] = Field(
        default=None,
        description="Blood type of the person",
        json_schema_extra=translation_meta(
            may_have_translation=False, 
            to_be_translated_in_front=False, 
            data_type={f"{EGLOBAL_DATA_TYPE.IS_SELECT.value}": True,f"{EGLOBAL_DATA_TYPE_CONSTRAINTS.IS_OPTIONAL.value}":True},
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.MODEL_REFERENCE.value}":"bloodTypes",
            }
        )
    )

    height_in_cm: Optional[float] = Field(
        default=None,
        description="Height in centimeters",
        json_schema_extra=translation_meta(
            may_have_translation=False, 
            to_be_translated_in_front=False, 
            data_type={"is_float": True}
        )
    )

    weight_in_kg: Optional[float] = Field(
        default=None,
        description="Weight in kilograms",
        json_schema_extra=translation_meta(
            may_have_translation=False, 
            to_be_translated_in_front=False, 
            data_type={"is_float": True}
        )
    )

    # Digital Identity
    # ip_address: Optional[IPvAnyAddress] = Field(
    #     default=None,
    #     description="IP address of the person for registration purposes",
    #     json_schema_extra=translation_meta(may_have_translation=False, to_be_translated_in_front=False, data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING.value}": True})
    # )

    

    # Relationships
    # spouse_id: Optional[PydanticObjectId] = Field(
    #     default=None,
    #     description="Reference ID of the spouse",
    #     json_schema_extra=translation_meta(
    #         may_have_translation=False, 
    #         to_be_translated_in_front=False, 
    #         data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING.value}": True}
    #     )
    # )

    # dependents_ids: Optional[List[PydanticObjectId]] = Field(
    #     default_factory=list,
    #     description="List of reference IDs for dependents",
    #     json_schema_extra=translation_meta(may_have_translation=False, to_be_translated_in_front=False, data_type={"is_array": True})
    # ) 
    # Field Validators
    @field_validator("first_name")
    def validate_and_lowercase_first_name(cls, value: str) -> str:
        return value.lower()

    @field_validator("last_name")
    def validate_and_lowercase_last_name(cls, value: str) -> str:
        return value.lower()
    
    @field_validator('birth_date', mode='before')
    def validate_birth_date(cls, v):
        """
        If a datetime string is provided for birth_date,
        convert it to a date (with zero time).
        """
        if v is None:
            return v
        # if isinstance(v, str):
        try:
            v =  format_date_of_birth_datetime(str(v))
            print(f'\n\n\n date : {v}\n\n\n')
        except Exception as e:
            raise ValueError(f"Invalid date format: {v} error : {e}") from e
        return v
     

    class Settings:
        name = f"{CollectionKey.SYS_PERSON.model_name}"
        validate_on_save = True
 
