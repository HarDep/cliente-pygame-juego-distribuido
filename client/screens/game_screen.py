import pygame
from client.config import *
from client.entities.player import Player
from client.entities.enemy import Enemy
from client.entities.weapon import Bullet, WeaponDisplay, Weapon
from client.entities.objects import Chest, Torch
from client.utils.resource_loader import resource_loader

class GameScreen:
    """Pantalla principal del juego en tiempo real"""
    
    def __init__(self, ui_manager):
        self.ui_manager = ui_manager
        self.game_client = ui_manager.game_client

        
        # Dimensiones del juego (del servidor)
        self.game_width = 1360
        self.game_height = 765
        
        # Entidades
        self.players = {}  # {player_id: Player}
        self.enemies = {}  # {enemy_id: Enemy}
        self.bullets = {}  # Lista de Bullet
        self.chests = {}   # {chest_id: Chest}
        self.torches = {}  # {torch_id: Torch}
        self.leaved_weapons = {}

        def player_beaten_func(player_id):
            self.players[player_id].trigger_beated()

        self.game_client.player_beaten_function = player_beaten_func

        # UI
        self.weapon_display = WeaponDisplay()
        self.font = resource_loader.get_system_font(20)
        self.big_font = resource_loader.get_system_font(36, bold=True)
        
        # Controles
        self.keys_pressed = set()
        self.last_direction = None
        
        # Mensajes
        self.message = ""
        self.message_timer = 0
        self.message_duration = 3.0
        
        # Estado
        self.game_over = False
        self.game_won = False
        
        # Cargar fondo
        try:
            self.background = resource_loader.load_image("backgrounds/bg.png")
            self.background = pygame.transform.scale(self.background, (WIDTH, HEIGHT))
        except:
            self.background = None
    
    def on_enter(self):
        """Inicializa la pantalla de juego"""
        print("🎮 Entrando a la pantalla de juego")
        
        # Obtener dimensiones del juego
        game_state = self.game_client.game_state
        self.game_width = game_state.get('game_width', 1360)
        self.game_height = game_state.get('game_height', 765)
    
    def scale_position(self, x, y, game_width, game_height):
        """Escala una posición del juego a la pantalla"""
        screen_x = int((WIDTH / game_width) * x)
        screen_y = int((HEIGHT / game_height) * y)
        return screen_x, screen_y
    
    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            self.keys_pressed.add(event.key)
        elif event.type == pygame.KEYUP:
            if event.key in self.keys_pressed:
                self.keys_pressed.remove(event.key)
            
            # Acciones puntuales
            if event.key == pygame.K_SPACE:
                self.game_client.player_shoot()
            elif event.key == pygame.K_1:
                self.game_client.change_weapon()
            elif event.key == pygame.K_2:
                self.game_client.drop_weapon()
            elif event.key == pygame.K_3:
                self.game_client.pick_weapon()
            elif event.key == pygame.K_5:
                self.game_client.open_chest()
            elif event.key == pygame.K_ESCAPE:
                self.return_to_menu()
    
    def update(self, dt):
        # Procesar movimiento continuo
        self.process_movement()
        
        # Actualizar estado desde el servidor
        self.update_from_server(dt)
        
        # Actualizar entidades
        self.update_entities(dt)
        
        # Actualizar mensaje temporal
        if self.message_timer > 0:
            self.message_timer -= dt
            if self.message_timer <= 0:
                self.message = ""
        
        # Verificar fin del juego
        self.check_game_over()
    
    def process_movement(self):
        """Procesa el movimiento continuo del jugador"""
        direction = None
        
        if pygame.K_w in self.keys_pressed or pygame.K_UP in self.keys_pressed:
            direction = 'up'
        elif pygame.K_s in self.keys_pressed or pygame.K_DOWN in self.keys_pressed:
            direction = 'down'
        elif pygame.K_a in self.keys_pressed or pygame.K_LEFT in self.keys_pressed:
            direction = 'left'
        elif pygame.K_d in self.keys_pressed or pygame.K_RIGHT in self.keys_pressed:
            direction = 'right'
            
        if direction:
            self.game_client.move_player(direction)
    
    def update_from_server(self, dt):
        """Actualiza el estado desde los eventos del servidor"""
        game_state = self.game_client.game_state
        
        # Actualizar dimensiones
        self.game_width = game_state.get('game_width', self.game_width)
        self.game_height = game_state.get('game_height', self.game_height)
        
        # Procesar nueva ola
        wave_info = game_state.get('wave_info')
        if wave_info:
            self.handle_wave_start(wave_info)
            game_state.pop('wave_info', None)
        
        # Procesar enemigos nuevos
        enemies_data = game_state.get('enemies', [])
        for enemy_data in enemies_data:
            enemy_id = enemy_data.get('id')
            if enemy_id not in self.enemies:
                self.enemies[enemy_id] = Enemy(enemy_data, self.scale_position)
        
        enemies_to_delete = []

        # Actualizar enemigos existentes
        for enemy_id, enemy in list(self.enemies.items()):
            # Buscar datos actualizados
            updated_data = next((e for e in enemies_data if e.get('id') == enemy_id), None)
            if updated_data:
                enemy.update(dt, updated_data)
            if enemy.data.get('life') <= 0:
                enemies_to_delete.append(enemy_id)
        
        for enemy_id in enemies_to_delete:
            self.enemies.pop(enemy_id, None)

        players_data = game_state.get('players', [])
        
        # Actualizar jugadores existentes
        for player_id, player in list(self.players.items()):
            # Buscar datos actualizados
            updated_data = next((p for p in players_data if p.get('id') == player_id), None)
            if updated_data:
                player.update(dt, updated_data)
        
        attacks_to_delete = []

        # Procesar ataques de enemigos
        enemy_attacks = game_state.get('enemy_attacks', [])
        for attack_data in enemy_attacks:
            id = str(attack_data.get('id'))
            if id not in self.bullets:
                attacker_id = attack_data.get('attacker_id')
                if attacker_id in self.enemies:
                    self.enemies[attacker_id].trigger_attack()
                    if attack_data.get('type') in ['melee']:
                        attacks_to_delete.append(attack_data.get('id'))
                
                # Crear bala si es disparo
                if attack_data.get('type') not in ['melee']:
                    bullet = Bullet(attack_data, self.scale_position)
                    self.bullets[id] = bullet
            else:
                self.bullets[id].update_data(attack_data)

        game_state['enemy_attacks'] = [a for a in enemy_attacks if a.get('id') not in attacks_to_delete]
        
        # Procesar ataques de jugadores
        player_attacks = game_state.get('player_attacks', [])
        for attack_data in player_attacks:
            id = str(attack_data.get('id'))
            if id not in self.bullets:
                bullet = Bullet(attack_data, self.scale_position)
                self.bullets[id] = bullet
            else:
                self.bullets[id].update_data(attack_data)
        
        # Procesar cofres generados
        if 'chests' in game_state:
            for chest_data in game_state['chests']:
                chest_id = chest_data.get('id')
                if chest_id not in self.chests:
                    self.chests[chest_id] = Chest(chest_data, self.scale_position)
        
        # Procesar cofre abierto
        if 'chest_reward' in game_state:
            reward_data = game_state['chest_reward']
            chest_id = reward_data.get('id')
            
            if chest_id in self.chests:
                self.chests[chest_id].trigger_open()
                
                # Mostrar mensaje de recompensa
                reward_type = reward_data.get('type', 'unknown')
                self.show_message(f"¡Recompensa obtenida: {reward_type}!")
                # TODO: poner recompensa
                if reward_type in ['health', 'munition']:
                    ply_data = game_state['chest_reward'].get('prefab_info')
                    self.players[ply_data.get('id')].update(dt, ply_data)
                else:
                    wp_data = game_state['chest_reward'].get('weapon_info')
                    wp = Weapon(wp_data, self.scale_position)
                    self.leaved_weapons[wp_data.get('id')] = wp
            
            game_state.pop('chest_reward', None)
        
        # Procesar acción de arma
        if 'weapon_action' in game_state:
            weapon_action = game_state['weapon_action']
            action = weapon_action.get('action')
            wp_dt = weapon_action.get('weapon_info')
            
            if action == 'change':
                self.show_message("Arma cambiada")
                self.players[self.game_client.current_profile['id']].set_current_weapon(
                    wp_dt.get('id'), wp_dt, dt)
            elif action == 'select':
                self.show_message("Arma seleccionada")
                wp = self.leaved_weapons[wp_dt.get('id')]
                self.players[self.game_client.current_profile['id']].add_weapon(wp, wp_dt, dt)
                self.leaved_weapons.pop(wp_dt.get('id'), None)
            elif action == 'leave':
                self.show_message("Arma dejada")
                wp = self.players[self.game_client.current_profile['id']].leave_weapon(wp_dt.get('id'))
                self.leaved_weapons[wp_dt.get('id')] = wp
            
            game_state.pop('weapon_action', None)
        
        # Verificar jugador derrotado
        if 'player_defeated' in game_state:
            defeated_data = game_state['player_defeated']
            defeated_id = defeated_data.get('id')
            
            if defeated_id == self.game_client.current_profile['id']:
                self.show_message("¡Has sido derrotado!")
            
            game_state.pop('player_defeated', None)
    
    def handle_wave_start(self, wave_info):
        """Maneja el inicio de una nueva ola"""
        wave = wave_info.get('wave', '1')
        wait = wave_info.get('wait_to_next', False)
        
        if wait:
            self.show_message("¡Preparándote para la ola final!", duration=5.0)
        else:
            self.show_message(f"¡Ola {wave} iniciada!")
        
        # Actualizar jugadores y objetos si se proporcionan
        if wave_info.get('players'):
            for player_data in wave_info['players']:
                player_id = player_data.get('id')
                if player_id in self.players:
                    self.players[player_id].update(0, player_data)
                else:
                    is_local = (player_id == self.game_client.current_profile['id'])
                    self.players[player_id] = Player(player_data, self.scale_position, is_local)
        
        if wave_info.get('static_objects'):
            # Limpiar objetos anteriores
            self.chests.clear()
            self.torches.clear()
            
            for obj_data in wave_info['static_objects']:
                obj_id = obj_data.get('id')
                if obj_data.get('chest_type'):
                    self.chests[obj_id] = Chest(obj_data, self.scale_position)
                else:
                    self.torches[obj_id] = Torch(obj_data, self.scale_position)
    
    def update_entities(self, dt):
        """Actualiza todas las entidades"""
        # Actualizar jugadores
        for player in self.players.values():
            player.update(dt, player.data)
        
        # Actualizar enemigos
        for enemy in self.enemies.values():
            enemy.update(dt, enemy.data)
        
        # Actualizar balas
        for bullet in self.bullets.values():
            bullet.update(self.game_width, self.game_height)
        
        # Actualizar cofres
        for chest in self.chests.values():
            chest.update(dt)
        
        # Actualizar antorchas
        for torch in self.torches.values():
            torch.update(dt)
    
    def check_game_over(self):
        """Verifica si el juego terminó"""
        game_state = self.game_client.game_state
        
        if game_state.get('game_won') is not None:
            self.game_over = True
            self.game_won = game_state.get('game_won', False)
            
            if self.game_won:
                self.show_message("¡VICTORIA! Has ganado el juego", duration=5.0)
            else:
                self.show_message("DERROTA - El juego ha terminado", duration=5.0)
    
    def show_message(self, text, duration=3.0):
        """Muestra un mensaje temporal"""
        self.message = text
        self.message_timer = duration
    
    def return_to_menu(self):
        """Vuelve al menú principal"""
        self.game_client.disconnect()
        self.ui_manager.change_state(STATE_MENU)
    
    def draw(self, surface):
        # Fondo
        if self.background:
            surface.blit(self.background, (0, 0))
        else:
            surface.fill((20, 20, 30))
        
        # Dibujar entidades en orden de profundidad
        
        # Antorchas (fondo)
        for torch in self.torches.values():
            torch.draw(surface, self.game_width, self.game_height)
        
        # Cofres
        for chest in self.chests.values():
            chest.draw(surface, self.game_width, self.game_height)

        for wp in self.leaved_weapons.values():
            wp.draw(surface, self.game_width, self.game_height)
        
        # Balas
        for bullet in self.bullets.values():
            bullet.draw(surface, self.game_width, self.game_height)
        
        # Enemigos
        for enemy in self.enemies.values():
            enemy.draw(surface, self.game_width, self.game_height)
        
        # Jugadores
        for player in self.players.values():
            player.draw(surface, self.game_width, self.game_height)
        
        # UI
        self.draw_ui(surface)
        
        # Mensaje
        if self.message:
            self.draw_message(surface)
        
        # Game Over
        if self.game_over:
            self.draw_game_over(surface)
    
    def draw_ui(self, surface):
        """Dibuja la interfaz de usuario"""
        # Obtener jugador local
        local_player_id = self.game_client.current_profile['id']
        
        if local_player_id in self.players:
            local_player = self.players[local_player_id]
            
            # Armas
            weapons = local_player.data.get('weapons', [])
            current_index = local_player.data.get('current_weapon_index', 0)
            self.weapon_display.draw(surface, weapons, current_index)
        
        # Controles (esquina superior derecha)
        self.draw_controls_hint(surface)
    
    def draw_controls_hint(self, surface):
        """Dibuja ayuda de controles"""
        controls = [
            "WASD: Mover",
            "Espacio: Disparar",
            "1: Cambiar arma",
            "2: Dejar arma",
            "3: Añadir arma",
            "5: Abrir cofre",
            "ESC: Salir"
        ]
        
        y = 10
        for control in controls:
            text = self.font.render(control, True, (200, 200, 200))
            surface.blit(text, (WIDTH - text.get_width() - 10, y))
            y += 25
    
    def draw_message(self, surface):
        """Dibuja mensaje temporal"""
        text = self.big_font.render(self.message, True, (255, 255, 100))
        
        # Fondo semi-transparente
        bg = pygame.Surface((text.get_width() + 40, text.get_height() + 20))
        bg.fill((0, 0, 0))
        bg.set_alpha(180)
        
        bg_rect = bg.get_rect(center=(WIDTH // 2, 100))
        surface.blit(bg, bg_rect)
        
        text_rect = text.get_rect(center=(WIDTH // 2, 100))
        surface.blit(text, text_rect)
    
    def draw_game_over(self, surface):
        """Dibuja pantalla de fin de juego"""
        # Overlay oscuro
        overlay = pygame.Surface((WIDTH, HEIGHT))
        overlay.set_alpha(200)
        overlay.fill((0, 0, 0))
        surface.blit(overlay, (0, 0))
        
        # Texto
        if self.game_won:
            text = "¡VICTORIA!"
            color = (0, 255, 0)
        else:
            text = "DERROTA"
            color = (255, 0, 0)
        
        title = resource_loader.get_system_font(72, bold=True).render(text, True, color)
        title_rect = title.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 50))
        surface.blit(title, title_rect)
        
        # Instrucciones
        instruction = self.big_font.render("Presiona ESC para volver al menú", True, WHITE)
        inst_rect = instruction.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 50))
        surface.blit(instruction, inst_rect)
