---
title: Начало работы
about: Установка, первый вход
---
# Начало работы

HypeDE — рабочий стол в духе Chrome OS поверх нетронутого GNOME Shell. Он ставится отдельным сеансом:
обычный GNOME остаётся как был, а у HypeDE свои настройки.

<figure class="map">
<img src="img/desktop.webp" alt="Рабочий стол HypeDE: полка внизу, виджеты справа">
<a class="start" style="--x:1.6;--h:9" href="launcher.html">Лаунчер</a>
<a class="" style="--x:46.5;--h:9" href="desktop.html#файлы">Файлы</a>
<a class="" style="--x:57;--h:22" href="settings.html">Настройки</a>
<a class="end" style="--x:91.2;--h:9" href="#где-что-находится">Календарь и уведомления</a>
<a class="end" style="--x:96.6;--h:22" href="modes.html#как-включить">Быстрые настройки</a>
<a class="end plain" style="--x:77;--h:72" href="desktop.html#виджеты">Виджеты</a>
</figure>

## Установка

Одна команда для Arch Linux, CachyOS и Arch Linux ARM с GNOME Shell 48–51:

```
curl -fsSL https://hypede.xyz/install.sh | bash
```

[Скрипт](https://hypede.xyz/install.sh) откроет меню: релиз, бета, альфа или старая версия. Он добавит репозиторий
HypeDE в `/etc/pacman.conf` (прежний файл останется рядом под именем `pacman.conf.hypede-backup`) и обновит систему.
Перед установкой pacman покажет весь список и спросит подтверждение.

### Обновить, сменить версию, удалить

Релиз обновляется вместе с системой: `sudo pacman -Syu`. Для всего остального запустите ту же команду ещё раз: в меню
появятся обновление, переустановка и удаление. Меню можно пропустить, если сразу указать ключ, например:

```
curl -fsSL https://hypede.xyz/install.sh | bash -s -- --beta
```

- `--release`, `--beta`, `--alpha` — новейшая версия этого вида;
- `--version 1.0.0` — старая версия, список покажет `--list`;
- `--update` — обновить систему и HypeDE;
- `--hold`, `--unhold` — не обновлять HypeDE вместе с системой и снова обновлять;
- `--uninstall` — удалить HypeDE. Про ваши настройки и файлы HypeDE скрипт спросит отдельно.

Версия старше релиза остаётся на месте, пока вы не выберете в меню Update.

### Собрать самому

Сначала обновите систему: `sudo pacman -Syu`. Со старым списком пакетов pacman ищет версии, которых на зеркалах уже
нет, и сборка останавливается с ошибкой 404.

```
git clone https://github.com/hypede/hypede
cd hypede/packaging
makepkg -si
```

### По желанию

Модули KDE для «Настроек» необязательны. Если модуля нет, его строка в «Настройках» подскажет, какой
пакет поставить:

```
sudo pacman -S plasma-nm bluedevil plasma-pa print-manager plasma-workspace \
               plasma-desktop kde-cli-tools flatpak-kcm kinfocenter power-profiles-daemon
```

ИИ-помощнику нужен `webkitgtk-6.0`. Другие дистрибутивы: `make && sudo make install`, зависимости
перечислены в [PKGBUILD](https://github.com/hypede/hypede/blob/main/packaging/PKGBUILD).

## Первый вход

1. Выйдите из системы и выберите **HypeDE** на экране входа (его видят GDM, SDDM, greetd и LightDM).
2. HypeDE перенесёт из GNOME раскладки, настройки мыши, тачпада, специальных возможностей и сочетания клавиш.
3. Появится короткое приветствие; отключается в *Настройки → Персонализация → Анимации и эффекты*.

## Где что находится

| Что | Где |
|---|---|
| Лаунчер | кружок в начале полки или клавиша <kbd>Super</kbd> |
| Быстрые настройки | нажмите на часы в углу полки |
| Календарь и уведомления | нажмите на дату рядом |
| Настройки | шестерёнка на полке или название настройки в лаунчере |
| Файлы | значок папки на полке |

## Дальше

- [Полка и лаунчер](launcher.html) — команды, которые можно набрать в лаунчере
- [Клавиши и жесты](keys.html)
- [Темы и магазин тем](themes.html)
- [Если что-то не так](troubleshooting.html)
