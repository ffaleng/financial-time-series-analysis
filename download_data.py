import yfinance as yf

stock = yf.Ticker("AAPL")

df = stock.history(
    start="2021-01-01",
    end="2026-01-01",
    interval="1d",
    auto_adjust=True
)

# print(df.head())
# print(df.shape)
df = df[["Open", "High", "Low", "Close", "Volume"]]
df.index = df.index.strftime("%Y-%m-%d")
print(df.head(5))
print(df.shape)
df.to_csv("data/AAPL_prices.csv")