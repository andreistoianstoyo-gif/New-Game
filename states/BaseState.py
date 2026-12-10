import pygame

class BaseState:
    def __init__(self,manager,player):
        self.manager = manager
        self.player = player
        self.next_state = None

    def handle_events(self,event):
        pass

    def update(self,dt):
        pass

    def cleanup(self):
        pass

    def draw(self,screen):
        pass