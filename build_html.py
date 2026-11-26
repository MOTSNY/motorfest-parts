# -*- coding: utf-8 -*-
"""Build the self-contained Motorfest category set planner."""

import base64
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ICONS = os.path.join(HERE, "icons")

SETS = [
    ("set-nitro", "Химик", "Nitro Chemist", "#2ee6c5", "длит. нитро"),
    ("set-score", "Score Breaker", "очки", "#ffb020", "очки за феаты"),
    ("set-loot", "Loot Digger", "лут", "#8bd450", "лут"),
    ("set-bucks", "Bucks Magnet", "баксы", "#d4f24a", "баксы"),
    ("set-xp", "XP Magnet", "опыт", "#b07cff", "опыт"),
    ("set-takedown", "Takedown Expert", "тараны", "#ff5a5a", "очки в Chase"),
    ("set-treasure", "Treasure Sniffer", "сокровища", "#ffc857", "сокровища"),
]

PARTS = {
    "brakes": ("Тормоза", "Brakes", "part-brakes"),
    "gearbox": ("Коробка", "Gearbox", "part-gearbox"),
    "ecu": ("ЭБУ", "ECU", "part-ecu"),
    "motor": ("Мотор", "Motorcore", "part-motor"),
    "exhaust": ("Выхлоп", "Exhaust", "part-exhaust"),
    "suspension": ("Подвеска", "Suspension", "part-suspension"),
    "tires": ("Шины", "Tires", "part-tires"),
    "propeller": ("Пропеллер", "Propeller", "part-propeller"),
    "rudder": ("Руль", "Rudder", "part-rudder"),
    "throttles": ("Дроссели", "Throttles", "part-throttles"),
    "fuselage": ("Фюзеляж", "Fuselage", "part-fuselage"),
}

# Car order: brakes first, then the common core.
CAR_PARTS = ["brakes", "gearbox", "ecu", "motor", "exhaust", "suspension", "tires"]
BIKE_PARTS = CAR_PARTS
# Boat / plane order: gearbox first, motorcore third (as in game).
BOAT_PARTS = ["gearbox", "ecu", "motor", "exhaust", "propeller", "rudder", "throttles"]
PLANE_PARTS = ["gearbox", "ecu", "motor", "exhaust", "fuselage", "rudder", "throttles"]

CATEGORIES = [
    ("street1", "Street Tier 1", "Авто", "car", "type-car", CAR_PARTS),
    ("street2", "Street Tier 2", "Авто", "car", "type-car", CAR_PARTS),
    ("drift", "Drift", "Авто", "car", "type-car", CAR_PARTS),
    ("cupcar", "Cup Car", "Авто", "car", "type-car", CAR_PARTS),
    ("racing", "Racing", "Авто", "car", "type-car", CAR_PARTS),
    ("dragster", "Dragster", "Авто", "car", "type-car", CAR_PARTS),
    ("hypercar", "Hypercar", "Авто", "car", "type-car", CAR_PARTS),
    ("alphagp", "Alpha GP", "Авто", "car", "type-car", CAR_PARTS),
    ("motocross", "Motocross", "Мото", "bike", "type-bike", BIKE_PARTS),
    ("rallyraid", "Rally Raid", "Авто", "car", "type-car", CAR_PARTS),
    ("demolition", "Demolition", "Авто", "car", "type-car", CAR_PARTS),
    ("rally", "Rally", "Авто", "car", "type-car", CAR_PARTS),
    ("monster", "Monster", "Авто", "car", "type-car", CAR_PARTS),
    ("powerboat", "Powerboat", "Лодка", "boat", "type-boat", BOAT_PARTS),
    ("plane", "Plane", "Самолёт", "plane", "type-plane", PLANE_PARTS),
    ("helicopter", "Helicopter", "Самолёт", "plane", "type-helicopter", PLANE_PARTS),
    ("jet", "Jet", "Самолёт", "plane", "type-jet", PLANE_PARTS),
]

# Какие сеты доступны для каких типов транспорта.
# car = авто, bike = мото, boat = лодки, plane = самолёты/вертолёты/джеты.
# Takedown Expert даёт очки в Chase — только наземные авто.
SET_TYPES = {
    "nitro": ["car", "bike", "boat", "plane"],
    "score": ["car", "bike", "boat", "plane"],
    "loot": ["car", "bike", "boat", "plane"],
    "bucks": ["car", "bike", "boat", "plane"],
    "xp": ["car", "bike", "boat", "plane"],
    "takedown": ["car"],
    "treasure": ["car", "bike", "boat", "plane"],
}


def data_uri(name):
    with open(os.path.join(ICONS, name + ".png"), "rb") as fh:
        return "data:image/png;base64," + base64.b64encode(fh.read()).decode("ascii")


used_icons = set()
for icon, *_ in SETS:
    used_icons.add(icon)
for _, _, _, _, icon, part_ids in CATEGORIES:
    used_icons.add(icon)
    for pid in part_ids:
        used_icons.add(PARTS[pid][2])

icons = {name: data_uri(name) for name in sorted(used_icons)}

sets_js = ",\n".join(
    "  { id: %s, name: %s, sub: %s, color: %s, effect: %s, icon: %s }"
    % (json.dumps(icon.replace("set-", "")), json.dumps(name), json.dumps(sub),
       json.dumps(color), json.dumps(effect), json.dumps(icon))
    for icon, name, sub, color, effect in SETS
)

cats_js = ",\n".join(
    "  { id: %s, name: %s, group: %s, kind: %s, icon: %s, parts: [%s] }"
    % (
        json.dumps(cid), json.dumps(name), json.dumps(group), json.dumps(kind),
        json.dumps(icon),
        ", ".join(
            "{ id: %s, name: %s, en: %s, icon: %s }"
            % (json.dumps(pid), json.dumps(PARTS[pid][0]), json.dumps(PARTS[pid][1]),
               json.dumps(PARTS[pid][2]))
            for pid in part_ids
        ),
    )
    for cid, name, group, kind, icon, part_ids in CATEGORIES
)

set_types_js = json.dumps(SET_TYPES, ensure_ascii=False)

template = r"""<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>The Crew Motorfest — Set Builder</title>
<style>
  :root {
    --bg: #070a0f;
    --panel: rgba(18, 24, 33, .82);
    --panel-2: rgba(23, 30, 41, .72);
    --line: rgba(255, 255, 255, .075);
    --text: #e9eff7;
    --muted: #8b99ac;
    --accent: #2ee6c5;
  }
  * { box-sizing: border-box; }
  html, body { margin: 0; }
  body {
    min-height: 100vh;
    color: var(--text);
    font-family: "Segoe UI", -apple-system, BlinkMacSystemFont, Inter, Roboto, Arial, sans-serif;
    background:
      radial-gradient(1100px 620px at 12% -12%, rgba(46, 230, 197, .11), transparent 60%),
      radial-gradient(900px 520px at 102% -4%, rgba(176, 124, 255, .10), transparent 58%),
      radial-gradient(900px 700px at 50% 120%, rgba(139, 212, 80, .07), transparent 60%),
      var(--bg);
  }
  body::before {
    content: "";
    position: fixed;
    inset: 0;
    pointer-events: none;
    background-image:
      linear-gradient(rgba(255,255,255,.022) 1px, transparent 1px),
      linear-gradient(90deg, rgba(255,255,255,.022) 1px, transparent 1px);
    background-size: 46px 46px;
    mask-image: radial-gradient(circle at 50% 0%, #000 0%, transparent 72%);
  }
  .wrap { position: relative; max-width: 1180px; margin: 0 auto; padding: 0 24px 42px; }

  .hero { display: flex; align-items: center; justify-content: space-between; gap: 24px; flex-wrap: wrap; padding: 28px 0 18px; }
  .brand { display: flex; align-items: center; gap: 14px; }
  .mark {
    width: 54px; height: 54px; border-radius: 17px; display: grid; place-items: center;
    font-weight: 900; font-size: 25px; color: #06110f;
    background: linear-gradient(135deg, #2ee6c5, #8bd450);
    box-shadow: 0 12px 34px rgba(46, 230, 197, .22);
  }
  h1 { margin: 0; font-size: 28px; letter-spacing: -.02em; }
  .brand p { margin: 4px 0 0; color: var(--muted); font-size: 13px; }
  .hero-note { color: var(--muted); font-size: 12px; border: 1px solid var(--line); padding: 8px 14px; border-radius: 99px; }
  .hero-note b { color: var(--text); }

  .toolbar {
    position: sticky; top: 0; z-index: 30;
    display: flex; align-items: flex-end; gap: 12px; flex-wrap: wrap;
    margin: 0 -24px 16px; padding: 10px 24px;
    background: rgba(7, 10, 15, .88);
    backdrop-filter: blur(12px);
    border-bottom: 1px solid var(--line);
  }
  .field { display: flex; flex-direction: column; gap: 6px; }
  .field > span { font-size: 10px; text-transform: uppercase; letter-spacing: .14em; color: var(--muted); }
  .select-wrap {
    display: flex; align-items: center; gap: 8px; position: relative;
    background: rgba(255,255,255,.04); border: 1px solid var(--line);
    border-radius: 12px; padding: 0 34px 0 10px; min-width: 280px;
  }
  .select-wrap img { width: 24px; height: 24px; opacity: .8; flex: none; }
  .select-wrap select {
    appearance: none; border: 0; background: transparent; color: var(--text);
    font: inherit; padding: 10px 0; outline: none; cursor: pointer; width: 100%;
  }
  .select-wrap select option, .select-wrap select optgroup { background: #0d131b; color: var(--text); }
  .select-wrap .chev { position: absolute; right: 12px; color: var(--muted); pointer-events: none; font-size: 11px; }
  .ghost {
    background: rgba(255,255,255,.04); border: 1px solid var(--line); color: var(--text);
    padding: 10px 16px; border-radius: 12px; cursor: pointer; font: inherit;
  }
  .ghost:hover { background: rgba(255,90,90,.12); border-color: rgba(255,90,90,.42); }

  .overview { background: var(--panel); border: 1px solid var(--line); border-radius: 20px; padding: 16px; margin-bottom: 20px; }
  .overview summary { display: flex; align-items: center; justify-content: space-between; gap: 12px; cursor: pointer; list-style: none; }
  .overview summary::-webkit-details-marker { display: none; }
  .ov-title h2 { margin: 0; font-size: 15px; }
  .ov-title p { margin: 4px 0 0; color: var(--muted); font-size: 12px; }
  .ov-right { display: flex; align-items: center; gap: 10px; flex: none; }
  .chev { transition: transform .2s; color: var(--muted); }
  .overview details[open] .chev { transform: rotate(180deg); }
  .overview details[open] summary { margin-bottom: 12px; }
  .pill { font-size: 11px; color: var(--muted); border: 1px solid var(--line); padding: 5px 10px; border-radius: 99px; white-space: nowrap; }
  .pill b { color: var(--text); font-variant-numeric: tabular-nums; }

  .table-wrap { overflow: auto; border-radius: 14px; }
  .ov-table { border-collapse: separate; border-spacing: 4px; width: 100%; min-width: 760px; }
  .ov-table th, .ov-table td { padding: 0; }
  .ov-table thead th { position: sticky; top: 0; z-index: 1; background: #0c121a; }
  .ov-cat { width: 200px; text-align: left; padding: 6px 8px !important; position: sticky; left: 0; z-index: 2; background: #0d131b; }
  .ov-cat img { width: 24px; height: 24px; float: left; margin-right: 9px; opacity: .75; }
  .ov-cat span { display: block; font-size: 11px; font-weight: 700; text-transform: uppercase; letter-spacing: .03em; font-style: italic; }
  .ov-cat small { display: block; font-size: 9px; color: var(--muted); text-transform: uppercase; letter-spacing: .08em; }
  .ov-cat-head { color: var(--muted); font-size: 9px; text-transform: uppercase; letter-spacing: .14em; font-style: normal; z-index: 3; }
  .ov-row.on .ov-cat { background: #0d1a1d; box-shadow: inset 3px 0 0 var(--accent); }
  .ov-row:focus-visible { outline: 2px solid var(--accent); outline-offset: -2px; }
  .ov-set { text-align: center; padding: 6px 2px !important; border-bottom: 2px solid var(--c); }
  .ov-set img { width: 26px; height: 26px; display: block; margin: 0 auto 3px; }
  .ov-set b { display: block; font-size: 9px; line-height: 1.15; font-weight: 600; }
  .ov-row { cursor: pointer; }
  .ov-row:hover { background: rgba(255,255,255,.025); }
  .ov-row.on { background: rgba(46,230,197,.07); box-shadow: inset 3px 0 0 var(--accent); }
  .ov-row.on .ov-cat span { color: var(--accent); }
  .ov-badge {
    display: inline-flex; align-items: baseline; justify-content: center;
    min-width: 42px; height: 26px; border-radius: 8px;
    color: var(--muted); background: rgba(255,255,255,.02);
    font-size: 11px; font-variant-numeric: tabular-nums;
  }
  .ov-badge span { font-size: 8px; opacity: .55; margin-left: 1px; }
  .ov-badge.has { color: var(--c); background: var(--c-soft); }
  .ov-badge.full { color: #07100f; background: var(--c); font-weight: 800; box-shadow: 0 0 14px var(--c-glow); }
  .ov-badge.na { color: rgba(139, 153, 172, .28); background: transparent; }
  .ov-note { color: var(--muted); font-size: 10px; padding: 8px 4px 0; }
  .ov-total { text-align: center; width: 54px; }
  .ov-total-head { color: var(--muted); font-size: 10px; }

  .board { background: var(--panel); border: 1px solid var(--line); border-radius: 20px; padding: 16px; scroll-margin-top: 88px; }
  .board-head { display: flex; align-items: center; justify-content: space-between; gap: 12px; padding: 2px 4px 12px; flex-wrap: wrap; }
  .board-title { display: flex; align-items: center; gap: 9px; margin: 0; font-size: 17px; }
  .board-title img { width: 26px; height: 26px; opacity: .85; }
  .board-title em {
    font-style: normal; font-size: 9px; text-transform: uppercase; letter-spacing: .1em;
    color: var(--muted); border: 1px solid var(--line); padding: 2px 7px; border-radius: 99px;
  }
  .board-head p { margin: 4px 0 0 35px; color: var(--muted); font-size: 12px; }

  .summary { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 10px; margin-bottom: 14px; }
  .set-card {
    display: flex; gap: 12px; align-items: center; padding: 12px;
    background: var(--panel-2); border: 1px solid var(--line); border-radius: 16px;
    transition: border-color .2s, box-shadow .2s, transform .2s;
  }
  .set-card:hover { transform: translateY(-1px); border-color: rgba(255,255,255,.16); }
  .set-card.full { border-color: var(--c); box-shadow: 0 0 26px var(--c-soft); }
  .set-ico { width: 46px; height: 46px; border-radius: 13px; flex: none; }
  .set-body { flex: 1; min-width: 0; }
  .set-title { display: flex; align-items: baseline; gap: 7px; }
  .set-title b { font-size: 13px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .set-title em { margin-left: auto; font-style: normal; font-size: 11px; font-weight: 700; color: var(--muted); font-variant-numeric: tabular-nums; }
  .set-card.full .set-title em { color: var(--c); }
  .bar { height: 5px; background: rgba(255,255,255,.07); border-radius: 99px; margin: 8px 0 6px; overflow: hidden; }
  .bar i { display: block; height: 100%; width: 0; background: var(--c); border-radius: 99px; transition: width .25s ease; }
  .set-foot { display: flex; align-items: center; justify-content: space-between; gap: 8px; }
  .set-foot > span { font-size: 10px; color: var(--muted); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .fill {
    flex: none; border: 1px solid var(--line); background: rgba(255,255,255,.03); color: var(--muted);
    font-size: 10px; padding: 3px 8px; border-radius: 8px; cursor: pointer; font-family: inherit;
  }
  .fill:hover { color: var(--text); border-color: var(--c); background: var(--c-soft); }

  table#grid { border-collapse: separate; border-spacing: 6px; min-width: 890px; width: 100%; }
  #grid thead th { position: sticky; top: 0; z-index: 2; background: #0c121a; }
  #grid th.corner {
    position: sticky; left: 0; z-index: 3; width: 182px; text-align: left; padding: 8px 10px;
    color: var(--muted); font-size: 10px; text-transform: uppercase; letter-spacing: .14em;
  }
  #grid th.set-head { padding: 9px 4px 10px; vertical-align: bottom; border-bottom: 2px solid var(--c); }
  #grid th.set-head img { width: 38px; height: 38px; display: block; margin: 0 auto 6px; }
  #grid th.set-head b { display: block; font-size: 11px; line-height: 1.15; }
  #grid th.set-head span { display: block; font-size: 9px; color: var(--muted); text-transform: uppercase; letter-spacing: .08em; margin-top: 2px; }
  #grid th.part-head { position: sticky; left: 0; z-index: 1; background: #0c121a; text-align: left; padding: 4px 10px; border-radius: 12px; }
  #grid th.part-head img { width: 40px; height: 40px; float: left; margin-right: 10px; }
  #grid th.part-head b { display: block; font-size: 13px; }
  #grid th.part-head span { display: block; font-size: 10px; color: var(--muted); }
  #grid td { padding: 0; }
  .cell {
    width: 100%; height: 58px; border-radius: 12px; border: 1px solid rgba(255,255,255,.055);
    background: rgba(255,255,255,.018); display: grid; place-items: center; cursor: pointer;
    position: relative; transition: transform .12s, background .15s, border-color .15s, box-shadow .15s;
    padding: 0;
  }
  .cell img { width: 32px; height: 32px; opacity: .28; filter: grayscale(25%); transition: .15s; }
  .cell:hover { background: rgba(255,255,255,.05); transform: translateY(-1px); }
  .cell:hover img { opacity: .55; filter: none; }
  .cell.on {
    background: linear-gradient(180deg, var(--c-soft), rgba(255,255,255,.015));
    border-color: var(--c);
    box-shadow: inset 0 0 0 1px var(--c-soft), 0 0 20px var(--c-glow);
  }
  .cell.on img { opacity: 1; filter: none; transform: scale(1.04); }
  .tick {
    position: absolute; top: 5px; right: 5px; width: 16px; height: 16px; border-radius: 50%;
    background: var(--c); color: #07100f; font-size: 10px; font-weight: 900;
    display: grid; place-items: center; opacity: 0; transform: scale(.6); transition: .15s;
  }
  .cell.on .tick { opacity: 1; transform: scale(1); }
  .cell:focus-visible { outline: 2px solid var(--c); outline-offset: 2px; }

  .footer { display: flex; justify-content: space-between; gap: 10px; flex-wrap: wrap; color: var(--muted); font-size: 11px; padding: 16px 4px 0; }

  @media (max-width: 1000px) {
    .summary { grid-template-columns: repeat(3, minmax(0, 1fr)); }
  }
  @media (max-width: 840px) {
    .wrap { padding: 0 12px 30px; }
    h1 { font-size: 23px; }
    .toolbar { margin: 0 -12px 12px; padding: 10px 12px; }
    .field { flex: 1; }
    .select-wrap { min-width: 0; width: 100%; }
    .summary { grid-template-columns: 1fr 1fr; }
    .set-card { padding: 10px; }
    .overview { padding: 12px; }
    .ov-title p { display: none; }
  }
  @media (max-width: 560px) {
    .summary { grid-template-columns: 1fr; }
    .board { padding: 10px; }
    .board-head p { margin-left: 0; }
  }
</style>
</head>
<body>
<div class="wrap">
  <header class="hero">
    <div class="brand">
      <div class="mark">M</div>
      <div>
        <h1>Set Builder</h1>
        <p>The Crew Motorfest · сеты по категориям</p>
      </div>
    </div>
    <div class="hero-note"><b id="catCount">17</b> категорий · <b>7</b> сетов</div>
  </header>

  <div class="toolbar">
    <label class="field">
      <span>Категория</span>
      <div class="select-wrap">
        <img id="catIcon" src="" alt="">
        <select id="category"></select>
        <span class="chev">▾</span>
      </div>
    </label>
    <button class="ghost" id="reset" type="button">Сбросить</button>
  </div>

  <section class="overview">
    <details open>
      <summary>
        <div class="ov-title">
          <h2>Обзор категорий</h2>
          <p>Сколько деталей каждого сета уже есть. Клик по строке — открыть категорию.</p>
        </div>
        <div class="ov-right">
          <span class="pill"><b id="catCount2">17</b> категорий</span>
          <span class="chev">▾</span>
        </div>
      </summary>
      <div class="table-wrap">
        <table class="ov-table" id="overview"></table>
      </div>
      <div class="ov-note">«—» — сет недоступен для этого типа транспорта.</div>
    </details>
  </section>

  <section class="board">
    <div class="board-head">
      <div>
        <h2 class="board-title"><img id="boardTypeIcon" src="" alt=""><span id="boardTitle">Street Tier 1</span><em id="boardGroup">Авто</em></h2>
        <p id="boardHint">Клик по ячейке — отметить сет у детали. Можно отметить несколько сетов. Повторный клик — убрать.</p>
      </div>
      <span class="pill" title="Сколько деталей имеют хотя бы один отмеченный сет">Деталей <b id="filled">0/7</b></span>
    </div>
    <div class="summary" id="summary" aria-label="Прогресс по сетам"></div>
    <div class="table-wrap">
      <table id="grid" aria-label="Сеты по деталям"></table>
    </div>
    <div class="footer">
      <span>7 деталей × 2 аффикса = 14 слотов. Полный сет — 7/7.</span>
      <span>Состояние сохраняется в этом браузере автоматически.</span>
    </div>
  </section>
</div>

<script>
const ICONS = /*__ICONS__*/;

const SETS = [
__SETS__
];

const CATEGORIES = [
__CATS__
];

const SET_TYPES = __SET_TYPES__;

const KEY = "motorfest-set-builder-v3";
const WN_PREFIX = "motorfest-set-builder-v3:";

function rgba(hex, a) {
  const h = hex.replace("#", "");
  const r = parseInt(h.slice(0, 2), 16);
  const g = parseInt(h.slice(2, 4), 16);
  const b = parseInt(h.slice(4, 6), 16);
  return `rgba(${r}, ${g}, ${b}, ${a})`;
}

function blankCats() {
  const cats = {};
  CATEGORIES.forEach(c => { cats[c.id] = { slots: {} }; });
  return cats;
}

function availableSets(cat) {
  return SETS.filter(s => {
    const types = SET_TYPES[s.id] || ["car", "bike", "boat", "plane"];
    return types.indexOf(cat.kind) >= 0;
  });
}

function cleanSlots(cat, slots) {
  const validParts = new Set(cat.parts.map(p => p.id));
  const validSets = new Set(availableSets(cat).map(s => s.id));
  const out = {};
  Object.entries(slots || {}).forEach(([part, value]) => {
    if (!validParts.has(part)) return;
    const marks = {};
    if (typeof value === "string") {
      if (validSets.has(value)) marks[value] = true;
    } else if (Array.isArray(value)) {
      value.forEach(set => { if (validSets.has(set)) marks[set] = true; });
    } else if (value && typeof value === "object") {
      Object.keys(value).forEach(set => {
        if (validSets.has(set) && value[set]) marks[set] = true;
      });
    }
    if (Object.keys(marks).length) out[part] = marks;
  });
  return out;
}

function readRaw() {
  try {
    const local = localStorage.getItem(KEY);
    if (local) return local;
  } catch (e) {}
  const name = window.name || "";
  if (name.startsWith(WN_PREFIX)) return name.slice(WN_PREFIX.length);
  return null;
}

function load() {
  const base = { cat: CATEGORIES[0].id, cats: blankCats() };
  try {
    const raw = readRaw();
    if (raw) {
      const parsed = JSON.parse(raw);
      if (parsed && parsed.cats) {
        if (CATEGORIES.some(c => c.id === parsed.cat)) base.cat = parsed.cat;
        CATEGORIES.forEach(c => {
          const g = parsed.cats[c.id];
          if (g && typeof g === "object") {
            base.cats[c.id] = { slots: cleanSlots(c, g.slots) };
          }
        });
        return base;
      }
    }
  } catch (e) {}
  return base;
}

const state = load();
const categorySelect = document.getElementById("category");
const overview = document.getElementById("overview");
const grid = document.getElementById("grid");
const summary = document.getElementById("summary");
const filled = document.getElementById("filled");

function currentCat() {
  return CATEGORIES.find(c => c.id === state.cat) || CATEGORIES[0];
}
function currentSlots() {
  return state.cats[state.cat].slots;
}
function save() {
  const raw = JSON.stringify(state);
  try { localStorage.setItem(KEY, raw); } catch (e) {}
  try { window.name = WN_PREFIX + raw; } catch (e) {}
}

function buildSelect() {
  const groups = [];
  const byGroup = {};
  CATEGORIES.forEach(c => {
    if (!byGroup[c.group]) { byGroup[c.group] = []; groups.push(c.group); }
    byGroup[c.group].push(c);
  });
  categorySelect.innerHTML = groups.map(g => `
    <optgroup label="${g}">
      ${byGroup[g].map(c => `<option value="${c.id}">${c.name}</option>`).join("")}
    </optgroup>`).join("");
  categorySelect.value = state.cat;
}

function buildGrid() {
  const cat = currentCat();
  const parts = cat.parts;
  const sets = availableSets(cat);
  const head = sets.map(s => `
    <th class="set-head" scope="col" style="--c:${s.color};--c-soft:${rgba(s.color, .16)}">
      <img src="${ICONS[s.icon]}" alt="">
      <b>${s.name}</b>
      <span>${s.sub}</span>
    </th>`).join("");

  const rows = parts.map(p => `
    <tr>
      <th class="part-head" scope="row">
        <img src="${ICONS[p.icon]}" alt="">
        <div><b>${p.name}</b><span>${p.en}</span></div>
      </th>
      ${sets.map(s => `
        <td>
          <button class="cell" type="button" data-part="${p.id}" data-set="${s.id}"
            style="--c:${s.color};--c-soft:${rgba(s.color, .16)};--c-glow:${rgba(s.color, .30)}"
            title="Отметить ${s.name} у детали ${p.name}"
            aria-label="${s.name} у детали ${p.name}"
            aria-pressed="false">
            <img src="${ICONS[s.icon]}" alt="">
            <span class="tick" aria-hidden="true">✓</span>
          </button>
        </td>`).join("")}
    </tr>`).join("");

  grid.innerHTML = `<thead><tr><th class="corner" scope="col">Деталь</th>${head}</tr></thead><tbody>${rows}</tbody>`;
}

function syncCells() {
  const slots = currentSlots();
  document.querySelectorAll(".cell").forEach(btn => {
    const marks = slots[btn.dataset.part];
    const on = !!(marks && marks[btn.dataset.set]);
    btn.classList.toggle("on", on);
    btn.setAttribute("aria-pressed", on ? "true" : "false");
  });
  filled.textContent = currentCat().parts.filter(p => slots[p.id] && Object.keys(slots[p.id]).length).length + "/7";
}

function renderSummary() {
  const cat = currentCat();
  const slots = currentSlots();
  const parts = cat.parts;
  summary.innerHTML = availableSets(cat).map(s => {
    const n = parts.filter(p => slots[p.id] && slots[p.id][s.id]).length;
    const full = n === 7;
    return `
      <article class="set-card${full ? " full" : ""}" style="--c:${s.color};--c-soft:${rgba(s.color, .16)}">
        <img class="set-ico" src="${ICONS[s.icon]}" alt="">
        <div class="set-body">
          <div class="set-title"><b>${s.name}</b><em>${n}/7</em></div>
          <div class="bar" aria-hidden="true"><i style="width:${(n / 7) * 100}%"></i></div>
          <div class="set-foot">
            <span>${s.effect}</span>
            <button class="fill" type="button" data-fill="${s.id}" title="Отметить ${s.name} у всех 7 деталей">весь сет</button>
          </div>
        </div>
      </article>`;
  }).join("");
}

function renderOverview() {
  const head = SETS.map(s => `
    <th class="ov-set" scope="col" style="--c:${s.color};--c-soft:${rgba(s.color, .14)}">
      <img src="${ICONS[s.icon]}" alt="">
      <b>${s.name}</b>
    </th>`).join("");

  const rows = CATEGORIES.map(c => {
    const slots = state.cats[c.id].slots;
    const availSets = availableSets(c);
    const avail = new Set(availSets.map(s => s.id));
    const cells = SETS.map(s => {
      if (!avail.has(s.id)) {
        return `<td><span class="ov-badge na" title="${s.name} недоступен для категории ${c.name}">—</span></td>`;
      }
      const n = c.parts.filter(p => slots[p.id] && slots[p.id][s.id]).length;
      const cls = n === 7 ? " full" : (n ? " has" : "");
      const label = n === 7 ? "✓" : `${n}<span>/7</span>`;
      return `<td><span class="ov-badge${cls}" style="--c:${s.color};--c-soft:${rgba(s.color, .14)};--c-glow:${rgba(s.color, .28)}" title="${c.name} · ${s.name}: ${n}/7">${label}</span></td>`;
    }).join("");
    const complete = availSets.filter(s => c.parts.every(p => slots[p.id] && slots[p.id][s.id])).length;
    const allDone = complete === availSets.length;
    const on = c.id === state.cat ? " on" : "";
    return `<tr class="ov-row${on}" data-cat="${c.id}" tabindex="0" title="Открыть ${c.name}">
      <th class="ov-cat" scope="row"><img src="${ICONS[c.icon]}" alt=""><span>${c.name}</span><small>${c.group}</small></th>
      ${cells}
      <td class="ov-total"><span class="ov-badge total${allDone ? " full" : (complete ? " has" : "")}" style="--c:#2ee6c5;--c-soft:rgba(46,230,197,.14);--c-glow:rgba(46,230,197,.28)" title="Полностью собрано сетов: ${complete} из ${availSets.length}">${complete}<span>/${availSets.length}</span></span></td>
    </tr>`;
  }).join("");

  overview.innerHTML = `<thead><tr><th class="ov-cat ov-cat-head" scope="col">Категория</th>${head}<th class="ov-total ov-total-head" scope="col" title="Сколько сетов полностью собрано (все 7 деталей)">Собрано</th></tr></thead><tbody>${rows}</tbody>`;
}

function setCategory(id, opts) {
  opts = opts || {};
  const cat = CATEGORIES.find(c => c.id === id);
  if (!cat) return;
  state.cat = id;
  if (opts.persist !== false) save();

  categorySelect.value = id;
  document.getElementById("catIcon").src = ICONS[cat.icon];
  document.getElementById("boardTypeIcon").src = ICONS[cat.icon];
  document.getElementById("boardTitle").textContent = cat.name;
  document.getElementById("boardGroup").textContent = cat.group;

  buildGrid();
  syncCells();
  renderSummary();
  renderOverview();

  if (opts.scroll) {
    document.querySelector(".board").scrollIntoView({ behavior: "smooth", block: "start" });
  }
}

categorySelect.addEventListener("change", () => setCategory(categorySelect.value, { scroll: true }));

overview.addEventListener("click", event => {
  const row = event.target.closest("tr[data-cat]");
  if (row) setCategory(row.dataset.cat, { scroll: true });
});
overview.addEventListener("keydown", event => {
  if (event.key !== "Enter" && event.key !== " ") return;
  const row = event.target.closest("tr[data-cat]");
  if (row) {
    event.preventDefault();
    setCategory(row.dataset.cat, { scroll: true });
  }
});

grid.addEventListener("click", event => {
  const cell = event.target.closest(".cell");
  if (!cell) return;
  const slots = currentSlots();
  const part = cell.dataset.part;
  const set = cell.dataset.set;
  if (!slots[part]) slots[part] = {};
  if (slots[part][set]) {
    delete slots[part][set];
  } else {
    slots[part][set] = true;
  }
  if (!Object.keys(slots[part]).length) delete slots[part];
  save();
  syncCells();
  renderSummary();
  renderOverview();
});

summary.addEventListener("click", event => {
  const fill = event.target.closest(".fill");
  if (!fill) return;
  const slots = currentSlots();
  const set = fill.dataset.fill;
  currentCat().parts.forEach(p => {
    if (!slots[p.id]) slots[p.id] = {};
    slots[p.id][set] = true;
  });
  save();
  syncCells();
  renderSummary();
  renderOverview();
});

document.getElementById("reset").addEventListener("click", () => {
  const cat = currentCat();
  if (!Object.keys(currentSlots()).length) return;
  if (confirm(`Сбросить раскладку для «${cat.name}»?`)) {
    state.cats[state.cat].slots = {};
    save();
    syncCells();
    renderSummary();
    renderOverview();
  }
});

document.getElementById("catCount").textContent = CATEGORIES.length;
document.getElementById("catCount2").textContent = CATEGORIES.length;
buildSelect();
setCategory(state.cat, { persist: false });
</script>
</body>
</html>
"""

html = (
    template
    .replace("/*__ICONS__*/", json.dumps(icons, ensure_ascii=False))
    .replace("__SETS__", sets_js)
    .replace("__CATS__", cats_js)
    .replace("__SET_TYPES__", set_types_js)
)

out = os.path.join(HERE, "motorfest-parts.html")
with open(out, "w", encoding="utf-8") as fh:
    fh.write(html)
print(out, len(html), "bytes")
