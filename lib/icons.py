import base64
import os

_ROOT = os.path.dirname(os.path.dirname(__file__))

def svg_b64(name):
    """Return base64 data-url for an icon SVG."""
    path = os.path.join(_ROOT, "images", "icons", f"{name}.svg")
    with open(path, "rb") as f:
        return "data:image/svg+xml;base64," + base64.b64encode(f.read()).decode()

def icon_img(name, size=24, style=""):
    """Return an <img> tag for an inline SVG icon."""
    return (
        f'<img src="{svg_b64(name)}" '
        f'width="{size}" height="{size}" '
        f'style="vertical-align:middle;{style}">'
    )

def icon_title(name, label, size=32):
    """Return an HTML heading line with icon + label."""
    return (
        f'<div style="display:flex;align-items:center;gap:12px;margin-bottom:4px;">'
        f'{icon_img(name, size)}'
        f'<span style="font-size:2rem;font-weight:800;color:#1A237E;">{label}</span>'
        f'</div>'
    )
