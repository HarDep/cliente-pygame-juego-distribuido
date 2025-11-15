import pygame
import requests
from io import BytesIO
from client.config import *
from client.screens.login_screen import InputBox, Button
from client.utils.resource_loader import resource_loader

class ProfileCard:
    """Tarjeta de perfil"""
    
    def __init__(self, x, y, width, height, profile_data):
        self.rect = pygame.Rect(x, y, width, height)
        self.profile_data = profile_data
        self.hover = False
        self.avatar = None
        self.load_avatar()
        
        self.font = resource_loader.get_system_font(20, bold=True)
        self.small_font = resource_loader.get_system_font(16)
    
    def load_avatar(self):
        """Carga el avatar desde la URL"""
        try:
            response = requests.get(self.profile_data['avatar_url'])
            if response.status_code == 200:
                image_data = BytesIO(response.content)
                self.avatar = pygame.image.load(image_data).convert_alpha()
                self.avatar = pygame.transform.scale(self.avatar, (80, 80))
        except Exception as e:
            print(f"Error cargando avatar: {e}")
            # Crear avatar por defecto
            self.avatar = pygame.Surface((80, 80))
            self.avatar.fill(GRAY)
    
    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.hover = self.rect.collidepoint(event.pos)
        
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.rect.collidepoint(event.pos):
                return True
        return False
    
    def draw(self, surface):
        # Fondo
        color = LIGHT_GRAY if self.hover else WHITE
        pygame.draw.rect(surface, color, self.rect, border_radius=10)
        pygame.draw.rect(surface, BLUE if self.hover else GRAY, self.rect, 3, border_radius=10)
        
        # Avatar
        if self.avatar:
            avatar_rect = self.avatar.get_rect(center=(self.rect.x + 60, self.rect.y + 60))
            surface.blit(self.avatar, avatar_rect)
        
        # Nombre
        name = self.font.render(self.profile_data['display_name'], True, BLACK)
        name_rect = name.get_rect(midleft=(self.rect.x + 130, self.rect.y + 40))
        surface.blit(name, name_rect)
        
        # Fecha
        date_text = f"Creado: {self.profile_data['created_at']}"
        date = self.small_font.render(date_text, True, GRAY)
        date_rect = date.get_rect(midleft=(self.rect.x + 130, self.rect.y + 70))
        surface.blit(date, date_rect)


class ProfileScreen:
    """Pantalla de selección/creación de perfiles"""
    
    def __init__(self, ui_manager):
        self.ui_manager = ui_manager
        self.game_client = ui_manager.game_client
        
        self.profiles = []
        self.profile_cards = []
        
        self.create_button = Button(WIDTH - 220, 20, 200, 50, "CREAR PERFIL", GREEN)
        self.logout_button = Button(20, 20, 150, 50, "CERRAR SESIÓN", RED)
        
        self.title_font = resource_loader.get_system_font(36, bold=True)
        self.message_font = resource_loader.get_system_font(20)
        
        # Para crear nuevo perfil
        self.creating_profile = False
        self.name_input = InputBox(WIDTH // 2 - 200, HEIGHT // 2 - 25, 400, 50, "Nombre del perfil")
        self.confirm_button = Button(WIDTH // 2 - 150, HEIGHT // 2 + 50, 150, 40, "CREAR", GREEN)
        self.cancel_button = Button(WIDTH // 2 + 10, HEIGHT // 2 + 50, 150, 40, "CANCELAR", GRAY)
        
        self.message = ""
        self.message_color = GREEN
        
        try:
            self.background = resource_loader.load_image("backgrounds/presentation_bg.png")
            self.background = pygame.transform.scale(self.background, (WIDTH, HEIGHT))
        except:
            self.background = None
    
    def on_enter(self):
        self.load_profiles()
        self.creating_profile = False
        self.message = ""
    
    def load_profiles(self):
        """Carga los perfiles del usuario"""
        self.profiles = self.game_client.get_profiles()
        
        # Crear tarjetas de perfil
        self.profile_cards = []
        
        if not self.profiles:
            self.message = "No tienes perfiles. Crea uno para comenzar."
            self.message_color = BLUE
            return
        
        # Distribuir tarjetas en grid
        cards_per_row = 2
        card_width = 450
        card_height = 120
        spacing = 30
        
        start_x = (WIDTH - (cards_per_row * card_width + (cards_per_row - 1) * spacing)) // 2
        start_y = 150
        
        for i, profile in enumerate(self.profiles):
            row = i // cards_per_row
            col = i % cards_per_row
            
            x = start_x + col * (card_width + spacing)
            y = start_y + row * (card_height + spacing)
            
            card = ProfileCard(x, y, card_width, card_height, profile)
            self.profile_cards.append(card)
    
    def handle_event(self, event):
        if self.creating_profile:
            self.name_input.handle_event(event)
            
            if self.confirm_button.handle_event(event):
                self.create_profile()
            
            if self.cancel_button.handle_event(event):
                self.creating_profile = False
                self.name_input.text = ""
            
            return
        
        # Seleccionar perfil
        for i, card in enumerate(self.profile_cards):
            if card.handle_event(event):
                self.select_profile(self.profiles[i])
                return
        
        if self.create_button.handle_event(event):
            self.creating_profile = True
            self.name_input.text = ""
        
        if self.logout_button.handle_event(event):
            self.game_client.token = None
            self.game_client.username = None
            self.ui_manager.change_state(STATE_LOGIN)
    
    def select_profile(self, profile):
        """Selecciona un perfil y va al menú"""
        self.game_client.current_profile = profile
        print(f"✅ Perfil seleccionado: {profile['display_name']}")
        self.ui_manager.change_state(STATE_MENU)
    
    def create_profile(self):
        """Crea un nuevo perfil"""
        name = self.name_input.text.strip()
        
        if not name:
            self.message = "Por favor ingresa un nombre"
            self.message_color = RED
            return
        
        if len(name) < 3:
            self.message = "El nombre debe tener al menos 3 caracteres"
            self.message_color = RED
            return
        
        success, message = self.game_client.create_profile(name)
        
        if success:
            self.message = "¡Perfil creado exitosamente!"
            self.message_color = GREEN
            self.creating_profile = False
            self.load_profiles()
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
        
        # Título
        title = self.title_font.render("SELECCIONA TU PERFIL", True, WHITE)
        title_rect = title.get_rect(center=(WIDTH // 2, 80))
        surface.blit(title, title_rect)
        
        # Botones superiores
        self.create_button.draw(surface)
        self.logout_button.draw(surface)
        
        # Modal de creación
        if self.creating_profile:
            # Overlay
            overlay = pygame.Surface((WIDTH, HEIGHT))
            overlay.set_alpha(200)
            overlay.fill(BLACK)
            surface.blit(overlay, (0, 0))
            
            # Panel
            panel_rect = pygame.Rect(WIDTH // 2 - 250, HEIGHT // 2 - 100, 500, 250)
            pygame.draw.rect(surface, WHITE, panel_rect, border_radius=15)
            pygame.draw.rect(surface, BLUE, panel_rect, 3, border_radius=15)
            
            # Título del panel
            panel_title = resource_loader.get_system_font(24, bold=True).render("CREAR PERFIL", True, BLACK)
            title_rect = panel_title.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 70))
            surface.blit(panel_title, title_rect)
            
            self.name_input.draw(surface)
            self.confirm_button.draw(surface)
            self.cancel_button.draw(surface)
        else:
            # Tarjetas de perfil
            for card in self.profile_cards:
                card.draw(surface)
        
        # Mensaje
        if self.message:
            message_surface = self.message_font.render(self.message, True, self.message_color)
            message_rect = message_surface.get_rect(center=(WIDTH // 2, HEIGHT - 50))
            surface.blit(message_surface, message_rect)
