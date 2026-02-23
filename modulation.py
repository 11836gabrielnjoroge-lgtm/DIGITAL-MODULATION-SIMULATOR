import numpy as np
from scipy import signal


class DigitalModulator:
    """Base class for digital modulation schemes"""
    
    def __init__(self, bit_rate=1000, carrier_freq=10000, sampling_rate=100000):
        """
        Initialize modulator parameters
        
        Args:
            bit_rate: Bits per second
            carrier_freq: Carrier frequency in Hz
            sampling_rate: Sampling rate in Hz
        """
        self.bit_rate = bit_rate
        self.carrier_freq = carrier_freq
        self.sampling_rate = sampling_rate
        self.samples_per_bit = sampling_rate // bit_rate
        
    def generate_carrier(self, duration):
        """Generate carrier signal"""
        t = np.linspace(0, duration, int(self.sampling_rate * duration), False)
        return np.cos(2 * np.pi * self.carrier_freq * t), t


class ASK(DigitalModulator):
    """Amplitude Shift Keying Modulation"""
    
    def __init__(self, bit_rate=1000, carrier_freq=10000, sampling_rate=100000, amplitude=1.0):
        super().__init__(bit_rate, carrier_freq, sampling_rate)
        self.amplitude = amplitude
    
    def modulate(self, bits):
        """
        Modulate bitstream using ASK
        
        Args:
            bits: Binary sequence (0s and 1s)
            
        Returns:
            modulated_signal: ASK modulated signal
            time: Time array
        """
        # Create time array
        duration = len(bits) / self.bit_rate
        t = np.linspace(0, duration, len(bits) * self.samples_per_bit, False)
        
        # Generate carrier
        carrier, _ = self.generate_carrier(duration)
        
        # Repeat each bit for samples_per_bit duration
        bit_stream = np.repeat(bits, self.samples_per_bit)
        
        # ASK: Amplitude varies with bit value (0 -> 0 amplitude, 1 -> amplitude)
        amplitude_modulated = bit_stream * self.amplitude
        
        # Multiply with carrier
        modulated = amplitude_modulated * carrier
        
        return modulated, t


class FSK(DigitalModulator):
    """Frequency Shift Keying Modulation"""
    
    def __init__(self, bit_rate=1000, carrier_freq=10000, sampling_rate=100000, freq_shift=5000):
        super().__init__(bit_rate, carrier_freq, sampling_rate)
        self.freq_shift = freq_shift  # Frequency shift for bit 1
        self.freq_0 = carrier_freq
        self.freq_1 = carrier_freq + freq_shift
    
    def modulate(self, bits):
        """
        Modulate bitstream using FSK
        
        Args:
            bits: Binary sequence
            
        Returns:
            modulated_signal: FSK modulated signal
            time: Time array
        """
        duration = len(bits) / self.bit_rate
        t = np.linspace(0, duration, len(bits) * self.samples_per_bit, False)
        
        modulated = np.zeros_like(t)
        
        # Generate tone for each bit
        for i, bit in enumerate(bits):
            start_idx = i * self.samples_per_bit
            end_idx = (i + 1) * self.samples_per_bit
            
            freq = self.freq_1 if bit == 1 else self.freq_0
            t_bit = t[start_idx:end_idx]
            
            modulated[start_idx:end_idx] = np.cos(2 * np.pi * freq * t_bit)
        
        return modulated, t


class PSK(DigitalModulator):
    """Phase Shift Keying Modulation"""
    
    def __init__(self, bit_rate=1000, carrier_freq=10000, sampling_rate=100000):
        super().__init__(bit_rate, carrier_freq, sampling_rate)
    
    def modulate(self, bits):
        """
        Modulate bitstream using PSK (BPSK: Binary Phase Shift Keying)
        
        Args:
            bits: Binary sequence
            
        Returns:
            modulated_signal: PSK modulated signal
            time: Time array
        """
        duration = len(bits) / self.bit_rate
        t = np.linspace(0, duration, len(bits) * self.samples_per_bit, False)
        
        # Convert bits to bipolar: 0 -> -1, 1 -> +1
        bipolar_bits = 2 * bits - 1
        
        # Repeat for samples_per_bit duration
        bipolar_stream = np.repeat(bipolar_bits, self.samples_per_bit)
        
        # Apply bipolar modulation to amplitude
        modulated = bipolar_stream * np.cos(2 * np.pi * self.carrier_freq * t)
        
        return modulated, t
