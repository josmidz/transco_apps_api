from enum import Enum

# PROFIL FLAG


class ESysProfileFlag(str, Enum):
    SYSTEM_PROFIL = "system_profil"
    SYSTEM_BRANCH_PROFIL = "system_branch_profil"

    TRANSCO_PROFIL = "transco_profil"

    BANK_PROFIL = "bank_profil"
    BASIC_EXP_PROFIL = "basic_profil"
    OHADA_EXP_PROFIL = "ohada_exp_profil"
    COMMON_PROFIL = "common_profil"

    

    TEST_SYS_PROFIL = "test_profil"

# PROFIL SUPER ROLE FLAG


class ESysProfilSuperUserRoleFlag(str, Enum):
    TEST_PROFIL_SUPER_ADMIN = "test_profil_super_admin"

    # SYSTEM ROLES
    SYSTEM_PROFIL_SUPER_ADMIN = "system_profil_super_admin"
    SYSTEM_BRANCH_PROFIL_SUPER_ADMIN = "system_branch_profil_super_admin"

    # TRANSCO ROLES
    TRANSCO_PROFIL_SUPER_ADMIN = "transco_profil_super_admin"
    DISTRIBUTOR_TRANSCO_ROLE = "distributor_transco_role"
    CONTROLLER_TRANSCO_ROLE = "controller_transco_role"
    REGULATOR_TRANSCO_ROLE = "regulator_transco_role"
    SUPERVISOR_TRANSCO_ROLE = "supervisor_transco_role"
    DRIVER_TRANSCO_ROLE = "driver_transco_role"
    RECEIVER_TRANSCO_ROLE = "receiver_transco_role"
    PLANNER_TRANSCO_ROLE = "planner_transco_role"


    TRANSCO_FINANCER_ROLE = "transco_financer_role"
    TRANSCO_EXPENSE_TYPE_PERSON_ROLE = "transco_expense_type_person_role"
    TRANSCO_ACCOUTANT_ROLE = "transco_accoutant_role"

    OPERATION_STAFF_TRANSCO_ROLE = "operation_staff_transco_role"

 
    BANK_PROFIL_SUPER_ADMIN = "bank_profil_super_admin"
    BANK_PROFIL_EXPENSE_VALIDATOR_ROLE = "bank_profil_expense_validator_role"
 
    BASIC_EXP_PROFIL_SUPER_ADMIN = "basic_exp_profil_super_admin"
    BASIC_EXP_PROFIL_FINANCER_ROLE = "basic_exp_profil_financer_role"
    BASIC_EXP_PROFIL_EXPENSE_TYPE_PERSON_ROLE = "basic_exp_profil_expense_type_person_role"
    BASIC_EXP_PROFIL_ACCOUTANT_ROLE = "basic_exp_profil_accoutant_role"

    OHADA_EXP_PROFIL_SUPER_ADMIN = "ohada_exp_profil_super_admin"

    COMMON_PROFIL_SUPER_ADMIN = "common_profil_super_admin"


