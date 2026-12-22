from quitop.config import load_labels
from quitop.model import History, bar, level_style
from quitop.sensors import classify, parse_sensors

SAMPLE = {
    "coretemp-isa-0000": {
        "Adapter": "ISA adapter",
        "Package id 0": {"temp1_input": 43.0, "temp1_max": 86.0, "temp1_crit": 100.0},
    },
    "nvme-pci-0800": {
        "Adapter": "PCI adapter",
        "Sensor 2": {"temp3_input": 70.8, "temp3_max": 65261.8},
    },
    "gigabyte_wmi-virtual-0": {
        "Adapter": "Virtual device",
        "temp5": {"temp5_input": 36.0},
    },
}


def test_classify():
    assert classify("coretemp-isa-0000") == "CPU"
    assert classify("nvme-pci-0800") == "Armazenamento"
    assert classify("iwlwifi_1-virtual-0") == "Rede"
    assert classify("gigabyte_wmi-virtual-0") == "Placa-mae"


def test_parse_limits_and_bogus_values():
    g = parse_sensors(SAMPLE)
    cpu = g["CPU"][0]
    assert cpu.value == 43.0 and cpu.limit == "86/100"
    nvme = g["Armazenamento"][0]
    assert nvme.limit == "-"  # 65261.8 e descartado


def test_labels_applied():
    g = parse_sensors(SAMPLE, {"gigabyte_wmi temp5": ("VRM", True)})
    r = g["Placa-mae"][0]
    assert r.label == "VRM" and r.highlight


def test_load_labels(tmp_path):
    f = tmp_path / "l.toml"
    f.write_text('[labels]\n"a b" = "X"\n"c d" = { name = "Y", highlight = true }\n')
    assert load_labels(f) == {"a b": ("X", False), "c d": ("Y", True)}
    assert load_labels(tmp_path / "nao-existe.toml") == {}


def test_history_spark_and_scale():
    h = History(size=3)
    for v in (10, 20, 30, 40):
        h.push("k", v)
    assert len(h.spark("k")) == 3
    assert len(h.spark("k", (0, 100))) == 3
    assert h.spark("vazio") == ""


def test_level_and_bar():
    assert level_style(10, 60, 85) == "green"
    assert level_style(70, 60, 85) == "yellow"
    assert level_style(90, 60, 85) == "bold red"
    assert bar(50, 100, 10) == "█████░░░░░"
