import pygame
from client.config import *
from client.utils.resource_loader import resource_loader

class InputBox:
    """Caja de entrada de texto"""
    
    def __init__(self, x, y, width, height, placeholder="", password=False):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = ""
        self.placeholder = placeholder
        self.password = password
        self.active = False
        self.font = resource_loader.get_system_font(24)
        self.color_active = BLUE
        self.color_inactive = GRAY
    
    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            self.active = self.rect.collidepoint(event.pos)
        
        if event.type == pygame.KEYDOWN and self.active:
            if event.key == pygame.K_BACKSPACE:
                self.text = self.text[:-1]
            elif event.key == pygame.K_RETURN:
                return True
            elif len(self.text) < 30:
                self.text += event.unicode
        
        return False
    
    def draw(self, surface):
        # Dibujar fondo
        color = self.color_active if self.active else self.color_inactive
        pygame.draw.rect(surface, WHITE, self.rect)
        pygame.draw.rect(surface, color, self.rect, 2)
        
        # Dibujar texto
        display_text = self.text if not self.password else '*' * len(self.text)
        
        if not display_text and not self.active:
            # Mostrar placeholder
            text_surface = self.font.render(self.placeholder, True, GRAY)
        else:
            text_surface = self.font.render(display_text, True, BLACK)
        
        surface.blit(text_surface, (self.rect.x + 10, self.rect.y + 10))


class Button:
    """Botón clickeable"""
    
    def __init__(self, x, y, width, height, text, color=BLUE):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.hover = False
        self.font = resource_loader.get_system_font(24, bold=True)
    
    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.hover = self.rect.collidepoint(event.pos)
        
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.rect.collidepoint(event.pos):
                return True
        
        return False
    
    def draw(self, surface):
        # Color más claro si está en hover
        color = tuple(min(c + 30, 255) for c in self.color) if self.hover else self.color
        
        pygame.draw.rect(surface, color, self.rect, border_radius=10)
        pygame.draw.rect(surface, WHITE, self.rect, 2, border_radius=10)
        
        text_surface = self.font.render(self.text, True, WHITE)
        text_rect = text_surface.get_rect(center=self.rect.center)
        surface.blit(text_surface, text_rect)


class LoginScreen:
    """Pantalla de inicio de sesión"""
    
    def __init__(self, ui_manager):
        self.ui_manager = ui_manager
        self.game_client = ui_manager.game_client
        
        # Elementos de UI
        center_x = WIDTH // 2
        
        self.username_input = InputBox(center_x - 200, 250, 400, 50, "Usuario")
        self.password_input = InputBox(center_x - 200, 320, 400, 50, "Contraseña", password=True)
        
        self.login_button = Button(center_x - 150, 400, 300, 50, "INICIAR SESIÓN", BLUE)
        self.register_button = Button(center_x - 150, 470, 300, 50, "REGISTRARSE", GREEN)
        
        self.title_font = resource_loader.get_system_font(48, bold=True)
        self.message_font = resource_loader.get_system_font(20)
        
        self.message = ""
        self.message_color = RED
        
        # Cargar fondo si existe
        try:
            self.background = resource_loader.load_image("backgrounds/presentation_bg.png")
            self.background = pygame.transform.scale(self.background, (WIDTH, HEIGHT))
        except:
            self.background = None
    
    def on_enter(self):
        """Llamado al entrar a esta pantalla"""
        self.message = ""
        self.username_input.text = ""
        self.password_input.text = ""
    
    def handle_event(self, event):
        # Manejar inputs
        if self.username_input.handle_event(event):
            self.password_input.active = True
        
        if self.password_input.handle_event(event):
            self.attempt_login()
        
        # Manejar botones
        if self.login_button.handle_event(event):
            self.attempt_login()
        
        if self.register_button.handle_event(event):
            self.ui_manager.change_state(STATE_REGISTER)
    
    def attempt_login(self):
        """Intenta iniciar sesión"""
        username = self.username_input.text.strip()
        password = self.password_input.text
        
        if not username or not password:
            self.message = "Por favor completa todos los campos"
            self.message_color = RED
            return
        
        # Llamar al cliente
        success, message = self.game_client.login(username, password)
        
        if success:
            self.message = message
            self.message_color = GREEN
            
            # Obtener info del usuario
            user_info = self.game_client.get_user_info()
            
            if user_info:
                # Ir a selección de perfil
                self.ui_manager.change_state(STATE_PROFILE_SELECT)
            else:
                self.message = "Error obteniendo información del usuario"
                self.message_color = RED
        else:
            self.message = message
            self.message_color = RED
    
    def update(self, dt):
        pass
    
    def draw(self, surface):
        # Dibujar fondo
        if self.background:
            surface.blit(self.background, (0, 0))
        else:
            surface.fill((30, 30, 40))
        
        # Título
        title = self.title_font.render("SHADOW SLAYER", True, WHITE)
        title_rect = title.get_rect(center=(WIDTH // 2, 150))
        surface.blit(title, title_rect)
        
        # Inputs
        self.username_input.draw(surface)
        self.password_input.draw(surface)
        
        # Botones
        self.login_button.draw(surface)
        self.register_button.draw(surface)
        
        # Mensaje
        if self.message:
            message_surface = self.message_font.render(self.message, True, self.message_color)
            message_rect = message_surface.get_rect(center=(WIDTH // 2, 550))
            surface.blit(message_surface, message_rect)
