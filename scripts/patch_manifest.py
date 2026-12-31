from pathlib import Path
import re

root = Path(".")

# 1. script.js: remove debugger loop, blocking alert/confirm, add D-pad focus helper
script_path = root / "script.js"
if script_path.exists():
    js = script_path.read_text(encoding="utf-8", errors="ignore")
    js = re.sub(
        r"setInterval\(function\(\)\s*\{[\s\S]*?\['constructor'\]\('debugger'\)\s*\(\);\s*\},\s*\d+\);",
        "/* debugger loop removed for Android TV */",
        js,
    )
    js = js.replace('alert("Added to Watchlist!");', 'showToast("Added to Watchlist");')
    js = js.replace('alert("Already in list");', 'showToast("Already in Watchlist");')
    js = js.replace("if(confirm(", "if(true || confirm(")
    js = js.replace("if (confirm(", "if (true || confirm(")

    # Lower veil timeout & add basic D-pad Enter/Back support
    js = js.replace("veilTimer = setTimeout(hideVeil, 800);", "veilTimer = setTimeout(hideVeil, 2500);")
    dpad_hook = """
// Android TV D-pad navigation & focus visibility
document.addEventListener('keydown', (e) => {
  if (isTypingTarget(e.target)) return;
  if (e.key === 'Enter' && document.activeElement && document.activeElement.tagName !== 'BUTTON') {
    const clickable = document.activeElement.closest('a,button,[onclick]');
    if (clickable) { e.preventDefault(); clickable.click(); }
  }
});
"""
    if "Android TV D-pad navigation" not in js:
        js += "\n" + dpad_hook
    script_path.write_text(js, encoding="utf-8")

# 2. style.css: strong TV focus ring, reduce heavy blur/snow lag
style_path = root / "style.css"
if style_path.exists():
    css = style_path.read_text(encoding="utf-8", errors="ignore")
    tv_css = """
/* TV_PATCH */
:focus, :focus-visible {
  outline: 3px solid #00e5ff !important;
  outline-offset: 3px !important;
}
#snowfall { display: none !important; }
.navbar.scrolled, .modal-overlay, .toast-message, .surprise-overlay {
  backdrop-filter: none !important;
  -webkit-backdrop-filter: none !important;
}
"""
    if "/* TV_PATCH */" not in css:
        style_path.write_text(css + "\n" + tv_css, encoding="utf-8")
