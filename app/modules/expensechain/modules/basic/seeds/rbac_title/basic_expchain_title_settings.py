
 
from app.modules.core.enums.api_consumers import EApiConsumerFlag
from app.modules.core.enums.profiles_enum import ESysProfilSuperUserRoleFlag, ESysProfileFlag
from app.modules.auth.enums.common import ERbacActionFlag
from app.modules.core.models.mapping_keys import CollectionKey


BASIC_EXPCHAIN_TITLE_SETTINGS_DB = [
    {
                "label": "Paramètres",
                "flag": "expense_chains_basic_depense_parametres_flag",
                "is_default": False,
                "children": [
                    {
                        "label": "Les étapes de la chaîne des dépenses",
                        "flag": "expense_chains_basic_depense_parametres_expense_steps_flag",
                        "is_default": False,
                        "children": [],
                        "permissions": [
                            {
                                'flag': "basic_depense_parametres_loading_expense_steps",
                                "label": "Chargement des étapes de la chaîne des dépenses",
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
                                            "flag":EApiConsumerFlag.ANGULAR_TRANSCO_APPS_SAAS_WEB_APP.value,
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
                                        # BASIC ORGANIZATION ACCESS TO EXP CHAIN STEP
                                        {
                                            "flag": "general_expensechain_basic",
                                            "is_link_activated": True,
                                            "is_link_hidden": False,
                                            "is_link_locked": False,
                                            "is_link_deleted": False,
                                        },
                                        {
                                            "flag": "general_expensechain_basic_settings",
                                            "is_link_activated": True,
                                            "is_link_hidden": False,
                                            "is_link_locked": False,
                                            "is_link_deleted": False,
                                        },
                                        {
                                            "flag": "general_expensechain_basic_settings_expense_chain_steps",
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
                                                    "hard_code_flag":"main",
                                                    "rbac_endpoint":"/api/v1/expenses/fetch/basic-expense-chain-steps",
                                                    "is_sudo_action":False,
                                                    "is_sudo_group_action":False,
                                                    "menu_flag":"general_expensechain_basic_settings_expense_chain_steps",
                                                    "is_parent_field_name":False,
                                                },
                                                {
                                                    "hard_code_flag":"initiate_basic_expense_chain_steps_url",
                                                    "rbac_endpoint":"/api/v1/expenses/initiate-basic-expense-chain-steps",
                                                    "is_sudo_action":False,
                                                    "is_sudo_group_action":False,
                                                    "menu_flag":"general_expensechain_basic_settings_expense_chain_steps",
                                                    "is_parent_field_name":False,
                                                },
                                            ],
                                        },

                                    }
                                }
                            },
                            {
                                'flag': "basic_depense_parametres_delete_expense_steps",
                                "label": "Suppression des étapes de la chaîne des dépenses",
                            },
                            {
                                'flag': "basic_depense_parametres_update_expense_steps",
                                "label": "Mise à jour des étapes de la chaîne des dépenses",
                            },
                        ],
                        "endpoints": [
                            {
                                "label": "L'URL d'initialisation des étapes de la chaîne des dépenses",
                                "is_leaf": True,
                                "is_link_deleted": False,
                                "url": "/api/v1/expenses/initiate-basic-expense-chain-steps"
                            },
                            {
                                "label": "L'URL de chargement des étapes de la chaîne des dépenses",
                                "is_leaf": True,
                                "is_link_deleted": False,
                                "url": "/api/v1/expenses/fetch/basic-expense-chain-steps"
                            },
                        ],
                    },
                    {
                        "label": "Les modèles des documents à générer",
                        "flag": "basic_depense_parametres_expense_templates_flag",
                        "is_default": False,
                        "children": [],
                        "permissions": [
                            {
                                'flag': "basic_depense_parametres_expense_loading_templates_flag",
                                "label": "Chargement des templates de la chaîne des dépenses",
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
                                            "flag":EApiConsumerFlag.ANGULAR_TRANSCO_APPS_SAAS_WEB_APP.value,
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
                                        # BASIC ORGANIZATION ACCESS TO EXP CHAIN DOCUMENTS
                                        {
                                            "flag": "general_expensechain_basic",
                                            "is_link_activated": True,
                                            "is_link_hidden": False,
                                            "is_link_locked": False,
                                            "is_link_deleted": False,
                                        },
                                        {
                                            "flag": "general_expensechain_basic_settings",
                                            "is_link_activated": True,
                                            "is_link_hidden": False,
                                            "is_link_locked": False,
                                            "is_link_deleted": False,
                                        },
                                        {
                                            "flag": "general_expensechain_basic_settings_expense_chain_document_template",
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
                                                    "hard_code_flag":"main",
                                                    "rbac_endpoint":f"/api/v1/generic/org/fetch/{CollectionKey.OPS_BASIC_EXPENSE_STEP_TEMPLATE.value}",
                                                    "is_sudo_action":False,
                                                    "is_sudo_group_action":False,
                                                    "menu_flag":"general_expensechain_basic_settings_expense_chain_document_template",
                                                    "is_parent_field_name":False,
                                                }
                                            ],
                                        },

                                    }
                                }
                            },
                            {
                                'flag': "basic_depense_parametres_expense_create_templates_flag",
                                "label": "Création des templates de la chaîne des dépenses",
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
                                            "flag":EApiConsumerFlag.ANGULAR_TRANSCO_APPS_SAAS_WEB_APP.value,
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
                                        # BASIC ORGANIZATION ACCESS TO EXP CHAIN DOCUMENTS
                                        {
                                            "flag": "general_expensechain_basic",
                                            "is_link_activated": True,
                                            "is_link_hidden": False,
                                            "is_link_locked": False,
                                            "is_link_deleted": False,
                                        },
                                        {
                                            "flag": "general_expensechain_basic_settings",
                                            "is_link_activated": True,
                                            "is_link_hidden": False,
                                            "is_link_locked": False,
                                            "is_link_deleted": False,
                                        },
                                        {
                                            "flag": "general_expensechain_basic_settings_expense_chain_document_template",
                                            "is_link_activated": True,
                                            "is_link_hidden": False,
                                            "is_link_locked": False,
                                            "is_link_deleted": False,
                                        },
                                    ],
                                    
                                    "rbac_standalone_actions_obj": {
                                        "action_to_menus": [
                                            {
                                                "menu_flag": "general_expensechain_basic_settings_expense_chain_document_template",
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
                                                    "rbac_endpoint": f"/api/v1/generic/org/add/{CollectionKey.OPS_BASIC_EXPENSE_STEP_TEMPLATE.value}",
                                                    "is_sudo_action": False,
                                                    "is_sudo_group_action": False,
                                                    "menu_flag": "general_expensechain_basic_settings_expense_chain_document_template",
                                                    "is_parent_field_name": False,
                                                    "is_link_deleted": False,
                                                }, 
                                            ],
                                            "create_head_process_url": [ 
                                                {
                                                    "hard_code_flag": "main",
                                                    "rbac_endpoint": f"/api/v1/generic/org/head/{CollectionKey.OPS_BASIC_EXPENSE_STEP_TEMPLATE.value}",
                                                    "is_sudo_action": False,
                                                    "is_sudo_group_action": False,
                                                    "menu_flag": "general_expensechain_basic_settings_expense_chain_document_template",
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
                                'flag': "basic_depense_parametres_expense_delete_templates_flag",
                                "label": "Suppression des templates de la chaîne des dépenses",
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
                                                "flag":EApiConsumerFlag.ANGULAR_TRANSCO_APPS_SAAS_WEB_APP.value,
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
                                            # BASIC ORGANIZATION ACCESS TO EXP CHAIN DOCUMENTS
                                            {
                                                "flag": "general_expensechain_basic",
                                                "is_link_activated": True,
                                                "is_link_hidden": False,
                                                "is_link_locked": False,
                                                "is_link_deleted": False,
                                            },
                                            {
                                                "flag": "general_expensechain_basic_settings",
                                                "is_link_activated": True,
                                                "is_link_hidden": False,
                                                "is_link_locked": False,
                                                "is_link_deleted": False,
                                            },
                                            {
                                                "flag": "general_expensechain_basic_settings_expense_chain_document_template",
                                                "is_link_activated": True,
                                                "is_link_hidden": False,
                                                "is_link_locked": False,
                                                "is_link_deleted": False,
                                            },
                                        ],
                                        
                                    "rbac_standalone_actions_obj": {
                                        "action_to_menus": [
                                            {
                                                "menu_flag": "general_expensechain_basic_settings_expense_chain_document_template",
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
                                                    "rbac_endpoint": f"/api/v1/generic/org/hard-delete/{CollectionKey.OPS_BASIC_EXPENSE_STEP_TEMPLATE.value}",
                                                    "is_sudo_action": False,
                                                    "is_sudo_group_action": False,
                                                    "menu_flag": "general_expensechain_basic_settings_expense_chain_document_template",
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
                                'flag': "basic_depense_parametres_expense_update_templates_flag",
                                "label": "Mise à jour des templates de la chaîne des dépenses",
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
                                            "flag":EApiConsumerFlag.ANGULAR_TRANSCO_APPS_SAAS_WEB_APP.value,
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
                                        {
                                            "flag": "general_expensechain_basic",
                                            "is_link_activated": True,
                                            "is_link_hidden": False,
                                            "is_link_locked": False,
                                            "is_link_deleted": False,
                                        },
                                        {
                                            "flag": "general_expensechain_basic_settings",
                                            "is_link_activated": True,
                                            "is_link_hidden": False,
                                            "is_link_locked": False,
                                            "is_link_deleted": False,
                                        },
                                        {
                                            "flag": "general_expensechain_basic_settings_expense_chain_document_template",
                                            "is_link_activated": True,
                                            "is_link_hidden": False,
                                            "is_link_locked": False,
                                            "is_link_deleted": False,
                                        },
                                    ],
                                    "rbac_standalone_actions_obj": {
                                        "action_to_menus": [
                                            {
                                                "menu_flag": "general_expensechain_basic_settings_expense_chain_document_template",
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
                                                    "rbac_endpoint": f"/api/v1/generic/org/update/{CollectionKey.OPS_BASIC_EXPENSE_STEP_TEMPLATE.value}",
                                                    "is_sudo_action": False,
                                                    "is_sudo_group_action": False,
                                                    "menu_flag": "general_expensechain_basic_settings_expense_chain_document_template",
                                                    "is_parent_field_name": False,
                                                    "is_link_deleted": False,
                                                },
                                                
                                            ],
                                            "update_head_process_url": [
                                                {
                                                    "hard_code_flag": "main",
                                                    "rbac_endpoint": f"/api/v1/generic/org/update-head/{CollectionKey.OPS_BASIC_EXPENSE_STEP_TEMPLATE.value}",
                                                    "is_sudo_action": False,
                                                    "is_sudo_group_action": False,
                                                    "menu_flag": "general_expensechain_basic_settings_expense_chain_document_template",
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
                                "label": "L'URL de chargement des templates de la chaîne des dépenses",
                                "is_leaf": True,
                                "is_link_deleted": False,
                                "url": f"/api/v1/generic/org/fetch/{CollectionKey.OPS_BASIC_EXPENSE_STEP_TEMPLATE.value}"
                            },
                             
                            {
                                "label": "L'URL de chargement du formulaire de création des templates de la chaîne des dépenses",
                                "is_leaf": True,
                                "is_link_deleted": False,
                                "url": f"/api/v1/generic/org/head/{CollectionKey.OPS_BASIC_EXPENSE_STEP_TEMPLATE.value}"
                            },
                            {
                                "label": "L'URL de création des templates de la chaîne des dépenses",
                                "is_leaf": True,
                                "is_link_deleted": False,
                                "url": f"/api/v1/generic/org/add/{CollectionKey.OPS_BASIC_EXPENSE_STEP_TEMPLATE.value}"
                            },
                            {
                                "label": "L'URL de suppression des templates de la chaîne des dépenses",
                                "is_leaf": True,
                                "is_link_deleted": False,
                                "url": f"/api/v1/generic/org/hard-delete/{CollectionKey.OPS_BASIC_EXPENSE_STEP_TEMPLATE.value}"
                            },
                            {
                                "label": "L'URL de mise à jour des templates de la chaîne des dépenses",
                                "is_leaf": True,
                                "is_link_deleted": False,
                                "url": f"/api/v1/generic/org/update/{CollectionKey.OPS_BASIC_EXPENSE_STEP_TEMPLATE.value}"
                            },
                            {
                                "label": "L'URL de chargement du formulaire de mise à jour des templates de la chaîne des dépenses",
                                "is_leaf": True,
                                "is_link_deleted": False,
                                "url": f"/api/v1/generic/org/update-head/{CollectionKey.OPS_BASIC_EXPENSE_STEP_TEMPLATE.value}"
                            },
                        ],
                    },
                ],
                "permissions": [],
                "endpoints": [],
            },
]
