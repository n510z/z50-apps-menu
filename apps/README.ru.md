# apps/ — исходники приложений и загрузчика NKA

[English version](README.md)

Малые исходники приложений формата NKA1 и загрузчика, зашитого в прошивку (сборки S138+).
Платформа, формат и ABI — [docs/apps-platform.ru.md](../docs/apps-platform.ru.md); галерея
запуска — [docs/running-apps.ru.md](../docs/running-apps.ru.md).

## Файлы

| Файл | Что |
|---|---|
| [`loader.c`](loader.c) | загрузчик `A:\SNAKE.NKA` (заШИТ в образ, S138; код ошибок −10…−15) |
| [`hello.c`](hello.c) | минимальное приложение: проверка контура «собрал → загрузчик запустил» |
| [`snake_main.c`](snake_main.c) | Змейка: вход, оверлей GUI, режим «без камеры» |
| [`snake_x.c`](snake_x.c) | Змейка: игровая логика |
| [`vdlab.c`](vdlab.c) | VDLAB 2: видео-лаборатория (таблица режимов, RUN-загрузчик NKA, RAM-инструменты) |
| [`exclusive.h`](exclusive.h) | обёртки `ui_suspend`/`ui_resume` и прочие прямые вызовы |
| [`z50.h`](z50.h) | адреса C2.60: файлы, задачи, экран, сенсор |
| [`z50_text.h`](z50_text.h) | текстовые слоты и SET_TEXT/UNICODE_TEXT |

Диагностика Linux-загрузки `card.c` в этот репозиторий не входит — она живёт в
**z50-linux**: [линукс/nka](https://github.com/n510z/z50-linux/blob/main/nka/README.ru.md).

## Использование

Приложения собираются сборщиком NKA (`build_nka.py`, описан в **z50-open-gate** /
**z50-firmware-re**), результат переименовывается в `SNAKE.NKA` и кладётся на карту:

```bash
arm-none-eabi-gcc ... -nostdlib -mword-relocations   # см. docs/apps-platform.ru.md, § 2
```

## Зависимости

- `arm-none-eabi-gcc` (образ приложений — только `.text`/`.data` + релоки, без libc).
- Заголовки ссылаются на фиксированные адреса прошивки C 2.60; вне образа Z50 код не запускается.

## Первоисточники

- workspace: [`mv10\apps\`](https://github.com/n510z/z50-firmware-re/tree/main/mv10-workspace/apps) (приложения серии, 2026-10…2026-12) и
  `git\src\tools\nka\loader.c` — первоисточник `loader.c`. Файлы приложений несут заголовки
  `SPDX-License-Identifier: GPL-3.0-or-later`.
