from dataclasses import dataclass
from datetime import date

# =========================
# Smart Research Brand Theme
# =========================
# Palette cromática (manual de marca):
# - Azul escuro: #1b365d
# - Verde:      #56c271
# - Azul:       #538ace
#
# Tipografia recomendada:
# - Primária: Nexa (Bold/Regular)
# - Alternativa: Open Sans (sistema)

SMART_DARK = "#1b365d"
SMART_GREEN = "#56c271"
SMART_BLUE = "#538ace"

STATUS_COLORS = {
    "Completed": SMART_GREEN,
    "Cancelled": SMART_DARK,
    "Not Started": SMART_BLUE,
}

DEFAULT_GOAL_COMPLETED = 12
DEFAULT_GOAL_DEADLINE = date(2026, 2, 12)  # 12/02/2026 (dd/mm)

# Columns expected in the dataset
REQUIRED_COLUMNS = [
    "Participant",
    "Recruitment Status",
    "Country",
    "Sample Criteria",
    "Schedule ",
    "Start ",
    "End",
    "Status",
    "Moderator",
    "Interview link",
    "Transcript File",
]

# PII columns (hide by default)
PII_COLUMNS = ["Participant", "Interview link", "Transcript File"]
