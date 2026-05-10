from fastapi import APIRouter, Depends, HTTPException, Request
from database import get_collection
from routers.auth import get_current_user
from bson import ObjectId
import json

router = APIRouter(prefix="/api", tags=["generic"])

# Collections that are shared by all users
GLOBAL_COLLECTIONS = ["exercises", "fooditems", "food_items"]

def resolve_collection(name: str) -> str:
    # Now handled by database.get_collection, but keeping for compatibility
    return name

def parse_object_id(data):
    if isinstance(data, dict):
        for k, v in data.items():
            # Catch user_id, exercise_id, food_item_id, and any key ending in _id
            if (k == "user_id" or k.endswith("_id")) and isinstance(v, str) and len(v) == 24:
                try:
                    data[k] = ObjectId(v)
                except:
                    pass
            elif isinstance(v, (dict, list)):
                parse_object_id(v)
    elif isinstance(data, list):
        for item in data:
            parse_object_id(item)

def convert_object_id(data):
    if isinstance(data, dict):
        for k, v in data.items():
            if isinstance(v, ObjectId):
                data[k] = str(v)
            elif isinstance(v, (dict, list)):
                convert_object_id(v)
    elif isinstance(data, list):
        for item in data:
            convert_object_id(item)
    return data

@router.get("/{collection_name}")
async def get_items(collection_name: str, req: Request, current_user: dict = Depends(get_current_user)):
    is_admin = current_user.get("is_admin", False)
    
    if collection_name == "auth" or collection_name == "ai":
        raise HTTPException(status_code=404)
        
    if collection_name == "users" and not is_admin:
        raise HTTPException(status_code=403, detail="Admin access required to list users")
        
    col = await get_collection(collection_name)
    
    # Pagination & Filtering
    params = dict(req.query_params)
    page = int(params.get("page", 1))
    page_size = int(params.get("pageSize", 50))
    skip = (page - 1) * page_size
    
    query = {}
    
    # Projection for security
    projection = {}
    if collection_name == "users":
        projection = {"password": 0}
    
    # Filtering logic:
    # 1. Global collections never filter by user_id
    # 2. Admins can filter by a specific userId if provided, or see EVERYTHING if not
    # 3. Regular users are ALWAYS filtered by their own current_user["_id"]
    
    if collection_name not in GLOBAL_COLLECTIONS:
        is_admin = current_user.get("is_admin", False)
        target_user_id = params.get("userId")
        
        if is_admin:
            if target_user_id:
                query["user_id"] = ObjectId(target_user_id)
            # if no target_user_id, query stays {} (see everything)
        else:
            query["user_id"] = current_user["_id"]
    
    # Search handling
    if "search" in params:
        s = params["search"]
        search_fields = ["name", "category", "muscle_group", "equipment", "instructions", "primary_nutrient"]
        query["$or"] = [{f: {"$regex": s, "$options": "i"}} for f in search_fields]
        
    # Other filters (case-insensitive for strings)
    for k, v in params.items():
        if k not in ["page", "pageSize", "orderBy", "ascending", "userId", "search"]:
            # If it's a known string field, try case-insensitive regex
            if k in ["category", "meal", "difficulty"]:
                query[k] = {"$regex": f"^{v}$", "$options": "i"}
            else:
                query[k] = v
        
    print(f"Generic GET: collection={collection_name}, query={query}")
    
    count = await col.count_documents(query)
    cursor = col.find(query, projection).skip(skip).limit(page_size)
    rows = await cursor.to_list(length=page_size)
    
    for row in rows:
        convert_object_id(row)
        
    return {
        "rows": rows, 
        "count": count,
        "page": page,
        "pageSize": page_size,
        "totalPages": (count + page_size - 1) // page_size if page_size > 0 else 1
    }

@router.post("/{collection_name}")
async def create_item(collection_name: str, req: Request, current_user: dict = Depends(get_current_user)):
    is_admin = current_user.get("is_admin", False)
    
    # Restrict write to global or sensitive collections
    if (collection_name in GLOBAL_COLLECTIONS or collection_name == "users") and not is_admin:
        raise HTTPException(status_code=403, detail="Admin access required to modify global data")
        
    col = await get_collection(collection_name)
    body = await req.json()
    
    # Only assign user_id for non-global collections
    if collection_name not in GLOBAL_COLLECTIONS:
        body["user_id"] = current_user["_id"]
        
    parse_object_id(body)
    
    # Add timestamps
    import datetime
    now = datetime.datetime.utcnow()
    body["created_at"] = now
    body["updated_at"] = now
    
    # Add logged_at if missing for logs/metrics
    if "log" in collection_name or "metric" in collection_name:
        if "logged_at" not in body or not body["logged_at"]:
            body["logged_at"] = now
            
    print(f"Generic POST: collection={collection_name}, body={body}")
    
    result = await col.insert_one(body)
    new_doc = await col.find_one({"_id": result.inserted_id})
    convert_object_id(new_doc)
    return new_doc

@router.patch("/{collection_name}/{item_id}")
async def update_item(collection_name: str, item_id: str, req: Request, current_user: dict = Depends(get_current_user)):
    is_admin = current_user.get("is_admin", False)
    
    if (collection_name in GLOBAL_COLLECTIONS or collection_name == "users") and not is_admin:
        raise HTTPException(status_code=403, detail="Admin access required to modify global data")
        
    col = await get_collection(collection_name)
    body = await req.json()
    parse_object_id(body)
    
    # Update timestamp
    import datetime
    body["updated_at"] = datetime.datetime.utcnow()
    
    query = {"_id": ObjectId(item_id)}
    if collection_name not in GLOBAL_COLLECTIONS and not current_user.get("is_admin"):
        query["user_id"] = current_user["_id"]
        
    result = await col.find_one_and_update(
        query,
        {"$set": body},
        return_document=True
    )
    if not result:
        raise HTTPException(status_code=404, detail="Item not found")
        
    convert_object_id(result)
    return result

@router.delete("/{collection_name}/{item_id}")
async def delete_item(collection_name: str, item_id: str, current_user: dict = Depends(get_current_user)):
    is_admin = current_user.get("is_admin", False)
    
    if (collection_name in GLOBAL_COLLECTIONS or collection_name == "users") and not is_admin:
        raise HTTPException(status_code=403, detail="Admin access required to delete global data")
        
    col = await get_collection(collection_name)
    
    query = {"_id": ObjectId(item_id)}
    if collection_name not in GLOBAL_COLLECTIONS and not current_user.get("is_admin"):
        query["user_id"] = current_user["_id"]
        
    result = await col.find_one_and_delete(query)
    if not result:
        raise HTTPException(status_code=404, detail="Item not found")
    return {"success": True}
