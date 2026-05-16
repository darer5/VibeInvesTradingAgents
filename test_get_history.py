from web.history import get_history
import pprint

try:
    history = get_history()
    pprint.pprint(history)
except Exception as e:
    print(f"Error: {e}")
