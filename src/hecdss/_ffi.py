"""cffi bindings for the hecdss shared library.

This module handles loading the hecdss shared library and provides
the raw C function interface via cffi.
"""

import os
import platform
import sys
from pathlib import Path

import cffi

# cffi C definitions matching hecdss.h
_CDEF = """
typedef struct dss_file dss_file;

const char* hec_dss_api_version();
int hec_dss_CONSTANT_MAX_PATH_SIZE();

// Logging
int hec_dss_log_message(const char* message);
int hec_dss_open_log_file(const char* filename);
void hec_dss_close_log_file();
int hec_dss_flush_log_file();

// File management
int hec_dss_open(const char* filename, dss_file** dss);
int hec_dss_close(dss_file* dss);
int hec_dss_getVersion(dss_file* dss);
int hec_dss_getFileVersion(const char* filename);
int hec_dss_set_value(const char* name, const int value);
int hec_dss_set_string(const char* name, const char* value);

// Catalog
int hec_dss_record_count(dss_file* dss);
int hec_dss_catalog(dss_file* dss, char* pathBuffer, int* recordTypes,
                    const char* pathFilter, const int count,
                    const int pathBufferItemSize);
int hec_dss_dataType(dss_file* dss, const char* pathname);
int hec_dss_recordType(dss_file* dss, const char* pathname);

// Time series
int hec_dss_tsGetDateTimeRange(dss_file* dss, const char* pathname,
    const int boolFullSet,
    int* firstValidJulian, int* firstSeconds,
    int* lastValidJulian, int* lastSeconds);

int hec_dss_numberPeriods(const int intervalSeconds,
    const int julianStart, const int startSeconds,
    const int julianEnd, const int endSeconds);

int hec_dss_tsGetSizes(dss_file* dss, const char* pathname,
    const char* startDate, const char* startTime,
    const char* endDate, const char* endTime,
    int* numberValues, int* qualityElementSize);

int hec_dss_tsRetrieveInfo(dss_file* dss, const char* pathname,
    char* units, const int unitsLength,
    char* type, const int typeLength);

int hec_dss_tsRetrieve(dss_file* dss, const char* pathname,
    const char* startDate, const char* startTime,
    const char* endDate, const char* endTime,
    int* timeArray, double* valueArray, const int arraySize,
    int* numberValuesRead, int* quality, const int qualityWidth,
    int* julianBaseDate, int* timeGranularitySeconds,
    char* units, const int unitsLength,
    char* type, const int typeLength,
    char* timeZoneName, const int timeZoneNameLength);

int hec_dss_tsStoreRegular(dss_file* dss, const char* pathname,
    const char* startDate, const char* startTime,
    double* valueArray, const int valueArraySize,
    int* qualityArray, const int qualityArraySize,
    const int saveAsFloat,
    const char* units, const char* type, const char* timeZoneName,
    int storageFlag);

int hec_dss_tsStoreIregular(dss_file* dss, const char* pathname,
    const char* startDateBase,
    int* times, const int timeGranularitySeconds,
    double* valueArray, const int valueArraySize,
    int* qualityArray, const int qualityArraySize,
    const int saveAsFloat,
    const char* units, const char* type, const char* timeZoneName,
    int storageFlag);

// Location
int hec_dss_locationRetrieve(dss_file* dss, const char* fullPath,
    double* x, double* y, double* z,
    int* coordinateSystem, int* coordinateID,
    int* horizontalUnits, int* horizontalDatum,
    int* verticalUnits, int* verticalDatum,
    char* timeZoneName, const int timeZoneNameLength,
    char* supplemental, const int supplementalLength);

int hec_dss_locationStore(dss_file* dss, const char* fullPath,
    const double x, const double y, const double z,
    const int coordinateSystem, const int coordinateID,
    const int horizontalUnits, const int horizontalDatum,
    const int verticalUnits, const int verticalDatum,
    const char* timeZoneName,
    const char* supplemental,
    const int replace);

// Paired data
int hec_dss_pdRetrieveInfo(dss_file* dss, const char* pathname,
    int* numberOrdinates, int* numberCurves,
    char* unitsIndependent, const int unitsIndependentLength,
    char* unitsDependent, const int unitsDependentLength,
    char* typeIndependent, const int typeIndependentLength,
    char* typeDependent, const int typeDependentLength,
    int* labelsLength);

int hec_dss_pdRetrieve(dss_file* dss, const char* pathname,
    double* doubleOrdinates, const int doubleOrdinatesLength,
    double* doubleValues, const int doubleValuesLength,
    int* numberOrdinates, int* numberCurves,
    char* unitsIndependent, const int unitsIndependentLength,
    char* typeIndependent, const int typeIndependentLength,
    char* unitsDependent, const int unitsDependentLength,
    char* typeDependent, const int typeDependentLength,
    char* labels, const int labelsLength,
    char* timeZoneName, const int timeZoneNameLength);

int hec_dss_pdStore(dss_file* dss, const char* pathname,
    double* doubleOrdinates, const int doubleOrdinatesLength,
    double* doubleValues, const int doubleValuesLength,
    const int numberOrdinates, const int numberCurves,
    const char* unitsIndependent,
    const char* typeIndependent,
    const char* unitsDependent,
    const char* typeDependent,
    const char* labels, const int labelsLength,
    const char* timeZoneName);

// Grid / Spatial
int hec_dss_gridRetrieve(dss_file* dss, const char* pathname,
    int boolRetrieveData,
    int* type, int* dataType,
    int* lowerLeftCellX, int* lowerLeftCellY,
    int* numberOfCellsX, int* numberOfCellsY,
    int* numberOfRanges, int* srsDefinitionType,
    int* timeZoneRawOffset, int* isInterval,
    int* isTimeStamped,
    char* dataUnits, const int dataUnitsLength,
    char* dataSource, const int dataSourceLength,
    char* srsName, const int srsNameLength,
    char* srsDefinition, const int srsDefinitionLength,
    char* timeZoneID, const int timeZoneIDLength,
    float* cellSize, float* xCoordOfGridCellZero,
    float* yCoordOfGridCellZero, float* nullValue,
    float* maxDataValue, float* minDataValue,
    float* meanDataValue,
    float* rangeLimitTable, const int rangeTablesLength,
    int* numberEqualOrExceedingRangeLimit,
    float* data, const int dataLength);

int hec_dss_gridStore(dss_file* dss, const char* pathname,
    const int gridType, const int dataType,
    const int lowerLeftCellX, const int lowerLeftCellY,
    const int numberOfCellsX, const int numberOfCellsY,
    const int numberOfRanges, const int srsDefinitionType,
    const int timeZoneRawOffset, int isInterval,
    const int isTimeStamped,
    const int compressionSize,
    const char* dataUnits,
    const char* dataSource,
    const char* srsName,
    const char* srsDefinition,
    const char* timeZoneID,
    const float cellSize, const float xCoordOfGridCellZero,
    const float yCoordOfGridCellZero, const float nullValue,
    const float maxDataValue, const float minDataValue,
    const float meanDataValue,
    float* rangeLimitTable,
    int* numberEqualOrExceedingRangeLimit,
    float* data);

// Date utilities
int hec_dss_dateToYearMonthDay(const char* date, int* year, int* month, int* day);
int hec_dss_dateToJulian(const char* date);
void hec_dss_julianToYearMonthDay(const int julian, int* year, int* month, int* day);

// Delete and squeeze
int hec_dss_delete(dss_file* dss, const char* pathname);
int hec_dss_squeeze(const char* pathname);

// Array
int hec_dss_arrayStore(dss_file* dss, const char* pathname,
    int* intValues, const int intValuesLength,
    float* floatValues, const int floatValuesLength,
    double* doubleValues, const int doubleValuesLength);

int hec_dss_arrayRetrieveInfo(dss_file* dss, const char* pathname,
    int* intValuesRead, int* floatValuesRead, int* doubleValuesRead);

int hec_dss_arrayRetrieve(dss_file* dss, const char* pathname,
    int* intValues, const int intValuesLength,
    float* floatValues, const int floatValuesLength,
    double* doubleValues, const int doubleValuesLength);

// Text
int hec_dss_textStore(dss_file* dss, const char* pathname,
    const char* text, int length);
int hec_dss_textRetrieve(dss_file* dss, const char* pathname,
    char* buffer, const int bufferLength);
"""

ffi = cffi.FFI()
ffi.cdef(_CDEF)

_lib = None


def _find_library() -> str:
    """Locate the hecdss shared library.

    Search order:
    1. HECDSS_LIBRARY environment variable (explicit path)
    2. Next to this Python file
    3. Common build output locations relative to the repo
    4. System library paths
    """
    system = platform.system()

    if system == "Windows":
        lib_names = ["hecdss.dll"]
    elif system == "Darwin":
        lib_names = ["libhecdss.dylib"]
    else:
        lib_names = ["libhecdss.so"]

    # 1. Environment variable
    env_path = os.environ.get("HECDSS_LIBRARY")
    if env_path and os.path.isfile(env_path):
        return env_path

    # 2. Bundled lib/ directory (for wheel distributions)
    this_dir = Path(__file__).parent
    for name in lib_names:
        candidate = this_dir / "lib" / name
        if candidate.is_file():
            return str(candidate)

    # 3. Next to this file
    for name in lib_names:
        candidate = this_dir / name
        if candidate.is_file():
            return str(candidate)

    # 4. Common build output locations (relative to repo root or hec-dss repo)
    repo_root = this_dir.parent.parent  # src/hecdss -> repo root
    search_dirs = [
        repo_root / "build",
        repo_root / "build" / "Release",
        repo_root / "build" / "Debug",
    ]
    for search_dir in search_dirs:
        for name in lib_names:
            candidate = search_dir / name
            if candidate.is_file():
                return str(candidate)

    # 5. Let cffi/OS try to find it on the system path
    return lib_names[0]


def get_library():
    """Get the loaded hecdss shared library (singleton).

    Returns:
        The cffi library object with all hecdss functions.

    Raises:
        OSError: If the shared library cannot be found or loaded.
    """
    global _lib
    if _lib is None:
        lib_path = _find_library()
        try:
            _lib = ffi.dlopen(lib_path)
        except OSError as e:
            raise OSError(
                f"Cannot load hecdss shared library: {e}\n"
                f"Searched for: {lib_path}\n"
                f"Set HECDSS_LIBRARY environment variable to the full path of the "
                f"hecdss shared library (hecdss.dll / libhecdss.so / libhecdss.dylib)."
            ) from e
    return _lib


def encode_string(s: str) -> bytes:
    """Encode a Python string for passing to C functions."""
    if s is None:
        return ffi.NULL
    return s.encode("utf-8")


def decode_buffer(buf, max_len: int = -1) -> str:
    """Decode a C char buffer to a Python string, stripping nulls and trailing spaces."""
    if buf == ffi.NULL:
        return ""
    s = ffi.string(buf, max_len).decode("utf-8", errors="replace") if max_len > 0 else ffi.string(buf).decode("utf-8", errors="replace")
    return s.rstrip("\x00").rstrip()


def new_string_buffer(size: int = 256):
    """Allocate a new char buffer for receiving string output from C."""
    return ffi.new(f"char[{size}]")


def new_int():
    """Allocate a new int pointer for receiving int output from C."""
    return ffi.new("int*")


def new_double():
    """Allocate a new double pointer for receiving double output from C."""
    return ffi.new("double*")


def new_float():
    """Allocate a new float pointer for receiving float output from C."""
    return ffi.new("float*")
