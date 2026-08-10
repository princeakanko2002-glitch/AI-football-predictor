
import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import pickle
import joblib
import pandas as pd
import os
import sys

def resource_path(relative_path):
    if getattr(sys, "frozen", False):
        base_path = os.path.join(os.path.dirname(sys.executable), "_internal")
    else:
        base_path = os.path.dirname(os.path.abspath(__file__))

    return os.path.join(base_path, relative_path)


# ============================================================
# PATHS
# ============================================================

BASE_DIR = resource_path("")

MODEL_DIR = resource_path("model")

DATABASE_PATH = resource_path(
    os.path.join("data", "database.sqlite")
)

MODEL_PATH = resource_path(
    os.path.join("model", "football_model.pkl")
)

SEASON_ENCODER_PATH = resource_path(
    os.path.join("model", "season_encoder.pkl")
)

FEATURE_MEANS_PATH = resource_path(
    os.path.join("model", "feature_means.pkl")
)

MODEL_FEATURES_PATH = resource_path(
    os.path.join("model", "model_features.pkl")
)
# ============================================================
# LOAD MODEL FILES
# ============================================================

try:
    football_model = joblib.load(MODEL_PATH)
    season_encoder = joblib.load(SEASON_ENCODER_PATH)
    feature_means = joblib.load(FEATURE_MEANS_PATH)

    with open(MODEL_FEATURES_PATH, "rb") as file:
        model_features = pickle.load(file)

    print("AI model loaded successfully.")
    print("Model features:", model_features)

except Exception as e:
    messagebox.showerror(
        "Model Error",
        f"Could not load the AI model:\n\n{e}"
    )
    raise


# ============================================================
# DATABASE
# ============================================================

try:
    connection = sqlite3.connect(resource_path("data/database.sqlite"))

    teams_df = pd.read_sql_query(
        """
        SELECT DISTINCT team_api_id, team_long_name
        FROM Team
        ORDER BY team_long_name
        """,
        connection
    )

    leagues_df = pd.read_sql_query(
        """
        SELECT id, name, country_id
        FROM League
        ORDER BY name
        """,
        connection
    )

    connection.close()

except Exception as e:
    messagebox.showerror(
        "Database Error",
        f"Could not load the database:\n\n{e}"
    )
    raise


# ============================================================
# LOAD HISTORICAL DATA
# ============================================================

try:
    matches_df = pd.read_csv(
         resource_path(os.path.join("data", "clean_matches.csv"))
        )
    

except Exception as e:
    messagebox.showerror(
        "Data Error",
        f"Could not load clean_matches.csv:\n\n{e}"
    )
    raise


# ============================================================
# APPLICATION
# ============================================================

root = tk.Tk()

root.title("AI Football Predictor - V1")
root.geometry("760x700")
root.resizable(False, False)

root.configure(bg="#111827")
# ============================================================
# SCROLLABLE CONTENT
# ============================================================

canvas = tk.Canvas(
    root,
    bg="#111827",
    highlightthickness=0
)

scrollbar = ttk.Scrollbar(
    root,
    orient="vertical",
    command=canvas.yview
)

canvas.configure(
    yscrollcommand=scrollbar.set
)

scrollbar.pack(
    side="right",
    fill="y"
)

canvas.pack(
    side="left",
    fill="both",
    expand=True
)

content = tk.Frame(
    canvas,
    bg="#111827"
)

canvas_window = canvas.create_window(
    (0, 0),
    window=content,
    anchor="nw"
)


def update_scroll_region(event=None):
    canvas.configure(
        scrollregion=canvas.bbox("all")
    )


def resize_content(event):
    canvas.itemconfig(
        canvas_window,
        width=event.width
    )


content.bind(
    "<Configure>",
    update_scroll_region
)

canvas.bind(
    "<Configure>",
    resize_content
)


# Mouse wheel scrolling
def mouse_wheel(event):
    canvas.yview_scroll(
        int(-1 * (event.delta / 120)),
        "units"
    )


canvas.bind_all(
    "<MouseWheel>",
    mouse_wheel
)


# ============================================================
# STYLE
# ============================================================

style = ttk.Style()

try:
    style.theme_use("clam")
except tk.TclError:
    pass

style.configure(
    "TCombobox",
    padding=8,
    font=("Segoe UI", 11)
)

style.configure(
    "TEntry",
    padding=8,
    font=("Segoe UI", 11)
)


# ============================================================
# TITLE
# ============================================================

title = tk.Label(
    content,
    text="⚽ AI FOOTBALL PREDICTOR",
    font=("Segoe UI", 25, "bold"),
    bg="#111827",
    fg="white"
)

title.pack(pady=(25, 2))


subtitle = tk.Label(
    content,
    text="Machine Learning Match Prediction • V1.0",
    font=("Segoe UI", 10),
    bg="#111827",
    fg="#9CA3AF"
)

subtitle.pack(pady=(0, 20))


# ============================================================
# MAIN INPUT FRAME
# ============================================================

input_frame = tk.Frame(
    content,
    bg="#1F2937",
    padx=30,
    pady=22
)

input_frame.pack(
    padx=35,
    fill="x"
)


# ============================================================
# HELPER FUNCTION
# ============================================================

def create_label(parent, text):
    return tk.Label(
        parent,
        text=text,
        font=("Segoe UI", 10, "bold"),
        bg="#1F2937",
        fg="#D1D5DB"
    )


# ============================================================
# LEAGUE
# ============================================================

create_label(input_frame, "LEAGUE").pack(anchor="w")

league_var = tk.StringVar()

league_combo = ttk.Combobox(
    input_frame,
    textvariable=league_var,
    state="readonly",
    font=("Segoe UI", 11)
)

league_values = [
    f"{row['id']} - {row['name']}"
    for _, row in leagues_df.iterrows()
]

league_combo["values"] = league_values

if league_values:
    league_combo.current(0)

league_combo.pack(fill="x", pady=(5, 15))


# ============================================================
# SEASON
# ============================================================

create_label(input_frame, "SEASON").pack(anchor="w")

season_var = tk.StringVar()

season_combo = ttk.Combobox(
    input_frame,
    textvariable=season_var,
    state="readonly",
    font=("Segoe UI", 11)
)

seasons = sorted(
    matches_df["season"].unique().tolist()
)

season_combo["values"] = seasons

if seasons:
    season_combo.current(len(seasons) - 1)

season_combo.pack(fill="x", pady=(5, 15))


# ============================================================
# TEAMS
# ============================================================

create_label(input_frame, "HOME TEAM").pack(anchor="w")

home_var = tk.StringVar()

home_combo = ttk.Combobox(
    input_frame,
    textvariable=home_var,
    state="readonly",
    font=("Segoe UI", 11)
)

home_combo.pack(fill="x", pady=(5, 15))


create_label(input_frame, "AWAY TEAM").pack(anchor="w")

away_var = tk.StringVar()

away_combo = ttk.Combobox(
    input_frame,
    textvariable=away_var,
    state="readonly",
    font=("Segoe UI", 11)
)

away_combo.pack(fill="x", pady=(5, 20))


# ============================================================
# UPDATE TEAMS
# ============================================================

def update_teams(event=None):

    selected = league_var.get()

    if not selected:
        return

    league_id = int(selected.split(" - ")[0])

    league_matches = matches_df[
        matches_df["league_id"] == league_id
    ]

    team_ids = pd.unique(
        pd.concat(
            [
                league_matches["home_team_api_id"],
                league_matches["away_team_api_id"]
            ]
        )
    )

    available_teams = teams_df[
        teams_df["team_api_id"].isin(team_ids)
    ].sort_values("team_long_name")

    team_names = available_teams["team_long_name"].tolist()

    home_combo["values"] = team_names
    away_combo["values"] = team_names

    if team_names:
        home_combo.current(0)
        away_combo.current(1 if len(team_names) > 1 else 0)


league_combo.bind(
    "<<ComboboxSelected>>",
    update_teams
)

update_teams()


# ============================================================
# ODDS SECTION
# ============================================================

odds_frame = tk.Frame(
    content,
    bg="#1F2937",
    padx=30,
    pady=18
)

odds_frame.pack(
    padx=35,
    pady=15,
    fill="x"
)


odds_title = tk.Label(
    odds_frame,
    text="BETTING ODDS",
    font=("Segoe UI", 11, "bold"),
    bg="#1F2937",
    fg="#D1D5DB"
)

odds_title.grid(
    row=0,
    column=0,
    columnspan=4,
    sticky="w",
    pady=(0, 10)
)


# Column headings

for column, text in enumerate(
    ["BOOKMAKER", "HOME", "DRAW", "AWAY"]
):
    tk.Label(
        odds_frame,
        text=text,
        font=("Segoe UI", 9, "bold"),
        bg="#1F2937",
        fg="#9CA3AF"
    ).grid(
        row=1,
        column=column,
        padx=5,
        pady=3
    )


# Odds variables

odds_vars = {}

bookmakers = {
    "B365": ("B365H", "B365D", "B365A"),
    "BW": ("BWH", "BWD", "BWA"),
    "VC": ("VCH", "VCD", "VCA")
}


for row, (bookmaker, columns) in enumerate(
    bookmakers.items(),
    start=2
):

    tk.Label(
        odds_frame,
        text=bookmaker,
        font=("Segoe UI", 10, "bold"),
        bg="#1F2937",
        fg="white"
    ).grid(
        row=row,
        column=0,
        padx=5,
        pady=5
    )

    for col, feature in enumerate(columns, start=1):

        variable = tk.StringVar()

        entry = tk.Entry(
            odds_frame,
            textvariable=variable,
            width=12,
            font=("Segoe UI", 11),
            justify="center"
        )

        entry.grid(
            row=row,
            column=col,
            padx=5,
            pady=5
        )

        odds_vars[feature] = variable


# Default odds

default_odds = {
    "B365H": "2.00",
    "B365D": "3.30",
    "B365A": "3.50",
    "BWH": "2.00",
    "BWD": "3.30",
    "BWA": "3.50",
    "VCH": "2.00",
    "VCD": "3.30",
    "VCA": "3.50"
}

for feature, value in default_odds.items():
    odds_vars[feature].set(value)


# ============================================================
# RESULT FRAME
# ============================================================

result_frame = tk.Frame(
    content,
    bg="#111827"
)

result_frame.pack(
    pady=15
)


result_title = tk.Label(
    result_frame,
    text="PREDICTION",
    font=("Segoe UI", 10, "bold"),
    bg="#111827",
    fg="#9CA3AF"
)

result_title.pack()


result_label = tk.Label(
    result_frame,
    text="—",
    font=("Segoe UI", 26, "bold"),
    bg="#111827",
    fg="white"
)

result_label.pack(pady=5)


probability_label = tk.Label(
    result_frame,
    text="Home: —     Draw: —     Away: —",
    font=("Segoe UI", 10),
    bg="#111827",
    fg="#D1D5DB"
)

probability_label.pack()


# ============================================================
# PREDICTION FUNCTION
# ============================================================

def predict_match():

    home_name = home_var.get()
    away_name = away_var.get()
    season = season_var.get()
    league_selection = league_var.get()

    # --------------------------------------------------------
    # Basic validation
    # --------------------------------------------------------

    if not home_name or not away_name:
        messagebox.showwarning(
            "Missing Teams",
            "Please select both teams."
        )
        return

    if home_name == away_name:
        messagebox.showwarning(
            "Invalid Match",
            "The home and away teams cannot be the same."
        )
        return

    if not season:
        messagebox.showwarning(
            "Missing Season",
            "Please select a season."
        )
        return

    # --------------------------------------------------------
    # Get league ID
    # --------------------------------------------------------

    league_id = int(
        league_selection.split(" - ")[0]
    )

    # In this dataset the league ID corresponds
    # to the country ID.
    country_id = league_id

    # --------------------------------------------------------
    # Get team IDs
    # --------------------------------------------------------

    home_row = teams_df[
        teams_df["team_long_name"] == home_name
    ]

    away_row = teams_df[
        teams_df["team_long_name"] == away_name
    ]

    if home_row.empty or away_row.empty:
        messagebox.showerror(
            "Team Error",
            "Could not find the selected team."
        )
        return

    home_team_id = int(
        home_row.iloc[0]["team_api_id"]
    )

    away_team_id = int(
        away_row.iloc[0]["team_api_id"]
    )

    # --------------------------------------------------------
    # Encode season
    # --------------------------------------------------------

    try:

        season_encoded = season_encoder.transform(
            [season]
        )[0]

    except ValueError:

        messagebox.showerror(
            "Season Error",
            f"The season '{season}' was not recognized by the model."
        )

        return

    # --------------------------------------------------------
    # Date
    #
    # V1 uses the first day of the selected season.
    # This will be improved in V2.
    # --------------------------------------------------------

    try:

        start_year = int(season[:4])

        prediction_date = pd.Timestamp(
            year=start_year,
            month=8,
            day=1
        )

        year = prediction_date.year
        month = prediction_date.month
        day_of_week = prediction_date.dayofweek

    except Exception:

        messagebox.showerror(
            "Date Error",
            "Could not create the prediction date."
        )

        return

    # --------------------------------------------------------
    # Read odds
    # --------------------------------------------------------

    odds = {}

    try:

        for feature, variable in odds_vars.items():

            value = float(variable.get())

            if value <= 0:
                raise ValueError

            odds[feature] = value

    except ValueError:

        messagebox.showwarning(
            "Invalid Odds",
            "Please enter valid positive betting odds."
        )

        return

    # --------------------------------------------------------
    # Create model input
    # --------------------------------------------------------

    input_data = {

        "season": season_encoded,

        "league_id": league_id,

        "country_id": country_id,

        "home_team_api_id": home_team_id,

        "away_team_api_id": away_team_id,

        "B365H": odds["B365H"],
        "B365D": odds["B365D"],
        "B365A": odds["B365A"],

        "BWH": odds["BWH"],
        "BWD": odds["BWD"],
        "BWA": odds["BWA"],

        "VCH": odds["VCH"],
        "VCD": odds["VCD"],
        "VCA": odds["VCA"],

        "year": year,
        "month": month,
        "day_of_week": day_of_week
    }

    # --------------------------------------------------------
    # Arrange features in exact training order
    # --------------------------------------------------------

    input_df = pd.DataFrame(
        [input_data],
        columns=model_features
    )

    # --------------------------------------------------------
    # Fill missing values using training means
    # --------------------------------------------------------

    input_df = input_df.fillna(feature_means)

    # --------------------------------------------------------
    # Prediction
    # --------------------------------------------------------

    try:

        prediction = football_model.predict(
            input_df
        )[0]

        probabilities = football_model.predict_proba(
            input_df
        )[0]

    except Exception as e:

        messagebox.showerror(
            "Prediction Error",
            f"The model could not make a prediction:\n\n{e}"
        )

        return

    # --------------------------------------------------------
    # Map model result
    # --------------------------------------------------------

    result_names = {
        "H": "HOME WIN",
        "D": "DRAW",
        "A": "AWAY WIN"
    }

    result_text = result_names.get(
        prediction,
        str(prediction)
    )

    # --------------------------------------------------------
    # Probability mapping
    # --------------------------------------------------------

    probability_map = dict(
        zip(
            football_model.classes_,
            probabilities
        )
    )

    home_probability = (
        probability_map.get("H", 0) * 100
    )

    draw_probability = (
        probability_map.get("D", 0) * 100
    )

    away_probability = (
        probability_map.get("A", 0) * 100
    )

    # --------------------------------------------------------
    # Display result
    # --------------------------------------------------------

    result_label.config(
        text=result_text
    )

    probability_label.config(
        text=(
            f"Home: {home_probability:.1f}%"
            f"     Draw: {draw_probability:.1f}%"
            f"     Away: {away_probability:.1f}%"
        )
    )


# ============================================================
# PREDICT BUTTON
# ============================================================

predict_button = tk.Button(
    content,
    text="⚡  PREDICT",
    command=predict_match,
    font=("Segoe UI", 12, "bold"),
    bg="#2563EB",
    fg="white",
    activebackground="#1D4ED8",
    activeforeground="white",
    relief="flat",
    padx=35,
    pady=10,
    cursor="hand2"
)

predict_button.pack(
    pady=(0, 10)
)


# ============================================================
# FOOTER
# ============================================================

footer = tk.Label(
    content,
    text="AI Football Prediction System • Version 1.0",
    font=("Segoe UI", 8),
    bg="#111827",
    fg="#6B7280"
)

footer.pack(
    pady=8
)


# ============================================================
# START
# ============================================================

root.mainloop()

