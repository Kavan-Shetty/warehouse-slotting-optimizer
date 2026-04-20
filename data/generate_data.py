import numpy as np
import pandas as pd

np.random.seed(42)

def generate_skus(n=100):
    return pd.DataFrame({
        'sku_id': [f'SKU{str(i).zfill(3)}' for i in range(n)],
        'sku_name': [f'Product {i}' for i in range(n)],
        'picks_per_week': np.random.zipf(1.5, n).clip(1, 500).astype(int),
        'weight_kg': np.random.uniform(0.1, 20, n).round(2),
        'category': np.random.choice(
            ['beverages', 'dry goods', 'frozen', 'packaging'], n
        )
    }).sort_values('picks_per_week', ascending=False).reset_index(drop=True)

def generate_warehouse(rows=10, cols=10):
    slots = []
    for r in range(rows):
        for c in range(cols):
            slots.append({
                'slot_id': f'R{r:02d}C{c:02d}',
                'row': r,
                'col': c,
                'distance_from_dispatch': round((r**2 + c**2) ** 0.5, 2)
            })
    return pd.DataFrame(slots).sort_values('distance_from_dispatch').reset_index(drop=True)

if __name__ == '__main__':
    skus = generate_skus()
    warehouse = generate_warehouse()
    skus.to_csv('data/skus.csv', index=False)
    warehouse.to_csv('data/warehouse.csv', index=False)
    print(f"Generated {len(skus)} SKUs and {len(warehouse)} slots")