import pygame
from states.BaseState import BaseState
import json
from settings import WIDTH,HEIGHT
from entities.enemy import Enemy
from pathfinding.core.grid import Grid
from pathfinding.finder.a_star import AStarFinder

class Dungeon(BaseState):
    def __init__(self,manager,player):
        super().__init__(manager,player)
        with open("level_1.json") as self.f:
            self.level_map = json.load(self.f)["map"]
        self.walls = []
        self.matrix = []

        for row_index,row in enumerate(self.level_map):
            matrix_row = []
            for col_index,tile in enumerate(row):
                if tile == "#":
                    self.walls.append(pygame.Rect(col_index * 64, row_index * 64,64,64))
                    matrix_row.append(0)
                else:
                    matrix_row.append(1)
            self.matrix.append(matrix_row)

        self.grid = Grid(matrix=self.matrix)
        self.finder = AStarFinder()

        self.camera_offset = pygame.math.Vector2(0,0)
        self.enemies = [Enemy(300,300)]
        #matrix for A* pathfinding
        self.matrix = []
        for row in self.level_map:
            matrix_row = []
            for tile in row:
                if tile == "#":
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

    def get_path(self,start_pos,end_pos):
        self.grid.cleanup()
        start = self.grid.node(int(start_pos[0]//64),int(start_pos[1] // 64))
        end = self.grid.node(int(end_pos[0] // 64),int(end_pos[1] // 64))
        path, _ = self.finder.find_path(start,end,self.grid)
        return path

    def handle_events(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE and self.attack_timer <= 0:
            self.attack_timer = 0.25
            for enemy in self.enemies:
                if enemy.pos.distance_to(self.player.player_pos) < self.attack_range:
                    enemy.hp -= 35
            self.enemies = [e for e in self.enemies if e.hp >0]

    def update(self,dt):

        self.player.update(dt,self.walls)

        target_x = self.camera_offset.x = self.player.player_pos.x - WIDTH//2
        target_y = self.camera_offset.y = self.player.player_pos.y - HEIGHT//2
        self.camera_offset = self.camera_offset.lerp((target_x,target_y),max(0,min(1,8*dt)))

        if self.attack_timer >0:
            self.attack_timer -= dt

        for enemy in self.enemies:
            distance = enemy.pos.distance_to(self.player.player_pos)
            if distance < enemy.detection_radius:
                path = self.get_path(enemy.rect.center,self.player.rect.center)
            else:
                path = []
            enemy.update(dt,path)

    def draw(self,screen):
        screen.fill((35,35,35))
        for self.wall in self.walls:
            pygame.draw.rect(screen,"gray",self.wall.move(-self.camera_offset.x,-self.camera_offset.y))

        self.player.draw(screen,self.camera_offset)

        if self.attack_timer > 0.1:
            center = pygame.math.Vector2(self.player.rect.center) - self.camera_offset
            pygame.draw.circle(screen,"white",center,self.attack_range,3)

        for enemy in self.enemies:
            enemy.draw(screen,self.camera_offset)
        