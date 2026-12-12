import pygame
from states.BaseState import BaseState
import json
from entities.player import Player
from settings import WIDTH,HEIGHT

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

    def handle_events(self, event):
        pass

    def update(self,dt):
        self.player.update(dt,self.walls)
        self.camera_offset.x = self.player.player_pos.x - WIDTH//2
        self.camera_offset.y = self.player.player_pos.y - HEIGHT//2

    def draw(self,screen):
        screen.fill((35,35,35))
        for self.wall in self.walls:
            pygame.draw.rect(screen,"gray",self.wall.move(-self.camera_offset.x,-self.camera_offset.y))
        self.player.draw(screen,self.camera_offset)