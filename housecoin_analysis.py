import requests
import pandas as pd
from datetime import datetime, timedelta
import numpy as np
from termcolor import colored, cprint
import time
import os
from dotenv import load_dotenv
import pandas_ta as ta

# Load environment variables
load_dotenv()

# Housecoin token address
HOUSECOIN_ADDRESS = "DitHyRMQiSDhn5cnKMJV2CDDt6sVct96YrECiM49pump"

# Get API key from .env
BIRDEYE_API_KEY = os.getenv('birdeye_api_key')

def get_token_history(token_address, time_frame='1H', days_back=7):
    """
    Fetch historical OHLCV data from BirdEye
    """
    base_url = "https://public-api.birdeye.so/defi"
    
    # Calculate timestamps
    time_to = int(datetime.now().timestamp())
    time_from = int((datetime.now() - timedelta(days=days_back)).timestamp())
    
    url = f"{base_url}/ohlcv?address={token_address}&type={time_frame}&time_from={time_from}&time_to={time_to}"
    
    headers = {
        "X-API-KEY": BIRDEYE_API_KEY
    }
    
    try:
        response = requests.get(url, headers=headers)
        if response.status_code == 200:
            data = response.json()
            if 'data' in data and 'items' in data['data']:
                df = pd.DataFrame(data['data']['items'])
                # Convert Unix timestamp to datetime
                df['datetime'] = pd.to_datetime(df['unixTime'], unit='s')
                df['hour'] = df['datetime'].dt.hour
                df['day_of_week'] = df['datetime'].dt.day_name()
                return df
            else:
                print(f"No data found for {token_address}")
                return None
        else:
            print(f"API request failed with status code: {response.status_code}")
            return None
    except Exception as e:
        print(f"Error fetching data: {e}")
        return None

def analyze_volume_patterns(df, days_analyzed=7):
    """
    Analyze volume patterns to find anomalies and patterns
    """
    if df is None or df.empty:
        print("No data to analyze")
        return
    
    print("\n" + "="*60)
    cprint("🏠 HOUSECOIN COMPREHENSIVE ANALYSIS 🏠", "cyan", attrs=['bold'])
    print("="*60)
    
    # IMPORTANT: Convert token volume to USD volume
    df['volume_tokens'] = df['v']
    df['volume_usd'] = df['v'] * df['c']  # tokens * close price = USD
    print("\n✅ Volume data corrected: Converting tokens to USD")
    
    # Current price and 24hr change
    current_price = df.iloc[-1]['c']
    price_24h_ago = df.iloc[-24]['c'] if len(df) >= 24 else df.iloc[0]['c']
    price_change_24h = ((current_price - price_24h_ago) / price_24h_ago) * 100
    
    print(f"\n📈 CURRENT MARKET STATUS:")
    print(f"  Current Price: ${current_price:.8f}")
    color = 'green' if price_change_24h >= 0 else 'red'
    cprint(f"  24h Change: {price_change_24h:+.2f}%", color)
    
    # Calculate 24hr volume
    last_24h_usd_volume = df.tail(24)['volume_usd'].sum() if len(df) >= 24 else df['volume_usd'].sum()
    last_24h_token_volume = df.tail(24)['volume_tokens'].sum() if len(df) >= 24 else df['volume_tokens'].sum()
    
    print(f"  24hr Volume (USD): ${last_24h_usd_volume:,.2f}")
    print(f"  24hr Volume (Tokens): {last_24h_token_volume:,.0f}")
    
    # Technical indicators
    print(f"\n📊 TECHNICAL INDICATORS:")
    
    # Calculate SMAs
    if len(df) >= 20:
        sma_20 = df.tail(20)['c'].mean()
        print(f"  20-period SMA: ${sma_20:.8f}")
        sma_position = "ABOVE" if current_price > sma_20 else "BELOW"
        sma_distance = ((current_price - sma_20) / sma_20) * 100
        color = 'green' if sma_position == "ABOVE" else 'red'
        cprint(f"  Position: {sma_position} SMA by {abs(sma_distance):.2f}%", color)
    
    if len(df) >= 50:
        sma_50 = df.tail(50)['c'].mean()
        print(f"  50-period SMA: ${sma_50:.8f}")
    
    # RSI calculation
    if len(df) >= 14:
        closes = pd.Series(df['c'].values)
        rsi = ta.rsi(closes, length=14)
        if rsi is not None and len(rsi) > 0:
            current_rsi = rsi.iloc[-1]
            print(f"  RSI (14): {current_rsi:.2f}")
            if current_rsi < 30:
                cprint("  Signal: OVERSOLD", "green", attrs=['bold'])
            elif current_rsi > 70:
                cprint("  Signal: OVERBOUGHT", "red", attrs=['bold'])
            else:
                print("  Signal: NEUTRAL")
    
    # Price range analysis
    high_7d = df['h'].max()
    low_7d = df['l'].min()
    range_7d = ((high_7d - low_7d) / low_7d) * 100
    
    print(f"\n📉 PRICE RANGE ANALYSIS (7-Day):")
    print(f"  High: ${high_7d:.8f}")
    print(f"  Low: ${low_7d:.8f}")
    print(f"  Range: {range_7d:.2f}%")
    print(f"  Current position: {((current_price - low_7d) / (high_7d - low_7d) * 100):.1f}% from low")
    
    # Volume statistics
    avg_volume = df['volume_usd'].mean()
    median_volume = df['volume_usd'].median()
    std_volume = df['volume_usd'].std()
    
    print(f"\n📊 VOLUME STATISTICS:")
    print(f"  Average hourly: ${avg_volume:,.2f}")
    print(f"  Median hourly: ${median_volume:,.2f}")
    print(f"  Std deviation: ${std_volume:,.2f}")
    
    # Volume spike analysis
    spike_threshold_2sigma = avg_volume + (2 * std_volume)
    spike_threshold_3sigma = avg_volume + (3 * std_volume)
    
    print(f"\n🎯 VOLUME SPIKE THRESHOLDS:")
    print(f"  2σ threshold: ${spike_threshold_2sigma:,.2f} ({spike_threshold_2sigma/avg_volume:.1f}x average)")
    print(f"  3σ threshold: ${spike_threshold_3sigma:,.2f} ({spike_threshold_3sigma/avg_volume:.1f}x average)")
    
    # Find volume spikes
    df['volume_spike_2s'] = df['volume_usd'] > spike_threshold_2sigma
    df['volume_spike_3s'] = df['volume_usd'] > spike_threshold_3sigma
    df['price_change'] = df['c'].pct_change()
    df['price_down'] = df['price_change'] < 0
    
    # Buy signals
    df['buy_signal_2s'] = df['volume_spike_2s'] & df['price_down']
    df['buy_signal_3s'] = df['volume_spike_3s'] & df['price_down']
    
    print(f"\n📈 SIGNAL ANALYSIS (Last {days_analyzed} days):")
    print(f"  2σ volume spikes: {df['volume_spike_2s'].sum()} ({df['volume_spike_2s'].sum()/len(df)*100:.1f}% of time)")
    print(f"  3σ volume spikes: {df['volume_spike_3s'].sum()} ({df['volume_spike_3s'].sum()/len(df)*100:.1f}% of time)")
    print(f"  Buy signals (2σ + price down): {df['buy_signal_2s'].sum()}")
    print(f"  Strong buy signals (3σ + price down): {df['buy_signal_3s'].sum()}")
    
    # Daily summary
    df['date'] = df['datetime'].dt.date
    daily_volumes = df.groupby('date')['volume_usd'].sum()
    daily_highs = df.groupby('date')['h'].max()
    daily_lows = df.groupby('date')['l'].min()
    daily_closes = df.groupby('date')['c'].last()
    daily_opens = df.groupby('date')['o'].first()
    
    print("\n📅 DAILY SUMMARY:")
    print("-" * 80)
    print(f"{'Date':<12} {'Open':<10} {'High':<10} {'Low':<10} {'Close':<10} {'Volume (USD)':<15} {'Change':<8}")
    print("-" * 80)
    for date in daily_volumes.index:
        daily_change = ((daily_closes[date] - daily_opens[date]) / daily_opens[date] * 100)
        color = 'green' if daily_change >= 0 else 'red'
        change_str = colored(f"{daily_change:+.2f}%", color)
        print(f"{str(date):<12} ${daily_opens[date]:<9.6f} ${daily_highs[date]:<9.6f} "
              f"${daily_lows[date]:<9.6f} ${daily_closes[date]:<9.6f} ${daily_volumes[date]:>13,.0f} {change_str}")
    
    # Hourly patterns
    hourly_avg = df.groupby('hour')['volume_usd'].agg(['mean', 'std', 'count'])
    hourly_avg = hourly_avg.sort_values('mean', ascending=False)
    
    print("\n🕐 TOP TRADING HOURS (UTC):")
    print("-" * 50)
    print(f"{'Hour':<6} {'Avg Volume':<15} {'Activity':<20}")
    print("-" * 50)
    for hour, row in hourly_avg.head(10).iterrows():
        bar_length = int(row['mean'] / avg_volume * 15)
        bar = '█' * bar_length
        print(f"{hour:02d}:00  ${row['mean']:>12,.0f}  {bar}")
    
    # Recent volume spikes
    recent_spikes_2s = df[df['volume_spike_2s']].tail(10)
    if not recent_spikes_2s.empty:
        print("\n🔥 RECENT VOLUME SPIKES (2σ):")
        print("-" * 70)
        for _, row in recent_spikes_2s.iterrows():
            price_change_str = colored(f"{row['price_change']*100:+.1f}%", 'red' if row['price_down'] else 'green')
            signal = colored("BUY SIGNAL", "green", attrs=['bold']) if row['buy_signal_2s'] else ""
            print(f"  {row['datetime'].strftime('%Y-%m-%d %H:%M')}  Vol: ${row['volume_usd']:>10,.0f}  "
                  f"Price: ${row['c']:.8f}  {price_change_str} {signal}")
    
    # Volatility analysis
    hourly_returns = df['c'].pct_change().dropna()
    volatility = hourly_returns.std() * np.sqrt(24)  # Daily volatility
    
    print(f"\n📊 VOLATILITY METRICS:")
    print(f"  Hourly volatility: {hourly_returns.std()*100:.2f}%")
    print(f"  Daily volatility (annualized): {volatility*100:.2f}%")
    print(f"  Max hourly gain: {hourly_returns.max()*100:.2f}%")
    print(f"  Max hourly loss: {hourly_returns.min()*100:.2f}%")
    
    # Accumulation strategy analysis
    print(f"\n💰 ACCUMULATION STRATEGY ANALYSIS:")
    
    # Calculate how many times we would have bought
    below_sma_hours = 0
    if len(df) >= 20:
        for i in range(20, len(df)):
            window_sma = df.iloc[i-20:i]['c'].mean()
            if df.iloc[i]['c'] < window_sma:
                below_sma_hours += 1
    
    if below_sma_hours > 0:
        # Below SMA accumulation
        buys_below_sma = below_sma_hours // 3  # Every 15 minutes = 4 per hour, but checking hourly data
        amount_below_sma = buys_below_sma * 5  # $5 per buy
        print(f"  Hours below 20-SMA: {below_sma_hours} ({below_sma_hours/len(df)*100:.1f}% of time)")
        print(f"  Est. buys below SMA: {buys_below_sma}")
        print(f"  Est. spent below SMA: ${amount_below_sma}")
    
    # Above SMA selective buys
    near_low_count = 0
    if len(df) >= 24:
        for i in range(24, len(df)):
            daily_low = df.iloc[i-24:i]['l'].min()
            current = df.iloc[i]['c']
            if current <= daily_low * 1.01:  # Within 1% of daily low
                near_low_count += 1
    
    if near_low_count > 0:
        print(f"  Hours near daily low: {near_low_count}")
        print(f"  Est. buys near lows: {near_low_count // 4}")  # Assume we catch 1/4 of opportunities
        print(f"  Est. spent near lows: ${(near_low_count // 4) * 50}")
    
    # Backtesting results
    print(f"\n🎯 STRATEGY RECOMMENDATIONS:")
    print(f"  Current market: {'ACCUMULATION ZONE' if current_price < sma_20 else 'SELECTIVE ZONE'}" if 'sma_20' in locals() else "")
    print(f"  Suggested action: {'Aggressive DCA' if current_price < sma_20 else 'Wait for daily lows'}" if 'sma_20' in locals() else "Check SMA position")
    print(f"  Volume trend: {'High activity' if df.tail(24)['volume_usd'].mean() > avg_volume else 'Low activity'}")
    
    # Risk metrics
    max_drawdown = ((df['c'].max() - df['c'].min()) / df['c'].max()) * 100
    print(f"\n⚠️ RISK METRICS:")
    print(f"  Max drawdown (7d): {max_drawdown:.2f}%")
    print(f"  Current drawdown from high: {((high_7d - current_price) / high_7d * 100):.2f}%")
    
    # Trading hours recommendation (convert UTC to ET)
    best_hours_utc = hourly_avg.head(5).index.tolist()
    best_hours_et = [(h - 5) % 24 for h in best_hours_utc]  # UTC to ET conversion
    print(f"\n⏰ BEST TRADING HOURS:")
    print(f"  UTC: {', '.join([f'{h:02d}:00' for h in best_hours_utc])}")
    print(f"  ET: {', '.join([f'{h:02d}:00' for h in best_hours_et])}")
    
    return df

def main():
    """
    Main analysis function
    """
    print("\n" + "="*60)
    cprint("HOUSECOIN ADVANCED ANALYSIS TOOL", "yellow", attrs=['bold'])
    print("="*60)
    print("\n🔍 Fetching Housecoin data from BirdEye...")
    
    # Analyze last 7 days of hourly data
    days_analyzed = 7
    df = get_token_history(HOUSECOIN_ADDRESS, time_frame='1H', days_back=days_analyzed)
    
    if df is not None:
        analyzed_df = analyze_volume_patterns(df, days_analyzed)
        
        # Save to CSV for further analysis
        output_file = 'housecoin_analysis_report.csv'
        if analyzed_df is not None:
            analyzed_df.to_csv(output_file, index=False)
            print(f"\n💾 Full data saved to {output_file}")
        
        print("\n" + "="*60)
        print("Analysis complete! Review the data above for insights.")
        print("\n⚠️ DISCLAIMER: This is analysis only - NOT financial advice!")
        print("Always DYOR and never invest more than you can afford to lose.")
        print("="*60)
    else:
        print("❌ Failed to fetch data. Please check your API key and connection.")

if __name__ == "__main__":
    main()