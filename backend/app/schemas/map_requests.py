from pydantic import BaseModel

class CreateMapRequest(BaseModel):
    map_id: str
    name: str
    tmx_path: str | None = None
    layout: list[str] | None = None
    monster_spawns: list[dict] | None = None