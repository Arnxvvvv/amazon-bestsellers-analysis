from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "data" / "bestsellers.csv"
OUTPUT_DIR = BASE_DIR / "outputs"


def load_and_clean_data(filepath: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Load the raw Amazon bestsellers CSV and return both full and deduplicated DataFrames."""
    df = pd.read_csv(filepath)

    # Standardize column names to snake_case
    df.columns = [col.strip().lower().replace(" ", "_") for col in df.columns]

    # Strip accidental leading/trailing whitespace in text columns
    for col in ["name", "author", "genre"]:
        df[col] = df[col].astype(str).str.strip()

    # Deduplicate recurring multi-year bestsellers while keeping the latest entry
    unique_books = (
        df.sort_values("year", ascending=False)
        .drop_duplicates(subset=["name", "author"], keep="first")
        .reset_index(drop=True)
    )

    return df, unique_books


def analyze_genres(df: pd.DataFrame, unique_books: pd.DataFrame) -> pd.DataFrame:
    """Compare Fiction vs. Non Fiction across appearances, unique titles, pricing, and ratings."""
    appearances = (
        df.groupby("genre")
        .agg(
            total_appearances=("name", "count"),
            avg_rating=("user_rating", "mean"),
            avg_price=("price", "mean"),
            median_price=("price", "median"),
            avg_reviews=("reviews", "mean"),
        )
    )

    unique_counts = unique_books.groupby("genre")["name"].count().rename("unique_titles")
    summary = appearances.join(unique_counts).reset_index()

    summary["avg_rating"] = summary["avg_rating"].round(2)
    summary["avg_price"] = summary["avg_price"].round(2)
    summary["avg_reviews"] = summary["avg_reviews"].round(0).astype(int)

    return summary


def analyze_top_authors(
    df: pd.DataFrame, unique_books: pd.DataFrame, top_n: int = 10
) -> pd.DataFrame:
    """Rank top authors by total bestseller appearances and unique book count."""
    yearly_stats = df.groupby("author").agg(
        total_appearances=("name", "count"),
        avg_rating=("user_rating", "mean"),
        avg_price=("price", "mean"),
    )

    unique_stats = unique_books.groupby("author").agg(
        unique_books=("name", "count"),
        total_unique_reviews=("reviews", "sum"),
    )

    authors = (
        yearly_stats.join(unique_stats)
        .sort_values(by=["total_appearances", "unique_books", "avg_rating"], ascending=False)
        .head(top_n)
        .reset_index()
    )

    authors["avg_rating"] = authors["avg_rating"].round(2)
    authors["avg_price"] = authors["avg_price"].round(2)

    return authors


def analyze_yearly_trends(df: pd.DataFrame) -> pd.DataFrame:
    """Track pricing, ratings, reviews, and genre split across 2009-2019."""
    yearly = (
        df.groupby("year")
        .agg(
            avg_price=("price", "mean"),
            avg_rating=("user_rating", "mean"),
            total_reviews=("reviews", "sum"),
        )
        .round({"avg_price": 2, "avg_rating": 2})
    )

    genre_split = (
        df.pivot_table(index="year", columns="genre", values="name", aggfunc="count", fill_value=0)
        .rename(columns={"Fiction": "fiction_count", "Non Fiction": "non_fiction_count"})
    )

    return yearly.join(genre_split).reset_index()


def analyze_price_tiers(unique_books: pd.DataFrame) -> pd.DataFrame:
    """Segment unique bestsellers into price brackets to compare ratings and reviews."""
    books = unique_books.copy()
    bins = [-1, 0, 10, 20, float("inf")]
    labels = ["Free ($0)", "Budget ($1-$10)", "Mid-Range ($11-$20)", "Premium ($21+)"]
    books["price_tier"] = pd.cut(books["price"], bins=bins, labels=labels)

    tier_summary = (
        books.groupby("price_tier", observed=False)
        .agg(
            book_count=("name", "count"),
            avg_rating=("user_rating", "mean"),
            median_reviews=("reviews", "median"),
        )
        .reset_index()
    )

    tier_summary["avg_rating"] = tier_summary["avg_rating"].round(2)
    tier_summary["median_reviews"] = tier_summary["median_reviews"].round(0).astype(int)

    return tier_summary


def get_top_reviewed_books(unique_books: pd.DataFrame, top_n: int = 10) -> pd.DataFrame:
    """Extract the most-reviewed unique titles in the dataset."""
    cols = ["name", "author", "genre", "user_rating", "reviews", "price", "year"]
    return (
        unique_books.sort_values(by="reviews", ascending=False)[cols]
        .head(top_n)
        .reset_index(drop=True)
    )


def main() -> None:
    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"Dataset not found at {DATA_PATH}. Place 'bestsellers.csv' inside the data/ folder."
        )

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    df, unique_books = load_and_clean_data(DATA_PATH)

    genre_summary = analyze_genres(df, unique_books)
    top_authors = analyze_top_authors(df, unique_books, top_n=10)
    yearly_trends = analyze_yearly_trends(df)
    price_tiers = analyze_price_tiers(unique_books)
    top_books = get_top_reviewed_books(unique_books, top_n=10)
    correlations = unique_books[["user_rating", "reviews", "price"]].corr().round(3)

    print("=== 1. GENRE COMPARISON ===")
    print(genre_summary.to_string(index=False))

    print("\n=== 2. TOP 10 AUTHORS (BY APPEARANCES) ===")
    print(top_authors.to_string(index=False))

    print("\n=== 3. YEARLY TRENDS (2009-2019) ===")
    print(yearly_trends.to_string(index=False))

    print("\n=== 4. PRICE TIER BREAKDOWN (UNIQUE TITLES) ===")
    print(price_tiers.to_string(index=False))

    print("\n=== 5. TOP 10 MOST-REVIEWED BOOKS ===")
    print(top_books.to_string(index=False))

    print("\n=== 6. CORRELATION MATRIX (UNIQUE TITLES) ===")
    print(correlations.to_string())

    # Export summary CSVs for downstream reporting
    genre_summary.to_csv(OUTPUT_DIR / "genre_summary.csv", index=False)
    top_authors.to_csv(OUTPUT_DIR / "top_authors.csv", index=False)
    yearly_trends.to_csv(OUTPUT_DIR / "yearly_trends.csv", index=False)
    top_books.to_csv(OUTPUT_DIR / "top_reviewed_books.csv", index=False)
    print(f"\nExported 4 summary CSV files to {OUTPUT_DIR}/")


if __name__ == "__main__":
    main()
