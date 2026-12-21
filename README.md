# Навыки Claude для проектирования мебели и ремонта

Набор навыков (skills) для Claude Code: проектирование корпусной мебели под раскрой, чертежи DXF и планирование электрики под технику. Собрано на реальном ремонте — шкафы на инсталляцию, постирочная, кухня.

| Навык | Когда пригодится |
|---|---|
| [`cabinet-design-rules`](skills/cabinet-design-rules/SKILL.md) | Правила и чек-лист перед распилом: источники размеров, вкладные фасады, инсталляция, петли у стены, файлы для мастерской |
| [`cabinet-drawing-set`](skills/cabinet-drawing-set/SKILL.md) | **Полный комплект чертежей**: многолистовой PDF A3 с основной надписью, видами, размерами, спецификацией, узлами + DXF. Библиотека `cabinet_set.py` и готовый пример |
| [`cabinet-dxf-drawing`](skills/cabinet-dxf-drawing/SKILL.md) | Нарисовать или изменить чертёж шкафа в DXF скриптом Python (ezdxf) |
| [`renovation-electrics-planning`](skills/renovation-electrics-planning/SKILL.md) | Розетки, линии, автоматы и сечения под технику; что заложить до штробы |

## Пример: тумба 1800 со столешницей и пеналом

- [`examples/vanity-1800/build.py`](skills/cabinet-drawing-set/examples/vanity-1800/build.py) — скрипт, который строит комплект из 5 листов и DXF. Все размеры и спецификация считаются из параметров в начале файла.
- [`examples/vanity-1800/vanity_1800.pdf`](skills/cabinet-drawing-set/examples/vanity-1800/vanity_1800.pdf) / [`.dxf`](skills/cabinet-drawing-set/examples/vanity-1800/vanity_1800.dxf) — что получается.
- [`examples/vanity-1800/reference/`](skills/cabinet-drawing-set/examples/vanity-1800/reference/) — эталон: реальный проект этой тумбы (ред.6, 6 листов, с узлом выдвижного органайзера и листом ревизии). Так должен выглядеть результат.

Запуск примера:

```bash
pip install ezdxf matplotlib
python skills/cabinet-drawing-set/examples/vanity-1800/build.py
```

## Как установить

**Claude Code** — скопировать папки навыков в `~/.claude/skills/`:

```bash
git clone <адрес этого репозитория> furniture-skills
mkdir -p ~/.claude/skills
cp -R furniture-skills/skills/* ~/.claude/skills/
```

Пример и эталон лежат внутри навыка `cabinet-drawing-set` и копируются вместе с ним.

После перезапуска Claude сам подхватит навыки, когда речь зайдёт о шкафах, чертежах или электрике. Можно и явно: «используй навык cabinet-design-rules и проверь мой чертёж».

**Claude.ai (сайт / приложение)** — Настройки → Возможности (Capabilities) → Навыки (Skills) → загрузить папку навыка архивом `.zip` (по одному навыку на архив).

## Что понадобится для чертежей

Python 3 и библиотеки `ezdxf` и `matplotlib` (`pip install ezdxf matplotlib`) — Claude напишет и запустит скрипт сам. Открыть DXF можно в бесплатном LibreCAD или nanoCAD.

## Важно

Размеры, мощности и сечения в примерах — ориентировочные. Перед распилом сверяйтесь с паспортами своей техники и фурнитуры, а схему электрики согласуйте с электриком.
