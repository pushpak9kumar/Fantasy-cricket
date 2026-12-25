import sys
from src.ingest import latest_match, parse_match

stats = parse_match(latest_match("data/raw/tests_male_json.zip"))
for (innings, name), record in stats.items():
    if name == sys.argv[1]:
        print(innings, record)