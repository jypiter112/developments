import matplotlib.pyplot as plt
import numpy as np

# Set style/theme
plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')

fig, ax = plt.subplots(figsize=(10, 6), facecolor='#111827')
ax.set_facecolor('#111827')

# Data
categories = ['Mobile Health Apps\nSharing User Data', 'Users Aware of\nData Sharing']
percentages = [79, 28]
colors = ['#06b6d4', '#f59e0b']

# Create horizontal bars
bars = ax.barh(categories, percentages, color=colors, height=0.55, edgecolor='none')

# Add values on bars
for bar in bars:
    width = bar.get_width()
    ax.text(width - 8, bar.get_y() + bar.get_height()/2, f'{int(width)}%', 
            ha='center', va='center', color='white', fontweight='bold', fontsize=16)

# Formatting
ax.set_xlim(0, 100)
ax.xaxis.set_visible(False)
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
ax.spines['bottom'].set_visible(False)
ax.spines['left'].set_visible(False)

ax.tick_params(axis='y', colors='white', labelsize=13, length=0)
ax.invert_yaxis()  # top-down order

# Title and Subtitle
plt.suptitle('Mobile Health Apps & User Privacy', fontsize=20, fontweight='bold', color='white', x=0.125, ha='left', y=0.98)
plt.title('The Disconnect Between Data Sharing and User Awareness', fontsize=12, color='#9ca3af', loc='left', pad=15)

# Citation / Footer
plt.figtext(0.90, 0.03, 'Source: G.D. Rossi (2021, June 21)', fontsize=10, color='#6b7280', ha='right', style='italic')

plt.tight_layout()
plt.savefig('mhealth_privacy_chart.png', dpi=300, bbox_inches='tight', facecolor=fig.get_facecolor())
print("Chart generated successfully")
