

 
from app.modules.expensechain.modules.basic.seeds.rbac_title.basic_expchain_title_comptes import BASIC_EXPCHAIN_TITLE_COMPTE_DB
from app.modules.expensechain.modules.basic.seeds.rbac_title.basic_expchain_title_depense import BASIC_EXPCHAIN_TITLE_DEPENSE_DB
from app.modules.expensechain.modules.basic.seeds.rbac_title.basic_expchain_title_settings import BASIC_EXPCHAIN_TITLE_SETTINGS_DB


BASIC_EXPCHAIN_TITLE_DB = [
    {
        "label": "[Basic] Transco Apps",
        "flag": "expense_chains_basic_flag",
        "is_default": False,
        "children": [
            *BASIC_EXPCHAIN_TITLE_DEPENSE_DB,
            *BASIC_EXPCHAIN_TITLE_COMPTE_DB,
            *BASIC_EXPCHAIN_TITLE_SETTINGS_DB
        ],
        "permissions": [],
        "endpoints": [],
    },

]
