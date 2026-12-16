
# ==========================================
# Application Configuration
# ==========================================

# Application information
APP_TITLE = "MRT Inspection Software"
APP_ICON = "🔬"
# APP_ICON = "🚠"
APP_LAYOUT = "wide"

# Application description
APP_DESCRIPTION = (
    "Magnetic Rope Testing (MRT) "
    "Inspection and Analysis Software"
)


# ==========================================
# Color Palette
# ==========================================

COLORS = {
    "primary": "#17365D",
    "secondary": "#2878A8",
    "background": "#F4F6F9",
    "surface": "#FFFFFF",
    "text": "#263238",
    "muted": "#718096",
    "success": "#2E8B57",
    "warning": "#E6A23C",
    "danger": "#D9534F",
    "border": "#DCE2EA"
}


# ==========================================
# Theme Configuration
# ==========================================

DEFAULT_THEME = "light"

AVAILABLE_THEMES = ["light", "dark"]

THEME_LABELS = {
    "light": "Light Mode",
    "dark": "Dark Mode"
}


# ==========================================
# Light Theme
# ==========================================

LIGHT_THEME = {
    **COLORS,
    "sidebar": "#FFFFFF",
    "hover": "#EAF1F8",
    "active": "#E2EDF8",
    "input_background": "#FFFFFF",
    "chart_grid": "#E5EAF0",

# "metric_value": "#17365D",
# "metric_label": "#718096",
}


# ==========================================
# Dark Theme
# ==========================================

DARK_THEME = {
    "primary": "#4A9BD6",
    "secondary": "#63B3ED",
    "background": "#101B2B",
    "surface": "#1B2A40",
    "text": "#E8EEF5",
    "muted": "#A0AEC0",
    "success": "#48BB78",
    "warning": "#F6AD55",
    "danger": "#FC8181",
    "border": "#33465F",

    "sidebar": "#142238",
    "hover": "#243A55",
    "active": "#294967",
    "input_background": "#1B2A40",
    "chart_grid": "#33465F",

# "metric_value": "#F6C85F",
# "metric_label": "#A0AEC0",
}


# ==========================================
# Available Themes
# ==========================================

THEMES = {
    "light": LIGHT_THEME,
    "dark": DARK_THEME
}


# ==========================================
# Navigation
# ==========================================

# ==========================================
# User Roles
# ==========================================

EMPLOYER_ROLE = "employer"
OPERATOR_ROLE = "operator"


# ==========================================
# Navigation Items
# ==========================================


NAVIGATION_ITEMS = {
    EMPLOYER_ROLE: {
        "dashboard": "داشبورد",
        "operator_management": "مدیریت بهره‌برداران",
        "cableway_management": "مدیریت خطوط کابل",
        "system_management": "مدیریت سیستم",
        "inspection_upload": "بارگذاری اطلاعات بازرسی",
        "signal_view": "مشاهده سیگنال",
    },

    OPERATOR_ROLE: {
        "dashboard": "داشبورد",
        "cableway_information": "اطلاعات خطوط کابل",
    },
}



# ==========================================
# Navigation Icons
# ==========================================


NAVIGATION_ICONS = {
    "dashboard": "layout-dashboard",
    "operator_management": "users",
    "cableway_management": "cable-car",
    "system_management": "settings",
    "cableway_information": "route",
    "inspection_upload": "upload",
    "signal_view": "activity",
}


