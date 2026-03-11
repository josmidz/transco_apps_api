

from app.modules.auth.enums.common import ERbacActionFlag
from app.modules.core.enums.api_consumers import EApiConsumerFlag
from app.modules.core.enums.profiles_enum import ESysProfilSuperUserRoleFlag, ESysProfileFlag
from app.modules.core.models.mapping_keys import CollectionKey

PARAMETRE_BANK_CONFIG_PERMISSION_RBAC_TITLE_DB = [
    {
        'flag': "settings_loading_bank_config",
        "label": "Chargement des banques pour une configuration",
        "core_seeds": {
            "restricted_profil_list": [
                {
                    "flag": ESysProfileFlag.SYSTEM_PROFIL.value,
                    "is_link_activated": True,
                    "is_link_hidden": False,
                    "is_link_locked": False,
                    "is_link_deleted": False,
                }, 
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
                    "flag": "apps_settings_organization_banks_configs",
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
                            "hard_code_flag": "fetch_available_entities_url",
                            "rbac_endpoint": f"/api/v1/generic/fetch/{CollectionKey.REF_ENTITY.value}",
                            "is_sudo_action": False,
                            "is_sudo_group_action": False,
                            "menu_flag": "apps_settings_organization_banks_configs",
                            "is_parent_field_name": False,
                            "is_link_deleted": False,
                        }, 
                        {
                            "hard_code_flag": "main",
                            "rbac_endpoint": "/api/v1/system-config/get-config-bank",
                            "is_sudo_action": False,
                            "is_sudo_group_action": False,
                            "menu_flag": "apps_settings_organization_banks_configs",
                            "is_parent_field_name": False,
                            "is_link_deleted": False,
                        }, 
                    ],
                    "fetch_one_info_url": [
                        {
                            "hard_code_flag": "fetch_one_bank_info_for_config_url",
                            "rbac_endpoint": "/api/v1/system-config/get-one-config-bank",
                            "is_sudo_action": False,
                            "is_sudo_group_action": False,
                            "menu_flag": "apps_settings_organization_banks_configs",
                            "is_parent_field_name": False,
                            "is_link_deleted": False,
                        },  
                    ],
                },

            }
        }

    },
    {
        'flag': "settings_deleting_bank_config",
        "label": "Suppression d'une banque pour une configuration",
        "core_seeds": {
            "restricted_profil_list": [
                {
                    "flag": ESysProfileFlag.SYSTEM_PROFIL.value,
                    "is_link_activated": True,
                    "is_link_hidden": False,
                    "is_link_locked": False,
                    "is_link_deleted": False,
                }, 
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
                    "flag": "apps_settings_organization_banks_configs",
                    "is_link_activated": True,
                    "is_link_hidden": False,
                    "is_link_locked": False,
                    "is_link_deleted": False,
                }, 
            ],
            "rbac_standalone_actions_obj": {
                "action_to_menus": [
                    {
                        "menu_flag": "apps_settings_organization_banks_configs",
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
                            "rbac_endpoint": f"/api/v1/generic/hard-delete/{CollectionKey.REF_BANK.value}",
                            "is_sudo_action": True,
                            "is_sudo_group_action": True,
                            "menu_flag": "apps_settings_organization_banks_configs",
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
        'flag': "settings_creating_bank_config",
        "label": "Création d'une banque pour une configuration",
        "core_seeds": {
            "restricted_profil_list": [
                {
                    "flag": ESysProfileFlag.SYSTEM_PROFIL.value,
                    "is_link_activated": True,
                    "is_link_hidden": False,
                    "is_link_locked": False,
                    "is_link_deleted": False,
                }, 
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
                }, 
            ],
            "sys_menus_list": [
                {
                    "flag": "apps_settings_organization_banks_configs",
                    "is_link_activated": True,
                    "is_link_hidden": False,
                    "is_link_locked": False,
                    "is_link_deleted": False,
                }, 
            ],
            "rbac_standalone_actions_obj": {
                "action_to_menus": [
                    {
                        "menu_flag": "apps_settings_organization_banks_configs",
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
                            "rbac_endpoint": f"/api/v1/generic/add/{CollectionKey.REF_BANK.value}",
                            "is_sudo_action": True,
                            "is_sudo_group_action": False,
                            "menu_flag": "apps_settings_organization_banks_configs",
                            "is_parent_field_name": False,
                            "is_link_deleted": False,
                        }, 
                    ],
                    "create_head_process_url": [
                        {
                            "hard_code_flag": "main",
                            "rbac_endpoint": f"/api/v1/generic/head/{CollectionKey.REF_BANK.value}",
                            "is_sudo_action": False,
                            "is_sudo_group_action": False,
                            "menu_flag": "apps_settings_organization_banks_configs",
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
        'flag': "settings_update_bank_config",
        "label": "Mise à jour des banques",
        "core_seeds": {
            "restricted_profil_list": [
                {
                    "flag": ESysProfileFlag.SYSTEM_PROFIL.value,
                    "is_link_activated": True,
                    "is_link_hidden": False,
                    "is_link_locked": False,
                    "is_link_deleted": False,
                }, 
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
                    "flag": "apps_settings_organization_banks_configs",
                    "is_link_activated": True,
                    "is_link_hidden": False,
                    "is_link_locked": False,
                    "is_link_deleted": False,
                }, 
            ],
            "rbac_standalone_actions_obj": {
                "action_to_menus": [
                    {
                        "menu_flag": "apps_settings_organization_banks_configs",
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

                    # CAN DELETE ENTITY AVALABILITY OF THE BACK
                    "delete_processing_url": [
                        {
                            "hard_code_flag": "delete_entity_available_process_url",
                            "rbac_endpoint": f"/api/v1/generic/hard-delete/{CollectionKey.CFG_ENTITY_AVAILABILITY.value}",
                            "is_sudo_action": True,
                            "is_sudo_group_action": False,
                            "menu_flag": "apps_settings_organization_banks_configs",
                            "is_parent_field_name": False,
                            "is_link_deleted": False,
                        }, 
                    ],
                    # END CAN DELETE ENTITY AVALABILITY OF THE BACK

                    # CAN CREATE ENTITY AVALABILITY OF THE BACK
                    "create_processing_url": [
                        {
                            "hard_code_flag": "create_entity_available_process_url",
                            "rbac_endpoint": f"/api/v1/generic/add/{CollectionKey.CFG_ENTITY_AVAILABILITY.value}",
                            "is_sudo_action": True,
                            "is_sudo_group_action": False,
                            "menu_flag": "apps_settings_organization_banks_configs",
                            "is_parent_field_name": False,
                            "is_link_deleted": False,
                        }, 
                    ],
                    "create_head_process_url": [
                        {
                            "hard_code_flag": "create_entity_available_head_process_url",
                            "rbac_endpoint": f"/api/v1/generic/head/{CollectionKey.CFG_ENTITY_AVAILABILITY.value}",
                            "is_sudo_action": False,
                            "is_sudo_group_action": False,
                            "menu_flag": "apps_settings_organization_banks_configs",
                            "is_parent_field_name": False,
                            "is_link_deleted": False,
                        }, 
                    ],
                    # END CAN CREATE ENTITY AVALABILITY OF THE BACK
                    "update_processing_url": [
                        {
                            "hard_code_flag": "main",
                            "rbac_endpoint": f"/api/v1/generic/update/{CollectionKey.REF_BANK.value}",
                            "is_sudo_action": False,
                            "is_sudo_group_action": False,
                            "menu_flag": "apps_settings_organization_banks_configs",
                            "is_parent_field_name": False,
                            "is_link_deleted": False,
                        }, 
                    ],
                    "update_head_process_url": [
                        {
                            "hard_code_flag": "main",
                            "rbac_endpoint": f"/api/v1/generic/update-head/{CollectionKey.REF_BANK.value}",
                            "is_sudo_action": False,
                            "is_sudo_group_action": False,
                            "menu_flag": "apps_settings_organization_banks_configs",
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

]
