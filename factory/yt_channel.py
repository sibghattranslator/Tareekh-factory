"""Sets the channel description + keywords of Tareekh Ki Kahani through the YouTube API (banner/logo are not touched)."""
import sys, json
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import yt_details as D

DESC = """Tareekh Ki Kahani - history told as real stories, with sources. | تاریخ کی کہانی | तारीख़ की कहानी

Real history in Urdu and Hindi with English subtitles: how people, empires, wars and discoveries shaped our world.

- Our region: Afghanistan, Pakistan, India, Central Asia
- The Muslim world: commanders, rulers, cities, scholars
- World history, science and medicine stories

Every video: named sources, maps, timelines, and both sides where historians disagree. No propaganda.

Subscribe and press the bell 🔔

تاریخ کی کہانی: ہمارا خطہ، مسلم دنیا اور پوری دنیا کی حقیقی تاریخ، حوالوں کے ساتھ۔
तारीख़ की कहानी: हमारा क्षेत्र, मुस्लिम दुनिया और पूरी दुनिया का असली इतिहास, स्रोतों के साथ।"""
KEYWORDS = ('"Tareekh Ki Kahani" history urdu hindi "world history" afghanistan pakistan india "central asia" "islamic history" '
            '"anglo afghan war" "durand line" "khalid bin walid" "salahuddin ayyubi" "history of surgery" pashtun baloch '
            '"urdu documentary" "hindi documentary" تاریخ इतिहास')

yt = D.right_channel()
ch = D.call(yt.channels().list(part="brandingSettings", id=D.CHANNEL_ID))["items"][0]
b = ch["brandingSettings"]; b.setdefault("channel", {})
b["channel"].update(description=DESC, keywords=KEYWORDS, defaultLanguage="ur")
D.call(yt.channels().update(part="brandingSettings", body={"id": D.CHANNEL_ID, "brandingSettings": b}))
print("\n  DONE. Channel description and keywords updated. Open the channel > About to check.")
