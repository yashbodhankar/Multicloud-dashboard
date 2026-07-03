from bson import ObjectId


def parse_object_id(value: str) -> ObjectId:
    if not ObjectId.is_valid(value):
        raise ValueError("Invalid ObjectId")
    return ObjectId(value)


def serialize_document(document: dict | None) -> dict | None:
    if document is None:
        return None

    serialized = dict(document)
    object_id = serialized.get("_id")
    if isinstance(object_id, ObjectId):
        serialized["id"] = str(object_id)
        del serialized["_id"]
    return serialized
