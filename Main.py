import asyncio
import json
import os
from collections import OrderedDict
from telethon import TelegramClient, events
from telethon.errors import FloodWaitError
from telethon.tl.functions.messages import GetMessagesViewsRequest

# ================= SETTINGS - SIRF WIZARDSCAN =================
CHANNEL = "https://t.me/channelname"
MY_USER_ID = 0  # apni ID daalo to lock ON, 0 = OFF
USE_PROXY = False

# accounts.json se 1 se 200 tak load
with open("accounts.json") as f:
    ACCOUNTS = json.load(f)

print(f"Total accounts loaded: {len(ACCOUNTS)}")

queue = asyncio.Queue()
seen = OrderedDict()
MAX_SEEN = 5000
last_id = 0

def is_duplicate(chat_id, msg_id):
    key = (chat_id, msg_id)
    if key in seen:
        return True
    seen[key] = True
    if len(seen) > MAX_SEEN:
        seen.popitem(last=False)
    return False

# Har account ka apna delay - 0.2, 0.3, 0.4, 0.5... views ke liye
# acc0 = 0.2s, acc1 = 0.3s, acc2 = 0.4s, acc3 = 0.5s, acc4 = 0.6s ...
# Is se sab ek hi second me nahi kholenge, Telegram ko real lagega
def get_delay(index):
    return 0.2 + (index * 0.1)

async def run_account(acc, index):
    name = acc["session"]
    api_id = acc["api_id"]
    api_hash = acc["api_hash"]
    delay = get_delay(index)
    proxy = None
    if USE_PROXY and acc.get("proxy"):
        proxy = tuple(acc["proxy"])

    client = TelegramClient(name, api_id, api_hash, proxy=proxy)
    await client.start()

    if MY_USER_ID != 0:
        me = await client.get_me()
        if me.id != MY_USER_ID:
            print(f"[{name}] NOT ALLOWED - sirf WizardScan ke liye")
            await client.disconnect()
            return

    ch = await client.get_entity(CHANNEL)

    # Miss hui posts
    global last_id
    if last_id:
        try:
            async for m in client.iter_messages(ch, min_id=last_id):
                if not is_duplicate(m.chat_id, m.id):
                    await queue.put((name, m, client, ch, delay))
        except Exception as e:
            print(f"[{name}] catch-up error: {e}")

    @client.on(events.NewMessage(chats=ch))
    async def on_post(event):
        global last_id
        if is_duplicate(event.chat_id, event.id):
            return
        last_id = max(last_id, event.id)
        # Queue me delay ke saath bhejo
        await queue.put((name, event.message, client, ch, delay))

    print(f"[{name}] listening - delay {delay:.1f}s - WizardScan")
    await client.run_until_disconnected()

async def account_runner(acc, index):
    while True:
        try:
            await run_account(acc, index)
        except FloodWaitError as e:
            print(f"[{acc['session']}] flood wait {e.seconds}s")
            await asyncio.sleep(e.seconds + 1)
        except Exception as e:
            print(f"[{acc['session']}] error: {e}, 5s me restart")
            await asyncio.sleep(5)

async def worker():
    while True:
        name, msg, client, ch, delay = await queue.get()
        try:
            await process(name, msg, client, ch, delay)
        except Exception as e:
            print(f"[{name}] process error: {e}")
        finally:
            queue.task_done()

async def process(name, msg, client, ch, delay):
    # VIEWS KE LIYE SAB SE IMPORTANT PART
    # 1. Pehle apna delay - 0.2, 0.3, 0.4, 0.5...
    await asyncio.sleep(delay)
    try:
        # 2. Post ko READ karo - is se view count hota hai
        await client.send_read_acknowledge(ch, max_id=msg.id)
        # 3. View increment - Telegram ko batao post dekhi hai
        await client(GetMessagesViewsRequest(peer=ch, id=[msg.id], increment=True))
        print(f"[{name}] viewed {msg.id} after {delay:.1f}s - {(msg.text or '')[:60]}")
    except Exception as e:
        print(f"[{name}] view error {msg.id}: {e}")

async def main():
    workers = [asyncio.create_task(worker()) for _ in range(5)]
    # 5-5 karke start
    for i in range(0, len(ACCOUNTS), 5):
        batch = ACCOUNTS[i:i+5]
        for j, acc in enumerate(batch):
            idx = i + j
            asyncio.create_task(account_runner(acc, idx))
        print(f"{min(i+5, len(ACCOUNTS))}/{len(ACCOUNTS)} accounts start...")
        await asyncio.sleep(10)
    await asyncio.gather(*workers)

if __name__ == "__main__":
    asyncio.run(main())
