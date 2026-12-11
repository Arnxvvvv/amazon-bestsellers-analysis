from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "data" / "bestsellers.csv"


def load_and_clean_data(filepath: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Load the raw Amazon bestsellers CSV and return both full and deduplicated DataFrames."""
    df = pd.read_csv(filepath)

    # Standardize column names to snake_case for cleaner Pandas operations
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


def print_dataset_overview(df: pd.DataFrame, unique_books: pd.DataFrame) -> None:
    print("=== DATASET OVERVIEW ===")
    print(f"Total yearly entries : {len(df)}")
    print(f"Unique book titles   : {len(unique_books)}")
    print(f"Year span            : {df['year'].min()} - {df['year'].max()}")
    print(f"Missing values       : {df.isnull().sum().sum()}")
    print("\nColumn Types:")
    print(df.dtypes.to_string())
    print("\nFirst 5 Rows:")
    print(df.head().to_string(index=False))


def main() -> None:
    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"Dataset not found at {DATA_PATH}. Place 'bestsellers.csv' inside the data/ folder."
        )

    df, unique_books = load_and_clean_data(DATA_PATH)
    print_dataset_overview(df, unique_books)


if __name__ == "__main__":
    main()
