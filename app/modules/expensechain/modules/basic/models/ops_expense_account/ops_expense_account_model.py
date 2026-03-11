
from typing import Optional
import uuid
from app.modules.core.enums.type_enum import EGLOBAL_DATA_TYPE, EGLOBAL_DATA_TYPE_CONSTRAINTS, EGLOBAL_EXTRA_METAS
from pydantic import Field
from app.modules.core.utils.model.field_decorator import translation_meta
from beanie import PydanticObjectId

from app.modules.core.enums.type_enum import EExpenseAccountType
from app.modules.core.utils.model.base_document import BaseDocument
from app.modules.core.models.mapping_keys import CollectionKey

class OpsExpenseAccountModel(BaseDocument):
    """
    This collection defines the expense account.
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
                f"{EGLOBAL_EXTRA_METAS.FIELD_ORDERING.value}":"label,account_number,expense_account_type,balance",
                "upsert_if_exist_with_props":"sys_organization_id,account_number",
                f"{EGLOBAL_EXTRA_METAS.EXCLUDED_FIELDS.value}":"created_by_id,id,is_activated,created_at,updated_at,sys_organization_id",

            }
        )
    )

    identifier: str = Field(
        default_factory=lambda: f"{uuid.uuid4().hex[:8]}",
        description="Unique identifier for the expense account",
        json_schema_extra=translation_meta(may_have_translation=False, to_be_translated_in_front=False, data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING.value}": True})
    )

    ref_bank_id: Optional[PydanticObjectId] = Field(
        default=None,
        description="bank",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            exclude_from_update_head=True,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_SELECT.value}": True,"is_optional":True},
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.MODEL_REFERENCE.value}":"refBanks",
                # f"{EGLOBAL_EXTRA_METAS.JOIN_ORGANIZATION_QUERY.value}":True,
                "show_is_other_key_is_set_to":f"<expense_account_type,{EExpenseAccountType.EXTERNAL.value}>"
            }
        )
    )

    label: str = Field(
        ...,
        description="Label of the expense account",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING.value}": True},
            extra_metas={
                "is_required":True,
                "minLength":4,
                "maxLength":40,
                f"{EGLOBAL_EXTRA_METAS.DISPLAY_VALUE_ON_INPUT_SELECT.value}":True,
                f"{EGLOBAL_EXTRA_METAS.DISPLAY_VALUE_ON_TREE.value}":True,
                f"{EGLOBAL_EXTRA_METAS.DISPLAY_VALUE_ON_CASCADE.value}":True,
            }

        )
    )

    account_number: Optional[str] = Field(
        default=None,
        description="Name of the expense account",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING.value}": True},
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.DISPLAY_VALUE_ON_INPUT_SELECT.value}":True,
                f"{EGLOBAL_EXTRA_METAS.DISPLAY_VALUE_ON_TREE.value}":True,
                f"{EGLOBAL_EXTRA_METAS.DISPLAY_VALUE_ON_CASCADE.value}":True,
                "is_required":True,
                "minLength":8,
                "maxLength":30,
                # "has_internal_input_format":True,
                "internal_input_format":"0000-0000-0000-0000-00",
                "apply_internal_input_format_only_if__expense_account_type__is__":EExpenseAccountType.INTERNAL.value,
                "apply_external_input_format_only_if__expense_account_type__is__":EExpenseAccountType.EXTERNAL.value,

                "has_input_format":True,
                "external_input_format_from_selected__ref_bank_id__on_field__rib_account_number_format_str":True
            },
        )
    )

    

    expense_account_type: EExpenseAccountType = Field(
        default=EExpenseAccountType.INTERNAL,
        description="Gender of the person",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_ENUM.value}": True},
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.ENUM_DATA_SOURCE.value}":"EExpenseAccountType",
                f"{EGLOBAL_EXTRA_METAS.DISPLAY_ON_OVERVIEW.value}":True,
                f"{EGLOBAL_EXTRA_METAS.STATUS_COLORS.value}":"<internal,256029,e8f5e9>,<external,c63737,ffebee>,<transit,1565c0,e3f2fd>",
                "except_keys_on_head":f"{EExpenseAccountType.TRANSIT.value}"
            }
        )
    )

    balance: Optional[float] = Field(
        default=0,
        description="Balance",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            exclude_from_head=True,
            exclude_from_update_head=True,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_AMOUNT.value}": True},
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.CURRENCY_PROPS.value}":"ref_currency_id",
                f"{EGLOBAL_EXTRA_METAS.CURRENCY_DATA_SOURCE.value}":"refCurrencies",
            }
        )
    )



    # description_str: Optional[str] = Field(
    #     default="aucune description fournie",
    #     description="Plain-text description of the expense account",
    #     json_schema_extra=translation_meta(
    #         may_have_translation=True,
    #         to_be_translated_in_front=True,
    #         data_type={f"{EGLOBAL_DATA_TYPE.IS_LONG_STRING.value}": True}
    #     )
    # )

    sys_organization_id: Optional[PydanticObjectId] = Field(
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

    ref_currency_id: Optional[PydanticObjectId] = Field(
        default=None,
        description="Currency ID",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            exclude_from_update_head=True,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_SELECT.value}": True},
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.MODEL_REFERENCE.value}":"refCurrencies",
            }
        )
    )

    class Settings:
        name = f"{CollectionKey.OPS_EXPENSE_ACCOUNT.model_name}"
        validate_on_save = True

