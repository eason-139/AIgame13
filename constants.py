import pygame

# 畫面比例 1920x1080
WIDTH, HEIGHT = 1920, 1080
GRID_COLS, GRID_ROWS = 10, 5 
CARD_W, CARD_H = 120, 110    # 微調高度以騰出下方空間
OFFSET_X = (WIDTH - (GRID_COLS * CARD_W)) // 2 + 100 # 向右微移，騰出左側 UI 空間
OFFSET_Y = 420               # 網格下移，留出中央說明欄
FPS = 60

# 狀態定義 (保持不變)
STATE_MENU = "MENU"; STATE_PREVIEW = "PREVIEW"; STATE_SCRAMBLE = "SCRAMBLE"
STATE_PLAYING = "PLAYING"; STATE_MATCH_PAUSE = "MATCH_PAUSE"; STATE_CALC = "CALC"
STATE_FLOW = "FLOW"; STATE_WIND = "WIND"
STATE_WIN = "WIN"
STATE_GAMEOVER = "GAMEOVER"

# 顏色定義
COLOR_BG = (15, 15, 25)
COLOR_CARD_BACK = (100, 100, 100)
COLOR_INK = (0, 0, 0)
COLOR_HP = (0, 255, 150)     # 玩家血條綠色
COLOR_BOSS = (255, 50, 80)   # Boss 血條紅色
COLOR_FLOW = (255, 215, 0)   # Flow/Combo 黃色

ELEMENTS = {
    "Fire": (255, 60, 60), "Water": (60, 160, 255),
    "Thunder": (255, 255, 60), "Wind": (120, 255, 120),
    "Light": (255, 255, 180), "Dark": (140, 60, 200)
}
ELEMENT_NAMES = list(ELEMENTS.keys())