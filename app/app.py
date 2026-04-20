import sys
sys.path.append('.')

import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from src.warehouse import load_data, assign_zones, random_slotting
from src.slotting import optimize_slotting, summarize
from src.metric import compare

st.set_page_config(page_title="Warehouse Slotting Optimizer", layout="wide")
st.title("Warehouse Slotting Optimizer")
st.caption("Assigns SKUs to slots based on pick frequency to cut down picker travel distance.")

# pull in the data and run both versions — random and optimized
# we need both so we can show the before/after comparison
skus, warehouse = load_data()
warehouse = assign_zones(warehouse)

before = random_slotting(skus, warehouse)  # baseline — pretend we assigned slots randomly
after = optimize_slotting(skus, warehouse)  # the good version — fast movers near dispatch
result = compare(before, after)  # how much did we actually improve?

# ── top line numbers ──
# these four numbers are the headline. everything else in the dashboard supports them.
st.markdown("### how much does it help?")
c1, c2, c3, c4 = st.columns(4)
c1.metric("travel before", f"{result['before']:,}")
c2.metric("travel after", f"{result['after']:,}")
c3.metric("distance saved per week", f"{result['saving']:,}")
c4.metric("improvement", f"{result['pct_improvement']}%")

st.markdown("---")

# ── heatmap ──
# the heatmap turns the warehouse grid into a colour map
# darker red = more picks per week at that slot
# you can immediately see if fast movers are near dispatch or scattered everywhere
def draw_heatmap(df, title):
    grid = np.zeros((10, 10))

    # place each sku's pick count into its slot position on the grid
    for _, row in df.iterrows():
        grid[int(row['row']), int(row['col'])] = row['picks_per_week']

    fig, ax = plt.subplots(figsize=(5, 5))
    im = ax.imshow(grid, cmap='YlOrRd', interpolation='nearest')
    ax.set_title(title, fontsize=12, pad=10)
    ax.set_xlabel("col")
    ax.set_ylabel("row  (row 0 = dispatch)")
    plt.colorbar(im, ax=ax, label="picks/week")
    ax.set_xticks(range(10))
    ax.set_yticks(range(10))
    fig.patch.set_facecolor('none')
    return fig

st.markdown("### warehouse heatmap")
st.caption("top-left (row 0, col 0) is the dispatch point. red = picked a lot.")
h1, h2 = st.columns(2)
with h1:
    st.pyplot(draw_heatmap(before, "before — random slotting"))
with h2:
    st.pyplot(draw_heatmap(after, "after — optimized"))

st.markdown("---")

# ── slot grid ──
# this is the detailed view — every cell in the warehouse shown individually
# you can see which sku lives where, how many picks it gets, and what zone its in
# zone A = orange (close to dispatch), zone B = blue (middle), zone C = green (back)
def draw_slot_grid(df, title):
    fig, ax = plt.subplots(figsize=(10, 10))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_title(title, fontsize=13, pad=12)
    ax.set_xticks(range(10))
    ax.set_yticks(range(10))
    ax.grid(True, linewidth=0.5, color='#cccccc')
    ax.set_xlabel("col")
    ax.set_ylabel("row  (row 0 = dispatch)")

    zone_colours = {
        'A': '#fff0e0',  # warm orange — fast movers, close to dispatch
        'B': '#e0f0ff',  # light blue — medium velocity
        'C': '#e8f5e9'   # light green — slow movers, pushed to the back
    }

    for _, row in df.iterrows():
        r = int(row['row'])
        c = int(row['col'])
        zone = str(row['zone'])
        picks = int(row['picks_per_week'])
        sku = row['sku_id']

        # draw the slot box with zone colour
        colour = zone_colours.get(zone, '#ffffff')
        rect = plt.Rectangle(
            (c, 9 - r), 1, 1,
            facecolor=colour,
            edgecolor='#cccccc',
            linewidth=0.5
        )
        ax.add_patch(rect)

        # sku id at the top of the cell
        ax.text(
            c + 0.5, 9 - r + 0.6,
            sku,
            ha='center', va='center',
            fontsize=5.5, fontweight='bold',
            color='#333333'
        )

        # pick count just below the sku id
        ax.text(
            c + 0.5, 9 - r + 0.25,
            f'{picks} picks',
            ha='center', va='center',
            fontsize=4.5,
            color='#666666'
        )

    # mark the dispatch point so its obvious where row 0 col 0 is
    dispatch = plt.Rectangle(
        (0, 9), 1, 1,
        facecolor='#ff4444',
        edgecolor='#cc0000',
        linewidth=1
    )
    ax.add_patch(dispatch)
    ax.text(
        0.5, 9.5, 'DISPATCH',
        ha='center', va='center',
        fontsize=5, fontweight='bold',
        color='white'
    )

    from matplotlib.patches import Patch
    legend = [
        Patch(facecolor='#fff0e0', edgecolor='gray', label='Zone A (fast movers)'),
        Patch(facecolor='#e0f0ff', edgecolor='gray', label='Zone B (medium)'),
        Patch(facecolor='#e8f5e9', edgecolor='gray', label='Zone C (slow movers)'),
    ]
    ax.legend(handles=legend, loc='lower right', fontsize=7)

    fig.patch.set_facecolor('none')
    plt.tight_layout()
    return fig

st.markdown("### slot assignments")
st.caption("each cell shows the sku assigned to that slot and how often it gets picked per week.")
g1, g2 = st.columns(2)
with g1:
    st.pyplot(draw_slot_grid(before, "before — random"))
with g2:
    st.pyplot(draw_slot_grid(after, "after — optimized"))

st.markdown("---")

# ── zone breakdown ──
# quick summary of how many skus landed in each zone and what the travel looks like
# in an optimized warehouse, zone A should have the fewest skus but the highest avg picks
st.markdown("### zone breakdown")
z1, z2, z3 = st.columns(3)

zones = after.groupby('zone').agg(
    skus=('sku_id', 'count'),
    avg_picks=('picks_per_week', 'mean'),
    total_travel=('weekly_travel', 'sum')
).reset_index()

for col, (_, z) in zip([z1, z2, z3], zones.iterrows()):
    col.markdown(f"**zone {z['zone']}**")
    col.metric("skus", int(z['skus']))
    col.metric("avg picks/week", round(z['avg_picks'], 1))
    col.metric("total travel", round(z['total_travel'], 1))

st.markdown("---")

# ── sku table ──
# filterable table so you can dig into specific categories or zones
# useful for answering questions like "which frozen items are in zone C?"
st.markdown("### sku details")

col1, col2, col3 = st.columns(3)
cat_filter = col1.multiselect(
    "category",
    options=after['category'].unique(),
    default=after['category'].unique()
)
zone_filter = col2.multiselect(
    "zone",
    options=['A', 'B', 'C'],
    default=['A', 'B', 'C']
)
search = col3.text_input("search by sku or name")

# apply filters
filtered = after[
    (after['category'].isin(cat_filter)) &
    (after['zone'].isin(zone_filter))
]

# apply search on top of filters if the user typed something
if search:
    filtered = filtered[
        filtered['sku_id'].str.contains(search, case=False) |
        filtered['sku_name'].str.contains(search, case=False)
    ]

st.dataframe(
    filtered[[
        'sku_id', 'sku_name', 'category',
        'picks_per_week', 'assigned_slot',
        'zone', 'slot_distance', 'weekly_travel'
    ]].sort_values('picks_per_week', ascending=False),
    use_container_width=True,
    hide_index=True
)

st.markdown("---")

# ── download ──
# let the user grab the full optimized slotting plan as a csv
# in a real scenario this is what you'd hand to the warehouse manager
st.download_button(
    label="download optimized slotting as CSV",
    data=after.to_csv(index=False),
    file_name="optimized_slotting.csv",
    mime="text/csv"
)