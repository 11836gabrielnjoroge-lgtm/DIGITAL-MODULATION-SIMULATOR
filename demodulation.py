import numpy as np
from scipy import signal as sp_signal


class DigitalDemodulator:
    """Base class for digital demodulation"""
    
    def __init__(self, bit_rate=1000, carrier_freq=10000, sampling_rate=100000):
        """
        Initialize demodulator parameters
        
        Args:
            bit_rate: Bits per second
            carrier_freq: Carrier frequency in Hz
            sampling_rate: Sampling rate in Hz
        """
        self.bit_rate = bit_rate
        self.carrier_freq = carrier_freq
        self.sampling_rate = sampling_rate
        self.samples_per_bit = sampling_rate // bit_rate


class ASKDemodulator(DigitalDemodulator):
    """ASK Demodulation using Envelope Detection"""
    
    def demodulate(self, signal_data, time):
        """
        Demodulate ASK signal
        
        Args:
            signal_data: Received ASK signal
            time: Time array
            
        Returns:
            bits: Demodulated bit sequence
        """
        # Envelope detection using Hilbert transform
        analytic_signal = sp_signal.hilbert(signal_data)
        envelope = np.abs(analytic_signal)
        
        # Low-pass filter to smooth envelope
        cutoff = self.bit_rate * 2
        normalized_cutoff = cutoff / (self.sampling_rate / 2)
        b, a = sp_signal.butter(2, normalized_cutoff)
        filtered_envelope = sp_signal.filtfilt(b, a, envelope)
        
        # Integrate over each bit period and threshold
        bits = []
        for i in range(0, len(filtered_envelope), self.samples_per_bit):
            bit_sample = filtered_envelope[i:i+self.samples_per_bit]
            if len(bit_sample) > 0:
                avg_amplitude = np.mean(bit_sample)
                threshold = 0.5  # Threshold for bit decision
                bit = 1 if avg_amplitude > threshold else 0
                bits.append(bit)
        
        return np.array(bits)


class FSKDemodulator(DigitalDemodulator):
    """FSK Demodulation using Matched Filters"""
    
    def __init__(self, bit_rate=1000, carrier_freq=10000, sampling_rate=100000, freq_shift=5000):
        super().__init__(bit_rate, carrier_freq, sampling_rate)
        self.freq_shift = freq_shift
        self.freq_0 = carrier_freq
        self.freq_1 = carrier_freq + freq_shift
    
    def demodulate(self, signal_data, time):
        """
        Demodulate FSK signal using matched filters
        
        Args:
            signal_data: Received FSK signal
            time: Time array
            
        Returns:
            bits: Demodulated bit sequence
        """
        bits = []
        
        for i in range(0, len(signal_data), self.samples_per_bit):
            bit_sample = signal_data[i:i+self.samples_per_bit]
            
            if len(bit_sample) < self.samples_per_bit:
                break
            
            t_bit = time[i:i+self.samples_per_bit]
            
            # Create matched filters for both frequencies
            filter_0 = np.cos(2 * np.pi * self.freq_0 * t_bit)
            filter_1 = np.cos(2 * np.pi * self.freq_1 * t_bit)
            
            # Correlate with both filters
            corr_0 = np.sum(bit_sample * filter_0)
            corr_1 = np.sum(bit_sample * filter_1)
            
            # Decide based on which filter has higher correlation
            bit = 1 if corr_1 > corr_0 else 0
            bits.append(bit)
        
        return np.array(bits)


class PSKDemodulator(DigitalDemodulator):
    """PSK (BPSK) Demodulation using Coherent Detection"""
    
    def demodulate(self, signal_data, time):
        """
        Demodulate PSK signal using coherent detection
        
        Args:
            signal_data: Received PSK signal
            time: Time array
            
        Returns:
            bits: Demodulated bit sequence
        """
        # Generate in-phase and quadrature carriers
        i_carrier = np.cos(2 * np.pi * self.carrier_freq * time)
        q_carrier = -np.sin(2 * np.pi * self.carrier_freq * time)
        
        # Multiply received signal with carriers
        i_mixed = signal_data * i_carrier
        q_mixed = signal_data * q_carrier
        
        # Low-pass filter both branches
        cutoff = self.bit_rate * 2
        normalized_cutoff = cutoff / (self.sampling_rate / 2)
        b, a = sp_signal.butter(2, normalized_cutoff)
        i_baseband = sp_signal.filtfilt(b, a, i_mixed)
        q_baseband = sp_signal.filtfilt(b, a, q_mixed)
        
        # Integrate and dump
        bits = []
        for i in range(0, len(i_baseband), self.samples_per_bit):
            i_bit_sample = i_baseband[i:i+self.samples_per_bit]
            q_bit_sample = q_baseband[i:i+self.samples_per_bit]
            
            if len(i_bit_sample) > 0:
                i_integrated = np.sum(i_bit_sample)
                q_integrated = np.sum(q_bit_sample)
                
                # Decision based on I component (more robust)
                bit = 1 if i_integrated > 0 else 0
                bits.append(bit)
        
        return np.array(bits)
