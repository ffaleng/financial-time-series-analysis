import pandas as pd
import numpy as np
import matplotlib.pyplot as plt


# 1. Load data
df = pd.read_csv("data/AAPL_prices.csv")


# 2. Prepare time-series data
df["Date"] = pd.to_datetime(df["Date"])

df = df.sort_values("Date")
df = df.set_index("Date")

print("Data Shape:", df.shape)
print("Missing Values:")
print(df.isna().sum())

print("Duplicate Dates:", df.index.duplicated().sum())

print("Start Date:", df.index.min())
print("End Date:", df.index.max())


# 3. Calculate returns and risk metrics
df["Daily_Return"] = df["Close"].pct_change()

df["Cumulative_Return"] = (1 + df["Daily_Return"]).cumprod() - 1

df["Cumulative_Return"] = df["Cumulative_Return"].fillna(0)

daily_volatility = df["Daily_Return"].std()

annualized_volatility = daily_volatility * np.sqrt(252)

df["Peak"] = df["Close"].cummax()

df["Drawdown"] = df["Close"] / df["Peak"] - 1

max_drawdown = df["Drawdown"].min()



# 4. Calculate rolling statistics
df["Rolling_Mean_3"] = df["Close"].rolling(window=3).mean()

df["Rolling_Vol_3"] = df["Daily_Return"].rolling(window=3).std()



# 5. Backtest strategy and calculate risk metrics

df["Signal"] = (df["Close"] > df["Rolling_Mean_3"]).astype(int)
df["Close_Position"] = df["Signal"].shift(1).fillna(0)
df["Turnover"] = df["Close_Position"].diff().abs().fillna(0)

total_trades = df["Turnover"].sum()
transaction_cost_rate = 0.001
df["Trading_Cost"] = df["Turnover"] * transaction_cost_rate

df["Position"] = df["Signal"].shift(2)
df["Position"] = df["Position"].fillna(0)

df["Strategy_Return"] = df["Position"] * df["Daily_Return"]
df["Net_Strategy_Return"] = df["Strategy_Return"] - df["Trading_Cost"]

df["Strategy_Cumulative_Return"] = (1 + df["Strategy_Return"]).cumprod() - 1
df["Strategy_Cumulative_Return"] = df["Strategy_Cumulative_Return"].fillna(0)

df["Net_Strategy_Cumulative_Return"] = (1 + df["Net_Strategy_Return"]).cumprod() - 1
df["Net_Strategy_Cumulative_Return"] =  df["Net_Strategy_Cumulative_Return"].fillna(0)

strategy_daily_volatility = df["Strategy_Return"].std()
strategy_annualized_volatility = strategy_daily_volatility * np.sqrt(252)
net_strategy_daily_volatility = df["Net_Strategy_Return"].std()
net_strategy_annualized_volatility = net_strategy_daily_volatility * np.sqrt(252)

df["Strategy_Equity"] = 1 + df["Strategy_Cumulative_Return"]
df["Strategy_Peak"] = df["Strategy_Equity"].cummax()
df["Strategy_Drawdown"] = df["Strategy_Equity"] / df["Strategy_Peak"] - 1
strategy_max_drawdown = df["Strategy_Drawdown"].min()

df["Net_Strategy_Equity"] = 1 + df["Net_Strategy_Cumulative_Return"]
df["Net_Strategy_Peak"] = df["Net_Strategy_Equity"].cummax()
df["Net_Strategy_Drawdown"] = df["Net_Strategy_Equity"] / df["Net_Strategy_Peak"] - 1
net_strategy_max_drawdown = df["Net_Strategy_Drawdown"].min()

# 6. Create visualizations
plt.figure()

df["Close"].plot(title="Closing Price")

plt.xlabel("Date")
plt.ylabel("Price")
plt.tight_layout()

plt.savefig("figures/closing price.png")
plt.show()

plt.figure()

df["Close"].plot(label="Close")
df["Rolling_Mean_3"].plot(label="3-Day Rolling Mean")

plt.title("Closing Price and 3-Day Rolling Mean")
plt.xlabel("Date")
plt.ylabel("Price")
plt.legend()
plt.tight_layout()

plt.savefig("figures/close_and_rolling_mean.png")
plt.show()

# Plot strategy comparison
plt.figure()

df["Cumulative_Return"].plot(label="Buy & Hold")
df["Strategy_Cumulative_Return"].plot(label="Gross Strategy")
df["Net_Strategy_Cumulative_Return"].plot(label="Net Strategy")

plt.title("Buy & Hold vs Strategy")
plt.xlabel("Date")
plt.ylabel("Cumulative Return")
plt.legend()
plt.tight_layout()

plt.savefig("figures/strategy_comparison.png")
plt.show()



# 7. Create summary and save outputs
total_return = df["Cumulative_Return"].iloc[-1]
strategy_total_return = df["Strategy_Cumulative_Return"].iloc[-1]
net_strategy_total_return =  df["Net_Strategy_Cumulative_Return"].iloc[-1]

summary = {
    "Buy & Hold Return": total_return,
    "Strategy Return": strategy_total_return,
    "Buy & Hold Annualized Volatility": annualized_volatility,
    "Strategy Annualized Volatility": strategy_annualized_volatility,
    "Buy & Hold Max Drawdown": max_drawdown,
    "Strategy Max Drawdown": strategy_max_drawdown,
    "Net Strategy Return": net_strategy_total_return,
    "Total Trades": total_trades,
    "Transaction Cost Rate": transaction_cost_rate,
    "Net Strategy Annualized Volatility": net_strategy_annualized_volatility,
    "Net Strategy Max Drawdown": net_strategy_max_drawdown,
}


summary_df = pd.DataFrame([summary])
print(summary_df.to_string(index=False))

summary_df.to_csv("outputs/summary.csv", index=False)
df.to_csv("outputs/processed_prices.csv")
