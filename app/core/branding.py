"""
app/core/branding.py

Single source of truth for client/company branding.

To white-label this application for a different client, change the
values in THIS FILE ONLY — no report-generation code needs to change.
See Phase 6 validation: metadata_service.py is the only file that
imports this module; report_service.py and pdf_report_service.py only
ever see the resulting values via the `metadata` dict they're given.
"""


def _darken_hex(hex_color: str, factor: float = 0.82) -> str:
    """
    Returns a darker shade of the given hex color, used for the header
    gradient's second stop so it doesn't look flat when PRIMARY_COLOR
    changes. Not a listed config value on its own — derived once here
    so a single hex edit re-themes the gradient too.
    """
    hex_color = hex_color.lstrip("#")
    r, g, b = (
        int(hex_color[0:2], 16),
        int(hex_color[2:4], 16),
        int(hex_color[4:6], 16),
    )
    r, g, b = (max(0, int(channel * factor)) for channel in (r, g, b))
    return f"#{r:02x}{g:02x}{b:02x}"


APP_NAME = "Sales Dashboard Generator"
APP_VERSION = "1.0"

DEFAULT_COMPANY = "ABC Electronics Company"

PRIMARY_COLOR = "#2563eb"
PRIMARY_COLOR_DARK = _darken_hex(PRIMARY_COLOR)

FOOTER_TEXT = "Generated automatically by"

# Set to None or "" to omit the "Prepared by" line entirely —
# e.g. for a client-facing build with no personal attribution.
REPORT_AUTHOR = "Hoodo"

# Not yet rendered anywhere. Reserved so adding logo support later is
# a config change, not a code change (Phase 6, Step 5).
COMPANY_LOGO = "assets/logo.png"