

# app/api/v1/endpoints/system_config.py

from typing import Any, Dict, Optional
from app.modules.core.api.controller.core_controller import CoreController
from app.modules.core.models.field_translation_keys import DEFAULT_LANGUAGE
from fastapi import APIRouter, Body,  Query, Request
from app.modules.core.enums.type_enum import OutputDataType
from app.modules.core.api.controller.system_configController import SystemConfigController

router = APIRouter()


@router.get("/get-config-bank")
async def fetch_config_bank(
    request: Request,
    output_data_type: Optional[OutputDataType] = Query(OutputDataType.DEFAULT, description="Format data for selection"),
    all_data: Optional[bool] = Query(False, description="Fetch all data"),
    page: Optional[int] = Query(0, description="Page number for pagination"),
    limit: Optional[int] = Query(10, description="Number of items per page")
):
    accept_language = request.headers.get("accept-language", DEFAULT_LANGUAGE).split(",")[0].strip()
    system_configController = SystemConfigController(accept_language)
    return await system_configController.fetch_config_bank(request=request,output_data_type=output_data_type,all_data=all_data,page=page,limit=limit)

@router.get("/fetch/bank-accounts")
async def fetch_bank_accounts(
    request: Request,
    output_data_type: Optional[OutputDataType] = Query(OutputDataType.DEFAULT, description="Format data for selection"),
    all_data: Optional[bool] = Query(False, description="Fetch all data"),
    page: Optional[int] = Query(0, description="Page number for pagination"),
    limit: Optional[int] = Query(10, description="Number of items per page")
):  
    accept_language = request.headers.get("accept-language", DEFAULT_LANGUAGE).split(",")[0].strip()
    system_configController = SystemConfigController(accept_language)
    return await system_configController.fetch_bank_accounts(request=request,output_data_type=output_data_type,all_data=all_data,page=page,limit=limit)

# /create/bank-accounts
@router.post("/create/bank-accounts")
async def create_bank_accounts(
    request: Request,
    body: dict = Body(...)
):  
    accept_language = request.headers.get("accept-language", DEFAULT_LANGUAGE).split(",")[0].strip()
    system_configController = SystemConfigController(accept_language)
    return await system_configController.create_bank_accounts(request=request,body=body)



