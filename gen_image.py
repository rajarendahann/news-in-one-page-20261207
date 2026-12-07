import os
import zlib
import struct

REGION_COLORS = {
    'ASIA': (27, 77, 62),         # Deep Green
    'MIDDLE EAST': (184, 91, 20), # Burnt Orange
    'EUROPE': (26, 54, 93),       # Navy Blue
    'AFRICA': (140, 45, 25),      # Terracotta
    'AMERICAS': (44, 62, 80),     # Slate Charcoal
    'OCEANIA': (14, 98, 81),      # Teal
    'GLOBAL': (108, 52, 131),     # Purple
}

# 5x7 Bitmap Font Data (uppercase A-Z, digits, punctuation, space)
# Each character is 7 bytes, represented as a 14-character hex string.
FONT_HEX = {
    'A': '0e11111f111111', 'B': '1e11111e11111e', 'C': '0e11101010110e', 'D': '1e11111111111e',
    'E': '1f10101e10101f', 'F': '1f10101e101010', 'G': '0e11101711110e', 'H': '1111111f111111',
    'I': '0e04040404040e', 'J': '0702020202120c', 'K': '11121418141211', 'L': '1010101010101f',
    'M': '111b1515111111', 'N': '11191513111111', 'O': '0e11111111110e', 'P': '1e11111e101010',
    'Q': '0e11111115120d', 'R': '1e11111e141211', 'S': '0e11100e01110e', 'T': '1f040404040404',
    'U': '1111111111110e', 'V': '11111111110a04', 'W': '11111115151b11', 'X': '11110a040a1111',
    'Y': '11110a04040404', 'Z': '1f01020408101f',
    '0': '0e13151911110e', '1': '040c040404040e', '2': '0e11010608101f', '3': '1f01020601110e',
    '4': '02060a121f0202', '5': '1f101e0101110e', '6': '0e10101e11110e', '7': '1f010204080808',
    '8': '0e11110e11110e', '9': '0e11110f01010e',
    '.': '00000000000c0c', ',': '00000000000c04', '\'': '04040200000000', ':': '000c0c000c0c00',
    ';': '000c0c000c0402', '!': '04040404040004', '?': '0e110102040004', '-': '0000001f000000',
    '/': '01020204080810', '|': '04040404040404', '&': '0c12140815120d', '%': '18190204081303',
    '(': '02040808080402', ')': '08040202020408', ' ': '00000000000000'
}

def generate_image(output_path):
    width, height = 1024, 1024
    bg_color = (253, 251, 247)
    buf = bytearray()
    row_init = bytes(bg_color) * width
    for _ in range(height):
        buf.extend(row_init)

    def fill_rect(x0, y0, x1, y1, color):
        x0, x1 = max(0, min(width, int(x0))), max(0, min(width, int(x1)))
        y0, y1 = max(0, min(height, int(y0))), max(0, min(height, int(y1)))
        if x0 >= x1 or y0 >= y1: return
        r, g, b = color
        row = bytes([r, g, b]) * (x1 - x0)
        for y in range(y0, y1):
            offset = (y * width + x0) * 3
            buf[offset:offset + len(row)] = row

    def draw_line(x0, y0, x1, y1, color, w=1):
        if y0 == y1:
            fill_rect(min(x0, x1), y0, max(x0, x1) + 1, y0 + w, color)
        elif x0 == x1:
            fill_rect(x0, min(y0, y1), x0 + w, max(y0, y1) + 1, color)
        else:
            dx, dy = abs(x1 - x0), abs(y1 - y0)
            sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
            err = dx - dy
            x, y = x0, y0
            while True:
                fill_rect(x, y, x + w, y + w, color)
                if x == x1 and y == y1: break
                e2 = 2 * err
                if e2 > -dy: err -= dy; x += sx
                if e2 < dx: err += dx; y += sy

    def fill_circle(xc, yc, r, color):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5 + 0.5)
            fill_rect(xc - dx, yc + dy, xc + dx + 1, yc + dy + 1, color)

    def draw_text(x, y, text, color, scale=1):
        cx = x
        for char in text:
            h = FONT_HEX.get(char.upper(), FONT_HEX[' '])
            for row_idx in range(7):
                row_val = int(h[row_idx*2 : row_idx*2+2], 16)
                for col_idx in range(5):
                    if (row_val >> (4 - col_idx)) & 1:
                        fill_rect(cx + col_idx * scale, y + row_idx * scale,
                                  cx + (col_idx + 1) * scale, y + (row_idx + 1) * scale, color)
            cx += 6 * scale

    def measure_text(text, scale):
        return len(text) * 6 * scale

    def wrap_text(text, max_w, scale):
        words = text.split(' ')
        lines, cur = [], ""
        for w in words:
            test = (cur + " " + w) if cur else w
            if measure_text(test, scale) > max_w:
                if cur: lines.append(cur)
                cur = w
            else: cur = test
        if cur: lines.append(cur)
        return lines

    # --- Top Bar ---
    fill_rect(0, 0, 1024, 26, (26, 26, 26))
    draw_text(16, 6, "THE WORLD IN ONE DAY  |  MONDAY 7 DECEMBER 2026", (253, 251, 247), scale=2)

    # --- Masthead ---
    draw_text(16, 32, "Monday 7 December 2026", (26, 26, 26), scale=7)
    
    lede = "Global Briefing: Riyadh Aerial Strike, Venezuelan Political Crisis, and Barrow's Re-election in The Gambia"
    draw_text(16, 84, lede, (85, 85, 85), scale=2)
    draw_line(16, 104, 1008, 104, (44, 44, 44), w=2)

    # --- Region Counters Row ---
    stats = [("ASIA", "8"), ("MIDDLE EAST", "3"), ("EUROPE", "2"), ("AFRICA", "3"), ("AMERICAS", "3"), ("OCEANIA", "1"), ("GLOBAL", "1")]
    bx, by, box_w = 16, 112, 138
    for reg, cnt in stats:
        color = REGION_COLORS.get(reg, (50, 50, 50))
        fill_rect(bx, by, bx + box_w, by + 24, (240, 236, 228))
        draw_line(bx, by, bx + box_w, by, color, 1)
        draw_line(bx, by + 24, bx + box_w, by + 24, color, 1)
        draw_line(bx, by, bx, by + 24, color, 1)
        draw_line(bx + box_w, by, bx + box_w, by + 24, color, 1)
        draw_text(bx + 10, by + 5, f"{reg}: {cnt}", color, scale=2)
        bx += box_w + 4

    draw_line(16, 142, 1008, 142, (200, 200, 200), 1)

    # --- Big Story Cards ---
    big_stories = [
        ("MIDDLE EAST", "Houthi Drone Strikes Riyadh Skyscraper", "Saudi Arabia's capital hit by explosive drone; attack claimed by Iran-backed Houthis as regional tensions escalate sharply."),
        ("AMERICAS", "Venezuela Unrest After Convoy Attacked", "Acting president Delcy Rodriguez calls for end to political violence following attack on opposition leader Maria Corina Machado's convoy."),
        ("AFRICA", "Gambia's Barrow Wins Third Term", "Adama Barrow secures third presidential term after official results show him holding off six challengers in national vote.")
    ]
    cx, cy, cw, ch = 16, 148, 320, 200
    for reg, title, desc in big_stories:
        color = REGION_COLORS.get(reg, (50, 50, 50))
        fill_rect(cx, cy, cx + cw, cy + ch, (248, 246, 240))
        draw_line(cx, cy, cx+cw, cy, (210, 205, 195), 1)
        draw_line(cx, cy+ch, cx+cw, cy+ch, (210, 205, 195), 1)
        draw_line(cx, cy, cx, cy+ch, (210, 205, 195), 1)
        draw_line(cx+cw, cy, cx+cw, cy+ch, (210, 205, 195), 1)
        fill_rect(cx, cy, cx + cw, cy + 22, color)
        draw_text(cx + 8, cy + 5, reg, (255, 255, 255), 2)
        ty = cy + 28
        for l in wrap_text(title, cw - 16, 2):
            draw_text(cx + 8, ty, l, (26, 26, 26), 2); ty += 18
        ty += 4
        for l in wrap_text(desc, cw - 16, 1):
            draw_text(cx + 8, ty, l, (70, 70, 70), 1); ty += 10
        cx += cw + 12

    draw_line(16, 354, 1008, 354, (200, 200, 200), 1)

    # --- 3x3 Grid ---
    medium_stories = [
        ("ASIA", "China Coast Guard Expels Japanese Boat", "Vessels ordered out of disputed waters near Senkaku/Diaoyu islands."),
        ("MIDDLE EAST", "Hamas Chief's Son Survives Strike", "Nafiz Sobaih's son reportedly survives targeted Israeli airstrike in Gaza."),
        ("AFRICA", "72 Killed in Nigeria Gunman Attacks", "Simultaneous raids in north-central region leave dozens dead and injured."),
        ("ASIA", "Philippines Ratifies ASEAN Treaty", "Senate and executive endorse regional extradition pact to combat crime."),
        ("ASIA", "East Java Market Collapse Kills 2", "Structural failure at traditional Indonesian trading hall traps dozens."),
        ("ASIA", "Extreme Weather: Rain and Heat", "Japan logs 152mm rain while parts of China hit 30 degrees in December."),
        ("ASIA", "India Delimitation Boosts SC-ST Seats", "Proposed changes to raise Scheduled Caste/Tribe Lok Sabha seats to 206."),
        ("EUROPE", "Europe Tonight: NATO & Spain", "NATO security warnings, COP31 fallout, and Spanish political developments."),
        ("AMERICAS", "Trump Demands Giant Fed Rate Cut", "Former president calls on central bank ahead of crucial policy meeting.")
    ]
    gw, gh, gx_b, gy_b = 320, 110, 16, 362
    for idx, (reg, title, desc) in enumerate(medium_stories):
        gx, gy = gx_b + (idx%3)*(gw+12), gy_b + (idx//3)*(gh+6)
        color = REGION_COLORS.get(reg, (50, 50, 50))
        fill_rect(gx, gy, gx+gw, gy+gh, (248, 246, 240))
        draw_line(gx, gy, gx+gw, gy, (210, 205, 195), 1)
        draw_line(gx, gy+gh, gx+gw, gy+gh, (210, 205, 195), 1)
        draw_line(gx, gy, gx, gy+gh, (210, 205, 195), 1)
        draw_line(gx+gw, gy, gx+gw, gy+gh, (210, 205, 195), 1)
        tw = measure_text(reg, 1) + 8
        fill_rect(gx + 8, gy + 6, gx + 8 + tw, gy + 16, color)
        draw_text(gx + 11, gy + 7, reg, (255, 255, 255), 1)
        ty = gy + 20
        for l in wrap_text(title, gw - 16, 2):
            draw_text(gx + 8, ty, l, (26, 26, 26), 2); ty += 18
        dy = ty + 2
        for l in wrap_text(desc, gw - 16, 1):
            draw_text(gx + 8, dy, l, (80, 80, 80), 1); dy += 10

    draw_line(16, 720, 1008, 720, (200, 200, 200), 1)

    # --- Map (Left) ---
    fill_rect(16, 728, 490, 960, (248, 246, 240))
    draw_line(16, 728, 490, 728, (210, 205, 195), 1); draw_line(16, 960, 490, 960, (210, 205, 195), 1)
    draw_line(16, 728, 16, 960, (210, 205, 195), 1); draw_line(490, 728, 490, 960, (210, 205, 195), 1)
    draw_text(28, 738, "WHERE IT HAPPENED", (26, 26, 26), 3)
    draw_line(28, 758, 478, 758, (180, 180, 180), 1)
    mx, my, mw, mh = 28, 766, 450, 150
    fill_rect(mx, my, mx+mw, my+mh, (235, 230, 220))
    draw_line(mx, my, mx+mw, my, (200, 195, 185), 1); draw_line(mx, my+mh, mx+mw, my+mh, (200, 195, 185), 1)
    draw_line(mx, my, mx, my+mh, (200, 195, 185), 1); draw_line(mx+mw, my, mx+mw, my+mh, (200, 195, 185), 1)
    for lx in range(mx+30, mx+mw, 45):
        for ly in range(my+20, my+mh, 25): fill_rect(lx, ly, lx+1, ly+1, (190, 185, 175))
    fill_rect(mx+50, my+35, mx+110, my+110, (222, 215, 202)) # Americas
    fill_rect(mx+170, my+30, mx+230, my+130, (222, 215, 202)) # Africa/Europe
    fill_rect(mx+240, my+25, mx+380, my+110, (222, 215, 202)) # Asia
    fill_rect(mx+370, my+130, mx+420, my+180, (222, 215, 202)) # Australia
    hotspots = [(mx+75, my+60, "Washington DC", "right"), (mx+90, my+135, "Caracas", "right"), (mx+195, my+50, "Madrid", "left"), (mx+220, my+140, "Abuja", "right"), (mx+215, my+185, "Banjul", "left"), (mx+250, my+65, "Riyadh", "right"), (mx+315, my+70, "Beijing", "right"), (mx+380, my+65, "Tokyo", "right"), (mx+340, my+120, "Manila", "right"), (mx+325, my+155, "Jakarta", "left")]
    for hx, hy, city, side in hotspots:
        fill_circle(hx, hy, 3, (184, 91, 20))
        if side == "right": draw_text(hx+6, hy-4, city, (40, 40, 40), 2)
        else: draw_text(hx - 6 - measure_text(city, 2), hy-4, city, (40, 40, 40), 2)
    draw_text(28, 930, "Key datelines spanning 10 global cities on Dec 6-7, 2026.", (90, 90, 90), 2)

    # --- Also On Monday ---
    fill_rect(502, 728, 1008, 960, (248, 246, 240))
    draw_line(502, 728, 1008, 728, (210, 205, 195), 1); draw_line(502, 960, 1008, 960, (210, 205, 195), 1)
    draw_line(502, 728, 502, 960, (210, 205, 195), 1); draw_line(1008, 728, 1008, 960, (210, 205, 195), 1)
    draw_text(518, 738, "ALSO ON MONDAY 7 DECEMBER 2026", (26, 26, 26), 2)
    draw_line(518, 758, 992, 758, (180, 180, 180), 1)
    also_items = [("AFRICA", "Fighting near Uvira as DR Congo urges halt to M23 advance"), ("MIDDLE EAST", "Qatar urges Europe to work together on regional stability"), ("EUROPE", "Jennifer Hudson headlines Vatican Christmas concert before Pope Leo"), ("ASIA", "Prabowo plans to merge Indonesia's three state airlines"), ("ASIA", "Endangered rhino at centre of Indonesian political controversy"), ("OCEANIA", "Bondi terror attack anniversary marked in Australia"), ("AMERICAS", "Venezuela opposition convoy attacked during pilgrimage"), ("GLOBAL", "Fed meets this week amid inflation and home-sales reports"), ("ASIA", "Asean cooperation vital vs human trafficking, Remulla says")]
    ay = 766
    for reg, text in also_items:
        color = REGION_COLORS.get(reg, (50, 50, 50))
        tw = measure_text(reg, 1) + 6
        fill_rect(518, ay, 518 + tw, ay + 12, color)
        draw_text(521, ay + 2, reg, (255, 255, 255), 1)
        ty_a = ay + 2
        for l in wrap_text(text, 1008 - 584 - 8, 1):
            draw_text(584, ty_a, l, (40, 40, 40), 1); ty_a += 10
        ay += 21

    draw_line(16, 968, 1008, 968, (44, 44, 44), 1)
    footer = ["DATE CHECK: every story on this page happened or was first reported on Sunday 6 or Monday 7 December 2026", "Sources: Reuters, AP, AFP, BBC, Al Jazeera, The Manila Times, GMA News, ABC, Euronews. Errors are not intentional.", "Stories are attributed, not stated as facts. Numbers are approximate."]
    fy = 968 + 6
    for f in footer:
        lines = wrap_text(f, 1008 - 16 - 8, 1)
        for l in lines:
            draw_text(16, fy, l, (90, 90, 90), 1)
            fy += 10
        fy += 2

    # --- Save PNG ---
    scanlines = bytearray()
    for y in range(height):
        scanlines.append(0)
        scanlines.extend(buf[y * width * 3 : (y+1) * width * 3])
    compressed = zlib.compress(scanlines, level=6)
    def chunk(tag, data): return struct.pack('>I', len(data)) + tag + data + struct.pack('>I', zlib.crc32(tag + data) & 0xFFFFFFFF)
    png = b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', width, height, 8, 2, 0, 0, 0)) + chunk(b'IDAT', compressed) + chunk(b'IEND', b'')
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    with open(output_path, 'wb') as f: f.write(png)

if __name__ == '__main__':
    out = os.environ.get('MAKEFUN_OUTPUT_DIR', '.')
    os.makedirs(out, exist_ok=True)
    out_path = os.path.join(out, 'entry.png')
    generate_image(out_path)
    print(f"Generated {out_path} successfully.")
