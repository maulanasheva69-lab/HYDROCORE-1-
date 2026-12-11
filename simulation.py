
import numpy as np
from scipy.special import exp1


def theis_drawdown(
    pumping_rate,
    transmissivity,
    storativity,
    observation_distance,
    time
):
    """
    Menghitung drawdown menggunakan Theis Solution.

    Satuan:
    Q  = m3/day
    T  = m2/day
    S  = dimensionless
    r  = meter
    t  = hari
    s  = meter
    """

    # ==========================================
    # 1. VALIDASI PARAMETER
    # ==========================================

    if pumping_rate <= 0:
        raise ValueError("Pumping rate harus lebih dari 0.")

    if transmissivity <= 0:
        raise ValueError("Transmissivity harus lebih dari 0.")

    if not 0 < storativity < 1:
        raise ValueError("Storativity harus di antara 0 dan 1.")

    # Mengubah jarak dan waktu menjadi array NumPy
    distance = np.asarray(observation_distance, dtype=float)
    time = np.asarray(time, dtype=float)

    # Memastikan seluruh jarak valid
    if np.any(distance <= 0):
        raise ValueError("Jarak observasi harus lebih dari 0.")

    # Memastikan seluruh waktu valid
    if np.any(time <= 0):
        raise ValueError("Waktu harus lebih dari 0.")

    # ==========================================
    # 2. PERHITUNGAN THEIS
    # ==========================================

    u = (
        distance**2 * storativity
    ) / (
        4 * transmissivity * time
    )

    # Theis well function
    well_function = exp1(u)

    # Menghitung drawdown
    drawdown = (
        pumping_rate / (4 * np.pi * transmissivity)
    ) * well_function

    return drawdown
