# T3 Code theme for Orca

An unofficial port of [T3 Code](https://github.com/pingdotgg/t3code)'s stock look to [Orca](https://www.onorca.dev).

- **T3 Code Dark**: pure black canvas, hairline borders, neutral text, T3's blue accent
- **T3 Code Light**: T3's zinc palette
- **Code colors**: Pierre Dark / Pierre Light, the syntax themes T3 Code uses
- **Terminal**: T3's terminal background, cursor and selection on the default xterm palette

## Install

```sh
orca plugin install unisol1020/orca-t3code-theme
```

Then open **Settings → Appearance** and pick **T3 Code Dark** as the Dark theme, **T3 Code Light** as the Light theme, and **T3 Code Dark** as the terminal theme.

## Regenerate

Colors are pulled from an installed T3 Code build:

```sh
npx @electron/asar extract "/Applications/T3 Code.app/Contents/Resources/app.asar" /tmp/t3app
python3 scripts/generate.py /tmp/t3app/apps/server/dist/client/assets .
orca plugin validate .
```
