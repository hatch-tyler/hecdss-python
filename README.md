# hecdss

Python interface for HEC-DSS (Data Storage System) version 7 files.

Wraps the `hecdss` shared library via [cffi](https://cffi.readthedocs.io/) to provide a Pythonic API with NumPy and pandas integration for all DSS data types.

## Requirements

- Python 3.9+
- The compiled `hecdss` shared library (`hecdss.dll` on Windows, `libhecdss.so` on Linux)
- NumPy
- pandas (optional, for DataFrame conversion)

## Installation

```bash
pip install -e ".[all]"
```

Set the `HECDSS_LIBRARY` environment variable to the path of the shared library if it's not in a standard location:

```bash
export HECDSS_LIBRARY=/path/to/libhecdss.so   # Linux/macOS
set HECDSS_LIBRARY=C:\path\to\hecdss.dll       # Windows
```

## Quick Start

```python
from hecdss import DssFile
import numpy as np

with DssFile("example.dss") as dss:
    # List all records
    for entry in dss.catalog():
        print(entry.pathname, entry.record_type_name)

    # Write regular time series
    dss.write_ts(
        "/BASIN/LOC/FLOW/01JAN2020/1HOUR/SIM/",
        values=np.array([100.0, 200.0, 300.0, 400.0]),
        start_date="01JAN2020", start_time="01:00",
        units="CFS", data_type="INST-VAL",
    )

    # Read time series -> pandas DataFrame
    ts = dss.read_ts(
        "/BASIN/LOC/FLOW/01JAN2020/1HOUR/SIM/",
        start_date="01JAN2020", start_time="01:00",
        end_date="01JAN2020", end_time="04:00",
    )
    df = ts.to_dataframe()
    print(df)
```

## Supported Data Types

### Time Series (Regular and Irregular)

```python
# Write regular time series
dss.write_ts(pathname, values, start_date, start_time,
             units="CFS", data_type="INST-VAL", quality=quality_array)

# Write irregular time series
dss.write_ts_irregular(pathname, times, values,
                       time_granularity_seconds=60,
                       start_date_base="01JAN2020",
                       units="CFS", data_type="INST-VAL")

# Read time series
result = dss.read_ts(pathname, start_date, start_time, end_date, end_time)
result.values       # numpy float64 array
result.times        # numpy int32 array
result.quality      # numpy int32 array or None
result.units        # str
result.data_type    # str
df = result.to_dataframe()  # pandas DataFrame with DatetimeIndex
```

### Paired Data

```python
# Write paired data (X-Y curves)
dss.write_pd(pathname, ordinates, values,
             units_independent="PERCENT", units_dependent="CFS",
             labels=["Curve1", "Curve2"])

# Read paired data
result = dss.read_pd(pathname)
result.ordinates    # numpy float64 array
result.values       # numpy float64 array, shape (n_ordinates, n_curves)
result.labels       # list of str
df = result.to_dataframe()  # pandas DataFrame
```

### Grid / Spatial Data

```python
# Write grid
data = np.random.rand(100, 200).astype(np.float32)
dss.write_grid(pathname, data, grid_type=430, data_units="MM",
               cell_size=2000.0)

# Read grid
result = dss.read_grid(pathname)
result.data         # numpy float32 array, shape (ny, nx)
result.shape        # (ny, nx)
result.cell_size    # float
result.min_value    # float
result.max_value    # float
```

### Location Data

```python
# Write location
dss.write_location(pathname, x=-121.5, y=38.5, z=100.0,
                   coordinate_system=2, horizontal_datum=1,
                   timezone="PST")

# Read location
loc = dss.read_location(pathname)
print(f"({loc.x}, {loc.y}) elev={loc.z}")
```

### Text Records

```python
dss.write_text(pathname, "Any text content here")
text = dss.read_text(pathname)
```

### Array Records

```python
# Write arrays (int, float, double - any combination)
dss.write_array(pathname,
                int_values=np.array([1, 2, 3]),
                double_values=np.array([1.1, 2.2]))

# Read arrays
result = dss.read_array(pathname)
result["int_values"]     # numpy int32 array
result["float_values"]   # numpy float32 array
result["double_values"]  # numpy float64 array
```

## Catalog and Filtering

```python
with DssFile("example.dss") as dss:
    # All records
    entries = dss.catalog()

    # Filter with wildcards
    entries = dss.catalog(path_filter="/BASIN/*/FLOW///*/")

    # Record count
    n = dss.record_count()

    # Inspect entries
    for e in entries:
        print(e.pathname)
        print(e.record_type_name)
        print(e.parts)  # dict with keys A-F
```

## Utilities

```python
# Date conversion
julian = DssFile.date_to_julian("15MAR2020")
year, month, day = DssFile.julian_to_ymd(julian)

# File version check (without opening)
version = DssFile.file_version("example.dss")  # 7, 6, 0, or negative

# Logging
DssFile.open_log("dss.log")
DssFile.log_message("Custom message")
DssFile.close_log()

# Delete and squeeze
dss.delete("/OLD/PATH/DATA///REMOVE/")
dss.squeeze()
```

## Error Handling

All DSS errors are mapped to a Python exception hierarchy rooted at `DssError`:

```python
from hecdss import DssFile, DssError, DssRecordNotFoundError

try:
    with DssFile("example.dss") as dss:
        ts = dss.read_ts("/NONEXISTENT/PATH////")
except DssRecordNotFoundError as e:
    print(f"Record not found: {e}")
except DssError as e:
    print(f"DSS error (code={e.error_code}): {e}")
```

Exception classes: `DssFileNotFoundError`, `DssFileAccessError`, `DssPermissionError`, `DssCorruptFileError`, `DssBufferTooSmallError`, `DssRecordNotFoundError`, `DssInvalidPathnameError`, `DssInvalidVersionError`, `DssLockError`, `DssMemoryError`, `DssInvalidArgumentError`, `DssDataError`.

## Development

```bash
pip install -e ".[dev]"
HECDSS_LIBRARY=/path/to/libhecdss.so pytest tests/ -v --cov=hecdss
```

## License

MIT
