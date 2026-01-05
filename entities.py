import pygame
from constants import *

class Card:
    def __init__(self, element, x, y, image):
        self.element = element
        self.image = image
        self.rect = pygame.Rect(x, y, CARD_W - 8, CARD_H - 8)
        self.is_flipped = False
        self.is_matched = False
        self.is_inked = False
        self.is_locked = False
        self.darken_timer = 0  # 新增：記錄變暗結束的時間點

    def draw(self, screen, show_front):
        if self.is_matched: return
        
        # 決定是否顯示正面
        is_showing = self.is_flipped or show_front or self.is_locked
        
        if is_showing:
            if self.is_inked and not show_front:
                pygame.draw.rect(screen, COLOR_INK, self.rect, border_radius=5)
            else:
                pygame.draw.rect(screen, (255, 255, 255), self.rect, border_radius=5)
                screen.blit(self.image, (self.rect.x, self.rect.y))
        else:
            color = COLOR_INK if self.is_inked else COLOR_CARD_BACK
            pygame.draw.rect(screen, color, self.rect, border_radius=5)
        
        # --- 新增：點擊變暗動畫 (0.5秒) ---
        if pygame.time.get_ticks() < self.darken_timer:
            # 建立一個與卡片等大的半透明黑色遮罩
            overlay = pygame.Surface((self.rect.width, self.rect.height), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 150)) # 150 為透明度
            screen.blit(overlay, self.rect.topleft)
        # ------------------------------

        pygame.draw.rect(screen, (200, 200, 200), self.rect, 1, border_radius=5)

class ImageButton:
    def __init__(self, x, y, image, w, h):
        self.image = pygame.transform.smoothscale(image, (w, h))
        self.rect = self.image.get_rect(topleft=(x, y))

    def draw(self, screen):
        screen.blit(self.image, self.rect)

    def is_clicked(self, pos):
        return self.rect.collidepoint(pos)