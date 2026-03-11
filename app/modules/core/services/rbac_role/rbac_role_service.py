

from bson import ObjectId
from app.modules.core.models.field_translation_keys import DEFAULT_LANGUAGE
from app.modules.core.services.generic.generic_services import OutputDataType
from app.modules.core.services.generic.generic_services import CollectionKey
from app.modules.core.enums.profiles_enum import ESysProfileFlag
from app.modules.core.enums.api_consumers import EApiConsumerFlag
from app.modules.core.enums.access_level import EAccessFlag
from app.modules.core.utils.helpers.line_helper import format_exception
from app.modules.core.services.debug.debug_service import DebugService

class RbacRoleService():
    """
    Service for handling rbac roles.

    This service implements a hybrid search strategy:
    1. Use MongoDB to filter by non-encrypted fields
    2. Fetch the filtered results and apply in-memory filtering for encrypted fields
    """

    def __init__(self, accept_language: str = DEFAULT_LANGUAGE):
        from app.modules.core.services.generic.generic_services import GenericService
        from app.modules.core.services.debug.debug_service import DebugService
        self.accept_language = accept_language
        self.generic_service = GenericService(accept_language)
        self.debug_service = DebugService(accept_language)

    # TODO:: IMPLEMENT a method with sys_organization_id,rbac_permission_id as param, to return true/false if organizatin has access to that permission based on his profil

    async def organization_has_permission(self, sys_organization_id: str, rbac_permission_id: str) -> bool:
        """
        Check if an organization has access to a specific RBAC permission based on its profile.

        Flow:
        1. Fetch the organization to get its rbac_profile_id
        2. Check if a RBAC_RESTRICTED_PROFIL record exists linking that profile to the permission

        Args:
            sys_organization_id: The ID of the organization to check
            rbac_permission_id: The ID of the RBAC permission to verify access for

        Returns:
            True if the organization's profile has access to the permission, False otherwise
        """
        try:
            # Step 1: Fetch the organization to get its profile ID
            organization = await self.generic_service.fetch_one_from_collection(
                collection_key=CollectionKey.SYS_ORGANIZATION,
                output_data_type=OutputDataType.DEFAULT,
                accept_language=self.accept_language,
                query={
                    "filter___id": str(sys_organization_id),
                }
            )

            if not organization:
                self.debug_service.app_debug_print(
                    f"\n[organization_has_permission] Organization not found: {sys_organization_id}\n", True
                )
                return False

            rbac_profile_id = organization.get('rbac_profile_id')
            if not rbac_profile_id:
                self.debug_service.app_debug_print(
                    f"\n[organization_has_permission] Organization {sys_organization_id} has no rbac_profile_id\n", True
                )
                return False

            # Step 2: Check if a restricted profil record exists for this profile + permission
            restricted_profil_item = await self.generic_service.fetch_one_from_collection(
                collection_key=CollectionKey.RBAC_RESTRICTED_PROFIL,
                output_data_type=OutputDataType.DEFAULT,
                accept_language=self.accept_language,
                query={
                    "filter__targeted_id": str(rbac_permission_id),
                    "filter__rbac_profile_id": str(rbac_profile_id),
                }
            )

            has_access = restricted_profil_item is not None
            self.debug_service.app_debug_print(
                f"\n[organization_has_permission] org={sys_organization_id} permission={rbac_permission_id} profile={rbac_profile_id} -> {has_access}\n", False
            )
            return has_access

        except Exception as e:
            format_error = format_exception("Error in organization_has_permission", e)
            self.debug_service.app_debug_print(f"\n[organization_has_permission] {format_error}\n", True)
            return False

    async def get_sudo_permissions_and_endpoints(self, sys_organization_id: str = None, rbac_profile_id: str = None) -> dict:
        """
        Return all permissions and endpoints where any sudo/validation flag is true,
        scoped to the organization's profile access.

        Uses a MongoDB aggregation pipeline starting from RBAC_RESTRICTED_PROFIL:
        1. Validate rbac_profile_id and sys_organization_id exist
        2. Match restricted profil records for the given profile
        3. $lookup RBAC_PERMISSION (join on targeted_id → _id)
        4. Filter where any sudo flag is true on the permission
        5. $lookup RBAC_PERMISSION_TARGET (join on permission._id → rbac_permission_id)
        6. $lookup RBAC_ENDPOINT (join on permission_target.targeted_id → _id)
        7. Group by endpoint _id, collecting permissions array

        Args:
            sys_organization_id: Organization ID (required)
            rbac_profile_id: Profile ID (required)

        Returns:
            dict with 'permissions' and 'endpoints' lists, grouped by endpoint
        """
        try:
            rbac_profil = await self.generic_service.fetch_one_from_collection(
                collection_key=CollectionKey.RBAC_PROFILE,
                output_data_type=OutputDataType.DEFAULT,
                accept_language=self.accept_language,
                query={
                    "filter___id": str(rbac_profile_id),
                }
            )
            if not rbac_profil:
                self.debug_service.app_debug_print(
                    f"\n[get_sudo_permissions_and_endpoints] No rbac_profile_id resolved. org={sys_organization_id}\n", True
                )
                return {"permissions": [], "endpoints": [],"results":[]}

            org_info = await self.generic_service.fetch_one_from_collection(
                collection_key=CollectionKey.SYS_ORGANIZATION,
                output_data_type=OutputDataType.DEFAULT,
                accept_language=self.accept_language,
                query={
                    "filter___id": str(sys_organization_id),
                }
            )
            if not org_info:
                self.debug_service.app_debug_print(
                    f"\n[get_sudo_permissions_and_endpoints] No org_info resolved. org={sys_organization_id}\n", True
                )
                return {"permissions": [], "endpoints": [],"results":[]}

            # Aggregation pipeline: RBAC_RESTRICTED_PROFIL → RBAC_PERMISSION → RBAC_PERMISSION_TARGET → RBAC_ENDPOINT
            sudo_pipeline = [
                # Step 1: Match restricted profil records for this profile
                {
                    "$match": {
                        "rbac_profile_id": ObjectId(str(rbac_profile_id)),
                    }
                },
                # Step 2: Lookup the actual permission document
                {
                    "$lookup": {
                        "from": f"{CollectionKey.RBAC_PERMISSION.model_name}",
                        "localField": "targeted_id",
                        "foreignField": "_id",
                        "as": "permission"
                    }
                },
                {
                    "$unwind": {
                        "path": "$permission",
                        "preserveNullAndEmptyArrays": False
                    }
                },
                # Step 3: Filter where any sudo flag on the permission is true
                {
                    "$match": {
                        "$or": [
                            {"permission.is_sudo_delegated_action": True},
                            {"permission.is_available_for_rls": True},
                            {"permission.is_sudo_cross_organization_validation_action": True},
                            {"permission.is_sudo_inter_connected_organization_validation_action": True},
                        ]
                    }
                },
                # Step 4: Lookup permission targets (links permission to endpoints)
                {
                    "$lookup": {
                        "from": f"{CollectionKey.RBAC_PERMISSION_TARGET.model_name}",
                        "localField": "permission._id",
                        "foreignField": "rbac_permission_id",
                        "as": "permission_target"
                    }
                },
                {
                    "$unwind": {
                        "path": "$permission_target",
                        "preserveNullAndEmptyArrays": False
                    }
                },
                # Step 5: Lookup the actual endpoint document
                {
                    "$lookup": {
                        "from": f"{CollectionKey.RBAC_ENDPOINT.model_name}",
                        "localField": "permission_target.targeted_id",
                        "foreignField": "_id",
                        "as": "endpoint"
                    }
                },
                {
                    "$unwind": {
                        "path": "$endpoint",
                        "preserveNullAndEmptyArrays": False
                    }
                },
                # Step 6: Group by endpoint _id, collect permissions
                {
                    "$group": {
                        "_id": "$endpoint._id",
                        "endpoint": {"$first": "$endpoint"},
                        "permissions": {"$addToSet": "$permission"},
                    }
                },
            ]

            results = await self.generic_service.fetch_native_aggregate_data_from_collection(
                collection_key=CollectionKey.RBAC_RESTRICTED_PROFIL,
                output_data_type=OutputDataType.DEFAULT,
                accept_language=self.accept_language,
                all_data=True,
                pipeline=sudo_pipeline,
            )

            # Extract flat lists of unique permissions and endpoints
            all_permissions = []
            all_endpoints = []
            seen_permission_ids = set()

            for group in results:
                endpoint = group.get('endpoint')
                if endpoint:
                    all_endpoints.append(endpoint)

                for perm in group.get('permissions', []):
                    perm_id = str(perm.get('_id', ''))
                    if perm_id and perm_id not in seen_permission_ids:
                        seen_permission_ids.add(perm_id)
                        all_permissions.append(perm)

            self.debug_service.app_debug_print(
                f"\n[get_sudo_permissions_and_endpoints] Found {len(all_permissions)} sudo permissions, "
                f"{len(all_endpoints)} sudo endpoints for profile {rbac_profile_id}\n", False
            )

            return {
                "results": results,
                "permissions": all_permissions,
                "endpoints": all_endpoints,
            }

        except Exception as e:
            format_error = format_exception("Error in get_sudo_permissions_and_endpoints", e)
            self.debug_service.app_debug_print(f"\n[get_sudo_permissions_and_endpoints] {format_error}\n", True)
            return {
                "results": [],
                "permissions": [],
                "endpoints": [],
            }

    async def build_profil_not_joined_to_permission_rbac_hierarchy(self, data_list, output_data_type,rbac_profile_id,sys_user_id):
        """
        Builds complete RBAC hierarchy with recursive parent fetching. rbac_profile_id

        Args:
            data_list: List of RBAC data dictionaries
            output_data_type: The output format type

        Returns:
            List of dictionaries with complete hierarchy:
            [
                {
                    'rbac_title': dict,
                    'permissions': [dict],
                    'children': list
                }
            ]
        """
        try:
            # Convert single item to list if needed
            if not isinstance(data_list, list):
                data_list = [data_list]

            # First pass: organize all data by permission_to_role
            title_map = {}
            self.debug_service.app_debug_print(f"\n\n\n\n data_list ln: {len(data_list)} \n\n\n",False)
            for data in data_list:
                rbac_title = data.get('rbac_title')
                if not rbac_title:
                    continue

                # Get title ID based on output type — always use real_value
                # for DATA_TABLE so keys are ObjectId strings.
                self.debug_service.app_debug_print(f"\n\n\n\n output_data_type : {output_data_type}",False)
                if output_data_type == OutputDataType.DATA_TABLE.value:
                    title_id_obj = rbac_title.get('id', {})
                    title_id = title_id_obj.get('real_value') or title_id_obj.get('display_value')
                else:  # DEFAULT or TREE
                    title_id = rbac_title['id']
                self.debug_service.app_debug_print(f"\n\n\n\n title_id : {title_id}",False)
                # Create permission data (all except rbac_title)
                permission = {k: v for k, v in data.items() if k != 'rbac_title'}
                self.debug_service.app_debug_print(f"\n\n\n permission \n\n\n PROFIL ID {rbac_profile_id} |   ID : {permission['id']['display_value']} |  LABEL : {permission['rbac_permission']['label']} \n\n\n",False)
                # restricted_profil_item = await self.generic_service.fetch_one_from_collection(
                #     collection_key=CollectionKey.RBAC_RESTRICTED_PROFIL,
                #     output_data_type=OutputDataType.DEFAULT,
                #     accept_language= self.accept_language,
                #     query={
                #         "filter__targeted_id":permission['rbac_permission']['id']['display_value'],
                #         "filter__rbac_profile_id":rbac_profile_id,
                #     }
                # )
                # self.debug_service.app_debug_print(f"\n\n\n restricted_profil_item \n\n\n {True if restricted_profil_item is not None else False}\n\n\n",False)
                user_privilege = await self.generic_service.fetch_one_from_collection(
                    collection_key=CollectionKey.RBAC_PRIVILEGE,
                    output_data_type=OutputDataType.DEFAULT,
                    accept_language= self.accept_language,
                    query={
                        "filter__rbac_permission_id":permission['rbac_permission']['id']['display_value'],
                        "filter__sys_user_id":sys_user_id,
                        "filter__status":EAccessFlag.ADDED.value,
                    }
                )
                formated_permission = {
                    **permission['rbac_permission'],
                    "role_and_permission_are_joined": True if user_privilege is not None else False,
                }
                self.debug_service.app_debug_print(f"\n\n\n formated_permission is okay : {title_map} \n\n\n",False)
                self.debug_service.app_debug_print(f"\n\n\n title_id  : {title_id} \n\n\n",False)
                # Initialize title entry if not exists
                if title_id not in title_map:
                    self.debug_service.app_debug_print(f'\n\n title_map in loop : {title_id} \n\n',False)
                    title_map[title_id] = {
                        'rbac_title': rbac_title,
                        'permissions': [],
                        'children': []
                    }

                self.debug_service.app_debug_print(f"\n\n\n title_map : after : {title_map} \n\n\n",False)
                # Add permission to this title
                title_map[title_id]['permissions'].append(formated_permission)

            # Second pass: build complete hierarchy with recursive parent fetching
            processed_titles = set()

            for title_id in list(title_map.keys()):
                if title_id not in processed_titles:
                    await self._process_title_hierarchy(title_id, title_map, processed_titles, output_data_type)

            # Return only root nodes (rbac_title_id == None)
            return [
                title_data for title_data in title_map.values()
                if self._is_root_title(title_data['rbac_title'], output_data_type)
            ]
        except Exception as e:
            self.debug_service.app_debug_print(f"\n\n\n ERROR PROFIL HIERARCHY : {e} \n\n\n",True)
            return []
    
    async def build_profil_joined_to_permission_rbac_hierarchy(self, data_list, output_data_type,rbac_profile_id):
        """
        Builds complete RBAC hierarchy with recursive parent fetching. rbac_profile_id

        Args:
            data_list: List of RBAC data dictionaries
            output_data_type: The output format type

        Returns:
            List of dictionaries with complete hierarchy:
            [
                {
                    'rbac_title': dict,
                    'permissions': [dict],
                    'children': list
                }
            ]
        """
        try:
            # Convert single item to list if needed
            if not isinstance(data_list, list):
                data_list = [data_list]

            # First pass: organize all data by permission_to_role
            title_map = {}
            self.debug_service.app_debug_print(f"\n\n\n\n data_list ln: {len(data_list)} \n\n\n",False)
            for data in data_list:
                rbac_title = data.get('rbac_title')
                if not rbac_title:
                    continue

                # Get title ID based on output type — always use real_value
                # for DATA_TABLE so keys are ObjectId strings.
                self.debug_service.app_debug_print(f"\n\n\n\n output_data_type : {output_data_type}",False)
                if output_data_type == OutputDataType.DATA_TABLE.value:
                    title_id_obj = rbac_title.get('id', {})
                    title_id = title_id_obj.get('real_value') or title_id_obj.get('display_value')
                else:  # DEFAULT or TREE
                    title_id = rbac_title['id']
                self.debug_service.app_debug_print(f"\n\n\n\n title_id : {title_id}",False)
                # Create permission data (all except rbac_title)
                permission = {k: v for k, v in data.items() if k != 'rbac_title'}
                self.debug_service.app_debug_print(f"\n\n\n permission \n\n\n PROFIL ID {rbac_profile_id} |   ID : {permission['id']['display_value']} |  LABEL : {permission['rbac_permission']['label']} \n\n\n",False)
                restricted_profil_item = await self.generic_service.fetch_one_from_collection(
                    collection_key=CollectionKey.RBAC_RESTRICTED_PROFIL,
                    output_data_type=OutputDataType.DEFAULT,
                    accept_language= self.accept_language,
                    query={
                        "filter__targeted_id":permission['rbac_permission']['id']['display_value'],
                        "filter__rbac_profile_id":rbac_profile_id,
                    }
                )
                self.debug_service.app_debug_print(f"\n\n\n restricted_profil_item \n\n\n {True if restricted_profil_item is not None else False}\n\n\n",False)
                formated_permission = {
                    **permission['rbac_permission'],
                    "role_and_permission_are_joined": True if restricted_profil_item is not None else False,
                }
                self.debug_service.app_debug_print(f"\n\n\n formated_permission is okay : {title_map} \n\n\n",False)
                self.debug_service.app_debug_print(f"\n\n\n title_id  : {title_id} \n\n\n",False)
                # Initialize title entry if not exists
                if title_id not in title_map:
                    self.debug_service.app_debug_print(f'\n\n title_map in loop : {title_id} \n\n',False)
                    title_map[title_id] = {
                        'rbac_title': rbac_title,
                        'permissions': [],
                        'children': []
                    }

                self.debug_service.app_debug_print(f"\n\n\n title_map : after : {title_map} \n\n\n",False)
                # Add permission to this title
                title_map[title_id]['permissions'].append(formated_permission)

            # Second pass: build complete hierarchy with recursive parent fetching
            processed_titles = set()

            for title_id in list(title_map.keys()):
                if title_id not in processed_titles:
                    await self._process_title_hierarchy(title_id, title_map, processed_titles, output_data_type)

            # Return only root nodes (rbac_title_id == None)
            return [
                title_data for title_data in title_map.values()
                if self._is_root_title(title_data['rbac_title'], output_data_type)
            ]
        except Exception as e:
            self.debug_service.app_debug_print(f"\n\n\n ERROR PROFIL HIERARCHY : {e} \n\n\n",True)
            return []
    
    
    async def build_extended_profil_joined_to_permission_rbac_hierarchy(self, data_list, output_data_type,rbac_profile_id):
        """
        Builds complete RBAC hierarchy with recursive parent fetching. rbac_profile_id

        Args:
            data_list: List of RBAC data dictionaries
            output_data_type: The output format type

        Returns:
            List of dictionaries with complete hierarchy:
            [
                {
                    'rbac_title': dict,
                    'permissions': [dict],
                    'children': list
                }
            ]
        """
        try:
            # Convert single item to list if needed
            if not isinstance(data_list, list):
                data_list = [data_list]

            # First pass: organize all data by permission_to_role
            title_map = {}
            self.debug_service.app_debug_print(f"\n\n\n\n data_list ln: {len(data_list)} \n\n\n",False)
            for data in data_list:
                rbac_title = data.get('rbac_title')
                if not rbac_title:
                    continue

                # Get title ID based on output type — always use real_value
                # for DATA_TABLE so keys are ObjectId strings.
                self.debug_service.app_debug_print(f"\n\n\n\n output_data_type : {output_data_type}",False)
                if output_data_type == OutputDataType.DATA_TABLE.value:
                    title_id_obj = rbac_title.get('id', {})
                    title_id = title_id_obj.get('real_value') or title_id_obj.get('display_value')
                else:  # DEFAULT or TREE
                    title_id = rbac_title['id']
                self.debug_service.app_debug_print(f"\n\n\n\n title_id : {title_id}",False)
                # Create permission data (all except rbac_title)
                permission = {k: v for k, v in data.items() if k != 'rbac_title'}
                self.debug_service.app_debug_print(f"\n\n\n permission \n\n\n PROFIL ID {rbac_profile_id} |   ID : {permission['id']['display_value']} |  LABEL : {permission['rbac_permission']['label']} \n\n\n",False)
                restricted_profil_item = await self.generic_service.fetch_one_from_collection(
                    collection_key=CollectionKey.RBAC_RESTRICTED_PROFIL,
                    output_data_type=OutputDataType.DEFAULT,
                    accept_language= self.accept_language,
                    query={
                        "filter__targeted_id":permission['rbac_permission']['id']['display_value'],
                        "filter__rbac_profile_id":rbac_profile_id,
                    }
                )
                self.debug_service.app_debug_print(f"\n\n\n restricted_profil_item \n\n\n {True if restricted_profil_item is not None else False}\n\n\n",False)
                role_and_permission_are_joined = True if restricted_profil_item is not None else False
                formated_permission = {
                    **permission['rbac_permission'],
                    "role_and_permission_are_joined":role_and_permission_are_joined
                }
                self.debug_service.app_debug_print(f"\n\n\n formated_permission is okay : {title_map} \n\n\n",False)
                self.debug_service.app_debug_print(f"\n\n\n title_id  : {title_id} \n\n\n",False)
                # Initialize title entry if not exists
                if title_id not in title_map and role_and_permission_are_joined == False:
                    self.debug_service.app_debug_print(f'\n\n title_map in loop : {title_id} \n\n',False)
                    title_map[title_id] = {
                        'rbac_title': rbac_title,
                        'permissions': [],
                        'children': []
                    }

                self.debug_service.app_debug_print(f"\n\n\n title_map : after : {title_map} \n\n\n",False)
                # Add permission to this title
                if role_and_permission_are_joined == False:
                    title_map[title_id]['permissions'].append(formated_permission)

            # Second pass: build complete hierarchy with recursive parent fetching
            processed_titles = set()

            for title_id in list(title_map.keys()):
                if title_id not in processed_titles:
                    await self._process_title_hierarchy(title_id, title_map, processed_titles, output_data_type)

            # Return only root nodes (rbac_title_id == None)
            return [
                title_data for title_data in title_map.values()
                if self._is_root_title(title_data['rbac_title'], output_data_type)
            ]
        except Exception as e:
            self.debug_service.app_debug_print(f"\n\n\n ERROR PROFIL HIERARCHY : {e} \n\n\n",True)
            return []


    async def build_rbac_hierarchy(self, data_list, output_data_type):
        """
        Builds complete RBAC hierarchy with recursive parent fetching.

        Args:
            data_list: List of RBAC data dictionaries
            output_data_type: The output format type

        Returns:
            List of dictionaries with complete hierarchy:
            [
                {
                    'rbac_title': dict,
                    'permissions': [dict],
                    'children': list
                }
            ]
        """
        # Convert single item to list if needed
        if not isinstance(data_list, list):
            data_list = [data_list]

        # First pass: organize all data by rbac_title
        title_map = {}

        for data in data_list:
            rbac_title = data.get('rbac_title')
            if not rbac_title:
                continue

            # Get title ID based on output type — always use real_value
            # for DATA_TABLE so keys are ObjectId strings (display_value
            # can be a resolved name for unwound sub-documents).
            if output_data_type == OutputDataType.DATA_TABLE.value:
                title_id_obj = rbac_title.get('id', {})
                title_id = title_id_obj.get('real_value') or title_id_obj.get('display_value')
            else:  # DEFAULT or TREE
                title_id = rbac_title['id']

            # Create permission data (all except rbac_title)
            permission = {k: v for k, v in data.items() if k != 'rbac_title'}

            # Initialize title entry if not exists
            if title_id not in title_map:
                title_map[title_id] = {
                    'rbac_title': rbac_title,
                    'permissions': [],
                    'children': []
                }

            # Add permission to this title
            title_map[title_id]['permissions'].append(permission)

        # Second pass: build complete hierarchy with recursive parent fetching
        processed_titles = set()

        for title_id in list(title_map.keys()):
            if title_id not in processed_titles:
                await self._process_title_hierarchy(title_id, title_map, processed_titles, output_data_type)

        # Return only root nodes (rbac_title_id == None)
        return [
            title_data for title_data in title_map.values()
            if self._is_root_title(title_data['rbac_title'], output_data_type)
        ]
    async def build_role_joined_to_permission_rbac_hierarchy(self, data_list, output_data_type,rbac_role_id):
        """
        Builds complete RBAC hierarchy with recursive parent fetching.

        Args:
            data_list: List of RBAC data dictionaries
            output_data_type: The output format type

        Returns:
            List of dictionaries with complete hierarchy:
            [
                {
                    'rbac_title': dict,
                    'permissions': [dict],
                    'children': list
                }
            ]
        """
        # Convert single item to list if needed
        if not isinstance(data_list, list):
            data_list = [data_list]

        # First pass: organize all data by rbac_title
        title_map = {}

        for data in data_list:
            rbac_title = data.get('rbac_title')
            if not rbac_title:
                continue

            # Get title ID based on output type — always use real_value
            # for DATA_TABLE so keys are ObjectId strings (display_value
            # can be a resolved name for unwound sub-documents).
            if output_data_type == OutputDataType.DATA_TABLE.value:
                title_id_obj = rbac_title.get('id', {})
                title_id = title_id_obj.get('real_value') or title_id_obj.get('display_value')
            else:  # DEFAULT or TREE
                title_id = rbac_title['id']

            # Create permission data (all except rbac_title)
            permission = {k: v for k, v in data.items() if k != 'rbac_title'}
            # print(f"\n\n\n permission \n\n\n ROLE ID {rbac_role_id} |   ID : {permission['id']['display_value']} |  LABEL : {permission['rbac_permission']['label']} \n\n\n")
            permission_to_role = await self.generic_service.fetch_one_from_collection(
                collection_key=CollectionKey.RBAC_PERMISSION_ROLE,
                output_data_type=OutputDataType.DEFAULT,
                accept_language= self.accept_language,
                query={
                    "filter__rbac_permission_id":permission['rbac_permission']['id']['display_value'],
                    "filter__rbac_role_id":rbac_role_id,
                }
            )
            # print(f"\n\n\n permission_to_role \n\n\n {True if permission_to_role is not None else False}\n\n\n")
            formated_permission = {
                **permission['rbac_permission'],
                "role_and_permission_are_joined": True if permission_to_role is not None else False,
            }

            # self.debug_service.app_debug_print(f"\n\n\n role title_map : {title_map} \n\n\n",True)
            # self.debug_service.app_debug_print(f"\n\n\n role title_id : {title_id} \n\n\n",True)
            # Initialize title entry if not exists
            if title_id not in title_map:
                # print(f'\n\n {permission}')
                title_map[title_id] = {
                    'rbac_title': rbac_title,
                    'permissions': [],
                    'children': []
                }

            # self.debug_service.app_debug_print(f"\n\n\n role title_map after : {title_map} \n\n\n",True)
            # Add permission to this title
            title_map[title_id]['permissions'].append(formated_permission)

        # Second pass: build complete hierarchy with recursive parent fetching
        processed_titles = set()

        for title_id in list(title_map.keys()):
            if title_id not in processed_titles:
                await self._process_title_hierarchy(title_id, title_map, processed_titles, output_data_type)

        # Return only root nodes (rbac_title_id == None)
        return [
            title_data for title_data in title_map.values()
            if self._is_root_title(title_data['rbac_title'], output_data_type)
        ]

    async def _process_title_hierarchy(self, title_id, title_map, processed_titles, output_data_type):
        """
        Recursively processes title hierarchy by fetching parent titles when needed.
        """
        if title_id in processed_titles:
            return

        processed_titles.add(title_id)

        title_data = title_map[title_id]
        rbac_title = title_data['rbac_title']

        # Get parent ID based on output type
        if output_data_type == OutputDataType.DATA_TABLE.value:
            parent_id_obj = rbac_title.get('rbac_title_id', {})
            # Always use real_value for reference fields — display_value may be
            # a resolved name (e.g. "Finance") instead of the ObjectId string.
            parent_id = parent_id_obj.get('real_value')
        else:  # DEFAULT or TREE
            parent_id = rbac_title.get('rbac_title_id')

        if parent_id:
            # Fetch parent if not already in our map
            if parent_id not in title_map:
                parent_rbac_title = await self.generic_service.fetch_one_from_collection(
                    collection_key=CollectionKey.RBAC_TITLE.value,
                    output_data_type=output_data_type,
                    accept_language=self.accept_language,
                    query={"filter___id": parent_id}
                )

                if parent_rbac_title:
                    # Get parent key — always use real_value for DATA_TABLE
                    if output_data_type == OutputDataType.DATA_TABLE.value:
                        parent_title_id_obj = parent_rbac_title.get('id', {})
                        parent_title_id = parent_title_id_obj.get('real_value') or parent_title_id_obj.get('display_value')
                    else:
                        parent_title_id = parent_rbac_title['id']

                    # Guard: don't overwrite an existing entry (it may already
                    # have permissions from the first pass); just add child.
                    if parent_title_id in title_map:
                        if title_data not in title_map[parent_title_id]['children']:
                            title_map[parent_title_id]['children'].append(title_data)
                    else:
                        title_map[parent_title_id] = {
                            'rbac_title': parent_rbac_title,
                            'permissions': [],
                            'children': [title_data]  # Add current title as child
                        }

                    # Process the parent recursively
                    await self._process_title_hierarchy(parent_title_id, title_map, processed_titles, output_data_type)
                else:
                    # Parent not found - treat as root
                    title_data['rbac_title']['rbac_title_id'] = None
            else:
                # Parent exists in map - just add as child if not already present
                if title_data not in title_map[parent_id]['children']:
                    title_map[parent_id]['children'].append(title_data)

                # Process the parent recursively
                await self._process_title_hierarchy(parent_id, title_map, processed_titles, output_data_type)

    def _is_root_title(self, rbac_title, output_data_type):
        """Determine if a title is a root title (has no parent) based on output data type."""
        if output_data_type == OutputDataType.DATA_TABLE.value:
            parent_id_obj = rbac_title.get('rbac_title_id', {})
            # Always use real_value for reference fields
            parent_id = parent_id_obj.get('real_value')
            return not parent_id
        else:  # DEFAULT or TREE
            return not rbac_title.get('rbac_title_id')

    async def create_restricted_api_consumer(self,ref_api_consumer_id:str,targeted_id:str,is_activated:bool=True,is_hidden:bool=False,is_locked:bool=False,is_deleted:bool=False):
        """
        Create restricted api consumer.
        """ 
        new_data = {
            "ref_api_consumer_id":ref_api_consumer_id,
            "targeted_id":targeted_id,
            "is_activated": True,
            "is_hidden": False,
            "is_locked": False
        } 
        try:
            if is_activated == False:
                new_data['is_activated'] = False
            if is_hidden == True:
                new_data['is_hidden'] = True
            if is_locked == True:
                new_data['is_locked'] = True

            if is_deleted == True: 
                restricted_item = await self.generic_service.fetch_one_from_collection(
                    collection_key=CollectionKey.RBAC_RESTRICTED_API_CONSUMER,
                    output_data_type = OutputDataType.DEFAULT,
                    query={
                        "filter__targeted_id":new_data['targeted_id'],
                        "filter__ref_api_consumer_id":new_data['ref_api_consumer_id']
                    }
                )
                if restricted_item:
                    success = await self.generic_service.hard_delete_data_from_collection(CollectionKey.RBAC_RESTRICTED_API_CONSUMER, restricted_item['id'])
                    if success:
                        return success
            else :
                await self.generic_service.upsert_data_to_collection(
                    collection_key=CollectionKey.RBAC_RESTRICTED_API_CONSUMER,
                    filter_data={"targeted_id":new_data['targeted_id'],'ref_api_consumer_id':new_data['ref_api_consumer_id']},
                    update_data=new_data
                )
        except ValueError as e:
            print(f"Error: {e}")
        except PermissionError as e:
            print(f"Permission Error: {e}")

    async def create_restricted_profil(self,rbac_profile_id:str,targeted_id:str,is_activated:bool=True,is_hidden:bool=False,is_locked:bool=False,is_deleted:bool=False):
        """
        Create restricted profil.
        """ 
        new_data = {
            "rbac_profile_id":rbac_profile_id,
            "targeted_id":targeted_id,
            "is_activated": True,
            "is_hidden": False,
            "is_locked": False
        } 
        print(f"\n\n TRACKED TARGETED PROFIL >>>>>  : {rbac_profile_id}")
        print(f"\n\n TRACKED TARGETED PROFIL DELETION >>>>>  : {is_deleted}")
        try:
            if is_activated == False:
                new_data['is_activated'] = False
            if is_hidden == True:
                new_data['is_hidden'] = True
            if is_locked == True:
                new_data['is_locked'] = True

            if is_deleted == True: 
                # FETCH RESTRICTED PROFIL
                restricted_item = await self.generic_service.fetch_one_from_collection(
                    collection_key=CollectionKey.RBAC_RESTRICTED_PROFIL,
                    output_data_type = OutputDataType.DEFAULT,
                    query={
                        "filter__targeted_id":new_data['targeted_id'],
                        "filter__rbac_profile_id":new_data['rbac_profile_id']
                    }
                )
                if restricted_item:
                    # DELETE RESTRICTED PROFIL
                    success = await self.generic_service.hard_delete_data_from_collection(CollectionKey.RBAC_RESTRICTED_PROFIL, restricted_item['id'])
                    if success:
                        # FETCH AL PROFIL CHILDREN AND DELETE
                        children_profil = await self.generic_service.fetch_data_from_collection(
                            collection_key=CollectionKey.RBAC_PROFILE,
                            output_data_type = OutputDataType.DEFAULT,
                            all_data=True,
                            query={
                                "filter__rbac_profile_id":new_data['rbac_profile_id']
                            }
                        )
                        for child_profil in children_profil:
                            # FETCH CHILD RESTRICTED PROFIL
                            restricted_item = await self.generic_service.fetch_one_from_collection(
                                collection_key=CollectionKey.RBAC_RESTRICTED_PROFIL,
                                output_data_type = OutputDataType.DEFAULT,
                                query={
                                    "filter__targeted_id":new_data['targeted_id'],
                                    "filter__rbac_profile_id":child_profil['id']
                                }
                            )
                            if restricted_item:
                                # DELETE CHILD RESTRICTED PROFIL
                                success = await self.generic_service.hard_delete_data_from_collection(CollectionKey.RBAC_RESTRICTED_PROFIL, restricted_item['id'])
                        return success
            else :
                # UPSERT RESTRICTED PROFIL
                await self.generic_service.upsert_data_to_collection(
                    collection_key=CollectionKey.RBAC_RESTRICTED_PROFIL,
                    filter_data={"targeted_id":new_data['targeted_id'],'rbac_profile_id':new_data['rbac_profile_id']},
                    update_data=new_data
                )
                # UPSERT ALL PROFIL CHILDREN
                children_profil = await self.generic_service.fetch_data_from_collection(
                    collection_key=CollectionKey.RBAC_PROFILE,
                    output_data_type = OutputDataType.DEFAULT,
                    all_data=True,
                    query={
                        "filter__rbac_profile_id":new_data['rbac_profile_id']
                    }
                )
                for child_profil in children_profil:
                    # UPSERT CHILD RESTRICTED PROFIL
                    await self.generic_service.upsert_data_to_collection(
                        collection_key=CollectionKey.RBAC_RESTRICTED_PROFIL,
                        filter_data={"targeted_id":new_data['targeted_id'],'rbac_profile_id':child_profil['id']},
                        update_data={
                            "targeted_id":new_data['targeted_id'],
                            "rbac_profile_id":child_profil['id'],
                            "is_activated": True,
                            "is_hidden": False,
                            "is_locked": False
                        }
                    )
            # if tracked_id == targeted_id:
            #     print(f"\n\n TRACKED TARGETED PROFIL : {result}")
        except ValueError as e:
            print(f"Error: {e}")
        except PermissionError as e:
            print(f"Permission Error: {e}")


    async def create_rbac_default_role_permissions(self,body_profil_id):

        try:
            # Get all default permissions
            all_default_permssions  = await self.generic_service.fetch_data_from_collection(
                collection_key= CollectionKey.RBAC_PERMISSION,
                output_data_type = OutputDataType.DEFAULT,
                all_data=True,
                query={
                    "filter__is_accessible_to_all_profil":True
                }
            )

            DebugService.app_debug_print(f"\n default permissions : {len(all_default_permssions)} \n",True)
            async def saving_menu_permission_target(menu_id, permission_id,body_profil_id):
                try:
                    # GET PROFIL FORM ID
                    body_profil = await self.generic_service.fetch_one_from_collection(
                        collection_key=CollectionKey.RBAC_PROFILE,
                        output_data_type=OutputDataType.DEFAULT.value,
                        query={
                            "filter___id": body_profil_id,
                        }
                    )
                    DebugService.app_debug_print(f"--- saving permission target {menu_id} : {permission_id}",True)
                    new_permission_target_doc = {
                        "targeted_id":menu_id, # linked_menu['id'],
                        "rbac_permission_id":permission_id, # perm['id'],
                        "restricted_profil_list":[
                            body_profil['flag'] if body_profil else ESysProfileFlag.TEST_SYS_PROFIL.value,
                        ],
                        "restricted_api_consumer_list":[
                            EApiConsumerFlag.ANGULAR_TRANSCO_APPS_SAAS_WEB_APP.value,
                        ],

                    }

                    saved_target = await self.generic_service.upsert_data_to_collection(
                        collection_key=CollectionKey.RBAC_PERMISSION_TARGET,
                        filter_data={
                            "targeted_id":new_permission_target_doc['targeted_id'],
                            'rbac_permission_id':new_permission_target_doc['rbac_permission_id']
                        },
                        update_data=new_permission_target_doc)
                    
                    processed_target_id = saved_target if isinstance(saved_target,str) else str(saved_target['id'])
                    target_restricted_platform = new_permission_target_doc.get('restricted_api_consumer_list', [])
                    target_restricted_profil = new_permission_target_doc.get('restricted_profil_list', [])
                    for profil_flag in target_restricted_profil:
                        profil_info = await self.generic_service.fetch_one_from_collection(
                            collection_key=CollectionKey.RBAC_PROFILE,
                            output_data_type = OutputDataType.DEFAULT,
                            query={
                                "filter__flag":profil_flag
                            }
                        )
                        if profil_info:
                            await self.create_restricted_profil(targeted_id=processed_target_id,rbac_profile_id=profil_info['id'])

                    for api_consumer_flag in target_restricted_platform:
                        api_consumer_info = await self.generic_service.fetch_one_from_collection(
                            collection_key=CollectionKey.REF_API_CONSUMER,
                            output_data_type = OutputDataType.DEFAULT,
                            query={
                                "filter__flag":api_consumer_flag
                            }
                        )
                        if api_consumer_info:
                            await self.create_restricted_api_consumer(targeted_id=processed_target_id,ref_api_consumer_id=api_consumer_info['id'])

                    # SAVE OR UPDATE ROLE
                    all_roles = await self.self.generic_service.fetch_data_from_collection(
                        collection_key=CollectionKey.RBAC_ROLE,
                        output_data_type = OutputDataType.DEFAULT,
                        all_data=True,
                        query={}
                    )
                    DebugService.app_debug_print(f"--- all roles :  {len(all_roles)}",True)
                    for role in all_roles:
                        new_perm_tar_role_doc = {
                            "rbac_role_id": role['id'],
                            "rbac_permission_id":permission_id
                        }
                        await self.generic_service.upsert_data_to_collection(
                            collection_key=CollectionKey.RBAC_PERMISSION_ROLE,
                            filter_data={
                                "rbac_role_id":new_perm_tar_role_doc['rbac_role_id'],
                                'rbac_permission_id':new_perm_tar_role_doc['rbac_permission_id']
                            },
                            update_data=new_perm_tar_role_doc)
                except ValueError as e:
                    DebugService.app_debug_print(f"Error >> saving_menu_permission_target: {e}",True)
                except PermissionError as e:
                    DebugService.app_debug_print(f"Permission Error: {e}",True)
                except Exception as e:
                    format_error = format_exception("Error in create_rbac_default_role_permissions", e)
                    DebugService.app_debug_print(f"Exception Error: {format_error}",True)


            async def saving_app_or_action_or_view_permission_target(app_action_view_id, permission_id,body_profil_id):
                try:
                    # GET PROFIL FORM ID
                    body_profil = await self.generic_service.fetch_one_from_collection(
                        collection_key=CollectionKey.RBAC_PROFILE,
                        output_data_type=OutputDataType.DEFAULT.value,
                        query={
                            "filter___id": body_profil_id,
                        }
                    )
                    new_permission_target_doc = {
                        "targeted_id":app_action_view_id,
                        "rbac_permission_id":permission_id,
                        "restricted_profil_list":[
                            body_profil['flag'] if body_profil else ESysProfileFlag.TEST_SYS_PROFIL.value,
                        ],
                        "restricted_api_consumer_list":[
                            EApiConsumerFlag.ANGULAR_TRANSCO_APPS_SAAS_WEB_APP.value,
                        ],

                    }
                        
                    saved_target = await self.generic_service.upsert_data_to_collection(
                        collection_key=CollectionKey.RBAC_PERMISSION_TARGET,
                        filter_data={
                            "targeted_id":new_permission_target_doc['targeted_id'],
                            'rbac_permission_id':new_permission_target_doc['rbac_permission_id']
                        },
                        update_data=new_permission_target_doc)
                    processed_target_id = saved_target if isinstance(saved_target,str) else str(saved_target['id'])
                    # print(f"\n\n TRACKED TARGETED 1: {processed_target_id}")
                    target_restricted_platform = new_permission_target_doc.get('restricted_api_consumer_list', [])
                    target_restricted_profil = new_permission_target_doc.get('restricted_profil_list', [])
                    # print(f"\n\n TRACKED TARGETED 2 target_restricted_platform LEN : {len(target_restricted_platform)}")
                    # print(f"\n\n TRACKED TARGETED 3 target_restricted_profil LEN : {len(target_restricted_profil)}")
                    for profil_flag in target_restricted_profil:
                        profil_info = await self.generic_service.fetch_one_from_collection(
                            collection_key=CollectionKey.RBAC_PROFILE,
                            output_data_type = OutputDataType.DEFAULT,
                            query={
                                "filter__flag":profil_flag
                            }
                        )
                        if profil_info:
                            await self.create_restricted_profil(targeted_id=processed_target_id,rbac_profile_id=profil_info['id'])

                    for api_consumer_flag in target_restricted_platform:
                        api_consumer_info = await self.generic_service.fetch_one_from_collection(
                            collection_key=CollectionKey.REF_API_CONSUMER,
                            output_data_type = OutputDataType.DEFAULT,
                            query={
                                "filter__flag":api_consumer_flag
                            }
                        )
                        if api_consumer_info:
                            await self.create_restricted_api_consumer(targeted_id=processed_target_id,ref_api_consumer_id=api_consumer_info['id'])

                    # PERMISSION
                    for profil_flag in target_restricted_profil:
                        profil_info = await self.generic_service.fetch_one_from_collection(
                            collection_key=CollectionKey.RBAC_PROFILE,
                            output_data_type = OutputDataType.DEFAULT,
                            query={
                                "filter__flag":profil_flag
                            }
                        )
                        if profil_info:
                            await self.create_restricted_profil(targeted_id=permission_id,rbac_profile_id=profil_info['id'])

                    # for api_consumer_flag in target_restricted_platform:
                    #     api_consumer_info = await self.generic_service.fetch_one_from_collection(
                    #         collection_key=CollectionKey.REF_API_CONSUMER,
                    #         output_data_type = OutputDataType.DEFAULT,
                    #         query={
                    #             "filter__flag":api_consumer_flag
                    #         }
                    #     )
                    #     if api_consumer_info:
                    #         await create_restricted_api_consumer(targeted_id=permission_id,ref_api_consumer_id=api_consumer_info['id'])

                    # SAVE OR UPDATE ROLE
                    all_roles = await self.generic_service.fetch_data_from_collection(
                        collection_key=CollectionKey.RBAC_ROLE,
                        output_data_type = OutputDataType.DEFAULT,
                        all_data=True,
                        query={}
                    )
                    DebugService.app_debug_print(f"--- all roles :  {len(all_roles)}",True)
                    for role in all_roles:
                        new_perm_tar_role_doc = {
                            "rbac_role_id": role['id'],
                            "rbac_permission_id":permission_id
                        }
                        await self.generic_service.upsert_data_to_collection(
                            collection_key=CollectionKey.RBAC_PERMISSION_ROLE,
                            filter_data={
                                "rbac_role_id":new_perm_tar_role_doc['rbac_role_id'],
                                'rbac_permission_id':new_perm_tar_role_doc['rbac_permission_id']
                            },
                            update_data=new_perm_tar_role_doc)

                except ValueError as e:
                    DebugService.app_debug_print(f"Error >> saving_app_or_action_or_view_permission_target: {e}",True)
                except PermissionError as e:
                    DebugService.app_debug_print(f"Permission Error: {e}",True)
                except Exception as e:
                    format_error = format_exception("Error in create_rbac_default_role_permissions", e)
                    DebugService.app_debug_print(f"Exception Error: {format_error}",True)

            async def recursive_checking_submenus(submenu, permission_id, visited=None,body_profil_id=None):
                if visited is None:
                    visited = set()

                # Prevent infinite loops
                if submenu['id'] in visited:
                    return
                visited.add(submenu['id'])
                DebugService.app_debug_print(f"--- menu name : {submenu['name']}",True)
                if 'sys_menu_id' in submenu:
                    menu_parent = await self.generic_service.fetch_one_from_collection(
                        collection_key=CollectionKey.SYS_MENU,
                        output_data_type = OutputDataType.DEFAULT,
                        query={
                            "filter___id":submenu['sys_menu_id']
                        }
                    )
                    if menu_parent:
                        await recursive_checking_submenus(menu_parent,permission_id,visited,body_profil_id)

                if 'sys_application_id' in submenu:
                    app_parent = await self.generic_service.fetch_one_from_collection(
                        collection_key=CollectionKey.SYS_APPLICATION,
                        output_data_type = OutputDataType.DEFAULT,
                        query={
                            "filter___id":submenu['sys_application_id']
                        }
                    )
                    if app_parent:
                        await saving_app_or_action_or_view_permission_target(app_parent['id'],permission_id,body_profil_id)

                await saving_menu_permission_target(submenu['id'],permission_id,body_profil_id)


            for perm in all_default_permssions:
                # FETCH LINKED MENUS
                menu_accessible_to_all_profil_flag = perm.get('menu_accessible_to_all_profil_flag',None)
                app_accessible_to_all_profil_flag = perm.get('app_accessible_to_all_profil_flag',None)
                action_accessible_to_all_profil_flag = perm.get('action_accessible_to_all_profil_flag',None)
                component_accessible_to_all_profil_flag = perm.get('component_accessible_to_all_profil_flag',None)
                print(f"--- menu_accessible_to_all_profil_flag : {menu_accessible_to_all_profil_flag}")
                print(f"--- app_accessible_to_all_profil_flag : {app_accessible_to_all_profil_flag}")
                print(f"--- action_accessible_to_all_profil_flag : {action_accessible_to_all_profil_flag}")
                print(f"--- component_accessible_to_all_profil_flag : {component_accessible_to_all_profil_flag}")
                if menu_accessible_to_all_profil_flag is not None:
                    linked_menus = await self.generic_service.fetch_data_from_collection(
                        collection_key=CollectionKey.SYS_MENU,
                        output_data_type = OutputDataType.DEFAULT,
                        all_data=True,
                        query={
                            "filter__menu_accessible_to_all_profil_flag":menu_accessible_to_all_profil_flag
                        }
                    )
                    print(f"--- linked_menus : {len(linked_menus)}")
                    for linked_menu in linked_menus:
                        await recursive_checking_submenus(linked_menu, perm['id'], None, body_profil_id)

                if app_accessible_to_all_profil_flag is not None:
                    linked_srcs = await self.generic_service.fetch_data_from_collection(
                        collection_key=CollectionKey.SYS_APPLICATION,
                        output_data_type = OutputDataType.DEFAULT,
                        all_data=True,
                        query={
                            "filter__app_accessible_to_all_profil_flag":app_accessible_to_all_profil_flag
                        }
                    )
                    for linked_src in linked_srcs:
                        await saving_app_or_action_or_view_permission_target(linked_src['id'], perm['id'],body_profil_id)

                if action_accessible_to_all_profil_flag is not None:
                    linked_srcs = await self.generic_service.fetch_data_from_collection(
                        collection_key=CollectionKey.RBAC_ACTION,
                        output_data_type = OutputDataType.DEFAULT,
                        all_data=True,
                        query={
                            "filter__action_accessible_to_all_profil_flag":action_accessible_to_all_profil_flag
                        }
                    )
                    for linked_src in linked_srcs:
                        await saving_app_or_action_or_view_permission_target(linked_src['id'], perm['id'],body_profil_id)

                if component_accessible_to_all_profil_flag is not None:
                    linked_srcs = await self.generic_service.fetch_data_from_collection(
                        collection_key=CollectionKey.RBAC_ACTION,
                        output_data_type = OutputDataType.DEFAULT,
                        all_data=True,
                        query={
                            "filter__component_accessible_to_all_profil_flag":component_accessible_to_all_profil_flag
                        }
                    )
                    for linked_src in linked_srcs:
                        await saving_app_or_action_or_view_permission_target(linked_src['id'], perm['id'],body_profil_id)

        except ValueError as e:
            format_error = format_exception("Error in create_single_rbac_default_role_permissions", e)
            DebugService.app_debug_print(f"Error: {format_error}",True)
        except PermissionError as e:
            format_error = format_exception("Error in create_single_rbac_default_role_permissions", e)
            DebugService.app_debug_print(f"Permission Error: {format_error}",True)
        except Exception as e:
            format_error = format_exception("Error in create_single_rbac_default_role_permissions", e)
            DebugService.app_debug_print(f"Exception Error: {format_error}",True)



    async def create_single_rbac_default_role_permissions(self,rbac_role_id,body_profil_id):
        try:
            DebugService.app_debug_print(f"\n processing profil > {body_profil_id} | saved_role_id : {rbac_role_id} \n",True)
            # Get all default permissions
            all_default_permssions  = await self.generic_service.fetch_data_from_collection(
                collection_key= CollectionKey.RBAC_PERMISSION,
                output_data_type = OutputDataType.DEFAULT,
                all_data=True,
                query={
                    "filter__is_accessible_to_all_profil":True
                }
            )
 

            DebugService.app_debug_print(f"\n default permissions : {len(all_default_permssions)} \n",True)
            async def saving_menu_permission_target(menu_id, permission_id,rbac_role_id,body_profil_id):
                try:
                    # GET PROFIL FORM ID
                    body_profil = await self.generic_service.fetch_one_from_collection(
                        collection_key=CollectionKey.RBAC_PROFILE,
                        output_data_type=OutputDataType.DEFAULT.value,
                        query={
                            "filter___id": body_profil_id,
                        }
                    )
                    DebugService.app_debug_print(f"--- saving permission target {menu_id} : {permission_id}",True)
                    new_permission_target_doc = {
                        "targeted_id":menu_id, # linked_menu['id'],
                        "rbac_permission_id":permission_id, # perm['id'],
                        "restricted_profil_list":[
                            body_profil['flag'] if body_profil else ESysProfileFlag.TEST_SYS_PROFIL.value,
                        ],
                        "restricted_api_consumer_list":[
                            EApiConsumerFlag.ANGULAR_TRANSCO_APPS_SAAS_WEB_APP.value,
                        ],

                    }

                    saved_target = await self.generic_service.upsert_data_to_collection(
                        collection_key=CollectionKey.RBAC_PERMISSION_TARGET,
                        filter_data={
                            "targeted_id":new_permission_target_doc['targeted_id'],
                            'rbac_permission_id':new_permission_target_doc['rbac_permission_id']
                        },
                        update_data=new_permission_target_doc)
                    
                    processed_target_id = saved_target if isinstance(saved_target,str) else str(saved_target['id'])
                    target_restricted_platform = new_permission_target_doc.get('restricted_api_consumer_list', [])
                    target_restricted_profil = new_permission_target_doc.get('restricted_profil_list', [])
                    for profil_flag in target_restricted_profil:
                        profil_info = await self.generic_service.fetch_one_from_collection(
                            collection_key=CollectionKey.RBAC_PROFILE,
                            output_data_type = OutputDataType.DEFAULT,
                            query={
                                "filter__flag":profil_flag
                            }
                        )
                        if profil_info:
                            await self.create_restricted_profil(targeted_id=processed_target_id,rbac_profile_id=profil_info['id'])

                    for api_consumer_flag in target_restricted_platform:
                        api_consumer_info = await self.generic_service.fetch_one_from_collection(
                            collection_key=CollectionKey.REF_API_CONSUMER,
                            output_data_type = OutputDataType.DEFAULT,
                            query={
                                "filter__flag":api_consumer_flag
                            }
                        )
                        if api_consumer_info:
                            await self.create_restricted_api_consumer(targeted_id=processed_target_id,ref_api_consumer_id=api_consumer_info['id'])

                    # SAVE OR UPDATE ROLE
                    new_perm_tar_role_doc = {
                        "rbac_role_id": rbac_role_id,
                        "rbac_permission_id":permission_id
                    }
                    await self.generic_service.upsert_data_to_collection(
                        collection_key=CollectionKey.RBAC_PERMISSION_ROLE,
                        filter_data={
                            "rbac_role_id":new_perm_tar_role_doc['rbac_role_id'],
                            'rbac_permission_id':new_perm_tar_role_doc['rbac_permission_id']
                        },
                        update_data=new_perm_tar_role_doc)
                    # all_roles = await self.self.generic_service.fetch_data_from_collection(
                    #     collection_key=CollectionKey.RBAC_ROLE,
                    #     output_data_type = OutputDataType.DEFAULT,
                    #     all_data=True,
                    #     query={}
                    # )
                    # print(f"--- all roles :  {len(all_roles)}")
                    # for role in all_roles:
                    #     new_perm_tar_role_doc = {
                    #         "rbac_role_id": role['id'],
                    #         "rbac_permission_id":permission_id
                    #     }
                    #     await self.generic_service.upsert_data_to_collection(
                    #         collection_key=CollectionKey.RBAC_PERMISSION_ROLE,
                    #         filter_data={
                    #             "rbac_role_id":new_perm_tar_role_doc['rbac_role_id'],
                    #             'rbac_permission_id':new_perm_tar_role_doc['rbac_permission_id']
                    #         },
                    #         update_data=new_perm_tar_role_doc)
                except ValueError as e:
                    DebugService.app_debug_print(f"Error >> saving_menu_permission_target: {e}",True)
                except PermissionError as e:
                    DebugService.app_debug_print(f"Permission Error: {e}",True)
                except Exception as e:
                    format_error = format_exception("Error in create_single_rbac_default_role_permissions", e)
                    DebugService.app_debug_print(f"Exception Error: {format_error}",True)
 

            async def saving_app_or_action_or_view_permission_target(app_action_view_id, permission_id,rbac_role_id,body_profil_id):
                try:
                    # GET PROFIL FORM ID
                    body_profil = await self.generic_service.fetch_one_from_collection(
                        collection_key=CollectionKey.RBAC_PROFILE,
                        output_data_type=OutputDataType.DEFAULT.value,
                        query={
                            "filter___id": body_profil_id,
                        }
                    )
                    new_permission_target_doc = {
                        "targeted_id":app_action_view_id,
                        "rbac_permission_id":permission_id,
                        "restricted_profil_list":[
                            body_profil['flag'] if body_profil else ESysProfileFlag.TEST_SYS_PROFIL.value,
                        ],
                        "restricted_api_consumer_list":[
                            EApiConsumerFlag.ANGULAR_TRANSCO_APPS_SAAS_WEB_APP.value,
                        ],

                    }
                        
                    saved_target = await self.generic_service.upsert_data_to_collection(
                        collection_key=CollectionKey.RBAC_PERMISSION_TARGET,
                        filter_data={
                            "targeted_id":new_permission_target_doc['targeted_id'],
                            'rbac_permission_id':new_permission_target_doc['rbac_permission_id']
                        },
                        update_data=new_permission_target_doc)
                    processed_target_id = saved_target if isinstance(saved_target,str) else str(saved_target['id'])
                    # print(f"\n\n TRACKED TARGETED 1: {processed_target_id}")
                    target_restricted_platform = new_permission_target_doc.get('restricted_api_consumer_list', [])
                    target_restricted_profil = new_permission_target_doc.get('restricted_profil_list', [])
                    # print(f"\n\n TRACKED TARGETED 2 target_restricted_platform LEN : {len(target_restricted_platform)}")
                    # print(f"\n\n TRACKED TARGETED 3 target_restricted_profil LEN : {len(target_restricted_profil)}")
                    for profil_flag in target_restricted_profil:
                        profil_info = await self.generic_service.fetch_one_from_collection(
                            collection_key=CollectionKey.RBAC_PROFILE,
                            output_data_type = OutputDataType.DEFAULT,
                            query={
                                "filter__flag":profil_flag
                            }
                        )
                        if profil_info:
                            await self.create_restricted_profil(targeted_id=processed_target_id,rbac_profile_id=profil_info['id'])

                    for api_consumer_flag in target_restricted_platform:
                        api_consumer_info = await self.generic_service.fetch_one_from_collection(
                            collection_key=CollectionKey.REF_API_CONSUMER,
                            output_data_type = OutputDataType.DEFAULT,
                            query={
                                "filter__flag":api_consumer_flag
                            }
                        )
                        if api_consumer_info:
                            await self.create_restricted_api_consumer(targeted_id=processed_target_id,ref_api_consumer_id=api_consumer_info['id'])

                    # PERMISSION
                    for profil_flag in target_restricted_profil:
                        profil_info = await self.generic_service.fetch_one_from_collection(
                            collection_key=CollectionKey.RBAC_PROFILE,
                            output_data_type = OutputDataType.DEFAULT,
                            query={
                                "filter__flag":profil_flag
                            }
                        )
                        if profil_info:
                            await self.create_restricted_profil(targeted_id=permission_id,rbac_profile_id=profil_info['id'])

                    # for api_consumer_flag in target_restricted_platform:
                    #     api_consumer_info = await self.generic_service.fetch_one_from_collection(
                    #         collection_key=CollectionKey.REF_API_CONSUMER,
                    #         output_data_type = OutputDataType.DEFAULT,
                    #         query={
                    #             "filter__flag":api_consumer_flag
                    #         }
                    #     )
                    #     if api_consumer_info:
                    #         await create_restricted_api_consumer(targeted_id=permission_id,ref_api_consumer_id=api_consumer_info['id'])

                    # SAVE OR UPDATE ROLE
                    # SAVE OR UPDATE ROLE
                    new_perm_tar_role_doc = {
                        "rbac_role_id": rbac_role_id,
                        "rbac_permission_id":permission_id
                    }
                    await self.generic_service.upsert_data_to_collection(
                        collection_key=CollectionKey.RBAC_PERMISSION_ROLE,
                        filter_data={
                            "rbac_role_id":new_perm_tar_role_doc['rbac_role_id'],
                            'rbac_permission_id':new_perm_tar_role_doc['rbac_permission_id']
                        },
                        update_data=new_perm_tar_role_doc)

                except ValueError as e:
                    DebugService.app_debug_print(f"Error >> saving_app_or_action_or_view_permission_target: {e}",True)
                except PermissionError as e:
                    DebugService.app_debug_print(f"Permission Error: {e}",True)
                except Exception as e:
                    format_error = format_exception("Error in create_single_rbac_default_role_permissions", e)
                    DebugService.app_debug_print(f"Exception Error: {format_error}",True)


            async def recursive_checking_submenus(submenu, permission_id, visited=None,body_profil_id=None):
                if visited is None:
                    visited = set()

                # Prevent infinite loops
                if submenu['id'] in visited:
                    return
                visited.add(submenu['id'])
                DebugService.app_debug_print(f"--- menu name >> : {submenu['name']}",True)
                if 'sys_menu_id' in submenu:
                    menu_parent = await self.generic_service.fetch_one_from_collection(
                        collection_key=CollectionKey.SYS_MENU,
                        output_data_type = OutputDataType.DEFAULT,
                        query={
                            "filter___id":submenu['sys_menu_id']
                        }
                    )
                    if menu_parent:
                        await recursive_checking_submenus(menu_parent,permission_id,visited,body_profil_id)

                if 'sys_application_id' in submenu:
                    app_parent = await self.generic_service.fetch_one_from_collection(
                        collection_key=CollectionKey.SYS_APPLICATION,
                        output_data_type = OutputDataType.DEFAULT,
                        query={
                            "filter___id":submenu['sys_application_id']
                        }
                    )
                    if app_parent:
                        await saving_app_or_action_or_view_permission_target(
                            app_action_view_id=app_parent['id'],
                            permission_id=permission_id,
                            rbac_role_id=rbac_role_id,
                            body_profil_id=body_profil_id
                        )

                await saving_menu_permission_target(
                    menu_id=submenu['id'],
                    permission_id=permission_id,
                    rbac_role_id=rbac_role_id,
                    body_profil_id=body_profil_id
                )


            for perm in all_default_permssions:
                # FETCH LINKED MENUS
                menu_accessible_to_all_profil_flag = perm.get('menu_accessible_to_all_profil_flag',None)
                app_accessible_to_all_profil_flag = perm.get('app_accessible_to_all_profil_flag',None)
                action_accessible_to_all_profil_flag = perm.get('action_accessible_to_all_profil_flag',None)
                component_accessible_to_all_profil_flag = perm.get('component_accessible_to_all_profil_flag',None)
                self.debug_service.app_debug_print(f"--- menu_accessible_to_all_profil_flag : {menu_accessible_to_all_profil_flag}",True)
                self.debug_service.app_debug_print(f"--- menu_accessible_to_all_profil_flag : {menu_accessible_to_all_profil_flag}",True)
                self.debug_service.app_debug_print(f"--- app_accessible_to_all_profil_flag : {app_accessible_to_all_profil_flag}",True)
                self.debug_service.app_debug_print(f"--- action_accessible_to_all_profil_flag : {action_accessible_to_all_profil_flag}",True)
                self.debug_service.app_debug_print(f"--- component_accessible_to_all_profil_flag : {component_accessible_to_all_profil_flag}",True)
                if menu_accessible_to_all_profil_flag is not None:
                    linked_menus = await self.generic_service.fetch_data_from_collection(
                        collection_key=CollectionKey.SYS_MENU,
                        output_data_type = OutputDataType.DEFAULT,
                        all_data=True,
                        query={
                            "filter__menu_accessible_to_all_profil_flag":menu_accessible_to_all_profil_flag
                        }
                    )
                    self.debug_service.app_debug_print(f"--- linked_menus : {len(linked_menus)}",True)
                    for linked_menu in linked_menus:
                        await recursive_checking_submenus(linked_menu, perm['id'], None, body_profil_id)

                if app_accessible_to_all_profil_flag is not None:
                    linked_srcs = await self.generic_service.fetch_data_from_collection(
                        collection_key=CollectionKey.SYS_APPLICATION,
                        output_data_type = OutputDataType.DEFAULT,
                        all_data=True,
                        query={
                            "filter__app_accessible_to_all_profil_flag":app_accessible_to_all_profil_flag
                        }
                    )
                    for linked_src in linked_srcs:
                        await saving_app_or_action_or_view_permission_target(
                            app_action_view_id=linked_src['id'], 
                            permission_id=perm['id'],
                            rbac_role_id=rbac_role_id,
                            body_profil_id=body_profil_id
                        )

                if action_accessible_to_all_profil_flag is not None:
                    linked_srcs = await self.generic_service.fetch_data_from_collection(
                        collection_key=CollectionKey.RBAC_ACTION,
                        output_data_type = OutputDataType.DEFAULT,
                        all_data=True,
                        query={
                            "filter__action_accessible_to_all_profil_flag":action_accessible_to_all_profil_flag
                        }
                    )
                    for linked_src in linked_srcs:
                        await saving_app_or_action_or_view_permission_target(
                            app_action_view_id=linked_src['id'], 
                            permission_id=perm['id'],
                            rbac_role_id=rbac_role_id,
                            body_profil_id=body_profil_id
                        )

                if component_accessible_to_all_profil_flag is not None:
                    linked_srcs = await self.generic_service.fetch_data_from_collection(
                        collection_key=CollectionKey.RBAC_ACTION,
                        output_data_type = OutputDataType.DEFAULT,
                        all_data=True,
                        query={
                            "filter__component_accessible_to_all_profil_flag":component_accessible_to_all_profil_flag
                        }
                    )
                    for linked_src in linked_srcs:
                        await saving_app_or_action_or_view_permission_target(
                            app_action_view_id=linked_src['id'], 
                            permission_id=perm['id'],
                            rbac_role_id=rbac_role_id,
                            body_profil_id=body_profil_id
                        )

        except ValueError as e:
            format_error = format_exception("Error in create_single_rbac_default_role_permissions", e)
            DebugService.app_debug_print(f"Error: {format_error}",True)
        except PermissionError as e:
            format_error = format_exception("Error in create_single_rbac_default_role_permissions", e)
            DebugService.app_debug_print(f"Permission Error: {format_error}",True)
        except Exception as e:
            format_error = format_exception("Error in create_single_rbac_role_permissions_from_parent", e)
            DebugService.app_debug_print(f"Exception Error: {format_error}",True)

    async def create_single_rbac_role_permissions_from_parent(self,parent_rbac_role_id,rbac_role_id):
        try:
            DebugService.app_debug_print(f"\n\n[create_single_rbac_role_permissions_from_parent]  saved_role_id : {rbac_role_id} | parent_saved_role_id : {parent_rbac_role_id} \n\n",True)

            parent_saved_perm_roles = await self.generic_service.fetch_data_from_collection(
                collection_key=CollectionKey.RBAC_PERMISSION_ROLE,
                all_data=True,
                query={
                    'filter__rbac_role_id':parent_rbac_role_id
                },)
            DebugService.app_debug_print(f"--- parent_saved_perm_roles : {parent_saved_perm_roles}",True)
            # loop
            for perm_role in parent_saved_perm_roles:
                saved = await self.generic_service.upsert_data_to_collection(
                    collection_key=CollectionKey.RBAC_PERMISSION_ROLE,
                    filter_data={
                        "rbac_role_id":str(rbac_role_id),
                        'rbac_permission_id':str(perm_role['rbac_permission_id'])
                    },
                    update_data={
                        "rbac_role_id":str(rbac_role_id),
                        "rbac_permission_id":str(perm_role['rbac_permission_id'])
                    }) 
                DebugService.app_debug_print(f"--- saved perission role: {saved}",True)
            return True
        except ValueError as e:
            format_error = format_exception("Error in create_single_rbac_role_permissions_from_parent", e)
            DebugService.app_debug_print(f"Error: {format_error}",True)
            return False
        except PermissionError as e:
            format_error = format_exception("Error in create_single_rbac_role_permissions_from_parent", e)
            DebugService.app_debug_print(f"Permission Error: {format_error}",True)
            return False
        except Exception as e:
            format_error = format_exception("Error in create_single_rbac_role_permissions_from_parent", e)
            DebugService.app_debug_print(f"Exception Error: {format_error}",True)
            return False

    async def remove_single_rbac_role_permissions_from_parent(self,parent_rbac_role_id,rbac_role_id):
        try:
            DebugService.app_debug_print(f"\n\n  saved_role_id : {rbac_role_id} | parent_saved_role_id : {parent_rbac_role_id} \n\n",True)

            parent_saved_perm_roles = await self.generic_service.fetch_data_from_collection(
                collection_key=CollectionKey.RBAC_PERMISSION_ROLE,
                all_data=True,
                query={
                    'filter__rbac_role_id':str(parent_rbac_role_id)
                },)
            DebugService.app_debug_print(f"--- parent_saved_perm_roles : {parent_saved_perm_roles}",True)
            # loop
            for perm_role in parent_saved_perm_roles:
                deleted = await self.generic_service.hard_delete_with_query_data_from_collection(
                    collection_key=CollectionKey.RBAC_PERMISSION_ROLE,
                    query={
                        "rbac_role_id":str(rbac_role_id),
                        'rbac_permission_id':str(perm_role['rbac_permission_id'])
                    })
                DebugService.app_debug_print(f"--- deleted perission role: {deleted}",True)
        except ValueError as e:
            format_error = format_exception("Error in remove_single_rbac_role_permissions_from_parent", e)
            DebugService.app_debug_print(f"Error: {format_error}",True)
        except PermissionError as e:
            format_error = format_exception("Error in remove_single_rbac_role_permissions_from_parent", e)
            DebugService.app_debug_print(f"Permission Error: {format_error}",True)
        except Exception as e:
            format_error = format_exception("Error in remove_single_rbac_role_permissions_from_parent", e)
            DebugService.app_debug_print(f"Exception Error: {format_error}",True)

    async def create_cloned_sys_profil_from_parent(self,parent_rbac_profile_id,rbac_profile_id):
        try:
            DebugService.app_debug_print(f"\n\n  saved_role_id : {rbac_profile_id} | parent_saved_role_id : {parent_rbac_profile_id} \n\n",True)

            # First, try to get restricted profils directly from parent
            parent_saved_restricted_profil = await self.generic_service.fetch_data_from_collection(
                collection_key=CollectionKey.RBAC_RESTRICTED_PROFIL,
                all_data=True,
                query={
                    'filter__rbac_profile_id':str(parent_rbac_profile_id)
                },)
            DebugService.app_debug_print(f"--- parent_saved_restricted_profil count : {len(parent_saved_restricted_profil)}",True)

            # If parent has no restricted profil records, we need to clone from a profile that does
            # This happens when the parent is a system reserved profile that was never given direct RBAC_RESTRICTED_PROFIL entries
            if not parent_saved_restricted_profil or len(parent_saved_restricted_profil) == 0:
                DebugService.app_debug_print(f"--- No restricted profils found for parent, attempting to clone from system profile",True)

                # Get the parent profile to check its flag
                parent_profil = await self.generic_service.fetch_one_from_collection(
                    collection_key=CollectionKey.RBAC_PROFILE,
                    output_data_type=OutputDataType.DEFAULT,
                    query={
                        'filter___id': str(parent_rbac_profile_id)
                    })

                if parent_profil:
                    DebugService.app_debug_print(f"--- Parent profile flag: {parent_profil.get('flag', 'N/A')}",True)

                    # Try to find a system profile that has RBAC_RESTRICTED_PROFIL records
                    # We'll use TEST_SYS_PROFIL or SYSTEM_PROFIL as fallback since they typically have full access
                    fallback_flags = [
                        ESysProfileFlag.TEST_SYS_PROFIL.value,
                        ESysProfileFlag.SYSTEM_PROFIL.value,
                    ]

                    for fallback_flag in fallback_flags:
                        fallback_profil = await self.generic_service.fetch_one_from_collection(
                            collection_key=CollectionKey.RBAC_PROFILE,
                            output_data_type=OutputDataType.DEFAULT,
                            query={
                                'filter__flag': fallback_flag
                            })

                        if fallback_profil:
                            parent_saved_restricted_profil = await self.generic_service.fetch_data_from_collection(
                                collection_key=CollectionKey.RBAC_RESTRICTED_PROFIL,
                                all_data=True,
                                query={
                                    'filter__rbac_profile_id': fallback_profil['id']
                                },)

                            if parent_saved_restricted_profil and len(parent_saved_restricted_profil) > 0:
                                DebugService.app_debug_print(f"--- Found {len(parent_saved_restricted_profil)} restricted profils from fallback profile: {fallback_flag}",True)
                                break

            DebugService.app_debug_print(f"--- Final parent_saved_restricted_profil count: {len(parent_saved_restricted_profil) if parent_saved_restricted_profil else 0}",True)

            # Clone the restricted profil records to the new profile
            for restricted_profil in parent_saved_restricted_profil:
                saved = await self.generic_service.upsert_data_to_collection(
                    collection_key=CollectionKey.RBAC_RESTRICTED_PROFIL,
                    filter_data={
                        "targeted_id":str(restricted_profil['targeted_id']),
                        'rbac_profile_id':str(rbac_profile_id)
                    },
                    update_data={
                        "targeted_id":str(restricted_profil['targeted_id']),
                        'rbac_profile_id':str(rbac_profile_id)
                    })
                DebugService.app_debug_print(f"--- saved restricted profil: {saved}",False)
        except ValueError as e:
            format_error = format_exception("Error in create_cloned_sys_profil_from_parent", e)
            DebugService.app_debug_print(f"Error: {format_error}",True)
        except PermissionError as e:
            format_error = format_exception("Error in create_cloned_sys_profil_from_parent", e)
            DebugService.app_debug_print(f"Permission Error: {format_error}",True)
        except Exception as e:
            format_error = format_exception("Error in create_cloned_sys_profil_from_parent", e)
            DebugService.app_debug_print(f"Exception Error: {format_error}",True)



    def merge_permission_hierarchies(self, hierarchy, organization_profil_hierarchy):
        """
        Merge two permission hierarchies following the specific flow:
        1. Collect all permission IDs from hierarchy where role_and_permission_are_joined == True
        2. Remove those permissions from organization_profil_hierarchy
        3. Remove parent titles if their permissions array becomes empty

        Args:
            hierarchy: List of hierarchy items (role permissions)
            organization_profil_hierarchy: List of organization profile hierarchy items

        Returns:
            List: Filtered organization_profil_hierarchy with joined permissions removed
        """
        try:
            # Step 1: Recursively collect all permission IDs from hierarchy where role_and_permission_are_joined == True
            permissions_to_remove_list = self._collect_joined_permission_ids_recursive(hierarchy)

            self.debug_service.app_debug_print(f"\n[MERGE] Found {len(permissions_to_remove_list)} joined permissions to remove: {permissions_to_remove_list}\n", False)

            # Step 2: Filter organization_profil_hierarchy to remove permissions in the removal list
            # Step 3: Remove parent titles if their permissions array becomes empty
            filtered_result = self._remove_permissions_and_empty_parents(organization_profil_hierarchy, permissions_to_remove_list)

            self.debug_service.app_debug_print(f"\n[MERGE] Original organization hierarchy: {len(organization_profil_hierarchy)} items, Filtered result: {len(filtered_result)} items\n", False)
            return filtered_result

        except Exception as e:
            self.debug_service.app_debug_print(f"\n[MERGE ERROR] {str(e)}\n", True)
            # Fallback: return original organization hierarchy
            return organization_profil_hierarchy

    async def delete_single_rbac_role_permissions(self,rbac_role_id):
        try:
            # DELETE ALL PERMISSION ROLES
            permission_roles = await self.generic_service.fetch_data_from_collection(
                collection_key=CollectionKey.RBAC_PERMISSION_ROLE,
                output_data_type=OutputDataType.DEFAULT.value,
                all_data=True,
                query={
                    "filter__rbac_role_id": str(rbac_role_id),
                }
            )
            for permission_role in permission_roles:
                await self.generic_service.hard_delete_data_from_collection(collection_key=CollectionKey.RBAC_PERMISSION_ROLE, item_id=permission_role['id'])

            # DELETE ALL RESTRICTED PROFIL
            restricted_profil = await self.generic_service.fetch_data_from_collection(
                collection_key=CollectionKey.RBAC_RESTRICTED_PROFIL,
                output_data_type=OutputDataType.DEFAULT.value,
                all_data=True,
                query={
                    "filter__targeted_id": str(rbac_role_id),
                }
            )
            for restricted_profil in restricted_profil:
                await self.generic_service.hard_delete_data_from_collection(collection_key=CollectionKey.RBAC_RESTRICTED_PROFIL, item_id=restricted_profil['id'])
        except ValueError as e:
            DebugService.app_debug_print(f"Error delete_single_rbac_role_permissions : {e}",True)
        except PermissionError as e:
            DebugService.app_debug_print(f"Permission Error delete_single_rbac_role_permissions : {e}",True)

    def _get_title_id_from_item(self, title_item):
        """Extract title ID from a title item"""
        try:
            rbac_title = title_item.get('rbac_title', {})
            if isinstance(rbac_title, dict):
                # Handle both data_table format and default format
                if 'id' in rbac_title:
                    if isinstance(rbac_title['id'], dict) and 'display_value' in rbac_title['id']:
                        return rbac_title['id']['display_value']
                    else:
                        return rbac_title['id']
            return None
        except Exception as e:
            self.debug_service.app_debug_print(f"\n\n\n ERROR _get_title_id_from_item : {e} \n\n\n",True)
            return None

    def _get_permission_id_from_permission(self, permission):
        """Extract permission ID from a permission object"""
        try:
            # Handle both formats: direct ID or nested structure
            if 'id' in permission:
                if isinstance(permission['id'], dict) and 'display_value' in permission['id']:
                    return permission['id']['display_value']
                else:
                    return permission['id']
            return None
        except Exception as e:
            self.debug_service.app_debug_print(f"\n\n\n ERROR _get_permission_id_from_permission : {e} \n\n\n",True)
            return None

    def _get_role_and_permission_joined_value(self, permission):
        """Extract role_and_permission_are_joined value from a permission object"""
        try:
            # Handle direct access
            if 'role_and_permission_are_joined' in permission:
                value = permission['role_and_permission_are_joined']
                # Handle nested structure with display_value
                if isinstance(value, dict) and 'display_value' in value:
                    return value['display_value']
                else:
                    return value
            return False  # Default to False if not found
        except Exception as e:
            self.debug_service.app_debug_print(f"\n\n\n ERROR _get_role_and_permission_joined_value : {e} \n\n\n",True)
            return False

    def _build_permission_map_recursive(self, children, permission_map):
        """Recursively build permission map for children"""
        for child in children:
            title_id = self._get_title_id_from_item(child)
            if title_id and title_id not in permission_map:
                permission_map[title_id] = {}

            # Map permissions for this child
            for permission in child.get('permissions', []):
                permission_id = self._get_permission_id_from_permission(permission)
                if permission_id and title_id:
                    permission_map[title_id][permission_id] = permission

            # Process grandchildren
            self._build_permission_map_recursive(child.get('children', []), permission_map)

    def _find_title_in_hierarchy(self, hierarchy, target_title_id):
        """Find a title item in hierarchy by title ID"""
        for title_item in hierarchy:
            title_id = self._get_title_id_from_item(title_item)
            if title_id == target_title_id:
                return title_item

            # Search in children recursively
            found_in_children = self._find_title_in_hierarchy(title_item.get('children', []), target_title_id)
            if found_in_children:
                return found_in_children

        return None

    def _filter_unjoined_permissions_only(self, hierarchy):
        """
        Filter hierarchy to exclude permissions where role_and_permission_are_joined == True
        If a title has all permissions with role_and_permission_are_joined == True, exclude the entire title
        """
        filtered_hierarchy = []

        for title_item in hierarchy:
            # Create a copy of the title item
            filtered_title = {
                'rbac_title': title_item.get('rbac_title'),
                'permissions': [],
                'children': []
            }

            # Filter permissions to exclude joined ones (keep only unjoined)
            has_unjoined_permissions = False
            total_permissions = len(title_item.get('permissions', []))

            for permission in title_item.get('permissions', []):
                # Handle both direct access and nested structure
                role_and_permission_joined = self._get_role_and_permission_joined_value(permission)

                if not role_and_permission_joined:  # Keep only unjoined permissions (False)
                    filtered_title['permissions'].append(permission)
                    has_unjoined_permissions = True

            # Recursively filter children
            filtered_title['children'] = self._filter_unjoined_permissions_only(title_item.get('children', []))

            # Add title only if:
            # 1. It has unjoined permissions, OR
            # 2. It has no direct permissions but has filtered children
            if has_unjoined_permissions:
                # Title has some unjoined permissions, include it
                filtered_hierarchy.append(filtered_title)
            elif total_permissions == 0 and filtered_title['children']:
                # Title has no direct permissions but has filtered children, include it
                filtered_hierarchy.append(filtered_title)
            elif filtered_title['children']:
                # Title has only joined permissions but has filtered children
                # Promote children to avoid empty parent nodes
                filtered_hierarchy.extend(filtered_title['children'])
            # If title has only joined permissions and no children, exclude it entirely

        return filtered_hierarchy

    def test_filter_logic(self, sample_data):
        """Test method to verify filter logic with sample data"""
        print(f"\n=== TESTING FILTER LOGIC ===")
        print(f"Input: {len(sample_data)} items")

        result = self._filter_unjoined_permissions_only(sample_data)

        print(f"Output: {len(result)} items")
        for item in result:
            title_id = self._get_title_id_from_item(item)
            permissions = item.get('permissions', [])
            print(f"Title {title_id}: {len(permissions)} permissions")

            for perm in permissions:
                perm_id = self._get_permission_id_from_permission(perm)
                joined = self._get_role_and_permission_joined_value(perm)
                print(f"  - {perm_id}: joined={joined}")

        return result

    def _collect_joined_permission_ids_recursive(self, hierarchy):
        """
        Recursively collect all permission IDs from hierarchy where role_and_permission_are_joined == True
        """
        permissions_to_remove = set()

        for title_item in hierarchy:
            # Check permissions in this title
            for permission in title_item.get('permissions', []):
                role_and_permission_joined = self._get_role_and_permission_joined_value(permission)
                if role_and_permission_joined:  # If True, add to removal list
                    permission_id = self._get_permission_id_from_permission(permission)
                    if permission_id:
                        permissions_to_remove.add(permission_id)

            # Recursively process children
            child_permissions = self._collect_joined_permission_ids_recursive(title_item.get('children', []))
            permissions_to_remove.update(child_permissions)

        return permissions_to_remove

    def _remove_permissions_and_empty_parents(self, hierarchy, permissions_to_remove_list):
        """
        Remove permissions that exist in permissions_to_remove_list from hierarchy.
        Remove parent titles if their permissions array becomes empty.
        """
        filtered_hierarchy = []

        for title_item in hierarchy:
            # Create a copy of the title item
            filtered_title = {
                'rbac_title': title_item.get('rbac_title'),
                'permissions': [],
                'children': []
            }

            # Filter permissions - exclude those in removal list
            for permission in title_item.get('permissions', []):
                permission_id = self._get_permission_id_from_permission(permission)
                if permission_id not in permissions_to_remove_list:
                    filtered_title['permissions'].append(permission)

            # Recursively process children
            filtered_title['children'] = self._remove_permissions_and_empty_parents(title_item.get('children', []), permissions_to_remove_list)

            # Only add title if it has permissions OR has children with permissions
            if filtered_title['permissions'] or filtered_title['children']:
                filtered_hierarchy.append(filtered_title)

        return filtered_hierarchy

    def _build_permission_id_set_recursive(self, children, permission_map):
        """Recursively build permission ID set for children"""
        for child in children:
            title_id = self._get_title_id_from_item(child)
            if title_id and title_id not in permission_map:
                permission_map[title_id] = set()

            # Map permission IDs for this child
            for permission in child.get('permissions', []):
                permission_id = self._get_permission_id_from_permission(permission)
                if permission_id and title_id:
                    permission_map[title_id].add(permission_id)

            # Process grandchildren
            self._build_permission_id_set_recursive(child.get('children', []), permission_map)

    def _merge_new_permissions_only(self, existing_title_item, org_title_item, existing_permission_ids):
        """
        Merge permissions from org_title_item into existing_title_item, only adding new permissions
        """
        try:
            for org_permission in org_title_item.get('permissions', []):
                org_permission_id = self._get_permission_id_from_permission(org_permission)

                if org_permission_id and org_permission_id not in existing_permission_ids:
                    # Permission doesn't exist, add it
                    existing_title_item['permissions'].append(org_permission)
                    self.debug_service.app_debug_print(f"\n[MERGE] Adding new permission {org_permission_id}\n", False)
                else:
                    self.debug_service.app_debug_print(f"\n[MERGE] Skipping duplicate permission {org_permission_id}\n", False)

            # Recursively merge children
            for org_child in org_title_item.get('children', []):
                org_child_id = self._get_title_id_from_item(org_child)
                existing_child = self._find_title_in_hierarchy(existing_title_item.get('children', []), org_child_id)

                if existing_child:
                    # Child exists, merge its permissions
                    child_permission_ids = set()
                    for perm in existing_child.get('permissions', []):
                        perm_id = self._get_permission_id_from_permission(perm)
                        if perm_id:
                            child_permission_ids.add(perm_id)

                    self._merge_new_permissions_only(existing_child, org_child, child_permission_ids)
                else:
                    # Child doesn't exist, add it
                    if 'children' not in existing_title_item:
                        existing_title_item['children'] = []
                    existing_title_item['children'].append(org_child)

        except Exception as e:
            self.debug_service.app_debug_print(f"\n[MERGE ERROR] Error merging permissions: {str(e)}\n", True)

    def _merge_permissions_for_title(self, existing_title_item, org_title_item, existing_permissions_map):
        """
        Merge permissions from org_title_item into existing_title_item based on criteria:
        - Only add permissions that don't exist in existing_title_item
        - OR if they exist but role_and_permission_are_joined == False
        """
        try:
            for org_permission in org_title_item.get('permissions', []):
                org_permission_id = self._get_permission_id_from_permission(org_permission)

                if org_permission_id:
                    existing_permission = existing_permissions_map.get(org_permission_id)

                    should_add_permission = False

                    if not existing_permission:
                        # Permission doesn't exist in hierarchy, add it
                        should_add_permission = True
                        self.debug_service.app_debug_print(f"\n[MERGE] Adding new permission {org_permission_id} (not in hierarchy)\n", False)
                    else:
                        # Permission exists, check if role_and_permission_are_joined is False
                        role_and_permission_joined = existing_permission.get('role_and_permission_are_joined', True)
                        if not role_and_permission_joined:
                            should_add_permission = True
                            self.debug_service.app_debug_print(f"\n[MERGE] Adding permission {org_permission_id} (role_and_permission_are_joined=False)\n", False)
                        else:
                            self.debug_service.app_debug_print(f"\n[MERGE] Skipping permission {org_permission_id} (already joined)\n", False)

                    if should_add_permission:
                        existing_title_item['permissions'].append(org_permission)

            # Recursively merge children
            for org_child in org_title_item.get('children', []):
                org_child_id = self._get_title_id_from_item(org_child)
                existing_child = self._find_title_in_hierarchy(existing_title_item.get('children', []), org_child_id)

                if existing_child:
                    # Child exists, merge its permissions
                    child_permissions_map = {}
                    for perm in existing_child.get('permissions', []):
                        perm_id = self._get_permission_id_from_permission(perm)
                        if perm_id:
                            child_permissions_map[perm_id] = perm

                    self._merge_permissions_for_title(existing_child, org_child, child_permissions_map)
                else:
                    # Child doesn't exist, add it
                    if 'children' not in existing_title_item:
                        existing_title_item['children'] = []
                    existing_title_item['children'].append(org_child)

        except Exception as e:
            self.debug_service.app_debug_print(f"\n[MERGE ERROR] Error merging permissions: {str(e)}\n", True)

    async def delete_single_sys_profil(self,saved_profil_id):
        try:
            if saved_profil_id:
                # DELETE ALL RESTRICTED PROFIL
                parent_restricted_profil = await self.generic_service.fetch_data_from_collection(
                    collection_key=CollectionKey.RBAC_RESTRICTED_PROFIL,
                    output_data_type = OutputDataType.DEFAULT,
                    all_data=True,
                    query={
                        "filter__rbac_profile_id":saved_profil_id
                    }
                )
                for restricted_profil in parent_restricted_profil:
                    await self.generic_service.hard_delete_data_from_collection(
                        collection_key=CollectionKey.RBAC_RESTRICTED_PROFIL,
                        item_id=restricted_profil['id']
                    ) 
                # DELETE ALL ROLE FROM PROFIL
                parent_roles = await self.generic_service.fetch_data_from_collection(
                    collection_key=CollectionKey.RBAC_ROLE,
                    output_data_type = OutputDataType.DEFAULT,
                    all_data=True,
                    query={
                        "filter__rbac_profile_id":saved_profil_id
                    }
                )
                for role in parent_roles:

                    # DELETE ALL USER ACCOUNT 
                    user_accounts = await self.generic_service.fetch_data_from_collection(
                        collection_key=CollectionKey.SYS_USER,
                        output_data_type = OutputDataType.DEFAULT,
                        all_data=True,
                        query={
                            "filter__rbac_role_id":role['id']
                        }
                    )
                    for user_account in user_accounts:
                        await self.generic_service.hard_delete_data_from_collection(
                            collection_key=CollectionKey.SYS_USER,
                            item_id=user_account['id']
                        )

                    await self.generic_service.hard_delete_data_from_collection(
                        collection_key=CollectionKey.RBAC_ROLE,
                        item_id=role['id']
                    )
                # DELETE ALL ORGANIZATION FROM PROFIL
                parent_organizations = await self.generic_service.fetch_data_from_collection(
                    collection_key=CollectionKey.SYS_ORGANIZATION,
                    output_data_type = OutputDataType.DEFAULT,
                    all_data=True,
                    query={
                        "filter__rbac_profile_id":saved_profil_id
                    }
                )
                for organization in parent_organizations:
                    await self.generic_service.hard_delete_data_from_collection(
                        collection_key=CollectionKey.SYS_ORGANIZATION,
                        item_id=organization['id']
                    )
                # DELETE PROFIL
                await self.generic_service.hard_delete_data_from_collection(CollectionKey.RBAC_PROFILE, saved_profil_id)
        except ValueError as e:
            print(f"Error delete_single_sys_profil : {e}")
        except PermissionError as e:
            print(f"Permission Error delete_single_sys_profil : {e}")
        except Exception as e:
            format_error = format_exception("Error in delete_single_sys_profil", e)
            print(f"Exception Error delete_single_sys_profil : {format_error}")