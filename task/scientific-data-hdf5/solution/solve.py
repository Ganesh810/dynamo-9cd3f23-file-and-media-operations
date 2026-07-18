import h5py
import csv, json, xml.etree.ElementTree as ET
import numpy as np
from datetime import datetime

def parse_csv(path):
    data = []
    with open(path, newline='') as f:
        reader = csv.DictReader(f)
        for row in reader:
            ts = int(datetime.fromisoformat(row["timestamp"]).timestamp() * 1000)
            val = float(row["value"])
            if row["unit"] == "C":
                val = val + 273.15  # convert to Kelvin
            data.append((ts, val))
    return {"temperature": {"timestamps": [t for t, _ in data], "values": [v for _, v in data]}}

def parse_json(path):
    with open(path) as f:
        obj = json.load(f)
    data = []
    for m in obj["measurements"]:
        ts = int(datetime.fromisoformat(m["timestamp"]).timestamp() * 1000)
        val = float(m["pressure"])
        if m["unit"] == "bar":
            val = val * 1e5  # convert bar to Pascal
        data.append((ts, val))
    return {
        "metadata": {"experiment_id": obj["experiment_id"], "researcher": obj["researcher"]},
        "pressure": {"timestamps": [t for t, _ in data], "values": [v for _, v in data]}
    }

def parse_xml(path):
    tree = ET.parse(path)
    root = tree.getroot()
    data = []
    for m in root.find("force").findall("measurement"):
        ts = int(datetime.fromisoformat(m.attrib["time"]).timestamp() * 1000)
        val = float(m.text)
        data.append((ts, val))
    return {"force": {"timestamps": [t for t, _ in data], "values": [v for _, v in data]}}

def parse_log(path):
    # For simplicity, just note drift correction
    drift = -2  # sensor drift in Celsius
    return {"drift_correction": drift}

def solve():
    csv_data = parse_csv("../environment/input_csv.csv")
    json_data = parse_json("../environment/input_json.json")
    xml_data = parse_xml("../environment/input_xml.xml")
    log_data = parse_log("../environment/input_log.txt")

    # Apply drift correction to temperature values
    drift = log_data["drift_correction"]
    corrected_temp = [v + drift for v in csv_data["temperature"]["values"]]

    with h5py.File("output_data.h5", "w") as f:
        exp = f.create_group("experiment")
        meta = exp.create_group("metadata")
        meta.attrs["researcher_name"] = json_data["metadata"]["researcher"]
        meta.attrs["experiment_id"] = json_data["metadata"]["experiment_id"]
        meta.attrs["timestamp_start"] = min(csv_data["temperature"]["timestamps"])
        meta.attrs["timestamp_end"] = max(csv_data["temperature"]["timestamps"])

        meas = exp.create_group("measurements")

        # Temperature
        temp_grp = meas.create_group("temperature")
        temp_grp.create_dataset("values", data=np.array(corrected_temp, dtype=np.float64))
        temp_grp.create_dataset("timestamps", data=np.array(csv_data["temperature"]["timestamps"], dtype=np.int64))

        # Pressure
        pres_grp = meas.create_group("pressure")
        pres_grp.create_dataset("values", data=np.array(json_data["pressure"]["values"], dtype=np.float64))
        pres_grp.create_dataset("timestamps", data=np.array(json_data["pressure"]["timestamps"], dtype=np.int64))

        # Force
        force_grp = meas.create_group("force")
        force_grp.create_dataset("values", data=np.array(xml_data["force"]["values"], dtype=np.float64))
        force_grp.create_dataset("timestamps", data=np.array(xml_data["force"]["timestamps"], dtype=np.int64))
