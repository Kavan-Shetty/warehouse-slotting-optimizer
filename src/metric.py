def compare(before_df, after_df):
    before = float(before_df["weekly_travel"].sum())
    after = float(after_df["weekly_travel"].sum())
    saving = before - after
    pct_improvement = (saving / before * 100) if before else 0.0

    return {
        "before": round(before, 1),
        "after": round(after, 1),
        "saving": round(saving, 1),
        "pct_improvement": round(pct_improvement, 2),
    }
