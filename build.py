#!/usr/bin/env python3
"""韓国レベルアップ: データ(data/*.json)からHTMLを作る。
使い方: python3 build.py  → index.html / features.html / <特集>.html / about.html を書き出す。
"""
import json, html, pathlib, re

ROOT = pathlib.Path(__file__).parent
SITE = "韓国レベルアップ"
TAGLINE = "韓国グルメ・市場ガイド"
LEVELS = {1: "ガイドブックの定番", 2: "日本語の記事が出始めた場所", 3: "日本語の情報がほとんどない場所"}

# 季節の特集
SEASONS = [
    ("winter", "冬", "12〜2月", (12, 1, 2)),
    ("spring", "春", "3〜5月", (3, 4, 5)),
    ("summer", "夏", "6〜8月", (6, 7, 8)),
    ("autumn", "秋", "9〜11月", (9, 10, 11)),
]
# まだ特集になっていない候補（季節のページに「準備中」として出す）
SEASON_PLAN = {
    "winter": ["パッチュク（冬至のあずきがゆ）", "プンオパン・ホットク"],
    "spring": ["チュクミ（いいだこ）", "ミナリ・サムギョプサル（せりと豚バラ）", "春の山菜のビビンバ", "トダリスックク（かれいとよもぎのスープ）", "モンゲ・ビビンバ（ほやのビビンバ）", "あさりのカルグクス"],
    "summer": ["ピンス（かき氷）", "ムルフェ（冷たい刺身スープ）"],
    "autumn": ["秋のわたりがに"],
}
SEASON_NOTE = {
    "summer": "サムゲタンは、ポンナル（복날）という夏の3日間に食べる習慣があります。毎年7〜8月にあり、その日は店に行列ができます。",
    "winter": "ぶりやかきなど、冬にしか出さない店が多い料理です。",
}


def season_order(today=None):
    """今の季節を先頭にした SEASONS の並び。"""
    import datetime
    m = (today or datetime.date.today()).month
    i = next(k for k, s in enumerate(SEASONS) if m in s[3])
    return SEASONS[i:] + SEASONS[:i]


def season_feats(feats, key):
    return [f for f in feats if key in f.get("season", [])]
e = html.escape


import hashlib
CSS_VER = hashlib.md5((ROOT / "style.css").read_bytes()).hexdigest()[:8]


def lv(n):
    return f'<span class="lv lv{n}">Lv.{n}</span>'


def shop_level(f, s):
    return s.get("level") or f.get("level")


def feat_levels(f):
    return sorted({shop_level(f, s) for s in f["shops"] if shop_level(f, s)})


def feat_badges(f):
    return "".join(lv(n) for n in feat_levels(f))


def legend():
    return '<div class="legend">' + "".join(f"<span>{lv(n)}{e(t)}</span>" for n, t in LEVELS.items()) + "</div>"


BASE_URL = "https://korea-levelup.com/"
PAGES = []  # サイトマップ用


def page(filename, title, desc, body, current="", search="", image=""):
    nav = [("features.html", "特集"), ("index.html#shops", "新着の店"), ("about.html", "このサイトについて")]
    cur = ' aria-current="page"'
    navhtml = "".join(f'<a href="{h}"{cur if h == current else ""}>{e(t)}</a>' for h, t in nav)
    meta_search = f'\n<meta name="claude:search" content="{e(search)}">' if search else ""
    doc = f"""<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>{meta_search}
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{BASE_URL}{'' if filename == 'index.html' else filename}">
<meta property="og:type" content="{'website' if filename == 'index.html' else 'article'}">
<meta property="og:site_name" content="{SITE}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{BASE_URL}{'' if filename == 'index.html' else filename}">
<meta property="og:image" content="{BASE_URL}{image or 'img/market.jpg'}">
<meta name="twitter:card" content="summary_large_image">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Zen+Kaku+Gothic+New:wght@400;500;700;900&display=swap">
<link rel="stylesheet" href="style.css?v={CSS_VER}">
<script nowprocket data-noptimize="1" data-cfasync="false" data-wpfc-render="false" seraph-accel-crit="1" data-no-defer="1" data-cmp-ab="2">
(function () {{
var script = document.createElement("script");
script.async = 1;
script.setAttribute("data-cmp-ab","2");
script.src = 'https://emrld.ltd/NjIwMjA0.js?t=620204';
document.head.appendChild(script);
}})();
</script>
</head>
<body>
<header class="site-header">
<div class="wrap">
<a class="logo" href="index.html">{SITE}<small>{TAGLINE}</small></a>
<nav class="nav" aria-label="メインメニュー">{navhtml}</nav>
</div>
</header>
<main>
{body}
</main>
<footer class="site-footer">
<div class="wrap">
<p>掲載情報は運営者が調べた内容です。価格や営業時間は変わることがあるので、来店前にご確認ください。<br>埋め込み動画は各投稿者のものです。当サイトは投稿者と提携関係にありません。<br>特集の写真はイメージです。掲載している店や市場で撮ったものとは限りません。<br>このサイトの一部のページは、広告（アフィリエイトのリンク）を含みます。広告のリンクには「PR」と表示しています。<br>スンドゥブ特集の写真：<a href="https://www.magnific.com" target="_blank" rel="noopener">Designed by Magnific</a></p>
<nav aria-label="フッターメニュー">
<a href="about.html">このサイトについて</a>
<a href="contact.html">お問い合わせ・掲載の修正・削除依頼</a>
<a href="privacy.html">プライバシーポリシー・免責事項</a>
</nav>
</div>
</footer>
</body>
</html>
"""
    PAGES.append(filename)
    (ROOT / filename).write_text(doc, encoding="utf-8")


def load_features():
    feats = [json.loads(p.read_text(encoding="utf-8")) for p in sorted((ROOT / "data").glob("*.json"))]
    return sorted(feats, key=lambda f: f["order"])


def img(f, w):
    u = f.get("image", "")
    return f"{u}?w={w}&q=70&fm=jpg&fit=crop" if u.startswith("http") else u


def photo_style(f, w=1600):
    pos = f";--photo-pos:{f['image_pos']}" if f.get("image_pos") else ""
    return f' style="--photo:url({img(f, w)}){pos}"' if f.get("image") else ""


def market_hub(feats):
    ms = [f for f in feats if f["kind"] == "market"]
    if not ms:
        return None
    first = next((m for m in ms if m.get("image")), ms[0])
    return {
        "hub": True, "slug": "markets", "kind": "market", "order": max(m["order"] for m in ms),
        "area": "ソウル・釜山 ・ 市場", "title": "市場特集",
        "summary": f"ソウルと釜山の地元の市場を、市場ごとのページで案内します。いまは{len(ms)}か所。中の店を一軒ずつ、見つけ方と一緒に紹介します。",
        "meta": f"市場 {len(ms)}か所 ・ 掲載店 {sum(len(m['shops']) for m in ms)}軒",
        "checked": max(m["checked"] for m in ms),
        "shops": [{**x, "level": m["level"]} for m in ms for x in m["shops"]],
        "image": first.get("image"), "markets": ms,
    }


def top_features(feats):
    hub = market_hub(feats)
    rest = [f for f in feats if f["kind"] != "market"]
    return sorted(([hub] if hub else []) + rest, key=lambda f: f["order"])


def build_markets(feats, soon):
    hub = market_hub(feats)
    if not hub:
        return
    ms = sorted(hub["markets"], key=lambda m: m["order"], reverse=True)
    wait = [x for x in soon if x["kind"] == "market"]
    rows = "".join(f"""<tr><th scope="row"><a href="#m-{m['slug']}">{e(m['title'])}</a></th><td>{e(m['area'].replace(' ・ ', ' '))}</td><td>{e(m.get('station', ''))}</td><td>{e(m.get('known_for', ''))}</td><td>{lv(m['level'])}</td><td>{len(m['shops'])}軒</td></tr>""" for m in ms)
    tiles = ""
    for city in ("ソウル", "釜山"):
        cm = [m for m in ms if m["area"].startswith(city)]
        if not cm:
            continue
        t = "".join(
            f'<a class="entry" href="#m-{m["slug"]}"{photo_style(m, 800) if m.get("image") else ""}><span class="entry-title">{e(m["title"])}</span><span class="entry-text">{e(m.get("known_for", "").split("、")[0])}など ・ {len(m["shops"])}軒</span></a>'
            for m in cm)
        tiles += f'<div class="stack" style="gap:12px"><h3 class="group-label">{city}の市場（{len(cm)}）</h3><div class="entries markets">{t}</div></div>'
    blocks = ""
    for i, m in enumerate(ms):
        photo = f'<div class="area-photo"{photo_style(m, 1600)}><span>写真：{e(m["image_credit"])} / {e(m.get("image_source", ""))}</span></div>' if m.get("image") else ""
        vc = "".join(vcard(m, sh) for sh in m["shops"])
        blocks += f"""<section class="band{' wash' if i % 2 == 0 else ''}" id="m-{m['slug']}">
<div class="wrap stack">
<article class="market-block">
{photo}
<div class="market-head">
<div class="stack" style="gap:8px">
<div class="vtags"><span class="tag">{e(m['area'])}</span>{lv(m['level'])}</div>
<h2>{e(m['title'])}</h2>
<p class="market-meta">最寄り駅：{e(m.get('station', ''))}　／　名物：{e(m.get('known_for', ''))}</p>
<p class="market-sum">{e(m['summary'])}</p>
</div>
<a class="button" href="{m['slug']}.html">{e(m['title'])}のページへ →</a>
</div>
</article>
<h3 class="group-label">市場の中の店 ・ {len(m['shops'])}軒</h3>
<div class="vcards">{vc}</div>
<a class="text-link" href="{m['slug']}.html">{e(m['title'])}の行き方と、店ごとのくわしい案内を見る →</a>
</div>
</section>"""
    wait_sec = f"""<section class="band">
<div class="wrap stack">
<div class="section-head"><h2>準備中の市場</h2></div>
<div class="cards">{"".join(soon_card(x) for x in wait)}</div>
</div>
</section>""" if wait else ""
    body = f"""<section class="band wash tight photo-band"{photo_style(hub)}>
<div class="wrap stack" style="gap:16px">
<p class="crumbs"><a href="index.html">トップ</a> ／ <a href="features.html">特集</a> ／ 市場特集</p>
<div class="badges">{feat_badges(hub)}</div>
<h1 class="page-title">市場特集</h1>
<p class="lead">ソウルにも釜山にも、観光客がほとんど来ない地元の市場がたくさんあります。このページで、市場ごとに中の店と動画をまとめて見られます。韓国のYouTuberの動画に登場する店を中心に選んでいます。</p>
{legend()}
</div>
</section>
<section class="band">
<div class="wrap stack">
<div class="section-head"><h2>市場を選ぶ</h2><p>市場を選ぶと、このページの中のその市場の所へ移動します。</p></div>
{tiles}
</div>
</section>
<section class="band wash">
<div class="wrap stack">
<div class="section-head"><h2>市場を比べる</h2><p>場所と名物から、行く市場を選べます。</p></div>
<div class="table-scroll"><table class="compare">
<thead><tr><th>市場</th><th>エリア</th><th>最寄り駅</th><th>名物</th><th>レベル</th><th>掲載店</th></tr></thead>
<tbody>{rows}</tbody>
</table></div>
</div>
</section>
{blocks}
{wait_sec}"""
    page("markets.html", f"市場特集｜{SITE}", "ソウルと釜山の地元の市場を、市場ごとのページで案内する特集。場所・最寄り駅・名物・レベルで比べられます。", body, current="features.html")


def feature_card(f):
    return f"""<a class="card" href="{f['slug']}.html" data-kind="{f['kind']}" data-lv="{' '.join(str(n) for n in feat_levels(f))}">
{f'<span class="thumb"{photo_style(f, 800)}></span>' if f.get("image") else ""}
<div class="badges">{feat_badges(f)}</div>
<span class="label">{e(f['area'])}</span>
<span class="title">{e(f['title'])}</span>
<span class="meta">{e(f['meta']) if f.get('meta') else f"掲載店 {len(f['shops'])}軒 ・ 確認日 {e(f['checked'])}"}</span>
<span class="more">{'市場を見る' if f['kind'] == 'market' and not f.get('hub') else '特集を読む'} →</span>
</a>"""


def soon_card(s):
    badge = lv(s["level"]) if s.get("level") else '<span class="tag">準備中</span>'
    lvattr = f' data-lv="{s["level"]}"' if s.get("level") else ""
    return f"""<div class="card soon" data-kind="{s['kind']}"{lvattr}>
{badge}
<span class="label">{e(s['area'])}</span>
<span class="title">{e(s['title'])}</span>
<span class="meta">準備中</span>
</div>"""


NEW_MAX = 4
# トップの「定番の特集」に出す順番（写真のある特集から選ぶ。アクセスを見て入れ替える）
STAPLES = ["tteokbokki", "samgyeopsal", "chicken", "gukbap", "naengmyeon", "bunsik", "gopchang", "dwaeji-galbi"]
NEW_PER_FEATURE = 2


def shop_card(f, s):
    return f"""<a class="card" href="shop-{s['id']}.html" data-lv="{shop_level(f, s) or ''}">
<span class="tag">{e(s['genre'])}</span>
<span class="title">{e(s['name'])}</span>
<span class="meta">{e(s['headline'])}</span>
<span class="meta">{e(f['title'])} ・ {e(f['area'])}</span>
</a>"""


def build_shops(feats):
    total = sum(len(f["shops"]) for f in feats)
    secs = ""
    for f in feats:
        cards = "".join(shop_card(f, s) for s in f["shops"])
        secs += f"""<section class="band">
<div class="wrap stack">
<div class="section-head"><h2><a href="{f['slug']}.html">{e(f['title'])}</a></h2><p>{len(f['shops'])}軒</p></div>
<div class="cards">{cards}</div>
</div>
</section>"""
    body = f"""<section class="band wash tight">
<div class="wrap stack" style="gap:16px">
<p class="crumbs"><a href="index.html">トップ</a> ／ すべての店</p>
<h1>すべての店</h1>
<p class="lead">掲載している{total}軒を、特集ごとに並べています。レベルで絞りこめます。</p>
<div class="filters" id="lvfilter"><button type="button" aria-pressed="true" data-lv="">すべて</button>{"".join(f'<button type="button" aria-pressed="false" data-lv="{n}">Lv.{n} {e(LEVELS[n])}</button>' for n in LEVELS)}</div>
</div>
</section>
{secs}
<script>
(function(){{
var bs=[].slice.call(document.querySelectorAll('#lvfilter button'));
function apply(v){{
bs.forEach(function(b){{b.setAttribute('aria-pressed',b.dataset.lv===v?'true':'false');}});
[].forEach.call(document.querySelectorAll('section.band'),function(sec){{
var cs=sec.querySelectorAll('.card[data-lv]');if(!cs.length)return;var any=false;
[].forEach.call(cs,function(c){{var ok=!v||c.dataset.lv===v;c.hidden=!ok;if(ok)any=true;}});
sec.hidden=!any;}});
}}
bs.forEach(function(b){{b.addEventListener('click',function(){{history.replaceState(null,'',b.dataset.lv?'#lv'+b.dataset.lv:location.pathname);apply(b.dataset.lv);}});}});
var m=location.hash.match(/^#lv([123])$/);if(m)apply(m[1]);
}})();
</script>"""
    page("shops.html", f"すべての店｜{SITE}", f"韓国レベルアップに掲載している{total}軒の一覧。特集ごとに店を探せます。", body)


def hero_slider(feats):
    order = sorted(feats, key=lambda f: f["order"], reverse=True)
    n = len(order)
    slides = "".join(f"""<a class="hero-card" href="{f['slug']}.html" aria-label="{e(f['title'])}（{i}／{n}）">
<div class="badges"><span class="tag dark-tag">いまの特集</span>{feat_badges(f)}</div>
<span class="title">{e(f['title'])}</span>
<span class="desc">{e(f['summary'])}</span>
<span class="more">特集を読む →</span>
</a>""" for i, f in enumerate(order, 1))
    dots = "".join(f'<button type="button" class="hero-dot" aria-label="{e(f["title"])}を表示"></button>' for f in order)
    return f"""<div class="hero-slider">
<div class="hero-track" tabindex="0" aria-label="特集のスライド">{slides}</div>
<div class="hero-nav"><div class="hero-dots">{dots}</div>
</div>
</div>
<script>
(function(){{
var t=document.querySelector('.hero-track');if(!t)return;
var dots=[].slice.call(document.querySelectorAll('.hero-dot')),n=dots.length,stop=false;
function cur(){{return Math.round(t.scrollLeft/t.clientWidth);}}
function go(i){{i=(i+n)%n;t.scrollTo({{left:i*t.clientWidth,behavior:'smooth'}});}}
function mark(){{var c=cur();dots.forEach(function(d,i){{d.classList.toggle('on',i===c);}});}}
dots.forEach(function(d,i){{d.addEventListener('click',function(){{stop=true;go(i);}});}});
[].forEach.call(document.querySelectorAll('.hero-arrow'),function(b){{b.addEventListener('click',function(){{stop=true;go(cur()+Number(b.dataset.dir));}});}});
t.addEventListener('scroll',mark,{{passive:true}});
['pointerdown','touchstart','focusin','mouseenter'].forEach(function(ev){{t.addEventListener(ev,function(){{stop=true;}},{{passive:true}});}});
mark();
if(!window.matchMedia('(prefers-reduced-motion: reduce)').matches){{setInterval(function(){{if(!stop&&!document.hidden)go(cur()+1);}},5000);}}
}})();
</script>"""


def build_index(feats, soon):
    top = feats[0]
    # 新着の店：追加日の新しい順に6軒、1つの特集から最大2軒
    allshops = [(s.get("added", ""), f, s) for f in feats for s in f["shops"]]
    allshops.sort(key=lambda x: x[0], reverse=True)
    shops, per = [], {}
    for _, f, s in allshops:
        if per.get(f["slug"], 0) >= NEW_PER_FEATURE:
            continue
        per[f["slug"]] = per.get(f["slug"], 0) + 1
        shops.append(shop_card(f, s))
        if len(shops) >= NEW_MAX:
            break
    hero_f = market_hub(feats)
    by = {f["slug"]: f for f in feats}
    now = season_order()[0]
    now_feats = season_feats(feats, now[0])
    staples = [by[s] for s in STAPLES if s in by]
    # 一番上のカード：今の季節 → 屋台 → 市場 → 定番、の順で8つまで
    slides = []
    for f in now_feats + [by.get("pojangmacha"), hero_f] + staples:
        if f and f not in slides:
            slides.append(f)
    slides = slides[:8]
    dishes = [f for f in feats if f["kind"] != "market"]
    markets = [f for f in feats if f["kind"] == "market"]
    season_img = next((f["image"] for f in now_feats if f.get("image")), "img/tteok.jpg")
    def entry(href, image, title, text):
        return f'''<a class="entry" href="{href}" style="--photo:url({image})"><span class="entry-title">{title}</span><span class="entry-text">{text}</span></a>'''
    entries = (
        entry("markets.html", "img/market.jpg", "市場を歩く", f"ソウルと釜山の{len(markets)}か所")
        + entry("pojangmacha.html", "img/pojangmacha.jpg", "屋台で飲む", f"ポジャンマチャ {len(by['pojangmacha']['shops'])}か所")
        + entry("features.html", "img/samgyeopsal.jpg", "料理で選ぶ", f"{len(dishes)}の特集")
        + entry("seasons.html", season_img, "季節で選ぶ", f"いまは{now[1]}の特集 {len(now_feats)}つ")
        + entry("hotels.html", HOTEL_CARD_IMAGE, "泊まる場所で選ぶ", f"ソウルと釜山の{len(HOTEL_AREAS)}エリア")
        + entry("drinks.html", "img/drinks-cheers.jpg", "お酒で選ぶ", "焼酎、マッコリ、ビールに合う料理と店")
    )
    lvcount = {n: sum(1 for f in feats for s in f["shops"] if shop_level(f, s) == n) for n in LEVELS}
    lvnote = {1: "はじめての人も行きやすい店。", 2: "日本語の記事はあるが、まだ少ない店。", 3: "韓国語の情報と動画が頼りの店。"}
    lvboxes = "".join(f'''<a class="lvbox" href="shops.html#lv{n}">{lv(n)}<span class="title">{e(LEVELS[n])}</span><span class="meta">{lvnote[n]}</span><span class="more">{lvcount[n]}軒を見る →</span></a>''' for n in LEVELS)
    total = sum(len(f["shops"]) for f in feats)
    season_now = ""
    if now_feats:
        season_now = f"""<section class="band wash" id="season">
<div class="wrap stack">
<div class="section-head">
<h2>いまの季節：{now[1]}の特集</h2>
<p>{now[2]}に食べたいものを集めました。季節が変わると、ここも入れ替わります。</p>
</div>
<div class="cards">{"".join(feature_card(f) for f in now_feats)}</div>
<a class="text-link" href="seasons.html">季節ごとの特集を見る →</a>
</div>
</section>"""
    rcount = {k: 0 for k, *_ in REGIONS}
    rfeat = {k: set() for k, *_ in REGIONS}
    for f in feats:
        for sh in f["shops"]:
            k, _c = region_of(sh, f)
            rcount[k] += 1
            rfeat[k].add(f["slug"])
    rtiles = "".join(
        f'<a class="entry" href="regions.html#{k}" style="--photo:url({img})"><span class="entry-title">{e(n)}</span><span class="entry-text">{rcount[k]}軒 ・ {len(rfeat[k])}の特集</span></a>'
        for k, n, w, img, b, a in REGIONS)
    region_sec = f"""<section class="band" id="region">
<div class="wrap stack">
<div class="section-head">
<h2>地域の特集</h2>
<p>旅行の行き先から選べます。ソウル以外の街の店も、少しずつ増やしています。</p>
</div>
<div class="entries regions">{rtiles}</div>
<a class="text-link" href="regions.html">地域ごとの特集を見る →</a>
</div>
</section>"""
    body = f"""<section class="band wash hero photo-band"{photo_style(hero_f) if hero_f else ""}>
<div class="wrap">
<div class="hero-text">
<p class="eyebrow">韓国グルメ上級編 ・ 2回目からの食べ歩き</p>
<h1>観光客から現地人に<br>レベルアップな件。</h1>
<p class="lead">市場の中の一軒、地元で通われる冷麺屋、町の食堂。ガイドブックの先にある店を、テーマごとの特集で、見つけ方から注文のしかたまで案内します。人気YouTuberの動画に登場した店には、参考動画も添えています。</p>
</div>
{hero_slider(slides)}
</div>
</section>

<section class="band" id="find">
<div class="wrap stack">
<div class="section-head">
<h2>目的から探す</h2>
<p>{len(feats)}の特集、{total}軒を載せています。</p>
</div>
<div class="entries">{entries}</div>
<a class="planner-cta" href="planner.html"><span><strong>韓国で、何食べる？</strong><span>泊まる場所と食べたいものを選ぶだけ。あなたに合う店をおすすめします。</span></span><span class="button">選んでみる →</span></a>
</div>
</section>

{season_now}
{region_sec}
<section class="band dark" id="features">
<div class="wrap stack">
<div class="section-head">
<h2>定番の特集</h2>
<p>よく知られた料理の特集です。韓国のYouTuberの動画に登場する店を、条件で比べられます。</p>
</div>
<div class="cards">{"".join(feature_card(f) for f in staples)}</div>
<a class="text-link" href="features.html">すべての特集を見る →</a>
</div>
</section>

<section class="band" id="levels">
<div class="wrap stack">
<div class="section-head">
<h2>レベルで選ぶ</h2>
<p>レベルは、日本語の情報の少なさです。数字が上がるほど、現地の人しか知らない店に近づきます。</p>
</div>
<div class="lvboxes">{lvboxes}</div>
</div>
</section>

<section class="band wash" id="shops">
<div class="wrap stack">
<div class="section-head">
<h2>新着の店</h2>
<p>最近追加した{NEW_MAX}軒です。</p>
</div>
<div class="cards">{''.join(shops)}</div>
<a class="text-link" href="shops.html">すべての店を見る →</a>
</div>
</section>

<section class="band" id="prep">
<div class="wrap stack">
<div class="section-head">
<h2>旅の準備</h2>
<p>店を探して歩くために、先に用意しておきたいものです。</p>
</div>
<div class="lvboxes">
<a class="lvbox" href="packing.html"><span class="tag">持ち物</span><span class="title">韓国旅行の持ち物</span><span class="meta">キャリーケースの大きさ、変換プラグ、持ち帰れない食品の注意。</span><span class="more">読む →</span></a>
<a class="lvbox" href="esim.html"><span class="tag">通信</span><span class="title">韓国のeSIMの選び方</span><span class="meta">データ専用か番号付きか、容量と日数の選び方、使うときの流れ。</span><span class="more">読む →</span></a>
<a class="lvbox" href="arex.html"><span class="tag">空港から</span><span class="title">仁川空港からソウルへの行き方</span><span class="meta">空港鉄道の直通列車と一般列車の違い、泊まる場所での選び方。</span><span class="more">読む →</span></a>
<a class="lvbox" href="tmoney.html"><span class="tag">交通</span><span class="title">交通カード「T-money」の準備</span><span class="meta">買える場所、チャージのしかた、地下鉄とバスでの使い方。</span><span class="more">読む →</span></a>
</div>
</div>
</section>

<section class="band wash" id="how">
<div class="wrap stack">
<div class="section-head">
<h2>このサイトの調べ方</h2>
<p>掲載店は、現地では確かめていません。そのかわり、次の3つを決めています。</p>
</div>
<div class="hows">
<div class="how"><span class="how-n">1</span><span class="title">動画に登場する店が中心</span><span class="meta">韓国のYouTuberが実際に食べに行った店を中心に載せています。広告と書かれた動画や、テレビ番組の切り抜きは使いません。</span></div>
<div class="how"><span class="how-n">2</span><span class="title">地図アプリで照合</span><span class="meta">韓国の地図アプリで店の場所、営業時間、値段を確かめます。見つからない店と、評価が3.0点より低い店は載せません。</span></div>
<div class="how"><span class="how-n">3</span><span class="title">分からないことは書く</span><span class="meta">確かめられなかった値段や時間は「未確認」と書きます。行く前に、最新の営業状況を確かめてください。</span></div>
</div>
<a class="text-link" href="about.html">くわしい方針を読む →</a>
</div>
</section>"""
    page(
        "index.html",
        f"{SITE}｜地元民が通う韓国グルメ・市場ガイド",
        "韓国旅行2回目からの食べ歩きガイド。市場の中の一軒や地元で通われる店を、見つけ方・メニュー・営業時間と一緒に特集で紹介します。",
        body,
        search="韓国レベルアップは、韓国旅行に慣れた人向けの日本語グルメガイドのサイトです。市場ごと・料理ごとの特集から店を選び、見つけ方、メニューと価格、営業時間、その店が登場する動画を確認できます。白地に濃紺の文字と青いアクセントの、文字中心の旅行メディア風のページです。",
    )


def build_seasons(feats):
    secs = ""
    jump = ""
    for i, (key, name, months, _) in enumerate(season_order()):
        fs = season_feats(feats, key)
        cards = "".join(feature_card(f) for f in fs)
        plan = "".join(f"<li>{e(x)}</li>" for x in SEASON_PLAN.get(key, []))
        note = f'<p class="note">{e(SEASON_NOTE[key])}</p>' if key in SEASON_NOTE else ""
        now = '<span class="tag">いまの季節</span>' if i == 0 else ""
        jump += f'<a href="#{key}">{name}（{len(fs)}）</a>'
        secs += f"""<section class="band{' wash' if i % 2 else ''}" id="{key}">
<div class="wrap stack">
<div class="section-head"><h2>{name}<span class="season-months">{months}</span> {now}</h2>{note}</div>
{f'<div class="cards">{cards}</div>' if cards else '<p class="lead">この季節の特集は準備中です。</p>'}
<div class="season-plan"><h3 class="group-label">これから作る特集</h3><ul>{plan}</ul></div>
</div>
</section>"""
    body = f"""<section class="band wash tight">
<div class="wrap stack" style="gap:16px">
<p class="crumbs"><a href="index.html">トップ</a> ／ <a href="features.html">特集</a> ／ 季節の特集</p>
<h1 class="page-title">季節の特集</h1>
<p class="lead">韓国には、その季節にしか食べられないもの、その季節に食べる習慣のあるものがあります。旅行の時期に合わせて選んでください。</p>
<p class="region-jump">季節で探す：{jump}</p>
</div>
</section>
{secs}"""
    page("seasons.html", f"季節の特集｜{SITE}", "韓国の冬・春・夏・秋の季節の食べ物を、特集ごとにまとめています。", body)


def build_features(feats, soon):
    def group(title, sub, kind, wash=False):
        live = [f for f in feats if f["kind"] == kind]
        wait = [s for s in soon if s["kind"] == kind]
        if not live and not wait:
            return ""
        rows = ""
        if kind == "market":
            for n in (3, 2, 1):
                cs = [feature_card(f) for f in live if f["level"] == n] + [soon_card(s) for s in wait if s.get("level") == n]
                if cs:
                    rows += f'<div class="stack" style="gap:16px" data-row-lv="{n}"><h3 class="group-label">Lv.{n} ・ {LEVELS[n]}</h3><div class="cards">{"".join(cs)}</div></div>'
        else:
            rows = '<div class="cards">' + "".join([feature_card(f) for f in live] + [soon_card(s) for s in wait]) + "</div>"
        return f"""<section class="band{' wash' if wash else ''}" data-group="{kind}">
<div class="wrap stack">
<div class="section-head"><h2>{e(title)}</h2><p>{e(sub)}</p></div>
{rows}
</div>
</section>"""

    body = f"""<section class="band wash tight">
<div class="wrap stack" style="gap:16px">
<p class="crumbs"><a href="index.html">トップ</a> ／ 特集</p>
<h1 class="page-title">特集一覧</h1>
<p class="lead">市場ごと、料理ごとに、地元で通われている店をまとめています。テーマか、挑戦したいレベルから選んでください。<a href="seasons.html">季節ごとの特集はこちら →</a></p>
<div class="filters" role="group" aria-label="特集の絞り込み">
<button type="button" data-filter="all" aria-pressed="true">すべて</button>
<button type="button" data-filter="kind:market" aria-pressed="false">市場</button>
<button type="button" data-filter="kind:dish" aria-pressed="false">料理</button>
<button type="button" data-filter="kind:bakery" aria-pressed="false">パン・カフェ</button>
<button type="button" data-filter="kind:stay" aria-pressed="false">宿</button>
<button type="button" data-filter="lv:1" aria-pressed="false">Lv.1</button>
<button type="button" data-filter="lv:2" aria-pressed="false">Lv.2</button>
<button type="button" data-filter="lv:3" aria-pressed="false">Lv.3</button>
</div>
{legend()}
</div>
</section>
<section class="band" data-group="all">
<div class="wrap stack">
<div class="cards">{"".join(feature_card(f) for f in sorted(top_features(feats), key=lambda f: f["order"], reverse=True))}{hotel_card()}{"".join(soon_card(x) for x in soon if x["kind"] != "market")}</div>
</div>
</section>
<script>
(function () {{
  var buttons = document.querySelectorAll('.filters button');
  function apply(filter) {{
    var parts = filter.split(':');
    document.querySelectorAll('.card[data-kind]').forEach(function (c) {{
      var show = filter === 'all' || (parts[0] === 'kind' && c.dataset.kind === parts[1]) || (parts[0] === 'lv' && (c.dataset.lv || '').split(' ').indexOf(parts[1]) >= 0);
      c.hidden = !show;
    }});
    document.querySelectorAll('[data-row-lv]').forEach(function (r) {{ r.hidden = !r.querySelector('.card:not([hidden])'); }});
    document.querySelectorAll('[data-group]').forEach(function (g) {{ g.hidden = !g.querySelector('.card:not([hidden])'); }});
  }}
  buttons.forEach(function (b) {{
    b.addEventListener('click', function () {{
      buttons.forEach(function (x) {{ x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); }});
      apply(b.dataset.filter);
    }});
  }});
}})();
</script>"""
    page("features.html", f"特集一覧｜{SITE}", "韓国の市場・料理・パンの特集一覧。日本語の情報の少なさを3段階のレベルで表示しています。", body, current="features.html")


def mmss(sec):
    return f"{sec // 60}:{sec % 60:02d}"


def video_block(name, v, small=False):
    start = v.get("start")
    embed = f"https://www.youtube-nocookie.com/embed/{v['id']}" + (f"?start={start}" if start else "")
    watch = f"https://www.youtube.com/watch?v={v['id']}" + (f"&t={start}s" if start else "")
    ate = f"<span>食べていたもの：{e(v['ate'])}</span>" if v.get("ate") else ""
    when = f"<span>この店の登場は {mmss(start)} ごろから</span>" if start else ""
    note = f"<span>{e(v['note'])}</span>" if v.get("note") else ""
    if v.get("embed", True):
        frame = f'<div class="video-frame"><iframe src="{embed}" title="{e(name)}が登場する動画" loading="lazy" allow="accelerometer; clipboard-write; encrypted-media; gyroscope; picture-in-picture" allowfullscreen></iframe></div>'
    else:
        frame = f'<a class="video-frame video-link" href="{watch}" target="_blank" rel="noopener"><span>YouTubeで開く</span><small>この動画はサイト内で再生できません</small></a>'
    return f"""<div class="video">
{frame}
<div class="video-info">
<strong>この店が登場する動画（{e(v['published'])}公開）</strong>
<span>チャンネル：{e(v['channel'])}</span>
{ate}
{when}
{note}
<a href="{watch}" target="_blank" rel="noopener">YouTubeで見る →</a>
</div>
</div>"""


def ordered_videos(s):
    vs = s["videos"]
    return sorted(vs, key=lambda v: 0 if v.get("embed", True) else 1)


def attr_chips(f, s):
    out = ""
    for ax in f.get("axes", []):
        val = s.get("attrs", {}).get(ax["key"])
        if val:
            out += f'<span class="chip attr">{e(ax["label"])}：{e(val)}</span>'
    return out


def grouped_shops(f):
    """group_by があれば、その軸の filters の順に店を並べ替えて (グループ名, 店) を返す。"""
    key = f.get("group_by")
    if not key:
        return [(None, s) for s in f["shops"]]
    order = next(ax for ax in f["axes"] if ax["key"] == key)["filters"]
    idx = lambda s: order.index(s["attrs"][key]) if s["attrs"].get(key) in order else len(order)
    return [(s["attrs"].get(key), s) for s in sorted(f["shops"], key=idx)]


def compare_block(f):
    axes = f.get("axes")
    if not axes:
        return ""
    gkey = f.get("group_by")
    cols = [ax for ax in axes if ax["key"] != gkey]
    guide = "".join(f"<li><strong>{e(ax['label'])}</strong>：{e(ax['help'])}</li>" for ax in cols if ax.get('help'))
    head = "".join(f"<th>{e(ax['label'])}</th>" for ax in cols)
    rows = ""
    values = []
    last = None
    for g, s in grouped_shops(f):
        if gkey and g != last:
            cnt = sum(1 for x in f["shops"] if x["attrs"].get(gkey) == g)
            rows += f'<tr class="group-row" data-ghead="{e(g)}"><th scope="colgroup" colspan="{len(cols) + 3}">{e(g)} <span>{cnt}か所</span></th></tr>'
            last = g
        cells = ""
        data = ""
        for ax in axes:
            val = s.get("attrs", {}).get(ax["key"], "未確認")
            if ax["key"] != gkey:
                cells += f"<td>{e(val)}</td>"
            data += f' data-{ax["key"]}="{e(val)}"'
            if (ax["key"], val) not in values and ax.get("filter", True) and val in ax.get("filters", []):
                values.append((ax["key"], val))
        rows += f'<tr{data} data-shop="{s["id"]}"><th scope="row"><a href="#{s["id"]}">{e(s["name"])}</a></th>{cells}<td>{lv(shop_level(f, s))}</td><td>{e(s["headline"])}</td></tr>'
    buttons = '<button type="button" data-f="all" aria-pressed="true">すべて</button>'
    for ax in axes:
        for val in ax.get("filters", []):
            if (ax["key"], val) in values:
                label = ax.get("filter_labels", {}).get(val, val)
                buttons += f'<button type="button" data-f="{ax["key"]}:{e(val)}" aria-pressed="false">{e(label)}</button>'
    return f"""<section class="band wash" id="compare" style="padding:48px 0">
<div class="wrap stack" style="gap:20px">
<div class="section-head"><h2 style="font-size:24px">{e(f['compare_heading'])}</h2><p>{e(f['compare_lead'])}</p></div>
<ul class="guide">{guide}</ul>
<div class="filters" role="group" aria-label="店の絞り込み">{buttons}</div>
<div class="table-scroll"><table class="compare">
<thead><tr><th>店</th>{head}<th>レベル</th><th>価格の目安</th></tr></thead>
<tbody>{rows}</tbody>
</table></div>
<p class="small">口コミ、動画の字幕、地図アプリの情報をもとにした目安です。味の感じ方には個人差があります。</p>
</div>
</section>
<script>
(function () {{
  var buttons = document.querySelectorAll('#compare .filters button');
  buttons.forEach(function (b) {{
    b.addEventListener('click', function () {{
      buttons.forEach(function (x) {{ x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); }});
      var f = b.dataset.f.split(':');
      document.querySelectorAll('#compare tbody tr[data-shop]').forEach(function (tr) {{
        var show = f[0] === 'all' || tr.dataset[f[0]] === f[1];
        tr.hidden = !show;
        var art = document.getElementById(tr.dataset.shop);
        if (art) art.hidden = !show;
      }});
      document.querySelectorAll('[data-ghead]').forEach(function (h) {{
        var any = false;
        document.querySelectorAll('.shop[data-g]').forEach(function (a) {{ if (a.dataset.g === h.dataset.ghead && !a.hidden) any = true; }});
        h.hidden = !any;
      }});
    }});
  }});
}})();
</script>"""


def chips_html(s):
    out = f'<span class="chip">参考動画 {len(s["videos"])}本</span>'
    for c in s.get("chips", []):
        cls = "chip warn" if c.get("warn") else "chip"
        out += f'<span class="{cls}">{e(c["text"])}</span>'
    return out


def shop_file(s):
    return f"shop-{s['id']}.html"


def build_feature(f):
    shops = ""
    toc = ""
    gkey = f.get("group_by")
    last = None
    jump = ""
    for i, (g, s) in enumerate(grouped_shops(f), 1):
        if gkey and g != last:
            cnt = sum(1 for x in f["shops"] if x["attrs"].get(gkey) == g)
            gid = "g" + str(len(jump.split("<a ")))
            shops += f'<h3 class="region-head" id="{gid}" data-ghead="{e(g)}">{e(g)}<span>{cnt}か所</span></h3>'
            toc += ("</ol>" if last is not None else "") + f'<p class="toc-group" data-ghead="{e(g)}">{e(g)}</p><ol start="{i}">'
            jump += f'<a href="#{gid}">{e(g)}（{cnt}）</a>'
            last = g
        toc += f'<li><a href="#{s["id"]}">{e(s["name"])}</a></li>'
        shops += f"""<article class="shop" id="{s['id']}"{f' data-g="{e(g)}"' if gkey else ''}>
<div class="shop-no">{i:02d}</div>
<div class="shop-body">
<span class="shop-genre">{lv(shop_level(f, s)) if not f.get('level') else ''} {e(s['genre'])}</span>
<h3><a href="{shop_file(s)}">{e(s['name'])}</a><span lang="ko">{e(s['name_ko'])}</span></h3>
<p class="shop-desc">{e(s['desc'])}</p>
{video_block(s['name'], ordered_videos(s)[0])}
<div class="chips">{attr_chips(f, s)}</div>
<dl class="facts">
<dt>看板メニュー</dt><dd>{e(s['headline'])}</dd>
<dt>営業</dt><dd>{e(s['hours'])}</dd>
</dl>
<div class="chips">{chips_html(s)}</div>
<a class="text-link" href="{shop_file(s)}">見つけ方と注文のしかたをくわしく見る →</a>
</div>
</article>"""
    toc = (toc + "</ol>") if gkey else f"<ol>{toc}</ol>"
    jump = f'<p class="region-jump">地域で探す：{jump}</p>' if gkey else ""
    info = "".join(f"<dt>{e(k)}</dt><dd>{e(v)}</dd>" for k, v in f["info"])
    body = f"""<section class="band wash tight photo-band"{photo_style(f)}>
<div class="wrap stack" style="gap:16px">
<p class="crumbs"><a href="index.html">トップ</a> ／ <a href="features.html">特集</a> ／ {'<a href="markets.html">市場特集</a> ／ ' if f['kind'] == 'market' else ''}{e(f['crumb'])}</p>
<div class="badges">{feat_badges(f)}</div>
<h1 class="page-title">{e(f['title'])}</h1>
<p class="lead">{e(f['lead'])}</p>
<p class="note">情報確認日 {e(f['checked'])}（{e(f['checked_note'])}）</p>
</div>
</section>
{compare_block(f)}
<section class="band" style="padding-top:48px">
<div class="wrap layout">
<div class="main-col">
<h2 style="font-weight:900;font-size:24px;margin-bottom:8px">{e(f['list_heading'])}</h2>
{jump}
{shops}
</div>
<aside class="side-col">
<h2>この特集の店</h2>
{toc}
{STAY.get(f['slug'], '')}
{drink_link(f)}
<h2 style="margin-top:8px">{e(f['info_heading'])}</h2>
<dl>{info}</dl>
</aside>
</div>
</section>
{feature_goods(f)}"""
    page(f"{f['slug']}.html", f"{f['title']}｜{SITE}", f["summary"], body, image=f.get("image", ""))


# 特集ごとの「家で食べるなら」（物販の広告）。特集の slug → (商品のグループ, 説明, くわしいページ)
FEATURE_GOODS = {
    "ramyeon": ("ramyeon", "韓国に行けないときに、店で使われている袋麺を家で作れます。", ("ramyeon-home.html", "家で作る韓国ラーメンを見る →")),
    "yukgaejang": ("yukgaejang", "韓国に行けないときに、家でユッケジャンの味を楽しめる商品です。", None),
}
GOODS_PR = "下のボタンは広告（アフィリエイトのリンク）で、楽天市場の商品ページを開きます。"


def feature_goods(f):
    fg = FEATURE_GOODS.get(f["slug"])
    if not fg or not goods_has_links(fg[0]):
        return ""
    more = f'<a class="text-link" href="{fg[2][0]}">{e(fg[2][1])}</a>' if fg[2] else ""
    return f"""<section class="band wash">
<div class="wrap stack">
<div class="section-head"><h2>家で食べるなら <span class="tag">PR</span></h2><p>{e(fg[1])}運営者は食べていません。値段や原材料は販売ページで確かめてください。{GOODS_PR}</p></div>
<div class="goods-grid mini">{goods_mini(fg[0])}</div>
{more}
</div>
</section>"""


def shop_goods(f):
    fg = FEATURE_GOODS.get(f["slug"])
    if not fg or not goods_has_links(fg[0]):
        return ""
    more = f'<p><a class="text-link" href="{fg[2][0]}">{e(fg[2][1])}</a></p>' if fg[2] else ""
    return f"""<section class="shop-section">
<h2>家で食べるなら <span class="tag">PR</span></h2>
<p class="small">{e(fg[1])}この店の商品ではありません。運営者は食べていません。値段や原材料は販売ページで確かめてください。{GOODS_PR}</p>
<div class="goods-grid mini">{goods_mini(fg[0])}</div>
{more}
</section>"""


def build_shop(f, s):
    vs = ordered_videos(s)
    main, rest = vs[0], vs[1:]
    more = "".join('<div style="margin-top:20px">' + video_block(s["name"], v) + '</div>' for v in rest)
    phrases = "".join(
        f'<tr><td lang="ko">{e(p["ko"])}</td><td>{e(p["read"])}</td><td>{e(p["ja"])}</td></tr>' for p in s.get("phrases", [])
    )
    phrase_block = ""
    if phrases:
        phrase_block = f"""<section class="shop-section">
<h2>注文のひと言</h2>
<div class="table-scroll"><table class="phrases">
<thead><tr><th>韓国語</th><th>読み方</th><th>意味</th></tr></thead>
<tbody>{phrases}</tbody>
</table></div>
<p class="small">一般的な言い方です。メニュー表を指さしながら言うと伝わりやすくなります。</p>
</section>"""
    others = "".join(
        f"""<a class="card" href="{shop_file(o)}">
<span class="tag">{e(o['genre'])}</span>
<span class="title">{e(o['name'])}</span>
<span class="meta">{e(o['headline'])}</span>
</a>"""
        for o in f["shops"]
        if o["id"] != s["id"]
    )
    body = f"""<section class="band wash tight">
<div class="wrap stack" style="gap:16px">
<p class="crumbs"><a href="index.html">トップ</a> ／ <a href="features.html">特集</a> ／ {'<a href="markets.html">市場特集</a> ／ ' if f['kind'] == 'market' else ''}<a href="{f['slug']}.html">{e(f['title'])}</a> ／ {e(s['name'])}</p>
<div class="badges">{lv(shop_level(f, s))}<span class="tag">{e(s['genre'])}</span></div>
<h1 class="page-title">{e(s['name'])}</h1>
<p class="lead" lang="ko" style="font-weight:700">{e(s['name_ko'])}</p>
<p class="lead">{e(s['desc'])}</p>
<div class="chips">{attr_chips(f, s)}{chips_html(s)}</div>
</div>
</section>
<section class="band" style="padding-top:48px">
<div class="wrap layout">
<div class="main-col stack" style="gap:48px">
<section class="shop-section">
<h2>この店が登場する動画</h2>
{video_block(s['name'], main)}
{more}
<p class="small">食べていたものと登場時間は、動画の字幕やタイトルから確認できた範囲で載せています。</p>
</section>
<section class="shop-section">
<h2>メニューと価格</h2>
<p>{e(s['menu'])}</p>
</section>
{phrase_block}
{shop_goods(f)}
</div>
<aside class="side-col">
<h2>店舗情報</h2>
<dl>
<dt>見つけ方</dt><dd>{e(s['find'])}</dd>
<dt>営業</dt><dd>{e(s['hours'])}</dd>
<dt>エリア</dt><dd>{e(f['area'])}（{e(f['crumb'])}）</dd>
</dl>
<a class="button" href="{e(s['map_url'])}" target="_blank" rel="noopener">韓国の地図アプリで開く</a>
<p class="small">情報確認日 {e(f['checked'])}（{e(f['checked_note'])}）。来店前に最新の営業状況をご確認ください。</p>
</aside>
</div>
</section>
<section class="band wash">
<div class="wrap stack">
<div class="section-head"><h2>同じ特集のほかの店</h2></div>
<div class="cards">{others}</div>
<a class="text-link" href="{f['slug']}.html">{e(f['title'])}に戻る →</a>
</div>
</section>"""
    page(shop_file(s), f"{s['name']}（{s['name_ko']}）｜{f['title']}｜{SITE}", f"{s['name']}（{f['crumb']}）の見つけ方、メニューと価格、営業時間、注文のひと言。{s['headline']}。", body, image=f.get("image", ""))


OPERATOR = "jang"
MAIL = "jangyh3@gmail.com"


# アフィリエイトのリンク（空のときは、ふつうのリンクを出す）
AFF = {
    "klook_esim": "https://klook.tpk.lv/jWWVccEO",
    "kkday_esim": "https://kkday.tpk.lv/ar0kWwxA",
    "klook_tmoney": "https://klook.tpk.lv/1p7SafZ2",
    "klook_arex": "https://klook.tpk.lv/R4I34JLO",
}
KKDAY_ESIM_PLAIN = "https://www.kkday.com/ja/product/268527"
KLOOK_ESIM_PLAIN = "https://www.klook.com/activity/109354-south-korea-esim/"


def build_arex():
    aff = AFF.get("klook_arex")
    href = aff or "https://www.klook.com/ja/activity/1163-airport-to-seoul-city-center-arex-train-incheon/"
    rel = "sponsored nofollow noopener" if aff else "nofollow noopener"
    body = f"""<section class="band wash tight">
<div class="wrap stack" style="gap:16px">
<p class="crumbs"><a href="index.html">トップ</a> ／ 旅の準備 ／ 仁川空港からソウルへの行き方</p>
<h1 class="page-title">仁川空港からソウルへの行き方</h1>
<p class="lead">仁川（インチョン）空港からソウルの中心へは、空港鉄道「AREX（エーレックス）」で行けます。直通列車と一般列車の2種類があり、泊まる場所によって向いているほうが変わります。</p>
<p class="note">情報の確認日 2026年12月21日 ／ このページは広告（アフィリエイトのリンク）を含みます。運営者は、紹介している商品を自分では使っていません。料金と時間は、販売ページと公開されている案内をまとめたものです。</p>
</div>
</section>
<section class="band">
<div class="wrap prose flat">
<h2>直通列車と一般列車の違い</h2>
<div class="table-scroll"><table class="compare">
<thead><tr><th></th><th>直通列車</th><th>一般列車</th></tr></thead>
<tbody>
<tr><th>止まる駅</th><td>空港の第2・第1ターミナルとソウル駅だけ</td><td>各駅（弘大入口など）</td></tr>
<tr><th>ソウル駅までの時間</th><td>第1ターミナルから約43分、第2ターミナルから約51分</td><td>1時間前後</td></tr>
<tr><th>料金の目安</th><td>大人 13,000ウォン</td><td>4,000〜5,000ウォン台</td></tr>
<tr><th>座席</th><td>全席指定</td><td>地下鉄と同じ自由席</td></tr>
<tr><th>本数</th><td>20〜40分おき</td><td>直通列車より多い</td></tr>
<tr><th>乗り方</th><td>専用のチケット（QRコード）</td><td>T-moneyカードか1回用の切符</td></tr>
</tbody></table></div>

<h2>泊まる場所で選ぶ</h2>
<p>直通列車が止まるのはソウル駅だけです。泊まる場所によっては、一般列車のほうが早く着きます。次は路線図から考えた目安です。</p>
<ul>
<li><strong>弘大（ホンデ）に泊まる</strong>：一般列車が向いています。弘大入口駅に直接止まるので、乗りかえがありません。</li>
<li><strong>明洞、東大門、鍾路3街に泊まる</strong>：どちらでも行けます。ソウル駅で地下鉄1号線か4号線に乗りかえます。座って行きたい人、荷物が大きい人は直通列車が楽です。</li>
<li><strong>ソウル駅の近くに泊まる、KTXで釜山などへ向かう</strong>：直通列車が向いています。</li>
<li><strong>江南（カンナム）に泊まる</strong>：鉄道だと乗りかえが増えます。空港バスも候補になります。</li>
</ul>
<p>エリアごとの特徴は、<a href="hotels.html">泊まる場所で選ぶ</a>にまとめています。</p>

<h2>例：KlookのAREX直通列車チケット <span class="tag">PR</span></h2>
<p>旅行の予約サイトKlook（クルック）で先に買える、直通列車のチケットです。販売ページ（日本語版、2026年12月21日に確認）には、次のように書かれています。</p>
<ul>
<li>仁川空港（第1・第2ターミナル）とソウル駅のあいだで使える。空港行きにも、ソウル行きにも使える</li>
<li>確認した日の表示は、大人1,359円（オンライン割引のあと）</li>
<li>Klookのアプリで乗る日と席を選んで有効化すると、QRコードが出る。それを専用の改札で読み取らせる</li>
<li>買ったあとの変更、キャンセル、払い戻しはできない</li>
<li>有効化したチケットは、別のターミナルでは使えない</li>
<li>何人分かをまとめて買うと、同じ日・同じ時刻でいっしょに有効化される</li>
<li>レビューは5点中4.8点（8万1千件以上）</li>
</ul>
<p><strong>向いている人</strong>：直通列車に乗ると決めている人。駅の窓口で買うより少し安く、日本円で先に払えます。</p>
<p><strong>向いていない人</strong>：キャンセルができないので、どの列車で行くかまだ決めていない人。弘大に泊まる人は、一般列車のほうが便利です。子どもの料金は現地で買うほうが安いと販売ページに書かれています。</p>
<p><a class="button" href="{href}" target="_blank" rel="{rel}">KlookでAREX直通列車のチケットを見る（PR）</a></p>

<h2>一般列車に乗るとき</h2>
<p>一般列車は地下鉄と同じ乗り方です。交通カードのT-moneyをタッチして乗ります。カードの買い方とチャージのしかたは、<a href="tmoney.html">交通カード「T-money」の準備</a>にまとめています。</p>

<h2>気をつけること</h2>
<ul>
<li><strong>夜遅くに着く便</strong>：終電のあとは鉄道が使えません。深夜のバスかタクシーになります。着く時間が遅い人は、先に終電の時刻を確かめてください。</li>
<li><strong>金浦（キンポ）空港に着く便</strong>：直通列車は金浦空港には止まりません。金浦空港からは、一般列車か地下鉄で行きます。</li>
<li><strong>ターミナル</strong>：仁川空港には第1と第2があり、航空会社で決まります。帰りは、どちらで降りるかを先に確かめてください。</li>
</ul>
</div>
</section>"""
    page("arex.html", f"仁川空港からソウルへの行き方｜{SITE}", "仁川空港からソウルへ行く空港鉄道AREXの、直通列車と一般列車の違いと選び方をまとめました。", body)


def build_tmoney():
    aff = AFF.get("klook_tmoney")
    href = aff or "https://www.klook.com/ja/activity/18054-klook-t-money-card-seoul/"
    rel = "sponsored nofollow noopener" if aff else "nofollow noopener"
    body = f"""<section class="band wash tight">
<div class="wrap stack" style="gap:16px">
<p class="crumbs"><a href="index.html">トップ</a> ／ 旅の準備 ／ 交通カード「T-money」の準備</p>
<h1 class="page-title">交通カード「T-money」の準備</h1>
<p class="lead">このサイトの店は、地下鉄の駅から歩いて行く前提で案内しています。地下鉄とバスにタッチで乗れる交通カード「T-money（ティーマネー）」の買い方と使い方をまとめました。</p>
<p class="note">情報の確認日 2026年12月21日 ／ このページは広告（アフィリエイトのリンク）を含みます。運営者は、紹介している商品を自分では使っていません。条件は販売ページと公開されている案内をまとめたものです。</p>
</div>
</section>
<section class="band">
<div class="wrap prose flat">
<h2>T-moneyとは</h2>
<p>T-moneyは、お金をチャージして使う交通カードです。日本のSuicaやICOCAに近いものです。ソウルだけでなく、釜山や大邱など全国の地下鉄とバスで使えます。タクシーやコンビニの支払いに使える所もあります。</p>
<p>カードがなくても、駅の機械で1回ごとの切符を買えば地下鉄には乗れます。ただ、市場や路地の店を回る旅では乗り降りが多いので、カードがあると楽です。地下鉄とバスを乗りつぐときの割引も、カードで乗ったときだけ付きます。</p>

<h2>買える場所は3つ</h2>
<ul>
<li><strong>韓国のコンビニ</strong>：GS25、CU、セブン-イレブンなどで売っています。カードの値段は3,000〜5,000ウォンほどと案内されています。空港の中のコンビニでも買えます。</li>
<li><strong>地下鉄の駅</strong>：ソウルの地下鉄1〜8号線の駅の窓口で買えると案内されています。</li>
<li><strong>旅行の予約サイトで先に買い、空港で受け取る</strong>：下で紹介するKlookの商品がこの形です。</li>
</ul>

<h2>チャージは現金が基本</h2>
<p>カードを買っただけでは乗れません。先にお金をチャージします。</p>
<ul>
<li><strong>場所</strong>：コンビニのレジか、地下鉄の駅にあるチャージの機械です。機械は日本語の表示を選べます。</li>
<li><strong>支払い</strong>：これまでは韓国ウォンの現金だけでした。カードで払える機械やアプリが出てきたと伝える記事もありますが、運営者は確かめられていません。空港で少し両替して、現金を持っておくと確実です。</li>
<li><strong>入れる額</strong>：地下鉄の1回の運賃は1,500ウォン前後です。2泊3日なら、まず10,000〜20,000ウォンを入れて、足りなくなったら足すのが無駄がありません。</li>
</ul>
<div class="phrase-list"><p><strong>티머니 만 원 충전해 주세요</strong>（ティモニ マノン チュンジョネ ジュセヨ）＝T-moneyに1万ウォンをチャージしてください</p></div>

<h2>使い方</h2>
<ul>
<li><strong>地下鉄</strong>：入るときと出るときに、改札でカードをタッチします。</li>
<li><strong>バス</strong>：乗るときと降りるときの両方でタッチします。降りるときにタッチしないと、乗りつぎの割引が付かなかったり、次に乗るときに多く引かれたりします。</li>
<li><strong>残ったお金</strong>：少ない額ならコンビニで払い戻せると案内されています。手数料が500ウォンほどかかります。入れすぎないのがいちばん簡単です。</li>
</ul>

<h2>例：KlookのT-moneyカード（空港で受け取り） <span class="tag">PR</span></h2>
<p>旅行の予約サイトKlook（クルック）で先に買って、仁川空港で受け取る商品です。販売ページ（日本語版、2026年12月21日に確認）には、次のように書かれています。</p>
<ul>
<li>カードだけのプランと、あらかじめチャージされているプランがある</li>
<li>カードだけのプランは1枚602円（確認した日の表示）</li>
<li>受け取る場所は仁川空港。場所と時間は、買ったあとに届くバウチャーで確かめる</li>
<li>受け取りの24時間前までなら、無料でキャンセルできる。日時の変更はできない</li>
<li>カードに有効期限はない。チャージは1回に1,000〜90,000ウォン</li>
<li>レビューは5点中4.6点（7,800件ほど）</li>
</ul>
<p><strong>向いている人</strong>：日本円のカード払いで先に用意しておきたい人、着いてすぐウォンの現金がない人。</p>
<p><strong>向いていない人</strong>：値段だけなら、現地のコンビニで買うのと大きくは変わりません。金浦空港や釜山の金海空港に着く人は、受け取れる場所を販売ページで確かめてください。夜遅くや早朝に着く人も、受け取りの時間を先に確かめてください。</p>
<p>チャージ済みのプランに入っている金額は、販売ページの中で表示が食い違っていました。買うときに、プランの名前で金額を確かめてください。</p>
<p><a class="button" href="{href}" target="_blank" rel="{rel}">KlookでT-moneyカードを見る（PR）</a></p>

<h2>あわせて準備するもの</h2>
<ul>
<li>地図アプリを使うための通信は、<a href="esim.html">韓国のeSIMの選び方</a>にまとめています。</li>
<li>空港からソウルまでの移動は、<a href="arex.html">仁川空港からソウルへの行き方</a>にまとめています。</li>
<li>泊まる場所から店までの近さは、<a href="hotels.html">泊まる場所で選ぶ</a>で確かめられます。</li>
</ul>
</div>
</section>"""
    page("tmoney.html", f"交通カード「T-money」の準備｜{SITE}", "韓国の交通カードT-moneyの買える場所、チャージのしかた、使い方をまとめました。", body)


# 物販の商品。links は {"rakuten": (リンク, 計測用の画像), "amazon": (リンク, "")} の形。リンクがない商品は、説明だけを出す。
GOODS = {
    "ramyeon": [
        {"short": "20種類から10袋を選べます。食べ比べをしたい人に。", "name": "選べる韓国ラーメン 10袋セット", "ko": "", "maker": "いろいろなメーカー", "tag": "食べ比べ",
         "desc": "20種類の袋麺から、好きなものを10袋選べるセットです。商品名には、辛ラーメン、ノグリ、ブルダック炒め麺、チャパゲティ、安城湯麺などが入っています。このページで紹介している麺を、1袋ずつ食べ比べたい人に向いています。",
         "who": "はじめての人、箱買いは多いと感じる人。運営者は買っていません。選べる種類、値段、送料、賞味期限は、販売ページで確かめてください。",
         "links": {"rakuten": ("https://rpx.a8.net/svt/ejp?a8mat=4BIZ52+3PD4AA+2HOM+BWGDT&rakuten=y&a8ejpredirect=https%3A%2F%2Fhb.afl.rakuten.co.jp%2Fhgc%2Fg00re344.2bo110bd.g00re344.2bo129b5%2Fa26122507090_4BIZ52_3PD4AA_2HOM_BWGDT%3Fpc%3Dhttps%253A%252F%252Fitem.rakuten.co.jp%252Fkshouhin%252Feraberuset-10%252F%26m%3Dhttp%253A%252F%252Fm.rakuten.co.jp%252Fkshouhin%252Fi%252F10010331%252F%26rafcid%3Dwsc_i_is_a9f492a7-8ef9-40e2-ab89-4bc43a1ee283", "https://www17.a8.net/0.gif?a8mat=4BIZ52+3PD4AA+2HOM+BWGDT")}},
        {"short": "韓国を代表する辛い袋麺。40個入りの箱です。", "name": "辛ラーメン", "ko": "신라면", "maker": "農心", "tag": "辛いスープ",
         "desc": "牛肉のだしに唐辛子をきかせた、韓国を代表する袋麺です。ラーメン特集の店でも、この麺を使う店が多くあります。卵、ねぎ、餅、チーズを足すと、店の味に近づきます。",
         "who": "まず1つ試したい人。辛いものが苦手な人は、粉のスープを半分にすると食べやすくなります。下のボタンの商品は、40個入りの箱（120g×40個、韓国産）です。量が多いので、少しだけ試したい人は、近くのスーパーで買うほうが向いています。", "links": {"rakuten": ("https://rpx.a8.net/svt/ejp?a8mat=4BIZ52+3PD4AA+2HOM+BW8O1&rakuten=y&a8ejpredirect=http%3A%2F%2Fhb.afl.rakuten.co.jp%2Fhgc%2F0ea62065.34400275.0ea62066.204f04c0%2Fa26122507090_4BIZ52_3PD4AA_2HOM_BW8O1%3Fpc%3Dhttps%253A%252F%252Fitem.rakuten.co.jp%252Fauc-syoku%252F10000275%252F%26m%3Dhttps%253A%252F%252Fitem.rakuten.co.jp%252Fauc-syoku%252F10000275%252F", "https://www17.a8.net/0.gif?a8mat=4BIZ52+3PD4AA+2HOM+BW8O1")}},
        {"name": "チャパゲティ", "ko": "짜파게티", "maker": "農心", "tag": "汁なし",
         "desc": "黒いみそ（チャジャン）味の汁なしの麺です。辛くありません。ゆでた湯を少しだけ残して、粉のソースと油を混ぜて作ります。",
         "who": "辛いものが苦手な人、子どもと食べる人。", "links": {}},
        {"name": "ノグリ", "ko": "너구리", "maker": "農心", "tag": "太い麺",
         "desc": "うどんのように太い麺と、海鮮のだしのスープの袋麺です。昆布が1枚入っています。チャパゲティと一緒に作る「チャパグリ」という食べ方でも知られています。",
         "who": "もちもちした太い麺が好きな人。", "links": {}},
        {"name": "安城湯麺（アンソンタンミョン）", "ko": "안성탕면", "maker": "農心", "tag": "やさしい味",
         "desc": "みそを使った、まろやかなスープの袋麺です。辛さはひかえめで、韓国では昔からある定番です。豆もやしや卵を入れる食べ方が合います。",
         "who": "辛ラーメンでは辛すぎる人。", "links": {}},
        {"name": "ジンラーメン", "ko": "진라면", "maker": "オットゥギ", "tag": "辛さを選べる",
         "desc": "辛ラーメンと並ぶ定番の袋麺です。「マイルド」と「辛口」の2種類があります。",
         "who": "家族で辛さの好みが分かれる人。", "links": {}},
        {"name": "ビビン麺", "ko": "비빔면", "maker": "パルド", "tag": "冷たい和え麺",
         "desc": "ゆでた麺を冷たい水でしめて、甘くて辛いたれを混ぜて食べます。韓国では夏の定番です。きゅうりやゆで卵をのせます。",
         "who": "夏に食べたい人、汁なしが好きな人。", "links": {}},
        {"name": "ブルダック炒め麺", "ko": "불닭볶음면", "maker": "三養", "tag": "とても辛い",
         "desc": "鶏肉の辛い炒めものの味の、汁なしの麺です。とても辛いことで世界的に知られています。チーズやマヨネーズを足すと、辛さがやわらぎます。",
         "who": "辛いものに自信がある人。はじめての人は、たれを半分から試してください。", "links": {}},
        {"name": "トゥムセラーメン", "ko": "틈새라면", "maker": "パルド", "tag": "とても辛い",
         "desc": "ラーメン特集に載せた、明洞の「トゥムセ・ラミョン」の名前が付いた袋麺です。店の看板の辛いスープを再現した商品として売られています。",
         "who": "明洞の店に行く前に味を知っておきたい人、行けない人。", "links": {}},
    ],
    "packing": [
        {"name": "キャリーケース", "ko": "", "maker": "", "tag": "荷物",
         "desc": "2〜3泊なら、飛行機の中に持ち込める大きさ（40リットル前後）で足ります。ただ、市場やスーパーで食べ物を買うと、帰りは荷物が増えます。お土産を買うつもりなら、ひとまわり大きいものか、広げられるタイプが安心です。",
         "who": "格安の航空会社は、持ち込める重さが少なめです。大きさと重さの決まりは、航空会社の案内で確かめてください。", "links": {}},
        {"name": "変換プラグ", "ko": "", "maker": "", "tag": "電源",
         "desc": "韓国のコンセントは、丸いピンが2本の形（CタイプとSEタイプ）で、日本のプラグはそのままでは挿せません。変換プラグが1つあれば使えます。",
         "who": "韓国の電圧は220ボルトです。スマホやパソコンの充電器は、ほとんどが対応しています（「100-240V」と書かれています）。ドライヤーなどは、対応していないものがあるので、表示を確かめてください。", "links": {}},
        {"name": "モバイルバッテリー", "ko": "", "maker": "", "tag": "電源",
         "desc": "このサイトの店は、地図アプリで場所を確かめながら歩く前提で案内しています。地図と動画を見ていると、電池の減りが早くなります。",
         "who": "モバイルバッテリーは、預ける荷物には入れられません。機内に持ち込む決まり（容量や個数）は、航空会社の案内で確かめてください。", "links": {}},
        {"name": "圧縮袋・折りたためるバッグ", "ko": "", "maker": "", "tag": "荷物",
         "desc": "帰りに荷物が増えたときの備えです。服を圧縮袋に入れると、食べ物やお土産の場所が作れます。",
         "who": "お菓子や袋麺をたくさん買って帰りたい人。", "links": {}},
        {"name": "保冷バッグ", "ko": "", "maker": "", "tag": "持ち帰り",
         "desc": "キムチやおかずを買って帰る人は、におい漏れと温度の対策になります。汁のあるものは機内に持ち込めないことが多いので、預ける荷物に入れます。",
         "who": "肉の入った食品（ハム、ソーセージ、肉入りの餃子など）は、日本に持ち込めないものがほとんどです。買う前に、動物検疫所の案内で確かめてください。", "links": {}},
        {"name": "歩きやすい靴・折りたたみ傘", "ko": "", "maker": "", "tag": "街歩き",
         "desc": "市場の通りや路地は、ぬれていたり、段差があったりします。1日に何軒も回るなら、歩きやすい靴が楽です。",
         "who": "屋台や市場を中心に回る人。", "links": {}},
    ],
    "yukgaejang": [
        {"short": "韓国のメーカーCJの袋入りスープ。ご飯と食べる基本の形です。", "name": "bibigo ユッケジャン（500g×5個）", "ko": "비비고 육개장", "maker": "CJ（韓国の食品メーカー）", "tag": "韓国のブランド",
         "desc": "韓国の食品メーカーCJのブランド「bibigo（ビビゴ）」の、袋に入ったユッケジャンです。牛肉、長ねぎ、里芋の茎が入った辛口のスープで、販売ページでは約10人前と書かれています。売っているのは、楽天市場のCJの公式ストアです。ご飯と一緒に食べる、基本の形のユッケジャンです。",
         "who": "運営者は食べていません。値段、送料、賞味期限、アレルギーの表示は、販売ページで確かめてください。",
         "links": {"rakuten": ("https://rpx.a8.net/svt/ejp?a8mat=4BIZ52+3PD4AA+2HOM+BWGDT&rakuten=y&a8ejpredirect=https%3A%2F%2Fhb.afl.rakuten.co.jp%2Fhgc%2Fg00sbz34.2bo115c8.g00sbz34.2bo12bf1%2Fa26122507090_4BIZ52_3PD4AA_2HOM_BWGDT%3Fpc%3Dhttps%253A%252F%252Fitem.rakuten.co.jp%252Fcjjapan%252Fcjj022-5set%252F%26m%3Dhttp%253A%252F%252Fm.rakuten.co.jp%252Fcjjapan%252Fi%252F10001221%252F%26rafcid%3Dwsc_i_is_a9f492a7-8ef9-40e2-ab89-4bc43a1ee283", "https://www16.a8.net/0.gif?a8mat=4BIZ52+3PD4AA+2HOM+BWGDT")}},
        {"short": "韓国の定番のカップ麺。店の味とは別の、ユッケジャン味のラーメンです。", "name": "農心 ユッケジャン カップ麺（86g×24個）", "ko": "육개장 사발면", "maker": "農心（韓国の食品メーカー）", "tag": "カップ麺",
         "desc": "辛ラーメンと同じ会社、農心（ノンシム）のカップ麺です。韓国では昔からある定番で、ユッケジャンの味をつけた辛いスープに、細い麺が入っています。店のユッケジャンとは別の食べ物で、「ユッケジャン味のカップラーメン」です。24個入りの箱での販売です。",
         "who": "運営者は食べていません。箱買いなので、量が多い点に気をつけてください。値段、送料、賞味期限、アレルギーの表示は、販売ページで確かめてください。",
         "links": {"rakuten": ("https://rpx.a8.net/svt/ejp?a8mat=4BIZ52+3PD4AA+2HOM+BWGDT&rakuten=y&a8ejpredirect=https%3A%2F%2Fhb.afl.rakuten.co.jp%2Fhgc%2Fg00uahc4.2bo119ab.g00uahc4.2bo125ab%2Fa26122507090_4BIZ52_3PD4AA_2HOM_BWGDT%3Fpc%3Dhttps%253A%252F%252Fitem.rakuten.co.jp%252Fiitokoshop%252Fns008_24box%252F%26m%3Dhttp%253A%252F%252Fm.rakuten.co.jp%252Fiitokoshop%252Fi%252F10001051%252F%26rafcid%3Dwsc_i_is_a9f492a7-8ef9-40e2-ab89-4bc43a1ee283", "https://www17.a8.net/0.gif?a8mat=4BIZ52+3PD4AA+2HOM+BWGDT")}},
        {"short": "日本の会社が作る韓国ふうの商品。スープと麺で食べます。", "name": "韓国うどん ユッケジャンスープ味（4食セット）", "ko": "", "maker": "ファイブ・イー・ライフ（大阪）", "tag": "日本のブランド",
         "desc": "ユッケジャンの味の濃縮スープと、うどんの麺が4食分入ったセットです。韓国の店の商品ではなく、日本の会社が作っている韓国ふうの商品です。業務用の簡易パッケージで、メール便でポストに届きます。この特集の「ユッカル」（スープに麺を入れる食べ方）に近い形です。",
         "who": "運営者は食べていません。原材料に小麦・ごま・大豆・鶏肉・豚肉を含むと、販売ページに書かれています。値段、送料、賞味期限は、販売ページで確かめてください。",
         "links": {"rakuten": ("https://rpx.a8.net/svt/ejp?a8mat=4BIZ52+3PD4AA+2HOM+BW8O1&rakuten=y&a8ejpredirect=http%3A%2F%2Fhb.afl.rakuten.co.jp%2Fhgc%2F0ea62065.34400275.0ea62066.204f04c0%2Fa26122507090_4BIZ52_3PD4AA_2HOM_BW8O1%3Fpc%3Dhttps%253A%252F%252Fitem.rakuten.co.jp%252Frabbit%252F10003556%252F%26m%3Dhttps%253A%252F%252Fitem.rakuten.co.jp%252Frabbit%252F10003556%252F", "https://www16.a8.net/0.gif?a8mat=4BIZ52+3PD4AA+2HOM+BW8O1")}},
    ],
}


def home_goods_block(group, lead):
    if not goods_has_links(group):
        return ""
    return f"""<section class="band" style="padding:48px 0">
<div class="wrap stack">
<div class="section-head"><h2>家で食べるなら <span class="tag">PR</span></h2><p>{e(lead)}</p></div>
<div class="goods-grid">{goods_cards(group, only_linked=True)}</div>
</div>
</section>"""


def goods_mini(group, limit=3):
    out = ""
    for g in [g for g in GOODS[group] if g["links"]][:limit]:
        url, px = g["links"]["rakuten"]
        pixel = f'<img border="0" width="1" height="1" src="{e(px)}" alt="">' if px else ""
        out += f"""<article class="goods mini">
<div class="vtags"><span class="tag">{e(g['tag'])}</span></div>
<h3>{e(g['name'])}</h3>
<p>{e(g.get('short') or g['desc'])}</p>
<div class="goods-btns"><a class="button small" href="{e(url)}" target="_blank" rel="sponsored nofollow noopener">楽天市場で見る（PR）</a>{pixel}</div>
</article>"""
    return out


def goods_has_links(group):
    return any(g["links"] for g in GOODS[group])


def goods_cards(group, only_linked=False, limit=None):
    out = ""
    items = [g for g in GOODS[group] if g["links"] or not only_linked]
    for g in items[:limit]:
        btns = ""
        for shop, label in (("rakuten", "楽天市場で見る"), ("amazon", "Amazonで見る")):
            if shop in g["links"]:
                url, px = g["links"][shop]
                pixel = f'<img border="0" width="1" height="1" src="{e(px)}" alt="">' if px else ""
                btns += f'<a class="button small" href="{e(url)}" target="_blank" rel="sponsored nofollow noopener">{label}（PR）</a>{pixel}'
        sub = " ・ ".join(x for x in (g["ko"], g["maker"]) if x)
        out += f"""<article class="goods">
<div class="vtags"><span class="tag">{e(g['tag'])}</span></div>
<h3>{e(g['name'])}</h3>
{f'<p class="goods-sub">{e(sub)}</p>' if sub else ''}
<p>{e(g['desc'])}</p>
<p class="goods-who">{e(g['who'])}</p>
{f'<div class="goods-btns">{btns}</div>' if btns else ''}
</article>"""
    return out


def prep_boxes(skip=""):
    rows = [
        ("packing.html", "持ち物", "韓国旅行の持ち物", "キャリーケースの大きさ、変換プラグ、持ち帰れない食品の注意。"),
        ("esim.html", "通信", "韓国のeSIMの選び方", "データ専用か番号付きか、容量と日数の選び方。"),
        ("arex.html", "空港から", "仁川空港からソウルへの行き方", "空港鉄道の直通列車と一般列車の違い。"),
        ("tmoney.html", "交通", "交通カード「T-money」の準備", "買える場所、チャージのしかた、使い方。"),
    ]
    return "".join(
        f'<a class="lvbox" href="{h}"><span class="tag">{e(t)}</span><span class="title">{e(n)}</span><span class="meta">{e(m)}</span><span class="more">読む →</span></a>'
        for h, t, n, m in rows if h != skip)


def prep_section(wash=False):
    return f"""<section class="band{' wash' if wash else ''}">
<div class="wrap stack">
<div class="section-head"><h2>旅の準備</h2><p>出発の前に用意しておくものをまとめています。</p></div>
<div class="lvboxes">{prep_boxes()}</div>
</div>
</section>"""


def ramyeon_home_block():
    linked = goods_has_links("ramyeon")
    cards = goods_cards("ramyeon", only_linked=True, limit=3) if linked else ""
    pr = '<span class="tag">PR</span>' if linked else ""
    return f"""<section class="band" style="padding:48px 0">
<div class="wrap stack">
<aside class="book-box">
<div>{pr}<strong>家で作るなら</strong><p>店で使われている袋麺は、日本でも買えます。辛さの違いと、店の味に近づける具の入れ方をまとめました。</p></div>
<a class="button" href="ramyeon-home.html">家で作る韓国ラーメンを見る →</a>
</aside>
{f'<div class="goods-grid">{cards}</div>' if cards else ''}
</div>
</section>"""


def build_goods():
    pr = "このページは広告（アフィリエイトのリンク）を含みます。「PR」と書いたボタンは、販売サイトの商品ページを開きます。"
    used = "運営者は、ここに載せた商品をすべて自分で試したわけではありません。商品の説明は、一般に知られている特徴をまとめたものです。"
    body = f"""<section class="band wash tight photo-band" style="--photo:url(img/ramyeon.jpg)">
<div class="wrap stack" style="gap:16px">
<p class="crumbs"><a href="index.html">トップ</a> ／ <a href="ramyeon.html">韓国ラーメン特集</a> ／ 家で作る韓国ラーメン</p>
<h1 class="page-title">家で作る韓国ラーメン</h1>
<p class="lead">韓国のラーメンの店は、袋麺を店の味に仕上げて出します。同じ袋麺は日本でも買えるので、家でも近い味が作れます。定番の8つを、辛さと味の違いでまとめました。食べ比べができるセットも載せています。</p>
<p class="note">情報の確認日 2026年12月29日 ／ {pr if goods_has_links("ramyeon") else ""}{used}</p>
</div>
</section>
<section class="band">
<div class="wrap stack">
<div class="section-head"><h2>定番の袋麺</h2><p>日本で売っているものは、韓国で売っているものと味が少し違うことがあります。</p></div>
<div class="goods-grid">{goods_cards("ramyeon")}</div>
</div>
</section>
<section class="band wash">
<div class="wrap prose flat">
<h2>店の味に近づける作り方</h2>
<ul>
<li><strong>水の量と時間は、袋に書かれたとおりにします。</strong> 韓国の袋麺は、水が多いと味がぼやけます。</li>
<li><strong>小さい鍋で1人前ずつ作ります。</strong> 韓国では、鍋のまま食卓に出して食べる人も多いです。</li>
<li><strong>具を足します。</strong> ラーメン特集の店で使われている具は、卵、ねぎ、餅、餃子、チーズ、豆もやしです。卵は、最後に落としてあまり混ぜないと、スープがにごりません。</li>
<li><strong>ご飯を入れます。</strong> 麺を食べたあとのスープにご飯を入れるのが、韓国の定番の食べ方です。</li>
</ul>
<h2>店で食べるなら</h2>
<p>袋麺を店の味に仕上げて出す店は、<a href="ramyeon.html">韓国ラーメン特集</a>にまとめています。ハムとソーセージの鍋に麺を入れる料理は、<a href="budae-jjigae.html">プデチゲ特集</a>で紹介しています。</p>
</div>
</section>"""
    page("ramyeon-home.html", f"家で作る韓国ラーメン｜{SITE}", "日本で買える韓国の袋麺8つを、辛さと味の違いでまとめました。店の味に近づける作り方も紹介します。", body, image="img/ramyeon.jpg")

    body = f"""<section class="band wash tight">
<div class="wrap stack" style="gap:16px">
<p class="crumbs"><a href="index.html">トップ</a> ／ 旅の準備 ／ 韓国旅行の持ち物</p>
<h1 class="page-title">韓国旅行の持ち物</h1>
<p class="lead">このサイトは、市場や路地の店を歩いて回る旅を案内しています。その旅で役に立つ持ち物を、理由と一緒にまとめました。</p>
<p class="note">情報の確認日 2026年12月29日 ／ {pr if goods_has_links("packing") else ""}{used} 飛行機と持ち込みの決まりは変わることがあるので、航空会社と公的な案内で確かめてください。</p>
</div>
</section>
<section class="band">
<div class="wrap stack">
<div class="section-head"><h2>持ち物の一覧</h2><p>パスポートや財布など、どの旅行でもいるものは省いています。</p></div>
<div class="goods-grid">{goods_cards("packing")}</div>
</div>
</section>
<section class="band wash">
<div class="wrap stack">
<div class="section-head"><h2>あわせて準備するもの</h2></div>
<div class="lvboxes">{prep_boxes(skip="packing.html")}</div>
</div>
</section>"""
    page("packing.html", f"韓国旅行の持ち物｜{SITE}", "市場や路地を歩いて回る韓国旅行で役に立つ持ち物を、理由と一緒にまとめました。変換プラグ、キャリーケース、持ち帰れない食品の注意。", body)


DRINK_FEATS = {"jeon": "チヂミにはマッコリ", "samgyeopsal": "サムギョプサルには焼酎", "pojangmacha": "屋台で飲むお酒", "samhap": "サムハプにはマッコリ",
               "hoe": "刺身には焼酎", "gamjatang": "カムジャタンには焼酎", "chicken": "チキンにはビール", "gopchang": "コプチャンには焼酎", "jokbal": "チョッパルには焼酎やマッコリ", "dakbal": "タッパルには焼酎",
               "dwaeji-galbi": "テジカルビには焼酎", "makgeolli": "マッコリの種類と頼み方"}


def drink_link(f):
    t = DRINK_FEATS.get(f["slug"])
    if not t:
        return ""
    key = next((k for k, *_r in DRINKS if any(sl == f["slug"] for sl, w in _r[5])), "")
    href = f"drink-{key}.html" if key else "drinks.html"
    return f'<p class="small" style="margin:4px 0 12px"><a class="text-link" href="{href}">{e(t)}：合うお酒を見る →</a></p>'


DRINKS = [
    ("soju", "焼酎（ソジュ）", "소주", "緑の瓶のお酒",
     "韓国でいちばん飲まれているお酒です。緑色の小さい瓶（360ml）に入っていて、小さいグラスで飲みます。アルコールは16〜17度くらいのものが多く、日本の焼酎より低めで、少し甘みがあります。水やお湯で割らず、そのまま冷やして飲みます。",
     "チャミスル、チョウムチョロム、セロなどが全国で売られています。地域ごとの銘柄もあり、釜山ではテソン、済州島ではハルラサンをよく見かけます。果物の味がついた甘い焼酎もあります。",
     [("samgyeopsal", "脂の多い豚ばら肉を焼いて、冷たい焼酎を飲む。韓国でいちばん定番の組み合わせです。"),
      ("gopchang", "牛の小腸は脂が多いので、すっきりした焼酎がよく合うと言われます。"),
      ("hoe", "韓国では、刺身には日本酒ではなく焼酎を合わせるのがふつうです。"),
      ("dwaeji-galbi", "甘いたれの豚カルビに、甘みの少ない焼酎を合わせます。"),
      ("jokbal", "豚足はこってりしているので、焼酎でさっぱりさせます。"),
      ("gamjatang", "骨つきの豚肉の鍋を囲んで焼酎を飲むのは、韓国の夜の定番の1つです。"),
      ("gukbap", "スープのご飯と一緒に焼酎を少し飲む「パンジュ」という習慣があります。")],
     [("소주 한 병 주세요", "ソジュ ハンビョン ジュセヨ", "焼酎を1本ください"), ("참이슬로 주세요", "チャミスルロ ジュセヨ", "チャミスルでください"), ("잔 하나 더 주세요", "チャン ハナ ト ジュセヨ", "グラスをもう1つください")]),
    ("makgeolli", "マッコリ", "막걸리", "米の白いお酒",
     "米を発酵させて作る、白くにごったお酒です。アルコールは6度くらいで、少し甘く、弱い炭酸があります。下に白い部分がたまるので、瓶をゆっくり逆さにして混ぜてから開けます。やかんや大きい器に入れて出す店もあります。",
     "火を入れていない「生（セン）マッコリ」は、味がよいかわりに日持ちが短いお酒です。地域ごとに銘柄があり、ソウルでは長寿（チャンス）マッコリをよく見かけます。栗、とうもろこし、ゆずなどの味がついたものもあります。",
     [("jeon", "チヂミとマッコリは、韓国で「雨の日に食べたくなる」と言われる組み合わせです。"),
      ("makgeolli", "いろいろなマッコリを選べる店と、全州のお膳の店をまとめた特集です。"),
      ("samhap", "発酵させたえいとマッコリの組み合わせは「ホンタク」と呼ばれます。"),
      ("jokbal", "豚足や緑豆のチヂミを出す市場の店では、マッコリを合わせる人も多いです。")],
     [("막걸리 한 병 주세요", "マッコルリ ハンビョン ジュセヨ", "マッコリを1本ください"), ("달지 않은 걸로 주세요", "タルジ アヌン ゴルロ ジュセヨ", "甘くないものをください"), ("파전 하나 주세요", "パジョン ハナ ジュセヨ", "ねぎのチヂミを1つください")]),
    ("beer", "ビール", "맥주", "軽い味のビール",
     "カス、テラ、ケリー、クラウドなどの銘柄があります。日本のビールより軽い味のものが多く、辛い料理と一緒に飲みやすいです。チキンとビールの組み合わせは「チメク」と呼ばれます。",
     "ビールに焼酎を少し入れて飲む「ソメク」という飲み方もあります。飲みやすいぶん酔いやすいので、試すときは少しずつにしてください。",
     [("chicken", "揚げたチキンとビールの「チメク」は、韓国の夜の定番です。"),
      ("dakbal", "とても辛い鶏の足には、冷たいビールを合わせる人が多いです。"),
      ("pojangmacha", "屋台では、ビールか焼酎を1本頼んで、つまみを選びます。"),
      ("tteokbokki", "辛いトッポッキと天ぷらに、ビールを合わせる店もあります。")],
     [("맥주 한 병 주세요", "メクチュ ハンビョン ジュセヨ", "ビールを1本ください"), ("생맥주 있어요?", "センメクチュ イッソヨ", "生ビールはありますか"), ("오백 하나 주세요", "オベク ハナ ジュセヨ", "生ビール（500ml）を1つください")]),
    ("cheongha", "清河・百歳酒・果実酒", "청하・백세주・과실주", "焼酎より軽いお酒",
     "焼酎が強いと感じる人に向いたお酒です。清河（チョンハ）は、日本酒に近いすっきりした味で、アルコールは13度くらいです。百歳酒（ペクセジュ）は、薬草を使った少し甘いお酒です。",
     "果実酒では、黒いきいちごの覆盆子酒（ポップンジャジュ）、梅のお酒などがあります。甘くて飲みやすいお酒です。",
     [("hoe", "刺身に焼酎は強い、という人は、すっきりした清河を選べます。"),
      ("ganjang-gejang", "しょうゆ漬けのかにの濃い味に、軽いお酒を合わせます。"),
      ("gul", "かきなどの貝には、すっきりしたお酒が合うと言われます。"),
      ("agujjim", "辛いあんこうの蒸しものには、甘みのあるお酒を合わせる人もいます。")],
     [("청하 한 병 주세요", "チョンハ ハンビョン ジュセヨ", "清河を1本ください"), ("백세주 있어요?", "ペクセジュ イッソヨ", "百歳酒はありますか"), ("복분자주 있어요?", "ポップンジャジュ イッソヨ", "覆盆子酒はありますか")]),
    ("traditional", "伝統の蒸留酒", "증류식 소주", "度数の高い焼酎",
     "緑の瓶の焼酎とは別に、米などを蒸留して作る昔ながらの焼酎があります。安東（アンドン）焼酎が知られていて、アルコールは20度台から40度台まであります。香りが強く、値段も高めです。",
     "伝統酒を集めたバーや、醸造所が開いている店で飲めます。度数が高いので、少しずつ飲むお酒です。",
     [("makgeolli", "マッコリの店特集の「新しいマッコリの店」は、伝統のお酒を広くそろえています。"),
      ("samhap", "においの強いえいの料理には、香りの強い伝統のお酒を合わせる店もあります。")],
     [("전통주 추천해 주세요", "チョントンジュ チュチョネ ジュセヨ", "伝統のお酒をすすめてください"), ("잔으로도 돼요?", "チャヌロド テヨ", "グラス1杯でも頼めますか"), ("도수가 몇 도예요?", "トスガ ミョット エヨ", "アルコールは何度ですか")]),
]
DRINK_IMG = {"soju": ("img/drink-soju2.jpg", "earthtrip / Pixabay"), "beer": ("img/drink-beer.jpg", "Tetiana Padurets / Unsplash"), "makgeolli": ("img/makgeolli.jpg", "macintoy / Pixabay")}
DRINK_NOTE = '<strong>お酒は20歳になってから。</strong> 飲みすぎに気をつけて、自分のペースで楽しんでください。妊娠中や授乳中の飲酒、飲酒運転はやめましょう。'


def build_drinks(feats):
    by = {f["slug"]: f for f in feats}
    has_goods = "drinks" in GOODS and goods_has_links("drinks")
    goods = ""
    if has_goods:
        goods = f"""<section class="band">
<div class="wrap stack">
<div class="section-head"><h2>家で飲むなら <span class="tag">PR</span></h2><p>日本で買える韓国のお酒です。お酒は20歳になってから。運営者は飲んでいません。値段や度数は販売ページで確かめてください。{GOODS_PR}</p></div>
<div class="goods-grid mini">{goods_mini("drinks", limit=6)}</div>
</div>
</section>"""
    # 一覧
    cards = ""
    for key, name, ko, tag, d1, d2, pairs, ph in DRINKS:
        pairs = [(s, w) for s, w in pairs if s in by]
        dishes = "、".join(by[s]["crumb"] for s, w in pairs[:4])
        ph_img = f'<a class="goods-photo" href="drink-{key}.html" style="background-image:url({DRINK_IMG[key][0]})" aria-hidden="true" tabindex="-1"></a>' if key in DRINK_IMG else ""
        cards += f"""<article class="goods">
{ph_img}
<div class="vtags"><span class="tag">{e(tag)}</span></div>
<h3><a href="drink-{key}.html">{e(name)}</a></h3>
<p class="goods-sub" lang="ko">{e(ko)}</p>
<p>{e(d1)}</p>
<p class="goods-who">合う料理：{e(dishes)}</p>
<div class="goods-btns"><a class="button small" href="drink-{key}.html">{e(name.split('（')[0])}に合う料理と店を見る →</a></div>
</article>"""
    body = f"""<section class="band wash tight photo-band" style="--photo:url(img/drinks-cheers.jpg)">
<div class="wrap stack" style="gap:16px">
<p class="crumbs"><a href="index.html">トップ</a> ／ 韓国のお酒の基本</p>
<h1 class="page-title">韓国のお酒の基本</h1>
<p class="lead">焼酎（ソジュ）、マッコリ、ビール。韓国の店で出てくるお酒を5つに分けました。それぞれのページで、合う料理と、その料理が食べられる店を紹介しています。</p>
<p class="note">{DRINK_NOTE} 情報の確認日 2026年12月29日。写真：The Creativv / Unsplash（イメージです）{'　このページは広告（アフィリエイトのリンク）を含みます。' if has_goods else ''}</p>
</div>
</section>
<section class="band">
<div class="wrap stack">
<div class="section-head"><h2>お酒を選ぶ</h2><p>度数は目安です。銘柄によって違います。</p></div>
<div class="goods-grid">{cards}</div>
</div>
</section>
{goods}
<section class="band wash">
<div class="wrap prose flat">
<h2>店での頼み方</h2>
<ul>
<li><strong>瓶で頼みます。</strong> 焼酎、マッコリ、ビールは、1本ずつ瓶で頼むのがふつうです。グラスは人数ぶん出てきます。</li>
<li><strong>銘柄を聞かれることがあります。</strong> 決まっていなければ、冷蔵庫を指さして選べます。</li>
<li><strong>お酒を飲まなくても入れます。</strong> 屋台やお酒が中心の店をのぞけば、料理だけで問題ありません。「술은 안 마셔요（スルン アン マショヨ）」で「お酒は飲みません」と伝えられます。</li>
<li><strong>値段は店で違います。</strong> 書かれていないときは、頼む前に聞くと安心です。</li>
</ul>
<h2>知っておくと楽な習慣</h2>
<p>韓国では、相手のグラスに注ぎ合う、年上の人の前では横を向いて飲む、といった習慣があると言われます。旅行者が知らなくても困ることはまずありません。すすめられても、飲めないときは断って大丈夫です。</p>
<h2>年齢の決まり</h2>
<p>日本では、お酒は20歳からです。韓国では、19歳になる年の1月1日から飲めると定められています。若く見える人は、店で身分証（パスポート）を見せるよう言われることがあります。決まりは変わることがあるので、最新の情報は公的な案内で確かめてください。</p>
<h2>日本に持ち帰るとき</h2>
<ul>
<li><strong>免税で持ち帰れるのは、20歳以上の人1人につき3本までです</strong>（1本760mlとして数えます）。これを超えると税金がかかります。くわしくは、<a href="https://www.customs.go.jp/kaigairyoko/menzei.htm" target="_blank" rel="noopener">税関の「海外旅行者の免税範囲」</a>を見てください。</li>
<li><strong>お酒は預ける荷物に入れます。</strong> 液体は、機内に持ち込める量に決まりがあります。度数の高いお酒は、預けられる量にも決まりがあるので、航空会社の案内で確かめてください。</li>
<li><strong>生マッコリは持ち帰りに向きません。</strong> 日持ちが短く、冷やしておく必要があります。持ち帰るなら、火を入れた常温のものを選びます。</li>
</ul>
</div>
</section>"""
    page("drinks.html", f"韓国のお酒の基本｜{SITE}", "焼酎（ソジュ）、マッコリ、ビールなど、韓国の店で出てくるお酒の違いと頼み方、合う料理、日本に持ち帰るときの決まりをまとめました。", body, image="img/drinks-cheers.jpg")

    # お酒ごとの詳細
    for key, name, ko, tag, d1, d2, pairs, ph in DRINKS:
        short = name.split("（")[0]
        pairs = [(s, w) for s, w in pairs if s in by]
        dish = "".join(
            f'<a class="dish" href="#p-{s}">{f"<span class=thumb{photo_style(by[s], 800)}></span>" if by[s].get("image") else "<span class=thumb></span>"}<strong>{e(by[s]["crumb"])}</strong><span>{len(by[s]["shops"])}軒</span></a>'
            for s, w in pairs)
        secs = ""
        total = 0
        for i, (s, w) in enumerate(pairs):
            f = by[s]
            cand = sorted(f["shops"], key=lambda x: (shop_level(f, x) or 9, -len([v for v in x.get("videos", []) if v.get("embed", True)])))
            cand = [x for x in cand if any(v.get("embed", True) for v in x.get("videos", []))][:3]
            total += len(cand)
            secs += f"""<section class="band{' wash' if i % 2 == 0 else ''}" id="p-{s}">
<div class="wrap stack">
<div class="section-head"><h2>{e(f['crumb'])} × {e(short)}</h2><p>{e(w)}</p></div>
<div class="vcards">{"".join(vcard(f, x, x.get("find", "").split("。")[0]) for x in cand)}</div>
<a class="text-link" href="{s}.html">{e(f['title'])}の{len(f['shops'])}軒をすべて見る →</a>
</div>
</section>"""
        prow = "".join(f'<tr><td lang="ko">{e(a)}</td><td>{e(b)}</td><td>{e(c)}</td></tr>' for a, b, c in ph)
        others = "".join(f'<a class="chip-link" href="drink-{k}.html">{e(n.split("（")[0])}</a>' for k, n, *_ in DRINKS if k != key)
        di = DRINK_IMG.get(key)
        head_cls = f'band wash tight photo-band" style="--photo:url({di[0]})' if di else "band wash tight"
        credit_d = f" 写真：{e(di[1])}（イメージです）" if di else ""
        body = f"""<section class="{head_cls}">
<div class="wrap stack" style="gap:16px">
<p class="crumbs"><a href="index.html">トップ</a> ／ <a href="drinks.html">韓国のお酒の基本</a> ／ {e(short)}</p>
<div class="badges"><span class="tag">{e(tag)}</span></div>
<h1 class="page-title">{e(short)}に合う料理と店</h1>
<p class="lead" lang="ko" style="font-weight:700">{e(ko)}</p>
<p class="lead">{e(d1)}</p>
<p class="lead">{e(d2)}</p>
<p class="note">{DRINK_NOTE}{credit_d}</p>
</div>
</section>
<section class="band">
<div class="wrap stack">
<div class="section-head"><h2>{e(short)}に合う料理</h2><p>料理を選ぶと、その料理の店に進みます。店は、それぞれの特集から行きやすい順に3軒まで選んでいます。</p></div>
<div class="dishes">{dish}</div>
</div>
</section>
{secs}
<section class="band">
<div class="wrap prose flat">
<h2>注文のひと言</h2>
<div class="table-scroll"><table class="phrases">
<thead><tr><th>韓国語</th><th>読み方</th><th>意味</th></tr></thead>
<tbody>{prow}</tbody>
</table></div>
<p class="small">一般的な言い方です。合う料理の説明は、韓国でよく言われる組み合わせをまとめたものです。好みで自由に選んでください。</p>
</div>
</section>
<section class="band wash">
<div class="wrap stack">
<div class="section-head"><h2>ほかのお酒</h2></div>
<div class="chips">{others}<a class="chip-link" href="drinks.html">お酒の基本に戻る</a></div>
</div>
</section>"""
        page(f"drink-{key}.html", f"{short}に合う料理と店｜{SITE}", f"韓国の{short}の特徴と、合う料理、その料理が食べられる店を動画つきで紹介します。", body, image=(di[0] if di else (by[pairs[0][0]].get("image", "") if pairs else "")))


def build_planner(feats):
    """選ぶだけで、載せている店からおすすめを出すページ。データはページの中に入れて、外には何も送らない。"""
    import json as _json
    near = {}
    for key, *_ in HOTEL_AREAS:
        for f, s, st, d in area_shops(feats, key):
            near.setdefault(s["id"], {})[key] = [st, int(d.replace(",", "")) if d else 0]
    shops = []
    for f in feats:
        for s in f["shops"]:
            m, l = open_flags(s.get("hours", ""))
            rk, _city = region_of(s, f)
            vs = [v for v in ordered_videos(s) if v.get("embed", True)]
            has_v = bool(vs)
            y = [vs[0]["id"], vs[0].get("start") or 0, vs[0]["channel"], vs[0]["published"]] if vs else None
            shops.append({"i": s["id"], "n": s["name"], "f": f["slug"], "lv": shop_level(f, s) or 2, "h": s.get("headline", ""),
                          "w": s.get("find", "").split("。")[0] + "。", "t": s.get("hours", ""), "m": int(m), "l": int(l), "r": rk,
                          "a": near.get(s["id"], {}), "v": int(has_v), "y": y})
    fl = [{"s": f["slug"], "c": f["crumb"], "k": f.get("kind", "dish"), "n": len(f["shops"])} for f in sorted(feats, key=lambda x: x["order"])]
    areas = [{"k": k, "n": n.replace("釜山・", ""), "r": "busan" if city == "釜山" else "seoul"} for k, n, city, *_ in HOTEL_AREAS]
    regs = [{"k": k, "n": n} for k, n, *_ in REGIONS]
    data = _json.dumps({"shops": shops, "feats": fl, "areas": areas, "regs": regs}, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    seoul_a = "".join(f'<button type="button" class="pchip" data-stay="a:{a["k"]}">{e(a["n"])}</button>' for a in areas if a["r"] == "seoul")
    busan_a = "".join(f'<button type="button" class="pchip" data-stay="a:{a["k"]}">{e(a["n"])}</button>' for a in areas if a["r"] == "busan")
    other_r = "".join(f'<button type="button" class="pchip" data-stay="r:{r["k"]}">{e(r["n"])}</button>' for r in regs if r["k"] not in ("seoul", "busan"))
    dish = "".join(f'<button type="button" class="pchip" data-food="{x["s"]}">{e(x["c"])}</button>' for x in fl if x["k"] != "market")
    market = "".join(f'<button type="button" class="pchip" data-food="{x["s"]}">{e(x["c"])}</button>' for x in fl if x["k"] == "market")
    bf = next((f for f in feats if f["slug"] == "bunsik"), None)
    pcredit = f" 写真：{e(bf['image_credit'])}（イメージです）" if bf and bf.get("image_credit") else ""
    body = f"""<section class="band wash tight photo-band" style="--photo:url(img/bunsik.jpg)">
<div class="wrap stack" style="gap:16px">
<p class="crumbs"><a href="index.html">トップ</a> ／ 韓国で、何食べる？</p>
<p class="eyebrow">選ぶだけで、すぐおすすめします</p>
<h1 class="page-title">韓国で、何食べる？</h1>
<p class="lead">泊まる場所と、食べたいものを教えてください。{len(shops)}軒の中から、あなたに合う店を、動画つきでおすすめします。</p>
<p class="note">選んだ内容は、どこにも送りません。出てくるのは、韓国の地図アプリと動画で確かめた店だけです。現地では確かめていないので、行く前に地図アプリで営業時間を確かめてください。{pcredit}</p>
</div>
</section>
<section class="band">
<div class="wrap stack" id="planner">
<div class="pstep">
<h2><span class="pnum">1</span>泊まる場所</h2>
<p class="small">決まっていなければ、「エリアは決めていない」を選んでください。</p>
<p class="plabel">ソウル</p>
<div class="chips">{seoul_a}<button type="button" class="pchip" data-stay="r:seoul">エリアは決めていない</button></div>
<p class="plabel">釜山</p>
<div class="chips">{busan_a}<button type="button" class="pchip" data-stay="r:busan">エリアは決めていない</button></div>
<p class="plabel">ほかの地域</p>
<div class="chips">{other_r}</div>
</div>
<div class="pstep">
<h2><span class="pnum">2</span>食べたいもの <span class="small" id="pcount">（5つまで）</span></h2>
<p class="plabel">料理</p>
<div class="chips">{dish}</div>
<p class="plabel">市場</p>
<div class="chips">{market}</div>
</div>
<div class="pstep">
<h2><span class="pnum">3</span>韓国は何回目ですか</h2>
<p class="small">回数によって、おすすめする店が変わります。3回目までの人には、Lv.1とLv.2（駅から近くて入りやすい店）を先におすすめします。4回以上の人には、Lv.3（路地の奥や、韓国語だけの店）を先におすすめします。合う店が少ないときは、ほかのレベルの店もおすすめします。</p>
<div class="chips" id="plv"><button type="button" class="pchip on" data-lv="2">はじめて〜3回目（入りやすい店を先に）</button><button type="button" class="pchip" data-lv="3">4回以上（Lv.3の店を先に）</button></div>
</div>
<div class="pstep">
<h2><span class="pnum">4</span>時間</h2>
<div class="chips" id="ptime"><button type="button" class="pchip on" data-time="">こだわらない</button><button type="button" class="pchip" data-time="m">朝8時までに開く店</button><button type="button" class="pchip" data-time="l">夜12時を過ぎても開く店</button></div>
</div>
<a href="#presult" id="pjump" class="pjump" hidden>おすすめを見る ↓</a>
<div id="presult" class="stack" aria-live="polite"><p class="small">泊まる場所と食べたいものを選ぶと、ここでおすすめします。</p></div>
<noscript><p class="note">この機能は、ブラウザのJavaScriptを使います。使えない場合は、<a href="features.html">特集の一覧</a>から探してください。</p></noscript>
</div>
</section>
{prep_section(wash=True)}
<script type="application/json" id="pdata">{data}</script>
<script>
(function(){{
var D=JSON.parse(document.getElementById('pdata').textContent),root=document.getElementById('planner'),out=document.getElementById('presult');
var st={{stay:'',foods:[],time:'',lv:2}};
var F={{}};D.feats.forEach(function(f){{F[f.s]=f}});
var AN={{}};D.areas.forEach(function(a){{AN[a.k]=a}});
var RN={{}};D.regs.forEach(function(r){{RN[r.k]=r.n}});
function esc(s){{return String(s).replace(/[&<>"]/g,function(c){{return {{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}}[c]}})}}
function rank(s){{
  var kind=st.stay.charAt(0),key=st.stay.slice(2);
  if(kind==='a'){{ if(s.a[key]) return [0,s.a[key][1]||9999]; if(s.r===AN[key].r) return [1,0]; return null; }}
  return s.r===key?[1,0]:null;
}}
function card(s,rk){{
  var key=st.stay.slice(2),badge='';
  if(rk[0]===0) badge='<span class="tag">'+esc(AN[key].n)+'から近い</span>'; 
  else badge='<span class="tag ghost">'+esc(RN[s.r])+'</span>';
  if(s.lv>st.lv) badge+='<span class="tag warn">少しむずかしい</span>';
  var tm=(s.m?'<span class="tag ghost">朝から</span>':'')+(s.l?'<span class="tag ghost">深夜まで</span>':'');
  var vid='';
  if(s.y){{ var mm=s.y[1]?(Math.floor(s.y[1]/60)+'分'+(s.y[1]%60)+'秒ごろから'):''; vid='<div class="video-frame"><iframe src="https://www.youtube-nocookie.com/embed/'+s.y[0]+(s.y[1]?'?start='+s.y[1]:'')+'" title="'+esc(s.n)+'が登場する動画" loading="lazy" allow="accelerometer; clipboard-write; encrypted-media; gyroscope; picture-in-picture" allowfullscreen referrerpolicy="strict-origin-when-cross-origin"></iframe></div><span class="vcap">動画：'+esc(s.y[2])+'（'+esc(s.y[3])+'）'+(mm?' ・ '+mm:'')+'</span>'; }}
  return '<article class="pcard">'+vid+'<div class="vtags"><span class="lv lv'+s.lv+'">Lv.'+s.lv+'</span>'+badge+tm+'</div>'
   +'<h4><a href="shop-'+s.i+'.html">'+esc(s.n)+'</a></h4><p class="phead">'+esc(s.h)+'</p><p>'+esc(s.w)+'</p><p class="ptimes">'+esc(s.t)+'</p>'
   +'<a class="pcard-btn" href="shop-'+s.i+'.html">'+(s.v?'動画と行き方を見る →':'行き方を見る →')+'</a></article>';
}}
function render(){{
  root.querySelectorAll('[data-stay]').forEach(function(b){{b.classList.toggle('on',b.dataset.stay===st.stay)}});
  root.querySelectorAll('[data-food]').forEach(function(b){{b.classList.toggle('on',st.foods.indexOf(b.dataset.food)>=0)}});
  root.querySelectorAll('[data-time]').forEach(function(b){{b.classList.toggle('on',b.dataset.time===st.time)}});
  root.querySelectorAll('[data-lv]').forEach(function(b){{b.classList.toggle('on',+b.dataset.lv===st.lv)}});
  document.getElementById('pcount').textContent='（'+st.foods.length+' / 5）';
  if(!st.stay||!st.foods.length){{document.getElementById('pjump').hidden=true;out.innerHTML='<p class="small">'+(!st.stay?'まず、泊まる場所を選んでください。':'食べたいものを選んでください。')+'</p>';return}}
  var kind=st.stay.charAt(0),key=st.stay.slice(2),place=kind==='a'?AN[key].n:RN[key];
  var h='<div class="section-head"><h2>'+esc(place)+'からのおすすめ</h2><p>回数に合うレベルの店を先に、その中で近い店から順に、料理ごとに3軒までおすすめしています。「近い」は、泊まるエリアの駅が最寄りの店です。店と店のあいだの移動時間は計算していません。</p></div>';
  var total=0;
  st.foods.forEach(function(slug){{
    var f=F[slug],all=D.shops.filter(function(s){{return s.f===slug}});
    var c=all.map(function(s){{return [s,rank(s)]}}).filter(function(x){{return x[1]&&(!st.time||x[0][st.time])}});
    var pref=st.lv===3?[2,1,0]:[0,1,2];
    function sc(x){{return pref[x[0].lv-1]+(x[1][0]===0?0:1.5)}}
    c.sort(function(a,b){{return sc(a)-sc(b)||a[1][1]-b[1][1]}});
    var fit=c.filter(function(x){{return x[0].lv<=st.lv}}).length;
    h+='<div class="pgroup"><h3>'+esc(f.c)+'</h3>';
    if(c.length){{ total+=Math.min(3,c.length); h+='<div class="pcards">'+c.slice(0,3).map(function(x){{return card(x[0],x[1])}}).join('')+'</div>'
      +(fit<Math.min(3,c.length)?'<p class="note">入りやすい店（Lv.1・Lv.2）が'+fit+'軒だけなので、Lv.3の店もおすすめしています。「少しむずかしい」の印が付いた店です。</p>':'')+'<a class="pmore" href="'+slug+'.html"><span>条件に合う店は<strong>'+c.length+'軒</strong>あります</span><span class="pmore-btn">'+esc(f.c)+'の特集で全部見る →</span></a>'; }}
    else {{
      var inPlace=all.filter(function(s){{return rank(s)}}).length,why;
      if(!inPlace){{ var rs={{}};all.forEach(function(s){{rs[RN[s.r]]=1}}); why='この地域には、載せている店がありません。載せているのは '+esc(Object.keys(rs).join('、'))+' の店です。'; }}
      else why='この地域に'+inPlace+'軒ありますが、時間の条件に合いません。「こだわらない」にしてみてください。';
      h+='<a class="pmore" href="'+slug+'.html"><span>'+why+'</span><span class="pmore-btn">'+esc(f.c)+'の特集を見る →</span></a>';
    }}
    h+='</div>';
  }});
  if(kind==='a') h+='<p><a class="button" href="stay-'+key+'.html">'+esc(place)+'のエリアの案内を見る →</a></p>';
  out.innerHTML=h;
  var pj=document.getElementById('pjump'); pj.hidden=false; pj.textContent='おすすめを見る（'+total+'軒）↓';
  try{{history.replaceState(null,'',location.pathname+'#'+[st.stay,st.foods.join(','),st.time,st.lv].join('|'))}}catch(e){{}}
}}
root.addEventListener('click',function(ev){{
  var b=ev.target.closest('.pchip'); if(!b) return;
  if(b.dataset.stay!==undefined) st.stay=b.dataset.stay;
  else if(b.dataset.food!==undefined){{ var i=st.foods.indexOf(b.dataset.food); if(i>=0) st.foods.splice(i,1); else if(st.foods.length<5) st.foods.push(b.dataset.food); }}
  else if(b.dataset.time!==undefined) st.time=b.dataset.time;
  else if(b.dataset.lv!==undefined) st.lv=+b.dataset.lv;
  render();
}});
try{{ var p=decodeURIComponent(location.hash.slice(1)).split('|'); if(p.length===4){{ if(/^[ar]:[a-z0-9]+$/.test(p[0])&&(p[0].charAt(0)==='a'?AN[p[0].slice(2)]:RN[p[0].slice(2)])) st.stay=p[0]; st.foods=p[1].split(',').filter(function(x){{return F[x]}}).slice(0,5); if(p[2]==='m'||p[2]==='l') st.time=p[2]; if(/^[123]$/.test(p[3])) st.lv=(+p[3]===3?3:2); }} }}catch(e){{}}
render();
}})();
</script>"""
    page("planner.html", f"韓国で、何食べる？ 泊まる場所と食べたいものから店を探す｜{SITE}", "泊まる場所と食べたい料理を選ぶと、韓国レベルアップに載せている店の中から、近い順におすすめします。", body, image="img/bunsik.jpg")


def build_esim():
    aff = AFF.get("klook_esim")
    href = aff or KLOOK_ESIM_PLAIN
    rel = "sponsored nofollow noopener" if aff else "nofollow noopener"
    aff2 = AFF.get("kkday_esim")
    href2 = aff2 or KKDAY_ESIM_PLAIN
    rel2 = "sponsored nofollow noopener" if aff2 else "nofollow noopener"
    body = f"""<section class="band wash tight">
<div class="wrap stack" style="gap:16px">
<p class="crumbs"><a href="index.html">トップ</a> ／ 旅の準備 ／ 韓国のeSIMの選び方</p>
<h1 class="page-title">韓国のeSIMの選び方</h1>
<p class="lead">このサイトの店は、韓国の地図アプリで場所を確かめながら行くことを前提にしています。そのために必要な、スマホの通信の準備をまとめました。</p>
<p class="note">情報の確認日 2026年12月19日 ／ このページは広告（アフィリエイトのリンク）を含みます。運営者は、紹介しているeSIMを自分では使っていません。条件は各社の公式ページの記載をまとめたものです。</p>
</div>
</section>
<section class="band">
<div class="wrap prose flat">
<h2>eSIMとは</h2>
<p>eSIMは、カードを差し替えずに、スマホに通信のプランを追加できる仕組みです。日本で使っているSIMはそのままにして、韓国用のデータ通信だけを足せます。空港のカウンターに並ばなくてよく、出発前に日本で準備できます。</p>

<h2>買う前に確かめる3つ</h2>
<ul>
<li><strong>スマホがeSIMに対応しているか</strong>：対応していない機種があります。販売ページの対応機種の一覧で確かめてください。</li>
<li><strong>SIMロックがかかっていないか</strong>：数年前までに携帯会社で買ったスマホは、SIMロックの解除が必要なことがあります。契約している携帯会社のページで確かめられます。</li>
<li><strong>データ通信だけで足りるか</strong>：安いeSIMのほとんどは、データ通信だけで、韓国の電話番号は付きません。次の項目で説明します。</li>
</ul>

<h2>データ専用か、韓国の番号付きか</h2>
<p>地図、検索、翻訳、LINEなどは、データ専用のeSIMで使えます。食べ歩きの旅行なら、多くの人はこれで足ります。</p>
<p>韓国の電話番号（010で始まる番号）があると便利なのは、人気の店の順番待ちです。店の前のタブレットに電話番号を入れて登録する方式が広がっていて、韓国の番号が必要です。番号がないときは、店の人に伝えれば、紙の番号札などで対応してくれる店が多いと言われています。</p>
<div class="phrase-list"><p><strong>전화번호 없어요</strong>（チョナボノ オプソヨ）＝電話番号がありません</p></div>
<p>韓国の番号が付くのは、韓国の通信会社が旅行者向けに出しているeSIMやSIMです。パスポートでの確認が必要で、データ専用のものより手続きが増えます。「番号付き」と書いてあっても、発信できない、SMSは受信だけ、といった条件があるので、通話、SMS、本人認証のそれぞれについて、何ができるかを販売ページで確かめてください。</p>

<h2>容量と日数の選び方</h2>
<ul>
<li><strong>地図、検索、LINEが中心</strong>：1日1GBほどの決まった容量のプランが目安です。</li>
<li><strong>写真や動画をたくさん送る、動画を見る</strong>：容量の大きいプランか、無制限のプランが向いています。</li>
<li><strong>「無制限」の条件</strong>：一定の量を使うと速度が落ちるプランがあります。「高速で使える量」と「そのあとの速度」を見てください。</li>
<li><strong>日数の数え方</strong>：買った日からではなく、韓国の回線につながった時点から数えるものが多いです。24時間ごとか、日付ごとかも商品で違います。</li>
<li><strong>テザリング</strong>：同行者やパソコンと共有したい場合は、できるかどうかを確かめてください。</li>
</ul>

<h2>例：Klookの韓国eSIM <span class="tag">PR</span></h2>
<p>旅行の予約サイトKlook（クルック）が販売している韓国用のeSIMです。公式ページ（英語版、2026年12月19日に確認）には、次のように書かれています。</p>
<ul>
<li>韓国の通信会社SKテレコムの回線を使う</li>
<li>Klookのアプリ、QRコード、手入力のいずれかでスマホに入れる</li>
<li>出発前に入れておける。日数と容量は、現地の回線につながった時点から始まる</li>
<li>テザリングができる</li>
<li>つなぐ前にキャンセルすれば全額が返金される。つないだあとの返金は、使った量などによる</li>
<li>レビューは5点中4.6点（3万3千件以上）</li>
</ul>
<p>日数と容量の組み合わせで値段が変わります。プランの多くはデータ専用で、韓国の電話番号は付きません。最新の値段と条件は、リンク先で確かめてください。</p>
<p><a class="button" href="{href}" target="_blank" rel="{rel}">Klookで韓国のeSIMを見る（PR）</a></p>

<h2>例：KKdayの韓国eSIM <span class="tag">PR</span></h2>
<p>旅行の予約サイトKKday（ケーケーデイ）が販売している韓国用のeSIMです。販売ページ（2026年12月19日に確認）には、次のように書かれています。</p>
<ul>
<li>韓国の通信会社SKテレコムの回線を使う（4G/LTE）</li>
<li>買うとQRコードが届き、それを読み取ってスマホに入れる</li>
<li>テザリングができる</li>
<li>一部のプランには、010で始まる韓国の電話番号が付く。音声通話とSMSが使えるが、本人認証のサービスには使えない</li>
<li>買ったあとのキャンセルと返金はできない</li>
<li>評価は5点中4.6点（販売数3千件以上）</li>
</ul>
<p>1日ごとの容量、合計の容量、無制限からプランを選びます。番号付きかどうかはプランごとに違うので、選ぶときに確かめてください。</p>
<p><a class="button" href="{href2}" target="_blank" rel="{rel2}">KKdayで韓国のeSIMを見る（PR）</a></p>

<h2>2つの違い</h2>
<div class="table-scroll"><table class="compare">
<thead><tr><th></th><th>Klook</th><th>KKday</th></tr></thead>
<tbody>
<tr><th>回線</th><td>SKテレコム</td><td>SKテレコム</td></tr>
<tr><th>韓国の電話番号</th><td>付かないプランが中心</td><td>付くプランを選べる</td></tr>
<tr><th>キャンセル</th><td>つなぐ前なら全額返金</td><td>買ったあとは不可</td></tr>
<tr><th>入れ方</th><td>アプリ、QRコード、手入力</td><td>QRコード</td></tr>
</tbody></table></div>
<p>店の順番待ちなどで韓国の番号を使いたいならKKdayの番号付きプラン、予定が変わるかもしれないならKlook、という見方ができます。どちらも値段は時期で変わります。</p>

<h2>使うときの流れ</h2>
<ul>
<li><strong>出発前</strong>：Wi-Fiのある場所でeSIMをスマホに入れておきます。入れただけでは日数は始まらない商品が多いですが、販売ページで確かめてください。</li>
<li><strong>韓国に着いたら</strong>：スマホの設定で、韓国用のeSIMをデータ通信に選び、そのeSIMの「データローミング」をオンにします。</li>
<li><strong>日本の回線</strong>：日本で使っているSIMの「データローミング」はオフにしておきます。オンのままだと、日本の携帯会社の海外料金がかかることがあります。</li>
</ul>

<h2>つながったら入れておくアプリ</h2>
<ul>
<li><strong>韓国の地図アプリ（カカオマップ、NAVERマップ）</strong>：韓国では、Googleマップは歩きの道案内などが十分に使えません。このサイトの「地図で見る」のリンクは、カカオマップを開きます。</li>
<li><strong>翻訳アプリ</strong>：メニューを写真で翻訳できるものが便利です。</li>
</ul>
<p>行き先を決めるには、<a href="features.html">特集の一覧</a>か、<a href="seasons.html">季節の特集</a>からどうぞ。</p>
</div>
</section>"""
    page("esim.html", f"韓国のeSIMの選び方｜{SITE}", "韓国旅行のeSIMを、データ専用か番号付きか、容量、日数の数え方で選ぶ方法をまとめました。", body)


# 食べ歩きに便利なホテルのエリア
HOTEL_AREAS = [
    ("jongno3", "鍾路3街", "ソウル", "地下鉄1・3・5号線 鍾路3街駅", "夜の屋台と、古い路地の店を歩いて回りたい人",
     "3つの路線が通っていて、どこへ行くにも乗り換えが少ないエリアです。駅の出口のすぐ前にオレンジ色のテントの屋台が並び、かきのポッサムの路地、あんこうの蒸し煮の店が集まる通りも歩ける距離にあります。夜おそくまで人が多い場所なので、静かに眠りたい人は、駅から少し離れた宿を選ぶほうが安心です。",
     ["鍾路3街の屋台通り", "フンブガ", "ファトン・ポンガ"], ["pojangmacha", "gul", "agujjim"]),
    ("dongdaemun", "東大門・広蔵市場", "ソウル", "地下鉄1・4号線 東大門駅、2・4・5号線 東大門歴史文化公園駅、1号線 鍾路5街駅", "市場の食べ歩きを朝から夜までしたい人",
     "広蔵市場まで歩けるエリアです。緑豆のチヂミ（ピンデトック）の店や、鍾路5街の路地の冷麺の店、冬のぶりを1人分から出す店に行けます。少し南の新堂・青丘のあたりには、昼だけ開くコングクスの店や、生タコの専門店があります。東大門は服の卸売りの街でもあり、夜おそくまで開いている建物が多い場所です。",
     ["スニネ・ピンデトック", "チョンハプ冷麺", "センイルド水産", "ホンタク・モッポチプ", "ノクトン・ポルナクチ"], ["jeon", "naengmyeon", "hoe"]),
    ("myeongdong", "明洞・乙支路", "ソウル", "地下鉄4号線 明洞駅、2号線 乙支路入口駅、3・4号線 忠武路駅", "はじめてのソウルで、宿の選びやすさを優先したい人",
     "ホテルの数がいちばん多く、値段の幅も広いエリアです。明洞そのものは観光客向けの店が中心ですが、歩いて行ける茶洞や忠武路には、会社員が通う古い店が残っています。90年以上続くどじょうのスープの店、かきのポッサムの店、クァメギと刺身の和え物の店がこのあたりです。",
     ["ヨングムオク（湧金屋）", "インチョンチプ", "ヨンドク・フェシクタン", "チョンヘ"], ["chueotang", "gwamegi", "gul"]),
    ("gwanghwamun", "光化門・市庁", "ソウル", "地下鉄5号線 光化門駅、1・2号線 市庁駅", "昼は古い有名店、夜は屋台と、落ち着いて回りたい人",
     "景福宮や徳寿宮に近い、役所と会社の街です。コングクスの有名店、貞洞のチュオタンの店、ビルの地下の餃子のスープの店、景福宮の近くのサムゲタンの店に歩いて行けます。北倉洞には屋台の通りもあります。会社員が多いので、平日の昼はどの店も混みます。週末は広場の行事で道が混むことがあります。",
     ["晋州会館（チンジュフェグァン）", "ナムド食堂", "ピョンアンド・マンドゥチプ", "土俗村（トソクチョン）サムゲタン", "北倉洞の屋台通り"], ["kongguksu", "samgyetang", "tteokguk"]),
    ("seongsu", "聖水（ソンス）", "ソウル", "地下鉄2号線 聖水駅・トゥクソム駅", "カフェや買い物と、町の食堂の両方を楽しみたい人",
     "古い工場の街に、カフェや服の店が増えたエリアです。豚足の店、ソウルの森の近くの鶏の丸焼きの店、あんこうの蒸し煮の店があります。となりの金湖には、地元の人が通う金南市場があります。ホテルの数は多くないので、泊まるなら早めに探すか、2号線でつながる東大門や乙支路に泊まって通う方法もあります。",
     ["聖水チョッパル", "ソウルの森ヌルンジ・トンダク", "ソンス・アグチムタン"], ["geumnam", "jokbal", "chicken"]),
    ("gangnam", "江南（カンナム）", "ソウル", "地下鉄2号線・新盆唐線 江南駅、9号線・新盆唐線 新論峴駅", "漢江の南の店を回りたい人、コンサートや買い物が目的の人",
     "漢江の南にある、会社と繁華街のエリアです。新論峴駅の前のチュオタンの店、宣陵の豆料理の店、新沙や論峴のあんこうの蒸し煮の店、狎鴎亭の餅の店があります。鍾路や明洞など川の北側へは、地下鉄で30分ほどかかります。この特集の店は川の北側に多いので、北側を中心に回るなら、宿も北側のほうが動きやすいです。",
     ["ウォンジョ・ウォンジュ・チュオタン 江南本店", "ピヤンコン・ハルマニ", "アグポンガ・チョムボン 新沙本店"], ["chueotang", "agujjim", "tteok"]),
    ("hongdae", "弘大・合井", "ソウル", "地下鉄2号線・空港鉄道・京義中央線 弘大入口駅、2・6号線 合井駅", "空港からの移動を楽にしたい人、夜おそくまで飲み歩きたい人",
     "仁川空港から空港鉄道で乗り換えなしで着けるエリアです。学生の街で、夜おそくまで店が開いています。となりの合井には冬のぶりの店が集まり、6号線で1駅の望遠には、地元の人でにぎわう望遠市場があります。",
     ["スクソンフェ・ファド", "ハプチョン・クァンアルリ 本店", "アルベギ 合井店"], ["mangwon", "bangeo", "tteokbokki"]),
    ("nampo", "釜山・南浦洞", "釜山", "釜山地下鉄1号線 南浦駅・チャガルチ駅", "釜山で市場と屋台を歩いて回りたい人",
     "釜山駅から地下鉄で2駅のエリアです。チャガルチ市場、富平カントン市場、国際市場が歩ける範囲に集まっています。夜は南浦洞と影島大橋のたもとに屋台が並びます。天然の刺身の店もチャガルチ駅の近くにあります。海雲台のビーチへは、地下鉄で1時間近くかかります。",
     ["南浦洞の屋台通り", "影島大橋の屋台通り", "クムファ・フェッチプ"], ["kkangtong", "namhang", "pojangmacha"]),
    ("gwangalli", "釜山・広安里（クァンアルリ）", "釜山", "釜山地下鉄2号線 広安駅・金蓮山駅", "海のそばに泊まりつつ、町の食堂にも行きたい人",
     "広安大橋が見えるビーチのエリアです。海雲台より町に近く、駅のまわりには地元の人が通う食堂があります。広安駅の近くにはチュオタンを出す町の食堂、となりの水営駅の近くには、冬にクァメギやかきを出す海鮮の居酒屋があります。釜田市場のある西面へは地下鉄2号線で1本、南浦洞へは西面で乗り換えて行きます。",
     ["ウソン食堂", "チャンガ・ヘムルナラ"], ["gwamegi", "chueotang", "bujeon"]),
    ("haeundae", "釜山・海雲台（ヘウンデ）", "釜山", "釜山地下鉄2号線 海雲台駅", "ビーチとホテルの快適さを優先したい人",
     "釜山でいちばん有名なビーチのエリアで、ホテルの数も多い場所です。駅からビーチへ向かう通りのまわりに、24時間のテジクッパの店、朝から開くたらのスープやふぐのスープの店、牛のホルモンを焼く店があります。朝ごはんに困らないエリアです。以前あった海雲台の屋台村は、2024年6月になくなりました。釜田市場のある西面へは地下鉄2号線で30分ほど、南浦洞へは1時間近くかかります。市場や屋台を中心に回るなら、南浦洞か西面のほうが動きやすいです。",
     [], ["gukbap", "haejangguk", "bujeon"]),
]


STAY = {}
AREA_STATIONS = {
    "jongno3": ["鍾路3街駅"],
    "dongdaemun": ["鍾路5街駅", "東大門駅", "東大門歴史文化公園駅", "新堂駅", "青丘駅"],
    "myeongdong": ["明洞駅", "乙支路入口駅", "乙支路3街駅", "忠武路駅", "会賢駅"],
    "gwanghwamun": ["市庁駅", "光化門駅", "景福宮駅"],
    "seongsu": ["聖水駅", "トゥクソム駅", "ソウルの森駅"],
    "gangnam": ["江南駅", "新論峴駅", "宣陵駅", "駅三駅", "新沙駅", "狎鴎亭駅", "論峴駅"],
    "hongdae": ["弘大入口駅", "合井駅", "望遠駅", "上水駅"],
    "nampo": ["南浦駅", "チャガルチ駅"],
    "gwangalli": ["広安駅", "水営駅", "金蓮山駅", "広安里ビーチ"],
    "haeundae": ["海雲台駅"],
}
HOTEL_CARD_IMAGE = "img/stay.jpg"  # 写真：ginlimone / Pixabay（北村の韓屋の路地）
# エリアの写真（ファイル、撮影者、出どころ）
AREA_IMG = {
    "gwangalli": ("img/area-gwangalli.jpg", "gangim", "Pixabay"),
    "haeundae": ("img/area-haeundae.jpg", "guesschoi", "Pixabay"),
    "dongdaemun": ("img/area-dongdaemun.jpg", "Markus Winkler", "Pexels"),
    "nampo": ("img/area-nampo.jpg", "viarami", "Pixabay"),
    "gwanghwamun": ("img/area-gwanghwamun.jpg", "ogoon", "Pixabay"),
    "myeongdong": ("img/area-myeongdong.jpg", "tragrpx", "Pixabay"),
    "seongsu": ("img/area-seongsu.jpg", "oning", "Unsplash"),
    "jongno3": ("img/area-jongno3.jpg", "Jieun Kim", "Unsplash"),
    "gangnam": ("img/area-gangnam.jpg", "Floren Irah", "Unsplash"),
    "hongdae": ("img/area-hongdae.jpg", "Luke Ow", "Unsplash"),
}


# ホテルの予約サイトへのリンク（A8.net経由。行き先はagodaのエリア別のホテル一覧）
# エリアのキー: (リンク, 計測用の画像, ボタンに出す地名)
HOTEL_AFF = {
    "myeongdong": ("https://px.a8.net/svt/ejp?a8mat=4BIZ52+4UG10Y+4X1W+BW8O2&a8ejpredirect=https%3A%2F%2Fwww.agoda.com%2Fja-jp%2Fsearch%3Fcity%3D14690%26area%3D31235",
                   "https://www12.a8.net/0.gif?a8mat=4BIZ52+4UG10Y+4X1W+BW8O2", "明洞"),
    "jongno3": ("https://px.a8.net/svt/ejp?a8mat=4BIZ52+4UG10Y+4X1W+BW8O2&a8ejpredirect=https%3A%2F%2Fwww.agoda.com%2Fja-jp%2Fsearch%3Fpoi%3D23000",
                "https://www11.a8.net/0.gif?a8mat=4BIZ52+4UG10Y+4X1W+BW8O2", "鍾路3街駅のまわり"),
    "dongdaemun": ("https://px.a8.net/svt/ejp?a8mat=4BIZ52+4UG10Y+4X1W+BW8O2&a8ejpredirect=https%3A%2F%2Fwww.agoda.com%2Fja-jp%2Fsearch%3Fcity%3D14690%26area%3D57506",
                   "https://www15.a8.net/0.gif?a8mat=4BIZ52+4UG10Y+4X1W+BW8O2", "東大門"),
    "gwanghwamun": ("https://px.a8.net/svt/ejp?a8mat=4BIZ52+4UG10Y+4X1W+BW8O2&a8ejpredirect=https%3A%2F%2Fwww.agoda.com%2Fja-jp%2Fsearch%3Fcity%3D14690%26area%3D31219",
                    "https://www17.a8.net/0.gif?a8mat=4BIZ52+4UG10Y+4X1W+BW8O2", "光化門"),
    "gangnam": ("https://px.a8.net/svt/ejp?a8mat=4BIZ52+4UG10Y+4X1W+BW8O2&a8ejpredirect=https%3A%2F%2Fwww.agoda.com%2Fja-jp%2Fsearch%3Fcity%3D14690%26area%3D57498",
                "https://www10.a8.net/0.gif?a8mat=4BIZ52+4UG10Y+4X1W+BW8O2", "江南"),
    "gwangalli": ("https://px.a8.net/svt/ejp?a8mat=4BIZ52+4UG10Y+4X1W+BW8O2&a8ejpredirect=https%3A%2F%2Fwww.agoda.com%2Fja-jp%2Fgwangan%2Fmaps%2Fbusan-kr.html",
                  "https://www13.a8.net/0.gif?a8mat=4BIZ52+4UG10Y+4X1W+BW8O2", "広安里"),
    "haeundae": ("https://px.a8.net/svt/ejp?a8mat=4BIZ52+4UG10Y+4X1W+BW8O2&a8ejpredirect=https%3A%2F%2Fwww.agoda.com%2Fja-jp%2Fhaeundae-gu%2Fmaps%2Fbusan-kr.html",
                 "https://www19.a8.net/0.gif?a8mat=4BIZ52+4UG10Y+4X1W+BW8O2", "海雲台"),
    "hongdae": ("https://px.a8.net/svt/ejp?a8mat=4BIZ52+4UG10Y+4X1W+BW8O2&a8ejpredirect=https%3A%2F%2Fwww.agoda.com%2Fja-jp%2Fhongdae%2Fmaps%2Fseoul-kr.html",
                "https://www10.a8.net/0.gif?a8mat=4BIZ52+4UG10Y+4X1W+BW8O2", "弘大"),
    "nampo": ("https://px.a8.net/svt/ejp?a8mat=4BIZ52+4UG10Y+4X1W+BW8O2&a8ejpredirect=https%3A%2F%2Fwww.agoda.com%2Fja-jp%2Fnampo%2Fmaps%2Fbusan-kr.html",
              "https://www18.a8.net/0.gif?a8mat=4BIZ52+4UG10Y+4X1W+BW8O2", "南浦洞"),
}


def area_shops(feats, key):
    """そのエリアの駅が最寄りの掲載店。(特集, 店, 駅, 距離) を駅の順で返す。"""
    out = []
    for st in AREA_STATIONS.get(key, []):
        for f in feats:
            for s in f["shops"]:
                if st in s["find"] and not any(o[1] is s for o in out):
                    m = re.search(re.escape(st) + r"[^。]*?約([\d,]+)m", s["find"])
                    out.append((f, s, st, m.group(1) if m else ""))
    return out


def stay_links(feats, f):
    """この特集の店が近いホテルのエリアへのリンク。"""
    hits = []
    for key, name, *_ in HOTEL_AREAS:
        n = sum(1 for (ff, s, st, d) in area_shops(feats, key) if ff is f)
        if n:
            hits.append((n, key, name))
    if not hits:
        return ""
    hits.sort(key=lambda x: -x[0])
    links = "、".join(f'<a href="hotels.html#{k}">{e(nm)}</a>（{n}軒）' for n, k, nm in hits[:4])
    return f'<p class="stay-link"><strong>泊まる場所で選ぶ</strong>：この特集の店に近いエリアは、{links}です。<a href="hotels.html">ホテルのエリアを比べる →</a></p>'


def hotel_card():
    return f"""<a class="card" href="hotels.html" data-kind="stay" data-lv="">
<span class="thumb" style="--photo:url({HOTEL_CARD_IMAGE})"></span>
<div class="badges"><span class="tag">宿</span></div>
<span class="label">ソウル・釜山 ・ 泊まる場所</span>
<span class="title">食べ歩きに便利なホテルのエリア</span>
<span class="meta">10エリア ・ 確認日 2026年12月19日</span>
<span class="more">特集を読む →</span>
</a>"""


# 地域別のページ。(キー, 名前, 見分ける言葉, 写真, ひとこと, 行き方)
REGIONS = [
    ("seoul", "ソウル", [], "img/region-seoul.jpg",
     "掲載店がいちばん多い街です。泊まるエリアか、料理から探せます。",
     "仁川空港から空港鉄道で1時間ほど。市内は地下鉄で回れます。"),
    ("busan", "釜山", ["釜山"], "img/region-busan.jpg",
     "テジクッパ、刺身、ふぐやしじみのスープなど、海の街の料理がそろいます。",
     "ソウル駅からKTXで2時間半ほどが目安です。市内は地下鉄で回れます。日本からの直行便もあります。"),
    ("gyeonggi", "仁川・京畿道", ["仁川", "議政府", "平沢", "水原"], "img/region-gyeonggi-gate.jpg",
     "ソウルから電車で日帰りできる街です。プデチゲの発祥の地、議政府と松炭があります。",
     "ソウルから地下鉄1号線や水仁・盆唐線などで行けます。街によって1〜2時間かかります。"),
    ("daegu", "大邱", ["大邱"], "img/region-daegu.jpg",
     "市場の屋台と、タロクッパの街です。",
     "ソウル駅からKTXで2時間ほどが目安です。釜山からは1時間ほどです。市内は地下鉄で回れます。"),
    ("jeju", "済州島", ["済州"], "img/region-jeju.jpg",
     "コギククス、トンベゴギ、さばの刺身など、島だけの料理があります。",
     "ソウルの金浦空港から飛行機で1時間ほどが目安です。島の中には地下鉄がないので、バスかタクシー、レンタカーで回ります。"),
    ("jeolla", "全羅道", ["木浦", "羅州", "光州", "長興", "麗水", "全州"], "img/region-jeolla.jpg",
     "ホンオのサムハプの本場です。木浦、羅州、光州、長興、麗水の店を載せています。",
     "ソウルからKTXで2〜3時間ほどが目安です。街と街のあいだは離れていて、車がないと行きにくい店もあります。"),
]


# 地域の写真のクレジット（特集やエリアの写真を使い回していないもの）
REGION_CREDIT = {
    "jeolla": ("nikluv", "Pixabay"),
    "seoul": ("choe", "Pixabay"),
    "daegu": ("hyungname", "Pixabay"),
    "jeju": ("kjw1896314", "Pixabay"),
    "gyeonggi": ("miraebacci", "Pixabay"),
    "busan": ("33284462", "Pixabay"),
}
REGION_PLAN = {
    "busan": ["ミルミョン（小麦の冷たい麺）", "ナッコプセ（たこ・ホルモン・えびの鍋）"],
    "gyeonggi": ["水原のカルビ", "仁川のチャイナタウンのチャジャンミョン"],
    "daegu": ["マクチャン（ホルモン焼き）", "ナプチャクマンドゥ（平たい餃子）", "蒸しカルビ"],
    "jeju": ["黒豚の焼肉"],
    "jeolla": ["全州のビビンバとコンナムルクッパ", "麗水のカンジャンケジャン"],
}
REGION_NEXT = ["江原道（江陵のスンドゥブ、束草のいかのスンデ）", "慶州・浦項"]


def region_of(s, f=None):
    """店の案内文と属性（市場の特集は特集の地域も）から、地域のキーと街の名前を返す。"""
    t = s.get("find", "") + " " + " ".join(str(v) for v in s.get("attrs", {}).values())
    if f and f.get("kind") == "market":
        t += " " + f.get("area", "")
    for key, name, words, *_ in REGIONS:
        for w in words:
            if w in t:
                return key, w
    return "seoul", "ソウル"


def region_file(key):
    return f"region-{key}.html"


def vcard(f, s, meta=""):
    n = shop_level(f, s)
    vs = [v for v in ordered_videos(s) if v.get("embed", True)]
    if vs:
        v = vs[0]
        start = v.get("start")
        src = f"https://www.youtube-nocookie.com/embed/{v['id']}" + (f"?start={start}" if start else "")
        top = f'<div class="video-frame"><iframe src="{src}" title="{e(s["name"])}が登場する動画" loading="lazy" allow="accelerometer; clipboard-write; encrypted-media; gyroscope; picture-in-picture" allowfullscreen></iframe></div>'
        cap = f'<span class="vcap">動画：{e(v["channel"])}（{e(v["published"])}）{" ・ " + mmss(start) + "ごろから" if start else ""}</span>'
    elif f.get("image"):
        top = f'<a class="vthumb" href="shop-{s["id"]}.html"{photo_style(f, 800)} aria-hidden="true" tabindex="-1"></a>'
        cap = '<span class="vcap">写真は特集のイメージです</span>'
    else:
        top, cap = "", ""
    metaline = f'<span class="meta">{e(meta)}</span>' if meta else ""
    return f"""<article class="vcard">
{top}
<div class="vbody">
<div class="vtags"><span class="tag">{e(f['crumb'])}</span>{lv(n) if n else ''}</div>
<a class="title" href="shop-{s['id']}.html">{e(s['name'])}</a>
<span class="meta">{e(s['headline'])}</span>
{metaline}
{cap}
</div>
</article>"""


def build_regions(feats):
    """地域別のページと、その入口のページ。"""
    by_region = {key: [] for key, *_ in REGIONS}
    for f in feats:
        for s in f["shops"]:
            key, city = region_of(s, f)
            by_region[key].append((f, s, city))
    cards = ""
    for key, name, words, img, blurb, access in REGIONS:
        items = by_region[key]
        nfeat = len({f["slug"] for f, s, c in items})
        cards += f'<a class="entry" href="{region_file(key)}" style="--photo:url({img})"><span class="entry-title">{e(name)}</span><span class="entry-text">{len(items)}軒 ・ {nfeat}の特集</span></a>'
        cnt = {}
        for f, s, c in items:
            cnt.setdefault(f["slug"], [f, []])[1].append((s, c))
        groups = sorted(cnt.values(), key=lambda x: -len(x[1]))
        dish = ""
        for f, lst in groups:
            href = f["slug"] + ".html" if key == "seoul" else "#f-" + f["slug"]
            thumb = f"<span class=thumb{photo_style(f, 800)}></span>" if f.get("image") else "<span class=thumb></span>"
            dish += f'<a class="dish" href="{href}">{thumb}<strong>{e(f["crumb"])}</strong><span>{e(name)}に{len(lst)}軒</span></a>'
        n_lv3 = sum(1 for f, s, c in items if shop_level(f, s) == 3)
        cities = []
        for f, s, c in items:
            if c not in cities:
                cities.append(c)
        city_of = "ソウル" if key == "seoul" else ("釜山" if key == "busan" else "")
        stays = "".join(
            f'<a class="lvbox" href="{stay_file(k)}"><span class="tag">泊まる場所</span><span class="title">{e(n.replace("釜山・", ""))}</span><span class="meta">{e(w)}</span><span class="more">{len(area_shops(feats, k))}軒が歩ける →</span></a>'
            for k, n, c, l, w, *_ in HOTEL_AREAS if c == city_of)
        stay_sec = f"""<section class="band wash">
<div class="wrap stack">
<div class="section-head"><h2>泊まるエリアから探す</h2><p>駅ごとの店と、朝や深夜に開く店をまとめています。</p></div>
<div class="lvboxes">{stays}</div>
</div>
</section>""" if stays else ""
        if key == "seoul":
            shop_sec = """<section class="band">
<div class="wrap stack">
<div class="section-head"><h2>ソウルの店の一覧</h2><p>ソウルは店が多いので、このページには並べていません。レベルや特集で絞って見られます。</p></div>
<p><a class="button" href="shops.html">すべての店の一覧を見る →</a></p>
</div>
</section>"""
            fourth = (len([1 for k, n, c, *_ in HOTEL_AREAS if c == "ソウル"]), "の泊まるエリア")
        else:
            multi = len(cities) > 1
            blocks = ""
            for f, lst in groups:
                vc = "".join(vcard(f, s2, c2 if multi else "") for s2, c2 in lst)
                blocks += f'<div class="stack" style="gap:16px" id="f-{f["slug"]}"><h3 class="group-label">{e(f["crumb"])} ・ {len(lst)}軒 <a href="{f["slug"]}.html">特集を見る →</a></h3><div class="vcards">{vc}</div></div>'
            shop_sec = f"""<section class="band">
<div class="wrap stack">
<div class="section-head"><h2>料理ごとの店</h2><p>それぞれの店が登場するYouTubeの動画を、その場で再生できます。</p></div>
{blocks}
</div>
</section>"""
            fourth = (len(cities), "の街")
        others = "".join(
            f'<a class="lvbox" href="{region_file(k)}"><span class="tag">地域</span><span class="title">{e(n)}</span><span class="meta">{e(b)}</span><span class="more">{len(by_region[k])}軒を見る →</span></a>'
            for k, n, w, i, b, a in REGIONS if k != key)
        citytext = "　載せている街：" + e("、".join(cities)) + "。" if len(cities) > 1 else ""
        body = f"""<section class="band wash tight photo-band" style="--photo:url({img})">
<div class="wrap stack" style="gap:16px">
<p class="crumbs"><a href="index.html">トップ</a> ／ <a href="features.html">特集</a> ／ <a href="regions.html">地域の特集</a> ／ {e(name)}</p>
<h1 class="page-title">{e(name)}の店</h1>
<p class="lead">{e(blurb)}</p>
<p class="note">情報の確認日 2026年12月29日 ／ 掲載店は、韓国の地図アプリと動画の情報をもとにしています。現地では確かめていません。{("　写真：" + e(REGION_CREDIT[key][0]) + " / " + e(REGION_CREDIT[key][1])) if key in REGION_CREDIT else ""}</p>
</div>
</section>
<section class="band">
<div class="wrap stack">
<div class="stat-row">
<div class="stat"><strong>{len(items)}</strong><span>軒を載せています</span></div>
<div class="stat"><strong>{nfeat}</strong><span>の特集に店があります</span></div>
<div class="stat"><strong>{n_lv3}</strong><span>軒がLv.3（日本語の情報がほとんどない店）</span></div>
<div class="stat"><strong>{fourth[0]}</strong><span>{fourth[1]}</span></div>
</div>
<p class="area-text wide"><strong>行き方</strong>：{e(access)}{citytext}</p>
</div>
</section>
<section class="band wash">
<div class="wrap stack">
<div class="section-head"><h2>料理で探す</h2><p>{e(name)}に店がある特集です。</p></div>
<div class="dishes">{dish}</div>
</div>
</section>
{shop_sec}
{stay_sec}
{prep_section(wash=not stay_sec)}
<section class="band{' wash' if stay_sec else ''}">
<div class="wrap stack">
<div class="section-head"><h2>ほかの地域</h2><p><a href="regions.html">地域の特集の一覧へ →</a></p></div>
<div class="lvboxes">{others}</div>
</div>
</section>"""
        page(region_file(key), f"{name}の店｜地域の特集｜{SITE}", f"{name}の掲載店{len(items)}軒を、料理ごとにまとめました。{blurb}", body, image=img)
    total = sum(len(v) for v in by_region.values())
    secs = ""
    jump = ""
    for i, (key, name, words, img, blurb, access) in enumerate(REGIONS):
        items = by_region[key]
        cnt = {}
        for f, s2, c in items:
            cnt.setdefault(f["slug"], [f, 0])[1] += 1
        fs = [f for f, n in sorted(cnt.values(), key=lambda x: -x[1])]
        fcards = "".join(feature_card(f) for f in fs)
        plan = "".join(f"<li>{e(x)}</li>" for x in REGION_PLAN.get(key, []))
        plan_html = f'<div class="season-plan"><h3 class="group-label">これから作る特集</h3><ul>{plan}</ul></div>' if plan else ""
        jump += f'<a href="#{key}">{e(name)}（{len(fs)}）</a>'
        secs += f"""<section class="band{' wash' if i % 2 else ''}" id="{key}">
<div class="wrap stack">
<div class="section-head"><h2>{e(name)}<span class="season-months">{len(items)}軒 ・ {len(fs)}の特集</span></h2><p>{e(blurb)}</p></div>
<div class="cards">{fcards}</div>
<a class="text-link" href="{region_file(key)}">{e(name)}の店を動画つきで見る →</a>
{plan_html}
</div>
</section>"""
    nxt = "".join(f"<li>{e(x)}</li>" for x in REGION_NEXT)
    body = f"""<section class="band wash tight">
<div class="wrap stack" style="gap:16px">
<p class="crumbs"><a href="index.html">トップ</a> ／ <a href="features.html">特集</a> ／ 地域の特集</p>
<h1 class="page-title">地域の特集</h1>
<p class="lead">掲載している{total}軒を、地域ごとにまとめました。旅行の行き先に合わせて、その地域に店がある特集を選んでください。</p>
<p class="region-jump">地域で探す：{jump}</p>
</div>
</section>
<section class="band tight">
<div class="wrap stack">
<div class="entries regions">{cards}</div>
</div>
</section>
{secs}
{prep_section(wash=bool(len(REGIONS) % 2))}
<section class="band{'' if len(REGIONS) % 2 else ' wash'}">
<div class="wrap stack">
<div class="section-head"><h2>これから作る地域</h2><p>地域は、店の住所と最寄り駅から自動で分けています。</p></div>
<div class="season-plan"><ul>{nxt}</ul></div>
</div>
</section>"""
    page("regions.html", f"地域の特集｜{SITE}", "ソウル、釜山、仁川・京畿道、大邱、済州島、全羅道の掲載店を、地域ごとにまとめました。", body)


def open_flags(hours):
    """営業時間の文から、朝8時までに開くか、夜12時を過ぎても開いているかを拾う。"""
    all_day = "24時間" in hours
    starts = [int(h) * 60 + int(m) for h, m in re.findall(r"(?<!翌)(\d{1,2}):(\d{2})〜", hours)]
    morning = all_day or any(4 * 60 <= t <= 8 * 60 for t in starts)
    late = all_day or "翌" in hours
    return morning, late


def stay_file(key):
    return f"stay-{key}.html"


def build_stays(feats):
    """エリアごとの詳細ページ。"""
    for i, (key, name, city, lines, who, text, shops, slugs) in enumerate(HOTEL_AREAS):
        short = name.replace("釜山・", "")
        found = area_shops(feats, key)
        ai = AREA_IMG.get(key)
        ha = HOTEL_AFF.get(key)
        book = ""
        flags = {s["id"]: open_flags(s.get("hours", "")) for f, s, st, d in found}
        n_morning = sum(1 for f, s, st, d in found if flags[s["id"]][0])
        n_late = sum(1 for f, s, st, d in found if flags[s["id"]][1])
        n_lv3 = sum(1 for f, s, st, d in found if shop_level(f, s) == 3)
        groups = {}
        for f, s, st, d in found:
            groups.setdefault(st, []).append((f, s, d))

        def card(f, s, d):
            n = shop_level(f, s)
            dist = f"{e(st_name)}から約{d}m" if d else f"{e(st_name)}が最寄り"
            vs = [v for v in ordered_videos(s) if v.get("embed", True)]
            if vs:
                v = vs[0]
                start = v.get("start")
                src = f"https://www.youtube-nocookie.com/embed/{v['id']}" + (f"?start={start}" if start else "")
                top = f'<div class="video-frame"><iframe src="{src}" title="{e(s["name"])}が登場する動画" loading="lazy" allow="accelerometer; clipboard-write; encrypted-media; gyroscope; picture-in-picture" allowfullscreen></iframe></div>'
                cap = f'<span class="vcap">動画：{e(v["channel"])}（{e(v["published"])}）{" ・ " + mmss(start) + "ごろから" if start else ""}</span>'
            elif f.get("image"):
                top = f'<a class="vthumb" href="shop-{s["id"]}.html"{photo_style(f, 800)} aria-hidden="true" tabindex="-1"></a>'
                cap = '<span class="vcap">写真は特集のイメージです</span>'
            else:
                top, cap = "", ""
            return f"""<article class="vcard">
{top}
<div class="vbody">
<div class="vtags"><span class="tag">{e(f['crumb'])}</span>{lv(n) if n else ''}</div>
<a class="title" href="shop-{s['id']}.html">{e(s['name'])}</a>
<span class="meta">{e(s['headline'])}</span>
<span class="meta">{dist}</span>
{cap}
</div>
</article>"""
        st_html = ""
        for st_name, items in groups.items():
            items = sorted(items, key=lambda x: int(x[2].replace(",", "")) if x[2] else 99999)
            st_html += f'<div class="stack" style="gap:16px"><h3 class="group-label">{e(st_name)} ・ {len(items)}軒</h3><div class="vcards">{"".join(card(f, s, d) for f, s, d in items)}</div></div>'
        if not found:
            st_html = '<p class="area-none">最寄り駅がこのエリアの掲載店は、今のところありません。地下鉄で行ける店は、下の「近い特集」から探してください。</p>'

        def tlist(idx):
            rows = "".join(
                f'<li><a href="shop-{s["id"]}.html">{e(s["name"])}</a><span>{e(f["crumb"])} ・ {e(s.get("hours", "").split("。")[0])}</span></li>'
                for f, s, st, d in found if flags[s["id"]][idx])
            return f'<ul class="time-list">{rows}</ul>' if rows else '<p class="area-none">今のところ、当てはまる掲載店はありません。</p>'

        cnt = {}
        for f, s, st, d in found:
            cnt.setdefault(f["slug"], [f, 0])[1] += 1
        by = {f["slug"]: f for f in feats}
        dish = "".join(
            f'<a class="dish" href="{f["slug"]}.html">{f"<span class=thumb{photo_style(f, 800)}></span>" if f.get("image") else "<span class=thumb></span>"}<strong>{e(f["crumb"])}</strong><span>このエリアに{n}軒</span></a>'
            for f, n in sorted(cnt.values(), key=lambda x: -x[1]))
        near = "".join(f'<a class="chip-link" href="{by[x]["slug"]}.html">{e(by[x]["crumb"])}</a>' for x in slugs if x in by and x not in cnt)
        others = "".join(
            f'<a class="lvbox" href="{stay_file(k)}"><span class="tag">{e(c)}</span><span class="title">{e(n.replace("釜山・", ""))}</span><span class="meta">{e(w)}</span><span class="more">見る →</span></a>'
            for k, n, c, l, w, *_ in HOTEL_AREAS if c == city and k != key)
        airport = '<li>仁川空港からの移動は、<a href="arex.html">仁川空港からソウルへの行き方</a>にまとめています。</li>' if city == "ソウル" else '<li>釜山の金海（キメ）空港からは、軽電鉄と地下鉄を乗りついで行けます。乗りかえの駅は、地図アプリで確かめてください。</li>'
        def bookbox(title, text, pixel=False):
            if not ha:
                return ""
            px = f'<img border="0" width="1" height="1" src="{e(ha[1])}" alt="">' if pixel else ""
            return f"""<aside class="book-box">
<div><span class="tag">PR</span><strong>{title}</strong><p>{text}</p></div>
<a class="button" href="{e(ha[0])}" target="_blank" rel="sponsored nofollow noopener">agodaで{e(ha[2])}のホテルを見る →</a>{px}
</aside>"""
        st_names = "、".join(list(groups.keys())[:3])
        book = bookbox(f"{e(short)}のホテルを探す", f"このエリアに泊まると、掲載店{len(found)}軒が駅から歩けます。予約サイトagodaの、{e(ha[2])}のホテル一覧を開きます。" if ha else "", pixel=True)
        book2 = bookbox(f"この店に歩いて行ける場所に泊まる", f"ホテルを選ぶときは、{e(st_names)}の近くかどうかを地図で確かめてください。" if ha else "")
        pr = "このページは広告（アフィリエイトのリンク）を含みます。「PR」と書いたボタンは、予約サイトagodaのホテル一覧を開きます。" if ha else ""
        style = f' style="--photo:url({ai[0]})"' if ai else ""
        credit = f'<p class="note">写真：{e(ai[1])} / {e(ai[2])}</p>' if ai else ""
        body = f"""<section class="band wash tight{' photo-band' if ai else ''}"{style}>
<div class="wrap stack" style="gap:16px">
<p class="crumbs"><a href="index.html">トップ</a> ／ <a href="features.html">特集</a> ／ <a href="hotels.html">ホテルのエリア</a> ／ {e(short)}</p>
<span class="tag">{e(city)}</span>
<h1 class="page-title">{e(short)}に泊まる</h1>
<p class="lead">{e(who)}に向いているエリアです。{e(lines)}。</p>
<p class="note">情報の確認日 2026年12月27日 ／ {pr}運営者は、このエリアのホテルに泊まって確かめたわけではありません。路線と、掲載している店の場所をもとにまとめています。特定のホテルの紹介はしていません。</p>
</div>
</section>
<section class="band">
<div class="wrap stack">
<div class="section-head"><h2>どんなエリアか</h2></div>
<p class="area-text wide">{e(text)}</p>
<div class="stat-row">
<div class="stat"><strong>{len(found)}</strong><span>軒が駅から歩ける</span></div>
<div class="stat"><strong>{n_morning}</strong><span>軒が朝8時までに開く</span></div>
<div class="stat"><strong>{n_late}</strong><span>軒が夜12時を過ぎても開いている</span></div>
<div class="stat"><strong>{n_lv3}</strong><span>軒がLv.3（日本語の情報がほとんどない店）</span></div>
</div>
{book}
</div>
</section>
<section class="band wash">
<div class="wrap stack">
<div class="section-head"><h2>駅ごとの掲載店</h2><p>店の案内に書いた最寄り駅で分けています。距離は地図アプリの表示です。それぞれの店が登場するYouTubeの動画を、その場で再生できます。</p></div>
{st_html}
</div>
</section>
<section class="band">
<div class="wrap stack">
<div class="section-head"><h2>時間で探す</h2><p>営業時間の文から自動で拾っています。曜日によって違う店があるので、行く前に各店のページで確かめてください。</p></div>
<div class="time-cols">
<div><h3 class="group-label">朝8時までに開く店（{n_morning}軒）</h3>{tlist(0)}</div>
<div><h3 class="group-label">夜12時を過ぎても開いている店（{n_late}軒）</h3>{tlist(1)}</div>
</div>
{book2}
</div>
</section>
<section class="band wash">
<div class="wrap stack">
<div class="section-head"><h2>料理で探す</h2><p>このエリアの駅から歩ける店がある特集です。</p></div>
<div class="dishes">{dish or '<p class="area-none">今のところありません。</p>'}</div>
{f'<p class="area-feats"><span>地下鉄で少し移動すれば行ける特集</span>{near}</p>' if near else ''}
</div>
</section>
<section class="band">
<div class="wrap prose flat">
<h2>行き方と準備</h2>
<ul>
{airport}
<li>地下鉄とバスに乗るための交通カードは、<a href="tmoney.html">交通カード「T-money」の準備</a>にまとめています。</li>
<li>地図アプリを使うための通信は、<a href="esim.html">韓国のeSIMの選び方</a>にまとめています。</li>
<li>同じエリアでも、駅からの距離や坂道で歩きやすさが変わります。予約サイトの地図で、最寄り駅の出口からの道を見てください。</li>
</ul>
{credit}
</div>
</section>
{prep_section(wash=True)}
<section class="band">
<div class="wrap stack">
<div class="section-head"><h2>{e(city)}のほかのエリア</h2><p><a href="hotels.html">すべてのエリアを比べる →</a></p></div>
<div class="lvboxes">{others}</div>
</div>
</section>"""
        page(stay_file(key), f"{short}に泊まる｜食べ歩きに便利なホテルのエリア｜{SITE}",
             f"{short}に泊まると歩いて行ける店を、駅ごと、朝と深夜の時間ごとにまとめました。掲載店は{len(found)}軒です。", body, image=(ai[0] if ai else ""))


def build_hotels(feats):
    by = {f["slug"]: f for f in feats}
    cards = {"ソウル": "", "釜山": ""}
    rows = {"ソウル": "", "釜山": ""}
    for key, name, city, lines, who, text, shops, slugs in HOTEL_AREAS:
        found = area_shops(feats, key)
        groups = {}
        for f, s, st, d in found:
            groups.setdefault(st, []).append((f, s, d))
        glist = ""
        for st, items in groups.items():
            lis = "".join(
                f'<li><a href="shop-{s["id"]}.html">{e(s["name"])}</a><span>{e(f["crumb"])}{" ・ 約" + d + "m" if d else ""}</span></li>'
                for f, s, d in items)
            glist += f'<div class="st-group"><h4>{e(st)}<span>{len(items)}軒</span></h4><ul>{lis}</ul></div>'
        feats_l = "".join(f'<a class="chip-link" href="{by[x]["slug"]}.html">{e(by[x]["crumb"])}</a>' for x in slugs if x in by)
        short = name.replace("釜山・", "")
        rows[city] += f'<tr><th><a href="#{key}">{e(short)}</a></th><td class="num">{len(found)}軒</td><td>{e(who)}</td></tr>'
        body_list = f'<details class="area-shops"{" open" if len(found) <= 10 else ""}><summary>最寄り駅がこのエリアの掲載店を見る（{len(found)}軒）</summary><div class="st-groups">{glist}</div></details>' if found else '<p class="area-none">最寄り駅がこのエリアの掲載店は、今のところありません。</p>'
        ai = AREA_IMG.get(key)
        photo = f'<div class="area-photo" style="--photo:url({ai[0]})"><span>写真：{e(ai[1])} / {e(ai[2])}</span></div>' if ai else ""
        ha = HOTEL_AFF.get(key)
        book = f'<p class="area-book"><a class="button" href="{e(ha[0])}" target="_blank" rel="sponsored nofollow noopener">agodaで{e(ha[2])}のホテルを見る（PR）</a><img border="0" width="1" height="1" src="{e(ha[1])}" alt=""></p>' if ha else ""
        cards[city] += f"""<article class="area-card{' has-photo' if ai else ''}" id="{key}">
{photo}
<header class="area-head">
<div><span class="tag">{e(city)}</span><h3>{e(short)}</h3><p class="area-lines">{e(lines)}</p></div>
<div class="area-count"><strong>{len(found)}</strong><span>軒が近い</span></div>
</header>
<p class="area-who"><span>向いている人</span>{e(who)}</p>
<p class="area-text">{e(text)}</p>
<p class="area-feats"><span>近い特集</span>{feats_l}</p>
{body_list}
<p class="area-book"><a class="button" href="{stay_file(key)}">{e(short)}をくわしく見る →</a><span class="area-book-note">駅ごとの店と動画、朝と深夜に開く店{"、ホテルの探し方" if ha else ""}</span></p>
</article>"""
    def jump(city):
        return "".join(f'<a href="#{k}">{e(n.replace("釜山・", ""))}</a>' for k, n, c, *_ in HOTEL_AREAS if c == city)
    def table(city):
        return f'''<div class="table-scroll"><table class="compare area-table">
<thead><tr><th>エリア</th><th>近い掲載店</th><th>向いている人</th></tr></thead>
<tbody>{rows[city]}</tbody></table></div>'''
    body = f"""<section class="band wash tight">
<div class="wrap stack" style="gap:16px">
<p class="crumbs"><a href="index.html">トップ</a> ／ <a href="features.html">特集</a> ／ 食べ歩きに便利なホテルのエリア</p>
<h1 class="page-title">食べ歩きに便利なホテルのエリア</h1>
<p class="lead">どこに泊まるかで、行ける店が変わります。このサイトに載せている店に歩いて行けるかどうかで、ソウルの7つのエリアと釜山の3つのエリアを比べました。</p>
<p class="note">情報の確認日 2026年12月25日 ／ 予約サイトへのリンク（PR）は、それぞれのエリアのページにあります。運営者は、これらのエリアのホテルに泊まって確かめたわけではありません。路線と、掲載している店の場所をもとにまとめています。特定のホテルの紹介はしていません。</p>
<div class="city-tabs"><a href="#seoul"><strong>ソウル</strong><span>7エリア</span></a><a href="#busan"><strong>釜山</strong><span>3エリア</span></a></div>
</div>
</section>
<section class="band">
<div class="wrap stack">
<div class="section-head"><h2 id="seoul">ソウル</h2><p>7つのエリアです。都心の4つ、東の聖水、川の南の江南、西の弘大・合井の順に並べています。</p></div>
<p class="region-jump">エリアで探す：{jump("ソウル")}</p>
<div class="pick-grid three">
<a class="pick" href="#jongno3"><span>夜の屋台から歩いて帰りたい</span><strong>鍾路3街、光化門・市庁</strong></a>
<a class="pick" href="#dongdaemun"><span>市場を朝から回りたい</span><strong>東大門・広蔵市場、弘大・合井</strong></a>
<a class="pick" href="#myeongdong"><span>はじめてで迷っている</span><strong>明洞・乙支路、弘大・合井</strong></a>
</div>
<p class="note">このサイトの店は、漢江の北側（鍾路、中区、麻浦など）に多くあります。江南に泊まると、北側の店へは毎回30分ほどの移動になります。</p>
{table("ソウル")}
<div class="area-list">{cards["ソウル"]}</div>
</div>
</section>
<section class="band wash">
<div class="wrap stack">
<div class="section-head"><h2 id="busan">釜山</h2><p>3つのエリアです。市場と屋台なら南浦洞、海なら広安里と海雲台です。</p></div>
<p class="region-jump">エリアで探す：{jump("釜山")}</p>
<div class="pick-grid three">
<a class="pick" href="#nampo"><span>市場と屋台を歩いて回りたい</span><strong>南浦洞</strong></a>
<a class="pick" href="#gwangalli"><span>海のそばで、町の食堂にも行きたい</span><strong>広安里</strong></a>
<a class="pick" href="#haeundae"><span>ビーチとホテルを優先したい</span><strong>海雲台</strong></a>
</div>
{table("釜山")}
<div class="area-list">{cards["釜山"]}</div>
</div>
</section>
<section class="band">
<div class="wrap prose flat">
<h2>宿を決める前に</h2>
<ul>
<li>行きたい店を先に2〜3軒決めて、その店の「地図で見る」から場所を確かめると、エリアを選びやすくなります。</li>
<li>同じエリアでも、駅からの距離や坂道で歩きやすさが変わります。予約サイトの地図で、最寄り駅の出口からの道を見てください。</li>
</ul>
</div>
</section>
{prep_section(wash=True)}"""
    page("hotels.html", f"食べ歩きに便利なホテルのエリア｜{SITE}", "ソウルと釜山で、地元の店に歩いて行けるホテルのエリアを10か所比べました。鍾路3街、東大門、明洞、光化門、聖水、江南、弘大、釜山の南浦洞、広安里、海雲台。", body, image=HOTEL_CARD_IMAGE)


def build_contact():
    body = f"""<section class="band wash tight">
<div class="wrap stack" style="gap:16px">
<p class="crumbs"><a href="index.html">トップ</a> ／ お問い合わせ</p>
<h1 class="page-title">お問い合わせ</h1>
<p class="lead">掲載内容のまちがい、掲載の修正や削除のご依頼、そのほかのご連絡は、下のメールアドレスにお送りください。</p>
</div>
</section>
<section class="band">
<div class="wrap prose flat">
<h2>連絡先</h2>
<p>メール：<a href="mailto:{MAIL}">{MAIL}</a><br>運営者：{OPERATOR}</p>
<p><a class="button" href="mailto:{MAIL}?subject=%E9%9F%93%E5%9B%BD%E3%83%AC%E3%83%99%E3%83%AB%E3%82%A2%E3%83%83%E3%83%97%E3%81%B8%E3%81%AE%E3%81%8A%E5%95%8F%E3%81%84%E5%90%88%E3%82%8F%E3%81%9B">メールを書く</a></p>
<h2>店舗の方・動画の投稿者の方へ</h2>
<p>掲載している店舗の方、埋め込んでいる動画の投稿者の方から、修正や削除のご依頼があった場合は、確認のうえ、すみやかに対応します。メールには次の内容を書いてください。</p>
<ul>
<li>対象のページのアドレス、または店名・動画のタイトル</li>
<li>ご依頼の内容（修正してほしい点、または削除のご希望）</li>
<li>ご本人、または関係者であることが分かる情報</li>
</ul>
<h2>情報のまちがいを見つけた方へ</h2>
<p>価格、営業時間、場所などは、韓国の地図アプリと動画をもとに調べたもので、現地では確認していません。実際と違う点に気づいたら、教えていただけると助かります。</p>
<h2>お返事について</h2>
<p>個人で運営しているため、お返事まで数日かかることがあります。いただいたメールアドレスは、お返事のためだけに使います。</p>
</div>
</section>"""
    page("contact.html", f"お問い合わせ｜{SITE}", "韓国レベルアップへのお問い合わせ、掲載内容の修正・削除依頼の窓口。", body)


def build_privacy():
    body = f"""<section class="band wash tight">
<div class="wrap stack" style="gap:16px">
<p class="crumbs"><a href="index.html">トップ</a> ／ プライバシーポリシー・免責事項</p>
<h1 class="page-title">プライバシーポリシー・免責事項</h1>
<p class="lead">このサイト「{SITE}」での、個人情報の取り扱いと、掲載している情報についての考え方をまとめています。</p>
<p class="note">制定日 2026年12月10日 ／ 改定日 2026年12月25日 ／ 運営者 {OPERATOR}</p>
</div>
</section>
<section class="band">
<div class="wrap prose flat">
<h2>このサイトが集める情報</h2>
<p>このサイトには、会員登録、コメント、入力フォームはありません。運営者が読者の名前や住所などを集めることはありません。お問い合わせのメールをいただいた場合は、そのメールアドレスと内容を、お返事のためだけに使います。</p>

<h2>外部のサービスについて</h2>
<p>このサイトは、次の外部サービスを使っています。ページを開くと、お使いの端末の情報（IPアドレス、ブラウザの種類など）が、それぞれの事業者に送られることがあります。取り扱いは各事業者のプライバシーポリシーに従います。</p>
<ul>
<li><strong>YouTube（Google）</strong>：店の紹介ページに、公式の埋め込みプレーヤーで動画を表示しています。Cookieの利用をおさえる「プライバシー強化モード」を使っていますが、動画を再生するとYouTubeがCookieなどを使うことがあります。</li>
<li><strong>Google Fonts</strong>：文字の表示に使っています。</li>
<li><strong>GitHub Pages</strong>：このサイトを置いているサービスです。アクセスの記録が残ることがあります。</li>
<li><strong>Travelpayouts</strong>：旅行のアフィリエイトのサービスです。全ページに同社のプログラム（Drive）を入れています。ページの内容に合わせて、ホテルやツアーなどの予約サイトへのリンクや案内が自動で表示されることがあります。そのために、閲覧しているページや端末の情報が同社に送られ、Cookieが使われることがあります。</li>
<li><strong>A8.net</strong>：アフィリエイトのサービスです。広告のリンクがあるページでは、リンクが表示された回数を数えるための小さい画像が、同社のサーバーから読み込まれます。</li>
<li><strong>地図アプリへのリンク</strong>：「地図で見る」を押すと、外部の地図サービスのページが開きます。</li>
</ul>

<h2>広告について</h2>
<p>このサイトは、アフィリエイトプログラム（Travelpayouts、A8.net）を利用しています（Travelpayoutsは2026年12月19日から、A8.netは2026年12月25日から）。今後、第三者が配信する広告サービス（Google AdSenseなど）を利用する場合があります。</p>
<ul>
<li>広告を配信する事業者は、読者の興味に合った広告を表示するために、Cookieを使うことがあります。Cookieには、名前、住所、メールアドレス、電話番号は含まれません。</li>
<li>Googleなどの第三者配信事業者は、Cookieを使って、読者がこのサイトやほかのサイトを訪れた記録にもとづいた広告を配信します。</li>
<li>読者は、Googleの<a href="https://adssettings.google.com/" target="_blank" rel="noopener">広告設定</a>で、パーソナライズ広告を止めることができます。</li>
<li>アフィリエイトのリンクを通して商品やサービスが申し込まれた場合、運営者が紹介料を受け取ることがあります。広告のリンクがあるページには、ページの上と、リンクのそばに、広告であることを表示しています。</li>
</ul>

<h2>アクセス解析について</h2>
<p>このサイトは今後、アクセス解析ツール（Google アナリティクスなど）を利用する場合があります。これらはCookieを使ってアクセスの情報を集めますが、個人を特定するものではありません。ブラウザの設定でCookieを無効にすると、収集を止めることができます。</p>

<h2>掲載している情報について（免責事項）</h2>
<ul>
<li>店の価格、営業時間、場所、メニューなどは、韓国の地図アプリと公開されている動画をもとに運営者が調べたものです。現地では確認していません。各ページに情報の確認日を書いています。</li>
<li>情報は変わることがあります。お出かけの前に、地図アプリなどで最新の情報をご確認ください。</li>
<li>このサイトの情報を利用したことで生じた損害について、運営者は責任を負いかねます。</li>
<li>リンク先の外部サイトの内容について、運営者は責任を負いません。</li>
</ul>

<h2>動画・写真・文章について</h2>
<ul>
<li>埋め込んでいる動画は、各投稿者のものです。YouTubeの公式の埋め込み機能だけを使い、動画の画像を保存して載せることはしていません。このサイトは投稿者と提携していません。</li>
<li>特集の写真は、素材サイトのものです。掲載している店や市場そのものの写真ではありません。撮影者は<a href="about.html">このサイトについて</a>に書いています。</li>
<li>店の紹介文は運営者が書いたものです。無断での転載はご遠慮ください。</li>
<li>掲載の修正や削除のご依頼は、<a href="contact.html">お問い合わせ</a>からご連絡ください。確認のうえ、すみやかに対応します。</li>
</ul>

<h2>この方針の変更</h2>
<p>この内容は、必要に応じて見直すことがあります。変更した場合は、このページでお知らせします。</p>

<h2>お問い合わせ</h2>
<p>運営者：{OPERATOR}<br>メール：<a href="mailto:{MAIL}">{MAIL}</a></p>
</div>
</section>"""
    page("privacy.html", f"プライバシーポリシー・免責事項｜{SITE}", "韓国レベルアップの個人情報の取り扱い、広告、外部サービス、掲載情報についての免責事項。", body)


def build_about(feats=()):
    body = """<section class="band wash tight">
<div class="wrap stack" style="gap:16px">
<p class="crumbs"><a href="index.html">トップ</a> ／ このサイトについて</p>
<h1 class="page-title">このサイトについて</h1>
</div>
</section>
<section class="band" style="padding-top:48px">
<div class="wrap prose">
<section>
<h2>どんなサイトか</h2>
<p>韓国旅行に慣れてきた人のための、食べ歩きガイドです。ガイドブックに載りにくい、市場の中の一軒や地元で通われている店を、テーマごとの特集で紹介します。</p>
</section>
<section>
<h2>レベルについて</h2>
<p>特集には、日本語の情報の少なさを目安にしたレベルを付けています。</p>
<ul>
<li>Lv.1：ガイドブックの定番</li>
<li>Lv.2：日本語の記事が出始めた場所</li>
<li>Lv.3：日本語の情報がほとんどない場所</li>
</ul>
</section>
<section>
<h2>情報の調べ方</h2>
<p>店の情報は、韓国語の記事、韓国の地図アプリの掲載内容、公開されている動画をもとに運営者が調べ、自分の言葉でまとめています。各特集に情報確認日を表示しています。現地で確認できていない店には「現地未確認」と表示しています。</p>
<p>価格や営業時間は変わることがあります。来店前に最新の情報をご確認ください。</p>
</section>
<section>
<h2>写真について</h2>
<p>トップページと特集の写真は、素材サイト（Unsplash、Pixabay）のものです。雰囲気を伝えるためのイメージで、掲載している店や市場そのものの写真ではありません。</p>
<ul>__CREDITS__</ul>
<h2>動画について</h2>
<p>店が登場する動画は、YouTubeの公式プレーヤーで埋め込んでいます。動画は各投稿者のもので、当サイトは投稿者と提携関係にありません。</p>
</section>
<section id="contact">
<h2>掲載の修正・削除依頼</h2>
<p>店舗や動画投稿者の方で、掲載内容の修正や削除をご希望の場合は、下記までご連絡ください。確認のうえ対応します。</p>
<p>連絡先：<a href="mailto:{MAIL}">{MAIL}</a></p>
</section>
<section>
<h2>運営者</h2>
<p>{OPERATOR}</p>
</section>
</div>
</section>"""
    def credit(f):
        name = e(f["image_credit"])
        if f.get("image_page"):
            name = f'<a href="{f["image_page"]}" target="_blank" rel="noopener">{name}</a>'
        return f'<li>{e(f["title"])}：{name}（{e(f.get("image_source", "Unsplash"))}）</li>'
    credits = "".join(credit(f) for f in feats if f.get("image"))
    body = body.replace("__CREDITS__", credits).replace("{MAIL}", MAIL).replace("{OPERATOR}", OPERATOR)
    page("about.html", f"このサイトについて｜{SITE}", "韓国レベルアップの方針、レベルの考え方、情報の調べ方、掲載の修正・削除依頼の窓口。", body, current="about.html")


if __name__ == "__main__":
    feats = load_features()
    STAY.update({f["slug"]: stay_links(feats, f) for f in feats})
    soon = json.loads((ROOT / "coming-soon.json").read_text(encoding="utf-8"))
    build_index(feats, soon)
    build_features(feats, soon)
    build_markets(feats, soon)
    build_shops(feats)
    build_seasons(feats)
    for f in feats:
        build_feature(f)
        for s in f["shops"]:
            build_shop(f, s)
    build_about(feats)
    build_contact()
    build_privacy()
    build_esim()
    build_tmoney()
    build_arex()
    build_goods()
    build_drinks(feats)
    build_planner(feats)
    build_hotels(feats)
    build_stays(feats)
    build_regions(feats)
    import datetime
    today = datetime.date.today().isoformat()
    urls = "".join(f"<url><loc>{BASE_URL}{'' if f == 'index.html' else f}</loc><lastmod>{today}</lastmod></url>\n" for f in PAGES)
    (ROOT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n', encoding="utf-8")
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {BASE_URL}sitemap.xml\n", encoding="utf-8")
    (ROOT / "CNAME").write_text("korea-levelup.com\n", encoding="utf-8")
    print("built:", ", ".join(["index.html", "features.html", "about.html"] + [f["slug"] + ".html" for f in feats]))
