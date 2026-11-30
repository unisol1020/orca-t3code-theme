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

## Match T3 Code fully

Themes can't set fonts or chat layout, so set these by hand:

- **Settings → Chat UI → Match terminal interface:** on. With it off, Orca lifts the chat background to `#0c0c0c` in dark mode; on, the chat takes the terminal theme's pure black and full-brightness text.
- **Settings → Appearance → Terminal → Font family:** `-apple-system, system-ui`. The chat copies the terminal font while matching, and T3 uses Apple's system font. Type it as a list: Orca quotes a single name, which breaks the keyword. Terminal tabs then use a proportional font, so TUIs won't line up.
- **Settings → Editor and diffs → Editor font family:** `SF Mono`. Left empty, the code editor follows the terminal font and turns proportional too.

Orca hides the active-tab underline when only one tab is open, so the theme tints the active tab blue instead.

## Regenerate

Colors are pulled from an installed T3 Code build:

```sh
npx @electron/asar extract "/Applications/T3 Code.app/Contents/Resources/app.asar" /tmp/t3app
python3 scripts/generate.py /tmp/t3app/apps/server/dist/client/assets .
orca plugin validate .
```
