# Visual Cryptography

A clean Python implementation of **Naor & Shamir's (2, 2) Visual Secret Sharing** scheme.

---

## How the Algorithm Works

### 1. The Goal
Split a black-and-white secret image into **two separate share images (Share 1 & Share 2)** such that:
- **Share 1 alone** looks like pure random static.
- **Share 2 alone** looks like pure random static.
- When you print both shares on clear transparent sheets and **stack one directly on top of the other**, the hidden secret appears immediately to the human eye—no computer or key required.

### 2. Stacking Clear Sheets
When two transparent pixels overlap, black ink blocks light:
- Clear `□` + Clear `□` = **Clear `□`**
- Clear `□` + Black `■` = **Black `■`**
- Black `■` + Clear `□` = **Black `■`**
- Black `■` + Black `■` = **Black `■`**

*(If **either** share has black ink at a spot, the stacked result is black.)*

### 3. Expanding 1 Pixel into a 2×2 Block
Every single pixel in the secret image expands into a **2×2 block** (4 sub-pixels) in both shares—making each share **2× wider** and **2× taller** (**4× total area**).

Every 2×2 block always contains **2 black (`■`) and 2 white (`□`)** sub-pixels, chosen from two diagonal patterns:

```text
Pattern A:  ■ □        Pattern B:  □ ■
            □ ■                    ■ □
```

### 4. The 2 Encryption Rules
For each pixel in the secret image:
1. Use a cryptographically secure coin flip (`secrets.choice`) to pick **Pattern A** or **Pattern B** for **Share 1**.
2. Assign **Share 2** based on the secret pixel's color:

- **If the secret pixel is WHITE → give Share 2 the SAME pattern:**
  ```text
  Share 1:  ■ □     +     Share 2:  ■ □     =     Stacked:  ■ □   (2 black, 2 white = 50% GRAY)
            □ ■                     □ ■                     □ ■
  ```
  The black sub-pixels overlap each other, leaving half the block clear.

- **If the secret pixel is BLACK → give Share 2 the OPPOSITE pattern:**
  ```text
  Share 1:  ■ □     +     Share 2:  □ ■     =     Stacked:  ■ ■   (4 black = 100% SOLID BLACK)
            □ ■                     ■ □                     ■ ■
  ```
  Each share fills in the other's gaps, turning the whole 2×2 block solid black.

### 5. Why One Share Leaks Zero Information
If an attacker steals **Share 1** and sees `■ □ / □ ■` at a block:
- Could the original pixel be **White**? Yes (if Share 2 also has `■ □ / □ ■`).
- Could the original pixel be **Black**? Yes (if Share 2 has `□ ■ / ■ □`).

Because every 2×2 block in Share 1 is chosen with an independent 50/50 coin flip regardless of the secret color, **one share alone reveals nothing**.

### 6. Decryption
`decrypt(share1, share2)` simulates stacking the two sheets (`share1 == 1 or share2 == 1`) and collapses each 2×2 block back into 1 pixel:
- **4 black sub-pixels** → restored pixel is **Black (`1`)**
- **2 black sub-pixels** (50% gray checkerboard) → restored pixel is **White (`0`)**

---

## Project Structure

```text
codabase/
├── requirements.txt        # Python dependencies (Pillow)
├── visual_crypto.py        # Core encryption, decryption, failure demo & CLI
├── images/                 # Sample input images
│   ├── flowers.png         # Sample 1: Grayscale figure
│   ├── qr_code.png         # Sample 2: QR code ("Visual Cryptography")
│   └── secret_text.png     # Sample 3: Text banner ("TOP SECRET / PIN: 4921")
└── output/                 # Auto-created outputs grouped by image name
    ├── flowers/
    ├── qr_code/
    ├── secret_text/
    └── failures/
```

---

## Setup & Usage

1. **Create and activate a virtual environment:**

   **Windows (PowerShell):**
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

   **macOS / Linux:**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the interactive program:**
   ```bash
   python visual_crypto.py
   ```

   You will see a menu listing all images in `images/` plus the failure & tampering demo:
   ```text
   Available images:
     1. flowers.png
     2. qr_code.png
     3. secret_text.png
     4. Run failure & tampering demo
   Enter choice (or custom path) [1]:
   ```
   - Choose `1`, `2`, or `3` (or paste any image path) to generate `share1.png`, `share2.png`, and `decrypted.png` inside `output/<image_name>/`.
   - Choose `4` to run the failure cases on `secret_text.png` and save `misaligned.png`, `wrong_share.png`, and `tampered_share.png` inside `output/failures/`.

---

## Failure Cases & Trade-offs

Option `4` in the menu demonstrates what breaks **(2, 2) Visual Cryptography**:
1. **Misalignment (`misaligned.png`):** Shifting Share 2 by 2 share pixels (1 secret pixel) breaks block boundaries and turns the output into unreadable static.
2. **Wrong Share (`wrong_share.png`):** Stacking Share 1 with an unrelated share produces pure random noise.
3. **Share Tampering (`tampered_share.png`):** Basic visual cryptography provides confidentiality, **not** integrity/authentication—flipping bits in Share 2 alters the decrypted output without detection.
4. **Invalid Dimensions:** Mismatched or odd-sized shares are rejected by `decrypt()` with a `ValueError`.

---

## Team & Supervision
- **Course**: Security and Cryptography
- **Professor**: Dr. Gehad Taher
- **Teaching Assistant**: Mina Magdy
- **Team Members**:
  - Sherif Moheep Mahmoud
  - Mohamed Ahmed Mohamed Mohamed Mostafa
  - Mohamed Osama Mohamed Mohamed
  - Michael Karam Ghabrial