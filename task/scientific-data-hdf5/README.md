\# Scientific Data HDF5 Task



\## Overview

This task requires parsing multiple input formats (CSV, JSON, XML, and log files), reconciling conflicts, normalizing units, and producing a canonical HDF5 file.



\## Inputs

Located in `environment/`:

\- `input\_csv.csv` → Temperature readings in Celsius.

\- `input\_json.json` → Pressure readings in bar, plus experiment metadata.

\- `input\_xml.xml` → Force readings in Newtons.

\- `input\_log.txt` → Sensor drift information.

\- `derivative\_policy.json` → Canonical schema and reconciliation rules.



\## Canonical Schema

The output HDF5 file must contain:

\- `/experiment/metadata` group with attributes:

&#x20; - `researcher\_name`

&#x20; - `experiment\_id`

&#x20; - `timestamp\_start`

&#x20; - `timestamp\_end`

\- `/experiment/measurements/temperature`

\- `/experiment/measurements/pressure`

\- `/experiment/measurements/force`



Each measurement group must contain:

\- `values` dataset (float64)

\- `timestamps` dataset (int64)



\## Rules

\- Convert Celsius → Kelvin.

\- Convert bar → Pascal.

\- Force already in Newtons.

\- Apply drift correction from log file.

\- Resolve conflicts by preferring calibrated source, else average duplicates.

\- Float comparisons must use tolerance `1e-6`.



\## Output

The solution writes to `/app/output/data.h5`.



\## Validation

Tests in `tests/test\_outputs.py` verify:

\- Schema correctness.

\- Presence of metadata attributes.

\- Correct units and types.

\- Values within tolerance.



