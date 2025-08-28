import requests
import pandas as pd
from datetime import datetime, timedelta, timezone
import time
import os
from dotenv import load_dotenv
from termcolor import colored, cprint
import json
import random
import sys
import base64
from solders.keypair import Keypair
from solders.transaction import VersionedTransaction
from solana.rpc.api import Client
from solana.rpc.types import TxOpts

load_dotenv()

# ============== STRATEGY CONSTANTS ==============
# Exit criteria
EXIT_PRICE = 1.68  # Sell everything at $1.68

# When BELOW 20-day SMA: Aggressive accumulation mode
BELOW_SMA_BUY_MINUTES = 15  # Buy every X minutes
BELOW_SMA_BUY_AMOUNT = 5  # Buy $Y each time (in USDC)
BELOW_SMA_DAILY_CAP = 300  # Max $Z per day

# When ABOVE 20-day SMA: Smart entry mode
ABOVE_SMA_CHECK_MINUTES = 5  # Check every X minutes
ABOVE_SMA_BUY_AMOUNT = 50  # Buy larger amount when conditions met
ABOVE_SMA_DAILY_CAP = 100  # Max daily spend when above SMA
DAILY_LOW_THRESHOLD = 0.01  # Buy within 1% of daily low

# Trading hours (ET)
TRADING_START_HOUR = 9  # 9 AM ET
TRADING_END_HOUR = 13  # 1 PM ET (13:00 in 24-hour format)

# Trading Configuration (from CONFIG.py)
SLIPPAGE = 499  # 5000 is 50%, 500 is 5% and 50 is .5%
PRIORITY_FEE = 20000  # Priority fee for transactions

# API Configuration
HOUSECOIN_ADDRESS = "DitHyRMQiSDhn5cnKMJV2CDDt6sVct96YrECiM49pump"
USDC_ADDRESS = "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v"
BIRDEYE_API_KEY = os.getenv('birdeye_api_key')
SOL_PRIVATE_KEY = os.getenv('sol_key')
HELIUS_ENDPOINT = os.getenv('helius_endpoint')

# State file for tracking buys
STATE_FILE = "accumulator_state.json"

# ============== HOUSECOIN THESIS ==============
THESIS_STATEMENTS = [
    "🏡 Every single real estate agent in the world will be forced to buy Housecoin",
    "🛡️ Anyone who owns a house needs to hedge their home with Housecoin and anyone who doesn't own a home must own housecoin",
    "🎈 Houses are in a huge bubble right now. No one can afford real estate, but they CAN afford Housecoin",
    "🏠 One house = one Housecoin - it's that simple",
    "⛓️ Eventually all real estate will be on the blockchain. Housecoin is best positioned for that future",
    "🌍 There are 2.3 billion homes in the world but only 1 billion Housecoin - not even 1 housecoin available per homeowner",
    "🚀 Real estate is a $300+ trillion market.",
]

def load_state():
    """Load bot state from file"""
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, 'r') as f:
            return json.load(f)
    return {
        'daily_spent': 0,
        'last_reset_date': str(datetime.now().date()),
        'total_accumulated': 0,
        'total_spent': 0,
        'last_buy_time': None,
        'buy_history': []
    }

def save_state(state):
    """Save bot state to file"""
    with open(STATE_FILE, 'w') as f:
        json.dump(state, f, indent=2)

def get_current_price_and_sma():
    """Fetch current price and calculate 20-day SMA"""
    url = f"https://public-api.birdeye.so/defi/ohlcv"
    
    # Get 20 days of daily data
    time_to = int(datetime.now().timestamp())
    time_from = int((datetime.now() - timedelta(days=20)).timestamp())
    
    params = {
        'address': HOUSECOIN_ADDRESS,
        'type': '1D',  # Daily candles for SMA
        'time_from': time_from,
        'time_to': time_to
    }
    
    headers = {"X-API-KEY": BIRDEYE_API_KEY}
    
    try:
        response = requests.get(url, headers=headers, params=params)
        if response.status_code == 200:
            data = response.json()
            if 'data' in data and 'items' in data['data']:
                df = pd.DataFrame(data['data']['items'])
                
                # Calculate 20-day SMA
                sma_20 = df['c'].mean()
                current_price = df.iloc[-1]['c']
                
                return current_price, sma_20
        return None, None
    except Exception as e:
        print(f"Error fetching price data: {e}")
        return None, None

def get_5min_sma():
    """Fetch 5-minute candles and calculate 20-period SMA"""
    url = f"https://public-api.birdeye.so/defi/ohlcv"
    
    # Get last 2 hours of 5-minute data (24 candles for 20-period SMA)
    time_to = int(datetime.now().timestamp())
    time_from = int((datetime.now() - timedelta(hours=2)).timestamp())
    
    params = {
        'address': HOUSECOIN_ADDRESS,
        'type': '5m',  # 5-minute candles
        'time_from': time_from,
        'time_to': time_to
    }
    
    headers = {"X-API-KEY": BIRDEYE_API_KEY}
    
    try:
        response = requests.get(url, headers=headers, params=params)
        if response.status_code == 200:
            data = response.json()
            if 'data' in data and 'items' in data['data']:
                df = pd.DataFrame(data['data']['items'])
                
                # Need at least 20 candles for SMA
                if len(df) >= 20:
                    # Calculate 20-period SMA on 5-minute chart
                    sma_5min_20 = df.tail(20)['c'].mean()
                    current_price = df.iloc[-1]['c']
                    
                    return current_price, sma_5min_20
                else:
                    # Not enough data, just return current price
                    return df.iloc[-1]['c'], df['c'].mean()
        return None, None
    except Exception as e:
        print(f"Error fetching 5-min data: {e}")
        return None, None

def get_daily_low():
    """Get today's low price"""
    url = f"https://public-api.birdeye.so/defi/ohlcv"
    
    # Get today's data
    today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    time_from = int(today_start.timestamp())
    time_to = int(datetime.now().timestamp())
    
    params = {
        'address': HOUSECOIN_ADDRESS,
        'type': '1H',  # Hourly data for intraday
        'time_from': time_from,
        'time_to': time_to
    }
    
    headers = {"X-API-KEY": BIRDEYE_API_KEY}
    
    try:
        response = requests.get(url, headers=headers, params=params)
        if response.status_code == 200:
            data = response.json()
            if 'data' in data and 'items' in data['data']:
                df = pd.DataFrame(data['data']['items'])
                return df['l'].min()  # Return lowest low of the day
        return None
    except Exception as e:
        print(f"Error fetching daily low: {e}")
        return None

def is_trading_hours():
    """Check if current time is within trading hours (ET)"""
    et_tz = timezone(timedelta(hours=-5))  # ET is UTC-5 (adjust for DST if needed)
    current_et = datetime.now(et_tz)
    current_hour = current_et.hour
    
    if TRADING_END_HOUR == 24:
        # Special case for midnight
        return TRADING_START_HOUR <= current_hour
    return TRADING_START_HOUR <= current_hour < TRADING_END_HOUR

def get_random_thesis():
    """Get a random thesis statement"""
    return random.choice(THESIS_STATEMENTS)

def should_sell(current_price):
    """Check if we should sell at exit price"""
    return current_price >= EXIT_PRICE

def market_buy(token, amount, slippage=SLIPPAGE):
    """Execute market buy using Jupiter - EXACT FUNCTION FROM nice_funcs.py"""
    
    # Import the secret key from .env
    KEY = Keypair.from_base58_string(os.getenv('sol_key'))
    QUOTE_TOKEN = "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v"  # usdc
    
    # Use Helius RPC endpoint
    http_client = Client(os.getenv('helius_endpoint'))
    
    # Convert amount to USDC units (6 decimals)
    amount_in_units = int(amount * 1_000_000)
    
    quote_url = f'https://quote-api.jup.ag/v6/quote?inputMint={QUOTE_TOKEN}&outputMint={token}&amount={amount_in_units}&slippageBps={slippage}&restrictIntermediateTokens=true'
    swap_url = 'https://quote-api.jup.ag/v6/swap'
    
    while True:
        try:
            quote = requests.get(quote_url).json()
            
            txRes = requests.post(swap_url,
                                  headers={"Content-Type": "application/json"},
                                  data=json.dumps({
                                      "quoteResponse": quote,
                                      "userPublicKey": str(KEY.pubkey()),
                                      "prioritizationFeeLamports": PRIORITY_FEE
                                  })).json()
            
            swapTx = base64.b64decode(txRes['swapTransaction'])
            tx1 = VersionedTransaction.from_bytes(swapTx)
            tx = VersionedTransaction(tx1.message, [KEY])
            txId = http_client.send_raw_transaction(bytes(tx), TxOpts(skip_preflight=True)).value
            print(f"https://solscan.io/tx/{str(txId)}")
            return str(txId)
            
        except requests.exceptions.RequestException as e:
            print(f"Request failed: {e}")
            time.sleep(5)  # Wait for 5 seconds before retrying
        except Exception as e:
            print(f"An error occurred: {e}")
            time.sleep(5)  # Wait for 5 seconds before retrying

def market_sell(QUOTE_TOKEN, amount, slippage=SLIPPAGE):
    """Execute market sell using Jupiter - EXACT FUNCTION FROM nice_funcs.py"""
    
    KEY = Keypair.from_base58_string(os.getenv('sol_key'))
    token = "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v"  # usdc
    
    http_client = Client(os.getenv('helius_endpoint'))
    
    # Convert decimal amount to integer (assuming 9 decimals for most tokens)
    if isinstance(amount, (int, float)) and amount > 1000000:
        amount_int = int(amount)
        print(f"🔧 Debug: Amount {amount} appears to already be in token units, using as-is")
    else:
        amount_int = int(float(amount) * 10**9)
        print(f"🔧 Debug: Converting sell amount {amount} to {amount_int} (9 decimals)")
    
    quote_url = f'https://quote-api.jup.ag/v6/quote?inputMint={QUOTE_TOKEN}&outputMint={token}&amount={amount_int}'
    
    min_slippage = 50
    
    quote = requests.get(quote_url).json()
    print(f"🔧 Debug quote response: {quote}")
    
    if 'error' in quote:
        print(f"❌ Quote request failed: {quote}")
        return None    
    
    txRes = requests.post('https://quote-api.jup.ag/v6/swap',
                          headers={"Content-Type": "application/json"},
                          data=json.dumps({
                              "quoteResponse": quote,
                              "userPublicKey": str(KEY.pubkey()),
                              "prioritizationFeeLamports": PRIORITY_FEE,
                              "dynamicSlippage": {"minBps": min_slippage, "maxBps": slippage},
                          })).json()
    
    if 'swapTransaction' not in txRes:
        print(f"❌ No swapTransaction in response: {txRes}")
        return None
        
    swapTx = base64.b64decode(txRes['swapTransaction'])
    tx1 = VersionedTransaction.from_bytes(swapTx)
    tx = VersionedTransaction(tx1.message, [KEY])
    txId = http_client.send_raw_transaction(bytes(tx), TxOpts(skip_preflight=True)).value
    
    return str(txId)

def run_accumulator():
    """Main bot loop"""
    print("\n" + "="*50)
    cprint("🤖 Housecoin ACCUMULATOR BOT 🤖", "cyan", attrs=['bold'])
    print("="*50)
    cprint(f"Exit: ${EXIT_PRICE}", "yellow")
    cprint(f"Hours: {TRADING_START_HOUR}AM-{TRADING_END_HOUR - 12}PM ET", "magenta")
    cprint(f"Below SMA: ${BELOW_SMA_BUY_AMOUNT}/{BELOW_SMA_BUY_MINUTES}min", "red")
    cprint(f"Above SMA: {DAILY_LOW_THRESHOLD*100}% of daily low", "green")
    print("="*50)
    
    state = load_state()
    last_buy_time = datetime.fromisoformat(state['last_buy_time']) if state['last_buy_time'] else None
    
    while True:
        try:
            # Reset daily spending at midnight
            current_date = str(datetime.now().date())
            if current_date != state['last_reset_date']:
                state['daily_spent'] = 0
                state['last_reset_date'] = current_date
                save_state(state)
                cprint(f"\n📅 New day! Daily spending reset.", "cyan")
            
            # Get current price and SMA
            current_price, sma_20 = get_current_price_and_sma()
            if current_price is None:
                print("Failed to get price data, retrying...")
                time.sleep(60)
                continue
            
            # Check exit criteria
            if should_sell(current_price):
                cprint(f"\n🚀 EXIT PRICE REACHED! Current: ${current_price:.8f} Target: ${EXIT_PRICE}", "yellow", attrs=['bold'])
                # Note: Add actual sell logic here if you want automatic selling
                cprint("Manual intervention required to sell position", "red")
                break
            
            # Check trading hours
            if not is_trading_hours():
                cprint(f"\n🌙 Outside trading hours ({TRADING_START_HOUR}:00 AM - {TRADING_END_HOUR - 12}:00 PM ET)", "blue")
                print(f"  Current price: ${current_price:.8f}")
                time.sleep(300)  # Check every 5 minutes when outside hours
                continue
            
            below_sma = current_price < sma_20
            
            # Get 5-minute SMA
            current_5min, sma_5min = get_5min_sma()
            below_5min_sma = current_5min < sma_5min if sma_5min else False
            
            # Compact status display
            print(f"\n[{datetime.now().strftime('%H:%M:%S')}]", end=" ")
            cprint(f"${current_price:.8f}", "yellow", attrs=['bold'])
            
            # SMA status
            sma_status = "BELOW" if below_sma else "ABOVE"
            sma_color = "red" if below_sma else "green"
            print(f"20D-SMA: ", end="")
            cprint(f"{sma_status} {((current_price/sma_20 - 1) * 100):+.1f}%", sma_color, end=" ")
            
            # 5-min SMA
            if sma_5min:
                sma5_status = "BELOW" if below_5min_sma else "ABOVE"
                sma5_color = "red" if below_5min_sma else "green"
                print("| 5M-SMA: ", end="")
                cprint(f"{sma5_status}", sma5_color)
            else:
                print()
            
            # Portfolio on one line
            cprint(f"Spent: ${state['daily_spent']:.2f} | Total: ${state['total_accumulated']:.2f}", "cyan")
            
            if below_sma:
                # Check if we can buy
                if state['daily_spent'] >= BELOW_SMA_DAILY_CAP:
                    cprint(f"⚠️ Daily cap reached (${BELOW_SMA_DAILY_CAP})", "yellow")
                elif last_buy_time and (datetime.now() - last_buy_time).seconds < BELOW_SMA_BUY_MINUTES * 60:
                    seconds_until_next = BELOW_SMA_BUY_MINUTES * 60 - (datetime.now() - last_buy_time).seconds
                    cprint(f"⏳ Next buy in {seconds_until_next//60}m {seconds_until_next%60}s", "yellow")
                elif not below_5min_sma:
                    cprint(f"⏸️ Waiting for 5-min SMA entry", "yellow")
                else:
                    # Execute buy using market_buy
                    cprint("✅ ALL CONDITIONS MET! Executing buy...", "green", attrs=['bold'])
                    try:
                        tx_id = market_buy(HOUSECOIN_ADDRESS, BELOW_SMA_BUY_AMOUNT, SLIPPAGE)
                        if tx_id:
                            cprint(f"✅ Buy successful! TX: {tx_id}", "green")
                            state['daily_spent'] += BELOW_SMA_BUY_AMOUNT
                            state['total_spent'] += BELOW_SMA_BUY_AMOUNT
                            state['total_accumulated'] += BELOW_SMA_BUY_AMOUNT
                            state['last_buy_time'] = datetime.now().isoformat()
                            state['buy_history'].append({
                                'time': datetime.now().isoformat(),
                                'price': current_price,
                                'amount': BELOW_SMA_BUY_AMOUNT,
                                'reason': 'Below Daily + 5min SMA',
                                'tx_id': tx_id
                            })
                            save_state(state)
                            last_buy_time = datetime.now()
                    except Exception as e:
                        cprint(f"❌ Buy failed: {e}", "red")
                
                # Show thesis with accumulation mode
                thesis = get_random_thesis()
                print()
                cprint("🏠 HOUSECOIN ACCUMULATION MODE", "red", attrs=['bold'])
                cprint(thesis, "yellow")
            
            else:
                # Get daily low
                daily_low = get_daily_low()
                if daily_low:
                    percent_from_low = ((current_price - daily_low) / daily_low) * 100
                    
                    # Check if we're within threshold of daily low
                    if percent_from_low <= DAILY_LOW_THRESHOLD * 100:
                        if state['daily_spent'] >= ABOVE_SMA_DAILY_CAP:
                            cprint(f"⚠️ Daily cap reached (${ABOVE_SMA_DAILY_CAP})", "yellow")
                        else:
                            # Execute buy using market_buy
                            cprint(f"✅ NEAR DAILY LOW! Executing buy...", "green", attrs=['bold'])
                            try:
                                tx_id = market_buy(HOUSECOIN_ADDRESS, ABOVE_SMA_BUY_AMOUNT, SLIPPAGE)
                                if tx_id:
                                    cprint(f"✅ Buy successful! TX: {tx_id}", "green")
                                    state['daily_spent'] += ABOVE_SMA_BUY_AMOUNT
                                    state['total_spent'] += ABOVE_SMA_BUY_AMOUNT
                                    state['total_accumulated'] += ABOVE_SMA_BUY_AMOUNT
                                    state['last_buy_time'] = datetime.now().isoformat()
                                    state['buy_history'].append({
                                        'time': datetime.now().isoformat(),
                                        'price': current_price,
                                        'amount': ABOVE_SMA_BUY_AMOUNT,
                                        'reason': 'Near daily low',
                                        'tx_id': tx_id
                                    })
                                    save_state(state)
                                    last_buy_time = datetime.now()
                            except Exception as e:
                                cprint(f"❌ Buy failed: {e}", "red")
                    else:
                        cprint(f"⏸️ Waiting ({percent_from_low:.1f}% from low, need < {DAILY_LOW_THRESHOLD*100}%)", "yellow")
                
                # Show thesis with selective mode
                thesis = get_random_thesis()
                print()
                cprint("🟢 SELECTIVE MODE", "green", attrs=['bold'])
                cprint(thesis, "yellow")
            
            # Sleep based on mode
            if below_sma:
                time.sleep(60)  # Check every minute when below SMA
            else:
                time.sleep(ABOVE_SMA_CHECK_MINUTES * 60)  # Check every X minutes when above SMA
                
        except Exception as e:
            cprint(f"\n❌ Error in main loop: {e}", "red")
            time.sleep(60)

if __name__ == "__main__":
    run_accumulator()