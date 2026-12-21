"""Пример: подвесная тумба 1800 со столешницей и пеналом — комплект из 5 листов A3 + DXF.

Запуск:  python build.py            -> vanity_1800.pdf, vanity_1800.dxf, превью листов в ./preview
Все размеры деталей и спецификация считаются из параметров ниже — поменяйте их и перезапустите.
Эталон оформления (реальный проект, ред.6) лежит в ./reference.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts"))
from cabinet_set import Project  # noqa: E402

# ------------------------------------------------------------ параметры
W, D = 1800, 400          # полная ширина, глубина
FLOOR_GAP = 250           # низ изделия от пола (подвесное)
TOP = 900                 # верх столешницы
CEIL = 2700               # потолок
MODS = [450, 450, 450, 450]   # модули тумбы
PEN_W = 450               # пенал справа на столешнице, до потолка
t, ft, ct, bt = 16, 19, 20, 6   # ЛДСП, фасад МДФ, столешница-камень, задняя ХДФ
GAP = 2                   # зазор фасада от края корпуса
MID = 4                   # зазор между фасадами
FRONT_TOP_H = 200         # верхний (мелкий) ящик
PEN_SHELVES = 5
SINK_X = 675              # ось раковины от левого края
REV, DATE = 1, "01.01.2027"

H_BODY = TOP - ct - FLOOR_GAP            # высота корпуса тумбы
PEN_H = CEIL - TOP                       # высота пенала
FRONT_W = MODS[0] - 2 * GAP
FRONT_BOT_H = H_BODY - 2 * GAP - MID - FRONT_TOP_H
xs = [0]
for m in MODS:
    xs.append(xs[-1] + m)
PEN_X = W - PEN_W

pr = Project("ТУМБА СО СТОЛЕШНИЦЕЙ И ПЕНАЛОМ",
             "Подвесное изделие. Задание на изготовление корпусной мебели",
             materials=f"ЛДСП {t} / МДФ {ft} / камень {ct}",
             overall=f"{W} x {D} x {CEIL - FLOOR_GAP}", rev=REV, date=DATE)


def walls(v, left=True, floor=True, ceil=True, w=W, ext=80, th=60):
    if floor:
        v.rect(-ext, -th, w + 2 * ext, th, "wall")
        v.text(-ext + 40, -th / 2, "чистый пол", size=1.6, va="center", color="#555")
    if ceil:
        v.rect(-ext, CEIL, w + 2 * ext, th, "wall")
        v.text(-ext + 40, CEIL + th / 2, "потолок", size=1.6, va="center", color="#555")
    if left:
        v.rect(-th, 0, th, CEIL, "wall")


# ============================================================ Лист 1. Фасад
sh = pr.sheet("Фасад изделия")
v = sh.view(40, 112, 12, title="ФАСАД", note="двери и ящики закрыты")
walls(v)
v.rect(0, FLOOR_GAP, W, H_BODY, "body")
for i, x in enumerate(xs[:-1]):
    fx = x + GAP
    v.rect(fx, FLOOR_GAP + GAP, FRONT_W, FRONT_BOT_H, "front", label=f"Ф{i + 1}·низ")
    v.rect(fx, FLOOR_GAP + GAP + FRONT_BOT_H + MID, FRONT_W, FRONT_TOP_H, "front", label=f"Ф{i + 1}·верх")
v.rect(0, TOP - ct, W, ct, "top")
v.text(30, TOP + 250, f"столешница камень {ct}, на всю ширину {W}", size=1.7, color="#555")
v.rect(SINK_X - 250, TOP, 500, 130, "tech", label="раковина накладная", label_size=1.6)
v.rect(PEN_X, TOP, PEN_W, PEN_H, "body")
v.rect(PEN_X + GAP, TOP + GAP, PEN_W - 2 * GAP, PEN_H - 2 * GAP, "front", label="Ф5 пенал")
v.axis(SINK_X, TOP - 60, SINK_X, TOP + 220)
v.chain_h(xs, FLOOR_GAP, offset=-110, total_text=f"{W}  полная ширина")
v.chain_h([0, PEN_X, W], CEIL, offset=80, total=False)
v.chain_v([0, FLOOR_GAP, TOP, CEIL], W, offset=110, total_text=f"{CEIL}  пол–потолок")
v.dim_v(FLOOR_GAP + GAP, FLOOR_GAP + GAP + FRONT_BOT_H, 0, offset=-120)
v.dim_v(FLOOR_GAP + GAP + FRONT_BOT_H + MID, FLOOR_GAP + H_BODY - GAP, 0, offset=-120)

sh.panel(205, 285, 80, 100, "ИСХОДНЫЕ ПАРАМЕТРЫ", [
    ("Полная ширина", W), ("Глубина", D), ("Низ изделия от пола", FLOOR_GAP),
    ("Верх столешницы", TOP), ("Потолок", CEIL),
    ("Модули тумбы", " / ".join(map(str, MODS))), ("Высота корпуса тумбы", H_BODY),
    ("Фасад низ / верх", f"{FRONT_W}×{FRONT_BOT_H} / {FRONT_W}×{FRONT_TOP_H}"),
    ("Ящиков в тумбе", 2 * len(MODS)), ("Пенал (Ш×В×Г)", f"{PEN_W}×{PEN_H}×{D}"),
    ("Полок в пенале", PEN_SHELVES),
])
sh.notes(205, 278, 80, None, "КРЕПЛЕНИЕ — ПОДВЕСНОЕ ИЗДЕЛИЕ", [
    f"• Изделие пола не касается: низ на отм. +{FLOOR_GAP}.",
    "• Монтажная шина / закладной брусок поз.15 по всей ширине — верхний пояс тумбы.",
    "• Усиленные подвесы: тумба 6 шт., пенал 4 шт.",
    "• Анкеры только в несущее основание; по ГКЛ — только на закладные.",
    "• Порядок: навеска тумбы → столешница → пенал на столешницу и к стене.",
    "• Вырезы под смеситель и слив сверить с паспортом раковины ДО распила.",
])

# ============================================================ Лист 2. Корпус + разрез
sh = pr.sheet("Корпус со снятыми фасадами, разрез А-А")
v = sh.view(30, 112, 13, title="КОРПУС (фасады сняты)")
walls(v)
v.rect(0, FLOOR_GAP, t, H_BODY, "panel")
v.rect(W - t, FLOOR_GAP, t, H_BODY, "panel")
for x in xs[1:-1]:
    v.rect(x - t / 2, FLOOR_GAP + t, t, H_BODY - 2 * t, "panel")
v.rect(t, FLOOR_GAP, W - 2 * t, t, "panel")
v.rect(t, FLOOR_GAP + H_BODY - t, W - 2 * t, t, "panel")
v.rect(t, FLOOR_GAP + t, W - 2 * t, H_BODY - 2 * t, "back")
v.rect(0, TOP - ct, W, ct, "top")
v.rect(PEN_X, TOP, t, PEN_H, "panel")
v.rect(W - t, TOP, t, PEN_H, "panel")
v.rect(PEN_X + t, TOP, PEN_W - 2 * t, t, "panel")
v.rect(PEN_X + t, CEIL - t, PEN_W - 2 * t, t, "panel")
step = (PEN_H - 2 * t) / (PEN_SHELVES + 1)
for i in range(1, PEN_SHELVES + 1):
    v.rect(PEN_X + t, TOP + t + i * step - t / 2, PEN_W - 2 * t, t, "shelf")
inner = [xs[0] + t] + [x - t / 2 for x in xs[1:-1]]
inner_r = [x - t / 2 for x in xs[1:-1]] + [W - t]
v.chain_h(xs, FLOOR_GAP, offset=-110, total_text=f"{W}")
for a, b in zip([t] + [x + t / 2 for x in xs[1:-1]], inner_r):
    v.dim_h(a, b, FLOOR_GAP + H_BODY, offset=60)
v.chain_v([FLOOR_GAP, TOP - ct, TOP, CEIL], W, offset=100, total=False)

v2 = sh.view(225, 112, 13, title="РАЗРЕЗ А-А", note="вид сбоку")
walls(v2, left=False, w=D + 100)
v2.rect(D, 0, 40, CEIL, "wall")
v2.rect(0, FLOOR_GAP, D, H_BODY, "body")
v2.rect(0, FLOOR_GAP, ft, H_BODY, "front")
v2.rect(D - bt, FLOOR_GAP + t, bt, H_BODY - 2 * t, "back")
v2.rect(0, TOP - ct, D, ct, "top")
v2.rect(0, TOP, D, PEN_H, "body")
v2.rect(0, TOP, ft, PEN_H, "front")
for i in range(1, PEN_SHELVES + 1):
    v2.rect(ft + 20, TOP + t + i * step - t / 2, D - ft - 20 - bt, t, "shelf")
v2.dim_h(0, D, FLOOR_GAP, offset=-110)
v2.chain_v([0, FLOOR_GAP, FLOOR_GAP + H_BODY, TOP, CEIL], 0, offset=-90, total=False)
sh.notes(18, 80, 270, None, "ПРИМЕЧАНИЯ К ЛИСТУ", [
    f"1. Корпус ЛДСП {t} влагостойкое, кромка 2 мм на видимые торцы, 0,4 мм на скрытые. "
    f"Задние стенки ХДФ {bt} в паз.",
    f"2. Полки пенала переставные, отступ от фасада 20 мм — вкладной фасад не должен упираться в полку.",
], warn=False)

# ============================================================ Лист 3. Планы
sh = pr.sheet("Планы, столешница")
v = sh.view(40, 330, 9, title=f"ПЛАН ТУМБЫ (отм. +{FLOOR_GAP + H_BODY // 2})")
v.rect(-80, D, W + 160, 60, "wall")
v.rect(0, 0, W, D, "body")
for x in xs[1:-1]:
    v.rect(x - t / 2, 0, t, D - bt, "panel")
v.rect(0, 0, t, D, "panel"); v.rect(W - t, 0, t, D, "panel")
v.rect(t, D - bt, W - 2 * t, bt, "back")
for i, x in enumerate(xs[:-1]):
    v.rect(x + GAP, -ft, FRONT_W, ft, "front")
    v.text(x + MODS[i] / 2, D / 2, f"М{i + 1}", size=2.0, ha="center", va="center", color="#777")
v.chain_h(xs, 0, offset=-90, total_text=f"{W}")
v.dim_v(0, D, W, offset=90)

v = sh.view(40, 200, 9, title="СТОЛЕШНИЦА (вид сверху)", note=f"камень {ct} мм, цельная")
v.rect(-80, D, W + 160, 60, "wall")
v.rect(0, 0, W, D, "top")
v.rect(SINK_X - 250, 10, 500, 380, "tech")
v.text(SINK_X - 240, 25, "контур раковины 500×380 (по факту)", size=1.6, color="#777")
v.circle(SINK_X, D - 70, 35, label="смеситель Ø35")
v.circle(SINK_X, 220, 70, label="слив Ø70")
v.rect(PEN_X, 0, PEN_W, D, "hidden")
v.text(PEN_X + PEN_W / 2, D / 2, "зона пенала", size=1.7, ha="center", va="center", color="#777")
v.dim_h(0, SINK_X, 0, offset=-80, text=f"{SINK_X}  ось раковины")
v.dim_h(0, W, 0, offset=-160)
v.dim_v(0, D, W, offset=90)
sh.notes(18, 140, 270, None, "ПРИМЕЧАНИЯ", [
    "1. Отверстия под смеситель и слив — по паспорту выбранной раковины и смесителя, сверить до распила камня.",
    "2. Столешница опирается на корпус тумбы по всей длине; пенал стоит на столешнице и крепится к стене отдельно.",
    "3. Шов столешницы со стеной — санитарный силикон; торцы камня полированные.",
], warn=False)

# ============================================================ Лист 4. Спецификация
parts = [
    ("Боковина тумбы", H_BODY, D, 2, f"ЛДСП {t}", "2 мм видимые"),
    ("Перегородка тумбы", H_BODY - 2 * t, D - bt, len(MODS) - 1, f"ЛДСП {t}", "2 мм перед"),
    ("Дно / крышка тумбы", W - 2 * t, D, 2, f"ЛДСП {t}", "2 мм перед"),
    ("Задняя стенка тумбы", W - 2 * t + 8, H_BODY - 2 * t + 8, 1, f"ХДФ {bt}", "— в паз"),
    ("Фасад ящика низ", FRONT_W, FRONT_BOT_H, len(MODS), f"МДФ {ft}", "эмаль, кругом"),
    ("Фасад ящика верх", FRONT_W, FRONT_TOP_H, len(MODS), f"МДФ {ft}", "эмаль, кругом"),
    ("Столешница", W, D, 1, f"камень {ct}", "полир. торцы"),
    ("Боковина пенала", PEN_H, D, 2, f"ЛДСП {t}", "2 мм видимые"),
    ("Крыша / дно пенала", PEN_W - 2 * t, D, 2, f"ЛДСП {t}", "2 мм перед"),
    ("Полка пенала", PEN_W - 2 * t - 2, D - ft - 20 - bt, PEN_SHELVES, f"ЛДСП {t}", "2 мм перед"),
    ("Задняя стенка пенала", PEN_H - 2 * t + 8, PEN_W - 2 * t + 8, 1, f"ХДФ {bt}", "— в паз"),
    ("Фасад пенала", PEN_W - 2 * GAP, PEN_H - 2 * GAP, 1, f"МДФ {ft}", "эмаль, кругом"),
    ("Короб ящика", "по системе", "направл.", 2 * len(MODS), f"ЛДСП {t}", "0,4 мм"),
    ("Закладной брусок (монтаж)", W - 2 * t, 60, 1, "сосна 40×60", "—"),
]
sh = pr.sheet("Спецификация деталей, фурнитура, технические требования")
y = sh.table(14, 400, ["Поз.", "Наименование", "Длина", "Ширина", "Кол-во", "Материал", "Кромка"],
             [[i + 1, *p] for i, p in enumerate(parts)],
             widths=[12, 78, 22, 22, 18, 36, 81], title="СПЕЦИФИКАЦИЯ ДЕТАЛЕЙ")
n_drawers = 2 * len(MODS)
hw = [
    ("Направляющие полного выдвижения, скрытые, 30 кг", f"{n_drawers} пар", "по 2 на модуль"),
    ("Механизм TIP-ON для ящиков", f"{n_drawers} шт.", "без ручек"),
    ("Петли Blum CLIP top 110° + TIP-ON двери", "4 шт.", "фасад пенала"),
    ("Подвес мебельный усиленный", "10 шт.", "тумба 6 + пенал 4"),
    ("Полкодержатели", f"{PEN_SHELVES * 4} шт.", "пенал"),
    ("Анкер в несущее основание", "по месту", "по типу стены"),
]
y = sh.table(14, y - 8, ["Фурнитура", "Кол-во", "Примечание"], [list(h) for h in hw],
             widths=[140, 40, 89], title="ФУРНИТУРА")
sh.notes(14, y - 6, 269, None, "ТЕХНИЧЕСКИЕ ТРЕБОВАНИЯ", [
    f"1. Все размеры в мм. Габарит изделия {W} × {D} × {CEIL - FLOOR_GAP}, низ на отм. +{FLOOR_GAP}.",
    "2. Размеры деталей — по этой спецификации; при расхождении с текстом — верен чертёж.",
    f"3. Фасады МДФ {ft}, зазор от края корпуса {GAP} мм, между фасадами {MID} мм.",
    "4. Вырезы под сантехнику и технику сверять с паспортами купленных моделей до распила.",
    "5. Фасад у стены — петли zero protrusion, иначе дверь не откроется.",
    "6. Узнать у мастерской программу/формат файлов; DXF приложен как подложка.",
], warn=False)

# ============================================================ Лист 5. Узел
sh = pr.sheet("Узел 1. Разрез ящика")
v = sh.view(50, 200, 4, title="УЗЕЛ 1. РАЗРЕЗ СЕКЦИИ (2 ящика)", note="вид сбоку")
v.rect(0, 0, D, H_BODY, "body")
v.rect(0, 0, D, t, "panel")
v.rect(D - bt, t, bt, H_BODY - 2 * t, "back")
v.rect(0, H_BODY - t, D, t, "panel")
yb = GAP
v.rect(-ft, yb, ft, FRONT_BOT_H, "front", label="фронт", label_size=1.6)
v.rect(10, t + 10, D - bt - 30, FRONT_BOT_H - 60, "insert", label="нижний ящик", label_size=2.0)
yt = GAP + FRONT_BOT_H + MID
v.rect(-ft, yt, ft, FRONT_TOP_H, "front")
v.rect(10, yt + 10, D - bt - 30, FRONT_TOP_H - 50, "insert", label="верхний ящик (мелкий)", label_size=2.0)
v.line(10, t + 25, D - bt - 20, t + 25, kind="tech")
v.line(10, yt + 25, D - bt - 20, yt + 25, kind="tech")
v.chain_v([0, yb, yb + FRONT_BOT_H, yt, yt + FRONT_TOP_H, H_BODY], -ft, offset=-60, total=True)
v.dim_h(-ft, D, H_BODY, offset=40)
sh.notes(170, 358, 115, None, "ПРИМЕЧАНИЯ К УЗЛУ", [
    "1. Направляющие скрытые, полного выдвижения, нагрузка 30 кг — модель выбрать до заказа, "
    "по ней считается короб.",
    "2. Открывание нажатием (TIP-ON), ручек нет.",
    f"3. Верхний ящик мелкий ({FRONT_TOP_H} мм по фасаду) — под косметику.",
    "4. Дно ящика — ЛДСП 16 влагостойкое.",
    "5. Глубина короба = глубина корпуса − задняя стенка − 10 мм запаса.",
])

if __name__ == "__main__":
    os.makedirs(os.path.join(HERE, "preview"), exist_ok=True)
    pr.save(os.path.join(HERE, "vanity_1800.pdf"), os.path.join(HERE, "vanity_1800.dxf"),
            png_dir=os.path.join(HERE, "preview"))
    print("OK:", len(pr.sheets), "листов")
