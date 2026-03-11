import asyncio
from motor.motor_asyncio import AsyncIOMotorClient

async def check():
    uri = "mongodb+srv://transcosuivFin007:ViZsz7Y>(5IRi3o7O83U@transco.fddfees.mongodb.net/?retryWrites=true&w=majority&appName=Transco"
    client = AsyncIOMotorClient(uri)
    db = client.transcoGpeDBDev
    
    # sys_menu is usually the collection name, let's look for a submenu
    # We want to find a sys_menu that has a sys_menu_id (meaning it is a child)
    cursor = db.SYS_MENU.find({"sys_menu_id": {"$exists": True, "$ne": None}}).limit(2)
    docs = await cursor.to_list(length=2)
    
    for doc in docs:
        print(f"ID: {doc.get('_id')}")
        print(f"Name: {doc.get('name')}")
        print(f"sys_menu_id (Parent): {doc.get('sys_menu_id')}")
        print(f"sys_application_id: {doc.get('sys_application_id')}")
        print("-" * 20)

if __name__ == '__main__':
    asyncio.run(check())
