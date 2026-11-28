"""Gera a logo do IPD em cada paleta do brand.json, só trocando as cores.

O desenho vem de brand/logo-mascara.png, gerada por scripts/logo_desenho.py
(redesenho limpo da logo oficial brand/logo-original-og.png): o canal alfa é a forma e o canal R indica
onde a logo é "destaque" (azul claro no original) em vez de "principal" (branco).
Nada do desenho é refeito: só as duas cores mudam conforme o fundo.
"""
import json
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
MASK = ROOT / "brand" / "logo-mascara.png"


def hx(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)


def make(principal, destaque, out):
    m = np.asarray(Image.open(MASK).convert("RGBA")).astype(float)
    f = (m[..., 0] / 255.0)[..., None]
    rgb = hx(principal) * (1 - f) + hx(destaque) * f
    img = np.dstack([rgb, m[..., 3]]).astype("uint8")
    Image.fromarray(img, "RGBA").save(out)


if __name__ == "__main__":
    B = json.loads((ROOT / "brand" / "brand.json").read_text(encoding="utf-8"))
    for nome, p in B["paletas"].items():
        make(p["logo_principal"], p["logo_destaque"], ROOT / "brand" / f"logo-paleta-{nome}.png")
        print("logo", nome)
    make("#FFFFFF", "#5CDBF5", ROOT / "brand" / "logo-claro.png")   # logo clara, para fundo escuro
    make("#06111E", "#0A8FB0", ROOT / "brand" / "logo-escuro.png")  # logo escura, para fundo claro
