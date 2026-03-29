import yfinance as yf
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.metrics import mean_squared_error
from sklearn.ensemble import RandomForestRegressor
import xgboost as xgb

def fetch_data():
    print("Fetching S&P 500 data...")
    stock_data = yf.download('^GSPC', start='2021-01-01', end='2025-12-31')
    return stock_data

def preprocess_data(df):
    """
    Preprocess data for prediction. We will use historical prices 
    to predict the next day's 'Close' price.
    """
    df = df.copy()
    
    # Use lagged 'Close' prices as features to avoid look-ahead bias
    df['Close_Lag1'] = df['Close'].shift(1)
    df['Close_Lag2'] = df['Close'].shift(2)
    df['Close_Lag3'] = df['Close'].shift(3)
    
    # Using multiple features could be beneficial
    # Example: Simple Moving Average
    df['SMA_5'] = df['Close'].rolling(window=5).mean().shift(1)
    df['SMA_10'] = df['Close'].rolling(window=10).mean().shift(1)
    
    # Drop NaNs resulting from shift/rolling
    df.dropna(inplace=True)
    
    # Our target is today's Close price
    # Features are past prices and indicators
    features = ['Close_Lag1', 'Close_Lag2', 'Close_Lag3', 'SMA_5', 'SMA_10']
    X = df[features]
    y = df['Close']
    
    return X, y, df

def main():
    # 1. Fetch Data
    df = fetch_data()
    
    # Handle multi-level columns if yfinance returns them
    if isinstance(df.columns, pd.MultiIndex):
        # We only care about the ^GSPC data, so we drop the ticker level
        df.columns = df.columns.get_level_values(0)
    
    # 2. Preprocess Data
    X, y, full_df = preprocess_data(df)
    
    # 3. Chronological Split (Train: 2021 - 2024, Test: 2025)
    print("Splitting data chronologically...")
    train_mask = (X.index >= '2021-01-01') & (X.index <= '2024-12-31')
    test_mask = (X.index >= '2025-01-01') & (X.index <= '2025-12-31')
    
    X_train, y_train = X.loc[train_mask], y.loc[train_mask]
    X_test, y_test   = X.loc[test_mask], y.loc[test_mask]
    
    # Display split sizes
    print(f"Training set size: {len(X_train)}")
    print(f"Testing set size: {len(X_test)}")
    
    if len(X_test) == 0:
        print("Warning: Testing set is empty! Make sure data for 2025 exists.")

    # 4. Model Training
    print("Training XGBoost Regressor...")
    xgb_model = xgb.XGBRegressor(n_estimators=100, learning_rate=0.1, random_state=42)
    xgb_model.fit(X_train, y_train)
    
    print("Training Random Forest Regressor...")
    rf_model = RandomForestRegressor(n_estimators=100, random_state=42)
    rf_model.fit(X_train, y_train)
    
    # 5. Evaluation
    rf_preds = rf_model.predict(X_test)
    xgb_preds = xgb_model.predict(X_test)
    
    rf_mse = mean_squared_error(y_test, rf_preds)
    xgb_mse = mean_squared_error(y_test, xgb_preds)
    
    print(f"\n--- Results ---")
    print(f"Random Forest MSE: {rf_mse:.2f}")
    print(f"XGBoost MSE:       {xgb_mse:.2f}")
    
    # 6. Visualization
    plt.figure(figsize=(14, 7))
    plt.plot(y_test.index, y_test.values, label='Actual Price', color='blue', linewidth=2)
    plt.plot(y_test.index, rf_preds, label=f'Random Forest (MSE: {rf_mse:.0f})', color='green', linestyle='dashed')
    plt.plot(y_test.index, xgb_preds, label=f'XGBoost (MSE: {xgb_mse:.0f})', color='red', linestyle='dotted')
    
    plt.title('S&P 500 (^GSPC) Stock Price Prediction (2025)', fontsize=16)
    plt.xlabel('Date', fontsize=12)
    plt.ylabel('Price (USD)', fontsize=12)
    plt.legend()
    plt.grid(True)
    
    # Save the figure
    plot_filename = "actual_vs_predicted.png"
    plt.savefig(plot_filename)
    print(f"\nVisualization saved to {plot_filename}")

if __name__ == "__main__":
    main()
