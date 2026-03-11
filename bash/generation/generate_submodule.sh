#!/bin/bash

# Script to generate dynamic sub-module structure in modules folder
# Usage: ./generate_submodule.sh <sub-module-name>
# Example: ./generate_submodule.sh my_new_module

set -e  # Exit on error

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored messages
print_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Function to convert snake_case to PascalCase
to_pascal_case() {
    echo "$1" | awk -F_ '{for(i=1;i<=NF;i++){$i=toupper(substr($i,1,1)) tolower(substr($i,2))}}1' OFS=""
}

# Function to convert snake_case to Title Case with spaces
to_title_case() {
    echo "$1" | sed 's/_/ /g' | awk '{for(i=1;i<=NF;i++) $i=toupper(substr($i,1,1)) tolower(substr($i,2))}1'
}

# Function to convert snake_case to UPPERCASE (for constants)
to_upper_case() {
    echo "$1" | tr '[:lower:]' '[:upper:]'
}

# Check if module name is provided
if [ -z "$1" ]; then
    print_error "Module name is required!"
    echo "Usage: $0 <sub-module-name>"
    echo "Example: $0 my_new_module"
    exit 1
fi

MODULE_NAME="$1"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
MODULES_DIR="$(cd "$SCRIPT_DIR/../../app/modules" && pwd)"
MODULE_PATH="$MODULES_DIR/$MODULE_NAME"

# Validate module name (only lowercase, numbers, and underscores)
if ! [[ "$MODULE_NAME" =~ ^[a-z0-9_]+$ ]]; then
    print_error "Invalid module name! Use only lowercase letters, numbers, and underscores."
    exit 1
fi

# Check if module already exists
if [ -d "$MODULE_PATH" ]; then
    print_error "Module '$MODULE_NAME' already exists at $MODULE_PATH"
    exit 1
fi

# Generate PascalCase, Title Case, and UPPERCASE names
PASCAL_CASE_NAME=$(to_pascal_case "$MODULE_NAME")
TITLE_CASE_NAME=$(to_title_case "$MODULE_NAME")
UPPER_CASE_NAME=$(to_upper_case "$PASCAL_CASE_NAME")

print_info "Creating sub-module structure for: $MODULE_NAME"
print_info "Target directory: $MODULE_PATH"

# Create main module directory
mkdir -p "$MODULE_PATH"
print_success "Created main module directory"

# Create directory structure
DIRECTORIES=(
    "api/controller"
    "api/endpoints"
    "constants"
    "enums"
    "migrations"
    "models"
    "schemas"
    "services"
    "types"
    "utils"
    "seeds/apps"
    "seeds/rbac_title"
)

print_info "Creating directory structure..."
for dir in "${DIRECTORIES[@]}"; do
    mkdir -p "$MODULE_PATH/$dir"
    print_success "  ✓ Created $dir/"
done

# Function to create __init__.py files
create_init_file() {
    local file_path="$1"
    touch "$file_path"
    print_success "  ✓ Created $(basename $(dirname $file_path))/__init__.py"
}

# Create all __init__.py files
print_info "Creating __init__.py files..."
create_init_file "$MODULE_PATH/__init__.py"
create_init_file "$MODULE_PATH/api/__init__.py"
create_init_file "$MODULE_PATH/api/controller/__init__.py"
create_init_file "$MODULE_PATH/api/endpoints/__init__.py"
create_init_file "$MODULE_PATH/constants/__init__.py"
create_init_file "$MODULE_PATH/enums/__init__.py"
create_init_file "$MODULE_PATH/migrations/__init__.py"
create_init_file "$MODULE_PATH/models/__init__.py"
create_init_file "$MODULE_PATH/schemas/__init__.py"
create_init_file "$MODULE_PATH/services/__init__.py"
create_init_file "$MODULE_PATH/types/__init__.py"
create_init_file "$MODULE_PATH/utils/__init__.py"
create_init_file "$MODULE_PATH/seeds/__init__.py"
create_init_file "$MODULE_PATH/seeds/apps/__init__.py"
create_init_file "$MODULE_PATH/seeds/rbac_title/__init__.py"

# Create controller file
print_info "Creating controller file..."
CONTROLLER_FILE="$MODULE_PATH/api/controller/${MODULE_NAME}_controller.py"
cat > "$CONTROLLER_FILE" << EOF
"""
${MODULE_NAME} Controller
This module contains the controller logic for ${MODULE_NAME}.
"""

from typing import Any, Dict, List, Optional
from fastapi import HTTPException, status


class ${PASCAL_CASE_NAME}Controller:
    """
    Controller for ${MODULE_NAME} operations.
    """

    def __init__(self):
        """Initialize the controller."""
        pass

    async def get_all(self, skip: int = 0, limit: int = 100) -> List[Dict[str, Any]]:
        """
        Get all ${MODULE_NAME} items.
        
        Args:
            skip: Number of items to skip
            limit: Maximum number of items to return
            
        Returns:
            List of ${MODULE_NAME} items
        """
        # TODO: Implement logic
        return []

    async def get_by_id(self, item_id: str) -> Dict[str, Any]:
        """
        Get a ${MODULE_NAME} item by ID.
        
        Args:
            item_id: The ID of the item
            
        Returns:
            The ${MODULE_NAME} item
            
        Raises:
            HTTPException: If item not found
        """
        # TODO: Implement logic
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"${MODULE_NAME} item not found"
        )

    async def create(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create a new ${MODULE_NAME} item.
        
        Args:
            data: The data for the new item
            
        Returns:
            The created ${MODULE_NAME} item
        """
        # TODO: Implement logic
        return data

    async def update(self, item_id: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Update a ${MODULE_NAME} item.
        
        Args:
            item_id: The ID of the item to update
            data: The updated data
            
        Returns:
            The updated ${MODULE_NAME} item
        """
        # TODO: Implement logic
        return data

    async def delete(self, item_id: str) -> bool:
        """
        Delete a ${MODULE_NAME} item.
        
        Args:
            item_id: The ID of the item to delete
            
        Returns:
            True if deleted successfully
        """
        # TODO: Implement logic
        return True
EOF
print_success "  ✓ Created ${MODULE_NAME}_controller.py"

# Create endpoints file
print_info "Creating endpoints file..."
ENDPOINTS_FILE="$MODULE_PATH/api/endpoints/${MODULE_NAME}_endpoints.py"
cat > "$ENDPOINTS_FILE" << EOF
"""
${MODULE_NAME} API Endpoints
This module defines the API routes for ${MODULE_NAME}.
"""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from typing import Any, Dict, List, Optional

from app.modules.${MODULE_NAME}.api.controller.${MODULE_NAME}_controller import ${PASCAL_CASE_NAME}Controller


router = APIRouter(
    prefix="/${MODULE_NAME}",
    tags=["${MODULE_NAME}"]
)

# Initialize controller
controller = ${PASCAL_CASE_NAME}Controller()


@router.get("/", response_model=List[Dict[str, Any]])
async def get_all_items(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000)
):
    """
    Get all ${MODULE_NAME} items.
    """
    return await controller.get_all(skip=skip, limit=limit)


@router.get("/{item_id}", response_model=Dict[str, Any])
async def get_item_by_id(item_id: str):
    """
    Get a ${MODULE_NAME} item by ID.
    """
    return await controller.get_by_id(item_id)


@router.post("/", response_model=Dict[str, Any], status_code=status.HTTP_201_CREATED)
async def create_item(data: Dict[str, Any]):
    """
    Create a new ${MODULE_NAME} item.
    """
    return await controller.create(data)


@router.put("/{item_id}", response_model=Dict[str, Any])
async def update_item(item_id: str, data: Dict[str, Any]):
    """
    Update a ${MODULE_NAME} item.
    """
    return await controller.update(item_id, data)


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_item(item_id: str):
    """
    Delete a ${MODULE_NAME} item.
    """
    await controller.delete(item_id)
    return None
EOF
print_success "  ✓ Created ${MODULE_NAME}_endpoints.py"

# Create constants file
print_info "Creating constants file..."
CONSTANTS_FILE="$MODULE_PATH/constants/${MODULE_NAME}_constant.py"
cat > "$CONSTANTS_FILE" << 'EOF'
"""
${MODULE_NAME} Constants
This module contains constants for ${MODULE_NAME}.
"""

# Collection names
COLLECTION_NAME = "${MODULE_NAME}"

# Status constants
STATUS_ACTIVE = "active"
STATUS_INACTIVE = "inactive"
STATUS_PENDING = "pending"

# Default values
DEFAULT_PAGE_SIZE = 20
DEFAULT_MAX_ITEMS = 1000

# Error messages
ERROR_NOT_FOUND = "${MODULE_NAME} not found"
ERROR_ALREADY_EXISTS = "${MODULE_NAME} already exists"
ERROR_INVALID_DATA = "Invalid ${MODULE_NAME} data"

# Success messages
SUCCESS_CREATED = "${MODULE_NAME} created successfully"
SUCCESS_UPDATED = "${MODULE_NAME} updated successfully"
SUCCESS_DELETED = "${MODULE_NAME} deleted successfully"
EOF
print_success "  ✓ Created ${MODULE_NAME}_constant.py"

# Create enums file
print_info "Creating enums file..."
ENUMS_FILE="$MODULE_PATH/enums/${MODULE_NAME}_enum.py"
cat > "$ENUMS_FILE" << EOF
"""
${MODULE_NAME} Enums
This module contains enumerations for ${MODULE_NAME}.
"""

from enum import Enum


class ${PASCAL_CASE_NAME}Status(str, Enum):
    """Status enumeration for ${MODULE_NAME}."""
    ACTIVE = "active"
    INACTIVE = "inactive"
    PENDING = "pending"
    ARCHIVED = "archived"


class ${PASCAL_CASE_NAME}Type(str, Enum):
    """Type enumeration for ${MODULE_NAME}."""
    TYPE_A = "type_a"
    TYPE_B = "type_b"
    TYPE_C = "type_c"


class ${PASCAL_CASE_NAME}Priority(str, Enum):
    """Priority enumeration for ${MODULE_NAME}."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"
EOF
print_success "  ✓ Created ${MODULE_NAME}_enum.py"

# Create model file
print_info "Creating model file..."
MODEL_FILE="$MODULE_PATH/models/${MODULE_NAME}_model.py"
cat > "$MODEL_FILE" << EOF
"""
${MODULE_NAME} Models
This module contains database models for ${MODULE_NAME}.
"""

from datetime import datetime
from typing import Optional
from beanie import Document, Indexed
from pydantic import Field


class ${PASCAL_CASE_NAME}(Document):
    """
    ${MODULE_NAME} database model.
    """

    # Fields
    name: Indexed(str)
    description: Optional[str] = None
    status: str = "active"
    is_active: bool = True

    # Timestamps
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    created_by: Optional[str] = None
    updated_by: Optional[str] = None

    class Settings:
        name = "${MODULE_NAME}"
        indexes = [
            "name",
            "status",
            "created_at",
        ]

    class Config:
        json_schema_extra = {
            "example": {
                "name": "Example ${MODULE_NAME}",
                "description": "This is an example ${MODULE_NAME}",
                "status": "active",
                "is_active": True
            }
        }
EOF
print_success "  ✓ Created ${MODULE_NAME}_model.py"

# Create schema file
print_info "Creating schema file..."
SCHEMA_FILE="$MODULE_PATH/schemas/${MODULE_NAME}_schema.py"
cat > "$SCHEMA_FILE" << EOF
"""
${MODULE_NAME} Schemas
This module contains Pydantic schemas for ${MODULE_NAME}.
"""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict


class ${PASCAL_CASE_NAME}Base(BaseModel):
    """Base schema for ${MODULE_NAME}."""
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = Field(None, max_length=1000)
    status: str = Field(default="active")
    is_active: bool = Field(default=True)


class ${PASCAL_CASE_NAME}Create(${PASCAL_CASE_NAME}Base):
    """Schema for creating a ${MODULE_NAME}."""
    pass


class ${PASCAL_CASE_NAME}Update(BaseModel):
    """Schema for updating a ${MODULE_NAME}."""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = Field(None, max_length=1000)
    status: Optional[str] = None
    is_active: Optional[bool] = None


class ${PASCAL_CASE_NAME}Response(${PASCAL_CASE_NAME}Base):
    """Schema for ${MODULE_NAME} response."""
    id: str = Field(..., alias="_id")
    created_at: datetime
    updated_at: datetime
    created_by: Optional[str] = None
    updated_by: Optional[str] = None

    model_config = ConfigDict(
        populate_by_name=True,
        json_schema_extra={
            "example": {
                "_id": "507f1f77bcf86cd799439011",
                "name": "Example ${MODULE_NAME}",
                "description": "This is an example",
                "status": "active",
                "is_active": True,
                "created_at": "2024-01-01T00:00:00",
                "updated_at": "2024-01-01T00:00:00"
            }
        }
    )


class ${PASCAL_CASE_NAME}List(BaseModel):
    """Schema for ${MODULE_NAME} list response."""
    items: list[${PASCAL_CASE_NAME}Response]
    total: int
    page: int
    page_size: int
EOF
print_success "  ✓ Created ${MODULE_NAME}_schema.py"

# Create service file
print_info "Creating service file..."
SERVICE_FILE="$MODULE_PATH/services/${MODULE_NAME}_service.py"
cat > "$SERVICE_FILE" << EOF
"""
${MODULE_NAME} Service
This module contains business logic for ${MODULE_NAME}.
"""

from typing import Any, Dict, List, Optional
from datetime import datetime
from bson import ObjectId

from app.modules.${MODULE_NAME}.models.${MODULE_NAME}_model import ${PASCAL_CASE_NAME}
from app.modules.${MODULE_NAME}.schemas.${MODULE_NAME}_schema import (
    ${PASCAL_CASE_NAME}Create,
    ${PASCAL_CASE_NAME}Update,
    ${PASCAL_CASE_NAME}Response
)


class ${PASCAL_CASE_NAME}Service:
    """
    Service class for ${MODULE_NAME} business logic.
    """

    @staticmethod
    async def get_all(
        skip: int = 0,
        limit: int = 100,
        filters: Optional[Dict[str, Any]] = None
    ) -> List[${PASCAL_CASE_NAME}]:
        """
        Get all ${MODULE_NAME} items with optional filters.

        Args:
            skip: Number of items to skip
            limit: Maximum number of items to return
            filters: Optional filters to apply

        Returns:
            List of ${MODULE_NAME} items
        """
        query = filters or {}
        items = await ${PASCAL_CASE_NAME}.find(query).skip(skip).limit(limit).to_list()
        return items

    @staticmethod
    async def get_by_id(item_id: str) -> Optional[${PASCAL_CASE_NAME}]:
        """
        Get a ${MODULE_NAME} item by ID.

        Args:
            item_id: The ID of the item

        Returns:
            The ${MODULE_NAME} item or None if not found
        """
        if not ObjectId.is_valid(item_id):
            return None
        return await ${PASCAL_CASE_NAME}.get(item_id)

    @staticmethod
    async def create(data: ${PASCAL_CASE_NAME}Create, user_id: Optional[str] = None) -> ${PASCAL_CASE_NAME}:
        """
        Create a new ${MODULE_NAME} item.

        Args:
            data: The data for the new item
            user_id: The ID of the user creating the item

        Returns:
            The created ${MODULE_NAME} item
        """
        item_dict = data.model_dump()
        item_dict["created_by"] = user_id
        item_dict["updated_by"] = user_id
        item_dict["created_at"] = datetime.utcnow()
        item_dict["updated_at"] = datetime.utcnow()

        item = ${PASCAL_CASE_NAME}(**item_dict)
        await item.insert()
        return item

    @staticmethod
    async def update(
        item_id: str,
        data: ${PASCAL_CASE_NAME}Update,
        user_id: Optional[str] = None
    ) -> Optional[${PASCAL_CASE_NAME}]:
        """
        Update a ${MODULE_NAME} item.

        Args:
            item_id: The ID of the item to update
            data: The updated data
            user_id: The ID of the user updating the item

        Returns:
            The updated ${MODULE_NAME} item or None if not found
        """
        item = await ${PASCAL_CASE_NAME}Service.get_by_id(item_id)
        if not item:
            return None

        update_data = data.model_dump(exclude_unset=True)
        update_data["updated_by"] = user_id
        update_data["updated_at"] = datetime.utcnow()

        await item.set(update_data)
        return item

    @staticmethod
    async def delete(item_id: str) -> bool:
        """
        Delete a ${MODULE_NAME} item.

        Args:
            item_id: The ID of the item to delete

        Returns:
            True if deleted successfully, False otherwise
        """
        item = await ${PASCAL_CASE_NAME}Service.get_by_id(item_id)
        if not item:
            return False

        await item.delete()
        return True

    @staticmethod
    async def count(filters: Optional[Dict[str, Any]] = None) -> int:
        """
        Count ${MODULE_NAME} items with optional filters.

        Args:
            filters: Optional filters to apply

        Returns:
            Count of items
        """
        query = filters or {}
        return await ${PASCAL_CASE_NAME}.find(query).count()
EOF
print_success "  ✓ Created ${MODULE_NAME}_service.py"

# Create types file
print_info "Creating types file..."
TYPES_FILE="$MODULE_PATH/types/${MODULE_NAME}_type.py"
cat > "$TYPES_FILE" << EOF
"""
${MODULE_NAME} Types
This module contains type definitions for ${MODULE_NAME}.
"""

from typing import TypedDict, Optional, List
from datetime import datetime


class ${PASCAL_CASE_NAME}Dict(TypedDict, total=False):
    """Type definition for ${MODULE_NAME} dictionary."""
    id: str
    name: str
    description: Optional[str]
    status: str
    is_active: bool
    created_at: datetime
    updated_at: datetime
    created_by: Optional[str]
    updated_by: Optional[str]


class ${PASCAL_CASE_NAME}FilterDict(TypedDict, total=False):
    """Type definition for ${MODULE_NAME} filter dictionary."""
    name: Optional[str]
    status: Optional[str]
    is_active: Optional[bool]
    created_by: Optional[str]


class ${PASCAL_CASE_NAME}QueryParams(TypedDict, total=False):
    """Type definition for ${MODULE_NAME} query parameters."""
    skip: int
    limit: int
    sort_by: Optional[str]
    sort_order: Optional[str]
    filters: Optional[${PASCAL_CASE_NAME}FilterDict]
EOF
print_success "  ✓ Created ${MODULE_NAME}_type.py"

# Create utils file
print_info "Creating utils file..."
UTILS_FILE="$MODULE_PATH/utils/${MODULE_NAME}_utils.py"
cat > "$UTILS_FILE" << EOF
"""
${MODULE_NAME} Utilities
This module contains utility functions for ${MODULE_NAME}.
"""

from typing import Any, Dict, Optional
from datetime import datetime
import re


def validate_${MODULE_NAME}_name(name: str) -> bool:
    """
    Validate ${MODULE_NAME} name.

    Args:
        name: The name to validate

    Returns:
        True if valid, False otherwise
    """
    if not name or len(name) < 1 or len(name) > 255:
        return False
    return True


def sanitize_${MODULE_NAME}_data(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Sanitize ${MODULE_NAME} data.

    Args:
        data: The data to sanitize

    Returns:
        Sanitized data
    """
    sanitized = {}
    for key, value in data.items():
        if isinstance(value, str):
            sanitized[key] = value.strip()
        else:
            sanitized[key] = value
    return sanitized


def format_${MODULE_NAME}_response(item: Dict[str, Any]) -> Dict[str, Any]:
    """
    Format ${MODULE_NAME} response.

    Args:
        item: The item to format

    Returns:
        Formatted item
    """
    if "_id" in item:
        item["id"] = str(item["_id"])
    return item


def generate_${MODULE_NAME}_slug(name: str) -> str:
    """
    Generate a slug from ${MODULE_NAME} name.

    Args:
        name: The name to convert to slug

    Returns:
        Slug string
    """
    slug = name.lower()
    slug = re.sub(r'[^a-z0-9]+', '-', slug)
    slug = slug.strip('-')
    return slug


def calculate_${MODULE_NAME}_stats(items: list) -> Dict[str, Any]:
    """
    Calculate statistics for ${MODULE_NAME} items.

    Args:
        items: List of items

    Returns:
        Statistics dictionary
    """
    total = len(items)
    active = sum(1 for item in items if item.get("is_active", False))
    inactive = total - active

    return {
        "total": total,
        "active": active,
        "inactive": inactive,
        "active_percentage": (active / total * 100) if total > 0 else 0
    }
EOF
print_success "  ✓ Created ${MODULE_NAME}_utils.py"

# Create app seed file
print_info "Creating app seed file..."
APP_SEED_FILE="$MODULE_PATH/seeds/apps/${MODULE_NAME}_app_seed.py"
cat > "$APP_SEED_FILE" << EOF
"""
${MODULE_NAME} Application Seed Data
This module contains seed data for ${MODULE_NAME} application configuration.
"""

from typing import Dict, Any, List


def get_${MODULE_NAME}_app_seed() -> Dict[str, Any]:
    """
    Get ${MODULE_NAME} application seed data.

    Returns:
        Application configuration dictionary
    """
    return {
        "name": "${TITLE_CASE_NAME}",
        "code": "${MODULE_NAME}",
        "description": "${TITLE_CASE_NAME} management module",
        "icon": "folder",
        "is_active": True,
        "order": 100,
        "path": "/${MODULE_NAME}",
        "component": "${MODULE_NAME}",
        "is_menu": True,
        "is_visible": True,
        "permissions": [
            "view_${MODULE_NAME}",
            "create_${MODULE_NAME}",
            "update_${MODULE_NAME}",
            "delete_${MODULE_NAME}"
        ]
    }


def get_${MODULE_NAME}_sub_menus() -> List[Dict[str, Any]]:
    """
    Get ${MODULE_NAME} sub-menu configurations.

    Returns:
        List of sub-menu configurations
    """
    return [
        {
            "name": "${TITLE_CASE_NAME} List",
            "code": "${MODULE_NAME}_list",
            "description": "View and manage ${MODULE_NAME} items",
            "icon": "list",
            "path": "/${MODULE_NAME}/list",
            "component": "${MODULE_NAME}List",
            "order": 1,
            "is_active": True,
            "permissions": ["view_${MODULE_NAME}"]
        },
        {
            "name": "Create ${TITLE_CASE_NAME}",
            "code": "${MODULE_NAME}_create",
            "description": "Create new ${MODULE_NAME} item",
            "icon": "plus",
            "path": "/${MODULE_NAME}/create",
            "component": "${MODULE_NAME}Create",
            "order": 2,
            "is_active": True,
            "permissions": ["create_${MODULE_NAME}"]
        },
        {
            "name": "${TITLE_CASE_NAME} Settings",
            "code": "${MODULE_NAME}_settings",
            "description": "Configure ${MODULE_NAME} settings",
            "icon": "settings",
            "path": "/${MODULE_NAME}/settings",
            "component": "${MODULE_NAME}Settings",
            "order": 3,
            "is_active": True,
            "permissions": ["update_${MODULE_NAME}"]
        }
    ]


def get_${MODULE_NAME}_rbac_actions() -> List[Dict[str, Any]]:
    """
    Get ${MODULE_NAME} RBAC actions.

    Returns:
        List of RBAC action configurations
    """
    return [
        {
            "name": "View ${TITLE_CASE_NAME}",
            "code": "view_${MODULE_NAME}",
            "description": "Permission to view ${MODULE_NAME} items",
            "is_active": True
        },
        {
            "name": "Create ${TITLE_CASE_NAME}",
            "code": "create_${MODULE_NAME}",
            "description": "Permission to create ${MODULE_NAME} items",
            "is_active": True
        },
        {
            "name": "Update ${TITLE_CASE_NAME}",
            "code": "update_${MODULE_NAME}",
            "description": "Permission to update ${MODULE_NAME} items",
            "is_active": True
        },
        {
            "name": "Delete ${TITLE_CASE_NAME}",
            "code": "delete_${MODULE_NAME}",
            "description": "Permission to delete ${MODULE_NAME} items",
            "is_active": True
        }
    ]
EOF
print_success "  ✓ Created ${MODULE_NAME}_app_seed.py"

# Create RBAC title seed file
print_info "Creating RBAC title seed file..."
RBAC_SEED_FILE="$MODULE_PATH/seeds/rbac_title/${MODULE_NAME}_rbac_seed.py"
cat > "$RBAC_SEED_FILE" << EOF
"""
${MODULE_NAME} RBAC Title Seeds
This module contains RBAC permission configurations for ${MODULE_NAME}.
"""

from app.modules.auth.enums.common import ERbacActionFlag
from app.modules.core.enums.api_consumers import EApiConsumerFlag
from app.modules.core.enums.profiles_enum import ESysProfilSuperUserRoleFlag, ESysProfileFlag


${UPPER_CASE_NAME}_PERMISSION_RBAC_TITLE_DB = [
    {
        'flag': "${MODULE_NAME}_loading",
        "label": "Loading ${MODULE_NAME} items",
        "core_seeds": {
            "restricted_profil_list": [
                {
                    "flag": ESysProfileFlag.SYSTEM_PROFIL.value,
                    "is_link_activated": True,
                    "is_link_hidden": False,
                    "is_link_locked": False,
                    "is_link_deleted": False,
                },
                {
                    "flag": ESysProfileFlag.TEST_SYS_PROFIL.value,
                    "is_link_activated": True,
                    "is_link_hidden": False,
                    "is_link_locked": False,
                    "is_link_deleted": False,
                },
            ],
            "restricted_api_consumer_list": [
               {
                    "flag": EApiConsumerFlag.ANGULAR_TRANSCO_APPS_SAAS_WEB_APP.value,
                    "is_link_activated": True,
                    "is_link_hidden": False,
                    "is_link_locked": False,
                    "is_link_deleted": False,
                }
            ],
            "rbac_roles_list": [
                {
                    "flag": ESysProfilSuperUserRoleFlag.SYSTEM_PROFIL_SUPER_ADMIN,
                    "is_link_activated": True,
                    "is_link_hidden": False,
                    "is_link_locked": False,
                    "is_link_deleted": False,
                },
                {
                    "flag": ESysProfilSuperUserRoleFlag.TEST_PROFIL_SUPER_ADMIN,
                    "is_link_activated": True,
                    "is_link_hidden": False,
                    "is_link_locked": False,
                    "is_link_deleted": False,
                },
            ],
            "sys_apps_list": [
                {
                    "flag": "apps_${MODULE_NAME}",
                    "is_link_activated": True,
                    "is_link_hidden": False,
                    "is_link_locked": False,
                    "is_link_deleted": False,
                }
            ],
            "sys_menus_list": [],
            "rbac_standalone_actions_obj": {
                "action_to_menus": [],
                "action_to_apps": []
            },
            "rbac_custom_actions_obj": {
                "action_to_menus": [],
                "action_to_apps": []
            },
            "rbac_collection_meta_data_obj": {
                "collection_meta_data_to_apps": {
                    "fetch_url": [
                        {
                            "hard_code_flag": "main",
                            "rbac_endpoint": "/api/v1/${MODULE_NAME}/fetch",
                            "is_sudo_action": False,
                            "is_sudo_group_action": False,
                            "app_flag": "apps_${MODULE_NAME}",
                            "is_parent_field_name": False,
                            "is_link_deleted": False,
                        },
                    ],
                    "fetch_one_info_url": [
                        {
                            "hard_code_flag": "main",
                            "rbac_endpoint": "/api/v1/${MODULE_NAME}/fetch/one",
                            "is_sudo_action": False,
                            "is_sudo_group_action": False,
                            "app_flag": "apps_${MODULE_NAME}",
                            "is_parent_field_name": False,
                            "is_link_deleted": False,
                        },
                    ],
                },
            }
        }
    },
    {
        'flag': "${MODULE_NAME}_creation",
        "label": "Creation of ${MODULE_NAME} item",
        "core_seeds": {
            "restricted_profil_list": [
                {
                    "flag": ESysProfileFlag.SYSTEM_PROFIL.value,
                    "is_link_activated": True,
                    "is_link_hidden": False,
                    "is_link_locked": False,
                    "is_link_deleted": False,
                },
                {
                    "flag": ESysProfileFlag.TEST_SYS_PROFIL.value,
                    "is_link_activated": True,
                    "is_link_hidden": False,
                    "is_link_locked": False,
                    "is_link_deleted": False,
                },
            ],
            "restricted_api_consumer_list": [
               {
                    "flag": EApiConsumerFlag.ANGULAR_TRANSCO_APPS_SAAS_WEB_APP.value,
                    "is_link_activated": True,
                    "is_link_hidden": False,
                    "is_link_locked": False,
                    "is_link_deleted": False,
                }
            ],
            "rbac_roles_list": [
                {
                    "flag": ESysProfilSuperUserRoleFlag.SYSTEM_PROFIL_SUPER_ADMIN,
                    "is_link_activated": True,
                    "is_link_hidden": False,
                    "is_link_locked": False,
                    "is_link_deleted": False,
                },
EOF
cat >> "$RBAC_SEED_FILE" << EOF
                {
                    "flag": ESysProfilSuperUserRoleFlag.TEST_PROFIL_SUPER_ADMIN,
                    "is_link_activated": True,
                    "is_link_hidden": False,
                    "is_link_locked": False,
                    "is_link_deleted": False,
                },
            ],
            "sys_apps_list": [
                {
                    "flag": "apps_${MODULE_NAME}",
                    "is_link_activated": True,
                    "is_link_hidden": False,
                    "is_link_locked": False,
                    "is_link_deleted": False,
                }
            ],
            "sys_menus_list": [],
            "rbac_standalone_actions_obj": {
                "action_to_menus": [],
                "action_to_apps": [
                    {
                        "app_flag": "apps_${MODULE_NAME}",
                        "action_flag": ERbacActionFlag.TABLE_ACTION_ADD.value,
                        "action_is_standalone": True,
                        "action_hard_code_flag": 'creation_action_flag',
                        "action_label": 'Create'
                    },
                ]
            },
            "rbac_custom_actions_obj": {
                "action_to_menus": [],
                "action_to_apps": []
            },
            "rbac_collection_meta_data_obj": {
                "collection_meta_data_to_apps": {
                    "create_processing_url": [
                        {
                            "hard_code_flag": "main",
                            "rbac_endpoint": "/api/v1/${MODULE_NAME}/create",
                            "is_sudo_action": False,
                            "is_sudo_group_action": False,
                            "app_flag": "apps_${MODULE_NAME}",
                            "is_parent_field_name": False,
                            "is_link_deleted": False,
                        },
                    ],
                    "create_head_process_url": [
                        {
                            "hard_code_flag": "main",
                            "rbac_endpoint": "/api/v1/${MODULE_NAME}/head",
                            "is_sudo_action": False,
                            "is_sudo_group_action": False,
                            "app_flag": "apps_${MODULE_NAME}",
                            "is_parent_field_name": False,
                            "is_link_deleted": False,
                        },
                    ],
                }
            }
        }
    },
    {
        'flag': "${MODULE_NAME}_update",
        "label": "Update of ${MODULE_NAME} item",
        "core_seeds": {
            "restricted_profil_list": [
                {
                    "flag": ESysProfileFlag.SYSTEM_PROFIL.value,
                    "is_link_activated": True,
                    "is_link_hidden": False,
                    "is_link_locked": False,
                    "is_link_deleted": False,
                },
                {
                    "flag": ESysProfileFlag.TEST_SYS_PROFIL.value,
                    "is_link_activated": True,
                    "is_link_hidden": False,
                    "is_link_locked": False,
                    "is_link_deleted": False,
                },
            ],
            "restricted_api_consumer_list": [
               {
                    "flag": EApiConsumerFlag.ANGULAR_TRANSCO_APPS_SAAS_WEB_APP.value,
                    "is_link_activated": True,
                    "is_link_hidden": False,
                    "is_link_locked": False,
                    "is_link_deleted": False,
                }
            ],
            "rbac_roles_list": [
                {
                    "flag": ESysProfilSuperUserRoleFlag.SYSTEM_PROFIL_SUPER_ADMIN,
                    "is_link_activated": True,
                    "is_link_hidden": False,
                    "is_link_locked": False,
                    "is_link_deleted": False,
                },
                {
                    "flag": ESysProfilSuperUserRoleFlag.TEST_PROFIL_SUPER_ADMIN,
                    "is_link_activated": True,
                    "is_link_hidden": False,
                    "is_link_locked": False,
                    "is_link_deleted": False,
                },
            ],
            "sys_apps_list": [
                {
                    "flag": "apps_${MODULE_NAME}",
                    "is_link_activated": True,
                    "is_link_hidden": False,
                    "is_link_locked": False,
                    "is_link_deleted": False,
                }
            ],
            "sys_menus_list": [],
            "rbac_standalone_actions_obj": {
                "action_to_menus": [],
                "action_to_apps": [
                    {
                        "app_flag": "apps_${MODULE_NAME}",
                        "action_flag": ERbacActionFlag.TABLE_ACTION_UPDATE.value,
                        "action_is_standalone": True,
                        "action_hard_code_flag": 'table_action_update_flag',
                        "action_label": 'Update'
                    }
                ]
            },
            "rbac_custom_actions_obj": {
                "action_to_menus": [],
                "action_to_apps": []
            },
            "rbac_collection_meta_data_obj": {
                "collection_meta_data_to_apps": {
                    "update_processing_url": [
                        {
                            "hard_code_flag": "main",
                            "rbac_endpoint": "/api/v1/${MODULE_NAME}/update",
                            "is_sudo_action": False,
                            "is_sudo_group_action": False,
                            "app_flag": "apps_${MODULE_NAME}",
                            "is_parent_field_name": False,
                            "is_link_deleted": False,
                        },
                    ],
                    "update_head_process_url": [
                        {
                            "hard_code_flag": "main",
                            "rbac_endpoint": "/api/v1/${MODULE_NAME}/update-head",
                            "is_sudo_action": False,
                            "is_sudo_group_action": False,
                            "app_flag": "apps_${MODULE_NAME}",
                            "is_parent_field_name": False,
                            "is_link_deleted": False,
                        },
                    ],
                }
            }
        }
    },
    {
        'flag': "${MODULE_NAME}_deletion",
        "label": "Deletion of ${MODULE_NAME} item",
        "core_seeds": {
            "restricted_profil_list": [
                {
                    "flag": ESysProfileFlag.SYSTEM_PROFIL.value,
                    "is_link_activated": True,
                    "is_link_hidden": False,
                    "is_link_locked": False,
                    "is_link_deleted": False,
                },
                {
                    "flag": ESysProfileFlag.TEST_SYS_PROFIL.value,
                    "is_link_activated": True,
                    "is_link_hidden": False,
                    "is_link_locked": False,
                    "is_link_deleted": False,
                },
            ],
            "restricted_api_consumer_list": [
               {
                    "flag": EApiConsumerFlag.ANGULAR_TRANSCO_APPS_SAAS_WEB_APP.value,
                    "is_link_activated": True,
                    "is_link_hidden": False,
                    "is_link_locked": False,
                    "is_link_deleted": False,
                }
            ],
            "rbac_roles_list": [
                {
                    "flag": ESysProfilSuperUserRoleFlag.SYSTEM_PROFIL_SUPER_ADMIN,
                    "is_link_activated": True,
                    "is_link_hidden": False,
                    "is_link_locked": False,
                    "is_link_deleted": False,
                },
                {
                    "flag": ESysProfilSuperUserRoleFlag.TEST_PROFIL_SUPER_ADMIN,
                    "is_link_activated": True,
                    "is_link_hidden": False,
                    "is_link_locked": False,
                    "is_link_deleted": False,
                },
            ],
            "sys_apps_list": [
                {
                    "flag": "apps_${MODULE_NAME}",
                    "is_link_activated": True,
                    "is_link_hidden": False,
                    "is_link_locked": False,
                    "is_link_deleted": False,
                }
            ],
            "sys_menus_list": [],
            "rbac_standalone_actions_obj": {
                "action_to_menus": [],
                "action_to_apps": [
                    {
                        "app_flag": "apps_${MODULE_NAME}",
                        "action_flag": ERbacActionFlag.TABLE_ACTION_DELETE.value,
                        "action_is_standalone": True,
                        "action_hard_code_flag": 'table_action_delete_flag',
                        "action_label": 'Delete'
                    }
                ]
            },
            "rbac_custom_actions_obj": {
                "action_to_menus": [],
                "action_to_apps": []
            },
            "rbac_collection_meta_data_obj": {
                "collection_meta_data_to_apps": {
                    "delete_processing_url": [
                        {
                            "hard_code_flag": "main",
                            "rbac_endpoint": "/api/v1/${MODULE_NAME}/delete",
                            "is_sudo_action": False,
                            "is_sudo_group_action": False,
                            "app_flag": "apps_${MODULE_NAME}",
                            "is_parent_field_name": False,
                            "is_link_deleted": False,
                        },
                    ],
                }
            }
        }
    },
]
EOF
print_success "  ✓ Created ${MODULE_NAME}_rbac_seed.py"

# Create README file
print_info "Creating README file..."
README_FILE="$MODULE_PATH/README.md"
cat > "$README_FILE" << EOF
# ${TITLE_CASE_NAME} Module

This module provides functionality for managing ${MODULE_NAME}.

## Structure

\`\`\`
${MODULE_NAME}/
├── api/
│   ├── controller/
│   │   ├── __init__.py
│   │   └── ${MODULE_NAME}_controller.py
│   └── endpoints/
│       ├── __init__.py
│       └── ${MODULE_NAME}_endpoints.py
├── constants/
│   ├── __init__.py
│   └── ${MODULE_NAME}_constant.py
├── enums/
│   ├── __init__.py
│   └── ${MODULE_NAME}_enum.py
├── migrations/
│   └── __init__.py
├── models/
│   ├── __init__.py
│   └── ${MODULE_NAME}_model.py
├── schemas/
│   ├── __init__.py
│   └── ${MODULE_NAME}_schema.py
├── services/
│   ├── __init__.py
│   └── ${MODULE_NAME}_service.py
├── types/
│   ├── __init__.py
│   └── ${MODULE_NAME}_type.py
├── utils/
│   ├── __init__.py
│   └── ${MODULE_NAME}_utils.py
├── seeds/
│   ├── __init__.py
│   ├── apps/
│   │   ├── __init__.py
│   │   └── ${MODULE_NAME}_app_seed.py
│   └── rbac_title/
│       ├── __init__.py
│       └── ${MODULE_NAME}_rbac_seed.py
└── README.md
\`\`\`

## Components

### API Layer
- **Controller**: Business logic and request handling
- **Endpoints**: FastAPI route definitions

### Data Layer
- **Models**: Database models (Beanie/MongoDB)
- **Schemas**: Pydantic validation schemas

### Business Logic
- **Services**: Core business logic
- **Utils**: Helper functions and utilities

### Configuration
- **Constants**: Module constants
- **Enums**: Enumeration types
- **Types**: Type definitions

### Database
- **Migrations**: Database migration scripts
- **Seeds**: Initial data and RBAC configuration

## Usage

### Import the router in your main application:

\`\`\`python
from app.modules.${MODULE_NAME}.api.endpoints.${MODULE_NAME}_endpoints import router as ${MODULE_NAME}_router

app.include_router(${MODULE_NAME}_router, prefix="/api/v1")
\`\`\`

### Use the service in your code:

\`\`\`python
from app.modules.${MODULE_NAME}.services.${MODULE_NAME}_service import ${PASCAL_CASE_NAME}Service

# Get all items
items = await ${PASCAL_CASE_NAME}Service.get_all()

# Create new item
new_item = await ${PASCAL_CASE_NAME}Service.create(data)
\`\`\`

## API Endpoints

- \`GET /${MODULE_NAME}/\` - Get all ${MODULE_NAME} items
- \`GET /${MODULE_NAME}/{item_id}\` - Get a specific ${MODULE_NAME} item
- \`POST /${MODULE_NAME}/\` - Create a new ${MODULE_NAME} item
- \`PUT /${MODULE_NAME}/{item_id}\` - Update a ${MODULE_NAME} item
- \`DELETE /${MODULE_NAME}/{item_id}\` - Delete a ${MODULE_NAME} item

## Development

### Adding New Features

1. Update the model in \`models/${MODULE_NAME}_model.py\`
2. Update the schema in \`schemas/${MODULE_NAME}_schema.py\`
3. Add business logic in \`services/${MODULE_NAME}_service.py\`
4. Add endpoints in \`api/endpoints/${MODULE_NAME}_endpoints.py\`
5. Update controller in \`api/controller/${MODULE_NAME}_controller.py\`

### Running Tests

\`\`\`bash
pytest app/modules/${MODULE_NAME}/tests/
\`\`\`

## TODO

- [ ] Implement authentication and authorization
- [ ] Add comprehensive error handling
- [ ] Write unit tests
- [ ] Add integration tests
- [ ] Implement caching
- [ ] Add logging
- [ ] Document API with OpenAPI/Swagger
- [ ] Add data validation
- [ ] Implement pagination
- [ ] Add search and filtering

## Notes

This module was generated using the \`generate_submodule.sh\` script.
Please customize the code according to your specific requirements.

---

Generated on: $(date +"%Y-%m-%d %H:%M:%S")
EOF
print_success "  ✓ Created README.md"

# Create .gitkeep files for empty directories that might be needed
touch "$MODULE_PATH/migrations/.gitkeep"

# Print summary
echo ""
echo "=========================================="
print_success "Module '$MODULE_NAME' created successfully!"
echo "=========================================="
echo ""
print_info "Module location: $MODULE_PATH"
echo ""
print_info "Generated files:"
echo "  📁 Directory structure with 12 folders"
echo "  📄 15 __init__.py files"
echo "  📄 ${MODULE_NAME}_controller.py"
echo "  📄 ${MODULE_NAME}_endpoints.py"
echo "  📄 ${MODULE_NAME}_constant.py"
echo "  📄 ${MODULE_NAME}_enum.py"
echo "  📄 ${MODULE_NAME}_model.py"
echo "  📄 ${MODULE_NAME}_schema.py"
echo "  📄 ${MODULE_NAME}_service.py"
echo "  📄 ${MODULE_NAME}_type.py"
echo "  📄 ${MODULE_NAME}_utils.py"
echo "  📄 ${MODULE_NAME}_app_seed.py"
echo "  📄 ${MODULE_NAME}_rbac_seed.py"
echo "  📄 README.md"
echo ""
print_info "Next steps:"
echo "  1. Review and customize the generated files"
echo "  2. Update the model with your specific fields"
echo "  3. Implement the business logic in the service"
echo "  4. Add the router to your main application"
echo "  5. Run database migrations if needed"
echo "  6. Add tests for your module"
echo ""
print_warning "Don't forget to:"
echo "  • Import the router in app/main.py or route_entry_point.py"
echo "  • Register the model in your database initialization"
echo "  • Add seed data if needed"
echo "  • Update RBAC permissions"
echo ""
print_success "Happy coding! 🚀"
echo ""

