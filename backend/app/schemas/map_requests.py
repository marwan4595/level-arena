from pydantic import BaseModel

class CreateMapRequest(BaseModel):
    map_id: str
    name: str
    tmx_path: str