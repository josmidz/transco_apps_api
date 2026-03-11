from datetime import datetime, timezone
import uuid
from app.modules.core.enums.type_enum import EGLOBAL_DATA_TYPE, EGLOBAL_DATA_TYPE_CONSTRAINTS, EGLOBAL_EXTRA_METAS
from pydantic import Field
from app.modules.core.utils.model.field_decorator import translation_meta
from beanie import PydanticObjectId
from app.modules.core.enums.type_enum import  EExpenseClacificationStatusFlag, EExpenseOpsBeneficiaryType, EExpenseOpsPaymentActorType, EExpensePaymentType, EOperationStatusFlag, ESubmissionOperationStatusFlag
from app.modules.core.utils.model.base_document import BaseDocument
from app.modules.core.models.mapping_keys import CollectionKey
from typing import  List, Optional

from app.modules.expensechain.modules.basic.enums.basic_enum import EExpenseOperationStatusFlag

class OpsExpenseOperationModel(BaseDocument):
    """
    This collection defines expense operation.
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
                f"{EGLOBAL_EXTRA_METAS.FIELD_ORDERING.value}":"case_number,classification_status,opening_date,total_amount,status",
                f"{EGLOBAL_EXTRA_METAS.EXCLUDED_FIELDS.value}":"operation_motif,remains_amount,identifier,attachments,comments,ops_expense_account,sys_organization_agent_id,cfg_physical_beneficiary_id,cfg_legal_beneficiary_id,cfg_beneficiary,sys_organization_agent_id,sys_organization_agent,submission_status,expense_beneficiary_type,is_activated,created_by_id,id,sys_organization_id,ops_expense_account_id,ref_basic_expense_step_id",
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
    
    case_number: Optional[str] = Field(
        default=None,
        description="case_number",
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
    opening_date: Optional[datetime] = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        description="entry_date",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_DATE.value}": True},
            overview_data_type={f"{EGLOBAL_DATA_TYPE.IS_DATE.value}": True},
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.DISPLAY_ON_OVERVIEW.value}":True,
            }
        )
    )


    cfg_legal_beneficiary_id: Optional[PydanticObjectId] = Field(
        default=None,
        description="ID of the associated cfg_legal_beneficiary id",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            exclude_from_data_table=True,
            to_be_translated_in_front=False,
            exclude_from_overview=True,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING.value}": True}
        )
    ) 

    ref_basic_expense_step_id: Optional[PydanticObjectId] = Field(
        default=None,
        description="ID of the associated ref_basic_expense_step_id id",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            exclude_from_data_table=True,
            to_be_translated_in_front=False,
            exclude_from_overview=True,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_SELECT.value}": True},
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.MODEL_REFERENCE.value}":"refBasicExpenseChainSteps",
            }
        )
    ) 
    
    cfg_physical_beneficiary_id: Optional[PydanticObjectId] = Field(
        default=None,
        description="ID of the associated cfg_physical_beneficiary id",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            exclude_from_data_table=True,
            to_be_translated_in_front=False,
            exclude_from_overview=True,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING.value}": True}
        )
    )

    sys_organization_agent_id: Optional[PydanticObjectId] = Field(
        default=None,
        description="ID of the associated sys_organization_agent id",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            exclude_from_data_table=True,
            to_be_translated_in_front=False,
            exclude_from_overview=True,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_STRING.value}": True}
        )
    )

    expense_beneficiary_type:  Optional[EExpenseOpsBeneficiaryType] = Field(
        default=EExpenseOpsBeneficiaryType.NONE,
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            exclude_from_data_table=True,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_ENUM.value}": True},
            exclude_from_overview=True,
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.ENUM_DATA_SOURCE.value}":"EExpenseOpsBeneficiaryType",
                f"{EGLOBAL_EXTRA_METAS.STATUS_COLORS.value}":"<agent_beneficiary,256029,e8f5e9>,<physical_beneficiary,c63737,ffebee>,<legal_beneficiary,c63737,ffebee>,<none,1565c0,e3f2fd>"
            }
        )
    )

    # payment type : installment_payment | one_time_payment | none
    payment_type:  Optional[EExpensePaymentType] = Field(
        default=EExpensePaymentType.NONE,
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            exclude_from_data_table=True,
            exclude_from_head=True,
            exclude_from_update_head=True,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_ENUM.value}": True},
            exclude_from_overview=True,
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.ENUM_DATA_SOURCE.value}":"EExpensePaymentType",
                f"{EGLOBAL_EXTRA_METAS.STATUS_COLORS.value}":"<installment_payment,256029,e8f5e9>,<one_time_payment,c63737,ffebee>,<none,1565c0,e3f2fd>"
            }
        )
    )

    payment_actor_type:  Optional[EExpenseOpsPaymentActorType] = Field(
        default=EExpenseOpsPaymentActorType.NONE,
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            exclude_from_data_table=True,
            exclude_from_head=True,
            exclude_from_update_head=True,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_ENUM.value}": True},
            exclude_from_overview=True,
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.ENUM_DATA_SOURCE.value}":"EExpenseOpsPaymentActorType",
                f"{EGLOBAL_EXTRA_METAS.STATUS_COLORS.value}":"<financer,256029,e8f5e9>,<accountant,c63737,ffebee>,<none,1565c0,e3f2fd>"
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

    submission_status:  ESubmissionOperationStatusFlag = Field(
        default=ESubmissionOperationStatusFlag.DRAFT,
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            exclude_from_head=True,  # Exclude in the head
            data_type={f"{EGLOBAL_DATA_TYPE.IS_ENUM.value}": True},
            exclude_from_overview=True,
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.ENUM_DATA_SOURCE.value}":"ESubmissionOperationStatusFlag",
                f"{EGLOBAL_EXTRA_METAS.STATUS_COLORS.value}":"<draft,1565c0,e3f2fd>,<submited,256029,e8f5e9>"
            }
        )
    )

    verified_at: Optional[datetime] = Field(
        default=None,
        description="Verification timestamp.",
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_DATE.value}": True},
            exclude_from_head=True,  # Exclude in the head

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
    rejected_at: Optional[datetime] = Field(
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


    status:  Optional[EExpenseOperationStatusFlag] = Field(
        default=EExpenseOperationStatusFlag.PENDING_SCHEDULING,
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_ENUM.value}": True},
            overview_data_type={f"{EGLOBAL_DATA_TYPE.IS_ENUM.value}": True},
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.DISPLAY_ON_OVERVIEW.value}":True,
                f"{EGLOBAL_EXTRA_METAS.ENUM_DATA_SOURCE.value}":"EExpenseOperationStatusFlag",
                f"{EGLOBAL_EXTRA_METAS.STATUS_COLORS.value}":"<basic_expense_none,9E9E9E,F5F5F5>,<basic_expense_entry,1565c0,e3f2fd>,<basic_expense_scheduling,c63737,ffebee>,<basic_expense_financer_payment,FF9800,FFF3E0>,<basic_expense_accountant_payment,FF9800,FFF3E0>,<basic_expense_bank_payment,2196F3,E3F2FD>,<basic_expense_paid,4CAF50,E8F5E9>,<basic_expense_completed,1565c0,e3f2fd>,<basic_expense_rejected,F44336,FFEBEE>"
            }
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

    classification_status:  Optional[EExpenseClacificationStatusFlag] = Field(
        default=EExpenseClacificationStatusFlag.NORMAL,
        json_schema_extra=translation_meta(
            may_have_translation=False,
            to_be_translated_in_front=False,
            data_type={f"{EGLOBAL_DATA_TYPE.IS_ENUM.value}": True},
            overview_data_type={f"{EGLOBAL_DATA_TYPE.IS_ENUM.value}": True},
            extra_metas={
                f"{EGLOBAL_EXTRA_METAS.DISPLAY_ON_OVERVIEW.value}":True,
                f"{EGLOBAL_EXTRA_METAS.ENUM_DATA_SOURCE.value}":"EExpenseClacificationStatusFlag",
                f"{EGLOBAL_EXTRA_METAS.STATUS_COLORS.value}":"<normal,1565c0,e3f2fd>,<urgent,c63737,ffebee>,<more_urgent,c63737,ffebee>,<less_urgent,256029,e8f5e9>"
            }
        )
    )

    # expense_beneficiary_type:  Optional[EExpenseOpsBeneficiaryType] = Field(
    #     default=EExpenseOpsBeneficiaryType.NONE,
    #     json_schema_extra=translation_meta(
    #         may_have_translation=False,
    #         to_be_translated_in_front=False,
    #         data_type={f"{EGLOBAL_DATA_TYPE.IS_ENUM.value}": True},
    #         exclude_from_overview=True,
    #         extra_metas={
    #             f"{EGLOBAL_EXTRA_METAS.ENUM_DATA_SOURCE.value}":"EExpenseOpsBeneficiaryType",
    #             f"{EGLOBAL_EXTRA_METAS.STATUS_COLORS.value}":"<inner_beneficiary,256029,e8f5e9>,<outer_beneficiary,c63737,ffebee>,<none,1565c0,e3f2fd>"
    #         }
    #     )
    # )

    # expense_payment_progress: List["ExpensePaymentProgressModel"] = Field(
    #     ...,
    #     description=" ",
    #     json_schema_extra=translation_meta(
    #         may_have_translation=False,
    #         to_be_translated_in_front=False,
    #         data_type={f"{EGLOBAL_DATA_TYPE.IS_ARRAY_OF_OBJECT.value}": True},
    #         overview_data_type={f"{EGLOBAL_DATA_TYPE.IS_ARRAY_OF_OBJECT.value}": True},
    #         extra_metas={
    #             f"{EGLOBAL_EXTRA_METAS.DISPLAY_ON_OVERVIEW.value}":True,
    #         }
    #     )
    # )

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

    # expense_payment_accounts: Optional[List["ExpensePaymentAccount"]] = Field(
    #     default=[],
    #     description=" ",
    #     json_schema_extra=translation_meta(
    #         may_have_translation=False,
    #         to_be_translated_in_front=False,
    #         data_type={f"{EGLOBAL_DATA_TYPE.IS_ARRAY_OF_OBJECT.value}": True},
    #         overview_data_type={f"{EGLOBAL_DATA_TYPE.IS_ARRAY_OF_OBJECT.value}": True},
    #         extra_metas={
    #             f"{EGLOBAL_EXTRA_METAS.DISPLAY_ON_OVERVIEW.value}":True,
    #         }
    #     )
    # )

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
    remains_amount: float = Field(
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

    class Settings:
        name = f"{CollectionKey.OPS_EXPENSE_OPERATION.model_name}"
        validate_on_save = True
