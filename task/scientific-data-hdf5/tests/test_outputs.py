import h5py
import numpy as np

def test_schema():
    with h5py.File("/app/output/data.h5", "r") as f:
        # Check metadata group exists
        assert "experiment/metadata" in f, "Metadata group missing"

        # Check attributes
        meta = f["experiment/metadata"]
        for attr in ["researcher_name", "experiment_id", "timestamp_start", "timestamp_end"]:
            assert attr in meta.attrs, f"Missing metadata attribute: {attr}"

        # Check temperature dataset
        assert "experiment/measurements/temperature/values" in f, "Temperature values missing"
        assert "experiment/measurements/temperature/timestamps" in f, "Temperature timestamps missing"

        # Check pressure dataset
        assert "experiment/measurements/pressure/values" in f, "Pressure values missing"
        assert "experiment/measurements/pressure/timestamps" in f, "Pressure timestamps missing"

        # Check force dataset
        assert "experiment/measurements/force/values" in f, "Force values missing"
        assert "experiment/measurements/force/timestamps" in f, "Force timestamps missing"

def test_values_tolerance():
    with h5py.File("/app/output/data.h5", "r") as f:
        temp_vals = f["experiment/measurements/temperature/values"][:]
        # Example expected values in Kelvin after drift correction
        expected_temp = np.array([296.15, 297.15, 298.15])  # 25C+273.15 etc, plus drift
        assert np.allclose(temp_vals, expected_temp, atol=1e-6), "Temperature values not within tolerance"
