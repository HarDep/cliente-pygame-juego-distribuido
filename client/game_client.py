import requests
import socketio
from client.config import USERS_API_URL, GAMES_API_URL, GAME_LOGIC_WS_URL

class GameClient:
    def __init__(self):
        self.token = None
        self.username = None
        self.user_id = None
        self.current_profile = None
        self.current_game = None
        self.game_state = {}

        self.player_beaten_function = None
        
        # Cliente Socket.IO
        self.sio = socketio.Client()
        self._setup_socket_handlers()
        
    def _setup_socket_handlers(self):
        """Configura los manejadores de eventos de Socket.IO"""
        @self.sio.on('connect')
        def on_connect():
            print("✅ Conectado al servidor de juego")
        
        @self.sio.on('disconnect')
        def on_disconnect():
            print("❌ Desconectado del servidor de juego")
        
        @self.sio.on('error')
        def on_error(data):
            print(f"❌ Error del servidor: {data}")
            self.game_state['error'] = data
        
        @self.sio.on('game_state_update')
        def on_game_state_update(data):
            print(f"🎮 Estado del juego actualizado: {data.get('message')}")
            self.game_state.update(data)
        
        @self.sio.on('player_join')
        def on_player_join(data):
            print(f"👤 Jugador se unió")
            self.game_state['players_info'] = data.get('players_info', [])
        
        @self.sio.on('wave_start')
        def on_wave_start(data):
            print(f"🌊 Nueva ola: {data.get('wave')}")
            self.game_state['wave_info'] = data
            self.game_state['players'] = data.get('players', [])
        
        @self.sio.on('enemy_spawn')
        def on_enemy_spawn(data):
            print(f"👹 Enemigo apareció")
            if 'enemies' not in self.game_state:
                self.game_state['enemies'] = []
            self.game_state['enemies'].append(data)
        
        @self.sio.on('enemy_move')
        def on_enemy_move(data):
            enemies = self.game_state.get('enemies', [])
            for enemy in enemies:
                if enemy.get('id') == data.get('id'):
                    enemy.update(data)
                    break
        
        @self.sio.on('enemy_attack')
        def on_enemy_attack(data):
            if 'enemy_attacks' not in self.game_state:
                self.game_state['enemy_attacks'] = []
            self.game_state['enemy_attacks'].append(data)
        
        @self.sio.on('enemy_defeated')
        def on_enemy_defeated(data):
            enemies = self.game_state.get('enemies', [])
            self.game_state['enemies'] = [e for e in enemies if e.get('id') != data.get('id')]
        
        @self.sio.on('player_move')
        def on_player_move(data):
            players = self.game_state.get('players', [])
            for player in players:
                if player.get('id') == data.get('id'):
                    player.update(data)
                    break
        
        @self.sio.on('player_shoot')
        def on_player_shoot(data):
            if data.get('message'):
                print(data.get('message'))
                return
            if 'player_attacks' not in self.game_state:
                self.game_state['player_attacks'] = []
            self.game_state['player_attacks'].append(data.get('attack_info'))
            prefab = data.get('prefab_info')
            for player in self.game_state.get('players', []):
                if player.get('id') == prefab.get('id'):
                    player.update(prefab)
                    break
        
        @self.sio.on('player_damage')
        def on_player_damage(data):
            players = self.game_state.get('players', [])
            prefab_info = data.get('prefab_info', {})
            attack_info = data.get('attack_info', {})
            for player in players:
                if player.get('id') == prefab_info.get('id'):
                    player['life'] = prefab_info.get('life')
                    self.player_beaten_function(player.get('id'))
                    break
            for attack in self.game_state.get('enemy_attacks', []):
                if attack.get('id') == attack_info.get('id'):
                    attack.update(attack_info)
                    break
        
        @self.sio.on('enemy_damage')
        def on_enemy_damage(data):
            enemies = self.game_state.get('enemies', [])
            prefab_info = data.get('prefab_info', {})
            attack_info = data.get('attack_info', {})
            for enemy in enemies:
                if enemy.get('id') == prefab_info.get('id'):
                    enemy['life'] = prefab_info.get('life')
                    break
            for attack in self.game_state.get('player_attacks', []):
                if attack.get('id') == attack_info.get('id'):
                    attack.update(attack_info)
                    break

        @self.sio.on('shoots_move')
        def on_shoots_move(data):
            enemies_attacks = data.get('enemies_attacks', [])
            players_attacks = data.get('players_attacks', [])
            for attack in self.game_state.get('enemy_attacks', []):
                for enemy_attack in enemies_attacks:
                    if attack.get('id') == enemy_attack.get('id'):
                        attack.update(enemy_attack)
                        break
            for attack in self.game_state.get('player_attacks', []):
                for player_attack in players_attacks:
                    if attack.get('id') == player_attack.get('id'):
                        attack.update(player_attack)
                        break
        
        @self.sio.on('player_defeated')
        def on_player_defeated(data):
            print(f"💀 Jugador derrotado: {data.get('id')}")
            self.game_state['player_defeated'] = data
        
        @self.sio.on('chest_generated')
        def on_chest_generated(data):
            if 'chests' not in self.game_state:
                self.game_state['chests'] = []
            self.game_state['chests'].append(data)
        
        @self.sio.on('chest_open')
        def on_chest_open(data):
            chests = self.game_state.get('chests', [])
            self.game_state['chests'] = [c for c in chests if c.get('id') != data.get('id')]
            self.game_state['chest_reward'] = data
        
        @self.sio.on('weapon_action')
        def on_weapon_action(data):
            self.game_state['weapon_action'] = data
    
    # ===== AUTENTICACIÓN =====
    
    def login(self, username, password):
        """Inicia sesión con usuario y contraseña"""
        try:
            response = requests.post(
                f"{USERS_API_URL}/auth/login",
                data={
                    "username": username,
                    "password": password
                }
            )
            
            if response.status_code == 200:
                data = response.json()
                self.token = data['access_token']
                self.username = username
                return True, "Inicio de sesión exitoso"
            else:
                return False, response.json().get('detail', 'Error de inicio de sesión')
        except Exception as e:
            return False, str(e)
    
    def register(self, username, email, password):
        """Registra un nuevo usuario"""
        try:
            response = requests.post(
                f"{USERS_API_URL}/users/register",
                json={
                    "username": username,
                    "email": email,
                    "password": password
                }
            )
            
            if response.status_code == 201:
                return True, "Usuario registrado exitosamente"
            else:
                return False, response.json().get('detail', 'Error de registro')
        except Exception as e:
            return False, str(e)
    
    def get_user_info(self):
        """Obtiene información del usuario actual"""
        if not self.token:
            return None
        
        try:
            response = requests.get(
                f"{USERS_API_URL}/users/me",
                headers={"Authorization": f"Bearer {self.token}"}
            )
            
            if response.status_code == 200:
                data = response.json()
                self.user_id = data['id']
                return data
            return None
        except Exception as e:
            print(f"Error obteniendo info de usuario: {e}")
            return None
    
    def change_password(self, old_password, new_password):
        """Cambia la contraseña del usuario"""
        if not self.token:
            return False, "No autenticado"
        
        try:
            response = requests.put(
                f"{USERS_API_URL}/users/password",
                headers={"Authorization": f"Bearer {self.token}"},
                json={
                    "old_password": old_password,
                    "new_password": new_password
                }
            )
            
            if response.status_code == 200:
                return True, "Contraseña actualizada"
            else:
                return False, response.json().get('detail', 'Error')
        except Exception as e:
            return False, str(e)
    
    # ===== PERFILES =====
    
    def get_profiles(self):
        """Obtiene la lista de perfiles del usuario"""
        if not self.token:
            return []
        
        try:
            response = requests.get(
                f"{USERS_API_URL}/users/profiles",
                headers={"Authorization": f"Bearer {self.token}"}
            )
            
            if response.status_code == 200:
                return response.json()
            return []
        except Exception as e:
            print(f"Error obteniendo perfiles: {e}")
            return []
    
    def create_profile(self, display_name):
        """Crea un nuevo perfil"""
        if not self.token:
            return False, "No autenticado"
        
        avatar_url = f"https://avatar.iran.liara.run/username?username={display_name}"
        
        try:
            response = requests.post(
                f"{USERS_API_URL}/users/profiles/register",
                headers={"Authorization": f"Bearer {self.token}"},
                json={
                    "display_name": display_name,
                    "avatar_url": avatar_url
                }
            )
            
            if response.status_code == 201:
                return True, "Perfil creado exitosamente"
            else:
                return False, response.json().get('detail', 'Error creando perfil')
        except Exception as e:
            return False, str(e)
    
    def update_profile(self, profile_id, display_name):
        """Actualiza un perfil existente"""
        if not self.token:
            return False, "No autenticado"
        
        avatar_url = f"https://avatar.iran.liara.run/username?username={display_name}"
        
        try:
            response = requests.put(
                f"{USERS_API_URL}/users/profiles/{profile_id}",
                headers={"Authorization": f"Bearer {self.token}"},
                json={
                    "display_name": display_name,
                    "avatar_url": avatar_url
                }
            )
            
            if response.status_code == 200:
                return True, "Perfil actualizado"
            else:
                return False, response.json().get('detail', 'Error')
        except Exception as e:
            return False, str(e)
    
    # ===== JUEGOS (API REST) =====
    
    def create_game(self):
        """Crea un nuevo juego"""
        if not self.token or not self.current_profile:
            return False, "No autenticado o sin perfil"
        
        try:
            response = requests.post(
                f"{GAMES_API_URL}/games/register",
                headers={"Authorization": f"Bearer {self.token}"},
                params={"profile_id": self.current_profile['id']}
            )
            
            if response.status_code == 201:
                self.current_game = response.json()
                return True, "Juego creado"
            else:
                return False, response.json().get('detail', 'Error')
        except Exception as e:
            return False, str(e)
    
    def list_games(self):
        """Lista todos los juegos del perfil"""
        if not self.token or not self.current_profile:
            return []
        
        try:
            response = requests.get(
                f"{GAMES_API_URL}/games/{self.current_profile['id']}",
                headers={"Authorization": f"Bearer {self.token}"}
            )
            
            if response.status_code == 200:
                return response.json()
            return []
        except Exception as e:
            print(f"Error listando juegos: {e}")
            return []
    
    def get_game_info(self, game_id):
        """Obtiene información de un juego específico"""
        if not self.token or not self.current_profile:
            return None
        
        try:
            response = requests.get(
                f"{GAMES_API_URL}/games/{game_id}",
                headers={"Authorization": f"Bearer {self.token}"},
                params={"profile_id": self.current_profile['id']}
            )
            
            if response.status_code == 200:
                return response.json()
            return None
        except Exception as e:
            print(f"Error obteniendo info de juego: {e}")
            return None
    
    def join_game(self, invitation_code):
        """Se une a un juego con código de invitación"""
        if not self.token or not self.current_profile:
            return False, "No autenticado o sin perfil"
        
        try:
            response = requests.post(
                f"{GAMES_API_URL}/games/{invitation_code}/join",
                headers={"Authorization": f"Bearer {self.token}"},
                params={"profile_id": self.current_profile['id']}
            )
            
            if response.status_code == 200:
                return True, "Unido al juego"
            else:
                return False, response.json().get('detail', 'Error')
        except Exception as e:
            return False, str(e)
    
    def cancel_game(self, game_id):
        """Cancela un juego que no ha iniciado"""
        if not self.token:
            return False, "No autenticado"
        
        try:
            response = requests.delete(
                f"{GAMES_API_URL}/games/{game_id}",
                headers={"Authorization": f"Bearer {self.token}"}
            )
            
            if response.status_code == 200:
                return True, "Juego cancelado"
            else:
                return False, response.json().get('detail', 'Error')
        except Exception as e:
            return False, str(e)
    
    # ===== WEBSOCKETS - JUEGO EN TIEMPO REAL =====
    
    def connect_to_game_server(self):
        """Conecta al servidor de WebSocket"""
        if self.sio.connected:
            return True
        
        try:
            self.sio.connect(GAME_LOGIC_WS_URL)
            return True
        except Exception as e:
            print(f"Error conectando a WebSocket: {e}")
            return False
    
    def register_game_ws(self):
        """Registra el juego en WebSocket"""
        if not self.current_game or not self.user_id:
            return
        
        self.sio.emit('register_game', {
            'id': self.current_game['id'],
            'user_id': self.user_id
        })
    
    def start_game_ws(self):
        """Inicia el juego (solo el creador)"""
        if not self.current_game or not self.user_id:
            return
        
        self.sio.emit('start_game', {
            'id': self.current_game['id'],
            'user_id': self.user_id
        })
    
    def cancel_game_ws(self):
        """Cancela el juego en WebSocket"""
        if not self.current_game or not self.user_id:
            return
        
        self.sio.emit('cancel_game', {
            'id': self.current_game['id'],
            'user_id': self.user_id
        })
    
    def join_game_ws(self):
        """Se une al juego en WebSocket"""
        if not self.current_game or not self.user_id:
            return
        
        self.sio.emit('player_join', {
            'id': self.current_game['id'],
            'user_id': self.user_id
        })
    
    def move_player(self, direction):
        """Mueve al jugador"""
        if not self.current_game:
            return
        
        self.sio.emit('player_move', {
            'game_id': self.current_game['id'],
            'direction': direction
        })
    
    def player_shoot(self):
        """Dispara el arma"""
        if not self.current_game:
            return
        
        self.sio.emit('player_shoot', {
            'game_id': self.current_game['id']
        })
    
    def open_chest(self):
        """Abre un cofre"""
        if not self.current_game:
            return
        
        self.sio.emit('chest_selection', {
            'game_id': self.current_game['id']
        })
    
    def change_weapon(self):
        """Cambia de arma"""
        if not self.current_game:
            return
        
        self.sio.emit('weapon_action', {
            'game_id': self.current_game['id'],
            'weapon_action': 'change'
        })
    
    def pick_weapon(self):
        """Recoge un arma"""
        if not self.current_game:
            return
        
        self.sio.emit('weapon_action', {
            'game_id': self.current_game['id'],
            'weapon_action': 'select'
        })
    
    def drop_weapon(self):
        """Suelta un arma"""
        if not self.current_game:
            return
        
        self.sio.emit('weapon_action', {
            'game_id': self.current_game['id'],
            'weapon_action': 'leave'
        })
    
    def disconnect(self):
        """Desconecta del servidor"""
        if self.sio.connected:
            self.sio.disconnect()
