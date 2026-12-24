---
title: Getting started
about: Install, first sign-in
---
# Getting started

HypeDE is a Chrome OS–style desktop that runs on top of an unmodified GNOME Shell. It installs as a
separate session: your regular GNOME stays as it was, and HypeDE keeps its own settings.

<figure class="map">
<img src="img/desktop.webp" alt="The HypeDE desktop: a shelf at the bottom, widgets on the right">
<a class="start" style="--x:1.6;--h:9" href="launcher.html">Launcher</a>
<a class="" style="--x:46.5;--h:9" href="desktop.html#files">Files</a>
<a class="" style="--x:57;--h:22" href="settings.html">Settings</a>
<a class="end" style="--x:91.2;--h:9" href="#where-things-are">Calendar and notifications</a>
<a class="end" style="--x:96.6;--h:22" href="modes.html#turning-a-mode-on">Quick settings</a>
<a class="end plain" style="--x:77;--h:72" href="desktop.html#widgets">Widgets</a>
</figure>

## Install

One command for Arch Linux, CachyOS and Arch Linux ARM with GNOME Shell 48–51:

```
curl -fsSL https://hypede.xyz/install.sh | bash
```

[The script](https://hypede.xyz/install.sh) opens a menu: the release, a beta, an alpha or an older version. It adds the
HypeDE repository to `/etc/pacman.conf` (the old file stays next to it as `pacman.conf.hypede-backup`) and updates the
system. pacman shows the full list and asks before installing.

### Update, change the version, remove

The release updates together with the system: `sudo pacman -Syu`. For everything else, run the same command again: the
menu now has update, reinstall and remove as well. You can skip the menu with an option, for example:

```
curl -fsSL https://hypede.xyz/install.sh | bash -s -- --beta
```

- `--release`, `--beta`, `--alpha`: the newest version of that kind;
- `--version 1.0.0`: an older version, `--list` shows them all;
- `--update`: update the system and HypeDE;
- `--hold`, `--unhold`: keep this version during system updates, or stop keeping it;
- `--uninstall`: remove HypeDE. The script asks separately before it deletes your HypeDE settings and files.

A version older than the release stays as it is until you choose Update.

### Build it yourself

Update the system first with `sudo pacman -Syu`: with an old package list pacman looks for versions the mirrors no
longer have, and the build stops with error 404.

```
git clone https://github.com/hypede/hypede
cd hypede/packaging
makepkg -si
```

### Optional parts

KDE modules for Settings are optional. Without one, its row in Settings names the package to install:

```
sudo pacman -S plasma-nm bluedevil plasma-pa print-manager plasma-workspace \
               plasma-desktop kde-cli-tools flatpak-kcm kinfocenter power-profiles-daemon
```

The AI assistant needs `webkitgtk-6.0`. Other distributions: `make && sudo make install`, the
dependencies are listed in the [PKGBUILD](https://github.com/hypede/hypede/blob/main/packaging/PKGBUILD).

## First sign-in

1. Log out and pick **HypeDE** on the login screen (GDM, SDDM, greetd and LightDM all show it).
2. HypeDE copies your keyboard layouts, mouse, touchpad, accessibility and shortcut settings from GNOME.
3. A short greeting appears; turn it off in **Settings → Personalization → Animations and effects**.

## Where things are

| Part | Where |
|---|---|
| Launcher | the circle at the start of the shelf, or the <kbd>Super</kbd> key |
| Quick settings | click the clock in the corner of the shelf |
| Calendar and notifications | click the date next to it |
| Settings | the gear on the shelf, or type a setting's name in the launcher |
| Files | the folder icon on the shelf |

## Next

- [Shelf and launcher](launcher.html) — commands you can type into the launcher
- [Keys and gestures](keys.html)
- [Themes and the theme store](themes.html)
- [Troubleshooting](troubleshooting.html)
