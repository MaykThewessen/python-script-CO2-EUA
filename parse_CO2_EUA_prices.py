#parse_CO2_EUA_prices.py

from locale import D_FMT
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os
os.system('clear')

# Load the data
df = pd.read_excel('CO2_EUA_monthly_investing 2018-2025sept.xlsx')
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
end_date = df['Date'].max().replace(hour=23, minute=0, second=0, microsecond=0)


date_range = pd.date_range(start=start_date, end=end_date, freq='h', tz='Europe/Amsterdam')
print(f'\ndate_range: \n{date_range}')



# Reindex df to hourly values and interpolate prices
df = df.set_index('Date').reindex(date_range)
# Interpolate and also allow extrapolation (fillna with method 'ffill'/'bfill' if needed)
df['price'] = df['price'].interpolate(method='time', limit_direction='both')

df = df.reset_index().rename(columns={'index': 'Date'})
df['price'] = df['price'].round(2)
print(f'\ndf: \n{df}')


#%% plot
import matplotlib.pyplot as plt
plt.figure(figsize=(10, 6))
plt.plot(df['Date'], df['price'], label='CO2 EUA ETS')
plt.xlabel('Date')
plt.ylabel('Price €/tCO2')
plt.legend()
plt.ylim(bottom=0)
plt.grid(True)
plt.savefig('CO2_EUA_ETS_price_timeseries.pdf')
plt.show()
plt.close()





# Save
df.to_csv('CO2_EUA_hourly_investing_20180116_20250916.csv', index=False)
print('Saved to CSV')
