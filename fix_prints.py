import re

with open('scripts/runbacktest.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Заменяем все вызовы print_edge_report с параметром horizon
# print_edge_report(m5, horizon="5b") -> print_edge_report(m5, title="EDGE REPORT 5-bar horizon")
content = re.sub(
    r'print_edge_report\((\w+),\s*horizon="([^"]+)"\)',
    r'print_edge_report(\1, title="EDGE REPORT \2")',
    content
)

with open('scripts/runbacktest.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("✅ Fixed print_edge_report calls")
