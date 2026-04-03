import pandas as pd
import numpy as np

# Load data
df = pd.read_csv('data/silver/labeled_events.csv')

print("=" * 70)
print("BACKTEST RESULTS ANALYSIS")
print("=" * 70)

print("\nGENERAL STATISTICS:")
print(f"  Total events: {len(df)}")
print(f"  Columns: {list(df.columns[:10])}")
print(f"  Symbol: {df['symbol'].iloc[0]}")

# Check timestamp column name
if 'tsevent' in df.columns:
    df['ts'] = pd.to_datetime(df['tsevent'])
    print(f"  Period: {df['ts'].min().date()} -> {df['ts'].max().date()}")
elif 'ts' in df.columns:
    df['ts'] = pd.to_datetime(df['ts'])
    print(f"  Period: {df['ts'].min().date()} -> {df['ts'].max().date()}")

print("\nEVENT TYPES:")
for event_type, count in df['eventtype'].value_counts().items():
    print(f"  {event_type}: {count} ({count/len(df)*100:.1f}%)")

print("\nSIDES:")
for side, count in df['side'].value_counts().items():
    print(f"  {side}: {count} ({count/len(df)*100:.1f}%)")

print("\nOUTCOMES:")
for outcome, count in df['outcome'].value_counts().items():
    print(f"  {outcome}: {count} ({count/len(df)*100:.1f}%)")

print("\nRECLAIM ANALYSIS:")
if 'reclaimconfirmed' in df.columns:
    reclaim_true = df[df['reclaimconfirmed'] == True]
    reclaim_false = df[df['reclaimconfirmed'] == False]
    print(f"  Reclaim confirmed: {len(reclaim_true)} events ({len(reclaim_true)/len(df)*100:.1f}%)")
    print(f"  Reclaim false: {len(reclaim_false)} events ({len(reclaim_false)/len(df)*100:.1f}%)")

print("\nRETURNS BY HORIZON:")
for horizon in ['5', '10', '20', '60']:
    ret_col = f'ret{horizon}bbps'
    if ret_col in df.columns:
        returns = df[ret_col].dropna()
        if len(returns) > 0:
            wins = returns[returns > 0]
            losses = returns[returns < 0]
            hit_rate = len(wins) / len(returns) if len(returns) > 0 else 0
            
            print(f"\n  Horizon {horizon} bars:")
            print(f"    Hit rate: {hit_rate:.2%} ({len(wins)}/{len(returns)})")
            if len(wins) > 0:
                print(f"    Avg win: {wins.mean():.2f} bps")
                print(f"    Max win: {wins.max():.2f} bps")
                print(f"    Total wins: {wins.sum():.2f} bps")
            if len(losses) > 0:
                print(f"    Avg loss: {losses.mean():.2f} bps")
                print(f"    Max loss: {losses.min():.2f} bps")
                print(f"    Total losses: {losses.sum():.2f} bps")
            print(f"    Total return: {returns.sum():.2f} bps")
            if returns.std() > 0:
                sharpe = returns.mean() / returns.std() * (252**0.5)
                print(f"    Sharpe ratio (annualized): {sharpe:.2f}")

print("\nTOP 5 BEST TRADES (10b):")
if 'ret10bbps' in df.columns:
    top_trades = df.nlargest(5, 'ret10bbps')[['tsevent', 'eventtype', 'side', 'ret10bbps', 'outcome']]
    for idx, row in top_trades.iterrows():
        print(f"  {row['tsevent']}: {row['ret10bbps']:.2f} bps ({row['eventtype']})")

print("\nTOP 5 WORST TRADES (10b):")
if 'ret10bbps' in df.columns:
    worst_trades = df.nsmallest(5, 'ret10bbps')[['tsevent', 'eventtype', 'side', 'ret10bbps', 'outcome']]
    for idx, row in worst_trades.iterrows():
        print(f"  {row['tsevent']}: {row['ret10bbps']:.2f} bps ({row['eventtype']})")

print("\n" + "=" * 70)
print("Analysis complete")
print("=" * 70)
