

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.app.db.database import get_db
from backend.app.db.repositories import create_game_map, create_monster_type_db, get_map_by_id, get_monster_type_by_id, list_game_maps, list_monster_type_dbs, update_game_map_layout



admin_router = APIRouter()

@admin_router.post("/seed_demo_data")
def seed_demo_data(db:Session = Depends(get_db)):
    created_maps = []
    created_monster_types = []
    
    # niveau 1 dessiné à la main (backend/maps). Plus grand que la fenêtre de jeu ->
    # nécessite une caméra qui suit le joueur (pas encore faite). Espace = en dehors du
    # donjon (rien à dessiner). "#" = mur, son orientation (côté, coin) est déduite des
    # voisins par MapRenderer. "M" = zone d'apparition de monstre (type choisi au hasard
    # à ce moment-là).
    demo_layout = [
        '                                #########        ',
        '                          #######.......#        ',
        '                          #......M......#        ',
        '                    #######..####.......# #######',
        '                    #........#  ####.#### #..M..#',
        '                    #######..#     #.#    #.....#',
        '                          #..#     #.#    ###.###',
        '                          #..#     #.#      #.#  ',
        '                       ####..###  ##.## #####.## ',
        '                       #.......####...###......# ',
        '                       #......S................# ',
        '                 ##### #.......######.####.....# ',
        '                 #...###.......#....###..#.....# ',
        '                 #......M......#.........#.....# ',
        '                 #...###.......#....M....#.....# ',
        '                 ##### #.......#.........#.....# ',
        '                       #.......#.........#.....# ',
        '                       #.......#.........#..M..# ',
        '                       #.......########.##.....# ',
        '                       ####....................# ',
        '                          ###################### ',
    ]

    demo_map_data = {
        "layout": demo_layout,
    }

    existing_map_demo = get_map_by_id(db, "demo_arena")
    if existing_map_demo is None:
        created_map = create_game_map(
            db=db,
            map_id="demo_arena",
            name="Arène de démonstration",
            tmx_path=None,
            width=len(demo_layout[0]),
            height=len(demo_layout),
            map_data=demo_map_data
        )
        created_maps.append(created_map.map_info())
    else:
        # la map existe déjà (créée par une session précédente) : remise à jour avec le
        # dernier layout, pour ne pas rester bloqué sur une ancienne version obsolète
        updated_map = update_game_map_layout(
            db,
            map_id="demo_arena",
            width=len(demo_layout[0]),
            height=len(demo_layout),
            map_data=demo_map_data
        )
        created_maps.append(updated_map.map_info())
    
    demo_monster_types = {
        "goblin": ("Goblin", 30, 5, 1.0, 50),
        "orc": ("Orc", 60, 10, 0.8, 100),
        "slime": ("Slime", 20, 3, 0.6, 25),
    }

    for monster_type_id, monster_data in demo_monster_types.items():
        existing_monster_type = get_monster_type_by_id(db, monster_type_id)

        if existing_monster_type is None:
            name, base_hp, base_damage, speed, score_value = monster_data

            created_monster_type = create_monster_type_db(
                db,
                monster_type_id,
                name,
                base_hp,
                base_damage,
                speed,
                score_value
            )

            created_monster_types.append(created_monster_type.monster_type_info())
        
    return {
        "created_maps": created_maps,
        "created_monster_types": created_monster_types,
        "maps_count": len(list_game_maps(db)),
        "monster_types_count": len(list_monster_type_dbs(db))
    }