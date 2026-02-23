# 🌊 Digital Modulation Simulator

A comprehensive Python-based simulator for digital modulation schemes including **ASK (Amplitude Shift Keying)**, **FSK (Frequency Shift Keying)**, and **PSK (Phase Shift Keying)** with both **Command-Line** and **Web Application** interfaces.

## 📋 Features

### Core Features
- **Three Modulation Schemes**: ASK, FSK, and BPSK (Binary Phase Shift Keying)
- **Channel Simulation**: AWGN (Additive White Gaussian Noise) with configurable SNR
- **Demodulation**: Sophisticated receiver signal processing and bit detection
- **Performance Metrics**: Bit Error Rate (BER) estimation and detailed reporting
- **Visualization**: Signal plots and frequency spectrum analysis
- **BER vs SNR Curves**: Compare modulation schemes across different noise levels

### User Interfaces
- **CLI Interface**: Command-line script for batch processing
- **Web Application**: Interactive Flask-based web UI with real-time results

## 📁 Project Structure

```
DIGITAL-MODULATION-SIMULATOR/
├── modulation.py           # ASK, FSK, PSK modulation classes
├── demodulation.py         # Demodulation algorithms
├── channel.py              # AWGN channel model
├── ber.py                  # Bit Error Rate calculation
├── main.py                 # CLI demonstration script
├── app.py                  # Flask web application server
├── run.sh                  # Startup script for web app
├── requirements.txt        # Python dependencies
├── templates/
│   └── index.html          # Web UI HTML template
├── static/
│   ├── style.css           # Web UI styling
│   └── script.js           # Web UI interactivity
└── README.md               # This file
```

## 🚀 Quick Start

### Option 1: Web Application (Recommended)

The easiest way to use the simulator is through the interactive web application.

#### Installation

```bash
# Clone/download the project
cd DIGITAL-MODULATION-SIMULATOR

# Install dependencies
pip install -r requirements.txt
```

#### Running the Web App

**Method 1 - Using startup script (Linux/Mac):**
```bash
chmod +x run.sh
./run.sh
```

**Method 2 - Direct Python:**
```bash
python app.py
```

**Method 3 - Using Windows Batch:**
```batch
# Create a run.bat file on Windows
python app.py
```

Then open your browser to: **http://localhost:5000**

### Option 2: Command-Line Interface

For batch processing and automation:

```bash
pip install -r requirements.txt
python main.py
```

This runs a complete simulation with default parameters and generates:
- Console output with BER reports
- `modulation_comparison.png` plot file

## 🎮 Web Application Usage

### Configuration Parameters

The web interface allows you to customize:

| Parameter | Range | Default | Description |
|-----------|-------|---------|-------------|
| **Number of Bits** | 10-10,000 | 100 | Number of bits to simulate |
| **Bit Rate** | 100-100,000 bps | 1,000 | Bits per second |
| **Carrier Frequency** | 1,000-100,000 Hz | 10,000 | Carrier frequency in Hz |
| **Sampling Rate** | 2,000-1,000,000 Hz | 100,000 | Must be ≥ 2× Carrier Freq |
| **SNR** | 0-30 dB | 10 | Signal-to-Noise Ratio |
| **FSK Freq Shift** | 1,000-50,000 Hz | 5,000 | Frequency shift for FSK |
| **Modulation Type** | ASK/FSK/PSK/All | All | Schemes to simulate |

### Features

1. **Run Simulation** - Execute simulation with current parameters
2. **Compare SNR BER** - Generate BER vs SNR curves across 0-10 dB
3. **Reset** - Clear all inputs and results
4. **Signal Plots** - Visual comparison of modulated signals and spectra
5. **BER Analysis** - Detailed bit error rate metrics

## 📚 Command-Line Usage

### Basic Example

```python
from modulation import PSK
from channel import AWGNChannel
from demodulation import PSKDemodulator
from ber import BERCalculator
import numpy as np

# Create modulator
modulator = PSK(bit_rate=1000, carrier_freq=10000, sampling_rate=100000)

# Generate bits
bits = np.array([1, 0, 1, 1, 0, 1, 0, 0])

# Modulate
modulated_signal, time = modulator.modulate(bits)

# Add noise (10 dB SNR)
noisy_signal = AWGNChannel.add_noise(modulated_signal, snr_db=10)

# Demodulate
demodulator = PSKDemodulator(bit_rate=1000, carrier_freq=10000, sampling_rate=100000)
received_bits = demodulator.demodulate(noisy_signal, time)

# Calculate BER
ber, errors = BERCalculator.calculate_ber(bits, received_bits)
print(f"BER: {ber:.6f}, Errors: {errors}")
```

### Modulation Schemes

#### 1. ASK (Amplitude Shift Keying)
```python
from modulation import ASK

modulator = ASK(bit_rate=1000, carrier_freq=10000, sampling_rate=100000)
modulated_signal, time = modulator.modulate(bits)
```

**Characteristics:**
- Amplitude varies with bit value (0 → 0, 1 → A)
- Simple implementation
- Susceptible to amplitude variations
- Lower bandwidth requirement

#### 2. FSK (Frequency Shift Keying)
```python
from modulation import FSK

modulator = FSK(
    bit_rate=1000, 
    carrier_freq=10000, 
    sampling_rate=100000,
    freq_shift=5000
)
modulated_signal, time = modulator.modulate(bits)
```

**Characteristics:**
- Frequency varies with bit value (0 → f₀, 1 → f₀ + Δf)
- Robust to amplitude variations
- Requires wider bandwidth
- Good noise immunity

#### 3. PSK (Phase Shift Keying / BPSK)
```python
from modulation import PSK

modulator = PSK(bit_rate=1000, carrier_freq=10000, sampling_rate=100000)
modulated_signal, time = modulator.modulate(bits)
```

**Characteristics:**
- Phase varies with bit value (0 → 0°, 1 → 180°)
- Best noise immunity
- Requires phase synchronization
- Highest spectral efficiency

## 🔬 Theory & Implementation

### Signal Processing Chain

```
Random Bits → Modulate → Add AWGN Noise → Demodulate → Detect Bits
                                ↓
                            SNR (dB)
```

### Demodulation Methods

| Scheme | Method | Detector |
|--------|--------|----------|
| **ASK** | Envelope Detection | Threshold comparator |
| **FSK** | Matched Filters | Correlation with both frequencies |
| **PSK** | Coherent Detection | IQ demodulation + integrate-and-dump |

### Bit Error Rate Formula

$$BER = \frac{\text{Number of Errors}}{\text{Total Number of Bits}}$$

### SNR Conversion

$$SNR_{dB} = 10 \log_{10}\left(\frac{P_{signal}}{P_{noise}}\right)$$

### Gaussian Noise Generation

The simulator uses NumPy's random normal distribution:
$$n(t) = \mathcal{N}(0, \sigma^2) \text{ where } \sigma^2 = \frac{P_{signal}}{10^{SNR_{dB}/10}}$$

## 📊 Performance Characteristics

### Typical BER Results (SNR = 10 dB)

For 100 bits with default parameters:
- **ASK**: 0.00-0.05 (varies with threshold)
- **FSK**: 0.00-0.02 (good performance)
- **PSK**: 0.00-0.01 (best performance)

**Note:** Actual BER depends on noise samples and threshold settings.

### SNR Requirements for BER < 10⁻³

Approximate SNR needed for practical communication:
- **ASK**: ~10-12 dB
- **FSK**: ~8-10 dB
- **PSK**: ~6-8 dB

## 🛠️ Requirements

### Python Packages
- **numpy** ≥ 1.20 - Numerical computing
- **scipy** ≥ 1.5 - Signal processing
- **matplotlib** ≥ 3.0 - Plotting and visualization
- **Flask** ≥ 2.0 - Web framework (for web app only)
- **Pillow** ≥ 8.0 - Image handling (for web app only)

### System Requirements
- Python 3.7 or higher
- 100 MB disk space
- 512 MB RAM (minimum)

## 📦 Installation

### Basic Installation
```bash
pip install -r requirements.txt
```

### Development Installation (with extra tools)
```bash
pip install -r requirements.txt
pip install jupyter ipython  # Optional: for interactive notebooks
```

## 🌐 Accessing the Web Application

Once the Flask server is running:

1. **Local Access**: Visit `http://localhost:5000` in your browser
2. **Remote Access**: If deployed to a server, use the server's IP/domain
3. **Mobile Access**: Use any device on the same network with the server's IP

### Supported Browsers
- Chrome/Chromium (recommended)
- Firefox
- Safari
- Edge
- Mobile browsers (iOS Safari, Chrome Mobile)

## 🔄 API Endpoints

The web application provides RESTful API endpoints:

### POST /api/simulate
Runs a modulation simulation with specified parameters.

**Request:**
```json
{
  "num_bits": 100,
  "bit_rate": 1000,
  "carrier_freq": 10000,
  "sampling_rate": 100000,
  "snr_db": 10,
  "freq_shift": 5000,
  "modulation_type": "all"
}
```

**Response:**
```json
{
  "configuration": {...},
  "simulations": {
    "ASK": {"ber": 0.0, "errors": 0, ...},
    "FSK": {"ber": 0.0, "errors": 0, ...},
    "PSK": {"ber": 0.0, "errors": 0, ...}
  }
}
```

### POST /api/plot
Generates signal comparison plots as base64-encoded PNG image.

### POST /api/compare-ber
Generates BER vs SNR comparison across SNR range 0-10 dB.

## 🚀 Advanced Usage

### Custom Simulations

Create a custom simulation script:

```python
import numpy as np
from modulation import PSK
from channel import AWGNChannel
from demodulation import PSKDemodulator
from ber import BERCalculator

# Run multiple simulations
ber_results = []
snr_values = np.arange(0, 15, 2)

for snr_db in snr_values:
    bits = np.random.randint(0, 2, 500)
    modulator = PSK(bit_rate=1000, carrier_freq=10000, sampling_rate=100000)
    demodulator = PSKDemodulator(bit_rate=1000, carrier_freq=10000, sampling_rate=100000)
    
    modulated, time = modulator.modulate(bits)
    noisy = AWGNChannel.add_noise(modulated, snr_db)
    received = demodulator.demodulate(noisy, time)
    
    ber, _ = BERCalculator.calculate_ber(bits, received)
    ber_results.append(ber)
    print(f"SNR: {snr_db} dB, BER: {ber:.6f}")
```

### Batch Processing

Process multiple configurations:

```bash
# Create process_batch.py
for snr in 0 5 10 15; do
    python -c "
import numpy as np
from modulation import PSK
from channel import AWGNChannel
from demodulation import PSKDemodulator
from ber import BERCalculator

# Run simulation for SNR=$snr dB
# ... process ...
"
done
```

## 📈 Future Enhancements

Planned features and improvements:

- [ ] QPSK (Quadrature Phase Shift Keying)
- [ ] 16-QAM (Quadrature Amplitude Modulation)
- [ ] M-ary modulation schemes
- [ ] Eye diagrams for signal quality
- [ ] Constellation diagrams
- [ ] Symbol timing recovery
- [ ] Frequency offset correction
- [ ] Channel equalization
- [ ] Fading channel models (Rayleigh, Rician)
- [ ] Real-time waveform display
- [ ] Signal export to CSV
- [ ] Statistical analysis tools

## 🐛 Troubleshooting

### Port Already in Use
```bash
# If port 5000 is busy, modify app.py:
# app.run(port=5001, ...)
# OR kill existing process:
kill -9 $(lsof -t -i:5000)
```

### Import Errors
```bash
# Reinstall dependencies
pip install --upgrade -r requirements.txt
```

### Plotting Issues on Linux
```bash
# Install tkinter for matplotlib
sudo apt-get install python3-tk
```

### Slow Simulations
- Reduce number of bits
- Increase sampling rate carefully (affects computation)
- Use fewer comparison points in BER curves

## 📝 License

This project is provided as-is for educational purposes.

## 👨‍🎓 Educational Context

This simulator demonstrates:
- Digital communication principles
- Modulation & demodulation techniques
- Signal processing fundamentals
- Noise and channel effects
- Error detection and analysis
- Web application development with Flask
- Real-time data visualization

## 📚 References

- Proakis, J. G., & Salehi, M. (2008). **Digital Communications** (5th ed.). McGraw-Hill.
- Haykin, S. S. (2008). **Digital Communications**. Wiley.
- Lathi, B. P., & Ding, Z. (2009). **Modern Digital and Analog Communication Systems** (4th ed.).
- Sklar, B. (2001). **Digital Communications: Fundamentals and Applications** (2nd ed.).

## 📧 Support

For issues, questions, or suggestions, please refer to the documentation or modify the code as needed.

---

**Last Updated**: February 2026  
**Version**: 1.0  
**Status**: Ready for Production
