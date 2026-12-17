import pygame
import pygame_gui
from states.BaseState import BaseState
from settings import WIDTH,HEIGHT

class Shop:
    def __init__(self,manager,player,gold_label):
        self.manager = manager
        self.player = player
        self.gold_label = gold_label
        self.not_enough_coins = False
        self.wait_timer = 0

        self.text = pygame_gui.elements.UITextBox(
            html_text="NOT ENOUGH",
            relative_rect=pygame.Rect((WIDTH // 2,100),(200,200)),
            manager=manager,
            object_id="#text",
        )
        self.text.hide()

        self.shop_rect = pygame.Rect(0,0,450,612)
        self.shop_rect.center = (WIDTH//2,HEIGHT//2)
        self.shop_panel = pygame_gui.elements.UIPanel(
            relative_rect=self.shop_rect,
            manager=manager,
            object_id="#shop_panel",
            visible=False,
        )

        self.raw_shop_bg = pygame.image.load("assets/shop_bg.png").convert_alpha()
        self.shop_bg_surface = pygame.transform.scale_by(self.raw_shop_bg,3)

        self.eye_iris_surface = pygame.transform.scale_by(pygame.image.load("assets/iris.png").convert_alpha(),3)
        self.pupil_surface = pygame.transform.scale_by(pygame.image.load("assets/pupil.png").convert_alpha(),3)

        self.shop_bg_image = pygame_gui.elements.UIImage(
            relative_rect=pygame.Rect((0,0),(450,612)),
            image_surface=self.shop_bg_surface,
            manager=manager,
            container=self.shop_panel
        )
        self.x_button = pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect((306,30),(115,60)),
            text = "",
            manager=manager,
            container=self.shop_panel,
            object_id="#x_button",
        )
        self.buy_button = pygame_gui.elements.UIButton(
            pygame.Rect((175,480),(100,60)),
            text="Buy",
            manager=manager,
            container=self.shop_panel,
            object_id="#buy_button",
        )

    def handle_events(self,event):
        if event.type == pygame_gui.UI_BUTTON_PRESSED:
            if event.ui_element == self.x_button:
                self.shop_panel.hide()
            elif self.shop_panel.visible and event.ui_element == self.buy_button:
                if self.player.gold >= 50:
                    self.player.gold -= 50
                    self.player.damage += 15
                    self.gold_label.set_text(f"Gold: {self.player.gold}")
                else:
                    self.not_enough_coins = True

    def update(self,dt):
        if self.not_enough_coins:
            self.wait_timer += dt
            self.text.show()
            if self.wait_timer > 2:
                self.wait_timer = 0
                self.text.hide()
                self.not_enough_coins = False

    def cleanup(self):
        self.shop_panel.kill()
        self.text.kill()

    def draw(self,screen):
        if self.shop_panel.visible:
            self.eye_center = pygame.math.Vector2(self.shop_panel.rect.x + 360, self.shop_panel.rect.y + 63)

            self.iris_rect = self.eye_iris_surface.get_rect(center = self.eye_center)
            screen.blit(self.eye_iris_surface,self.iris_rect)

            self.mouse_pos = pygame.math.Vector2(pygame.mouse.get_pos())
            self.offset = (self.mouse_pos - self.eye_center) * 0.05
            self.offset.x = max(-100,min(100,self.offset.x))
            self.offset.y = max(-200,min(100,self.offset.y))

            self.snap_x = round(self.offset.x/3) * 3
            self.snap_y = round(self.offset.y/3) * 3

            self.pupil_rect = self.pupil_surface.get_rect(center=(self.eye_center.x + self.snap_x,self.eye_center.y + self.snap_y))
            screen.blit(self.pupil_surface,self.pupil_rect)


class LobbyState(BaseState):
    def __init__(self,manager,player,gold_label):
        super().__init__(manager,player)
        self.shop = Shop(manager,player,gold_label)

        self.npc_img = pygame.Surface((100,100))
        self.npc_img.fill("red")
        self.npc_rect = pygame.Rect(100,100,100,100)
        self.door_rect = pygame.Rect(1100,300,60,150)
        self.e_prompt = pygame_gui.elements.UITextBox(
            html_text="E",
            relative_rect=pygame.Rect((0 ,0),(30,30)),
            manager=manager,
            object_id="#button",
        )
        self.e_prompt.hide()
        self.gold_label = gold_label

    def handle_events(self,event):
        if (self.npc_rect.colliderect(self.player.rect) and event.type == pygame.KEYDOWN and event.key == pygame.K_e):
            if self.shop.shop_panel.visible:
                self.shop.shop_panel.hide()
            else:
                self.shop.shop_panel.show()

        self.shop.handle_events(event)

        if (self.door_rect.colliderect(self.player.rect) and event.type == pygame.KEYDOWN and event.key == pygame.K_e):
            from states.Dungeon import Dungeon
            self.next_state = Dungeon(self.manager, self.player,self.gold_label)



    def update(self,dt):
        if self.npc_rect.colliderect(self.player.rect) and not self.shop.shop_panel.visible:
            self.e_prompt.set_relative_position((self.player.rect.x + 10,self.player.rect.y - 35))
            self.e_prompt.show()
        else:
            self.e_prompt.hide()

        if not self.shop.shop_panel.visible:
            self.player.update(dt)

        self.shop.update(dt)

        if self.door_rect.colliderect(self.player.rect):
            self.e_prompt.set_relative_position((self.player.rect.x + 10,self.player.rect.y - 35))
            self.e_prompt.show()

    def cleanup(self):
        self.shop.cleanup()
        self.e_prompt.kill()

    def draw(self,screen):
        screen.blit(self.npc_img,self.npc_rect)
        pygame.draw.rect(screen,"saddlebrown",self.door_rect)
        self.player.draw(screen)
        self.shop.draw(screen)
        
        