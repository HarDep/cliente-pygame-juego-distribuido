import pygame
from client.config import *
from client.screens.login_screen import Button, InputBox
from client.utils.resource_loader import resource_loader

class MenuScreen:
    """Menú principal del juego"""
    
    def __init__(self, ui_manager):
        self.ui_manager = ui_manager
        self.game_client = ui_manager.game_client
        
        center_x = WIDTH // 2
        button_width = 350
        button_height = 60
        spacing = 20
        start_y = 250
        
        self.create_game_button = Button(center_x - button_width // 2, start_y, 
                                         button_width, button_height, "CREAR JUEGO", GREEN)
        
        self.join_game_button = Button(center_x - button_width // 2, start_y + button_height + spacing,
                                       button_width, button_height, "UNIRSE A JUEGO", BLUE)
        
        self.my_games_button = Button(center_x - button_width // 2, start_y + 2 * (button_height + spacing),
                                      button_width, button_height, "MIS JUEGOS", (100, 100, 200))
        
        self.change_profile_button = Button(center_x - button_width // 2, start_y + 3 * (button_height + spacing),
                                            button_width, button_height, "CAMBIAR PERFIL", GRAY)
        
        self.title_font = resource_loader.get_system_font(48, bold=True)
        self.subtitle_font = resource_loader.get_system_font(24)
        self.message_font = resource_loader.get_system_font(20)
        
        # Para unirse a juego
        self.showing_join_dialog = False
        self.code_input = InputBox(center_x - 200, HEIGHT // 2 - 25, 400, 50, "Código de invitación")
        self.join_confirm_button = Button(center_x - 150, HEIGHT // 2 + 50, 150, 40, "UNIRSE", GREEN)
        self.join_cancel_button = Button(center_x + 10, HEIGHT // 2 + 50, 150, 40, "CANCELAR", GRAY)
        
        self.message = ""
        self.message_color = GREEN
        
        try:
            self.background = resource_loader.load_image("backgrounds/presentation_bg.png")
            self.background = pygame.transform.scale(self.background, (WIDTH, HEIGHT))
        except:
            self.background = None
    
    def on_enter(self):
        self.message = ""
        self.showing_join_dialog = False
    
    def handle_event(self, event):
        if self.showing_join_dialog:
            self.code_input.handle_event(event)
            
            if self.join_confirm_button.handle_event(event):
                self.join_game()
            
            if self.join_cancel_button.handle_event(event):
                self.showing_join_dialog = False
                self.code_input.text = ""
            
            return
        
        if self.create_game_button.handle_event(event):
            self.create_game()
        
        if self.join_game_button.handle_event(event):
            self.showing_join_dialog = True
            self.code_input.text = ""
        
        if self.my_games_button.handle_event(event):
            self.show_my_games()
        
        if self.change_profile_button.handle_event(event):
            self.ui_manager.change_state(STATE_PROFILE_SELECT)
    
    def create_game(self):
        """Crea un nuevo juego"""
        self.message = "Creando juego..."
        self.message_color = BLUE
        
        # Crear juego en API REST
        success, message = self.game_client.create_game()
        
        if success:
            # Conectar a WebSocket
            if self.game_client.connect_to_game_server():
                # Registrar juego en WebSocket
                self.game_client.register_game_ws()
                
                # Ir al lobby
                self.ui_manager.change_state(STATE_LOBBY)
            else:
                self.message = "Error conectando al servidor de juego"
                self.message_color = RED
        else:
            self.message = message
            self.message_color = RED
    
    def join_game(self):
        """Se une a un juego con código"""
        code = self.code_input.text.strip().upper()
        
        if not code:
            self.message = "Por favor ingresa un código"
            self.message_color = RED
            return
        
        # Unirse en API REST
        success, message = self.game_client.join_game(code)
        
        if success:
            # Obtener info del juego
            games = self.game_client.list_games()
            game_found = None
            
            for game in games:
                if game['code'] == code:
                    game_found = game
                    break
            
            if game_found:
                self.game_client.current_game = game_found
                
                # Conectar a WebSocket
                if self.game_client.connect_to_game_server():
                    # Unirse al juego en WebSocket
                    self.game_client.join_game_ws()
                    
                    self.showing_join_dialog = False
                    self.ui_manager.change_state(STATE_LOBBY)
                else:
                    self.message = "Error conectando al servidor"
                    self.message_color = RED
            else:
                self.message = "No se encontró el juego"
                self.message_color = RED
        else:
            self.message = message
            self.message_color = RED
    
    def show_my_games(self):
        """Muestra los juegos del jugador"""
        games = self.game_client.list_games()
        
        if not games:
            self.message = "No tienes juegos activos"
            self.message_color = BLUE
        else:
            # Por ahora solo mostrar mensaje
            self.message = f"Tienes {len(games)} juego(s) activo(s)"
            self.message_color = GREEN
    
    def update(self, dt):
        pass
    
    def draw(self, surface):
        if self.background:
            surface.blit(self.background, (0, 0))
        else:
            surface.fill((30, 30, 40))
        
        # Título
        title = self.title_font.render("MENÚ PRINCIPAL", True, WHITE)
        title_rect = title.get_rect(center=(WIDTH // 2, 120))
        surface.blit(title, title_rect)
        
        # Perfil actual
        if self.game_client.current_profile:
            profile_text = f"Perfil: {self.game_client.current_profile['display_name']}"
            profile = self.subtitle_font.render(profile_text, True, WHITE)
            profile_rect = profile.get_rect(center=(WIDTH // 2, 180))
            surface.blit(profile, profile_rect)
        
        # Botones
        if not self.showing_join_dialog:
            self.create_game_button.draw(surface)
            self.join_game_button.draw(surface)
            self.my_games_button.draw(surface)
            self.change_profile_button.draw(surface)
        
        # Dialog de unirse
        if self.showing_join_dialog:
            # Overlay
            overlay = pygame.Surface((WIDTH, HEIGHT))
            overlay.set_alpha(200)
            overlay.fill(BLACK)
            surface.blit(overlay, (0, 0))
            
            # Panel
            panel_rect = pygame.Rect(WIDTH // 2 - 250, HEIGHT // 2 - 100, 500, 250)
            pygame.draw.rect(surface, WHITE, panel_rect, border_radius=15)
            pygame.draw.rect(surface, BLUE, panel_rect, 3, border_radius=15)
            
            # Título
            panel_title = resource_loader.get_system_font(24, bold=True).render(
                "UNIRSE A JUEGO", True, BLACK)
            title_rect = panel_title.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 70))
            surface.blit(panel_title, title_rect)
            
            self.code_input.draw(surface)
            self.join_confirm_button.draw(surface)
            self.join_cancel_button.draw(surface)
        
        # Mensaje
        if self.message:
            message_surface = self.message_font.render(self.message, True, self.message_color)
            message_rect = message_surface.get_rect(center=(WIDTH // 2, HEIGHT - 50))
            surface.blit(message_surface, message_rect)
