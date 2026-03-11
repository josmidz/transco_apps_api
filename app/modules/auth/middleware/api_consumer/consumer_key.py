from datetime import datetime
import logging
from fastapi import Request, HTTPException
from starlette.middleware.base import BaseHTTPMiddleware
from app.modules.core.models.field_translation_keys import DEFAULT_LANGUAGE
from app.modules.core.models.mapping_keys import CollectionKey
from app.modules.core.services.debug.debug_service import DebugService
from app.modules.core.services.encryption.encryption_service import EncryptionService
from app.modules.core.services.generic.generic_services import GenericService
from app.modules.core.enums.type_enum import OutputDataType
import time


class ConsumerValidationMiddleware(BaseHTTPMiddleware):
    """
    Middleware to validate requests based on the provided API consumer details.
    """

    def __init__(self, app, excluded_routes: list[str] = None):
        super().__init__(app)
        self.excluded_routes = excluded_routes or []
        # Add WebSocket routes to excluded routes (without trailing slash)
        self.excluded_routes.append("/api/v1/websocket/ws")
        self.excluded_routes.append("/api/v1/websocket/pending-notifications")
        self.excluded_routes.append("/api/v1/ng-websocket/ws")

    async def dispatch(self, request: Request, call_next):
        # Skip middleware for excluded routes (check if path starts with any excluded route)
        request_path = request.url.path
        if any(request_path.startswith(route) for route in self.excluded_routes):
            DebugService.app_debug_print(f"ConsumerValidationMiddleware: Skipping validation for WebSocket route: {request_path}", True)
            response = await call_next(request)
            return response


        try:
            # Extract headers
            encrypted_consumer_key = request.headers.get("api-consumer")
            DebugService.app_debug_print(f"\n  encrypted_consumer_key header {encrypted_consumer_key}  \n",False)
            if not encrypted_consumer_key:
                # Get the localized message
                # encrypted_consumer_key = "gAAAAABnl7r_R9bDLubrPdmTHVvNSg847djORk2eOh7-n4hax8Jwc2dofQPhm5Ix_WHgL35ChnyAME6oQ72WXb-ydyClQFOdi97GqEWAYqSKbvi3yLzqNmA="
                # TODO :: RESTORE IF POSSIBLE
                response = await call_next(request)
                # Postprocessing
                return response
            accept_language = request.headers.get("accept-language", DEFAULT_LANGUAGE).split(",")[0].strip()
            generic_service = GenericService(accept_language)
            
            # # Decrypt the consumer key
            consumer_key = EncryptionService.decrypt_data(encrypted_consumer_key)
            DebugService.app_debug_print(f"\n  consumer_key decrypt_data {consumer_key}  \n",False)
            # # Check if the consumer exists in the database
            api_consumer = await generic_service.fetch_one_from_collection(
                collection_key=CollectionKey.REF_API_CONSUMER,
                output_data_type=OutputDataType.DEFAULT.value,
                query={"filter__consumer_key":str(consumer_key).strip()}, 
            )
            DebugService.app_debug_print(f"\n  consumer_key fetch_one_from_collection >> {api_consumer}  \n",False)
            if not api_consumer:
               # Preprocessing
                response = await call_next(request)
                # Postprocessing
                return response
           
            # # Validate the meta field against the User-Agent header if restricted
            
            # TODO: RESTORE THIS USING fetch_one_from_collection
            # if api_consumer.restricted and api_consumer.meta:
            #     regex_pattern = f".*{api_consumer.meta}.*"
            #     match_found = await RefApiConsumerModel.find_one({
            #         "consumer_key": consumer_key,
            #         "meta": {"$regex": regex_pattern, "$options": "i"}
            #     })

            #     if not match_found:
            #         return await call_next(request)
            DebugService.app_debug_print(f"\n\n\n\n request.state.apiConsumer :  {api_consumer} | time : {datetime.now()}  \n",False)
            request.state.apiConsumer = api_consumer
            
            DebugService.app_debug_print(f"\n\n\n\n after request.state.apiConsumer :  {request.state.apiConsumer}  \n",False)
            # Preprocessing
            response = await call_next(request)
            # Postprocessing
            return response
        except HTTPException as http_exception:
            DebugService.app_debug_print(f"\n ERROR api consumer exp {http_exception}  \n",True)
            # Preprocessing
            response = await call_next(request)
            # Postprocessing
            return response
