from flask import Flask, render_template, request, jsonify
import numpy as np
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend
import matplotlib.pyplot as plt
from io import BytesIO
import base64
import os

from modulation import ASK, FSK, PSK
from demodulation import ASKDemodulator, FSKDemodulator, PSKDemodulator
from channel import AWGNChannel
from ber import BERCalculator

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Store results for display
results_storage = {}


@app.route('/')
def index():
    """Render homepage"""
    return render_template('index.html')


@app.route('/api/simulate', methods=['POST'])
def simulate():
    """Run simulation and return results"""
    try:
        # Get parameters from request
        data = request.json
        
        num_bits = int(data.get('num_bits', 100))
        bit_rate = int(data.get('bit_rate', 1000))
        carrier_freq = int(data.get('carrier_freq', 10000))
        sampling_rate = int(data.get('sampling_rate', 100000))
        snr_db = float(data.get('snr_db', 10))
        freq_shift = int(data.get('freq_shift', 5000))
        modulation_type = data.get('modulation_type', 'all')
        
        # Validate inputs
        if num_bits < 10 or num_bits > 10000:
            return jsonify({'error': 'Number of bits must be between 10 and 10000'}), 400
        if bit_rate < 100 or bit_rate > 100000:
            return jsonify({'error': 'Bit rate must be between 100 and 100000'}), 400
        if carrier_freq < 1000 or carrier_freq > 100000:
            return jsonify({'error': 'Carrier frequency must be between 1000 and 100000'}), 400
        if sampling_rate < carrier_freq * 2:
            return jsonify({'error': 'Sampling rate must be at least 2x carrier frequency'}), 400
        
        # Generate random bits
        bits = np.random.randint(0, 2, num_bits)
        
        # Initialize results dictionary
        results = {
            'configuration': {
                'num_bits': num_bits,
                'bit_rate': bit_rate,
                'carrier_freq': carrier_freq,
                'sampling_rate': sampling_rate,
                'snr_db': snr_db,
                'freq_shift': freq_shift
            },
            'simulations': {}
        }
        
        # Run simulations based on selection
        modulation_types = ['ASK', 'FSK', 'PSK'] if modulation_type == 'all' else [modulation_type]
        
        for mod_type in modulation_types:
            if mod_type == 'ASK':
                modulator = ASK(bit_rate=bit_rate, carrier_freq=carrier_freq, sampling_rate=sampling_rate)
                demodulator = ASKDemodulator(bit_rate=bit_rate, carrier_freq=carrier_freq, sampling_rate=sampling_rate)
            elif mod_type == 'FSK':
                modulator = FSK(bit_rate=bit_rate, carrier_freq=carrier_freq, sampling_rate=sampling_rate, freq_shift=freq_shift)
                demodulator = FSKDemodulator(bit_rate=bit_rate, carrier_freq=carrier_freq, sampling_rate=sampling_rate, freq_shift=freq_shift)
            else:  # PSK
                modulator = PSK(bit_rate=bit_rate, carrier_freq=carrier_freq, sampling_rate=sampling_rate)
                demodulator = PSKDemodulator(bit_rate=bit_rate, carrier_freq=carrier_freq, sampling_rate=sampling_rate)
            
            # Modulate
            modulated_signal, time = modulator.modulate(bits)
            
            # Add noise
            noisy_signal = AWGNChannel.add_noise(modulated_signal, snr_db)
            
            # Demodulate
            received_bits = demodulator.demodulate(noisy_signal, time)
            
            # Calculate BER
            ber, errors = BERCalculator.calculate_ber(bits, received_bits)
            
            # Store results
            results['simulations'][mod_type] = {
                'ber': float(ber),
                'errors': int(errors),
                'error_percentage': float(ber * 100),
                'modulated': modulated_signal.tolist()[:5000],  # Limit for JSON
                'noisy': noisy_signal.tolist()[:5000],
                'received_bits': received_bits.tolist()
            }
        
        # Store results globally for plot generation
        results_storage['latest'] = {
            'bits': bits,
            'results': results,
            'time': time.tolist()[:5000]
        }
        
        return jsonify(results), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/plot', methods=['POST'])
def generate_plot():
    """Generate and return plot as base64 image"""
    try:
        data = request.json
        modulation_type = data.get('modulation_type', 'all')
        
        if 'latest' not in results_storage:
            return jsonify({'error': 'No simulation results available'}), 400
        
        stored_data = results_storage['latest']
        bits = stored_data['bits']
        results = stored_data['results']
        
        # Create plot
        fig, axes = plt.subplots(3, 3, figsize=(15, 10))
        fig.suptitle('Digital Modulation Simulator: ASK, FSK, PSK', fontsize=16, fontweight='bold')
        
        modulation_types = ['ASK', 'FSK', 'PSK']
        time_array = np.array(stored_data['time'])
        
        for idx, mod_type in enumerate(modulation_types):
            if mod_type not in results['simulations']:
                continue
            
            sim = results['simulations'][mod_type]
            modulated = np.array(sim['modulated'])
            noisy = np.array(sim['noisy'])
            
            # Modulated signal
            ax = axes[idx, 0]
            ax.plot(time_array[:len(modulated)], modulated, 'b-', linewidth=0.7)
            ax.set_title(f'{mod_type} - Modulated Signal')
            ax.set_xlabel('Time (s)')
            ax.set_ylabel('Amplitude')
            ax.grid(True, alpha=0.3)
            
            # Noisy signal
            ax = axes[idx, 1]
            ax.plot(time_array[:len(noisy)], noisy, 'r-', linewidth=0.7)
            ax.set_title(f'{mod_type} - After AWGN')
            ax.set_xlabel('Time (s)')
            ax.set_ylabel('Amplitude')
            ax.grid(True, alpha=0.3)
            
            # Frequency spectrum
            ax = axes[idx, 2]
            freq = np.fft.fftfreq(len(modulated) * 2, 1/100000)[:len(modulated)]
            magnitude = np.abs(np.fft.fft(modulated, len(modulated) * 2)[:len(modulated)])
            ax.semilogy(freq/1000, magnitude, 'g-', linewidth=0.7)
            ax.set_title(f'{mod_type} - Frequency Spectrum')
            ax.set_xlabel('Frequency (kHz)')
            ax.set_ylabel('Magnitude')
            ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        # Convert plot to base64
        img_buffer = BytesIO()
        plt.savefig(img_buffer, format='png', dpi=100, bbox_inches='tight')
        img_buffer.seek(0)
        img_base64 = base64.b64encode(img_buffer.getvalue()).decode()
        plt.close()
        
        return jsonify({'plot': img_base64}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/compare-ber', methods=['POST'])
def compare_ber():
    """Get BER comparison for multiple SNR values"""
    try:
        data = request.json
        num_bits = int(data.get('num_bits', 100))
        bit_rate = int(data.get('bit_rate', 1000))
        carrier_freq = int(data.get('carrier_freq', 10000))
        sampling_rate = int(data.get('sampling_rate', 100000))
        freq_shift = int(data.get('freq_shift', 5000))
        
        # SNR range
        snr_values = np.arange(0, 11, 2)
        results = {'snr': [], 'ASK': [], 'FSK': [], 'PSK': []}
        
        for snr_db in snr_values:
            bits = np.random.randint(0, 2, num_bits)
            
            for mod_type in ['ASK', 'FSK', 'PSK']:
                if mod_type == 'ASK':
                    modulator = ASK(bit_rate=bit_rate, carrier_freq=carrier_freq, sampling_rate=sampling_rate)
                    demodulator = ASKDemodulator(bit_rate=bit_rate, carrier_freq=carrier_freq, sampling_rate=sampling_rate)
                elif mod_type == 'FSK':
                    modulator = FSK(bit_rate=bit_rate, carrier_freq=carrier_freq, sampling_rate=sampling_rate, freq_shift=freq_shift)
                    demodulator = FSKDemodulator(bit_rate=bit_rate, carrier_freq=carrier_freq, sampling_rate=sampling_rate, freq_shift=freq_shift)
                else:
                    modulator = PSK(bit_rate=bit_rate, carrier_freq=carrier_freq, sampling_rate=sampling_rate)
                    demodulator = PSKDemodulator(bit_rate=bit_rate, carrier_freq=carrier_freq, sampling_rate=sampling_rate)
                
                modulated_signal, time = modulator.modulate(bits)
                noisy_signal = AWGNChannel.add_noise(modulated_signal, snr_db)
                received_bits = demodulator.demodulate(noisy_signal, time)
                ber, _ = BERCalculator.calculate_ber(bits, received_bits)
                
                results[mod_type].append(float(ber))
            
            results['snr'].append(float(snr_db))
        
        return jsonify(results), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
