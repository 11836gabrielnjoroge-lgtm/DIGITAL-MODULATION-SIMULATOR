# 🚀 QUICK START GUIDE

## Project Summary
Your Digital Modulation Simulator is complete with **TWO interfaces**:
1. ✅ **Web Application** (Interactive GUI)
2. ✅ **Command-Line Interface** (Batch Processing)

---

## 🌐 WEB APPLICATION (RECOMMENDED)

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Start the Server

**On Linux/Mac:**
```bash
chmod +x run.sh
./run.sh
```

**On Windows:**
```bash
python app.py
```

**Or directly anywhere:**
```bash
python app.py
```

### Step 3: Open in Browser
Visit: **http://localhost:5000**

### Features Available
- 🎛️ Interactive parameter configuration
- ▶️ One-click simulation execution
- 📊 Real-time signal visualization
- 📈 BER vs SNR comparison curves
- 📋 Detailed performance metrics

---

## 💻 COMMAND-LINE INTERFACE

### Running Quick Demo
```bash
python main.py
```

**Output:**
- Console reports with BER metrics for ASK, FSK, PSK
- Signal plots saved as `modulation_comparison.png`

### Using as Python Module
```python
import numpy as np
from modulation import ASK, FSK, PSK
from channel import AWGNChannel
from demodulation import ASKDemodulator, FSKDemodulator, PSKDemodulator
from ber import BERCalculator

# Generate bits
bits = np.random.randint(0, 2, 100)

# Create modulator
modulator = PSK(bit_rate=1000, carrier_freq=10000, sampling_rate=100000)
modulated, time = modulator.modulate(bits)

# Add noise
noisy = AWGNChannel.add_noise(modulated, snr_db=10)

# Demodulate
demodulator = PSKDemodulator(bit_rate=1000, carrier_freq=10000, sampling_rate=100000)
received = demodulator.demodulate(noisy, time)

# Calculate BER
ber, errors = BERCalculator.calculate_ber(bits, received)
print(f"BER: {ber:.6f}")
```

---

## 📁 Project Files

| File | Purpose |
|------|---------|
| `modulation.py` | ASK, FSK, PSK modulation |
| `demodulation.py` | Signal demodulation algorithms |
| `channel.py` | AWGN channel simulator |
| `ber.py` | Bit Error Rate calculation |
| `main.py` | CLI demo script |
| `app.py` | Flask web server |
| `requirements.txt` | Python dependencies |
| `templates/index.html` | Web UI |
| `static/style.css` | Web styling |
| `static/script.js` | Web interactivity |
| `run.sh` | Start script |

---

## 🧪 Testing

### Test CLI
```bash
python main.py
```

### Test Web API
```bash
# Run simulation
curl -X POST http://localhost:5000/api/simulate \
  -H "Content-Type: application/json" \
  -d '{
    "num_bits": 100,
    "bit_rate": 1000,
    "carrier_freq": 10000,
    "sampling_rate": 100000,
    "snr_db": 10,
    "freq_shift": 5000,
    "modulation_type": "all"
  }'
```

---

## ⚙️ Parameters Explained

| Parameter | Typical Value | Notes |
|-----------|---------------|-------|
| Number of Bits | 100-1000 | More bits = more accurate BER |
| Bit Rate | 1000-10000 bps | Data transmission speed |
| Carrier Frequency | 10000 Hz | Center frequency of modulation |
| Sampling Rate | 100000 Hz | Must be ≥ 2× Carrier Freq |
| SNR | 0-20 dB | Higher = less noise |
| FSK Freq Shift | 5000 Hz | Frequency difference for bit 1 |

---

## 📊 Expected Results

At **SNR = 10 dB** with **100 bits**:

| Scheme | Typical BER | Performance |
|--------|-------------|------------|
| ASK | 0.0-0.1 | Fair |
| FSK | 0.0-0.05 | Good |
| PSK | 0.0-0.01 | Excellent |

---

## 🐛 Troubleshooting

**Web server won't start?**
```bash
# Check if port is busy
lsof -i :5000
# Kill process if needed
kill -9 <PID>
```

**Import errors?**
```bash
pip install --upgrade numpy scipy matplotlib Flask Pillow
```

**Slow performance?**
- Reduce number of bits
- Run locally instead of remote

---

## 📚 Documentation

For detailed documentation, see **README.md**

---

## ✨ Features Implemented

✅ ASK Modulation (Envelope Detection)  
✅ FSK Modulation (Frequency Shift)  
✅ PSK Modulation (Phase Shift)  
✅ AWGN Channel Model  
✅ Demodulation Algorithms  
✅ BER Calculation  
✅ Signal Visualization  
✅ Web Application UI  
✅ RESTful API  
✅ BER vs SNR Analysis  

---

**Ready to submit! 🎉**
