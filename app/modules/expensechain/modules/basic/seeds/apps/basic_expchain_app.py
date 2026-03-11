

from app.modules.core.enums.type_enum import EAppGroupFlag, EDataDisplayTypeFlag, EMenuChildrenDisplayFlag
from app.modules.expensechain.modules.basic.seeds.apps.expense_account_basic_expchain_sub_menus import get_expense_account_basic_expchain_sub_menu_db
from app.modules.expensechain.modules.basic.seeds.apps.expense_basic_expchain_sub_menus import get_epsense_basic_expchain_sub_menu_db
from app.modules.expensechain.modules.basic.seeds.apps.expense_settings_basic_expchain_sub_menus import get_expense_settings_basic_expchain_sub_menu_db
from app.modules.core.constants.common import ANGULAR_TRANSCO_APPS_SAAS_WEB_APP_IN_ONE, SYSTEM_ORGANIZATION_PROFIL_IN_ONE


def get_basic_expchain_apps_db():
    """
    Helper function to generate the STATIC_SYS_APPS_DB array with dynamic variables.

    Args:
        api_consumer_id (str): The API consumer ID
        system_profil (dict): System profile object with 'id' key
        organization_profil (dict): Organization profile object with 'id' key

    Returns:
        list: The complete STATIC_SYS_APPS_DB array with substituted variables
    """
    return [{
        "path": "/apps/expensechain/basic",
                "path_guard": "general_expensechain_basic_page",
                "svg_icon": """
                    <svg id="fi_10243547" height="512" viewBox="0 0 64 64" width="512" xmlns="http://www.w3.org/2000/svg">
                            <circle cx="31" cy="30" fill="#fb3" r="14"/>
                            <path d="m53 49.86h-3.63c-1.52 0-3.03-.29-4.45-.84l-4.12-1.62-9.84-1.41c-1.22-.17-2.37.64-2.61 1.85-.24 1.2.49 2.38 1.67 2.71l7.35 2-5.15 1.72h-5.15s-11.8-3.93-11.8-3.93c-.66-.22-1.4-.05-1.89.45-.88.88-.66 2.36.44 2.94l12.39 6.56 8.59 1.72 8.41-2.07c.95-.23 1.92-.35 2.9-.35h6.89s0-9.72 0-9.72z" fill="#ffd199"/>
                            <path d="m61 61.58h-7c-.55 0-1-.45-1-1v-11.72c0-.55.45-1 1-1h7z" fill="#2970cc"/>
                            <path d="m56 56h2v2h-2z" fill="#338cff"/>
                            <path d="m26.5 32.4v.6c0 2.03 1.53 3.7 3.5 3.95v1.55h2v-1.55c1.97-.25 3.5-1.92 3.5-3.95 0-2.21-1.79-4-4-4h-1c-1.1 0-2-.9-2-2s.9-2 2-2h1c1.1 0 2 .9 2 2v.6h2v-.6c0-2.03-1.53-3.7-3.5-3.95v-1.55h-2v1.55c-1.97.25-3.5 1.92-3.5 3.95 0 2.21 1.79 4 4 4h1c1.1 0 2 .9 2 2s-.9 2-2 2h-1c-1.1 0-2-.9-2-2v-.6z" fill="#99701f"/>
                            <path d="m2.44 4.27 10.61 10.61-2.12 2.12 7.78.71-.71-7.78-2.12 2.12-10.61-10.61z" fill="#44a649"/>
                            <path d="m58.14 9.93.71-7.78-7.78.71 2.12 2.12.71.71-10.61 10.6 1.42 1.42 10.6-10.61.71.71z" fill="#e65c62"/>
                        </svg>


                """,
                # END
                "name": "Suivis financiers",
                "order_by": 0,
                "application_group_flag": EAppGroupFlag.COMMON.value,
                "description_str": "Gestion minimaliste de la chaine des dépenses",
                "description_html": "<p>Gestion minimaliste de la chaine des dépenses</p>",
                "flag": "general_expensechain_basic",
                "is_link_deleted": False,
                "has_customized_org_access": True,
                "restricted_profil_list": [
                    *SYSTEM_ORGANIZATION_PROFIL_IN_ONE
                ],
        "restricted_api_consumer_list": [
                    *ANGULAR_TRANSCO_APPS_SAAS_WEB_APP_IN_ONE
                ],
        "data_display_type": EDataDisplayTypeFlag.REGULAR_TABLE.value,
        "children_display_type": EMenuChildrenDisplayFlag.CENTERED_CARD_MENU.value,
        "sub_menus": [
                    *get_epsense_basic_expchain_sub_menu_db(),
                    *get_expense_account_basic_expchain_sub_menu_db(),
                    *get_expense_settings_basic_expchain_sub_menu_db(),
                ]
    }]
