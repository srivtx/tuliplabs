# igzones.py stills.jpg out.jpg : draws Instagram's Reels UI zones (Meta safe zone: top 14%, bottom 35%, the right icon column) and a mock
# username/caption over every 540x960 tile of a stills.py sheet, so captions and key text can be checked against what the app covers.
import sys; from PIL import Image, ImageDraw, ImageFont
im = Image.open(sys.argv[1]).convert('RGBA'); W, H = im.size; tw, th = 540, 960; k = tw / 1080
ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
try: f = ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', 15)
except Exception: f = None
for ty in range(0, H, th):
    for tx in range(0, W, tw):
        d.rectangle([tx, ty, tx + tw, ty + 270 * k], fill=(255, 0, 0, 40))
        d.rectangle([tx, ty + 1250 * k, tx + tw, ty + th], fill=(255, 0, 0, 55))
        d.rectangle([tx + 960 * k, ty + 1000 * k, tx + tw, ty + 1650 * k], fill=(255, 0, 0, 70))
        d.text((tx + 30, ty + 1560 * k), "tuliplabshq · chitradept  Follow", fill=(255, 255, 255, 230), font=f)
        d.text((tx + 30, ty + 1620 * k), "The first money you ever trusted... more", fill=(255, 255, 255, 200), font=f)
Image.alpha_composite(im, ov).convert('RGB').save(sys.argv[2], quality=85)
