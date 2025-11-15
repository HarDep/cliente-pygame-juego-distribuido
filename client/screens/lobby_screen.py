import pygame
import requests
from io import BytesIO
from client.config import *
from client.screens.login_screen import Button
from client.utils.resource_loader import resource_loader

class PlayerLobbyCard:
    """Tarjeta de jugador en el lobby"""
    
    def __init__(self, x, y, player_data):
        self.x = x
        self.y = y
        self.player_data = player_data
        self.avatar = None
        self.load_avatar()
        
        self.font = resource_loader.get_system_font(20, bold=True)
    
    def load_avatar(self):
        try:
            response = requests.get(self.player_data['avatar_url'])
            if response.status_code == 200:
                image_data = BytesIO(response.content)
                self.avatar = pygame.image.load(image_data).convert_alpha()
                self.avatar = pygame.transform.scale(self.avatar, (60, 60))
        except:
            self.avatar = pygame.Surface((60, 60))
            self.avatar.fill(GRAY)
    
    def draw(self, surface):
        # Fondo
        rect = pygame.Rect(self.x, self.y, 300, 80)
        pygame.draw.rect(surface, WHITE, rect, border_radius=10)
        pygame.draw.rect(surface, BLUE, rect, 2, border_radius=10)
        
        # Avatar
        if self.avatar:
            avatar_rect = self.avatar.get_rect(center=(self.x + 45, self.y + 40))
            surface.blit(self.avatar, avatar_rect)
        
        # Nombre
        name = self.font.render(self.player_data['player_name'], True, BLACK)
        name_rect = name.get_rect(midleft=(self.x + 90, self.y + 40))
        surface.blit(name, name_rect)


class LobbyScreen:
    """Sala de espera antes de iniciar el juego"""
    
    def __init__(self, ui_manager):
        self.ui_manager = ui_manager
        self.game_client = ui_manager.game_client
        
        self.start_button = Button(WIDTH // 2 - 150, HEIGHT - 150, 300, 60, "INICIAR JUEGO", GREEN)
        self.cancel_button = Button(WIDTH // 2 - 150, HEIGHT - 80, 300, 50, "CANCELAR", RED)
        
        self.title_font = resource_loader.get_system_font(48, bold=True)
        self.subtitle_font = resource_loader.get_system_font(24)
        self.code_font = resource_loader.get_system_font(36, bold=True)
        self.message_font = resource_loader.get_system_font(20)
        
        self.player_cards = []
        self.is_creator = False
        
        try:
            self.background = resource_loader.load_image("backgrounds/presentation_bg.png")
            self.background = pygame.transform.scale(self.background, (WIDTH, HEIGHT))
        except:
            self.background = None
    
    def on_enter(self):
        """Inicializa el lobby"""
        self.update_player_list()
        
        # Verificar si es el creador
        if self.game_client.current_game:
            creator_id = self.game_client.current_game['created_by']['user_id']
            self.is_creator = (creator_id == self.game_client.user_id)
    
    def update_player_list(self):
        """Actualiza la lista de jugadores"""
        self.player_cards = []
        
        players_info = self.game_client.game_state.get('players_info', [])
        
        # Si no hay en game_state, usar del current_game
        if not players_info and self.game_client.current_game:
            players_info = self.game_client.current_game.get('players', [])
        
        # Crear tarjetas
        start_x = WIDTH // 2 - 150
        start_y = 250
        spacing = 100
        
        for i, player in enumerate(players_info):
            card = PlayerLobbyCard(start_x, start_y + i * spacing, player)
            self.player_cards.append(card)
    
    def handle_event(self, event):
        if self.is_creator and self.start_button.handle_event(event):
            self.start_game()
        
        if self.cancel_button.handle_event(event):
            self.cancel_game()
    
    def start_game(self):
        """Inicia el juego (solo el creador)"""
        print("🎮 Iniciando juego...")
        self.game_client.start_game_ws()
    
    def cancel_game(self):
        """Cancela el juego"""
        if self.game_client.current_game:
            game_id = self.game_client.current_game['id']
            
            # Emitir evento de cancelación en WebSocket
            self.game_client.cancel_game_ws()
            
            # Cancelar en API REST (solo si es creador)
            if self.is_creator:
                self.game_client.cancel_game(game_id)
        
        # Desconectar WebSocket
        self.game_client.disconnect()
        
        # Volver al menú
        self.ui_manager.change_state(STATE_MENU)
    
    def update(self, dt):
        # Verificar si el juego ha iniciado
        if self.game_client.game_state.get('game_initialized'):
            print("✅ Juego iniciado, cambiando a pantalla de juego")
            self.ui_manager.change_state(STATE_GAME)
        
        # Actualizar lista de jugadores si cambia
        players_info = self.game_client.game_state.get('players_info', [])
        if players_info and len(players_info) != len(self.player_cards):
            self.update_player_list()
    
    def draw(self, surface):
        if self.background:
            surface.blit(self.background, (0, 0))
        else:
            surface.fill((30, 30, 40))
        
        # Título
        title = self.title_font.render("SALA DE ESPERA", True, WHITE)
        title_rect = title.get_rect(center=(WIDTH // 2, 80))
        surface.blit(title, title_rect)
        
        # Código de invitación
        if self.game_client.current_game:
            code = self.game_client.current_game.get('code', 'N/A')
            
            subtitle = self.subtitle_font.render("Código de invitación:", True, WHITE)
            subtitle_rect = subtitle.get_rect(center=(WIDTH // 2, 140))
            surface.blit(subtitle, subtitle_rect)
            
            code_text = self.code_font.render(code, True, GREEN)
            code_rect = code_text.get_rect(center=(WIDTH // 2, 180))
            surface.blit(code_text, code_rect)
        
        # Jugadores
        players_title = self.subtitle_font.render("Jugadores:", True, WHITE)
        players_title_rect = players_title.get_rect(midleft=(WIDTH // 2 - 150, 220))
        surface.blit(players_title, players_title_rect)
        
        for card in self.player_cards:
            card.draw(surface)
        
        # Botones
        if self.is_creator:
            self.start_button.draw(surface)
        
        self.cancel_button.draw(surface)
        
        # Mensaje de espera
        if not self.is_creator:
            waiting_text = "Esperando a que el creador inicie el juego..."
            waiting = self.message_font.render(waiting_text, True, WHITE)
            waiting_rect = waiting.get_rect(center=(WIDTH // 2, HEIGHT - 160))
            surface.blit(waiting, waiting_rect)
