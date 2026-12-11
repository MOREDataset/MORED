# Quick start: inspecting a MORED CSV

Download a whole-premises CSV and its metadata from the [README](../README.md). The original publication describes CSV-format measurements, but file-specific column names and date conventions must be verified from the downloaded data.

Install pandas and matplotlib in an isolated Python environment:

```bash
python -m pip install pandas matplotlib
```

Read a handful of rows for inspection (change the path to the file downloaded):

```python
from pathlib import Path
import pandas as pd

path = Path("APT1.csv")
# Default CSV delimiter and first-row header are assumptions for this
# inspection step only. Change sep/header based on the actual file.
sample = pd.read_csv(path, nrows=10)
print(sample.columns.tolist())
print(sample.to_string(index=False))
```

After inspecting the file and metadata, explicitly choose the time and active-power columns:

```python
time_column = input("Verified timestamp column name: ")
power_column = input("Verified active-power column name: ")
power_unit = input("Verified power unit: ")

df = pd.read_csv(path, usecols=[time_column, power_column])
# This example is for text timestamps. For numeric epochs, specify the
# documented unit explicitly; do not guess it from magnitude.
df[time_column] = pd.to_datetime(df[time_column], errors="raise")
df[power_column] = pd.to_numeric(df[power_column], errors="raise")
ax = df.plot(x=time_column, y=power_column, legend=False)
ax.set_ylabel(f"Active power ({power_unit})")
ax.set_xlabel("Timestamp (as documented)")
ax.figure.tight_layout()
ax.figure.show()
```

Do not infer timezone or fill gaps automatically. Check duplicates, sampling intervals and missing values before training models. Do not use the example as a validated MORED-specific loader; it is an inspection scaffold until the actual file schema is verified.
