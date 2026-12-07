"""PNG import / export helpers (needs Pillow; everything else in epl8fw works without it)."""
from .osd import argb_to_rgba


def _pil():
    try:
        from PIL import Image
        return Image
    except ImportError as e:                       # pragma: no cover
        raise SystemExit("Pillow is required for PNG import/export:  pip install pillow") from e


def indices_to_png(pixels, w, h, palette, path, raw=True):
    """raw=True: palette-mode PNG whose pixel values ARE the firmware indices (lossless round trip);
    raw=False: RGBA preview using `palette` (list of 256 AARRGGBB, may be None -> greyscale)."""
    Image = _pil()
    if raw:
        im = Image.frombytes("P", (w, h), bytes(pixels))
        rgba = [argb_to_rgba(v) for v in (palette or [0xFF000000 | (i * 0x010101) for i in range(256)])[:256]]
        im.putpalette([c for px in rgba for c in px[:3]])
        im.info["transparency"] = bytes(px[3] for px in rgba)
        im.save(path, transparency=im.info["transparency"])
    else:
        lut = [argb_to_rgba(v) for v in palette]
        im = Image.new("RGBA", (w, h))
        im.putdata([lut[v] for v in pixels])
        im.save(path)


def symbol_to_png(pixels, w, h, path, fg=(255, 255, 255)):
    Image = _pil()
    lv = {0: (0, 0, 0, 0), 3: fg + (255,), 2: fg + (170,), 1: fg + (85,)}
    im = Image.new("RGBA", (w, h))
    im.putdata([lv[v] for v in pixels])
    im.save(path)


def png_to_indices(path, w, h, palette=None, allowed=None, symbol=False):
    """-> bytes of w*h indices.
    * palette-mode PNG: pixel values are used as indices unchanged (what `epl8_inspect.py export` writes);
    * RGBA/RGB PNG: alpha < 128 -> index 0, otherwise nearest colour among the opaque entries of `palette`
      restricted to `allowed` indices (list of ints, optional).  symbol=True: 2-bit glyph levels from alpha/luma."""
    Image = _pil()
    im = Image.open(path)
    if im.size != (w, h):
        raise SystemExit("%s is %dx%d, the target bitmap is %dx%d" % (path, im.size[0], im.size[1], w, h))
    if im.mode == "P" and not symbol:
        return im.tobytes()
    im = im.convert("RGBA")
    px = list(im.getdata())
    if symbol:                                   # 0..3 levels from alpha (white glyph on transparent)
        return bytes(min(3, round(a / 85.0)) for (_r, _g, _b, a) in px)
    if palette is None:
        raise SystemExit("an RGBA PNG needs --palette N (or supply a palette-mode PNG of raw indices)")
    cand = []
    for i, v in enumerate(palette):
        if v == 0x01010101 or (allowed is not None and i not in allowed):
            continue
        r, g, b, a = argb_to_rgba(v)
        if i != 0 and a >= 128:
            cand.append((i, r, g, b))
    cache = {}
    out = bytearray()
    for (r, g, b, a) in px:
        if a < 128:
            out.append(0)
            continue
        key = (r, g, b)
        if key not in cache:
            cache[key] = min(cand, key=lambda c: (c[1] - r) ** 2 * 3 + (c[2] - g) ** 2 * 4 + (c[3] - b) ** 2 * 2)[0]
        out.append(cache[key])
    return bytes(out)


def ascii_preview(pixels, w, h, symbol=False):
    """tiny text rendering: '.' = index 0, then 0-9a-zA-Z by index (mod 62)"""
    chars = ".0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
    if symbol:
        chars = " .:#"
    rows = []
    for y in range(h):
        rows.append("".join(chars[pixels[y * w + x] % len(chars)] if not symbol else chars[pixels[y * w + x]] for x in range(w)))
    return "\n".join(rows)


def contact_sheet(items, path, cols=12, cell=(96, 80), bg=(60, 60, 60, 255)):
    """items: list of (label, RGBA PIL image)"""
    Image = _pil()
    from PIL import ImageDraw
    cw, ch = cell
    rows = max(1, (len(items) + cols - 1) // cols)
    sheet = Image.new("RGBA", (cols * cw, rows * ch), bg)
    d = ImageDraw.Draw(sheet)
    for k, (lab, im) in enumerate(items):
        x, y = (k % cols) * cw, (k // cols) * ch
        im = im.copy()
        im.thumbnail((cw - 2, ch - 12))
        sheet.alpha_composite(im, (x + 1, y + 11))
        d.text((x + 1, y), str(lab), fill=(255, 255, 0, 255))
    sheet.save(path)
