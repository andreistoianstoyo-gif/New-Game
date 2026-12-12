import pygame

class Enemy:
    def __init__(self,x,y):
        self.pos = pygame.math.Vector2(x,y)
        self.rect = pygame.Rect(x,y,48,48)
        self.speed = 120

    def draw(self,screen,camera_offset):
        pygame.draw.rect(screen,"crimson",self.rect.move(-camera_offset.x,-camera_offset.y))