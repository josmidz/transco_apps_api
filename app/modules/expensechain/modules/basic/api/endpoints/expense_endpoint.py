
from typing import  Optional
from app.modules.expensechain.modules.basic.api.controller.expense_controller import ExpenseController
from app.modules.core.models.field_translation_keys import DEFAULT_LANGUAGE
from fastapi import APIRouter, Body, File, Form, Query, Request, UploadFile, BackgroundTasks

from app.modules.core.enums.type_enum import OutputDataType
router = APIRouter()
 
 
@router.get("/fetch/expenses-data-process")
async def fetch_expense_process_datas(
    request: Request,
    output_data_type: Optional[OutputDataType] = Query(OutputDataType.DEFAULT, description="Format data for selection"),
    endpoint_call: Optional[bool] = False,
):
    accept_language = request.headers.get("accept-language", DEFAULT_LANGUAGE).split(",")[0].strip()
    expense_controller = ExpenseController(accept_language)
    return await expense_controller.fetch_expense_process_datas(request=request,output_data_type=output_data_type,endpoint_call=endpoint_call) 
  

@router.post("/add/expenses")
async def add_expense_chain(
    request: Request,
    body: dict = Body(...)
):
    accept_language = request.headers.get("accept-language", DEFAULT_LANGUAGE).split(",")[0].strip()
    expense_controller = ExpenseController(accept_language)
    return await expense_controller.add_expense_chain(request=request,body=body)

@router.patch("/submit-to-payment/expenses")
async def submit_to_payment_expenses(
    request: Request,
    background_tasks: BackgroundTasks,
    body: dict = Body(...)
):
    accept_language = request.headers.get("accept-language", DEFAULT_LANGUAGE).split(",")[0].strip()
    expense_controller = ExpenseController(accept_language)
    return await expense_controller.submit_to_payment_expenses(request=request,background_tasks=background_tasks, body=body)

@router.post("/submit-transaction/expenses")
async def submit_expense_transaction(
    request: Request,
    body: dict = Body(...)
):
    accept_language = request.headers.get("accept-language", DEFAULT_LANGUAGE).split(",")[0].strip()
    expense_controller = ExpenseController(accept_language)
    return await expense_controller.submit_expense_transaction(request=request,body=body)

@router.patch("/submit-to-programming/expenses")
async def submit_to_programming_expenses(
    request: Request,
    background_tasks: BackgroundTasks,
    body: dict = Body(...)
):
    accept_language = request.headers.get("accept-language", DEFAULT_LANGUAGE).split(",")[0].strip()
    expense_controller = ExpenseController(accept_language)
    return await expense_controller.submit_to_programming_expenses(request=request,background_tasks=background_tasks,body=body)

@router.patch("/associate-expense-account/expenses")
async def associate_expense_account(
    request: Request,
    body: dict = Body(...)
):
    accept_language = request.headers.get("accept-language", DEFAULT_LANGUAGE).split(",")[0].strip()
    expense_controller = ExpenseController(accept_language)
    return await expense_controller.associate_expense_account(request=request,body=body)

@router.get("/terminate-payment-process/expenses")
async def get_payment_step_gen_doc(
    request: Request,
):
    accept_language = request.headers.get("accept-language", DEFAULT_LANGUAGE).split(",")[0].strip()
    expense_controller = ExpenseController(accept_language)
    return await expense_controller.get_payment_step_gen_doc(request=request)
 
@router.post("/submit-to-paid/expenses")
async def submit_to_paid_expenses(
    request: Request,
    background_tasks: BackgroundTasks,
    sys_user_id: str = Form(...),
    ops_expense_operation_id: str = Form(...),
    upload_file: UploadFile = File(...),
):
    accept_language = request.headers.get("accept-language", DEFAULT_LANGUAGE).split(",")[0].strip()
    expense_controller = ExpenseController(accept_language)
    return await expense_controller.submit_to_paid_expenses(request=request,background_tasks=background_tasks,sys_user_id=sys_user_id,ops_expense_operation_id=ops_expense_operation_id,upload_file=upload_file)


@router.post("/submit-to-accountant-payment/expenses")
async def submit_to_accountant_expense_payment(
    request: Request, 
    background_tasks: BackgroundTasks,
    body: dict = Body(...)
):
    accept_language = request.headers.get("accept-language", DEFAULT_LANGUAGE).split(",")[0].strip()
    expense_controller = ExpenseController(accept_language)
    return await expense_controller.submit_to_accountant_expense_payment(request=request,background_tasks=background_tasks,body=body)


 

@router.post("/add/expense-account-accountant")
async def add_expense_account_accountant(
    request: Request,
    body: dict = Body(...)
):
    accept_language = request.headers.get("accept-language", DEFAULT_LANGUAGE).split(",")[0].strip()
    expense_controller = ExpenseController(accept_language)
    return await expense_controller.add_expense_account_accountant(request=request,body=body)
 

@router.get("/fetch/expense-account-accountant")
async def fetch_expense_account_accountant(
    request: Request,
    output_data_type: Optional[OutputDataType] = Query(OutputDataType.DEFAULT, description="Format data for selection"),
    endpoint_call: Optional[bool] = False,
    all_data: Optional[bool] = Query(False, description="Fetch all data"),
    page: Optional[int] = Query(0, description="Page number for pagination"),
    limit: Optional[int] = Query(10, description="Number of items per page")
):
    accept_language = request.headers.get("accept-language", DEFAULT_LANGUAGE).split(",")[0].strip()
    expense_controller = ExpenseController(accept_language)
    return await expense_controller.fetch_expense_account_accountant(request=request,output_data_type=output_data_type,endpoint_call=endpoint_call,all_data=all_data,page=page,limit=limit)
 

@router.get("/fetch/accountant-associated-expense-account")
async def fetch_accountant_linked_expense_account(
    request: Request,
    output_data_type: Optional[OutputDataType] = Query(OutputDataType.DEFAULT, description="Format data for selection"),
    endpoint_call: Optional[bool] = False,
    all_data: Optional[bool] = Query(False, description="Fetch all data"),
    page: Optional[int] = Query(0, description="Page number for pagination"),
    limit: Optional[int] = Query(10, description="Number of items per page")
):
    accept_language = request.headers.get("accept-language", DEFAULT_LANGUAGE).split(",")[0].strip()
    expense_controller = ExpenseController(accept_language)
    return await expense_controller.fetch_accountant_linked_expense_account(request=request,output_data_type=output_data_type,endpoint_call=endpoint_call,all_data=all_data,page=page,limit=limit)
 

@router.post("/add/expense-verificators")
async def add_expense_verificators(
    request: Request,
    body: dict = Body(...)
):
    accept_language = request.headers.get("accept-language", DEFAULT_LANGUAGE).split(",")[0].strip()
    expense_controller = ExpenseController(accept_language)
    return await expense_controller.add_expense_verificators(request=request,body=body)
 

@router.get("/fetch/expense-verificators")
async def fetch_expense_verificators(
    request: Request,
    output_data_type: Optional[OutputDataType] = Query(OutputDataType.DEFAULT, description="Format data for selection"),
    endpoint_call: Optional[bool] = False,
    all_data: Optional[bool] = Query(False, description="Fetch all data"),
    page: Optional[int] = Query(0, description="Page number for pagination"),
    limit: Optional[int] = Query(10, description="Number of items per page")
):
    accept_language = request.headers.get("accept-language", DEFAULT_LANGUAGE).split(",")[0].strip()
    expense_controller = ExpenseController(accept_language)
    return await expense_controller.fetch_expense_verificators(request=request,output_data_type=output_data_type,endpoint_call=endpoint_call,all_data=all_data,page=page,limit=limit)
 

@router.get("/fetch/download-expense-account-histories")
async def download_expense_account_journal(
    request: Request,
    output_data_type: Optional[OutputDataType] = Query(OutputDataType.DEFAULT, description="Format data for selection"),
    endpoint_call: Optional[bool] = False,
):
    accept_language = request.headers.get("accept-language", DEFAULT_LANGUAGE).split(",")[0].strip()
    expense_controller = ExpenseController(accept_language)
    return await expense_controller.download_expense_account_journal(request=request,output_data_type=output_data_type,endpoint_call=endpoint_call)

@router.get("/fetch/download-expense-accounts")
async def download_expense_accounts(
    request: Request,
    output_data_type: Optional[OutputDataType] = Query(OutputDataType.DEFAULT, description="Format data for selection"),
    endpoint_call: Optional[bool] = False,
):
    accept_language = request.headers.get("accept-language", DEFAULT_LANGUAGE).split(",")[0].strip()
    expense_controller = ExpenseController(accept_language)
    return await expense_controller.download_expense_accounts(request=request,output_data_type=output_data_type,endpoint_call=endpoint_call)
 
        
@router.get("/fetch/expense/view")
async def fetch_expenses_views(
    request: Request,
    output_data_type: Optional[OutputDataType] = Query(OutputDataType.DEFAULT, description="Format data for selection"),
    endpoint_call: Optional[bool] = False,
    all_data: Optional[bool] = Query(False, description="Fetch all data"),
    page: Optional[int] = Query(0, description="Page number for pagination"),
    limit: Optional[int] = Query(10, description="Number of items per page")
):
    accept_language = request.headers.get("accept-language", DEFAULT_LANGUAGE).split(",")[0].strip()
    expense_controller = ExpenseController(accept_language)
    return await expense_controller.fetch_expenses_views(request=request,output_data_type=output_data_type,endpoint_call=endpoint_call,all_data=all_data,page=page,limit=limit)
  
@router.get("/fetch/expenses")
async def fetch_expenses(
    request: Request,
    output_data_type: Optional[OutputDataType] = Query(OutputDataType.DEFAULT, description="Format data for selection"),
    endpoint_call: Optional[bool] = False,
    all_data: Optional[bool] = Query(False, description="Fetch all data"),
    page: Optional[int] = Query(0, description="Page number for pagination"),
    limit: Optional[int] = Query(10, description="Number of items per page")
):
    accept_language = request.headers.get("accept-language", DEFAULT_LANGUAGE).split(",")[0].strip()
    expense_controller = ExpenseController(accept_language)
    return await expense_controller.fetch_expenses(request=request,output_data_type=output_data_type,endpoint_call=endpoint_call,all_data=all_data,page=page,limit=limit)
 
 
@router.delete("/delete/expenses")
async def delete_expenses(
    request: Request,
):
    accept_language = request.headers.get("accept-language", DEFAULT_LANGUAGE).split(",")[0].strip()
    expense_controller = ExpenseController(accept_language)
    return await expense_controller.delete_expenses(request=request)
      


@router.post("/upload-attachment")
async def upload_file_attachment(
    request: Request,
    ops_expense_operation_id: str = Form(...),
    ops_expense_attachment_type_id: str = Form(...),
    ops_expense_amount_id: str = Form(...),
    # description: str = Form(...),
    reference: str = Form(...),
    upload_file: UploadFile = File(...),
):
    accept_language = request.headers.get("accept-language", DEFAULT_LANGUAGE).split(",")[0].strip()
    expense_controller = ExpenseController(accept_language)
    return await expense_controller.upload_file_attachment(request=request,ops_expense_operation_id=ops_expense_operation_id,ops_expense_attachment_type_id=ops_expense_attachment_type_id,ops_expense_amount_id=ops_expense_amount_id,reference=reference,upload_file=upload_file)
 

@router.get("/initiate-basic-expense-chain-steps")
async def initiate_basic_expense_chain_steps(
    request: Request,
):
    accept_language = request.headers.get("accept-language", DEFAULT_LANGUAGE).split(",")[0].strip()
    expense_controller = ExpenseController(accept_language)
    return await expense_controller.initiate_basic_expense_chain_steps(request=request)
 
@router.get("/fetch/basic-expense-chain-steps")
async def fetch_basic_expense_chain_steps(
    request: Request,
    output_data_type: Optional[OutputDataType] = Query(OutputDataType.DEFAULT, description="Format data for selection"),
    endpoint_call: Optional[bool] = False,
    all_data: Optional[bool] = Query(False, description="Fetch all data"),
    page: Optional[int] = Query(0, description="Page number for pagination"),
    limit: Optional[int] = Query(10, description="Number of items per page")
):
    accept_language = request.headers.get("accept-language", DEFAULT_LANGUAGE).split(",")[0].strip()
    expense_controller = ExpenseController(accept_language)
    return await expense_controller.fetch_basic_expense_chain_steps(request=request,output_data_type=output_data_type,endpoint_call=endpoint_call,all_data=all_data,page=page,limit=limit)
 