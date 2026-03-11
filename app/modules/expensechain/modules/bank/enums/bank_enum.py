from enum import Enum
class EBankAndOrgContractValidationStatus(str,Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    REJECTED = "rejected"
    SIGNED = "signed"
    REVOQUED = "revoqued"
    NONE = "none"
