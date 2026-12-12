import asyncio, json
from telethon import TelegramClient, events

# CONFIG - yahan apna channel daalna hai, ya bot se set hoga
# Bot wala target_channel.txt se bhi parha jayega
DEFAULT_CHANNEL = "https://t.me/channelname"

with open("accounts.json") as f:
    ALL = json.load(f)

# RULE: api_holder kabhi login nahi hoga - sirf api ki pehchan ke liye hai
ACCOUNTS = [a for a in ALL if a.get("use_for_work") is True]
print(f"Total work accounts: {len(ACCOUNTS)} | api_holder skipped (safe)")

def get_target():
    try:
        with open("target_channel.txt") as f:
            t = f.read().strip()
            if t: return t
    except FileNotFoundError:
        pass
    return DEFAULT_CHANNEL

async def run_account(acc, index):
    name = acc["session"]
    # Har account ka apna seen set - purane code ka duplicate bug fix
    seen = set()
    client = TelegramClient(name, acc["api_id"], acc["api_hash"])
    await client.start()
    me = await client.get_me()
    print(f"[{name}] logged in as {me.first_name} - monitoring only, NO fake views")

    channel = get_target()
    try:
        ch = await client.get_entity(channel)
    except Exception as e:
        print(f"[{name}] channel nahi mila {channel}: {e}")
        return

    @client.on(events.NewMessage(chats=ch))
    async def on_post(event):
        # Per-account duplicate check, sab accounts ke liye shared nahi
        if event.id in seen:
            return
        seen.add(event.id)
        print(f"[{name}] NAYI POST aayi {channel} | id={event.id} | {(event.text or '')[:80]}")
        # Yahan sirf log / notify hoga. Views increment yahan nahi hai.

    print(f"[{name}] monitoring {channel}")
    await client.run_until_disconnected()

async def main():
    tasks = [asyncio.create_task(run_account(a, i)) for i, a in enumerate(ACCOUNTS)]
    await asyncio.gather(*tasks)

if __name__ == "__main__":
    asyncio.run(main())
