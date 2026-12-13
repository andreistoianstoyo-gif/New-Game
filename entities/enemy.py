import pygame

class Enemy:
    def __init__(self,x,y):
        self.pos = pygame.math.Vector2(x,y)
        self.rect = pygame.Rect(x,y,48,48)
        self.speed = 120
        self.detection_radius = 600

    def update(self,dt,path):
        if len(path) > 1:
            next_node = path[1]
            target = pygame.math.Vector2(next_node.x * 64 + 32,next_node.y * 64 + 32)
            direction = target - pygame.math.Vector2(self.rect.center)
            if direction.length() > 0:
                self.pos += direction.normalize() * self.speed * dt
                self.rect.topleft = (round(self.pos.x), round(self.pos.y))

    def draw(self,screen,camera_offset):
        screen_rect = self.rect.move(-camera_offset.x,-camera_offset.y)
        pygame.draw.rect(screen,"crimson",self.rect.move(-camera_offset.x,-camera_offset.y))
        pygame.draw.circle(screen,"yellow",screen_rect.center,self.detection_radius,3)