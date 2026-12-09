import html

import streamlit as st

# Styles for our own HTML blocks only (classes prefixed "ib-"), so we never
# depend on Streamlit's internal class names, which can change between versions.
_CSS = """<style>
.ib-hero{background:linear-gradient(120deg,#e3f0fd 0%,#e9f5f3 55%,#e6f6ec 100%);
  border:1px solid #d5e6f3;color:#1c3550;border-radius:18px;padding:28px 30px;margin:0 0 6px}
.ib-hero h1{color:#1c3550;font-size:2.1rem;line-height:1.15;margin:0 0 6px;padding:0;font-weight:700}
.ib-hero p{color:#41597a;font-size:1.02rem;margin:0}
.ib-hero.small{padding:20px 24px}
.ib-hero.small h1{font-size:1.55rem}
.ib-chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:14px}
.ib-chip{background:#ffffff;border:1px solid #cfe3fa;color:#1f4f8f;
  border-radius:999px;padding:3px 12px;font-size:.82rem}
.ib-chip:nth-child(even){border-color:#cdebd8;color:#24603f}
</style>"""


# Streamlit leaves about 6rem of empty space above the page content. 3rem still clears the top bar.
# The "centered" layout is 46rem wide; 60rem lets the usage table fit without sideways scrolling.
PAGE_CSS = """<style>
[data-testid="stMainBlockContainer"]{padding-top:3rem;max-width:60rem}
</style>"""

# Streamlit adds the class "st-key-<key>" to a container with a key, so we can style one box.
NOTICE_CSS = """<style>
.st-key-settings_changed_notice{background:#fff7e6;border:1px solid #f3cf8a;border-left:5px solid #e0a43a;
  border-radius:14px;padding:14px 18px}
</style>"""

def hero(title, subtitle="", chips=(), small=False):
  """Gradient banner at the top of a page. All text is escaped, because job titles come from the user."""
  chips_html = "".join(f'<span class="ib-chip">{html.escape(str(c))}</span>' for c in chips)
  st.html(
    f'{_CSS}<div class="ib-hero{" small" if small else ""}">'
    f"<h1>{html.escape(title)}</h1>"
    f"<p>{html.escape(subtitle)}</p>"
    f'{f"<div class=ib-chips>{chips_html}</div>" if chips_html else ""}'
    "</div>"
  )
