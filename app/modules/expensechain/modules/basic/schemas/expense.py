

from datetime import datetime, timezone
from typing import List, Optional
from app.modules.core.enums.type_enum import EExpenseClacificationStatusFlag, EExpenseOpsBeneficiaryType, EExpensePaymentBeneficiaryReceiverType, EExpensePaymentType, EExpenseVerificatorType, ESubmissionOperationStatusFlag
from pydantic import BaseModel, Field

from app.modules.expensechain.modules.basic.enums.basic_enum import EExpenseOperationStatusFlag

class OrgPeriodTypeSharedDateCreate(BaseModel):
    start_date: str
    end_date:str

class BudgetYearCreate(BaseModel):
    ref_budget_year_id: str = Field(min_length=12, max_length=32)
    last_budget_year_id: str = Field(min_length=12, max_length=32)

class OrgPeriodTypeCreate(BaseModel):
    ref_period_type_id: str = Field(min_length=12, max_length=32)
    shared_period:list[OrgPeriodTypeSharedDateCreate]

class OrgSectorCreate(BaseModel):
    name: str = Field(min_length=2, max_length=255)
    ref_sector_id:Optional[str] = None
    order_by:Optional[int] = 0



class OrgExpChainEngCommentCreate(BaseModel):
    id:Optional[str] = None
    comment: str
    ops_expense_chain_operation_id: Optional[str] = None
    sys_user_id: Optional[str] = None
    sys_organization_id: Optional[str] = None
    cfg_organization_expense_chain_step_id: Optional[str] = None

class ExpenseAmountsCreate(BaseModel):
    id: Optional[str] = None
    amount: Optional[float] = None
    expense_nature: Optional[str] = None
    ref_currency_id: Optional[str] = None
    temp_id: Optional[str] = None



class ExpChainAttachsCreate(BaseModel):
    cfg_expense_chain_attachment_nature_id:str
    ops_expense_amount_id: Optional[str] = None
    description: str
    reference: str
    file_name: str


class ExpenseEngagementCreate(BaseModel):
    id:Optional[str] = None
    cfg_legal_beneficiary_id:Optional[str] = None
    cfg_physical_beneficiary_id:Optional[str] = None
    expense_beneficiary_type: Optional[EExpenseOpsBeneficiaryType] = EExpenseOpsBeneficiaryType.NONE
    opening_date: Optional[str] = None
    sys_organization_agent_id: Optional[str] = None
    # cfg_organization_public_accountant_id: str = Field(min_length=12, max_length=32)
    attachments: Optional[List[ExpChainAttachsCreate]] = None
    # voucher_number:Optional[str] = None
    case_number:Optional[str] = None
    operation_motif:str
    comments: Optional[List[OrgExpChainEngCommentCreate]] = None
    submission_status: ESubmissionOperationStatusFlag
    status: EExpenseOperationStatusFlag
    expense_amounts: Optional[List[ExpenseAmountsCreate]] = None
    total_amount:float
    ref_currency_id: Optional[str] = None
    priority:  Optional[EExpenseClacificationStatusFlag] = EExpenseClacificationStatusFlag.NORMAL
    
class ExpenseAccountantCreate(BaseModel):
    id:Optional[str] = None
    sys_user_id:str
    expense_account_id:Optional[str] = None 
    
class ExpenseSentToAccountCreate(BaseModel):
    ops_expense_operation_id:str
    
class ExpenseTransactionCreate(BaseModel):
    ops_expense_operation_id:str
    payment_amount:float
    ops_expense_account_id:Optional[str] = None
    ref_currency_id: Optional[str] = None

    payment_type:EExpensePaymentType
    beneficiary_receiver_type:EExpensePaymentBeneficiaryReceiverType

    process_payment_by_bank:bool
    bank_entity_id:Optional[str] = None

    operation_motif:str

    delegate_firs_name:Optional[str] = None
    delegate_last_name:Optional[str] = None
    delegate_gender:Optional[str] = None
    delegate_phone_number:Optional[str] = None
    delegate_email_address:Optional[str] = None
    delegate_address:Optional[str] = None

class ExpenseVerificatorCreate(BaseModel):
    id:Optional[str] = None
    sys_user_id:str
    expense_account_id:Optional[str] = None 
    verificator_type:EExpenseVerificatorType


class ExpChainAttachmentCreate(BaseModel):
    ops_expense_chain_operation_id:str
    cfg_expense_chain_attachment_nature_id: str
    description: str
    reference: str


