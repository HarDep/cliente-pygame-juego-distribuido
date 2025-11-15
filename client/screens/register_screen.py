import pygame
from client.config import *
from client.screens.login_screen import InputBox, Button
from client.utils.resource_loader import resource_loader

class RegisterScreen:
    """Pantalla de registro de usuario"""
    
    def __init__(self, ui_manager):
        self.ui_manager = ui_manager
        self.game_client = ui_manager.game_client
        
        center_x = WIDTH // 2
        
        self.username_input = InputBox(center_x - 200, 200, 400, 50, "Usuario")
        self.email_input = InputBox(center_x - 200, 270, 400, 50, "Email")
        self.password_input = InputBox(center_x - 200, 340, 400, 50, "Contraseña", password=True)
        self.confirm_password_input = InputBox(center_x - 200, 410, 400, 50, "Confirmar Contraseña", password=True)
        
        self.register_button = Button(center_x - 150, 490, 300, 50, "REGISTRARSE", GREEN)
        self.back_button = Button(center_x - 150, 560, 300, 50, "VOLVER", GRAY)
        
        self.title_font = resource_loader.get_system_font(48, bold=True)
        self.message_font = resource_loader.get_system_font(20)
        
        self.message = ""
        self.message_color = RED
        
        try:
            self.background = resource_loader.load_image("backgrounds/presentation_bg.png")
            self.background = pygame.transform.scale(self.background, (WIDTH, HEIGHT))
        except:
            self.background = None
    
    def on_enter(self):
        self.message = ""
        self.username_input.text = ""
        self.email_input.text = ""
        self.password_input.text = ""
        self.confirm_password_input.text = ""
    
    def handle_event(self, event):
        self.username_input.handle_event(event)
        self.email_input.handle_event(event)
        self.password_input.handle_event(event)
        
        if self.confirm_password_input.handle_event(event):
            self.attempt_register()
        
        if self.register_button.handle_event(event):
            self.attempt_register()
        
        if self.back_button.handle_event(event):
            self.ui_manager.change_state(STATE_LOGIN)
    
    def attempt_register(self):
        username = self.username_input.text.strip()
        email = self.email_input.text.strip()
        password = self.password_input.text
        confirm = self.confirm_password_input.text
        
        # Validaciones
        if not username or not email or not password or not confirm:
            self.message = "Por favor completa todos los campos"
            self.message_color = RED
            return
        
        if len(username) < 3:
            self.message = "El usuario debe tener al menos 3 caracteres"
            self.message_color = RED
            return
        
        if '@' not in email:
            self.message = "Email inválido"
            self.message_color = RED
            return
        
        if len(password) < 6:
            self.message = "La contraseña debe tener al menos 6 caracteres"
            self.message_color = RED
            return
        
        if password != confirm:
            self.message = "Las contraseñas no coinciden"
            self.message_color = RED
            return
        
        # Registrar
        success, message = self.game_client.register(username, email, password)
        
        if success:
            self.message = "¡Registro exitoso! Redirigiendo..."
            self.message_color = GREEN
            # Esperar un poco y volver al login
            pygame.time.wait(1500)
            self.ui_manager.change_state(STATE_LOGIN)
        else:
            self.message = message
            self.message_color = RED
    
    def update(self, dt):
        pass
    
    def draw(self, surface):
        if self.background:
            surface.blit(self.background, (0, 0))
        else:
            surface.fill((30, 30, 40))
        
        title = self.title_font.render("REGISTRO", True, WHITE)
        title_rect = title.get_rect(center=(WIDTH // 2, 120))
        surface.blit(title, title_rect)
        
        self.username_input.draw(surface)
        self.email_input.draw(surface)
        self.password_input.draw(surface)
        self.confirm_password_input.draw(surface)
        
        self.register_button.draw(surface)
        self.back_button.draw(surface)
        
        if self.message:
            message_surface = self.message_font.render(self.message, True, self.message_color)
            message_rect = message_surface.get_rect(center=(WIDTH // 2, 640))
            surface.blit(message_surface, message_rect)
