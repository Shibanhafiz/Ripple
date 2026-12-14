import numpy as np

def change_masks(water_t1, water_t2):
    t1 = np.asarray(water_t1).astype(bool)
    t2 = np.asarray(water_t2).astype(bool)
    loss = t1 & ~t2
    gain = t2 & ~t1
    persistent = t1 & t2
    return {"loss": loss.astype(np.uint8), "gain": gain.astype(np.uint8), "persistent": persistent.astype(np.uint8)}

def summarize_areas(masks, pixel_area_ha):
    return {k: round(float(v.sum()) * pixel_area_ha, 4) for k, v in masks.items()}
