import pygame
from constants import *

class Card:
    def __init__(self, element, x, y, image):
        self.element = element
        self.image = image # 傳入縮放後的元素圖片
        self.rect = pygame.Rect(x, y, CARD_W - 8, CARD_H - 8)
        self.is_flipped = False
        self.is_matched = False
        self.is_inked = False
        self.is_locked = False

    def draw(self, screen, show_front):
        if self.is_matched: return
        
        is_showing = self.is_flipped or show_front or self.is_locked
        if is_showing:
            # 繪製正面
            if self.is_inked and not show_front:
                # 墨汁覆蓋：完全黑掉
                pygame.draw.rect(screen, COLOR_INK, self.rect, border_radius=5)
            else:
                # 正常繪製元素圖片
                # 先畫一個底色背景讓圖片更清晰
                pygame.draw.rect(screen, (255, 255, 255), self.rect, border_radius=5)
                screen.blit(self.image, (self.rect.x, self.rect.y))
        else:
            # 繪製背面 (灰色或墨汁黑色)
            color = COLOR_INK if self.is_inked else COLOR_CARD_BACK
            pygame.draw.rect(screen, color, self.rect, border_radius=5)
        
        # 繪製外框
        pygame.draw.rect(screen, (200, 200, 200), self.rect, 3, border_radius=10)

class ImageButton:
    def __init__(self, x, y, image, w, h):
        self.image = pygame.transform.smoothscale(image, (w, h))
        self.rect = self.image.get_rect(topleft=(x, y))

    def draw(self, screen):
        screen.blit(self.image, self.rect)

    def is_clicked(self, pos):
        return self.rect.collidepoint(pos)