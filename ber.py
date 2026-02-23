import numpy as np


class BERCalculator:
    """Calculate Bit Error Rate"""
    
    @staticmethod
    def calculate_ber(transmitted_bits, received_bits):
        """
        Calculate Bit Error Rate
        
        Args:
            transmitted_bits: Original transmitted bits
            received_bits: Received/demodulated bits
            
        Returns:
            ber: Bit Error Rate (0 to 1)
            errors: Number of bit errors
        """
        # Ensure same length
        min_len = min(len(transmitted_bits), len(received_bits))
        tx = transmitted_bits[:min_len]
        rx = received_bits[:min_len]
        
        # Compare bits
        errors = np.sum(tx != rx)
        total_bits = min_len
        
        ber = errors / total_bits if total_bits > 0 else 0.0
        
        return ber, errors
    
    @staticmethod
    def print_ber_report(modulation_type, snr_db, ber, errors, total_bits):
        """
        Print BER report
        
        Args:
            modulation_type: Type of modulation (ASK, FSK, PSK)
            snr_db: SNR in dB
            ber: Bit Error Rate
            errors: Number of bit errors
            total_bits: Total number of bits
        """
        print(f"\n{'='*60}")
        print(f"BER Report - {modulation_type} Modulation")
        print(f"{'='*60}")
        print(f"SNR (dB):           {snr_db:.2f}")
        print(f"Total Bits:         {total_bits}")
        print(f"Bit Errors:         {errors}")
        print(f"Bit Error Rate:     {ber:.6f}")
        print(f"Error Percentage:   {ber*100:.4f}%")
        print(f"{'='*60}\n")
