import numpy as np


class AWGNChannel:
    """Additive White Gaussian Noise (AWGN) Channel"""
    
    @staticmethod
    def add_noise(signal, snr_db):
        """
        Add AWGN to signal
        
        Args:
            signal: Input signal
            snr_db: Signal-to-Noise Ratio in dB
            
        Returns:
            noisy_signal: Signal with added noise
        """
        # Calculate signal power
        signal_power = np.mean(signal ** 2)
        
        # Convert SNR from dB to linear
        snr_linear = 10 ** (snr_db / 10)
        
        # Calculate noise power
        noise_power = signal_power / snr_linear
        
        # Generate Gaussian noise
        noise = np.random.normal(0, np.sqrt(noise_power), len(signal))
        
        # Add noise to signal
        noisy_signal = signal + noise
        
        return noisy_signal
    
    @staticmethod
    def calculate_snr(signal, noisy_signal):
        """
        Calculate SNR of received signal
        
        Args:
            signal: Original signal
            noisy_signal: Signal with noise
            
        Returns:
            snr_db: SNR in dB
        """
        signal_power = np.mean(signal ** 2)
        noise = noisy_signal - signal
        noise_power = np.mean(noise ** 2)
        
        snr_db = 10 * np.log10(signal_power / noise_power)
        
        return snr_db
