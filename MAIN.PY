import pygame
import random
import sys

# --- تهيئة Pygame ---
pygame.init()

# --- إعدادات الشاشة ---
WIDTH, HEIGHT = 450, 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Super Pilote Pro")
clock = pygame.time.Clock()
FPS = 60

# --- الألوان ---
COLOR_BG = (46, 125, 50)      # أخضر (عشب)
COLOR_ROAD = (51, 51, 51)     # رمادي غامق (طريق)
COLOR_BORDER = (85, 85, 85)   # حواف الطريق
COLOR_WHITE = (255, 255, 255)
COLOR_GOLD = (255, 215, 0)
COLOR_TEXT = (255, 255, 255)
COLOR_BTN = (255, 87, 34)

# --- الخطوط ---
font_title = pygame.font.SysFont("Arial", 40, bold=True)
font_ui = pygame.font.SysFont("Arial", 20, bold=True)
font_btn = pygame.font.SysFont("Arial", 25, bold=True)

# --- متغيرات اللعبة ---
player_w, player_h = 50, 85
road_w = 360
road_x = (WIDTH - road_w) // 2

# تحميل أفضل نتيجة
try:
    with open("highscore.txt", "r") as f:
        high_score = int(f.read())
except:
    high_score = 0

def draw_rounded_rect(surface, color, rect, radius=10):
    """دالة لرسم مستطيل بحواف دائرية"""
    pygame.draw.rect(surface, color, rect, border_radius=radius)

def draw_car(x, y, color, is_enemy=False):
    """رسم السيارة بنفس تفاصيل نسخة الويب"""
    # الظل
    shadow_rect = (x + 5, y + 5, player_w, player_h)
    s = pygame.Surface((player_w, player_h), pygame.SRCALPHA)
    pygame.draw.rect(s, (0, 0, 0, 100), (0, 0, player_w, player_h), border_radius=10)
    screen.blit(s, (x+5, y+5))

    # جسم السيارة
    draw_rounded_rect(screen, color, (x, y, player_w, player_h), 10)

    # الزجاج
    if is_enemy:
        # سيارة العدو (وجهها للأسفل)
        pygame.draw.polygon(screen, (129, 212, 250), [
            (x + 5, y + player_h * 0.7), (x + player_w - 5, y + player_h * 0.7),
            (x + player_w - 8, y + player_h * 0.3), (x + 8, y + player_h * 0.3)
        ])
        # المصابيح (أصفر في الأسفل)
        pygame.draw.rect(screen, (255, 235, 59), (x + 2, y + player_h - 5, 8, 5))
        pygame.draw.rect(screen, (player_w + x - 10, y + player_h - 5, 8, 5))
    else:
        # سيارة اللاعب (وجهها للأعلى)
        pygame.draw.polygon(screen, (129, 212, 250), [
            (x + 5, y + player_h * 0.3), (x + player_w - 5, y + player_h * 0.3),
            (x + player_w - 8, y + player_h * 0.6), (x + 8, y + player_h * 0.6)
        ])
        # المصابيح الأمامية (أصفر في الأعلى)
        pygame.draw.rect(screen, (255, 235, 59), (x + 2, y, 8, 5))
        pygame.draw.rect(screen, (player_w + x - 10, y, 8, 5))
        # المصابيح الخلفية (أحمر في الأسفل)
        pygame.draw.rect(screen, (213, 0, 0), (x + 2, y + player_h - 5, 8, 5))
        pygame.draw.rect(screen, (player_w + x - 10, y + player_h - 5, 8, 5))

def draw_road(frame_count, speed):
    """رسم الطريق والعشب والخطوط المتحركة"""
    screen.fill(COLOR_BG)
    # رسم الطريق
    pygame.draw.rect(screen, COLOR_BORDER, (road_x - 10, 0, road_w + 20, HEIGHT))
    pygame.draw.rect(screen, COLOR_ROAD, (road_x, 0, road_w, HEIGHT))
    
    # الخطوط البيضاء المتحركة
    line_h = 30
    gap = 30
    offset = (frame_count * speed) % (line_h + gap)
    
    for i in range(-1, HEIGHT // (line_h + gap) + 2):
        y = i * (line_h + gap) + offset
        pygame.draw.rect(screen, (255, 255, 255), (road_x + road_w // 3, y, 4, line_h))
        pygame.draw.rect(screen, (255, 255, 255), (road_x + road_w * 2 // 3, y, 4, line_h))

def button(text, x, y, w, h, action=None):
    mouse = pygame.mouse.get_pos()
    click = pygame.mouse.get_pressed()
    
    rect = pygame.Rect(x, y, w, h)
    color = (255, 110, 64) if rect.collidepoint(mouse) else COLOR_BTN
    
    draw_rounded_rect(screen, color, rect, 20)
    
    txt_surf = font_btn.render(text, True, COLOR_WHITE)
    txt_rect = txt_surf.get_rect(center=rect.center)
    screen.blit(txt_surf, txt_rect)
    
    if rect.collidepoint(mouse) and click[0] == 1 and action:
        return True
    return False

# --- الحلقة الرئيسية للعبة ---
def game_loop():
    global high_score
    
    # حالة اللاعب
    player_x = WIDTH // 2 - player_w // 2
    player_y = HEIGHT - 150
    player_color = (0, 210, 255)
    speed_x = 7
    
    # القوائم
    obstacles = []
    coins = []
    
    # المتغيرات
    score = 0
    coins_collected = 0
    level = 1
    game_speed = 6
    frame_count = 0
    game_state = "MENU" # MENU, PLAYING, GAMEOVER
    
    running = True
    while running:
        # 1. التعامل مع الأحداث
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
        
        keys = pygame.key.get_pressed()
        
        # 2. المنطق والرسم حسب الحالة
        if game_state == "MENU":
            screen.fill((30, 30, 30))
            
            # عنوان
            title = font_title.render("SUPER PILOTE", True, (255, 235, 59))
            screen.blit(title, (WIDTH//2 - title.get_width()//2, 150))
            
            sub = font_ui.render("Évitez le trafic, amassez l'or !", True, COLOR_WHITE)
            screen.blit(sub, (WIDTH//2 - sub.get_width()//2, 220))
            
            hs_text = font_ui.render(f"Meilleur Score: {int(high_score)}", True, (170, 170, 170))
            screen.blit(hs_text, (WIDTH//2 - hs_text.get_width()//2, 400))
            
            if button("JOUER", WIDTH//2 - 80, 300, 160, 50, True):
                # إعادة تعيين اللعبة
                obstacles = []
                coins = []
                player_x = WIDTH // 2 - player_w // 2
                score = 0
                coins_collected = 0
                level = 1
                game_speed = 6
                game_state = "PLAYING"
                
        elif game_state == "PLAYING":
            frame_count += 1
            draw_road(frame_count, game_speed)
            
            # حركة اللاعب
            if keys[pygame.K_LEFT] and player_x > road_x:
                player_x -= speed_x
            if keys[pygame.K_RIGHT] and player_x < road_x + road_w - player_w:
                player_x += speed_x
                
            draw_car(player_x, player_y, player_color)
            
            # --- إدارة العقبات ---
            if frame_count % max(30, 60 - level * 2) == 0:
                lane_w = road_w // 3
                lane = random.randint(0, 2)
                obs_x = road_x + lane * lane_w + (lane_w - player_w) // 2
                obs_color = random.choice([(244, 67, 54), (76, 175, 80), (156, 39, 176)])
                obstacles.append({'rect': pygame.Rect(obs_x, -100, player_w, player_h), 'color': obs_color, 'speed': game_speed * random.uniform(0.8, 1.2)})

            for obs in obstacles[:]:
                obs['rect'].y += obs['speed']
                draw_car(obs['rect'].x, obs['rect'].y, obs['color'], is_enemy=True)
                
                # تصادم
                player_rect = pygame.Rect(player_x + 5, player_y + 5, player_w - 10, player_h - 10)
                if player_rect.colliderect(obs['rect']):
                    game_state = "GAMEOVER"
                    if score > high_score:
                        high_score = score
                        with open("highscore.txt", "w") as f:
                            f.write(str(int(high_score)))
                
                if obs['rect'].y > HEIGHT:
                    obstacles.remove(obs)
            
            # --- إدارة العملات ---
            if random.random() < 0.02:
                lane_w = road_w // 3
                lane = random.randint(0, 2)
                cx = road_x + lane * lane_w + lane_w // 2
                coins.append(pygame.Rect(cx, -50, 24, 24))
                
            for coin in coins[:]:
                coin.y += game_speed
                pygame.draw.circle(screen, COLOR_GOLD, coin.center, 12)
                pygame.draw.circle(screen, (218, 165, 32), coin.center, 12, 2) # حدود
                
                # نص € داخل العملة
                txt = font_ui.render("€", True, (0,0,0))
                screen.blit(txt, (coin.centerx - 5, coin.centery - 10))
                
                player_rect = pygame.Rect(player_x, player_y, player_w, player_h)
                if player_rect.colliderect(coin):
                    coins.remove(coin)
                    score += 50
                    coins_collected += 1
                elif coin.y > HEIGHT:
                    coins.remove(coin)

            # النقاط والمستوى
            score += 0.2
            if score > level * 1000:
                level += 1
                game_speed += 0.5
            
            # HUD
            ui_text = font_ui.render(f"Score: {int(score)}  |  Or: {coins_collected}  |  Niveau: {level}", True, COLOR_WHITE)
            # خلفية سوداء شفافة للنص
            s = pygame.Surface((WIDTH, 30))
            s.set_alpha(128)
            s.fill((0,0,0))
            screen.blit(s, (0,0))
            screen.blit(ui_text, (10, 5))

        elif game_state == "GAMEOVER":
            # طبقة ضبابية
            s = pygame.Surface((WIDTH, HEIGHT))
            s.set_alpha(10)
            s.fill((0,0,0))
            screen.blit(s, (0,0))
            
            title = font_title.render("ACCIDENT !", True, (255, 82, 82))
            screen.blit(title, (WIDTH//2 - title.get_width()//2, 150))
            
            score_txt = font_ui.render(f"Score Final: {int(score)}", True, COLOR_WHITE)
            screen.blit(score_txt, (WIDTH//2 - score_txt.get_width()//2, 220))
            
            if button("REJOUER", WIDTH//2 - 80, 300, 160, 50, True):
                # إعادة تعيين سريعة
                obstacles = []
                coins = []
                player_x = WIDTH // 2 - player_w // 2
                score = 0
                coins_collected = 0
                level = 1
                game_speed = 6
                game_state = "PLAYING"
                
            if button("QUITTER", WIDTH//2 - 80, 370, 160, 50, True):
                pygame.quit()
                sys.exit()

        pygame.display.flip()
        clock.tick(FPS)

if __name__ == "__main__":
    game_loop()
