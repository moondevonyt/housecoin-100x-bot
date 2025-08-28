# 🏠 Housecoin Accumulation Bot

**Created by [MoonDev](https://www.youtube.com/@moondevonyt)**

**⚠️ DISCLAIMER: This is NOT financial advice! This is just my wild experimental idea that I'm building in public. I am NOT a financial advisor. This is pure speculation and memecoin gambling. You WILL probably lose money. Only use money you can afford to lose completely!**

## What is This?

This is my personal experimental bot for accumulating Housecoin based on my thesis about real estate and crypto. I'm building this in public to share my ideas and code. This is a speculative DCA strategy for a memecoin.

## Strategy Overview: Accumulation Acceleration

The bot implements "Accumulation Acceleration" - an advanced DCA (Dollar Cost Averaging) strategy with smart entry conditions:

### Trading Strategy

#### Below 20-Day SMA (Aggressive Mode 🔴)
- **Logic**: When price is below both daily and 5-min SMAs, it's oversold
- **What it does**: Buys $X every Y minutes (configurable)
- **Daily Cap**: Configurable limit
- **Strategy**: Accumulate aggressively during downtrends

#### Above 20-Day SMA (Selective Mode 🟢)
- **Logic**: Only buy near daily lows when price is trending up
- **What it does**: Buys larger amounts when within X% of daily low (configurable)
- **Daily Cap**: Configurable limit
- **Strategy**: Strategic entries at optimal points

#### Exit Strategy
- **Target**: $1.68 (100x from here - pure hopium!)
- **Auto-notification**: Bot alerts when target is reached

### Trading Hours
- **Active**: 9 AM - 1 PM ET (configurable)
- **Why**: Higher volume during these hours based on analysis

## My Housecoin Thesis

**Note: This is my personal speculation, not financial advice!**

The bot displays rotating thesis statements about why I'm accumulating Housecoin:

- 🏡 Every real estate agent in the world will be forced to buy Housecoin
- 🛡️ Homeowners need to hedge their real estate exposure with Housecoin
- 🎈 Houses are in a bubble - people can't afford real estate, but they CAN afford Housecoin
- 🏠 One house = one Housecoin - simple tokenomics
- ⛓️ All real estate will eventually be on the blockchain
- 🌍 2.3 billion homes vs only 1 billion Housecoin supply
- 🚀 Real estate is a $300+ trillion market - capturing even 0.01% would be massive

## Files in This Repository

### Main Files
- **`main.py`** - The accumulation bot (my gambling machine)
- **`housecoin_analysis.py`** - Market analysis tool (tea leaf reading for crypto)

### Generated Files
- **`accumulator_state.json`** - Tracks all purchases and state
- **`housecoin_analysis_report.csv`** - Output from analysis tool

### Configuration
- **`.env`** - Your API keys (NEVER commit this!)
- **`.gitignore`** - Prevents uploading secrets

## Housecoin Analysis Tool

**Disclaimer: This analysis is just data visualization, NOT trading signals!**

Run comprehensive analysis anytime:
```bash
python housecoin_analysis.py
```

This shows:
- Current price and 24hr change
- Technical indicators (SMA, RSI) - just numbers, not advice!
- Volume patterns and spikes
- Daily OHLCV data
- Best trading hours (based on historical data, not predictive)
- Volatility metrics (showing how risky this is!)
- My accumulation strategy performance
- Risk metrics (spoiler: it's very risky!)

**Remember: Past performance does NOT indicate future results!**

## Installation

**⚠️ By installing this, you acknowledge this is experimental and NOT financial advice!**

### Prerequisites
- Python 3.8+
- Solana wallet with USDC (that you can afford to lose)
- BirdEye API key
- Helius RPC endpoint
- Money you can afford to lose completely

### Setup

1. Clone the repository:
```bash
git clone https://github.com/yourusername/housecoin-100x-bot.git
cd housecoin-100x-bot
```

2. Install dependencies:
```bash
pip install requests pandas python-dotenv termcolor solders solana pandas-ta numpy
```

3. Create `.env` file with your credentials:
```env
# API Keys
birdeye_api_key=your_birdeye_api_key_here
helius_endpoint=your_helius_rpc_endpoint_here

# Wallet (Base58 format) - USE A SEPARATE WALLET!
sol_key=your_solana_private_key_base58_format
```

## Usage

### Run the Bot (At Your Own Risk!)
```bash
python main.py
```

**⚠️ WARNING: This will spend real money on a memecoin!**

The bot displays:
- Current price and SMA positions
- Buy conditions and countdowns
- Daily spending totals
- My random thesis statements (for entertainment)

### Run Analysis
```bash
python housecoin_analysis.py
```

This just shows data - it doesn't make trades or give advice!

## Configuration

Edit these in `main.py` (experiment at your own risk!):

```python
# My personal settings - NOT recommendations!
EXIT_PRICE = 1.68              # My hopium target
BELOW_SMA_BUY_MINUTES = 15     # How often I gamble
BELOW_SMA_BUY_AMOUNT = 5       # How much I gamble
BELOW_SMA_DAILY_CAP = 300      # Max daily loss limit
ABOVE_SMA_BUY_AMOUNT = 50      # Bigger bets near lows
ABOVE_SMA_DAILY_CAP = 100      # Daily limit above SMA
DAILY_LOW_THRESHOLD = 0.01     # 1% from daily low
TRADING_START_HOUR = 9         # 9 AM ET
TRADING_END_HOUR = 13          # 1 PM ET
```

## State Persistence

The bot tracks everything in `accumulator_state.json`:
- Daily spending (resets at midnight)
- Total accumulation
- Complete buy history with TX IDs
- Last buy timestamp

If the bot crashes, just restart - it remembers everything!

## Important Notes

1. **This is NOT financial advice** - Just sharing my experimental bot
2. **High Risk** - Memecoins are extremely volatile
3. **Use a separate wallet** - Don't risk your main funds
4. **Start small** - Test with minimal amounts first
5. **No guarantees** - Use at your own risk

## Risk Disclosure

I'm building this in public as an experiment. I am NOT a financial advisor and this is NOT a recommendation. Use at your own risk.

## Technical Details

### APIs Used
- **BirdEye**: Price data and OHLCV
- **Jupiter**: DEX aggregation for swaps
- **Helius**: RPC endpoint for transactions

### How It Works
1. Fetches price data every minute
2. Calculates SMAs and conditions
3. Executes buys when conditions met
4. Saves state to JSON
5. Continues accumulating based on strategy

## Final Disclaimer

**This is NOT financial advice!** 

I'm just a person on the internet with a wild idea about a memecoin. This entire project is experimental speculation. The "thesis" is just my personal opinion and is probably wrong. Cryptocurrency is extremely volatile and risky. Memecoins are even riskier. You should assume you will lose 100% of any money you put into this.

This bot is provided as-is with no warranties. It could have bugs that lose all your money. It could buy at the worst possible times. The strategy could be completely wrong. 

**Only use money you can afford to lose completely!**

By using this bot, you acknowledge that:
- This is experimental and risky
- You could lose everything
- This is not investment advice
- You are solely responsible for your decisions
- The creator (me) is not liable for any losses

**Remember: This is just my crazy experiment that I'm building in public. It's NOT a recommendation or financial advice. DYOR and be prepared to lose everything!**

## Token Information

- **Token**: Housecoin (a memecoin)
- **Address**: `DitHyRMQiSDhn5cnKMJV2CDDt6sVct96YrECiM49pump`
- **Chain**: Solana
- **Type**: Pump.fun memecoin (extra risky!)

## Support

Check out [MoonDev's YouTube channel](https://www.youtube.com/@moondevonyt) where I build experiments in public.

**Note: This channel is for entertainment and education about coding, NOT financial advice!**

---

*"When you can't afford a house, own Housecoin"*

**USE AT YOUR OWN RISK - THIS IS NOT FINANCIAL ADVICE!**