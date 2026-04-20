import pandas as pd

# core idea: sort skus by how often they get picked, sort slots by how close
# they are to dispatch, then just match them in order. simple but it works.
def optimize_slotting(skus_df, warehouse_df):
    skus = skus_df.sort_values('picks_per_week', ascending=False).reset_index(drop=True)
    slots = warehouse_df.sort_values('distance_from_dispatch').reset_index(drop=True)

    skus['assigned_slot'] = slots['slot_id']
    skus['row'] = slots['row'].values
    skus['col'] = slots['col'].values
    skus['slot_distance'] = slots['distance_from_dispatch'].values
    skus['zone'] = slots['zone'].values

    # travel = how many times you pick it * how far you walk each time
    skus['weekly_travel'] = skus['picks_per_week'] * skus['slot_distance']

    return skus


def summarize(slotted_df):
    total = slotted_df['weekly_travel'].sum()
    avg_dist = slotted_df['slot_distance'].mean()

    # just want a quick count of how many skus landed in each zone
    zones = slotted_df.groupby('zone')['sku_id'].count().to_dict()

    return {
        'total_weekly_travel': round(total, 1),
        'avg_distance': round(avg_dist, 2),
        'zone_breakdown': zones
    }