"""Draws the README's charts, each for light and dark: python3 docs/charts.py
The numbers are the ones in the README's table. Bars start at zero and are to scale."""
import os
H = os.path.dirname(os.path.abspath(__file__)); FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
MODE = {"light": dict(ink="#1f2328", soft="#59636e", Spinalcord="#c4122a", rs="#8f867b", ts="#c3bbb0", line="#d1d9e0"), "dark": dict(ink="#f0f6fc", soft="#9198a1", Spinalcord="#ff4257", rs="#8b857e", ts="#57524d", line="#3d444d")}
W = 840
def svg(name, h, title, draw):
    for mode, c in MODE.items():
        out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" width="{W}" height="{h}" role="img" aria-label="{title}" font-family="{FONT}">']
        t = lambda x, y, s, z=15, w=400, k="ink", a="start": out.append(f'<text x="{x}" y="{y}" font-size="{z}" font-weight="{w}" fill="{c[k]}" text-anchor="{a}">{s}</text>')
        def bar(x, y, w, k, th=22):
            r = min(4, w / 2); out.append(f'<path fill="{c[k]}" d="M{x} {y}h{w - r:.2f}a{r:.2f} {r:.2f} 0 0 1 {r:.2f} {r:.2f}v{th - 2 * r:.2f}a{r:.2f} {r:.2f} 0 0 1 -{r:.2f} {r:.2f}h-{w - r:.2f}z"/>')
        line = lambda x, y0, y1: out.append(f'<path stroke="{c["line"]}" d="M{x + .5} {y0}V{y1}"/>')
        draw(t, bar, line); open(f"{H}/{name}-{mode}.svg", "w").write("\n".join(out) + "\n</svg>\n")
def rows(t, bar, line, y, x, full, vals, show, step=42, th=22, z=15, names=("Cordis", "cordis-rs", "Spinalcord")):
    """The same three, in the same order and colors, in every chart."""
    top = max(vals); line(x - 1, y - 6, y + step * 2 + th + 6)
    for i, (n, v, k) in enumerate(zip(names, vals, ("ts", "rs", "Spinalcord"))):
        me = i == 2; q = y + i * step; w = v / top * full; mid = q + th / 2 + z * .35; t(x - 12, mid, n, z, 700 if me else 400, "ink" if me else "soft", "end"); bar(x, q, w, k, th); t(x + w + 9, mid, show(v), z, 700 if me else 400, "ink" if me else "soft")
ns = lambda v: f"{v:,} ns"
mb = lambda v: f"{v:g} MB"
def swap(t, bar, line):
    t(0, 24, "Replacing a plugin while the app runs", 20, 700); t(0, 48, "Less is better. The red line is to scale.", 14, 400, "soft")
    rows(t, bar, line, 76, 178, 540, (25345, 8738, 52), ns, names=("Cordis (TypeScript)", "cordis-rs (Rust)", "Spinalcord (Blood)"))
def more(t, bar, line):
    t(0, 24, "And everything else", 20, 700); t(0, 48, "Less is better. Each box has its own scale.", 14, 400, "soft")
    D = [("Start a plugin", (20458, 487, 77)), ("Restart a plugin", (5178, 7822, 30)), ("Send an event to 32 listeners", (4758, 2373, 83)), ("Start 32 plugins that waited for a service", (162889, 50492, 875))]
    for i, (n, v) in enumerate(D): x, y = (i % 2) * 435, 88 + (i // 2) * 146; t(x, y, n, 15, 700); rows(t, bar, line, y + 18, x + 92, 218, v, ns, 30, 16, 14)
def small(t, bar, line):
    t(0, 24, "Memory of a small app", 20, 700); t(0, 48, "Less is better", 14, 400, "soft"); rows(t, bar, line, 76, 98, 222, (49, 2.4, 1.5), mb)
    t(435, 24, "What has to be on the disk", 20, 700); t(435, 48, "Less is better. Cordis needs Node.js.", 14, 400, "soft"); rows(t, bar, line, 76, 533, 222, (66, 1.4, .2), mb)
svg("swap", 206, "Replacing a plugin: Cordis 25,345 ns, cordis-rs 8,738 ns, Spinalcord 52 ns", swap); svg("more", 346, "Start, restart, events and waiting plugins: Spinalcord is the fastest of the three in all four", more); svg("small", 206, "Memory: Cordis 49 MB, cordis-rs 2.4 MB, Spinalcord 1.5 MB. On disk: Cordis with Node.js 66 MB, cordis-rs 1.4 MB, Spinalcord 0.2 MB", small)
