"""
Sentiment Streamer Chatbot
--------------------------
Connects to a Twitch IRC chat, continuously analyses the sentiment of
incoming messages in sliding windows, and uses Claude (streaming) to
generate real-time commentary that speaks directly to the streamer about
what their audience is feeling.

Modes
-----
  --demo          Run with a built-in chat simulator (no Twitch creds needed)
  --channel <ch>  Live Twitch channel (requires TWITCH_TOKEN env var)

Dependencies
------------
  pip install anthropic websockets python-dotenv
"""

import asyncio
import os
import re
import time
import random
import argparse
import textwrap
from collections import deque
from dataclasses import dataclass, field
from typing import AsyncIterator

import anthropic
from dotenv import load_dotenv

load_dotenv()

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

CLAUDE_MODEL = "claude-sonnet-4-6"
TWITCH_IRC   = "wss://irc-ws.chat.twitch.tv:443"

# How many chat messages to batch before generating commentary
SENTIMENT_WINDOW = 30        # messages
# Minimum seconds between AI commentary bursts (rate-limit guard)
COMMENTARY_COOLDOWN = 20     # seconds
# Max messages kept for rolling context
HISTORY_MAXLEN = 200

# ---------------------------------------------------------------------------
# Data structures
# ---------------------------------------------------------------------------

@dataclass
class ChatMessage:
    author: str
    text: str
    ts: float = field(default_factory=time.time)

@dataclass
class SentimentSnapshot:
    positive: int = 0
    negative: int = 0
    neutral: int = 0
    hype: int = 0        # "PogChamp", "LET'S GO", "POGGERS" etc.
    concern: int = 0     # "F", "nooo", "rip" etc.
    banter: int = 0      # "skill issue", "touch grass", "L + ratio"
    top_topics: list[str] = field(default_factory=list)
    sample_messages: list[str] = field(default_factory=list)

    @property
    def dominant(self) -> str:
        scores = {
            "hype": self.hype,
            "positive": self.positive,
            "negative": self.negative,
            "concern": self.concern,
            "banter": self.banter,
            "neutral": self.neutral,
        }
        return max(scores, key=scores.get)

# ---------------------------------------------------------------------------
# Lightweight keyword-based pre-filter (saves API calls for obvious cases)
# ---------------------------------------------------------------------------

_HYPE_KW    = re.compile(r'\b(pog|poggers|let.?s go|hype|gg|banger|fire|goat|insane|clip it)\b', re.I)
_CONCERN_KW = re.compile(r'\b(nooo+|rip|f$|oof|yikes|bruh|ruined|terrible|awful|worst)\b', re.I)
_BANTER_KW  = re.compile(r'\b(skill issue|l \+|ratio|touch grass|ez|bozo|clown|cope)\b', re.I)
_POSITIVE_KW= re.compile(r'\b(nice|good|great|love|amazing|awesome|well done|yes|lol|lmao|haha)\b', re.I)
_NEGATIVE_KW= re.compile(r'\b(bad|hate|die|stop|boring|trash|garbage|stupid|wtf|why)\b', re.I)

def quick_classify(text: str) -> str:
    if _HYPE_KW.search(text):    return "hype"
    if _CONCERN_KW.search(text): return "concern"
    if _BANTER_KW.search(text):  return "banter"
    if _POSITIVE_KW.search(text):return "positive"
    if _NEGATIVE_KW.search(text):return "negative"
    return "neutral"

def build_snapshot(messages: list[ChatMessage]) -> SentimentSnapshot:
    snap = SentimentSnapshot()
    for m in messages:
        cat = quick_classify(m.text)
        setattr(snap, cat, getattr(snap, cat) + 1)
    # Pick 5 representative messages for Claude to read
    snap.sample_messages = [m.text for m in random.sample(messages, min(5, len(messages)))]
    return snap

# ---------------------------------------------------------------------------
# Claude sentiment analysis + commentary (streaming)
# ---------------------------------------------------------------------------

client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

SYSTEM_PROMPT = textwrap.dedent("""
    You are an AI co-pilot companion for a live-streamer — think of yourself
    as their sharp, warm, perceptive sidekick who lives inside their stream
    and monitors the chat for them.

    Your job:
    1. Read a snapshot of chat sentiment data.
    2. Understand what the crowd is feeling RIGHT NOW (hype, concern, banter,
       boredom, excitement, frustration, etc.).
    3. Speak DIRECTLY to the streamer in 2-4 punchy sentences that:
       • Tell them clearly what the chat vibe is
       • Give one actionable tip or hype nudge based on that vibe
       • Feel natural — conversational, not robotic. A little wit is welcome.
    4. Never list bullet points. Just talk to them like you're in their ear.
    5. Keep it under 80 words total.
""").strip()

def build_analysis_prompt(snap: SentimentSnapshot, streamer_name: str) -> str:
    total = snap.positive + snap.negative + snap.neutral + snap.hype + snap.concern + snap.banter
    return textwrap.dedent(f"""
        Streamer: {streamer_name}

        --- Chat snapshot ({total} messages) ---
        Hype messages   : {snap.hype}
        Positive        : {snap.positive}
        Negative        : {snap.negative}
        Concern / sad   : {snap.concern}
        Banter / jokes  : {snap.banter}
        Neutral         : {snap.neutral}
        Dominant mood   : {snap.dominant.upper()}

        Sample chat lines:
        {chr(10).join(f'  • "{t}"' for t in snap.sample_messages)}

        Now speak directly to {streamer_name}.
    """).strip()

async def stream_commentary(snap: SentimentSnapshot, streamer_name: str) -> AsyncIterator[str]:
    prompt = build_analysis_prompt(snap, streamer_name)
    with client.messages.stream(
        model=CLAUDE_MODEL,
        max_tokens=200,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": prompt}],
    ) as stream:
        for text in stream.text_stream:
            yield text

# ---------------------------------------------------------------------------
# Twitch IRC chat reader (live mode)
# ---------------------------------------------------------------------------

async def twitch_chat_reader(channel: str, token: str, queue: asyncio.Queue):
    """Connect to Twitch IRC and push ChatMessage objects onto queue."""
    import websockets

    nick = "justinfan" + str(random.randint(10000, 99999))  # anonymous read-only
    auth = token if token.startswith("oauth:") else f"oauth:{token}"

    uri = TWITCH_IRC
    print(f"[Twitch] Connecting to #{channel} ...")

    async with websockets.connect(uri) as ws:
        if token:
            await ws.send(f"PASS {auth}")
        await ws.send(f"NICK {nick}")
        await ws.send(f"JOIN #{channel.lower()}")

        async for raw in ws:
            if raw.startswith("PING"):
                await ws.send("PONG :tmi.twitch.tv")
                continue
            match = re.search(r":(\w+)!\w+@\w+\.tmi\.twitch\.tv PRIVMSG #\w+ :(.+)", raw)
            if match:
                author, text = match.group(1), match.group(2).strip()
                await queue.put(ChatMessage(author=author, text=text))

# ---------------------------------------------------------------------------
# Demo chat simulator
# ---------------------------------------------------------------------------

DEMO_MESSAGES = [
    ("CoolViewer42",   "PogChamp LET'S GO"),
    ("GamerDude99",    "skill issue lmao"),
    ("StreamFan",      "that was insane bro clip it"),
    ("ChillGhost",     "F in chat boys"),
    ("HypeBot",        "POGGERS POGGERS POGGERS"),
    ("NightOwl",       "why did you go left there wtf"),
    ("ProGaming",      "nice shot nice shot!!"),
    ("CasualWatcher",  "lol I would have died too"),
    ("SeriousGamer",   "dude the lag is killing you"),
    ("HahaGuy",        "L + ratio + bozo"),
    ("QuietOne",       "good game so far honestly"),
    ("SpeedWatcher",   "bro TOUCH GRASS after this stream"),
    ("GoldViewer",     "you're actually cracked at this game"),
    ("NewFollower",    "just found you, this is fire"),
    ("OldTimer",       "remember when you died here last week lmao"),
    ("ToxicTroll",     "this is boring go next"),
    ("ActualFan",      "no way you survived that gg"),
    ("ClipHunter",     "CLIP IT CLIP IT"),
    ("SadChatter",     "nooo why did that happen rip"),
    ("HypeTrainBot",   "hype hype hype love the energy"),
    ("BackseatGamer",  "you should have used the shotgun there"),
    ("Lurker101",      "been watching for 2 hours, great content"),
    ("RoastMaster",    "cope harder dude lmaooo"),
    ("PositivePaul",   "great stream today honestly love this"),
    ("NegativeNed",    "this gameplay is terrible honestly"),
]

async def demo_chat_reader(queue: asyncio.Queue):
    """Emit simulated chat messages at a realistic pace."""
    print("[Demo] Chat simulator running — no Twitch credentials needed.\n")
    while True:
        author, text = random.choice(DEMO_MESSAGES)
        await queue.put(ChatMessage(author=author, text=text))
        await asyncio.sleep(random.uniform(0.4, 1.8))

# ---------------------------------------------------------------------------
# Main orchestration loop
# ---------------------------------------------------------------------------

async def run(channel: str, streamer_name: str, demo: bool):
    token = os.environ.get("TWITCH_TOKEN", "")
    queue: asyncio.Queue[ChatMessage] = asyncio.Queue()
    history: deque[ChatMessage] = deque(maxlen=HISTORY_MAXLEN)

    # Start the appropriate chat source
    if demo:
        reader = asyncio.create_task(demo_chat_reader(queue))
    else:
        if not token:
            print("[Error] Set TWITCH_TOKEN env var for live mode, or use --demo")
            return
        reader = asyncio.create_task(twitch_chat_reader(channel, token, queue))

    last_commentary = 0.0
    pending: list[ChatMessage] = []

    print(f"{'─'*60}")
    print(f"  Sentiment Streamer Chatbot")
    print(f"  Channel  : #{channel}")
    print(f"  Streamer : {streamer_name}")
    print(f"  Mode     : {'DEMO' if demo else 'LIVE'}")
    print(f"{'─'*60}\n")

    try:
        while True:
            # Drain the queue with a short timeout so we're non-blocking
            try:
                msg: ChatMessage = await asyncio.wait_for(queue.get(), timeout=0.5)
                history.append(msg)
                pending.append(msg)
                print(f"  [{msg.author}] {msg.text}")
            except asyncio.TimeoutError:
                pass

            now = time.time()
            enough_messages = len(pending) >= SENTIMENT_WINDOW
            cooldown_passed = (now - last_commentary) >= COMMENTARY_COOLDOWN

            if enough_messages and cooldown_passed:
                snap = build_snapshot(pending)
                pending.clear()
                last_commentary = now

                print(f"\n{'═'*60}")
                print(f"  AI Commentary  [{snap.dominant.upper()} vibe | {SENTIMENT_WINDOW} msgs]")
                print(f"{'─'*60}")
                print("  ", end="", flush=True)

                async for chunk in stream_commentary(snap, streamer_name):
                    print(chunk, end="", flush=True)

                print(f"\n{'═'*60}\n")

    except KeyboardInterrupt:
        print("\n[Stopped]")
    finally:
        reader.cancel()

# ---------------------------------------------------------------------------
# CLI entry point
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description="Sentiment Streamer Chatbot")
    parser.add_argument("--demo",    action="store_true", help="Use built-in chat simulator")
    parser.add_argument("--channel", default="your_channel", help="Twitch channel name")
    parser.add_argument("--name",    default="Streamer",     help="Streamer's display name")
    args = parser.parse_args()

    asyncio.run(run(
        channel=args.channel,
        streamer_name=args.name,
        demo=args.demo,
    ))

if __name__ == "__main__":
    main()
