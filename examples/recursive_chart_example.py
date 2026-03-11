"""
Example demonstrating recursive chart processing logic.

This example shows how to use the RecursiveChartProcessor utility
to handle hierarchical chart data with nested children.
"""

import asyncio
from typing import Dict, Any, List
from app.modules.core.utils.chart.recursive_chart_processor import RecursiveChartProcessor


# Sample chart data structure
SAMPLE_CHART_DATA = [
    {
        "id": "org-1",
        "name": "CEO Office",
        "description_str": "Chief Executive Office",
        "children": [
            {
                "id": "org-1-1",
                "name": "Finance Department",
                "description_str": "Financial Management",
                "children": [
                    {
                        "id": "org-1-1-1",
                        "name": "Accounting Team",
                        "description_str": "Accounting and Bookkeeping",
                        "children": []
                    },
                    {
                        "id": "org-1-1-2",
                        "name": "Budget Team",
                        "description_str": "Budget Planning and Control",
                        "children": []
                    }
                ]
            },
            {
                "id": "org-1-2",
                "name": "HR Department",
                "description_str": "Human Resources",
                "children": [
                    {
                        "id": "org-1-2-1",
                        "name": "Recruitment Team",
                        "description_str": "Talent Acquisition",
                        "children": []
                    }
                ]
            }
        ]
    },
    {
        "id": "org-2",
        "name": "Operations",
        "description_str": "Operations Management",
        "children": [
            {
                "id": "org-2-1",
                "name": "IT Department",
                "description_str": "Information Technology",
                "children": []
            }
        ]
    }
]


async def mock_count_callback(element_id: str) -> Dict[str, int]:
    """
    Mock function that simulates getting counts for a chart element.
    In real implementation, this would query the database.
    """
    # Simulate different counts based on element ID
    mock_counts = {
        "org-1": {"agent_count": 15, "users_count": 12, "rbac_profile_count": 3, "rbac_role_count": 5},
        "org-1-1": {"agent_count": 8, "users_count": 6, "rbac_profile_count": 2, "rbac_role_count": 3},
        "org-1-1-1": {"agent_count": 4, "users_count": 3, "rbac_profile_count": 1, "rbac_role_count": 2},
        "org-1-1-2": {"agent_count": 4, "users_count": 3, "rbac_profile_count": 1, "rbac_role_count": 1},
        "org-1-2": {"agent_count": 7, "users_count": 6, "rbac_profile_count": 1, "rbac_role_count": 2},
        "org-1-2-1": {"agent_count": 3, "users_count": 2, "rbac_profile_count": 1, "rbac_role_count": 1},
        "org-2": {"agent_count": 10, "users_count": 8, "rbac_profile_count": 2, "rbac_role_count": 3},
        "org-2-1": {"agent_count": 5, "users_count": 4, "rbac_profile_count": 1, "rbac_role_count": 2},
    }
    
    # Simulate async database call delay
    await asyncio.sleep(0.1)
    
    return mock_counts.get(element_id, {"agent_count": 0, "users_count": 0, "rbac_profile_count": 0, "rbac_role_count": 0})


async def mock_transform_callback(element: Dict[str, Any]) -> Dict[str, Any]:
    """
    Mock function that simulates transforming a chart element.
    This could add computed fields, format data, etc.
    """
    # Add some computed fields
    transformed = element.copy()
    transformed["display_name"] = f"{element['name']} ({element['id']})"
    transformed["has_children"] = len(element.get("children", [])) > 0
    transformed["processed_at"] = "2024-01-01T00:00:00Z"
    
    return transformed


async def example_recursive_processing():
    """Demonstrate recursive chart processing with counts."""
    print("🔄 Processing chart data recursively with counts...")
    
    # Process chart data with counts
    processed_data = await RecursiveChartProcessor.process_chart_with_counts(
        chart_data=SAMPLE_CHART_DATA,
        count_callback=mock_count_callback
    )
    
    print("\n✅ Processed chart data with counts:")
    print_chart_structure(processed_data)


async def example_recursive_transformation():
    """Demonstrate recursive chart processing with transformations."""
    print("\n🔄 Processing chart data recursively with transformations...")
    
    # Process chart data with transformations
    transformed_data = await RecursiveChartProcessor.process_chart_with_transformation(
        chart_data=SAMPLE_CHART_DATA,
        transform_callback=mock_transform_callback
    )
    
    print("\n✅ Transformed chart data:")
    print_chart_structure(transformed_data, show_counts=False)


def example_flatten_chart():
    """Demonstrate flattening hierarchical chart data."""
    print("\n🔄 Flattening chart data...")
    
    # Flatten chart data
    flattened_data = RecursiveChartProcessor.flatten_chart_data(
        chart_data=SAMPLE_CHART_DATA,
        include_level=True
    )
    
    print("\n✅ Flattened chart data:")
    for item in flattened_data:
        indent = "  " * item.get("level", 0)
        print(f"{indent}- {item['name']} (ID: {item['id']}, Level: {item.get('level', 0)})")


def example_utility_functions():
    """Demonstrate utility functions."""
    print("\n🔄 Using utility functions...")
    
    # Count total nodes
    total_count = RecursiveChartProcessor.count_total_nodes(SAMPLE_CHART_DATA)
    print(f"\n📊 Total nodes in chart: {total_count}")
    
    # Find specific node
    found_node = RecursiveChartProcessor.find_node_by_id(SAMPLE_CHART_DATA, "org-1-1-1")
    if found_node:
        print(f"🔍 Found node: {found_node['name']} - {found_node['description_str']}")
    else:
        print("❌ Node not found")


def print_chart_structure(data: List[Dict[str, Any]], level: int = 0, show_counts: bool = True):
    """Helper function to print chart structure in a readable format."""
    for item in data:
        indent = "  " * level
        name = item.get("name", "Unknown")
        item_id = item.get("id", "Unknown")
        
        if show_counts and "agent_count" in item:
            counts = f" (Agents: {item['agent_count']}, Users: {item['users_count']}, Profiles: {item['rbac_profile_count']}, Roles: {item['rbac_role_count']})"
        else:
            counts = ""
        
        print(f"{indent}- {name} (ID: {item_id}){counts}")
        
        # Print children recursively
        if "children" in item and item["children"]:
            print_chart_structure(item["children"], level + 1, show_counts)


async def main():
    """Run all examples."""
    print("🚀 Recursive Chart Processing Examples")
    print("=" * 50)
    
    # Example 1: Processing with counts
    await example_recursive_processing()
    
    # Example 2: Processing with transformations
    await example_recursive_transformation()
    
    # Example 3: Flattening chart data
    example_flatten_chart()
    
    # Example 4: Utility functions
    example_utility_functions()
    
    print("\n✅ All examples completed!")


if __name__ == "__main__":
    asyncio.run(main())
