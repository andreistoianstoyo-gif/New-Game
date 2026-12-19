import pygame
from states.BaseState import BaseState
import json
from settings import WIDTH,HEIGHT
from entities.enemy import Enemy
from pathfinding.core.grid import Grid
from pathfinding.finder.a_star import AStarFinder
import pygame_gui
import random
from entities.containers import Container
from entities.weapon import Weapon

class Dungeon(BaseState):
    def __init__(self,manager,player,gold_label = None):
        super().__init__(manager,player)
        with open("level_1.json") as self.f:
            self.level_map = json.load(self.f)["map"]
        self.walls = []
        self.matrix = []
        self.gold_label = gold_label
        #matrix for A* pathfinding
        self.matrix = []
        for row_index,row in enumerate(self.level_map):
            matrix_row = []
            for col_index,tile in enumerate(row):
                if tile == "#":
                    self.walls.append(pygame.Rect(col_index * 64, row_index * 64, 64, 64))
                    matrix_row.append(0)
                else:
                    matrix_row.append(1)
            self.matrix.append(matrix_row)
        #A* pathfinding
        self.grid = Grid(matrix=self.matrix)
        self.finder = AStarFinder()

        self.camera_offset = pygame.math.Vector2(0,0)
        self.enemies = [Enemy(300,300),Enemy(900,200),Enemy(1400,400)]

        self.attack_timer = 0
        self.attack_range = 110

        self.paused = False
        pause_rect = pygame.Rect(0,0,300,240)
        pause_rect.center = (WIDTH//2, HEIGHT//2)
        self.pause_panel = pygame_gui.elements.UIPanel(
            relative_rect=pause_rect,
            manager=manager,
            visible=False,
        )
        self.resume_button = pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect((50,25),(200,45)),
            text="Resume",
            manager=manager,
            container = self.pause_panel,
        )
        self.lobby_button = pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect((50,90),(200,45)),
            text="Back to Lobby",
            manager=manager,
            container = self.pause_panel,
        )
        self.quit_button = pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect((50,155),(200,45)),
            text = "Quit",
            manager=manager,
            container=self.pause_panel,
        )
        self.containers = [
            Container(260,260,"crate"),
            Container(380,320,"crate"),
            Container(850,240,"small_chest"),
            Container(1350,420,"big_chest"),
        ]
        self.font = pygame.font.Font(None,30)
        self.loot_message = ""
        self.loot_message_timer = 0
        self.weapon = Weapon()

    def get_path(self,start_pos,end_pos):
        self.grid.cleanup()
        start = self.grid.node(int(start_pos[0]//64),int(start_pos[1] // 64))
        end = self.grid.node(int(end_pos[0] // 64),int(end_pos[1] // 64))
        path, _ = self.finder.find_path(start,end,self.grid)
        return path

    def open_container(self,container):
        container.opened = True
        drops = container.roll_loot()
        messages = []

        for item in drops:
            if item == "coins":
                amount = random.randint(30,50) if container.container_type == "big_chest" else random.randint(15,30)
                self.player.gold += amount
                if self.player.gold:
                    self.gold_label.set_text(f"Gold:{self.player.gold}")
                messages.append(f"+{amount} Gold")
            elif item == "flask":
                self.player.hp = min(self.player.max_hp, self.player.hp + 30)
                messages.append("+30 HP (Flask)")
            elif item == "weapon":
                self.player.damage += 10
                messages.append("+10 DMG (New Weapon!)")
        self.loot_message = " | ".join(messages)
        self.loot_message_timer = 2.0  


    def handle_events(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.paused = not self.paused
            if self.paused:
                self.pause_panel.show()
            else:
                self.pause_panel.hide()

        if event.type == pygame_gui.UI_BUTTON_PRESSED:
            if event.ui_element == self.resume_button:
                self.paused = False
                self.pause_panel.hide()
            elif event.ui_element == self.lobby_button:
                from states.LobbyState import LobbyState
                self.player.hp = self.player.max_hp
                self.player.player_pos.update(WIDTH//2,HEIGHT//2)
                self.next_state = LobbyState(self.manager,self.player,self.gold_label)
            elif event.ui_element == self.quit_button:
                pygame.event.post(pygame.event.Event(pygame.QUIT))

        if not self.paused and event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE and self.attack_timer <= 0:
            self.attack_timer = 0.25
            alive_enemies = []
            for enemy in self.enemies:
                if enemy.pos.distance_to(self.player.player_pos) < self.attack_range:
                    enemy.hp -= self.player.damage
                if enemy.hp>0:
                    alive_enemies.append(enemy)
                else:
                    self.player.gold += 25
                    if self.gold_label:
                        self.gold_label.set_text(f"Gold: {self.player.gold}")
            self.enemies = alive_enemies
            

            for container in self.containers:
                if not container.opened and container.is_breakable:
                    if container.pos.distance_to(self.player.player_pos) < self.attack_range:
                        container.hp -= 1
                        if container.hp <= 0:
                            self.open_container(container)

        if not self.paused and event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            player_screen_pos = pygame.math.Vector2(self.player.rect.center) - self.camera_offset
            mouse_pos = pygame.mouse.get_pos()
            if self.weapon.start_attack(player_screen_pos, mouse_pos):
                self.player.is_turning_left = mouse_pos[0] < player_screen_pos.x

        if not self.paused and event.type == pygame.KEYDOWN and event.key == pygame.K_e:
            for container in self.containers:
                if not container.opened and not container.is_breakable:
                    if container.pos.distance_to(self.player.player_pos) < 85:
                        self.open_container(container)
                        break
    def update(self,dt):
        if self.paused:
            return
        self.player.update(dt,self.walls)

        target_x = self.player.player_pos.x - WIDTH//2
        target_y = self.player.player_pos.y - HEIGHT//2
        self.camera_offset = self.camera_offset.lerp((target_x,target_y),max(0,min(1,8*dt)))

        if self.attack_timer >0:
            self.attack_timer -= dt
        if self.loot_message_timer > 0:
            self.loot_message_timer -=dt

        for enemy in self.enemies:
            distance = enemy.pos.distance_to(self.player.player_pos)
            if distance < enemy.detection_radius:
                path = self.get_path(enemy.rect.center,self.player.rect.center)
            else:
                path = []
            enemy.update(dt,path)
            if enemy.rect.colliderect(self.player.rect):
                self.player.take_damage(25)
            if self.player.hp <=0:
                from states.LobbyState import LobbyState
                self.player.hp = self.player.max_hp
                self.player.player_pos.update(WIDTH // 2, HEIGHT // 2)
                self.next_state = LobbyState(self.manager,self.player,self.gold_label)

        self.weapon.update(dt)
        if self.weapon.hit_is_active():
            hit_center = self.weapon.hit_get_center(pygame.math.Vector2(self.player.rect.center))

            alive_enemies = []
            for enemy in self.enemies:
                enemy_pos = pygame.math.Vector2(enemy.rect.center)
                if enemy_pos.distance_to(hit_center) < self.weapon.hit_radius:
                    if self.weapon.can_hit(enemy):
                        enemy.hp -= self.player.damage

                if enemy.hp > 0:
                    alive_enemies.append(enemy)
                else:
                    self.player.gold += 25
                    if self.gold_label:
                        self.gold_label.set_text(f"Gold:{self.player.gold}")
            self.enemies = alive_enemies

            for container in self.containers:
                if not container.opened and container.is_breakable:
                 if container.pos.distance_to(hit_center) < self.weapon.hit_radius:
                     if self.weapon.can_hit(container):
                         container.hp -= 1
                         if container.hp <= 0:
                             self.open_container(container)
    def cleanup(self):
        self.pause_panel.kill()

    def draw(self,screen):
        screen.fill((35,35,35))
        for self.wall in self.walls:
            pygame.draw.rect(screen,"gray",self.wall.move(-self.camera_offset.x,-self.camera_offset.y))

        for container in self.containers:
            container.draw(screen,self.camera_offset)
            if not container.opened and not container.is_breakable:
                if container.pos.distance_to(self.player.player_pos) < 85:
                    prompt = self.font.render("[E]", True, "yellow")
                    screen.blit(prompt,(container.rect.centerx - self.camera_offset.x - 14, container.rect.top - self.camera_offset.y - 26))

        self.player.draw(screen,self.camera_offset)
        self.weapon.draw(screen, pygame.math.Vector2(self.player.rect.center), self.camera_offset,self.player.is_turning_left)

        if self.attack_timer > 0.1:
            center = pygame.math.Vector2(self.player.rect.center) - self.camera_offset
            pygame.draw.circle(screen,"white",center,self.attack_range,3)

        for enemy in self.enemies:
            enemy.draw(screen,self.camera_offset)

        hp_ratio = max(0,self.player.hp/self.player.max_hp)

        if self.loot_message_timer > 0:
            message_surface = self.font.render(self.loot_message, True, "gold")
            message_rect = message_surface.get_rect(center = (WIDTH // 2,50))
            screen.blit(message_surface,message_rect)
        pygame.draw.rect(screen, "darkred",(20,76,220,20))
        pygame.draw.rect(screen, "limegreen",(20,76,int(220 * hp_ratio),20))
        pygame.draw.rect(screen, "white",(20,76,220,20),2)
        