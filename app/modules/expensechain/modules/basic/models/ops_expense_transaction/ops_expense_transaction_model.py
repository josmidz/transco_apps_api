from datetime import datetime, timezone
import uuid
from app.modules.core.enums.type_enum import EGLOBAL_DATA_TYPE, EGLOBAL_DATA_TYPE_CONSTRAINTS, EGLOBAL_EXTRA_METAS
from pydantic import Field
from app.modules.core.utils.model.field_decorator import translation_meta
from beanie import PydanticObjectId

from app.modules.core.enums.type_enum import  EExpensePaymentBeneficiaryReceiverType, ExpenseTransactionStatusFlag
from app.modules.core.utils.model.base_document import BaseDocument
from app.modules.core.models.mapping_keys import CollectionKey
from typing import  List, Optional

class OpsExpenseTransactionModel(BaseDocument):
    """
    This collection defines expense transaction.
    """
    id: Optional[PydanticObjectId] = Field(
        default_factory=PydanticObjectId,
        alias="_id",
        description="MongoDB ObjectId",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING.value}": True},
            exclude_from_overview=True,
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.FIELD_ORDERING.value}":"classification_status,opening_date,total_amount,status",
                f"{EGLOBAL_EXTRA_METAS.EXCLUDED_FIELDS.value}":"ref_bank_id,bank_entity_id,identifier,attachments,comments,ops_expense_account,sys_organization_agent_id,cfg_physical_beneficiary_id,cfg_legal_beneficiary_id,cfg_beneficiary,sys_organization_agent_id,sys_organization_agent,submission_status,expense_beneficiary_type,is_activated,created_by_id,id,sys_organization_id,ops_expense_account_id,payment_actor_type",
            }
        )
    )

    identifier: str = Field(
        default_factory=lambda: f"{uuid.uuid4().hex[:8]}",
        description="Unique identifier for the page configuration",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING.value}": True},
            overview_data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING.value}": True},
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.DISPLAY_ON_OVERVIEW.value}":True,
            }
        )
    )  
    
 

    sys_organization_id: PydanticObjectId = Field(
        ...,
        description="System organization ID",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            exclude_from_head=True,
            exclude_from_update_head=True,
            exclude_from_overview=True,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING.value}": True, f"{EGLOBAL_DATA_TYPE_CONSTRAINTS.IS_NULLABLE.value}": True},
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.SKIP_ON_VIEW.value}":True
            }
        )
    )

    user_paid_from_id: Optional[PydanticObjectId] = Field(
        default=None,
        description="Paid user ID",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            exclude_from_head=True,
            exclude_from_update_head=True,
            exclude_from_overview=True,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING.value}": True, f"{EGLOBAL_DATA_TYPE_CONSTRAINTS.IS_NULLABLE.value}": True},
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.SKIP_ON_VIEW.value}":True
            }
        )
    )

    have_to_be_paid_at: Optional[datetime] = Field(
        default_factory=lambda: datetime.now(timezone.utc),
       description="Have to be paid at timestamp.",
        json_schema_extra=translation_meta(
            may_have_translation=False, 
            to_be_translated_in_front=False, 
            exclude_from_data_table=True,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_DATE.value}": True},
            exclude_from_head=True, 
            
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

    bank_user_paid_from_id: Optional[PydanticObjectId] = Field(
        default=None,
        description="ID of the associated bank user",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING.value}": True}
        )
    )

    paid_at: Optional[datetime] = Field(
       default=None,
       description="payment timestamp.",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            exclude_from_head=True,
            exclude_from_update_head=True,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_DATE.value}": True},

        )
    )
     
    status:  Optional[ExpenseTransactionStatusFlag] = Field(
        default=ExpenseTransactionStatusFlag.NONE,
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_ENUM.value}": True},
            overview_data_type={f"{EGLOBAL_DATA_TYPE.IS_ENUM.value}": True},
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.DISPLAY_ON_OVERVIEW.value}":True,
                f"{EGLOBAL_EXTRA_METAS.ENUM_DATA_SOURCE.value}":"ExpenseTransactionStatusFlag",
                f"{EGLOBAL_EXTRA_METAS.STATUS_COLORS.value}":"<none,1565c0,e3f2fd>,<pending_validation,c63737,ffebee>,<pending_bank_validation,FF9800,FFF3E0>,<validated,4CAF50,E8F5E9>,<rejected,F44336,FFEBEE>,<pending_payment,FF9800,FFF3E0>"
            }
        )
    ) 
    beneficiary_receiver_type:  Optional[EExpensePaymentBeneficiaryReceiverType] = Field(
        default=EExpensePaymentBeneficiaryReceiverType.NONE,
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_ENUM.value}": True},
            overview_data_type={f"{EGLOBAL_DATA_TYPE.IS_ENUM.value}": True},
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.DISPLAY_ON_OVERVIEW.value}":True,
                f"{EGLOBAL_EXTRA_METAS.ENUM_DATA_SOURCE.value}":"EExpensePaymentBeneficiaryReceiverType",
                f"{EGLOBAL_EXTRA_METAS.STATUS_COLORS.value}":"<none,1565c0,e3f2fd>,<same_beneficiary,c63737,ffebee>,<delegated_person,FF9800,FFF3E0>"
            }
        )
    ) 

    process_payment_by_bank: bool = Field(
        default=False,
        description="Process payment by bank",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            exclude_from_head=True,
            exclude_from_update_head=True,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_BOOLEAN.value}": True},
        )
    )

    operation_motif: Optional[str] = Field(
        default="Aucun motif",
        description="Plain-text description of expense",
        json_schema_extra=translation_meta(
            may_have_translation=True, 
            to_be_translated_in_front=True, 
            data_type={f"{EGLOBAL_DATA_TYPE.IS_LONG_STRING.value}": True},
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.CURRENCY_PROPS.value}":"ref_currency_id",
                f"{EGLOBAL_EXTRA_METAS.CURRENCY_DATA_SOURCE.value}":"refCurrencies", 
                f"{EGLOBAL_EXTRA_METAS.DISPLAY_ON_OVERVIEW.value}":True,
                f"{EGLOBAL_EXTRA_METAS.LOCK_SINGLE_CURRENCY.value}":True,

                "is_required":True,
                # "minLength":8,
                # "maxLength":255,
            }
        )
    )

    rejection_reason: Optional['str'] = Field(
        default=None,
        description="The rejection reason",
        json_schema_extra=translation_meta(
            may_have_translation=True,
            to_be_translated_in_front=False,
            exclude_from_head=True,
            exclude_from_update_head=True,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING.value}": True},
        )
    )

    # ref bank id
    ref_bank_id: Optional[PydanticObjectId] = Field(
        default=None,
        description="Bank",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            exclude_from_head=True,
            exclude_from_update_head=True,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_SELECT.value}": True,"is_optional":True},
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.MODEL_REFERENCE.value}":"refBanks",
            }
        )
    )

    bank_entity_id: Optional[PydanticObjectId] = Field(
        default=None,
        description="Bank entity",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            exclude_from_head=True,
            exclude_from_update_head=True,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_SELECT.value}": True,"is_optional":True},
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.MODEL_REFERENCE.value}":"bankEntities",
            }
        )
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
            overview_data_type={f"{EGLOBAL_DATA_TYPE.IS_SELECT.value}": True},
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.MODEL_REFERENCE.value}":"expenseAccounts",
                f"{EGLOBAL_EXTRA_METAS.JOIN_ORGANIZATION_QUERY.value}":True,
                f"{EGLOBAL_EXTRA_METAS.DISPLAY_ON_OVERVIEW.value}":True,
            }
        )
    )
 
    exchange_rate:  Optional[float] = Field(
        default=0,
        description="Amount",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            exclude_from_update_head=True,
            exclude_from_head=True,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_AMOUNT.value}": True},
            overview_data_type={f"{EGLOBAL_DATA_TYPE.IS_AMOUNT.value}": True},
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.CURRENCY_PROPS.value}":"dest_currency_id",
                f"{EGLOBAL_EXTRA_METAS.CURRENCY_DATA_SOURCE.value}":"refCurrencies",
                f"{EGLOBAL_EXTRA_METAS.DISPLAY_ON_OVERVIEW.value}":True,
                f"{EGLOBAL_EXTRA_METAS.LOCK_SINGLE_CURRENCY.value}":True,
            }
        )
    )
    converted_amount: Optional[float] = Field(
        default=0,
        description="Amount",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            exclude_from_update_head=True,
            exclude_from_head=True,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_AMOUNT.value}": True},
            overview_data_type={f"{EGLOBAL_DATA_TYPE.IS_AMOUNT.value}": True},
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.CURRENCY_PROPS.value}":"dest_currency_id",
                f"{EGLOBAL_EXTRA_METAS.CURRENCY_DATA_SOURCE.value}":"refCurrencies",
                f"{EGLOBAL_EXTRA_METAS.DISPLAY_ON_OVERVIEW.value}":True,
                f"{EGLOBAL_EXTRA_METAS.LOCK_SINGLE_CURRENCY.value}":True,
            }
        )
    )
    dest_currency_id:  Optional[PydanticObjectId] = Field(
        default=None,
        description="Currency ID",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            exclude_from_update_head=True,
            exclude_from_head=True,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_SELECT.value}": True},
            overview_data_type={f"{EGLOBAL_DATA_TYPE.IS_SELECT.value}": True},
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.MODEL_REFERENCE.value}":"refCurrencies",
                f"{EGLOBAL_EXTRA_METAS.DISPLAY_ON_OVERVIEW.value}":True,
            }
        )
    )

    total_amount: float = Field(
        default=0,
        description="Amount",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_AMOUNT.value}": True},
            overview_data_type={f"{EGLOBAL_DATA_TYPE.IS_AMOUNT.value}": True},
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.CURRENCY_PROPS.value}":"ref_currency_id",
                f"{EGLOBAL_EXTRA_METAS.CURRENCY_DATA_SOURCE.value}":"refCurrencies",
                f"{EGLOBAL_EXTRA_METAS.DISPLAY_ON_OVERVIEW.value}":True,
                f"{EGLOBAL_EXTRA_METAS.LOCK_SINGLE_CURRENCY.value}":True,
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
            overview_data_type={f"{EGLOBAL_DATA_TYPE.IS_SELECT.value}": True},
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.MODEL_REFERENCE.value}":"refCurrencies",
                f"{EGLOBAL_EXTRA_METAS.DISPLAY_ON_OVERVIEW.value}":True,
            }
        )
    )

    delegate_firs_name: Optional[str] = Field(
        default=None,
        description="Delegate first name",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            exclude_from_head=True,
            exclude_from_update_head=True,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING.value}": True},
        )
    )

    delegate_last_name: Optional[str] = Field(
        default=None,
        description="Delegate last name",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            exclude_from_head=True,
            exclude_from_update_head=True,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING.value}": True},
        )
    )

    delegate_gender: Optional[str] = Field(
        default=None,
        description="Delegate gender",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            exclude_from_head=True,
            exclude_from_update_head=True,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING.value}": True},
        )
    )

    delegate_phone_number: Optional[str] = Field(
        default=None,
        description="Delegate phone number",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            exclude_from_head=True,
            exclude_from_update_head=True,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING.value}": True},
        )
    )

    delegate_email_address: Optional[str] = Field(
        default=None,
        description="Delegate email address",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            exclude_from_head=True,
            exclude_from_update_head=True,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING.value}": True},
        )
    )

    delegate_address: Optional[str] = Field(
        default=None,
        description="Delegate address",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            exclude_from_head=True,
            exclude_from_update_head=True,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING.value}": True},
        )
    )

    class Settings:
        name = f"{CollectionKey.OPS_EXPENSE_TRANSACTION.model_name}"
        validate_on_save = True
