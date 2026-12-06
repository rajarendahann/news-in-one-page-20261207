import os
from PIL import Image, ImageDraw, ImageFont

REGION_COLORS = {
    'ASIA': (27, 77, 62),         # Deep Green
    'MIDDLE EAST': (184, 91, 20), # Burnt Orange
    'EUROPE': (26, 54, 93),       # Navy Blue
    'AFRICA': (140, 45, 25),      # Terracotta
    'AMERICAS': (44, 62, 80),     # Slate Charcoal
    'OCEANIA': (14, 98, 81),      # Teal
    'GLOBAL': (108, 52, 131),     # Purple
}

def get_font(name, size):
    paths = [
        f"/usr/share/fonts/truetype/dejavu/{name}",
        f"/usr/share/fonts/dejavu/{name}"
    ]
    for p in paths:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def generate_image(output_path):
    # 1024x1024 canvas, cream paper background
    img = Image.new("RGB", (1024, 1024), (253, 251, 247))
    draw = ImageDraw.Draw(img)

    font_sans_8 = get_font("DejaVuSans.ttf", 9)
    font_sans_10 = get_font("DejaVuSans.ttf", 10)
    font_sans_11 = get_font("DejaVuSans.ttf", 11)
    font_sans_12 = get_font("DejaVuSans.ttf", 12)
    font_sans_13 = get_font("DejaVuSans.ttf", 13)
    font_sans_bold_11 = get_font("DejaVuSans-Bold.ttf", 11)
    font_sans_bold_12 = get_font("DejaVuSans-Bold.ttf", 12)
    font_sans_bold_14 = get_font("DejaVuSans-Bold.ttf", 14)
    
    font_serif_title = get_font("DejaVuSerif-Bold.ttf", 46)
    font_serif_lede = get_font("DejaVuSerif.ttf", 13)

    # --- Top Bar ---
    draw.rectangle([0, 0, 1024, 26], fill=(26, 26, 26))
    draw.text((16, 6), "THE WORLD IN ONE DAY  |  MONDAY 7 DECEMBER 2026", fill=(253, 251, 247), font=font_sans_11)

    # --- Masthead ---
    draw.text((16, 32), "Monday 7 December 2026", fill=(26, 26, 26), font=font_serif_title)
    
    lede = "Global Briefing: Riyadh Aerial Strike, Venezuelan Political Crisis, and Barrow's Re-election in The Gambia"
    draw.text((16, 84), lede, fill=(85, 85, 85), font=font_serif_lede)
    draw.line([(16, 104), (1008, 104)], fill=(44, 44, 44), width=2)

    # --- Region Counters Row ---
    stats = [
        ("ASIA", "8"), ("MIDDLE EAST", "3"), ("EUROPE", "2"),
        ("AFRICA", "3"), ("AMERICAS", "3"), ("OCEANIA", "1"), ("GLOBAL", "1")
    ]
    bx = 16
    by = 112
    box_w = 136
    for reg, cnt in stats:
        color = REGION_COLORS.get(reg, (50, 50, 50))
        draw.rectangle([bx, by, bx + box_w, by + 24], fill=(240, 236, 228), outline=color, width=1)
        text_str = f"{reg}: {cnt}"
        draw.text((bx + 10, by + 5), text_str, fill=color, font=font_sans_bold_11)
        bx += box_w + 4

    draw.line([(16, 142), (1008, 142)], fill=(200, 200, 200), width=1)

    # --- 3 Big Story Cards Row ---
    big_stories = [
        ("MIDDLE EAST", "Houthi Drone Strikes Riyadh Skyscraper", "Saudi Arabia's capital hit by explosive drone; attack claimed by Iran-backed Houthis as regional tensions escalate sharply."),
        ("AMERICAS", "Venezuela Unrest After Convoy Attacked", "Acting president Delcy Rodriguez calls for end to political violence following attack on opposition leader Maria Corina Machado's convoy."),
        ("AFRICA", "Gambia's Barrow Wins Third Term", "Adama Barrow secures third presidential term after official results show him holding off six challengers in national vote.")
    ]

    card_w = 320
    card_h = 176
    cx = 16
    cy = 148
    for reg, title, desc in big_stories:
        color = REGION_COLORS.get(reg, (50, 50, 50))
        draw.rectangle([cx, cy, cx + card_w, cy + card_h], fill=(248, 246, 240), outline=(210, 205, 195), width=1)
        draw.rectangle([cx, cy, cx + card_w, cy + 22], fill=color)
        draw.text((cx + 8, cy + 5), reg, fill=(255, 255, 255), font=font_sans_bold_11)
        
        # Draw wrapped title
        words = title.split(' ')
        line = ''
        ty = cy + 28
        for w in words:
            test = line + (' ' if line else '') + w
            if font_sans_bold_14.getlength(test) > card_w - 16 and line:
                draw.text((cx + 8, ty), line, fill=(26, 26, 26), font=font_sans_bold_14)
                ty += 18
                line = w
            else:
                line = test
        if line:
            draw.text((cx + 8, ty), line, fill=(26, 26, 26), font=font_sans_bold_14)
            ty += 22

        # Draw wrapped description
        dwords = desc.split(' ')
        dline = ''
        dy = ty + 4
        for w in dwords:
            test = dline + (' ' if dline else '') + w
            if font_sans_12.getlength(test) > card_w - 16 and dline:
                draw.text((cx + 8, dy), dline, fill=(70, 70, 70), font=font_sans_12)
                dy += 16
                dline = w
            else:
                dline = test
        if dline:
            draw.text((cx + 8, dy), dline, fill=(70, 70, 70), font=font_sans_12)

        cx += card_w + 12

    draw.line([(16, 330), (1008, 330)], fill=(200, 200, 200), width=1)

    # --- 3x3 Grid of Medium Cards (9 items) ---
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

    grid_w = 320
    grid_h = 96
    gx_base = 16
    gy_base = 338

    for idx, (reg, title, desc) in enumerate(medium_stories):
        row = idx // 3
        col = idx % 3
        gx = gx_base + col * (grid_w + 12)
        gy = gy_base + row * (grid_h + 6)
        color = REGION_COLORS.get(reg, (50, 50, 50))

        draw.rectangle([gx, gy, gx + grid_w, gy + grid_h], fill=(248, 246, 240), outline=(210, 205, 195), width=1)
        
        # Region tag pill
        tag_w = int(font_sans_8.getlength(reg)) + 10
        draw.rectangle([gx + 8, gy + 6, gx + 8 + tag_w, gy + 18], fill=color)
        draw.text((gx + 13, gy + 7), reg, fill=(255, 255, 255), font=font_sans_8)

        # Title
        draw.text((gx + 8, gy + 22), title, fill=(26, 26, 26), font=font_sans_bold_11)

        # Description wrapped
        dwords = desc.split(' ')
        dline = ''
        dy = gy + 38
        for w in dwords:
            test = dline + (' ' if dline else '') + w
            if font_sans_10.getlength(test) > grid_w - 16 and dline:
                draw.text((gx + 8, dy), dline, fill=(80, 80, 80), font=font_sans_10)
                dy += 13
                dline = w
            else:
                dline = test
        if dline:
            draw.text((gx + 8, dy), dline, fill=(80, 80, 80), font=font_sans_10)

    draw.line([(16, 634), (1008, 634)], fill=(200, 200, 200), width=1)

    # --- Bottom Section: Map (Left) & Also On Monday List (Right) ---
    # Map container
    draw.rectangle([16, 642, 490, 960], fill=(248, 246, 240), outline=(210, 205, 195), width=1)
    draw.text((28, 652), "WHERE IT HAPPENED", fill=(26, 26, 26), font=font_sans_bold_12)
    draw.line([(28, 668), (478, 668)], fill=(180, 180, 180), width=1)

    map_x = 28
    map_y = 676
    map_w = 450
    map_h = 240
    draw.rectangle([map_x, map_y, map_x + map_w, map_y + map_h], fill=(235, 230, 220), outline=(200, 195, 185), width=1)

    # Dotted grid lines
    for lx in range(map_x + 30, map_x + map_w, 45):
        for ly in range(map_y + 20, map_y + map_h, 25):
            draw.point((lx, ly), fill=(190, 185, 175))

    # Simplified continents
    draw.rectangle([map_x + 50, map_y + 35, map_x + 110, map_y + 110], fill=(222, 215, 202)) # Americas
    draw.rectangle([map_x + 170, map_y + 30, map_x + 230, map_y + 130], fill=(222, 215, 202)) # Europe / Africa
    draw.rectangle([map_x + 240, map_y + 25, map_x + 380, map_y + 110], fill=(222, 215, 202)) # Asia
    draw.rectangle([map_x + 370, map_y + 130, map_x + 420, map_y + 180], fill=(222, 215, 202)) # Australia

    hotspots = [
        (map_x + 75, map_y + 60, "Washington DC", "right"),
        (map_x + 90, map_y + 135, "Caracas", "right"),
        (map_x + 195, map_y + 50, "Madrid", "left"),
        (map_x + 220, map_y + 140, "Abuja", "right"),
        (map_x + 215, map_y + 185, "Banjul", "left"),
        (map_x + 250, map_y + 65, "Riyadh", "right"),
        (map_x + 315, map_y + 70, "Beijing", "right"),
        (map_x + 380, map_y + 65, "Tokyo", "right"),
        (map_x + 340, map_y + 120, "Manila", "right"),
        (map_x + 325, map_y + 155, "Jakarta", "left")
    ]

    for hx, hy, city, side in hotspots:
        draw.ellipse([hx - 3, hy - 3, hx + 4, hy + 4], fill=(184, 91, 20))
        if side == "right":
            draw.text((hx + 6, hy - 5), city, fill=(40, 40, 40), font=font_sans_10)
        else:
            w_px = int(font_sans_10.getlength(city))
            draw.text((hx - 6 - w_px, hy - 5), city, fill=(40, 40, 40), font=font_sans_10)

    draw.text((28, 928), "Key datelines spanning 10 global cities on Dec 6-7, 2026.", fill=(90, 90, 90), font=font_sans_11)

    # --- Also On Monday List (Right) ---
    draw.rectangle([502, 642, 1008, 960], fill=(248, 246, 240), outline=(210, 205, 195), width=1)
    draw.text((518, 652), "ALSO ON MONDAY 7 DECEMBER 2026", fill=(26, 26, 26), font=font_sans_bold_12)
    draw.line([(518, 668), (992, 668)], fill=(180, 180, 180), width=1)

    also_items = [
        ("AFRICA", "Fighting near Uvira as DR Congo urges halt to M23 advance"),
        ("MIDDLE EAST", "Qatar urges Europe to work together on regional stability"),
        ("EUROPE", "Jennifer Hudson headlines Vatican Christmas concert before Pope Leo"),
        ("ASIA", "Prabowo plans to merge Indonesia's three state airlines"),
        ("ASIA", "Endangered rhino at centre of Indonesian political controversy"),
        ("OCEANIA", "Bondi terror attack anniversary marked in Australia"),
        ("AMERICAS", "Venezuela opposition convoy attacked during pilgrimage"),
        ("GLOBAL", "Fed meets this week amid inflation and home-sales reports"),
        ("ASIA", "Asean cooperation vital vs human trafficking, Remulla says")
    ]

    ay = 678
    for reg, text in also_items:
        color = REGION_COLORS.get(reg, (50, 50, 50))
        tag_w = int(font_sans_8.getlength(reg)) + 8
        draw.rectangle([518, ay, 518 + tag_w, ay + 14], fill=color)
        draw.text((522, ay + 1), reg, fill=(255, 255, 255), font=font_sans_8)
        
        # Draw item text truncated or fitted
        draw.text((584, ay + 1), text, fill=(40, 40, 40), font=font_sans_10)
        ay += 31

    draw.line([(16, 968), (1008, 968)], fill=(44, 44, 44), width=1)

    # --- Footer ---
    footer_1 = "DATE CHECK: every story on this page happened or was first reported on Sunday 6 or Monday 7 December 2026"
    footer_2 = "Sources: Reuters, AP, AFP, BBC, Al Jazeera, The Manila Times, GMA News, ABC, Euronews. Errors are not intentional."
    footer_3 = "Stories are attributed, not stated as facts. Numbers are approximate."

    draw.text((16, 976), footer_1, fill=(90, 90, 90), font=font_sans_10)
    draw.text((16, 990), footer_2, fill=(90, 90, 90), font=font_sans_10)
    draw.text((16, 1004), footer_3, fill=(90, 90, 90), font=font_sans_10)

    # Save PNG
    img.save(output_path, "PNG", optimize=True)

if __name__ == '__main__':
    out = os.environ.get('MAKEFUN_OUTPUT_DIR', '.')
    os.makedirs(out, exist_ok=True)
    out_path = os.path.join(out, 'entry.png')
    generate_image(out_path)
    print(f"Generated {out_path} successfully.")
