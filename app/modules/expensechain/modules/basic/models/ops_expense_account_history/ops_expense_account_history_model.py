
from datetime import datetime, timezone
from typing import Optional
import uuid
from app.modules.core.enums.type_enum import EGLOBAL_DATA_TYPE, EGLOBAL_DATA_TYPE_CONSTRAINTS, EGLOBAL_EXTRA_METAS
from pydantic import Field
from app.modules.core.utils.model.field_decorator import translation_meta
from beanie import PydanticObjectId
from app.modules.core.enums.type_enum import EAccountMovementFlag, EAccountMovementType
from app.modules.core.utils.model.base_document import BaseDocument
from app.modules.core.models.mapping_keys import CollectionKey
 
class OpsExpenseAccountHistoryModel(BaseDocument):
    """
    This collection defines the expense account history.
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
                f"{EGLOBAL_EXTRA_METAS.FIELD_ORDERING.value}":"ops_expense_account_id,account_movement_type,account_movement_flag,amount,motif,description_str,created_at",
                "upsert_if_exist_with_props":"sys_organization_id,account_number",
                f"{EGLOBAL_EXTRA_METAS.EXCLUDED_FIELDS.value}":"updated_at,transfer_from_expense_account_id,linked_operation_id,linked_operation_model,ref_currency_id,is_activated,created_by_id,id,sys_organization_id,ops_expense_account_id",
            }
        )
    )


    identifier: str = Field(
        default_factory=lambda: f"{uuid.uuid4().hex[:8]}",
        description="Unique identifier for the expense account history",
        json_schema_extra=translation_meta(may_have_translation=False, to_be_translated_in_front=False, data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING.value}": True})
    )
 
    ops_expense_account_id: Optional[PydanticObjectId] = Field(
        default=None,
        description="Expense account",
        json_schema_extra=translation_meta(
            may_have_translation=False, 
            to_be_translated_in_front=False, 
            exclude_from_head=True,
            exclude_from_update_head=True,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_SELECT.value}": True,"is_optional":True},
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.MODEL_REFERENCE.value}":"expenseAccounts",
                f"{EGLOBAL_EXTRA_METAS.JOIN_ORGANIZATION_QUERY.value}":True
            }
        )
    )

    linked_operation_id: Optional[PydanticObjectId] = Field(
        default=None,
        description="Expense account",
        json_schema_extra=translation_meta(
            may_have_translation=False, 
            to_be_translated_in_front=False, 
            exclude_from_head=True,
            exclude_from_update_head=True,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_SELECT.value}": True,"is_optional":True},
            extra_metas={

            }
        )
    )

    linked_operation_model: Optional[str] = Field(
        default=None,
        description="Expense account",
        json_schema_extra=translation_meta(
            may_have_translation=False, 
            to_be_translated_in_front=False, 
            exclude_from_head=True,
            exclude_from_update_head=True,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_SELECT.value}": True,"is_optional":True},
            extra_metas={

            }
        )
    )
 

    transfer_from_expense_account_id: Optional[PydanticObjectId] = Field(
        default=None,
        description="Expense account",
        json_schema_extra=translation_meta(
            may_have_translation=False, 
            to_be_translated_in_front=False, 
            exclude_from_head=True,
            exclude_from_update_head=True,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_SELECT.value}": True,"is_optional":True},
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.MODEL_REFERENCE.value}":"expenseAccounts",
                f"{EGLOBAL_EXTRA_METAS.JOIN_ORGANIZATION_QUERY.value}":True
            }
        )
    )

    account_movement_type: EAccountMovementType = Field(
        default=EAccountMovementType.DEBIT,
        description="Expense account type",
        json_schema_extra=translation_meta(
            may_have_translation=False, 
            to_be_translated_in_front=False, 
            data_type={f"{EGLOBAL_DATA_TYPE.IS_ENUM.value}": True},
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.ENUM_DATA_SOURCE.value}":"EAccountMovementType", 
                f"{EGLOBAL_EXTRA_METAS.DISPLAY_ON_OVERVIEW.value}":True,
                f"{EGLOBAL_EXTRA_METAS.STATUS_COLORS.value}":"<credit,4CAF50,E8F5E9>,<debit,F44336,FFEBEE>,<transfer_in,2196F3,E3F2FD>,<transfer_out,FF9800,FFF3E0>"
            }
        )
    )
    account_movement_flag: EAccountMovementFlag = Field(
        default=EAccountMovementFlag.PENDING,
        description="Expense account type",
        json_schema_extra=translation_meta(
            may_have_translation=False, 
            to_be_translated_in_front=False, 
            exclude_from_head=True,
            exclude_from_update_head=True,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_ENUM.value}": True},
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.ENUM_DATA_SOURCE.value}":"EAccountMovementFlag", 
                f"{EGLOBAL_EXTRA_METAS.DISPLAY_ON_OVERVIEW.value}":True,
                f"{EGLOBAL_EXTRA_METAS.STATUS_COLORS.value}":"<pending,FF9800,FFF3E0>,<validated,4CAF50,E8F5E9>,<rejected,F44336,FFEBEE>"
                # f"{EGLOBAL_EXTRA_METAS.STATUS_COLORS.value}":"<pending,4CAF50,E8F5E9>,<validated,4CAF50,E8F5E9>,<rejected,F44336,FFEBEE>"
            }
        )
    )
    operation_date: Optional[datetime] = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        description="entry_date",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_DATE.value}": True},
            overview_data_type={f"{EGLOBAL_DATA_TYPE.IS_DATE.value}": True},
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.DISPLAY_ON_OVERVIEW.value}":True,
                "is_required":True,
                "only_future_date":False,
                "only_past_date":False,
                "only_future_date_and_today":False,
                "only_past_date_and_today":True,
                "only_today_date":False,
                "only_minor_age":False,
                "only_major_age":False,
            }
        )
    )

    amount: Optional[float] = Field(
        default=0,
        description="Amount",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            exclude_from_update_head=True,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_AMOUNT.value}": True},
            extra_metas={
                "is_required":True,
                f"{EGLOBAL_EXTRA_METAS.CURRENCY_PROPS.value}":"ref_currency_id",
                f"{EGLOBAL_EXTRA_METAS.CURRENCY_DATA_SOURCE.value}":"refCurrencies", 
                f"{EGLOBAL_EXTRA_METAS.DISPLAY_ON_OVERVIEW.value}":True,
                f"{EGLOBAL_EXTRA_METAS.LOCK_SINGLE_CURRENCY.value}":True,

               
            }
        )
    )

    operation_motif: Optional[str] = Field(
        default="Aucun motif",
        description="Plain-text description of the person type",
        json_schema_extra=translation_meta(
            may_have_translation=True, 
            to_be_translated_in_front=True, 
            data_type={f"{EGLOBAL_DATA_TYPE.IS_LONG_STRING.value}": True},
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.CURRENCY_PROPS.value}":"ref_currency_id",
                f"{EGLOBAL_EXTRA_METAS.CURRENCY_DATA_SOURCE.value}":f"{CollectionKey.REF_CURRENCY.value}", 
                f"{EGLOBAL_EXTRA_METAS.DISPLAY_ON_OVERVIEW.value}":True,
                f"{EGLOBAL_EXTRA_METAS.LOCK_SINGLE_CURRENCY.value}":True,

                "is_required":True,
                # "minLength":8,
                # "maxLength":255,
            }
        )
    )

    

    solde: Optional[float] = Field(
        default=0,
        description="Amount",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            exclude_from_update_head=True,
            exclude_from_head=True,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_AMOUNT.value}": True},
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.CURRENCY_PROPS.value}":"ref_currency_id",
                f"{EGLOBAL_EXTRA_METAS.CURRENCY_DATA_SOURCE.value}":"refCurrencies", 
                f"{EGLOBAL_EXTRA_METAS.DISPLAY_ON_OVERVIEW.value}":True,
                f"{EGLOBAL_EXTRA_METAS.LOCK_SINGLE_CURRENCY.value}":True,
            }
        )
    )
    
    initial_solde: Optional[float] = Field(
        default=0,
        description="Amount",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            exclude_from_update_head=True,
            exclude_from_head=True,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_AMOUNT.value}": True},
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.CURRENCY_PROPS.value}":"ref_currency_id",
                f"{EGLOBAL_EXTRA_METAS.CURRENCY_DATA_SOURCE.value}":"refCurrencies", 
                f"{EGLOBAL_EXTRA_METAS.DISPLAY_ON_OVERVIEW.value}":True,
                f"{EGLOBAL_EXTRA_METAS.LOCK_SINGLE_CURRENCY.value}":True,
            }
        )
    )

    # description_str: Optional[str] = Field(
    #     default="aucune description fournie",
    #     description="Plain-text description of the endpoint",
    #     json_schema_extra=translation_meta(
    #         may_have_translation=True, 
    #         to_be_translated_in_front=True, 
    #         exclude_from_head=True,
    #         exclude_from_update_head=True,
    #         data_type={f"{EGLOBAL_DATA_TYPE.IS_LONG_STRING.value}": True},
    #         overview_data_type={f"{EGLOBAL_DATA_TYPE.IS_LONG_STRING.value}": True}, 
    #         extra_metas={
    #             f"{EGLOBAL_EXTRA_METAS.DISPLAY_ON_OVERVIEW.value}":True
    #         }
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
            data_type={f"{EGLOBAL_DATA_TYPE.IS_SELECT.value}": True},
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.MODEL_REFERENCE.value}":"refCurrencies",
            }
        )
    )
      
    class Settings:
        name = f"{CollectionKey.OPS_EXPENSE_ACCOUNT_HISTORY.model_name}"
        validate_on_save = True
 
