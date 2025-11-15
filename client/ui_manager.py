from client.config import *
from client.screens.login_screen import LoginScreen
from client.screens.register_screen import RegisterScreen
from client.screens.profile_screen import ProfileScreen
from client.screens.menu_screen import MenuScreen
from client.screens.lobby_screen import LobbyScreen
from client.screens.game_screen import GameScreen

class UIManager:
    def __init__(self, screen, game_client):
        self.screen = screen
        self.game_client = game_client
        self.current_state = STATE_LOGIN
        
        # Crear todas las pantallas
        self.screens = {
            STATE_LOGIN: LoginScreen(self),
            STATE_REGISTER: RegisterScreen(self),
            STATE_PROFILE_SELECT: ProfileScreen(self),
            STATE_MENU: MenuScreen(self),
            STATE_LOBBY: LobbyScreen(self),
            STATE_GAME: GameScreen(self)
        }
        
    def change_state(self, new_state):
        """Cambia el estado de la aplicación"""
        print(f"Cambiando estado: {self.current_state} -> {new_state}")
        self.current_state = new_state
        # Inicializar la nueva pantalla
        if new_state in self.screens:
            self.screens[new_state].on_enter()
    
    def handle_event(self, event):
        """Delega eventos a la pantalla actual"""
        if self.current_state in self.screens:
            self.screens[self.current_state].handle_event(event)
    
    def update(self, dt):
        """Actualiza la pantalla actual"""
        if self.current_state in self.screens:
            self.screens[self.current_state].update(dt)
    
    def draw(self):
        """Dibuja la pantalla actual"""
        if self.current_state in self.screens:
            self.screens[self.current_state].draw(self.screen)
