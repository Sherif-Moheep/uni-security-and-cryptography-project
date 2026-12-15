import secrets
from pathlib import Path
from PIL import Image

# ==========================================
# PART 1: reading and saving the images
# ==========================================

def load_image(path):
    """Loads an image, converts it to grayscale, and thresholds it into a 2D binary grid (0 = White, 1 = Black)."""
    with Image.open(path) as img:
        gray = img.convert("L")
        w, h = gray.size
        pixels = gray.load()
        grid = []
        for y in range(h):
            row = []
            for x in range(w):
                row.append(1 if pixels[x, y] < 128 else 0)
            grid.append(row)
        return grid
    # Note the coordinate convention: Pillow's pixels[x, y] takes (column, row), whereas the returned grid[y][x] is indexed [row][column].

def save_image(grid, path):
    """Saves a 2D binary grid (0 = White, 1 = Black) as a grayscale image file."""
    h, w = len(grid), len(grid[0])
    img = Image.new("L", (w, h))
    pixels = img.load()
    for y in range(h):
        for x in range(w):
            pixels[x, y] = 0 if grid[y][x] == 1 else 255
    img.save(path)


# ==========================================
# PART 2: visual cryptography encoding and decoding implementation
# ==========================================

PATTERNS = (
    ((1, 0), (0, 1)),
    ((0, 1), (1, 0)),
)

def encrypt(secret_grid):
    """Splits a binary grid into two shares using (2, 2) visual cryptography."""
    h, w = len(secret_grid), len(secret_grid[0])
    s1 = [[0] * (w * 2) for _ in range(h * 2)]
    s2 = [[0] * (w * 2) for _ in range(h * 2)]

    for y in range(h):
        for x in range(w):
            pat = secrets.choice(PATTERNS)
            for r in (0, 1):
                for c in (0, 1):
                    s1[y * 2 + r][x * 2 + c] = pat[r][c]
                    if secret_grid[y][x] == 0:  # White -> same pattern
                        s2[y * 2 + r][x * 2 + c] = pat[r][c]
                    else:  # Black -> opposite pattern
                        s2[y * 2 + r][x * 2 + c] = 1 - pat[r][c]

    return s1, s2

def decrypt(share1, share2):
    """Superimposes two shares (black if either share is black) and collapses each 2x2 block back to 1 pixel."""
    if not share1 or not share1[0] or not share2 or not share2[0]:
        raise ValueError("Shares must be non-empty 2D grids.")
    if len(share1) != len(share2) or len(share1[0]) != len(share2[0]):
        raise ValueError("Share 1 and Share 2 must have the same dimensions.")
    if len(share1) % 2 != 0 or len(share1[0]) % 2 != 0:
        raise ValueError("Share dimensions must be even numbers.")

    orig_h = len(share1) // 2
    orig_w = len(share1[0]) // 2
    restored = []

    for y in range(orig_h):
        row = []
        for x in range(orig_w):
            black_count = 0
            for r in (0, 1):
                for c in (0, 1):
                    sub_y = y * 2 + r
                    sub_x = x * 2 + c
                    if share1[sub_y][sub_x] == 1 or share2[sub_y][sub_x] == 1:
                        black_count += 1
            row.append(1 if black_count == 4 else 0)
        restored.append(row)

    return restored


# ==========================================
# PART 3: main entry point
# ==========================================

BASE_DIR = Path(__file__).resolve().parent
IMAGES_DIR = BASE_DIR / "images"
OUTPUT_DIR = BASE_DIR / "output"


def run_failure_demo(image_path):
    """Generates misalignment, wrong-share, tampering, and invalid-dimension failure cases."""
    out_dir = OUTPUT_DIR / "failures"
    out_dir.mkdir(parents=True, exist_ok=True)

    print(f"\n--- Failure & Tampering Demo (using {image_path.name}) ---")

    secret = load_image(image_path)
    h, w = len(secret), len(secret[0])
    s1, s2 = encrypt(secret)
    h2, w2 = len(s2), len(s2[0])

    # 1. Misaligned share (shifted right by 2 pixels)
    misaligned_s2 = []
    for row in s2:
        shifted_row = [0] * w2
        for x in range(2, w2):
            shifted_row[x] = row[x - 2]
        misaligned_s2.append(shifted_row)
    save_image(decrypt(s1, misaligned_s2), out_dir / "misaligned.png")
    print("1. Misaligned share (shifted 2px)  -> saved misaligned.png")

    # 2. Wrong share (encrypt a separate blank image)
    blank_image = []
    for _ in range(h):
        blank_image.append([0] * w)
    wrong_s1, wrong_s2 = encrypt(blank_image)
    save_image(decrypt(s1, wrong_s2), out_dir / "wrong_share.png")
    print("2. Wrong share (unrelated image)   -> saved wrong_share.png")

    # 3. Tampered share (flip pixels in the bottom half of Share 2)
    tampered_s2 = []
    for row in s2:
        tampered_s2.append(row.copy())
    for y in range(h2 // 2, h2 - 20):
        for x in range(40, w2 - 40):
            tampered_s2[y][x] = 1 - tampered_s2[y][x]
    save_image(decrypt(s1, tampered_s2), out_dir / "tampered_share.png")
    print("3. Tampered share (flipped region) -> saved tampered_share.png")

    # 4. Invalid dimensions check (remove the last row of Share 2)
    smaller_s2 = s2.copy()
    smaller_s2.pop()
    print("4. Invalid dimensions (removed 1 row from Share 2):")
    try:
        decrypt(s1, smaller_s2)
    except ValueError as err:
        print(f"   -> Caught expected error: {err}")

    print(f"\nDone! All failure images saved to: {out_dir}")


if __name__ == "__main__":
    IMAGES_DIR.mkdir(exist_ok=True)
    available = sorted(p for p in IMAGES_DIR.iterdir() if p.is_file())
    demo_option = len(available) + 1

    print("Available images:")
    for i, img in enumerate(available, start=1):
        print(f"  {i}. {img.name}")
    print(f"  {demo_option}. Run failure & tampering demo")

    choice = input("Enter choice (or custom path) [1]: ").strip().strip('"') or "1"
    if choice.isdigit():
        num = int(choice)
        if num == demo_option:
            target = IMAGES_DIR / "secret_text.png"
            if not target.is_file():
                if not available:
                    raise SystemExit("No images found in images/.")
                target = available[0]
            run_failure_demo(target)
            raise SystemExit(0)
        if not (1 <= num <= len(available)):
            raise SystemExit(f"Invalid selection: {choice}")
        image_path = available[num - 1]
    else:
        image_path = Path(choice)

    if not image_path.is_file():
        raise SystemExit(f"Image not found: {image_path}")

    out_dir = OUTPUT_DIR / image_path.stem
    out_dir.mkdir(parents=True, exist_ok=True)

    secret_grid = load_image(image_path)
    s1, s2 = encrypt(secret_grid)
    save_image(s1, out_dir / "share1.png")
    save_image(s2, out_dir / "share2.png")

    loaded_s1 = load_image(out_dir / "share1.png")
    loaded_s2 = load_image(out_dir / "share2.png")
    decrypted = decrypt(loaded_s1, loaded_s2)
    save_image(decrypted, out_dir / "decrypted.png")

    print(f"Done! Saved outputs to {out_dir}")