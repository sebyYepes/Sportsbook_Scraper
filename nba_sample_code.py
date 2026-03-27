import requests
import pandas as pd
from datetime import datetime
from zoneinfo import ZoneInfo

# --- CONFIGURATION ---
API_KEY = "11588887538345a0e750b1f0412171ff"
SPORT = "basketball_nba"
REGIONS = "us"
MARKETS = "h2h,spreads,totals"  # Moneyline, Spread, and Over/Under
BOOKMAKERS = ["draftkings", "fanduel", "bet365", "thescorebet"]

# Your local timezone (for correct Thursday filtering)
LOCAL_TZ = ZoneInfo("America/Vancouver")

def get_thursday_nba_odds_with_usage():
    # ✅ Correct endpoint
    url = f"https://api.the-odds-api.com/v4/sports/{SPORT}/odds"

    # ✅ Correct param names + bookmaker filter (saves data/quota)
    params = {
        "apiKey": API_KEY,
        "regions": REGIONS,
        "markets": MARKETS,
        "oddsFormat": "american",
        "dateFormat": "iso",
        "bookmakers": ",".join(BOOKMAKERS),
    }

    response = requests.get(url, params=params, timeout=30)

    # Quota headers (handy for understanding credit usage)
    used = response.headers.get("x-requests-used")
    remaining = response.headers.get("x-requests-remaining")
    last_cost = response.headers.get("x-requests-last")

    # Handle API errors
    if response.status_code != 200:
        print(f"Error: {response.status_code}")
        try:
            print("Body:", response.json())
        except Exception:
            print("Body (text):", response.text)
        return None, used, remaining, last_cost

    data = response.json()
    all_odds = []

    for event in data:
        # ✅ Parse UTC time correctly (Z => +00:00) then convert to LOCAL timezone
        commence_utc = datetime.fromisoformat(event["commence_time"].replace("Z", "+00:00"))
        commence_local = commence_utc.astimezone(LOCAL_TZ)

        # ✅ Filter by Thursday in *local* time
        # weekday(): Mon=0, Tue=1, Wed=2, Thu=3, Fri=4, Sat=5, Sun=6
        if commence_local.weekday() != 3:
            continue

        # For each bookmaker returned (should be only your list due to param)
        for bookie in event.get("bookmakers", []):
            row = {
                "Game": f"{event.get('away_team')} @ {event.get('home_team')}",
                "TimeLocal": commence_local.strftime("%Y-%m-%d %H:%M"),
                "Bookmaker": bookie.get("title", bookie.get("key")),
            }

            # Extract odds for the markets you requested
            for market in bookie.get("markets", []):
                mkey = market.get("key")

                # --- Moneyline (h2h) ---
                if mkey == "h2h":
                    for outcome in market.get("outcomes", []):
                        row[f"{outcome.get('name')} ML"] = outcome.get("price")

                # --- Spreads ---
                elif mkey == "spreads":
                    for outcome in market.get("outcomes", []):
                        # outcome["point"] is the spread number (e.g., -3.5)
                        row[f"{outcome.get('name')} Spread ({outcome.get('point')})"] = outcome.get("price")

                # --- Totals ---
                elif mkey == "totals":
                    for outcome in market.get("outcomes", []):
                        # outcome["name"] is usually "Over" or "Under"
                        row[f"{outcome.get('name')} {outcome.get('point')}"] = outcome.get("price")

            all_odds.append(row)

    df = pd.DataFrame(all_odds)
    return df, used, remaining, last_cost

# --- EXECUTION ---
df, used, remaining, last_cost = get_thursday_nba_odds_with_usage()

print("--- THURSDAY NBA ODDS (LOCAL TIME) ---")
if df is None:
    print("No data (request failed).")
elif df.empty:
    print("No Thursday games found OR no odds posted by the selected bookmakers yet.")
else:
    print(df.to_string(index=False))

print("\n" + "=" * 30)
print("📊 CREDIT USAGE REPORT")
print(f"Credits Used this month: {used}")
print(f"Credits Remaining:       {remaining}")
print(f"Cost of last request:    {last_cost}")
print("=" * 30)
