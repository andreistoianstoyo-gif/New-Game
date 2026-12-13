import pygame
from states.BaseState import BaseState
import json
from entities.player import Player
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

        for self.row_index,self.row in enumerate(self.level_map):
            for self.col_index,self.tile in enumerate(self.row):
                if self.tile == "#":
                    self.walls.append(pygame.Rect(self.col_index * 64, self.row_index * 64,64,64))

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
        self.path = []

    def get_path(self,start_pos,end_pos):
        self.grid.cleanup()
        start = self.grid.node(int(start_pos[0]//64),int(start_pos[1] // 64))
        end = self.grid.node(int(end_pos[0] // 64),int(end_pos[1] // 64))
        path, _ = self.finder.find_path(start,end,self.grid)
        return path

    def handle_events(self, event):
        pass

    def update(self,dt):
        self.player.update(dt,self.walls)
        self.camera_offset.x = self.player.player_pos.x - WIDTH//2
        self.camera_offset.y = self.player.player_pos.y - HEIGHT//2
        enemy = self.enemies[0]
        distance = enemy.pos.distance_to(self.player.player_pos)
        if distance < enemy.detection_radius:
            self.path = self.get_path(enemy.rect.center,self.player.rect.center)
        else:
            self.path = []
        enemy.update(dt,self.path)
    def draw(self,screen):
        screen.fill((35,35,35))
        for self.wall in self.walls:
            pygame.draw.rect(screen,"gray",self.wall.move(-self.camera_offset.x,-self.camera_offset.y))
        self.player.draw(screen,self.camera_offset)
        for enemy in self.enemies:
            enemy.draw(screen,self.camera_offset)
        for node in self.path:
            x = node.x * 64 + 32 - self.camera_offset.x
            y = node.y * 64 + 32 - self.camera_offset.y
            pygame.draw.circle(screen,"lime",(x,y),6)