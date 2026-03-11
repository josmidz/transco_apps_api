# Sub-Module Generator

This directory contains scripts for generating dynamic sub-module structures in the Transco Apps API.

## 📋 Overview

The `generate_submodule.sh` script automatically creates a complete, production-ready module structure with all necessary files and boilerplate code.

## 🚀 Quick Start

### Basic Usage

```bash
cd transco_apps_api/bash/generation
./generate_submodule.sh <module-name>
```

### Example

```bash
./generate_submodule.sh inventory_management
```

This will create a complete module structure at:
```
transco_apps_api/app/modules/inventory_management/
```

## 📁 Generated Structure

The script generates the following structure:

```
<module-name>/
├── api/
│   ├── controller/
│   │   ├── __init__.py
│   │   └── <module-name>_controller.py
│   └── endpoints/
│       ├── __init__.py
│       └── <module-name>_endpoints.py
├── constants/
│   ├── __init__.py
│   └── <module-name>_constant.py
├── enums/
│   ├── __init__.py
│   └── <module-name>_enum.py
├── migrations/
│   ├── __init__.py
│   └── .gitkeep
├── models/
│   ├── __init__.py
│   └── <module-name>_model.py
├── schemas/
│   ├── __init__.py
│   └── <module-name>_schema.py
├── services/
│   ├── __init__.py
│   └── <module-name>_service.py
├── types/
│   ├── __init__.py
│   └── <module-name>_type.py
├── utils/
│   ├── __init__.py
│   └── <module-name>_utils.py
├── seeds/
│   ├── __init__.py
│   ├── apps/
│   │   ├── __init__.py
│   │   └── <module-name>_app_seed.py
│   └── rbac_title/
│       ├── __init__.py
│       └── .gitkeep
└── README.md
```

## 📝 Generated Files

### 1. **Controller** (`api/controller/<module-name>_controller.py`)
- Request handling logic
- CRUD operations
- Error handling
- HTTP status codes

### 2. **Endpoints** (`api/endpoints/<module-name>_endpoints.py`)
- FastAPI router configuration
- API route definitions
- Request/response models
- Query parameters

### 3. **Models** (`models/<module-name>_model.py`)
- Beanie/MongoDB document models
- Field definitions
- Indexes
- Database configuration

### 4. **Schemas** (`schemas/<module-name>_schema.py`)
- Pydantic validation schemas
- Create/Update/Response schemas
- Data validation rules
- API documentation

### 5. **Services** (`services/<module-name>_service.py`)
- Business logic
- Database operations
- Data processing
- Utility methods

### 6. **Constants** (`constants/<module-name>_constant.py`)
- Module constants
- Status values
- Error messages
- Configuration values

### 7. **Enums** (`enums/<module-name>_enum.py`)
- Enumeration types
- Status enums
- Type enums
- Priority enums

### 8. **Types** (`types/<module-name>_type.py`)
- TypedDict definitions
- Type hints
- Custom types

### 9. **Utils** (`utils/<module-name>_utils.py`)
- Helper functions
- Data validation
- Formatting utilities
- Common operations

### 10. **Seeds** (`seeds/apps/<module-name>_app_seed.py`)
- Application configuration
- RBAC setup
- Initial data
- Menu configurations

### 11. **README** (`README.md`)
- Module documentation
- Usage examples
- API endpoints
- Development guide

## 🎯 Features

### ✅ Complete Structure
- All necessary directories and files
- Proper `__init__.py` files
- Organized folder hierarchy

### ✅ Production-Ready Code
- FastAPI best practices
- Async/await patterns
- Type hints
- Error handling
- Documentation strings

### ✅ Database Integration
- Beanie ODM models
- MongoDB integration
- Index definitions
- Timestamps

### ✅ API Standards
- RESTful endpoints
- CRUD operations
- Pagination support
- Query parameters

### ✅ RBAC Support
- Permission definitions
- Role-based access
- Menu configurations
- Action definitions

## 🔧 Customization

After generating a module, customize it by:

1. **Update the Model** (`models/<module-name>_model.py`)
   - Add your specific fields
   - Define relationships
   - Configure indexes

2. **Update Schemas** (`schemas/<module-name>_schema.py`)
   - Add validation rules
   - Define required fields
   - Add custom validators

3. **Implement Business Logic** (`services/<module-name>_service.py`)
   - Add custom methods
   - Implement complex queries
   - Add business rules

4. **Add Endpoints** (`api/endpoints/<module-name>_endpoints.py`)
   - Add custom routes
   - Implement filters
   - Add search functionality

5. **Configure Seeds** (`seeds/apps/<module-name>_app_seed.py`)
   - Define menu structure
   - Set up permissions
   - Add initial data

## 🔗 Integration

### Step 1: Import the Router

In `app/modules/core/api/endpoints/route_entry_point.py`:

```python
from app.modules.<module-name>.api.endpoints.<module-name>_endpoints import router as <module-name>_router

# Add to your route configuration
app.include_router(<module-name>_router, prefix="/api/v1", tags=["<module-name>"])
```

### Step 2: Register the Model

In your database initialization file:

```python
from app.modules.<module-name>.models.<module-name>_model import <ModuleName>

# Add to your model list
models = [
    <ModuleName>,
    # ... other models
]
```

### Step 3: Run Seeds (Optional)

```python
from app.modules.<module-name>.seeds.apps.<module-name>_app_seed import (
    get_<module-name>_app_seed,
    get_<module-name>_sub_menus,
    get_<module-name>_rbac_actions
)

# Use in your seed scripts
```

## 📋 Naming Conventions

### Module Names
- Use **snake_case** (lowercase with underscores)
- Be descriptive and clear
- Examples:
  - ✅ `inventory_management`
  - ✅ `user_profile`
  - ✅ `order_processing`
  - ❌ `InventoryManagement` (PascalCase)
  - ❌ `inventory-management` (kebab-case)

### Generated Class Names
The script automatically converts module names to PascalCase for class names:
- `inventory_management` → `InventoryManagement`
- `user_profile` → `UserProfile`
- `order_processing` → `OrderProcessing`

## ⚠️ Important Notes

1. **Module Name Validation**
   - Only lowercase letters, numbers, and underscores allowed
   - Must not already exist

2. **File Permissions**
   - Script must be executable: `chmod +x generate_submodule.sh`

3. **Directory Location**
   - Run from `transco_apps_api/bash/generation/`
   - Or provide full path to script

4. **Customization Required**
   - Generated code is a template
   - Customize according to your needs
   - Add proper error handling
   - Implement authentication

## 🧪 Testing

After generating a module, test it:

```bash
# Run the API server
cd transco_apps_api
uvicorn app.main:app --reload

# Test the endpoints
curl http://localhost:8000/api/v1/<module-name>/
```

## 📚 Examples

### Example 1: E-commerce Module

```bash
./generate_submodule.sh product_catalog
```

### Example 2: HR Module

```bash
./generate_submodule.sh employee_management
```

### Example 3: Finance Module

```bash
./generate_submodule.sh invoice_processing
```

## 🐛 Troubleshooting

### Permission Denied
```bash
chmod +x generate_submodule.sh
```

### Module Already Exists
```bash
# Remove the existing module first
rm -rf ../../app/modules/<module-name>
```

### Invalid Module Name
- Use only lowercase letters, numbers, and underscores
- Example: `my_module_123` ✅
- Example: `MyModule` ❌

## 🤝 Contributing

To improve the generator:

1. Edit `generate_submodule.sh`
2. Test with a sample module
3. Update this README
4. Submit your changes

## 📄 License

Part of the Transco Apps API project.

---

**Generated by:** Transco Apps API Module Generator  
**Version:** 1.0.0  
**Last Updated:** 2025-11-12

