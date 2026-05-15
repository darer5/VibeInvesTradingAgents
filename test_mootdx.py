from mootdx.quotes import Quotes, StdQuotes
try:
    print("Trying Quotes.factory(market='std', host='119.147.212.81', port=7709)...")
    client = Quotes.factory(market="std", host="119.147.212.81", port=7709)
    print("Success!")
except Exception as e:
    print(f"FAILED factory: {e}")

try:
    print("\nTrying StdQuotes(host='119.147.212.81', port=7709)...")
    client = StdQuotes(host="119.147.212.81", port=7709)
    print("Success!")
except Exception as e:
    print(f"FAILED StdQuotes: {e}")
