import numpy as np
import matplotlib.pyplot as plt
from modulation import ASK, FSK, PSK
from demodulation import ASKDemodulator, FSKDemodulator, PSKDemodulator
from channel import AWGNChannel
from ber import BERCalculator


def demonstrate_modulation_scheme(modulation_type, modulator, demodulator, bits, snr_db):
    """
    Demonstrate a modulation scheme
    
    Args:
        modulation_type: Name of modulation scheme
        modulator: Modulator instance
        demodulator: Demodulator instance
        bits: Bit sequence
        snr_db: SNR in dB
    """
    print(f"\n{'='*60}")
    print(f"Testing {modulation_type} Modulation")
    print(f"{'='*60}")
    
    # Modulate
    modulated_signal, time = modulator.modulate(bits)
    
    # Add noise
    noisy_signal = AWGNChannel.add_noise(modulated_signal, snr_db)
    
    # Demodulate
    received_bits = demodulator.demodulate(noisy_signal, time)
    
    # Calculate BER
    ber, errors = BERCalculator.calculate_ber(bits, received_bits)
    BERCalculator.print_ber_report(modulation_type, snr_db, ber, errors, len(bits))
    
    return {
        'modulated': modulated_signal,
        'noisy': noisy_signal,
        'received_bits': received_bits,
        'ber': ber,
        'time': time
    }


def plot_signals(results_dict, bits, bit_rate=1000):
    """
    Plot modulated and noisy signals
    
    Args:
        results_dict: Dictionary with modulation results
        bits: Original bit sequence
        bit_rate: Bit rate in bps
    """
    fig, axes = plt.subplots(3, 3, figsize=(16, 12))
    fig.suptitle('Digital Modulation Simulator: ASK, FSK, PSK', fontsize=16, fontweight='bold')
    
    modulation_types = ['ASK', 'FSK', 'PSK']
    
    for idx, mod_type in enumerate(modulation_types):
        if mod_type not in results_dict:
            continue
        
        result = results_dict[mod_type]
        time = result['time']
        modulated = result['modulated']
        noisy = result['noisy']
        
        # Plot first few bits only for clarity
        samples_to_plot = 4000  # First few bits
        
        # Original signal
        ax = axes[idx, 0]
        ax.plot(time[:samples_to_plot], modulated[:samples_to_plot], 'b-', linewidth=0.5)
        ax.set_title(f'{mod_type} - Modulated Signal')
        ax.set_xlabel('Time (s)')
        ax.set_ylabel('Amplitude')
        ax.grid(True, alpha=0.3)
        
        # Noisy signal
        ax = axes[idx, 1]
        ax.plot(time[:samples_to_plot], noisy[:samples_to_plot], 'r-', linewidth=0.5)
        ax.set_title(f'{mod_type} - After AWGN (SNR=10dB)')
        ax.set_xlabel('Time (s)')
        ax.set_ylabel('Amplitude')
        ax.grid(True, alpha=0.3)
        
        # Spectrum
        ax = axes[idx, 2]
        freq = np.fft.fftfreq(len(modulated), 1/100000)[:len(modulated)//2]
        magnitude = np.abs(np.fft.fft(modulated)[:len(modulated)//2])
        ax.semilogy(freq/1000, magnitude, 'g-', linewidth=0.5)
        ax.set_title(f'{mod_type} - Frequency Spectrum')
        ax.set_xlabel('Frequency (kHz)')
        ax.set_ylabel('Magnitude')
        ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('modulation_comparison.png', dpi=150)
    print("\nPlot saved as 'modulation_comparison.png'")
    plt.show()


def main():
    """Main function to run the digital modulation simulator"""
    
    print("\n" + "="*60)
    print("DIGITAL MODULATION SIMULATOR")
    print("ASK / FSK / PSK with AWGN Channel")
    print("="*60)
    
    # Configuration
    num_bits = 100
    bit_rate = 1000  # bps
    carrier_freq = 10000  # Hz
    sampling_rate = 100000  # Hz
    snr_db = 10  # Signal-to-Noise Ratio in dB
    freq_shift = 5000  # Frequency shift for FSK
    
    # Generate random binary sequence
    bits = np.random.randint(0, 2, num_bits)
    print(f"\nGenerated {num_bits} random bits")
    print(f"Bit Rate: {bit_rate} bps")
    print(f"Carrier Frequency: {carrier_freq} Hz")
    print(f"Sampling Rate: {sampling_rate} Hz")
    print(f"SNR: {snr_db} dB")
    
    # Initialize modulators and demodulators
    ask_mod = ASK(bit_rate=bit_rate, carrier_freq=carrier_freq, sampling_rate=sampling_rate)
    ask_demod = ASKDemodulator(bit_rate=bit_rate, carrier_freq=carrier_freq, sampling_rate=sampling_rate)
    
    fsk_mod = FSK(bit_rate=bit_rate, carrier_freq=carrier_freq, sampling_rate=sampling_rate, freq_shift=freq_shift)
    fsk_demod = FSKDemodulator(bit_rate=bit_rate, carrier_freq=carrier_freq, sampling_rate=sampling_rate, freq_shift=freq_shift)
    
    psk_mod = PSK(bit_rate=bit_rate, carrier_freq=carrier_freq, sampling_rate=sampling_rate)
    psk_demod = PSKDemodulator(bit_rate=bit_rate, carrier_freq=carrier_freq, sampling_rate=sampling_rate)
    
    # Run simulations
    results = {}
    results['ASK'] = demonstrate_modulation_scheme('ASK', ask_mod, ask_demod, bits, snr_db)
    results['FSK'] = demonstrate_modulation_scheme('FSK', fsk_mod, fsk_demod, bits, snr_db)
    results['PSK'] = demonstrate_modulation_scheme('PSK', psk_mod, psk_demod, bits, snr_db)
    
    # Plot results
    plot_signals(results, bits, bit_rate)
    
    # Summary
    print("\n" + "="*60)
    print("SUMMARY")
    print("="*60)
    for mod_type in ['ASK', 'FSK', 'PSK']:
        print(f"{mod_type} BER: {results[mod_type]['ber']:.6f}")
    print("="*60 + "\n")


if __name__ == "__main__":
    main()
