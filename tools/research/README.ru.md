# tools/research/ — стенды под-исследований серии 2026-12-04

[English version](README.md)

Копии стендов двух под-исследований серии «меню из карты» от 2026-12-04: **M4**
(загрузчик-расширение — пункты меню из файлов на карте, [`m4-ext-loader/`](m4-ext-loader/)) и **W1**
(ранняя подпись строки «Apps: SNAKE.NKA» в WO-A1, [`w1-apps-early-label/`](w1-apps-early-label/)). Результаты
описаны в [docs/ext-loader.ru.md](../../docs/ext-loader.ru.md) (стенд 20/20) и
[docs/wo-a1-early-label.ru.md](../../docs/wo-a1-early-label.ru.md) (стенд 9/9);
инструменты серии — [tools/README.ru.md](../README.ru.md). Полный mechanical-список —
[FILES.tsv](FILES.tsv): 4 файла, 2026-12-04.

## Файлы

| Файл | Что делает |
|---|---|
| [`m4-ext-loader/build_ext.py`](m4-ext-loader/build_ext.py) | сборка прототипа ext-loader и NKA1-приложений с расширенными метаданными (`hdr_size` 128) |
| [`m4-ext-loader/test_ext_loader.py`](m4-ext-loader/test_ext_loader.py) | Unicorn-стенд прототипа: `ext_scan` / `ext_spawn` / `ext_send` / mailbox |
| [`w1-apps-early-label/build_apps_early_label.py`](w1-apps-early-label/build_apps_early_label.py) | WO-A1: точный WO + ранняя подпись строки Apps (текстовый слот `0x3f`) |
| [`w1-apps-early-label/ram_probe.py`](w1-apps-early-label/ram_probe.py) | проба ОЗУ движка меню WO в QEMU: дескрипторы, слоты, объекты, таблицы |

Примечание: [`w1-apps-early-label/ram_probe.py`](w1-apps-early-label/ram_probe.py) — вариант QEMU-пробы ОЗУ; её расширенный
клон лежит на верхнем уровне [`tools/`](../) (см. [tools/README.ru.md](../README.ru.md)).

## Как запускать и статус

- Зависимости из колонки импортов FILES.tsv: `unicorn`, `capstone` (стенд M4);
  `build_nka`, `z50_native`, `video_profiles_lab`, `z30_extensions`, `boot_health`,
  `session_z50`, `z50_input` — модули рабочей среды, в этот репозиторий не входят; для
  `ram_probe.py` нужен установленный QEMU.
- **Все 4 скрипта несут жёстко вбитые пути рабочей станции (флаг `USERPATH` в
  FILES.tsv) — перед запуском исправьте пути в начале скрипта. 2 скрипта упоминают
  образы прошивки (`FWREF` — WO и WO-A1; сами образы в репозиторий не входят).**
- Статус: исторические стенды, сохранены как запись о том, как получены результаты M4 и
  W1; не сопровождаются. WO-A1 на камере не проверялся (см.
  [docs/wo-a1-early-label.ru.md](../../docs/wo-a1-early-label.ru.md)).

## Первоисточники

- workspace: [`isledovania/2026-12-04-menu-ext`](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-04-menu-ext/README.ru.md) — подпапки
  [`m4-ext-loader/`](m4-ext-loader/), [`w1-apps-early-label/`](w1-apps-early-label/); копии сняты 2026-12-06; даты файлов
  2026-12-04.
