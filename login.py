import json
from telethon import TelegramClient
with open("accounts.json") as f:
    accs = json.load(f)
for acc in accs:
    if not acc.get("use_for_work"):
        print(f"SKIP {acc['session']} - api_holder, is se login nahi hoga (safe)")
        continue
    print(f"\n--- Login: {acc['session']} ---")
    client = TelegramClient(acc['session'], acc['api_id'], acc['api_hash'])
    client.start()
    me = client.get_me()
    print(f"{acc['session']} DONE - {me.first_name}")
    client.disconnect()
print("\nSab 9 login ho gaye! api_holder skip ho gaya.")
