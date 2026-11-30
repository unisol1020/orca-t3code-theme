import glob, json, math, re, sys

ASSETS = sys.argv[1]
OUT = sys.argv[2]
BUDGET = 11500  # ponytail: theme file cap is 16 KiB; tokens take ~3 KiB, the rest goes to code colors


def load_shiki(name):
    for f in glob.glob(f"{ASSETS}/{name}-*.js"):
        m = re.search(r"JSON\.parse\(`(.*)`\)", open(f).read(), re.S)
        if m and json.loads(m.group(1))["name"] == name:
            return json.loads(m.group(1))
    raise SystemExit(f"{name} not found")


def to_hex(rgb):
    return "#" + "".join(f"{round(max(0, min(1, c)) * 255):02x}" for c in rgb)


def lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def gam(c):
    return 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055


def p3(s):
    r, g, b = (lin(float(x)) for x in re.findall(r"[\d.]+", s.split("p3")[1])[:3])
    return to_hex(gam(v) for v in (
        1.2249 * r - 0.2247 * g + 0.0 * b,
        -0.0420 * r + 1.0419 * g + 0.0 * b,
        -0.0197 * r - 0.0786 * g + 1.0979 * b,
    ))


def oklch(L, C, H):
    a, b = C * math.cos(math.radians(H)), C * math.sin(math.radians(H))
    l_, m_, s_ = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3, (L - 0.1055613458 * a - 0.0638541728 * b) ** 3, (L - 0.0894841775 * a - 1.2914855480 * b) ** 3
    return to_hex(gam(v) for v in (
        4.0767416621 * l_ - 3.3077115913 * m_ + 0.2309699292 * s_,
        -1.2684380046 * l_ + 2.6097574011 * m_ - 0.3413193965 * s_,
        -0.0041960863 * l_ - 0.7034186147 * m_ + 1.7076147010 * s_,
    ))


def mix(top, pct, base):
    t, b = (int(top[i:i + 2], 16) for i in (1, 3, 5)), (int(base[i:i + 2], 16) for i in (1, 3, 5))
    return "#" + "".join(f"{round(x * pct / 100 + y * (100 - pct) / 100):02x}" for x, y in zip(t, b))


def color(v):
    return p3(v) if "display-p3" in v else v[:7]


def code_colors(theme):
    rules = []
    for r in theme["tokenColors"]:
        st = r.get("settings", {})
        sc = r.get("scope")
        if not sc or not st.get("foreground"):
            continue
        scopes = [x.strip() for x in (sc if isinstance(sc, list) else sc.split(","))]
        scopes = [x for x in scopes if " " not in x and ">" not in x]
        if not scopes:
            continue
        settings = {"foreground": color(st["foreground"])}
        if "fontStyle" in st:
            settings["fontStyle"] = "" if st["fontStyle"] == "normal" else st["fontStyle"]
        rules.append({"scope": scopes[0] if len(scopes) == 1 else scopes, "settings": settings})
    depth = lambda r: min(s.count(".") for s in ([r["scope"]] if isinstance(r["scope"], str) else r["scope"]))
    picked, size = set(), 0
    for i in sorted(range(len(rules)), key=lambda i: depth(rules[i])):
        n = len(json.dumps(rules[i], separators=(",", ":")))
        if size + n <= BUDGET:
            picked.add(i)
            size += n
    return [r for i, r in enumerate(rules) if i in picked]


def resolve(theme, scope):
    best = (-1, None)
    for r in theme["tokenColors"]:
        sc, fg = r.get("scope"), r.get("settings", {}).get("foreground")
        if not sc or not fg:
            continue
        for sel in (sc if isinstance(sc, list) else sc.split(",")):
            sel = sel.strip()
            if " " not in sel and (scope == sel or scope.startswith(sel + ".")) and len(sel) >= best[0]:
                best = (len(sel), color(fg))
    return best[1]


# Orca colors TS/JS with Monaco's basic tokenizer: every identifier reads `variable`, so Pierre's
# orange variables flood the file. These later rules win ties and suit those ~8 token kinds.
def monaco_overrides(theme, identifier, operator, punctuation):
    return [{"scope": scope, "settings": {"foreground": fg}} for scope, fg in {
        "variable": identifier,
        "keyword.operator": operator,
        "punctuation": punctuation,
        "support.type.property-name": resolve(theme, "support.type.property-name.json"),
    }.items()]


def git(theme):
    c = theme["colors"]
    g = lambda k: color(c[f"gitDecoration.{k}ResourceForeground"])
    return {
        "--git-decoration-added": g("added"),
        "--git-decoration-modified": g("modified"),
        "--git-decoration-deleted": g("deleted"),
        "--git-decoration-untracked": g("untracked"),
        "--git-decoration-renamed": g("modified"),
        "--git-decoration-copied": g("added"),
        "--git-decoration-ignored": g("ignored"),
        "--diff-added": g("added"),
        "--diff-removed": g("deleted"),
    }


zinc = {k: oklch(*v) for k, v in {
    25: (0.992, 0, 0), 50: (0.985, 0, 0), 100: (0.967, 0.001, 286.375), 200: (0.92, 0.004, 286.32),
    300: (0.871, 0.006, 286.286), 500: (0.552, 0.016, 285.938), 900: (0.21, 0.006, 285.885),
}.items()}

dark_tokens = {
    "--background": "#000000",
    "--foreground": oklch(0.97, 0, 0),
    "--editor-surface": "#0a0a0a",
    "--card": "#000000",
    "--card-foreground": oklch(0.97, 0, 0),
    "--popover": "#111111",
    "--popover-foreground": oklch(0.97, 0, 0),
    "--primary": oklch(0.571, 0.21, 264),
    "--primary-foreground": "#ffffff",
    "--secondary": "#141414",
    "--secondary-foreground": oklch(0.97, 0, 0),
    "--muted": "#0a0a0a",
    "--muted-foreground": oklch(0.708, 0, 0),
    "--accent": "#191a1d",
    "--accent-foreground": "#f7f9ff",
    "--border": "#ffffff14",
    "--input": "#ffffff1c",
    "--ring": oklch(0.571, 0.21, 264),
    "--sidebar": "#000000",
    "--sidebar-foreground": "#f1f3f7",
    "--sidebar-accent": "#191a1d",
    "--sidebar-accent-foreground": "#f7f9ff",
    "--sidebar-border": "#ffffff14",
    "--worktree-sidebar": "#000000",
    "--worktree-sidebar-foreground": "#f1f3f7",
    "--worktree-sidebar-accent": "#191a1d",
    "--worktree-sidebar-accent-foreground": "#f7f9ff",
    "--worktree-sidebar-border": "#ffffff14",
    "--worktree-sidebar-active": "#ffffff0f",
    "--worktree-sidebar-active-border": "#ffffff14",
    "--host-badge": "#191a1d",
    "--tab-bar": "#000000",
    "--tab-active": mix(oklch(0.571, 0.21, 264), 22, "#000000"),
    "--tab-active-foreground": "#ffffff",
    "--tab-inactive": "#000000",
    "--tab-inactive-foreground": oklch(0.708, 0, 0),
    "--tab-active-indicator": oklch(0.707, 0.165, 254.624),
    "--split-divider": "#ffffff14",
    "--split-divider-hover": oklch(0.571, 0.21, 264),
    "--chat-user-message": "#1e1e1e",
    "--chat-code-block": "#0f0f0f",
    "--chat-inline-code": "#1a1a1a",
    "--chat-selection": "#b4cbff40",
    "--text-link": oklch(0.707, 0.165, 254.624),
    "--editor-selection": "#009fff4d",
}

light_tokens = {
    "--background": zinc[25],
    "--foreground": zinc[900],
    "--editor-surface": "#ffffff",
    "--card": "#ffffff",
    "--card-foreground": zinc[900],
    "--popover": "#ffffff",
    "--popover-foreground": zinc[900],
    "--primary": oklch(0.488, 0.217, 264),
    "--primary-foreground": "#ffffff",
    "--secondary": zinc[100],
    "--secondary-foreground": oklch(0.274, 0.006, 286.033),
    "--muted": zinc[50],
    "--muted-foreground": zinc[500],
    "--accent": zinc[100],
    "--accent-foreground": zinc[900],
    "--border": zinc[200],
    "--input": zinc[300],
    "--ring": oklch(0.488, 0.217, 264),
    "--sidebar": zinc[50],
    "--sidebar-foreground": zinc[900],
    "--sidebar-accent": zinc[100],
    "--sidebar-accent-foreground": zinc[900],
    "--sidebar-border": zinc[200],
    "--worktree-sidebar": zinc[50],
    "--worktree-sidebar-foreground": zinc[900],
    "--worktree-sidebar-accent": zinc[100],
    "--worktree-sidebar-accent-foreground": zinc[900],
    "--worktree-sidebar-border": zinc[200],
    "--worktree-sidebar-active": "#ffffff",
    "--worktree-sidebar-active-border": zinc[200],
    "--host-badge": zinc[100],
    "--tab-bar": zinc[25],
    "--tab-active": mix(oklch(0.488, 0.217, 264), 9, "#ffffff"),
    "--tab-active-foreground": zinc[900],
    "--tab-inactive": zinc[25],
    "--tab-inactive-foreground": zinc[500],
    "--tab-active-indicator": oklch(0.488, 0.217, 264),
    "--split-divider": zinc[200],
    "--split-divider-hover": oklch(0.488, 0.217, 264),
    "--chat-user-message": "#ebebed",
    "--chat-code-block": "#fefefe",
    "--chat-inline-code": zinc[100],
    "--chat-selection": "#253f6333",
    "--text-link": oklch(0.488, 0.217, 264),
    "--editor-selection": "#009fff33",
}

XTERM_ANSI = {
    "black": "#2e3436", "red": "#cc0000", "green": "#4e9a06", "yellow": "#c4a000",
    "blue": "#3465a4", "magenta": "#75507b", "cyan": "#06989a", "white": "#d3d7cf",
    "brightBlack": "#555753", "brightRed": "#ef2929", "brightGreen": "#8ae234", "brightYellow": "#fce94f",
    "brightBlue": "#729fcf", "brightMagenta": "#ad7fa8", "brightCyan": "#34e2e2", "brightWhite": "#eeeeec",
}

# Pierre light's modified blue reads 2.7:1 on the zinc sidebar; Orca drops anything under 3:1
LIGHT_GIT_FIX = {"--git-decoration-modified": "#2563eb", "--git-decoration-renamed": "#2563eb"}

pd, pl = load_shiki("pierre-dark"), load_shiki("pierre-light")
files = {
    "themes/dark.json": {"schemaVersion": 1, "base": "dark", "tokens": {**dark_tokens, **git(pd)}, "tokenColors": code_colors(pd) + monaco_overrides(pd, "#e5e5e5", "#a3a3a3", "#8a8a8a")},
    "themes/light.json": {"schemaVersion": 1, "base": "light", "tokens": {**light_tokens, **git(pl), **LIGHT_GIT_FIX}, "tokenColors": code_colors(pl) + monaco_overrides(pl, "#27272a", "#52525c", "#71717b")},
    # T3 draws chat text at 90% (text-foreground/90); a matching Orca chat takes the terminal foreground
    "terminal/dark.json": {"schemaVersion": 1, "mode": "dark", "terminal": {
        "background": "#000000", "foreground": mix(oklch(0.97, 0, 0), 90, "#000000"), "cursor": "#b4cbff", "selectionBackground": "#2d3340", **XTERM_ANSI}},
    "terminal/light.json": {"schemaVersion": 1, "mode": "light", "terminal": {
        "background": zinc[25], "foreground": zinc[900], "cursor": "#26384e", "selectionBackground": "#d5d9e0", **XTERM_ANSI}},
}
for path, data in files.items():
    text = json.dumps(data, separators=(",", ":"))
    assert len(text.encode()) <= 16384, (path, len(text))
    open(f"{OUT}/{path}", "w").write(text + "\n")
    print(path, len(text), "bytes")
