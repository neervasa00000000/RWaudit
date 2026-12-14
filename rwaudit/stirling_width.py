"""Where Stirling-PDF 3.5.0 sets redaction padding and the 0.9 width factor.

The auto-redact route tries JPDFium first. customPadding is passed through at
RedactController.java:229. The width and height formula lives in the PDFBox
fallback, ManualRedactionService.redactFoundText.
"""

TAG = "v3.5.0"
REPO = "Stirling-Tools/Stirling-PDF"

MANUAL_FILE = (
    "app/core/src/main/java/stirling/software/SPDF/controller/api/security/"
    "ManualRedactionService.java"
)
PADDING_MULTIPLIER_LINE = 36
PADDING_MULTIPLIER = 0.6
PADDING_ADDED_LINES = (164, 165, 166)
PADDING_IN_HEIGHT_LINE = 185
WIDTH_FACTOR_LINE = 37
WIDTH_FACTOR = 0.9
WIDTH_APPLIED_LINES = (172, 173)

CONTROLLER_FILE = (
    "app/core/src/main/java/stirling/software/SPDF/controller/api/security/"
    "RedactController.java"
)
CONTROLLER_PADDING_LINE = 229
CONTROLLER_FALLBACK_LINE = 298
CONTROLLER_FALLBACK_TEXT_REMOVAL = False


def formula_width(original_width, text_removal):
    """Box width from ManualRedactionService.redactFoundText. Padding is not an input."""
    if text_removal:
        return original_width * WIDTH_FACTOR
    return original_width


def formula_height(text_height, custom_padding, text_removal=True):
    """Rect height at line 185. custom_padding is added on the vertical axis only."""
    del text_removal
    padding = text_height * PADDING_MULTIPLIER + custom_padding
    return text_height + 2.0 * padding


def record():
    return {
        "tag": TAG,
        "manual_file": MANUAL_FILE,
        "padding_multiplier_line": PADDING_MULTIPLIER_LINE,
        "padding_multiplier": PADDING_MULTIPLIER,
        "padding_added_lines": list(PADDING_ADDED_LINES),
        "padding_in_height_line": PADDING_IN_HEIGHT_LINE,
        "width_factor_line": WIDTH_FACTOR_LINE,
        "width_factor": WIDTH_FACTOR,
        "width_applied_lines": list(WIDTH_APPLIED_LINES),
        "width_applied_when": "isTextRemovalMode",
        "controller_file": CONTROLLER_FILE,
        "controller_padding_line": CONTROLLER_PADDING_LINE,
        "controller_fallback_line": CONTROLLER_FALLBACK_LINE,
        "controller_fallback_text_removal": CONTROLLER_FALLBACK_TEXT_REMOVAL,
    }
