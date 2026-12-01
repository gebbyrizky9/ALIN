"""Potong model sheet karakter menjadi atlas 16x32 siap pakai untuk game.

Sumber: assets/player_model_sheet.jpg (model sheet dari Aseprite / AI art).
Output:
  - assets/player_atlas.png              (4 arah x 2 frame, 16x32 per frame)
  - game_wasm/src/player_sprite.bin      (RGBA mentah, di-embed ke WASM)

Pipeline: median filter 5x5 (buang noise JPEG) -> alpha key latar ungu ->
downscale box berbobot mask (warna tidak tercampur latar) -> siluet dibersihkan
(alpha 0/255, lubang kecil ditutup, bintik noise dibuang) -> petakan ke palet
12 warna karakter.

Mode lain:
  --from-atlas              pakai atlas 16x32 yang sudah diedit (apa adanya)
  --from-frames [DIR]       gabungkan player_atlas1..8.png dari DIR jadi atlas

Jalankan dari root repo:
    python tools/build_player_sprite.py

Butuh Pillow:  pip install pillow
"""

from __future__ import annotations

import argparse
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SRC = ROOT / "assets" / "player_model_sheet.jpg"
DEFAULT_ATLAS = ROOT / "assets" / "player_atlas.png"
DEFAULT_BIN = ROOT / "game_wasm" / "src" / "player_sprite.bin"

# Latar model sheet (ungu keabuan) dan ambang jarak warna untuk alpha key.
BG = np.array([74, 72, 94], dtype=np.int32)
KEY_THRESHOLD = 40

# Ukuran frame game (16x32 mengikuti tile 16px, karakter setinggi 2 tile).
FRAME_W, FRAME_H = 16, 32

# Palet karakter: outline, rambut, highlight rambut, kulit, bayangan kulit,
# kemeja, bayangan kemeja, celana, highlight celana, sepatu, sol, putih mata.
PALETTE = np.array(
    [
        (18, 18, 26),
        (38, 38, 50),
        (64, 64, 80),
        (225, 178, 158),
        (195, 140, 124),
        (242, 240, 246),
        (210, 208, 218),
        (42, 42, 54),
        (64, 64, 78),
        (228, 228, 236),
        (160, 160, 174),
        (255, 255, 255),
    ],
    dtype=np.int32,
)


def find_frames(img: Image.Image) -> list[tuple[int, int, int, int]]:
    """Deteksi 8 sprite (4 arah x 2 frame) di baris atas model sheet."""
    arr = np.asarray(img.convert("RGB")).astype(np.int32)
    mask = np.sqrt(((arr - BG) ** 2).sum(axis=2)) > KEY_THRESHOLD

    # Baris arah ada di kanan gambar, di bawah label "down/left/right/up".
    y0, y1, x0 = 85, 330, 620
    cols = mask[y0:y1, x0:].any(axis=0)
    groups: list[list[int]] = []
    start = None
    for i, filled in enumerate(cols):
        if filled and start is None:
            start = i
        elif not filled and start is not None:
            groups.append([start + x0, i + x0])
            start = None
    if start is not None:
        groups.append([start + x0, img.width])

    merged: list[list[int]] = []
    for group in groups:
        if merged and group[0] - merged[-1][1] <= 8:
            merged[-1][1] = group[1]
        else:
            merged.append(group)

    if len(merged) != 8:
        raise SystemExit(f"Harus menemukan 8 sprite, ketemu {len(merged)}: {merged}")

    boxes = []
    for gx0, gx1 in merged:
        rows = np.where(mask[y0:y1, gx0:gx1].any(axis=1))[0]
        boxes.append((gx0, int(rows.min()) + y0, gx1, int(rows.max()) + y0 + 1))
    return boxes


def to_palette(rgba: Image.Image) -> Image.Image:
    """Petakan setiap piksel ke warna terdekat di PALETTE (alpha dipertahankan)."""
    arr = np.asarray(rgba).astype(np.int32)
    rgb = arr[..., :3]
    alpha = arr[..., 3]
    distance = ((rgb[:, :, None, :] - PALETTE[None, None, :, :]) ** 2).sum(axis=3)
    mapped = PALETTE[distance.argmin(axis=2)].astype(np.uint8)
    return Image.fromarray(np.dstack([mapped, alpha.astype(np.uint8)]), "RGBA")


def resize_float(channel: np.ndarray, size: tuple[int, int]) -> np.ndarray:
    """Resize satu kanal float dengan box filter (dipakai untuk rata-rata berbobot)."""
    img = Image.fromarray(channel.astype(np.float32), "F")
    return np.asarray(img.resize(size, Image.BOX))


def components(mask: np.ndarray) -> list[list[tuple[int, int]]]:
    """Kelompokkan piksel True menjadi komponen terhubung 4-arah."""
    h, w = mask.shape
    seen = np.zeros_like(mask, dtype=bool)
    groups: list[list[tuple[int, int]]] = []
    for y in range(h):
        for x in range(w):
            if not mask[y, x] or seen[y, x]:
                continue
            queue = deque([(y, x)])
            seen[y, x] = True
            pixels = []
            while queue:
                cy, cx = queue.popleft()
                pixels.append((cy, cx))
                for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    ny, nx = cy + dy, cx + dx
                    if 0 <= ny < h and 0 <= nx < w and mask[ny, nx] and not seen[ny, nx]:
                        seen[ny, nx] = True
                        queue.append((ny, nx))
            groups.append(pixels)
    return groups


def clean_silhouette(alpha: np.ndarray, min_component: int = 6, max_hole: int = 6) -> np.ndarray:
    """Buat alpha biner: buang bintik kecil, isi lubang kecil di dalam siluet."""
    solid = alpha >= 128

    for pixels in components(solid):
        if len(pixels) < min_component:
            for y, x in pixels:
                solid[y, x] = False

    if not solid.any():
        return solid

    h, w = solid.shape
    outside = np.zeros_like(solid, dtype=bool)
    queue = deque()
    for x in range(w):
        for y in (0, h - 1):
            if not solid[y, x] and not outside[y, x]:
                outside[y, x] = True
                queue.append((y, x))
    for y in range(h):
        for x in (0, w - 1):
            if not solid[y, x] and not outside[y, x]:
                outside[y, x] = True
                queue.append((y, x))
    while queue:
        cy, cx = queue.popleft()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = cy + dy, cx + dx
            if 0 <= ny < h and 0 <= nx < w and not solid[ny, nx] and not outside[ny, nx]:
                outside[ny, nx] = True
                queue.append((ny, nx))

    for pixels in components(~solid & ~outside):
        if len(pixels) <= max_hole:
            for y, x in pixels:
                solid[y, x] = True
    return solid


def make_frames(img: Image.Image, boxes: list[tuple[int, int, int, int]]) -> Image.Image:
    frames = []
    for bx0, by0, bx1, by1 in boxes:
        crop = img.crop((bx0, by0, bx1, by1)).filter(ImageFilter.MedianFilter(5))
        arr = np.asarray(crop.convert("RGB")).astype(np.float32)
        mask = np.sqrt(((arr - BG) ** 2).sum(axis=2)) > KEY_THRESHOLD

        rows = np.where(mask.any(axis=1))[0]
        cols = np.where(mask.any(axis=0))[0]
        if rows.size == 0 or cols.size == 0:
            raise SystemExit("Ada frame kosong; cek crop model sheet.")
        arr = arr[rows.min() : rows.max() + 1, cols.min() : cols.max() + 1]
        mask = mask[rows.min() : rows.max() + 1, cols.min() : cols.max() + 1]

        h, w = mask.shape
        scale = min(FRAME_W / w, FRAME_H / h)
        size = (max(1, round(w * scale)), max(1, round(h * scale)))

        # Rata-rata warna hanya dari piksel karakter, supaya latar ungu tidak
        # ikut tercampur di tepi (penyebab sprite lama terlihat keruh).
        coverage = resize_float(mask.astype(np.float32), size)
        premultiplied = np.stack(
            [resize_float(arr[..., c] * mask, size) for c in range(3)], axis=-1
        )
        color = premultiplied / np.maximum(coverage[..., None], 1e-3)

        solid = clean_silhouette(coverage * 255.0)
        frame = np.dstack(
            [np.clip(color, 0, 255).astype(np.uint8), (solid.astype(np.uint8) * 255)]
        )
        sprite = Image.fromarray(frame, "RGBA")

        canvas = Image.new("RGBA", (FRAME_W, FRAME_H), (0, 0, 0, 0))
        canvas.alpha_composite(sprite, ((FRAME_W - size[0]) // 2, FRAME_H - size[1]))
        frames.append(to_palette(canvas))

    atlas = Image.new("RGBA", (FRAME_W * len(frames), FRAME_H), (0, 0, 0, 0))
    for i, frame in enumerate(frames):
        atlas.alpha_composite(frame, (i * FRAME_W, 0))
    return atlas


def frames_to_atlas(frames: list[Image.Image]) -> Image.Image:
    atlas = Image.new("RGBA", (FRAME_W * len(frames), FRAME_H), (0, 0, 0, 0))
    for i, frame in enumerate(frames):
        atlas.alpha_composite(frame.convert("RGBA"), (i * FRAME_W, 0))
    return atlas


def atlas_frames_bytes(atlas: Image.Image) -> bytes:
    """RGBA per frame (16x32, urut kiri ke kanan) untuk di-embed ke WASM.

    Penting: jangan pakai atlas.tobytes() langsung. Baris PNG selebar 128 px,
    sedangkan draw_sprite() di Rust membaca tiap frame dengan stride 16 px,
    jadi isi bin harus sudah per frame (bukan potongan baris atlas).
    """
    if atlas.height != FRAME_H or atlas.width % FRAME_W != 0:
        raise SystemExit(
            f"Atlas harus tinggi {FRAME_H}px dan lebar kelipatan {FRAME_W}px, "
            f"bukan {atlas.width}x{atlas.height}"
        )
    out = bytearray()
    for i in range(atlas.width // FRAME_W):
        frame = atlas.crop((i * FRAME_W, 0, (i + 1) * FRAME_W, FRAME_H))
        out += frame.tobytes()
    return bytes(out)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--src", type=Path, default=DEFAULT_SRC)
    parser.add_argument("--atlas", type=Path, default=DEFAULT_ATLAS)
    parser.add_argument("--bin", type=Path, default=DEFAULT_BIN)
    parser.add_argument(
        "--from-atlas",
        action="store_true",
        help="anggap --src sudah atlas 16x32 (mis. hasil editan Aseprite), tanpa crop/palet",
    )
    parser.add_argument(
        "--from-frames",
        nargs="?",
        const=DEFAULT_ATLAS.parent,
        type=Path,
        metavar="DIR",
        help="gabungkan player_atlas1..8.png dari DIR (default: assets) menjadi atlas",
    )
    parser.add_argument(
        "--frames",
        type=int,
        default=8,
        help="jumlah frame saat --from-frames (default: 8)",
    )
    parser.add_argument(
        "--split",
        nargs="?",
        const=DEFAULT_ATLAS.parent,
        type=Path,
        metavar="DIR",
        help="tulis ulang player_atlas1..N.png dari atlas ke DIR (default: assets)",
    )
    args = parser.parse_args()

    if args.from_atlas and args.from_frames:
        raise SystemExit("Pilih salah satu: --from-atlas atau --from-frames.")

    if args.from_frames is not None:
        frames = []
        for i in range(1, args.frames + 1):
            path = args.from_frames / f"player_atlas{i}.png"
            if not path.exists():
                raise SystemExit(f"Frame tidak ditemukan: {path}")
            frame = Image.open(path).convert("RGBA")
            if frame.size != (FRAME_W, FRAME_H):
                raise SystemExit(f"{path.name} harus {FRAME_W}x{FRAME_H}, bukan {frame.size}")
            frames.append(frame)
        atlas = frames_to_atlas(frames)
        args.atlas.parent.mkdir(parents=True, exist_ok=True)
        atlas.save(args.atlas)
        print(f"atlas : {args.atlas} ({len(frames)} frame dari {args.from_frames})")
    elif args.from_atlas:
        atlas = Image.open(args.src).convert("RGBA")
        if atlas.width % FRAME_W != 0 or atlas.height != FRAME_H:
            raise SystemExit(
                f"Atlas harus tinggi {FRAME_H}px dan lebar kelipatan {FRAME_W}px, "
                f"bukan {atlas.width}x{atlas.height}"
            )
        print(f"atlas : {args.src} ({atlas.width // FRAME_W} frame, dipakai apa adanya)")
    else:
        img = Image.open(args.src)
        atlas = make_frames(img, find_frames(img))
        args.atlas.parent.mkdir(parents=True, exist_ok=True)
        atlas.save(args.atlas)
        print(f"atlas : {args.atlas} ({atlas.width}x{atlas.height})")

    if args.split is not None:
        count = atlas.width // FRAME_W
        args.split.mkdir(parents=True, exist_ok=True)
        for i in range(count):
            piece = atlas.crop((i * FRAME_W, 0, (i + 1) * FRAME_W, FRAME_H))
            piece.save(args.split / f"player_atlas{i + 1}.png")
        print(f"frame : {count} file player_atlas1..{count}.png di {args.split}")

    data = atlas_frames_bytes(atlas)
    args.bin.write_bytes(data)
    print(f"raw   : {args.bin} ({len(data)} byte, {atlas.width // FRAME_W} frame)")


if __name__ == "__main__":
    main()
