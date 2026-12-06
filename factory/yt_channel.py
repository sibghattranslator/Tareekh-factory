"""Sets the channel description + keywords of Tareekh Ki Kahani through the YouTube API (banner/logo are not touched)."""
import sys, json
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import yt_details as D

DESC = """Tareekh Ki Kahani - history told as real stories, with sources. | तारीख़ की कहानी | تاریخ کی کہانی

Real history in Urdu and Hindi, with English subtitles: how people, empires, wars, ideas and discoveries shaped the world.

What you will find here:
- Our region: Afghanistan, Pakistan, India and Central Asia - peoples, ancient kingdoms, the Anglo-Afghan Wars, the Durand Line
- The Muslim world: great commanders, rulers, cities and scholars
- World history: empires, conquests, revolutions - and stories that changed everyday life, such as the beginning of surgery
- Special stories from science, medicine and discovery

How every video is made:
- Facts are checked against named sources (books, journals, museums, archives)
- When historians disagree, we show each side fairly and say how sure we are
- Maps, timelines and original documents - no hate, no sectarian arguments, no propaganda

New video every day. Subscribe and press the bell so you do not miss a story.
Tell us in the comments which part of the world's history you want next.

تاریخ کی کہانی: حقیقی تاریخ، حوالوں کے ساتھ، اردو اور ہندی میں، انگریزی سب ٹائٹلز کے ساتھ۔ ہمارا خطہ، مسلم دنیا اور پوری دنیا کی تاریخ: سلطنتیں، جنگیں، شخصیات اور دریافتیں۔ ہر ویڈیو میں ماخذ، نقشے اور دونوں نقطہ ہائے نظر۔

तारीख़ की कहानी: असली इतिहास, स्रोतों के साथ, उर्दू और हिंदी में। हमारा क्षेत्र, मुस्लिम दुनिया और पूरी दुनिया का इतिहास: साम्राज्य, जंगें, शख़्सियतें और खोजें। हर वीडियो में स्रोत, नक़्शे और दोनों पक्ष।"""
KEYWORDS = ('"Tareekh Ki Kahani" history urdu hindi "world history" afghanistan pakistan india "central asia" "islamic history" '
            '"anglo afghan war" "durand line" "khalid bin walid" "salahuddin ayyubi" "history of surgery" pashtun baloch '
            '"urdu documentary" "hindi documentary" تاریخ इतिहास')

yt = D.right_channel()
ch = D.call(yt.channels().list(part="brandingSettings", id=D.CHANNEL_ID))["items"][0]
b = ch["brandingSettings"]; b.setdefault("channel", {})
b["channel"].update(description=DESC, keywords=KEYWORDS, defaultLanguage="ur")
D.call(yt.channels().update(part="brandingSettings", body={"id": D.CHANNEL_ID, "brandingSettings": b}))
print("\n  DONE. Channel description and keywords updated. Open the channel > About to check.")
