====================================================================
CHIEN BINH KHONG GIAN - DANH MUC TAI NGUYEN SPRITE (PIXEL ART 2D)
====================================================================

Nguon goc: Tach tu dong tu assets/sprite_sheet.jpg (1024x682) bang script
tach_sprite.py (OpenCV + NumPy).
Dinh dang: PNG RGBA (nen trong suot that, giu nguyen ty le & vien phat sang).
Tuong thich: Tai truc tiep bang pygame.image.load(path).convert_alpha().

--------------------------------------------------------------------
1. MAY BAY NGUOI CHOI (assets/player/)
--------------------------------------------------------------------
- assets/player/player_ship.png
    May bay chien dau cua nguoi choi (Star Fighter mau xanh duong - trang).

--------------------------------------------------------------------
2. MAY BAY DICH (assets/enemies/)
--------------------------------------------------------------------
- assets/enemies/scout_enemy.png
    May bay dich trinh sat mau do (nhanh, hoa luc co ban).
- assets/enemies/destroyer_enemy.png
    May bay dich huy diet mau tim (mau cao hon, ban dan manh).
- assets/enemies/kamikaze_enemy.png
    May bay dich cam tu mau xanh la (lao thang tan cong nguoi choi).
- assets/enemies/guardian_enemy.png
    May bay ho ve mau xanh duong - trang (giap day, chan dan).

--------------------------------------------------------------------
3. BOSS CUOI (assets/boss/)
--------------------------------------------------------------------
- assets/boss/dark_emperor_boss.png
    May bay Boss cuoi Dark Emperor (Hoang de bong toi mau do - den).

--------------------------------------------------------------------
4. DAN & TIA LASER (assets/bullets/)
--------------------------------------------------------------------
- assets/bullets/laser_blue.png
    Dan laser xanh duong cua nguoi choi (khung chinh).
- assets/bullets/laser_blue_frame_1.png .. laser_blue_frame_3.png
    3 khung hoat anh rieng cua dan laser xanh duong.
- assets/bullets/laser_blue_anim.png
    Sprite sheet hoat anh ngang gom 3 khung dan laser xanh duong.
- assets/bullets/laser_blue_heavy.png
    Tia laser xanh duong co lon / nang cap.
- assets/bullets/triple_bullet.png
    Cum 3 vien dan xanh duong (cho che do ban 3 tia).
- assets/bullets/quad_bullet.png
    Cum 4 vien dan xanh duong (tai nguyen bo sung tu Sprite Sheet).
- assets/bullets/laser_red.png
    Dan laser do (khung chinh).
- assets/bullets/laser_red_frame_1.png .. laser_red_frame_2.png
    2 khung hoat anh rieng cua dan laser do.
- assets/bullets/laser_red_anim.png
    Sprite sheet hoat anh ngang gom 2 khung dan laser do.
- assets/bullets/laser_purple.png
    Dan laser tim (khung chinh).
- assets/bullets/laser_purple_frame_1.png .. laser_purple_frame_3.png
    3 khung hoat anh rieng cua dan laser tim.
- assets/bullets/laser_purple_anim.png
    Sprite sheet hoat anh ngang gom 3 khung dan laser tim.
- assets/bullets/laser_green.png
    Dan laser xanh la (khung chinh).
- assets/bullets/laser_green_frame_1.png .. laser_green_frame_2.png
    2 khung hoat anh rieng cua dan laser xanh la.
- assets/bullets/laser_green_anim.png
    Sprite sheet hoat anh ngang gom 2 khung dan laser xanh la.
- assets/bullets/plasma_bullet.png
    Dan cau nang luong plasma xanh duong phat sang.
- assets/bullets/plasma_purple.png
    Dan cau nang luong plasma tim (tai nguyen bo sung).
- assets/bullets/plasma_ring.png
    Dan vong song nang luong xanh duong (tai nguyen bo sung).
- assets/bullets/purple_torpedo.png
    Ngu loi / dan xuyen nang luong tim (tai nguyen bo sung).
- assets/bullets/boss_laser.png
    Tia laser do co lon cua Boss cuoi.
- assets/bullets/boss_projectile.png
    Dan cau lua do-cam cua Boss cuoi.

--------------------------------------------------------------------
5. TEN LUA (assets/missiles/)
--------------------------------------------------------------------
- assets/missiles/missile_small.png
    Ten lua co nho mau tim (khung chinh).
- assets/missiles/missile_small_frame_1.png .. missile_small_frame_3.png
    3 khung hoat anh ngon lua cua ten lua nho.
- assets/missiles/missile_small_anim.png
    Sprite sheet hoat anh ngang gom 3 khung ten lua nho.
- assets/missiles/missile_large.png
    Ten lua co lon mau do - trang (khung chinh).
- assets/missiles/missile_large_frame_1.png .. missile_large_frame_3.png
    3 khung hoat anh ngon lua cua ten lua lon.
- assets/missiles/missile_large_anim.png
    Sprite sheet hoat anh ngang gom 3 khung ten lua lon.

--------------------------------------------------------------------
6. BIEU TUONG BUFF (assets/buffs/)
--------------------------------------------------------------------
- assets/buffs/buff_shield.png
    Bieu tuong khien xanh: Tang kha nang phong thu / bat khien.
- assets/buffs/buff_health.png
    Bieu tuong trai tim do: Hoi mau.
- assets/buffs/buff_speed.png
    Bieu tuong mui ten kep xanh (>>): Tang toc do di chuyen.
- assets/buffs/buff_damage.png
    Huy hieu canh vang ngoc do: Tang sat thuong.
- assets/buffs/buff_triple_shot.png
    Bieu tuong 3 vien dan vang: Ban ba vien dan cung luc.
- assets/buffs/buff_rapid_fire.png
    Bieu tuong ngoi sao vang: Tang toc do ban (*).
- assets/buffs/buff_missile.png
    Bieu tuong dong ho cat: Giam hoi chieu / tang suc manh ten lua (*).
- assets/buffs/buff_exp.png
    Bieu tuong XP xanh: Tang diem kinh nghiem.

Tai nguyen buff bo sung (tach day du khong bo sot):
- assets/buffs/buff_heal_plus.png   : Dau cong xanh (tang mau toi da / hoi phuc).
- assets/buffs/buff_coin.png        : Dong xu vang S (diem thuong / tien te).
- assets/buffs/buff_magnet.png      : Nam cham do-xanh (hut vat pham/XP).
- assets/buffs/buff_diamond.png     : Kim cuong xanh (phan thuong hiem).
- assets/buffs/buff_crown.png       : Vuong mien vang (thanh tich / chien thang).

(*) Luu y: Hang bieu tuong buff tren Sprite Sheet goc khong co icon ten lua
rieng; buff_missile.png dang anh xa vao bieu tuong dong ho cat (phu hop
buff giam hoi chieu ten lua) va buff_rapid_fire.png vao ngoi sao vang.

--------------------------------------------------------------------
7. HIEU UNG (assets/effects/)
--------------------------------------------------------------------
- assets/effects/explosion_small.png
    Vu no co nho (khung 1 cua chuoi no).
- assets/effects/missile_effect.png
    Hieu ung no va cham ten lua (khung 2 cua chuoi no).
- assets/effects/explosion_medium.png
    Vu no co vua (khung 3 cua chuoi no).
- assets/effects/explosion_large.png
    Vu no co lon (khung 4 cua chuoi no).
- assets/effects/boss_explosion.png
    Vu no lon kem khoi danh cho Boss (khung 5 cua chuoi no).
- assets/effects/explosion_smoke.png
    Dam khoi tan sau vu no (khung 6 cua chuoi no).
- assets/effects/explosion_frame_1.png .. explosion_frame_6.png
    6 khung hoat anh vu no rieng le.
- assets/effects/explosion_anim.png
    Sprite sheet hoat anh ngang gom 6 khung vu no lien tiep.
- assets/effects/shield_effect.png
    Hieu ung khien nang luong luc giac hinh cau bao quanh tau.
- assets/effects/shield_ring.png
    Vong nang luong xanh bao ve (bo sung).
- assets/effects/shield_dome.png
    Vom khien nang luong luc giac (bo sung).
- assets/effects/laser_effect.png
    Hieu ung cot tia laser xanh duong kem vong chan.
- assets/effects/laser_beam_green.png
    Hieu ung cot tia laser xanh la (bo sung).
- assets/effects/engine_fire.png
    Ngon lua phan luc dong co cam-vang (khung chinh).
- assets/effects/engine_fire_frame_1.png .. engine_fire_frame_2.png
    2 khung hoat anh lua dong co.
- assets/effects/engine_fire_anim.png
    Sprite sheet hoat anh ngang gom 2 khung lua dong co.
- assets/effects/energy_burst.png
    Hieu ung no tia sang xanh bung no (bo sung).
- assets/effects/electric_ring.png
    Vong dien nang luong xanh (bo sung).
- assets/effects/vortex_frame_1.png .. vortex_frame_2.png
    2 khung hoat anh xoan nang luong tim (bo sung).
- assets/effects/vortex_anim.png
    Sprite sheet hoat anh ngang 2 khung xoan nang luong tim.
- assets/effects/hit_flash_blue.png
    Tia loe xanh khi trung dan (bo sung).
- assets/effects/hit_flash_purple.png
    Tia loe tim khi trung dan (bo sung).
- assets/effects/lightning_effect.png
    Tia set nang luong xanh (bo sung).

--------------------------------------------------------------------
8. GIAO DIEN HUD & NUT BAM (assets/ui/ - tai nguyen bo sung hang cuoi)
--------------------------------------------------------------------
- assets/ui/heart_full.png     : 1 trai tim mau day.
- assets/ui/hearts_4.png       : Cum 4 trai tim mau day.
- assets/ui/heart_empty.png    : 1 trai tim mau rong (xam).
- assets/ui/lives_ships.png    : Bieu tuong 3 tau nho (so mang choi).
- assets/ui/score_bar.png      : Thanh hien thi diem so (Coin + 000000).
- assets/ui/level_badge.png    : Khung hien thi cap do (LV. 1).
- assets/ui/btn_pause.png      : Nut tam dung (Pause).
- assets/ui/btn_play.png       : Nut tiep tuc / choi (Play).
- assets/ui/btn_settings.png   : Nut cai dat (banh rang).
- assets/ui/btn_home.png       : Nut ve trang chu (Home).
- assets/ui/bar_frame.png      : Khung vien thanh mau / kinh nghiem.

--------------------------------------------------------------------
CACH CHAY LAI SCRIPT TACH ANH
--------------------------------------------------------------------
    python tach_sprite.py
