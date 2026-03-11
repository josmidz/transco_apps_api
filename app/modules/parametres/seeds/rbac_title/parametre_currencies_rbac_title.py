

from app.modules.auth.enums.common import ERbacActionFlag
from app.modules.core.enums.profiles_enum import ESysProfilSuperUserRoleFlag, ESysProfileFlag
from app.modules.core.enums.api_consumers import EApiConsumerFlag
from app.modules.core.models.mapping_keys import CollectionKey

PARAMETRE_CURRENCIES_PERMISSION_RBAC_TITLE_DB = [
    {
        'flag': "settings_loading_currencies",
        "label": "Chargement des devises",
        "core_seeds": {
            "restricted_profil_list": [
                {
                    "flag": ESysProfileFlag.SYSTEM_PROFIL,
                    "is_link_activated": True,
                    "is_link_hidden": False,
                    "is_link_locked": False,
                    "is_link_deleted": False,
                },
                
            #    {

            #         "is_link_activated": True,
            #         "is_link_hidden": False,
            #         "is_link_locked": False,
            #         "is_link_deleted": False,
            #     },
               {
                    "flag": ESysProfileFlag.TEST_SYS_PROFIL.value,
                    "is_link_activated": True,
                    "is_link_hidden": False,
                    "is_link_locked": False,
                    "is_link_deleted": False,
                },
            ],
            "restricted_api_consumer_list": [
                {
                    "flag": EApiConsumerFlag.ANGULAR_TRANSCO_APPS_SAAS_WEB_APP.value,
                    "is_link_activated": True,
                    "is_link_hidden": False,
                    "is_link_locked": False,
                    "is_link_deleted": False,
                }
            ],
            "rbac_roles_list": [
                {
                    "flag": ESysProfilSuperUserRoleFlag.SYSTEM_PROFIL_SUPER_ADMIN,
                    "is_link_activated": True,
                    "is_link_hidden": False,
                    "is_link_locked": False,
                    "is_link_deleted": False,
                },
                 
                {
                    "flag": ESysProfilSuperUserRoleFlag.BASIC_EXP_PROFIL_EXPENSE_TYPE_PERSON_ROLE,
                    "is_link_activated": True,
                    "is_link_hidden": False,
                    "is_link_locked": False,
                    "is_link_deleted": False,
                },
                {
                    "flag": ESysProfilSuperUserRoleFlag.BASIC_EXP_PROFIL_ACCOUTANT_ROLE,
                    "is_link_activated": True,
                    "is_link_hidden": False,
                    "is_link_locked": False,
                    "is_link_deleted": False,
                },
                {
                    "flag": ESysProfilSuperUserRoleFlag.TEST_PROFIL_SUPER_ADMIN,
                    "is_link_activated": True,
                    "is_link_hidden": False,
                    "is_link_locked": False,
                    "is_link_deleted": False,
                },
            ],
            "sys_apps_list": [
                {
                    "flag": "app_settings",
                    "is_link_activated": True,
                    "is_link_hidden": False,
                    "is_link_locked": False,
                    "is_link_deleted": False,
                }
            ],
            "sys_menus_list": [
                {
                    "flag": "apps_settings_organization_currencies_and_exhanges",
                    "is_link_activated": True,
                    "is_link_hidden": False,
                    "is_link_locked": False,
                    "is_link_deleted": False,
                },
                {
                    "flag": "apps_settings_organization_single_currencies",
                    "is_link_activated": True,
                    "is_link_hidden": False,
                    "is_link_locked": False,
                    "is_link_deleted": False,
                },
            ],
            "rbac_standalone_actions_obj": {
                "action_to_menus": [],
                "action_to_apps": []
            },
            "rbac_custom_actions_obj": {
                "action_to_menus": [],
                "action_to_apps": []
            },
            "rbac_collection_meta_data_obj": {
                "collection_meta_data_to_menus": {
                    "fetch_url": [
                        {
                            "hard_code_flag": "main",
                            "rbac_endpoint": f"/api/v1/generic/fetch/{CollectionKey.REF_CURRENCY.value}",
                            "is_sudo_action": False,
                            "is_sudo_group_action": False,
                            "menu_flag": "apps_settings_organization_single_currencies",
                            "is_parent_field_name": False,
                            "is_link_deleted": False,
                        }
                    ],
                },

            }
        }

    },
    {
        'flag': "settings_deleting_currencies",
        "label": "[system] Suppression des devises",
    },
    {
        'flag': "settings_creating_currencies",
        "label": "[system] Création d'une devise"
    },
    {
        'flag': "settings_update_currencies",
        "label": "[system] Mise à jour des devises",
    },

]
