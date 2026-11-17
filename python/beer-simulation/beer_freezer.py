import matplotlib.pyplot as plt
from matplotlib.widgets import Slider
import numpy as np

# --- Physical Assumptions & Parameters ---
R = 3.5  # Cylinder radius of the beer bottle (cm)
burst_pressure = 1.5  # MPa (Ultimate tensile strength threshold for aluminum bottles)

# Time array (0 to 60 minutes in the freezer)
time = np.linspace(0, 60, 300)


# Pressure model function (MPa)
# Water expands ~9% upon freezing. As an ice shell forms and seals the liquid inside,
# the incompressibility of water causes pressure to spike exponentially.
def get_pressure(t_array):
  P = np.zeros_like(t_array)
  for i, val in enumerate(t_array):
    if val < 10:
      P[i] = 0.1  # Ambient / liquid state (~1 atm)
    elif val <= 35:
      # Exponential-like power-law growth as ice expansion restricts volume
      fraction = (val - 10) / 25.0
      P[i] = 0.1 + 2.4 * (fraction**4)
    else:
      # Post-rupture: pressure drops instantly back to atmospheric
      P[i] = 0.1
  return P


pressure = get_pressure(time)
# Find the precise time index where pressure exceeds the aluminum burst threshold
burst_idx = np.argmax(pressure >= burst_pressure)
burst_time = time[burst_idx]

# --- Set up Figure and Subplots ---
fig, (ax_vec, ax_graph) = plt.subplots(1, 2, figsize=(14, 6))
plt.subplots_adjust(bottom=0.25)

# --- Left Subplot Setup: Vector Field (Bottle Cross-Section) ---
nx, ny = 13, 13
x = np.linspace(-R, R, nx)
y = np.linspace(-R, R, ny)
X, Y = np.meshgrid(x, y)
R_grid = np.sqrt(X ** 2 + Y ** 2)
mask = R_grid <= R  # Limit vectors to inside the circular cross-section

# Initial placeholder vectors
U = np.zeros_like(X)
V = np.zeros_like(Y)

q = ax_vec.quiver(
    X[mask],
    Y[mask],
    U[mask],
    V[mask],
    scale=3,
    color="dodgerblue",
    width=0.008,
)
bottle_outline = plt.Circle((0, 0), R, color="silver", fill=False, linewidth=4)
ax_vec.add_patch(bottle_outline)
ax_vec.set_xlim(-R * 1.4, R * 1.4)
ax_vec.set_ylim(-R * 1.4, R * 1.4)
ax_vec.set_aspect("equal")
ax_vec.set_title(
    "Beer Bottle Cross-Section\nPhase: Initial Cooling", fontweight="bold"
)
ax_vec.set_xlabel("X Position (cm)")
ax_vec.set_ylabel("Y Position (cm)")

# --- Right Subplot Setup: Pressure vs. Time Graph ---
ax_graph.plot(
    time, pressure, label="Internal Pressure ($P$)mil", color="tab:blue", lw=2.5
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
  t_curr = slider.val
  p_curr = get_pressure(np.array([t_curr]))[0]

  # Move marker on the pressure graph
  current_point.set_data([t_curr], [p_curr])

  # Update vector field behavior based on freezer timeline
  if t_curr < 10:
    # Phase 1: Cooling (Heat flux vectors point inwards toward the cooling liquid)
    U_new = -X * 0.08 * (t_curr / 10.0)
    V_new = -Y * 0.08 * (t_curr / 10.0)
    q.set_color("dodgerblue")
    title_suffix = f"Phase: Cooling Down (Est. Temp: {max(4, 20 - 2.5*t_curr):.1f} °C)"
  elif t_curr <= 35:
    # Phase 2: Freezing & Expansion (Ice forms, expansion forces push outward against walls)
    expansion_factor = ((t_curr - 10) / 25.0) ** 3
    U_new = X * 0.35 * expansion_factor
    V_new = Y * 0.35 * expansion_factor
    q.set_color("darkorange" if p_curr < burst_pressure else "crimson")
    title_suffix = f"Phase: Freezing / Expanding (Pressure: {p_curr:.2f} MPa)"
  else:
    # Phase 3: Structural Failure / Rupture
    U_new = X * 0.6
    V_new = Y * 0.6
    q.set_color("purple")
    title_suffix = "💥 BOTTLE RUPTURED! (Aluminum Failed) 💥"

  # Apply mask to restrict vectors inside cylinder boundaries
  q.set_UVC(U_new[mask], V_new[mask])
  ax_vec.set_title(
      f"Beer Bottle Cross-Section\n{title_suffix}", fontweight="bold"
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
