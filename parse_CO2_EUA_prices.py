#parse_CO2_EUA_prices.py

from locale import D_FMT
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os
os.system('clear')

# Load the data
df = pd.read_excel('CO2_EUA_monthly_investing 2018-2025dec.xlsx')
df['Date'] = pd.to_datetime(df['Date'], utc=True).dt.tz_convert('Europe/Amsterdam')


print(df)


# Convert Date column to Datetime
df.rename(columns={df.columns[0]: 'Date'}, inplace=True)
df.rename(columns={df.columns[1]: 'price'}, inplace=True)

# Shift Dates to middle of each month (15th day) and set to Amsterdam timezone
# Convert to period first, then to timestamp, preserving timezone info
df['Date'] = df['Date'].dt.to_period('M').dt.to_timestamp()
df['Date'] = df['Date'] + pd.DateOffset(days=15) + pd.to_timedelta(12, unit='h')  # 15th day (0-indexed) + 12 hours
df['Date'] = df['Date'].dt.tz_localize('Europe/Amsterdam')

print(df.head(12))
print(df.tail(12))



start_date = df['Date'].min().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
# Get the last month from the data and extend to the last day of that month
last_date = df['Date'].max()
last_month = last_date.to_period('M').to_timestamp()
# Get the last day of the last month
last_day_of_month = (last_month + pd.offsets.MonthEnd(0)).replace(hour=23, minute=0, second=0, microsecond=0)
end_date = last_day_of_month.tz_localize('Europe/Amsterdam') if last_day_of_month.tz is None else last_day_of_month


date_range = pd.date_range(start=start_date, end=end_date, freq='h', tz='Europe/Amsterdam')
print(f'\ndate_range: \n{date_range}')



# Reindex df to hourly values and interpolate prices
df = df.set_index('Date').reindex(date_range)
# Interpolate and fill forward the last price until the end of the month
df['price'] = df['price'].interpolate(method='time', limit_direction='both')
# Forward fill any remaining NaN values (to duplicate last price until end of month)
df['price'] = df['price'].ffill()

df = df.reset_index().rename(columns={'index': 'Date'})
df['price'] = df['price'].round(2)
print(f'\ndf: \n{df}')


#%% plot
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from datetime import datetime

# Create a more detailed plot
plt.figure(figsize=(14, 8))
plt.plot(df['Date'], df['price'], linewidth=2, color='#2E8B57', label='CO2 EUA ETS Price')

# Customize the plot
plt.xlabel('Date', fontsize=12, fontweight='bold')
plt.ylabel('Price (€/tCO2)', fontsize=12, fontweight='bold')
plt.title('CO2 EUA ETS Price Time Series (2018-2025)', fontsize=14, fontweight='bold', pad=20)

# Format x-axis dates
plt.gca().xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m'))
plt.gca().xaxis.set_major_locator(mdates.YearLocator())
plt.gca().xaxis.set_minor_locator(mdates.MonthLocator((1, 7)))
plt.xticks(rotation=45)

# Set y-axis limits and formatting
plt.ylim(bottom=0)
plt.gca().yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'€{x:.0f}'))

# Add grid and legend
plt.grid(True, alpha=0.3, linestyle='--')
plt.legend(fontsize=11, loc='upper left')

# Add some statistics as text
price_stats = f'Min: €{df["price"].min():.2f}\nMax: €{df["price"].max():.2f}\nMean: €{df["price"].mean():.2f}'
plt.text(0.02, 0.98, price_stats, transform=plt.gca().transAxes, 
         verticalalignment='top', bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8),
         fontsize=10)

# Adjust layout and save
plt.tight_layout()
plt.savefig('CO2_EUA_ETS_price_timeseries.pdf', dpi=300, bbox_inches='tight')
plt.show()
plt.close()

# Additional plot: Price distribution histogram
plt.figure(figsize=(10, 6))
plt.hist(df['price'], bins=50, alpha=0.7, color='#4682B4', edgecolor='black')
plt.xlabel('Price (€/tCO2)', fontsize=12, fontweight='bold')
plt.ylabel('Frequency', fontsize=12, fontweight='bold')
plt.title('CO2 EUA ETS Price Distribution', fontsize=14, fontweight='bold')
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig('CO2_EUA_price_distribution.pdf', dpi=300, bbox_inches='tight')
plt.show()
plt.close()





# Save
start_date_str = start_date.strftime('%Y%m%d')
end_date_str = end_date.strftime('%Y%m%d')
output_filename = f'CO2_EUA_hourly_investing_{start_date_str}_{end_date_str}.csv'
df.to_csv(output_filename, index=False)
print(f'Saved to CSV: {output_filename}')
