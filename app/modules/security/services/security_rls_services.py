from typing import Any, Dict, Optional, Tuple

from fastapi import Request
from app.modules.core.models.field_translation_keys import DEFAULT_LANGUAGE
from app.modules.core.models.mapping_keys import CollectionKey
from app.modules.core.services.generic.generic_services import GenericService
from app.modules.core.enums.type_enum import OutputDataType


class RowLevelSecurityService:
    def __init__(self,accept_language: Optional[str] = DEFAULT_LANGUAGE):
        from app.modules.core.services.generic.generic_services import GenericService
        self.accept_language = accept_language
        self.generic_service = GenericService(accept_language=accept_language)

    # FETCH ENDPOINT AND USER RLS INFO FROM REQUEST
    async def get_endpoint_and_user_rls_info_from_request(self, request: Request) -> Dict[str, Any]:
        from app.modules.auth.services.authenticated.authenticated_service import AuthenticatedService
        try:
            user_details = await AuthenticatedService.get_user_info(request,self.accept_language)
            endpoint = await AuthenticatedService.get_endpoint_from_db(request,self.accept_language)
            if not user_details or not endpoint:
                return {
                    "endpoint_rls_info": {},
                    "rls_enabled": False,
                    "by_passed": True
                }
            return await self._get_endpoint_and_user_rls_info(endpoint['id'], self.accept_language, user_details)
        except Exception as e:
            return {
                "endpoint_rls_info": {},
                "rls_enabled": False,
                "by_passed": True
            }

    # FETCH ENDPOINT AND USER ROW LEVEL SECURITY INFO
    async def _get_endpoint_and_user_rls_info(self, endpoint_id: str, accept_language: str = DEFAULT_LANGUAGE, user: Optional[Dict[str, Any]] = None,) -> Dict[str, Any]:
        try:
            endpoint_rls_info, has_row_level_security = await self._get_endpoint_rls_info_from_db(endpoint_id, accept_language, user)
            if has_row_level_security:
                user_is_excluded = await self._get_user_is_by_passed_from_endpoint_rls_info(user, accept_language, endpoint_rls_info)
                return {
                    "endpoint_rls_info": endpoint_rls_info,
                    "rls_enabled": True,
                    "by_passed": user_is_excluded
                }
            else:
                return {
                    "endpoint_rls_info": endpoint_rls_info,
                    "rls_enabled": False,
                    "by_passed": True
                }
        except Exception as e:
            return {
                "endpoint_rls_info": {},
                "rls_enabled": False,
                "by_passed": True
            }
        
    async def _get_endpoint_rls_info_from_db(self, endpoint_id: str, accept_language: str = DEFAULT_LANGUAGE, user: Optional[Dict[str, Any]] = None,) -> Tuple[Dict[str, Any], bool]:
        try:
            endpoint_rls_info = await self.generic_service.fetch_one_from_collection(
                collection_key=CollectionKey.CFG_RLS_GLOBAL_ACCESS,
                output_data_type=OutputDataType.DEFAULT.value,
                accept_language=accept_language,
                query={
                    "filter__rbac_endpoint_id": endpoint_id,
                    "filter__sys_organization_id": user['sys_organization_id'],
                }
            )
            if endpoint_rls_info and endpoint_rls_info['row_level_security_is_enabled']:
                return endpoint_rls_info, True
            else:
                return {}, False
        except Exception as e:
            return {}, False
        
    async def _get_user_is_by_passed_from_endpoint_rls_info(self, user: Optional[Dict[str, Any]] = None, accept_language: str = DEFAULT_LANGUAGE, endpoint_rls_info: Optional[Dict[str, Any]] = None,) -> bool:
        try:
            # IF USER IS NOT DEFINED, THEN RETURN TRUE
            if not user:
                return True
            # IF ENDPOINT RLS INFO IS NOT DEFINED, THEN RETURN TRUE
            if not endpoint_rls_info:
                return True
            user_role = await self.generic_service.fetch_one_from_collection(
                collection_key=CollectionKey.RBAC_ROLE,
                output_data_type=OutputDataType.DEFAULT.value,
                accept_language=accept_language,
                query={
                    "filter___id": user['rbac_role_id'],
                }
            )

            # CHECK IF USER IS EXCLUDED FROM ROW LEVEL SECURITY CHECKING CONSTRAINT
            if endpoint_rls_info and endpoint_rls_info['users_included_for_check']:
                for excepted_user in endpoint_rls_info['users_included_for_check']:
                    if str(excepted_user['sys_user_id']) == str(user['id']):
                        return False
                    
            # CHECK IF USER IS EXCLUDED FROM ROW LEVEL SECURITY CHECKING CONSTRAINT
            if endpoint_rls_info and endpoint_rls_info['by_passed_users']:
                for excepted_user in endpoint_rls_info['by_passed_users']:
                    if str(excepted_user['sys_user_id']) == str(user['id']):
                        return True
                    
            # CHECK IF USER IS EXCLUDED FROM ROW LEVEL SECURITY CHECKING CONSTRAINT
            if endpoint_rls_info and endpoint_rls_info['by_passed_roles']:
                for excepted_role in endpoint_rls_info['by_passed_roles']:
                    if str(excepted_role['rbac_role_id']) == str(user_role['id']):
                        return True
                    
            return False
        except Exception as e:
            return True
        
    # FETCH COLLECTION AND USER ROW LEVEL SECURITY INFO
    async def _get_collection_and_user_rls_info(self, collection_key: CollectionKey, accept_language: str = DEFAULT_LANGUAGE, user: Optional[Dict[str, Any]] = None,) -> Dict[str, Any]:
        try:
            collection_rls_info, has_row_level_security = await self._get_collection_rls_info_from_db(collection_key, accept_language, user)
            if has_row_level_security:
                user_is_excluded = await self._get_user_rls_info(user, accept_language, collection_rls_info)
                return {
                    "collection_rls_info": collection_rls_info,
                    "by_passed": user_is_excluded
                }
            else:
                return {
                    "collection_rls_info": collection_rls_info,
                    "by_passed": False
                }
        except Exception as e:
            raise Exception(f"Error fetching collection and user RLS info: {str(e)}")

    # FETCH COLLECTION ROW LEVEL SECURITY INFO
    async def _get_collection_rls_info_from_db(self, collection_key: CollectionKey, accept_language: str = DEFAULT_LANGUAGE, user: Optional[Dict[str, Any]] = None,) -> Tuple[Dict[str, Any], bool]:
        try:
            collection = await self.generic_service.fetch_one_from_collection(
                collection_key=CollectionKey.REF_COLLECTION,
                output_data_type=OutputDataType.DEFAULT.value,
                accept_language=accept_language,
                query={
                    "filter__collection_key": collection_key.value,
                }
            )
            if not collection:
                return {}, False
            collection_rls_info = await self.generic_service.fetch_one_from_collection(
                collection_key=CollectionKey.CFG_RLS_GLOBAL_ACCESS,
                output_data_type=OutputDataType.DEFAULT.value,
                accept_language=accept_language,
                query={
                    "filter__ref_collection_id": collection['id'],
                    "filter__sys_organization_id": user['sys_organization_id'],
                }
            )
            if collection_rls_info and collection_rls_info['row_level_security_is_enabled']:
                return collection_rls_info, True
            else:
                return {}, False
        except Exception as e:
            return {}, False

    # CHECK IF USER IS EXCLUDED FROM ROW LEVEL SECURITY CHECKING CONSTRAINT (FETCH DATA WITHOUT APPLYING ANY FILTER) (USEFUL FOR VALIDATION)
    async def _get_user_rls_info(self, user: Optional[Dict[str, Any]] = None, accept_language: str = DEFAULT_LANGUAGE, collection_rls_info: Optional[Dict[str, Any]] = None,) -> bool:
        try:
            # IF USER IS NOT DEFINED, THEN RETURN TRUE
            if not user:
                return False
            # IF COLLECTION RLS INFO IS NOT DEFINED, THEN RETURN TRUE
            if not collection_rls_info:
                return False
            
            user_role = await self.generic_service.fetch_one_from_collection(
                collection_key=CollectionKey.RBAC_ROLE,
                output_data_type=OutputDataType.DEFAULT.value,
                accept_language=accept_language,
                query={
                    "filter___id": user['rbac_role_id'],
                }
            )

            # CHECK IF USER IS EXCLUDED FROM ROW LEVEL SECURITY CHECKING CONSTRAINT
            if collection_rls_info and collection_rls_info['users_included_for_check']:
                for excepted_user in collection_rls_info['users_included_for_check']:
                    if excepted_user['sys_user_id'] == user['id']:
                        return False
            # CHECK IF USER IS EXCLUDED FROM ROW LEVEL SECURITY CHECKING CONSTRAINT
            if collection_rls_info and collection_rls_info['by_passed_users']:
                for excepted_user in collection_rls_info['by_passed_users']:
                    if excepted_user['sys_user_id'] == user['id']:
                        return True
            # CHECK IF USER IS EXCLUDED FROM ROW LEVEL SECURITY CHECKING CONSTRAINT
            if collection_rls_info and collection_rls_info['by_passed_roles']:
                for excepted_role in collection_rls_info['by_passed_roles']:
                    if excepted_role['rbac_role_id'] == user_role['id']:
                        return True
            return False
        except Exception as e:
            return False
