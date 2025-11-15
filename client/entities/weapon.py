import pygame
from client.utils.resource_loader import resource_loader
import os
from client.config import RESOURCES_FOLDER
from client.utils.animation import AnimationController, create_animation_from_folder

class Bullet:
    """Representa un disparo/ataque en el juego"""

    weapon_nums = {
        'submachine': 1,
        'rifle': 2,
        'shotgun': 3,
        'raygun': 4
    }

    enemies_shoot = {
        'enemy_3_shoot': 'enemy_type_3/ray_shadow.png',
        'final_enemy_shoot': 'enemy_type_4/ray_light.png'
    }
    
    def __init__(self, attack_data, scale_func):
        self.data = attack_data
        self.scale_func = scale_func
        self.image = None
        self.load_image()
    
    def load_image(self):
        """Carga la imagen del disparo"""
        attack_type = self.data.get('type', 'submachine')

        print(self.data)
        # Crear superficie simple para el disparo
        if 'enemy' in attack_type:
            path = self.enemies_shoot[attack_type]
            self.image = resource_loader.load_image(f'enemies/{path}', 
                                                    scale=0.2)
        else:
            n = self.weapon_nums[attack_type]
            # Disparos de enemigos
            self.image = resource_loader.load_image(f'weapons/weapon_{n}-{attack_type}/bullet.png', 
                                                    scale=0.2)

    def update_data(self, data):
        self.data.update(data)
    
    def update(self, game_width, game_height):
        """Actualiza la posición del disparo"""
        if not self.data.get('alive', True):
            return

        # Verificar si salió de los límites
        x = self.data.get('x', 0)
        y = self.data.get('y', 0)
        
        if x < 0 or x > game_width or y < 0 or y > game_height:
            self.data['alive'] = False
    
    def draw(self, surface, game_width, game_height):
        """Dibuja el disparo"""
        if not self.data.get('alive', True) or not self.image:
            return
        
        x = self.data.get('x', 0)
        y = self.data.get('y', 0)
        
        screen_x, screen_y = self.scale_func(x, y, game_width, game_height)
        
        # Obtener dimensiones
        max_dims = self.data.get('max_dimensions', {})
        frame_width, frame_height = max_dims.get(self.data.get('direction', 'right'), (100, 100))
        
        # Calcular tamaño escalado
        screen_width = int((surface.get_width() / game_width) * frame_width)
        screen_height = int((surface.get_height() / game_height) * frame_height)

        # Escalar
        scaled_frame = pygame.transform.scale(self.image, (screen_width, screen_height))
        
        # Dibujar imagen centrada
        rect = self.image.get_rect(center=(screen_x, screen_y))
        surface.blit(scaled_frame, rect)

class WeaponDisplay:
    """Muestra información de armas del jugador"""
    
    def __init__(self):
        self.font = resource_loader.get_system_font(14)
        self.title_font = resource_loader.get_system_font(16, bold=True)
    
    def draw(self, surface, weapons, current_weapon_index):
        """Dibuja la información de armas"""
        if not weapons:
            return
        
        # Título
        title = self.title_font.render("ARMAS", True, (255, 255, 255))
        surface.blit(title, (10, 40))
        
        # Listar armas
        y = 65
        
        for i, weapon in enumerate(weapons):
            is_selected = (i == current_weapon_index)
            self.draw_weapon_info(surface, weapon, 10, y, is_selected)
            y += 45
    
    def draw_weapon_info(self, surface, weapon, x, y, selected):
        """Dibuja información de un arma"""
        # Fondo
        bg_color = (60, 60, 60, 200) if selected else (40, 40, 40, 150)
        border_color = (255, 255, 255) if selected else (100, 100, 100)
        
        bg_surface = pygame.Surface((120, 40), pygame.SRCALPHA)
        bg_surface.fill(bg_color)
        pygame.draw.rect(bg_surface, border_color, bg_surface.get_rect(), 1)
        surface.blit(bg_surface, (x, y))
        
        # Nombre del arma
        weapon_type = weapon.get('type', 'Unknown')
        name_text = weapon_type.capitalize()
        name = self.font.render(name_text, True, (255, 255, 255))
        surface.blit(name, (x + 5, y + 2))
        
        # Munición
        remaining = weapon.get('remaining_munition', 0)
        max_ammo = weapon.get('max_munition', 100)
        ammo_text = f"{remaining}/{max_ammo}"
        ammo = self.font.render(ammo_text, True, (255, 255, 255))
        surface.blit(ammo, (x + 5, y + 20))


class Weapon:
    """Representa una arma en el juego"""
    
    def __init__(self, weapon_data, scale_func):
        self.data = weapon_data
        self.scale_func = scale_func
        self.type = weapon_data.get('type')
        
        # Controlador de animaciones
        self.anim_controller = AnimationController()
        self.attack_controller = AnimationController()
        self.load_animations()
        
        self.is_attacking = False
        self.font = resource_loader.get_system_font(12)
    
    def load_animations(self):
        """Carga las animaciones del arma"""
        weapon_folders = {
            'submachine': 'weapon_1-submachine',
            'rifle': 'weapon_2-rifle',
            'shotgun': 'weapon_3-shotgun',
            'raygun': 'weapon_4-raygun'
        }
        
        folder_name = weapon_folders.get(self.type, 'weapon_1-submachine')
        weapon_folder = os.path.join(RESOURCES_FOLDER, "weapons", folder_name)
        wp_folder = os.path.join("weapons", folder_name)
        
        # Imagenes de movimiento
        self.images = {}
        for direction in ['left', 'right', 'up', 'down']:
            dir = 'backward' if direction == 'up' else 'forward' if direction == 'down' else direction
            name = f"{self.type}-{dir}_view"
            path = f'{wp_folder}/{name}.png'
            self.images[direction] = resource_loader.load_image(path, scale=0.2)
        
        # Animaciones de ataque
        
        for direction in ['left', 'right', 'up', 'down']:
            dir = 'backward' if direction == 'up' else 'forward' if direction == 'down' else direction
            attack_folder = f"{folder_name}-animation-{dir}_shooting"
            folder_path = os.path.join(weapon_folder, attack_folder)
            anim = create_animation_from_folder(folder_path, frame_duration=0.1, scale=0.2)
            self.attack_controller.add_animation(direction, anim)
    
    def update(self, dt, wp_data, direction = 'right'):
        """Actualiza el enemigo con datos del servidor"""
        self.data.update(wp_data)
        
        # Actualizar animación
        
        if self.is_attacking:
            self.attack_controller.update(dt)
            # Verificar si terminó la animación
            attack_anim = self.attack_controller.get_animation(direction)
            if attack_anim and not attack_anim.playing:
                self.is_attacking = False
    
    def trigger_attack(self, direction):
        """Activa la animación de ataque"""
        self.attack_controller.play(direction, loop=False)
        self.is_attacking = True
    
    def draw(self, surface, game_width, game_height, direction = 'right'):
        """Dibuja el arma en la pantalla"""
        # Calcular posición escalada
        x = self.data.get('x', 0)
        y = self.data.get('y', 0)
        
        screen_x, screen_y = self.scale_func(x, y, game_width, game_height)
        
        # Obtener dimensiones
        max_dims = self.data.get('max_dimensions', {})
        frame_width, frame_height = max_dims.get(direction, (100, 100))
        
        # Calcular tamaño escalado
        screen_width = int((surface.get_width() / game_width) * frame_width)
        screen_height = int((surface.get_height() / game_height) * frame_height)
        
        # Obtener frame
        if self.is_attacking:
            frame = self.attack_controller.get_current_frame()
            # Escalar frame
            scaled_frame = pygame.transform.scale(frame, (screen_width, screen_height))
            
            # Centrar en posición
            draw_x = screen_x - screen_width // 2
            draw_y = screen_y - screen_height // 2
            
            surface.blit(scaled_frame, (draw_x, draw_y))
        else:
            frame = self.images.get(direction)
            if frame:
                # Escalar frame
                scaled_frame = pygame.transform.scale(frame, (screen_width, screen_height))

                # Centrar en posición
                draw_x = screen_x - screen_width // 2
                draw_y = screen_y - screen_height // 2
                
                surface.blit(scaled_frame, (draw_x, draw_y))
