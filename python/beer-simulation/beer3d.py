import matplotlib.pyplot as plt
from matplotlib.widgets import Slider
import numpy as np

# --- Physical Assumptions & Parameters ---
R = 3.5  # Radius of the beer can (cm)
H = 12.0  # Height of the beer can (cm)
burst_pressure = 1.5  # MPa (Ultimate tensile strength threshold for aluminum)

# Time array (0 to 60 minutes in the freezer)
time = np.linspace(0, 60, 300)


# Pressure model function (MPa)
def get_pressure(t_array):
  P = np.zeros_like(t_array)
  for i, val in enumerate(t_array):
    if val < 10:
      P[i] = 0.1  # Ambient / liquid state (~1 atm)
    elif val <= 35:
      fraction = (val - 10) / 25.0
      P[i] = 0.1 + 2.4 * (fraction**4)
    else:
      P[i] = 0.1  # Post-rupture pressure drop
  return P


pressure = get_pressure(time)
burst_idx = np.argmax(pressure >= burst_pressure)
burst_time = time[burst_idx]

# --- Set up Figure and 3D/2D Subplots ---
fig = plt.figure(figsize=(15, 7))
plt.subplots_adjust(bottom=0.25)

# Left Subplot: 3D Beer Can Vector Field
ax_3d = fig.add_subplot(121, projection="3d")
# Right Subplot: Pressure vs Time Graph
ax_graph = fig.add_subplot(122)

# --- Define 3D Cylinder Geometry & Vector Grid ---
# Cylinder container wireframe
theta_cyl = np.linspace(0, 2 * np.pi, 25)
z_cyl = np.linspace(0, H, 25)
Theta_c, Z_c = np.meshgrid(theta_cyl, z_cyl)
X_c = R * np.cos(Theta_c)
Y_c = R * np.sin(Theta_c)

# 3D Vector Grid inside the can
nx, ny, nz = 4, 4, 5
xv = np.linspace(-R * 0.7, R * 0.7, nx)
yv = np.linspace(-R * 0.7, R * 0.7, ny)
zv = np.linspace(H * 0.15, H * 0.85, nz)
X, Y, Z = np.meshgrid(xv, yv, zv)
R_grid = np.sqrt(X ** 2 + Y ** 2)
mask = R_grid <= R

# Initial placeholder vectors
U = np.zeros_like(X[mask])
V = np.zeros_like(Y[mask])
W = np.zeros_like(Z[mask])

# Draw initial 3D cylinder shell and vectors
ax_3d.plot_surface(
    X_c, Y_c, Z_c, color="silver", alpha=0.15, edgecolor="darkgray", linewidth=0.5
)
q = ax_3d.quiver(
    X[mask],
    Y[mask],
    Z[mask],
    U,
    V,
    W,
    length=0.8,
    color="dodgerblue",
    normalize=True,
)

ax_3d.set_xlim(-R * 1.5, R * 1.5)
ax_3d.set_ylim(-R * 1.5, R * 1.5)
ax_3d.set_zlim(0, H * 1.3)
ax_3d.set_xlabel("X Axis (cm)")
ax_3d.set_ylabel("Y Axis (cm)")
ax_3d.set_zlabel("Height Z (cm)")
ax_3d.set_title(
    "3D Beer Can Vector Field\nPhase: Initial Cooling", fontweight="bold"
)

# --- Setup Right Subplot: Pressure vs Time Graph ---
ax_graph.plot(
    time, pressure, label="Internal Pressure ($P$)", color="tab:blue", lw=2.5
)
ax_graph.axhline(
    y=burst_pressure,
    color="crimson",
    linestyle="--",
    lw=2,
    label=f"Aluminum Burst Limit ({burst_pressure} MPa)",
)
ax_graph.axvline(
    x=burst_time,
    color="darkorange",
    linestyle=":",
    lw=2,
    label=f"Rupture Event (~{burst_time:.1f} min)",
)
(current_point,) = ax_graph.plot(
    [0], [0.1], marker="o", color="crimson", markersize=10, label="Current State"
)

ax_graph.set_xlim(0, 60)
ax_graph.set_ylim(0, 2.6)
ax_graph.set_xlabel("Time in Freezer (minutes)", fontweight="bold")
ax_graph.set_ylabel("Internal Pressure (MPa)", fontweight="bold")
ax_graph.set_title(
    "Internal Pressure vs. Freezer Time", fontweight="bold"
)
ax_graph.legend(loc="upper left")
ax_graph.grid(True, alpha=0.3)


# --- Update Function for the Time Slider ---
def update(val):
  global q
  t_curr = slider.val
  p_curr = get_pressure(np.array([t_curr]))[0]

  # Move marker on pressure graph
  current_point.set_data([t_curr], [p_curr])

  # Calculate 3D vector behaviors based on phase
  if t_curr < 10:
    # Phase 1: Cooling down (Inward heat flux vectors)
    U_new = -X[mask] * 0.05 * (t_curr / 10.0)
    V_new = -Y[mask] * 0.05 * (t_curr / 10.0)
    W_new = np.zeros_like(Z[mask])
    color = "dodgerblue"
    title_suffix = (
        f"Phase: Cooling Down (Est. Temp: {max(4, 20 - 2.5*t_curr):.1f} °C)"
    )
  elif t_curr <= 35:
    # Phase 2: Freezing & Volumetric Expansion (Outward radial and axial forces)
    expansion = ((t_curr - 10) / 25.0) ** 3
    U_new = X[mask] * 0.3 * expansion
    V_new = Y[mask] * 0.3 * expansion
    W_new = (Z[mask] - H / 2) * 0.25 * expansion  # Expands upwards/downwards
    color = "darkorange" if p_curr < burst_pressure else "crimson"
    title_suffix = f"Phase: Freezing / Expanding (Pressure: {p_curr:.2f} MPa)"
  else:
    # Phase 3: Rupture
    U_new = X[mask] * 0.6
    V_new = Y[mask] * 0.6
    W_new = (Z[mask] - H / 2) * 0.5
    color = "purple"
    title_suffix = "💥 CAN RUPTURED! (Aluminum Failed) 💥"

  # Redraw 3D Quiver vectors
  q.remove()
  q = ax_3d.quiver(
      X[mask],
      Y[mask],
      Z[mask],
      U_new,
      V_new,
      W_new,
      length=0.9,
      color=color,
      normalize=True,
  )
  ax_3d.set_title(
      f"3D Beer Can Vector Field\n{title_suffix}", fontweight="bold"
  )
  fig.canvas.draw_idle()


# --- Slider Widget Setup ---
ax_slider = fig.add_axes([0.2, 0.1, 0.6, 0.03])
slider = Slider(
    ax_slider,
    "Freezer Time (min)",
    0,
    60,
    valinit=0,
    valstep=0.5,
    color="tab:blue",
)
slider.on_changed(update)

plt.show()
