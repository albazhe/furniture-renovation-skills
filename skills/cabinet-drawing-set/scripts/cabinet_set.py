"""cabinet_set — комплект производственных чертежей корпусной мебели.

Из одного описания строит:
  * многолистовой PDF A3 (рамка, основная надпись «Лист N из M», виды с масштабами,
    размерные цепи, панели «Исходные параметры» / «Крепление», таблицы, примечания);
  * DXF R2010 в мм с геометрией всех видов в натуральную величину (1:1) по слоям —
    подложка для мебельной мастерской / ЧПУ.

Зависимости: pip install ezdxf matplotlib

Мини-пример:
    from cabinet_set import Project
    pr = Project("ТУМБА", "Задание на изготовление", materials="ЛДСП 16 / МДФ 19",
                 overall="600 x 450 x 800", rev=1, date="01.01.2027")
    sh = pr.sheet("Фасад")
    v = sh.view(40, 120, scale=10, title="ФАСАД")
    v.rect(0, 0, 600, 800, "body")
    v.dim_h(0, 600, y=0, offset=-60)
    pr.save("out.pdf", "out.dxf")

Координаты видов — миллиметры изделия (отм. 0 = чистый пол, x = 0 — левый край).
Координаты листа — миллиметры листа A3 (0..297 по X, 0..420 по Y, начало внизу слева).
"""
from __future__ import annotations

import textwrap
from dataclasses import dataclass, field

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.backends.backend_pdf import PdfPages  # noqa: E402
from matplotlib.patches import Circle, Polygon, Rectangle  # noqa: E402

import ezdxf  # noqa: E402
from ezdxf.enums import TextEntityAlignment  # noqa: E402

# ---------------------------------------------------------------- оформление
A3 = (297.0, 420.0)            # портрет, мм
MARGIN = 8.0                   # рамка от края листа
TB_H = 34.0                    # высота основной надписи
INK = "#1d1d1f"
DIM = "#c0392b"                # размеры — красным, как в образце
AXIS = "#2f6fb0"
FONT = "DejaVu Sans"           # есть кириллица; в DXF — OpenSans
PT = 72 / 25.4                 # мм -> pt

LAYERS = {
    "00-ОСИ": 5, "01-СТЕНЫ": 8, "03-КОРПУС": 7, "04-ФАСАДЫ": 3, "05-ПОЛКИ": 30,
    "06-ОТВЕРСТИЯ": 1, "07-РАЗМЕРЫ": 1, "08-ТЕКСТ": 2, "09-СТОЛЕШНИЦА": 5,
    "10-ТЕХОТСЕК": 4, "11-ЗАДНЯЯ": 3, "12-ПРИМЕЧАНИЯ": 1,
}

# вид детали -> слой DXF и стиль в PDF
KINDS = {
    "wall":   dict(layer="01-СТЕНЫ", fc="#cfcfcf", ec="#555", lw=0.4, hatch="////"),
    "body":   dict(layer="03-КОРПУС", fc="#ffffff", ec=INK, lw=0.7),
    "panel":  dict(layer="03-КОРПУС", fc="#eeeeee", ec=INK, lw=0.6),
    "front":  dict(layer="04-ФАСАДЫ", fc="#ececec", ec=INK, lw=0.8),
    "shelf":  dict(layer="05-ПОЛКИ", fc="#f3e1c2", ec="#c8964f", lw=0.5),
    "insert": dict(layer="05-ПОЛКИ", fc="#d9c19a", ec="#9b7a45", lw=0.5),
    "top":    dict(layer="09-СТОЛЕШНИЦА", fc="#d9d9d9", ec=INK, lw=0.7),
    "back":   dict(layer="11-ЗАДНЯЯ", fc="#f4f4f4", ec="#777", lw=0.4),
    "tech":   dict(layer="10-ТЕХОТСЕК", fc="none", ec="#777", lw=0.5, ls=(0, (4, 2))),
    "hidden": dict(layer="10-ТЕХОТСЕК", fc="none", ec="#999", lw=0.4, ls=(0, (2, 2))),
    "hole":   dict(layer="06-ОТВЕРСТИЯ", fc="#ffffff", ec=INK, lw=0.5),
}


def _pt(mm: float) -> float:
    return mm * PT


def wrap(text: str, width_mm: float, size_mm: float) -> list[str]:
    """Перенос строки по ширине блока (оценка ширины символа ~0.55 высоты)."""
    chars = max(8, int(width_mm / (size_mm * 0.56)))
    out: list[str] = []
    for para in text.split("\n"):
        out += textwrap.wrap(para, chars, subsequent_indent="   " if para.lstrip()[:1] in "•-0123456789" else "") or [""]
    return out


# ---------------------------------------------------------------- вид
@dataclass
class _Prim:
    kind: str
    data: dict


@dataclass
class View:
    """Проекция/сечение/узел: рисуется в мм изделия, на лист выводится в масштабе 1:scale."""
    sheet: "Sheet"
    x: float                       # положение на листе: куда попадает точка (0,0) изделия
    y: float
    scale: float
    title: str | None = None
    note: str | None = None
    prims: list[_Prim] = field(default_factory=list)

    # --- геометрия
    def rect(self, x, y, w, h, kind="body", label=None, label_size=2.0):
        self.prims.append(_Prim("rect", dict(x=x, y=y, w=w, h=h, kind=kind)))
        if label:
            self.text(x + w / 2, y + h / 2, label, size=label_size, ha="center", va="center")
        return self

    def poly(self, pts, kind="body", closed=True):
        self.prims.append(_Prim("poly", dict(pts=list(pts), kind=kind, closed=closed)))
        return self

    def line(self, x1, y1, x2, y2, kind="body", axis=False):
        self.prims.append(_Prim("line", dict(p=(x1, y1, x2, y2), kind=kind, axis=axis)))
        return self

    def axis(self, x1, y1, x2, y2):
        return self.line(x1, y1, x2, y2, kind="body", axis=True)

    def circle(self, cx, cy, d, kind="hole", label=None):
        self.prims.append(_Prim("circle", dict(c=(cx, cy), r=d / 2, kind=kind)))
        if label:
            self.text(cx + d / 2 + 15 * self.scale / 10, cy, label, size=1.8, ha="left", va="center", color=DIM)
        return self

    def text(self, x, y, s, size=2.0, ha="left", va="baseline", color=INK, bold=False, rot=0):
        """size — высота текста НА ЛИСТЕ в мм."""
        self.prims.append(_Prim("text", dict(x=x, y=y, s=s, size=size, ha=ha, va=va,
                                             color=color, bold=bold, rot=rot)))
        return self

    def section_mark(self, x, y, name, length=120, vertical=False):
        """Метка разреза: короткий штрих + буква (например, «А»)."""
        if vertical:
            self.line(x, y, x, y + length, kind="tech")
            self.text(x, y + length + 20 * self.scale / 10, name, size=2.6, ha="center", color=AXIS, bold=True)
        else:
            self.line(x, y, x + length, y, kind="tech")
            self.text(x + length + 10 * self.scale / 10, y, name, size=2.6, ha="left", va="center",
                      color=AXIS, bold=True)
        return self

    # --- размеры
    def dim_h(self, x1, x2, y, offset=-50.0, text=None, y2=None):
        """Горизонтальный размер между x1..x2; выносные от y (и y2 для второй точки) до y+offset."""
        self.prims.append(_Prim("dim", dict(p1=(x1, y), p2=(x2, y if y2 is None else y2),
                                            base=y + offset, axis="h", text=text)))
        return self

    def dim_v(self, y1, y2, x, offset=-50.0, text=None, x2=None):
        """Вертикальный размер между y1..y2; выносные от x до x+offset."""
        self.prims.append(_Prim("dim", dict(p1=(x, y1), p2=(x if x2 is None else x2, y2),
                                            base=x + offset, axis="v", text=text)))
        return self

    def chain_h(self, xs, y, offset=-50.0, total=True, total_text=None, step=None):
        """Цепочка горизонтальных размеров по точкам xs + общий размер ниже."""
        for a, b in zip(xs, xs[1:]):
            self.dim_h(a, b, y, offset)
        if total and len(xs) > 2:
            st = step if step is not None else (abs(offset) * 0.8 + 20 * self.scale / 10) * (1 if offset > 0 else -1)
            self.dim_h(xs[0], xs[-1], y, offset + st, text=total_text)
        return self

    def chain_v(self, ys, x, offset=-50.0, total=True, total_text=None, step=None):
        for a, b in zip(ys, ys[1:]):
            self.dim_v(a, b, x, offset)
        if total and len(ys) > 2:
            st = step if step is not None else (abs(offset) * 0.8 + 20 * self.scale / 10) * (1 if offset > 0 else -1)
            self.dim_v(ys[0], ys[-1], x, offset + st, text=total_text)
        return self

    # --- служебное
    def bbox(self):
        xs, ys = [], []
        for p in self.prims:
            d = p.data
            if p.kind == "rect":
                xs += [d["x"], d["x"] + d["w"]]; ys += [d["y"], d["y"] + d["h"]]
            elif p.kind == "poly":
                xs += [q[0] for q in d["pts"]]; ys += [q[1] for q in d["pts"]]
            elif p.kind == "line":
                xs += [d["p"][0], d["p"][2]]; ys += [d["p"][1], d["p"][3]]
            elif p.kind == "circle":
                xs += [d["c"][0] - d["r"], d["c"][0] + d["r"]]; ys += [d["c"][1] - d["r"], d["c"][1] + d["r"]]
            elif p.kind == "dim":
                xs += [d["p1"][0], d["p2"][0]]; ys += [d["p1"][1], d["p2"][1]]
                (ys if d["axis"] == "h" else xs).append(d["base"])
        if not xs:
            return 0, 0, 0, 0
        return min(xs), min(ys), max(xs), max(ys)

    def S(self, x, y):
        """мм изделия -> мм листа."""
        return self.x + x / self.scale, self.y + y / self.scale

    def scale_label(self) -> str:
        s = self.scale
        return f"М 1:{int(s) if float(s).is_integer() else str(s).replace('.', ',')}"


# ---------------------------------------------------------------- лист
class Sheet:
    def __init__(self, project: "Project", n: int, caption: str):
        self.project, self.n, self.caption = project, n, caption
        self.views: list[View] = []
        self.items: list[tuple] = []     # элементы уровня листа (панели, таблицы, тексты)

    def view(self, x, y, scale, title=None, note=None) -> View:
        v = View(self, x, y, scale, title, note)
        self.views.append(v)
        return v

    def text(self, x, y, s, size=2.4, bold=False, color=INK, ha="left", va="baseline"):
        self.items.append(("text", dict(x=x, y=y, s=s, size=size, bold=bold, color=color, ha=ha, va=va)))
        return self

    def heading(self, x, y, s, sub=None):
        self.text(x, y, s, size=4.2, bold=True)
        if sub:
            self.text(x, y - 6, sub, size=2.2, color="#555")
        return self

    def panel(self, x, y, w, h, title, rows, warn=False, size=2.0):
        """Панель «ключ — значение» (Исходные параметры). y — НИЖНИЙ край."""
        self.items.append(("panel", dict(x=x, y=y, w=w, h=h, title=title, rows=rows, warn=warn, size=size)))
        return self

    def notes(self, x, y, w, h, title, lines, warn=True, size=2.0):
        """Блок примечаний (строки переносятся по ширине).

        h задан  -> y — НИЖНИЙ край блока.
        h=None   -> высота по тексту, y — ВЕРХНИЙ край. Возвращает нижний край блока.
        """
        if h is None:
            n = sum(len(wrap(ln, w - 8, size)) for ln in lines)
            h = 16 + n * size * 1.55 + len(lines) * size * 0.4
            y = y - h
        self.items.append(("notes", dict(x=x, y=y, w=w, h=h, title=title, lines=lines, warn=warn, size=size)))
        return y

    def table(self, x, y_top, headers, rows, widths, row_h=6.0, size=2.0, title=None):
        """Таблица (спецификация/фурнитура). y_top — ВЕРХНИЙ край. Возвращает нижний край."""
        self.items.append(("table", dict(x=x, y=y_top, headers=headers, rows=rows, widths=widths,
                                         row_h=row_h, size=size, title=title)))
        return y_top - (len(rows) + 1) * row_h - (8 if title else 0)

    def image(self, path, x, y, w, h, caption=None):
        self.items.append(("image", dict(path=path, x=x, y=y, w=w, h=h, caption=caption)))
        return self

    # --- рендер
    def render(self, total: int):
        W, H = A3
        fig = plt.figure(figsize=(W / 25.4, H / 25.4))
        ax = fig.add_axes([0, 0, 1, 1])
        ax.set_xlim(0, W); ax.set_ylim(0, H); ax.set_aspect("equal"); ax.axis("off")
        plt.rcParams["font.family"] = FONT
        ax.add_patch(Rectangle((MARGIN, MARGIN), W - 2 * MARGIN, H - 2 * MARGIN, fill=False, lw=1.0, ec=INK))
        for v in self.views:
            self._draw_view(ax, v)
        for kind, d in self.items:
            getattr(self, f"_draw_{kind}")(ax, **d)
        self._title_block(ax, total)
        return fig

    def _txt(self, ax, x, y, s, size=2.0, bold=False, color=INK, ha="left", va="baseline", rot=0):
        ax.text(x, y, s, fontsize=_pt(size) / 1.0, fontweight="bold" if bold else "normal",
                color=color, ha=ha, va=va, rotation=rot, family=FONT)

    def _style(self, kind):
        return KINDS.get(kind, KINDS["body"])

    def _draw_view(self, ax, v: View):
        for p in v.prims:
            d = p.data
            if p.kind == "rect":
                st = self._style(d["kind"])
                x, y = v.S(d["x"], d["y"])
                ax.add_patch(Rectangle((x, y), d["w"] / v.scale, d["h"] / v.scale, fc=st["fc"], ec=st["ec"],
                                       lw=st["lw"], hatch=st.get("hatch"), ls=st.get("ls", "solid")))
            elif p.kind == "poly":
                st = self._style(d["kind"])
                ax.add_patch(Polygon([v.S(*q) for q in d["pts"]], closed=d["closed"], fc=st["fc"],
                                     ec=st["ec"], lw=st["lw"], ls=st.get("ls", "solid")))
            elif p.kind == "line":
                st = self._style(d["kind"])
                (x1, y1), (x2, y2) = v.S(*d["p"][:2]), v.S(*d["p"][2:])
                if d["axis"]:
                    ax.plot([x1, x2], [y1, y2], color=AXIS, lw=0.4, ls=(0, (8, 2, 1, 2)))
                else:
                    ax.plot([x1, x2], [y1, y2], color=st["ec"], lw=st["lw"], ls=st.get("ls", "solid"))
            elif p.kind == "circle":
                st = self._style(d["kind"])
                ax.add_patch(Circle(v.S(*d["c"]), d["r"] / v.scale, fc=st["fc"], ec=st["ec"], lw=st["lw"]))
            elif p.kind == "text":
                x, y = v.S(d["x"], d["y"])
                self._txt(ax, x, y, d["s"], d["size"], d["bold"], d["color"], d["ha"], d["va"], d["rot"])
            elif p.kind == "dim":
                self._draw_dim(ax, v, d)
        if v.title:
            x0, y0, x1, y1 = v.bbox()
            tx, ty = v.S(x0, y1)
            self._txt(ax, tx, ty + 7, v.title, 3.0, bold=True)
            self._txt(ax, tx + len(v.title) * 3.0 * 0.72 + 4, ty + 7, v.scale_label(), 2.2, color="#666")
            if v.note:
                self._txt(ax, tx, ty + 3, v.note, 1.8, color="#666")

    def _draw_dim(self, ax, v: View, d):
        (x1, y1), (x2, y2) = d["p1"], d["p2"]
        tick = 1.1
        if d["axis"] == "h":
            b = d["base"]
            A, B = v.S(x1, b), v.S(x2, b)
            for (px, py) in ((x1, y1), (x2, y2)):
                sx, sy = v.S(px, py)
                ext = 1.2 if b < py else -1.2
                ax.plot([sx, sx], [sy, A[1] - ext], color=DIM, lw=0.3)
            ax.plot([A[0] - 1.5, B[0] + 1.5], [A[1], A[1]], color=DIM, lw=0.35)
            for X in (A[0], B[0]):
                ax.plot([X - tick / 2, X + tick / 2], [A[1] - tick / 2, A[1] + tick / 2], color=DIM, lw=0.7)
            val = d["text"] or f"{abs(x2 - x1):g}"
            self._txt(ax, (A[0] + B[0]) / 2, A[1] + 0.8, val, 1.8, color=DIM, ha="center")
        else:
            b = d["base"]
            A, B = v.S(b, y1), v.S(b, y2)
            for (px, py) in ((x1, y1), (x2, y2)):
                sx, sy = v.S(px, py)
                ext = 1.2 if b < px else -1.2
                ax.plot([sx, A[0] - ext], [sy, sy], color=DIM, lw=0.3)
            ax.plot([A[0], A[0]], [A[1] - 1.5, B[1] + 1.5], color=DIM, lw=0.35)
            for Y in (A[1], B[1]):
                ax.plot([A[0] - tick / 2, A[0] + tick / 2], [Y - tick / 2, Y + tick / 2], color=DIM, lw=0.7)
            val = d["text"] or f"{abs(y2 - y1):g}"
            self._txt(ax, A[0] - 0.8, (A[1] + B[1]) / 2, val, 1.8, color=DIM, ha="center", va="bottom", rot=90)

    def _draw_text(self, ax, **d):
        self._txt(ax, d["x"], d["y"], d["s"], d["size"], d["bold"], d["color"], d["ha"], d["va"])

    def _draw_panel(self, ax, x, y, w, h, title, rows, warn, size):
        ec, fc, tc = ("#c0392b", "#fdf1f0", "#c0392b") if warn else (INK, "#ffffff", INK)
        ax.add_patch(Rectangle((x, y), w, h, fc=fc, ec=ec, lw=0.7))
        self._txt(ax, x + 4, y + h - 7, title, 2.6, bold=True, color=tc)
        step = min(7.5, (h - 12) / max(1, len(rows)))
        for i, (k, val) in enumerate(rows):
            yy = y + h - 14 - i * step
            self._txt(ax, x + 4, yy, str(k), size)
            self._txt(ax, x + w - 4, yy, str(val), size, bold=True, ha="right")

    def _draw_notes(self, ax, x, y, w, h, title, lines, warn, size):
        ec, fc, tc = ("#c0392b", "#fdf1f0", "#c0392b") if warn else (INK, "#ffffff", INK)
        ax.add_patch(Rectangle((x, y), w, h, fc=fc, ec=ec, lw=0.7))
        self._txt(ax, x + 4, y + h - 7, title, 2.6, bold=True, color=tc)
        yy = y + h - 13
        for ln in lines:
            for part in wrap(ln, w - 8, size):
                self._txt(ax, x + 4, yy, part, size)
                yy -= size * 1.55
            yy -= size * 0.4

    def _draw_table(self, ax, x, y, headers, rows, widths, row_h, size, title):
        if title:
            self._txt(ax, x, y - 5, title, 3.0, bold=True)
            y -= 8
        W = sum(widths)
        for r, row in enumerate([headers] + rows):
            top = y - r * row_h
            if r == 0:
                ax.add_patch(Rectangle((x, top - row_h), W, row_h, fc="#f0f0f0", ec="none"))
            elif r % 2 == 0:
                ax.add_patch(Rectangle((x, top - row_h), W, row_h, fc="#fafafa", ec="none"))
            ax.plot([x, x + W], [top - row_h, top - row_h], color="#cfcfcf", lw=0.3)
            cx = x
            for c, (cell, cw) in enumerate(zip(row, widths)):
                s = str(cell)
                maxc = int(cw / (size * 0.56))
                if len(s) > maxc:
                    s = s[: max(1, maxc - 1)] + "…"
                self._txt(ax, cx + 1.5, top - row_h / 2, s, size, bold=(r == 0), va="center")
                cx += cw
        ax.plot([x, x + W], [y, y], color=INK, lw=0.6)

    def _draw_image(self, ax, path, x, y, w, h, caption):
        img = plt.imread(path)
        ax.imshow(img, extent=(x, x + w, y, y + h), aspect="auto", zorder=1)
        ax.add_patch(Rectangle((x, y), w, h, fill=False, ec=INK, lw=0.5))
        if caption:
            self._txt(ax, x, y - 4, caption, 1.8, color="#666")

    def _title_block(self, ax, total):
        pr = self.project
        W = A3[0]
        x0, y0, x1 = MARGIN, MARGIN, W - MARGIN
        h1 = 13.0                                 # нижняя строка
        c1, c2 = x0 + (x1 - x0) * 0.52, x0 + (x1 - x0) * 0.78
        ax.add_patch(Rectangle((x0, y0), x1 - x0, TB_H, fill=False, ec=INK, lw=1.0))
        ax.plot([x0, x1], [y0 + h1, y0 + h1], color=INK, lw=0.6)
        for c in (c1, c2):
            ax.plot([c, c], [y0, y0 + TB_H], color=INK, lw=0.6)
        top = y0 + TB_H
        self._txt(ax, x0 + 5, top - 9, pr.title, 3.6, bold=True)
        self._txt(ax, x0 + 5, top - 14.5, pr.subtitle, 1.8, color="#555")
        self._txt(ax, x0 + 5, y0 + 5, f"Лист {self.n}. {self.caption}", 2.1)
        self._txt(ax, c1 + 4, top - 8, pr.materials, 2.0)
        self._txt(ax, c1 + 4, top - 15, pr.units, 2.0)
        self._txt(ax, c1 + 4, y0 + 5, f"Габарит: {pr.overall}", 2.0)
        self._txt(ax, c2 + 4, top - 8, f"Лист {self.n}  из {total}", 2.3, bold=True)
        self._txt(ax, c2 + 4, top - 15, pr.fmt, 2.0)
        self._txt(ax, c2 + 4, y0 + 5, f"Ред. {pr.rev}  /  {pr.date}", 2.0)


# ---------------------------------------------------------------- проект
class Project:
    def __init__(self, title, subtitle="Задание на изготовление корпусной мебели", materials="ЛДСП 16 / МДФ 19",
                 overall="", rev=1, date="", units="Размеры: мм", fmt="Формат А3"):
        self.title, self.subtitle, self.materials = title, subtitle, materials
        self.overall, self.rev, self.date, self.units, self.fmt = overall, rev, date, units, fmt
        self.sheets: list[Sheet] = []

    def sheet(self, caption: str) -> Sheet:
        s = Sheet(self, len(self.sheets) + 1, caption)
        self.sheets.append(s)
        return s

    # --- вывод
    def save(self, pdf_path: str, dxf_path: str | None = None, png_dir: str | None = None):
        total = len(self.sheets)
        with PdfPages(pdf_path) as pdf:
            for s in self.sheets:
                fig = s.render(total)
                pdf.savefig(fig)
                if png_dir:
                    fig.savefig(f"{png_dir}/sheet{s.n}.png", dpi=90)
                plt.close(fig)
        if dxf_path:
            self.to_dxf(dxf_path)

    def to_dxf(self, path: str):
        doc = ezdxf.new("R2010", setup=True, units=4)  # 4 = мм
        doc.header["$MEASUREMENT"] = 1
        for name, color in LAYERS.items():
            if name not in doc.layers:
                doc.layers.add(name, color=color)
        ds = doc.dimstyles.duplicate_entry("EZDXF", "MEB")
        ds.dxf.dimtxsty = "OpenSans"
        ds.dxf.dimtxt = 2.5
        ds.dxf.dimexe = 1.25
        ds.dxf.dimexo = 1.0
        ds.dxf.dimgap = 0.8
        ds.dxf.dimclrd = ds.dxf.dimclre = ds.dxf.dimclrt = 1
        ds.set_arrows(blk=ezdxf.ARROWS.architectural_tick)
        ds.dxf.dimasz = 1.5
        msp = doc.modelspace()

        cursor_x, gap = 0.0, 600.0
        for s in self.sheets:
            for v in s.views:
                x0, y0, x1, y1 = v.bbox()
                ox, oy = cursor_x - x0, 0.0
                cursor_x += (x1 - x0) + gap
                k = v.scale
                if v.title:
                    msp.add_text(f"{v.title}  {v.scale_label()}  (лист {s.n})", height=3.5 * k,
                                 dxfattribs={"layer": "08-ТЕКСТ", "style": "OpenSans"}
                                 ).set_placement((x0 + ox, y1 + 12 * k))
                for p in v.prims:
                    d = p.data
                    st = KINDS.get(d.get("kind", "body"), KINDS["body"])
                    lay = st["layer"]
                    if p.kind == "rect":
                        pts = [(d["x"], d["y"]), (d["x"] + d["w"], d["y"]),
                               (d["x"] + d["w"], d["y"] + d["h"]), (d["x"], d["y"] + d["h"])]
                        pts = [(a + ox, b + oy) for a, b in pts]
                        msp.add_lwpolyline(pts, close=True, dxfattribs={"layer": lay})
                        if d["kind"] == "wall":
                            h = msp.add_hatch(color=8, dxfattribs={"layer": lay})
                            h.set_pattern_fill("ANSI31", scale=k * 0.6)
                            h.paths.add_polyline_path(pts, is_closed=True)
                    elif p.kind == "poly":
                        msp.add_lwpolyline([(a + ox, b + oy) for a, b in d["pts"]], close=d["closed"],
                                           dxfattribs={"layer": lay})
                    elif p.kind == "line":
                        x1_, y1_, x2_, y2_ = d["p"]
                        msp.add_line((x1_ + ox, y1_ + oy), (x2_ + ox, y2_ + oy),
                                     dxfattribs={"layer": "00-ОСИ" if d["axis"] else lay})
                    elif p.kind == "circle":
                        msp.add_circle((d["c"][0] + ox, d["c"][1] + oy), d["r"], dxfattribs={"layer": lay})
                    elif p.kind == "text":
                        t = msp.add_text(d["s"], height=d["size"] * k * 0.9, rotation=d["rot"],
                                         dxfattribs={"layer": "08-ТЕКСТ", "style": "OpenSans"})
                        align = {"left": "LEFT", "center": "CENTER", "right": "RIGHT"}[d["ha"]]
                        vert = "MIDDLE_" if d["va"] == "center" else ("BOTTOM_" if d["va"] == "bottom" else "")
                        try:
                            al = TextEntityAlignment[(vert + align) if vert else align]
                        except KeyError:
                            al = TextEntityAlignment.LEFT
                        t.set_placement((d["x"] + ox, d["y"] + oy), align=al)
                    elif p.kind == "dim":
                        (ax_, ay_), (bx_, by_) = d["p1"], d["p2"]
                        if d["axis"] == "h":
                            base, angle = (ax_ + ox, d["base"] + oy), 0
                        else:
                            base, angle = (d["base"] + ox, ay_ + oy), 90
                        dim = msp.add_linear_dim(base=base, p1=(ax_ + ox, ay_ + oy), p2=(bx_ + ox, by_ + oy),
                                                 angle=angle, dimstyle="MEB", text=d["text"] or "<>",
                                                 override={"dimscale": k},
                                                 dxfattribs={"layer": "07-РАЗМЕРЫ"})
                        dim.render()
        doc.saveas(path)
        return path
