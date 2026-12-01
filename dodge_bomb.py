import math
import time
import os
import random
import sys
import pygame as pg


WIDTH, HEIGHT = 1100, 650


DELTA = {
    pg.K_UP:    (0, -5),
    pg.K_DOWN:  (0, 5),
    pg.K_LEFT:  (-5, 0),
    pg.K_RIGHT: (5, 0),
}

def check_bound(rect: pg.Rect) -> tuple[bool, bool] :
    """
    引数：こうかとんんRect or 爆弾Rect
    戻り値：横方向・縦方向の真理値タプル（True：画面内／False：画面外）
    Rectオブジェクトのleft, right, top, bottomの値から画面内・外を判断する
    """
    horizontal, vertical = True, True
    if rect.left < 0 or rect.right > WIDTH:  #横方向
        horizontal = False
    if rect.top < 0 or rect.bottom > HEIGHT:  #縦方向
        vertical = False
    return horizontal, vertical

def gameover(screeen: pg.Surface) -> None:
    """
    引数：screen(表示画面の大きさ)
    戻り値：None
    こうかとんに爆弾が着弾した際
    1,画面がブラックアウト
    2,泣いているこうかとん画像と「Game Over」の文字列を表示
    3,そのままの状態を5秒間維持
    """
    go_img = pg.Surface(screeen.get_size())
    go_img.set_alpha(220)

    center_x, center_y = screeen.get_rect().center

    font = pg.font.Font(None, 80)
    txt = font.render("Game Over", True, (255, 255, 255))
    txt_rct = txt.get_rect(center=(center_x, center_y))
    go_img.blit(txt, txt_rct)

    cry_img = pg.image.load("fig/8.png")
    cry_rct = cry_img.get_rect(midtop=(center_x, txt_rct.bottom + 20))
    go_img.blit(cry_img, cry_rct)

    screeen.blit(go_img, (0, 0))
    pg.display.update()
    time.sleep(5)


def init_bb_images() -> tuple[list[pg.Surface], list[int]]:
    """
    引数：なし
    戻り値：タプル(爆弾Surfaceのリスト, 加速度のリスト)
    """
    bb_imgs = []

    for r in range(1,11):
        bb_img = pg.Surface((20 * r, 20 * r))
        pg.draw.circle(bb_img, (255, 0, 0), (10 * r, 10 * r), 10 * r)
        bb_img.set_colorkey((0, 0, 0))
        bb_imgs.append(bb_img)

    bb_accs = [a for a in range(1, 11)]

    return bb_imgs, bb_accs


def get_kk_imgs() -> dict[tuple[int, int], pg.Surface]:
    """
    引数：なし
    戻り値：移動量タプルと対応する画像Surfaceの辞書を返す
    """
    kk_img = pg.transform.rotozoom(pg.image.load("fig/3.png"), 0, 0.9)  # 画像(←)
    kk_img_r = pg.transform.flip(kk_img, True, False)  #右は別の画像

    kk_dict = {
        (0,0): pg.transform.rotozoom(kk_img,0,1.0),  # キー押下なし
        (-5,0): pg.transform.rotozoom(kk_img,0,1.0),  # 左
        (-5,-5): pg.transform.rotozoom(kk_img,-45,1.0),  # 左上
        (0,-5): pg.transform.rotozoom(kk_img_r,90,1.0),  # 上
        (+5,-5): pg.transform.rotozoom(kk_img_r,45,1.0), 
        (+5,0): pg.transform.rotozoom(kk_img_r,0,1.0),  
        (+5,+5): pg.transform.rotozoom(kk_img_r,-45,1.0), 
        (0,+5): pg.transform.rotozoom(kk_img_r,-90,1.0),  
        (-5,+5): pg.transform.rotozoom(kk_img,45,1.0),  
    }
    return kk_dict


def calc_orientation(org: pg.Rect, dst: pg.Rect, current_xy: tuple[float, float]) -> tuple[float, float]:
    """
    爆弾から見て、こうかとんRectがある方向、すなわち移動すべき方向をベクトル(vx, vy)を返す関数
    引数：爆弾の位置(移動元のRect), こうかとんの位置(移動先のRect),現在の速度(横方向、縦方向) 
    戻り値： 速度のタプル (vx, vy)
    2つのRectの中心間の距離が300ピクセル未満なら、current_xyをそのまま返す。
    300ピクセル以上なら、dstの中心に向かう大きさ√50の速度を返す。
    """
    x=dst.centerx-org.centerx
    y=dst.centery-org.centery
    norm = math.sqrt(x**2+y**2)
    if norm<300:
        return current_xy
    vx =x/norm*math.sqrt(50)
    vy =y/norm*math.sqrt(50)
    return vx,vy


os.chdir(os.path.dirname(os.path.abspath(__file__)))


def main():
    pg.display.set_caption("逃げろ！こうかとん")
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    bg_img = pg.image.load("fig/pg_bg.jpg") 

    # kk_img = pg.transform.rotozoom(pg.image.load("fig/3.png"), 0, 0.9)
    kk_imgs = get_kk_imgs()
    kk_img = kk_imgs[(0, 0)]
    kk_rct = kk_img.get_rect()
    kk_rct.center = 300, 200

    bb_imgs, bb_accs = init_bb_images()
    bb_img = bb_imgs[0]
    bb_rct = bb_img.get_rect()
    bb_rct.x = random.randint(0, WIDTH - bb_rct.width)
    bb_rct.y = random.randint(0, HEIGHT - bb_rct.height)
    vx, vy = 5, 5

    clock = pg.time.Clock()
    tmr = 0
    while True:
        for event in pg.event.get():
            if event.type == pg.QUIT: 
                return
        screen.blit(bg_img, [0, 0]) 

        key_lst = pg.key.get_pressed()
        sum_mv = [0, 0]
        for key, (dx, dy) in DELTA.items():
            if key_lst[key]:
                sum_mv[0] += dx
                sum_mv[1] += dy

        kk_rct.move_ip(sum_mv)
        if check_bound(kk_rct) != (True, True):
            kk_rct.move_ip(-sum_mv[0], -sum_mv[1])
        kk_img = kk_imgs[tuple(sum_mv)]

        level = min(tmr // 500, 9)
        bb_img = bb_imgs[level]
        if bb_rct.size != bb_img.get_size():
            bb_rct.width = bb_img.get_rect().width
            bb_rct.height = bb_img.get_rect().height
        vx, vy = calc_orientation(bb_rct, kk_rct, (vx, vy))
        avx = vx * bb_accs[level]
        avy = vy * bb_accs[level]
        bb_rct.move_ip(avx, avy)
        horizontal, vertical = check_bound(bb_rct)
        if not horizontal:
            bb_rct.x -= avx
            vx = -vx

        if not vertical:
            bb_rct.y -= avy
            vy = -vy

        screen.blit(kk_img, kk_rct)
        screen.blit(bb_img, bb_rct)

        if kk_rct.colliderect(bb_rct):
            gameover(screen)
            return
        

        pg.display.update()
        tmr += 1
        clock.tick(50)


if __name__ == "__main__":
    pg.init()
    main()
    pg.quit()
    sys.exit()
