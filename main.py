# NOTE: Alle Bilder sind selbst gemacht ausser angegeben (dazu gehört background.png)

import os
# Setzt die Fensterposition auf dem Bildschirm (150,40)
os.environ["SDL_VIDEO_WINDOW_POS"] = "150, 40"

import random
import math
import pgzrun
from pgzhelper import * 
import json

# --- Window Einstellung ---
TITLE = "Drone"
WIDTH = 900
HEIGHT = 700

# --- Gameplay Einstellungen ---
WORLD_BOUND_MIN = -7000
WORLD_BOUND_MAX = 7000
ALIEN_COUNT = 3
ALIEN_SPEED = 3
ALIEN_ATTACK_DISTANCE = 250
ALIEN_STOP_DISTANCE = 200
BEAM_PULL_STRENGTH = 0.3
HELIPAD_WIN_DISTANCE = 100
KNOCKBACK_FORCE = 15
LASER_SPEED = 14
PLAYER_START_HEARTS = 3
DAMAGE_COOLDOWN = 2.0  
CLUSTER_WIND_COUNT = 30 
MIN_WIND_COUNT_IN_CLUSTER = 3
MAX_WIND_COUNT_IN_CLUSTER = 6
WIND_EFFECTIVENESS = 0.1
STONE_COUNT = 30
ZONE_STRUCTURE_COUNT = 100
NUMBER_OF_POSSIBLE_STRUCTURES_IN_ZONE = 5
STRUCTURE_MIN_DISTANCE_BETWEEN = 400
STRUCTURE_PLACE_OFFSET = 700
WIND_CLUSTER_SPREAD = 300
HELIPAD_OBJECTS_FREE_DISTANCE = 500


class GameManager:
    def __init__(self):
        self.state = "START"
        self.state_before = None
        self.player_name = ""
        self.score_time = 0
        self.highscores = self.load_highscores()
        self.game_instance = None

        self.start_screen = Actor("screen/start")
        self.name_screen = Actor("screen/name")
        self.loading_screen = Actor("screen/loading")
        self.controls_screen = Actor("screen/controls")
        self.won_screen = Actor("screen/game_won")
        self.over_screen = Actor("screen/game_over")
        self.score_screen = Actor("screen/scores")

    def load_highscores(self):
        """Nimmt die Highscore-Daten aus der JSON Datei."""
        try:
            with open("highscores.json", "r") as file:
                return json.load(file)
        except FileNotFoundError:
            return []

    def save_highscore(self):
        """Speichert die aktuellen Punkte in einer JSON file."""
        self.highscores.append({"name": self.player_name, "score": int(self.game_instance.initial_time - self.game_instance.time_left)})
        self.highscores = sorted(self.highscores, key=lambda x: x["score"])[:5]
        with open("highscores.json", "w") as file:
            json.dump(self.highscores, file)

    def start_new_game(self):
        """Startet eine neue SpielInstanz Spieler und Karte werden zurückgesetzt."""
        self.game_instance = DroneGame()
        self.game_instance.setup_world()
        self.state = "PLAYING"
        # Quelle: https://pixabay.com/music/beats-space-495656/
        music.play("hintergrund") # CC-BY Music by SolarFLEX from Pixabay
        music.set_volume(0.5)     # Optional: Lautstärke anpassen

    def handle_input(self, key, unicode):
        """Leitet Tastatureingaben basierend auf dem aktuellen Spielzustand weiter."""
        if self.state == "START":
            if key == keys.RETURN:
                self.state_before = "START"
                self.state = "NAME"
            elif key == keys.H:
                self.state_before = "START"
                self.state = "CONTROLS"
            elif key == keys.S:
                self.state = "SCORES"
                self.state_before = "START"

        elif self.state == "CONTROLS" or self.state == "SCORES":
            if key == keys.RETURN:
                self.state = self.state_before

        elif self.state == "NAME":
            if key == keys.BACKSPACE:
                self.player_name = self.player_name[:-1]
            elif key == keys.RETURN and len(self.player_name) > 0:
                if self.state_before == "START":
                    self.state = "LOADING"
                else:
                    self.state = self.state_before
            elif unicode and unicode.isalnum() and len(self.player_name) < 10:
                self.player_name += unicode

        elif self.state == "PLAYING":
            if key == keys.SPACE:
                self.game_instance.spawn_laser()

        elif self.state == "GAME_OVER" or self.state == "GAME_WON":
            if key == keys.RETURN:
                # self.state = "MENU"
                self.state = "LOADING"
            elif key == keys.H:
                self.state_before = self.state
                self.state = "CONTROLS"
            elif key == keys.R:
                self.state = "LOADING"
            elif key == keys.C:
                self.state_before = self.state
                self.state = "NAME"
    
    def update(self, time_difference):
        """Aktualisiert die Logik abhängig vom aktuellen Bildschirm."""
        if self.state == "PLAYING":
            self.game_instance.update(time_difference)
            self.score_time += time_difference 
            
            if self.game_instance.player_hearts <= 0 or self.game_instance.time_left <= 0:
                self.state = "GAME_OVER"

            elif self.game_instance.game_won:
                self.state = "GAME_WON"
                self.current_score = int(self.game_instance.initial_time - self.game_instance.time_left)
                self.save_highscore()
                music.stop() 

        elif self.state == "LOADING":
            self.start_new_game()
            self.state = "PLAYING"


        elif self.state == "GAME_OVER":
            self.game_instance.update(time_difference)
            music.stop()

    def draw_scores(self):
        y_offset = 220
        for entry in self.highscores:
            score_text = f"{entry['score']}s     {entry['name']} "
            screen.draw.text(score_text, topleft=(50, y_offset), fontsize=35, color="white")
            y_offset += 40

    def draw_own_highscore(self):
        screen.draw.text(f"Finished in: {self.current_score}s", topleft=(WIDTH//2+50, 220), fontsize=35, color="white")

    def draw(self):
        """Zeichnet den entsprechenden Bildschirm."""
        screen.clear()
        
        if self.state == "START":
            self.start_screen.draw()

        elif self.state == "NAME":
            self.name_screen.draw()
            screen.draw.text(self.player_name + "_", center=(WIDTH//2, HEIGHT//2), fontsize=50, color="black")

        elif self.state == "CONTROLS":
            self.controls_screen.draw()

        elif self.state == "LOADING":
            self.loading_screen.draw()

        elif self.state == "PLAYING":
            self.game_instance.draw()

        elif self.state == "SCORES":
            self.score_screen.draw()
            self.draw_scores()
            self.draw_own_highscore()

        elif self.state == "GAME_WON":
            self.won_screen.draw()
            self.draw_scores()
            self.draw_own_highscore()

        elif self.state == "GAME_OVER":
            self.over_screen.draw()
            self.draw_scores()
                
class Camera:
    def __init__(self):
        self.scroll_x = 0
        self.scroll_y = 0

    def apply_movement(self, vx, vy):
        "Hier werden die Drohne Bewegung bzw. vx und vy der Drohne gerechnet."
        self.scroll_x += vx
        self.scroll_y += vy

    def to_screen_coordinates(self, x_world, y_world, z_position=1):
        "Hier wird x_world und y_world in Screen-Koordinaten umgewandelt. Dazu kommt noch die Höhe um einen Parallax-Effekt zu erzeugen."
        screen_x = (x_world - self.scroll_x) * z_position
        screen_y = (y_world - self.scroll_y) * z_position
        return screen_x, screen_y

    def get_world_coordinates(self):
        "Hier wird die aktuelle x_world und y_world Position in der Mitte des Bildes zurückgegeben (sozusagen die Welt-Position der Drohne)."
        return WIDTH // 2 + self.scroll_x, HEIGHT // 2 + self.scroll_y

    def is_on_screen(self, x_world, y_world, margin=100):
        "Hier wird zurückgegeben True/False ob die x_world und y_world Positionen innerhalb des Bildschirms sind. Dabei kann noch mit dem Margin das Feld, bei der es True zurücktgibt, vergrössert werden."
        screen_x, screen_y = self.to_screen_coordinates(x_world, y_world)
        return -margin < screen_x < WIDTH + margin and -margin < screen_y < HEIGHT + margin

class GameObject(Actor):
    """Basis class für alle Objekte wie bspw Alien, Wind, Stein etc. um mit den Welt-Koordinaten (x_world, y_world) arbeiten zu können."""
    def __init__(self, image, x_world, y_world):
        super().__init__(image)
        self.x_world = x_world
        self.y_world = y_world
        self.vx = 0
        self.vy = 0

    def update(self, time_difference=0):
        self.x_world += self.vx
        self.y_world += self.vy

    def draw_with_camera(self, camera, z_position=1):
        "Zeichnet das Objekt nur wenn es innerhalb des Bildschirmes liegt."
        if camera.is_on_screen(self.x_world, self.y_world, max(self.width, self.height)):
            self.pos = camera.to_screen_coordinates(self.x_world, self.y_world, z_position)
            self.draw()

class Laser(GameObject):
    def __init__(self, x_world, y_world, angle):
        super().__init__("laser", x_world, y_world)
        rad = math.radians(angle)
        self.vx = -math.sin(rad) * LASER_SPEED
        self.vy = -math.cos(rad) * LASER_SPEED
        self.angle = angle

class Stone(GameObject):
    def __init__(self, x_world, y_world):
        super().__init__("stone", x_world, y_world)
        self.vx = random.randint(-15, 15)/10 # von -1.5 bis +1.5
        self.vy = random.randint(-15, 15)/10 # von -1.5 bis +1.5
        self.scale = random.uniform(2, 4)
        self.angle = random.randint(0, 360)

class Alien(GameObject):
    def __init__(self, x_world, y_world):
        super().__init__("alien", x_world, y_world)

        self.scale = 2.5
        self.max_speed = ALIEN_SPEED
        self.life = 3

        self.beam = Actor("beam")
        self.beam.anchor = ('center', 'top') # Anker oben am Alien
        self.beam.active = False
        self.beam.scale_speed = 0.1
        self.beam.min_scale = 1
        self.beam.max_scale = 10


    def update_position(self, drone_x_world, drone_y_world):
        """Mit der Welt-Position der Drohne kann es ihn folgen."""
        dx = drone_x_world - self.x_world
        dy = drone_y_world - self.y_world

        distance_to_drone = math.hypot(dx, dy)
        
        self.beam.x_world = self.x_world
        self.beam.y_world = self.y_world

        self.beam.pos = (self.x, self.y)

        radians = - math.atan2(dy, dx) + math.pi / 2
        self.angle = math.degrees(radians) 

        self.beam.angle = self.angle

        if distance_to_drone > ALIEN_STOP_DISTANCE:
            vx = dx / distance_to_drone * self.max_speed
            vy = dy / distance_to_drone * self.max_speed

            self.x_world += vx
            self.y_world += vy

        if distance_to_drone < ALIEN_ATTACK_DISTANCE:
            self.beam.active = True
            self.beam.scale = min(max(self.beam.scale + self.beam.scale_speed, self.beam.min_scale), self.beam.max_scale)
        else:
            self.beam.scale = min(max(self.beam.scale - self.beam.scale_speed, self.beam.min_scale), self.beam.max_scale)
        
    def draw_with_camera(self, camera):
        is_visible = camera.is_on_screen(self.x_world, self.y_world, max(self.width, self.height))
        if is_visible and self.beam.active:
            self.beam.pos = self.pos
            self.beam._surf.set_alpha(130)
            self.beam.draw()
        super().draw_with_camera(camera)

class Structure(GameObject):
    def __init__(self, x_world, y_world):
        super().__init__("dome", x_world, y_world)
        self.scale = 1.5
        self.anchor = ('center', 'center')

        self.shadow = Actor("round_shadow")
        self.shadow.scale = 2.5
        self.shadow._surf.set_alpha(100)
        self.shadow.anchor = ('center', 'center')
        

    def draw_with_camera(self, camera):
        # 0.9 ist die Z-Position für ein Parallax-Effekt
        self.shadow.pos = camera.to_screen_coordinates(self.x_world, self.y_world, 0.9)
        self.shadow.draw()
        
        # 0.95 ist die Z-Position für ein Parallax Effekt
        self.pos = camera.to_screen_coordinates(self.x_world, self.y_world, 0.95)
        self.draw()

# Das Ziel
class Helipad(GameObject):
    def __init__(self, x_world, y_world):
        super().__init__("helipad", x_world, y_world)
        self.scale = 10

    def check_victory(self, player_world_pos):
        px, py = player_world_pos
        dx = abs(px - self.x_world)
        dy = abs(py - self.y_world)
        return dx < HELIPAD_WIN_DISTANCE and dy < HELIPAD_WIN_DISTANCE
    
    def draw_with_camera(self, camera):
        if camera.is_on_screen(self.x_world, self.y_world, max(self.width, self.height)):
            self.pos = camera.to_screen_coordinates(self.x_world, self.y_world, 0.9)
            self.draw()

        

# Die Drohne
class DronePlayer(Actor): 
    def __init__(self):
        super().__init__("drone/1", (WIDTH//2, HEIGHT//2))
        
        # Animationen (pgzhelper)
        self.idle_images = ["drone/1", "drone/2", "drone/3"]
        self.images = self.idle_images
        self.fps = 20
        self.scale = 1.5

        self.package = Actor("package")
        
        # Physik-Eigenschaften (Bleiben HIER!)
        self.vx = 0 
        self.vy = 0
        self.max_speed = 9
        self.acceleration = 0.3
        self.friction = 0.99 # Wird multipliziert um Reibung zu simulieren
        self.angle = 0 # Ausrichtung in Grad
        self.rotation_speed = 2

        
    def handle_input(self):
        """(Kontrolle) Die Eingaben werden hier verarbeitet."""
        control_vx = 0
        control_vy = 0

        # --- 1. Input Verarbeitung (Beschleunigung) ---
        # Seitwärts  (Drohne)
        if keyboard.d: control_vx = 1
        elif keyboard.a: control_vx = -1
        
        # Vorwärts/Rückwärts (Drohne)
        if keyboard.w: control_vy = 1
        elif keyboard.s: control_vy = -1
       
        # Rotation
        if keyboard.q or keyboard.left:
            self.angle += self.rotation_speed
        if keyboard.e or keyboard.right:
            self.angle -= self.rotation_speed

        self.update_physics(control_vx, control_vy)

    def update_physics(self, control_vx, control_vy):
        """Hier berechnet die Drohne ihre eigene Bewegung."""
        radians = math.radians(self.angle)

        move_x = - math.sin(radians) * self.acceleration * control_vy + math.cos(radians) * control_vx * self.acceleration
        move_y = - math.cos(radians) * self.acceleration * control_vy - math.sin(radians) * control_vx * self.acceleration

        # Beschleunigung mit Einbezug max_Geschwindigkeit
        self.vy = min(max(self.vy + move_y, -self.max_speed), self.max_speed)
        self.vx = min(max(self.vx + move_x, -self.max_speed), self.max_speed)
        # Reibung
        self.vx *= self.friction
        self.vy *= self.friction
        
    def draw(self):
        self.package.pos = self.pos
        self.package.angle = self.angle
        self.package.draw()
        super().draw()

class DroneGame:
    def __init__(self):
        # Player
        self.camera = Camera()
        self.player = DronePlayer()
        self.dashboard = Dashboard()

        # Listen für Spielobjekte
        self.aliens = []
        self.lasers = []
        self.stones = []
        self.winds = []
        self.structures = []

        # Status
        self.player_hearts = PLAYER_START_HEARTS
        self.damage_timer = 0  # Zählt runter, wenn man getroffen wurde
        self.game_won = False
        self.initial_time = 180 # Sekunden
        self.time_left = self.initial_time

        # Hintergrund
        self.background = Actor("background") # Generiert mit Gemini Nano Banana
        self.background.scale = 0.8
        self.background.anchor = ('left', 'top')  # Anker oben links erleichtert das Kacheln


    # Setup
    def setup_world(self):
        # Ziel (Helipad)
        helipad_x_world = random.randint(WORLD_BOUND_MIN, WORLD_BOUND_MAX)
        helipad_y_world = random.randint(WORLD_BOUND_MIN, WORLD_BOUND_MAX)
        self.helipad = Helipad(helipad_x_world, helipad_y_world)
    
        # Steine
        for i in range(STONE_COUNT):
            stone_x_world = random.randint(WORLD_BOUND_MIN, WORLD_BOUND_MAX)
            stone_y_world = random.randint(WORLD_BOUND_MIN, WORLD_BOUND_MAX)            
            self.stones.append(Stone(stone_x_world, stone_y_world))

        # Aliens
        for i in range(ALIEN_COUNT):
            alien_x_world = random.randint(WORLD_BOUND_MIN, WORLD_BOUND_MAX)
            alien_y_world = random.randint(WORLD_BOUND_MIN, WORLD_BOUND_MAX)
            alien = Alien(alien_x_world, alien_y_world)
            self.aliens.append(alien)

        # Wind mit Wind Gruppen (Wind Cluster)
        for i in range(CLUSTER_WIND_COUNT):
            # Ein Zentrum für einen Cluster
            center_x = random.randint(WORLD_BOUND_MIN, WORLD_BOUND_MAX)
            center_y = random.randint(WORLD_BOUND_MIN, WORLD_BOUND_MAX)
            wind_speed = random.randint(2,5)
            
            # Mehrere Wind-Partikel pro Cluster
            for j in range(random.randint(MIN_WIND_COUNT_IN_CLUSTER, MAX_WIND_COUNT_IN_CLUSTER)):
                angle = random.randrange(0, 360)
                x_world = center_x + random.randint(-WIND_CLUSTER_SPREAD, WIND_CLUSTER_SPREAD)
                y_world = center_y + random.randint(-WIND_CLUSTER_SPREAD, WIND_CLUSTER_SPREAD)
                self.winds.append(Wind(x_world, y_world, angle, wind_speed))

        # Strukturen Generierung
        self.generate_structures(ZONE_STRUCTURE_COUNT)


    def generate_structures(self, count):
        for i in range(count):
            # Wir definieren ein Zentrum für einen Cluster
            zone_x_world = random.randint(WORLD_BOUND_MIN, WORLD_BOUND_MAX)
            zone_y_world = random.randint(WORLD_BOUND_MIN, WORLD_BOUND_MAX)
            
            for j in range(NUMBER_OF_POSSIBLE_STRUCTURES_IN_ZONE):  
                self.attempt_structure_placement(zone_x_world, zone_y_world)              
        
    def attempt_structure_placement(self, zone_x_world, zone_y_world):
        # Versuche zehn mal Orte zu finden für Struktur
        for i in range(10):
            # Neue Test-Position im Cluster
            test_x = zone_x_world + random.randint(-STRUCTURE_PLACE_OFFSET, STRUCTURE_PLACE_OFFSET)
            test_y = zone_y_world + random.randint(-STRUCTURE_PLACE_OFFSET, STRUCTURE_PLACE_OFFSET)
            
            collision = False
            for other in self.structures:
                # Berechne Distanz in der Welt (Satz des Pythagoras)
                dx = test_x - other.x_world
                dy = test_y - other.y_world
                distance = math.sqrt(dx**2 + dy**2)
                
                if distance < STRUCTURE_MIN_DISTANCE_BETWEEN:
                    collision = True
                    break

            if collision:
                continue

            dx_helipad = test_x - self.helipad.x_world
            dy_helipad = test_y - self.helipad.y_world
            distance_to_helipad = math.sqrt(dx_helipad**2 + dy_helipad**2)
            if distance_to_helipad > HELIPAD_OBJECTS_FREE_DISTANCE:
                self.structures.append(Structure(test_x, test_y))
                break

    def draw_background(self):
        self.background.draw()
        bg_w = self.background.width
        bg_h = self.background.height
        
        # Den Rest bei Division von Scroll und Breite oder Länge des Bildes
        screen_x, screen_y = self.camera.to_screen_coordinates(0,0)
        rel_x = (screen_x*0.9) % bg_w
        rel_y = (screen_y*0.9) % bg_h
        
        # 3x3 Raster zeichnen, um Lücken beim Scrollen zu vermeiden
        for i in range(-1, 2):
            for j in range(-1, 2):
                self.background.pos = (rel_x + i * bg_w, rel_y + j * bg_h)
                self.background.draw()

    def draw(self):
        self.draw_background()
        self.helipad.draw_with_camera(self.camera)
        for structure in self.structures:
            structure.draw_with_camera(self.camera)

        for laser in self.lasers:
            laser.draw_with_camera(self.camera)
        
        for w in self.winds:
            w.draw_with_camera(self.camera)
        
        self.player.draw()

        for stone in self.stones:
            stone.draw_with_camera(self.camera)
        
        for alien in self.aliens:
            alien.draw_with_camera(self.camera)

        x_world, y_world = self.camera.get_world_coordinates()
        self.dashboard.draw(x_world, y_world, self.player_hearts, self.time_left)

    def update_wind(self):
        self.dashboard.warnings["wind"]._surf.set_alpha(20)           
        for wind in self.winds:
            wind.update()
            if self.camera.is_on_screen(wind.x_world, wind.y_world):     
                self.dashboard.warnings["wind"]._surf.set_alpha(255)           
                if wind.colliderect(self.player):
                    self.player.vx += wind.vx * WIND_EFFECTIVENESS
                    self.player.vy += wind.vy * WIND_EFFECTIVENESS

    def update_stones(self):
        self.dashboard.warnings["stone"]._surf.set_alpha(20)
        for stone in self.stones:
            stone.update()
            if self.camera.is_on_screen(stone.x_world, stone.y_world):
                self.dashboard.warnings["stone"]._surf.set_alpha(255)                

    def update_lasers(self):
        self.lasers = [l for l in self.lasers if self.camera.is_on_screen(l.x_world, l.y_world)]
        
        # Positionen der Laserstraheln aktualisieren
        for laser in self.lasers:
            laser.update()

        # Überprüfe Kollisionen mit Steine
        for laser in self.lasers[:]: 
            for stone in self.stones[:]:
                stone.pos = self.camera.to_screen_coordinates(stone.x_world, stone.y_world)                
                if laser.colliderect(stone):
                    if laser in self.lasers: self.lasers.remove(laser)
                    if stone in self.stones: self.stones.remove(stone)
                    # Quelle: https://pixabay.com/sound-effects/film-special-effects-medium-explosion-40472/
                    sounds.explosion_medium.play() # Sound Effect by freesound_community from Pixabay
                    break

            # Alien Collision
            for alien in self.aliens[:]:
                if laser.colliderect(alien):
                    if laser in self.lasers: self.lasers.remove(laser)
                    alien.life -= 1
                    if alien.life <= 0:
                        self.aliens.remove(alien)
                    # Quelle: https://pixabay.com/sound-effects/film-special-effects-medium-explosion-40472/
                    sounds.explosion_medium.play() # Sound Effect by freesound_community from Pixabay
                    break

    def check_collisions(self):
        if self.damage_timer > 0:
            return
        danger_objects = self.stones + self.structures + self.aliens

        for obj in danger_objects:

            distance = self.player.distance_to(obj)
            if distance < obj.width//2 + self.player.width//2 - 20:
                # Schaden & Timer
                self.player_hearts -= 1
                self.damage_timer = DAMAGE_COOLDOWN
                
                # Knockback-Logik (Weg vom Objekt stoßen)
                dx = self.player.x - obj.x
                dy = self.player.y - obj.y
                
                dist = math.hypot(dx, dy)
                if dist > 0:
                    # Normalisieren und mit Kraft multiplizieren (z.B. 15)
                    self.player.vx = (dx / dist) * KNOCKBACK_FORCE
                    self.player.vy = (dy / dist) * KNOCKBACK_FORCE

    def spawn_laser(self):
        x_world, y_world = self.camera.get_world_coordinates()
        self.lasers.append(Laser(x_world, y_world, self.player.angle))
        # Quelle: https://pixabay.com/sound-effects/laser-45816/
        sounds.laser.play() # Sound Effect by freesound_community from Pixabay

    def update_aliens(self):
        self.dashboard.warnings["alien"]._surf.set_alpha(20)
        for alien in self.aliens:
            alien.update_position(*self.camera.get_world_coordinates())
            alien.pos = self.camera.to_screen_coordinates(alien.x_world, alien.y_world)
            if self.camera.is_on_screen(alien.x_world, alien.y_world):
                self.dashboard.warnings["alien"]._surf.set_alpha(255)

            if alien.beam.active:
                # Berechne die Richtung vom Spieler zum Alien
                player_x, player_y = self.camera.get_world_coordinates()
                dx = alien.x_world - player_x
                dy = alien.y_world - player_y
                dist = math.hypot(dx, dy)
                
                if dist > 0:
                    # Ziehe den Spieler in Richtung des Aliens
                    self.player.vx += (dx / dist) * BEAM_PULL_STRENGTH
                    self.player.vy += (dy / dist) * BEAM_PULL_STRENGTH

    def update(self, time_difference):
        # Timer
        self.time_left -= time_difference
        if self.damage_timer > 0:
            self.damage_timer -= time_difference

        # Schaue ob Spieler Gewinnt
        if self.helipad.check_victory(self.camera.get_world_coordinates()) and not self.game_won:
            self.game_won = True
            # Quelle https://pixabay.com/sound-effects/musical-8-bit-video-game-win-level-sound-version-1-145827/
            sounds.win.play() # Sound Effect by Jesse Grum from Pixabay

        # Inputs und spieler animieren
        self.player.handle_input()
        self.player.animate()

        # Dahsboard mit aktuellen Daten aktualisieren
        self.dashboard.update(self.helipad.x_world, self.helipad.y_world, self.camera.scroll_x, self.camera.scroll_y)
        
        # Kollision Drohne mit Objekte. Wenn ja, Knockback, wird nach zurückgedrückt
        self.check_collisions()

        # Aktualisiere alle Weltobjekte
        self.update_wind()
        self.update_lasers()
        self.update_stones()
        self.update_aliens()        

        # Kamera effekt
        # NOTE: Ein Bug von pgzero: self.player.angle muss immer wieder angegeben werden, da sonst der scale und angle nicht funktioniert
        self.player.angle = self.player.angle
        self.camera.apply_movement(self.player.vx, self.player.vy)

class Dashboard(Actor):
    def __init__(self):
        # Dashboard Hintergrund
        super().__init__("dashboard/background")
        self.anchor = ('left','top')
        self.pos = ((WIDTH - self.width) // 2, (HEIGHT - self.height))
        self.center_y = self.y + self.height // 2
        
        # Warnungen position
        warning_x = WIDTH - 100
        warning_y = self.y + 25

        self.warnings = {
            "alien": Actor("dashboard/warning/alien", pos=(warning_x, warning_y)),
            "stone": Actor("dashboard/warning/stone", pos=(warning_x, warning_y + 20)),
            "wind": Actor("dashboard/warning/wind", pos=(warning_x, warning_y + 40))
        }

        # Status
        status_x = warning_x - (self.warnings["alien"].width / 2) - 10
        status_y = HEIGHT - self.height // 2
        self.status = Actor("drone/1")
        self.status.x = status_x - (self.status.width / 2) - 50
        self.status.y = status_y

        # Position
        position_x = WIDTH // 2
        position_y = HEIGHT - self.height // 2 + 30
        self.position_info_pos = (position_x, position_y)

        # Herze (Leben)
        self.heart_ui = Actor("heart")
        self.heart_ui.scale = 1

        self.arrow = Actor("arrow", pos=(WIDTH // 2, HEIGHT - 50))

    def draw_heart(self, heart_count):
        for i in range(heart_count):
            # (Entfernung Links + Jetziges Herz*(breite + Lücke))
            self.heart_ui.pos = (80 + i*(self.heart_ui.width + 5),self.center_y)
            self.heart_ui.draw()

    def update_arrow(self, helipad_x_world, helipad_y_world, scroll_x, scroll_y):
        dist_x = helipad_x_world - (WIDTH//2 + scroll_x)
        dist_y = helipad_y_world - (HEIGHT//2 + scroll_y)

        radians = math.atan2(dist_y, dist_x)
        degrees = math.degrees(radians)

        self.arrow.angle = -degrees - 90

    def update(self, helipad_x_world, helipad_y_world, scroll_x, scroll_y):
        self.update_arrow(helipad_x_world, helipad_y_world, scroll_x, scroll_y)

    def draw(self, scroll_x, scroll_y, heart_count, time_left):
        super().draw()
        
        for warning in self.warnings.values():
            warning.draw()

        self.status.draw()

        # Position Anzeige
        screen.draw.text(f"{int(scroll_x)}/{int(scroll_y)}", center=self.position_info_pos, color="white", fontsize=16)

        # Zeit Anzeige
        screen.draw.text("Time", midleft=(250, self.center_y-10), fontsize=16, color="white", )
        screen.draw.text(f"{int(time_left//60)}:{int(time_left%60)}", midleft=(250, self.center_y+10), fontsize=32, color="white", )

        # Herz Anzeige
        self.draw_heart(heart_count)

        # Pfeil
        self.arrow.draw()

class Wind(GameObject):
    def __init__(self, x_world, y_world, angle, wind_speed=2):
        super().__init__("wind/1", x_world, y_world)
        self.images= ["wind/1","wind/2","wind/3","wind/4","wind/5","wind/6","wind/7","wind/8","wind/9", "wind/10"]
        self.scale = random.uniform(7, 15)
        self.angle = angle
        
        radians = math.radians(angle)
        self.vx = - wind_speed * math.sin(radians)
        self.vy = - wind_speed * math.cos(radians)

    # Überschreibung der update funktion von GameObjekt, da hier Geschwindigkeit nur beim 10. Bild angwendet wird
    def update(self):
        """Wind Animation und neue Windposition wird berechnet."""
        self.animate()

        if self.image == "wind/10":
            self.x_world += self.vx
            self.y_world += self.vy

    def draw_with_camera(self, camera, z_position=1):
        if camera.is_on_screen(self.x_world, self.y_world, max(self.width, self.height)):
            self.pos = camera.to_screen_coordinates(self.x_world, self.y_world, z_position)
            # BUG von Library: Hier muss das scale gemacht werden
            self.scale = self.scale
            self.draw()

# Denn Manager Generieren
app = GameManager()

# Pygame Zero Event Hooks
def on_key_down(key, unicode):
    app.handle_input(key, unicode)

def update(time_difference):
    app.update(time_difference)

def draw():
    app.draw()

pgzrun.go()