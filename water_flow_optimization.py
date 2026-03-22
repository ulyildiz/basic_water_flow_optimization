import numpy as np
from scipy.optimize import minimize
import matplotlib.pyplot as plt

# initial values -> T = 2.0meter, h = 1.0meter, teta = 70degree
# initial calcualted values -> widthbottom = 1.27206mete,r cross-sectional area = 1.63603meter^2, wetted perimeter = 3.400415meter, max hydrolic radius = 0.481126meter
# question is to maximize Hydrolic Radius (T,h,teta) with respect to channel area = 3 meter^2, 𝑻 ≥ 𝟐⁡𝒎 , h ≥ 1m , teta ≤ 𝟗𝟎degree. (Trapezoid channel) 

# Scaling factors as limits of values
T_LIMIT = 2.0   # T >= 2m
H_LIMIT = 1.0   # h >= 1m
TETA_LIMIT = 90.0 # theta <= 90 deg

def cross_sectional_area(T, h, width):
    return (h * (width + T)) / 2

def wetted_perimeter(T, h, width):
    return width + 2 * np.hypot((T - width) / 2, h)

def width_at_bottom(T, h, teta):
    return T - 2 * h * np.tan(np.radians(90 - teta))

def hydraulic_radius(T, h, teta):
    bottom = width_at_bottom(T, h, teta)
    return cross_sectional_area(T, h, bottom) / wetted_perimeter(T, h, bottom)

def denormalize_values(normalized_values):
    tn, hn, tetan = normalized_values
    return tn * T_LIMIT, hn * H_LIMIT, tetan * TETA_LIMIT

def objective_function(norm_values):
    T, h, teta = denormalize_values(norm_values)
    return -hydraulic_radius(T, h, teta)

# in the docs of scipy.optimize.minimize, the constraints are defined as functions that
# return a value that should be zero for equality constraints and non-negative for inequality constraints. 
def equality_constraint_function(norm_values):
    T, h, teta = denormalize_values(norm_values)
    b = width_at_bottom(T, h, teta)
    return cross_sectional_area(T, h, b) - 3.0

def T_inequality_constraint(norm_values):
    return norm_values[0] * T_LIMIT - 2.0

def h_inequality_constraint(norm_values):
    return norm_values[1] * H_LIMIT - 1.0

def teta_inequality_constraint(norm_values):
    return 90.0 - (norm_values[2] * TETA_LIMIT)

def bottom_width_constraint(norm_values):
    T, h, teta = denormalize_values(norm_values)
    return width_at_bottom(T, h, teta) - 0.00000001

if __name__ == "__main__":
    initial_real = [2.0, 1.0, 70.0]
    # Normalize initial values for optimization because SLSQP misbehaves with large values. Normalization is done by dividing the initial values by their respective limits.
    initial_norm = [initial_real[0]/T_LIMIT, initial_real[1]/H_LIMIT, initial_real[2]/TETA_LIMIT]

    # bounds are defined as (min, max) for each variable in scipy.optimize.minimize.
    bounds = [(1.0, None), (1.0, None), (None, 1.0)]

    constraints = [
        {'type': 'eq', 'fun': equality_constraint_function},
        {'type': 'ineq', 'fun': T_inequality_constraint},
        {'type': 'ineq', 'fun': h_inequality_constraint},
        {'type': 'ineq', 'fun': teta_inequality_constraint},
        {'type': 'ineq', 'fun': bottom_width_constraint}
    ]

    result = minimize(objective_function, initial_norm, method='SLSQP', constraints=constraints, bounds=bounds)

    if result.success:
        opt_T, opt_h, opt_teta = denormalize_values(result.x)
        opt_b = width_at_bottom(opt_T, opt_h, opt_teta)
        opt_area = cross_sectional_area(opt_T, opt_h, opt_b)
        opt_rh = hydraulic_radius(opt_T, opt_h, opt_teta)
        opt_wp = wetted_perimeter(opt_T, opt_h, opt_b)
        
        print(f"Optimum T: {opt_T:.5f} m")
        print(f"Optimum h: {opt_h:.5f} m")
        print(f"Optimum θ: {opt_teta:.5f} degree")
        print(f"Optimum Bottom Width: {opt_b:.5f} m")
        print(f"Optimum Area: {opt_area:.5f} m^2")
        print(f"Optimum Wetted Perimeter: {opt_wp:.5f} m")
        print(f"Max Rh   : {opt_rh:.5f} m")

        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))
        
        x_coords = [-opt_T/2, -opt_b/2, opt_b/2, opt_T/2]
        y_coords = [opt_h, 0, 0, opt_h]
        ax1.plot(x_coords, y_coords, 'r-', linewidth=3)
        ax1.fill_between(x_coords, y_coords, opt_h, color='cyan', alpha=0.3)
        ax1.text(opt_b/2 + 0.1, 0.1, f'θ = {opt_teta:.1f}°', fontweight='bold')
        ax1.set_title("Optimize Edilmiş Kesit")
        ax1.axis('equal')

        T_range = np.linspace(2.0, 5.0, 100)
        Rh_vals = [hydraulic_radius(t, opt_h, opt_teta) for t in T_range]
        ax2.plot(T_range, Rh_vals, 'g-')
        ax2.axvline(opt_T, color='r', linestyle='--', label=f'Optimum T={opt_T:.2f}')
        ax2.set_xlabel("Üst Genişlik T (m)")
        ax2.set_ylabel("Hidrolik Yarıçap (m)")
        ax2.legend()
        
        plt.tight_layout()
        plt.show()
    else:
        print("Optimizasyon başarısız:", result.message)