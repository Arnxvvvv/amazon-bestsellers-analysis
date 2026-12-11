# Amazon Bestselling Books Analysis

Exploratory data analysis of Amazon's Top 50 Bestselling Books (2009–2019) using Python, Pandas, and Matplotlib.

## Key Findings
- **Repeat Bestsellers:** Out of 550 annual Top 50 entries across 11 years, there are **351 unique book titles**, meaning roughly a third of annual slots are held by multi-year repeat bestsellers.
- **Genre Dominance:** **Non-Fiction** accounts for ~56% of yearly Top 50 appearances (310 of 550 slots) and carries a higher average price than Fiction, whereas **Fiction** titles attract a higher average volume of customer reviews per book.
- **Top Repeat Authors:** **Jeff Kinney** leads all authors with 12 annual appearances (*Diary of a Wimpy Kid* series), followed by **Gary Chapman**, **Rick Riordan**, and **Suzanne Collins**.
- **Pricing vs. Ratings:** List prices cluster heavily in the **$1–$20** bracket, and user ratings remain consistently high (averaging ~4.62/5) across all price tiers with virtually no linear correlation between price and rating.

## Visual Highlights

### Annual Genre Breakdown (2009–2019)
![Yearly Genre Split](outputs/charts/yearly_genre_split.png)

### Top 10 Bestselling Authors
![Top 10 Authors](outputs/charts/top_authors.png)

### Price vs. Review Volume by Genre
![Price vs Reviews](outputs/charts/price_vs_reviews.png)

## Project Structure
```text
amazon-bestsellers-analysis/
├── data/
│   └── bestsellers.csv          # Raw dataset (550 entries, 2009–2019)
├── src/
│   ├── analysis.py              # Cleaning, deduplication, and Pandas aggregations
│   └── visualize.py             # Matplotlib chart generation pipeline
├── outputs/
│   ├── charts/                  # Exported high-DPI PNG charts
│   ├── genre_summary.csv
│   ├── top_authors.csv
│   ├── yearly_trends.csv
│   └── top_reviewed_books.csv
├── requirements.txt
└── README.md
