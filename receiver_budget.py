"""Illustrative receiver noise/sensitivity budget; no hardware measurement."""
import argparse
import math

K = 1.380649e-23

def budget(temperature=290.0, bandwidth=20e6, nf_db=3.0, snr_db=10.0, analog_gain_db=70.0):
    vals = (temperature, bandwidth, nf_db, snr_db, analog_gain_db)
    if not all(math.isfinite(x) for x in vals) or temperature <= 0 or bandwidth <= 0:
        raise ValueError("Finite inputs and positive temperature/bandwidth required")
    density = 10 * math.log10(K * temperature / 1e-3)
    noise = density + 10 * math.log10(bandwidth)
    input_noise = noise + nf_db
    return {"thermal_density_dbm_per_hz": density, "thermal_noise_dbm": noise,
            "receiver_input_noise_dbm": input_noise,
            "sensitivity_dbm": input_noise + snr_db,
            "analog_equivalent_noise_dbm": input_noise + analog_gain_db}

def self_test():
    b = budget()
    assert math.isclose(b["thermal_density_dbm_per_hz"], -173.975, abs_tol=.002)
    assert math.isclose(b["receiver_input_noise_dbm"], -97.965, abs_tol=.002)
    assert math.isclose(b["sensitivity_dbm"], -87.965, abs_tol=.002)
    assert math.isclose(b["analog_equivalent_noise_dbm"], -27.965, abs_tol=.002)
    assert math.isclose(budget(bandwidth=40e6)["receiver_input_noise_dbm"] - b["receiver_input_noise_dbm"], 10 * math.log10(2))
    assert math.isclose(budget(snr_db=0)["sensitivity_dbm"], b["receiver_input_noise_dbm"])
    try:
        budget(bandwidth=0)
    except ValueError:
        pass
    else:
        raise AssertionError("Invalid bandwidth accepted")
    print("PASS: receiver budget checks")

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--temperature", type=float, default=290)
    p.add_argument("--bandwidth", type=float, default=20e6)
    p.add_argument("--nf", type=float, default=3)
    p.add_argument("--snr", type=float, default=10)
    p.add_argument("--analog-gain", type=float, default=70)
    p.add_argument("--self-test", action="store_true")
    a = p.parse_args()
    if a.self_test:
        self_test()
    for name, value in budget(a.temperature, a.bandwidth, a.nf, a.snr, a.analog_gain).items():
        print(f"{name}: {value:.3f}")
