from app.modules.core.enums.profiles_enum import ESysProfilSuperUserRoleFlag, ESysProfileFlag
from app.modules.core.enums.api_consumers import EApiConsumerFlag


EXPCHAIN_TITLE_BANK_DB = [
    {
        "label": "Banque",
        "flag": "expense_chains_bank_flag",
        "is_default": False,
        "children": [
            {
                "label": "Factures (Banque)",
                "flag": "expense_chains_bank_profile_invoices_flag",
                "is_default": False,
                "children": [],
                "permissions": [
                    {
                        'flag': "can_load_expense_follow_up_bank_profile_invoices",
                        "label": "Peut accéder aux factures des clients de la banque dans la chaîne de dépenses",
                        "description_str": "cette permission permet à la personne qui l'a de pouvoir d'accéder aux factures des clients de la banque dans la chaîne des dépenses",
                        "core_seeds": {
                            "restricted_profil_list": [
                                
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
                                    "flag": ESysProfilSuperUserRoleFlag.BANK_PROFIL_EXPENSE_VALIDATOR_ROLE.value,
                                    "is_link_activated": True,
                                    "is_link_hidden": False,
                                    "is_link_locked": False,
                                    "is_link_deleted": False,
                                },
                            ],
                            "sys_apps_list": [
                                {
                                    "flag": "general_expensechain",
                                    "is_link_activated": True,
                                    "is_link_hidden": False,
                                    "is_link_locked": False,
                                    "is_link_deleted": False,
                                }
                            ],
                            "sys_menus_list": [
                                # PROFIL BANQUE
                                {
                                    "flag": "general_expensechain_bank_profiles",
                                    "is_link_activated": True,
                                    "is_link_hidden": False,
                                    "is_link_locked": False,
                                    "is_link_deleted": False,
                                },
                                {
                                    "flag": "general_expensechain_bank_profiles_invoices",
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
                                            "rbac_endpoint": "/api/v1/expenses-banks/invoices/fetch/invoices",
                                            "is_sudo_action": False,
                                            "is_sudo_group_action": False,
                                            "menu_flag": "general_expensechain_bank_profiles_invoices",
                                            "is_parent_field_name": False,
                                            "is_link_deleted": False,
                                        },
                                    ],
                                },

                            }
                        }

                    },
                ],
                "endpoints": [
                    {
                        "label": "Chargement des factures d'une dépense par la banque",
                        "is_leaf": True,
                        "is_link_deleted": False,
                        "url": "/api/v1/expenses-banks/invoices/fetch/invoices"
                    },
                ],
            },
            {
                "label": "Clients (Banque)",
                "flag": "expense_chains_bank_profile_customers_flag",
                "is_default": False,
                "children": [],
                "permissions": [
                    {
                        'flag': "can_load_expense_follow_up_bank_profile_customers",
                        "label": "Peut accéder aux clients  de la banque dans la chaîne des dépenses",
                        "description_str": "cette permission permet à la personne qui l'a de pouvoir d'accéder aux clients de la banque dans la chaîne des dépenses",
                        "core_seeds": {
                            "restricted_profil_list": [
                               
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
                                    "flag": ESysProfilSuperUserRoleFlag.BANK_PROFIL_SUPER_ADMIN.value,
                                    "is_link_activated": True,
                                    "is_link_hidden": False,
                                    "is_link_locked": False,
                                    "is_link_deleted": False,
                                },
                            ],
                            "sys_apps_list": [
                                {
                                    "flag": "general_expensechain",
                                    "is_link_activated": True,
                                    "is_link_hidden": False,
                                    "is_link_locked": False,
                                    "is_link_deleted": False,
                                }
                            ],
                            "sys_menus_list": [
                                {
                                    "flag": "general_expensechain_bank_profiles",
                                    "is_link_activated": True,
                                    "is_link_hidden": False,
                                    "is_link_locked": False,
                                    "is_link_deleted": False,
                                },
                                {
                                    "flag": "general_expensechain_bank_profiles_customers",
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
                                            "rbac_endpoint": "/api/v1/expenses-banks/customers/fetch/customers",
                                            "is_sudo_action": False,
                                            "is_sudo_group_action": False,
                                            "menu_flag": "general_expensechain_bank_profiles_customers",
                                            "is_parent_field_name": False,
                                            "is_link_deleted": False,
                                        },
                                    ],
                                },

                            }
                        }

                    },
                ],
                "endpoints": [
                    {
                        "label": "Chargement des clients de la banque dans la chaîne des dépenses",
                        "is_leaf": True,
                        "is_link_deleted": False,
                        "url": "/api/v1/expenses-banks/customers/fetch/customers"
                    },
                ],
            },

        ],
        "permissions": [],
        "endpoints": [],
    },

]
