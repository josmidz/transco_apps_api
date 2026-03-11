"""
SystemCountryService stub.

Provides the system-country helpers that were previously imported from the
(now-removed)  module. Uses GenericService to query CFG_SYSTEM_COUNTRY.
"""
from app.modules.core.models.field_translation_keys import DEFAULT_LANGUAGE
from app.modules.core.enums.type_enum import OutputDataType
from app.modules.core.models.mapping_keys import CollectionKey


class SystemCountryService:
    """Local replacement for the removed  SystemCountryService."""

    def __init__(self, accept_language: str = DEFAULT_LANGUAGE):
        from app.modules.core.services.generic.generic_services import GenericService
        self.generic_service = GenericService(accept_language)
        self.accept_language = accept_language

    async def get_registration_system_country(self):
        """Return all system countries available for registration."""
        return await self.generic_service.fetch_data_from_collection(
            collection_key=CollectionKey.CFG_SYSTEM_COUNTRY,
            all_data=True,
            page=0,
            limit=200,
            output_data_type=OutputDataType.DEFAULT.value,
            accept_language=self.accept_language,
            query={},
        )

    async def get_static_parent_entity_by_flag(self, entity_id: str, flag_type: str):
        """Return a system country by its entity ID."""
        return await self.generic_service.fetch_one_from_collection(
            collection_key=CollectionKey.CFG_SYSTEM_COUNTRY,
            output_data_type=OutputDataType.DEFAULT.value,
            accept_language=self.accept_language,
            query={"filter___id": entity_id},
        )
