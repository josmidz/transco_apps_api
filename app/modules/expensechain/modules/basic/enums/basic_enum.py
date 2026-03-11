from enum import Enum

class EExpenseOperationStatusFlag(str,Enum):
    NONE = "basic_expense_none"
    DRAFT = "basic_expense_entry"
    PENDING_SCHEDULING = "basic_expense_scheduling"
    PENDING_PAYMENT = "basic_expense_financer_payment"
    PENDING_ACCOUNTANT_PAYMENT = "basic_expense_accountant_payment"
    PENDING_BANK_PAYMENT = "basic_expense_bank_payment"
    
    PAID = "basic_expense_paid"
    COMPLETED="basic_expense_completed"
    REJECTED = "basic_expense_rejected"
    