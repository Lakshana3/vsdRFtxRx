# Direct-conversion RF transceiver — System-level design

During my IP Design Specialist internship at VLSI System Design (2021), I worked on the block-level specification of a direct-conversion wideband RF transceiver.

My work involved studying transmitter and receiver architectures, analyzing signal flow through RF and baseband stages, and calculating receiver gain and noise budgets.

## Technical focus

- Receiver architecture: LNA, quadrature mixers, TIA, low-pass filters and ADC.
- Transmitter architecture: DAC, reconstruction filters and quadrature upconversion.
- RF fundamentals: impedance matching, baluns, AGC and I/Q signal paths.
- Receiver noise and gain budgeting, including thermal noise, noise figure and sensitivity calculations.
- Digital baseband: FIR filtering, interpolation and decimation.

The Analog Devices AD9361 served as a reference architecture. The work is a system-level specification and analytical study, not a transistor-level implementation or measured RF transceiver.

## Architecture
A zero-IF transceiver changes between RF and complex I/Q baseband in one conversion stage. DC offset, LO leakage, flicker noise, even-order distortion and I/Q imbalance require calibration or careful circuit design. I/Q paths preserve complex modulation; frequency translation is not necessarily ideal in amplitude or phase.

TDD alternates transmit and receive time slots; FDD can transmit and receive simultaneously on separate frequencies with adequate isolation. Independent TX and RX RF synthesizers can provide different LO frequencies; same-direction channels may share a synthesizer. A separate baseband clock PLL sets converter/filter sample rates.

![Transceiver overview](images/image2.png)

## Digital interface and gain control

The reference device supports parallel CMOS and LVDS interfaces. Select the mode based on supported pin mapping, data rate, board signal integrity, timing and voltage levels, not solely on converter drive strength. I/Q data are 12-bit signed samples; a six-pair DDR interface can transfer a 12-bit word across two edges in the appropriate LVDS mode. Check the device-specific timing and framing configuration.

Receiver AGC chooses a gain index to keep the ADC/baseband level within a useful range while avoiding clipping and preserving sensitivity. It does not independently set every block to maximum gain, and TX power/attenuation control is separate from RX AGC.

## Direct-conversion transmitter

Desired performance: **low EVM** (small error relative to the ideal constellation), low noise, good spectral purity and adequate output power.

- Digital I/Q → programmable FIR (up to 128 taps and optional interpolation) → interpolation filters → 12-bit I/Q DACs.
- Analog reconstruction LPFs suppress sampling images; quadrature upconversion translates complex baseband to RF.
- Programmable TX attenuation adjusts output power; attenuation is not inherently an SNR improvement or impedance-matching mechanism.
- An external PA may be required to reach the desired transmitted power. Linearity, output matching, thermal limits and spectral masks must be considered.

## Direct-conversion receiver

![Receiver diagram](images/image1.jpg)

- Differential RF input ports and input selection MUX support multiple RF sources/diversity.
- LNA supplies low-noise gain; noise figure, gain, linearity and input match are important.
- Quadrature LO and mixers downconvert RF to I and Q near DC. Conversion gain, I/Q mismatch, LO leakage and mixer nonlinearities must be characterized.
- TIA converts mixer current to voltage and provides baseband filtering; bandwidth can reduce out-of-band blockers after downconversion, but cannot undo earlier-stage compression/intermodulation.
- Programmable analog low-pass filters limit out-of-band signals and aliasing; I/Q sigma-delta ADCs digitize the paths.
- Digital half-band decimation filters and programmable FIR select the output rate, channel response and equalization. Decimation reduces sample rate; the filter must suppress aliasing before downsampling.
- Digital gain scales samples, not analog input power. It does not recover SNR lost before the ADC.

![Receiver characterization diagram](images/image3.jpg)

## Impedance matching

A balun converts an unbalanced RF feed to balanced differential excitation if needed. Select a balun and matching network for the actual complex differential impedance, operating band, insertion loss and balance. Input impedance is frequency dependent; multiple input paths may require band-specific networks. Verify S-parameters, return loss, insertion loss and noise figure with the chosen reference impedance.

The [original annotated receiver gain diagram](images/image6.jpg) is retained for historical reference. The corrected stage-by-stage diagram appears below.

## Receiver budget (analytical example, not a measurement)

Assumptions: center frequency 2.4 GHz, equivalent noise bandwidth 20 MHz, T = 290 K, receiver NF = 3 dB. These are illustrative inputs, not a verified LTE band configuration or measured AD9361 performance.

Boltzmann constant k = 1.380649 × 10⁻²³ J/K. At 290 K, kT ≈ −173.975 dBm/Hz.

| Quantity | Calculation | Result |
|---|---|---:|
| Thermal noise over 20 MHz | 10 log10(kTB / 1 mW) | −100.965 dBm |
| Input-referred receiver noise | thermal noise + NF | −97.965 dBm |
| Example sensitivity, assumed required SNR 10 dB | input-referred noise + SNR | −87.965 dBm |

The −98 dBm figure corresponds to an input SNR of 0 dB, not guaranteed receiver sensitivity. Actual required SNR depends on modulation, coding, BER/BLER target, demodulator and implementation loss. Use equivalent noise bandwidth, not necessarily nominal channel width.

The [original noise equation image](images/image7.png) gives input-referred noise only; required demodulation SNR must be added for sensitivity.

### Illustrative gain budget from workshop notes

![Corrected stage-by-stage receiver signal budget](images/receiver_gain_budget_corrected.svg)

The original annotations add gains arithmetically correctly (−98 → −77 → −52 → −52 → −28 dBm), but use input-referred noise as if it were a detectable signal and continue the dBm labels through digital filters. The corrected example uses a signal 10 dB above the receiver noise floor and stops analog-equivalent dBm at the ADC. The I/Q paths are represented jointly, not as independent copies of the same input RF power.

| Analog reference plane | Cumulative gain | Example signal | Input-noise equivalent |
|---|---:|---:|---:|
| RX input | 0 dB | −87.965 dBm | −97.965 dBm |
| LNA output | 21 dB | −66.965 dBm | −76.965 dBm |
| Mixer output | 46 dB | −41.965 dBm | −51.965 dBm |
| TIA output | 46 dB | −41.965 dBm | −51.965 dBm |
| LPF output / ADC input | 70 dB | −17.965 dBm | −27.965 dBm |

The noise column is an equivalent budget propagated from **total receiver NF**, not the actual physical noise measured at intermediate nodes; stage-specific noise figures and bandwidths are needed for that calculation.

| Stage | Gain (dB) |
|---|---:|
| LNA | 21 |
| Mixer | 25 |
| TIA | 0 |
| Analog LPF | 24 |
| **Total nominal analog gain** | **70** |
| Digital VGA | 0 |
| FIR (fixed +6 dB, programmable −6 dB) | 0 |

The original −28 dBm estimate is the approximate **analog-equivalent output** of the input-referred noise level plus the assumed compatible 70 dB gain. It is not power at a CMOS/LVDS digital port. A real voltage/current conversion chain needs impedance and reference-plane definitions; ADC output is described in codes or dBFS given its full-scale range. These individual gain settings are illustrative notes, not a validated device gain-table configuration. ADC headroom, compression, blockers, quantization noise and Friis cascade noise figure must be checked. High first-stage gain can suppress later-stage noise but may overdrive later blocks.

Recalculate the example using `python3 receiver_budget.py --self-test` (standard library only).

## Verification still required

- Establish operating bands, channel bandwidths, modulation, duplex mode, sensitivity/BER/BLER, gain, NF, IIP2/IIP3, compression, LO phase noise and TX EVM/ACLR requirements.
- Define per-block gain, NF, linearity, reference impedance and headroom, then calculate cascaded NF and blocker/compression budgets.
- Validate converter sample rates, digital filter response and interface timing.
- Simulate and/or measure RF performance; no measured specifications are claimed here.

## References
- [Analog Devices AD9361 datasheet](https://www.analog.com/media/en/technical-documentation/data-sheets/ad9361.pdf)
- [AD9361 system reference overview](https://wiki.analog.com/resources/eval/user-guides/ad9361)
- [Analog Devices: Improving Receiver Sensitivity with External LNA](https://www.analog.com/en/resources/technical-articles/2022/07/16/08/01/improving-receiver-sensitivity-with-external-lna.html)

## Acknowledgment
Kunal Ghosh, VSD Corp. Pvt. Ltd. — workshop guidance. Original diagrams and workshop notes retained in repository history; analytical corrections added December 2026.
