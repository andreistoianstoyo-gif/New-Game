import pygame
from states.BaseState import BaseState

class Dungeon(BaseState):
    def __init__(self,manager,player):
        super().__init__(manager,player)

    def handle_events(self, event):
        pass

    def update(self,dt):
        self.player.update(dt)

    def draw(self,screen):
        screen.fill((35,35,35))
        self.player.draw(screen)