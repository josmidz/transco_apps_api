

from datetime import datetime, timedelta, timezone
from typing import Any, Dict, Optional

from bson import ObjectId
from fastapi import Body, File, Form, HTTPException, Query, Request, UploadFile, status, BackgroundTasks
import httpx
from pydantic import ValidationError
from app.modules.auth.enums.common import MessageCategory

from app.modules.core.types.response import CustomJSONResponse
from app.modules.core.models.field_translation_keys import DEFAULT_LANGUAGE
from app.modules.core.models.mapping_keys import CollectionKey
from app.modules.expensechain.modules.basic.schemas.expense import ExpenseAccountantCreate, ExpenseEngagementCreate, ExpenseSentToAccountCreate, ExpenseTransactionCreate, ExpenseVerificatorCreate

from app.modules.auth.services.authenticated.authenticated_service import AuthenticatedService
from app.modules.auth.services.password.password_service import PasswordService
from app.modules.core.services.converter.converter_service import ConverterService
from app.modules.core.services.datetime.datetime_service import DatetimeService
from app.modules.core.services.debug.debug_service import DebugService
from app.modules.core.services.device.device_service import DeviceService
from app.modules.core.services.generator.generator_service import GeneratorService
from app.modules.core.services.response.response_service import ResponseService
from app.modules.core.services.sms.sms_service import SmsService
from app.modules.core.enums.type_enum import EExChainInstDesignation, EExpenseAccountType, EExpenseOpsBeneficiaryType, EExpenseOpsPaymentActorType, EExpensePaymentType, EOperationStatusFlag, ESubmissionOperationStatusFlag, ExpenseChainAttachmentFileStatusFlag, ExpenseTransactionStatusFlag, OutputDataType
from app.modules.core.configs.config import settings
import pandas as pd
import io
import os
import uuid
from datetime import datetime
from app.modules.core.services.email_sender.email_sender_service import EMailSenderService
from app.modules.core.services.model.model_service import ModelService
from app.modules.core.services.qrcode.qrcode_service import QrcodeService
from app.modules.core.services.cron.expense_account_validator_service import ExpenseAccountValidatorService
from app.modules.core.services.pdf.pdf_service import PdfService
from app.modules.expensechain.modules.basic.enums.basic_enum import EExpenseOperationStatusFlag

class ExpenseController(
    AuthenticatedService,
    DebugService,
    PasswordService,
    ResponseService,
    ConverterService,
    ModelService,
    SmsService,
    EMailSenderService,
    DeviceService):
    def __init__(self,accept_language: Optional[str] = DEFAULT_LANGUAGE):
        from app.modules.auth.services.login.login_service import LoginService
        from app.modules.core.services.generic.generic_services import GenericService

        self.accept_language = accept_language
        self.generic_service = GenericService(accept_language)
        self.login_service = LoginService(accept_language)
        super().__init__(accept_language)


    async def fetch_org_budget_year(
        self,
        request: Request,
        output_data_type: Optional[OutputDataType] = Query(OutputDataType.DEFAULT, description="Format data for selection"),
        endpoint_call: Optional[bool] = False,
    ):

        # DECODE USER TOKEN
        user_details = await self.get_user_info(request,self.accept_language)
        api_Consumer = await self.get_api_consumer(request,self.accept_language)
        user_profil = await self.get_user_profil(request,self.accept_language)
        # print(f"\n\n user_details['sys_organization_id'] : {user_details['sys_organization_id']} \n\n")
        data = await self.generic_service.fetch_native_query_one_from_collection(
                collection_key=CollectionKey.CFG_BUDGET_YEAR,
                accept_language= self.accept_language,
                native_query={
                "sys_organization_id":ObjectId(user_details['sys_organization_id']),
                "is_current_year":True
                }
        )
        self.app_debug_print(f"\n\n\n\n data >>>>: {data} \n\n\n\n",False)
        if not data:
            return  CustomJSONResponse(
                status_code=status.HTTP_200_OK,
                content={
                    "status_code":status.HTTP_200_OK,
                    "data":data
                }
            )
        currentBudgetYear = await self.generic_service.fetch_native_query_one_from_collection(
                collection_key=CollectionKey.REF_BUDGET_YEAR,
                accept_language= self.accept_language,
                native_query={
                    "_id":ObjectId(data['ref_budget_year_id']),
                }
        )
        period = await self.generic_service.fetch_native_query_one_from_collection(
                collection_key=CollectionKey.REF_PERIOD_TYPE,
                accept_language= self.accept_language,
                native_query={
                    "flag":"trimester",
                }
        )
        self.app_debug_print(f"\n\n\n period : {period} \n\n",False)
        self.app_debug_print(f"\n\n\n\n currentBudgetYear >>>>: {currentBudgetYear} \n\n\n\n",False)
        if not currentBudgetYear or not period:
            message = self.get_response_message(MessageCategory.COMMON, "NO_SUCH_DATA_FOUND", self.accept_language)
            self.app_debug_print(f" missing lastBudgetYear : {message}",)
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=message)

        lastBudgetYear = await self.generic_service.fetch_native_query_one_from_collection(
                collection_key=CollectionKey.REF_BUDGET_YEAR,
                accept_language= self.accept_language,
                native_query={
                    "_id":ObjectId(data['last_year_id']),
                }
        )
        self.app_debug_print(f"\n\n\n\n lastBudgetYear >>>>: {lastBudgetYear} \n\n\n\n",False)
        if not lastBudgetYear:
            message = self.get_response_message(MessageCategory.COMMON, "NO_SUCH_DATA_FOUND", self.accept_language)
            self.app_debug_print(f" missing lastBudgetYear : {message}",)
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=message)

        return  CustomJSONResponse(
            status_code=status.HTTP_200_OK,
            content={
                "status_code":status.HTTP_200_OK,
                "data":{
                    "id":data['id'],
                    "current_year": currentBudgetYear,
                    "previous_year": lastBudgetYear,
                }
            }
        )


    async def add_budget_year(
        self,
        request: Request,
        body: dict = Body(...)
    ):

        try:

            user_details = await self.get_user_info(request,self.accept_language)
            api_Consumer = await self.get_api_consumer(request,self.accept_language)
            user_profil = await self.get_user_profil(request,self.accept_language)

            # DECODE USER TOKEN
            validated = BudgetYearCreate.model_validate(body)
            currentBudgetYear = await self.generic_service.fetch_native_query_one_from_collection(
                    collection_key=CollectionKey.REF_BUDGET_YEAR,
                    accept_language= self.accept_language,
                    native_query={
                        "_id":ObjectId(validated.ref_budget_year_id),
                    }
            )
            if not currentBudgetYear:
                message = self.get_response_message(MessageCategory.COMMON, "NO_SUCH_DATA_FOUND", self.accept_language)
                self.app_debug_print(f" missing lastBudgetYear : {message}",)
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=message)


            lastBudgetYear = await self.generic_service.fetch_native_query_one_from_collection(
                    collection_key=CollectionKey.REF_BUDGET_YEAR,
                    accept_language= self.accept_language,
                    native_query={
                        "_id":ObjectId(validated.last_budget_year_id),
                    }
            )
            if not lastBudgetYear:
                message = self.get_response_message(MessageCategory.COMMON, "NO_SUCH_DATA_FOUND", self.accept_language)
                self.app_debug_print(f" missing lastBudgetYear : {message}",)
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=message)

            data_all = await self.generic_service.fetch_native_query_data_from_collection(
                    collection_key=CollectionKey.CFG_BUDGET_YEAR,
                    accept_language= self.accept_language,
                    all_data=True,
                    native_query={
                        "sys_organization_id":user_details['sys_organization_id'],
                        "is_current_year":True
                    }
            )
            for element in data_all:
                update_data = {
                        "is_current_year":False
                    }
                updated = await self.generic_service.update_data_in_collection(
                    collection_key=CollectionKey.CFG_BUDGET_YEAR,
                    item_id=element['id'],
                    data=update_data
                )
            new_doc = {
                "is_current_year": True,
                "sys_organization_id":user_details['sys_organization_id'],
                "ref_budget_year_id": currentBudgetYear['id'],
                "last_year_id": lastBudgetYear['id'],
            }
            self.app_debug_print(f" new_doc  : {new_doc}",True)
            result = await self.generic_service.upsert_data_to_collection(
                collection_key=CollectionKey.CFG_BUDGET_YEAR,
                filter_data={
                    "sys_organization_id":new_doc['sys_organization_id'],
                    'last_year_id':new_doc['last_year_id'],
                    'ref_budget_year_id':new_doc['ref_budget_year_id']
                },
                update_data=new_doc
            )
            message = self.get_response_message(MessageCategory.SUCCESS, "DATA_ADD_SUCCESSED", self.accept_language)
            return  CustomJSONResponse(
                status_code=status.HTTP_200_OK,
                content={
                    "status_code":status.HTTP_200_OK,
                    "message":message
                }
            )
        except ValidationError as e:
            # Extract error messages and format them into a single line
            errors = e.errors()
            error_messages = []
            for error in errors:
                field = ".".join(map(str, error["loc"]))  # Get the field name (e.g., "body.password")
                msg = error.get("msg", "Invalid value")  # Get the error message
                error_messages.append(f"{field}: {msg}")

            # Join all error messages into a single line
            raise HTTPException(status_code=400, detail="; ".join(error_messages))
        except PermissionError as e:
            raise HTTPException(status_code=403, detail=str(e))
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    # ORG EXPENSE-CHAIN-SECTOR
    async def create_expense_chain_org_sectors(
        self,
        request: Request,
        body: dict = Body(...)
    ):

        try:

            user_details = await self.get_user_info(request,self.accept_language)
            api_Consumer = await self.get_api_consumer(request,self.accept_language)
            user_profil = await self.get_user_profil(request,self.accept_language)

            validated = OrgSectorCreate.model_validate(body)
            check_exist = await self.generic_service.fetch_native_query_one_from_collection(
                    collection_key=CollectionKey.REF_SECTOR,
                    accept_language= self.accept_language,
                    native_query={
                        "sys_organization_id":ObjectId(user_details['sys_organization_id']),
                        "name":str(validated.name).strip().lower()
                    }
            )
            if check_exist:
                message = self.get_response_message(MessageCategory.EXIST_EXCEPTIONS, "ACTUAL_SECTOR_SEEM_TO_EXIST", self.accept_language)
                raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=message)

            new_doc = {
                "name": validated.name,
                "sys_organization_id":user_details['sys_organization_id'],
                "ref_sector_id": validated.ref_sector_id,
                "order_by": validated.order_by,
            }
            self.app_debug_print(f" new_doc sector  : {new_doc}",True)
            result = await self.generic_service.upsert_data_to_collection(
                collection_key=CollectionKey.REF_SECTOR,
                filter_data={
                    "sys_organization_id":new_doc['sys_organization_id'],
                    'ref_sector_id':new_doc['ref_sector_id'],
                    'name':new_doc['name'],
                },
                update_data=new_doc
            )
            message = self.get_response_message(MessageCategory.SUCCESS, "DATA_ADD_SUCCESSED", self.accept_language)
            return  CustomJSONResponse(
                status_code=status.HTTP_200_OK,
                content={
                    "status_code":status.HTTP_200_OK,
                    "message":message
                }
            )
        except ValidationError as e:
            # Extract error messages and format them into a single line
            errors = e.errors()
            error_messages = []
            for error in errors:
                field = ".".join(map(str, error["loc"]))  # Get the field name (e.g., "body.password")
                msg = error.get("msg", "Invalid value")  # Get the error message
                error_messages.append(f"{field}: {msg}")

            # Join all error messages into a single line
            raise HTTPException(status_code=400, detail="; ".join(error_messages))
        except PermissionError as e:
            raise HTTPException(status_code=403, detail=str(e))
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))


    async def fetch_org_expense_chain_sectors(
        self,
        request: Request,
        all_data: Optional[bool] = Query(False, description="Fetch all data"),
        page: Optional[int] = Query(0, description="Page number for pagination"),
        limit: Optional[int] = Query(10, description="Number of items per page"),
        output_data_type: Optional[OutputDataType] = Query(OutputDataType.DEFAULT, description="Format data for selection"),
        endpoint_call: Optional[bool] = False,
    ):

        # DECODE USER TOKEN
        user_details = await self.get_user_info(request,self.accept_language)
        api_Consumer = await self.get_api_consumer(request,self.accept_language)
        user_profil = await self.get_user_profil(request,self.accept_language)

        # Convert query parameters to dictionary and handle type conversions
        raw_query_params: Dict[str, str] = dict(request.query_params)

        # ADD STATIC FILTER
        raw_query_params = {
            **raw_query_params,
            "filter__sys_organization_id": user_details['sys_organization_id']
        }

        query_params = self.convert_query_params(raw_query_params)

        # Fetch data from the collection using CollectionKey
        data = await self.generic_service.fetch_data_from_collection(
            collection_key=CollectionKey.REF_SECTOR,
            all_data=all_data,
            page=page,
            limit=limit,
            output_data_type=OutputDataType(output_data_type).value,
            accept_language= self.accept_language,
            query={
                **query_params
            }
        )
        self.app_debug_print(f"Query data: {len(data)}",False)
        extra_data = {}
        # if OutputDataType(output_data_type).value == OutputDataType.DATA_TABLE:
        if not all_data:
            # get max
            max_data = await self.generic_service.fetch_data_from_collection(
                collection_key=CollectionKey.REF_SECTOR,
                all_data=True,
                output_data_type=OutputDataType(output_data_type).value,
                accept_language= self.accept_language,
                query={
                    **query_params
                }
            )
            extra_data = {
                "max":max_data,
                "limit":limit
            }

        return CustomJSONResponse(
            status_code=status.HTTP_200_OK,
            content={
                "status_code": status.HTTP_200_OK,
                "message": "Data fetched successfully",
                "data": data,
                **extra_data
            }
        )

    async def add_budget_prevision_period_type(
        self,
        request: Request,
        body: dict = Body(...)
    ):

        validated = OrgPeriodTypeCreate.model_validate(body)
        # DECODE USER TOKEN
        user_details = await self.get_user_info(request,self.accept_language)
        api_Consumer = await self.get_api_consumer(request,self.accept_language)
        user_profil = await self.get_user_profil(request,self.accept_language)

        # print(f"\n\n user_details['sys_organization_id'] : {user_details['sys_organization_id']} \n\n")
        data = await self.generic_service.fetch_native_query_one_from_collection(
                collection_key=CollectionKey.CFG_BUDGET_YEAR,
                accept_language= self.accept_language,
                native_query={
                "sys_organization_id":ObjectId(user_details['sys_organization_id']),
                "is_current_year":True
                }
        )
        self.app_debug_print(f"\n\n\n\n data >>>>: {data} \n\n\n\n",False)
        if not data:
            return  CustomJSONResponse(
                status_code=status.HTTP_200_OK,
                content={
                    "status_code":status.HTTP_200_OK,
                    "data":data
                }
            )
        currentBudgetYear = await self.generic_service.fetch_native_query_one_from_collection(
                collection_key=CollectionKey.REF_BUDGET_YEAR,
                accept_language= self.accept_language,
                native_query={
                    "_id":ObjectId(data['ref_budget_year_id']),
                }
        )
        period = await self.generic_service.fetch_native_query_one_from_collection(
                collection_key=CollectionKey.REF_PERIOD_TYPE,
                accept_language= self.accept_language,
                native_query={
                    "_id":ObjectId(validated.ref_period_type_id),
                }
        )
        self.app_debug_print(f"\n\n\n period : {period} \n\n",True)
        self.app_debug_print(f"\n\n\n\n currentBudgetYear >>>>: {currentBudgetYear} \n\n\n\n",True)
        if not currentBudgetYear or not period:
            message = self.get_response_message(MessageCategory.COMMON, "NO_SUCH_DATA_FOUND", self.accept_language)
            self.app_debug_print(f" missing lastBudgetYear : {message}",)
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=message)


        # DUMMY DATA
        save_info = {
            "sys_organization_id":user_details['sys_organization_id'],
            "ref_period_type_id":period['id'],
            "ref_budget_year_id":currentBudgetYear['id'],
        }
        self.app_debug_print(f"\n\n\n save_info : {save_info} \n\n",True)
        saved = await self.generic_service.upsert_data_to_collection(
            collection_key=CollectionKey.CFG_ORGANIZATION_PERIOD_TYPE,
            filter_data={
                "ref_budget_year_id":save_info['ref_budget_year_id'],
                "sys_organization_id":save_info['sys_organization_id'],
            },
            update_data=save_info
        )
        self.app_debug_print(f"\n\n\n ORGANIZATION_PERIOD saved: {saved} \n\n",True)
        saved_id  = saved if isinstance(saved,str) else saved['id']

        # year = 2025
        # semesters = get_trimester_periods(year)
        for index,item in enumerate(validated.shared_period):
            if period['flag'] == 'trimester':
                if index == 0:
                    item_info = {
                        "label":"premier trimestre",
                        "start_date":item.start_date,
                        "end_date":item.end_date,
                        "cfg_organization_period_type_id":saved_id,
                    }
                elif index == 1:
                    item_info = {
                        "label":"deuxième trimestre",
                        "start_date":item.start_date,
                        "end_date":item.end_date,
                        "cfg_organization_period_type_id":saved_id,
                    }
                elif index == 2:
                    item_info = {
                        "label":"troisième trimestre",
                        "start_date":item.start_date,
                        "end_date":item.end_date,
                        "cfg_organization_period_type_id":saved_id,
                    }
                elif index == 3:
                    item_info = {
                        "label":"quatrième trimestre",
                        "start_date":item.start_date,
                        "end_date":item.end_date,
                        "cfg_organization_period_type_id":saved_id,
                    }

            if period['flag'] == 'half_year':
                if index == 0:
                    item_info = {
                        "label":"premier semestre",
                        "start_date":item.start_date,
                        "end_date":item.end_date,
                        "cfg_organization_period_type_id":saved_id,
                    }
                elif index == 1:
                    item_info = {
                        "label":"deuxième semestre",
                        "start_date":item.start_date,
                        "end_date":item.end_date,
                        "cfg_organization_period_type_id":saved_id,
                    }
            if period['flag'] == 'annually':
                if index == 0:
                    item_info = {
                        "label":"premier mois",
                        "start_date":item.start_date,
                        "end_date":item.end_date,
                        "cfg_organization_period_type_id":saved_id,
                    }
                elif index == 1:
                    item_info = {
                        "label":"deuxième mois",
                        "start_date":item.start_date,
                        "end_date":item.end_date,
                        "cfg_organization_period_type_id":saved_id,
                    }
                elif index == 2:
                    item_info = {
                        "label":"troisième mois",
                        "start_date":item.start_date,
                        "end_date":item.end_date,
                        "cfg_organization_period_type_id":saved_id,
                    }
                elif index == 3:
                    item_info = {
                        "label":"quatrième mois",
                        "start_date":item.start_date,
                        "end_date":item.end_date,
                        "cfg_organization_period_type_id":saved_id,
                    }
                elif index == 4:
                    item_info = {
                        "label":"cinquième mois",
                        "start_date":item.start_date,
                        "end_date":item.end_date,
                        "cfg_organization_period_type_id":saved_id,
                    }
                elif index == 5:
                    item_info = {
                        "label":"sixième mois",
                        "start_date":item.start_date,
                        "end_date":item.end_date,
                        "cfg_organization_period_type_id":saved_id,
                    }
                elif index == 6:
                    item_info = {
                        "label":"septième mois",
                        "start_date":item.start_date,
                        "end_date":item.end_date,
                        "cfg_organization_period_type_id":saved_id,
                    }
                elif index == 7:
                    item_info = {
                        "label":"huitième mois",
                        "start_date":item.start_date,
                        "end_date":item.end_date,
                        "cfg_organization_period_type_id":saved_id,
                    }
                elif index == 8:
                    item_info = {
                        "label":"neuvième mois",
                        "start_date":item.start_date,
                        "end_date":item.end_date,
                        "cfg_organization_period_type_id":saved_id,
                    }
                elif index == 9:
                    item_info = {
                        "label":"dixième mois",
                        "start_date":item.start_date,
                        "end_date":item.end_date,
                        "cfg_organization_period_type_id":saved_id,
                    }
                elif index == 10:
                    item_info = {
                        "label":"onzième mois",
                        "start_date":item.start_date,
                        "end_date":item.end_date,
                        "cfg_organization_period_type_id":saved_id,
                    }
                elif index == 11:
                    item_info = {
                        "label":"douzième mois",
                        "start_date":item.start_date,
                        "end_date":item.end_date,
                        "cfg_organization_period_type_id":saved_id,
                    }
            saved = await self.generic_service.upsert_data_to_collection(
                collection_key=CollectionKey.CFG_ORGANIZATION_SHARED_PERIOD,
                filter_data={
                    "cfg_organization_period_type_id":item_info['cfg_organization_period_type_id'],
                    "start_date":item_info['start_date'],
                },
                update_data=item_info
            )

        message = self.get_response_message(MessageCategory.SUCCESS, "DATA_ADD_SUCCESSED", self.accept_language)
        return  CustomJSONResponse(
            status_code=status.HTTP_201_CREATED,
            content={
                "status_code":status.HTTP_201_CREATED,
                "message":message
            }
        )

    async def fetch_budget_prevision_period_types(
        self,
        request: Request,
        output_data_type: Optional[OutputDataType] = Query(OutputDataType.DEFAULT, description="Format data for selection"),
        endpoint_call: Optional[bool] = False,
    ):
        # DECODE USER TOKEN
        user_details = await self.get_user_info(request,self.accept_language)
        api_Consumer = await self.get_api_consumer(request,self.accept_language)
        user_profil = await self.get_user_profil(request,self.accept_language)

        data = await self.generic_service.fetch_native_query_one_from_collection(
                collection_key=CollectionKey.CFG_BUDGET_YEAR,
                accept_language= self.accept_language,
                native_query={
                "sys_organization_id":ObjectId(user_details['sys_organization_id']),
                "is_current_year":True
                }
        )
        self.app_debug_print(f"\n\n\n\n data >>>>: {data} \n\n\n\n",False)
        if not data:
            return  CustomJSONResponse(
                status_code=status.HTTP_200_OK,
                content={
                    "status_code":status.HTTP_200_OK,
                    "data":data
                }
            )
        currentBudgetYear = await self.generic_service.fetch_native_query_one_from_collection(
                collection_key=CollectionKey.REF_BUDGET_YEAR,
                accept_language= self.accept_language,
                native_query={
                    "_id":ObjectId(data['ref_budget_year_id']),
                }
        )
        self.app_debug_print(f"\n\n\n\n currentBudgetYear >>>>: {currentBudgetYear} \n\n\n\n",False)
        if not currentBudgetYear:
            message = self.get_response_message(MessageCategory.COMMON, "NO_SUCH_DATA_FOUND", self.accept_language)
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=message)

        pipeline = [
            {
                '$lookup': {
                    'from': f"{CollectionKey.REF_PERIOD_TYPE.model_name}",
                    'localField': 'ref_period_type_id',
                    'foreignField': '_id',
                    'as': 'unwind__ref_period_type'
                }
            }, {
                '$unwind': {
                    'path': '$unwind__ref_period_type',
                    'preserveNullAndEmptyArrays': True
                }
            }, {
                '$lookup': {
                    'from': f"{CollectionKey.CFG_ORGANIZATION_SHARED_PERIOD.model_name}",
                    'localField': '_id',
                    'foreignField': 'cfg_organization_period_type_id',
                    'as': 'unwind__cfg_organization_shared_period'
                }
            }, {
                '$match': {
                    'sys_organization_id': ObjectId(user_details['sys_organization_id']),
                    'ref_budget_year_id': ObjectId(currentBudgetYear['id'])
                }
            }
        ]
        # print(f"\n\n pipeline : {pipeline}")
        infos = await self.generic_service.fetch_native_aggregate_data_from_collection(
            collection_key=CollectionKey.CFG_ORGANIZATION_PERIOD_TYPE,
            output_data_type=output_data_type,
            accept_language= self.accept_language,
            pipeline=pipeline,
        )

        if not infos:
            return  CustomJSONResponse(
                status_code=status.HTTP_200_OK,
                content={
                    "status_code":status.HTTP_200_OK,
                    "data":None
                }
            )
        return  CustomJSONResponse(
            status_code=status.HTTP_200_OK,
            content={
                "status_code":status.HTTP_200_OK,
                "data": infos[0] if len(infos) > 0 else None
            }
        )

    async def fetch_expense_process_datas(
        self,
        request: Request,
        output_data_type: Optional[OutputDataType] = Query(OutputDataType.DEFAULT, description="Format data for selection"),
        endpoint_call: Optional[bool] = False,
    ):
        try:
            # DECODE USER TOKEN
            user_details = await self.get_user_info(request,self.accept_language)
            api_Consumer = await self.get_api_consumer(request,self.accept_language)
            user_profil = await self.get_user_profil(request,self.accept_language)

            attach_doc_types = await self.generic_service.fetch_data_from_collection(
                collection_key=CollectionKey.OPS_EXPENSE_ATTACH_DOC_TYPE,
                all_data=True,
                page=0,
                limit=10,
                output_data_type=OutputDataType.INPUT_SELECT,
                accept_language= self.accept_language,
                query={
                    "filter__sys_organization_id":user_details['sys_organization_id'],
                    "filter__is_activated":True,
                }
            )
            today = datetime.today()
            expense_number = GeneratorService.generate_otp(length=8)
            today = datetime.today()
            list_of_currencies = await self.generic_service.fetch_data_from_collection(
                collection_key=CollectionKey.REF_CURRENCY,
                all_data=True,
                page=0,
                limit=10,
                output_data_type=OutputDataType.INPUT_SELECT,
                accept_language= self.accept_language,
                query={
                    "filter__is_activated": True,
                }
            )
            # OPS_EXPENSE_VERIFICATOR
            expense_verificator_pipeline = [
                {
                    '$lookup': {
                        'from': f"{CollectionKey.SYS_ORGANIZATION_AGENT.model_name}",
                        'localField': 'sys_organization_agent_id',
                        'foreignField': '_id',
                        'as': 'unwind__sys_organization_agent'
                    }
                }, {
                    '$unwind': {
                        'path': '$unwind__sys_organization_agent',
                        'preserveNullAndEmptyArrays': True
                    }
                },
                {
                    '$lookup': {
                        'from': f"{CollectionKey.CFG_FUNCTION.model_name}",
                        'localField': 'unwind__sys_organization_agent.cfg_function_id',
                        'foreignField': '_id',
                        'as': 'unwind__cfg_function'
                    }
                }, {
                    '$unwind': {
                        'path': '$unwind__cfg_function',
                        'preserveNullAndEmptyArrays': True
                    }
                },
                {
                    '$lookup': {
                        'from': f"{CollectionKey.CFG_GRADE.model_name}",
                        'localField': 'unwind__sys_organization_agent.cfg_grade_id',
                        'foreignField': '_id',
                        'as': 'unwind__cfg_grade'
                    }
                }, {
                    '$unwind': {
                        'path': '$unwind__cfg_grade',
                        'preserveNullAndEmptyArrays': True
                    }
                },
                {
                    '$lookup': {
                        'from': f"{CollectionKey.SYS_PERSON.model_name}",
                        'localField': 'unwind__sys_organization_agent.sys_person_id',
                        'foreignField': '_id',
                        'as': 'unwind__sys_person'
                    }
                }, {
                    '$unwind': {
                        'path': '$unwind__sys_person',
                        'preserveNullAndEmptyArrays': True
                    }
                },
                {
                    '$match': {
                        'sys_organization_id': ObjectId(user_details['sys_organization_id']),
                    }
                }
            ]

            # print(f"\n\n pipeline : {pipeline}")
            public_accountans = await self.generic_service.fetch_native_aggregate_data_from_collection(
                collection_key=CollectionKey.OPS_EXPENSE_VERIFICATOR,
                output_data_type=output_data_type,
                accept_language= self.accept_language,
                pipeline=expense_verificator_pipeline,
            )
            list_of_legal_beneficiaries = await self.generic_service.fetch_data_from_collection(
                collection_key=CollectionKey.CFG_LEGAL_BENEFICIARY,
                all_data=True,
                page=0,
                limit=10,
                output_data_type=OutputDataType.DATA_TABLE,
                accept_language= self.accept_language,
                query={
                    "filter__sys_organization_id":user_details['sys_organization_id'],
                    "include__parent___banks___as___bank___local__key____id___foreign__key___ref_bank_id":''
                }
            )

            list_of_physical_beneficiaries = await self.generic_service.fetch_data_from_collection(
                collection_key=CollectionKey.CFG_PHYSICAL_BENEFICIARY,
                all_data=True,
                page=0,
                limit=10,
                output_data_type=OutputDataType.DATA_TABLE,
                accept_language= self.accept_language,
                query={
                    "filter__sys_organization_id":user_details['sys_organization_id'],
                    # "include__parent___persons___as___person___local__key____id___foreign__key___sys_person_id":''
                }
            )
            # list_of_agent_beneficiaries = await self.generic_service.fetch_data_from_collection(
            #     collection_key=CollectionKey.SYS_ORGANIZATION_AGENT,
            #     all_data=True,
            #     page=0,
            #     limit=10,
            #     output_data_type=OutputDataType.DATA_TABLE,
            #     accept_language= self.accept_language,
            #     query={
            #         "filter__sys_organization_id":user_details['sys_organization_id'],
            #         "include__parent___persons___as___person___local__key____id___foreign__key___sys_person_id":''
            #     }
            # )



            return  CustomJSONResponse(
                status_code=status.HTTP_200_OK,
                content={
                    "status_code":status.HTTP_200_OK,
                    "data":{
                        "attach_doc_types":attach_doc_types,
                        "expense_number":f"{expense_number}", # numero dossier
                        "opening_date":today, # date d'ouverture du dossier
                        "list_of_legal_beneficiaries":list_of_legal_beneficiaries,
                        "list_of_currencies":list_of_currencies,
                        "list_of_physical_beneficiaries":list_of_physical_beneficiaries,
                    }
                }
            )

        except Exception as e:
            self.app_debug_print(f"Error logged in : {e}",True)
            # Get translated message
            message = self.get_response_message(MessageCategory.EXCEPTIONS, "INTERNAL_ERROR", self.accept_language)
            # Check if the exception is an HTTPException
            if isinstance(e, HTTPException):
                raise HTTPException(
                    status_code=e.status_code,
                    detail=e.detail or message
                )
            else:

                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail=message
                )

    async def add_expense_chain(
        self,
        request: Request,
        body: dict = Body(...)
    ):
        self.app_debug_print(f"\n\n\n submit-expenses-chain : {body}\n\n\n",False)
        user_details = await self.get_user_info(request,self.accept_language)
        api_Consumer = await self.get_api_consumer(request,self.accept_language)
        user_profil = await self.get_user_profil(request,self.accept_language)

        validated_body = ExpenseEngagementCreate.model_validate(body)

        currency = await self.generic_service.fetch_native_query_one_from_collection(
                collection_key=CollectionKey.REF_CURRENCY,
                accept_language= self.accept_language,
                native_query={
                    "_id":ObjectId(validated_body.ref_currency_id),
                }
        )
        if not currency :
            message = self.get_response_message(MessageCategory.NOT_FOUND, "NO_SUCH_CURRENCY_DATA_FOUND", self.accept_language)
            raise HTTPException(status_code=404, detail=message)

         
        opening_date = None
        if validated_body.opening_date:
            try:
                # Try to parse the opening_date string
                opening_date = datetime.fromisoformat(validated_body.opening_date.replace('Z', '+00:00'))
            except (ValueError, AttributeError):
                # If parsing fails, use current datetime
                opening_date = datetime.now(timezone.utc)
        else:
            # If no opening_date provided, use current datetime
            opening_date = datetime.now(timezone.utc)

        case_number = GeneratorService.generate_otp(length=10)
        if validated_body.case_number is not None:
            case_number = validated_body.case_number

        # FETCH OPERATION STEP FROM FLAT validated_body.submission_status
        cfg_expense_step = await self.generic_service.fetch_one_from_collection(
            collection_key=CollectionKey.CFG_BASIC_EXPENSE_STEPS,
            output_data_type=OutputDataType.DEFAULT.value,
            query={
                "filter__sys_organization_id":user_details['sys_organization_id'],
                "filter__flag":EExpenseOperationStatusFlag.DRAFT.value,
            }
        )
        if not cfg_expense_step:
            message = self.get_response_message(MessageCategory.NOT_FOUND, "NO_SUCH_EXPENSE_STEP_FOUND", self.accept_language)
            raise HTTPException(status_code=404, detail=message)

        data = {
            "created_by_id": user_details['id'],
            'ref_basic_expense_step_id':cfg_expense_step['ref_basic_expense_step_id'],
            'case_number':case_number,
            'opening_date':opening_date,
            'classification_status':validated_body.priority,
            "sys_organization_id": user_details['sys_organization_id'],
            "total_amount": validated_body.total_amount,
            "remains_amount": validated_body.total_amount,
            'status':EExpenseOperationStatusFlag.DRAFT.value,
            "ref_currency_id": validated_body.ref_currency_id,
            "submission_status": validated_body.submission_status,
            "status": validated_body.status,
            "operation_motif": validated_body.operation_motif,
            "cfg_legal_beneficiary_id": validated_body.cfg_legal_beneficiary_id if ObjectId.is_valid(validated_body.cfg_legal_beneficiary_id) else None,
            "cfg_physical_beneficiary_id": validated_body.cfg_physical_beneficiary_id if ObjectId.is_valid(validated_body.cfg_physical_beneficiary_id) else None,
            "sys_organization_agent_id": validated_body.sys_organization_agent_id if ObjectId.is_valid(validated_body.sys_organization_agent_id) else None,
            "expense_beneficiary_type": validated_body.expense_beneficiary_type
        }
        saved_OPS_EXPENSE_OPERATION = await self.generic_service.add_data_to_collection(CollectionKey.OPS_EXPENSE_OPERATION, data)
        saved_ops_expense_operation_id = saved_OPS_EXPENSE_OPERATION if isinstance(saved_OPS_EXPENSE_OPERATION,str) else saved_OPS_EXPENSE_OPERATION['id']

        # SAVE PAYMENT PROGRESS
        data_payment_progress = {
            'expense_operation_id':saved_ops_expense_operation_id,
            'expense_step_id':cfg_expense_step['ref_basic_expense_step_id'],
            'is_completed':False,
            # 'completed_at':datetime.now(timezone.utc),
            'completed_by_id':user_details['id'],
        }
        saved_payment_progress = await self.generic_service.add_data_to_collection(CollectionKey.OPS_EXPENSE_PAYMENT_PROGRESS, data_payment_progress)

        # ADD LIST
        expense_amounts_created_list = []
        for amount_data in validated_body.expense_amounts:
            data_amount = {
                'amount':amount_data.amount,
                'expense_nature':amount_data.expense_nature,
                'ref_currency_id':amount_data.ref_currency_id,
                'ops_expense_operation_id':saved_ops_expense_operation_id,
            }
            saved_expense_amount = await self.generic_service.add_data_to_collection(CollectionKey.OPS_EXPENSE_AMOUNT, data_amount)
            saved_expense_amount_id = saved_expense_amount if isinstance(saved_expense_amount,str) else saved_expense_amount['id']
            expense_amounts_created_list.append({
                'temp_id': amount_data.temp_id,
                'ops_expense_operation_id': saved_ops_expense_operation_id,
                'ops_expense_amount_id':saved_expense_amount_id,
            }) 
        # ADD COMMENTS
        for comment in validated_body.comments:
            self.app_debug_print(f"\n\n\n comment : {comment}\n\n\n",True)
            comment_data = {
                "ops_expense_operation_id":saved_ops_expense_operation_id,
                "comment":comment.comment,
                "sys_user_id":user_details['id'],
                "sys_organization_id":user_details['sys_organization_id'],
            }
            self.app_debug_print(f"\n\n\n comment_data : {comment_data}\n\n\n",True)
            saved = await self.generic_service.add_data_to_collection(CollectionKey.OPS_EXPENSE_COMMENT, comment_data)
        message = self.get_response_message(MessageCategory.SUCCESS, "DATA_ADD_SUCCESSED", self.accept_language)
 
        return  CustomJSONResponse(
                status_code=status.HTTP_200_OK,
                content={
                    "status_code":status.HTTP_200_OK,
                    "data":{
                        # 'id':saved_ops_expense_operation_id,
                        'list_of_online_record':expense_amounts_created_list,
                        'download_url':''
                    },
                    "message":message
                }
            )
    async def submit_to_payment_expenses(
        self,
        request: Request,
        background_tasks: BackgroundTasks,
        body: dict = Body(...)
    ):
        user_details = await self.get_user_info(request,self.accept_language)
        api_Consumer = await self.get_api_consumer(request,self.accept_language)
        user_profil = await self.get_user_profil(request,self.accept_language)


        item_id = request.query_params.get('item_id',None)
        if not item_id:
            message = self.get_response_message(MessageCategory.EXCEPTIONS, "ITEM_ID_REQUIRED", self.accept_language)
            raise HTTPException(status_code=400, detail=message)

        to_bepaid_at = body.get('paid_at',None)
        if not to_bepaid_at:
            message = self.get_response_message(MessageCategory.EXCEPTIONS, "PAID_AT_REQUIRED", self.accept_language)
            raise HTTPException(status_code=400, detail=message)

        operation = await self.generic_service.fetch_native_query_one_from_collection(
                collection_key=CollectionKey.OPS_EXPENSE_OPERATION,
                accept_language= self.accept_language,
                native_query={
                    "_id":ObjectId(item_id),
                }
        )
        if not operation :
            message = self.get_response_message(MessageCategory.NOT_FOUND, "NO_SUCH_DATA_DATA_FOUND", self.accept_language)
            raise HTTPException(status_code=404, detail=message)
        
        currency = await self.generic_service.fetch_native_query_one_from_collection(
                collection_key=CollectionKey.REF_CURRENCY,
                accept_language= self.accept_language,
                native_query={
                    "_id":ObjectId(operation['ref_currency_id']),
                }
        )
        if not currency:
            message = self.get_response_message(MessageCategory.NOT_FOUND, "NO_SUCH_DATA_DATA_FOUND", self.accept_language)
            raise HTTPException(status_code=404, detail=message)

        # FETCH PENDING PAYMENT STEP
        pending_payment_step = await self.generic_service.fetch_one_from_collection(
            collection_key=CollectionKey.CFG_BASIC_EXPENSE_STEPS,
            output_data_type=OutputDataType.DEFAULT.value,
            query={
                "filter__sys_organization_id":user_details['sys_organization_id'],
                "filter__flag":EExpenseOperationStatusFlag.PENDING_PAYMENT.value,
            }
        )
        if not pending_payment_step:
            message = self.get_response_message(MessageCategory.NOT_FOUND, "NO_SUCH_EXPENSE_STEP_FOUND", self.accept_language)
            raise HTTPException(status_code=404, detail=message)

        # COMPLETE THE PREVIOUS STEP
        payment_progress = await self.generic_service.fetch_one_from_collection(
            collection_key=CollectionKey.OPS_EXPENSE_PAYMENT_PROGRESS,
            output_data_type=OutputDataType.DEFAULT.value,
            query={
                "filter__expense_operation_id":item_id,
                "filter__expense_step_id":operation['ref_basic_expense_step_id'],
            }
        )
        if payment_progress:
            payment_progress_update_data = {
                "is_completed":True,
                "completed_at":datetime.now(timezone.utc),
                "completed_by_id":user_details['id'],
            }
            await self.generic_service.update_data_in_collection(
                collection_key=CollectionKey.OPS_EXPENSE_PAYMENT_PROGRESS,
                data=payment_progress_update_data,
                item_id=payment_progress['id']
            )

        # UPDATE OPERATION native_query
        data = {
            "status":EExpenseOperationStatusFlag.PENDING_PAYMENT.value,
            "have_to_be_paid_at":to_bepaid_at,
            "ref_basic_expense_step_id":pending_payment_step['ref_basic_expense_step_id'],
        }
        updated_operation = await self.generic_service.update_data_in_collection(
            collection_key=CollectionKey.OPS_EXPENSE_OPERATION,
            data=data,
            item_id=item_id
        )
        # CREATE PAYMENT STEP
        data_payment_progress = {
            'expense_operation_id':item_id,
            'expense_step_id':pending_payment_step['ref_basic_expense_step_id'],
            'is_completed':False,
            # 'completed_at':datetime.now(timezone.utc),
            'completed_by_id':user_details['id'],
        }
        saved_payment_progress = await self.generic_service.add_data_to_collection(CollectionKey.OPS_EXPENSE_PAYMENT_PROGRESS, data_payment_progress)

        print(f"\n\n\n\n updated_operation : {updated_operation}\n\n\n\n")
        last_message_success = None
        # Check the update result properly
        if hasattr(updated_operation, 'acknowledged') and updated_operation.acknowledged:
            # Check if document was actually modified
            if hasattr(updated_operation, 'nModified') and updated_operation.nModified > 0:
                last_message_success = self.get_response_message(MessageCategory.SUCCESS, "DATA_UPDATED_SUCCESSFULLY", self.accept_language)
                # return CustomJSONResponse(
                #     status_code=status.HTTP_200_OK,
                #     content={
                #         "status_code": status.HTTP_200_OK,
                #         "data": {},
                #         "message": message
                #     }
                # )
            # Document exists but wasn't modified (likely already has the same status)
            elif hasattr(updated_operation, 'updatedExisting') and updated_operation.updatedExisting:
                message = self.get_response_message(MessageCategory.SUCCESS, "DATA_ALREADY_UP_TO_DATE", self.accept_language)
                return CustomJSONResponse(
                    status_code=status.HTTP_200_OK,
                    content={
                        "status_code": status.HTTP_200_OK,
                        "data": {},
                        "message": message
                    }
                )
            elif hasattr(updated_operation, 'nModified') and updated_operation.nModified == 0:
                # If no documents were found or update failed
                message = self.get_response_message(MessageCategory.NOT_FOUND, "NO_SUCH_DATA_DATA_FOUND", self.accept_language)
                raise HTTPException(status_code=404, detail=message)
        
  
        # GENERATE PDFT DOCUMENT
        download_file_url_composed = None
        # if validated_body.submission_status == ESubmissionOperationStatusFlag.SUBMITED:
        qr_generator = QrcodeService()
        datetime_service = DatetimeService(self.accept_language)
        file_generated_uuid = GeneratorService.generate_composed_id()
        file_generated_url = f"{settings.MAIN_APP_BASE_URL}/static/files/viewfiles/{file_generated_uuid}"
        self.app_debug_print(f"\n\n\n file_generated_url : {file_generated_url}\n\n\n",True)
        # Define dynamic data
        qr_base64 = qr_generator.generate_qr_code(file_generated_url, base64_encoded=True)
        # voucher_date = datetime_service.format_date_with_locale(date=datetime.now(), add_time=False,locale_code='en')
        # start_period_date = datetime_service.format_date_with_locale(date=datetime.now(), add_time=False,locale_code='en')
        # end_period_date = datetime_service.format_date_with_locale(date=datetime.now(), add_time=False,locale_code='en')
        submiting_date = datetime_service.format_date_with_locale(date=operation['created_at'], add_time=True,locale_code='en')
        opering_date = datetime_service.format_date_with_locale(date=operation.get('opening_date',operation['created_at']), add_time=True,locale_code='en')

        case_number = operation['case_number']
        # voucher_number = validated_body.voucher_number
        total_amount = operation['total_amount']
        currency_code = f"{currency['code']}".upper()
        currency_name = currency['name']
        day_count_from_opening_date = datetime_service.day_count_from_now(
            target_date=operation['created_at'],  # Only pass once as a keyword argument
            accept_language=self.accept_language
        )
        # day_count_from_opening_date = datetime_service.day_count_from_now(target_date=datetime.now(),accept_language=self.accept_language)
        amount_in_letter = self.amount_to_letters(total_amount, self.accept_language)
        self.app_debug_print(f"genete file from given data")
        # generate_pdft_document(data) # replace with actual implementation

        # Import TranslationService lazily to avoid circular imports.
        from app.modules.core.services.translation.translation_service import TranslationService
        drc_republic = await TranslationService.get_static_heading_title_translation("DRC_REPUBLIC",self.accept_language)
        budget_ministere = await  TranslationService.get_static_heading_title_translation("BUDGET_MINISTRY",self.accept_language)
        sub_kivu_province = await  TranslationService.get_static_heading_title_translation("SUB_KIVU_PROVINCE",self.accept_language)
        expense_chain_title = await  TranslationService.get_static_heading_title_translation("EXPENSE_CHAIN_TITLE",self.accept_language)
        electronic_engagement_expense = await  TranslationService.get_static_heading_title_translation("ELECTRONIC_COMMITMENT_FORM",self.accept_language)
        expendire_case_no =  await TranslationService.get_static_heading_title_translation("EXPENDITURE_CASE_NO",self.accept_language)
        voucher_no = await  TranslationService.get_static_heading_title_translation("VOUCHER_NO",self.accept_language)
        expense_commitment_date =  await TranslationService.get_static_heading_title_translation("EXPENSE_COMMITMENT_DATE",self.accept_language)
        opening_date = await  TranslationService.get_static_heading_title_translation("OPENING_DATE",self.accept_language)

        imputations = []
        expense_amounts_list = await self.generic_service.fetch_data_from_collection(
            collection_key=CollectionKey.OPS_EXPENSE_AMOUNT,
            all_data=True,
            page=0,
            limit=10,
            output_data_type=OutputDataType.DEFAULT.value,
            accept_language= self.accept_language,
            query={
                "filter__ops_expense_operation_id":operation['id'],
            }
        )
        for amount_data in expense_amounts_list:
            currency = await self.generic_service.fetch_one_from_collection(
                collection_key=CollectionKey.REF_CURRENCY,
                output_data_type=OutputDataType.DEFAULT.value,
                accept_language=self.accept_language,
                query={
                    "filter___id":amount_data['ref_currency_id']
                }
            )
            imputations.append({
                "expended_amount":{
                    "display_title":"Montant dépensé",
                    "display_value":f"{amount_data['amount']} {currency['code'] if currency else ''}"
                },
                "expense_reason":{
                    "display_title":"Nature de la dépense",
                    "display_value":f"{amount_data['expense_nature']}"
                }
            })

        # Fetch user signature from CFG_USER_SIGNATURE collection for BDE document
        user_signature_url = None
        try:
            user_signature = await self.generic_service.fetch_one_from_collection(
                collection_key=CollectionKey.CFG_USER_SIGNATURE,
                output_data_type=OutputDataType.DEFAULT,
                accept_language=self.accept_language,
                query={
                    "filter__sys_user_id": user_details['id'],
                    "filter__is_configured": True
                }
            )
            print(f"DEBUG - INIT user_details: {user_details['id']}")
            print(f"DEBUG - INIT SIGNATURE: {user_signature}")
            if user_signature:
                # Fetch the signature file details
                signature_file = await self.generic_service.fetch_one_from_collection(
                    collection_key=CollectionKey.ARCH_FILE,
                    output_data_type=OutputDataType.DEFAULT,
                    accept_language=self.accept_language,
                    query={
                        "filter___id": str(user_signature['arch_file_id'])
                    }
                )

                if signature_file and signature_file.get('remote_arch_file_url'):
                    user_signature_url = signature_file['remote_arch_file_url']
                    print(f"DEBUG - Found user signature for BDE: {user_signature_url}")
                else:
                    print(f"DEBUG - BDE signature file not found or no URL available")
            else:
                print(f"DEBUG - No user signature configured for BDE")

        except Exception as e:
            print(f"DEBUG - Error fetching user signature for BDE: {e}")
            # Continue without signature if there's an error

        beneficiary_data = {}
        sys_organization_agent_id = operation.get('sys_organization_agent_id',None)
        cfg_legal_beneficiary_id = operation.get('cfg_legal_beneficiary_id',None)
        cfg_physical_beneficiary_id = operation.get('cfg_physical_beneficiary_id',None)
        if operation['expense_beneficiary_type'] == EExpenseOpsBeneficiaryType.AGENT_BENEFICIARY:
            print(f"DEBUG - INIT AGENT BENEFICIARY")
            agent_beneficiary_info = await self.generic_service.fetch_one_from_collection(
                collection_key=CollectionKey.SYS_ORGANIZATION_AGENT,
                output_data_type=OutputDataType.DEFAULT,
                accept_language=DEFAULT_LANGUAGE,
                query={
                    "filter___id": sys_organization_agent_id
                }
            )
            agent_beneficiary_info = {} if agent_beneficiary_info is None else agent_beneficiary_info
            beneficiary_data = {
                "type":"agent_beneficiary",
                "type_lbl":"Agent",
                "id_number":agent_beneficiary_info.get('identifier',''),
                "address":agent_beneficiary_info.get('address',''),
                "phone_number":agent_beneficiary_info.get('phone_number',''),
                "email":agent_beneficiary_info.get('email_address',''),
            }
        elif operation['expense_beneficiary_type'] == EExpenseOpsBeneficiaryType.LEGAL_BENEFICIARY:
            print(f"DEBUG - INIT LEGAL BENEFICIARY")
            legal_beneficiary_info = await self.generic_service.fetch_one_from_collection(
                collection_key=CollectionKey.CFG_LEGAL_BENEFICIARY,
                output_data_type=OutputDataType.DEFAULT,
                accept_language=DEFAULT_LANGUAGE,
                query={
                    "filter___id": cfg_legal_beneficiary_id
                }
            )
            legal_beneficiary_info = {} if legal_beneficiary_info is None else legal_beneficiary_info
            beneficiary_data = {
                "type":"legal_beneficiary",
                "type_lbl":"Entité juridique",
                "id_number":legal_beneficiary_info.get('id_nat',''),
                "address":legal_beneficiary_info.get('address',''),
                "company_name":legal_beneficiary_info.get('name_or_company_name',''),
                "phone_number":legal_beneficiary_info.get('phone_number',''),
                "email":legal_beneficiary_info.get('email_address',''),
            }
        elif operation['expense_beneficiary_type'] == EExpenseOpsBeneficiaryType.PHYSICAL_BENEFICIARY:
            print(f"DEBUG - INIT PHYSICAL BENEFICIARY")
            physical_beneficiary_info = await self.generic_service.fetch_one_from_collection(
                collection_key=CollectionKey.CFG_PHYSICAL_BENEFICIARY,
                output_data_type=OutputDataType.DEFAULT,
                accept_language=DEFAULT_LANGUAGE,
                query={
                    "filter___id": cfg_physical_beneficiary_id
                }
            )
            
            print(f"DEBUG - PHYSICAL BENEFICIARY : {physical_beneficiary_info}")
            physical_beneficiary_info = {} if physical_beneficiary_info is None else physical_beneficiary_info
            beneficiary_data = {
                "type":"physical_beneficiary",
                "type_lbl":"Personne Physique",
                "lastname":physical_beneficiary_info.get('last_name',''),
                "firstname":physical_beneficiary_info.get('first_name',''),
                "gender":physical_beneficiary_info.get('gender',''),
                "id_number":physical_beneficiary_info.get('identifier',''),
                "address":physical_beneficiary_info.get('address',''),
                "phone_number":physical_beneficiary_info.get('phone_number',''),
            }
        data_bde_init = {
            "republic":drc_republic,
            "province":sub_kivu_province,
            "ministere":budget_ministere,
            "expense_chain":expense_chain_title,
            "electronic_bde":electronic_engagement_expense,
            "qr_code":qr_base64,
            "cases":{
                "display_title":expendire_case_no,
                "display_value":case_number
            },
            "opening_dates":{
                "display_title":"Date d'ouverture :",
                "display_value": opering_date
            },
            "submiting_dates":{
                "display_title":"Saisi depuis le :",
                "display_value": submiting_date
            },
            "beneficiary": beneficiary_data,
             
            "affirmation": f"Atteste par la présente, avoir engagé dans la chaine de la dépense {case_number} pour un montant de {total_amount} {currency_code} ( {amount_in_letter} {currency_name} )",
            "descriptions": "DESCRIPTION DE LA DEPENSE",
            "expense_amounts":imputations,
            "observations": {
                "display_title":"Observation :",
                "display_value": f"{day_count_from_opening_date} dépuis sa prise en compte à la chaine"
            },
             
            "credit_manager": {
                "display_title":"SAISIE PAR : ",
                "display_position": "Identité",
                "display_value": f"{user_details['first_name']} {user_details['last_name']}",
            },
            # User signature for document signing
            "user_signature": {
                "signature_url": user_signature_url,
                "user_name": f"{user_details.get('first_name', '')} {user_details.get('last_name', '')}".strip(),
                "user_title": user_details.get('title', 'Responsable'),
                "signature_date": datetime_service.format_date_with_locale(date=datetime.now(), add_time=True, locale_code='fr')
            },
            "generation_date": datetime_service.format_date_with_locale(date=datetime.now(), add_time=True, locale_code='fr')
        }


        import os
        # Get the current working directory
        current_directory = os.getcwd()
        # Specify the path to the templates folder
        template_folder = os.path.join(current_directory, "templates")
        output_file_name = "payment_step_output.pdf"
        output_file_path = os.path.join(template_folder,output_file_name)

        # Initialize the PdfService with the absolute path
        pdf_generator = PdfService(template_folder=template_folder)


        # Initialize the PdfService with the absolute path
        pdf_generator = PdfService(template_folder=template_folder)

        # Generate PDF in background to avoid blocking the request
        background_tasks.add_task(
            self.generate_and_upload_pdf_background,
            template_name="template-bde-step2.html",
            data=data_bde_init,
            output_file_path=output_file_path,
            output_file_name=output_file_name,
            operation_id=operation['id'],
            ref_basic_expense_step_id=operation['ref_basic_expense_step_id'],
            file_generated_uuid=file_generated_uuid,
            user_organization_id=user_details['sys_organization_id'],
            electronic_bde=data_bde_init['electronic_bde']
        )

        # Return immediate response while PDF is being generated in background
        message = self.get_response_message(MessageCategory.SUCCESS, "PDF_GENERATION_STARTED", self.accept_language)
        return CustomJSONResponse(
            status_code=status.HTTP_200_OK,
            content={
                "status_code": status.HTTP_200_OK,
                "data": {
                    'list_of_online_record': [],
                    'processing_status': 'PDF generation started in background',
                    'file_uuid': file_generated_uuid
                },
                "message": message
            }
        )
        #                         'list_of_online_record':[],
        #                         'download_url':download_file_url_composed
        #                     },
        #                     "message":message
        #                 }
        #             )
        # return  CustomJSONResponse(
        #         status_code=status.HTTP_200_OK,
        #         content={
        #             "status_code":status.HTTP_200_OK,
        #             "data":{
        #                 'list_of_online_record':[],
        #                 'download_url':''
        #             },
        #             "message":message
        #         }
        #     )
    
    async def submit_to_programming_expenses(
        self,
        request: Request,
        background_tasks: BackgroundTasks,
        body: dict = Body(...)
    ):
        user_details = await self.get_user_info(request,self.accept_language)
        api_Consumer = await self.get_api_consumer(request,self.accept_language)
        user_profil = await self.get_user_profil(request,self.accept_language)


        item_id = request.query_params.get('item_id',None)
        if not item_id:
            message = self.get_response_message(MessageCategory.EXCEPTIONS, "ITEM_ID_REQUIRED", self.accept_language)
            raise HTTPException(status_code=400, detail=message)

        opening_date = body.get('opening_date',None)
        if not opening_date:
            message = self.get_response_message(MessageCategory.EXCEPTIONS, "PAID_AT_REQUIRED", self.accept_language)
            raise HTTPException(status_code=400, detail=message)

        operation = await self.generic_service.fetch_native_query_one_from_collection(
                collection_key=CollectionKey.OPS_EXPENSE_OPERATION,
                accept_language= self.accept_language,
                native_query={
                    "_id":ObjectId(item_id),
                }
        )
        if not operation :
            message = self.get_response_message(MessageCategory.NOT_FOUND, "NO_SUCH_DATA_DATA_FOUND", self.accept_language)
            raise HTTPException(status_code=404, detail=message)
        
        currency = await self.generic_service.fetch_native_query_one_from_collection(
                collection_key=CollectionKey.REF_CURRENCY,
                accept_language= self.accept_language,
                native_query={
                    "_id":ObjectId(operation['ref_currency_id']),
                }
        )
        if not currency:
            message = self.get_response_message(MessageCategory.NOT_FOUND, "NO_SUCH_DATA_DATA_FOUND", self.accept_language)
            raise HTTPException(status_code=404, detail=message)

        # FETCH PENDING SCHEDULING STEP
        pending_scheduling_step = await self.generic_service.fetch_one_from_collection(
            collection_key=CollectionKey.CFG_BASIC_EXPENSE_STEPS,
            output_data_type=OutputDataType.DEFAULT.value,
            query={
                "filter__sys_organization_id":user_details['sys_organization_id'],
                "filter__flag":EExpenseOperationStatusFlag.PENDING_SCHEDULING.value,
            }
        )
        if not pending_scheduling_step:
            message = self.get_response_message(MessageCategory.NOT_FOUND, "NO_SUCH_EXPENSE_STEP_FOUND", self.accept_language)
            raise HTTPException(status_code=404, detail=message)

        # UPDATE OPERATION native_query
        data = {
            "status":EExpenseOperationStatusFlag.PENDING_SCHEDULING.value,
            "opening_date":opening_date,
            "submission_status":ESubmissionOperationStatusFlag.SUBMITED.value,
            "ref_basic_expense_step_id":pending_scheduling_step['ref_basic_expense_step_id'],
        }
        updated_operation = await self.generic_service.update_data_in_collection(
            collection_key=CollectionKey.OPS_EXPENSE_OPERATION,
            data=data,
            item_id=item_id
        )

        # CREATE SCHEDULING STEP
        data_payment_progress = {
            'expense_operation_id':item_id,
            'expense_step_id':pending_scheduling_step['ref_basic_expense_step_id'],
            'is_completed':False,
            # 'completed_at':datetime.now(timezone.utc),
            'completed_by_id':user_details['id'],
        }
        saved_payment_progress = await self.generic_service.add_data_to_collection(CollectionKey.OPS_EXPENSE_PAYMENT_PROGRESS, data_payment_progress)

        # UPDATE PAYMENT PROGRESS TO COMPLETED
        payment_progress = await self.generic_service.fetch_one_from_collection(
            collection_key=CollectionKey.OPS_EXPENSE_PAYMENT_PROGRESS,
            output_data_type=OutputDataType.DEFAULT.value,
            query={
                "filter__expense_operation_id":item_id,
                "filter__expense_step_id":operation['ref_basic_expense_step_id'],
            }
        )
        if payment_progress:
            payment_progress_update_data = {
                "is_completed":True,
                "completed_at":datetime.now(timezone.utc),
                "completed_by_id":user_details['id'],
            }
            await self.generic_service.update_data_in_collection(
                collection_key=CollectionKey.OPS_EXPENSE_PAYMENT_PROGRESS,
                data=payment_progress_update_data,
                item_id=payment_progress['id']
            )


        print(f"\n\n\n\n updated_operation : {updated_operation}\n\n\n\n")
        last_message_success = None
        # Check the update result properly
        if hasattr(updated_operation, 'acknowledged') and updated_operation.acknowledged:
            # Check if document was actually modified
            if hasattr(updated_operation, 'nModified') and updated_operation.nModified > 0:
                last_message_success = self.get_response_message(MessageCategory.SUCCESS, "DATA_UPDATED_SUCCESSFULLY", self.accept_language)
                # return CustomJSONResponse(
                #     status_code=status.HTTP_200_OK,
                #     content={
                #         "status_code": status.HTTP_200_OK,
                #         "data": {},
                #         "message": message
                #     }
                # )
            # Document exists but wasn't modified (likely already has the same status)
            elif hasattr(updated_operation, 'updatedExisting') and updated_operation.updatedExisting:
                message = self.get_response_message(MessageCategory.SUCCESS, "DATA_ALREADY_UP_TO_DATE", self.accept_language)
                return CustomJSONResponse(
                    status_code=status.HTTP_200_OK,
                    content={
                        "status_code": status.HTTP_200_OK,
                        "data": {},
                        "message": message
                    }
                )
            elif hasattr(updated_operation, 'nModified') and updated_operation.nModified == 0:
                # If no documents were found or update failed
                message = self.get_response_message(MessageCategory.NOT_FOUND, "NO_SUCH_DATA_DATA_FOUND", self.accept_language)
                raise HTTPException(status_code=404, detail=message)
        
  
        # GENERATE PDFT DOCUMENT
        download_file_url_composed = None
        # if validated_body.submission_status == ESubmissionOperationStatusFlag.SUBMITED:
        qr_generator = QrcodeService()
        datetime_service = DatetimeService(self.accept_language)
        file_generated_uuid = GeneratorService.generate_composed_id()
        file_generated_url = f"{settings.MAIN_APP_BASE_URL}/static/files/viewfiles/{file_generated_uuid}"
        self.app_debug_print(f"\n\n\n file_generated_url : {file_generated_url}\n\n\n",True)
        # Define dynamic data
        qr_base64 = qr_generator.generate_qr_code(file_generated_url, base64_encoded=True)
        # voucher_date = datetime_service.format_date_with_locale(date=datetime.now(), add_time=False,locale_code='en')
        # start_period_date = datetime_service.format_date_with_locale(date=datetime.now(), add_time=False,locale_code='en')
        # end_period_date = datetime_service.format_date_with_locale(date=datetime.now(), add_time=False,locale_code='en')
        submiting_date = datetime_service.format_date_with_locale(date=operation['created_at'], add_time=True,locale_code='en')
        opering_date = datetime_service.format_date_with_locale(date=operation.get('opening_date',operation['created_at']), add_time=True,locale_code='en')

        case_number = operation['case_number']
        # voucher_number = validated_body.voucher_number
        total_amount = operation['total_amount']
        currency_code = f"{currency['code']}".upper()
        currency_name = currency['name']
        day_count_from_opening_date = datetime_service.day_count_from_now(
            target_date=operation['created_at'],  # Only pass once as a keyword argument
            accept_language=self.accept_language
        )
        # day_count_from_opening_date = datetime_service.day_count_from_now(target_date=datetime.now(),accept_language=self.accept_language)
        amount_in_letter = self.amount_to_letters(total_amount, self.accept_language)
        self.app_debug_print(f"genete file from given data")
        # generate_pdft_document(data) # replace with actual implementation

        # Import TranslationService lazily to avoid circular imports.
        from app.modules.core.services.translation.translation_service import TranslationService
        drc_republic = await TranslationService.get_static_heading_title_translation("DRC_REPUBLIC",self.accept_language)
        budget_ministere = await  TranslationService.get_static_heading_title_translation("BUDGET_MINISTRY",self.accept_language)
        sub_kivu_province = await  TranslationService.get_static_heading_title_translation("SUB_KIVU_PROVINCE",self.accept_language)
        expense_chain_title = await  TranslationService.get_static_heading_title_translation("EXPENSE_CHAIN_TITLE",self.accept_language)
        electronic_engagement_expense = await  TranslationService.get_static_heading_title_translation("ELECTRONIC_COMMITMENT_FORM",self.accept_language)
        expendire_case_no =  await TranslationService.get_static_heading_title_translation("EXPENDITURE_CASE_NO",self.accept_language)
        voucher_no = await  TranslationService.get_static_heading_title_translation("VOUCHER_NO",self.accept_language)
        expense_commitment_date =  await TranslationService.get_static_heading_title_translation("EXPENSE_COMMITMENT_DATE",self.accept_language)
        opening_date = await  TranslationService.get_static_heading_title_translation("OPENING_DATE",self.accept_language)

        imputations = []
        expense_amounts_list = await self.generic_service.fetch_data_from_collection(
            collection_key=CollectionKey.OPS_EXPENSE_AMOUNT,
            all_data=True,
            page=0,
            limit=10,
            output_data_type=OutputDataType.DEFAULT.value,
            accept_language= self.accept_language,
            query={
                "filter__ops_expense_operation_id":operation['id'],
            }
        )
        for amount_data in expense_amounts_list:
            currency = await self.generic_service.fetch_one_from_collection(
                collection_key=CollectionKey.REF_CURRENCY,
                output_data_type=OutputDataType.DEFAULT.value,
                accept_language=self.accept_language,
                query={
                    "filter___id":amount_data['ref_currency_id']
                }
            )
            imputations.append({
                "expended_amount":{
                    "display_title":"Montant dépensé",
                    "display_value":f"{amount_data['amount']} {currency['code'] if currency else ''}"
                },
                "expense_reason":{
                    "display_title":"Nature de la dépense",
                    "display_value":f"{amount_data['expense_nature']}"
                }
            })

        # Fetch user signature from CFG_USER_SIGNATURE collection for BDE document
        user_signature_url = None
        try:
            user_signature = await self.generic_service.fetch_one_from_collection(
                collection_key=CollectionKey.CFG_USER_SIGNATURE,
                output_data_type=OutputDataType.DEFAULT,
                accept_language=self.accept_language,
                query={
                    "filter__sys_user_id": user_details['id'],
                    "filter__is_configured": True
                }
            )
            print(f"DEBUG - INIT user_details: {user_details['id']}")
            print(f"DEBUG - INIT SIGNATURE: {user_signature}")
            if user_signature:
                # Fetch the signature file details
                signature_file = await self.generic_service.fetch_one_from_collection(
                    collection_key=CollectionKey.ARCH_FILE,
                    output_data_type=OutputDataType.DEFAULT,
                    accept_language=self.accept_language,
                    query={
                        "filter___id": str(user_signature['arch_file_id'])
                    }
                )

                if signature_file and signature_file.get('remote_arch_file_url'):
                    user_signature_url = signature_file['remote_arch_file_url']
                    print(f"DEBUG - Found user signature for BDE: {user_signature_url}")
                else:
                    print(f"DEBUG - BDE signature file not found or no URL available")
            else:
                print(f"DEBUG - No user signature configured for BDE")

        except Exception as e:
            print(f"DEBUG - Error fetching user signature for BDE: {e}")
            # Continue without signature if there's an error

        beneficiary_data = {}
        sys_organization_agent_id = operation.get('sys_organization_agent_id',None)
        cfg_legal_beneficiary_id = operation.get('cfg_legal_beneficiary_id',None)
        cfg_physical_beneficiary_id = operation.get('cfg_physical_beneficiary_id',None)
        if operation['expense_beneficiary_type'] == EExpenseOpsBeneficiaryType.AGENT_BENEFICIARY:
            print(f"DEBUG - INIT AGENT BENEFICIARY")
            agent_beneficiary_info = await self.generic_service.fetch_one_from_collection(
                collection_key=CollectionKey.SYS_ORGANIZATION_AGENT,
                output_data_type=OutputDataType.DEFAULT,
                accept_language=DEFAULT_LANGUAGE,
                query={
                    "filter___id": sys_organization_agent_id
                }
            )
            agent_beneficiary_info = {} if agent_beneficiary_info is None else agent_beneficiary_info
            beneficiary_data = {
                "type":"agent_beneficiary",
                "type_lbl":"Agent",
                "id_number":agent_beneficiary_info.get('identifier',''),
                "address":agent_beneficiary_info.get('address',''),
                "phone_number":agent_beneficiary_info.get('phone_number',''),
                "email":agent_beneficiary_info.get('email_address',''),
            }
        elif operation['expense_beneficiary_type'] == EExpenseOpsBeneficiaryType.LEGAL_BENEFICIARY:
            print(f"DEBUG - INIT LEGAL BENEFICIARY")
            legal_beneficiary_info = await self.generic_service.fetch_one_from_collection(
                collection_key=CollectionKey.CFG_LEGAL_BENEFICIARY,
                output_data_type=OutputDataType.DEFAULT,
                accept_language=DEFAULT_LANGUAGE,
                query={
                    "filter___id": cfg_legal_beneficiary_id
                }
            )
            legal_beneficiary_info = {} if legal_beneficiary_info is None else legal_beneficiary_info
            beneficiary_data = {
                "type":"legal_beneficiary",
                "type_lbl":"Entité juridique",
                "id_number":legal_beneficiary_info.get('id_nat',''),
                "address":legal_beneficiary_info.get('address',''),
                "company_name":legal_beneficiary_info.get('name_or_company_name',''),
                "phone_number":legal_beneficiary_info.get('phone_number',''),
                "email":legal_beneficiary_info.get('email_address',''),
            }
        elif operation['expense_beneficiary_type'] == EExpenseOpsBeneficiaryType.PHYSICAL_BENEFICIARY:
            print(f"DEBUG - INIT PHYSICAL BENEFICIARY")
            physical_beneficiary_info = await self.generic_service.fetch_one_from_collection(
                collection_key=CollectionKey.CFG_PHYSICAL_BENEFICIARY,
                output_data_type=OutputDataType.DEFAULT,
                accept_language=DEFAULT_LANGUAGE,
                query={
                    "filter___id": cfg_physical_beneficiary_id
                }
            )
            
            print(f"DEBUG - PHYSICAL BENEFICIARY : {physical_beneficiary_info}")
            physical_beneficiary_info = {} if physical_beneficiary_info is None else physical_beneficiary_info
            beneficiary_data = {
                "type":"physical_beneficiary",
                "type_lbl":"Personne Physique",
                "lastname":physical_beneficiary_info.get('last_name',''),
                "firstname":physical_beneficiary_info.get('first_name',''),
                "gender":physical_beneficiary_info.get('gender',''),
                "id_number":physical_beneficiary_info.get('identifier',''),
                "address":physical_beneficiary_info.get('address',''),
                "phone_number":physical_beneficiary_info.get('phone_number',''),
            }
        data_bde_init = {
            "republic":drc_republic,
            "province":sub_kivu_province,
            "ministere":budget_ministere,
            "expense_chain":expense_chain_title,
            "electronic_bde":electronic_engagement_expense,
            "qr_code":qr_base64,
            "cases":{
                "display_title":expendire_case_no,
                "display_value":case_number
            },
            "opening_dates":{
                "display_title":"Date d'ouverture :",
                "display_value": opering_date
            },
            "submiting_dates":{
                "display_title":"Saisi depuis le :",
                "display_value": submiting_date
            },
            "beneficiary": beneficiary_data,
             
            "affirmation": f"Atteste par la présente, avoir engagé dans la chaine de la dépense {case_number} pour un montant de {total_amount} {currency_code} ( {amount_in_letter} {currency_name} )",
            "descriptions": "DESCRIPTION DE LA DEPENSE",
            "expense_amounts":imputations,
            "observations": {
                "display_title":"Observation :",
                "display_value": f"{day_count_from_opening_date} dépuis sa prise en compte à la chaine"
            },
             
            "credit_manager": {
                "display_title":"SAISIE PAR : ",
                "display_position": "Identité",
                "display_value": f"{user_details['first_name']} {user_details['last_name']}",
            },
            # User signature for document signing
            "user_signature": {
                "signature_url": user_signature_url,
                "user_name": f"{user_details.get('first_name', '')} {user_details.get('last_name', '')}".strip(),
                "user_title": user_details.get('title', 'Responsable'),
                "signature_date": datetime_service.format_date_with_locale(date=datetime.now(), add_time=True, locale_code='fr')
            },
            "generation_date": datetime_service.format_date_with_locale(date=datetime.now(), add_time=True, locale_code='fr')
        }


        # Generate PDF in background to avoid blocking the request
        background_tasks.add_task(
            self.generate_programming_pdf_background,
            data_bde_init=data_bde_init,
            operation=operation,
            file_generated_uuid=file_generated_uuid,
            user_organization_id=user_details['sys_organization_id']
        )

        # Return immediate response while PDF is being generated in background
        message = self.get_response_message(MessageCategory.SUCCESS, "PDF_GENERATION_STARTED", self.accept_language)
        return CustomJSONResponse(
            status_code=status.HTTP_200_OK,
            content={
                "status_code": status.HTTP_200_OK,
                "data": {
                    'list_of_online_record': [],
                    'processing_status': 'PDF generation started in background',
                    'file_uuid': file_generated_uuid
                },
                "message": message
            }
        )
    
    
    async def associate_expense_account(
        self,
        request: Request,
        body: dict = Body(...)
    ):
        user_details = await self.get_user_info(request,self.accept_language)
        api_Consumer = await self.get_api_consumer(request,self.accept_language)
        user_profil = await self.get_user_profil(request,self.accept_language)


        item_id = request.query_params.get('item_id',None)
        if not item_id:
            message = self.get_response_message(MessageCategory.EXCEPTIONS, "ITEM_ID_REQUIRED", self.accept_language)
            raise HTTPException(status_code=400, detail=message)

        ops_expense_account_id = body.get('ops_expense_account_id',None)
        if not ops_expense_account_id:
            message = self.get_response_message(MessageCategory.EXCEPTIONS, "ACCOUNT_ID_REQUIRED", self.accept_language)
            raise HTTPException(status_code=400, detail=message)

        operation = await self.generic_service.fetch_native_query_one_from_collection(
                collection_key=CollectionKey.OPS_EXPENSE_OPERATION,
                accept_language= self.accept_language,
                native_query={
                    "_id":ObjectId(item_id),
                }
        )
        if not operation :
            message = self.get_response_message(MessageCategory.NOT_FOUND, "NO_SUCH_DATA_DATA_FOUND", self.accept_language)
            raise HTTPException(status_code=404, detail=message)
        
        # fetch account
        expense_account = await self.generic_service.fetch_native_query_one_from_collection(
                collection_key=CollectionKey.OPS_EXPENSE_ACCOUNT,
                accept_language= self.accept_language,
                native_query={
                    "_id":ObjectId(ops_expense_account_id),
                }
        )
        if not expense_account:
            message = self.get_response_message(MessageCategory.NOT_FOUND, "NO_SUCH_DATA_DATA_FOUND", self.accept_language)
            raise HTTPException(status_code=404, detail=message)
        
        currency = await self.generic_service.fetch_native_query_one_from_collection(
                collection_key=CollectionKey.REF_CURRENCY,
                accept_language= self.accept_language,
                native_query={
                    "_id":ObjectId(operation['ref_currency_id']),
                }
        )
        if not currency:
            message = self.get_response_message(MessageCategory.NOT_FOUND, "NO_SUCH_DATA_DATA_FOUND", self.accept_language)
            raise HTTPException(status_code=404, detail=message)

        # check if account currency is different from operation currency, if so, convert amount to account currency
        if operation['ref_currency_id'] != expense_account['ref_currency_id']:
            # convert amount to account currency
            converted_amount = await ExpenseAccountValidatorService._convert_currency(
                amount=operation['total_amount'],
                from_currency_id=operation['ref_currency_id'],
                to_currency_id=expense_account['ref_currency_id'],
                sys_organization_id=operation['sys_organization_id'],
                conversion_date=operation['created_at']  # Use transaction date for historical rates
            )
            # update operation with converted amount
            data = {
                "converted_amount": round(converted_amount,2), # round to 2 decimal places
                "dest_currency_id":expense_account['ref_currency_id'],
                "exchange_rate": round(converted_amount/operation['total_amount'],2), # round to 2 decimal places
            }
            updated_operation = await self.generic_service.update_data_in_collection(
                collection_key=CollectionKey.OPS_EXPENSE_OPERATION,
                data=data,
                item_id=item_id
            )
        else : 
            data = {
                "converted_amount":operation['total_amount'], # round to 2 decimal places
                "dest_currency_id":expense_account['ref_currency_id'],
                "exchange_rate": 1.0, # round to 2 decimal places
            }
            updated_operation = await self.generic_service.update_data_in_collection(
                collection_key=CollectionKey.OPS_EXPENSE_OPERATION,
                data=data,
                item_id=item_id
            )

        # UPDATE OPERATION 
        data = {
            "ops_expense_account_id":ops_expense_account_id,
            "payment_actor_type":EExpenseOpsPaymentActorType.ACCOUNTANT.value,
        } if expense_account['expense_account_type'] == EExpenseAccountType.INTERNAL.value else {
            "ops_expense_account_id":ops_expense_account_id,
            "payment_actor_type":EExpenseOpsPaymentActorType.FINANCER.value,
        }
        updated_operation = await self.generic_service.update_data_in_collection(
            collection_key=CollectionKey.OPS_EXPENSE_OPERATION,
            data=data,
            item_id=item_id
        )

        print(f"\n\n\n\n updated_operation : {updated_operation}\n\n\n\n")
        last_message_success = None
        # Check the update result properly
        if hasattr(updated_operation, 'acknowledged') and updated_operation.acknowledged:
            # Check if document was actually modified
            if hasattr(updated_operation, 'nModified') and updated_operation.nModified > 0:
                last_message_success = self.get_response_message(MessageCategory.SUCCESS, "DATA_UPDATED_SUCCESSFULLY", self.accept_language)
                # return CustomJSONResponse(
                #     status_code=status.HTTP_200_OK,
                #     content={
                #         "status_code": status.HTTP_200_OK,
                #         "data": {},
                #         "message": message
                #     }
                # )
            # Document exists but wasn't modified (likely already has the same status)
            elif hasattr(updated_operation, 'updatedExisting') and updated_operation.updatedExisting:
                message = self.get_response_message(MessageCategory.SUCCESS, "DATA_ALREADY_UP_TO_DATE", self.accept_language)
                return CustomJSONResponse(
                    status_code=status.HTTP_200_OK,
                    content={
                        "status_code": status.HTTP_200_OK,
                        "data": {},
                        "message": message
                    }
                )
            elif hasattr(updated_operation, 'nModified') and updated_operation.nModified == 0:
                # If no documents were found or update failed
                message = self.get_response_message(MessageCategory.NOT_FOUND, "NO_SUCH_DATA_DATA_FOUND", self.accept_language)
                raise HTTPException(status_code=404, detail=message)
        
  
        # GENERATE PDFT DOCUMENT
        download_file_url_composed = None
        # if validated_body.submission_status == ESubmissionOperationStatusFlag.SUBMITED:
        qr_generator = QrcodeService()
        datetime_service = DatetimeService(self.accept_language)
        file_generated_uuid = GeneratorService.generate_composed_id()
        file_generated_url = f"{settings.MAIN_APP_BASE_URL}/static/files/viewfiles/{file_generated_uuid}"
        self.app_debug_print(f"\n\n\n file_generated_url : {file_generated_url}\n\n\n",True)
        # Define dynamic data
        qr_base64 = qr_generator.generate_qr_code(file_generated_url, base64_encoded=True)
        # voucher_date = datetime_service.format_date_with_locale(date=datetime.now(), add_time=False,locale_code='en')
        # start_period_date = datetime_service.format_date_with_locale(date=datetime.now(), add_time=False,locale_code='en')
        # end_period_date = datetime_service.format_date_with_locale(date=datetime.now(), add_time=False,locale_code='en')
        submiting_date = datetime_service.format_date_with_locale(date=operation['created_at'], add_time=True,locale_code='en')
        opering_date = datetime_service.format_date_with_locale(date=operation.get('opening_date',operation['created_at']), add_time=True,locale_code='en')

        case_number = operation['case_number']
        # voucher_number = validated_body.voucher_number
        total_amount = operation['total_amount']
        currency_code = f"{currency['code']}".upper()
        currency_name = currency['name']
        day_count_from_opening_date = datetime_service.day_count_from_now(
            target_date=operation['created_at'],  # Only pass once as a keyword argument
            accept_language=self.accept_language
        )
        # day_count_from_opening_date = datetime_service.day_count_from_now(target_date=datetime.now(),accept_language=self.accept_language)
        amount_in_letter = self.amount_to_letters(total_amount, self.accept_language)
        self.app_debug_print(f"genete file from given data")
        # generate_pdft_document(data) # replace with actual implementation

        # Import TranslationService lazily to avoid circular imports.
        from app.modules.core.services.translation.translation_service import TranslationService
        drc_republic = await TranslationService.get_static_heading_title_translation("DRC_REPUBLIC",self.accept_language)
        budget_ministere = await  TranslationService.get_static_heading_title_translation("BUDGET_MINISTRY",self.accept_language)
        sub_kivu_province = await  TranslationService.get_static_heading_title_translation("SUB_KIVU_PROVINCE",self.accept_language)
        expense_chain_title = await  TranslationService.get_static_heading_title_translation("EXPENSE_CHAIN_TITLE",self.accept_language)
        electronic_engagement_expense = await  TranslationService.get_static_heading_title_translation("ELECTRONIC_COMMITMENT_FORM",self.accept_language)
        expendire_case_no =  await TranslationService.get_static_heading_title_translation("EXPENDITURE_CASE_NO",self.accept_language)
        voucher_no = await  TranslationService.get_static_heading_title_translation("VOUCHER_NO",self.accept_language)
        expense_commitment_date =  await TranslationService.get_static_heading_title_translation("EXPENSE_COMMITMENT_DATE",self.accept_language)
        opening_date = await  TranslationService.get_static_heading_title_translation("OPENING_DATE",self.accept_language)

        imputations = []
        expense_amounts_list = await self.generic_service.fetch_data_from_collection(
            collection_key=CollectionKey.OPS_EXPENSE_AMOUNT,
            all_data=True,
            page=0,
            limit=10,
            output_data_type=OutputDataType.DEFAULT.value,
            accept_language= self.accept_language,
            query={
                "filter__ops_expense_operation_id":operation['id'],
            }
        )
        for amount_data in expense_amounts_list:
            currency = await self.generic_service.fetch_one_from_collection(
                collection_key=CollectionKey.REF_CURRENCY,
                output_data_type=OutputDataType.DEFAULT.value,
                accept_language=self.accept_language,
                query={
                    "filter___id":amount_data['ref_currency_id']
                }
            )
            imputations.append({
                "expended_amount":{
                    "display_title":"Montant dépensé",
                    "display_value":f"{amount_data['amount']} {currency['code'] if currency else ''}"
                },
                "expense_reason":{
                    "display_title":"Nature de la dépense",
                    "display_value":f"{amount_data['expense_nature']}"
                }
            })

        # Fetch user signature from CFG_USER_SIGNATURE collection for BDE document
        user_signature_url = None
        try:
            user_signature = await self.generic_service.fetch_one_from_collection(
                collection_key=CollectionKey.CFG_USER_SIGNATURE,
                output_data_type=OutputDataType.DEFAULT,
                accept_language=self.accept_language,
                query={
                    "filter__sys_user_id": user_details['id'],
                    "filter__is_configured": True
                }
            )
            print(f"DEBUG - INIT user_details: {user_details['id']}")
            print(f"DEBUG - INIT SIGNATURE: {user_signature}")
            if user_signature:
                # Fetch the signature file details
                signature_file = await self.generic_service.fetch_one_from_collection(
                    collection_key=CollectionKey.ARCH_FILE,
                    output_data_type=OutputDataType.DEFAULT,
                    accept_language=self.accept_language,
                    query={
                        "filter___id": str(user_signature['arch_file_id'])
                    }
                )

                if signature_file and signature_file.get('remote_arch_file_url'):
                    user_signature_url = signature_file['remote_arch_file_url']
                    print(f"DEBUG - Found user signature for BDE: {user_signature_url}")
                else:
                    print(f"DEBUG - BDE signature file not found or no URL available")
            else:
                print(f"DEBUG - No user signature configured for BDE")

        except Exception as e:
            print(f"DEBUG - Error fetching user signature for BDE: {e}")
            # Continue without signature if there's an error

        beneficiary_data = {}
        sys_organization_agent_id = operation.get('sys_organization_agent_id',None)
        cfg_legal_beneficiary_id = operation.get('cfg_legal_beneficiary_id',None)
        cfg_physical_beneficiary_id = operation.get('cfg_physical_beneficiary_id',None)
        if operation['expense_beneficiary_type'] == EExpenseOpsBeneficiaryType.AGENT_BENEFICIARY:
            print(f"DEBUG - INIT AGENT BENEFICIARY")
            agent_beneficiary_info = await self.generic_service.fetch_one_from_collection(
                collection_key=CollectionKey.SYS_ORGANIZATION_AGENT,
                output_data_type=OutputDataType.DEFAULT,
                accept_language=DEFAULT_LANGUAGE,
                query={
                    "filter___id": sys_organization_agent_id
                }
            )
            agent_beneficiary_info = {} if agent_beneficiary_info is None else agent_beneficiary_info
            beneficiary_data = {
                "type":"agent_beneficiary",
                "type_lbl":"Agent",
                "id_number":agent_beneficiary_info.get('identifier',''),
                "address":agent_beneficiary_info.get('address',''),
                "phone_number":agent_beneficiary_info.get('phone_number',''),
                "email":agent_beneficiary_info.get('email_address',''),
            }
        elif operation['expense_beneficiary_type'] == EExpenseOpsBeneficiaryType.LEGAL_BENEFICIARY:
            print(f"DEBUG - INIT LEGAL BENEFICIARY")
            legal_beneficiary_info = await self.generic_service.fetch_one_from_collection(
                collection_key=CollectionKey.CFG_LEGAL_BENEFICIARY,
                output_data_type=OutputDataType.DEFAULT,
                accept_language=DEFAULT_LANGUAGE,
                query={
                    "filter___id": cfg_legal_beneficiary_id
                }
            )
            legal_beneficiary_info = {} if legal_beneficiary_info is None else legal_beneficiary_info
            beneficiary_data = {
                "type":"legal_beneficiary",
                "type_lbl":"Entité juridique",
                "id_number":legal_beneficiary_info.get('id_nat',''),
                "address":legal_beneficiary_info.get('address',''),
                "company_name":legal_beneficiary_info.get('name_or_company_name',''),
                "phone_number":legal_beneficiary_info.get('phone_number',''),
                "email":legal_beneficiary_info.get('email_address',''),
            }
        elif operation['expense_beneficiary_type'] == EExpenseOpsBeneficiaryType.PHYSICAL_BENEFICIARY:
            print(f"DEBUG - INIT PHYSICAL BENEFICIARY")
            physical_beneficiary_info = await self.generic_service.fetch_one_from_collection(
                collection_key=CollectionKey.CFG_PHYSICAL_BENEFICIARY,
                output_data_type=OutputDataType.DEFAULT,
                accept_language=DEFAULT_LANGUAGE,
                query={
                    "filter___id": cfg_physical_beneficiary_id
                }
            )
            
            print(f"DEBUG - PHYSICAL BENEFICIARY : {physical_beneficiary_info}")
            physical_beneficiary_info = {} if physical_beneficiary_info is None else physical_beneficiary_info
            beneficiary_data = {
                "type":"physical_beneficiary",
                "type_lbl":"Personne Physique",
                "lastname":physical_beneficiary_info.get('last_name',''),
                "firstname":physical_beneficiary_info.get('first_name',''),
                "gender":physical_beneficiary_info.get('gender',''),
                "id_number":physical_beneficiary_info.get('identifier',''),
                "address":physical_beneficiary_info.get('address',''),
                "phone_number":physical_beneficiary_info.get('phone_number',''),
            }
        data_bde_init = {
            "republic":drc_republic,
            "province":sub_kivu_province,
            "ministere":budget_ministere,
            "expense_chain":expense_chain_title,
            "electronic_bde":electronic_engagement_expense,
            "qr_code":qr_base64,
            "cases":{
                "display_title":expendire_case_no,
                "display_value":case_number
            },
            "opening_dates":{
                "display_title":"Date d'ouverture :",
                "display_value": opering_date
            },
            "submiting_dates":{
                "display_title":"Saisi depuis le :",
                "display_value": submiting_date
            },
            "beneficiary": beneficiary_data,
             
            "affirmation": f"Atteste par la présente, avoir engagé dans la chaine de la dépense {case_number} pour un montant de {total_amount} {currency_code} ( {amount_in_letter} {currency_name} )",
            "descriptions": "DESCRIPTION DE LA DEPENSE",
            "expense_amounts":imputations,
            "observations": {
                "display_title":"Observation :",
                "display_value": f"{day_count_from_opening_date} dépuis sa prise en compte à la chaine"
            },
             
            "credit_manager": {
                "display_title":"SAISIE PAR : ",
                "display_position": "Identité",
                "display_value": f"{user_details['first_name']} {user_details['last_name']}",
            },
            # User signature for document signing
            "user_signature": {
                "signature_url": user_signature_url,
                "user_name": f"{user_details.get('first_name', '')} {user_details.get('last_name', '')}".strip(),
                "user_title": user_details.get('title', 'Responsable'),
                "signature_date": datetime_service.format_date_with_locale(date=datetime.now(), add_time=True, locale_code='fr')
            },
            "generation_date": datetime_service.format_date_with_locale(date=datetime.now(), add_time=True, locale_code='fr')
        }


        import os
        # Get the current working directory
        current_directory = os.getcwd()
        # Specify the path to the templates folder
        template_folder = os.path.join(current_directory, "templates")
        output_file_name = "bde_output_init.pdf"
        output_file_path = os.path.join(template_folder,output_file_name)

        # Initialize the PdfService with the absolute path
        pdf_generator = PdfService(template_folder=template_folder)


        # Initialize the PdfService with the absolute path
        pdf_generator = PdfService(template_folder=template_folder)

        # Generate PDF from a template
        pdf_generator.generate_pdf_from_template(
            template_name="template-bde.html",
            data=data_bde_init,
            output_path=output_file_path
        )

        # Read the generated PDF file content imputation
        with open(output_file_path, "rb") as file:
            file_content = file.read()

        # Construct the files dictionary
        files = {
            "upload_file": (output_file_name, file_content, "application/pdf")
        }

        async with httpx.AsyncClient() as client:
            headers = {
                "authorization": f"Bearer {settings.TRANSCO_APPS_FILE_BEARER_TOKEN}"
            }

            self.app_debug_print(f"\n\ngeneted attachment  headers : {headers} \n\n",True)
            response = await client.post(
                f"{settings.TRANSCO_APPS_FILE_SYSTEM_URL}/files/upload?base_dir={settings.TRANSCO_APPS_FILE_ORGANIZATION_LOGO_BASE_DIR}",
                files=files,
                headers=headers
            )
            self.app_debug_print(f"\n\ngeneted attachment file upload response status: {response.status_code}",True)


            self.app_debug_print(f"\n\ngeneted attachment  UPLOADED FILE response : {isinstance(response.status_code,int)}",True)
            self.app_debug_print(f"\n\ngeneted attachment  UPLOADED FILE all response : {response.json()}",True)
            # You may want to validate the response from the target endpoint.
            if response.status_code == 200 or response.status_code == 201:
                # Assuming response.data is a dictionary or an object with attributes
                resp = response.json()
                data = resp.get('data',{})

                # Access the fields from response.data
                file_name = "document de l'affectation de compte de paiement"
                file_url = data.get('file_url')
                # created_at = data.get('created_at')
                file_size = data.get('file_size')
                file_type = data.get('file_type')
                file_path = data.get('file_path')
                # identifier = data.get('identifier')
                file_original_name = data.get('file_original_name')
                file_extension = data.get('file_extension')
                file_str_id_composed = data.get('file_str_id_composed')

                

                # PREPARE ARCH FILE DATA
                file_url_composed = f"{settings.MAIN_APP_BASE_URL}/static/files/view-file/{file_str_id_composed}"
                
                download_file_url_composed = f"{settings.MAIN_APP_BASE_URL}/static/files/download-file/{file_str_id_composed}"
                arch_file_data = {
                    "remote_arch_file_id":data.get('id'),
                    "remote_arch_file_url":f"{file_url}",
                    "file_name":file_name,
                    "file_str_id_composed":file_str_id_composed,
                    "file_url":file_url_composed,
                    "file_original_name":file_original_name,
                    "file_extension":file_extension,
                    "file_type":file_type,
                    "file_size":file_size,
                    "file_path":file_path,
                    "file_generated_uuid":f'{file_generated_uuid}'
                }
                self.app_debug_print(f"\n\ngeneted attachment  arch_file_data: {arch_file_data}",True)
                # Call the asynchronous function to update the collection
                added_file_id = await self.generic_service.add_data_to_collection(
                    collection_key=CollectionKey.ARCH_FILE,
                    data=arch_file_data
                )
                self.app_debug_print(f"\n\ngeneted attachment  added_file_id: {added_file_id}",True)

                # PREPARE EXPENSE CHAIN ATTACHMENT DATA
                expense_chain_data = {
                    "ops_expense_operation_id": operation['id'],
                    "ref_basic_expense_step_id": operation['ref_basic_expense_step_id'],
                    "source_file_flag": ExpenseChainAttachmentFileStatusFlag.UPLOADED.value,
                    "arch_file_id": added_file_id,
                    "ops_expense_attachment_type_id": None,# ops_expense_attachment_type_id,
                    "reference": None,
                    "description": data_bde_init['electronic_bde'],
                    "sys_organization_id": user_details['sys_organization_id'],
                }
                added_attachment_file_id = await self.generic_service.add_data_to_collection(
                    collection_key=CollectionKey.OPS_EXPENSE_ATTACHMENT,
                    data=expense_chain_data
                )
                message = self.get_response_message(MessageCategory.SUCCESS, "FILE_UPLOADED_SUCCESSFULLY", self.accept_language)
                self.app_debug_print(f"\n\ngeneted attachment download_file_url_composed : {download_file_url_composed}\n\n\n",True)
                return  CustomJSONResponse(
                    status_code=status.HTTP_200_OK,
                    content={
                        "status_code":status.HTTP_200_OK,
                        "data":{
                            'list_of_online_record':[],
                            'download_url':download_file_url_composed
                        },
                        "message":message
                    }
                )
            else :
                return  CustomJSONResponse(
                        status_code=status.HTTP_200_OK,
                        content={
                            "status_code":status.HTTP_200_OK,
                            "data":{
                                'list_of_online_record':[],
                                'download_url':download_file_url_composed
                            },
                            "message":message
                        }
                    )
        return  CustomJSONResponse(
                status_code=status.HTTP_200_OK,
                content={
                    "status_code":status.HTTP_200_OK,
                    "data":{
                        'list_of_online_record':[],
                        'download_url':''
                    },
                    "message":message
                }
            )
    
    async def get_payment_step_gen_doc(
        self,
        request: Request,
    ):
        user_details = await self.get_user_info(request,self.accept_language)
        api_Consumer = await self.get_api_consumer(request,self.accept_language)
        user_profil = await self.get_user_profil(request,self.accept_language)


        item_id = request.query_params.get('item_id',None)
        if not item_id:
            message = self.get_response_message(MessageCategory.EXCEPTIONS, "ITEM_ID_REQUIRED", self.accept_language)
            raise HTTPException(status_code=400, detail=message)

        operation = await self.generic_service.fetch_native_query_one_from_collection(
                collection_key=CollectionKey.OPS_EXPENSE_OPERATION,
                accept_language= self.accept_language,
                native_query={
                    "_id":ObjectId(item_id),
                }
        )
        if not operation :
            message = self.get_response_message(MessageCategory.NOT_FOUND, "NO_SUCH_DATA_DATA_FOUND", self.accept_language)
            raise HTTPException(status_code=404, detail=message)
        
          
        # GET LATEST UPLOADED ATTACHMENT
        latest_uploaded_attachment = await self.generic_service.fetch_native_query_one_from_collection(
                collection_key=CollectionKey.OPS_EXPENSE_ATTACHMENT,
                accept_language= self.accept_language,
                native_query={
                    "ops_expense_operation_id":ObjectId(item_id),
                    "source_file_flag":ExpenseChainAttachmentFileStatusFlag.UPLOADED.value,
                },
                sort=[("created_at", -1)]
        )
        if not latest_uploaded_attachment:
            message = self.get_response_message(MessageCategory.NOT_FOUND, "NO_SUCH_DATA_DATA_FOUND", self.accept_language)
            raise HTTPException(status_code=404, detail=message)
        
        arch_file = await self.generic_service.fetch_native_query_one_from_collection(
                collection_key=CollectionKey.ARCH_FILE,
                accept_language= self.accept_language,
                native_query={
                    "_id":ObjectId(latest_uploaded_attachment['arch_file_id']),
                }
        )
        if not arch_file:
            message = self.get_response_message(MessageCategory.NOT_FOUND, "NO_SUCH_DATA_DATA_FOUND", self.accept_language)
            raise HTTPException(status_code=404, detail=message)
        
        # RETURN DOWNLOAD URL
        download_file_url_composed = f"{settings.MAIN_APP_BASE_URL}/static/files/download-file?file_id={arch_file['file_str_id_composed']}"
        return CustomJSONResponse(
            status_code=status.HTTP_200_OK,
            content={
                "status_code": status.HTTP_200_OK,
                "data": {
                    'download_url':download_file_url_composed
                },
                "message": "Download URL generated successfully"
            }
        )
     
    
    async def submit_to_paid_expenses(
        self,
        request: Request,
        background_tasks: BackgroundTasks,
        sys_user_id: str = Form(...),
        ops_expense_operation_id: str = Form(...),
        upload_file: UploadFile = File(...),
    ):
        user_details = await self.get_user_info(request,self.accept_language)
        api_Consumer = await self.get_api_consumer(request,self.accept_language)
        user_profil = await self.get_user_profil(request,self.accept_language)


        # item_id = request.query_params.get('item_id',None)
        # if not item_id:
        #     message = self.get_response_message(MessageCategory.EXCEPTIONS, "ITEM_ID_REQUIRED", self.accept_language)
        #     raise HTTPException(status_code=400, detail=message)

        operation = await self.generic_service.fetch_native_query_one_from_collection(
                collection_key=CollectionKey.OPS_EXPENSE_OPERATION,
                accept_language= self.accept_language,
                native_query={
                    "_id":ObjectId(ops_expense_operation_id),
                }
        )
        if not operation :
            message = self.get_response_message(MessageCategory.NOT_FOUND, "NO_SUCH_DATA_DATA_FOUND", self.accept_language)
            raise HTTPException(status_code=404, detail=message)
        
        currency = await self.generic_service.fetch_native_query_one_from_collection(
                collection_key=CollectionKey.REF_CURRENCY,
                accept_language= self.accept_language,
                native_query={
                    "_id":ObjectId(operation['ref_currency_id']),
                }
        )
        if not currency:
            message = self.get_response_message(MessageCategory.NOT_FOUND, "NO_SUCH_DATA_DATA_FOUND", self.accept_language)
            raise HTTPException(status_code=404, detail=message)
        
        # FETCH OPERATION EXPENSE ACCOUNT
        expense_account = await self.generic_service.fetch_native_query_one_from_collection(
                collection_key=CollectionKey.OPS_EXPENSE_ACCOUNT,
                accept_language= self.accept_language,
                native_query={
                    "_id":ObjectId(operation['ops_expense_account_id']),
                }
        )
        if not expense_account:
            message = self.get_response_message(MessageCategory.NOT_FOUND, "NO_SUCH_DATA_DATA_FOUND", self.accept_language)
            raise HTTPException(status_code=404, detail=message)

        # UPDATE OPERATION
        # IF IS INTERNAL ACCOUNT UPDATE STATUS TO PENDING_ACCOUNTANT
        if expense_account['expense_account_type'] == EExpenseAccountType.INTERNAL.value and operation['status'] == EExpenseOperationStatusFlag.PENDING_PAYMENT.value:
            data = {
                "status":EExpenseOperationStatusFlag.PENDING_ACCOUNTANT_PAYMENT.value,
            }
            updated_operation = await self.generic_service.update_data_in_collection(
                collection_key=CollectionKey.OPS_EXPENSE_OPERATION,
                data=data,
                item_id=ops_expense_operation_id
            )

            # FETCH ALL INTERNAL ACCOUNT ACCOUNTANT AND SEND EMAIL TO NOTIFY THERE IS A PENDING PAYMENT
            internal_account_accountants = await self.generic_service.fetch_data_from_collection(
                collection_key=CollectionKey.CFG_EXPENSE_ACCOUNT_ACCOUNTANT,
                all_data=True,
                page=0,
                limit=10,
                output_data_type=OutputDataType.DEFAULT,
                accept_language= self.accept_language,
                query={
                    "filter__ops_expense_account_id":expense_account['id'],
                }
            )
            if internal_account_accountants:
                sms_service = SmsService()
                # email_sender_service = EMailSenderService(self.accept_language)
                for accountant in internal_account_accountants:
                    # fetch user account to get email to send email to:
                    user_account = await self.generic_service.fetch_native_query_one_from_collection(
                        collection_key=CollectionKey.SYS_USER,
                        accept_language= self.accept_language,
                        native_query={
                            "_id":ObjectId(accountant['sys_user_id']),
                        }
                    )
                    if user_account:
                        user_email = user_account['email']
                        phone_number = user_account['phone_number']
                        # SEND EMAIL TO ACCOUNTANT
                        self.send_mail(
                            to_email=user_email,
                            subject=f"Pending payment for operation {operation['case_number']}",
                            body=f"Hello {user_account['first_name']} {user_account['last_name']},\n\nThere is a pending payment of {operation['total_amount']} {currency['code']} for operation {operation['case_number']}.\n\nPlease login to the application to pay it.\n\nRegards,\n\nBudget Ministry"
                        )
                        # SEND SMS TO ACCOUNTANT
                        sms_service.send_sms(
                            phone_number=phone_number,
                            message=f"Hello {user_account['first_name']} {user_account['last_name']},\n\nThere is a pending payment of {operation['total_amount']} {currency['code']} for operation {operation['case_number']}.\n\nPlease login to the application to pay it.\n\nRegards,\n\nBudget Ministry"
                        )
        else:
            data = {
                "status":EExpenseOperationStatusFlag.PAID.value,
            }
            updated_operation = await self.generic_service.update_data_in_collection(
                collection_key=CollectionKey.OPS_EXPENSE_OPERATION,
                data=data,
                item_id=ops_expense_operation_id
            )
        # data = {
        #     "status":EExpenseOperationStatusFlag.PAID.value,
        # }
        # updated_operation = await self.generic_service.update_data_in_collection(
        #     collection_key=CollectionKey.OPS_EXPENSE_OPERATION,
        #     data=data,
        #     item_id=ops_expense_operation_id
        # )



        print(f"\n\n\n\n updated_operation : {updated_operation}\n\n\n\n")
        last_message_success = None
        # Check the update result properly
        if hasattr(updated_operation, 'acknowledged') and updated_operation.acknowledged:
            # Check if document was actually modified
            if hasattr(updated_operation, 'nModified') and updated_operation.nModified > 0:
                last_message_success = self.get_response_message(MessageCategory.SUCCESS, "DATA_UPDATED_SUCCESSFULLY", self.accept_language)
                # return CustomJSONResponse(
                #     status_code=status.HTTP_200_OK,
                #     content={
                #         "status_code": status.HTTP_200_OK,
                #         "data": {},
                #         "message": message
                #     }
                # )
            # Document exists but wasn't modified (likely already has the same status)
            elif hasattr(updated_operation, 'updatedExisting') and updated_operation.updatedExisting:
                message = self.get_response_message(MessageCategory.SUCCESS, "DATA_ALREADY_UP_TO_DATE", self.accept_language)
                return CustomJSONResponse(
                    status_code=status.HTTP_200_OK,
                    content={
                        "status_code": status.HTTP_200_OK,
                        "data": {},
                        "message": message
                    }
                )
            elif hasattr(updated_operation, 'nModified') and updated_operation.nModified == 0:
                # If no documents were found or update failed
                message = self.get_response_message(MessageCategory.NOT_FOUND, "NO_SUCH_DATA_DATA_FOUND", self.accept_language)
                raise HTTPException(status_code=404, detail=message)
        
  
        # GENERATE PDFT DOCUMENT
        download_file_url_composed = None
        # if validated_body.submission_status == ESubmissionOperationStatusFlag.SUBMITED:
        qr_generator = QrcodeService()
        datetime_service = DatetimeService(self.accept_language)
        file_generated_uuid = GeneratorService.generate_composed_id()
        file_generated_url = f"{settings.MAIN_APP_BASE_URL}/static/files/viewfiles/{file_generated_uuid}"
        self.app_debug_print(f"\n\n\n file_generated_url : {file_generated_url}\n\n\n",True)
        # Define dynamic data
        qr_base64 = qr_generator.generate_qr_code(file_generated_url, base64_encoded=True)
        # voucher_date = datetime_service.format_date_with_locale(date=datetime.now(), add_time=False,locale_code='en')
        # start_period_date = datetime_service.format_date_with_locale(date=datetime.now(), add_time=False,locale_code='en')
        # end_period_date = datetime_service.format_date_with_locale(date=datetime.now(), add_time=False,locale_code='en')
        submiting_date = datetime_service.format_date_with_locale(date=operation['created_at'], add_time=True,locale_code='en')
        opering_date = datetime_service.format_date_with_locale(date=operation.get('opening_date',operation['created_at']), add_time=True,locale_code='en')

        case_number = operation['case_number']
        # voucher_number = validated_body.voucher_number
        total_amount = operation['total_amount']
        currency_code = f"{currency['code']}".upper()
        currency_name = currency['name']
        day_count_from_opening_date = datetime_service.day_count_from_now(
            target_date=operation['created_at'],  # Only pass once as a keyword argument
            accept_language=self.accept_language
        )
        # day_count_from_opening_date = datetime_service.day_count_from_now(target_date=datetime.now(),accept_language=self.accept_language)
        amount_in_letter = self.amount_to_letters(total_amount, self.accept_language)
        self.app_debug_print(f"genete file from given data")
        # generate_pdft_document(data) # replace with actual implementation

        # Import TranslationService lazily to avoid circular imports.
        from app.modules.core.services.translation.translation_service import TranslationService
        drc_republic = await TranslationService.get_static_heading_title_translation("DRC_REPUBLIC",self.accept_language)
        budget_ministere = await  TranslationService.get_static_heading_title_translation("BUDGET_MINISTRY",self.accept_language)
        sub_kivu_province = await  TranslationService.get_static_heading_title_translation("SUB_KIVU_PROVINCE",self.accept_language)
        expense_chain_title = await  TranslationService.get_static_heading_title_translation("EXPENSE_CHAIN_TITLE",self.accept_language)
        electronic_engagement_expense = await  TranslationService.get_static_heading_title_translation("ELECTRONIC_COMMITMENT_FORM",self.accept_language)
        expendire_case_no =  await TranslationService.get_static_heading_title_translation("EXPENDITURE_CASE_NO",self.accept_language)
        voucher_no = await  TranslationService.get_static_heading_title_translation("VOUCHER_NO",self.accept_language)
        expense_commitment_date =  await TranslationService.get_static_heading_title_translation("EXPENSE_COMMITMENT_DATE",self.accept_language)
        opening_date = await  TranslationService.get_static_heading_title_translation("OPENING_DATE",self.accept_language)

        imputations = []
        expense_amounts_list = await self.generic_service.fetch_data_from_collection(
            collection_key=CollectionKey.OPS_EXPENSE_AMOUNT,
            all_data=True,
            page=0,
            limit=10,
            output_data_type=OutputDataType.DEFAULT.value,
            accept_language= self.accept_language,
            query={
                "filter__ops_expense_operation_id":operation['id'],
            }
        )
        for amount_data in expense_amounts_list:
            currency = await self.generic_service.fetch_one_from_collection(
                collection_key=CollectionKey.REF_CURRENCY,
                output_data_type=OutputDataType.DEFAULT.value,
                accept_language=self.accept_language,
                query={
                    "filter___id":amount_data['ref_currency_id']
                }
            )
            imputations.append({
                "expended_amount":{
                    "display_title":"Montant dépensé",
                    "display_value":f"{amount_data['amount']} {currency['code'] if currency else ''}"
                },
                "expense_reason":{
                    "display_title":"Nature de la dépense",
                    "display_value":f"{amount_data['expense_nature']}"
                }
            })

        # Fetch user signature from CFG_USER_SIGNATURE collection for BDE document
        user_signature_url = None
        try:
            user_signature = await self.generic_service.fetch_one_from_collection(
                collection_key=CollectionKey.CFG_USER_SIGNATURE,
                output_data_type=OutputDataType.DEFAULT,
                accept_language=self.accept_language,
                query={
                    "filter__sys_user_id": user_details['id'],
                    "filter__is_configured": True
                }
            )
            print(f"DEBUG - INIT user_details: {user_details['id']}")
            print(f"DEBUG - INIT SIGNATURE: {user_signature}")
            if user_signature:
                # Fetch the signature file details
                signature_file = await self.generic_service.fetch_one_from_collection(
                    collection_key=CollectionKey.ARCH_FILE,
                    output_data_type=OutputDataType.DEFAULT,
                    accept_language=self.accept_language,
                    query={
                        "filter___id": str(user_signature['arch_file_id'])
                    }
                )

                if signature_file and signature_file.get('remote_arch_file_url'):
                    user_signature_url = signature_file['remote_arch_file_url']
                    print(f"DEBUG - Found user signature for BDE: {user_signature_url}")
                else:
                    print(f"DEBUG - BDE signature file not found or no URL available")
            else:
                print(f"DEBUG - No user signature configured for BDE")

        except Exception as e:
            print(f"DEBUG - Error fetching user signature for BDE: {e}")
            # Continue without signature if there's an error

        beneficiary_data = {}
        sys_organization_agent_id = operation.get('sys_organization_agent_id',None)
        cfg_legal_beneficiary_id = operation.get('cfg_legal_beneficiary_id',None)
        cfg_physical_beneficiary_id = operation.get('cfg_physical_beneficiary_id',None)
        if operation['expense_beneficiary_type'] == EExpenseOpsBeneficiaryType.AGENT_BENEFICIARY:
            print(f"DEBUG - INIT AGENT BENEFICIARY")
            agent_beneficiary_info = await self.generic_service.fetch_one_from_collection(
                collection_key=CollectionKey.SYS_ORGANIZATION_AGENT,
                output_data_type=OutputDataType.DEFAULT,
                accept_language=DEFAULT_LANGUAGE,
                query={
                    "filter___id": sys_organization_agent_id
                }
            )
            agent_beneficiary_info = {} if agent_beneficiary_info is None else agent_beneficiary_info
            beneficiary_data = {
                "type":"agent_beneficiary",
                "type_lbl":"Agent",
                "id_number":agent_beneficiary_info.get('identifier',''),
                "address":agent_beneficiary_info.get('address',''),
                "phone_number":agent_beneficiary_info.get('phone_number',''),
                "email":agent_beneficiary_info.get('email_address',''),
            }
        elif operation['expense_beneficiary_type'] == EExpenseOpsBeneficiaryType.LEGAL_BENEFICIARY:
            print(f"DEBUG - INIT LEGAL BENEFICIARY")
            legal_beneficiary_info = await self.generic_service.fetch_one_from_collection(
                collection_key=CollectionKey.CFG_LEGAL_BENEFICIARY,
                output_data_type=OutputDataType.DEFAULT,
                accept_language=DEFAULT_LANGUAGE,
                query={
                    "filter___id": cfg_legal_beneficiary_id
                }
            )
            legal_beneficiary_info = {} if legal_beneficiary_info is None else legal_beneficiary_info
            beneficiary_data = {
                "type":"legal_beneficiary",
                "type_lbl":"Entité juridique",
                "id_number":legal_beneficiary_info.get('id_nat',''),
                "address":legal_beneficiary_info.get('address',''),
                "company_name":legal_beneficiary_info.get('name_or_company_name',''),
                "phone_number":legal_beneficiary_info.get('phone_number',''),
                "email":legal_beneficiary_info.get('email_address',''),
            }
        elif operation['expense_beneficiary_type'] == EExpenseOpsBeneficiaryType.PHYSICAL_BENEFICIARY:
            print(f"DEBUG - INIT PHYSICAL BENEFICIARY")
            physical_beneficiary_info = await self.generic_service.fetch_one_from_collection(
                collection_key=CollectionKey.CFG_PHYSICAL_BENEFICIARY,
                output_data_type=OutputDataType.DEFAULT,
                accept_language=DEFAULT_LANGUAGE,
                query={
                    "filter___id": cfg_physical_beneficiary_id
                }
            )
            
            print(f"DEBUG - PHYSICAL BENEFICIARY : {physical_beneficiary_info}")
            physical_beneficiary_info = {} if physical_beneficiary_info is None else physical_beneficiary_info
            beneficiary_data = {
                "type":"physical_beneficiary",
                "type_lbl":"Personne Physique",
                "lastname":physical_beneficiary_info.get('last_name',''),
                "firstname":physical_beneficiary_info.get('first_name',''),
                "gender":physical_beneficiary_info.get('gender',''),
                "id_number":physical_beneficiary_info.get('identifier',''),
                "address":physical_beneficiary_info.get('address',''),
                "phone_number":physical_beneficiary_info.get('phone_number',''),
            }
        data_bde_init = {
            "republic":drc_republic,
            "province":sub_kivu_province,
            "ministere":budget_ministere,
            "expense_chain":expense_chain_title,
            "electronic_bde":electronic_engagement_expense,
            "qr_code":qr_base64,
            "cases":{
                "display_title":expendire_case_no,
                "display_value":case_number
            },
            "opening_dates":{
                "display_title":"Date d'ouverture :",
                "display_value": opering_date
            },
            "submiting_dates":{
                "display_title":"Saisi depuis le :",
                "display_value": submiting_date
            },
            "beneficiary": beneficiary_data,
             
            "affirmation": f"Atteste par la présente, avoir engagé dans la chaine de la dépense {case_number} pour un montant de {total_amount} {currency_code} ( {amount_in_letter} {currency_name} )",
            "descriptions": "DESCRIPTION DE LA DEPENSE",
            "expense_amounts":imputations,
            "observations": {
                "display_title":"Observation :",
                "display_value": f"{day_count_from_opening_date} dépuis sa prise en compte à la chaine"
            },
             
            "credit_manager": {
                "display_title":"PAIEMENT EFFECTUÉ PAR : ",
                "display_position": "Identité",
                "display_value": f"{user_details['first_name']} {user_details['last_name']}",
            },
            # User signature for document signing
            "user_signature": {
                "signature_url": user_signature_url,
                "user_name": f"{user_details.get('first_name', '')} {user_details.get('last_name', '')}".strip(),
                "user_title": user_details.get('title', 'Responsable'),
                "signature_date": datetime_service.format_date_with_locale(date=datetime.now(), add_time=True, locale_code='fr')
            },
            "generation_date": datetime_service.format_date_with_locale(date=datetime.now(), add_time=True, locale_code='fr')
        }


        # Generate PDF in background to avoid blocking the request
        background_tasks.add_task(
            self.generate_paid_pdf_background,
            data_bde_init=data_bde_init,
            operation=operation,
            file_generated_uuid=file_generated_uuid,
            user_organization_id=user_details['sys_organization_id']
        )

        # Return immediate response while PDF is being generated in background
        message = self.get_response_message(MessageCategory.SUCCESS, "PDF_GENERATION_STARTED", self.accept_language)
        return CustomJSONResponse(
            status_code=status.HTTP_200_OK,
            content={
                "status_code": status.HTTP_200_OK,
                "data": {
                    'list_of_online_record': [],
                    'processing_status': 'PDF generation started in background',
                    'file_uuid': file_generated_uuid
                },
                "message": message
            }
        )
    async def submit_to_accountant_expense_payment(
        self,
        request: Request,
        background_tasks: BackgroundTasks,
        body: dict = Body(...)
    ):
        try:
            user_details = await self.get_user_info(request,self.accept_language)
            api_Consumer = await self.get_api_consumer(request,self.accept_language)
            user_profil = await self.get_user_profil(request,self.accept_language)

            validated_body = ExpenseSentToAccountCreate.model_validate(body)

            self.app_debug_print(f"\n\n\n submit-to-accountant-payment >> : {validated_body.ops_expense_operation_id}\n\n\n",True)
            # item_id = request.query_params.get('item_id',None)
            # if not item_id:
            #     message = self.get_response_message(MessageCategory.EXCEPTIONS, "ITEM_ID_REQUIRED", self.accept_language)
            #     raise HTTPException(status_code=400, detail=message)

            operation = await self.generic_service.fetch_native_query_one_from_collection(
                    collection_key=CollectionKey.OPS_EXPENSE_OPERATION,
                    accept_language= self.accept_language,
                    native_query={
                        "_id":ObjectId(validated_body.ops_expense_operation_id),
                    }
            )
            if not operation :
                self.app_debug_print(f"\n\n\n no found operation in  submit-to-accountant-payment : {validated_body}\n\n\n",True)
                message = self.get_response_message(MessageCategory.NOT_FOUND, "NO_SUCH_DATA_DATA_FOUND", self.accept_language)
                raise HTTPException(status_code=404, detail=message)
            
            currency = await self.generic_service.fetch_native_query_one_from_collection(
                    collection_key=CollectionKey.REF_CURRENCY,
                    accept_language= self.accept_language,
                    native_query={
                        "_id":ObjectId(operation['ref_currency_id']),
                    }
            )
            if not currency:
                self.app_debug_print(f"\n\n\n no found currency in  submit-to-accountant-payment : {validated_body}\n\n\n",True)
                message = self.get_response_message(MessageCategory.NOT_FOUND, "NO_SUCH_DATA_DATA_FOUND", self.accept_language)
                raise HTTPException(status_code=404, detail=message)
            
            # FETCH OPERATION EXPENSE ACCOUNT
            expense_account = await self.generic_service.fetch_native_query_one_from_collection(
                    collection_key=CollectionKey.OPS_EXPENSE_ACCOUNT,
                    accept_language= self.accept_language,
                    native_query={
                        "_id":ObjectId(operation['ops_expense_account_id']),
                    }
            )
            if not expense_account:
                self.app_debug_print(f"\n\n\n no found expense_account in  submit-to-accountant-payment : {validated_body}\n\n\n",True)
                message = self.get_response_message(MessageCategory.NOT_FOUND, "NO_SUCH_DATA_DATA_FOUND", self.accept_language)
                raise HTTPException(status_code=404, detail=message)

            # UPDATE OPERATION
            # IF IS INTERNAL ACCOUNT UPDATE STATUS TO PENDING_ACCOUNTANT
            self.app_debug_print(f"\n\n\n expense_account_type : {expense_account['expense_account_type']}\n\n\n",True)
            self.app_debug_print(f"\n\n\n status : {operation['status']}\n\n\n",True)
            if expense_account['expense_account_type'] == EExpenseAccountType.INTERNAL.value and operation['status'] == EExpenseOperationStatusFlag.PENDING_PAYMENT.value:
                self.app_debug_print(f"\n\n\n update operation to PENDING_ACCOUNTANT_PAYMENT : {validated_body}\n\n\n",True)

                # FETCH PENDING ACCOUNTANT PAYMENT STEP
                pending_accountant_payment_step = await self.generic_service.fetch_one_from_collection(
                    collection_key=CollectionKey.CFG_BASIC_EXPENSE_STEPS,
                    output_data_type=OutputDataType.DEFAULT.value,
                    query={
                        "filter__sys_organization_id":user_details['sys_organization_id'],
                        "filter__flag":EExpenseOperationStatusFlag.PENDING_ACCOUNTANT_PAYMENT.value,
                    }
                )
                if not pending_accountant_payment_step:
                    message = self.get_response_message(MessageCategory.NOT_FOUND, "NO_SUCH_EXPENSE_STEP_FOUND", self.accept_language)
                    raise HTTPException(status_code=404, detail=message)
                expense_update_data = {
                    "status":EExpenseOperationStatusFlag.PENDING_ACCOUNTANT_PAYMENT.value,
                    "ref_basic_expense_step_id":pending_accountant_payment_step['ref_basic_expense_step_id']
                }
                await self.generic_service.update_data_in_collection(
                    collection_key=CollectionKey.OPS_EXPENSE_OPERATION,
                    data=expense_update_data,
                    item_id=validated_body.ops_expense_operation_id
                )

                # COMPLETE PREVIOUS STEP AND CREATE NEW STEP
                data_payment_progress = {
                    'expense_operation_id':validated_body.ops_expense_operation_id,
                    'expense_step_id':operation['ref_basic_expense_step_id'],
                    'is_completed':True,
                    'completed_at':datetime.now(timezone.utc),
                    'completed_by_id':user_details['id'],
                }
                saved_payment_progress = await self.generic_service.add_data_to_collection(CollectionKey.OPS_EXPENSE_PAYMENT_PROGRESS, data_payment_progress)
                data_payment_progress = {
                    'expense_operation_id':validated_body.ops_expense_operation_id,
                    'expense_step_id':pending_accountant_payment_step['ref_basic_expense_step_id'],
                    'is_completed':False,
                    # 'completed_at':datetime.now(timezone.utc),
                    'completed_by_id':user_details['id'],
                }
                saved_payment_progress = await self.generic_service.add_data_to_collection(CollectionKey.OPS_EXPENSE_PAYMENT_PROGRESS, data_payment_progress)

                # FETCH ALL INTERNAL ACCOUNT ACCOUNTANT AND SEND EMAIL TO NOTIFY THERE IS A PENDING PAYMENT
                internal_account_accountants = await self.generic_service.fetch_data_from_collection(
                    collection_key=CollectionKey.CFG_EXPENSE_ACCOUNT_ACCOUNTANT,
                    all_data=True,
                    page=0,
                    limit=10,
                    output_data_type=OutputDataType.DEFAULT,
                    accept_language= self.accept_language,
                    query={
                        "filter__ops_expense_account_id":expense_account['id'],
                    }
                )
                # Send notifications in background to avoid blocking the request
                background_tasks.add_task(
                    self.send_accountant_notifications_background,
                    internal_account_accountants=internal_account_accountants,
                    operation=operation,
                    currency=currency,
                    accept_language=self.accept_language
                )
                message = self.get_response_message(MessageCategory.SUCCESS, "DATA_UPDATED_SUCCESSED", self.accept_language)
                return CustomJSONResponse(
                    status_code=status.HTTP_200_OK,
                    content={
                        "status_code": status.HTTP_200_OK,
                        "message": message,
                    }
                )
            else:
                # message = self.get_response_message(MessageCategory.SUCCESS, "DATA_ALREADY_UP_TO_DATE", self.accept_language)
                return CustomJSONResponse(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    content={
                        "status_code": status.HTTP_400_BAD_REQUEST,
                        "data": {},
                        "message": "Type d'opération invalide pour cette opération."
                    }
                )
             
        except Exception as e:
            self.app_debug_print(f"Error submit to accountant : {e}",True)
            # Get translated message
            message = self.get_response_message(MessageCategory.EXCEPTIONS, "INTERNAL_ERROR", self.accept_language)
            # Check if the exception is an HTTPException
            if isinstance(e, HTTPException):
                raise HTTPException(
                    status_code=e.status_code,
                    detail=e.detail or message
                )
            else:

                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail=message
                )
    async def submit_expense_transaction(
        self,
        request: Request,
        body: dict = Body(...)
    ):
        try:
            user_details = await self.get_user_info(request,self.accept_language)
            api_Consumer = await self.get_api_consumer(request,self.accept_language)
            user_profil = await self.get_user_profil(request,self.accept_language)

            validated_body = ExpenseTransactionCreate.model_validate(body)

            self.app_debug_print(f"\n\n\n submit-to-accountant-payment >> : {validated_body.ops_expense_operation_id}\n\n\n",True)
            # item_id = request.query_params.get('item_id',None)
            # if not item_id:
            #     message = self.get_response_message(MessageCategory.EXCEPTIONS, "ITEM_ID_REQUIRED", self.accept_language)
            #     raise HTTPException(status_code=400, detail=message)

            operation = await self.generic_service.fetch_native_query_one_from_collection(
                    collection_key=CollectionKey.OPS_EXPENSE_OPERATION,
                    accept_language= self.accept_language,
                    native_query={
                        "_id":ObjectId(validated_body.ops_expense_operation_id),
                    }
            )
            if not operation :
                self.app_debug_print(f"\n\n\n no found operation in  submit-to-accountant-payment : {validated_body}\n\n\n",True)
                message = self.get_response_message(MessageCategory.NOT_FOUND, "NO_SUCH_DATA_DATA_FOUND", self.accept_language)
                raise HTTPException(status_code=404, detail=message)
            
            currency = await self.generic_service.fetch_native_query_one_from_collection(
                    collection_key=CollectionKey.REF_CURRENCY,
                    accept_language= self.accept_language,
                    native_query={
                        "_id":ObjectId(operation['ref_currency_id']),
                    }
            )
            if not currency:
                self.app_debug_print(f"\n\n\n no found currency in  submit-to-accountant-payment : {validated_body}\n\n\n",True)
                message = self.get_response_message(MessageCategory.NOT_FOUND, "NO_SUCH_DATA_DATA_FOUND", self.accept_language)
                raise HTTPException(status_code=404, detail=message)
            
            # FETCH OPERATION EXPENSE ACCOUNT
            expense_account = await self.generic_service.fetch_native_query_one_from_collection(
                    collection_key=CollectionKey.OPS_EXPENSE_ACCOUNT,
                    accept_language= self.accept_language,
                    native_query={
                        "_id":ObjectId(validated_body.ops_expense_account_id),
                    }
            )
            if not expense_account:
                self.app_debug_print(f"\n\n\n no found expense_account in  submit-to-accountant-payment : {validated_body}\n\n\n",True)
                message = self.get_response_message(MessageCategory.NOT_FOUND, "NO_SUCH_DATA_DATA_FOUND", self.accept_language)
                raise HTTPException(status_code=404, detail=message)
            
            # CHECK IF PROCESS PAYMENT BY BANK AND ACCOUNT HAS A BANK
            if validated_body.process_payment_by_bank and not expense_account['ref_bank_id']:
                message = self.get_response_message(MessageCategory.EXCEPTIONS, "NO_BANK_FOUND_FOR_ACCOUNT", self.accept_language)
                raise HTTPException(status_code=400, detail=message)
            
            ref_bank_id = None
            if validated_body.process_payment_by_bank:
                ref_bank_id = expense_account['ref_bank_id']
            
            converted_amount = validated_body.payment_amount
            dest_currency_id = currency['id']
            exchange_rate = 1.0

            # check if account currency is different from operation currency, if so, convert amount to account currency
            if operation['ref_currency_id'] != expense_account['ref_currency_id']:
                # convert amount to account currency
                converted_amount = await ExpenseAccountValidatorService._convert_currency(
                    amount=validated_body.payment_amount,
                    from_currency_id=operation['ref_currency_id'],
                    to_currency_id=expense_account['ref_currency_id'],
                    sys_organization_id=operation['sys_organization_id'],
                    conversion_date=operation['created_at']  # Use transaction date for historical rates
                )
                # ROUND converted_amount
                converted_amount = round(converted_amount,2)
                dest_currency_id = expense_account['ref_currency_id']
                exchange_rate = converted_amount/validated_body.payment_amount
                exchange_rate = round(exchange_rate,2)

            # SAVE EXPENSE TRANSACTION
            transaction_data = {
                "sys_organization_id":user_details['sys_organization_id'],
                "user_paid_from_id":user_details['id'],
                "ops_expense_operation_id":validated_body.ops_expense_operation_id,
                "ops_expense_account_id":expense_account['id'],
                "total_amount":validated_body.payment_amount,
                "ref_currency_id":currency['id'],
                "dest_currency_id":dest_currency_id,
                "converted_amount":converted_amount,
                "exchange_rate":exchange_rate,
                "status": ExpenseTransactionStatusFlag.PENDING_BANK_VALIDATION.value if validated_body.process_payment_by_bank == True else  ExpenseTransactionStatusFlag.PENDING_VALIDATION.value,
                "beneficiary_receiver_type":validated_body.beneficiary_receiver_type,
                "process_payment_by_bank":validated_body.process_payment_by_bank,
                "ref_bank_id":ref_bank_id,
                "bank_entity_id":validated_body.bank_entity_id,
                "delegate_firs_name": validated_body.delegate_firs_name,
                "delegate_last_name":validated_body.delegate_last_name,
                "operation_motif":validated_body.operation_motif,
                "delegate_gender":validated_body.delegate_gender,
                "delegate_phone_number":validated_body.delegate_phone_number,
                "delegate_email_address":validated_body.delegate_email_address,
                "delegate_address":validated_body.delegate_address,
            }
            saved_expense_transaction = await self.generic_service.add_data_to_collection(
                collection_key=CollectionKey.OPS_EXPENSE_TRANSACTION,
                data=transaction_data
            ) 
            transaction_uuid = saved_expense_transaction if isinstance(saved_expense_transaction,str) else saved_expense_transaction['id']
            #TODO: LATER GENERATE PDF AND SEND EMAIL TO ACCOUNTANT

            # if validated_body.payment_type == installment update operation
            if validated_body.payment_type == EExpensePaymentType.INSTALLMENT_PAYMENT.value:
                data = {
                    "payment_type":EExpensePaymentType.INSTALLMENT_PAYMENT.value,
                }
                updated_operation = await self.generic_service.update_data_in_collection(
                    collection_key=CollectionKey.OPS_EXPENSE_OPERATION,
                    data=data,
                    item_id=validated_body.ops_expense_operation_id
                )
            message = self.get_response_message(MessageCategory.SUCCESS, "EXPENSE_PAYMENT_SUBMITED_SUCCESSED", self.accept_language)
            return  CustomJSONResponse(
                    status_code=status.HTTP_200_OK,
                    content={
                        "status_code":status.HTTP_200_OK,
                        "data":{
                            'transaction_uuid':transaction_uuid
                        },
                        "message":message
                    }
                )
        except Exception as e:
            self.app_debug_print(f"Error submit to accountant : {e}",True)
            # Get translated message
            message = self.get_response_message(MessageCategory.EXCEPTIONS, "INTERNAL_ERROR", self.accept_language)
            # Check if the exception is an HTTPException
            if isinstance(e, HTTPException):
                raise HTTPException(
                    status_code=e.status_code,
                    detail=e.detail or message
                )
            else:

                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail=message
                )



    async def add_expense_account_accountant(
        self,
        request: Request,
        body: dict = Body(...)
    ):
        self.app_debug_print(f"\n\n\n submit-expenses-chain : {body}\n\n\n",False)
        user_details = await self.get_user_info(request,self.accept_language)
        api_Consumer = await self.get_api_consumer(request,self.accept_language)
        user_profil = await self.get_user_profil(request,self.accept_language)

        validated_body = ExpenseAccountantCreate.model_validate(body)

        data_to_save = {
            "sys_user_id":validated_body.sys_user_id,
            "ops_expense_account_id":validated_body.expense_account_id,
            "sys_organization_id":user_details['sys_organization_id']
        }
        saved_institution = await self.generic_service.upsert_data_to_collection(
            collection_key=CollectionKey.CFG_EXPENSE_ACCOUNT_ACCOUNTANT,
            filter_data={"sys_user_id":data_to_save['sys_user_id'],'ops_expense_account_id':data_to_save['ops_expense_account_id']},
            update_data=data_to_save
        )
        message = self.get_response_message(MessageCategory.SUCCESS, "DATA_UPDATED_SUCCESSED", self.accept_language)
        return CustomJSONResponse(
            status_code=status.HTTP_200_OK,
            content={
                "status_code": status.HTTP_200_OK,
                "message":message,
            }
        )
    

    async def add_expense_verificators(
        self,
        request: Request,
        body: dict = Body(...)
    ):
        self.app_debug_print(f"\n\n\n submit-expenses-chain : {body}\n\n\n",False)
        user_details = await self.get_user_info(request,self.accept_language)
        api_Consumer = await self.get_api_consumer(request,self.accept_language)
        user_profil = await self.get_user_profil(request,self.accept_language)

        validated_body = ExpenseVerificatorCreate.model_validate(body)

        data_to_save = {
            "sys_user_id":validated_body.sys_user_id,
            "ops_expense_account_id":validated_body.expense_account_id,
            "verificator_type":validated_body.verificator_type,
            "sys_organization_id":user_details['sys_organization_id']
        }
        saved_institution = await self.generic_service.upsert_data_to_collection(
            collection_key=CollectionKey.OPS_EXPENSE_VERIFICATOR,
            filter_data={
                "sys_user_id":data_to_save['sys_user_id'],
                'ops_expense_account_id':data_to_save['ops_expense_account_id'],
                'verificator_type':data_to_save['verificator_type']
            },
            update_data=data_to_save
        )
        message = self.get_response_message(MessageCategory.SUCCESS, "DATA_UPDATED_SUCCESSED", self.accept_language)
        return CustomJSONResponse(
            status_code=status.HTTP_200_OK,
            content={
                "status_code": status.HTTP_200_OK,
                "message":message,
            }
        )



    async def fetch_expenses_views(
        self,
        request: Request,
        item_id: str,
        output_data_type: Optional[OutputDataType] = Query(OutputDataType.DEFAULT, description="Format data for selection"),
        endpoint_call: Optional[bool] = False,
        all_data: Optional[bool] = Query(False, description="Fetch all data"),
        page: Optional[int] = Query(0, description="Page number for pagination"),
        limit: Optional[int] = Query(10, description="Number of items per page")
    ):
        try:
            # DECODE USER TOKEN
            user_details = await self.get_user_info(request,self.accept_language)
            api_Consumer = await self.get_api_consumer(request,self.accept_language)
            user_profil = await self.get_user_profil(request,self.accept_language)

            # print(f"\n\n user_details['sys_organization_id'] : {user_details['sys_organization_id']} \n\n")
            raw_query_params: Dict[str, str] = dict(request.query_params)
            query_params = self.convert_query_params(raw_query_params)
            sort = query_params.get('sort', {'created_at': -1})

            item_id = query_params.get('item_id',None)

            if not item_id:
                message = self.get_response_message(MessageCategory.EXCEPTIONS, "ITEM_ID_REQUIRED", self.accept_language)
                raise HTTPException(status_code=400, detail=message)

            operations = await self.generic_service.fetch_native_query_data_from_collection(
                    collection_key=CollectionKey.OPS_EXPENSE_OPERATION,
                    accept_language= self.accept_language,
                    output_data_type=OutputDataType.DEFAULT,
                    all_data=False,
                    page=page,
                    limit=limit,
                    native_query={
                        "sys_organization_id":ObjectId(user_details['sys_organization_id']),
                        "_id":ObjectId(str(item_id).strip())
                    },
                    sort=sort
                )
            self.app_debug_print(f"\n\n\n\n single operation found >>>> \n\n\n\n",False)
            if not operations:
                message = self.get_response_message(MessageCategory.NOT_FOUND, "NO_SUCH_DATA_DATA_FOUND", self.accept_language)
                raise HTTPException(status_code=404, detail=message)
            operation = operations[0]
            formated_expense_chain_operations = {}
            current_budget_year = await self.generic_service.fetch_native_query_one_from_collection(
                collection_key=CollectionKey.REF_BUDGET_YEAR,
                accept_language= self.accept_language,
                native_query={
                    "_id":ObjectId(operation["ref_budget_year_id"]),
                }
            )
            cfg_expense_chain_procedure_type = await self.generic_service.fetch_native_query_one_from_collection(
                    collection_key=CollectionKey.CFG_EXPENSE_CHAIN_PROCEDURE_TYPE,
                    accept_language= self.accept_language,
                    native_query={
                        "_id":ObjectId(operation["cfg_expense_chain_procedure_type_id"]),
                    }
            )

            organization = await self.generic_service.fetch_native_query_one_from_collection(
                    collection_key=CollectionKey.SYS_ORGANIZATION,
                    accept_language= self.accept_language,
                    native_query={
                        "_id":ObjectId(operation["sys_organization_id"]),
                    }
            )
            cfg_expense_chain_outgoint_type = await self.generic_service.fetch_native_query_one_from_collection(
                    collection_key=CollectionKey.CFG_EXPENSE_CHAIN_OUTGOING_TYPE,
                    accept_language= self.accept_language,
                    native_query={
                        "_id":ObjectId(operation["cfg_expense_chain_outgoint_type_id"]),
                    }
            )
            ref_expense_chain_institution_id  = operation["ref_expense_chain_institution_id"]
            ref_expense_chain_chapter = await self.generic_service.fetch_native_query_one_from_collection(
                    collection_key=CollectionKey.REF_EXPENSE_CHAIN_INSTITUTION,
                    accept_language= self.accept_language,
                    native_query={
                        "_id":ObjectId(ref_expense_chain_institution_id),
                    }
            )
            ref_expense_chain_section = await self.generic_service.fetch_native_query_one_from_collection(
                    collection_key=CollectionKey.REF_EXPENSE_CHAIN_INSTITUTION,
                    accept_language= self.accept_language,
                    native_query={
                        "_id":ObjectId(ref_expense_chain_chapter['ref_expense_chain_institution_id']),
                    }
            )
            ref_expense_chain_institution = await self.generic_service.fetch_native_query_one_from_collection(
                    collection_key=CollectionKey.REF_EXPENSE_CHAIN_INSTITUTION,
                    accept_language= self.accept_language,
                    native_query={
                        "_id":ObjectId(ref_expense_chain_section['ref_expense_chain_institution_id']),
                    }
            )

            user = await self.generic_service.fetch_native_query_one_from_collection(
                    collection_key=CollectionKey.SYS_USER,
                    accept_language= self.accept_language,
                    native_query={
                        "_id":ObjectId(operation["created_by_id"]),
                    }
            )

            previous_step = await self.generic_service.fetch_native_query_one_from_collection(
                    collection_key=CollectionKey.REF_BASIC_EXPENSE_STEPS,
                    accept_language= self.accept_language,
                    native_query={
                        "_id":ObjectId(operation["previous_step_id"]),
                    }
            )
            next_step = await self.generic_service.fetch_native_query_one_from_collection(
                    collection_key=CollectionKey.REF_BASIC_EXPENSE_STEPS,
                    accept_language= self.accept_language,
                    native_query={
                        "_id":ObjectId(operation["next_step_id"]),
                    }
            )
            cfg_organization_shared_period = await self.generic_service.fetch_native_query_one_from_collection(
                    collection_key=CollectionKey.CFG_ORGANIZATION_SHARED_PERIOD,
                    accept_language= self.accept_language,
                    native_query={
                        "_id":ObjectId(operation["cfg_organization_shared_period_id"]),
                    }
            )
            if not cfg_organization_shared_period:
                message = self.get_response_message(MessageCategory.NOT_FOUND, "NO_SUCH_CURRENCY_DATA_FOUND", self.accept_language)
                raise HTTPException(status_code=404, detail=message)

            cfg_organization_period_type = await self.generic_service.fetch_native_query_one_from_collection(
                    collection_key=CollectionKey.CFG_ORGANIZATION_PERIOD_TYPE,
                    accept_language= self.accept_language,
                    native_query={
                        "_id":ObjectId(cfg_organization_shared_period["cfg_organization_period_type_id"]),
                    }
            )
            if not cfg_organization_period_type:
                message = self.get_response_message(MessageCategory.NOT_FOUND, "NO_SUCH_CURRENCY_DATA_FOUND", self.accept_language)
                raise HTTPException(status_code=404, detail=message)


            ref_period_type = await self.generic_service.fetch_native_query_one_from_collection(
                    collection_key=CollectionKey.REF_PERIOD_TYPE,
                    accept_language= self.accept_language,
                    native_query={
                        "_id":ObjectId(cfg_organization_period_type["ref_period_type_id"]),
                    }
            )
            if not ref_period_type:
                message = self.get_response_message(MessageCategory.NOT_FOUND, "NO_SUCH_CURRENCY_DATA_FOUND", self.accept_language)
                raise HTTPException(status_code=404, detail=message)

            current_step = await self.generic_service.fetch_native_query_one_from_collection(
                    collection_key=CollectionKey.REF_BASIC_EXPENSE_STEPS,
                    accept_language= self.accept_language,
                    output_data_type=OutputDataType.DATA_TABLE,
                    native_query={
                        "_id":ObjectId(operation["ref_basic_expense_step_id"]),
                    }
            )

            cfg_beneficiary = None
            if 'cfg_beneficiary_id' in operation:
                cfg_beneficiary = await self.generic_service.fetch_native_query_one_from_collection(
                        collection_key=CollectionKey.CFG_LEGAL_BENEFICIARY,
                        accept_language= self.accept_language,
                        native_query={
                            "_id":ObjectId(operation["cfg_beneficiary_id"]),
                        }
                )

            inner_agent_beneficiary = None
            if 'inner_agent_beneficiary_id' in operation:
                inner_agent_pipeline = [
                    {
                        '$lookup': {
                            'from': f"{CollectionKey.CFG_FUNCTION.model_name}",
                            'localField': 'cfg_function_id',
                            'foreignField': '_id',
                            'as': 'unwind__cfg_function'
                        }
                    }, {
                        '$unwind': {
                            'path': '$unwind__cfg_function',
                            'preserveNullAndEmptyArrays': True
                        }
                    },
                    {
                        '$lookup': {
                            'from': f"{CollectionKey.CFG_GRADE.model_name}",
                            'localField': 'cfg_grade_id',
                            'foreignField': '_id',
                            'as': 'unwind__cfg_grade'
                        }
                    }, {
                        '$unwind': {
                            'path': '$unwind__cfg_grade',
                            'preserveNullAndEmptyArrays': True
                        }
                    },
                    {
                        '$lookup': {
                            'from': f"{CollectionKey.SYS_PERSON.model_name}",
                            'localField': 'sys_person_id',
                            'foreignField': '_id',
                            'as': 'unwind__sys_person'
                        }
                    }, {
                        '$unwind': {
                            'path': '$unwind__sys_person',
                            'preserveNullAndEmptyArrays': True
                        }
                    },
                    {
                        '$match': {
                            # 'sys_organization_id': ObjectId(operation['sys_organization_id']),
                            '_id': ObjectId(operation["inner_agent_beneficiary_id"])
                        }
                    }
                ]
                inner_agent = await self.generic_service.fetch_native_aggregate_data_from_collection(
                    collection_key=CollectionKey.SYS_ORGANIZATION_AGENT,
                    output_data_type=OutputDataType.DEFAULT.value,
                    accept_language= self.accept_language,
                    pipeline=inner_agent_pipeline,
                )
                # print(inner_agent)
                if len(inner_agent) > 0:
                    inner_agent_beneficiary = inner_agent[0]

            public_accountant_pipeline = [
                    {
                        '$lookup': {
                            'from': f"{CollectionKey.SYS_ORGANIZATION_AGENT.model_name}",
                            'localField': 'sys_organization_agent_id',
                            'foreignField': '_id',
                            'as': 'unwind__sys_organization_agent'
                        }
                    }, {
                        '$unwind': {
                            'path': '$unwind__sys_organization_agent',
                            'preserveNullAndEmptyArrays': True
                        }
                    },
                    {
                        '$lookup': {
                            'from': f"{CollectionKey.CFG_FUNCTION.model_name}",
                            'localField': 'unwind__sys_organization_agent.cfg_function_id',
                            'foreignField': '_id',
                            'as': 'unwind__cfg_function'
                        }
                    }, {
                        '$unwind': {
                            'path': '$unwind__cfg_function',
                            'preserveNullAndEmptyArrays': True
                        }
                    },
                    {
                        '$lookup': {
                            'from': f"{CollectionKey.CFG_GRADE.model_name}",
                            'localField': 'unwind__sys_organization_agent.cfg_grade_id',
                            'foreignField': '_id',
                            'as': 'unwind__cfg_grade'
                        }
                    }, {
                        '$unwind': {
                            'path': '$unwind__cfg_grade',
                            'preserveNullAndEmptyArrays': True
                        }
                    },
                    {
                        '$lookup': {
                            'from': f"{CollectionKey.SYS_PERSON.model_name}",
                            'localField': 'unwind__sys_organization_agent.sys_person_id',
                            'foreignField': '_id',
                            'as': 'unwind__sys_person'
                        }
                    }, {
                        '$unwind': {
                            'path': '$unwind__sys_person',
                            'preserveNullAndEmptyArrays': True
                        }
                    },
                    {
                        '$match': {
                            # 'sys_organization_id': ObjectId(operation['sys_organization_id']),
                            '_id': ObjectId(operation["cfg_organization_public_accountant_id"])
                        }
                    }
                ]

                # print(f"\n\n pipeline : {pipeline}")
            public_accountans = await self.generic_service.fetch_native_aggregate_data_from_collection(
                collection_key=CollectionKey.CFG_ORG_PUBLIC_ACCOUNTANT,
                output_data_type=OutputDataType.DEFAULT.value,
                accept_language= self.accept_language,
                pipeline=public_accountant_pipeline,
            )

            if len(public_accountans) == 0:
                message = self.get_response_message(MessageCategory.NOT_FOUND, "NO_SUCH_DATA_DATA_FOUND", self.accept_language)
                raise HTTPException(status_code=404, detail=message)


            comments = await self.generic_service.fetch_data_from_collection(
                collection_key=CollectionKey.OPS_EXPENSE_CHAIN_COMMENT,
                accept_language= self.accept_language,
                output_data_type=OutputDataType.DEFAULT,
                all_data=False,
                page=page,
                limit=limit,
                query={
                    "filter__ops_expense_operation_id":operation['id'],
                    "include__parent___users___as___sys_user___local__key____id___foreign__key___sys_user_id":'',
                    "include__parent___persons___as___sys_person___local__key____id___foreign__key___sys_person_id":'',
                },
                sort=sort
            )
            attachments = await self.generic_service.fetch_data_from_collection(
                collection_key=CollectionKey.OPS_EXPENSE_ATTACHMENT,
                all_data=True,
                page=0,
                limit=10,
                output_data_type=OutputDataType.DEFAULT,
                accept_language= self.accept_language,
                query={
                    "filter__ops_expense_operation_id":operation['id'],
                    # "filter__cfg_organization_expense_chain_step_id":operation['current_step_id'],
                    "include__parent___files___as___arch_file___local__key____id___foreign__key___arch_file_id":'',
                    "include__parent___expenseAttachDocTypes___as___attachNature___local__key____id___foreign__key___ops_expense_attachment_type_id":'',
                }
            )


            _expense_chain_imputations = []
            if isinstance( operation['expense_chain_imputations'],list) and len(operation['expense_chain_imputations'])> 0:
                for exp in operation['expense_chain_imputations']:
                    currency_id = exp.ref_currency_id
                    if not currency_id:
                        continue
                    currency = await self.generic_service.fetch_native_query_one_from_collection(
                            collection_key=CollectionKey.REF_CURRENCY,
                            accept_language= self.accept_language,
                            native_query={
                                "_id":ObjectId(exp.ref_currency_id),
                            }
                    )
                    if not currency:
                        continue
                    ref_expense = await self.generic_service.fetch_native_query_one_from_collection(
                            collection_key=CollectionKey.REF_EXPENSE,
                            accept_language= self.accept_language,
                            native_query={
                                "_id":ObjectId(exp.ref_expense_id),
                            }
                    )
                    if not ref_expense:
                        continue
                    _expense_chain_imputations.append({
                        "id": str(exp.id),
                        "imputation_number": exp.imputation_number,
                        "amount": exp.amount,
                        "description":  exp.description,
                        "cfg_budget_allocation_id": str(exp.cfg_budget_allocation_id),
                        "ref_currency_id": str(exp.ref_currency_id),
                        "ref_currency":currency,
                        "ref_expense_id": str(exp.ref_expense_id),
                        "ref_expense":ref_expense,
                    })
            _expense_amounts = []
            if isinstance( operation['expense_amounts'],list) and len(operation['expense_amounts'])> 0:
                for elem in operation['expense_amounts']:
                    self.app_debug_print(f'\n\n\n elem : {elem}\n\n\n')
                    currency_id = str(elem.ref_currency_id) #sys_person
                    self.app_debug_print(f'\n\n\n currency_id : {currency_id}\n\n\n')
                    if not currency_id:
                        continue
                    currency = await self.generic_service.fetch_native_query_one_from_collection(
                            collection_key=CollectionKey.REF_CURRENCY,
                            accept_language= self.accept_language,
                            native_query={
                                "_id":ObjectId(elem.ref_currency_id),
                            }
                    )
                    self.app_debug_print(f'\n\n\n currency : {currency}\n\n\n')
                    if not currency:
                        continue
                    _expense_amounts.append({
                        "id": str(elem.id),
                        "amount": elem.amount,
                        "ref_currency_id": str(elem.ref_currency_id),
                        "ref_currency":currency,
                    })

            cfg_section_credit_sub_manager_info = await self.generic_service.fetch_one_from_collection(
                collection_key=CollectionKey.CFG_SECTION_CREDIT_SUB_MANAGER,
                output_data_type = OutputDataType.DEFAULT.value,
                query={
                    "filter___id":str(operation['cfg_section_credit_sub_manager_id']).strip()
                }
            )
            cfg_section_credit_sub_manager = await self.generic_service.fetch_one_from_collection(
                    collection_key=CollectionKey.SYS_ORGANIZATION_AGENT,
                    accept_language= self.accept_language,
                    query={
                        "filter___id":ObjectId(cfg_section_credit_sub_manager_info["sys_organization_agent_id"]),
                        "include__parent___persons___as___sys_person___local__key____id___foreign__key___sys_person_id":'',
                        "include__parent___cfgFonctions___as___cfg_function___local__key____id___foreign__key___cfg_function_id":'',
                    }
            )
            cfg_section_credit_manager_info = await self.generic_service.fetch_one_from_collection(
                collection_key=CollectionKey.CFG_SECTION_CREDIT_MANAGER,
                output_data_type = OutputDataType.DEFAULT.value,
                query={
                    "filter___id":str(operation['cfg_section_credit_manager_id']).strip()
                }
            )
            cfg_section_credit_manager = await self.generic_service.fetch_one_from_collection(
                    collection_key=CollectionKey.SYS_ORGANIZATION_AGENT,
                    accept_language= self.accept_language,
                    query={
                        "filter___id":ObjectId(cfg_section_credit_manager_info["sys_organization_agent_id"]),
                        "include__parent___persons___as___sys_person___local__key____id___foreign__key___sys_person_id":'',
                        "include__parent___cfgFonctions___as___cfg_function___local__key____id___foreign__key___cfg_function_id":'',
                    }
            )
            ref_expense = await self.generic_service.fetch_one_from_collection(
                collection_key=CollectionKey.REF_EXPENSE,
                output_data_type = OutputDataType.DEFAULT.value,
                query={
                    "filter___id":str(operation['ref_expense_id']).strip()
                }
            )

            cfg_legal_beneficiary = {}
            if operation['expense_beneficiary_type'] == EExpenseOpsBeneficiaryType.LEGAL_BENEFICIARY:
                cfg_legal_beneficiary = await self.generic_service.fetch_one_from_collection(
                    collection_key=CollectionKey.CFG_LEGAL_BENEFICIARY,
                    output_data_type = OutputDataType.DEFAULT.value,
                    query={
                        "filter___id":str(operation['cfg_legal_beneficiary_id']).strip()
                    }
                )

            cfg_physical_beneficiary = {}
            if operation['expense_beneficiary_type'] == EExpenseOpsBeneficiaryType.PHYSICAL_BENEFICIARY:
                cfg_physical_beneficiary = await self.generic_service.fetch_one_from_collection(
                    collection_key=CollectionKey.CFG_PHYSICAL_BENEFICIARY,
                    output_data_type = OutputDataType.DEFAULT.value,
                    query={
                        "filter___id":str(operation['cfg_physical_beneficiary_id']).strip()
                    }
                )

            formated_expense_chain_operations = {
                    "case_number": str(operation["case_number"]),
                    "entry_date": str(operation["entry_date"]),
                    "opening_date": str(operation["opening_date"]),
                    "expense_chain_generator_act": str(operation["expense_chain_generator_act"]),
                    "voucher_number": str(operation["voucher_number"]),
                    "status": str(operation["status"]),
                    'expense_chain_imputations':_expense_chain_imputations,
                    'expense_amounts':_expense_amounts,
                    'comments':comments,
                    'attachments':attachments,
                    "id": str(operation["id"]),

                    "organization": organization,
                    "sys_organization_id": str(operation["sys_organization_id"]),

                    "ref_expense_id": str(operation["ref_expense_id"]),
                    "ref_expense_nature":ref_expense,

                    "ref_period_type":ref_period_type,


                    "ref_period_type":ref_period_type,

                    "cfg_expense_chain_outgoint_type_id": str(operation["cfg_expense_chain_outgoint_type_id"]),
                    "cfg_expense_chain_outgoint_type": cfg_expense_chain_outgoint_type,

                    "ref_budget_year_id": str(operation["ref_budget_year_id"]),
                    "ref_budget_year":current_budget_year,


                    "cfg_section_credit_sub_manager":cfg_section_credit_sub_manager,
                    "cfg_section_credit_sub_manager_id": str(operation["cfg_section_credit_sub_manager_id"]),

                    "cfg_section_credit_manager":cfg_section_credit_manager,
                    "cfg_section_credit_manager_id": str(operation["cfg_section_credit_manager_id"]),

                    "cfg_expense_chain_procedure_type":cfg_expense_chain_procedure_type,
                    "cfg_expense_chain_procedure_type_id": str(operation["cfg_expense_chain_procedure_type_id"]),

                    "ref_expense_chain_chapter_id": str(operation["ref_expense_chain_institution_id"]),
                    "ref_expense_chain_institution": ref_expense_chain_institution,

                    "ref_expense_chain_section": ref_expense_chain_section,
                    "ref_expense_chain_chapter": ref_expense_chain_chapter,

                    "sys_user_id": str(operation["created_by_id"]),
                    "sys_user": user,

                    "current_step_id": str(operation["ref_basic_expense_step_id"]),
                    "current_step": current_step,

                    "previous_step_id": str(operation["previous_step_id"]),
                    "previous_step":previous_step,

                    "next_step_id": str(operation["next_step_id"]),
                    "next_step":next_step,

                    "cfg_organization_shared_period_id": str(operation["cfg_organization_shared_period_id"]),
                    "cfg_organization_shared_period": cfg_organization_shared_period,

                    "cfg_legal_beneficiary_id": str(operation["cfg_legal_beneficiary_id"]) if 'cfg_legal_beneficiary_id' in operation else None,
                    "cfg_legal_beneficiary": cfg_legal_beneficiary,

                    "cfg_physical_beneficiary_id": str(operation["cfg_physical_beneficiary_id"]) if 'cfg_physical_beneficiary_id' in operation else None,
                    "cfg_physical_beneficiary": cfg_physical_beneficiary,

                    "cfg_organization_public_accountant_id": str(operation["cfg_organization_public_accountant_id"]),
                    "cfg_organization_public_accountant": public_accountans[0],

                    "expense_beneficiary_type": operation["expense_beneficiary_type"]
                }



            return  CustomJSONResponse(
                status_code=status.HTTP_200_OK,
                content={
                    "status_code":status.HTTP_200_OK,
                    "data":formated_expense_chain_operations
                }
            )

        except Exception as e:
            self.app_debug_print(f"Error logged in : {e}",True)
            # Get translated message
            message = self.get_response_message(MessageCategory.EXCEPTIONS, "INTERNAL_ERROR", self.accept_language)
            # Check if the exception is an HTTPException
            if isinstance(e, HTTPException):
                raise HTTPException(
                    status_code=e.status_code,
                    detail=e.detail or message
                )
            else:

                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail=message
                )

    async def fetch_expense_account_accountant(
        self,
        request: Request,
        output_data_type: Optional[OutputDataType] = Query(OutputDataType.DEFAULT, description="Format data for selection"),
        endpoint_call: Optional[bool] = False,
        all_data: Optional[bool] = Query(False, description="Fetch all data"),
        page: Optional[int] = Query(0, description="Page number for pagination"),
        limit: Optional[int] = Query(10, description="Number of items per page")
    ):
        try:
            # DECODE USER TOKEN
            user_details = await self.get_user_info(request,self.accept_language)
            api_Consumer = await self.get_api_consumer(request,self.accept_language)
            user_profil = await self.get_user_profil(request,self.accept_language)

            raw_query_params: Dict[str, str] = dict(request.query_params)
            raw_query_params = {
                **raw_query_params,
                "filter__sys_organization_id": str(user_details['sys_organization_id'])
            }
            print(f"\n\n\n {raw_query_params}")
            query_params = self.convert_query_params(raw_query_params)
            sort = query_params.get('sort', {'created_at': -1})
            expense_account_accountant = await self.generic_service.fetch_data_from_collection(
                collection_key=CollectionKey.CFG_EXPENSE_ACCOUNT_ACCOUNTANT,
                all_data=all_data,
                page=page,
                limit=limit,
                output_data_type=OutputDataType(output_data_type).value,
                accept_language=self.accept_language,
                query={
                    **raw_query_params,
                },
                user=user_details,
                sort=sort
            )
            if not expense_account_accountant:
                return  CustomJSONResponse(
                    status_code=status.HTTP_200_OK,
                    content={
                        "status_code":status.HTTP_200_OK,
                        "limit":0,
                        "max":0,
                        "data":[]
                    }
                )

            formated_expense_accountant = []
            for operation in expense_account_accountant: 
                self.app_debug_print(f"\n\n\n\n operation >>>>: {operation} \n\n\n\n",True)
                if output_data_type == OutputDataType.DATA_TABLE.value:
                    sys_organization_id = operation.get('sys_organization_id',{}).get('display_value',None)
                    ops_expense_account_id = operation.get('ops_expense_account_id',{}).get('display_value',None)
                    sys_user_id = operation.get('sys_user_id',{}).get('display_value',None)
                elif output_data_type == OutputDataType.DEFAULT.value:
                    sys_user_id = operation.get('sys_user_id',None)
                    ops_expense_account_id = operation.get('ops_expense_account_id',None)
                    sys_organization_id = operation.get('sys_organization_id',None)
                elif output_data_type == OutputDataType.TREE.value:
                    ops_expense_account_id = operation.get('ops_expense_account_id',None)
                    sys_user_id = operation.get('sys_user_id',None)
                    sys_organization_id = operation.get('sys_organization_id',None)
                else :
                    sys_organization_id:None
                    ops_expense_account_id:None
                    sys_user_id:None

                user = await self.generic_service.fetch_native_aggregate_one_from_collection(
                        collection_key=CollectionKey.SYS_USER,
                        accept_language= self.accept_language,
                        output_data_type=output_data_type,
                        pipeline=[
                            {
                                '$match':{
                                    "_id":ObjectId(sys_user_id),
                                }
                            },
                            # {
                            #     "$project": {
                            #         "id": "$_id",
                            #         "username": "$username",
                            #         "first_name": "$first_name",
                            #         "last_name": "$last_name",
                            #         "gender": "$gender",
                            #         "email": "$email",
                            #         "phonenumber": "$phonenumber",
                            #     }
                            # }
                        ]
                )
                expense_account = await self.generic_service.fetch_native_query_one_from_collection(
                        collection_key=CollectionKey.OPS_EXPENSE_ACCOUNT,
                        accept_language= self.accept_language,
                        output_data_type=output_data_type,
                        native_query={
                            "_id":ObjectId(ops_expense_account_id),
                        }
                )

                formated_expense_accountant.append({
                    # **operation,
                    "id": operation['id'],
                    "sys_user_id": user['id'],
                    "username": user['username'],
                    "first_name": user['first_name'],
                    "last_name":user['last_name'],
                    "gender": user['gender'],
                    "email": user['email'],
                    "phonenumber": user['phone_number'],
                    # "user":{
                    #      "id": user['id'],
                    #     "username": user['username'],
                    #     "first_name": user['first_name'],
                    #     "last_name":user['last_name'],
                    #     "gender": user['gender'],
                    #     "email": user['email'],
                    #     "phonenumber": user['phone_number'],
                    # },
                    # 'expense_account':expense_account
                })


            extra_data = {}
            # if OutputDataType(output_data_type).value == OutputDataType.DATA_TABLE:
            if not all_data:
                # get max
                max_data = await self.generic_service.count_data_from_collection(
                    collection_key=CollectionKey.CFG_EXPENSE_ACCOUNT_ACCOUNTANT,
                    accept_language=self.accept_language,
                    query={
                        **query_params
                    },
                    user=user_details
                )
                extra_data = {
                    "max":max_data,
                    "limit":limit
                }
            return  CustomJSONResponse(
                status_code=status.HTTP_200_OK,
                content={
                    "status_code":status.HTTP_200_OK,
                    "data":formated_expense_accountant,
                    **extra_data
                }
            )

        except Exception as e:
            self.app_debug_print(f"Error logged in : {e}",True)
            # Get translated message
            message = self.get_response_message(MessageCategory.EXCEPTIONS, "INTERNAL_ERROR", self.accept_language)
            # Check if the exception is an HTTPException
            if isinstance(e, HTTPException):
                raise HTTPException(
                    status_code=e.status_code,
                    detail=e.detail or message
                )
            else:

                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail=message
                )
            
    async def fetch_accountant_linked_expense_account(
        self,
        request: Request,
        output_data_type: Optional[OutputDataType] = Query(OutputDataType.DEFAULT, description="Format data for selection"),
        endpoint_call: Optional[bool] = False,
        all_data: Optional[bool] = Query(False, description="Fetch all data"),
        page: Optional[int] = Query(0, description="Page number for pagination"),
        limit: Optional[int] = Query(10, description="Number of items per page")
    ):
        try:
            # DECODE USER TOKEN
            user_details = await self.get_user_info(request,self.accept_language)
            api_Consumer = await self.get_api_consumer(request,self.accept_language)
            user_profil = await self.get_user_profil(request,self.accept_language)

            raw_query_params: Dict[str, str] = dict(request.query_params)
            raw_query_params = {
                **raw_query_params,
                "filter__sys_organization_id": str(user_details['sys_organization_id'])
            }
            print(f"\n\n\n {raw_query_params}")
            query_params = self.convert_query_params(raw_query_params)
            sort = query_params.get('sort', {'created_at': -1})
            expense_account_accountant = await self.generic_service.fetch_data_from_collection(
                collection_key=CollectionKey.CFG_EXPENSE_ACCOUNT_ACCOUNTANT,
                all_data=all_data,
                page=page,
                limit=limit,
                output_data_type=OutputDataType(output_data_type).value,
                accept_language=self.accept_language,
                query={
                    # **raw_query_params,
                    "filter__sys_user_id":user_details['id']
                },
                user=user_details,
                sort=sort
            )
            if not expense_account_accountant:
                return  CustomJSONResponse(
                    status_code=status.HTTP_200_OK,
                    content={
                        "status_code":status.HTTP_200_OK,
                        "limit":0,
                        "max":0,
                        "data":[]
                    }
                )

            formated_expense_accountant = []
            for operation in expense_account_accountant: 
                self.app_debug_print(f"\n\n\n\n operation >>>>: {operation} \n\n\n\n",True)
                if output_data_type == OutputDataType.DATA_TABLE.value:
                    ops_expense_account_id = operation.get('ops_expense_account_id',{}).get('display_value',None)
                elif output_data_type == OutputDataType.DEFAULT.value:
                    ops_expense_account_id = operation.get('ops_expense_account_id',None)
                elif output_data_type == OutputDataType.TREE.value:
                    ops_expense_account_id = operation.get('ops_expense_account_id',None)

                else :
                    ops_expense_account_id:None
                expense_account = await self.generic_service.fetch_native_query_one_from_collection(
                        collection_key=CollectionKey.OPS_EXPENSE_ACCOUNT,
                        accept_language= self.accept_language,
                        output_data_type=output_data_type,
                        native_query={
                            "_id":ObjectId(ops_expense_account_id),
                        }
                )
                if expense_account is not None:
                    formated_expense_accountant.append(expense_account)


            extra_data = {}
            if not all_data:
                # get max
                max_data = await self.generic_service.count_data_from_collection(
                    collection_key=CollectionKey.CFG_EXPENSE_ACCOUNT_ACCOUNTANT,
                    accept_language=self.accept_language,
                    query={
                        "filter__sys_user_id":user_details['id']
                        # **query_params
                    },
                    user=user_details
                )
                extra_data = {
                    "max":max_data,
                    "limit":limit
                }
            return  CustomJSONResponse(
                status_code=status.HTTP_200_OK,
                content={
                    "status_code":status.HTTP_200_OK,
                    "data":formated_expense_accountant,
                    **extra_data
                }
            )
        
        

        except Exception as e:
            self.app_debug_print(f"Error logged in : {e}",True)
            # Get translated message
            message = self.get_response_message(MessageCategory.EXCEPTIONS, "INTERNAL_ERROR", self.accept_language)
            # Check if the exception is an HTTPException
            if isinstance(e, HTTPException):
                raise HTTPException(
                    status_code=e.status_code,
                    detail=e.detail or message
                )
            else:

                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail=message
                )
    async def fetch_expense_verificators(
        self,
        request: Request,
        output_data_type: Optional[OutputDataType] = Query(OutputDataType.DEFAULT, description="Format data for selection"),
        endpoint_call: Optional[bool] = False,
        all_data: Optional[bool] = Query(False, description="Fetch all data"),
        page: Optional[int] = Query(0, description="Page number for pagination"),
        limit: Optional[int] = Query(10, description="Number of items per page")
    ):
        try:
            # DECODE USER TOKEN
            user_details = await self.get_user_info(request,self.accept_language)
            api_Consumer = await self.get_api_consumer(request,self.accept_language)
            user_profil = await self.get_user_profil(request,self.accept_language)

            raw_query_params: Dict[str, str] = dict(request.query_params)
            raw_query_params = {
                **raw_query_params,
                "filter__sys_organization_id": str(user_details['sys_organization_id'])
            }
            print(f"\n\n\n {raw_query_params}")
            query_params = self.convert_query_params(raw_query_params)
            sort = query_params.get('sort', {'created_at': -1})
            expense_verificators = await self.generic_service.fetch_data_from_collection(
                collection_key=CollectionKey.OPS_EXPENSE_VERIFICATOR,
                all_data=all_data,
                page=page,
                limit=limit,
                output_data_type=OutputDataType(output_data_type).value,
                accept_language=self.accept_language,
                query={
                    **raw_query_params,
                },
                user=user_details,
                sort=sort
            )
            if not expense_verificators:
                return  CustomJSONResponse(
                    status_code=status.HTTP_200_OK,
                    content={
                        "status_code":status.HTTP_200_OK,
                        "limit":0,
                        "max":0,
                        "data":[]
                    }
                )

            formated_expense_verificators = []
            for operation in expense_verificators: 
                self.app_debug_print(f"\n\n\n\n operation >>>>: {operation} \n\n\n\n",True)
                if output_data_type == OutputDataType.DATA_TABLE.value:
                    sys_organization_id = operation.get('sys_organization_id',{}).get('display_value',None)
                    sys_user_id = operation.get('sys_user_id',{}).get('display_value',None)
                elif output_data_type == OutputDataType.DEFAULT.value:
                    sys_user_id = operation.get('sys_user_id',None)
                    sys_organization_id = operation.get('sys_organization_id',None)
                elif output_data_type == OutputDataType.TREE.value:
                    sys_user_id = operation.get('sys_user_id',None)
                    sys_organization_id = operation.get('sys_organization_id',None)
                else :
                    sys_organization_id:None
                    sys_user_id:None

                user = await self.generic_service.fetch_native_aggregate_one_from_collection(
                        collection_key=CollectionKey.SYS_USER,
                        accept_language= self.accept_language,
                        output_data_type=output_data_type,
                        pipeline=[
                            {
                                '$match':{
                                    "_id":ObjectId(sys_user_id),
                                }
                            },
                            # {
                            #     "$project": {
                            #         "id": "$_id",
                            #         "username": "$username",
                            #         "first_name": "$first_name",
                            #         "last_name": "$last_name",
                            #         "gender": "$gender",
                            #         "email": "$email",
                            #         "phonenumber": "$phonenumber",
                            #     }
                            # }
                        ]
                ) 

                formated_expense_verificators.append({
                    # **operation,
                    "id": operation['id'],
                    "sys_user_id": user['id'],
                    "username": user['username'],
                    "first_name": user['first_name'],
                    "last_name":user['last_name'],
                    "gender": user['gender'],
                    "email": user['email'],
                    "phonenumber": user['phone_number'],
                    # "user":{
                    #      "id": user['id'],
                    #     "username": user['username'],
                    #     "first_name": user['first_name'],
                    #     "last_name":user['last_name'],
                    #     "gender": user['gender'],
                    #     "email": user['email'],
                    #     "phonenumber": user['phone_number'],
                    # },
                    # 'expense_account':expense_account
                })


            extra_data = {}
            # if OutputDataType(output_data_type).value == OutputDataType.DATA_TABLE:
            if not all_data:
                # get max
                max_data = await self.generic_service.count_data_from_collection(
                    collection_key=CollectionKey.OPS_EXPENSE_VERIFICATOR,
                    accept_language=self.accept_language,
                    query={
                        **query_params
                    },
                    user=user_details
                )
                extra_data = {
                    "max":max_data,
                    "limit":limit
                }
            return  CustomJSONResponse(
                status_code=status.HTTP_200_OK,
                content={
                    "status_code":status.HTTP_200_OK,
                    "data":formated_expense_verificators,
                    **extra_data
                }
            )

        except Exception as e:
            self.app_debug_print(f"Error logged in : {e}",True)
            # Get translated message
            message = self.get_response_message(MessageCategory.EXCEPTIONS, "INTERNAL_ERROR", self.accept_language)
            # Check if the exception is an HTTPException
            if isinstance(e, HTTPException):
                raise HTTPException(
                    status_code=e.status_code,
                    detail=e.detail or message
                )
            else:

                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail=message
                )

    async def download_expense_account_journal(
        self,
        request: Request,
        output_data_type: Optional[OutputDataType] = Query(OutputDataType.DEFAULT, description="Format data for selection"),
        endpoint_call: Optional[bool] = False,
    ):
        try:
            # DECODE USER TOKEN
            user_details = await self.get_user_info(request,self.accept_language)
            api_Consumer = await self.get_api_consumer(request,self.accept_language)
            user_profil = await self.get_user_profil(request,self.accept_language)

            raw_query_params: Dict[str, str] = dict(request.query_params)
            raw_query_params = {
                **raw_query_params,
                "filter__sys_organization_id": str(user_details['sys_organization_id'])
            }
            print(f"\n\n\n raw_query_params :.> {raw_query_params} \n\n\n")
            query_params = self.convert_query_params(raw_query_params)
            sort = query_params.get('sort', {'created_at': -1})

            ops_expense_account_id = query_params.get('filter__ops_expense_account_id',None)
            # fetch account info
            expense_account =  await self.generic_service.fetch_one_from_collection(
                collection_key=CollectionKey.OPS_EXPENSE_ACCOUNT,
                output_data_type=OutputDataType.DEFAULT,
                accept_language=self.accept_language,
                query={
                    "filter___id": ops_expense_account_id
                }
            )
            if not expense_account:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ce compte n'existe pas")

            currency = await self.generic_service.fetch_one_from_collection(
                collection_key=CollectionKey.REF_CURRENCY,
                output_data_type=OutputDataType.DEFAULT,
                accept_language=self.accept_language,
                query={
                    "filter___id": expense_account['ref_currency_id']
                }
            )
            if not currency:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Devise introuvable")

            first_day = pd.to_datetime('today').replace(day=1)
            last_day = pd.to_datetime('today') + pd.offsets.MonthEnd(0)
            query = {
                    # **raw_query_params,
                    "filter__ops_expense_account_id": ops_expense_account_id,
                    "filter__created_at":{
                        '$gte':first_day,
                        '$lte':last_day,
                    }
                }
            expense_account_histories = await self.generic_service.fetch_data_from_collection(
                collection_key=CollectionKey.OPS_EXPENSE_ACCOUNT_HISTORY,
                all_data=True,
                page=0,
                limit=50,
                output_data_type=OutputDataType(output_data_type).value,
                accept_language=self.accept_language,
                query=query,
                user=user_details,
                sort=sort
            )
            if not expense_account_histories:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ce compte n'a auccun journal")

            # Process expense account histories to create transactions
            transactions = []
            total_debits = 0.0
            total_credits = 0.0
            debit_count = 0
            credit_count = 0

            # Calculate initial balance (balance before the first transaction in the period)
            # Sort transactions by date to get the chronological order
            sorted_histories = expense_account_histories # sorted(expense_account_histories, key=lambda x: x.get('created_at', ''))

            # Get initial balance from the first transaction's solde minus its amount
            initial_balance = expense_account['balance']
            if sorted_histories:
                first_transaction = sorted_histories[0]
                first_amount = float(first_transaction.get('amount', 0))
                first_movement_type = first_transaction.get('account_movement_type')
                first_solde = first_transaction.get('solde', 0)

                if first_solde:
                    # Calculate initial balance from first transaction
                    if first_movement_type in ['CREDIT', 'TRANSFER_IN']:
                        initial_balance = first_solde - first_amount
                    elif first_movement_type in ['DEBIT', 'TRANSFER_OUT']:
                        initial_balance = first_solde + first_amount
                else:
                    # Fallback: reverse calculate from current balance
                    initial_balance = expense_account['balance']
                    for history in reversed(sorted_histories):
                        amount = float(history.get('amount', 0))
                        movement_type = history.get('account_movement_type')

                        # Reverse the transaction to get the initial balance
                        if movement_type in ['CREDIT', 'TRANSFER_IN']:
                            initial_balance -= amount
                        elif movement_type in ['DEBIT', 'TRANSFER_OUT']:
                            initial_balance += amount

            # Process each history entry to create transaction records
            print(f"DEBUG - Total expense_account_histories found: {len(expense_account_histories)}")

            for i, history in enumerate(expense_account_histories):
                print(f"DEBUG - Processing history record {i+1}: {history}")

                # Extract transaction data
                transaction_date = history.get('created_at')
                if isinstance(transaction_date, str):
                    transaction_date = datetime.fromisoformat(transaction_date.replace('Z', '+00:00'))
                elif transaction_date is None:
                    transaction_date = datetime.now()

                amount = float(history.get('amount', 0))
                movement_type = history.get('account_movement_type', 'DEBIT')
                description = history.get('description_str', 'Transaction')
                identifier = history.get('identifier', 'N/A')
                solde = history.get('solde', 0)

                # Debug print to see what we're getting
                print(f"DEBUG - Processing transaction: amount={amount}, movement_type='{movement_type}', solde={solde}")

                # Skip transactions with 0 amount unless they have a valid solde
                if amount == 0 and solde == 0:
                    print(f"DEBUG - Skipping transaction with 0 amount and 0 solde")
                    continue

                # Format amounts with currency
                formatted_amount = f"{amount:,.2f} {currency['symbol']}"
                formatted_balance = f"{solde:,.2f} {currency['symbol']}" if solde else f"{expense_account['balance']:,.2f} {currency['symbol']}"

                # Determine debit/credit based on movement type (more flexible matching)
                debit_amount = ""
                credit_amount = ""

                # Convert movement_type to uppercase and check various possible values
                movement_type_upper = str(movement_type).upper()

                # Check for debit-type movements
                if movement_type_upper in ['DEBIT', 'TRANSFER_OUT', 'TRANSFERT_OUT', 'SORTIE', 'DÉBIT']:
                    debit_amount = formatted_amount
                    total_debits += amount
                    debit_count += 1
                    print(f"DEBUG - Classified as DEBIT: {formatted_amount}")
                # Check for credit-type movements
                elif movement_type_upper in ['CREDIT', 'TRANSFER_IN', 'TRANSFERT_IN', 'ENTREE', 'CRÉDIT']:
                    credit_amount = formatted_amount
                    total_credits += amount
                    credit_count += 1
                    print(f"DEBUG - Classified as CREDIT: {formatted_amount}")
                else:
                    # If we can't determine the type, try to infer from the amount and balance change
                    print(f"DEBUG - Unknown movement type '{movement_type}', trying to infer from data")

                    # If amount > 0, assume it's a debit (expense/outgoing)
                    if amount > 0:
                        debit_amount = formatted_amount
                        total_debits += amount
                        debit_count += 1
                        print(f"DEBUG - Inferred as DEBIT: {formatted_amount}")
                    else:
                        # This shouldn't happen with positive amounts, but just in case
                        credit_amount = formatted_amount
                        total_credits += amount
                        credit_count += 1
                        print(f"DEBUG - Inferred as CREDIT: {formatted_amount}")

                # Create transaction record
                transaction = {
                    "date": transaction_date.strftime("%d/%m/%Y"),
                    "reference": identifier,
                    "description": description,
                    "debit": debit_amount,
                    "credit": credit_amount,
                    "balance": formatted_balance
                }

                transactions.append(transaction)
                print(f"DEBUG - Added transaction: {transaction}")

            # Generate document metadata
            expense_number = GeneratorService.generate_otp(length=8)
            qr_generator = QrcodeService()
            datetime_service = DatetimeService(self.accept_language)
            qr_base64 = qr_generator.generate_qr_code(expense_number, base64_encoded=True)
            amount_in_letter = self.amount_to_letters(expense_account['balance'], self.accept_language)

            # Format totals
            formatted_total_debits = f"{total_debits:,.2f} {currency['symbol']}"
            formatted_total_credits = f"{total_credits:,.2f} {currency['symbol']}"
            formatted_initial_balance = f"{initial_balance:,.2f} {currency['symbol']}"
            formatted_final_balance = f"{expense_account['balance']:,.2f} {currency['symbol']}"

            # Fetch user signature from CFG_USER_SIGNATURE collection
            user_signature_url = None
            try:
                user_signature = await self.generic_service.fetch_one_from_collection(
                    collection_key=CollectionKey.CFG_USER_SIGNATURE,
                    output_data_type=OutputDataType.DEFAULT,
                    accept_language=self.accept_language,
                    query={
                        "filter__sys_user_id": user_details['id'],
                        "filter__is_configured": True
                    }
                )

                if user_signature and user_signature.get('arch_file_id'):
                    # Fetch the signature file details
                    signature_file = await self.generic_service.fetch_one_from_collection(
                        collection_key=CollectionKey.ARCH_FILE,
                        output_data_type=OutputDataType.DEFAULT,
                        accept_language=self.accept_language,
                        query={
                            "filter___id": user_signature['arch_file_id']
                        }
                    )

                    if signature_file and signature_file.get('file_url'):
                        user_signature_url = signature_file['file_url']
                        print(f"DEBUG - Found user signature: {user_signature_url}")
                    else:
                        print(f"DEBUG - Signature file not found or no URL available")
                else:
                    print(f"DEBUG - No user signature configured")

            except Exception as e:
                print(f"DEBUG - Error fetching user signature: {e}")
                # Continue without signature if there's an error

            document_data = {
                "bank_name": "Ministère des finances",
                "branch_name": "République démocratique du congo",
                "address": "Kinshasa",
                "contact_info": "",
                "qr_code": qr_base64,

                "account_holder": f"{expense_account['label']}",
                "account_number": f"{expense_account['account_number']}",
                "account_type": f"{expense_account['expense_account_type']}",
                "currency": f"{currency['code']} ({currency['symbol']})",
                "start_date": first_day.strftime("%d/%m/%Y"),
                "end_date": last_day.strftime("%d/%m/%Y"),
                "initial_balance": formatted_initial_balance,
                "final_balance": formatted_final_balance,

                "transactions": transactions,

                "total_debits": formatted_total_debits,
                "total_credits": formatted_total_credits,
                "debit_count": debit_count,
                "credit_count": credit_count,

                "letter_last_balance": f"{amount_in_letter} {currency['name']}",

                # User signature for document signing
                "user_signature": {
                    "signature_url": user_signature_url,
                    "user_name": f"{user_details.get('first_name', '')} {user_details.get('last_name', '')}".strip(),
                    "user_title": user_details.get('title', 'Responsable'),
                    "signature_date": datetime_service.format_date_with_locale(date=datetime.now(), add_time=True, locale_code='fr')
                },

                "generation_date": datetime_service.format_date_with_locale(date=datetime.now(), add_time=True, locale_code='fr')
            }



            # Create static folder structure: static/user_id/saved_files/
            user_id = str(user_details['id'])
            static_base_dir = os.path.join(os.getcwd(), "static")
            user_static_dir = os.path.join(static_base_dir, user_id)
            saved_files_dir = os.path.join(user_static_dir, "saved_files")

            # Create directories if they don't exist os.path.exists(saved_files_dir)
            os.makedirs(saved_files_dir, exist_ok=True)

            # Delete all existing files in the saved_files directory before generating new one
            if os.path.exists(saved_files_dir):
                import shutil
                for filename in os.listdir(saved_files_dir):
                    file_path = os.path.join(saved_files_dir, filename)
                    try:
                        if os.path.isfile(file_path) or os.path.islink(file_path):
                            os.unlink(file_path)
                        elif os.path.isdir(file_path):
                            shutil.rmtree(file_path)
                    except Exception as e:
                        print(f'Failed to delete {file_path}. Reason: {e}')

            # Generate unique file ID and filename
            file_str_id_composed = f"{uuid.uuid4()}_{user_id}_{int(datetime.now().timestamp())}"
            output_file_name = f"journal_compte_{file_str_id_composed}.pdf"
            output_file_path = os.path.join(saved_files_dir, output_file_name)

            # Get the current working directory for templates
            current_directory = os.getcwd()
            template_folder = os.path.join(current_directory, "templates")

            # Initialize the PdfService with the absolute path
            pdf_generator = PdfService(template_folder=template_folder)

            # Generate PDF from a template
            pdf_generator.generate_pdf_from_template(
                template_name="template-journal-compte.html",
                data=document_data,
                output_path=output_file_path
            )

            # Store file metadata in database
            download_file_url_composed = f"{settings.MAIN_APP_BASE_URL}/static/files/local-download-file?file_id={file_str_id_composed}"

            file_metadata = {
                "file_str_id_composed": file_str_id_composed,
                "file_name": output_file_name,
                "file_original_name": "journal_compte.pdf",
                "file_path": output_file_path,
                "file_url": download_file_url_composed,
                "file_extension": "pdf",
                "file_type": "application/pdf",
                "file_size": f"{os.path.getsize(output_file_path)}",
                "sys_user_id": user_details['id'],
                "sys_organization_id": user_details['sys_organization_id'],
                "created_at": datetime.now(),
                "is_local_file": True
            }

            # Save file metadata to ARCH_FILE collection
            saved_file_record = await self.generic_service.add_data_to_collection(
                CollectionKey.ARCH_FILE,
                file_metadata
            )


            return CustomJSONResponse(
                status_code=status.HTTP_200_OK,
                content={
                    "status_code": status.HTTP_200_OK,
                    "data": {
                        "file_name": output_file_name,
                        "download_url": download_file_url_composed,
                        "file_id": file_str_id_composed
                    },

                }
            )

        except Exception as e:
            self.app_debug_print(f"Error logged in : {e}",True)
            # Get translated message
            message = self.get_response_message(MessageCategory.EXCEPTIONS, "INTERNAL_ERROR", self.accept_language)
            # Check if the exception is an HTTPException
            if isinstance(e, HTTPException):
                raise HTTPException(
                    status_code=e.status_code,
                    detail=e.detail or message
                )
            else:

                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail=message
                )
    async def download_expense_accounts(
        self,
        request: Request,
        output_data_type: Optional[OutputDataType] = Query(OutputDataType.DEFAULT, description="Format data for selection"),
        endpoint_call: Optional[bool] = False,
    ):
        try:
            # DECODE USER TOKEN
            user_details = await self.get_user_info(request,self.accept_language)
            api_Consumer = await self.get_api_consumer(request,self.accept_language)
            user_profil = await self.get_user_profil(request,self.accept_language)

            raw_query_params: Dict[str, str] = dict(request.query_params)
            raw_query_params = {
                **raw_query_params,
                "filter__sys_organization_id": str(user_details['sys_organization_id'])
            }
            print(f"\n\n\n {raw_query_params}")
            query_params = self.convert_query_params(raw_query_params)
            sort = query_params.get('sort', {'created_at': -1})

            # fetch account info
            expense_accounts =  await self.generic_service.fetch_data_from_collection(
                collection_key=CollectionKey.OPS_EXPENSE_ACCOUNT,
                output_data_type=OutputDataType.DATA_TABLE,
                all_data=True,
                accept_language=self.accept_language,
                query={
                    "filter__sys_organization_id": str(user_details['sys_organization_id'])
                }
            )
            if not expense_accounts:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Aucun compte n'a été trouvé")


            # Format accounts for template
            formated_expense_accounts = []
            balances = []

            for account in expense_accounts:
                # Extract balance value safely
                balance_value = 0
                if isinstance(account.get('balance'), dict):
                    balance_value = float(account['balance'].get('display_value', 0))
                else:
                    balance_value = float(account.get('balance', 0))

                balances.append(balance_value)

                # Extract account details safely
                account_name = ""

                if isinstance(account.get('label'), dict):
                    account_name = account['label'].get('display_value', '')
                else:
                    account_name = account.get('label', '')

                currency_symbol = ''
                if isinstance(account.get('ref_currency_id'), dict):
                    account_name = account['ref_currency_id'].get('meta', {}).get('data_source_value', {}).get('symbol', '')
                else:
                    account_name = account.get('ref_currency_id', '')

                account_number = ""
                if isinstance(account.get('account_number'), dict):
                    account_number = account['account_number'].get('display_value', '')
                else:
                    account_number = account.get('account_number', '')

                formated_expense_accounts.append({
                    "name": account_name,
                    "number": account_number,
                    "balance": f"{balance_value:,.2f} {currency_symbol}",
                    "is_highlighted": False  # You can add logic here to highlight specific accounts
                })

            # Calculate statistics
            if balances:
                max_balance_idx = balances.index(max(balances))
                min_balance_idx = balances.index(min(balances))

                highest_balance_account = {
                    "name": formated_expense_accounts[max_balance_idx]["name"],
                    "number": formated_expense_accounts[max_balance_idx]["number"],
                    "balance": f"{max(balances):,.2f} CDF"
                }

                lowest_balance_account = {
                    "name": formated_expense_accounts[min_balance_idx]["name"],
                    "number": formated_expense_accounts[min_balance_idx]["number"],
                    "balance": f"{min(balances):,.2f} CDF"
                }
            else:
                highest_balance_account = {"name": "N/A", "number": "N/A", "balance": "0,00 CDF"}
                lowest_balance_account = {"name": "N/A", "number": "N/A", "balance": "0,00 CDF"}

            # For expense accounts, we'll use placeholder data for expenses
            highest_expenses_account = {
                "name": "Compte Frais Généraux",
                "number": "6000001",
                "total_expenses": "150.000,00 CDF"
            }

            lowest_expenses_account = {
                "name": "Compte Frais Divers",
                "number": "6000010",
                "total_expenses": "5.000,00 CDF"
            }

            # Calculate totals
            total_positive_balance = sum(balance for balance in balances if balance > 0)
            total_negative_balance = sum(balance for balance in balances if balance < 0)
            net_balance = total_positive_balance + total_negative_balance

            # Placeholder for total expenses and income
            total_expenses = 500000
            total_income = 0

            # Get organization info for header
            organization_info = await self.generic_service.fetch_data_from_collection(
                collection_key=CollectionKey.SYS_ORGANIZATION,
                output_data_type=OutputDataType.DATA_TABLE,
                all_data=False,
                accept_language=self.accept_language,
                query={
                    "filter___id": str(user_details['sys_organization_id'])
                }
            )

            org_info = organization_info[0] if organization_info else {}

            # Get user signature if available
            user_signature = None
            try:
                user_signature_record = await self.generic_service.fetch_one_from_collection(
                    collection_key=CollectionKey.CFG_USER_SIGNATURE,
                    output_data_type=OutputDataType.DEFAULT,
                    accept_language=self.accept_language,
                    query={
                        "filter__sys_user_id": user_details['id'],
                        "filter__is_configured": True
                    }
                )

                if user_signature_record and user_signature_record.get('arch_file_id'):
                    # Fetch the signature file details
                    signature_file = await self.generic_service.fetch_one_from_collection(
                        collection_key=CollectionKey.ARCH_FILE,
                        output_data_type=OutputDataType.DEFAULT,
                        accept_language=self.accept_language,
                        query={
                            "filter___id": user_signature_record['arch_file_id']
                        }
                    )

                    if signature_file and signature_file.get('file_url'):
                        user_signature = {
                            "signature_url": signature_file['file_url'],
                            "user_name": f"{user_details.get('first_name', '')} {user_details.get('last_name', '')}".strip(),
                            "user_title": user_details.get('job_title', 'Responsable des comptes'),
                            "signature_date": datetime.now().strftime("%d/%m/%Y à %H:%M")
                        }
            except Exception as e:
                print(f"DEBUG - Error fetching user signature: {e}")

            # Convert DRC flag to base64 for embedding in PDF
            import base64
            import os

            # Get the logo path relative to the project root
            current_file_dir = os.path.dirname(os.path.abspath(__file__))
            project_root = os.path.join(current_file_dir, "..", "..", "..", "..")
            project_root = os.path.abspath(project_root)
            logo_path = os.path.join(project_root, "static", "flags", "drc-flag.png")

            logo_base64 = ""
            try:
                print(f"DEBUG - Looking for logo at: {logo_path}")
                print(f"DEBUG - Logo exists: {os.path.exists(logo_path)}")
                if os.path.exists(logo_path):
                    with open(logo_path, "rb") as logo_file:
                        logo_base64 = f"data:image/png;base64,{base64.b64encode(logo_file.read()).decode()}"
                    print(f"DEBUG - Logo loaded successfully, base64 length: {len(logo_base64)}")
                else:
                    # Fallback to a placeholder or empty
                    logo_base64 = ""
                    print("DEBUG - Logo file not found, using empty logo")
            except Exception as logo_error:
                print(f"Error loading logo: {logo_error}")
                logo_base64 = ""

            # Prepare template data for expense accounts list
            template_data = {
                "logo": logo_base64,  # DRC flag logo as base64
                "qr_code": "",  # Placeholder QR code - can be generated if needed
                "bank_name": org_info.get("organization_name", "MINISTÈRE DES FINANCES"),
                "branch_name": org_info.get("branch_name", "RÉPUBLIQUE DÉMOCRATIQUE DU CONGO"),
                "address": "Kinshasa",
                "contact_info": org_info.get("contact_info", "Tél: +243 XX XXX XXXX"),
                "start_date": datetime.now().replace(day=1).strftime("%d/%m/%Y"),
                "end_date": datetime.now().strftime("%d/%m/%Y"),
                "accounts": formated_expense_accounts,
                "highest_balance_account": highest_balance_account,
                "lowest_balance_account": lowest_balance_account,
                "highest_expenses_account": highest_expenses_account,
                "lowest_expenses_account": lowest_expenses_account,
                "total_positive_balance": f"{total_positive_balance:,.2f} CDF",
                "total_negative_balance": f"{total_negative_balance:,.2f} CDF",
                "net_balance": f"{net_balance:,.2f} CDF",
                "total_expenses": f"{total_expenses:,.2f} CDF",
                "total_income": f"{total_income:,.2f} CDF",
                "user_signature": user_signature,
                "generation_date": datetime.now().strftime("%d/%m/%Y à %H:%M")
            }

            # Create static folder structure: static/user_id/saved_files/
            user_id = str(user_details['id'])
            static_base_dir = os.path.join(os.getcwd(), "static")
            user_static_dir = os.path.join(static_base_dir, user_id)
            saved_files_dir = os.path.join(user_static_dir, "saved_files")

            # Create directories if they don't exist
            os.makedirs(saved_files_dir, exist_ok=True)

            # Delete all existing files in the saved_files directory before generating new one
            if os.path.exists(saved_files_dir):
                import shutil
                for filename in os.listdir(saved_files_dir):
                    file_path = os.path.join(saved_files_dir, filename)
                    try:
                        if os.path.isfile(file_path) or os.path.islink(file_path):
                            os.unlink(file_path)
                        elif os.path.isdir(file_path):
                            shutil.rmtree(file_path)
                    except Exception as e:
                        print(f'Failed to delete {file_path}. Reason: {e}')

            # Generate unique file ID and filename
            import uuid
            file_str_id_composed = f"{uuid.uuid4()}_{user_id}_{int(datetime.now().timestamp())}"
            output_file_name = f"liste_comptes_depenses_{file_str_id_composed}.pdf"
            output_file_path = os.path.join(saved_files_dir, output_file_name)

            # Get the template folder path relative to the project root
            # Get the directory where this file is located
            current_file_dir = os.path.dirname(os.path.abspath(__file__))
            # Navigate up to the project root (min_finance_api)
            current_directory = os.getcwd()
            # project_root = os.path.join(current_file_dir, "..", "..", "..", "..")
            # project_root = os.path.abspath(project_root)
            template_folder = os.path.join(current_directory, "templates")

            # Debug logging
            print(f"DEBUG - Current file dir: {current_file_dir}")
            print(f"DEBUG - Project root: {project_root}")
            print(f"DEBUG - Template folder: {current_directory}")
            print(f"DEBUG - Template folder exists: {os.path.exists(template_folder)}")
            if os.path.exists(template_folder):
                print(f"DEBUG - Template files: {os.listdir(template_folder)}")

            # Initialize the PdfService with the absolute path
            # PdfService is already imported at the top of the file
            pdf_generator = PdfService(template_folder=template_folder)

            # Generate PDF from template template-expense-accounts.html
            pdf_generator.generate_pdf_from_template(
                template_name="template-expense-accounts.html",
                data=template_data,
                output_path=output_file_path
            )



            # Store file metadata in database
            download_file_url_composed = f"{settings.MAIN_APP_BASE_URL}/static/files/local-download-file?file_id={file_str_id_composed}"

            file_metadata = {
                "file_str_id_composed": file_str_id_composed,
                "file_name": output_file_name,
                "file_original_name": "liste_comptes_depenses.pdf",
                "file_path": output_file_path,
                "file_url": download_file_url_composed,
                "file_extension": "pdf",
                "file_type": "application/pdf",
                "file_size": f"{os.path.getsize(output_file_path)}",
                "sys_user_id": user_details['id'],
                "sys_organization_id": user_details['sys_organization_id'],
                "created_at": datetime.now(),
                "is_local_file": True
            }

            # Save file metadata to ARCH_FILE collection
            saved_file_record = await self.generic_service.add_data_to_collection(
                CollectionKey.ARCH_FILE,
                file_metadata
            )

            # CustomJSONResponse is already imported at the top of the file
            return CustomJSONResponse(
                status_code=status.HTTP_200_OK,
                content={
                    "status_code": status.HTTP_200_OK,
                    "data": {
                        "file_name": output_file_name,
                        "download_url": download_file_url_composed,
                        "file_id": file_str_id_composed
                    },
                }
            )

        except Exception as e:
            self.app_debug_print(f"Error download expense accounts reports : {e}",True)
            # Get translated message
            message = self.get_response_message(MessageCategory.EXCEPTIONS, "INTERNAL_ERROR", self.accept_language)
            # Check if the exception is an HTTPException
            if isinstance(e, HTTPException):
                raise HTTPException(
                    status_code=e.status_code,
                    detail=e.detail or message
                )
            else:

                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail=message
                )

    async def fetch_expenses(
        self,
        request: Request,
        output_data_type: Optional[OutputDataType] = Query(OutputDataType.DEFAULT, description="Format data for selection"),
        endpoint_call: Optional[bool] = False,
        all_data: Optional[bool] = Query(False, description="Fetch all data"),
        page: Optional[int] = Query(0, description="Page number for pagination"),
        limit: Optional[int] = Query(10, description="Number of items per page")
    ):
        try:
            # DECODE USER TOKEN
            user_details = await self.get_user_info(request,self.accept_language)
            api_Consumer = await self.get_api_consumer(request,self.accept_language)
            user_profil = await self.get_user_profil(request,self.accept_language)

            # print(f"\n\n user_details['sys_organization_id'] : {user_details['sys_organization_id']} \n\n")
            # raw_query_params: Dict[str, str] = dict(request.query_params)
            # query_params = self.convert_query_params(raw_query_params)
            # sort = query_params.get('sort', {'created_at': -1})
            # raw_query_params = {
            #     **raw_query_params,
            #     "filter__sys_organization_id": str(user_details['sys_organization_id'])
            # }

            raw_query_params: Dict[str, str] = dict(request.query_params)
            raw_query_params = {
                **raw_query_params,
                "filter__sys_organization_id": str(user_details['sys_organization_id'])
            }

            query_params = self.convert_query_params(raw_query_params)
            sort = query_params.get('sort', {'created_at': -1})
            operations = await self.generic_service.fetch_data_from_collection(
                collection_key=CollectionKey.OPS_EXPENSE_OPERATION,
                all_data=all_data,
                page=page,
                limit=limit,
                output_data_type=OutputDataType(output_data_type).value,
                accept_language=self.accept_language,
                query={
                    **raw_query_params
                },
                user=user_details,
                sort=sort
            )
            # operations = await self.generic_service.fetch_native_query_data_from_collection(
            #         collection_key=CollectionKey.OPS_EXPENSE_OPERATION,
            #         accept_language= self.accept_language,
            #         output_data_type=output_data_type,
            #         all_data=False,
            #         page=page,
            #         limit=limit,#operation_id
            #         native_query={
            #             "sys_organization_id":ObjectId(user_details['sys_organization_id']),
            #         },
            #         sort=sort
            #     )
            # self.app_debug_print(f"\n\n\n\n operations >>>>: {len(operations)} \n\n\n\n",True)
            if not operations:
                return  CustomJSONResponse(
                    status_code=status.HTTP_200_OK,
                    content={
                        "status_code":status.HTTP_200_OK,
                        "limit":0,
                        "max":0,
                        "data":[]
                    }
                )

            formated_expense_operations = []
            for operation in operations: #/fetch/expense_amounts
                self.app_debug_print(f"\n\n\n\n operation >>>>: {operation} \n\n\n\n",False)
                if output_data_type == OutputDataType.DATA_TABLE.value:
                    operation_id = operation.get('id',{}).get('display_value',None)
                    created_by_id = operation.get('created_by_id',{}).get('display_value',None)
                    ops_expense_account_id = operation.get('ops_expense_account_id',{}).get('display_value',None)
                    sys_organization_id = operation.get('sys_organization_id',{}).get('display_value',None)
                    cfg_physical_beneficiary_id = operation.get('cfg_physical_beneficiary_id',{}).get('display_value',None)
                    cfg_legal_beneficiary_id = operation.get('cfg_legal_beneficiary_id',{}).get('display_value',None)
                    sys_organization_agent_id = operation.get('sys_organization_agent_id',{}).get('display_value',None)
                elif output_data_type == OutputDataType.DEFAULT.value:
                    operation_id = operation.get('id',None)
                    created_by_id = operation.get('created_by_id',None)
                    ops_expense_account_id = operation.get('ops_expense_account_id',None)
                    sys_organization_id = operation.get('sys_organization_id',None)
                    cfg_physical_beneficiary_id = operation.get('cfg_physical_beneficiary_id',None)
                    cfg_legal_beneficiary_id = operation.get('cfg_legal_beneficiary_id',None)
                    sys_organization_agent_id = operation.get('sys_organization_agent_id',None)
                elif output_data_type == OutputDataType.TREE.value:
                    operation_id = operation.get('id',None)
                    created_by_id = operation.get('created_by_id',None)
                    ops_expense_account_id = operation.get('ops_expense_account_id',None)
                    sys_organization_id = operation.get('sys_organization_id',None)
                    cfg_physical_beneficiary_id = operation.get('cfg_physical_beneficiary_id',None)
                    cfg_legal_beneficiary_id = operation.get('cfg_legal_beneficiary_id',None)
                    sys_organization_agent_id = operation.get('sys_organization_agent_id',None)
                else :
                    sys_organization_id:None
                    created_by_id:None
                    ops_expense_account_id:None
                    operation_id:None
                    cfg_physical_beneficiary_id:None
                    cfg_legal_beneficiary_id:None
                    sys_organization_agent_id:None

                organization = await self.generic_service.fetch_native_query_one_from_collection(
                        collection_key=CollectionKey.SYS_ORGANIZATION,
                        accept_language= self.accept_language,
                        output_data_type=output_data_type,
                        native_query={
                            "_id":ObjectId(sys_organization_id),
                        }
                )


                user = await self.generic_service.fetch_native_query_one_from_collection(
                        collection_key=CollectionKey.SYS_USER,
                        accept_language= self.accept_language,
                        output_data_type=output_data_type,
                        native_query={
                            "_id":ObjectId(str(created_by_id)),
                        }
                )

                cfg_legal_beneficiary = None
                if cfg_legal_beneficiary_id:
                    cfg_legal_beneficiary = await self.generic_service.fetch_native_query_one_from_collection(
                            collection_key=CollectionKey.CFG_LEGAL_BENEFICIARY,
                            accept_language= self.accept_language,
                            output_data_type=output_data_type,
                            native_query={
                                "_id":ObjectId(cfg_legal_beneficiary_id),
                            }
                    )
                    if cfg_legal_beneficiary:
                        # fetch back
                        if output_data_type == OutputDataType.DATA_TABLE.value:
                            cfg_legal_beneficiary_bank_id = cfg_legal_beneficiary.get('ref_bank_id',{}).get('display_value',None)
                        elif output_data_type == OutputDataType.DEFAULT.value:
                            cfg_legal_beneficiary_bank_id = cfg_legal_beneficiary.get('ref_bank_id',None)
                        elif output_data_type == OutputDataType.TREE.value:
                            cfg_legal_beneficiary_bank_id = cfg_legal_beneficiary.get('ref_bank_id',None)
                        else :
                            cfg_legal_beneficiary_bank_id:None
                        cfg_legal_beneficiary_bank = await self.generic_service.fetch_native_query_one_from_collection(
                                collection_key=CollectionKey.REF_BANK,
                                accept_language= self.accept_language,
                                output_data_type=output_data_type,
                                native_query={
                                    "_id":ObjectId(cfg_legal_beneficiary_bank_id),
                                }
                        )
                        cfg_legal_beneficiary['bank'] = cfg_legal_beneficiary_bank

                cfg_physical_beneficiary = None
                if cfg_physical_beneficiary_id:
                    cfg_physical_beneficiary = await self.generic_service.fetch_native_query_one_from_collection(
                            collection_key=CollectionKey.CFG_PHYSICAL_BENEFICIARY,
                            accept_language= self.accept_language,
                            output_data_type=output_data_type,
                            native_query={
                                "_id":ObjectId(cfg_physical_beneficiary_id),
                            }
                    )

                sys_organization_agent = None

                if sys_organization_agent_id:
                    sys_organization_agent_pipeline = [
                        {
                            '$lookup': {
                                'from': f"{CollectionKey.CFG_FUNCTION.model_name}",
                                'localField': 'cfg_function_id',
                                'foreignField': '_id',
                                'as': 'unwind__cfg_function'
                            }
                        }, {
                            '$unwind': {
                                'path': '$unwind__cfg_function',
                                'preserveNullAndEmptyArrays': True
                            }
                        },
                        {
                            '$lookup': {
                                'from': f"{CollectionKey.CFG_GRADE.model_name}",
                                'localField': 'cfg_grade_id',
                                'foreignField': '_id',
                                'as': 'unwind__cfg_grade'
                            }
                        }, {
                            '$unwind': {
                                'path': '$unwind__cfg_grade',
                                'preserveNullAndEmptyArrays': True
                            }
                        },
                        {
                            '$lookup': {
                                'from': f"{CollectionKey.SYS_PERSON.model_name}",
                                'localField': 'sys_person_id',
                                'foreignField': '_id',
                                'as': 'unwind__sys_person'
                            }
                        }, {
                            '$unwind': {
                                'path': '$unwind__sys_person',
                                'preserveNullAndEmptyArrays': True
                            }
                        },
                        {
                            '$match': {
                                # 'sys_organization_id': ObjectId(operation['sys_organization_id']),
                                '_id': ObjectId(sys_organization_agent_id)
                            }
                        }
                    ]
                    sys_organization_agent = await self.generic_service.fetch_native_aggregate_data_from_collection(
                        collection_key=CollectionKey.SYS_ORGANIZATION_AGENT,
                        output_data_type=output_data_type,
                        accept_language= self.accept_language,
                        pipeline=sys_organization_agent_pipeline,
                    )


                comments = await self.generic_service.fetch_data_from_collection(
                    collection_key=CollectionKey.OPS_EXPENSE_COMMENT,
                    accept_language= self.accept_language,
                    output_data_type=output_data_type,
                    all_data=False,
                    page=page,
                    limit=limit,
                    query={
                        "filter__ops_expense_operation_id":operation_id,
                        "include__parent___users___as___sys_user___local__key____id___foreign__key___sys_user_id":'',
                        "include__parent___persons___as___sys_person___local__key____id___foreign__key___sys_person_id":'',
                    },
                    sort=sort
                )
                ops_attachment_by_steps = []
                # PIPE LINE OF CFG EXPENSE STEP JOIN REF EXPENSE STEP
                pipeline_expense_step = [
                    {
                        "$match": {
                            "sys_organization_id": user_details['sys_organization_id'],
                        }
                    },
                    {
                        "$lookup": {
                            "from": f"{CollectionKey.REF_BASIC_EXPENSE_STEP.model_name}",
                            "localField": "ref_basic_expense_step_id",
                            "foreignField": "_id",
                            "as": "unwind__ref_basic_expense_step"
                        }
                    },
                    {
                        "$unwind": "$unwind__ref_basic_expense_step"
                    },
                    {
                        "$sort": {
                            "order_by": 1
                        }
                    }
                ]
                expense_steps = await self.generic_service.fetch_native_aggregate_data_from_collection(
                    collection_key=CollectionKey.CFG_BASIC_EXPENSE_STEPS,
                    output_data_type=OutputDataType.DATA_TABLE,
                    accept_language= self.accept_language,
                    pipeline=pipeline_expense_step,
                )
 
                for step in expense_steps: 
                    print(f"\n\n\n loop : {step['ref_basic_expense_step']['id']['display_value']}\n\n\n\n")
                    ops_attachments = await self.generic_service.fetch_data_from_collection(
                        collection_key=CollectionKey.OPS_EXPENSE_ATTACHMENT,
                        all_data=True,
                        page=0,
                        limit=10,
                        output_data_type=output_data_type,
                        accept_language= self.accept_language,
                        query={
                            "filter__ops_expense_operation_id":operation_id,
                            "filter__ref_basic_expense_step_id":step['ref_basic_expense_step']['id']['display_value'],
                            # "filter__cfg_organization_expense_chain_step_id":operation['current_step_id'],
                            "include__parent___files___as___arch_file___local__key____id___foreign__key___arch_file_id":'',
                            "include__parent___expenseAttachDocTypes___as___attachNature___local__key____id___foreign__key___ops_expense_attachment_type_id":'',
                        }
                    )
                    ops_attachment_by_steps.append({
                        "step": step['ref_basic_expense_step'],
                        "attachments": ops_attachments,
                    })
                

                _expense_amounts = []
                # self.app_debug_print(f"\n\n\n isinstance( operation['expense_amounts'],list) :  {isinstance( operation['expense_amounts'],list)}")
                amounts = await self.generic_service.fetch_data_from_collection(
                    collection_key=CollectionKey.OPS_EXPENSE_AMOUNT,
                    all_data=True,
                    page=0,
                    limit=10,
                    output_data_type=output_data_type,
                    accept_language= self.accept_language,
                    query={
                        "filter__ops_expense_operation_id":operation_id,
                    }
                )
                # self.app_debug_print(f"\n\n\n amounts  >>>>> :  {amounts}\n\n\n",True)
                for am in amounts:
                    if output_data_type == OutputDataType.DATA_TABLE.value:
                        currency_id = operation.get('ref_currency_id',{}).get('display_value',None) 
                    elif output_data_type == OutputDataType.DEFAULT.value:
                        currency_id = operation.get('currency_id',None) 
                    elif output_data_type == OutputDataType.TREE.value:
                        currency_id = operation.get('currency_id',None) 
                    else :
                        currency_id:None 
                    # self.app_debug_print(f"\n\n\n amount :  {am}\n\n\n")
                    self.app_debug_print(f"\n\n\n currency_id : {currency_id}\n\n\n")
                    if not currency_id:
                        continue
                    currency = await self.generic_service.fetch_native_query_one_from_collection(
                            collection_key=CollectionKey.REF_CURRENCY,
                            accept_language= self.accept_language,
                            output_data_type=output_data_type,
                            native_query={
                                "_id":ObjectId(str(currency_id)),
                            }
                    )
                    self.app_debug_print(f"\n\n\n currency : {currency}\n\n\n")
                    if not currency:
                        continue
                    _expense_amounts.append({
                        "id": am['id'],
                        "amount": am['amount'],
                        "expense_nature": am['expense_nature'],
                        "ref_currency_id": am['ref_currency_id'],
                        "ref_currency":currency,
                    })
                ops_expense_account = None
                if operation.get("ops_expense_account_id",None):
                    ops_expense_account = await self.generic_service.fetch_native_query_one_from_collection(
                            collection_key=CollectionKey.OPS_EXPENSE_ACCOUNT,
                            accept_language= self.accept_language,
                            output_data_type=output_data_type,
                            native_query={
                                "_id":ObjectId(ops_expense_account_id),
                            }
                    )
                formated_expense_operations.append( #ref_budget_year
                    {
                        "identifier": operation.get("identifier",{}),
                        "classification_status": operation.get("classification_status",{}),
                        "opening_date": operation.get("opening_date",operation.get("created_at",{})),
                        "created_at": operation.get("created_at",{}),
                        "case_number": operation.get("case_number",{}),
                        "expense_amounts": _expense_amounts,
                        "status": operation.get("status",{}),
                        "ops_expense_account_id": operation.get("ops_expense_account_id",{}),
                        "operation_motif": operation.get("operation_motif",'-'),
                        "ops_expense_account": ops_expense_account,
                        # 'expense_amounts':_expense_amounts,
                        'comments':comments,
                        'attachments':ops_attachment_by_steps,
                        "id": operation.get("id",{}),
                        "total_amount": operation.get("total_amount",0),
                        "remains_amount": operation.get("remains_amount",0),

                        "exchange_rate": operation.get("exchange_rate",0),
                        "dest_currency_id": operation.get("dest_currency_id",{}),
                        "converted_amount": operation.get("converted_amount",0) if operation.get("converted_amount",0) else operation.get("total_amount",0),

                        # "organization": organization,
                        "sys_organization_id": operation.get("sys_organization_id",{}),
                        "sys_organization": organization,

                        # "sys_user_id": operation['created_by_id'],
                        "sys_user": user,

                        "sys_organization_agent_id": operation.get("sys_organization_agent",{}),
                        "sys_organization_agent": sys_organization_agent,

                        "cfg_legal_beneficiary_id": operation.get("cfg_legal_beneficiary_id",{}),
                        "cfg_legal_beneficiary": cfg_legal_beneficiary,

                        "cfg_physical_beneficiary_id": operation.get("cfg_physical_beneficiary_id",{}),
                        "cfg_physical_beneficiary": cfg_physical_beneficiary,

                        "expense_beneficiary_type": operation.get("expense_beneficiary_type",{})
                    })


                extra_data = {
                    "max":0,
                    "limit":10
                }
                # if OutputDataType(output_data_type).value == OutputDataType.DATA_TABLE: extra_data
                if not all_data:
                    # get max
                    self.app_debug_print(f"all_data > : {all_data}",False)
                    max_data = await self.generic_service.count_data_from_collection(
                        collection_key=CollectionKey.OPS_EXPENSE_OPERATION,
                        accept_language= self.accept_language,
                        query={
                            **raw_query_params
                            # "filter__sys_organization_id":user_details['sys_organization_id'],
                        },
                    )
                    extra_data = {
                        "max":max_data,
                        "limit":limit
                    }



            return  CustomJSONResponse(
                status_code=status.HTTP_200_OK,
                content={
                    "status_code":status.HTTP_200_OK,
                    "data":formated_expense_operations,
                    **extra_data
                }
            )

        except Exception as e:
            self.app_debug_print(f"Error fetching engagement : {e}",True)
            # Get translated message created_by_id
            message = self.get_response_message(MessageCategory.EXCEPTIONS, "INTERNAL_ERROR", self.accept_language)
            # Check if the exception is an HTTPException
            if isinstance(e, HTTPException):
                raise HTTPException(
                    status_code=e.status_code,
                    detail=e.detail or message
                )
            else:

                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail=message
                )

    async def delete_expenses(
        self,
        request: Request,
    ):
        try:
            # DECODE USER TOKEN
            user_details = await self.get_user_info(request,self.accept_language)
            api_Consumer = await self.get_api_consumer(request,self.accept_language)
            user_profil = await self.get_user_profil(request,self.accept_language)

            # print(f"\n\n user_details['sys_organization_id'] : {user_details['sys_organization_id']} \n\n")
            raw_query_params: Dict[str, str] = dict(request.query_params)
            query_params = self.convert_query_params(raw_query_params)
            sort = query_params.get('sort', {'created_at': -1})
            item_id = query_params.get('item_id',None)

            if not item_id:
                message = self.get_response_message(MessageCategory.EXCEPTIONS, "ITEM_ID_REQUIRED", self.accept_language)
                raise HTTPException(status_code=400, detail=message)

            operation = await self.generic_service.fetch_native_query_one_from_collection(
                    collection_key=CollectionKey.OPS_EXPENSE_OPERATION,
                    accept_language= self.accept_language,
                    output_data_type=OutputDataType.DEFAULT,
                    native_query={
                        "sys_organization_id":ObjectId(user_details['sys_organization_id']),
                        "_id":ObjectId(item_id)
                    },
                    sort=sort
                )
            if not operation:
                message = self.get_response_message(MessageCategory.NOT_FOUND, "NO_SUCH_DATA_DATA_FOUND", self.accept_language)
                raise HTTPException(status_code=404, detail=message)

            # Delete operation
            if operation['status'] == EOperationStatusFlag.DRAFT.value:
                success = await self.generic_service.hard_delete_data_from_collection(
                        collection_key=CollectionKey.OPS_EXPENSE_OPERATION,
                        item_id=item_id,
                        accept_language= self.accept_language,
                        by_pass_exception=True,
                    )
                comments = await self.generic_service.fetch_native_query_data_from_collection(
                    collection_key=CollectionKey.OPS_EXPENSE_CHAIN_COMMENT,
                    accept_language='fr',
                    output_data_type=OutputDataType.DEFAULT,
                    all_data=True,
                    page=0,
                    limit=0,
                    native_query={
                        "ops_expense_operation_id":ObjectId(operation['id']),
                    },
                    sort=sort
                )
                # delete all comments
                for comment in comments:
                    await self.generic_service.hard_delete_data_from_collection(
                        collection_key=CollectionKey.OPS_EXPENSE_CHAIN_COMMENT,
                        item_id=comment['id'],
                        accept_language= self.accept_language,
                        by_pass_exception=True,
                    )

                attachments = await self.generic_service.fetch_native_query_data_from_collection(
                    collection_key=CollectionKey.OPS_EXPENSE_ATTACHMENT,
                    accept_language='fr',
                    output_data_type=OutputDataType.DEFAULT,
                    all_data=True,
                    page=0,
                    limit=0,
                    native_query={
                        "ops_expense_operation_id":ObjectId(operation['id']),
                    },
                    sort=sort
                )
                # delete all attachments  ( ATTACHMENT is not in the OPS_EXPENSE_OPERATION collection)
                for attachment in attachments:
                    await self.generic_service.hard_delete_data_from_collection(
                        collection_key=CollectionKey.OPS_EXPENSE_ATTACHMENT,
                        item_id=attachment['id'],
                        accept_language= self.accept_language,
                        by_pass_exception=True,
                    )
                    # delete only attachments files
                    if 'arch_file_id' in attachment:
                        arch_file = await self.generic_service.fetch_one_from_collection(
                            collection_key=CollectionKey.ARCH_FILE,
                            output_data_type = OutputDataType.DEFAULT.value,
                            query={
                                "filter___id":str(attachment['arch_file_id']).strip()
                            }
                        )
                        if arch_file:
                            await self.generic_service.hard_delete_data_from_collection(
                                collection_key=CollectionKey.OPS_EXPENSE_ATTACHMENT,
                                item_id=arch_file['id'],
                                accept_language= self.accept_language,
                                by_pass_exception=True,
                            )
                            if 'remote_arch_file_id' in arch_file:
                                async with httpx.AsyncClient() as client:
                                    headers = {
                                        "authorization": f"Bearer {settings.TRANSCO_APPS_FILE_BEARER_TOKEN}"
                                    }
                                    response = await client.delete(
                                        f"{settings.TRANSCO_APPS_FILE_SYSTEM_URL}/files/delete/{arch_file['remote_arch_file_id']}",
                                        headers=headers
                                    )


                message = self.get_response_message(MessageCategory.SUCCESS, "DATA_DELETED_SUCCESSED", self.accept_language)
                if success:
                    return CustomJSONResponse(
                        status_code=status.HTTP_200_OK,
                        content={
                            "status_code": status.HTTP_200_OK,
                            "message": message,
                        }
                    )
                else:
                    raise HTTPException(status_code=404, detail="Item not found or already deleted")
            else :
                # SOFT DELETE operation
                success = await self.generic_service.soft_delete_data_from_collection(
                        collection_key=CollectionKey.OPS_EXPENSE_OPERATION,
                        item_id=item_id,
                        user=user_details
                    )

                message = self.get_response_message(MessageCategory.SUCCESS, "DATA_DELETED_SUCCESSED", self.accept_language)
                if success:
                    return CustomJSONResponse(
                        status_code=status.HTTP_200_OK,
                        content={
                            "status_code": status.HTTP_200_OK,
                            "message": message,
                        }
                    )
                else:
                    raise HTTPException(status_code=404, detail="Item not found or already deleted")
        except Exception as e:
            self.app_debug_print(f"Error logged in : {e}",True)
            # Get translated message
            message = self.get_response_message(MessageCategory.EXCEPTIONS, "INTERNAL_ERROR", self.accept_language)
            # Check if the exception is an HTTPException
            if isinstance(e, HTTPException):
                raise HTTPException(
                    status_code=e.status_code,
                    detail=e.detail or message
                )
            else:

                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail=message
                )


    async def fetch_budget_previsions(
        self,
        request: Request,
        output_data_type: Optional[OutputDataType] = Query(OutputDataType.DEFAULT, description="Format data for selection"),
        endpoint_call: Optional[bool] = False,
    ):
        # DECODE USER TOKEN
        user_details = await self.get_user_info(request,self.accept_language)
        api_Consumer = await self.get_api_consumer(request,self.accept_language)
        user_profil = await self.get_user_profil(request,self.accept_language)

        budget_year = await self.generic_service.fetch_native_query_one_from_collection(
                collection_key=CollectionKey.CFG_BUDGET_YEAR,
                accept_language= self.accept_language,
                native_query={
                "sys_organization_id":ObjectId(user_details['sys_organization_id']),
                "is_current_year":True
                }
        )

        if not budget_year:
            message = self.get_response_message(MessageCategory.COMMON, "NO_SUCH_BUDGET_YEAR_DATA_FOUND", self.accept_language)
            self.app_debug_print(f" missing api_Consumer : {message}",)
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=message)


        pipeline = [
        {
            "$match": {
                "sys_organization_id": ObjectId(user_details["sys_organization_id"]),
                # "unwind__ops_expense_chain_institution.sys_organization_id": ObjectId(user_details["sys_organization_id"]),
                # "unwind__ref_imputation_number.sys_organization_id": ObjectId(user_details["sys_organization_id"]),
                # "unwind__ref_expense.sys_organization_id": ObjectId(user_details["sys_organization_id"]),
                "ref_budget_year_id": ObjectId(str(budget_year["ref_budget_year_id"]))
            }
        },
        {
            "$lookup": {
                "from": f"{CollectionKey.OPS_EXPENSE_CHAIN_INSTITUTION.model_name}",
                "localField": "ops_expense_chain_institution_id",
                "foreignField": "_id",
                "as": "unwind__ops_expense_chain_institution"
            }
        },
        {"$unwind": "$unwind__ops_expense_chain_institution"},
        {
            "$lookup": {
                "from": f"{CollectionKey.REF_EXPENSE.model_name}",
                "localField": "ref_expense_id",
                "foreignField": "_id",
                "as": "unwind__ref_expense"
            }
        },
        {
            "$unwind": {
                "path": "$unwind__ref_expense",
                "preserveNullAndEmptyArrays": False
            }
        },
        {
            "$lookup": {
                "from": f"{CollectionKey.REF_IMPUTATION_NUMBER.model_name}",
                "localField": "ref_imputation_number_id",
                "foreignField": "_id",
                "as": "unwind__ref_imputation_number"
            }
        },
        {
            "$unwind": {
                "path": "$unwind__ref_imputation_number",
                "preserveNullAndEmptyArrays": False
            }
        },

        # {
        #     "$lookup": {
        #         "from": "ref_expense_nature",
        #         "localField": "ref_expense_nature_id",
        #         "foreignField": "_id",
        #         "as": "unwind__ref_expense_nature"
        #     }
        # },
        # {"$unwind": "$unwind__ref_expense_nature"},
        {
            "$lookup": {
                "from": f"{CollectionKey.REF_BUDGET_YEAR.model_name}",
                "localField": "ref_budget_year_id",
                "foreignField": "_id",
                "as": "unwind__ref_budget_year"
            }
        },
        {"$unwind": "$unwind__ref_budget_year"},

        {
            "$lookup": {
                "from": f"{CollectionKey.REF_CURRENCY.model_name}",
                "localField": "ref_currency_id",
                "foreignField": "_id",
                "as": "unwind__ref_currency"
            }
        },
        {"$unwind": "$unwind__ref_currency"},
    ]

        # print(f"\n\n pipeline : {pipeline}")
        infos = await self.generic_service.fetch_native_aggregate_data_from_collection(
            collection_key=CollectionKey.CFG_BUDGET_ALLOCATION,
            output_data_type=output_data_type,
            accept_language= self.accept_language,
            pipeline=pipeline,
        )

        self.app_debug_print(f"\n\n\n infos allocation  >>> : {len(infos)} \n\n\n",True)
        formatted_chapter_data = []
        for info in infos:
            institution_id = info["ops_expense_chain_institution"].get('ops_expense_chain_institution_id',None)
            pipeline_section = [
                {
                    "$match": {
                        "_id": ObjectId(str(institution_id))
                    }
                },
                {
                    "$lookup": {
                        "from": f"{CollectionKey.OPS_EXPENSE_CHAIN_INSTITUTION.model_name}",
                        "localField": "ops_expense_chain_institution_id",
                        "foreignField": "_id",
                        "as": "unwind__ops_expense_chain_institution"
                    }
                },
                {
                    "$unwind": {
                        "path": "$unwind__ops_expense_chain_institution",
                        "preserveNullAndEmptyArrays": False
                    }
                },
            ]
            info_sections = await self.generic_service.fetch_native_aggregate_data_from_collection(
                collection_key=CollectionKey.OPS_EXPENSE_CHAIN_INSTITUTION,
                output_data_type=output_data_type,
                accept_language= self.accept_language,
                pipeline=pipeline_section,
            )


            ref_expense_category = await self.generic_service.fetch_one_from_collection(
                collection_key=CollectionKey.REF_EXPENSE,
                output_data_type = output_data_type,
                query={
                    "filter___id":str(info['ref_expense']['ref_expense_id']).strip()
                }
            )

            ref_expense = {}
            if ref_expense_category:
                ref_expense = await self.generic_service.fetch_one_from_collection(
                    collection_key=CollectionKey.REF_EXPENSE,
                    output_data_type = output_data_type,
                    query={
                        "filter___id":str(ref_expense_category['ref_expense_id']).strip()
                    }
                )

            formatted_chapter_data.append({
                **info,
                "section": info_sections[0] if len(info_sections)> 0 else {},
                "ref_expense": ref_expense if ref_expense  else {},
                "ref_expense_category": ref_expense_category if ref_expense_category  else {},
                "ref_expense_nature": info['ref_expense'] if len(info_sections)> 0 else {},
            })

        return  CustomJSONResponse(
                status_code=status.HTTP_200_OK,
                content={
                    "status_code":status.HTTP_200_OK,
                    "data":formatted_chapter_data
                }
            )

    async def upload_imputation_from_excel_file(
        self,
        request: Request,
        ref_currency_id: str = Form(...),
        upload_file: UploadFile = File(...)):
        exception_message = self.get_response_message(MessageCategory.EXCEPTIONS, "INTERNAL_ERROR", self.accept_language)
        try:
            # DECODE USER TOKEN
            user_details = await self.get_user_info(request,self.accept_language)
            api_Consumer = await self.get_api_consumer(request,self.accept_language)
            user_profil = await self.get_user_profil(request,self.accept_language)
            # Read Excel file
            contents = upload_file.file.read()
            df = pd.read_excel(io.BytesIO(contents), sheet_name="Imputation")
            self.app_debug_print(f"\n\n ref_currency_id : {ref_currency_id} \n\n",True)
            self.app_debug_print(f"\n\n user_details['sys_organization_id'] : {user_details['sys_organization_id']} \n\n",True)

            # year_of_exercice_id:str,
            # self.app_debug_print(f"\n\n year_of_exercice_id : {year_of_exercice_id} \n\n",True)
            # Process data
            all_data = []
            for _, row in df.iterrows():
                all_data.append({
                    "institution": row["INSTITUTION"] if pd.notna(row["INSTITUTION"]) else None,
                    "code_section": row["CODE S."] if pd.notna(row["CODE S."]) else None,
                    "section": row["SECTION"] if pd.notna(row["SECTION"]) else None,
                    "code_chapitre": row["CODE C."] if pd.notna(row["CODE C."]) else None,
                    "chapitre": row["CHAPITRE"] if pd.notna(row["CHAPITRE"]) else None,
                    "code_depense": row["CODE D."] if pd.notna(row["CODE D."]) else None,
                    "depense": row["DEPENSE"] if pd.notna(row["DEPENSE"]) else None,
                    "code_categorie": row["CODE CA."] if pd.notna(row["CODE CA."]) else None,
                    "categorie": row["CATEGORIE"] if pd.notna(row["CATEGORIE"]) else None,
                    "imputation": row["IMPUTATION"] if pd.notna(row["IMPUTATION"]) else None,
                    "litteria": row["LITTERIA"] if pd.notna(row["LITTERIA"]) else None,
                    "code_nature": row["CODE N."] if pd.notna(row["CODE N."]) else None,
                    "nature_depense": row["NATURE DE DEPENSE"] if pd.notna(row["NATURE DE DEPENSE"]) else None,
                    "montant": row["MONTANT"] if pd.notna(row["MONTANT"]) else 0.0  # Default to 0.0
                })

            currency = await self.generic_service.fetch_native_query_one_from_collection(
                    collection_key=CollectionKey.REF_CURRENCY,
                    accept_language= self.accept_language,
                    native_query={
                        "_id":ObjectId(ref_currency_id),
                    }
            )
            if not currency :
                message = self.get_response_message(MessageCategory.NOT_FOUND, "NO_SUCH_CURRENCY_DATA_FOUND", self.accept_language)
                raise HTTPException(status_code=404, detail=message)

            year = await self.generic_service.fetch_native_query_one_from_collection(
                    collection_key=CollectionKey.CFG_BUDGET_YEAR,
                    accept_language= self.accept_language,
                    native_query={
                        "is_current_year":True,
                        "sys_organization_id":ObjectId(user_details['sys_organization_id']),
                    }
            )
            self.app_debug_print(f"\n\n year >>>><<<: {year} \n\n",False)
            if not year:
                message = self.get_response_message(MessageCategory.COMMON, "NO_SUCH_BUDGET_YEAR_DATA_FOUND", self.accept_language)
                raise HTTPException(status_code=404, detail=message)


            cfg_organization_period_type = await self.generic_service.fetch_native_query_one_from_collection(
                    collection_key=CollectionKey.CFG_ORGANIZATION_PERIOD_TYPE,
                    accept_language= self.accept_language,
                    native_query={
                        "sys_organization_id":ObjectId(user_details['sys_organization_id']),
                        # "ref_period_type_id":ObjectId(user_details['sys_organization_id']),
                        "ref_budget_year_id":ObjectId(year['ref_budget_year_id']),
                    }
            )
            self.app_debug_print(f"\n\n cfg_organization_period_type >>>><<<: {cfg_organization_period_type} \n\n",False)
            if not cfg_organization_period_type:
                message = self.get_response_message(MessageCategory.NOT_FOUND, "NO_SUCH_ORG_BUDGET_PERIOD_TYPE_DATA_FOUND", self.accept_language)
                raise HTTPException(status_code=404, detail=message)

            for element in all_data:
                # INSTITUTION ref_currency_id
                institution = {
                    "label":str(element["institution"]).strip().lower(),
                    "code":None,
                    "designation":"institution",
                    "flag":EExChainInstDesignation.INSTITUTION.value,
                    "ops_expense_chain_institution_id":None,
                    "sys_organization_id":user_details['sys_organization_id'],
                }
                self.app_debug_print(f"\n\n institution >>>><<<: {institution} \n\n",False)
                saved_institution = await self.generic_service.upsert_data_to_collection(
                    collection_key=CollectionKey.OPS_EXPENSE_CHAIN_INSTITUTION,
                    filter_data={"label":institution['label'],'sys_organization_id':institution['sys_organization_id']},
                    update_data=institution
                )
                saved_institution_id  = saved_institution if isinstance(saved_institution,str) else str(saved_institution['id'])
                self.app_debug_print(f"\n\n saved_institution_id >>>><<<: {saved_institution_id} \n\n",True)
                # SECTION
                section = {
                    "label":str(element["section"]).strip().lower(),
                    "code":element["code_section"],
                    "designation":"section",
                    "flag":EExChainInstDesignation.SECTION.value,
                    "ops_expense_chain_institution_id":saved_institution_id,
                    "sys_organization_id":user_details['sys_organization_id'],
                }
                self.app_debug_print(f"\n\n section >>>><<<: {section} \n\n",True)
                saved_section = await self.generic_service.upsert_data_to_collection(
                    collection_key=CollectionKey.OPS_EXPENSE_CHAIN_INSTITUTION,
                    filter_data={"code":int(section['code']),'sys_organization_id':institution['sys_organization_id']},
                    update_data=section
                )
                saved_section_id  = saved_section if isinstance(saved_section,str) else str(saved_section['id'])
                self.app_debug_print(f"\n\n saved_section_id >>>><<<: {saved_section_id} \n\n",False)
                # CHAPITRE
                chapitre = {
                    "label":str(element["chapitre"]).strip().lower(),
                    "code":element["code_chapitre"],
                    "designation":"chapitre",
                    "flag":EExChainInstDesignation.CHAPTER.value,
                    "ops_expense_chain_institution_id":saved_section_id,
                    "sys_organization_id":user_details['sys_organization_id'],
                }
                self.app_debug_print(f"\n\n chapitre >>>><<<: {chapitre} \n\n",True)
                saved_chapitre = await self.generic_service.upsert_data_to_collection(
                    collection_key=CollectionKey.OPS_EXPENSE_CHAIN_INSTITUTION,
                    filter_data={"code":int(chapitre['code']),'sys_organization_id':institution['sys_organization_id']},
                    update_data=chapitre
                )
                self.app_debug_print(f"\n\n chapitre >>>><<<: {chapitre} \n\n",True)
                saved_chapitre_id  = saved_chapitre if isinstance(saved_chapitre,str) else str(saved_chapitre['id'])
                self.app_debug_print(f"\n\n saved_chapitre_id >>>><<<: {saved_chapitre_id} \n\n",False)
                # EXPENSE
                expense = {
                    "name":str(element["depense"]).strip().lower(),
                    "code":element["code_depense"],
                    "designation":"depense",
                    "flag":"expense",
                    "sys_organization_id":user_details['sys_organization_id'],
                }
                self.app_debug_print(f"\n\n expense >>>><<<: {expense} \n\n",False)
                saved_expense = await self.generic_service.upsert_data_to_collection(
                    collection_key=CollectionKey.REF_EXPENSE,
                    filter_data={"code":int(expense['code']),},
                    update_data=expense
                )
                saved_expense_id  = saved_expense if isinstance(saved_expense,str) else str(saved_expense['id'])
                self.app_debug_print(f"\n\n saved_expense_id >>>><<<: {saved_expense_id} \n\n",True)

                # CATEGORY
                categorie = {
                    "name":str(element["categorie"]).strip().lower(),
                    "code":element["code_categorie"],
                    "ref_expense_id":saved_expense_id,
                    "designation":"catégorie",
                    "flag":"category",
                    "sys_organization_id":user_details['sys_organization_id'],
                }
                self.app_debug_print(f"\n\n categorie >>>><<<: {categorie} \n\n",False)
                saved_categorie = await self.generic_service.upsert_data_to_collection(
                    collection_key=CollectionKey.REF_EXPENSE,
                    filter_data={"code":int(categorie['code']),},
                    update_data=categorie
                )
                self.app_debug_print(f"\n\n saved_categorie >>>><<<: {saved_categorie} \n\n",True)
                saved_expense_categorie_id  = saved_categorie if isinstance(saved_categorie,str) else str(saved_categorie['id'])
                self.app_debug_print(f"\n\n saved_expense_categorie_id >>>><<<: {saved_expense_categorie_id} \n\n",True)


                # NATURE
                expense_nature = {
                    "name":str(element["nature_depense"]).strip().lower(),
                    "code":element["code_nature"],
                    "ref_expense_id":saved_expense_categorie_id,
                    "designation":"nature",
                    "flag":"nature",
                    "sys_organization_id":user_details['sys_organization_id'],
                }
                self.app_debug_print(f"\n\n expense_nature >>>><<<: {expense_nature} \n\n",False)
                ref_expense_nature = await self.generic_service.upsert_data_to_collection(
                    collection_key=CollectionKey.REF_EXPENSE,
                    # collection_key=CollectionKey.REF_EXPENSE_NATURE,  ops_expense_chain_institution_id
                    filter_data={"code":int(expense_nature['code']),},
                    update_data=expense_nature
                )
                expense_nature_id  = ref_expense_nature if isinstance(ref_expense_nature,str) else str(ref_expense_nature['id'])
                self.app_debug_print(f"\n\n expense_nature_id >>>><<<: {expense_nature_id} \n\n",True)


                # IMPUTATION
                imputation_number = {
                    "label":str(element['imputation']).strip(),
                    "sys_organization_id":user_details['sys_organization_id'],
                }
                self.app_debug_print(f"\n\n imputation_number data >>>><<<: {imputation_number} \n\n",True)
                self.app_debug_print(f"\n\n imputation_number data >>>><<<: {type(imputation_number['label'])} \n\n",True)
                ref_imputation_number = await self.generic_service.upsert_data_to_collection(
                    collection_key=CollectionKey.REF_IMPUTATION_NUMBER,
                    filter_data={"label":imputation_number['label'],"sys_organization_id":imputation_number['sys_organization_id'],},
                    update_data=imputation_number
                )
                saved_imputation_number_id  = ref_imputation_number if isinstance(ref_imputation_number,str) else str(ref_imputation_number['id'])
                self.app_debug_print(f"\n\n ref_imputation_number >>>><<<: {ref_imputation_number} \n\n",True)

                fixed_str_amount = str(element['montant']).replace(',', '.')
                budget_allocation = {
                    "ops_expense_chain_institution_id":saved_chapitre_id,
                    "ref_expense_id":expense_nature_id,
                    "amount_allocated":float(fixed_str_amount),
                    "ref_currency_id":ref_currency_id,#---
                    "ref_budget_year_id":year['ref_budget_year_id'],
                    "ref_imputation_number_id":saved_imputation_number_id,
                    "cfg_organization_period_type_id":cfg_organization_period_type['id'],
                    "amount_used":0,
                    "income_amount_transfered":0,
                    "outgoing_amount_transfered":0,
                    "sys_organization_id":user_details['sys_organization_id'],
                }
                self.app_debug_print(f"\n\n budget_allocation >>><<: {budget_allocation} \n\n",True)
                cfg_budget_allocation = await self.generic_service.upsert_data_to_collection(
                    collection_key=CollectionKey.CFG_BUDGET_ALLOCATION,
                    filter_data={
                        "ops_expense_chain_institution_id":budget_allocation['ops_expense_chain_institution_id'],
                        "ref_imputation_number_id":budget_allocation['ref_imputation_number_id'],
                        "ref_budget_year_id":budget_allocation['ref_budget_year_id'],
                        # "ref_expense_nature_id":budget_allocation['ref_expense_nature_id'],
                        "sys_organization_id":budget_allocation['sys_organization_id'],
                    },
                    update_data=budget_allocation
                )
                self.app_debug_print(f"\n\n saved cfg_budget_allocation >>><<: {cfg_budget_allocation} \n\n",True)
                cfg_budget_allocation_id  = cfg_budget_allocation if isinstance(cfg_budget_allocation,str) else cfg_budget_allocation['id']
                self.app_debug_print(f"\n\n saved cfg_budget_allocation_id >>><<: {cfg_budget_allocation_id} \n\n",True)
            message = self.get_response_message(MessageCategory.SUCCESS, "DATA_ADD_SUCCESSED", self.accept_language)
            return CustomJSONResponse(
                    status_code=status.HTTP_200_OK,
                    content={
                        "status_code": status.HTTP_200_OK,#
                        "message": message,
                    }
                )


        except PermissionError as e:
            self.app_debug_print(f"\n\n exercice 1 : {e} \n\n",True)
            raise HTTPException(status_code=403, detail=str(e))
        except Exception as e:

            self.app_debug_print(f"\n\n exercice 2 : {e}  message :: {exception_message}  \n\n",True)
            # Check if the exception is an HTTPException
            if isinstance(e, HTTPException):
                raise HTTPException(
                    status_code=e.status_code,
                    detail=e.detail or exception_message
                )
            else:

                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail=exception_message
                )

    async def upload_institutions_from_excel(self,request: Request,  upload_file: UploadFile = File(...)):

        exception_message = self.get_response_message(MessageCategory.EXCEPTIONS, "INTERNAL_ERROR", self.accept_language)
        try:
            # DECODE USER TOKEN
            user_details = await self.get_user_info(request,self.accept_language)
            api_Consumer = await self.get_api_consumer(request,self.accept_language)
            user_profil = await self.get_user_profil(request,self.accept_language)
            # Read Excel file
            contents = upload_file.file.read()
            df = pd.read_excel(io.BytesIO(contents), sheet_name="Imputation")

            user = request.state.user
            self.app_debug_print(f"\n\n user_details['sys_organization_id'] : {user_details['sys_organization_id']} \n\n",True)
            # year_of_exercice_id:str,
            # self.app_debug_print(f"\n\n year_of_exercice_id : {year_of_exercice_id} \n\n",True)
            # Process data
            all_data = []
            for _, row in df.iterrows():
                all_data.append({
                    "institution": row["INSTITUTION"] if pd.notna(row["INSTITUTION"]) else None,
                    "code_section": row["CODE S."] if pd.notna(row["CODE S."]) else None,
                    "section": row["SECTION"] if pd.notna(row["SECTION"]) else None,
                    "code_chapitre": row["CODE C."] if pd.notna(row["CODE C."]) else None,
                    "chapitre": row["CHAPITRE"] if pd.notna(row["CHAPITRE"]) else None,
                })

            for element in all_data:
                # INSTITUTION
                institution = {
                    "label":str(element["institution"]).strip().lower(),
                    "code":None,
                    "designation":"institution",
                    "flag":EExChainInstDesignation.INSTITUTION.value,
                    "ref_expense_chain_institution_id":None,
                    "sys_organization_id":user_details['sys_organization_id'],
                }
                self.app_debug_print(f"\n\n institution >>>><<<: {institution} \n\n",False)
                saved_institution = await self.generic_service.upsert_data_to_collection(
                    collection_key=CollectionKey.REF_EXPENSE_CHAIN_INSTITUTION,
                    filter_data={"label":institution['label'],'sys_organization_id':institution['sys_organization_id']},
                    update_data=institution
                )
                saved_institution_id  = saved_institution if isinstance(saved_institution,str) else str(saved_institution['id'])
                self.app_debug_print(f"\n\n saved_institution_id >>>><<<: {saved_institution_id} \n\n",True)
                # SECTION
                section = {
                    "label":str(element["section"]).strip().lower(),
                    "code":element["code_section"],
                    "designation":"section",
                    "flag":EExChainInstDesignation.SECTION.value,
                    "ref_expense_chain_institution_id":saved_institution_id,
                    "sys_organization_id":user_details['sys_organization_id'],
                }
                self.app_debug_print(f"\n\n section >>>><<<: {section} \n\n",True)
                saved_section = await self.generic_service.upsert_data_to_collection(
                    collection_key=CollectionKey.REF_EXPENSE_CHAIN_INSTITUTION,
                    filter_data={"code":int(section['code']),'sys_organization_id':institution['sys_organization_id']},
                    update_data=section
                )
                saved_section_id  = saved_section if isinstance(saved_section,str) else str(saved_section['id'])
                self.app_debug_print(f"\n\n saved_section_id >>>><<<: {saved_section_id} \n\n",False)
                # CHAPITRE
                chapitre = {
                    "label":str(element["chapitre"]).strip().lower(),
                    "code":element["code_chapitre"],
                    "designation":"chapitre",
                    "flag":EExChainInstDesignation.CHAPTER.value,
                    "ref_expense_chain_institution_id":saved_section_id,
                    "sys_organization_id":user_details['sys_organization_id'],
                }
                self.app_debug_print(f"\n\n chapitre >>>><<<: {chapitre} \n\n",True)
                saved_chapitre = await self.generic_service.upsert_data_to_collection(
                    collection_key=CollectionKey.REF_EXPENSE_CHAIN_INSTITUTION,
                    filter_data={"code":int(chapitre['code']),'sys_organization_id':institution['sys_organization_id']},
                    update_data=chapitre
                )
                self.app_debug_print(f"\n\n chapitre >>>><<<: {chapitre} \n\n",True)
                saved_chapitre_id  = saved_chapitre if isinstance(saved_chapitre,str) else str(saved_chapitre['id'])
                self.app_debug_print(f"\n\n saved_chapitre_id >>>><<<: {saved_chapitre_id} \n\n",False)
            message = self.get_response_message(MessageCategory.SUCCESS, "DATA_ADD_SUCCESSED", self.accept_language)
            return CustomJSONResponse(
                    status_code=status.HTTP_200_OK,
                    content={
                        "status_code": status.HTTP_200_OK,#
                        "message": message,
                    }
                )


        except PermissionError as e:
            self.app_debug_print(f"\n\n exp chain 1 : {e} \n\n",True)
            raise HTTPException(status_code=403, detail=str(e))
        except Exception as e:

            self.app_debug_print(f"\n\n exp chain 2 : {e}  message :: {exception_message}  \n\n",True)
            # Check if the exception is an HTTPException
            if isinstance(e, HTTPException):
                raise HTTPException(
                    status_code=e.status_code,
                    detail=e.detail or exception_message
                )
            else:

                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail=exception_message
                )

    async def fetch_section_credit_manager(
        self,
        request: Request,
        all_data: Optional[bool] = Query(False, description="Fetch all data"),
        page: Optional[int] = Query(0, description="Page number for pagination"),
        limit: Optional[int] = Query(10, description="Number of items per page"),
        output_data_type: Optional[OutputDataType] = Query(OutputDataType.DEFAULT, description="Format data for selection"),
        endpoint_call: Optional[bool] = False,
    ):
        user_details = await self.get_user_info(request,self.accept_language)
        api_Consumer = await self.get_api_consumer(request,self.accept_language)
        user_profil = await self.get_user_profil(request,self.accept_language)

        query_params = dict(request.query_params)
        ref_expense_chain_institution_id = query_params.get('ref_expense_chain_institution_id',None)

        pipeline = [
            {
                '$lookup': {
                    'from': f"{CollectionKey.SYS_ORGANIZATION_AGENT.model_name}",
                    'localField': 'sys_organization_agent_id',
                    'foreignField': '_id',
                    'as': 'unwind__sys_organization_agent'
                }
            }, {
                '$unwind': {
                    'path': '$unwind__sys_organization_agent',
                    'preserveNullAndEmptyArrays': True
                }
            },
            {
                '$lookup': {
                    'from': f"{CollectionKey.CFG_FUNCTION.model_name}",
                    'localField': 'unwind__sys_organization_agent.cfg_function_id',
                    'foreignField': '_id',
                    'as': 'unwind__cfg_function'
                }
            }, {
                '$unwind': {
                    'path': '$unwind__cfg_function',
                    'preserveNullAndEmptyArrays': True
                }
            },
            {
                '$lookup': {
                    'from': f"{CollectionKey.CFG_GRADE.model_name}",
                    'localField': 'unwind__sys_organization_agent.cfg_grade_id',
                    'foreignField': '_id',
                    'as': 'unwind__cfg_grade'
                }
            }, {
                '$unwind': {
                    'path': '$unwind__cfg_grade',
                    'preserveNullAndEmptyArrays': True
                }
            },
            {
                '$lookup': {
                    'from': f"{CollectionKey.SYS_PERSON.model_name}",
                    'localField': 'unwind__sys_organization_agent.sys_person_id',
                    'foreignField': '_id',
                    'as': 'unwind__sys_person'
                }
            }, {
                '$unwind': {
                    'path': '$unwind__sys_person',
                    'preserveNullAndEmptyArrays': True
                }
            },
            {
                '$match': {
                    'sys_organization_id': ObjectId(user_details['sys_organization_id']),
                    'ref_expense_chain_institution_id': ObjectId(ref_expense_chain_institution_id)
                }
            }
        ]

        # print(f"\n\n pipeline : {pipeline}")
        infos = await self.generic_service.fetch_native_aggregate_data_from_collection(
            collection_key=CollectionKey.CFG_SECTION_CREDIT_MANAGER,
            output_data_type=output_data_type,
            accept_language= self.accept_language,
            pipeline=pipeline,
        )

        return  CustomJSONResponse(
                status_code=status.HTTP_200_OK,
                content={
                    "status_code":status.HTTP_200_OK,
                    "data":infos,
                }
            )

    async def fetch_section_validator_manager(
        self,
        request: Request,
        all_data: Optional[bool] = Query(False, description="Fetch all data"),
        page: Optional[int] = Query(0, description="Page number for pagination"),
        limit: Optional[int] = Query(10, description="Number of items per page"),
        output_data_type: Optional[OutputDataType] = Query(OutputDataType.DEFAULT, description="Format data for selection"),
        endpoint_call: Optional[bool] = False,
    ):
        user_details = await self.get_user_info(request,self.accept_language)
        api_Consumer = await self.get_api_consumer(request,self.accept_language)
        user_profil = await self.get_user_profil(request,self.accept_language)

        query_params = dict(request.query_params)

        ref_expense_chain_institution_id = query_params.get('ref_expense_chain_institution_id',None)

        pipeline = [
            {
                '$lookup': {
                    'from': f"{CollectionKey.SYS_ORGANIZATION_AGENT.model_name}",
                    'localField': 'sys_organization_agent_id',
                    'foreignField': '_id',
                    'as': 'unwind__sys_organization_agent'
                }
            }, {
                '$unwind': {
                    'path': '$unwind__sys_organization_agent',
                    'preserveNullAndEmptyArrays': True
                }
            },
            {
                '$lookup': {
                    'from': f"{CollectionKey.CFG_FUNCTION.model_name}",
                    'localField': 'unwind__sys_organization_agent.cfg_function_id',
                    'foreignField': '_id',
                    'as': 'unwind__cfg_function'
                }
            }, {
                '$unwind': {
                    'path': '$unwind__cfg_function',
                    'preserveNullAndEmptyArrays': True
                }
            },
            {
                '$lookup': {
                    'from': f"{CollectionKey.CFG_GRADE.model_name}",
                    'localField': 'unwind__sys_organization_agent.cfg_grade_id',
                    'foreignField': '_id',
                    'as': 'unwind__cfg_grade'
                }
            }, {
                '$unwind': {
                    'path': '$unwind__cfg_grade',
                    'preserveNullAndEmptyArrays': True
                }
            },
            {
                '$lookup': {
                    'from': f"{CollectionKey.SYS_PERSON.model_name}",
                    'localField': 'unwind__sys_organization_agent.sys_person_id',
                    'foreignField': '_id',
                    'as': 'unwind__sys_person'
                }
            }, {
                '$unwind': {
                    'path': '$unwind__sys_person',
                    'preserveNullAndEmptyArrays': True
                }
            },
            {
                '$match': {
                    'sys_organization_id': ObjectId(user_details['sys_organization_id']),
                    'ref_expense_chain_institution_id': ObjectId(ref_expense_chain_institution_id)
                }
            }
        ]

        # print(f"\n\n pipeline : {pipeline}")
        infos = await self.generic_service.fetch_native_aggregate_data_from_collection(
            collection_key=CollectionKey.CFG_EXPENSE_CHAIN_SECTION_VALIDATOR,
            output_data_type=output_data_type,
            accept_language= self.accept_language,
            pipeline=pipeline,
        )

        return  CustomJSONResponse(
                status_code=status.HTTP_200_OK,
                content={
                    "status_code":status.HTTP_200_OK,
                    "data":infos,
                }
            )

# formData.append('upload_file', attachment.file, attachment.file.name);
#                 formData.append('reference', attachment.reference);
#                 formData.append('ops_expense_operation_id', elm.ops_expense_operation_id);
#                 formData.append('ops_expense_amount_id', elm.ops_expense_amount_id);
#                 formData.append('ops_expense_attachment_type_id', attachment.document_nature.id);
    async def upload_file_attachment(
        self,
        request: Request,
        ops_expense_operation_id: str = Form(...),
        ops_expense_attachment_type_id: str = Form(...),
        ops_expense_amount_id: str = Form(...),
        reference: str = Form(...),
        upload_file: UploadFile = File(...),
    ):
        """
        Upload a single file and forward it to another API endpoint.
        """
        try:
            self.app_debug_print(f"\n\n\n attachment upload ops_expense_operation_id : {ops_expense_operation_id} \n\n",True)
            # self.app_debug_print(f"\n\n\n attachment upload description : {description}",True,)
            # self.app_debug_print(f"\n\n\n attachment upload description : {description}",True)
            # validated_data = ExpChainAttachmentCreate.model_validate(body)
            self.app_debug_print("upload data : ")

            # DECODE USER TOKEN
            user_details = await self.get_user_info(request,self.accept_language)
            exp_chain_info = await self.generic_service.fetch_native_query_one_from_collection(
                    collection_key=CollectionKey.OPS_EXPENSE_OPERATION,
                    accept_language= self.accept_language,
                    native_query={
                        "_id":ObjectId(ops_expense_operation_id),
                    }
            )
            ops_expense_attach_type = await self.generic_service.fetch_native_query_one_from_collection(
                    collection_key=CollectionKey.OPS_EXPENSE_ATTACHMENT_TYPE,
                    accept_language= self.accept_language,
                    native_query={
                        "_id":ObjectId(ops_expense_attachment_type_id),
                    }
            )
            if not exp_chain_info or not ops_expense_attach_type:
                message = self.get_response_message(MessageCategory.NOT_FOUND, "NO_SUCH_DATA_DATA_FOUND", self.accept_language)
                raise HTTPException(status_code=404, detail=message)

            # Debugging: Print out file details


            # Process file content or forward it to another API

            file_content = await upload_file.read()
            self.app_debug_print(f"filename : {upload_file.filename} size: {len(file_content)}")
            print(f"Received file: {upload_file.filename}, size: {len(file_content)} bytes")
            # print(f"Metadata -> ID: {ops_expense_operation_id}, Description: {description}, Reference: {reference}")

            files = {
                "upload_file": (upload_file.filename, file_content, upload_file.content_type)
            }
            async with httpx.AsyncClient() as client:
                headers = {
                    "authorization": f"Bearer {settings.TRANSCO_APPS_FILE_BEARER_TOKEN}"
                }

                self.app_debug_print(f"\n\n\n headers : {headers} \n\n",False)
                response = await client.post(
                    f"{settings.TRANSCO_APPS_FILE_SYSTEM_URL}/files/upload?base_dir={settings.TRANSCO_APPS_FILE_ORGANIZATION_LOGO_BASE_DIR}",
                    files=files,
                    headers=headers
                )
                self.app_debug_print(f"Forwarded file upload response status: {response.status_code}",True)


                self.app_debug_print(f" UPLOADED FILE response : {isinstance(response.status_code,int)}",True)
                self.app_debug_print(f" UPLOADED FILE all response : {response.json()}",True)
                # You may want to validate the response from the target endpoint.
                if response.status_code == 200 or response.status_code == 201:
                    # Assuming response.data is a dictionary or an object with attributes
                    resp = response.json()
                    data = resp.get('data',{})

                    # Access the fields from response.data
                    id = data.get('id')
                    file_name = ops_expense_attach_type['name'] #"document de la soumission au paiement"  #data.get('file_name')
                    file_url = data.get('file_url')
                    # created_at = data.get('created_at')
                    file_size = data.get('file_size')
                    file_type = data.get('file_type')
                    file_path = data.get('file_path')
                    # identifier = data.get('identifier')
                    file_original_name = data.get('file_original_name')
                    file_extension = data.get('file_extension')
                    file_str_id_composed = data.get('file_str_id_composed')

                    # PREPARE ARCH FILE DATA
                    # timestamp = get_today_timestamp_int()
                    # file_str_id_composed = f"{uuid.uuid4()}_{id}_{timestamp}"
                    file_url_composed = f"{settings.MAIN_APP_BASE_URL}/static/files/view-file/{file_str_id_composed}"
                    arch_file_data = {
                        "remote_arch_file_id":data.get('id'),
                        "remote_arch_file_url":f"{file_url}",
                        # "remote_arch_file_url":file_url,
                        "file_name":file_name,
                        "file_str_id_composed":file_str_id_composed,
                        "file_url":file_url_composed,
                        "file_original_name":file_original_name,
                        "file_extension":file_extension,
                        "file_type":file_type,
                        "file_size":file_size,
                        "file_path":file_path,
                    }
                    self.app_debug_print(f" arch_file_data: {arch_file_data}",False)
                    # Call the asynchronous function to update the collection
                    added_file_id = await self.generic_service.add_data_to_collection(
                        collection_key=CollectionKey.ARCH_FILE,
                        data=arch_file_data
                    )
                    self.app_debug_print(f" added_file_id: {added_file_id}",False)

                    # PREPARE EXPENSE CHAIN ATTACHMENT DATA
                    expense_chain_data = {
                        "ops_expense_operation_id": exp_chain_info['id'],
                        "ref_basic_expense_step_id": exp_chain_info['ref_basic_expense_step_id'],
                        "source_file_flag": ExpenseChainAttachmentFileStatusFlag.UPLOADED.value,
                        "arch_file_id": added_file_id,
                        "ops_expense_attachment_type_id": ops_expense_attachment_type_id,
                        "ops_expense_amount_id": ops_expense_amount_id,
                        "reference": reference,
                        # "description": description,
                        "sys_organization_id": user_details['sys_organization_id'],
                    }
                    added_attachment_file_id = await self.generic_service.add_data_to_collection(
                        collection_key=CollectionKey.OPS_EXPENSE_ATTACHMENT,
                        data=expense_chain_data
                    )
                    self.app_debug_print(f" added_attachment_file_id: {added_attachment_file_id}",True)
                    message = self.get_response_message(MessageCategory.SUCCESS, "FILE_UPLOADED_SUCCESSFULLY", self.accept_language)
                    return CustomJSONResponse(
                        status_code=status.HTTP_200_OK,
                        content={
                            "status_code": status.HTTP_200_OK,
                            "message":message,
                            "data": added_attachment_file_id
                        }
                    )
                raise HTTPException(status_code=response.status_code, detail="Failed to forward the file to the target API.")


        except Exception as e:
            self.app_debug_print(f"Error during file upload: {e}",True)
            raise HTTPException(status_code=500, detail="An error occurred while processing the file.")


# initiate_basic_expense_chain_steps
    async def initiate_basic_expense_chain_steps(
        self,
        request: Request,
    ):
        try:
            self.app_debug_print(f"\n\n\n initiate_basic_expense_chain_steps \n\n",True)
            user_details = await self.get_user_info(request,self.accept_language)
            # Check if the steps already exist
            
            pipeline = [
                {
                    "$match": {
                        "sys_organization_id": user_details['sys_organization_id'],
                    }
                },
                {
                    "$lookup": {
                        "from": f"{CollectionKey.REF_BASIC_EXPENSE_STEP.model_name}",
                        "localField": "ref_basic_expense_step_id",
                        "foreignField": "_id",
                        "as": "ref_basic_expense_step"
                    }
                },
                {
                    "$unwind": "$ref_basic_expense_step"
                },
            ]
            existing_steps = await self.generic_service.fetch_native_aggregate_data_from_collection(
                collection_key=CollectionKey.CFG_BASIC_EXPENSE_STEPS,
                output_data_type=OutputDataType.DEFAULT.value,
                accept_language= self.accept_language,
                pipeline=pipeline,
            )


            list_of_attachment_doc_natures = [
                {
                    "name": "Attestation médicale",
                    "description_str": "Document délivré par un professionnel de santé attestant de l'état de santé d'une personne.",
                    "flag":"medical_attestation",
                    "sys_organization_id":user_details['sys_organization_id'],
                },
                {
                    "name": "Déclaration de créance",
                    "description_str": "Document par lequel un créancier déclare une somme due par un débiteur.",
                    "flag":"creditor_declaration",
                    "sys_organization_id":user_details['sys_organization_id'],
                },
                {
                    "name": "Bordereau de dépôt",
                    "description_str": "Document attestant du dépôt d'un dossier ou d'un montant auprès d'une institution.",
                    "flag":"deposit_slip",
                    "sys_organization_id":user_details['sys_organization_id'],
                },
                {
                    "name": "Bordereau de versement",
                    "description_str": "Document justifiant le versement d'une somme d'argent à un bénéficiaire.",
                    "flag":"payment_slip",
                    "sys_organization_id":user_details['sys_organization_id'],
                },
                {
                    "name": "Décision",
                    "description_str": "Document officiel émanant d'une autorité compétente pour acter une résolution ou une mesure.",
                    "flag":"decision",
                    "sys_organization_id":user_details['sys_organization_id'],
                },
                {
                    "name": "Demande de paiement",
                    "description_str": "Document formulant une requête pour le règlement d'une somme due.",
                    "flag":"payment_request",
                    "sys_organization_id":user_details['sys_organization_id'],
                },
                {
                    "name": "Devis de travaux",
                    "description_str": "Document détaillant le coût et les modalités des travaux à réaliser.",
                    "flag":"work_quote",
                    "sys_organization_id":user_details['sys_organization_id'],
                },
                {
                    "name": "État de besoins",
                    "description_str": "Document listant les besoins spécifiques pour un projet ou une activité.",
                    "flag":"needs_statement",
                    "sys_organization_id":user_details['sys_organization_id'],
                },
                {
                    "name": "Document",
                    "description_str": "Pièce générique justificative ou informative.",
                    "flag":"document",
                    "sys_organization_id":user_details['sys_organization_id'],
                },
                {
                    "name": "État de sommes à payer",
                    "description_str": "Document récapitulant les montants dus à des créanciers.",
                    "flag":"amounts_to_pay_statement",
                    "sys_organization_id":user_details['sys_organization_id'],
                },
                {
                    "name": "Extrait bancaire",
                    "description_str": "Document émis par une banque détaillant les transactions d'un compte.",
                    "flag":"bank_statement",
                    "sys_organization_id":user_details['sys_organization_id'],
                },
                {
                    "name": "Facture",
                    "description_str": "Document commercial détaillant les biens ou services fournis et leur coût.",
                    "flag":"invoice",
                    "sys_organization_id":user_details['sys_organization_id'],
                },
                {
                    "name": "Facture proforma",
                    "description_str": "Document préliminaire détaillant une offre de biens ou services avant émission de la facture définitive.",
                    "flag":"proforma_invoice",
                    "sys_organization_id":user_details['sys_organization_id'],
                },
                {
                    "name": "Grille de paie",
                    "description_str": "Document détaillant les éléments de rémunération et les déductions pour un employé.",
                    "flag":"payroll_grid",
                    "sys_organization_id":user_details['sys_organization_id'],
                },
                {
                    "name": "Lettre",
                    "description_str": "Document écrit formel ou informel utilisé pour communiquer des informations.",
                    "flag":"letter",
                    "sys_organization_id":user_details['sys_organization_id'],
                },
                {
                    "name": "Lettre de demande",
                    "description_str": "Document écrit formulant une requête spécifique.",
                    "flag":"request_letter",
                    "sys_organization_id":user_details['sys_organization_id'],
                },
                {
                    "name": "Liste",
                    "description_str": "Document énumérant des éléments ou des informations spécifiques.",
                    "flag":"list",
                    "sys_organization_id":user_details['sys_organization_id'],
                },
                {
                    "name": "Note",
                    "description_str": "Document succinct contenant des informations ou des instructions.",
                    "flag":"note",
                    "sys_organization_id":user_details['sys_organization_id'],
                },
                {
                    "name": "Note explicative",
                    "description_str": "Document fournissant des explications détaillées sur un sujet ou une décision.",
                    "flag":"explanatory_note",
                    "sys_organization_id":user_details['sys_organization_id'],
                },
                {
                    "name": "Note technique",
                    "description_str": "Document détaillant les aspects techniques d'un projet ou d'une activité.",
                    "flag":"technical_note",
                    "sys_organization_id":user_details['sys_organization_id'],
                },
                {
                    "name": "Offre de service",
                    "description_str": "Document proposant des services avec leurs conditions et tarifs.",
                    "flag":"service_offer",
                    "sys_organization_id":user_details['sys_organization_id'],
                },
                {
                    "name": "Ordonnance médicale",
                    "description_str": "Document prescrivant des soins ou des médicaments délivré par un médecin.",
                    "flag":"medical_prescription",
                    "sys_organization_id":user_details['sys_organization_id'],
                },
                {
                    "name": "Ordre de mission",
                    "description_str": "Document autorisant et détaillant les modalités d'une mission professionnelle.",
                    "flag":"mission_order",
                    "sys_organization_id":user_details['sys_organization_id'],
                },
                {
                    "name": "Ordre de paiement",
                    "description_str": "Document autorisant le paiement d'une somme à un bénéficiaire.",
                    "flag":"payment_order",
                    "sys_organization_id":user_details['sys_organization_id'],
                },
                {
                    "name": "Paie",
                    "description_str": "Document récapitulatif des salaires et charges sociales pour un employé.",
                    "flag":"payroll",
                    "sys_organization_id":user_details['sys_organization_id'],
                },
                {
                    "name": "Procès-verbal / Fin de contrat de bail",
                    "description_str": "Document actant la fin d'un contrat de bail ou relatant les conclusions d'une réunion.",
                    "flag":"contract_termination",
                    "sys_organization_id":user_details['sys_organization_id'],
                },
                {
                    "name": "Reçu",
                    "description_str": "Document attestant de la réception d'un paiement ou d'un bien.",
                    "flag":"receipt",
                    "sys_organization_id":user_details['sys_organization_id']
                },
            ]
            
            
            doc_exist = await self.generic_service.fetch_data_from_collection(
                    collection_key=CollectionKey.OPS_EXPENSE_ATTACH_DOC_TYPE,
                    all_data=True,
                    query={"filter__sys_organization_id":user_details['sys_organization_id']},
                )
            
            if not doc_exist:
                for step_element in list_of_attachment_doc_natures:
                    result = await self.generic_service.upsert_data_to_collection(
                        collection_key=CollectionKey.OPS_EXPENSE_ATTACH_DOC_TYPE,
                        filter_data={"flag":step_element['flag'],"sys_organization_id":step_element['sys_organization_id']},
                        update_data=step_element
                    )
                    DebugService.app_debug_print("\n\nupserted result.",result,True)


            if existing_steps and len(existing_steps) > 0:
                message = self.get_response_message(MessageCategory.SUCCESS, "STEPS_ALREADY_EXIST", self.accept_language)
                return CustomJSONResponse(
                    status_code=status.HTTP_200_OK,
                    content={
                        "status_code": status.HTTP_200_OK,
                        "message":message,
                        "data": existing_steps
                    }
                )
            # If steps don't exist, create them
            ref_existing_steps = await self.generic_service.fetch_data_from_collection(
                collection_key=CollectionKey.REF_BASIC_EXPENSE_STEPS,
                all_data=True,
                page=0,
                limit=0,
                accept_language= self.accept_language,
                query={
                    "filter__is_activated":True,
                }
            )
            self.app_debug_print(f"\n\n\n\n ref_existing_steps : {len(ref_existing_steps)}")
            if ref_existing_steps and len(ref_existing_steps) > 0:
                for step in ref_existing_steps:
                    step_data = {
                        "ref_basic_expense_step_id": step['id'],
                        "name": step['name'],
                        "order_by": step['order_by'],
                        "flag": step['flag'],
                        "sys_organization_id": user_details['sys_organization_id'],
                    }
                    added_step_id = await self.generic_service.upsert_data_to_collection(
                        collection_key=CollectionKey.CFG_BASIC_EXPENSE_STEPS,
                        filter_data={"ref_basic_expense_step_id":step['id'],"sys_organization_id":user_details['sys_organization_id']},
                        update_data=step_data
                    )
            

            # PIPELINE FETCH REF STEP LINKED TO CFG STEP FILTERED BY COMPANY
            pipeline = [
                {
                    "$match": {
                        "sys_organization_id": user_details['sys_organization_id'],
                    }
                },
                {
                    "$lookup": {
                        "from": f"{CollectionKey.REF_BASIC_EXPENSE_STEP.model_name}",
                        "localField": "ref_basic_expense_step_id",
                        "foreignField": "_id",
                        "as": "ref_basic_expense_step"
                    }
                },
                {
                    "$unwind": "$ref_basic_expense_step"
                },
            ]
            steps_data = await self.generic_service.fetch_native_aggregate_data_from_collection(
                collection_key=CollectionKey.CFG_BASIC_EXPENSE_STEPS,
                output_data_type=OutputDataType.DEFAULT.value,
                accept_language= self.accept_language,
                pipeline=pipeline,
            )
            message = self.get_response_message(MessageCategory.SUCCESS, "STEPS_CREATED_SUCCESSFULLY", self.accept_language)
            return CustomJSONResponse(
                status_code=status.HTTP_200_OK,
                content={
                    "status_code": status.HTTP_200_OK,
                    "message":message,
                    "data": steps_data
                }
            )
        except Exception as e:
            self.app_debug_print(f"Error during initiate_basic_expense_chain_steps: {e}",True)
            raise HTTPException(status_code=500, detail="An error occurred while processing the request.")
        
# fetch_basic_expense_chain_steps
    async def fetch_basic_expense_chain_steps(
        self,
        request: Request,
        output_data_type: Optional[OutputDataType] = Query(OutputDataType.DEFAULT, description="Format data for selection"),
        endpoint_call: Optional[bool] = False,
        all_data: Optional[bool] = Query(False, description="Fetch all data"),
        page: Optional[int] = Query(0, description="Page number for pagination"),
        limit: Optional[int] = Query(10, description="Number of items per page")
    ):
        try:
            user_details = await self.get_user_info(request,self.accept_language)
            pipeline = [
                {
                    "$match": {
                        "sys_organization_id": user_details['sys_organization_id'],
                    }
                },
                {
                    "$lookup": {
                        "from": f"{CollectionKey.REF_BASIC_EXPENSE_STEP.model_name}",
                        "localField": "ref_basic_expense_step_id",
                        "foreignField": "_id",
                        "as": "unwind__ref_basic_expense_step"
                    }
                },
                {
                    "$unwind": "$unwind__ref_basic_expense_step"
                },
                {
                    "$sort": {
                        "order_by": 1
                    }
                },
                # pagination
                {
                    "$skip": limit * page
                },
                {
                    "$limit": limit
                },

            ]
            steps_data = await self.generic_service.fetch_native_aggregate_data_from_collection(
                collection_key=CollectionKey.CFG_BASIC_EXPENSE_STEPS,
                output_data_type=OutputDataType.DATA_TABLE.value,
                accept_language= self.accept_language,
                pipeline=pipeline,
            )
            formated_basic_expense_steps = []
            for step in steps_data:
                self.app_debug_print(f"\n\n\n step : {step} \n\n\n\n\n\n",False)
                formated_basic_expense_steps.append({
                    "id": step['id'],
                    "name": step['ref_basic_expense_step']['name'],
                    "flag": step['ref_basic_expense_step']['flag'],
                    "order_by": step['order_by'],
                })

            # max
            extra_data = {
                "max":0,
                "limit":limit
            }
            if not all_data:
                # get max
                max_data = await self.generic_service.count_data_from_collection(
                    collection_key=CollectionKey.CFG_BASIC_EXPENSE_STEPS,
                    accept_language=self.accept_language,
                    query={
                        "filter__sys_organization_id":user_details['sys_organization_id'],
                    },
                    user=user_details
                )
                extra_data = {
                    "max":max_data,
                    "limit":limit
                }
            return CustomJSONResponse(
                status_code=status.HTTP_200_OK,
                content={
                    "status_code": status.HTTP_200_OK,
                    "data": formated_basic_expense_steps,
                    **extra_data
                }
            )
        except Exception as e:
            self.app_debug_print(f"Error during fetch_basic_expense_chain_steps: {e}",True)
            raise HTTPException(status_code=500, detail="An error occurred while processing the request.")

    def generate_programming_pdf_background(self, data_bde_init, operation, file_generated_uuid, user_organization_id):
        """
        Background task method for generating programming PDF and uploading to file system.
        This runs asynchronously without blocking the main request.
        """
        try:
            self.app_debug_print(f"Starting background programming PDF generation for operation {operation['id']}", True)

            import os
            # Get the current working directory
            current_directory = os.getcwd()
            # Specify the path to the templates folder
            template_folder = os.path.join(current_directory, "templates")
            output_file_name = "bde_output_init.pdf"
            output_file_path = os.path.join(template_folder, output_file_name)

            # Initialize the PdfService with the absolute path
            pdf_generator = PdfService(template_folder=template_folder)

            # Generate PDF from a template
            pdf_generator.generate_pdf_from_template(
                template_name="template-bde.html",
                data=data_bde_init,
                output_path=output_file_path
            )

            # Read the generated PDF file content
            with open(output_file_path, "rb") as file:
                file_content = file.read()

            # Construct the files dictionary
            files = {
                "upload_file": (output_file_name, file_content, "application/pdf")
            }

            # Upload file to file system using requests (synchronous in background)
            import requests
            headers = {
                "authorization": f"Bearer {settings.TRANSCO_APPS_FILE_BEARER_TOKEN}"
            }

            response = requests.post(
                f"{settings.TRANSCO_APPS_FILE_SYSTEM_URL}/files/upload?base_dir={settings.TRANSCO_APPS_FILE_ORGANIZATION_LOGO_BASE_DIR}",
                files=files,
                headers=headers
            )

            self.app_debug_print(f"Background programming PDF upload response status: {response.status_code}", True)

            if response.status_code in [200, 201]:
                resp = response.json()
                data_resp = resp.get('data', {})

                # Prepare file data
                file_name = "document de la soumission à la programmation"
                file_url = data_resp.get('file_url')
                file_size = data_resp.get('file_size')
                file_type = data_resp.get('file_type')
                file_path = data_resp.get('file_path')
                file_original_name = data_resp.get('file_original_name')
                file_extension = data_resp.get('file_extension')
                file_str_id_composed = data_resp.get('file_str_id_composed')

                # Prepare arch file data
                file_url_composed = f"{settings.MAIN_APP_BASE_URL}/static/files/view-file?file_id={file_str_id_composed}"
                arch_file_data = {
                    "remote_arch_file_id": data_resp.get('id'),
                    "remote_arch_file_url": file_url,
                    "file_name": file_name,
                    "file_str_id_composed": file_str_id_composed,
                    "file_url": file_url_composed,
                    "file_original_name": file_original_name,
                    "file_extension": file_extension,
                    "file_type": file_type,
                    "file_size": file_size,
                    "file_path": file_path,
                    "file_generated_uuid": file_generated_uuid
                }

                self.app_debug_print(f"Background programming PDF generated successfully. File data: {arch_file_data}", True)

                # Save arch_file_data to database
                try:
                    # Import the async event loop for running async operations in sync context
                    import asyncio

                    # Create a new event loop for this background task
                    loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(loop)

                    # Save file data to ARCH_FILE collection
                    added_file_id = loop.run_until_complete(
                        self.generic_service.add_data_to_collection(
                            collection_key=CollectionKey.ARCH_FILE,
                            data=arch_file_data
                        )
                    )

                    self.app_debug_print(f"Background programming PDF file data saved to database. File ID: {added_file_id}", True)

                    # PREPARE EXPENSE CHAIN ATTACHMENT DATA
                    expense_chain_data = {
                        "ops_expense_operation_id": operation['id'],
                        "ref_basic_expense_step_id": operation['ref_basic_expense_step_id'],
                        "source_file_flag": ExpenseChainAttachmentFileStatusFlag.UPLOADED.value,
                        "arch_file_id": added_file_id,
                        "ops_expense_attachment_type_id": None,
                        "reference": None,
                        "description": data_bde_init['electronic_bde'],
                        "sys_organization_id": user_organization_id,
                    }

                    # Save expense chain attachment data
                    added_attachment_file_id = loop.run_until_complete(
                        self.generic_service.add_data_to_collection(
                            collection_key=CollectionKey.OPS_EXPENSE_ATTACHMENT,
                            data=expense_chain_data
                        )
                    )

                    self.app_debug_print(f"Background programming PDF attachment data saved. Attachment ID: {added_attachment_file_id}", True)

                    # Close the event loop
                    loop.close()

                except Exception as db_error:
                    self.app_debug_print(f"Failed to save background programming PDF data to database: {db_error}", True)

            else:
                self.app_debug_print(f"Failed to upload background programming PDF. Status: {response.status_code}", True)

        except Exception as e:
            self.app_debug_print(f"Failed to generate background programming PDF for operation {operation['id']}: {e}", True)

    def generate_paid_pdf_background(self, data_bde_init, operation, file_generated_uuid, user_organization_id):
        """
        Background task method for generating paid PDF and uploading to file system.
        This runs asynchronously without blocking the main request.
        """
        try:
            self.app_debug_print(f"Starting background paid PDF generation for operation {operation['id']}", True)

            import os
            # Get the current working directory
            current_directory = os.getcwd()
            # Specify the path to the templates folder
            template_folder = os.path.join(current_directory, "templates")
            output_file_name = "payment_step_3_output.pdf"
            output_file_path = os.path.join(template_folder, output_file_name)

            # Initialize the PdfService with the absolute path
            pdf_generator = PdfService(template_folder=template_folder)

            # Generate PDF from a template
            pdf_generator.generate_pdf_from_template(
                template_name="template-bde-step3.html",
                data=data_bde_init,
                output_path=output_file_path
            )

            # Read the generated PDF file content
            with open(output_file_path, "rb") as file:
                file_content = file.read()

            # Construct the files dictionary
            files = {
                "upload_file": (output_file_name, file_content, "application/pdf")
            }

            # Upload file to file system using requests (synchronous in background)
            import requests
            headers = {
                "authorization": f"Bearer {settings.TRANSCO_APPS_FILE_BEARER_TOKEN}"
            }

            response = requests.post(
                f"{settings.TRANSCO_APPS_FILE_SYSTEM_URL}/files/upload?base_dir={settings.TRANSCO_APPS_FILE_ORGANIZATION_LOGO_BASE_DIR}",
                files=files,
                headers=headers
            )

            self.app_debug_print(f"Background paid PDF upload response status: {response.status_code}", True)

            if response.status_code in [200, 201]:
                resp = response.json()
                data_resp = resp.get('data', {})

                # Prepare file data
                file_name = "document de la soumission au paiement"
                file_url = data_resp.get('file_url')
                file_size = data_resp.get('file_size')
                file_type = data_resp.get('file_type')
                file_path = data_resp.get('file_path')
                file_original_name = data_resp.get('file_original_name')
                file_extension = data_resp.get('file_extension')
                file_str_id_composed = data_resp.get('file_str_id_composed')

                # Prepare arch file data
                file_url_composed = f"{settings.MAIN_APP_BASE_URL}/static/files/view-file?file_id={file_str_id_composed}"
                arch_file_data = {
                    "remote_arch_file_id": data_resp.get('id'),
                    "remote_arch_file_url": file_url,
                    "file_name": file_name,
                    "file_str_id_composed": file_str_id_composed,
                    "file_url": file_url_composed,
                    "file_original_name": file_original_name,
                    "file_extension": file_extension,
                    "file_type": file_type,
                    "file_size": file_size,
                    "file_path": file_path,
                    "file_generated_uuid": file_generated_uuid
                }

                self.app_debug_print(f"Background paid PDF generated successfully. File data: {arch_file_data}", True)

                # Save arch_file_data to database
                try:
                    # Import the async event loop for running async operations in sync context
                    import asyncio

                    # Create a new event loop for this background task
                    loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(loop)

                    # Save file data to ARCH_FILE collection
                    added_file_id = loop.run_until_complete(
                        self.generic_service.add_data_to_collection(
                            collection_key=CollectionKey.ARCH_FILE,
                            data=arch_file_data
                        )
                    )

                    self.app_debug_print(f"Background paid PDF file data saved to database. File ID: {added_file_id}", True)

                    # PREPARE EXPENSE CHAIN ATTACHMENT DATA
                    expense_chain_data = {
                        "ops_expense_operation_id": operation['id'],
                        "ref_basic_expense_step_id": operation['ref_basic_expense_step_id'],
                        "source_file_flag": ExpenseChainAttachmentFileStatusFlag.UPLOADED.value,
                        "arch_file_id": added_file_id,
                        "ops_expense_attachment_type_id": None,
                        "reference": None,
                        "description": data_bde_init['electronic_bde'],
                        "sys_organization_id": user_organization_id,
                    }

                    # Save expense chain attachment data
                    added_attachment_file_id = loop.run_until_complete(
                        self.generic_service.add_data_to_collection(
                            collection_key=CollectionKey.OPS_EXPENSE_ATTACHMENT,
                            data=expense_chain_data
                        )
                    )

                    self.app_debug_print(f"Background paid PDF attachment data saved. Attachment ID: {added_attachment_file_id}", True)

                    # Close the event loop
                    loop.close()

                except Exception as db_error:
                    self.app_debug_print(f"Failed to save background paid PDF data to database: {db_error}", True)

            else:
                self.app_debug_print(f"Failed to upload background paid PDF. Status: {response.status_code}", True)

        except Exception as e:
            self.app_debug_print(f"Failed to generate background paid PDF for operation {operation['id']}: {e}", True)

    def send_accountant_notifications_background(self, internal_account_accountants, operation, currency, accept_language):
        """
        Background task method for sending email and SMS notifications to accountants.
        This runs asynchronously without blocking the main request.
        """
        try:
            self.app_debug_print(f"Starting background accountant notifications for operation {operation['id']}", True)

            if internal_account_accountants:
                sms_service = SmsService(accept_language=accept_language)
                email_senderService = EMailSenderService(accept_language=accept_language)

                # Import the async event loop for running async operations in sync context
                import asyncio

                # Create a new event loop for this background task
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)

                for accountant in internal_account_accountants:
                    try:
                        # fetch user account to get email to send email to
                        user_account = loop.run_until_complete(
                            self.generic_service.fetch_native_query_one_from_collection(
                                collection_key=CollectionKey.SYS_USER,
                                accept_language=accept_language,
                                native_query={
                                    "_id": ObjectId(accountant['sys_user_id']),
                                }
                            )
                        )

                        if user_account:
                            user_email = user_account['email']
                            phone_number = user_account['phone_number']

                            # SEND EMAIL TO ACCOUNTANT
                            email_senderService.send_mail(
                                to=user_email,
                                subject=f"Paiement en attente pour l'opération {operation['case_number']}",
                                html_content=f"Bonjour {user_account['first_name']} {user_account['last_name']},\n\nIl y a un paiement en attente de {operation['total_amount']} {currency['code']} pour l'opération {operation['case_number']}.\n\nVeuillez vous connecter à l'application pour effectuer le paiement.\n\nCordialement,\n\nMinistère de l'économie nationale"
                            )

                            # SEND SMS TO ACCOUNTANT
                            sms_service.send_sms(
                                phone_number=phone_number,
                                message=f"Bonjour {user_account['first_name']} {user_account['last_name']},\n\nIl y a un paiement en attente de {operation['total_amount']} {currency['code']} pour l'opération {operation['case_number']}.\n\nVeuillez vous connecter à l'application pour effectuer le paiement.\n\nCordialement,\n\nMinistère de l'économie nationale"
                            )

                            self.app_debug_print(f"Background notification sent to accountant {user_account['email']}", True)

                    except Exception as accountant_error:
                        self.app_debug_print(f"Failed to send notification to accountant {accountant.get('sys_user_id', 'unknown')}: {accountant_error}", True)

                # Close the event loop
                loop.close()

                self.app_debug_print(f"Background accountant notifications completed for operation {operation['id']}", True)

        except Exception as e:
            self.app_debug_print(f"Failed to send background accountant notifications for operation {operation['id']}: {e}", True)

    def generate_and_upload_pdf_background(self, template_name, data, output_file_path, output_file_name,
                                         operation_id, ref_basic_expense_step_id, file_generated_uuid,
                                         user_organization_id, electronic_bde):
        """
        Background task method for generating PDF, uploading to file system, and saving file info.
        This runs asynchronously without blocking the main request.
        """
        try:
            self.app_debug_print(f"Starting background PDF generation for operation {operation_id}", True)

            # Initialize PDF service
            pdf_generator = PdfService(template_folder="app/modules/core/templates/pdf")

            # Generate PDF from template
            pdf_generator.generate_pdf_from_template(
                template_name=template_name,
                data=data,
                output_path=output_file_path
            )

            # Read the generated PDF file content
            with open(output_file_path, "rb") as file:
                file_content = file.read()

            # Construct the files dictionary
            files = {
                "upload_file": (output_file_name, file_content, "application/pdf")
            }

            # Upload file to file system using requests (synchronous in background)
            import requests
            headers = {
                "authorization": f"Bearer {settings.TRANSCO_APPS_FILE_BEARER_TOKEN}"
            }

            response = requests.post(
                f"{settings.TRANSCO_APPS_FILE_SYSTEM_URL}/files/upload?base_dir={settings.TRANSCO_APPS_FILE_ORGANIZATION_LOGO_BASE_DIR}",
                files=files,
                headers=headers
            )

            self.app_debug_print(f"Background PDF upload response status: {response.status_code}", True)

            if response.status_code in [200, 201]:
                resp = response.json()
                data_resp = resp.get('data', {})

                # Prepare file data
                file_name = "document de la soumission au paiement"
                file_url = data_resp.get('file_url')
                file_size = data_resp.get('file_size')
                file_type = data_resp.get('file_type')
                file_path = data_resp.get('file_path')
                file_original_name = data_resp.get('file_original_name')
                file_extension = data_resp.get('file_extension')
                file_str_id_composed = data_resp.get('file_str_id_composed')

                # Prepare arch file data
                file_url_composed = f"{settings.MAIN_APP_BASE_URL}/static/files/view-file?file_id={file_str_id_composed}"
                arch_file_data = {
                    "remote_arch_file_id": data_resp.get('id'),
                    "remote_arch_file_url": file_url,
                    "file_name": file_name,
                    "file_str_id_composed": file_str_id_composed,
                    "file_url": file_url_composed,
                    "file_original_name": file_original_name,
                    "file_extension": file_extension,
                    "file_type": file_type,
                    "file_size": file_size,
                    "file_path": file_path,
                    "file_generated_uuid": file_generated_uuid
                }

                self.app_debug_print(f"Background PDF generated successfully. File data: {arch_file_data}", True)

                # Save arch_file_data to database
                try:
                    # Import the async event loop for running async operations in sync context
                    import asyncio

                    # Create a new event loop for this background task
                    loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(loop)

                    # Save file data to ARCH_FILE collection
                    added_file_id = loop.run_until_complete(
                        self.generic_service.add_data_to_collection(
                            collection_key=CollectionKey.ARCH_FILE,
                            data=arch_file_data
                        )
                    )

                    self.app_debug_print(f"Background PDF file data saved to database. File ID: {added_file_id}", True)

                    # Close the event loop
                    loop.close()

                except Exception as db_error:
                    self.app_debug_print(f"Failed to save background PDF file data to database: {db_error}", True)

            else:
                self.app_debug_print(f"Failed to upload background PDF. Status: {response.status_code}", True)

        except Exception as e:
            self.app_debug_print(f"Failed to generate background PDF for operation {operation_id}: {e}", True)
            # Don't raise here as this is a background task

