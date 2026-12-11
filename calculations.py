
import numpy as np
from scipy.stats import linregress

def cooper_jacob_analysis(
    pumping_rate,
    observation_time,
    drawdown,
    aquifer_thickness=None,
    observation_distance=None
):
    """
    Analisis Cooper-Jacob untuk confined aquifer.

    Satuan:
    Q  = m3/day
    t  = minutes
    s  = meter
    r  = meter
    T  = m2/day
    S  = dimensionless
    K  = m/day
    """

    # Validasi pumping rate
    if pumping_rate <= 0:
        raise ValueError("Pumping rate harus lebih dari 0.")

    # Mengubah input menjadi array NumPy
    time = np.asarray(observation_time, dtype=float)
    drawdown = np.asarray(drawdown, dtype=float)

    # Validasi data
    if len(time) != len(drawdown):
        raise ValueError("Jumlah data waktu dan drawdown harus sama.")

    if len(time) < 3:
        raise ValueError("Minimal diperlukan 3 data observasi.")

    if np.any(time <= 0):
        raise ValueError("Waktu observasi harus lebih dari 0.")

    if np.any(drawdown <= 0):
        raise ValueError("Drawdown harus lebih dari 0.")

    # Mengurutkan data berdasarkan waktu
    sorted_index = np.argsort(time)
    time = time[sorted_index]
    drawdown = drawdown[sorted_index]

    # Menghindari log waktu yang sama
    if len(np.unique(time)) != len(time):
        raise ValueError("Waktu observasi tidak boleh duplikat.")

    # Regresi linear terhadap log10 waktu
    log_time = np.log10(time)

    regression = linregress(log_time, drawdown)

    slope = regression.slope
    intercept = regression.intercept
    r_squared = regression.rvalue ** 2

    if slope <= 0:
        raise ValueError(
            "Slope tidak positif. Periksa data drawdown "
            "dan rentang waktu yang dipilih."
        )

    # Cooper-Jacob transmissivity
    delta_s = slope

    transmissivity = (
        2.303 * pumping_rate
    ) / (
        4 * np.pi * delta_s
    )

    # Waktu extrapolasi saat drawdown = 0
    t0_minutes = 10 ** (-intercept / slope)

    # Menghitung storativity jika jarak observasi tersedia
    storativity = None

    if observation_distance is not None:

        if observation_distance <= 0:
            raise ValueError(
                "Jarak observasi harus lebih dari 0."
            )

        t0_days = t0_minutes / 1440

        storativity = (
            2.25 * transmissivity * t0_days
        ) / (
            observation_distance ** 2
        )

    # Hydraulic conductivity jika ketebalan tersedia
    hydraulic_conductivity = None

    if aquifer_thickness is not None:

        if aquifer_thickness <= 0:
            raise ValueError(
                "Ketebalan akuifer harus lebih dari 0."
            )

        hydraulic_conductivity = (
            transmissivity / aquifer_thickness
        )

    return {
        "transmissivity": transmissivity,
        "storativity": storativity,
        "hydraulic_conductivity": hydraulic_conductivity,
        "slope": slope,
        "intercept": intercept,
        "t0_minutes": t0_minutes,
        "t0_days": t0_minutes / 1440,
        "r_squared": r_squared
    }
    """
    Analisis pumping test menggunakan metode Cooper-Jacob.

    Parameters:
    pumping_rate       : Debit pemompaan (m3/day)
    observation_time   : Waktu pengamatan (minutes)
    drawdown           : Penurunan muka air (m)
    aquifer_thickness  : Ketebalan akuifer jenuh (m)
    observation_distance: Jarak sumur observasi (m)

    Returns:
    Dictionary berisi parameter hidrogeologi.
    """

    # ==========================================
    # 1. VALIDASI DATA
    # ==========================================

    if pumping_rate <= 0:
        raise ValueError("Pumping rate harus lebih dari 0.")

    if len(observation_time) != len(drawdown):
        raise ValueError(
            "Jumlah waktu dan drawdown harus sama."
        )

    time = np.asarray(observation_time, dtype=float)
    s = np.asarray(drawdown, dtype=float)

    if len(time) < 2:
        raise ValueError(
            "Minimal diperlukan dua data pengamatan."
        )

    if not np.all(np.isfinite(time)) or not np.all(np.isfinite(s)):
        raise ValueError("Data harus berupa angka yang valid.")

    if np.any(time <= 0):
        raise ValueError("Waktu pengamatan harus lebih dari 0.")

    if np.any(s < 0):
        raise ValueError("Drawdown tidak boleh negatif.")

    if len(np.unique(time)) != len(time):
        raise ValueError("Waktu pengamatan tidak boleh duplikat.")

    # ==========================================
    # 2. REGRESI LINEAR SEMILOG
    # ==========================================

    log_time = np.log10(time)

    # Persamaan garis: s = m log10(t) + c
    slope, intercept = np.polyfit(log_time, s, 1)

    if slope <= 0:
        raise ValueError(
            "Kemiringan garis harus positif untuk "
            "analisis drawdown Cooper-Jacob."
        )

    # ==========================================
    # 3. MENGHITUNG TRANSMISIVITAS
    # ==========================================

    # Q dalam m3/day
    # Slope dalam meter per log cycle
    # Hasil T dalam m2/day

    transmissivity = (
        2.3 * pumping_rate
    ) / (
        4 * np.pi * slope
    )

    # ==========================================
    # 4. MENGHITUNG KONDUKTIVITAS HIDRAULIK
    # ==========================================

    hydraulic_conductivity = None

    if aquifer_thickness is not None and aquifer_thickness > 0:

        hydraulic_conductivity = (
            transmissivity / aquifer_thickness
        )

    # ==========================================
    # 5. MENGHITUNG WAKTU INTERSEP t0
    # ==========================================

    # s = 0
    # log10(t0) = -intercept / slope

    log_t0 = -intercept / slope

    t0_minutes = 10 ** log_t0

    # Konversi menit menjadi hari
    t0_days = t0_minutes / 1440

    # ==========================================
    # 6. MENGHITUNG STORATIVITY
    # ==========================================

    storativity = None

    if observation_distance is not None and observation_distance > 0:

        storativity = (
            2.25
            * transmissivity
            * t0_days
        ) / (
            observation_distance ** 2
        )

    # ==========================================
    # 7. MENGHITUNG KUALITAS REGRESI
    # ==========================================

    predicted_drawdown = slope * log_time + intercept

    ss_res = np.sum((s - predicted_drawdown) ** 2)
    ss_tot = np.sum((s - np.mean(s)) ** 2)

    if ss_tot > 0:
        r_squared = 1 - (ss_res / ss_tot)
    else:
        r_squared = None

    # ==========================================
    # 8. HASIL ANALISIS
    # ==========================================

    return {

        "transmissivity": transmissivity,

        "hydraulic_conductivity": hydraulic_conductivity,

        "storativity": storativity,

        "t0_minutes": t0_minutes,

        "t0_days": t0_days,

        "slope": slope,

        "intercept": intercept,

        "r_squared": r_squared,

        "log_time": log_time,

        "predicted_drawdown": predicted_drawdown

    }
