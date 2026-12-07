#!/usr/bin/env python3
"""Gera as artes do IPD a partir de posts/<pasta>/post.json.

Uso:
    python scripts/render.py posts/2026-11-30-exemplo        # um post
    python scripts/render.py --todos                          # todos os posts sem PNG
    python scripts/render.py --paletas                        # amostra de todas as paletas

Saída (dentro da pasta do post):
    slide-01.png, slide-02.png ...   imagens para Instagram/LinkedIn
    carrossel.pdf                    para o LinkedIn (post de documento), quando houver 2+ slides
    urls.txt                         links públicos (raw.githubusercontent) para colar no Buffer
"""
import base64, html, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BRAND = json.loads((ROOT / "brand" / "brand.json").read_text(encoding="utf-8"))
REPO_RAW = "https://raw.githubusercontent.com/AlbuquerqueLeandro/redessociais-ipd/main"


def font_face():
    css = ""
    for weight, name in [(400, "Regular"), (500, "Medium"), (700, "Bold")]:
        f = ROOT / "brand" / "fonts" / f"Poppins-{name}.ttf"
        if f.exists():
            b64 = base64.b64encode(f.read_bytes()).decode()
            css += f"@font-face{{font-family:Poppins;font-weight:{weight};src:url(data:font/ttf;base64,{b64}) format('truetype');}}\n"
    return css


def img_data(path):
    p = (ROOT / path) if not Path(path).is_absolute() else Path(path)
    if not p.exists():
        return None
    ext = p.suffix.lower().lstrip(".").replace("jpg", "jpeg")
    return f"data:image/{ext};base64,{base64.b64encode(p.read_bytes()).decode()}"


def rich(text, accent):
    """*palavra* vira destaque na cor de acento; quebras de linha viram <br>."""
    t = html.escape(text or "")
    t = re.sub(r"\*(.+?)\*", rf'<span style="color:{accent}">\1</span>', t)
    return t.replace("\n", "<br>")


def logo_html(pal, nome=None):
    # Logo só em texto, nas cores da paleta (brand/logo-paleta-<nome>.png, gerada por scripts/logo.py)
    logo = img_data(f"brand/logo-paleta-{nome}.png") if nome else None
    if not logo:
        logo = img_data(f"brand/logo-{pal.get('logo', 'claro')}.png")
    if logo:
        return f'<img class="logo" src="{logo}">'
    c = pal["titulo"]
    return (f'<div class="logotxt" style="color:{c}"><b>IPD</b><span style="border-left:2px solid {pal["destaque"]};'
            f'padding-left:14px;margin-left:14px">INSTITUTO PODER <span style="color:{pal["destaque"]}">&amp;</span> DIREÇÃO'
            f'<small>TREINAMENTO E DESENVOLVIMENTO</small></span></div>')


def slide_html(s, idx, total, w, h):
    pal = BRAND["paletas"][s.get("paleta", "marinho")]
    a = pal["destaque"]
    lay = s.get("layout", "capa")
    bg = f"linear-gradient(160deg,{pal['fundo']} 0%,{pal['fundo']} 55%,{pal['fundo2']} 100%)"
    overlay = ""
    if lay == "foto" or s.get("foto"):
        ph = img_data(s.get("foto", ""))
        if ph:
            # foto abaixo da faixa da logo (a logo fica sempre sobre a cor sólida da paleta)
            top = int(s.get("foto_topo", 150) * w / 1080)
            pos = s.get("foto_pos", "center 15%")
            f = pal["fundo"]
            # foto_altura (opcional): a foto ocupa só uma faixa e o texto fica abaixo, sobre a cor sólida
            alt = s.get("foto_altura")
            bot = f"bottom:{h - top - int(alt * w / 1080)}px;" if alt else ""
            grad = (f"linear-gradient(180deg,{f} 0%,{f}00 12%,{f}00 70%,{f} 100%)" if alt else
                    f"linear-gradient(180deg,{f} 0%,{f}00 14%,{f}22 38%,{f}d9 66%,{f}f5 100%)")
            overlay = (f'<div class="ph" style="top:{top}px;{bot}background:url({ph}) {pos}/cover no-repeat"></div>'
                       f'<div class="ov" style="top:{top}px;{bot}background:{grad}"></div>')
            bg = f
    kicker = f'<div class="kicker" style="color:{a}">{html.escape(s.get("kicker",""))}</div>' if s.get("kicker") else ""
    title = f'<h1 style="color:{pal["titulo"]}">{rich(s.get("titulo",""), a)}</h1>' if s.get("titulo") else ""
    sub = f'<p class="sub" style="color:{pal["texto"]}">{rich(s.get("subtitulo",""), a)}</p>' if s.get("subtitulo") else ""
    body = ""
    if lay == "lista":
        items = "".join(
            f'<li><span class="n" style="color:{a}">{i+1:02d}</span><span style="color:{pal["texto"]}">{rich(it, a)}</span></li>'
            for i, it in enumerate(s.get("itens", [])))
        body = f'<ul>{items}</ul>'
    elif lay == "texto":
        body = f'<p class="txt" style="color:{pal["texto"]}">{rich(s.get("texto",""), a)}</p>'
    elif lay == "citacao":
        body = (f'<div class="q" style="color:{a}">“</div><p class="quote" style="color:{pal["titulo"]}">{rich(s.get("texto",""), a)}</p>'
                f'<p class="autor" style="color:{pal["texto"]}">{html.escape(s.get("autor",""))}</p>')
    elif lay == "cta":
        body = (f'<div class="btn" style="background:{pal["titulo"] if s.get("paleta")=="ciano" else a};color:{"#FFFFFF" if s.get("paleta")=="ciano" else pal["fundo"]}">{html.escape(s.get("botao","Fale com o IPD"))}</div>'
                f'<p class="contato" style="color:{pal["texto"]}">{rich(s.get("contato",""), a)}</p>')
    elif lay == "numero":
        body = (f'<div class="big" style="color:{a}">{html.escape(s.get("numero",""))}</div>'
                f'<p class="destaque" style="color:{pal["titulo"]}">{rich(s.get("texto",""), a)}</p>'
                f'<p class="fonte" style="color:{pal["texto"]}">{html.escape(s.get("fonte",""))}</p>')
    counter = f'<div class="count" style="color:{pal["texto"]}">{idx}/{total}</div>' if total > 1 else ""
    swipe = (f'<div class="swipe" style="color:{a}">arraste →</div>' if (total > 1 and idx == 1) else "")
    sign = f'<div class="sign" style="color:{pal["texto"]}">{html.escape(BRAND["assinatura"]).upper()}</div>'
    valign = s.get("alinhamento", "center")
    scale = w / 1080
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
{FONTS}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:{w}px;height:{h}px;font-family:Poppins,sans-serif;overflow:hidden}}
.wrap{{position:relative;width:100%;height:100%;background:{bg};padding:{int(90*scale)}px {int(90*scale)}px;display:flex;flex-direction:column}}
.ph,.ov{{position:absolute;left:0;right:0;bottom:0}}
.top,.mid,.bot{{position:relative;z-index:2}}
.top{{display:flex;justify-content:space-between;align-items:center}}
.logo{{height:{int(70*scale)}px}}
.logotxt{{display:flex;align-items:center;font-size:{int(22*scale)}px;letter-spacing:2px;font-weight:500}}
.logotxt b{{font-size:{int(46*scale)}px;font-weight:700;letter-spacing:1px}}
.logotxt small{{display:block;font-size:{int(13*scale)}px;letter-spacing:3px;opacity:.75;margin-top:4px}}
.count{{font-size:{int(24*scale)}px;font-weight:500;opacity:.8}}
.mid{{flex:1;display:flex;flex-direction:column;justify-content:{valign};padding-top:{int(60*scale)}px;padding-bottom:{int(60*scale)}px}}
.kicker{{font-size:{int(26*scale)}px;font-weight:700;letter-spacing:6px;margin-bottom:{int(30*scale)}px;display:flex;align-items:center;gap:{int(18*scale)}px}}
.kicker::before{{content:'';display:block;width:{int(56*scale)}px;height:{int(5*scale)}px;background:currentColor;border-radius:3px}}
h1{{font-size:{int(s.get('tamanho',86)*scale)}px;line-height:1.12;font-weight:700;letter-spacing:-.5px}}
.sub{{font-size:{int(38*scale)}px;line-height:1.45;font-weight:500;margin-top:{int(36*scale)}px}}
.txt{{font-size:{int(41*scale)}px;line-height:1.5;font-weight:400;margin-top:{int(36*scale)}px}}
ul{{list-style:none;margin-top:{int(44*scale)}px}}
li{{display:flex;gap:{int(26*scale)}px;font-size:{int(42*scale)}px;line-height:1.35;margin-bottom:{int(40*scale)}px;font-weight:500}}
.n{{font-weight:700;min-width:{int(60*scale)}px}}
.q{{font-size:{int(200*scale)}px;line-height:.6;font-weight:700}}
.quote{{font-size:{int(52*scale)}px;line-height:1.3;font-weight:700;margin-top:{int(20*scale)}px}}
.autor{{font-size:{int(28*scale)}px;margin-top:{int(40*scale)}px;font-weight:500}}
.btn{{display:inline-block;align-self:flex-start;margin-top:{int(50*scale)}px;padding:{int(28*scale)}px {int(56*scale)}px;border-radius:{int(12*scale)}px;font-size:{int(36*scale)}px;font-weight:700}}
.contato{{font-size:{int(32*scale)}px;line-height:1.6;margin-top:{int(36*scale)}px}}
.big{{font-size:{int(230*scale)}px;font-weight:700;line-height:1}}
.fonte{{font-size:{int(32*scale)}px;line-height:1.45;margin-top:{int(34*scale)}px;opacity:.85}}
.destaque{{font-size:{int(64*scale)}px;line-height:1.18;font-weight:700;margin-top:{int(20*scale)}px;letter-spacing:-.5px}}
.bot{{display:flex;justify-content:space-between;align-items:flex-end}}
.sign{{font-size:{int(20*scale)}px;letter-spacing:4px;font-weight:500;opacity:.85}}
.swipe{{font-size:{int(24*scale)}px;font-weight:700;letter-spacing:2px}}
</style></head><body><div class="wrap">{overlay}
<div class="top">{logo_html(pal, s.get("paleta", "marinho"))}{counter}</div>
<div class="mid">{kicker}{title}{sub}{body}</div>
<div class="bot">{sign}{swipe}</div>
</div></body></html>"""


def render(folder: Path):
    from playwright.sync_api import sync_playwright
    spec = json.loads((folder / "post.json").read_text(encoding="utf-8"))
    w, h = BRAND["formatos"][spec.get("formato", "feed")]
    slides = spec["slides"]
    pngs = []
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome") if Path("/usr/bin/google-chrome").exists() else p.chromium.launch()
        pg = b.new_page(viewport={"width": w, "height": h})
        for i, s in enumerate(slides, 1):
            pg.set_content(slide_html(s, i, len(slides), w, h), wait_until="load")
            out = folder / f"slide-{i:02d}.png"
            pg.screenshot(path=str(out))
            pngs.append(out)
        b.close()
    if len(pngs) > 1:
        from PIL import Image
        ims = [Image.open(x).convert("RGB") for x in pngs]
        ims[0].save(folder / "carrossel.pdf", save_all=True, append_images=ims[1:], resolution=150)
    rel = folder.relative_to(ROOT).as_posix()
    lines = [f"{REPO_RAW}/{rel}/{x.name}" for x in pngs]
    if len(pngs) > 1:
        lines.append(f"{REPO_RAW}/{rel}/carrossel.pdf")
    (folder / "urls.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"ok  {rel}: {len(pngs)} slide(s)")


def amostra_paletas():
    folder = ROOT / "posts" / "_amostra-paletas"
    folder.mkdir(parents=True, exist_ok=True)
    slides = []
    for nome, pal in BRAND["paletas"].items():
        slides.append({"layout": "capa", "paleta": nome, "kicker": f"PALETA · {nome.upper()}",
                       "titulo": "Sua empresa *investe* em líderes ou espera que aprendam com os *erros*?",
                       "subtitulo": pal["descricao"], "tamanho": 64})
    (folder / "post.json").write_text(json.dumps({"titulo_interno": "Amostra das 6 paletas", "formato": "feed",
                                                  "slides": slides}, ensure_ascii=False, indent=2), encoding="utf-8")
    render(folder)


FONTS = font_face()

if __name__ == "__main__":
    args = sys.argv[1:]
    if not args:
        print(__doc__); sys.exit(1)
    if args[0] == "--paletas":
        amostra_paletas()
    elif args[0] == "--todos":
        for f in sorted((ROOT / "posts").glob("*/post.json")):
            if not (f.parent / "slide-01.png").exists():
                render(f.parent)
    else:
        for a in args:
            render(Path(a).resolve())
