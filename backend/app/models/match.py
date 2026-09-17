from backend.app.config import MAX_PLAYERS_PER_MATCH
from datetime import datetime
from backend.app.config import DEFAULT_SPAWN_X
from backend.app.config import DEFAULT_SPAWN_Y

from backend.app.models.monster_state import MonsterState

class Match:
    """
    Une partie de jeu : joueurs, monstres, carte assignee, statut.
    Vit en memoire (GameServer) ; persiste en base seulement au save/reload.
    """
    def __init__(
        self,
        match_id,
        owner_user_id = None, #user connecter
        is_public = True,
        max_players = MAX_PLAYERS_PER_MATCH,
        players_by_id = None,
        started = False,
        game_map = None,
        status = "waiting",
        seed = None,
        started_at = None,
        ended_at = None,
        monster_instances_by_id = None,
        score_committed = False,
        is_saved = False,
        saved_at = None
    ):
        if players_by_id is None:
            players_by_id = {}

        if monster_instances_by_id is None:
            monster_instances_by_id = {}

        self.match_id = match_id
        self.owner_user_id = owner_user_id
        self.is_public = is_public
        self.max_players = max_players
        self.players_by_id = players_by_id
        self.started = started
        self.game_map = game_map
        self.status = status
        self.seed = seed
        self.started_at = started_at
        self.ended_at = ended_at
        self.monster_instances_by_id = monster_instances_by_id
        self.end_reason = None
        self.score_committed = score_committed
        self.is_saved = is_saved
        self.saved_at = saved_at

    def add_player(self, player):
        if(self.is_full()):
            return False

        if( player.player_id in self.players_by_id):
            return False

        self.players_by_id[player.player_id] = player
        return True

    def add_monster_instance(self, monster_instance):
        if monster_instance.monster_instance_id in self.monster_instances_by_id:
            return False
        self.monster_instances_by_id[monster_instance.monster_instance_id] = monster_instance
        return True

    def is_full(self):
        return len(self.players_by_id) >= self.max_players

    def is_owner(self, user_id):
        return self.owner_user_id == user_id

    def is_active_match(self, active_match):
        return active_match is not None and active_match.match_id == self.match_id

    def is_waiting(self):
        return self.status == "waiting"

    def is_started(self):
        return self.status == "started"

    def is_ended(self):
        return self.status == "ended"

    def has_player(self, user_id):
        return user_id in self.players_by_id


    def match_info(self):
        return {
            "match_id": self.match_id,
            "owner_user_id": self.owner_user_id,
            "is_public": self.is_public,
            "max_players": self.max_players,
            "players_count": len(self.players_by_id),
            "players": [player.player_info() for player in self.players_by_id.values()],
            "started": self.started,
            "game_map": None if self.game_map is None else self.game_map.map_info(),
            "status": self.status,
            "seed": None if self.seed is None else self.seed,
            "started_at": None if self.started_at is None else self.started_at.strftime("%Y-%m-%d %H:%M:%S"),
            "ended_at": None if self.ended_at is None else self.ended_at.strftime("%Y-%m-%d %H:%M:%S"),
            "monsters_count": len(self.monster_instances_by_id),
            "monsters": [monster.monster_instance_info() for monster in self.monster_instances_by_id.values()],
            "resultat partie": self.get_match_result(),
            "end_reason": self.end_reason,
            "is_saved": self.is_saved,
            "saved_at": None if self.saved_at is None else self.saved_at.strftime("%Y-%m-%d %H:%M:%S")
        }

    def can_start(self):
        """True si le match a au moins un joueur, une map, et n'a pas deja demarre/fini."""
        return not self.started and self.status != "ended" and len(self.players_by_id) > 0 and self.game_map is not None

    def can_end(self):
        return self.started and self.status != "ended"

    def can_save(self):
        # meme condition que can_end, mais gardee separee : le sens (autoriser la sauvegarde)
        # est different meme si la regle est identique aujourd'hui
        return self.started and self.status != "ended"

    def save_match(self):
        """Interrompt le match et le marque sauvegarde (status not_finished, plus started)."""
        if self.can_save():
            self.is_saved = True
            self.saved_at = datetime.now()
            self.status = "not_finished"
            self.started = False
            return True
        return False

    def mark_saved_snapshot(self):
        """Marque juste le flag de sauvegarde, sans changer started/status (save volontaire par le joueur)."""
        if not self.can_save():
            return False

        self.is_saved = True
        self.saved_at = datetime.now()
        return True

    def start_match(self):
        """Demarre le match : place les joueurs sur leurs spawns et passe le statut a started."""
        if not self.can_start():
            return False
        if not self.assign_players_spawn_positions():
            return False

        self.started = True
        self.status = "started"
        self.started_at = datetime.now()
        return True

    def remove_player_in_match(self, player_id):
        """Retire un joueur du match et met a jour l'etat de la partie (peut la terminer)."""
        if player_id not in self.players_by_id:
            return False
        self.players_by_id.pop(player_id)
        self.update_match_state()
        return True

    def end_match(self, end_reason=None):
        """Termine le match avec une raison (victoire, defaite, abandon...)."""
        if not self.can_end():
            return False

        self.status = "ended"
        self.ended_at = datetime.now()
        self.started = False
        self.end_reason = end_reason
        return True

    def move_player(self, player_id, direction):
        """Deplace un joueur d'une case dans une direction, si la case cible est valide et libre."""
        if not self.started or player_id not in self.players_by_id:
            return False

        player = self.players_by_id[player_id]

        if player.is_dead():
            return False
        new_x = player.x
        new_y = player.y

        match direction:
            case "up":
                new_y -= 1 # deplacement ecran de pygame en temps normal c'est l'inverse (+= 1)
            case "down":
                new_y += 1
            case "left":
                new_x -= 1
            case "right":
                new_x += 1
            case _:
                return False

        if self.game_map is None:
            return False
        if not self.game_map.is_position_valid(new_x, new_y):
            return False

        if not self.is_position_free(new_x, new_y):
            return False

        player.move_to(new_x, new_y)

        return True

    def is_position_free(self, x, y):
        """True si la case est dans la map, sans mur, et sans joueur/monstre vivant dessus."""
        if self.game_map is None:
            return False

        if not self.game_map.is_position_valid(x,y):
            return False

        for monstre in self.monster_instances_by_id.values():
            if monstre.is_dead():
                continue # un monstre mort ne bloque plus le passage
            if monstre.x == x and monstre.y == y:
                return False
        for player in self.players_by_id.values():
            if player.x == x and player.y == y:
                return False

        return True

    def assign_map(self, game_map):
        """Associe une map au match, seulement avant le demarrage de la partie."""
        if self.started:
            return False
        self.game_map = game_map
        return True

    def damage_player(self, monster_instance_id, player_id):
        """Inflige les degats d'un monstre a un joueur (attaque monstre vers joueur)."""
        if not self.started:
            return False
        if monster_instance_id not in self.monster_instances_by_id:
            return False
        if player_id not in self.players_by_id:
            return False

        monster = self.monster_instances_by_id[monster_instance_id]
        if monster.is_dead():
            return False

        player = self.players_by_id[player_id]
        if player.is_dead():
            return False

        player_damage = player.take_damage(monster.monster_type.base_damage)

        if not player_damage:
            return False
        self.update_match_state()
        return True

    def alive_players_count(self):
        nb_player_alive = 0
        for player in self.players_by_id.values():
            if not player.is_dead():
                nb_player_alive += 1

        return nb_player_alive

    def alive_monsters_count(self):
        nb_monster_alive = 0
        for monster in self.monster_instances_by_id.values():
            if not monster.is_dead():
                nb_monster_alive += 1

        return nb_monster_alive


    def update_match_state(self):
        """Verifie apres chaque action si la partie doit se terminer (plus de joueurs, tous morts, victoire)."""
        if self.started:
            if len(self.players_by_id) <= 0:
                self.status = "not_finished"
                self.started = False
                return

            if self.alive_players_count() == 0:
                self.end_match("all_players_dead")
                return

            if len(self.monster_instances_by_id) > 0 and self.alive_monsters_count() == 0:
                self.update_score_players_after_win()
                self.end_match("all_monsters_dead")
                return
        return

    def update_score_players_after_win(self):
        """Transfere le score de la partie vers le score global de chaque joueur, une seule fois."""
        if not self.score_committed :
            for player in self.players_by_id.values():
                player.user.score += player.score
            self.score_committed = True

    def get_match_result(self):
        """Resultat lisible de la partie : victory/defeat si terminee, sinon le statut brut."""
        if self.status == "ended":
            if self.alive_players_count() > 0:
                return "victory"
            return "defeat"
        return self.status

    def reload_match(self):
        self.started = False
        self.status = "waiting"
        self.is_saved = False
        self.end_reason = None
        self.ended_at = None

    def get_distance_between(self, monster, player):
        """Distance de Manhattan entre un monstre et un joueur."""
        return abs(monster.x - player.x) + abs(monster.y - player.y)

    def is_player_in_monster_detection_range(self, monster, player):
        """True si le joueur est a portee de detection du monstre (3 cases)."""
        detection_range = 3
        distance = self.get_distance_between(monster, player)

        return distance <= detection_range

    def get_nearest_alive_player(self, monster):
        """Le joueur vivant le plus proche du monstre, dans sa portee de detection (ou None)."""
        nearest_player = None
        nearest_distance = None

        for player in self.players_by_id.values():
            if player.is_dead():
                continue

            if not self.is_player_in_monster_detection_range(monster, player):
                continue

            distance = self.get_distance_between(monster, player)

            if nearest_player is None or distance < nearest_distance:
                nearest_player = player
                nearest_distance = distance

        return nearest_player

    def is_adjacent(self, monster, player):
        return self.get_distance_between(monster, player) == 1

    def get_monster_move_candidates(self, monster, target_player):
        """Cases libres ou le monstre peut avancer pour se rapprocher du joueur (axe le plus eloigne d'abord)."""
        candidates = []

        dx = target_player.x - monster.x
        dy = target_player.y - monster.y

        horizontal_position = None
        vertical_position = None

        if dx < 0:
            horizontal_position = (monster.x - 1, monster.y)
        elif dx > 0:
            horizontal_position = (monster.x + 1, monster.y)

        if dy < 0:
            vertical_position = (monster.x, monster.y - 1)
        elif dy > 0:
            vertical_position = (monster.x, monster.y + 1)

        if abs(dx) >= abs(dy):
            if horizontal_position is not None:
                candidates.append(horizontal_position)
            if vertical_position is not None:
                candidates.append(vertical_position)
        else:
            if vertical_position is not None:
                candidates.append(vertical_position)
            if horizontal_position is not None:
                candidates.append(horizontal_position)

        available_positions = []

        for pos_x, pos_y in candidates:
            if not self.game_map.is_position_valid(pos_x, pos_y):
                continue

            if not self.is_position_free(pos_x, pos_y):
                continue

            available_positions.append((pos_x, pos_y))

        return available_positions

    def try_move_monster_towards_player(self, monster, target_player):
        """Deplace le monstre d'une case vers le joueur si une case candidate est libre."""
        positions = self.get_monster_move_candidates(monster, target_player)

        if not positions:
            return False

        next_x, next_y = positions[0]
        monster.move_to(next_x, next_y)
        return True

    def update_monsters(self):
        """Tick de poursuite : chaque monstre vivant attaque s'il est adjacent, sinon se rapproche du joueur le plus proche."""
        if not self.started:
            return False

        if self.game_map is None:
            return False

        has_changed = False

        for monster in self.monster_instances_by_id.values():
            if monster.is_dead():
                continue

            target = self.get_nearest_alive_player(monster)
            monster.current_state = MonsterState.IDLE
            if target is None:
                continue

            if self.is_adjacent(monster, target):
                monster.current_state = MonsterState.ATTACKING
                player_damaged = self.damage_player(monster.monster_instance_id, target.player_id)

                if player_damaged:
                    has_changed = True

                if self.status == "ended":
                    return True
            else:
                monster.current_state = MonsterState.CHASING
                moved = self.try_move_monster_towards_player(monster, target)

                if moved:
                    has_changed = True

        if has_changed:
            self.update_match_state()

        return has_changed

    def free_position_spawns(self):
        """Positions libres autour du spawn de la map, une par joueur a placer."""
        list_pos_available_around_spawn = []

        nb_pos = len(self.players_by_id)

        pos_spawn = self.game_map.get_spawn_position()

        if pos_spawn is None:
            return []

        list_pos_available_around_spawn.append(pos_spawn)

        compteur = 1

        x = pos_spawn[0]
        y = pos_spawn[1]

        list_pos_around_spawn = [(x+1,y),(x-1,y),(x,y+1),(x,y-1),(x+1,y+1),(x-1,y-1),(x+1,y-1), (x-1,y+1)]

        for pos in list_pos_around_spawn:
            if compteur < nb_pos:
                if self.is_position_free(pos[0], pos[1]):
                    list_pos_available_around_spawn.append(pos)
                    compteur += 1

        return list_pos_available_around_spawn

    def assign_players_spawn_positions(self):
        """Place chaque joueur pas encore spawn sur une position libre autour du spawn de la map."""
        list_pos_available = self.free_position_spawns()

        if len(list_pos_available) < len(self.players_by_id):
            return False

        for index_pos, player in enumerate(self.players_by_id.values()):
            if player.x == DEFAULT_SPAWN_X and player.y == DEFAULT_SPAWN_Y:
                spawn_x = list_pos_available[index_pos][0]
                spawn_y = list_pos_available[index_pos][1]

                player.x = spawn_x
                player.y = spawn_y

        return True

    def get_attack_zone_positions(self, x, y):
        return [(x+1,y),(x-1,y),(x,y+1),(x,y-1),(x+1,y+1),(x-1,y-1),(x+1,y-1),(x-1,y+1)]

    def get_monsters_in_attack_zone(self, player):
        """Monstres vivants presents dans la zone d'attaque du joueur."""
        attack_zone = self.get_attack_zone_positions(player.x, player.y)

        monsters_in_attack_zone = []

        for monster in self.monster_instances_by_id.values():
            if (monster.x, monster.y) in attack_zone:
                if not monster.is_dead():
                    monsters_in_attack_zone.append(monster)

        return monsters_in_attack_zone

    def attack_monsters_around_player(self, player_id):
        """Le joueur attaque tous les monstres autour de lui : degats fixes, score si un monstre meurt."""
        if player_id not in self.players_by_id:
            return False

        player = self.players_by_id[player_id]

        if player.is_dead():
            return False

        monsters_in_attack_zone_of_player = self.get_monsters_in_attack_zone(player)

        if len(monsters_in_attack_zone_of_player) <= 0:
            return False

        for monstre in monsters_in_attack_zone_of_player:
            damage_done = monstre.take_damage(20)

            if not damage_done:
                continue

            if monstre.is_dead():
                player.score += monstre.monster_type.score_value

        self.update_match_state()

        return True
