

# from typing import  Optional
# from app.modules.expensechain.modules.basic.api.controller.expense_controller import ExpenseController
# from app.modules.core.models.field_translation_keys import DEFAULT_LANGUAGE
# from fastapi import APIRouter, Body, File, Form, Query, Request, UploadFile

# from app.modules.core.enums.type_enum import OutputDataType
# router = APIRouter()
 
 
# @router.get("/fetch/expenses-data-process")
# async def fetch_expense_process_datas(
#     request: Request,
#     output_data_type: Optional[OutputDataType] = Query(OutputDataType.DEFAULT, description="Format data for selection"),
#     endpoint_call: Optional[bool] = False,
# ):
#     accept_language = request.headers.get("accept-language", DEFAULT_LANGUAGE).split(",")[0].strip()
#     expense_controller = ExpenseController(accept_language)
#     return await expense_controller.fetch_expense_process_datas(request=request,output_data_type=output_data_type,endpoint_call=endpoint_call) 
  