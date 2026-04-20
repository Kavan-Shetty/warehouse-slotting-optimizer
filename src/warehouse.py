import pandas as pd
import numpy as np

def load_data():
    skus = pd.read_csv('data/skus.csv')
    warehouse = pd.read_csv('data/warehouse.csv')
    return skus, warehouse

def assign_zones(warehouse_df):
    distances = warehouse_df['distance_from_dispatch']
    warehouse_df = warehouse_df.copy()
    warehouse_df['zone'] = pd.cut(
        distances,
        bins=[0, 4, 8, 999],
        labels=['A', 'B', 'C'],
        include_lowest=True
    )
    return warehouse_df

def random_slotting(skus_df, warehouse_df):
    skus = skus_df.copy().reset_index(drop=True)
    slots = warehouse_df.copy().sample(frac=1, random_state=99).reset_index(drop=True)
    skus['assigned_slot'] = slots['slot_id']
    skus['row'] = slots['row'].values
    skus['col'] = slots['col'].values
    skus['slot_distance'] = slots['distance_from_dispatch'].values
    skus['zone'] = slots['zone'].values
    skus['weekly_travel'] = skus['picks_per_week'] * skus['slot_distance']
    return skus