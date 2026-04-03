import re

with open('scanner/config.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Найдем и заменим функцию load_app_config
old_load = '''def load_app_config() -> AppConfig:
    cfg = load_yaml(APP_CONFIG_PATH)
    data = cfg["data"]
    exec_cfg = cfg["execution"]
    mon = cfg["monitoring"]
    return AppConfig(
        symbol=data["symbol"],
        tf=data["tf"],
        htf=data["htf"],
        lookback_days=data["lookback_days"],
        paper_mode=exec_cfg["paper_mode"],
        position_size_usd=exec_cfg["position_size_usd"],
        max_position_size_usd=exec_cfg["max_position_size_usd"],
        health_port=mon["health_port"],
        prometheus_port=mon["prometheus_port"],
    )'''

new_load = '''def load_app_config() -> AppConfig:
    cfg = load_yaml(APP_CONFIG_PATH)
    data = cfg["data"]
    exec_cfg = cfg["execution"]
    mon = cfg["monitoring"]
    backtest_cfg = cfg.get("backtest", {})
    return AppConfig(
        symbol=data["symbol"],
        tf=data["tf"],
        htf=data["htf"],
        lookback_days=data["lookback_days"],
        paper_mode=exec_cfg["paper_mode"],
        position_size_usd=exec_cfg["position_size_usd"],
        max_position_size_usd=exec_cfg["max_position_size_usd"],
        health_port=mon["health_port"],
        prometheus_port=mon["prometheus_port"],
        outcome_horizons=backtest_cfg.get("outcome_horizons", [1, 2, 5, 10, 20, 60]),
    )'''

if 'backtest_cfg' not in content:
    content = content.replace(old_load, new_load)
    
    with open('scanner/config.py', 'w', encoding='utf-8') as f:
        f.write(content)
    print("✅ load_app_config updated successfully")
else:
    print("ℹ️ load_app_config already has backtest_cfg")
