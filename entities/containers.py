import pygame
import random

LOOT_TABLES = {
    "crate": [
        ("coins",55),
        ("flask",35),
        ("weapon",10),
    ],
    "small_chest": [
        ("coins",35),
        ("flask",30),
        ("weapon",35),
    ],
    "big_chest": [
        ("weapon",75),
        ("coins",15),
        ("flask",10),
    ],
}

class Container:
    def __init__(self,x,y,container_type = "crate"):
        self.container_type  = container_type
        self.pos = pygame.math.Vector2(x,y)
        self.opened = False

        #crates break, chest open
        self.is_breakable = (container_type == "crate")
        self.hp = 1 if self.is_breakable else 999

        size = (52,40) if container_type == "big_chest" else (36,36)
        self.rect = pygame.Rect(0,0,size[0],size[1])
        self.rect.center = (x,y)

        self.image = pygame.Surface(size,pygame.SRCALPHA)
        if container_type == "crate":
            self.image.fill("saddlebrown")
            pygame.draw.rect(self.image,"peru",(0,0,size[0],size[1]),4)
            pygame.draw.line(self.image,"peru",(0,0),size,3)
        elif container_type == "small_chest":
            self.image.fill("sienna")
            pygame.draw.rect(self.image,"gold",(0,0,size[0],size[1]),4)
            pygame.draw.rect(self.image,"gold",(size[0] // 2 - 4, size[1] // 2 - 4,8,8))
        elif container_type == "big_chest":
            self.image.fill("indigo")
            pygame.draw.rect(self.image, "gold", (0,0,size[0],size[1]),4)
            pygame.draw.rect(self.image, "gold", (size[0] // 2 - 5, size[1] // 2 - 5,10,10))

    def roll_loot(self):
        table = LOOT_TABLES[self.container_type]
        items = [ item for item, weight in table]
        weights = [weight for item,weight in table]

        drops_count = 2 if self.container_type == "big_chest" else 1
        return random.choices(items, weights=weights, k = drops_count)

    def draw(self,screen,camera_offset = (0,0)):
        if self.opened:
            return
        draw_pos = (self.rect.x - camera_offset[0],self.rect.y - camera_offset[1])
        screen.blit(self.image,draw_pos)