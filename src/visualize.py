from pathlib import Path
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from analysis import (
    DATA_PATH,
    OUTPUT_DIR,
    analyze_top_authors,
    analyze_yearly_trends,
    load_and_clean_data,
)

CHARTS_DIR = OUTPUT_DIR / "charts"

BG_COLOR = "#0d0d0f"
PANEL_COLOR = "#16161a"
GRID_COLOR = "#2a2a30"
TEXT_COLOR = "#f5f5f7"
MUTED_TEXT = "#8e8e93"
BLUE_ACCENT = "#0a84ff"
ORANGE_ACCENT = "#ff9f0a"


def configure_style() -> None:
    """Apply a consistent dark theme across all exported figures."""
    plt.rcParams.update(
        {
            "figure.facecolor": BG_COLOR,
            "axes.facecolor": PANEL_COLOR,
            "axes.edgecolor": GRID_COLOR,
            "axes.labelcolor": TEXT_COLOR,
            "axes.titlecolor": TEXT_COLOR,
            "xtick.color": MUTED_TEXT,
            "ytick.color": MUTED_TEXT,
            "text.color": TEXT_COLOR,
            "font.family": "sans-serif",
            "font.size": 10,
        }
    )


def plot_yearly_genre_split(yearly_trends: pd.DataFrame) -> None:
    """Export a stacked bar chart of Fiction vs. Non-Fiction appearances per year."""
    fig, ax = plt.subplots(figsize=(10, 5.2), dpi=180)

    years = yearly_trends["year"].astype(str)
    fiction = yearly_trends["fiction_count"]
    non_fiction = yearly_trends["non_fiction_count"]

    ax.bar(years, fiction, label="Fiction", color=ORANGE_ACCENT, width=0.6)
    ax.bar(
        years,
        non_fiction,
        bottom=fiction,
        label="Non-Fiction",
        color=BLUE_ACCENT,
        width=0.6,
    )

    ax.set_title("Amazon Top 50 Bestsellers: Genre Split by Year (2009–2019)", pad=14, fontweight="bold")
    ax.set_xlabel("Year")
    ax.set_ylabel("Number of Bestseller Slots")
    ax.set_ylim(0, 58)
    ax.grid(axis="y", color=GRID_COLOR, linestyle="--", linewidth=0.7, alpha=0.8)
    ax.set_axisbelow(True)
    ax.legend(frameon=False, loc="upper right", ncol=2)

    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)

    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "yearly_genre_split.png")
    plt.close(fig)


def plot_top_authors(top_authors: pd.DataFrame) -> None:
    """Export a horizontal bar chart ranking the top 10 authors by total appearances."""
    fig, ax = plt.subplots(figsize=(10, 5.5), dpi=180)

    ordered = top_authors.iloc[::-1]
    bars = ax.barh(
        ordered["author"],
        ordered["total_appearances"],
        color=BLUE_ACCENT,
        height=0.62,
    )

    for bar, (_, row) in zip(bars, ordered.iterrows()):
        width = bar.get_width()
        ax.text(
            width + 0.25,
            bar.get_y() + bar.get_height() / 2,
            f"{int(width)}x ({int(row['unique_books'])} books)",
            va="center",
            fontsize=9,
            color=TEXT_COLOR,
        )

    ax.set_title("Top 10 Bestselling Authors by Yearly Appearances (2009–2019)", pad=14, fontweight="bold")
    ax.set_xlabel("Total Appearances in Annual Top 50")
    ax.set_xlim(0, ordered["total_appearances"].max() + 3)
    ax.grid(axis="x", color=GRID_COLOR, linestyle="--", linewidth=0.7, alpha=0.8)
    ax.set_axisbelow(True)

    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)

    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "top_authors.png")
    plt.close(fig)


def plot_price_vs_reviews(unique_books: pd.DataFrame) -> None:
    """Export a scatter plot comparing book price and review volume across genres."""
    fig, ax = plt.subplots(figsize=(10, 5.2), dpi=180)

    palette = {"Fiction": ORANGE_ACCENT, "Non Fiction": BLUE_ACCENT}
    for genre, group in unique_books.groupby("genre"):
        ax.scatter(
            group["price"],
            group["reviews"],
            label=genre,
            color=palette.get(genre, TEXT_COLOR),
            alpha=0.75,
            edgecolors="none",
            s=42,
        )

    ax.set_title("Price vs. Customer Review Volume (Unique Bestselling Titles)", pad=14, fontweight="bold")
    ax.set_xlabel("List Price (USD)")
    ax.set_ylabel("Customer Reviews")
    ax.grid(True, color=GRID_COLOR, linestyle="--", linewidth=0.7, alpha=0.8)
    ax.set_axisbelow(True)
    ax.legend(frameon=False, loc="upper right")

    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)

    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "price_vs_reviews.png")
    plt.close(fig)


def main() -> None:
    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"Dataset not found at {DATA_PATH}. Place 'bestsellers.csv' inside the data/ folder."
        )

    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    configure_style()

    df, unique_books = load_and_clean_data(DATA_PATH)
    yearly_trends = analyze_yearly_trends(df)
    top_authors = analyze_top_authors(df, unique_books, top_n=10)

    plot_yearly_genre_split(yearly_trends)
    plot_top_authors(top_authors)
    plot_price_vs_reviews(unique_books)

    print(f"Generated 3 charts in {CHARTS_DIR}/")


if __name__ == "__main__":
    main()
