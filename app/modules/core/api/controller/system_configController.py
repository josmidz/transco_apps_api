
from typing import Dict, Optional
from fastapi import HTTPException, Query, Request,status
from app.modules.auth.enums.common import MessageCategory
from app.modules.core.types.response import CustomJSONResponse
from app.modules.core.models.field_translation_keys import DEFAULT_LANGUAGE
from app.modules.core.models.mapping_keys import CollectionKey
from app.modules.auth.services.authenticated.authenticated_service import AuthenticatedService
from app.modules.core.services.converter.converter_service import ConverterService
from app.modules.core.services.debug.debug_service import DebugService
from app.modules.core.services.response.response_service import ResponseService
from app.modules.core.services.model.model_service import ModelService
from app.modules.core.enums.type_enum import OutputDataType
from app.modules.core.services.device.device_service import DeviceService
from bson.objectid import ObjectId

from app.modules.core.utils.helpers.line_helper import format_exception


class SystemConfigController(
    AuthenticatedService,
    DebugService,
    ResponseService,
    ConverterService,
    ModelService,
    DeviceService):
    def __init__(self,accept_language: Optional[str] = DEFAULT_LANGUAGE):
        from app.modules.auth.services.login.login_service import LoginService
        from app.modules.core.services.generic.generic_services import GenericService
        from app.modules.auth.services.token.token_service import TokenService
        
        self.accept_language = accept_language
        self.generic_service = GenericService(accept_language)
        self.token_service = TokenService(accept_language)
        self.login_service = LoginService(accept_language)
        self.device_service = DeviceService(accept_language=accept_language)
        super().__init__(accept_language)

    async def fetch_config_bank(
        self,
        request: Request,
        output_data_type: OutputDataType = OutputDataType.DEFAULT,
        all_data: bool = False,
        page: int = 0,
        limit: int = 10
    ):
        try:
            # DECODE USER TOKEN 
            user_details = await self.get_user_info(request,self.accept_language)
            api_Consumer = await self.get_api_consumer(request,self.accept_language)
            user_profil = await self.get_user_profil(request,self.accept_language)

            self.app_debug_print(f"\n\n\n user_details : {user_details} \n\n",True)
            self.app_debug_print(f"\n\n\n api_Consumer : {api_Consumer} \n\n",True)
            self.app_debug_print(f"\n\n\n user_profil : {user_profil} \n\n",True)
            
            saas_config_info  = await self.generic_service.fetch_one_from_collection(
                collection_key=CollectionKey.CFG_SAAS_CONFIG,
                output_data_type=OutputDataType.DEFAULT.value,
                query={
                    "filter__is_activated": True
                }
            )
            
            if not saas_config_info:
                message = self.get_response_message(MessageCategory.COMMON, "MISSING_SYSTEM_CONFIG", self.accept_language)
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail=message
                )
            authenticationService = AuthenticatedService()
            support_email = await  authenticationService.get_system_support_email(saas_config_info,self.accept_language) 
            
            pipeline = [
                {
                    "$lookup": {
                        "from": f"{CollectionKey.REF_BANK_TYPE.model_name}",
                        "localField": "ref_bank_type_id",
                        "foreignField": "_id",
                        "as": "unwind__ref_bank_type"
                    }
                },
                {
                    "$unwind": {
                        "path": "$unwind__ref_bank_type",
                        "preserveNullAndEmptyArrays": True
                    }
                },
                #JOIN ENTITY AVAILABILITY
                {
                    "$lookup": {
                        "from": f"{CollectionKey.CFG_ENTITY_AVAILABILITY.model_name}",
                        "localField": "_id",
                        "foreignField": "targeted_id",
                        "as": "unwind__cfg_entity_availability"
                    }
                }, 
                {
                    "$skip":limit * page
                },
                {
                    "$limit":limit
                },
            ]
            
            bank_configs = await self.generic_service.fetch_native_aggregate_data_from_collection(
                collection_key=CollectionKey.REF_BANK,
                output_data_type=output_data_type,
                accept_language= self.accept_language,
                pipeline=pipeline,
            )

            self.app_debug_print(f"\n\n\n bank_configs : {bank_configs} \n\n",False)
            self.app_debug_print(f"\n\n\n len(bank_configs) : {len(bank_configs)} \n\n",True)


            formated_bank_configs = []
            for element in bank_configs:
                # bank_config_instance = ModelService.convert_to_model_instance(RefBankModel,element)
                # bank_config = await  bank_config_instance.get_formated_data(self.accept_language)
                list_of_available_countries = []

                for entity in element['cfg_entity_availability']:
                    ref_entity_id = None
                    if output_data_type == OutputDataType.DATA_TABLE.value:
                        ref_entity_id = entity.get('ref_country_id',{}).get('display_value',None) 
                    elif output_data_type == OutputDataType.DEFAULT.value:
                        ref_entity_id = entity.get('ref_country_id',None) 
                    elif output_data_type == OutputDataType.TREE.value:
                        ref_entity_id = entity.get('ref_country_id',None) 
                    else :
                        ref_entity_id:None 
                    if ref_entity_id:
                        # fech entity
                        ref_entity = await self.generic_service.fetch_one_from_collection(
                            collection_key=CollectionKey.REF_COUNTRY,
                            output_data_type=OutputDataType.INPUT_SELECT.value,
                            accept_language= self.accept_language,
                            query={
                                "filter___id":ref_entity_id,
                            }
                        )
                        if ref_entity:
                            list_of_available_countries.append(ref_entity)
                formated_bank_configs.append({
                    **element,
                    "entity_availables":list_of_available_countries,
                    # "entity_availables":[
                    #     {
                    #         "id":entity['id'],
                    #         "display_title":entity['id'],
                    #         "display_value":entity['id'],
                    #         "real_value":entity['id'],
                    #         "data_type":{"is_string":True},
                    #         "constraints":{},
                    #         "extra_metas":{},
                    #     } for entity in element['unwind__cfg_entity_availability']
                    # ],
                })

            extra_data = {}
            # if OutputDataType(output_data_type).value == OutputDataType.DATA_TABLE:
            if not all_data:
                # get max
                max_data = await self.generic_service.count_data_from_collection(
                    collection_key=CollectionKey.REF_BANK,
                    accept_language=self.accept_language,
                    query={}
                )
                extra_data = {
                    "max":max_data,
                    "limit":limit
                }
            return  CustomJSONResponse(
                status_code=status.HTTP_200_OK,
                content={
                    "status_code":status.HTTP_200_OK,
                    "data":formated_bank_configs,
                    **extra_data
                }
            )
        except Exception as e:
            error_message = self.get_response_message(MessageCategory.EXCEPTIONS, "SYSTEM_ERROR", self.accept_language)
            error_formated = format_exception("Error fetching bank configs:", e)
            self.app_debug_print(f"\n\n\n error_message : {error_message} \n\n",True)
            self.app_debug_print(f"\n\n\n error_formated : {error_formated} \n\n",True)
            return  CustomJSONResponse(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                content={
                    "status_code":status.HTTP_500_INTERNAL_SERVER_ERROR,
                    "data":error_message,
                }
            )
        

    async def fetch_application_group_bank_bank(
        self,
        request: Request,
        output_data_type: OutputDataType = OutputDataType.DEFAULT,
        all_data: bool = False,
        page: int = 0,
        limit: int = 10
    ):
        try:
            # DECODE USER TOKEN 
            user_details = await self.get_user_info(request,self.accept_language)
            api_Consumer = await self.get_api_consumer(request,self.accept_language)
            user_profil = await self.get_user_profil(request,self.accept_language)
            
            saas_config_info  = await self.generic_service.fetch_one_from_collection(
                collection_key=CollectionKey.CFG_SAAS_CONFIG,
                output_data_type=OutputDataType.DEFAULT.value,
                query={
                    "filter__is_activated": True
                }
            )
            
            if not saas_config_info:
                message = self.get_response_message(MessageCategory.COMMON, "MISSING_SYSTEM_CONFIG", self.accept_language)
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail=message
                )
            authenticationService = AuthenticatedService()
            support_email = await  authenticationService.get_system_support_email(saas_config_info,self.accept_language) 
            
            pipeline = [
                {
                    "$lookup": {
                        "from": f"{CollectionKey.REF_BANK_TYPE.model_name}",
                        "localField": "ref_bank_type_id",
                        "foreignField": "_id",
                        "as": "unwind__ref_bank_type"
                    }
                },
                {
                    "$unwind": {
                        "path": "$unwind__ref_bank_type",
                        "preserveNullAndEmptyArrays": True
                    }
                },
                #JOIN ENTITY AVAILABILITY
                {
                    "$lookup": {
                        "from": f"{CollectionKey.CFG_ENTITY_AVAILABILITY.model_name}",
                        "localField": "_id",
                        "foreignField": "targeted_id",
                        "as": "unwind__cfg_entity_availability"
                    }
                }, 
                {
                    "$skip":limit * page
                },
                {
                    "$limit":limit
                },
            ]
            
            bank_configs = await self.generic_service.fetch_native_aggregate_data_from_collection(
                collection_key=CollectionKey.REF_BANK,
                output_data_type=output_data_type,
                accept_language= self.accept_language,
                pipeline=pipeline,
            )


            formated_bank_configs = []
            for element in bank_configs:
                # bank_config_instance = ModelService.convert_to_model_instance(RefBankModel,element)
                # bank_config = await  bank_config_instance.get_formated_data(self.accept_language)
                list_of_available_countries = []

                for entity in element['cfg_entity_availability']:
                    ref_entity_id = None
                    if output_data_type == OutputDataType.DATA_TABLE.value:
                        ref_entity_id = entity.get('ref_country_id',{}).get('display_value',None) 
                    elif output_data_type == OutputDataType.DEFAULT.value:
                        ref_entity_id = entity.get('ref_country_id',None) 
                    elif output_data_type == OutputDataType.TREE.value:
                        ref_entity_id = entity.get('ref_country_id',None) 
                    else :
                        ref_entity_id:None 
                    if ref_entity_id:
                        # fech entity
                        ref_entity = await self.generic_service.fetch_one_from_collection(
                            collection_key=CollectionKey.REF_COUNTRY,
                            output_data_type=OutputDataType.INPUT_SELECT.value,
                            accept_language= self.accept_language,
                            query={
                                "filter___id":ref_entity_id,
                            }
                        )
                        if ref_entity:
                            list_of_available_countries.append(ref_entity)
                formated_bank_configs.append({
                    **element,
                    "entity_availables":list_of_available_countries,
                    # "entity_availables":[
                    #     {
                    #         "id":entity['id'],
                    #         "display_title":entity['id'],
                    #         "display_value":entity['id'],
                    #         "real_value":entity['id'],
                    #         "data_type":{"is_string":True},
                    #         "constraints":{},
                    #         "extra_metas":{},
                    #     } for entity in element['unwind__cfg_entity_availability']
                    # ],
                })

            extra_data = {}
            # if OutputDataType(output_data_type).value == OutputDataType.DATA_TABLE:
            if not all_data:
                # get max
                max_data = await self.generic_service.count_data_from_collection(
                    collection_key=CollectionKey.REF_BANK,
                    accept_language=self.accept_language,
                    query={}
                )
                extra_data = {
                    "max":max_data,
                    "limit":limit
                }
            return  CustomJSONResponse(
                status_code=status.HTTP_200_OK,
                content={
                    "status_code":status.HTTP_200_OK,
                    "data":formated_bank_configs,
                    **extra_data
                }
            )
        except Exception as e:
            error_message = self.get_response_message(MessageCategory.EXCEPTIONS, "SYSTEM_ERROR", self.accept_language)
            self.app_debug_print(f"\n\n\n error_message : {error_message} \n\n",False)
            return  CustomJSONResponse(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                content={
                    "status_code":status.HTTP_500_INTERNAL_SERVER_ERROR,
                    "data":error_message,
                }
            )
        
    
    async def fetch_bank_accounts(
        self,
        request: Request,
        output_data_type: OutputDataType = OutputDataType.DEFAULT,
        all_data: bool = False,
        page: int = 0,
        limit: int = 10
    ):
        try:
            # DECODE USER TOKEN
            user_details = await self.get_user_info(request,self.accept_language)
            api_Consumer = await self.get_api_consumer(request,self.accept_language)
            user_profil = await self.get_user_profil(request,self.accept_language)
            
            saas_config_info  = await self.generic_service.fetch_one_from_collection(
                collection_key=CollectionKey.CFG_SAAS_CONFIG,
                output_data_type=OutputDataType.DEFAULT.value,
                query={
                    "filter__is_activated": True
                }
            )
            
            if not saas_config_info:
                message = self.get_response_message(MessageCategory.COMMON, "MISSING_SYSTEM_CONFIG", self.accept_language)
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail=message
                )
            authenticationService = AuthenticatedService()
            support_email = await  authenticationService.get_system_support_email(saas_config_info,self.accept_language) 
            # Convert query parameters to dictionary and handle type conversions
            raw_query_params: Dict[str, str] = dict(request.query_params)
            
            self.app_debug_print(f"\n\n raw_query_params : {raw_query_params}\n\n",True)

            query_params = self.convert_query_params(raw_query_params)
            self.app_debug_print(f"\n\n query_params : {query_params}\n\n",True)
            ref_entity_id = query_params.get('filter__ref_entity_id',None)
            ref_bank_id = query_params.get('filter__ref_bank_id',None)
            ref_currency_id = query_params.get('filter__ref_currency_id',None)
            if not ref_entity_id or not ref_bank_id or not ref_currency_id:
                message = self.get_response_message(MessageCategory.COMMON, "MISSING_REF_ENTITY_ID", self.accept_language)
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=message
                )
            
            pipeline = [
                {
                    "$lookup": {
                        "from": f"{CollectionKey.REF_BANK.model_name}",
                        "localField": "ref_bank_id",
                        "foreignField": "_id",
                        "as": f"unwind__{CollectionKey.REF_BANK.model_name}"
                    }
                },
                {
                    "$unwind": {
                        "path": f"$unwind__{CollectionKey.REF_BANK.model_name}",
                        "preserveNullAndEmptyArrays": True
                    }
                },
                {
                    "$lookup": {
                        "from": f"{CollectionKey.REF_CURRENCY.model_name}",
                        "localField": "ref_currency_id",
                        "foreignField": "_id",
                        "as": f"unwind__{CollectionKey.REF_CURRENCY.model_name}"
                    }
                },
                {
                    "$unwind": {
                        "path": f"$unwind__{CollectionKey.REF_CURRENCY.model_name}",
                        "preserveNullAndEmptyArrays": True
                    }
                },
                {
                    "$match": {
                        "ref_entity_id": ObjectId(ref_entity_id),
                        "ref_bank_id": ObjectId(ref_bank_id),
                        "ref_currency_id": ObjectId(ref_currency_id)
                    }
                },
                {
                    "$skip":limit * page
                },
                {
                    "$limit":limit
                },
            ]
            
            bank_accounts = await self.generic_service.fetch_native_aggregate_data_from_collection(
                collection_key=CollectionKey.CFG_BANK_ACCOUNT_NUMBER,
                output_data_type=output_data_type,
                accept_language= self.accept_language,
                pipeline=pipeline,
            )


            formated_bank_accounts = []
            for element in bank_accounts:
                formated_bank_accounts.append({
                    "id":element['id'],
                    "identifier":element['identifier'],
                    "created_at":element['created_at'],
                    "account_number":element['account_number'],
                    "account_label":element['account_label'],
                    "ref_bank":element['ref_bank'],
                    "ref_currency":element['ref_currency'],
                })

            extra_data = {}
            # if OutputDataType(output_data_type).value == OutputDataType.DATA_TABLE:
            if not all_data:
                # get max
                max_data = await self.generic_service.count_data_from_collection(
                    collection_key=CollectionKey.CFG_BANK_ACCOUNT_NUMBER,
                    accept_language=self.accept_language,
                    query={
                        "filter__ref_entity_id":ref_entity_id,
                        "filter__ref_bank_id":ref_bank_id,
                        "filter__ref_currency_id":ref_currency_id,
                    }
                )
                extra_data = {
                    "max":max_data,
                    "limit":limit
                }
            return  CustomJSONResponse(
                status_code=status.HTTP_200_OK,
                content={
                    "status_code":status.HTTP_200_OK,
                    "data":formated_bank_accounts,
                    **extra_data
                }
            )
        except Exception as e:
            format_error = format_exception("Error in fetch_bank_accounts", e)
            error_message = self.get_response_message(MessageCategory.EXCEPTIONS, "SYSTEM_ERROR", self.accept_language)
            self.app_debug_print(f"\n\n\n error_message : {error_message} \n\n",True)
            self.app_debug_print(f"\n\n\n format_error : {format_error} \n\n",True)
            return  CustomJSONResponse(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                content={
                    "status_code":status.HTTP_500_INTERNAL_SERVER_ERROR,
                    "data":error_message,
                }
            )
        


    async def create_bank_accounts(
        self,
        request: Request,
        body: dict
    ):
        try:
            # DECODE USER TOKEN
            self.app_debug_print(f"\n\n create_bank_accounts body : {body}\n\n",True)
            user_details = await self.get_user_info(request,self.accept_language)
            api_Consumer = await self.get_api_consumer(request,self.accept_language)
            user_profil = await self.get_user_profil(request,self.accept_language)
            ref_entity_id = body.get('ref_entity_id',None)
            ref_bank_id = body.get('ref_bank_id',None)
            ref_currency_id = body.get('ref_currency_id',None)
            account_number = body.get('account_number',None)
            if not ref_entity_id or not ref_bank_id or not ref_currency_id or not account_number:
                message = self.get_response_message(MessageCategory.COMMON, "MISSING_REF_ENTITY_ID", self.accept_language)
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=message
                )
            # check if already exist
            existing_account = await self.generic_service.fetch_one_from_collection(
                collection_key=CollectionKey.CFG_BANK_ACCOUNT_NUMBER,
                output_data_type=OutputDataType.DEFAULT.value,
                query={
                    "filter__ref_entity_id":ref_entity_id,
                    "filter__ref_bank_id":ref_bank_id,
                    "filter__ref_currency_id":ref_currency_id,
                    "filter__account_number":account_number,
                }
            )
            if existing_account:
                message = self.get_response_message(MessageCategory.COMMON, "BANK_ACCOUNT_ALREADY_EXIST", self.accept_language)
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=message
                )
            result = await self.generic_service.add_data_to_collection(
                collection_key=CollectionKey.CFG_BANK_ACCOUNT_NUMBER,
                data=body
            )
            message = self.get_response_message(MessageCategory.SUCCESS, "DATA_ADD_SUCCESSED", self.accept_language)
            return CustomJSONResponse(
                    status_code=status.HTTP_200_OK,
                    content={
                        "status_code": status.HTTP_200_OK,
                        "message": message,
                    }
                )
        except Exception as e:
            error_message = self.get_response_message(MessageCategory.EXCEPTIONS, "SYSTEM_ERROR", self.accept_language)
            self.app_debug_print(f"\n\n\n error_message : {error_message} \n\n",False)
            return  CustomJSONResponse(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                content={
                    "status_code":status.HTTP_500_INTERNAL_SERVER_ERROR,
                    "data":error_message,
                }
            )


