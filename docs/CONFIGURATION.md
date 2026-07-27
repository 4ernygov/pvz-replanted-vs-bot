# Configuration

Runtime settings are stored in `config.json`.

## Display

The default calibration targets 1920×1080.

## Territories

The indexes are zero-based:

- `plant_col_max: 5` means visible columns 1–6;
- `zombie_col_min: 6` and `zombie_col_max: 8` mean visible columns 7–9.

## Resource auto-collection

```json
"minimum_interval_seconds": 3.0,
"maximum_interval_seconds": 5.0,
"only_on_plant_side": false
```

Keep `only_on_plant_side` set to `false` for collection on both sides.

## Economy strategy

```json
"minimum_sunflowers": 3,
"sunflower_priority_rows": [4, 0, 2, 3, 1],
"grave_priority_columns": [8, 7, 6]
```

The first Sunflowers are prioritized in the bottom, top, and middle lanes.

Graves are prioritized in visible columns 9, 8, and 7.

## Threat sensitivity

```json
"weak": 8.0,
"medium": 15.0,
"strong": 25.0
```

Raise thresholds when an empty board appears dangerous. Lower them gradually when visible zombies are ignored.

## Occupancy threshold

```json
"occupancy_threshold": 24.0
```

Increase it when empty cells appear occupied. Decrease it when visible objects appear empty.
