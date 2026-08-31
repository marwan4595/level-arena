from frontend.config import WINDOW_WIDTH, WINDOW_HEIGHT
from frontend.controllers.game_controller import GameController
from frontend.ui.button import Button
from frontend.ui.text_input import TextInput
from frontend.views.base_view import BaseView
from frontend.rendering.map_renderer import MapRenderer
from frontend.rendering.entity_sprite import EntitySprite
from frontend.rendering.slash_effect import SlashEffect
import pygame

FRAMES_DIR = "frontend/assets/vendor/0x72_dungeon/0x72_DungeonTilesetII_v1.7/frames"

# monster_type (nom renvoyé par le backend, ex "Goblin") -> nom du personnage dans le pack
MONSTER_SPRITE_NAME_BY_TYPE = {
    "goblin": "goblin",
    "orc": "orc_warrior",
    "slime": "slug",
}


def _frame_paths(name: str, suffix: str, count: int) -> list[str]:
    """Construit la liste des chemins de frames d'une animation (ex: goblin_idle_anim_f0..f3.png)."""
    return [f"{FRAMES_DIR}/{name}_{suffix}_anim_f{i}.png" for i in range(count)]


MOVE_DURATION = 0.15 # secondes pour glisser visuellement d'une case à l'autre
HURT_FLASH_DURATION = 0.15 # secondes de flash rouge quand une entité perd des PV
DEATH_FADE_DURATION = 0.5 # secondes de fondu en transparence à la mort


class GameView(BaseView):
    def __init__(self, app):
        super().__init__(app)
        
        self.font_title = pygame.font.Font(None, 64)
        self.font_normal = pygame.font.Font(None, 32)
        self.font_small = pygame.font.Font(None, 26)
        
        match = self.app.session.active_match or {}
        game_map = match.get("game_map") or {}
        layout = game_map.get("layout", [])
        
        self.map_renderer = MapRenderer(layout=layout)
        
        self.is_game_menu_open = False
        self.is_result_overlay_open = False
        
        self.player_sprites_by_player_id = {} # stocke un sprite animé différent pour chaque player
        self.player_last_position_by_id = {} # dernière position connue de chaque player, pour détecter un déplacement
        self.player_moves_by_id = {} # glissement visuel en cours de chaque player (voir _display_position)
        self.player_last_hp_by_id = {} # dernier PV connu de chaque player, pour détecter une blessure
        self.player_hurt_flash_by_id = {} # temps de flash rouge restant pour chaque player
        self.player_death_fade_by_id = {} # progression du fondu de mort de chaque player
        self.monster_sprites_by_id = {} # stocke un sprite animé différent pour chaque monstre
        self.monster_last_position_by_id = {} # dernière position connue de chaque monstre
        self.monster_moves_by_id = {} # glissement visuel en cours de chaque monstre
        self.monster_last_hp_by_id = {} # dernier PV connu de chaque monstre
        self.monster_hurt_flash_by_id = {} # temps de flash rouge restant pour chaque monstre
        self.monster_death_fade_by_id = {} # progression du fondu de mort de chaque monstre
        self.slash_effects = [] # effets de coup (SlashEffect) actuellement affichés
        
        self.resume_button = Button(
            x=WINDOW_WIDTH // 2 - 100,
            y=250,
            width=200,
            height=50,
            text="Reprendre",
            font=self.font_normal
        )
        self.save_button = Button(
            x=WINDOW_WIDTH // 2 - 100,
            y=320,
            width=200,
            height=50,
            text="Sauvegarder",
            font=self.font_normal
        )
        self.quit_button = Button(
            x=WINDOW_WIDTH // 2 - 100,
            y=390,
            width=200,
            height=50,
            text="Quitter",
            font=self.font_normal
        )
        self.result_quit_button = Button(
            x=WINDOW_WIDTH // 2 - 100,
            y=500,
            width=200,
            height=50,
            text="Quitter",
            font=self.font_normal
        )
        
        self.message_input = TextInput(
            x=20,
            y=WINDOW_HEIGHT - 60,
            width=400,
            height=40,
            font=self.font_normal,
            placeholder="envoyer un message"
        )
        
        self.message = ""
        self.controller = GameController(self.app, self)
        self.chat_is_active = False
    
    def handle_event(self, event):
        self.message_input.handle_event(event)
        
        if (self.is_result_overlay_open 
        and event.type == pygame.MOUSEBUTTONDOWN 
        and self.result_quit_button.is_clicked(event.pos)):
                    self.controller.leave_result_screen()
                    return
        
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE and self.chat_is_active == False:
                self.is_game_menu_open = not self.is_game_menu_open
                return
            
            if event.key == pygame.K_t and self.chat_is_active == False:
                self.chat_is_active = True
                self.message_input.is_active = True
    
            if event.key == pygame.K_ESCAPE and self.chat_is_active:
                self.chat_is_active = False
                self.message_input.is_active = False
                
            if event.key == pygame.K_RETURN:
                self.controller.send_chat_message()
                    
            if not self.is_game_menu_open and not self.chat_is_active:
                self.controller.handle_key(event.key)
                return
        
        if event.type == pygame.MOUSEBUTTONDOWN and self.is_game_menu_open:
                if self.resume_button.is_clicked(event.pos):
                    self.is_game_menu_open = False
                    return
                
                if self.save_button.is_clicked(event.pos):
                    self.controller.save_game()
                    return
                
                if self.quit_button.is_clicked(event.pos):
                    self.controller.end_game()
                    return


    
    def update(self, dt):
        match = self.app.session.active_match or {}
        
        if self.app.realtime_client.match_cancelled:
            self.app.realtime_client.match_cancelled = False
            self.controller.open_main_menu()
            return
        
        if match.get("status") == "ended":
            self.is_result_overlay_open = True
            self.is_game_menu_open = False
        
        players = match.get("players", [])
        self._cleanup_player_sprites(players)

        for player in players:
            player_id = player.get("player_id")
            grid_x = player.get("position_x", 0)
            grid_y = player.get("position_y", 0)

            player_sprite = self._get_player_sprite(player_id)
            self._update_entity_animation_state(
                player_id, player_sprite, grid_x, grid_y, self.player_last_position_by_id
            )
            self._advance_move(player_id, grid_x, grid_y, dt, self.player_moves_by_id)
            self._update_hurt_flash(
                player_id, player.get("player_hp", 0), (grid_x, grid_y), dt,
                self.player_last_hp_by_id, self.player_hurt_flash_by_id,
            )
            self._update_death_fade(
                player_id, not player.get("is_alive", True), dt, self.player_death_fade_by_id
            )
            player_sprite.update(dt) #fait avancer l'animation de ce joueur

        monsters = match.get("monsters", [])
        self._cleanup_monster_sprites(monsters)

        for monster in monsters:
            monster_id = monster.get("monster_instance_id")
            grid_x = monster.get("pos_x", 0)
            grid_y = monster.get("pos_y", 0)

            monster_sprite = self._get_monster_sprite(monster_id, monster.get("monster_type"))
            self._update_entity_animation_state(
                monster_id, monster_sprite, grid_x, grid_y, self.monster_last_position_by_id
            )
            self._advance_move(monster_id, grid_x, grid_y, dt, self.monster_moves_by_id)
            self._update_hurt_flash(
                monster_id, monster.get("current_hp", 0), (grid_x, grid_y), dt,
                self.monster_last_hp_by_id, self.monster_hurt_flash_by_id,
            )
            self._update_death_fade(
                monster_id, monster.get("current_state") == "dead", dt, self.monster_death_fade_by_id
            )
            monster_sprite.update(dt)

        for slash in self.slash_effects:
            slash.update(dt)
        self.slash_effects = [slash for slash in self.slash_effects if not slash.is_finished()]

    def _update_hurt_flash(self, entity_id, current_hp, grid_position, dt, last_hp_by_id, flash_by_id):
        """Démarre un flash rouge + un slash si les PV ont baissé depuis la frame d'avant, et fait s'estomper le flash."""
        last_hp = last_hp_by_id.get(entity_id)
        last_hp_by_id[entity_id] = current_hp

        if last_hp is not None and current_hp < last_hp:
            flash_by_id[entity_id] = HURT_FLASH_DURATION
            self.slash_effects.append(SlashEffect(grid_position))
        elif entity_id in flash_by_id:
            flash_by_id[entity_id] = max(0.0, flash_by_id[entity_id] - dt)

    def _update_death_fade(self, entity_id, is_dead, dt, fade_by_id):
        """Fait progresser le fondu en transparence une fois l'entité morte (jusqu'à DEATH_FADE_DURATION)."""
        if not is_dead:
            return

        fade_by_id[entity_id] = min(DEATH_FADE_DURATION, fade_by_id.get(entity_id, 0.0) + dt)

    def _death_alpha(self, entity_id, fade_by_id) -> int:
        """Transparence (255 = opaque, 0 = invisible) à appliquer selon le fondu de mort en cours."""
        if entity_id not in fade_by_id:
            return 255

        progress = fade_by_id[entity_id] / DEATH_FADE_DURATION
        return int(255 * (1 - min(progress, 1.0)))

    def _advance_move(self, entity_id, grid_x, grid_y, dt, moves_by_id):
        """
        Prépare/avance un glissement visuel vers (grid_x, grid_y) pour cette entité.
        Utilisé par _display_position() pour dessiner une position intermédiaire au lieu
        de sauter instantanément d'une case à l'autre.
        """
        move = moves_by_id.get(entity_id)

        if move is None or move["to"] != (grid_x, grid_y):
            # nouvelle case cible : on part de la position affichée actuelle (pas forcément
            # arrivée si un glissement précédent n'était pas fini), pour ne pas re-sauter
            start_from = self._display_position(entity_id, moves_by_id) if move else (grid_x, grid_y)
            move = {"from": start_from, "to": (grid_x, grid_y), "elapsed": 0.0}
            moves_by_id[entity_id] = move

        move["elapsed"] = min(move["elapsed"] + dt, MOVE_DURATION)

    def _display_position(self, entity_id, moves_by_id) -> tuple[float, float]:
        """Renvoie la position (grille, en float) à afficher pour cette entité, glissement compris."""
        move = moves_by_id.get(entity_id)

        if move is None:
            return (0, 0) # ne devrait pas arriver : _advance_move est toujours appelé avant

        progress = move["elapsed"] / MOVE_DURATION
        from_x, from_y = move["from"]
        to_x, to_y = move["to"]

        return (
            from_x + (to_x - from_x) * progress,
            from_y + (to_y - from_y) * progress,
        )

    def _update_entity_animation_state(self, entity_id, sprite, grid_x, grid_y, last_position_by_id):
        """Compare la position à celle de la frame d'avant pour savoir si l'entité marche ou est idle."""
        last_position = last_position_by_id.get(entity_id)
        last_position_by_id[entity_id] = (grid_x, grid_y)

        if last_position is None or last_position == (grid_x, grid_y):
            sprite.set_animation("idle") # garde la direction précédente
            return

        direction = self._direction_from_movement(last_position, (grid_x, grid_y))
        sprite.set_animation("walk", direction)

    def _direction_from_movement(self, from_position, to_position):
        """Déduit une direction (up/down/left/right) entre deux positions de grille."""
        from_x, from_y = from_position
        to_x, to_y = to_position

        if to_x > from_x:
            return "right"
        if to_x < from_x:
            return "left"
        if to_y > from_y:
            return "down"
        return "up"
    
    def draw(self, surface):
        match = self.app.session.active_match or {}
        
        player = self._get_current_player(match)
        if player is None:
            return
        
        # position du joueur en pixels (sans décalage écran) : sert de référence pour recentrer
        # la map et les entités autour de lui, la map étant plus grande que la fenêtre
        displayX, displayY = self._display_position(player.get("player_id"), self.player_moves_by_id)
        camera_x = displayX * self.map_renderer.TILE_SIZE
        camera_y = displayY * self.map_renderer.TILE_SIZE

        
        self.map_renderer.draw(surface, camera_x, camera_y)
        
        players = match.get("players", [])
        
        for player in players:
            player_id = player.get("player_id")
            display_x, display_y = self._display_position(player_id, self.player_moves_by_id)

            center = self.map_renderer.grid_to_pixel_center(surface, display_x, display_y, camera_x, camera_y) # convertit grille vers pixels

            player_sprite = self._get_player_sprite(player_id) # recupere le sprite lié à ce joueur
            player_sprite.draw(
                surface,
                center,
                alpha=self._death_alpha(player_id, self.player_death_fade_by_id),
                hurt_flash=self.player_hurt_flash_by_id.get(player_id, 0.0) > 0,
            )

        monsters = match.get("monsters", [])

        for monster in monsters:
            monster_id = monster.get("monster_instance_id")
            display_x, display_y = self._display_position(monster_id, self.monster_moves_by_id)

            center = self.map_renderer.grid_to_pixel_center(surface, display_x, display_y, camera_x, camera_y)

            monster_sprite = self._get_monster_sprite(monster_id, monster.get("monster_type"))
            monster_sprite.draw(
                surface,
                center,
                alpha=self._death_alpha(monster_id, self.monster_death_fade_by_id),
                hurt_flash=self.monster_hurt_flash_by_id.get(monster_id, 0.0) > 0,
            )


        for slash in self.slash_effects:
            slash_center = self.map_renderer.grid_to_pixel_center(surface, *slash.grid_position, camera_x, camera_y)
            slash.draw(surface, slash_center)

        self.draw_hud(surface, match)

        self.draw_chat_message(surface)

        if self.chat_is_active:
            self.message_input.draw(surface)

        if self.is_game_menu_open:
            self.draw_game_menu(surface)
        
        if self.is_result_overlay_open:
            self.overlay_result(surface)
            
        
    def _draw_text(self, surface, text, y, font=None):
        if font is None:
            font = self.font_normal

        text_surface = font.render(text, True, (255, 255, 255))
        text_rect = text_surface.get_rect(center=(WINDOW_WIDTH // 2, y))
        surface.blit(text_surface, text_rect)
        
    def set_message(self, message):
        self.message = message
        
    def draw_chat_message(self, surface):
        messages = self.controller.chat_messages()
        start_y = WINDOW_HEIGHT - 60 - len(messages) * 22

        for index, message in enumerate(messages):
            player_id = message.get("player_id", "?")
            text = message.get("message", "")

            line_text = f"{player_id} : {text}"
            self._draw_hud_line(surface, line_text, 20, start_y + index * 22)

    def draw_game_menu(self, surface):
        match = self.app.session.active_match or {}
        user = self.app.session.user or {}

        is_owner = user.get("user_id") == match.get("owner_user_id")
        
        overlay = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        surface.blit(overlay, (0, 0))

        title_surface = self.font_normal.render("Menu de partie", True, (255, 255, 255))
        title_rect = title_surface.get_rect(center=(WINDOW_WIDTH // 2, 200))
        surface.blit(title_surface, title_rect)

        self.resume_button.draw(surface)
        if is_owner:
            self.save_button.draw(surface)
        self.quit_button.draw(surface)
        
    def overlay_result(self, surface):
        match = self.app.session.active_match or {}
        
        overlay = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        surface.blit(overlay, (0, 0))
        
        resultat = match.get("resultat partie", "Partie terminée")
        
        title_surface = self.font_normal.render(resultat, True, (255, 255, 255))
        title_rect = title_surface.get_rect(center=(WINDOW_WIDTH // 2, 200))
        surface.blit(title_surface, title_rect)
        
        end_reason = match.get("end_reason")
        self._draw_text(surface, f"fin de partie : {end_reason}", 230, font=self.font_small)
        
        players = match.get("players", [])
        players = sorted(players, key=lambda player: player.get("score", 0), reverse=True)


        if not players:
            self._draw_text(surface, "Aucun score disponible.", 310, font=self.font_small)
        else:
            for index, player in enumerate(players):
                player_id = (
                    player.get("player_id")
                )
                
                score = player.get("player_score", 0)
                
                text = f"{index + 1}. {player_id} - {score} pts"
                self._draw_text(surface, text, 310 + index * 35, font=self.font_small)
        
        self.result_quit_button.draw(surface)
        
    def _get_current_player(self, match):
        user = self.app.session.user or {}
        user_id = user.get("user_id")
        
        for player in match.get("players", []):
            if player.get("player_id") == user_id:
                return player
        
        return None
    
    def _draw_hud_line(self, surface, text, x, y, font=None):
        if font is None:
            font = self.font_small
        
        text_surface = font.render(text, True, (255, 255, 255))
        surface.blit(text_surface, (x, y))
        
    def draw_hud(self, surface, match):
        current_player = self._get_current_player(match)
        
        monsters = match.get("monsters", [])
        alive_monsters = [
            monster for monster in monsters
            if monster.get("current_state") != "dead"
        ]
        
        panel_x = 20
        panel_y = 20
        panel_width = 260
        panel_height = 120
        
        hud_surface = pygame.Surface((panel_width, panel_height), pygame.SRCALPHA)
        hud_surface.fill((0, 0, 0, 150))
        surface.blit(hud_surface, (panel_x, panel_y))
        
        text_x = panel_x + 15
        text_y = panel_y + 15
        
        if current_player is None:
            self._draw_hud_line(surface, "Joueur : inconnu", text_x, text_y)
            return
        
        player_id = current_player.get("player_id")
        hp = current_player.get("player_hp", 0)
        score = current_player.get("player_score", 0)
        
        self._draw_hud_line(surface, f"Joueur : {player_id}", text_x, text_y)
        self._draw_hud_line(surface, f"PV : {hp}", text_x, text_y + 28)
        self._draw_hud_line(surface, f"Score : {score}", text_x, text_y + 56)
        self._draw_hud_line(surface, f"Monstres : {len(alive_monsters)}/{len(monsters)}", text_x, text_y + 84)

    
    def _create_player_sprite(self) -> EntitySprite:
        """Crée un nouveau sprite animé de joueur (knight_m), affiché à la taille d'une case."""
        return EntitySprite(
            animation_paths={
                "idle": _frame_paths("knight_m", "idle", 4),
                "walk": _frame_paths("knight_m", "run", 4),
                "attack": _frame_paths("knight_m", "hit", 1) * 3, # répétée pour que l'attaque dure assez pour se voir
            },
            default_action="idle",
            display_size=self.map_renderer.TILE_SIZE,
        )

    def _get_player_sprite(self, player_id: str | int) -> EntitySprite:
        """Retourne le sprite du joueur donné, en le créant la première fois."""
        if player_id not in self.player_sprites_by_player_id:
            self.player_sprites_by_player_id[player_id] = self._create_player_sprite() # crée le sprite si le joueur n'en a pas encore

        return self.player_sprites_by_player_id[player_id] #retourne le sprite du joueur

    def _prune_stale_entries(self, active_ids: set, *dicts: dict) -> None:
        """Supprime, dans chacun des dictionnaires donnés, les entrées dont l'id n'est plus actif."""
        for entity_dict in dicts:
            for entity_id in list(entity_dict.keys()):
                if entity_id not in active_ids:
                    del entity_dict[entity_id]

    def _cleanup_player_sprites(self, players: list[dict]) -> None:
        """Supprime tout l'état mémorisé (sprite, position, PV, flash, fondu) des joueurs qui ont quitté."""
        active_player_ids = {player.get("player_id") for player in players} # récupère les player encore active dans le match
        self._prune_stale_entries(
            active_player_ids,
            self.player_sprites_by_player_id,
            self.player_last_position_by_id,
            self.player_moves_by_id,
            self.player_last_hp_by_id,
            self.player_hurt_flash_by_id,
            self.player_death_fade_by_id,
        )

    def _create_monster_sprite(self, monster_type: str | None) -> EntitySprite:
        """Crée un sprite animé de monstre selon son type (goblin/orc/slime), affiché à la taille d'une case."""
        sprite_name = MONSTER_SPRITE_NAME_BY_TYPE.get((monster_type or "").lower(), "goblin")

        if sprite_name == "slug":
            # le slug n'a qu'une seule animation dans le pack (pas d'idle/run séparés),
            # nommée directement "slug_anim_fN.png" (pas de suffixe idle/run)
            frames = [f"{FRAMES_DIR}/slug_anim_f{i}.png" for i in range(4)]
            animation_paths = {"idle": frames, "walk": frames}
        else:
            animation_paths = {
                "idle": _frame_paths(sprite_name, "idle", 4),
                "walk": _frame_paths(sprite_name, "run", 4),
            }

        return EntitySprite(
            animation_paths=animation_paths,
            default_action="idle",
            display_size=self.map_renderer.TILE_SIZE,
        )

    def _get_monster_sprite(self, monster_id, monster_type: str | None) -> EntitySprite:
        """Retourne le sprite du monstre donné, en le créant la première fois."""
        if monster_id not in self.monster_sprites_by_id:
            self.monster_sprites_by_id[monster_id] = self._create_monster_sprite(monster_type)

        return self.monster_sprites_by_id[monster_id]

    def _cleanup_monster_sprites(self, monsters: list[dict]) -> None:
        """Supprime tout l'état mémorisé (sprite, position, PV, flash, fondu) des monstres qui ne sont plus là."""
        active_monster_ids = {monster.get("monster_instance_id") for monster in monsters}
        self._prune_stale_entries(
            active_monster_ids,
            self.monster_sprites_by_id,
            self.monster_last_position_by_id,
            self.monster_moves_by_id,
            self.monster_last_hp_by_id,
            self.monster_hurt_flash_by_id,
            self.monster_death_fade_by_id,
        )

    def trigger_local_attack(self, player_id, direction=None):
        """Lance l'anim d'attaque tout de suite (avant la réponse serveur), seulement pour le joueur local."""
        if player_id not in self.player_sprites_by_player_id:
            return

        self.player_sprites_by_player_id[player_id].set_animation("attack", direction)