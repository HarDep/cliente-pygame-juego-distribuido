import pygame
import os

class Animation:
    """Clase para manejar animaciones de sprites"""
    
    def __init__(self, frames, frame_duration=0.1):
        self.frames = frames
        self.frame_duration = frame_duration
        self.current_frame = 0
        self.elapsed_time = 0
        self.playing = False
        self.loop = True
        
    def update(self, dt):
        """Actualiza la animación"""
        if not self.playing or len(self.frames) == 0:
            return
        
        self.elapsed_time += dt
        
        if self.elapsed_time >= self.frame_duration:
            self.elapsed_time = 0
            self.current_frame += 1
            
            if self.current_frame >= len(self.frames):
                if self.loop:
                    self.current_frame = 0
                else:
                    self.current_frame = len(self.frames) - 1
                    self.playing = False
    
    def play(self, loop=True):
        """Inicia la animación"""
        self.playing = True
        self.loop = loop
        self.current_frame = 0
        self.elapsed_time = 0
    
    def stop(self):
        """Detiene la animación"""
        self.playing = False
        self.current_frame = 0
    
    def get_current_frame(self):
        """Obtiene el frame actual"""
        if len(self.frames) == 0:
            return None
        return self.frames[self.current_frame]


class AnimationController:
    """Controlador de múltiples animaciones"""
    
    def __init__(self):
        self.animations = {}
        self.current_animation = None
        self.default_animation = None
    
    def add_animation(self, name, animation):
        """Añade una animación"""
        self.animations[name] = animation
        if self.default_animation is None:
            self.default_animation = name
    
    def play(self, name, loop=True):
        """Reproduce una animación"""
        if name in self.animations:
            # Detener animación actual
            if self.current_animation and self.current_animation in self.animations:
                self.animations[self.current_animation].stop()
            
            self.current_animation = name
            self.animations[name].play(loop)
    
    def update(self, dt):
        """Actualiza la animación actual"""
        if self.current_animation and self.current_animation in self.animations:
            self.animations[self.current_animation].update(dt)
    
    def get_current_frame(self):
        """Obtiene el frame actual"""
        if self.current_animation and self.current_animation in self.animations:
            return self.animations[self.current_animation].get_current_frame()
        elif self.default_animation and self.default_animation in self.animations:
            return self.animations[self.default_animation].get_current_frame()
        return None
    
    def get_animation(self, name):
        """Obtiene una animación por nombre"""
        return self.animations.get(name)


def load_animation_frames(folder_path, scale=1.0):
    """Carga frames de animación desde una carpeta"""
    frames = []
    
    if not os.path.exists(folder_path):
        print(f"⚠️ Carpeta no encontrada: {folder_path}")
        return frames
    
    # Obtener archivos PNG ordenados
    files = sorted([f for f in os.listdir(folder_path) if f.endswith('.png') and f != 'idle.png'])
    
    for filename in files:
        path = os.path.join(folder_path, filename)
        try:
            image = pygame.image.load(path).convert_alpha()
            if scale != 1.0:
                new_size = (int(image.get_width() * scale), int(image.get_height() * scale))
                image = pygame.transform.scale(image, new_size)
            frames.append(image)
        except Exception as e:
            print(f"❌ Error cargando {path}: {e}")
    
    return frames


def load_idle_frame(folder_path, scale=1.0):
    """Carga el frame idle de una carpeta"""
    idle_path = os.path.join(folder_path, 'idle.png')
    
    if os.path.exists(idle_path):
        try:
            image = pygame.image.load(idle_path).convert_alpha()
            if scale != 1.0:
                new_size = (int(image.get_width() * scale), int(image.get_height() * scale))
                image = pygame.transform.scale(image, new_size)
            return image
        except Exception as e:
            print(f"❌ Error cargando idle frame {idle_path}: {e}")
    
    return None


def create_animation_from_folder(folder_path, frame_duration=0.1, scale=1.0):
    """Crea una animación desde una carpeta"""
    frames = load_animation_frames(folder_path, scale)
    if not frames:
        # Si no hay frames, intentar cargar el idle
        idle = load_idle_frame(folder_path, scale)
        if idle:
            frames = [idle]
    
    return Animation(frames, frame_duration)
