

from app.modules.auth.enums.common import ERbacActionFlag
from app.modules.core.enums.profiles_enum import ESysProfilSuperUserRoleFlag, ESysProfileFlag
from app.modules.core.enums.api_consumers import EApiConsumerFlag
from app.modules.core.models.mapping_keys import CollectionKey


BASIC_EXPCHAIN_TITLE_COMPTE_DB = [
    {
                "label": "Compte",
                "flag": "expense_chains_basic_compte_flag",
                "is_default": False,
                "children": [
                ],
                "permissions": [
                    {
                        'flag': "can_create_expense_follow_up_account",
                        "label": "Créer un compte",
                        "description_str": "cette permission permet à la personne qui l'a de pouvoir de créer un compte",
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
                                    "flag": ESysProfilSuperUserRoleFlag.TEST_PROFIL_SUPER_ADMIN,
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
                                # SUIVI DEPENSE
                                {
                                    "flag": "general_expensechain_basic",
                                    "is_link_activated": True,
                                    "is_link_hidden": False,
                                    "is_link_locked": False,
                                    "is_link_deleted": False,
                                },
                                {
                                    "flag": "general_expensechain_basic_depenses",
                                    "is_link_activated": True,
                                    "is_link_hidden": False,
                                    "is_link_locked": False,
                                    "is_link_deleted": False,
                                },

                                # COMPTE
                                {
                                    "flag": "general_expensechain_basic_comptes",
                                    "is_link_activated": True,
                                    "is_link_hidden": False,
                                    "is_link_locked": False,
                                    "is_link_deleted": False,
                                },
                            ],
                            "rbac_standalone_actions_obj": {
                                "action_to_menus": [
                                    {
                                        "menu_flag": "general_expensechain_basic_comptes",
                                        "action_flag": ERbacActionFlag.TABLE_ACTION_ADD.value,
                                        "action_is_standalone": True,
                                        "action_hard_code_flag": 'creation_action_flag',
                                        "action_label": 'Créer'
                                    }
                                ],
                                "action_to_apps": []
                            },
                            "rbac_custom_actions_obj": {
                                "action_to_menus": [],
                                "action_to_apps": []
                            },
                            "rbac_collection_meta_data_obj": {
                                "collection_meta_data_to_menus": {
                                    "create_processing_url": [
                                        {
                                            "hard_code_flag": "main",
                                            "rbac_endpoint": f"/api/v1/generic/org/add/{CollectionKey.OPS_EXPENSE_ACCOUNT.value}",
                                            "is_sudo_action": False,
                                            "is_sudo_group_action": False,
                                            "menu_flag": "general_expensechain_basic_comptes",
                                            "is_parent_field_name": False,
                                            "is_link_deleted": False,
                                        },
                                    ],
                                    "create_head_process_url": [
                                        {
                                            "hard_code_flag": "main",
                                            "rbac_endpoint": f"/api/v1/generic/org/head/{CollectionKey.OPS_EXPENSE_ACCOUNT.value}",
                                            "is_sudo_action": False,
                                            "is_sudo_group_action": False,
                                            "menu_flag": "general_expensechain_basic_comptes",
                                            "is_parent_field_name": False,
                                            "is_link_deleted": False,
                                        },
                                    ],
                                },

                            }
                        }

                    },
                    {
                        'flag': "can_load_expense_follow_up_accounts",
                        "label": "Peut accéder aux comptes",
                        "description_str": "cette permission permet à la personne qui l'a de pouvoir d'accéder aux comptes",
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
                                    "flag": ESysProfilSuperUserRoleFlag.TEST_PROFIL_SUPER_ADMIN,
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
                                # SUIVI DEPENSE
                                {
                                    "flag": "general_expensechain_basic",
                                    "is_link_activated": True,
                                    "is_link_hidden": False,
                                    "is_link_locked": False,
                                    "is_link_deleted": False,
                                },
                                {
                                    "flag": "general_expensechain_basic_depenses",
                                    "is_link_activated": True,
                                    "is_link_hidden": False,
                                    "is_link_locked": False,
                                    "is_link_deleted": False,
                                },

                                # COMPTE
                                {
                                    "flag": "general_expensechain_basic_comptes",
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
                                            "rbac_endpoint": f"/api/v1/generic/org/fetch/{CollectionKey.OPS_EXPENSE_ACCOUNT.value}",
                                            "is_sudo_action": False,
                                            "is_sudo_group_action": False,
                                            "menu_flag": "general_expensechain_basic_comptes",
                                            "is_parent_field_name": False,
                                            "is_link_deleted": False,
                                        },
                                    ],
                                },

                            }
                        }
                    },
                    {
                        'flag': "can_load_expense_follow_up_accounts_histories",
                        "label": "Peut accéder aux journals des comptes",
                        "description_str": "cette permission permet à la personne qui l'a de pouvoir d'accéder aux journals comptes",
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
                                    "flag": ESysProfilSuperUserRoleFlag.TEST_PROFIL_SUPER_ADMIN,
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
                                # SUIVI DEPENSE
                                {
                                    "flag": "general_expensechain_basic",
                                    "is_link_activated": True,
                                    "is_link_hidden": False,
                                    "is_link_locked": False,
                                    "is_link_deleted": False,
                                },
                                {
                                    "flag": "general_expensechain_basic_depenses",
                                    "is_link_activated": True,
                                    "is_link_hidden": False,
                                    "is_link_locked": False,
                                    "is_link_deleted": False,
                                },

                                # COMPTE
                                {
                                    "flag": "general_expensechain_basic_comptes",
                                    "is_link_activated": True,
                                    "is_link_hidden": False,
                                    "is_link_locked": False,
                                    "is_link_deleted": False,
                                },
                                {
                                    "flag": "general_expensechain_basic_comptes_journal",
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
                                "action_to_menus": [
                                    {
                                        "menu_flag": "general_expensechain_basic_comptes",
                                        "action_flag": ERbacActionFlag.STANDALONE_ACTION.value,
                                        "action_is_standalone": False,
                                        "action_hard_code_flag": 'dynamic_action_overview_expense_account_journal_flag',
                                        "action_label": "Accès aux journal d'un compte"
                                    }
                                ],
                                "action_to_apps": []
                            },
                            "rbac_collection_meta_data_obj": {
                                "collection_meta_data_to_menus": {
                                    "fetch_url": [
                                        {
                                            "hard_code_flag": "main",
                                            "rbac_endpoint": f"/api/v1/generic/org/fetch/{CollectionKey.OPS_EXPENSE_ACCOUNT_HISTORY.value}",
                                            "is_sudo_action": False,
                                            "is_sudo_group_action": False,
                                            "menu_flag": "general_expensechain_basic_comptes_journal",
                                            "is_parent_field_name": False,
                                            "is_link_deleted": False,
                                        },
                                    ],
                                    "fetch_one_info_url": [
                                        {
                                            "hard_code_flag": "fetch_one_expense_account_info_url",
                                            "rbac_endpoint": f"/api/v1/generic/org/fetch-one/{CollectionKey.OPS_EXPENSE_ACCOUNT.value}",
                                            "is_sudo_action": False,
                                            "is_sudo_group_action": False,
                                            "menu_flag": "general_expensechain_basic_comptes_journal",
                                            "is_parent_field_name": False,
                                            "is_link_deleted": False,
                                        },
                                    ],
                                },

                            }
                        }
                    },
                    {
                        'flag': "can_downlaod_expense_follow_up_accounts_histories",
                        "label": "Peut télécharger les journals des comptes",
                        "description_str": "cette permission permet à la personne qui l'a de pouvoir d'accéder aux téléchargement des journal des comptes",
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
                                    "flag": ESysProfilSuperUserRoleFlag.TEST_PROFIL_SUPER_ADMIN,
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
                                # SUIVI DEPENSE
                                {
                                    "flag": "general_expensechain_basic",
                                    "is_link_activated": True,
                                    "is_link_hidden": False,
                                    "is_link_locked": False,
                                    "is_link_deleted": False,
                                },
                                {
                                    "flag": "general_expensechain_basic_depenses",
                                    "is_link_activated": True,
                                    "is_link_hidden": False,
                                    "is_link_locked": False,
                                    "is_link_deleted": False,
                                },

                                # COMPTE
                                {
                                    "flag": "general_expensechain_basic_comptes",
                                    "is_link_activated": True,
                                    "is_link_hidden": False,
                                    "is_link_locked": False,
                                    "is_link_deleted": False,
                                },
                                {
                                    "flag": "general_expensechain_basic_comptes_journal",
                                    "is_link_activated": True,
                                    "is_link_hidden": False,
                                    "is_link_locked": False,
                                    "is_link_deleted": False,
                                },
                            ],
                            "rbac_standalone_actions_obj": {
                                "action_to_menus": [
                                    {
                                        "menu_flag": "general_expensechain_basic_comptes_journal",
                                        "action_flag": ERbacActionFlag.COMMON_DOWNLOAD_ACTION.value,
                                        "action_is_standalone": False,
                                        "action_hard_code_flag": 'common_action_download_flag',
                                        "action_label": "Télchargement des journals des comptes"
                                    }
                                ],
                                "action_to_apps": []
                            },
                            "rbac_custom_actions_obj": {
                                "action_to_menus": [

                                ],
                                "action_to_apps": []
                            },
                            "rbac_collection_meta_data_obj": {
                                "collection_meta_data_to_menus": {
                                    "download_process_url": [
                                        {
                                            "hard_code_flag": "download_expense_account_journal_processing_url",
                                            "rbac_endpoint": "/api/v1/expenses/fetch/download-expense-account-histories",
                                            "is_sudo_action": False,
                                            "is_sudo_group_action": False,
                                            "menu_flag": "general_expensechain_basic_comptes_journal",
                                            "is_parent_field_name": False,
                                            "is_link_deleted": False,
                                        },
                                    ],
                                },

                            }
                        }
                    },
                    {
                        'flag': "can_access_expense_follow_up_accountants",
                        "label": "Peut accéder aux comptables d'un compte",
                        "description_str": "cette permission permet à la personne qui l'a de pouvoir d'accéder aux comptables d'un comptes",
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
                                    "flag": ESysProfilSuperUserRoleFlag.TEST_PROFIL_SUPER_ADMIN,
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
                                # SUIVI DEPENSE
                                {
                                    "flag": "general_expensechain_basic",
                                    "is_link_activated": True,
                                    "is_link_hidden": False,
                                    "is_link_locked": False,
                                    "is_link_deleted": False,
                                },
                                {
                                    "flag": "general_expensechain_basic_depenses",
                                    "is_link_activated": True,
                                    "is_link_hidden": False,
                                    "is_link_locked": False,
                                    "is_link_deleted": False,
                                },

                                # COMPTE
                                {
                                    "flag": "general_expensechain_basic_comptes",
                                    "is_link_activated": True,
                                    "is_link_hidden": False,
                                    "is_link_locked": False,
                                    "is_link_deleted": False,
                                },
                                {
                                    "flag": "general_expensechain_basic_comptes_accountant",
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
                                "action_to_menus": [
                                    {
                                        "menu_flag": "general_expensechain_basic_comptes",
                                        "action_flag": ERbacActionFlag.STANDALONE_ACTION.value,
                                        "action_is_standalone": False,
                                        "action_hard_code_flag": 'dynamic_can_access_expense_account_accountant_action_flag',
                                        "action_label": "Accès aux comptables d'un compte"
                                    }
                                ],
                                "action_to_apps": []
                            },
                            "rbac_collection_meta_data_obj": {
                                "collection_meta_data_to_menus": {
                                    "fetch_url": [
                                        {
                                            "hard_code_flag": "main",
                                            "rbac_endpoint": "/api/v1/expenses/fetch/expense-account-accountant",
                                            "is_sudo_action": False,
                                            "is_sudo_group_action": False,
                                            "menu_flag": "general_expensechain_basic_comptes_accountant",
                                            "is_parent_field_name": False,
                                            "is_link_deleted": False,
                                        },
                                    ],
                                    "fetch_one_info_url": [
                                        {
                                            "hard_code_flag": "fetch_one_expense_account_info_url",
                                            "rbac_endpoint": f"/api/v1/generic/org/fetch-one/{CollectionKey.OPS_EXPENSE_ACCOUNT.value}",
                                            "is_sudo_action": False,
                                            "is_sudo_group_action": False,
                                            "menu_flag": "general_expensechain_basic_comptes_accountant",
                                            "is_parent_field_name": False,
                                            "is_link_deleted": False,
                                        },
                                    ],
                                },

                            }
                        }
                    },
                    {
                        'flag': "can_access_expense_follow_up_account_transferts",
                        "label": "Peut accéder aux transferts d'un compte",
                        "description_str": "cette permission permet à la personne qui l'a de pouvoir d'accéder aux transferts d'un comptes",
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
                                    "flag": ESysProfilSuperUserRoleFlag.TEST_PROFIL_SUPER_ADMIN,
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
                                # SUIVI DEPENSE
                                {
                                    "flag": "general_expensechain_basic",
                                    "is_link_activated": True,
                                    "is_link_hidden": False,
                                    "is_link_locked": False,
                                    "is_link_deleted": False,
                                },
                                {
                                    "flag": "general_expensechain_basic_depenses",
                                    "is_link_activated": True,
                                    "is_link_hidden": False,
                                    "is_link_locked": False,
                                    "is_link_deleted": False,
                                },

                                # COMPTE
                                {
                                    "flag": "general_expensechain_basic_comptes",
                                    "is_link_activated": True,
                                    "is_link_hidden": False,
                                    "is_link_locked": False,
                                    "is_link_deleted": False,
                                },
                                {
                                    "flag": "general_expensechain_basic_comptes_transferts",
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
                                "action_to_menus": [
                                    {
                                        "menu_flag": "general_expensechain_basic_comptes",
                                        "action_flag": ERbacActionFlag.STANDALONE_ACTION.value,
                                        "action_is_standalone": False,
                                        "action_hard_code_flag": 'dynamic_can_transfert_expense_account_fund_action_flag',
                                        "action_label": "Accès aux transferts d'un compte"
                                    }
                                ],
                                "action_to_apps": []
                            },
                            "rbac_collection_meta_data_obj": {
                                "collection_meta_data_to_menus": {
                                    "fetch_url": [
                                        {
                                            "hard_code_flag": "main",
                                            "rbac_endpoint": f"/api/v1/generic/org/fetch/{CollectionKey.OPS_EXPENSE_ACCOUNT.value}",
                                            "is_sudo_action": False,
                                            "is_sudo_group_action": False,
                                            "menu_flag": "general_expensechain_basic_comptes_transferts",
                                            "is_parent_field_name": False,
                                            "is_link_deleted": False,
                                        },
                                    ],
                                    "fetch_one_info_url": [
                                        {
                                            "hard_code_flag": "fetch_one_expense_account_info_url",
                                            "rbac_endpoint": f"/api/v1/generic/org/fetch-one/{CollectionKey.OPS_EXPENSE_ACCOUNT.value}",
                                            "is_sudo_action": False,
                                            "is_sudo_group_action": False,
                                            "menu_flag": "general_expensechain_basic_comptes_transferts",
                                            "is_parent_field_name": False,
                                            "is_link_deleted": False,
                                        },
                                    ],
                                    "create_processing_url": [
                                        {
                                            "hard_code_flag": "account_transfert_ops_process_url",
                                            "rbac_endpoint": f"/api/v1/generic/org/add/{CollectionKey.OPS_EXPENSE_ACCOUNT_HISTORY.value}",
                                            "is_sudo_action": False,
                                            "is_sudo_group_action": False,
                                            "menu_flag": "general_expensechain_basic_comptes_transferts",
                                            "is_parent_field_name": False,
                                            "is_link_deleted": False,
                                        },
                                    ],
                                    "create_head_process_url": [
                                        {
                                            "hard_code_flag": "account_transfert_ops_head_process_url",
                                            "rbac_endpoint": f"/api/v1/generic/org/head/{CollectionKey.OPS_EXPENSE_ACCOUNT_HISTORY.value}",
                                            "is_sudo_action": False,
                                            "is_sudo_group_action": False,
                                            "menu_flag": "general_expensechain_basic_comptes_transferts",
                                            "is_parent_field_name": False,
                                            "is_link_deleted": False,
                                        },
                                    ],
                                },

                            }
                        }
                    },
                    {
                        'flag': "can_add_new_expense_follow_up_account_transfert",
                        "label": "Peut initier un transfert d'un compte vers un autre compte",
                        "description_str": "cette permission permet à la personne qui l'a de pouvoir d'initier un transfert d'un compte vers un autre compte",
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
                                    "flag": ESysProfilSuperUserRoleFlag.TEST_PROFIL_SUPER_ADMIN,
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
                                # SUIVI DEPENSE
                                {
                                    "flag": "general_expensechain_basic",
                                    "is_link_activated": True,
                                    "is_link_hidden": False,
                                    "is_link_locked": False,
                                    "is_link_deleted": False,
                                },
                                {
                                    "flag": "general_expensechain_basic_depenses",
                                    "is_link_activated": True,
                                    "is_link_hidden": False,
                                    "is_link_locked": False,
                                    "is_link_deleted": False,
                                },

                                # COMPTE
                                {
                                    "flag": "general_expensechain_basic_comptes",
                                    "is_link_activated": True,
                                    "is_link_hidden": False,
                                    "is_link_locked": False,
                                    "is_link_deleted": False,
                                },
                                {
                                    "flag": "general_expensechain_basic_comptes_transferts",
                                    "is_link_activated": True,
                                    "is_link_hidden": False,
                                    "is_link_locked": False,
                                    "is_link_deleted": False,
                                },
                            ],
                            "rbac_standalone_actions_obj": {
                                "action_to_menus": [
                                    {
                                        "menu_flag": "general_expensechain_basic_comptes_transferts",
                                        "action_flag": ERbacActionFlag.TABLE_ACTION_ADD.value,
                                        "action_is_standalone": False,
                                        "action_hard_code_flag": 'creation_action_flag',
                                        "action_label": "Peut initier un transfert d'un compte"
                                    }
                                ],
                                "action_to_apps": []
                            },
                            "rbac_custom_actions_obj": {
                                "action_to_menus": [

                                ],
                                "action_to_apps": []
                            },
                            "rbac_collection_meta_data_obj": {
                                "collection_meta_data_to_menus": {

                                },

                            }
                        }
                    },
                    {
                        'flag': "can_add_new_expense_follow_up_account_accountant",
                        "label": "Peut ajouter un comptable sur un compte",
                        "description_str": "cette permission permet à la personne qui l'a de pouvoir d'ajouter un comptable sur un compte",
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
                                    "flag": ESysProfilSuperUserRoleFlag.TEST_PROFIL_SUPER_ADMIN,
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
                                # SUIVI DEPENSE
                                {
                                    "flag": "general_expensechain_basic",
                                    "is_link_activated": True,
                                    "is_link_hidden": False,
                                    "is_link_locked": False,
                                    "is_link_deleted": False,
                                },
                                {
                                    "flag": "general_expensechain_basic_depenses",
                                    "is_link_activated": True,
                                    "is_link_hidden": False,
                                    "is_link_locked": False,
                                    "is_link_deleted": False,
                                },

                                # COMPTE
                                {
                                    "flag": "general_expensechain_basic_comptes",
                                    "is_link_activated": True,
                                    "is_link_hidden": False,
                                    "is_link_locked": False,
                                    "is_link_deleted": False,
                                },
                                {
                                    "flag": "general_expensechain_basic_comptes_accountant",
                                    "is_link_activated": True,
                                    "is_link_hidden": False,
                                    "is_link_locked": False,
                                    "is_link_deleted": False,
                                },
                            ],
                            "rbac_standalone_actions_obj": {
                                "action_to_menus": [
                                    {
                                        "menu_flag": "general_expensechain_basic_comptes_accountant",
                                        "action_flag": ERbacActionFlag.TABLE_ACTION_ADD.value,
                                        "action_is_standalone": True,
                                        "action_hard_code_flag": 'creation_action_flag',
                                        "action_label": 'Créer'
                                    }
                                ],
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
                                            "hard_code_flag": "custom_fetch_org_users_process_url",
                                            "rbac_endpoint": f"/api/v1/generic/org/fetch/{CollectionKey.SYS_USER.value}",
                                            "is_sudo_action": False,
                                            "is_sudo_group_action": False,
                                            "menu_flag": "general_expensechain_basic_comptes_accountant",
                                            "is_parent_field_name": False,
                                            "is_link_deleted": False,
                                        },
                                    ],
                                    "create_processing_url": [
                                        {
                                            "hard_code_flag": "main",
                                            "rbac_endpoint": "/api/v1/expenses/add/expense-account-accountant",
                                            "is_sudo_action": False,
                                            "is_sudo_group_action": False,
                                            "menu_flag": "general_expensechain_basic_comptes_accountant",
                                            "is_parent_field_name": False,
                                            "is_link_deleted": False,
                                        },
                                    ],
                                },
                                "collection_meta_data_to_apps": {
                                    "fetch_url": [],
                                    "update_processing_url": [],
                                    "update_head_process_url": [],
                                    "parent_field_name": [],
                                    "delete_processing_url": [],
                                    "create_processing_url": [],
                                    "create_head_process_url": [],
                                    "create_child_processing_url": [],
                                    "create_child_head_process_url": [],
                                    "fetch_one_info_url": [],
                                    "fetch_one_info_for_viewing_url": [],
                                    "put_processing_url": [],
                                    "patch_processing_url": []
                                }

                            }
                        }

                    },
                    {
                        'flag': "can_remove_expense_follow_up_account_accountant",
                        "label": "Peut retirer un comptable d'un compte",
                        "description_str": "cette permission permet à la personne qui l'a de pouvoir de retirer un comptable d'un compte",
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
                                    "flag": ESysProfilSuperUserRoleFlag.TEST_PROFIL_SUPER_ADMIN,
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
                                # SUIVI DEPENSE
                                {
                                    "flag": "general_expensechain_basic",
                                    "is_link_activated": True,
                                    "is_link_hidden": False,
                                    "is_link_locked": False,
                                    "is_link_deleted": False,
                                },
                                {
                                    "flag": "general_expensechain_basic_depenses",
                                    "is_link_activated": True,
                                    "is_link_hidden": False,
                                    "is_link_locked": False,
                                    "is_link_deleted": False,
                                },

                                # COMPTE
                                {
                                    "flag": "general_expensechain_basic_comptes",
                                    "is_link_activated": True,
                                    "is_link_hidden": False,
                                    "is_link_locked": False,
                                    "is_link_deleted": False,
                                },
                                {
                                    "flag": "general_expensechain_basic_comptes_accountant",
                                    "is_link_activated": True,
                                    "is_link_hidden": False,
                                    "is_link_locked": False,
                                    "is_link_deleted": False,
                                },
                            ],
                            "rbac_standalone_actions_obj": {
                                "action_to_menus": [
                                    {
                                        "menu_flag": "general_expensechain_basic_comptes_accountant",
                                        "action_flag": ERbacActionFlag.TABLE_ACTION_DELETE.value,
                                        "action_hard_code_flag": 'table_action_delete_flag',
                                        "action_is_standalone": True,
                                        "action_label": 'Supprimer'
                                    }
                                ],
                                "action_to_apps": []
                            },
                            "rbac_custom_actions_obj": {
                                "action_to_menus": [],
                                "action_to_apps": []
                            },
                            "rbac_collection_meta_data_obj": {
                                "collection_meta_data_to_menus": {
                                    "delete_processing_url": [
                                        {
                                            "hard_code_flag": "main",
                                            "rbac_endpoint": f"/api/v1/generic/hard-delete/{CollectionKey.CFG_EXPENSE_ACCOUNT_ACCOUNTANT.value}",
                                            "is_sudo_action": False,
                                            "is_sudo_group_action": False,
                                            "menu_flag": "general_expensechain_basic_comptes_accountant",
                                            "is_parent_field_name": False,
                                            "is_link_deleted": False,
                                        },
                                    ],

                                },
                                "collection_meta_data_to_apps": {
                                    "fetch_url": [],
                                    "update_processing_url": [],
                                    "update_head_process_url": [],
                                    "parent_field_name": [],
                                    "delete_processing_url": [],
                                    "create_processing_url": [],
                                    "create_head_process_url": [],
                                    "create_child_processing_url": [],
                                    "create_child_head_process_url": [],
                                    "fetch_one_info_url": [],
                                    "fetch_one_info_for_viewing_url": [],
                                    "put_processing_url": [],
                                    "patch_processing_url": []
                                }

                            }
                        }
                    },
                    {
                        'flag': "can_download_expense_follow_up_budget_account_histories",
                        "label": "Téléchargement du journal d'un compte",
                        "description_str": "cette permission permet à la personne qui l'a de pouvoir de télécharger le journal d'un compte"
                    },
                    {
                        'flag': "can_update_expense_follow_up_accounts",
                        "label": "Mise à jour des comptes",
                        "description_str": "cette permission permet à la personne qui l'a de pouvoir de Mise à jour des comtpes",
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
                                    "flag": ESysProfilSuperUserRoleFlag.TEST_PROFIL_SUPER_ADMIN,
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
                                # SUIVI DEPENSE
                                {
                                    "flag": "general_expensechain_basic",
                                    "is_link_activated": True,
                                    "is_link_hidden": False,
                                    "is_link_locked": False,
                                    "is_link_deleted": False,
                                },
                                {
                                    "flag": "general_expensechain_basic_depenses",
                                    "is_link_activated": True,
                                    "is_link_hidden": False,
                                    "is_link_locked": False,
                                    "is_link_deleted": False,
                                },

                                # COMPTE
                                {
                                    "flag": "general_expensechain_basic_comptes",
                                    "is_link_activated": True,
                                    "is_link_hidden": False,
                                    "is_link_locked": False,
                                    "is_link_deleted": False,
                                },
                            ],
                            "rbac_standalone_actions_obj": {
                                "action_to_menus": [
                                    {
                                        "menu_flag": "general_expensechain_basic_comptes",
                                        "action_flag": ERbacActionFlag.TABLE_ACTION_UPDATE.value,
                                        "action_is_standalone": True,
                                        "action_hard_code_flag": 'table_action_update_flag',
                                        "action_label": 'Modifier'
                                    }
                                ],
                                "action_to_apps": []
                            },
                            "rbac_custom_actions_obj": {
                                "action_to_menus": [],
                                "action_to_apps": []
                            },
                            "rbac_collection_meta_data_obj": {
                                "collection_meta_data_to_menus": {
                                    "update_processing_url": [
                                        {
                                            "hard_code_flag": "main",
                                            "rbac_endpoint": f"/api/v1/generic/org/update/{CollectionKey.OPS_EXPENSE_ACCOUNT.value}",
                                            "is_sudo_action": False,
                                            "is_sudo_group_action": False,
                                            "menu_flag": "general_expensechain_basic_comptes",
                                            "is_parent_field_name": False,
                                            "is_link_deleted": False,
                                        },
                                    ],
                                    "update_head_process_url": [
                                        {
                                            "hard_code_flag": "main",
                                            "rbac_endpoint": f"/api/v1/generic/org/update-head/{CollectionKey.OPS_EXPENSE_ACCOUNT.value}",
                                            "is_sudo_action": False,
                                            "is_sudo_group_action": False,
                                            "menu_flag": "general_expensechain_basic_comptes",
                                            "is_parent_field_name": False,
                                            "is_link_deleted": False,
                                        },
                                    ],
                                },
                                "collection_meta_data_to_apps": {
                                    "fetch_url": [],
                                    "update_processing_url": [],
                                    "update_head_process_url": [],
                                    "parent_field_name": [],
                                    "delete_processing_url": [],
                                    "create_processing_url": [],
                                    "create_head_process_url": [],
                                    "create_child_processing_url": [],
                                    "create_child_head_process_url": [],
                                    "fetch_one_info_url": [],
                                    "fetch_one_info_for_viewing_url": [],
                                    "put_processing_url": [],
                                    "patch_processing_url": []
                                }

                            }
                        }
                    },
                    {
                        'flag': "can_delete_expense_follow_up_accounts",
                        "label": "Suppression des comptes",
                        "description_str": "cette permission permet à la personne qui l'a de pouvoir de suppression des comptes"
                    },
                    {
                        'flag': "can_credit_expense_follow_up_accounts",
                        "label": "Allimentation des comptes",
                        "description_str": "cette permission permet à la personne qui l'a de pouvoir d'allimenter les comptes",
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
                                    "flag": ESysProfilSuperUserRoleFlag.TEST_PROFIL_SUPER_ADMIN,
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
                                # SUIVI DEPENSE
                                {
                                    "flag": "general_expensechain_basic",
                                    "is_link_activated": True,
                                    "is_link_hidden": False,
                                    "is_link_locked": False,
                                    "is_link_deleted": False,
                                },

                                # COMPTE
                                {
                                    "flag": "general_expensechain_basic_comptes",
                                    "is_link_activated": True,
                                    "is_link_hidden": False,
                                    "is_link_locked": False,
                                    "is_link_deleted": False,
                                },
                            ],
                            "rbac_standalone_actions_obj": {
                                "action_to_menus": [
                                    # {
                                    #     "menu_flag":"general_expensechain_basic_comptes",
                                    #     "action_flag":ERbacActionFlag.TABLE_ACTION_ADD.value,
                                    #     "action_is_standalone":True,
                                    #     "action_hard_code_flag":'creation_action_flag',
                                    #     "action_label":'Créer'
                                    # }
                                ],
                                "action_to_apps": []
                            },
                            "rbac_custom_actions_obj": {
                                "action_to_menus": [
                                    {
                                        "menu_flag": "general_expensechain_basic_comptes",
                                        "action_flag": ERbacActionFlag.TABLE_ACTION_UPDATE.value,
                                        "action_is_standalone": False,
                                        "action_hard_code_flag": 'dynamic_can_credit_expense_account_fund_action_flag',
                                        "action_label": "Alimenter un compte"
                                    }
                                ],
                                "action_to_apps": []
                            },
                            "rbac_collection_meta_data_obj": {
                                "collection_meta_data_to_menus": {
                                    "create_processing_url": [
                                        {
                                            "hard_code_flag": "account_creditation_process_url",
                                            "rbac_endpoint": f"/api/v1/generic/org/add/{CollectionKey.OPS_EXPENSE_ACCOUNT_HISTORY.value}",
                                            "is_sudo_action": False,
                                            "is_sudo_group_action": False,
                                            "menu_flag": "general_expensechain_basic_comptes",
                                            "is_parent_field_name": False,
                                            "is_link_deleted": False,
                                        },
                                    ],
                                    "create_head_process_url": [
                                        {
                                            "hard_code_flag": "account_creditation_head_process_url",
                                            "rbac_endpoint": f"/api/v1/generic/org/head/{CollectionKey.OPS_EXPENSE_ACCOUNT_HISTORY.value}",
                                            "is_sudo_action": False,
                                            "is_sudo_group_action": False,
                                            "menu_flag": "general_expensechain_basic_comptes",
                                            "is_parent_field_name": False,
                                            "is_link_deleted": False,
                                        },
                                    ],
                                },
                                "collection_meta_data_to_apps": {
                                    "fetch_url": [],
                                    "update_processing_url": [],
                                    "update_head_process_url": [],
                                    "parent_field_name": [],
                                    "delete_processing_url": [],
                                    "create_processing_url": [],
                                    "create_head_process_url": [],
                                    "create_child_processing_url": [],
                                    "create_child_head_process_url": [],
                                    "fetch_one_info_url": [],
                                    "fetch_one_info_for_viewing_url": [],
                                    "put_processing_url": [],
                                    "patch_processing_url": []
                                }

                            }
                        }
                    },
                ],
                "endpoints": [
                    {
                        "label": "Le point d'accès pour le chargement des comptes de dépenses",
                        "is_leaf": True,
                        "is_link_deleted": False,
                        "url": f"/api/v1/generic/org/fetch/{CollectionKey.OPS_EXPENSE_ACCOUNT.value}"
                    },
                    {
                        "label": "Le chargement du formulaire de création des comptes de dépenses",
                        "is_leaf": True,
                        "is_link_deleted": False,
                        "url": f"/api/v1/generic/org/head/{CollectionKey.OPS_EXPENSE_ACCOUNT.value}"
                    },
                    {
                        "label": "Endpoint pour la création des comptes de dépenses",
                        "is_leaf": True,
                        "is_link_deleted": False,
                        "url": f"/api/v1/generic/org/add/{CollectionKey.OPS_EXPENSE_ACCOUNT.value}"
                    },
                    {
                        "label": "Le chargement du formulaire de créditation des comptes",
                        "is_leaf": True,
                        "is_link_deleted": False,
                        "url": f"/api/v1/generic/org/head/{CollectionKey.OPS_EXPENSE_ACCOUNT_HISTORY.value}"
                    },
                    {
                        "label": "Endpoint pour la créditation des comptes",
                        "is_leaf": True,
                        "is_link_deleted": False,
                        "url": f"/api/v1/generic/org/add/{CollectionKey.OPS_EXPENSE_ACCOUNT_HISTORY.value}"
                    },
                    {
                        "label": "Le chargement du journal des comptes de dépenses",
                        "is_leaf": True,
                        "is_link_deleted": False,
                        "url": f"/api/v1/generic/org/fetch/{CollectionKey.OPS_EXPENSE_ACCOUNT_HISTORY.value}"
                    },
                    {
                        "label": "Téléchargement du journal des comptes de dépenses",
                        "is_leaf": True,
                        "is_link_deleted": False,
                        "url": "/api/v1/expenses/fetch/download-expense-account-histories"
                    },
                    {
                        "label": "Le chargement d'une seule information d'un compte",
                        "is_leaf": True,
                        "is_link_deleted": False,
                        "url": f"/api/v1/generic/org/fetch-one/{CollectionKey.OPS_EXPENSE_ACCOUNT.value}"
                    },
                    {
                        "label": "Le chargement des comptables d'un compte",
                        "is_leaf": True,
                        "is_link_deleted": False,
                        "url": "/api/v1/expenses/fetch/expense-account-accountant"
                    },

                    {
                        "label": "Le chargement du formulaire de mise à jour des comptes de dépenses",
                        "is_leaf": True,
                        "is_link_deleted": False,
                        "url": f"/api/v1/generic/org/update-head/{CollectionKey.OPS_EXPENSE_ACCOUNT.value}"
                    },
                    {
                        "label": "Mise à jour des comptes de dépenses",
                        "is_leaf": True,
                        "is_link_deleted": False,
                        "url": f"/api/v1/generic/org/update/{CollectionKey.OPS_EXPENSE_ACCOUNT.value}"
                    },
                    {
                        "label": "Retirer un comptable d'un compte",
                        "is_leaf": True,
                        "is_link_deleted": False,
                        "url": f"/api/v1/generic/hard-delete/{CollectionKey.CFG_EXPENSE_ACCOUNT_ACCOUNTANT.value}"
                    },
                    {
                        "label": "Ajouter un comptable sur un compte",
                        "is_leaf": True,
                        "is_link_deleted": False,
                        "url": "/api/v1/expenses/add/expense-account-accountant"
                    },
                ],

            },
]
