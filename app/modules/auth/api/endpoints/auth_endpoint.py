# api/v1/endpoints/auth.py
from typing import Any, Dict, Optional
from app.modules.auth.api.controller.auth_controller import AuthController
from app.modules.core.models.field_translation_keys import DEFAULT_LANGUAGE
from fastapi import APIRouter, Body, Form, Header, Query, Request, BackgroundTasks
from app.modules.auth.schemas.auth_schema import AddTotpRequest, DeviceActivationTokenRequest, DevicePairingRequest, ForceUpdatePasswordRequest, GetPairingDataRequest, LoggedInUserPasswordValidationRequest, LoginRequest, OtpRequest, PasswordInitRequest, PasswordResetRequest, PasswordResetTokenRequest, SetTotpAppPinRequest, SkipTotpSetupRequest, TOtpRequest
from fastapi import  File, UploadFile
router = APIRouter()



@router.post("/ask-info-validation")
async def validate_user_info(request: Request, body: dict = Body(...)):
    accept_language = request.headers.get(
        "accept-language", DEFAULT_LANGUAGE).split(",")[0].strip()
    controller = AuthController(accept_language)
    return await controller.ask_info_validation(request=request, body=body)


@router.post("/submit-info-otp-validation") 
async def verify_user_validation_code(request: Request, body: dict = Body(...)):
    accept_language = request.headers.get(
        "accept-language", DEFAULT_LANGUAGE).split(",")[0].strip()
    controller = AuthController(accept_language)
    return await controller.submit_info_otp_validation(request=request, body=body)



@router.post("/check-username-taken") 
async def check_username_taken(request: Request, body: dict = Body(...)):
    accept_language = request.headers.get(
        "accept-language", DEFAULT_LANGUAGE).split(",")[0].strip()
    controller = AuthController(accept_language)
    return await controller.check_username_taken(request=request, body=body)

@router.get("/init-customer-registration-process")
async def init_customer_registration(
    request: Request,
    background_tasks: BackgroundTasks,
):
    accept_language = request.headers.get("accept-language", DEFAULT_LANGUAGE).split(",")[0].strip()
    controller = AuthController(accept_language)
    return await controller.init_customer_registration(request=request, background_tasks=background_tasks)


@router.post("/login")
async def login(request: Request,payload: LoginRequest, accept_language: str = Header(default=DEFAULT_LANGUAGE)):
    accept_language = request.headers.get("accept-language", DEFAULT_LANGUAGE).split(",")[0].strip()
    auth_controller = AuthController(accept_language)
    return await auth_controller.login(request, payload) 
 

@router.get("/get-specific-otp")
async def get_specific_otp(
    request: Request,
    background_tasks: BackgroundTasks,
    mfa_type: str = Query(..., description="The type of MFA (e.g., email, phone)")
):
    accept_language = request.headers.get("accept-language", DEFAULT_LANGUAGE).split(",")[0].strip()
    auth_controller = AuthController(accept_language)
    return await auth_controller.get_specific_otp(request=request, background_tasks=background_tasks, mfa_type=mfa_type)

    
@router.get("/resend-otp")
async def resend_otp(
    request: Request,
    background_tasks: BackgroundTasks,
    mfa_type: str = Query(..., description="The type of MFA (e.g., email, phone)")
):
    accept_language = request.headers.get("accept-language", DEFAULT_LANGUAGE).split(",")[0].strip()
    auth_controller = AuthController(accept_language)
    return await auth_controller.resend_otp(request=request, background_tasks=background_tasks, mfa_type=mfa_type)
            

@router.get("/initiate-device-activation")
async def initiate_device_activation(
    request: Request,
    background_tasks: BackgroundTasks
):
    accept_language = request.headers.get("accept-language", DEFAULT_LANGUAGE).split(",")[0].strip()
    auth_controller = AuthController(accept_language)
    return await auth_controller.initiate_device_activation(request=request, background_tasks=background_tasks)
            

@router.post("/validate-device-activation")
async def validate_device_activation(
    request: Request, 
    payload:DeviceActivationTokenRequest,
):
    accept_language = request.headers.get("accept-language", DEFAULT_LANGUAGE).split(",")[0].strip()
    auth_controller = AuthController(accept_language)
    return await auth_controller.validate_device_activation(request=request,payload=payload) 
            
 
@router.post("/init-reset-password")
async def send_password_init_email(
    request: Request,
    payload:PasswordInitRequest,
    background_tasks: BackgroundTasks
):
    accept_language = request.headers.get("accept-language", DEFAULT_LANGUAGE).split(",")[0].strip()
    auth_controller = AuthController(accept_language)
    return await auth_controller.send_password_init_email(request=request, payload=payload, background_tasks=background_tasks)
        
 
@router.get("/resend-reset-password-email")
async def resend_reset_password_email(
    request: Request,
    background_tasks: BackgroundTasks
):
    accept_language = request.headers.get("accept-language", DEFAULT_LANGUAGE).split(",")[0].strip()
    auth_controller = AuthController(accept_language)
    return await auth_controller.resend_reset_password_email(request=request, background_tasks=background_tasks)
 
@router.post("/check-reset-password-process-token")
async def check_reset_password_proceess_token(
    request: Request, 
    payload:PasswordResetTokenRequest,
     
):
    accept_language = request.headers.get("accept-language", DEFAULT_LANGUAGE).split(",")[0].strip()
    auth_controller = AuthController(accept_language)
    return await auth_controller.check_reset_password_proceess_token(request=request,payload=payload)    
 
@router.get("/refresh-token")
async def refreshToken(
    request: Request, 
     
):
    accept_language = request.headers.get("accept-language", DEFAULT_LANGUAGE).split(",")[0].strip()
    auth_controller = AuthController(accept_language)
    return await auth_controller.refreshToken(request=request)

# implement bearer/refresh
 
 
@router.post("/refresh")
async def mobRefreshToken(
    request: Request,
    body: dict = Body(...),
):
    accept_language = request.headers.get("accept-language", DEFAULT_LANGUAGE).split(",")[0].strip()
    auth_controller = AuthController(accept_language)
    return await auth_controller.mobRefreshToken(request=request,body=body)

@router.post("/bearer/refresh")
async def bearerRefreshToken(
    request: Request,
    body: dict = Body(...),
):
    accept_language = request.headers.get("accept-language", DEFAULT_LANGUAGE).split(",")[0].strip()
    auth_controller = AuthController(accept_language)
    return await auth_controller.bearerRefreshToken(request=request, body=body)
         
            
@router.post("/verify-totp-validation")
async def verify_totp_validation(request: Request, payload:TOtpRequest, ):
    accept_language = request.headers.get("accept-language", DEFAULT_LANGUAGE).split(",")[0].strip()
    auth_controller = AuthController(accept_language)
    return await auth_controller.verify_totp_validation(request=request,payload=payload)


@router.post("/verify-totp-login") 
async def verify_totp_to_login(request: Request, payload:TOtpRequest, ):
    accept_language = request.headers.get("accept-language", DEFAULT_LANGUAGE).split(",")[0].strip()
    auth_controller = AuthController(accept_language)
    return await auth_controller.verify_totp_to_login(request=request,payload=payload)
   
    
@router.get("/syc-auth-config-update")
async def syc_auth_config_update(request: Request ):
    accept_language = request.headers.get("accept-language", DEFAULT_LANGUAGE).split(",")[0].strip()
    auth_controller = AuthController(accept_language)
    return await auth_controller.syc_auth_config_update(request=request)
            
@router.post("/verify-totp-unlock")
async def verify_totp_to_unlock(request: Request, payload:TOtpRequest, ):
    accept_language = request.headers.get("accept-language", DEFAULT_LANGUAGE).split(",")[0].strip()
    auth_controller = AuthController(accept_language)
    return await auth_controller.verify_totp_to_unlock(request=request,payload=payload)
 
    

@router.post("/upload-signature")
async def upload_user_signature_file(
    request: Request,
    background_tasks: BackgroundTasks,
    upload_file: UploadFile = File(...),
):
    accept_language = request.headers.get("accept-language", DEFAULT_LANGUAGE).split(",")[0].strip()
    auth_controller = AuthController(accept_language)
    return await auth_controller.upload_user_signature_file(request=request, background_tasks=background_tasks, upload_file=upload_file)
 

@router.delete("/delete-signature")
async def delete_user_signature_file(
    request: Request,
):
    accept_language = request.headers.get("accept-language", DEFAULT_LANGUAGE).split(",")[0].strip()
    auth_controller = AuthController(accept_language)
    return await auth_controller.delete_user_signature_file(request=request)  

@router.get("/get-signature")
async def get_user_signature_file(
    request: Request,
):
    accept_language = request.headers.get("accept-language", DEFAULT_LANGUAGE).split(",")[0].strip()
    auth_controller = AuthController(accept_language)
    return await auth_controller.get_user_signature_file(request=request)  
 
@router.get("/syc-auth-config")
async def sycAuthConfig(
    request: Request, 
     
):
    accept_language = request.headers.get("accept-language", DEFAULT_LANGUAGE).split(",")[0].strip()
    auth_controller = AuthController(accept_language)
    return await auth_controller.sycAuthConfig(request=request)  
 
@router.get("/signature-config")
async def get_signature_config(
    request: Request, 
     
):
    accept_language = request.headers.get("accept-language", DEFAULT_LANGUAGE).split(",")[0].strip()
    auth_controller = AuthController(accept_language)
    return await auth_controller.get_signature_config(request=request)
         
@router.post("/validate-otp")
async def post_validate_otp(
    request: Request, 
    payload: OtpRequest,
    mfa_type: str = Query(..., description="The type of MFA (e.g., email, phone)")
):
    accept_language = request.headers.get("accept-language", DEFAULT_LANGUAGE).split(",")[0].strip()
    auth_controller = AuthController(accept_language)
    return await auth_controller.post_validate_otp(request=request,payload=payload,mfa_type=mfa_type)
            
         
@router.post("/totp-validate-otp")
async def post_totp_validate_otp(
    request: Request, 
    payload: OtpRequest,
    mfa_type: str = Query(..., description="The type of MFA (e.g., email, phone)")
):
    accept_language = request.headers.get("accept-language", DEFAULT_LANGUAGE).split(",")[0].strip()
    auth_controller = AuthController(accept_language)
    return await auth_controller.post_totp_validate_otp(request=request,payload=payload,mfa_type=mfa_type)
            
@router.post("/unlock-screen")
async def post_unlock_screen(
    request: Request, 
    payload: TOtpRequest,
    mfa_type: str = Query(..., description="The type of MFA (e.g., email, phone)")
):
    accept_language = request.headers.get("accept-language", DEFAULT_LANGUAGE).split(",")[0].strip()
    auth_controller = AuthController(accept_language)
    return await auth_controller.post_unlock_screen(request=request,payload=payload,mfa_type=mfa_type)
    
@router.post("/reset-password")
async def post_reset_password(
    request: Request, 
    payload: PasswordResetRequest,
     
):
    accept_language = request.headers.get("accept-language", DEFAULT_LANGUAGE).split(",")[0].strip()
    auth_controller = AuthController(accept_language)
    return await auth_controller.post_reset_password(request=request,payload=payload)
 

@router.get("/logout")
async def logout(
    request: Request,
):
    accept_language = request.headers.get("accept-language", DEFAULT_LANGUAGE).split(",")[0].strip()
    auth_controller = AuthController(accept_language)
    return await auth_controller.logout(request=request)

@router.post("/totp-apps/logout")
async def totp_apps_logout(
    request: Request, 
    body: Optional[dict] = Body(default=None,description="The body of the request"),
):
    accept_language = request.headers.get("accept-language", DEFAULT_LANGUAGE).split(",")[0].strip()
    auth_controller = AuthController(accept_language)
    return await auth_controller.totp_apps_logout(request=request, body=body)


@router.post("/complete-device-pairing")
async def complete_device_pairing(
    request: Request,
    payload: DevicePairingRequest,
):
    accept_language = request.headers.get("accept-language", DEFAULT_LANGUAGE).split(",")[0].strip()
    auth_controller = AuthController(accept_language)
    return await auth_controller.complete_device_pairing(request=request, payload=payload)


@router.post("/get-pairing-data")
async def get_pairing_data(
    request: Request,
    payload: GetPairingDataRequest,
):
    accept_language = request.headers.get("accept-language", DEFAULT_LANGUAGE).split(",")[0].strip()
    auth_controller = AuthController(accept_language)
    return await auth_controller.get_pairing_data(request=request, payload=payload)


@router.get("/mobile-pairing-secret")
async def get_mobile_pairing_secret(request: Request):
    accept_language = request.headers.get("accept-language", DEFAULT_LANGUAGE).split(",")[0].strip()
    auth_controller = AuthController(accept_language)
    return await auth_controller.get_mobile_pairing_secret(request=request)


@router.get("/get-user-totps")
async def get_user_totps(request: Request):
    accept_language = request.headers.get("accept-language", DEFAULT_LANGUAGE).split(",")[0].strip()
    auth_controller = AuthController(accept_language)
    return await auth_controller.get_user_totps(request=request)


@router.post("/add-scanned-totp")
async def add_scanned_totp(
    request: Request,
    payload: AddTotpRequest,
):
    accept_language = request.headers.get("accept-language", DEFAULT_LANGUAGE).split(",")[0].strip()
    auth_controller = AuthController(accept_language)
    return await auth_controller.add_scanned_totp(request=request, payload=payload)


@router.post("/set-totp-app-pin")
async def set_totp_app_pin(
    request: Request,
    payload: SetTotpAppPinRequest,
):
    accept_language = request.headers.get("accept-language", DEFAULT_LANGUAGE).split(",")[0].strip()
    auth_controller = AuthController(accept_language)
    return await auth_controller.set_totp_app_pin(request=request, payload=payload)


@router.post("/skip-totp-setup")
async def skip_totp_setup(
    request: Request,
    payload: SkipTotpSetupRequest,
):
    """Skip TOTP setup for a user-chosen duration."""
    accept_language = request.headers.get("accept-language", DEFAULT_LANGUAGE).split(",")[0].strip()
    auth_controller = AuthController(accept_language)
    return await auth_controller.skip_totp_setup(request=request, payload=payload)


@router.post("/force-update-password")
async def force_update_password(
    request: Request,
    payload: ForceUpdatePasswordRequest,
):
    """Force update password during post-login setup flow."""
    accept_language = request.headers.get("accept-language", DEFAULT_LANGUAGE).split(",")[0].strip()
    auth_controller = AuthController(accept_language)
    return await auth_controller.force_update_password(request=request, payload=payload)
