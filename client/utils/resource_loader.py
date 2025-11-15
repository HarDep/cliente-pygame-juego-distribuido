import pygame
import os
from client.config import RESOURCES_FOLDER

class ResourceLoader:
    """Cargador centralizado de recursos del juego"""
    
    def __init__(self):
        self.images = {}
        self.sounds = {}
        self.fonts = {}
    
    def load_image(self, path, scale=None, size=None):
        """Carga una imagen y la almacena en caché"""
        full_path = os.path.join(RESOURCES_FOLDER, path)
        
        if full_path in self.images:
            return self.images[full_path]
        
        try:
            image = pygame.image.load(full_path).convert_alpha()
            
            if scale:
                new_size = (int(image.get_width() * scale), int(image.get_height() * scale))
                image = pygame.transform.scale(image, new_size)
            elif size:
                image = pygame.transform.scale(image, size)
            
            self.images[full_path] = image
            return image
        except Exception as e:
            print(f"❌ Error cargando imagen {full_path}: {e}")
            # Retornar superficie vacía como fallback
            return pygame.Surface((50, 50))
    
    def load_sound(self, path):
        """Carga un sonido y lo almacena en caché"""
        full_path = os.path.join(RESOURCES_FOLDER, path)
        
        if full_path in self.sounds:
            return self.sounds[full_path]
        
        try:
            sound = pygame.mixer.Sound(full_path)
            self.sounds[full_path] = sound
            return sound
        except Exception as e:
            print(f"❌ Error cargando sonido {full_path}: {e}")
            return None
    
    def load_font(self, name, size):
        """Carga una fuente"""
        key = f"{name}_{size}"
        
        if key in self.fonts:
            return self.fonts[key]
        
        try:
            if name:
                font_path = os.path.join(RESOURCES_FOLDER, "fonts", name)
                font = pygame.font.Font(font_path, size)
            else:
                font = pygame.font.SysFont("Arial", size)
            
            self.fonts[key] = font
            return font
        except Exception as e:
            print(f"❌ Error cargando fuente {name}: {e}")
            return pygame.font.SysFont("Arial", size)
    
    def get_system_font(self, size, bold=False):
        """Obtiene una fuente del sistema"""
        key = f"system_{size}_{bold}"
        
        if key in self.fonts:
            return self.fonts[key]
        
        font = pygame.font.SysFont("Arial", size, bold=bold)
        self.fonts[key] = font
        return font
    
    def play_sound(self, path, volume=1.0):
        """Reproduce un sonido"""
        sound = self.load_sound(path)
        if sound:
            sound.set_volume(volume)
            sound.play()
    
    def clear_cache(self):
        """Limpia el caché de recursos"""
        self.images.clear()
        self.sounds.clear()
        self.fonts.clear()


# Instancia global del cargador
resource_loader = ResourceLoader()
