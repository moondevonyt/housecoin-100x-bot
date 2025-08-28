# 🏠 Housecoin Accumulation Bot

**Created by [MoonDev](https://www.youtube.com/@moondevonyt)**

**⚠️ DISCLAIMER: This is NOT financial advice! This is just my wild experimental idea that I'm building in public. I am NOT a financial advisor. This is pure speculation and memecoin gambling. You WILL probably lose money. Only use money you can afford to lose completely!**

## What is This?

This is my personal experimental bot for accumulating Housecoin based on my wild thesis about real estate and crypto. I'm building this in public to share my crazy ideas, NOT to give investment advice. This is essentially gambling on a memecoin with extra steps.

## Strategy Overview: Accumulation Acceleration

**Remember: This is just my experimental strategy, NOT proven or recommended!**

The bot implements what I call "Accumulation Acceleration" - my personal approach to DCA (Dollar Cost Averaging) with some "smart" conditions:

### My Trading Strategy (NOT ADVICE!)

#### Below 20-Day SMA (Aggressive Mode 🔴)
- **My Logic**: When price is below both daily and 5-min SMAs, I think it's oversold
- **What it does**: Buys $5 every 15 minutes
- **Daily Cap**: $300 (to prevent going broke in one day)
- **Risk**: This could buy all the way down to zero!

#### Above 20-Day SMA (Selective Mode 🟢)
- **My Logic**: Only buy near daily lows when price is "healthy"
- **What it does**: Buys $50 when within 1% of daily low
- **Daily Cap**: $100
- **Risk**: Could miss the entire move up!

#### Exit Strategy
- **My Target**: $1.68 (pure hopium)
- **Reality Check**: Will probably never hit this

### Trading Hours
- **Active**: 9 AM - 1 PM ET only
- **Why**: I noticed more volume during these hours (could be wrong!)

## My Housecoin Thesis (Pure Speculation!)

**🚨 These are just my wild ideas - NOT facts or financial advice!**

The bot displays my personal thesis statements about why I'm accumulating (gambling on) Housecoin:

- 🏡 Real estate agents might need Housecoin (probably won't)
- 🛡️ Homeowners could hedge with Housecoin (unlikely but fun to imagine)
- 🎈 Houses are unaffordable, Housecoin is cheap (for a reason!)
- 🏠 One house = one Housecoin (made up tokenomics)
- ⛓️ Real estate on blockchain (pipe dream)
- 🌍 2.3B homes vs 1B Housecoin (meaningless comparison)
- 🚀 $300T market opportunity (0.00000001% chance)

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

## Important Warnings

**🚨 PLEASE READ ALL OF THESE!**

1. **This is NOT financial advice** - I'm just sharing my experiment
2. **You WILL probably lose money** - Memecoins usually go to zero
3. **This is gambling** - Treat it as entertainment, not investing
4. **Use a separate wallet** - Don't risk your main funds
5. **Start VERY small** - Test with $1-5 first
6. **Monitor constantly** - Bugs could drain your wallet
7. **Market can crash** - You could lose everything overnight
8. **No guarantees** - This bot could have bugs
9. **Not professionally audited** - Use at your own risk
10. **I'm not responsible** - For any losses you incur

## My Personal Risk Disclosure

I'm building this in public as an experiment. I am:
- NOT a financial advisor
- NOT recommending you use this
- NOT responsible for your losses
- Just sharing my wild ideas
- Probably going to lose money too

## Technical Details

### APIs Used
- **BirdEye**: Price data (could be wrong)
- **Jupiter**: DEX swaps (could fail)
- **Helius**: RPC endpoint (could go down)

### How It Works
1. Fetches price data every minute
2. Calculates SMAs and conditions
3. Executes buys when conditions met
4. Saves state to JSON
5. Repeats until you're rich or broke (probably broke)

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

*"When you can't afford a house, you probably shouldn't buy Housecoin either... but here we are!"* - My personal motto (not advice!)

**USE AT YOUR OWN RISK - THIS IS NOT FINANCIAL ADVICE!**