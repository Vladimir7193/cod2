import pandas as pd
import numpy as np

# Load data
df = pd.read_csv('data/silver/labeled_events.csv')

print("=" * 70)
print("BACKTEST RESULTS ANALYSIS")
print("=" * 70)

print("\nGENERAL STATISTICS:")
print(f"  Total events: {len(df)}")
print(f"  Period: {pd.to_datetime(df['ts']).min().date()} -> {pd.to_datetime(df['ts']).max().date()}")
print(f"  Symbol: {df['symbol'].iloc[0]}")

print("\nEVENT TYPES:")
for event_type, count in df['eventtype'].value_counts().items():
    print(f"  {event_type}: {count} ({count/len(df)*100:.1f}%)")

print("\nSIDES:")
for side, count in df['side'].value_counts().items():
    print(f"  {side}: {count} ({count/len(df)*100:.1f}%)")

print("\nOUTCOMES:")
for outcome, count in df['outcome'].value_counts().items():
    print(f"  {outcome}: {count} ({count/len(df)*100:.1f}%)")

print("\nRETURNS BY HORIZON:")
for horizon in ['5', '10', '20', '60']:
    ret_col = f'ret{horizon}bbps'
    if ret_col in df.columns:
        returns = df[ret_col]
        wins = returns[returns > 0]
        losses = returns[returns < 0]
        hit_rate = len(wins) / len(returns) if len(returns) > 0 else 0
        
        print(f"\n  Horizon {horizon} bars:")
        print(f"    Hit rate: {hit_rate:.2%} ({len(wins)}/{len(returns)})")
        if len(wins) > 0:
            print(f"    Avg win: {wins.mean():.2f} bps")
            print(f"    Max win: {wins.max():.2f} bps")
        if len(losses) > 0:
            print(f"    Avg loss: {losses.mean():.2f} bps")
            print(f"    Max loss: {losses.min():.2f} bps")
        print(f"    Total return: {returns.sum():.2f} bps")
        if returns.std() > 0:
            print(f"    Sharpe ratio: {returns.mean()/returns.std():.2f}")

print("\nRECLAIM ANALYSIS:")
if 'reclaimconfirmed' in df.columns:
    reclaim_true = df[df['reclaimconfirmed'] == True]
    reclaim_false = df[df['reclaimconfirmed'] == False]
    print(f"  Reclaim confirmed: {len(reclaim_true)} events")
    print(f"  Reclaim false: {len(reclaim_false)} events")
    
    if len(reclaim_true) > 0:
        hit_rate_reclaim = (reclaim_true['ret10bbps'] > 0).mean()
        print(f"    Hit rate (reclaim): {hit_rate_reclaim:.2%}")

print("\n" + "=" * 70)
print("Analysis complete")
print("=" * 70)
