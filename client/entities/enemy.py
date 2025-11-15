import pygame
import os
from client.config import RESOURCES_FOLDER
from client.utils.animation import AnimationController, create_animation_from_folder
from client.utils.resource_loader import resource_loader

class Enemy:
    """Representa un enemigo en el juego"""
    
    def __init__(self, enemy_data, scale_func):
        self.data = enemy_data
        self.scale_func = scale_func
        self.type = enemy_data.get('type')
        
        # Controlador de animaciones
        self.anim_controller = AnimationController()
        self.attack_controller = AnimationController()
        self.load_animations()
        
        self.is_attacking = False
        self.font = resource_loader.get_system_font(12)
        
        # Efecto de parpadeo
        self.blink_timer = 0
        self.blink_visible = True
    
    def load_animations(self):
        """Carga las animaciones del enemigo"""
        enemy_folders = {
            'type1': 'enemy_type_1',
            'type2': 'enemy_type_2',
            'type3': 'enemy_type_3',
            'final': 'enemy_type_4'
        }
        
        folder_name = enemy_folders.get(self.type, 'enemy_type_1')
        enemy_folder = os.path.join(RESOURCES_FOLDER, "enemies", folder_name)
        
        # Animaciones de movimiento
        for direction in ['left', 'right']:
            folder_path = os.path.join(enemy_folder, direction)
            anim = create_animation_from_folder(folder_path, frame_duration=0.15, scale=0.2)
            self.anim_controller.add_animation(direction, anim)
        
        # Animaciones de ataque
        type_names = {
            'type1': 'shadow_knight',
            'type2': 'shadow_jester',
            'type3': 'shadow_wizard',
            'final': 'shadow_king'
        }
        
        type_name = type_names.get(self.type, 'shadow_knight')
        
        for direction in ['left', 'right']:
            attack_folder = f"{type_name}-animation-{direction}_attacking"
            folder_path = os.path.join(enemy_folder, attack_folder)
            anim = create_animation_from_folder(folder_path, frame_duration=0.1, scale=0.2)
            self.attack_controller.add_animation(direction, anim)
        
        # Iniciar animación
        frame_dir = self.data.get('frame_direction', 'right')
        self.anim_controller.play(frame_dir, loop=True)
    
    def update(self, dt, enemy_data):
        """Actualiza el enemigo con datos del servidor"""
        if self.data.get('life', 0) <= 0:
            return
        self.data.update(enemy_data)
        
        # Actualizar animación
        frame_dir = self.data.get('frame_direction', 'right')
        
        if self.is_attacking:
            self.attack_controller.update(dt)
            # Verificar si terminó la animación
            attack_anim = self.attack_controller.get_animation(frame_dir)
            if attack_anim and not attack_anim.playing:
                self.is_attacking = False
        else:
            self.anim_controller.play(frame_dir, loop=True)
            self.anim_controller.update(dt)
        
        # Actualizar parpadeo
        self.blink_timer += dt
        if self.blink_timer >= 0.2:
            self.blink_timer = 0
            self.blink_visible = not self.blink_visible
    
    def trigger_attack(self):
        """Activa la animación de ataque"""
        if self.data.get('life', 0) <= 0:
            return
        frame_dir = self.data.get('frame_direction', 'right')
        self.attack_controller.play(frame_dir, loop=False)
        self.is_attacking = True
    
    def draw(self, surface, game_width, game_height):
        """Dibuja el enemigo"""
        if self.data.get('life', 0) <= 0:
            return
        # Calcular posición escalada
        x = self.data.get('x', 0)
        y = self.data.get('y', 0)
        frame_dir = self.data.get('frame_direction', 'right')
        
        screen_x, screen_y = self.scale_func(x, y, game_width, game_height)
        
        # Obtener dimensiones
        max_dims = self.data.get('max_dimensions', {})
        frame_width, frame_height = max_dims.get(frame_dir, (100, 100))
        
        # Calcular tamaño escalado
        screen_width = int((surface.get_width() / game_width) * frame_width)
        screen_height = int((surface.get_height() / game_height) * frame_height)
        
        # Obtener frame
        if self.is_attacking:
            frame = self.attack_controller.get_current_frame()
        else:
            frame = self.anim_controller.get_current_frame()
        
        if frame:
            # Escalar frame
            scaled_frame = pygame.transform.scale(frame, (screen_width, screen_height))
            
            # Aplicar efecto de parpadeo (transparencia)
            if not self.blink_visible:
                scaled_frame.set_alpha(130)
            else:
                scaled_frame.set_alpha(180)
            
            # Centrar en posición
            draw_x = screen_x - screen_width // 2
            draw_y = screen_y - screen_height // 2
            
            surface.blit(scaled_frame, (draw_x, draw_y))
        
        # Dibujar barra de vida
        self.draw_health_bar(surface, screen_x, screen_y - screen_height // 2 - 15)
    
    def draw_health_bar(self, surface, x, y):
        """Dibuja la barra de vida del enemigo"""
        life = self.data.get('life', 0)
        max_life = self.data.get('max_life', 100)
        
        if max_life <= 0:
            return
        
        bar_width = 50
        bar_height = 6
        
        # Fondo
        bg_rect = pygame.Rect(x - bar_width // 2, y, bar_width, bar_height)
        pygame.draw.rect(surface, (70, 70, 70), bg_rect)
        
        # Vida
        life_width = int((life / max_life) * bar_width)
        
        if life / max_life > 0.7:
            color = (255, 0, 0)
        elif life / max_life > 0.3:
            color = (255, 128, 0)
        else:
            color = (128, 0, 0)
        
        life_rect = pygame.Rect(x - bar_width // 2, y, life_width, bar_height)
        pygame.draw.rect(surface, color, life_rect)
        
        # Borde
        pygame.draw.rect(surface, (0, 0, 0), bg_rect, 1)
