import pygame
import random
import os
import time
from constants import *
from entities import Card, ImageButton

class GameApp:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Alchemy Memory: Final Beta")
        self.clock = pygame.time.Clock()
        
        # 預先定義結束畫面按鈕範圍
        self.end_menu_btn_rect = pygame.Rect(0, 0, 0, 0)
        
        self.load_assets()
        self.state = STATE_MENU
        self.reset_game_stats()

    def load_assets(self):
        # 資源路徑
        path = r"C:\Users\eason_zbtte3n\Desktop\Algame\assets"
        
        # 載入與縮放基礎資源
        self.bg_img = pygame.transform.smoothscale(pygame.image.load(os.path.join(path, "background.png")), (WIDTH, HEIGHT))
        self.boss_img = pygame.transform.smoothscale(pygame.image.load(os.path.join(path, "boss.png")), (350, 200))
        self.title_img = pygame.transform.smoothscale(pygame.image.load(os.path.join(path, "title.png")), (900, 250))
        self.start_btn = ImageButton(WIDTH//2 - 200, HEIGHT//2 + 150, pygame.image.load(os.path.join(path, "start.png")), 400, 140)
        
        # 載入 6 大元素圖片
        self.element_imgs = {}
        for name in ["Fire", "Water", "Wind", "Thunder", "Light", "Dark"]:
            img_path = os.path.join(path, name.lower() + ".png")
            img = pygame.image.load(img_path).convert_alpha()
            self.element_imgs[name] = pygame.transform.smoothscale(img, (CARD_W - 10, CARD_H - 10))

        # 字體設定
        self.font_l = pygame.font.SysFont("Microsoft JhengHei", 72, bold=True) # 中央戰報
        self.font_m = pygame.font.SysFont("Arial", 42)
        self.font_s = pygame.font.SysFont("Microsoft JhengHei", 24, bold=True)
        
        # 右上角選單按鈕
        self.menu_btn_rect = pygame.Rect(WIDTH - 180, 20, 150, 50)

    def reset_game_stats(self):
        """ 重置所有遊戲數據 """
        self.player_hp = 100
        self.player_atk = 10
        self.boss_hp, self.boss_max_hp = 2000, 2000
        self.boss_ink_cd, self.boss_scramble_cd = 2, 4
        self.boss_dark_turns = 0
        self.atk_buff_turns = 0
        self.combo_energy = 0
        self.matched_this_turn = 0
        self.info_text = ""
        self.boss_hit_timer = 0
        self.state_timer = 0
        self.flipped = []
        self.setup_grid()

    def setup_grid(self):
        """ 初始化 10x5 網格 (50張牌) """
        names = ["Fire", "Water", "Wind", "Thunder", "Light", "Dark"]
        # 確保成對：前 48 張為 8 組 6 元素，最後 2 張隨機抽一對
        pool = (names * 8) + [random.choice(names)] * 2
        random.shuffle(pool)
        
        self.grid = []
        for i in range(50):
            elem = pool[i]
            x = OFFSET_X + (i % 10) * CARD_W
            y = OFFSET_Y + (i // 10) * CARD_H
            self.grid.append(Card(elem, x, y, self.element_imgs[elem]))

    def trigger_element(self, element):
        """ 觸發首消元素技能：僅設定技能前綴，傷害數值由 update 實時累加 """
        skill_prefix = f"【{element}技能】"
        if element == "Fire":
            for c in self.grid: c.is_inked = False
            self.atk_buff_turns = 3
        elif element == "Water":
            self.player_hp = min(100, self.player_hp + 20)
        elif element == "Thunder":
            self.boss_ink_cd += 1; self.boss_scramble_cd += 1
        elif element == "Wind":
            self.state = STATE_WIND; self.state_timer = pygame.time.get_ticks()
        elif element == "Light":
            targets = random.sample([c for c in self.grid if not c.is_matched and not c.is_locked], random.randint(3, 6))
            for t in targets: t.is_locked = True
        elif element == "Dark":
            self.boss_dark_turns = 2
        
        # 暫時儲存技能名稱，供 update 組合顯示
        self.current_skill_name = skill_prefix

    def handle_gravity(self):
        """ 處理方塊掉落與補充 """
        for c in range(GRID_COLS):
            idx_list = [r * GRID_COLS + c for r in range(GRID_ROWS)]
            rem = [(g.element, g.is_inked, g.is_locked) for i in idx_list if not (g := self.grid[i]).is_matched]
            while len(rem) < GRID_ROWS:
                rem.insert(0, (random.choice(ELEMENT_NAMES), False, False))
            for r in range(GRID_ROWS):
                i = idx_list[r]
                elem, ink, lock = rem[r]
                self.grid[i].element = elem
                self.grid[i].image = self.element_imgs[elem]
                self.grid[i].is_inked, self.grid[i].is_locked = ink, lock
                self.grid[i].is_matched = self.grid[i].is_flipped = False

    def draw_ui(self):
        """ 繪製所有 UI 元件 """
        self.screen.blit(self.bg_img, (0,0))
        
        # --- 狀態：主選單 ---
        if self.state == STATE_MENU:
            self.screen.blit(self.title_img, (WIDTH//2 - 450, 200))
            self.start_btn.draw(self.screen)
            return

        # --- 1. BOSS 區域 ---
        bx, by = WIDTH//2 - 175, 20
        is_hit = (pygame.time.get_ticks() - self.boss_hit_timer < 500)
        offset_y = -15 if (is_hit and pygame.time.get_ticks()//100%2==0) else 0
        self.screen.blit(self.boss_img, (bx, by + offset_y))
        
        # Boss 血條與技能 CD
        bw = GRID_COLS * CARD_W
        self.screen.blit(self.font_s.render(f"噴墨 CD: {self.boss_ink_cd}  擾亂 CD: {self.boss_scramble_cd}", True, (255, 255, 255)), (OFFSET_X, 170))
        
        # 繪製 Boss 血條背景與主體
        pygame.draw.rect(self.screen, (30, 30, 30), (OFFSET_X, 230, bw, 25))
        pygame.draw.rect(self.screen, COLOR_BOSS, (OFFSET_X, 230, bw*(max(0, self.boss_hp)/self.boss_max_hp), 25))
        self.screen.blit(self.font_s.render("BOSS", True, (255,255,255)), (OFFSET_X, 200))

        # --- 新增：在血條右側顯示暗元素負面效果 ---
        if self.boss_dark_turns > 0:
            # 設定顯示位置：血條右端再往右偏移 20 像素
            status_x = OFFSET_X + bw + 20
            status_y = 230
            
            # 繪製一個暗紫色的小標籤背景
            status_rect = pygame.Rect(status_x, status_y - 5, 140, 35)
            pygame.draw.rect(self.screen, (60, 20, 80), status_rect, border_radius=5)
            pygame.draw.rect(self.screen, ELEMENTS["Dark"], status_rect, 2, border_radius=5)
            
            # 繪製狀態文字
            dark_msg = f"脆弱: {self.boss_dark_turns} 回合"
            dark_txt = self.font_s.render(dark_msg, True, (230, 180, 255))
            self.screen.blit(dark_txt, (status_x + 10, status_y))
        # ------------------------------------------

        # --- 2. 中央戰報欄 ---
        info_rect = pygame.Rect(OFFSET_X, 280, bw, 110)
        pygame.draw.rect(self.screen, (0, 0, 0, 160), info_rect, border_radius=15)
        pygame.draw.rect(self.screen, (0, 200, 255), info_rect, 2, border_radius=15)
        if self.info_text:
            color = COLOR_FLOW if self.state in [STATE_PREVIEW, STATE_FLOW] else (255,255,255)
            t = self.font_l.render(self.info_text, True, color)
            self.screen.blit(t, (info_rect.centerx - t.get_width()//2, info_rect.centery - t.get_height()//2))

        # --- 3. 左側 Sidebar (Player 資訊) ---
        sx, sy, sh = OFFSET_X - 220, OFFSET_Y, GRID_ROWS * CARD_H
        label_player = self.font_s.render("PLAYER", True, (255, 255, 255))
        self.screen.blit(label_player, (sx - label_player.get_width() - 20, sy + 20))
        cur_atk = self.player_atk + (5 if self.atk_buff_turns > 0 else 0)
        atk_txt = self.font_s.render(f"ATK: {cur_atk}", True, COLOR_FLOW)
        self.screen.blit(atk_txt, (sx - atk_txt.get_width() - 20, sy + 60))

        # HP 與 FLOW 條
        pygame.draw.rect(self.screen, (30, 30, 30), (sx, sy, 45, sh))
        pygame.draw.rect(self.screen, COLOR_HP, (sx, sy + (sh - sh*(max(0, self.player_hp)/100)), 45, sh*(max(0, self.player_hp)/100)))
        self.screen.blit(self.font_s.render("HP", True, COLOR_HP), (sx + 8, sy - 35))
        pygame.draw.rect(self.screen, (30, 30, 30), (sx + 75, sy, 45, sh))
        pygame.draw.rect(self.screen, COLOR_FLOW, (sx + 75, sy + (sh - sh*(self.combo_energy/100)), 45, sh*(self.combo_energy/100)))
        self.screen.blit(self.font_s.render("FLOW", True, COLOR_FLOW), (sx + 70, sy - 35))

        # --- 4. 右上角選單 ---
        pygame.draw.rect(self.screen, (60, 60, 80), self.menu_btn_rect, border_radius=10)
        pygame.draw.rect(self.screen, (200, 200, 200), self.menu_btn_rect, 2, border_radius=10)
        btn_t = self.font_s.render("MENU", True, (255, 255, 255))
        self.screen.blit(btn_t, (self.menu_btn_rect.centerx - btn_t.get_width()//2, self.menu_btn_rect.centery - btn_t.get_height()//2))

    def draw_end_screen(self):
        """ 獨立的結束畫面渲染：確保遮罩與文字在最上層 """
        if self.state in ["WIN", "GAMEOVER"]:
            # 1. 建立覆蓋全螢幕（包含卡牌）的黑色半透明遮罩
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 200)) # 200 的透明度
            self.screen.blit(overlay, (0, 0))

            # 2. 顯示 WIN 或 GAME OVER 文字
            msg = "WIN" if self.state == "WIN" else "GAME OVER"
            color = COLOR_FLOW if self.state == "WIN" else COLOR_BOSS
            t = self.font_l.render(msg, True, color)
            self.screen.blit(t, (WIDTH//2 - t.get_width()//2, HEIGHT//2 - 100))

            # 3. 結束畫面的 MENU 按鈕
            self.end_menu_btn_rect = pygame.Rect(WIDTH//2 - 75, HEIGHT//2 + 50, 150, 50)
            pygame.draw.rect(self.screen, (60, 60, 80), self.end_menu_btn_rect, border_radius=10)
            pygame.draw.rect(self.screen, (200, 200, 200), self.end_menu_btn_rect, 2, border_radius=10)
            btn_t = self.font_s.render("MENU", True, (255, 255, 255))
            self.screen.blit(btn_t, (self.end_menu_btn_rect.centerx - btn_t.get_width()//2, self.end_menu_btn_rect.centery - btn_t.get_height()//2))    

    def boss_action(self):
        """ 處理 Boss 技能觸發與 CD，確保歸零時立即重置 """
        # 1. 噴墨技能處理
        self.boss_ink_cd -= 1
        if self.boss_ink_cd <= 0:
            self.info_text = "BOSS: DIGITAL INK!"
            # 隨機選取未配對的卡牌噴墨
            available_cards = [c for c in self.grid if not c.is_matched]
            targets = random.sample(available_cards, min(len(available_cards), 10))
            for t in targets: t.is_inked = True
            self.boss_ink_cd = 2 # 觸發後立即重設為 2，防止變負數

        # 2. 擾亂技能處理
        self.boss_scramble_cd -= 1
        if self.boss_scramble_cd <= 0:
            # 切換到擾亂狀態並啟動計時器
            self.state = STATE_SCRAMBLE
            self.state_timer = pygame.time.get_ticks()
            self.boss_scramble_cd = 4 # 觸發後立即重設為 4，防止變負數

    def update(self):
        now = pygame.time.get_ticks()

        # 結束狀態不更新
        if self.state in ["WIN", "GAMEOVER"]: return

        # 計算當前預計傷害的輔助邏輯
        def get_potential_dmg():
            cur_atk = self.player_atk + (5 if self.atk_buff_turns > 0 else 0)
            d = self.matched_this_turn * 2 * cur_atk
            if self.boss_dark_turns > 0: d *= 1.5
            return int(d)

        # --- 1. 預覽狀態 ---
        if self.state == STATE_PREVIEW:
            elap = now - self.state_timer
            if elap > 5000: self.state = STATE_PLAYING; self.info_text = ""
            else: self.info_text = f"Ready {5 - elap//1000}"
        
        # --- 2. 遊戲進行中：即時顯示累計傷害 ---
        elif self.state == STATE_PLAYING:
            if self.matched_this_turn > 0:
                skill_txt = getattr(self, 'current_skill_name', "")
                self.info_text = f"{skill_txt} 預計傷害: {get_potential_dmg()}"
            else:
                self.info_text = ""
                self.current_skill_name = ""

        # --- 3. 風元素狀態 ---
        elif self.state == STATE_WIND:
            self.info_text = f"風元素掃描中... (預計傷害: {get_potential_dmg()})"
            if now - self.state_timer > 3000: self.state = STATE_PLAYING

        # --- 4. 觸手擾亂狀態 ---
        elif self.state == STATE_SCRAMBLE:
            elapsed = now - self.state_timer
            if elapsed < 1000: self.info_text = "BOSS: 觸手擾亂中..."
            elif elapsed < 1100:
                if "DONE" not in self.info_text:
                    for _ in range(2):
                        r, c = random.randint(0, 2), random.randint(0, 7)
                        ixs = [(r+dr)*GRID_COLS+(c+dc) for dr in range(3) for dc in range(3)]
                        els = [self.grid[i].element for i in ixs]
                        random.shuffle(els)
                        for i, ix in enumerate(ixs):
                            self.grid[ix].element = els[i]
                            self.grid[ix].image = self.element_imgs[els[i]]
                    self.info_text = "BOSS: SCRAMBLE DONE!"
            else: self.state = STATE_PLAYING; self.boss_scramble_cd = 4

        # --- 5. 配對暫停：配對成功後立即更新傷害顯示 ---
        elif self.state == STATE_MATCH_PAUSE:
            if now - self.state_timer > 500:
                c1, c2 = self.flipped
                if c1.element == c2.element:
                    if self.matched_this_turn == 0: self.trigger_element(c1.element)
                    c1.is_matched = c2.is_matched = True
                    self.matched_this_turn += 1
                    self.combo_energy = min(100, self.combo_energy + (self.matched_this_turn * 5))
                    self.flipped = []
                    
                    # 更新傷害顯示
                    skill_txt = getattr(self, 'current_skill_name', "")
                    self.info_text = f"{skill_txt} 預計傷害: {get_potential_dmg()}"
                    
                    if self.combo_energy >= 100: self.state = STATE_FLOW; self.state_timer = now
                    elif self.state == STATE_MATCH_PAUSE: self.state = STATE_PLAYING
                else:
                    self.state = STATE_CALC; self.state_timer = now

        # --- 6. 傷害結算：此時才真正扣除 Boss 血量 ---
        elif self.state == STATE_CALC:
            if now - self.state_timer > 1200:
                dmg = get_potential_dmg()
                if dmg > 0:
                    self.boss_hp -= dmg
                    self.boss_hit_timer = now
                    self.info_text = f"總計造成 {dmg} 點傷害！"
                
                self.player_hp -= 10
                self.boss_action()
                self.handle_gravity()
                if self.atk_buff_turns > 0: self.atk_buff_turns -= 1
                if self.boss_dark_turns > 0: self.boss_dark_turns -= 1
                
                if self.boss_hp <= 0: self.state = "WIN"; return
                if self.player_hp <= 0: self.state = "GAMEOVER"; return
                
                self.matched_this_turn, self.flipped, self.current_skill_name = 0, [], ""
                self.state = STATE_PREVIEW; self.state_timer = now

        # --- 7. FLOW 模式 ---
        elif self.state == STATE_FLOW:
            rem = 5 - (now - self.state_timer)//1000
            self.info_text = f"FLOW MODE ({max(0, rem)}s) | 累計傷害: {get_potential_dmg()}"
            if now - self.state_timer > 5000: self.combo_energy = 0; self.state = STATE_CALC; self.state_timer = now
    def run(self):
        while True:
            self.screen.fill(COLOR_BG); now = pygame.time.get_ticks()
            for event in pygame.event.get():
                if event.type == pygame.QUIT: pygame.quit(); return
                if event.type == pygame.MOUSEBUTTONDOWN:
                    p = pygame.mouse.get_pos()
                    
                    if self.state == STATE_MENU:
                        if self.start_btn.is_clicked(p):
                            self.reset_game_stats(); self.state = STATE_PREVIEW; self.state_timer = now
                    elif self.state in ["WIN", "GAMEOVER"]:
                        if hasattr(self, 'end_menu_btn_rect') and self.end_menu_btn_rect.collidepoint(p):
                            self.state = STATE_MENU
                    else:
                        # 遊戲內選單優先偵測
                        if self.menu_btn_rect.collidepoint(p):
                            self.state = STATE_MENU
                            continue 
                        
                        # --- 修正點：Flow 模式點擊偵測 ---
                        if self.state == STATE_FLOW:
                            for c in self.grid:
                                if c.rect.collidepoint(p) and not c.is_matched:
                                    target = c.element
                                    # 消除全場同元素
                                    for c2 in self.grid:
                                        if not c2.is_matched and c2.element == target:
                                            c2.is_matched = True
                                            self.matched_this_turn += 1
                                    self.handle_gravity()
                        
                       # 普通遊戲點擊 (修正：加入變暗動畫與防重觸發)
                        elif self.state == STATE_PLAYING and len(self.flipped) < 2:
                            for c in self.grid:
                                if c.rect.collidepoint(p) and not c.is_matched:
                                    # 只有在卡片是背面時才觸發翻面與變暗
                                    if not c.is_flipped:
                                        c.is_flipped = True
                                        # 設定變暗 500 毫秒 (0.5秒)
                                        c.darken_timer = pygame.time.get_ticks() + 500
                                        self.flipped.append(c)
                                        
                                        if len(self.flipped) == 2:
                                            self.state = STATE_MATCH_PAUSE
                                            self.state_timer = now

            self.update()
            self.draw_ui()
            
            # --- 繪製卡牌與震動效果 ---
            if self.state != STATE_MENU:
                # 修正點：is_front 必須包含 STATE_WIND
                is_front = (self.state in [STATE_PREVIEW, STATE_WIND, STATE_FLOW])
                
                for c in self.grid:
                    ox, oy = (random.randint(-8, 8), random.randint(-8, 8)) if (self.state == STATE_SCRAMBLE and (now-self.state_timer)<1000) else (0,0)
                    orig = c.rect.topleft; c.rect.x += ox; c.rect.y += oy
                    c.draw(self.screen, is_front)
                    c.rect.topleft = orig

            if self.state in ["WIN", "GAMEOVER"]:
                self.draw_end_screen()

            pygame.display.flip()
            self.clock.tick(FPS)

if __name__ == "__main__":
    GameApp().run()