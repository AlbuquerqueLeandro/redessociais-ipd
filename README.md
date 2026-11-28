# Redes sociais do IPD: artes e mídia para o Buffer

Este repositório guarda as artes e os arquivos dos posts do **IPD | Instituto Poder & Direção · Treinamento e Desenvolvimento** que serão agendados no Buffer: a página do IPD no LinkedIn e o Instagram @ipd_institutopoderedirecao.

O repositório é **público** porque o Buffer só aceita imagens por link público. Cada arte gerada aqui ganha um endereço fixo no formato:

```
https://raw.githubusercontent.com/AlbuquerqueLeandro/redessociais-ipd/main/posts/<pasta-do-post>/slide-01.png
```

> Não coloque aqui nada confidencial (propostas, dados de clientes, contatos). Só material que já vai ser publicado.

## Estrutura

```
brand/          identidade visual: cores, paletas, fontes Poppins e logo
  brand.json    as 6 paletas de fundo e os formatos
  fonts/        Poppins Regular, Medium e Bold
  logo-claro.png / logo-escuro.png   (opcional) usados no lugar do logo em texto
fotos/          fotos de palestras e bastidores usadas como fundo
posts/          uma pasta por post: AAAA-MM-DD-tema/
  post.json     o roteiro da arte (slides, paleta, textos)
  slide-01.png  artes geradas
  carrossel.pdf carrossel em PDF para o LinkedIn
  urls.txt      links públicos para colar no Buffer
calendario/     calendário editorial (semana a semana)
scripts/render.py  gera as artes a partir do post.json
```

## Variação de fundo (6 paletas)

Para o feed não ficar todo da mesma cor, cada slide escolhe uma paleta. A amostra fica em `posts/_amostra-paletas/`.

| Paleta | Fundo | Quando usar |
|---|---|---|
| `marinho` | #06111E | Padrão da marca: capas, frases fortes, ofertas |
| `claro` | #F3F6F9 | Quebrar a sequência escura; listas e dados |
| `petroleo` | #0B2E3C | Liderança e NR-1, de forma sóbria |
| `branco` | #FFFFFF | Citações e depoimentos |
| `grafite` | #1C2230 | Dados de mercado (RADAR IPD) |
| `ciano` | #5CDBF5 | Impacto: chamadas e perguntas (no máximo 1 a cada 6 posts) |

Rotação sugerida para o feed: **marinho → claro → petróleo → branco → marinho → grafite → ciano**.

## Layouts disponíveis

Os exemplos estão em `posts/_exemplo-layouts/`.

- `capa`: kicker (tema), título e subtítulo
- `texto`: título e parágrafo
- `lista`: título e itens numerados
- `numero`: número grande, texto e fonte (para dados)
- `citacao`: frase e autor (depoimentos)
- `cta`: chamada, botão e contato (agenda, WhatsApp)
- qualquer layout aceita `"foto": "fotos/arquivo.jpg"`, que vira fundo com sobreposição na cor da paleta

No texto, `*palavra*` sai na cor de destaque e `\n` quebra a linha. `"tamanho": 64` ajusta o tamanho do título.

## Exemplo de post.json

```json
{
  "titulo_interno": "Seg 30/11 · Carrossel liderança",
  "data": "2026-11-30",
  "formato": "feed",
  "canais": ["instagram", "linkedin"],
  "legenda_instagram": "texto da legenda...",
  "texto_linkedin": "texto do post...",
  "aprovado": false,
  "slides": [
    {"layout": "capa", "paleta": "marinho", "kicker": "LIDERANÇA", "titulo": "Seu líder *apaga incêndio* ou lidera?"},
    {"layout": "lista", "paleta": "claro", "titulo": "Os sinais", "itens": ["...", "..."]},
    {"layout": "cta", "paleta": "ciano", "titulo": "Vamos conversar?", "botao": "Agende 30 minutos", "contato": "Link na bio"}
  ]
}
```

Formatos: `feed` (1080×1350), `quadrado` (1080×1080), `story` (1080×1920) e `linkedin` (1200×1500).

## Fluxo

1. O conteúdo da semana é definido no documento **Estratégia de Redes Sociais do IPD**.
2. Para cada post, é criado `posts/AAAA-MM-DD-tema/post.json`, e o script gera as artes:
   `python scripts/render.py posts/AAAA-MM-DD-tema`
3. O Leandro aprova texto e imagem (`"aprovado": true`). **Nada vai para o Buffer sem aprovação.**
4. Depois do commit e push, os links de `urls.txt` entram no Buffer: imagens para o Instagram, imagens ou o PDF do carrossel para o LinkedIn.

Requisitos: Python 3, `playwright` e `Pillow` (`pip install playwright pillow && playwright install chromium`).
