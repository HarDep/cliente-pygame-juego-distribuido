import pygame
import os
import requests
from io import BytesIO
from client.config import RESOURCES_FOLDER
from client.utils.animation import AnimationController, create_animation_from_folder
from client.utils.resource_loader import resource_loader
from client.entities.weapon import Weapon

class Player:
    """Representa un jugador en el juego"""
    
    def __init__(self, player_data, scale_func, is_local_player=False):
        self.data = player_data
        self.scale_func = scale_func
        self.is_local_player = is_local_player
        
        # Controlador de animaciones
        self.anim_controller = AnimationController()
        self.beaten_controller = AnimationController()
        self.load_animations()
        
        # Avatar
        self.avatar = None
        self.load_avatar()
        
        self.is_beated = False
        self.font = resource_loader.get_system_font(12)

        self.weapons = [Weapon(dt, self.scale_func) for dt in self.data.get('weapons', [])]
    
    def load_animations(self):
        """Carga las animaciones del jugador"""
        char_folder = os.path.join(RESOURCES_FOLDER, "character - Chester")
        
        # Direcciones de movimiento
        directions_walking = {
            'up': 'Chester-animation-walking_backward',
            'down': 'Chester-animation-walking_forward',
            'left': 'Chester-animation-walking_left',
            'right': 'Chester-animation-walking_right'
        }
        
        for direction, folder_name in directions_walking.items():
            folder_path = os.path.join(char_folder, folder_name)
            anim = create_animation_from_folder(folder_path, frame_duration=0.1, scale=0.2)
            self.anim_controller.add_animation(f'walk_{direction}', anim)

        directions_beaten = {
            'up': 'Chester-animation-beaten_backward',
            'down': 'Chester-animation-beaten_forward',
            'left': 'Chester-animation-beaten_left',
            'right': 'Chester-animation-beaten_right'
        }
        
        for direction, folder_name in directions_beaten.items():
            folder_path = os.path.join(char_folder, folder_name)
            anim = create_animation_from_folder(folder_path, frame_duration=0.1, scale=0.2)
            self.beaten_controller.add_animation(f'beaten_{direction}', anim)
        
        # Idle por defecto
        dir = self.data.get('direction', 'right')
        self.anim_controller.play(f'walk_{dir}', loop=True)
    
    def load_avatar(self):
        """Carga el avatar del jugador"""
        if 'avatar_url' in self.data:
            try:
                response = requests.get(self.data['avatar_url'])
                if response.status_code == 200:
                    image_data = BytesIO(response.content)
                    self.avatar = pygame.image.load(image_data).convert_alpha()
                    self.avatar = pygame.transform.scale(self.avatar, (30, 30))
            except:
                pass

    def trigger_beated(self):
        if self.data.get('life', 0) <= 0:
            return
        direction = self.data.get('direction', 'right')
        self.beaten_controller.play(f'beaten_{direction}', loop=False)
        self.is_beated = True
        self.weapons[self.data.get('weapon_index', 0)].trigger_attack(direction)

    def set_current_weapon(self, wp_id, wp_data, dt):
        for weapon in self.weapons:
            if weapon.data.get('id') == wp_id:
                weapon.update(dt, wp_data, self.data.get('direction', 'right'))
                self.data['weapon_index'] = self.weapons.index(weapon)

    def add_weapon(self, wp, wp_data, dt):
        self.weapons.append(wp)
        wp.update(dt, wp_data, self.data.get('direction', 'right'))

    def leave_weapon(self, wp_id):
        for weapon in self.weapons:
            if weapon.data.get('id') == wp_id:
                self.weapons.remove(weapon)
                if self.data.get('weapon_index', 0) >= len(self.weapons):
                    self.data['weapon_index'] = len(self.weapons) - 1
                return weapon
    
    def update(self, dt, player_data):
        """Actualiza el jugador con datos del servidor"""
        if self.data.get('life', 0) <= 0:
            return
        self.data.update(player_data)
        
        # Actualizar animación según dirección
        direction = self.data.get('direction', 'right')
        if self.is_beated:
            self.beaten_controller.update(dt)
            # Verificar si terminó la animación
            beaten_anim = self.beaten_controller.get_animation(f'beaten_{direction}')
            if beaten_anim and not beaten_anim.playing:
                self.is_beated = False
        else:
            self.anim_controller.play(f'walk_{direction}', loop=True)
            self.anim_controller.update(dt)

        for weapon in self.weapons:
            wp_data = next((wp for wp in player_data.get('weapons', []) if wp.get('id') == weapon.data.get('id')), None)
            if wp_data:
                weapon.update(dt, wp_data, direction)
    
    def draw(self, surface, game_width, game_height):
        """Dibuja el jugador"""
        if self.data.get('life', 0) <= 0:
            return
        # Calcular posición escalada
        x = self.data.get('x', 0)
        y = self.data.get('y', 0)
        direction = self.data.get('direction', 'right')
        
        screen_x, screen_y = self.scale_func(x, y, game_width, game_height)
        
        # Obtener dimensiones del frame
        max_dims = self.data.get('max_dimensions', {})
        frame_width, frame_height = max_dims.get(direction, (40, 80))
        
        # Calcular tamaño escalado
        screen_width = int((surface.get_width() / game_width) * frame_width)
        screen_height = int((surface.get_height() / game_height) * frame_height)
        
        # Dibujar frame actual
        # Obtener frame
        if self.is_beated:
            frame = self.beaten_controller.get_current_frame()
        else:
            frame = self.anim_controller.get_current_frame()
        
        if frame:
            # Escalar frame
            scaled_frame = pygame.transform.scale(frame, (screen_width, screen_height))
            
            # Centrar en posición
            draw_x = screen_x - screen_width // 2
            draw_y = screen_y - screen_height // 2
            
            surface.blit(scaled_frame, (draw_x, draw_y))

        # Dibujar arma
        self.weapons[self.data.get('weapon_index', 0)].draw(surface, game_width, game_height, direction)
        
        # Dibujar barra de vida
        self.draw_health_bar(surface, screen_x, screen_y - screen_height // 2 - 20)
        
        # Si es el jugador local, dibujar indicador
        if self.is_local_player:
            self.draw_local_indicator(surface, screen_x, screen_y - screen_height // 2 - 35)
    
    def draw_health_bar(self, surface, x, y):
        """Dibuja la barra de vida"""
        life = self.data.get('life', 0)
        max_life = self.data.get('max_life', 100)
        
        if max_life <= 0:
            return
        
        bar_width = 60
        bar_height = 8
        
        # Fondo
        bg_rect = pygame.Rect(x - bar_width // 2, y, bar_width, bar_height)
        pygame.draw.rect(surface, (70, 70, 70), bg_rect)
        
        # Vida
        life_width = int((life / max_life) * bar_width)
        
        if life / max_life > 0.7:
            color = (0, 255, 0)
        elif life / max_life > 0.3:
            color = (255, 255, 0)
        else:
            color = (255, 0, 0)
        
        life_rect = pygame.Rect(x - bar_width // 2, y, life_width, bar_height)
        pygame.draw.rect(surface, color, life_rect)
        
        # Borde
        pygame.draw.rect(surface, (0, 0, 0), bg_rect, 1)
        
        # Texto de vida
        health_text = f"{life}/{max_life}"
        text_surface = self.font.render(health_text, True, (255, 255, 255))
        text_rect = text_surface.get_rect(center=(x, y - 10))
        
        # Fondo del texto
        bg = pygame.Surface((text_surface.get_width() + 4, text_surface.get_height() + 2))
        bg.fill((0, 0, 0))
        bg.set_alpha(180)
        surface.blit(bg, (text_rect.x - 2, text_rect.y - 1))
        
        surface.blit(text_surface, text_rect)
        
        # Avatar
        if self.avatar:
            avatar_x = x + bar_width // 2 + 15
            avatar_y = y - 11
            
            # Círculo de fondo
            pygame.draw.circle(surface, (255, 255, 255), (int(avatar_x), int(avatar_y)), 16)
            pygame.draw.circle(surface, (0, 0, 0), (int(avatar_x), int(avatar_y)), 16, 2)
            
            # Avatar
            avatar_rect = self.avatar.get_rect(center=(avatar_x, avatar_y))
            surface.blit(self.avatar, avatar_rect)
    
    def draw_local_indicator(self, surface, x, y):
        """Dibuja indicador de jugador local"""
        # Triángulo rojo apuntando hacia abajo
        points = [
            (x, y),
            (x - 8, y - 15),
            (x + 8, y - 15)
        ]
        pygame.draw.polygon(surface, (255, 0, 0), points)
        pygame.draw.polygon(surface, (255, 255, 255), points, 2)
