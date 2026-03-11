

from app.modules.auth.enums.common import ERbacActionFlag
from app.modules.core.enums.api_consumers import EApiConsumerFlag
from app.modules.core.enums.profiles_enum import ESysProfilSuperUserRoleFlag, ESysProfileFlag
from app.modules.core.models.mapping_keys import CollectionKey


BASIC_EXPCHAIN_TITLE_DEPENSE_DB = [
    {
                "label": "Dépenses",
                "flag": "expense_chains_basic_depense_flag",
                "is_default": False,
                "children": [
                    {
                        "label": "Saisie des dépenses",
                        "flag": "expense_chains_basic_depense_saisie_flag",
                        "is_default": False,
                        "children": [],
                        "permissions": [
                            {
                                'flag': "can_load_expense_follow_up_expenses",
                                "label": "Peut accéder aux saisie des dépenses",
                                "description_str": "cette permission permet à la personne qui l'a de pouvoir accéder aux saisie des dépenses",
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
                                            "flag": ESysProfilSuperUserRoleFlag.BASIC_EXP_PROFIL_EXPENSE_TYPE_PERSON_ROLE,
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
                                            "flag": "general_expensechain",
                                            "is_link_activated": True,
                                            "is_link_hidden": False,
                                            "is_link_locked": False,
                                            "is_link_deleted": False,
                                        }
                                    ],
                                    "sys_menus_list": [
                                        # SAISIE DEPENSE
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
                                        {
                                            "flag": "general_expensechain_basic_depenses_saisie_depense",
                                            "is_link_activated": True,
                                            "is_link_hidden": False,
                                            "is_link_locked": False,
                                            "is_link_deleted": False,
                                        },

                                        # # PROGRAMMATION
                                        # "general_expensechain_basic_depenses_programmations",

                                        # # PAIEMENTS FINANCIER
                                        # "general_expensechain_basic_depenses_payments",

                                        # # PAIEMENT COMPTABLE
                                        # "general_expensechain_basic_depenses_accountant_payments"
                                    ],
                                    "rbac_standalone_actions_obj": {
                                        "action_to_menus": [],
                                        "action_to_apps": []
                                    },
                                    "rbac_custom_actions_obj": {
                                        "action_to_menus": [
                                            {
                                                "menu_flag": "general_expensechain_basic_depenses_saisie_depense",
                                                "action_flag": ERbacActionFlag.STANDALONE_ACTION.value,
                                                "action_is_standalone": False,
                                                "action_hard_code_flag": 'dynamic_can_access_expense_in_draft_action_flag',
                                                "action_label": "Accès aux dépenses en brouillon"
                                            }
                                        ],
                                        "action_to_apps": []
                                    },
                                    "rbac_collection_meta_data_obj": {
                                        "collection_meta_data_to_menus": {
                                            "fetch_url": [
                                                {
                                                    "hard_code_flag": "main",
                                                    "rbac_endpoint": "/api/v1/expenses/fetch/expenses",
                                                    "is_sudo_action": False,
                                                    "is_sudo_group_action": False,
                                                    "menu_flag": "general_expensechain_basic_depenses_saisie_depense",
                                                    "is_parent_field_name": False,
                                                    "is_link_deleted": False,
                                                },
                                            ],
                                        },

                                    }
                                }
                            },
                            {
                                'flag': "can_update_expense_follow_up_expenses",
                                "label": "Mise à jour de aux dépenses",
                                "description_str": "Mise à jour des dépenses"
                            },
                            {
                                'flag': "can_delete_expense_follow_up_expenses",
                                "label": "Suppression des dépenses",
                                "description_str": "suppression des dépenses"
                            },
                            {
                                'flag': "can_submit_expense_follow_up_expenses",
                                "label": "Peut saisir d'une dépense",
                                "description_str": "Peut soumettre une dépense",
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
                                            "flag": ESysProfilSuperUserRoleFlag.BASIC_EXP_PROFIL_EXPENSE_TYPE_PERSON_ROLE,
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
                                            "flag": "general_expensechain",
                                            "is_link_activated": True,
                                            "is_link_hidden": False,
                                            "is_link_locked": False,
                                            "is_link_deleted": False,
                                        }
                                    ],
                                    "sys_menus_list": [
                                        # SAISIE DEPENSE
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
                                        {
                                            "flag": "general_expensechain_basic_depenses_saisie_depense",
                                            "is_link_activated": True,
                                            "is_link_hidden": False,
                                            "is_link_locked": False,
                                            "is_link_deleted": False,
                                        },

                                        # # PROGRAMMATION
                                        # "general_expensechain_basic_depenses_programmations",

                                        # # PAIEMENTS FINANCIER
                                        # "general_expensechain_basic_depenses_payments",

                                        # # PAIEMENT COMPTABLE
                                        # "general_expensechain_basic_depenses_accountant_payments"
                                    ],
                                    "rbac_standalone_actions_obj": {
                                        "action_to_menus": [
                                            {
                                                "menu_flag": "general_expensechain_basic_depenses_saisie_depense",
                                                "action_flag": ERbacActionFlag.TABLE_ACTION_ADD.value,
                                                "action_is_standalone": True,
                                                "action_hard_code_flag": 'creation_action_flag',
                                                "action_label": 'Créer'
                                            },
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
                                                    "rbac_endpoint": "/api/v1/expenses/add/expenses",
                                                    "is_sudo_action": False,
                                                    "is_sudo_group_action": False,
                                                    "menu_flag": "general_expensechain_basic_depenses_saisie_depense",
                                                    "is_parent_field_name": False,
                                                    "is_link_deleted": False,
                                                },
                                                {
                                                    "hard_code_flag": "upload_expenses_attachment_document_process_url",
                                                    "rbac_endpoint": "/api/v1/expenses/upload-attachment",
                                                    "is_sudo_action": False,
                                                    "is_sudo_group_action": False,
                                                    "menu_flag": "general_expensechain_basic_depenses_saisie_depense",
                                                    "is_parent_field_name": False,
                                                    "is_link_deleted": False,
                                                },
                                            ],
                                            "create_head_process_url": [
                                                {
                                                    "hard_code_flag": "main",
                                                    "rbac_endpoint": "/api/v1/expenses/fetch/expenses-data-process",
                                                    "is_sudo_action": False,
                                                    "is_sudo_group_action": False,
                                                    "menu_flag": "general_expensechain_basic_depenses_saisie_depense",
                                                    "is_parent_field_name": False,
                                                    "is_link_deleted": False,
                                                },
                                            ],
                                            "update_processing_url": [
                                                {
                                                    "hard_code_flag": "submiting_to_programming_process_url",
                                                    "rbac_endpoint": "/api/v1/expenses/submit-to-programming/expenses",
                                                    "is_sudo_action": False,
                                                    "is_sudo_group_action": False,
                                                    "menu_flag": "general_expensechain_basic_depenses_saisie_depense",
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
                                "label": "Le endpoint pour le chargement des dépenses",
                                "is_leaf": True,
                                "is_link_deleted": False,
                                "url": "/api/v1/expenses/fetch/expenses"
                            },
                            {
                                "label": "Url de chargement des comptes liés à un comptable",
                                "is_leaf": True,
                                "is_link_deleted": False,
                                "url": "/api/v1/expenses/fetch/accountant-associated-expense-account"
                            },
                            {
                                "label": "Suppression des dépenses",
                                "is_leaf": True,
                                "is_link_deleted": False,
                                "url": "/api/v1/expenses/delete/expenses"
                            },
                            {
                                "label": "Le chargement des données initiales de créations d'une dépense",
                                "is_leaf": True,
                                "is_link_deleted": False,
                                "url": "/api/v1/expenses/fetch/expenses-data-process"
                            },
                            {
                                "label": "L'url de création d'une dépense",
                                "is_leaf": True,
                                "is_link_deleted": False,
                                "url": "/api/v1/expenses/add/expenses"
                            },
                            {
                                "label": "Soumettre une dépense au paiement",
                                "is_leaf": True,
                                "is_link_deleted": False,
                                "url": "/api/v1/expenses/submit-to-payment/expenses"
                            },
                            {
                                "label": "Soumettre une dépense à la programmation",
                                "is_leaf": True,
                                "is_link_deleted": False,
                                "url": "/api/v1/expenses/submit-to-programming/expenses"
                            },
                            {
                                "label": "Téléversement des soubassemenents d'une dépense",
                                "is_leaf": True,
                                "is_link_deleted": False,
                                "url": "/api/v1/expenses/upload-attachment"
                            },
                            {
                                "label": "L'url pour l'aperçu d'une dépense pour une organisation",
                                "is_leaf": True,
                                "is_link_deleted": False,
                                "url": f"/api/v1/generic/org/data-overview/{CollectionKey.OPS_EXPENSE_OPERATION.value}"
                            },
                            {
                                "label": "Chargement d'une dépense",
                                "is_leaf": True,
                                "is_link_deleted": False,
                                "url": f"/api/v1/generic/org/fetch-one/{CollectionKey.OPS_EXPENSE_OPERATION.value}"
                            },
                        ],

                    },
                    {
                        "label": "Programmation",
                        "flag": "expense_chains_basic_programmation_flag",
                        "is_default": False,
                        "children": [],
                        "permissions": [
                            {
                                'flag': "can_load_expense_follow_up_budget_allocations",
                                "label": "Peut accéder aux programmations d'une dépense",
                                "description_str": "cette permission permet à la personne qui l'a de pouvoir d'accéder aux programmations",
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
                                        # SAISIE DEPENSE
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

                                        # PROGRAMMATION
                                        {
                                            "flag": "general_expensechain_basic_depenses_programmations",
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
                                                    "rbac_endpoint": "/api/v1/expenses/fetch/expenses",
                                                    "is_sudo_action": False,
                                                    "is_sudo_group_action": False,
                                                    "menu_flag": "general_expensechain_basic_depenses_programmations",
                                                    "is_parent_field_name": False,
                                                    "is_link_deleted": False,
                                                },
                                            ],
                                        },

                                    }
                                }
                            },
                            {
                                'flag': "can_update_expense_follow_up_budget_allocations",
                                "label": "Mise à jour des programmations d'une dépense",
                                "description_str": "cette permission permet à la personne qui l'a de pouvoir de Mise à jour des programmations"
                            },
                            {
                                'flag': "can_classify_expense_follow_up_budget_allocations",
                                "label": "Peut classifier les dépenses",
                                "description_str": "cette permission permet à la personne qui l'a de pouvoir de classifier les dépenses"
                            },
                            {
                                'flag': "can_submit_expense_follow_up_budget_allocations_to_payment",
                                "label": "Peut soumettre les dépenses au paiememt",
                                "description_str": "cette permission permet à la personne qui l'a de pouvoir de soumettre les dépenses au paiement",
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
                                        # SAISIE DEPENSE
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
                                        # "general_expensechain_basic_depenses_saisie_depense",

                                        # # PROGRAMMATION
                                        {
                                            "flag": "general_expensechain_basic_depenses_programmations",
                                            "is_link_activated": True,
                                            "is_link_hidden": False,
                                            "is_link_locked": False,
                                            "is_link_deleted": False,
                                        },

                                        # # PAIEMENTS FINANCIER
                                        # "general_expensechain_basic_depenses_payments",

                                        # # PAIEMENT COMPTABLE
                                        # "general_expensechain_basic_depenses_accountant_payments"
                                    ],
                                    "rbac_standalone_actions_obj": {
                                        "action_to_menus": [],
                                        "action_to_apps": []
                                    },
                                    "rbac_custom_actions_obj": {
                                        "action_to_menus": [
                                            {
                                                "menu_flag": "general_expensechain_basic_depenses_programmations",
                                                "action_flag": ERbacActionFlag.TABLE_ACTION_UPDATE.value,
                                                "action_is_standalone": True,
                                                "action_hard_code_flag": 'table_action_submit_to_payment_flag',
                                                "action_label": 'Soumettre une dépense au paiement'
                                            },
                                        ],
                                        "action_to_apps": []
                                    },
                                    "rbac_collection_meta_data_obj": {
                                        "collection_meta_data_to_menus": {
                                            "update_processing_url": [
                                                {
                                                    "hard_code_flag": "submiting_expense_to_payment_process_url",
                                                    "rbac_endpoint": "/api/v1/expenses/submit-to-payment/expenses",
                                                    "is_sudo_action": False,
                                                    "is_sudo_group_action": False,
                                                    "menu_flag": "general_expensechain_basic_depenses_programmations",
                                                    "is_parent_field_name": False,
                                                    "is_link_deleted": False,
                                                },
                                            ],
                                        },

                                    }
                                }

                            },
                            {
                                'flag': "can_delete_expense_follow_up_budget_allocations",
                                "label": "Suppression des programmations d'une dépense",
                                "description_str": "cette permission permet à la personne qui l'a de pouvoir de suppression des programmations"
                            },

                        ],
                        "endpoints": [
                            {
                                "label": "Mise à jour des certains éléments de la dépense",
                                "is_leaf": True,
                                "is_link_deleted": False,
                                "url": f"/api/v1/generic/org/patch/{CollectionKey.OPS_EXPENSE_OPERATION.value}"
                            },
                            {
                                "label": "L'URL d'affectation d'un compte à une dépense",
                                "is_leaf": True,
                                "is_link_deleted": False,
                                "url": "/api/v1/expenses/associate-expense-account/expenses"
                            },
                        ],

                    },
                    {
                        "label": "Paiement",
                        "flag": "expense_chains_basic_payment_flag",
                        "is_default": False,
                        "children": [],
                        "permissions": [
                            {
                                'flag': "can_load_expense_follow_up_payments",
                                "label": "Peut accéder aux paiements d'une dépense",
                                "description_str": "cette permission permet à la personne qui l'a de pouvoir d'accéder aux paiements",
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
                                        # SAISIE DEPENSE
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

                                        # PROGRAMMATION
                                        # "general_expensechain_basic_depenses_programmations",

                                        # PAIEMENTS FINANCIER
                                        {
                                            "flag": "general_expensechain_basic_depenses_payments",
                                            "is_link_activated": True,
                                            "is_link_hidden": False,
                                            "is_link_locked": False,
                                            "is_link_deleted": False,
                                        },

                                        # # PAIEMENT COMPTABLE
                                        # "general_expensechain_basic_depenses_accountant_payments"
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
                                                    "rbac_endpoint": "/api/v1/expenses/fetch/expenses",
                                                    "is_sudo_action": False,
                                                    "is_sudo_group_action": False,
                                                    "menu_flag": "general_expensechain_basic_depenses_payments",
                                                    "is_parent_field_name": False,
                                                    "is_link_deleted": False,
                                                },
                                            ],
                                        },

                                    }
                                }


                            },
                            {
                                'flag': "can_update_expense_follow_up_payments",
                                "label": "Payer une dépense",
                                "description_str": "cette permission permet à la personne qui l'a de pouvoir de payer une dépense",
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
                                        # SAISIE DEPENSE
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
                                        # "general_expensechain_basic_depenses_saisie_depense",

                                        # # PROGRAMMATION
                                        # "general_expensechain_basic_depenses_programmations",

                                        # # PAIEMENTS FINANCIER
                                        {
                                            "flag": "general_expensechain_basic_depenses_payments",
                                            "is_link_activated": True,
                                            "is_link_hidden": False,
                                            "is_link_locked": False,
                                            "is_link_deleted": False,
                                        },

                                        # # PAIEMENT COMPTABLE
                                        # "general_expensechain_basic_depenses_accountant_payments"
                                    ],
                                    "rbac_standalone_actions_obj": {
                                        "action_to_menus": [],
                                        "action_to_apps": []
                                    },
                                    "rbac_custom_actions_obj": {
                                        "action_to_menus": [
                                            {
                                                "menu_flag": "general_expensechain_basic_depenses_payments",
                                                "action_flag": ERbacActionFlag.TABLE_ACTION_UPDATE.value,
                                                "action_is_standalone": True,
                                                "action_hard_code_flag": 'table_action_payment_validation_flag',
                                                "action_label": 'Payer une dépense par un financier'
                                            },
                                        ],
                                        "action_to_apps": []
                                    },
                                    "rbac_collection_meta_data_obj": {
                                        "collection_meta_data_to_menus": {
                                            "create_processing_url": [
                                                {
                                                    "hard_code_flag": "submiting_expense_transaction_process_url",
                                                    "rbac_endpoint": "/api/v1/expenses/submit-transaction/expenses",
                                                    "is_sudo_action": False,
                                                    "is_sudo_group_action": False,
                                                    "menu_flag": "general_expensechain_basic_depenses_payments",
                                                    "is_parent_field_name": False,
                                                    "is_link_deleted": False,
                                                },
                                            ],
                                            "fetch_url": [
                                                {
                                                    "hard_code_flag": "fetch_expense_account_url",
                                                    "rbac_endpoint": f"/api/v1/generic/org/fetch/{CollectionKey.OPS_EXPENSE_ACCOUNT.value}",
                                                    "is_sudo_action": False,
                                                    "is_sudo_group_action": False,
                                                    "menu_flag": "general_expensechain_basic_depenses_payments",
                                                    "is_parent_field_name": False,
                                                    "is_link_deleted": False,
                                                },
                                            ],
                                            "fetch_one_info_url": [
                                                {
                                                    "hard_code_flag": "fetch_one_expense_operation_info_url",
                                                    "rbac_endpoint": f"/api/v1/generic/org/fetch-one/{CollectionKey.OPS_EXPENSE_OPERATION.value}",
                                                    "is_sudo_action": False,
                                                    "is_sudo_group_action": False,
                                                    "menu_flag": "general_expensechain_basic_depenses_payments",
                                                    "is_parent_field_name": False,
                                                    "is_link_deleted": False,
                                                },
                                            ],
                                            "update_processing_url": [
                                                {
                                                    "hard_code_flag": "submiting_expense_to_paid_process_url",
                                                    "rbac_endpoint": "/api/v1/expenses/terminate-payment-process/expenses",
                                                    "is_sudo_action": False,
                                                    "is_sudo_group_action": False,
                                                    "menu_flag": "general_expensechain_basic_depenses_payments",
                                                    "is_parent_field_name": False,
                                                    "is_link_deleted": False,
                                                },
                                                {
                                                    "hard_code_flag": "submiting_expense_operation_to_accountant_process_url",
                                                    "rbac_endpoint": "/api/v1/expenses/submit-to-accountant-payment/expenses",
                                                    "is_sudo_action": False,
                                                    "is_sudo_group_action": False,
                                                    "menu_flag": "general_expensechain_basic_depenses_payments",
                                                    "is_parent_field_name": False,
                                                    "is_link_deleted": False,
                                                },
                                            ],
                                        },

                                    }
                                }

                            },
                            {
                                'flag': "can_associate_account_to_expense_follow_up_payments",
                                "label": "Peut affecter un compte à une dépense",
                                "description_str": "cette permission permet à la personne qui l'a de pouvoir de payer une dépense",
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
                                        # SAISIE DEPENSE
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
                                        # "general_expensechain_basic_depenses_saisie_depense",

                                        # # PROGRAMMATION
                                        # "general_expensechain_basic_depenses_programmations",

                                        # # PAIEMENTS FINANCIER
                                        {
                                            "flag": "general_expensechain_basic_depenses_payments",
                                            "is_link_activated": True,
                                            "is_link_hidden": False,
                                            "is_link_locked": False,
                                            "is_link_deleted": False,
                                        },

                                        # # PAIEMENT COMPTABLE
                                        # "general_expensechain_basic_depenses_accountant_payments"
                                    ],
                                    "rbac_standalone_actions_obj": {
                                        "action_to_menus": [],
                                        "action_to_apps": []
                                    },
                                    "rbac_custom_actions_obj": {
                                        "action_to_menus": [
                                            {
                                                "menu_flag": "general_expensechain_basic_depenses_payments",
                                                "action_flag": ERbacActionFlag.TABLE_ACTION_UPDATE.value,
                                                "action_is_standalone": True,
                                                "action_hard_code_flag": 'table_action_account_affectation_flag',
                                                "action_label": 'Associer un compte à une dépense'
                                            },
                                        ],
                                        "action_to_apps": []
                                    },
                                    "rbac_collection_meta_data_obj": {
                                        "collection_meta_data_to_menus": {
                                            "patch_processing_url": [
                                                {
                                                    "hard_code_flag": "associate_expense_account_to_expense_operation_url",
                                                    "rbac_endpoint": "/api/v1/expenses/associate-expense-account/expenses",
                                                    "is_sudo_action": False,
                                                    "is_sudo_group_action": False,
                                                    "menu_flag": "general_expensechain_basic_depenses_payments",
                                                    "is_parent_field_name": False,
                                                    "is_link_deleted": False,
                                                },

                                            ],
                                        },

                                    }
                                }
                            },
                            {
                                'flag': "can_delete_expense_follow_up_payments",
                                "label": "Suppression des paiements d'une dépense",
                                "description_str": "cette permission permet à la personne qui l'a de pouvoir de suppression des paiements"
                            },

                        ],
                        "endpoints": [
                            {
                                "label": "Paiements des dépenses par un financier",
                                "is_leaf": True,
                                "is_link_deleted": False,
                                "url": "/api/v1/expenses/terminate-payment-process/expenses"
                            },
                            {
                                "label": "Envoie d'une dépense pour paiement par voie comptable",
                                "is_leaf": True,
                                "is_link_deleted": False,
                                "url": "/api/v1/expenses/submit-to-accountant-payment/expenses"
                            },
                            {
                                "label": "Soumettre une transaction d'une dépense",
                                "is_leaf": True,
                                "is_link_deleted": False,
                                "url": "/api/v1/expenses/submit-transaction/expenses"
                            },

                        ],
                    },
                    {
                        "label": "Paiement par voie comptable",
                        "flag": "expense_chains_basic_accountant_payment_flag",
                        "is_default": False,
                        "children": [],
                        "permissions": [
                            {
                                'flag': "can_load_expense_follow_up_accountant_payments",
                                "label": "Peut accéder aux paiements d'une dépense par voie comptable",
                                "description_str": "cette permission permet à la personne qui l'a de pouvoir d'accéder aux paiements par voie comptable",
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
                                            "flag": "general_expensechain",
                                            "is_link_activated": True,
                                            "is_link_hidden": False,
                                            "is_link_locked": False,
                                            "is_link_deleted": False,
                                        }
                                    ],
                                    "sys_menus_list": [
                                        # SAISIE DEPENSE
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

                                        # # PAIEMENT COMPTABLE
                                        {
                                            "flag": "general_expensechain_basic_depenses_accountant_payments",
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
                                            "create_processing_url": [
                                                {
                                                    "hard_code_flag": "submiting_expense_transaction_process_url",
                                                    "rbac_endpoint": "/api/v1/expenses/submit-transaction/expenses",
                                                    "is_sudo_action": False,
                                                    "is_sudo_group_action": False,
                                                    "menu_flag": "general_expensechain_basic_depenses_accountant_payments",
                                                    "is_parent_field_name": False,
                                                    "is_link_deleted": False,
                                                },
                                            ],
                                            "fetch_url": [
                                                {
                                                    "hard_code_flag": "main",
                                                    "rbac_endpoint": "/api/v1/expenses/fetch/expenses",
                                                    "is_sudo_action": False,
                                                    "is_sudo_group_action": False,
                                                    "menu_flag": "general_expensechain_basic_depenses_accountant_payments",
                                                    "is_parent_field_name": False,
                                                    "is_link_deleted": False,
                                                },
                                                {
                                                    "hard_code_flag": "fetch_accountant_associated_expense_account_url",
                                                    "rbac_endpoint": "/api/v1/expenses/fetch/accountant-associated-expense-account",
                                                    "is_sudo_action": False,
                                                    "is_sudo_group_action": False,
                                                    "menu_flag": "general_expensechain_basic_depenses_accountant_payments",
                                                    "is_parent_field_name": False,
                                                    "is_link_deleted": False,
                                                },
                                            ],
                                        },

                                    }
                                }

                            },
                            {
                                'flag': "can_update_expense_follow_up_accountant_payments",
                                "label": "Payer une dépense par voie comptable",
                                "description_str": "cette permission permet à la personne qui l'a de pouvoir de payer une dépense par voie comptable",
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
                                            "flag": "general_expensechain",
                                            "is_link_activated": True,
                                            "is_link_hidden": False,
                                            "is_link_locked": False,
                                            "is_link_deleted": False,
                                        }
                                    ],
                                    "sys_menus_list": [
                                        # SAISIE DEPENSE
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

                                        # # PAIEMENT COMPTABLE
                                        {
                                            "flag": "general_expensechain_basic_depenses_accountant_payments",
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
                                                "menu_flag": "general_expensechain_basic_depenses_accountant_payments",
                                                "action_flag": ERbacActionFlag.TABLE_ACTION_UPDATE.value,
                                                "action_is_standalone": True,
                                                "action_hard_code_flag": 'table_action_payment_by_accountant_validation_flag',
                                                "action_label": 'Payer une dépense par voie comptable',
                                            },
                                        ],
                                        "action_to_apps": []
                                    },
                                    "rbac_collection_meta_data_obj": {
                                        "collection_meta_data_to_menus": {
                                            "fetch_url": [
                                                {
                                                    "hard_code_flag": "fetch_expense_account_url",
                                                    "rbac_endpoint": f"/api/v1/generic/org/fetch/{CollectionKey.OPS_EXPENSE_ACCOUNT.value}",
                                                    "is_sudo_action": False,
                                                    "is_sudo_group_action": False,
                                                    "menu_flag": "general_expensechain_basic_depenses_accountant_payments",
                                                    "is_parent_field_name": False,
                                                    "is_link_deleted": False,
                                                },
                                            ],
                                            "fetch_one_info_url": [
                                                {
                                                    "hard_code_flag": "fetch_one_expense_operation_info_url",
                                                    "rbac_endpoint": f"/api/v1/generic/org/fetch-one/{CollectionKey.OPS_EXPENSE_OPERATION.value}",
                                                    "is_sudo_action": False,
                                                    "is_sudo_group_action": False,
                                                    "menu_flag": "general_expensechain_basic_depenses_accountant_payments",
                                                    "is_parent_field_name": False,
                                                    "is_link_deleted": False,
                                                },
                                            ],
                                            "update_processing_url": [
                                                {
                                                    "hard_code_flag": "submiting_expense_to_paid_process_url",
                                                    "rbac_endpoint": "/api/v1/expenses/terminate-payment-process/expenses",
                                                    "is_sudo_action": False,
                                                    "is_sudo_group_action": False,
                                                    "menu_flag": "general_expensechain_basic_depenses_accountant_payments",
                                                    "is_parent_field_name": False,
                                                    "is_link_deleted": False,
                                                },
                                            ],
                                        },

                                    }
                                }

                            },
                            {
                                'flag': "can_delete_expense_follow_up_accountant_payments",
                                "label": "Suppression des paiements d'une dépense par voie comptable",
                                "description_str": "cette permission permet à la personne qui l'a de pouvoir de suppression des paiements par voie comptable"
                            },

                        ],
                        "endpoints": [


                        ],
                    },
                    {
                        "label": "Rapports",
                        "flag": "expense_chains_basic_reports_flag",
                        "is_default": False,
                        "children": [],
                        "permissions": [
                            {
                                'flag': "can_load_expense_follow_up_reports",
                                "label": "Peut accéder aux rapports",
                                "description_str": "cette permission permet à la personne qui l'a de pouvoir d'accéder aux rapports"
                            },
                            {
                                'flag': "can_download_expense_follow_up_reports",
                                "label": "Téléchargement des rapports",
                                "description_str": "cette permission permet à la personne qui l'a de pouvoir de télécharger les rapports"
                            },

                        ],
                        "endpoints": [


                        ],
                    },
                    {
                        "label": "Verificateurs des dépenses",
                        "flag": "expense_chains_basic_verificateurs_des_depenses_flag",
                        "is_default": False,
                        "children": [],
                        "permissions": [
                            {
                                'flag': "can_load_expense_follow_up_verificators",
                                "label": "Peut accéder à la liste des vérificateurs des dépenses",
                                "description_str": "cette permission permet à la personne qui l'a de pouvoir accéder à la liste des vérificateurs",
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
                                        }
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
                                        # SAISIE DEPENSE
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

                                        # # VERIFICATEURS
                                        {
                                            "flag": "general_expensechain_basic_depenses_verificateurs",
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
                                                    "rbac_endpoint": "/api/v1/expenses/fetch/expense-verificators",
                                                    "is_sudo_action": False,
                                                    "is_sudo_group_action": False,
                                                    "menu_flag": "general_expensechain_basic_depenses_verificateurs",
                                                    "is_parent_field_name": False,
                                                    "is_link_deleted": False,
                                                }
                                            ],
                                        },

                                    }
                                }

                            },
                            {
                                'flag': "can_remove_expense_follow_up_verificators",
                                "label": "Retirer un vérificateur des dépenses",
                                "description_str": "cette permission permet à la personne qui l'a de pouvoir de retirer un vérificateur",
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
                                        }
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
                                        # SAISIE DEPENSE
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

                                        # # VERIFICATEURS
                                        {
                                            "flag": "general_expensechain_basic_depenses_verificateurs",
                                            "is_link_activated": True,
                                            "is_link_hidden": False,
                                            "is_link_locked": False,
                                            "is_link_deleted": False,
                                        },
                                    ],
                                    "rbac_standalone_actions_obj": {
                                        "action_to_menus": [
                                            {
                                                "menu_flag": "general_expensechain_basic_depenses_verificateurs",
                                                "action_flag": ERbacActionFlag.TABLE_ACTION_DELETE.value,
                                                "action_hard_code_flag": 'table_action_delete_flag',
                                                "action_is_standalone": True,
                                                "action_label": 'Supprimer',
                                                "is_link_deleted": False,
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
                                'flag': "can_add_expense_follow_up_verificators",
                                "label": "Ajouter un vérificateur des dépenses",
                                "description_str": "Cette permission permet à la personne qui l'a de pouvoir ajouter un vérificateur des dépenses",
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
                                        }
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
                                        # SAISIE DEPENSE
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

                                        # # VERIFICATEURS
                                        {
                                            "flag": "general_expensechain_basic_depenses_verificateurs",
                                            "is_link_activated": True,
                                            "is_link_hidden": False,
                                            "is_link_locked": False,
                                            "is_link_deleted": False,
                                        },
                                    ],
                                    "rbac_standalone_actions_obj": {
                                        "action_to_menus": [
                                            {
                                                "menu_flag": "general_expensechain_basic_depenses_verificateurs",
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
                                                    "menu_flag": "general_expensechain_basic_depenses_verificateurs",
                                                    "is_parent_field_name": False,
                                                    "is_link_deleted": False,
                                                },
                                            ],
                                            "create_processing_url": [
                                                {
                                                    "hard_code_flag": "main",
                                                    "rbac_endpoint": "/api/v1/expenses/add/expense-verificators",
                                                    "is_sudo_action": False,
                                                    "is_sudo_group_action": False,
                                                    "menu_flag": "general_expensechain_basic_depenses_verificateurs",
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
                                "label": "L'URL pour le chargement des vérificateurs de dépenses",
                                "is_leaf": True,
                                "is_link_deleted": False,
                                "url": "/api/v1/expenses/fetch/expense-verificators"
                            },
                            {
                                "label": "L'URL pour l'ajout des vérificateurs de dépenses",
                                "is_leaf": True,
                                "is_link_deleted": False,
                                "url": "/api/v1/expenses/add/expense-verificators"
                            },
                             {
                                "label": "Chargement d'une dépense",
                                "is_leaf": True,
                                "is_link_deleted": False,
                                "url": f"/api/v1/generic/org/hard-delete/{CollectionKey.OPS_EXPENSE_VERIFICATOR.value}"
                            },
                        ],

                    },
                ],
                "permissions": [


                ],
                "endpoints": [

                ],

            },
]
