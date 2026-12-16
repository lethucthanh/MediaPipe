"""
Trinh tao PowerPoint bao cao 11 trang phong cach Keynote Sci-Fi Anime (IT CHU - NHIEU ANH):
ALIEN HUNTER - THE LAST SIGNAL (Python + Pygame + OpenCV + MediaPipe)
- Nen 16:9 1920x1080 co gradient dark-space, anh sang neon toa tron, luoi cong nghe & goc HUD.
- 10 anh chup truc tiep tu game + artwork Anime 2D nhan vat, 3 loai quai, 5 Boss & 7 icon ky nang.
- Toan bo chu & the la doi tuong PowerPoint goc co the chinh sua tu do.
"""

import io
import math
import os
import re
import shutil
import zipfile
from xml.sax.saxutils import escape
from PIL import Image, ImageDraw, ImageFilter, ImageOps

BASE_DIR = r"d:\MediaPipe"
TEMPLATE_PPTX = os.path.join(BASE_DIR, "Alien_Hunter_MediaPipe_Slides.pptx")
BACKUP_PPTX = os.path.join(BASE_DIR, "backups", "Alien_Hunter_MediaPipe_Slides_old.pptx")
OUT_PPTX = os.path.join(BASE_DIR, "Alien_Hunter_MediaPipe_Slides.pptx")

SHOT_DIR = r"C:\Users\Admin\.gemini\antigravity\brain\e8af4b44-2312-49cd-98f8-609e33b39a17\scratch\slide_shots"
ART_DIR = r"C:\Users\Admin\.gemini\antigravity\brain\e8af4b44-2312-49cd-98f8-609e33b39a17"

EMU = 914400
SLIDE_W = int(13.333333 * EMU)   # 12192000
SLIDE_H = int(7.5 * EMU)         # 6858000

# Neon Sci-Fi Palette
BG_DARK = "060A15"
CARD_BG = "0D172B"
CARD_BG2 = "121F3B"
CYAN = "38E8FF"
PURPLE = "B464FF"
GOLD = "FFD452"
GREEN = "3EF09C"
RED = "FF4B72"
WHITE = "F2F8FF"
MUTED = "9AB4D6"

HEX_TO_RGB = {
    CYAN: (56, 232, 255),
    PURPLE: (180, 100, 255),
    GOLD: (255, 212, 82),
    GREEN: (62, 240, 156),
    RED: (255, 75, 114),
}


def px_emu(inches):
    return int(round(inches * EMU))


def make_scifi_backdrop_bytes(accent_hex=CYAN, secondary_hex=PURPLE, bg_image_path=None, img_opacity=0.22):
    """Tao nen 16:9 1600x900 dark sci-fi co luoi cong nghe, glow neon va vien HUD goc."""
    W, H = 1600, 900
    base = Image.new("RGBA", (W, H), (6, 10, 21, 255))

    if bg_image_path and os.path.exists(bg_image_path):
        bg_im = Image.open(bg_image_path).convert("RGB")
        bg_im = ImageOps.fit(bg_im, (W, H), method=Image.Resampling.LANCZOS)
        bg_im = bg_im.filter(ImageFilter.GaussianBlur(radius=3))
        bg_rgba = bg_im.convert("RGBA")
        bg_rgba.putalpha(int(255 * img_opacity))
        base = Image.alpha_composite(base, bg_rgba)

    # Radial neon glow layers
    c1 = HEX_TO_RGB.get(accent_hex, (56, 232, 255))
    c2 = HEX_TO_RGB.get(secondary_hex, (180, 100, 255))
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((-240, -240, 760, 620), fill=(c1[0], c1[1], c1[2], 52))
    gd.ellipse((W - 720, H - 560, W + 260, H + 260), fill=(c2[0], c2[1], c2[2], 46))
    glow = glow.filter(ImageFilter.GaussianBlur(radius=110))
    base = Image.alpha_composite(base, glow)

    # Subtle sci-fi grid + HUD corner brackets
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for x in range(0, W, 64):
        d.line([(x, 0), (x, H)], fill=(56, 180, 255, 11), width=1)
    for y in range(0, H, 64):
        d.line([(0, y), (W, y)], fill=(56, 180, 255, 11), width=1)

    # Top glowing hairline
    d.rectangle([0, 0, W, 6], fill=(c1[0], c1[1], c1[2], 230))
    # Corner HUD brackets
    bcol = (c1[0], c1[1], c1[2], 125)
    m = 22
    L = 36
    # Top-left
    d.line([(m, m + L), (m, m), (m + L, m)], fill=bcol, width=2)
    # Top-right
    d.line([(W - m - L, m), (W - m, m), (W - m, m + L)], fill=bcol, width=2)
    # Bottom-left
    d.line([(m, H - m - L), (m, H - m), (m + L, H - m)], fill=bcol, width=2)
    # Bottom-right
    d.line([(W - m - L, H - m), (W - m, H - m), (W - m, H - m - L)], fill=bcol, width=2)

    # Bottom subtle footer separator line
    d.line([(48, H - 56), (W - 48, H - 56)], fill=(c1[0], c1[1], c1[2], 48), width=1)

    out = Image.alpha_composite(base, ov).convert("RGB")
    buf = io.BytesIO()
    out.save(buf, format="JPEG", quality=90, optimize=True)
    return buf.getvalue(), "jpeg"


def prep_framed_image(src_path, target_w_in, target_h_in, mode="cover", glow_hex=None, radius_px=18):
    """Xu ly anh chat luong cao 165 DPI, bo goc muot & vien phat sang neon nhe (khong meo hinh)."""
    px_w = max(90, int(round(target_w_in * 165)))
    px_h = max(90, int(round(target_h_in * 165)))
    im = Image.open(src_path)

    if mode == "contain":
        im = im.convert("RGBA")
        # Crop transparent margin tightly so sprite looks bold & large
        bbox = im.getbbox()
        if bbox:
            im = im.crop(bbox)
        im.thumbnail((px_w - 16, px_h - 16), Image.Resampling.LANCZOS)
        canvas = Image.new("RGBA", (px_w, px_h), (0, 0, 0, 0))
        if glow_hex:
            gc = HEX_TO_RGB.get(glow_hex, (56, 232, 255))
            halo = Image.new("RGBA", (px_w, px_h), (0, 0, 0, 0))
            hd = ImageDraw.Draw(halo)
            hd.ellipse((px_w * 0.14, px_h * 0.14, px_w * 0.86, px_h * 0.86), fill=(gc[0], gc[1], gc[2], 85))
            halo = halo.filter(ImageFilter.GaussianBlur(radius=22))
            canvas = Image.alpha_composite(canvas, halo)
        ox = (px_w - im.width) // 2
        oy = (px_h - im.height) // 2
        canvas.paste(im, (ox, oy), im)
        buf = io.BytesIO()
        canvas.save(buf, format="PNG", optimize=True)
        return buf.getvalue(), "png"

    # Cover mode with rounded corners + neon border on transparent PNG
    if im.mode == "RGBA":
        bg = Image.new("RGB", im.size, (10, 16, 30))
        bg.paste(im, mask=im.split()[3])
        im = bg
    else:
        im = im.convert("RGB")
    fitted = ImageOps.fit(im, (px_w, px_h), method=Image.Resampling.LANCZOS).convert("RGBA")

    # Rounded alpha mask
    mask = Image.new("L", (px_w, px_h), 0)
    md = ImageDraw.Draw(mask)
    md.rounded_rectangle([2, 2, px_w - 3, px_h - 3], radius=radius_px, fill=255)
    fitted.putalpha(mask)

    if glow_hex:
        gc = HEX_TO_RGB.get(glow_hex, (56, 232, 255))
        bd = ImageDraw.Draw(fitted)
        bd.rounded_rectangle([2, 2, px_w - 3, px_h - 3], radius=radius_px, outline=(gc[0], gc[1], gc[2], 235), width=4)
        # Subtle inner top sheen
        bd.line([(radius_px, 6), (px_w - radius_px, 6)], fill=(255, 255, 255, 75), width=2)

    buf = io.BytesIO()
    fitted.save(buf, format="PNG", optimize=True)
    return buf.getvalue(), "png"


def make_hand_badge_png(fingers, label_top, color_hex):
    """Ve icon ban tay truc quan sac net (so ngon gio + vong neon) cho Slide 5 MediaPipe."""
    W, H = 220, 220
    gc = HEX_TO_RGB.get(color_hex, (56, 232, 255))
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    # Outer glow circle
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([24, 24, W - 24, H - 24], fill=(gc[0], gc[1], gc[2], 70))
    glow = glow.filter(ImageFilter.GaussianBlur(radius=18))
    im = Image.alpha_composite(im, glow)
    d = ImageDraw.Draw(im)

    # Dark ring badge
    d.ellipse([28, 28, W - 28, H - 28], fill=(12, 20, 38, 240), outline=(gc[0], gc[1], gc[2], 240), width=4)

    # Stylized palm + raised finger bars
    cx, cy = W // 2, H // 2 + 24
    # Palm
    d.rounded_rectangle([cx - 34, cy - 12, cx + 34, cy + 36], radius=14, fill=(gc[0], gc[1], gc[2], 65), outline=(gc[0], gc[1], gc[2], 240), width=3)
    # 5 finger positions (thumb, index, middle, ring, pinky)
    f_specs = [
        (cx - 46, cy + 4, cx - 32, cy - 20),   # thumb
        (cx - 26, cy - 10, cx - 14, cy - 62),  # index
        (cx - 6,  cy - 12, cx + 6,  cy - 70),  # middle
        (cx + 14, cy - 10, cx + 26, cy - 62),  # ring
        (cx + 32, cy - 4,  cx + 42, cy - 46),  # pinky
    ]
    raised_map = {
        1: {1},
        2: {1, 2},
        3: {1, 2, 3},
        5: {0, 1, 2, 3, 4},
        0: set(),  # fist
    }
    raised = raised_map.get(fingers, {1})
    for idx, (x0, y0, x1, y1) in enumerate(f_specs):
        if idx in raised:
            d.rounded_rectangle([min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)], radius=6, fill=(gc[0], gc[1], gc[2], 235))
        else:
            # Folded knuckle dot
            mx = (x0 + x1) // 2
            d.ellipse([mx - 6, cy - 18, mx + 6, cy - 6], fill=(90, 120, 160, 130))

    buf = io.BytesIO()
    im.save(buf, format="PNG", optimize=True)
    return buf.getvalue(), "png"


class SlideBuilder:
    def __init__(self, slide_idx, total_slides=11):
        self.slide_idx = slide_idx
        self.total_slides = total_slides
        self.shapes = []
        self.images = []
        self.next_spid = 10
        self.next_rid = 2

    def _new_id(self):
        self.next_spid += 1
        return self.next_spid

    def add_backdrop(self, accent_hex=CYAN, secondary_hex=PURPLE, bg_image_path=None, img_opacity=0.22):
        img_bytes, ext = make_scifi_backdrop_bytes(accent_hex, secondary_hex, bg_image_path, img_opacity)
        self._embed_raw_image(img_bytes, ext, 0.0, 0.0, 13.333333, 7.5)

    def _embed_raw_image(self, img_bytes, ext, x, y, w, h):
        rid = f"rId{self.next_rid}"
        self.next_rid += 1
        media_name = f"s{self.slide_idx}_m{self.next_rid}.{ext}"
        self.images.append((rid, media_name, img_bytes))
        spid = self._new_id()
        self.shapes.append(
            f"""<p:pic>
  <p:nvPicPr>
    <p:cNvPr id="{spid}" name="{media_name}"/>
    <p:cNvPicPr><a:picLocks noChangeAspect="1"/></p:cNvPicPr>
    <p:nvPr/>
  </p:nvPicPr>
  <p:blipFill>
    <a:blip r:embed="{rid}"/>
    <a:stretch><a:fillRect/></a:stretch>
  </p:blipFill>
  <p:spPr>
    <a:xfrm><a:off x="{px_emu(x)}" y="{px_emu(y)}"/><a:ext cx="{px_emu(w)}" cy="{px_emu(h)}"/></a:xfrm>
    <a:prstGeom prst="rect"><a:avLst/></a:prstGeom>
    <a:ln><a:noFill/></a:ln>
  </p:spPr>
</p:pic>"""
        )

    def add_image(self, src_path, x, y, w, h, mode="cover", glow_hex=None, radius_px=18):
        if not os.path.exists(src_path):
            raise FileNotFoundError(f"Missing image: {src_path}")
        img_bytes, ext = prep_framed_image(src_path, w, h, mode=mode, glow_hex=glow_hex, radius_px=radius_px)
        self._embed_raw_image(img_bytes, ext, x, y, w, h)

    def add_hand_icon(self, fingers, color_hex, x, y, size=1.05):
        img_bytes, ext = make_hand_badge_png(fingers, "", color_hex)
        self._embed_raw_image(img_bytes, ext, x, y, size, size)

    def add_rect(self, x, y, w, h, fill_hex=CARD_BG, line_hex=None, line_pt=1.3, rounded=True, alpha=90):
        spid = self._new_id()
        prst = "roundRect" if rounded else "rect"
        adj = '<a:avLst><a:gd name="adj" fmla="val 7000"/></a:avLst>' if rounded else "<a:avLst/>"
        if fill_hex is None:
            fill_xml = "<a:noFill/>"
        else:
            a_tag = f'<a:alpha val="{int(alpha * 1000)}"/>' if alpha is not None and alpha < 100 else ""
            fill_xml = f'<a:solidFill><a:srgbClr val="{fill_hex}">{a_tag}</a:srgbClr></a:solidFill>'
        if line_hex:
            ln_w = int(line_pt * 12700)
            line_xml = f'<a:ln w="{ln_w}"><a:solidFill><a:srgbClr val="{line_hex}"/></a:solidFill></a:ln>'
        else:
            line_xml = "<a:ln><a:noFill/></a:ln>"

        self.shapes.append(
            f"""<p:sp>
  <p:nvSpPr><p:cNvPr id="{spid}" name="Shape {spid}"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>
  <p:spPr>
    <a:xfrm><a:off x="{px_emu(x)}" y="{px_emu(y)}"/><a:ext cx="{px_emu(w)}" cy="{px_emu(h)}"/></a:xfrm>
    <a:prstGeom prst="{prst}">{adj}</a:prstGeom>
    {fill_xml}
    {line_xml}
  </p:spPr>
</p:sp>"""
        )

    def add_arrow_right(self, x, y, w, h, fill_hex=CYAN):
        spid = self._new_id()
        self.shapes.append(
            f"""<p:sp>
  <p:nvSpPr><p:cNvPr id="{spid}" name="Arrow {spid}"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>
  <p:spPr>
    <a:xfrm><a:off x="{px_emu(x)}" y="{px_emu(y)}"/><a:ext cx="{px_emu(w)}" cy="{px_emu(h)}"/></a:xfrm>
    <a:prstGeom prst="rightArrow"><a:avLst/></a:prstGeom>
    <a:solidFill><a:srgbClr val="{fill_hex}"/></a:solidFill>
    <a:ln><a:noFill/></a:ln>
  </p:spPr>
</p:sp>"""
        )

    def add_text(self, x, y, w, h, lines, font_size=18, color=WHITE, bold=False, align="l", valign="t", font="Segoe UI"):
        spid = self._new_id()
        if isinstance(lines, str):
            paras = [(lines, font_size, color, bold)]
        else:
            paras = [item if isinstance(item, tuple) else (str(item), font_size, color, bold) for item in lines]

        p_xml = []
        for txt, sz, col, bld in paras:
            b_attr = ' b="1"' if bld else ""
            sz_val = int(round(sz * 100))
            p_xml.append(
                f"""<a:p>
      <a:pPr algn="{align}" spcAft="300"/>
      <a:r>
        <a:rPr lang="vi-VN" sz="{sz_val}"{b_attr} dirty="0">
          <a:solidFill><a:srgbClr val="{col}"/></a:solidFill>
          <a:latin typeface="{font}"/><a:ea typeface="{font}"/><a:cs typeface="{font}"/>
        </a:rPr>
        <a:t>{escape(txt)}</a:t>
      </a:r>
    </a:p>"""
            )
        anchor = {"t": "t", "ctr": "ctr", "b": "b"}.get(valign, "t")
        self.shapes.append(
            f"""<p:sp>
  <p:nvSpPr><p:cNvPr id="{spid}" name="Text {spid}"/><p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr>
  <p:spPr>
    <a:xfrm><a:off x="{px_emu(x)}" y="{px_emu(y)}"/><a:ext cx="{px_emu(w)}" cy="{px_emu(h)}"/></a:xfrm>
    <a:prstGeom prst="rect"><a:avLst/></a:prstGeom>
    <a:noFill/>
  </p:spPr>
  <p:txBody>
    <a:bodyPr wrap="square" anchor="{anchor}" lIns="45720" tIns="27432" rIns="45720" bIns="27432"/>
    <a:lstStyle/>
    {''.join(p_xml)}
  </p:txBody>
</p:sp>"""
        )

    def add_header(self, tag, title, accent=CYAN):
        self.add_rect(0.45, 0.25, 2.25, 0.36, fill_hex=CARD_BG2, line_hex=accent, line_pt=1.2, alpha=92)
        self.add_text(0.45, 0.25, 2.25, 0.36, tag, font_size=11, color=accent, bold=True, align="ctr", valign="ctr")
        self.add_text(2.85, 0.18, 9.8, 0.52, title, font_size=26, color=WHITE, bold=True, align="l", valign="ctr")
        # Footer
        self.add_text(0.45, 7.08, 7.5, 0.30, "ALIEN HUNTER – THE LAST SIGNAL   |   PYTHON • PYGAME • OPENCV • MEDIAPIPE", font_size=10, color="6A84A8", align="l", valign="ctr")
        self.add_text(11.65, 7.08, 1.25, 0.30, f"{self.slide_idx:02d} / {self.total_slides:02d}", font_size=11, color=accent, bold=True, align="r", valign="ctr")

    def to_slide_xml(self):
        return f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<p:sld xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"
       xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"
       xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">
  <p:cSld>
    <p:bg><p:bgPr><a:solidFill><a:srgbClr val="{BG_DARK}"/></a:solidFill><a:effectLst/></p:bgPr></p:bg>
    <p:spTree>
      <p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>
      <p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>
      {''.join(self.shapes)}
    </p:spTree>
  </p:cSld>
  <p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr>
</p:sld>"""

    def to_rels_xml(self, blank_layout_name):
        rels = [
            f'<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout" Target="../slideLayouts/{blank_layout_name}"/>'
        ]
        for rid, media_name, _ in self.images:
            rels.append(
                f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="../media/{media_name}"/>'
            )
        return f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  {''.join(rels)}
</Relationships>"""


def build_all_11_slides():
    def shot(n): return os.path.join(SHOT_DIR, n)
    def art(n): return os.path.join(ART_DIR, n)
    def asset(*p): return os.path.join(BASE_DIR, "assets", *p)

    slides = []

    # ==================================================================
    # SLIDE 1: HERO MAGAZINE COVER (Epic visual impact)
    # ==================================================================
    s = SlideBuilder(1)
    s.add_backdrop(CYAN, PURPLE, bg_image_path=art("stage_5_bg_1797066334728.jpg"), img_opacity=0.35)
    # Top badge
    s.add_rect(0.55, 0.55, 3.25, 0.42, fill_hex=CARD_BG2, line_hex=CYAN, line_pt=1.4, alpha=90)
    s.add_text(0.55, 0.55, 3.25, 0.42, "BÁO CÁO ĐỒ ÁN GAME AI 2D", font_size=12, color=CYAN, bold=True, align="ctr", valign="ctr")
    # Oversized punchy title
    s.add_text(0.50, 1.15, 7.8, 2.05, [
        ("ALIEN HUNTER", 54, WHITE, True),
        ("THE LAST SIGNAL", 34, CYAN, True),
    ])
    s.add_text(0.55, 3.25, 7.3, 0.52, "Game Hành Động Sci-Fi Anime • Điều Khiển Cử Chỉ Tay & AI Tự Chơi", font_size=17, color=MUTED)
    # 3 crisp tech pills
    px = 0.55
    for lbl, col in [("PYTHON + PYGAME", CYAN), ("MEDIAPIPE 2 TAY", PURPLE), ("AI + A* PATHFINDING", GREEN)]:
        s.add_rect(px, 3.98, 2.38, 0.46, fill_hex=CARD_BG, line_hex=col, line_pt=1.3, alpha=92)
        s.add_text(px, 3.98, 2.38, 0.46, lbl, font_size=11, color=col, bold=True, align="ctr", valign="ctr")
        px += 2.52
    # Bottom 3 live-game filmstrip previews
    s.add_image(shot("01_home.png"), 0.55, 4.78, 2.42, 2.05, mode="cover", glow_hex=CYAN, radius_px=14)
    s.add_image(shot("04_boss_intro.png"), 3.10, 4.78, 2.42, 2.05, mode="cover", glow_hex=RED, radius_px=14)
    s.add_image(shot("05_skill_vfx_void.png"), 5.65, 4.78, 2.42, 2.05, mode="cover", glow_hex=PURPLE, radius_px=14)
    # Giant KAEL Hero portrait on right
    s.add_image(art("kael_full_raw_1797066289795.jpg"), 8.45, 0.45, 4.38, 6.45, mode="cover", glow_hex=CYAN, radius_px=22)
    s.add_rect(8.75, 6.22, 3.78, 0.48, fill_hex=BG_DARK, line_hex=CYAN, line_pt=1.2, alpha=88)
    s.add_text(8.75, 6.22, 3.78, 0.48, "KAEL • CHIẾN BINH ĐẶC NHIỆM AEGIS", font_size=11, color=CYAN, bold=True, align="ctr", valign="ctr")
    slides.append(s)

    # ==================================================================
    # SLIDE 2: TONG QUAN DU AN (Giant Live Screen + 4 Big Metric Tiles)
    # ==================================================================
    s = SlideBuilder(2)
    s.add_backdrop(CYAN, GREEN, bg_image_path=art("stage_1_bg_1797066288822.jpg"), img_opacity=0.14)
    s.add_header("02 • TỔNG QUAN", "TỔNG QUAN HỆ THỐNG & CÔNG NGHỆ", CYAN)
    # Left 2x2 bold metric tiles
    metrics = [
        ("60 FPS", "Pygame 2D Engine", "Mượt trên máy phổ thông", CYAN),
        ("2 TAY", "MediaPipe Hands", "Nhận diện Trái / Phải độc lập", PURPLE),
        ("6 MÀN", "5 Chiến dịch + Test", "5 Boss + 5 Nhật Ký Mật", GOLD),
        ("AI + A*", "Tự Chơi Thông Minh", "BFS dẫn đường • A* thoát kẹt", GREEN),
    ]
    for i, (big, sub, desc, col) in enumerate(metrics):
        mx = 0.48 + (i % 2) * 2.38
        my = 1.05 + (i // 2) * 2.15
        s.add_rect(mx, my, 2.22, 1.96, fill_hex=CARD_BG, line_hex=col, line_pt=1.5, alpha=90)
        s.add_text(mx + 0.10, my + 0.18, 2.02, 0.68, big, font_size=30, color=col, bold=True, align="ctr", valign="ctr")
        s.add_text(mx + 0.10, my + 0.92, 2.02, 0.36, sub, font_size=13, color=WHITE, bold=True, align="ctr")
        s.add_text(mx + 0.10, my + 1.32, 2.02, 0.50, desc, font_size=11, color=MUTED, align="ctr")
    # Bottom-left mini Map 2 preview
    s.add_image(shot("10_gameplay_map2.png"), 0.48, 5.38, 4.60, 1.48, mode="cover", glow_hex=GREEN, radius_px=14)
    # Giant right live gameplay screen
    s.add_image(shot("03_gameplay_map1.png"), 5.35, 1.05, 7.50, 4.45, mode="cover", glow_hex=CYAN, radius_px=18)
    # Floating callout strip below
    s.add_rect(5.35, 5.68, 7.50, 1.18, fill_hex=CARD_BG2, line_hex=CYAN, line_pt=1.3, alpha=90)
    s.add_text(5.55, 5.78, 7.10, 0.96, [
        ("ĐIỂM NỔI BẬT CỐT LÕI", 13, CYAN, True),
        ("Điều khiển không chạm bằng webcam (MediaPipe) • Đồ họa Anime 2D đồng nhất • AI tự chơi xuyên suốt 5 màn.", 14, WHITE, False),
    ])
    slides.append(s)

    # ==================================================================
    # SLIDE 3: COT TRUYEN 5 MAN (Widescreen Cinema Strip + Timeline)
    # ==================================================================
    s = SlideBuilder(3)
    s.add_backdrop(PURPLE, CYAN, bg_image_path=art("stage_4_bg_1797066323105.jpg"), img_opacity=0.16)
    s.add_header("03 • CỐT TRUYỆN", "HÀNH TRÌNH 5 MÀN – THE LAST SIGNAL (NĂM 2297)", PURPLE)
    s.add_rect(0.45, 0.88, 12.43, 0.44, fill_hex=CARD_BG2, line_hex=PURPLE, line_pt=1.0, alpha=86)
    s.add_text(0.65, 0.88, 12.0, 0.44, "Tín hiệu cầu cứu từ trạm không gian ECLIPSE-09  →  Hé lộ thảm họa tuyệt mật mang tên PROJECT GENESIS", font_size=14, color=WHITE, bold=True, align="ctr", valign="ctr")

    stages = [
        ("01", "THE LOST STATION", "THE WATCHER", art("stage_1_bg_1797066288822.jpg"), CYAN),
        ("02", "BIOLOGICAL NIGHTMARE", "BIO-TYRANT", art("stage_2_bg_1797066301009.jpg"), GREEN),
        ("03", "THE ALIEN HIVE", "HIVE QUEEN", art("stage_3_bg_1797066312164.jpg"), GOLD),
        ("04", "PROJECT GENESIS", "GENESIS CORE", art("stage_4_bg_1797066323105.jpg"), PURPLE),
        ("05", "THE LAST GUARDIAN", "THE OVERLORD", art("stage_5_bg_1797066334728.jpg"), RED),
    ]
    sx = 0.45
    for idx, (num, title, boss, img_p, col) in enumerate(stages):
        s.add_rect(sx, 1.52, 2.34, 5.34, fill_hex=CARD_BG, line_hex=col, line_pt=1.5, alpha=90)
        s.add_image(img_p, sx + 0.08, 1.60, 2.18, 3.80, mode="cover", glow_hex=col, radius_px=14)
        # Floating stage pill
        s.add_rect(sx + 0.16, 1.70, 0.96, 0.34, fill_hex=BG_DARK, line_hex=col, line_pt=1.1, alpha=90)
        s.add_text(sx + 0.16, 1.70, 0.96, 0.34, f"MÀN {num}", font_size=11, color=col, bold=True, align="ctr", valign="ctr")
        s.add_text(sx + 0.08, 5.50, 2.18, 0.62, title, font_size=13, color=WHITE, bold=True, align="ctr", valign="ctr")
        s.add_rect(sx + 0.18, 6.20, 1.98, 0.46, fill_hex=BG_DARK, line_hex=col, line_pt=1.0, alpha=90)
        s.add_text(sx + 0.18, 6.20, 1.98, 0.46, f"BOSS: {boss}", font_size=10, color=col, bold=True, align="ctr", valign="ctr")
        if idx < 4:
            s.add_arrow_right(sx + 2.37, 3.45, 0.15, 0.28, fill_hex=col)
        sx += 2.52
    slides.append(s)

    # ==================================================================
    # SLIDE 4: NHAN VAT CHINH KAEL & 3 CHUNG LOAI ALIEN (Asymmetric Hero Split)
    # ==================================================================
    s = SlideBuilder(4)
    s.add_backdrop(CYAN, RED, bg_image_path=art("stage_3_bg_1797066312164.jpg"), img_opacity=0.14)
    s.add_header("04 • NHÂN VẬT", "CHIẾN BINH KAEL & HỆ SINH THÁI QUÁI VẬT", CYAN)
    # Big Hero KAEL showcase on left
    s.add_rect(0.45, 1.02, 4.45, 5.86, fill_hex=CARD_BG, line_hex=CYAN, line_pt=1.8, alpha=90)
    s.add_image(art("kael_full_raw_1797066289795.jpg"), 0.58, 1.14, 4.19, 4.55, mode="cover", glow_hex=CYAN, radius_px=16)
    s.add_text(0.58, 5.78, 4.19, 0.44, "KAEL – ALIEN HUNTER", font_size=20, color=CYAN, bold=True, align="ctr")
    s.add_text(0.58, 6.24, 4.19, 0.48, "Di chuyển 8 hướng • Dash / Dodge • Súng Plasma & 7 Kỹ Năng", font_size=12, color=WHITE, align="ctr")

    # Right 3 Alien cards stacked horizontally (wide image + punchy stat strip)
    aliens = [
        ("ALIEN GRUNT", "Cận chiến • Tấn công trực diện", "HP 42  |  DMG 5", art("grunt_raw_1797066273217.jpg"), GREEN),
        ("ALIEN RUNNER", "Tốc độ cao • Truy đuổi linh hoạt", "HP 64  |  DMG 7", art("runner_raw_1797066282726.jpg"), PURPLE),
        ("ALIEN TANK", "Giáp nặng • Bắn đạn năng lượng", "HP 208  |  DMG 12", art("tank_raw_1797066301812.jpg"), RED),
    ]
    ay = 1.02
    for name, role, stat, img_p, col in aliens:
        s.add_rect(5.15, ay, 7.73, 1.82, fill_hex=CARD_BG, line_hex=col, line_pt=1.5, alpha=90)
        s.add_image(img_p, 5.28, ay + 0.11, 2.35, 1.60, mode="cover", glow_hex=col, radius_px=12)
        s.add_text(7.85, ay + 0.22, 4.80, 0.45, name, font_size=20, color=col, bold=True)
        s.add_text(7.85, ay + 0.72, 4.80, 0.40, role, font_size=14, color=WHITE)
        s.add_rect(7.85, ay + 1.22, 2.65, 0.40, fill_hex=BG_DARK, line_hex=col, line_pt=1.0, alpha=92)
        s.add_text(7.85, ay + 1.22, 2.65, 0.40, stat, font_size=12, color=col, bold=True, align="ctr", valign="ctr")
        ay += 2.02
    slides.append(s)

    # ==================================================================
    # SLIDE 5: DIEU KHIEN MEDIAPIPE 2 TAY (Visual Hand-Icon Infographic!)
    # ==================================================================
    s = SlideBuilder(5)
    s.add_backdrop(GREEN, CYAN, bg_image_path=art("stage_2_bg_1797066301009.jpg"), img_opacity=0.14)
    s.add_header("05 • MEDIAPIPE", "HỆ THỐNG NHẬN DIỆN CỬ CHỈ HAI BÀN TAY", GREEN)

    # Column 1: LEFT HAND (visual icons)
    s.add_rect(0.45, 1.02, 3.85, 5.86, fill_hex=CARD_BG, line_hex=CYAN, line_pt=1.6, alpha=90)
    s.add_rect(0.45, 1.02, 3.85, 0.56, fill_hex=CARD_BG2, line_hex=CYAN, line_pt=1.2, alpha=95)
    s.add_text(0.45, 1.02, 3.85, 0.56, "BÀN TAY TRÁI (ĐIỀU HƯỚNG)", font_size=14, color=CYAN, bold=True, align="ctr", valign="ctr")
    left_gest = [
        (1, "1 NGÓN TRỎ", "Di chuyển 8 hướng mượt", CYAN),
        (2, "2 NGÓN TAY", "Giải cứu phi hành đoàn", GREEN),
        (5, "5 NGÓN XÒE", "Thu thập vật phẩm", GOLD),
    ]
    gy = 1.78
    for fcnt, gtitle, gdesc, gcol in left_gest:
        s.add_hand_icon(fcnt, gcol, 0.65, gy, size=1.18)
        s.add_text(1.95, gy + 0.16, 2.20, 0.38, gtitle, font_size=15, color=gcol, bold=True)
        s.add_text(1.95, gy + 0.58, 2.20, 0.50, gdesc, font_size=13, color=WHITE)
        gy += 1.62

    # Column 2: RIGHT HAND (visual icons)
    s.add_rect(4.52, 1.02, 3.85, 5.86, fill_hex=CARD_BG, line_hex=PURPLE, line_pt=1.6, alpha=90)
    s.add_rect(4.52, 1.02, 3.85, 0.56, fill_hex=CARD_BG2, line_hex=PURPLE, line_pt=1.2, alpha=95)
    s.add_text(4.52, 1.02, 3.85, 0.56, "BÀN TAY PHẢI (CHIẾN ĐẤU)", font_size=14, color=PURPLE, bold=True, align="ctr", valign="ctr")
    right_gest = [
        (5, "5 NGÓN XÒE", "Bắn súng Plasma liên tục", CYAN),
        (3, "1 / 2 / 3 NGÓN", "3 Kỹ năng thường [1-3]", PURPLE),
        (0, "2 TAY ĐỒNG BỘ", "4 Kỹ năng đặc biệt [4-7]", GOLD),
    ]
    gy = 1.78
    for fcnt, gtitle, gdesc, gcol in right_gest:
        s.add_hand_icon(fcnt, gcol, 4.72, gy, size=1.18)
        s.add_text(6.02, gy + 0.16, 2.20, 0.38, gtitle, font_size=15, color=gcol, bold=True)
        s.add_text(6.02, gy + 0.58, 2.20, 0.50, gdesc, font_size=13, color=WHITE)
        gy += 1.62

    # Column 3: Live gameplay preview + key feature pills
    s.add_image(shot("10_gameplay_map2.png"), 8.60, 1.02, 4.28, 3.35, mode="cover", glow_hex=GREEN, radius_px=16)
    s.add_rect(8.60, 4.58, 4.28, 2.30, fill_hex=CARD_BG2, line_hex=GREEN, line_pt=1.4, alpha=90)
    s.add_text(8.80, 4.72, 3.90, 2.02, [
        ("TỐI ƯU TRẢI NGHIỆM", 14, GREEN, True),
        ("• Phân biệt chính xác tay Trái / Phải", 13, WHITE, False),
        ("• Giữ ấn 0.7s chống kích hoạt nhầm", 13, WHITE, False),
        ("• Không tự dừng game khi rời camera", 13, WHITE, False),
        ("• Dự phòng bàn phím WASD / Space / 1–7", 13, CYAN, True),
    ])
    slides.append(s)

    # ==================================================================
    # SLIDE 6: HE THONG 7 KY NANG (4 Special VFX Screenshots + 7-Icon Dock!)
    # ==================================================================
    s = SlideBuilder(6)
    s.add_backdrop(PURPLE, CYAN, bg_image_path=art("stage_5_bg_1797066334728.jpg"), img_opacity=0.14)
    s.add_header("06 • KỸ NĂNG & VFX", "3 KỸ NĂNG THƯỜNG & 4 TUYỆT KỸ ANIME 5 GIÂY", PURPLE)

    # Top 4 live VFX showcase panels (all 4 special skills [4]..[7])!
    vfx_panels = [
        ("PHÂN THÂN THIÊN LÔI [4]", "3 phân thân sét • Tấn công liên hoàn", shot("04b_skill_vfx_clones.png"), GOLD),
        ("VÔ LƯỢNG KHÔNG XỨ [5]", "Lãnh địa vũ trụ • Khống chế Boss", shot("05_skill_vfx_void.png"), PURPLE),
        ("MA ĐIỆN HUYẾT NGỤC [6]", "Trảm kích đỏ đen đa hướng", shot("09_skill_vfx_shrine.png"), RED),
        ("ORBITAL ANNIHILATION [7]", "Tự khóa mục tiêu • Tia Plasma quỹ đạo", shot("06_skill_vfx_orbital.png"), CYAN),
    ]
    vx = 0.45
    for vname, vsub, vimg, vcol in vfx_panels:
        s.add_image(vimg, vx, 1.00, 2.96, 3.65, mode="cover", glow_hex=vcol, radius_px=16)
        s.add_rect(vx + 0.11, 3.92, 2.74, 0.62, fill_hex=BG_DARK, line_hex=vcol, line_pt=1.2, alpha=88)
        s.add_text(vx + 0.11, 3.95, 2.74, 0.30, vname, font_size=11, color=vcol, bold=True, align="ctr")
        s.add_text(vx + 0.11, 4.24, 2.74, 0.26, vsub, font_size=9, color=WHITE, align="ctr")
        vx += 3.16

    # Bottom 7-Skill glowing dock
    sk_dock = [
        ("1. Bão Đạn", "1.4s CD", "skill_1_icon.png", CYAN),
        ("2. Khiên NL", "8.0s CD", "skill_2_icon.png", CYAN),
        ("3. Tên Lửa", "5.0s CD", "skill_3_icon.png", CYAN),
        ("4. Thiên Lôi", "15s CD", "skill_4_icon.png", GOLD),
        ("5. Không Xứ", "30s CD", "skill_5_icon.png", PURPLE),
        ("6. Huyết Ngục", "37.5s CD", "skill_6_icon.png", RED),
        ("7. Orbital", "40s CD", "skill_5_icon.png", CYAN),
    ]
    dx = 0.45
    for sname, scd, sicon, scol in sk_dock:
        s.add_rect(dx, 4.92, 1.68, 1.94, fill_hex=CARD_BG, line_hex=scol, line_pt=1.3, alpha=90)
        s.add_image(asset("ui", sicon), dx + 0.36, 5.04, 0.96, 0.96, mode="contain", glow_hex=scol)
        s.add_text(dx + 0.05, 6.04, 1.58, 0.36, sname, font_size=12, color=WHITE, bold=True, align="ctr")
        s.add_text(dx + 0.05, 6.42, 1.58, 0.32, scd, font_size=11, color=scol, bold=True, align="ctr")
        dx += 1.79
    slides.append(s)

    # ==================================================================
    # SLIDE 7: HE THONG 5 BOSS & BOSS INTRO DIEN ANH
    # ==================================================================
    s = SlideBuilder(7)
    s.add_backdrop(RED, PURPLE, bg_image_path=art("stage_4_bg_1797066323105.jpg"), img_opacity=0.16)
    s.add_header("07 • HỆ THỐNG BOSS", "5 BOSS ĐỘC LẬP & CẢNH BÁO XUẤT HIỆN ĐIỆN ẢNH", RED)

    # Huge live BOSS APPROACHING screenshot
    s.add_image(shot("04_boss_intro.png"), 0.45, 1.00, 7.65, 4.50, mode="cover", glow_hex=RED, radius_px=18)
    # Right Boss Roster: 2 big high-res art + 3 sprite badges
    s.add_image(art("shadow_overlord_raw_1797066279253.jpg"), 8.32, 1.00, 2.18, 2.75, mode="cover", glow_hex=PURPLE, radius_px=14)
    s.add_rect(8.42, 3.32, 1.98, 0.34, fill_hex=BG_DARK, line_hex=PURPLE, line_pt=1.0, alpha=90)
    s.add_text(8.42, 3.32, 1.98, 0.34, "GENESIS CORE (M4)", font_size=10, color=PURPLE, bold=True, align="ctr", valign="ctr")

    s.add_image(art("void_emperor_raw_1797066292490.jpg"), 10.68, 1.00, 2.18, 2.75, mode="cover", glow_hex=CYAN, radius_px=14)
    s.add_rect(10.78, 3.32, 1.98, 0.34, fill_hex=BG_DARK, line_hex=CYAN, line_pt=1.0, alpha=90)
    s.add_text(10.78, 3.32, 1.98, 0.34, "THE OVERLORD (M5)", font_size=10, color=CYAN, bold=True, align="ctr", valign="ctr")

    # 3 Campaign Bosses M1-M3 mini showcase below M4/M5
    mini_bosses = [
        ("THE WATCHER", "Màn 1", asset("bosses", "commander", "boss_idle.png"), CYAN),
        ("BIO-TYRANT", "Màn 2", asset("bosses", "mutant_king", "boss_idle.png"), GREEN),
        ("HIVE QUEEN", "Màn 3", asset("bosses", "overlord", "boss_idle.png"), GOLD),
    ]
    mbx = 8.32
    for bname, bmap, bpath, bcol in mini_bosses:
        s.add_rect(mbx, 3.92, 1.44, 1.58, fill_hex=CARD_BG, line_hex=bcol, line_pt=1.2, alpha=90)
        s.add_image(bpath, mbx + 0.16, 3.98, 1.12, 0.96, mode="contain", glow_hex=bcol)
        s.add_text(mbx + 0.04, 4.94, 1.36, 0.28, bname, font_size=9, color=bcol, bold=True, align="ctr")
        s.add_text(mbx + 0.04, 5.20, 1.36, 0.24, bmap, font_size=9, color=MUTED, align="ctr")
        mbx += 1.55

    # Bottom 3 rule badges
    rules = [
        ("DỌN SẠCH QUÁI → BOSS RA", "Boss chỉ xuất hiện khi 0 quái thường còn sống.", CYAN),
        ("THOẠI ĐÚNG 2 THỜI ĐIỂM", "Chỉ thoại lúc Xuất Hiện & Khi Chết — không ngắt trận.", GOLD),
        ("MỞ KHÓA DỮ LIỆU MẬT", "Mỗi Boss rơi 1 Nhật Ký mật liên kết dự án GENESIS.", PURPLE),
    ]
    rx = 0.45
    for rt, rd, rcol in rules:
        s.add_rect(rx, 5.68, 4.00, 1.18, fill_hex=CARD_BG, line_hex=rcol, line_pt=1.3, alpha=90)
        s.add_text(rx + 0.16, 5.76, 3.68, 0.38, rt, font_size=13, color=rcol, bold=True)
        s.add_text(rx + 0.16, 6.16, 3.68, 0.58, rd, font_size=12, color=WHITE)
        rx += 4.21
    slides.append(s)

    # ==================================================================
    # SLIDE 8: GIAO DIEN HUD 2 KHU VUC & CHON 6 MAN
    # ==================================================================
    s = SlideBuilder(8)
    s.add_backdrop(CYAN, PURPLE, bg_image_path=art("stage_1_bg_1797066288822.jpg"), img_opacity=0.14)
    s.add_header("08 • GIAO DIỆN UI/UX", "MÀN HÌNH CHỌN MÀN & BỐ CỤC HUD 2 KHU VỰC", CYAN)

    s.add_image(shot("02_map_select.png"), 0.45, 1.02, 6.10, 4.25, mode="cover", glow_hex=PURPLE, radius_px=16)
    s.add_image(shot("03_gameplay_map1.png"), 6.78, 1.02, 6.10, 4.25, mode="cover", glow_hex=CYAN, radius_px=16)

    s.add_rect(0.45, 5.45, 6.10, 1.40, fill_hex=CARD_BG, line_hex=PURPLE, line_pt=1.4, alpha=90)
    s.add_text(0.65, 5.58, 5.70, 1.15, [
        ("CHỌN TỰ DO 6 MÀN CHƠI", 15, PURPLE, True),
        ("Mở khóa sẵn Màn 1–5 + Màn 6 Huấn Luyện • Chuyển nhanh chế độ Người Chơi / AI.", 13, WHITE, False),
    ])

    s.add_rect(6.78, 5.45, 6.10, 1.40, fill_hex=CARD_BG, line_hex=CYAN, line_pt=1.4, alpha=90)
    s.add_text(6.98, 5.58, 5.70, 1.15, [
        ("HUD 2 KHU VỰC (82% CHIẾN ĐẤU • 18% BẢNG TAB)", 15, CYAN, True),
        ("Thanh HP sát thanh kỹ năng • 1 bảng phụ duy nhất bên phải: MINIMAP • MISSION • ITEMS • CREW.", 13, WHITE, False),
    ])
    slides.append(s)

    # ==================================================================
    # SLIDE 9: AI TU CHOI & A* TU THOAT VAT CAN (Visual Flowchart + 2 Shots)
    # ==================================================================
    s = SlideBuilder(9)
    s.add_backdrop(GREEN, GOLD, bg_image_path=art("stage_2_bg_1797066301009.jpg"), img_opacity=0.14)
    s.add_header("09 • AI & THUẬT TOÁN", "CHẾ ĐỘ AI TỰ CHƠI & HỆ THỐNG TỰ THOÁT VẬT CẢN", GREEN)

    flow = [
        ("01 • BFS DẪN ĐƯỜNG", "Tìm quái, vật phẩm, cứu hộ & sửa trạm điện", CYAN),
        ("02 • A* THOÁT KẸT", "Tự thoát góc tường & cụm vật cản mượt", GREEN),
        ("03 • TỰ CHIẾN ĐẤU", "Né đạn, bắn Plasma & tự tung 7 kỹ năng", PURPLE),
        ("04 • XUYÊN 5 MÀN", "Tự qua thoại & tự chuyển Màn 1 → Màn 5", GOLD),
    ]
    fx = 0.45
    for idx, (ft, fd, fcol) in enumerate(flow):
        s.add_rect(fx, 1.02, 2.86, 1.56, fill_hex=CARD_BG, line_hex=fcol, line_pt=1.5, alpha=92)
        s.add_text(fx + 0.14, 1.14, 2.58, 0.42, ft, font_size=14, color=fcol, bold=True)
        s.add_text(fx + 0.14, 1.62, 2.58, 0.84, fd, font_size=12, color=WHITE)
        if idx < 3:
            s.add_arrow_right(fx + 2.94, 1.64, 0.20, 0.32, fill_hex=fcol)
        fx += 3.19

    # Bottom 2 real screenshots
    s.add_image(shot("06_skill_vfx_orbital.png"), 0.45, 2.82, 6.10, 4.02, mode="cover", glow_hex=GREEN, radius_px=16)
    s.add_image(shot("08_victory_secret_data.png"), 6.78, 2.82, 6.10, 4.02, mode="cover", glow_hex=GOLD, radius_px=16)
    s.add_rect(0.65, 6.26, 3.65, 0.42, fill_hex=BG_DARK, line_hex=GREEN, line_pt=1.1, alpha=88)
    s.add_text(0.65, 6.26, 3.65, 0.42, "AI TỰ KÍCH HOẠT ULTIMATE TRONG TRẬN", font_size=11, color=GREEN, bold=True, align="ctr", valign="ctr")
    s.add_rect(6.98, 6.26, 3.65, 0.42, fill_hex=BG_DARK, line_hex=GOLD, line_pt=1.1, alpha=88)
    s.add_text(6.98, 6.26, 3.65, 0.42, "HOÀN THÀNH MÀN & TỰ CHUYỂN MÀN MỚI", font_size=11, color=GOLD, bold=True, align="ctr", valign="ctr")
    slides.append(s)

    # ==================================================================
    # SLIDE 10: MAN 6 - PHONG HUAN LUYEN (Big Hero Screen + 3 Glass Callouts)
    # ==================================================================
    s = SlideBuilder(10)
    s.add_backdrop(GOLD, CYAN, bg_image_path=art("stage_3_bg_1797066312164.jpg"), img_opacity=0.14)
    s.add_header("10 • PHÒNG HUẤN LUYỆN", "MÀN 6 – TRAINING ARENA (THỬ KỸ NĂNG BẰNG CHUỘT)", GOLD)

    s.add_image(shot("07_training_map6.png"), 0.45, 1.02, 8.85, 5.82, mode="cover", glow_hex=GOLD, radius_px=18)

    callouts = [
        ("CHỌN 8 KỸ NĂNG BẰNG CHUỘT", "Click chọn Plasma, 3 KN thường, 4 KN đặc biệt rồi bấm USE SKILL.", CYAN),
        ("CHẾ ĐỘ KIỂM THỬ LINH HOẠT", "Bật/Tắt Cooldown • Bất tử (God Mode) • Vùng ảnh hưởng AoE.", GREEN),
        ("TẠO MỤC TIÊU TỰ DO", "Triệu hồi Alien / Boss thử sát thương • Hồi sinh • Reset phòng.", PURPLE),
    ]
    cy = 1.02
    for ct, cd, ccol in callouts:
        s.add_rect(9.55, cy, 3.33, 1.78, fill_hex=CARD_BG, line_hex=ccol, line_pt=1.5, alpha=92)
        s.add_text(9.73, cy + 0.18, 2.98, 0.42, ct, font_size=13, color=ccol, bold=True)
        s.add_text(9.73, cy + 0.68, 2.98, 0.94, cd, font_size=12, color=WHITE)
        cy += 2.02
    slides.append(s)

    # ==================================================================
    # SLIDE 11: KET QUA & CAM ON (Grand Cinematic Finale)
    # ==================================================================
    s = SlideBuilder(11)
    s.add_backdrop(GOLD, PURPLE, bg_image_path=art("stage_5_bg_1797066334728.jpg"), img_opacity=0.28)
    s.add_header("11 • TỔNG KẾT", "KẾT QUẢ ĐẠT ĐƯỢC & CẢM ƠN", GOLD)

    # Left: Victory + Secret Data screenshot
    s.add_image(shot("08_victory_secret_data.png"), 0.45, 1.04, 6.75, 3.92, mode="cover", glow_hex=GOLD, radius_px=18)
    # Right top: Victory Crest
    s.add_image(art("victory_crest_1797066327326.jpg"), 7.45, 1.04, 5.42, 2.15, mode="cover", glow_hex=CYAN, radius_px=16)

    # Right 2x2 achievement counters
    ach = [
        ("6 MÀN CHƠI", "5 Chiến dịch + 1 Test", CYAN),
        ("7 KỸ NĂNG", "Hoạt ảnh 5s • Âm thanh riêng", PURPLE),
        ("5 BOSS ĐỘC LẬP", "Boss Intro + Dữ Liệu Mật", RED),
        ("MEDIAPIPE + AI", "2 Tay + Tự chơi + A*", GREEN),
    ]
    for i, (k, v, col) in enumerate(ach):
        ax = 7.45 + (i % 2) * 2.78
        ay = 3.38 + (i // 2) * 1.15
        s.add_rect(ax, ay, 2.64, 1.00, fill_hex=CARD_BG, line_hex=col, line_pt=1.5, alpha=92)
        s.add_text(ax + 0.08, ay + 0.10, 2.48, 0.42, k, font_size=15, color=col, bold=True, align="ctr")
        s.add_text(ax + 0.08, ay + 0.54, 2.48, 0.36, v, font_size=11, color=WHITE, align="ctr")

    # Grand Thank You Banner
    s.add_rect(0.45, 5.18, 6.75, 1.66, fill_hex=CARD_BG2, line_hex=GOLD, line_pt=1.8, alpha=92)
    s.add_text(0.45, 5.30, 6.75, 1.42, [
        ("CẢM ƠN THẦY CÔ & CÁC BẠN ĐÃ LẮNG NGHE!", 20, GOLD, True),
        ("Source Code: github.com/lethucthanh/MediaPipe", 14, CYAN, True),
        ("ALIEN HUNTER – THE LAST SIGNAL", 12, MUTED, False),
    ], align="ctr", valign="ctr")

    # Bottom-right KAEL portrait badge
    s.add_image(art("kael_portrait_raw_1797066272819.jpg"), 7.45, 5.68, 5.42, 1.16, mode="cover", glow_hex=PURPLE, radius_px=14)
    slides.append(s)

    return slides


def write_pptx(slides):
    if os.path.exists(TEMPLATE_PPTX) and not os.path.exists(BACKUP_PPTX):
        os.makedirs(os.path.dirname(BACKUP_PPTX), exist_ok=True)
        shutil.copy2(TEMPLATE_PPTX, BACKUP_PPTX)

    with zipfile.ZipFile(TEMPLATE_PPTX, "r") as zin:
        blank_layout = "slideLayout7.xml"
        for name in sorted(zin.namelist()):
            if name.startswith("ppt/slideLayouts/slideLayout") and name.endswith(".xml"):
                txt = zin.read(name).decode("utf-8", "ignore")
                if 'type="blank"' in txt:
                    blank_layout = os.path.basename(name)
                    break

        keep_entries = {}
        for item in zin.infolist():
            n = item.filename
            if (
                n.startswith("ppt/slides/")
                or n.startswith("ppt/media/")
                or n.startswith("ppt/notesSlides/")
                or n in ("[Content_Types].xml", "ppt/presentation.xml", "ppt/_rels/presentation.xml.rels", "docProps/app.xml")
            ):
                continue
            keep_entries[n] = zin.read(n)

        orig_ct = zin.read("[Content_Types].xml").decode("utf-8")
        orig_pres = zin.read("ppt/presentation.xml").decode("utf-8")
        orig_pres_rels = zin.read("ppt/_rels/presentation.xml.rels").decode("utf-8")

    ct = re.sub(r'<Override PartName="/ppt/(slides|notesSlides)/[^"]+"[^>]*/>', "", orig_ct)
    if 'Extension="jpeg"' not in ct:
        ct = ct.replace(">", '><Default Extension="jpeg" ContentType="image/jpeg"/>', 1)
    if 'Extension="png"' not in ct:
        ct = ct.replace(">", '><Default Extension="png" ContentType="image/png"/>', 1)
    slide_overrides = "".join(
        f'<Override PartName="/ppt/slides/slide{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slide+xml"/>'
        for i in range(1, len(slides) + 1)
    )
    ct = ct.replace("</Types>", slide_overrides + "</Types>")

    pres_rels = re.sub(r'<Relationship[^>]+Target="slides/slide\d+\.xml"[^>]*/>', "", orig_pres_rels)
    used_rids = [int(x) for x in re.findall(r'Id="rId(\d+)"', pres_rels)]
    base_rid = max(used_rids, default=10) + 1
    slide_rels_xml = []
    slide_id_list_xml = []
    for i in range(1, len(slides) + 1):
        rid = f"rId{base_rid + i - 1}"
        slide_rels_xml.append(
            f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide" Target="slides/slide{i}.xml"/>'
        )
        slide_id_list_xml.append(f'<p:sldId id="{255 + i}" r:id="{rid}"/>')
    pres_rels = pres_rels.replace("</Relationships>", "".join(slide_rels_xml) + "</Relationships>")

    pres = re.sub(r"<p:sldIdLst>.*?</p:sldIdLst>", f"<p:sldIdLst>{''.join(slide_id_list_xml)}</p:sldIdLst>", orig_pres, flags=re.S)
    pres = re.sub(r'<p:sldSz[^>]*/>', f'<p:sldSz cx="{SLIDE_W}" cy="{SLIDE_H}"/>', pres)

    tmp_out = OUT_PPTX + ".tmp"
    with zipfile.ZipFile(tmp_out, "w", compression=zipfile.ZIP_DEFLATED) as zout:
        for name, data in keep_entries.items():
            zout.writestr(name, data)
        zout.writestr("[Content_Types].xml", ct.encode("utf-8"))
        zout.writestr("ppt/presentation.xml", pres.encode("utf-8"))
        zout.writestr("ppt/_rels/presentation.xml.rels", pres_rels.encode("utf-8"))

        for idx, sb in enumerate(slides, start=1):
            zout.writestr(f"ppt/slides/slide{idx}.xml", sb.to_slide_xml().encode("utf-8"))
            zout.writestr(f"ppt/slides/_rels/slide{idx}.xml.rels", sb.to_rels_xml(blank_layout).encode("utf-8"))
            for _, media_name, img_bytes in sb.images:
                zout.writestr(f"ppt/media/{media_name}", img_bytes)

    os.replace(tmp_out, OUT_PPTX)
    print(f"GENERATED: {OUT_PPTX} ({len(slides)} slides, size={os.path.getsize(OUT_PPTX)/1024/1024:.2f} MB)")


if __name__ == "__main__":
    slides = build_all_11_slides()
    write_pptx(slides)
