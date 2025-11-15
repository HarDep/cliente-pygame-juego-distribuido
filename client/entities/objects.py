import pygame
import os
from client.config import RESOURCES_FOLDER
from client.utils.animation import AnimationController, create_animation_from_folder
from client.utils.resource_loader import resource_loader

class Chest:
    """Representa un cofre en el juego"""
    
    def __init__(self, chest_data, scale_func):
        self.data = chest_data
        self.scale_func = scale_func
        
        # Animación
        self.anim_controller = AnimationController()
        self.load_animations()
        self.load_image()
        
        self.is_opening = False
        self.opened = False
        
        # Efecto de parpadeo
        self.blink_timer = 0
        self.blink_visible = True

        self.show_timer = 0

    def load_image(self):
        """Carga la imagen de regalo del cofre"""
        pass
        chest_type = self.data.get('chest_type')
        if chest_type in ['munition', 'health']:
            name = chest_type.capitalize()
            self.image = resource_loader.load_image(f'objects/{name}/idle.png', scale=0.2)
        else:
            # TODO: weapon
            self.image = None
    
    def load_animations(self):
        """Carga las animaciones del cofre"""
        chest_folder = os.path.join(RESOURCES_FOLDER, "objects", "Chest", "Open-Chest-Animation")
        
        # Animación de apertura
        anim = create_animation_from_folder(chest_folder, frame_duration=0.1, scale=0.2)
        self.anim_controller.add_animation('open', anim)
    
    def trigger_open(self):
        """Activa la animación de apertura"""
        if not self.is_opening and not self.opened:
            self.anim_controller.play('open', loop=False)
            self.is_opening = True
    
    def update(self, dt):
        """Actualiza el cofre"""
        self.anim_controller.update(dt)
        
        # Verificar si terminó la animación
        if self.is_opening:
            open_anim = self.anim_controller.get_animation('open')
            if open_anim and not open_anim.playing:
                self.opened = True
                self.is_opening = False
        
        # Parpadeo
        self.blink_timer += dt
        if self.blink_timer >= 0.2:
            self.blink_timer = 0
            self.blink_visible = not self.blink_visible

        if self.opened:
            self.show_timer += dt
    
    def draw(self, surface, game_width, game_height):
        """Dibuja el cofre"""
        if self.show_timer >= 0.5:
            return
        x = self.data.get('x', 0)
        y = self.data.get('y', 0)
        
        screen_x, screen_y = self.scale_func(x, y, game_width, game_height)
        
        # Obtener dimensiones
        max_dims = self.data.get('max_dimensions', {})
        frame_width, frame_height = max_dims.get('base', (62, 64))
        
        # Calcular tamaño escalado
        screen_width = int((surface.get_width() / game_width) * frame_width)
        screen_height = int((surface.get_height() / game_height) * frame_height)
        
        # Obtener frame
        frame = self.anim_controller.get_current_frame()
        
        if frame:
            # Escalar
            scaled_frame = pygame.transform.scale(frame, (screen_width, screen_height))
            
            # Aplicar parpadeo
            if not self.blink_visible:
                scaled_frame.set_alpha(110)
            else:
                scaled_frame.set_alpha(160)
            
            # Centrar
            draw_x = screen_x - screen_width // 2
            draw_y = screen_y - screen_height // 2
            
            surface.blit(scaled_frame, (draw_x, draw_y))
        
            if self.opened and self.image:
                # mostrar imagen
                if self.image:
                    # Escalar
                    img_width, img_height = max_dims.get(self.data.get('chest_type'), (62, 64))
                    img_screen_width = int((surface.get_width() / game_width) * img_width)
                    img_screen_height = int((surface.get_height() / game_height) * img_height)
                    scaled_frame = pygame.transform.scale(self.image, (img_screen_width, img_screen_height))
                    
                    surface.blit(scaled_frame, (draw_x, draw_y))

class Torch:
    """Representa una antorcha en el juego"""
    
    def __init__(self, torch_data, scale_func):
        self.data = torch_data
        self.scale_func = scale_func
        
        # Animación
        self.anim_controller = AnimationController()
        self.load_animations()
        
        # Iniciar animación
        self.anim_controller.play('burn', loop=True)
    
    def load_animations(self):
        """Carga las animaciones de la antorcha"""
        torch_folder = os.path.join(RESOURCES_FOLDER, "objects", "Torch", "Torch-Light-Animation")
        
        anim = create_animation_from_folder(torch_folder, frame_duration=0.1, scale=0.2)
        self.anim_controller.add_animation('burn', anim)
    
    def update(self, dt):
        """Actualiza la antorcha"""
        self.anim_controller.update(dt)
    
    def draw(self, surface, game_width, game_height):
        """Dibuja la antorcha"""
        x = self.data.get('x', 0)
        y = self.data.get('y', 0)
        
        screen_x, screen_y = self.scale_func(x, y, game_width, game_height)
        
        # Obtener dimensiones
        max_dims = self.data.get('max_dimensions', {})
        frame_width, frame_height = max_dims.get('base', (140, 140))
        
        # Calcular tamaño escalado
        screen_width = int((surface.get_width() / game_width) * frame_width)
        screen_height = int((surface.get_height() / game_height) * frame_height)
        
        # Obtener frame
        frame = self.anim_controller.get_current_frame()
        
        if frame:
            # Escalar
            scaled_frame = pygame.transform.scale(frame, (screen_width, screen_height))
            
            # Centrar
            draw_x = screen_x - screen_width // 2
            draw_y = screen_y - screen_height // 2
            
            surface.blit(scaled_frame, (draw_x, draw_y))
