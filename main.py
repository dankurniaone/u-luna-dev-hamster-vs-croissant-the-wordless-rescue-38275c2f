import math
import os
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)


def blend(x, y, color, alpha=1.0):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if alpha >= 1.0:
            px[i:i + 3] = bytes(color)
        else:
            for c in range(3):
                px[i + c] = int(px[i + c] * (1 - alpha) + color[c] * alpha)


def ellipse(cx, cy, rx, ry, color, alpha=1.0):
    for y in range(max(0, cy - ry), min(H, cy + ry + 1)):
        t = (y - cy) / ry
        span = int(rx * math.sqrt(max(0.0, 1 - t * t)))
        for x in range(max(0, cx - span), min(W, cx + span + 1)):
            blend(x, y, color, alpha)


def capsule(x1, y1, x2, y2, r, color, alpha=1.0):
    dx, dy = x2 - x1, y2 - y1
    length2 = dx * dx + dy * dy or 1
    for y in range(max(0, min(y1, y2) - r), min(H, max(y1, y2) + r + 1)):
        for x in range(max(0, min(x1, x2) - r), min(W, max(x1, x2) + r + 1)):
            t = max(0.0, min(1.0, ((x - x1) * dx + (y - y1) * dy) / length2))
            ddx, ddy = x - (x1 + t * dx), y - (y1 + t * dy)
            if ddx * ddx + ddy * ddy <= r * r:
                blend(x, y, color, alpha)


def curve(points, r, color, alpha=1.0):
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
        capsule(x1, y1, x2, y2, r, color, alpha)


def draw():
    for y in range(H):
        t = y / H
        color = (int(52 + 90 * t), int(70 + 60 * t), int(96 + 30 * t))
        px[y * W * 3:(y + 1) * W * 3] = bytes(color) * W
    ellipse(560, 420, 500, 380, (255, 196, 110), 0.18)
    # kitchen counter
    for y in range(790, H):
        px[y * W * 3:(y + 1) * W * 3] = bytes((146, 96, 62)) * W
    capsule(0, 792, 1024, 792, 8, (196, 140, 92))
    # crumb trail from the plate
    for cx, cy, r in ((905, 815, 16), (845, 835, 13), (790, 820, 11), (735, 845, 14), (680, 830, 10)):
        ellipse(cx, cy, r, r - 4, (232, 178, 105))
    # striped towel sled under the croissant
    for i, x in enumerate(range(430, 990, 56)):
        color = (214, 64, 64) if i % 2 == 0 else (250, 244, 230)
        capsule(x, 760, x + 90, 845, 30, color)
    capsule(430, 800, 985, 800, 12, (180, 50, 50), 0.5)
    # giant croissant: layered arcs
    ellipse(720, 585, 300, 215, (198, 118, 48))
    ellipse(720, 560, 285, 200, (226, 148, 64))
    for cx, cy, rx, ry in ((520, 610, 95, 130), (640, 545, 115, 160), (770, 540, 115, 160), (885, 615, 90, 125)):
        ellipse(cx, cy, rx, ry, (240, 172, 84))
        ellipse(cx - 25, cy - 45, rx - 45, ry - 60, (252, 204, 120), 0.8)
    for x in (575, 705, 830):
        curve([(x, 420), (x - 25, 560), (x, 700)], 13, (176, 98, 40), 0.75)
    # rope from hamster paws to towel
    capsule(360, 640, 470, 745, 11, (120, 84, 48))
    capsule(360, 665, 455, 775, 11, (150, 108, 62))
    # hamster leaning back, straining
    ellipse(265, 600, 175, 185, (240, 178, 96))
    ellipse(225, 545, 120, 125, (252, 204, 132), 0.75)
    ellipse(255, 700, 105, 95, (255, 240, 214))
    # ears
    ellipse(150, 445, 52, 52, (240, 178, 96))
    ellipse(150, 445, 28, 28, (255, 170, 170))
    ellipse(335, 430, 52, 52, (240, 178, 96))
    ellipse(335, 430, 28, 28, (255, 170, 170))
    # stuffed cheeks, squeezed eyes, gritted mouth
    ellipse(165, 610, 72, 58, (252, 214, 150))
    ellipse(360, 600, 66, 54, (252, 214, 150))
    curve([(185, 540), (225, 558), (260, 540)], 11, (60, 40, 30))
    curve([(300, 535), (335, 553), (365, 535)], 11, (60, 40, 30))
    ellipse(272, 590, 20, 14, (214, 110, 120))
    curve([(235, 650), (275, 638), (315, 652)], 10, (120, 64, 44))
    for x in range(248, 305, 14):
        capsule(x, 640, x, 656, 4, (255, 255, 255))
    # paws gripping rope, feet braced
    ellipse(375, 645, 42, 34, (252, 214, 150))
    ellipse(370, 680, 40, 32, (252, 214, 150))
    ellipse(150, 800, 70, 30, (240, 178, 96))
    ellipse(330, 815, 72, 30, (240, 178, 96))
    # sweat drops flying
    for cx, cy in ((105, 500), (420, 470), (455, 545)):
        ellipse(cx, cy, 15, 24, (170, 225, 250))
    # motion lines behind the hamster heels
    for y in (730, 775, 820):
        capsule(20, y, 105, y - 12, 8, (255, 240, 210), 0.65)
    # tipped plate at the far end
    ellipse(945, 760, 78, 30, (240, 246, 250))
    ellipse(945, 752, 55, 20, (200, 220, 235))


def png_bytes():
    raw = b''.join(b'\x00' + bytes(px[y * W * 3:(y + 1) * W * 3]) for y in range(H))

    def chunk(tag, data):
        return struct.pack('>I', len(data)) + tag + data + struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)

    ihdr = struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0)
    return b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr) + chunk(b'IDAT', zlib.compress(raw, 6)) + chunk(b'IEND', b'')


def main():
    draw()
    data = png_bytes()
    targets = []
    env_dir = os.environ.get('MAKEFUN_OUTPUT_DIR')
    if env_dir:
        targets.append(os.path.join(env_dir, 'entry.png'))
    targets.extend(['/output/entry.png', 'output/entry.png',
                    os.path.join(os.path.dirname(os.path.abspath(__file__)), 'entry.png')])
    for path in targets:
        try:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, 'wb') as fh:
                fh.write(data)
        except OSError:
            continue


if __name__ == '__main__':
    main()
