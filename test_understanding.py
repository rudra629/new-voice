"""Run: python test_understanding.py"""
import numpy as np

import config
from detector import DistressVoiceDetector
from understanding import understand

CASES = [  # text, incident, location
    ("bachoo help aggg lagi hai kandivali mai", "FIRE", "Kandivali"),
    ("agg lagi samta nagar me", "FIRE", "Samta Nagar, Kandivali East"),
    ("बचाओ बचाओ आग लगी है कांदिवली में", "FIRE", "Kandivali"),
    ("समता नगर में आग लग गई है", "FIRE", "Samta Nagar, Kandivali East"),
    ("वाचवा वाचवा समता नगर मध्ये आग लागली आहे", "FIRE", "Samta Nagar, Kandivali East"),
    ("Fire! Help, there is a fire in Kandivli East", "FIRE", "Kandivali East"),
    ("फायर फायर हेल्प गोरेगांव", "FIRE", "Goregaon"),
    ("બચાવો આગ લાગી છે કાંદિવલી માં", "FIRE", "Kandivali"),
    ("aag lagi hai samta nagar thane mein", "FIRE", "Samta Nagar, Thane"),
    ("aag lagi hai kandi vali station ke paas", "FIRE", "Kandivali"),
    ("shastri nagar mein aag lagi hai", "FIRE", "Shastri Nagar"),
    ("aag lag gayi hai rampur mein bachao", "FIRE", "Rampur"),
    ("ghar mein aag lagi hai bachao", "FIRE", None),
    ("dar lag raha hai bachao aag", "FIRE", None),
    ("ambulance bulao heart attack aaya hai dadar mein", "MEDICAL", "Dadar"),
    ("koi doob raha hai juhu beach par", "DROWNING", "Juhu, Mumbai"),
    ("मुझे छोड़ो बचाओ अंधेरी वेस्ट", "VIOLENCE", "Andheri West"),
    ("aag lagi vashi mein", "FIRE", "Vashi"),
    ("वसई में आग लगी है", "FIRE", "Vasai"),
    ("bachao bachao", "GENERAL_HELP", None),
    # all of India, many languages
    ("bhookamp aaya hai dehradun mein bachao", "EARTHQUAKE", "Dehradun, Uttarakhand"),
    ("भूकंप आ गया पटना में", "EARTHQUAKE", "Patna, Bihar"),
    ("earthquake in Srinagar help", "EARTHQUAKE", "Srinagar, Jammu and Kashmir"),
    ("badal phat gaya kedarnath mein", "CLOUDBURST", "Kedarnath, Uttarakhand"),
    ("pahad gir gaya joshimath mein bachao", "LANDSLIDE", "Joshimath, Uttarakhand"),
    ("दरड कोसळली महाड मध्ये वाचवा", "LANDSLIDE", "Mahad, Maharashtra"),
    ("पुण्यात पूर आला आहे", "FLOOD", "Pune, Maharashtra"),
    ("toofan aa raha hai puri mein", "CYCLONE", "Puri, Odisha"),
    ("bijli gir gayi gaya mein", "LIGHTNING", "Gaya, Bihar"),
    ("bhopal mein gas leak ho gaya", "GAS_LEAK", "Bhopal, Madhya Pradesh"),
    ("morbi mein pul gir gaya", "BUILDING_COLLAPSE", "Morbi, Gujarat"),
    ("prayagraj mein bhagdad mach gayi", "STAMPEDE", "Prayagraj, Uttar Pradesh"),
    ("saanp ne kaat liya bachao", "ANIMAL_ATTACK", None),
    ("aag nahi bujh rahi hai jaipur mein", "FIRE", "Jaipur, Rajasthan"),
    ("shastri nagar patna mein aag lagi", "FIRE", "Shastri Nagar, Patna, Bihar"),
    ("சென்னையில் வெள்ளம் காப்பாத்துங்க", "FLOOD", "Chennai, Tamil Nadu"),
    ("மதுரையில் தீ பிடித்துவிட்டது உதவி", "FIRE", "Madurai, Tamil Nadu"),
    ("హైదరాబాద్‌లో మంటలు కాపాడండి", "FIRE", "Hyderabad, Telangana"),
    ("విజయవాడలో వరద వచ్చింది", "FLOOD", "Vijayawada, Andhra Pradesh"),
    ("ಬೆಂಗಳೂರಿನಲ್ಲಿ ಬೆಂಕಿ ಕಾಪಾಡಿ", "FIRE", "Bengaluru, Karnataka"),
    ("വയനാട്ടിൽ ഉരുൾപൊട്ടൽ രക്ഷിക്കൂ", "LANDSLIDE", "Wayanad, Kerala"),
    ("കൊച്ചിയിൽ വെള്ളപ്പൊക്കം", "FLOOD", "Kochi, Kerala"),
    ("কলকাতায় আগুন লেগেছে বাঁচাও", "FIRE", "Kolkata, West Bengal"),
    ("ঘূর্ণিঝড় আসছে দিঘায়", "CYCLONE", "Digha, West Bengal"),
    ("અમદાવાદમાં ભૂકંપ આવ્યો બચાવો", "EARTHQUAKE", "Ahmedabad, Gujarat"),
    ("ਅੰਮ੍ਰਿਤਸਰ ਵਿੱਚ ਅੱਗ ਲੱਗ ਗਈ ਬਚਾਓ", "FIRE", "Amritsar, Punjab"),
    ("ଭୁବନେଶ୍ୱରରେ ବାତ୍ୟା ବଞ୍ଚାଅ", "CYCLONE", "Bhubaneswar, Odisha"),
    ("গুৱাহাটীত ভূমিকম্প বচাওক", "EARTHQUAKE", "Guwahati, Assam"),
    # must NOT alert
    ("agar tum gaya to puri baat batana", None, None),
    ("there is no flood here", None, None),
    ("bhukamp nahi aaya", None, None),
    ("main laut raha hun", None, None),
    ("billi ne dudh pi liya, manager ko batao", None, None),
    ("நான் வீட்டுக்கு போகிறேன்", None, None),
    ("ನಾನು ಮನೆಗೆ ಹೋಗಿ ಬರುತ್ತೇನೆ", None, None),
    ("আমি কাজ করা শেষ করেছি", None, None),
    ("আগুন লেগেছে কোথায়", "FIRE", None),
    ("can't breathe help", "MEDICAL", None),
    ("phir hum kandivali gaye the", None, "Kandivali"),
    ("aage chalo malad aa gaya", None, "Malad"),
    ("yaha koi aag nahi hai", None, None),
    ("paani dena bhai", None, None),
    ("he got fired from the office", None, None),
    ("chai pi lo sab log", None, None),
    ("subscribe to my channel thank you for watching", None, None),
    ("kaun hai", None, None),
    ("main baad mein aata hun", None, None),
    ("बाढ़ आ गई है वसई में", "FLOOD", "Vasai"),
    ("mujhe do kilo aloo do", None, None),
    ("gaon door hai", None, None),
    ("bachon ko school chhod diya", None, None),
]


def test_text():
    bad = []
    for text, incident, location in CASES:
        u = understand(text)
        if (u["incident_type"], u["location"]) != (incident, location) and not (
                incident is None and u["incident_type"] is None and location is None):
            bad.append((text, u["incident_type"], u["location"], u["matched_hotwords"]))
    assert not bad, "\n" + "\n".join(map(str, bad))


def test_followup_location_joins_the_same_alert():
    alerts = []
    d = DistressVoiceDetector(alerts.append, stt=object())
    d.process_text("bachao aag lagi hai")
    d.process_text("samta nagar mein")
    d.process_text("aag lagi hai samta nagar")
    assert len(alerts) == 1 and alerts[0]["location"] == "Samta Nagar, Kandivali East"
    d.process_text("aag lagi hai borivali mein")
    assert len(alerts) == 2


def test_browser_speech():
    alerts = []
    d = DistressVoiceDetector(alerts.append, stt=object())
    n = int(config.SAMPLE_RATE * config.CHUNK_SECONDS)
    noise = np.random.default_rng(0).standard_normal(n).astype(np.float32)
    for _ in range(50):
        d.feed(noise * 0.003)
    said = ["भाई में आग लगी", "कांदिवली में आग लगी"]      # Chrome's guesses, best one second
    assert d.heard_in_browser(said, "hi-IN") is None      # room is quiet: not a shout
    for _ in range(20):
        d.feed(noise * 0.1)
    d.heard_in_browser(said, "hi-IN")
    assert [(a["incident_type"], a["location"]) for a in alerts] == [("FIRE", "Kandivali")]
    assert d._clips.empty()


def test_alert_while_still_speaking():
    alerts = []
    d = DistressVoiceDetector(alerts.append, stt=object())
    d._last_loud = 9e12                                   # loud
    d.heard_in_browser(["बचाओ"], "hi-IN", False, "a-0")
    d.heard_in_browser(["बचाओ आग लगी है"], "hi-IN", False, "a-0")
    d.heard_in_browser(["बचाओ आग लगी है कांदिवली में"], "hi-IN", True, "a-0")
    assert len(alerts) == 1 and alerts[0]["report_count"] == 1
    assert (alerts[0]["incident_type"], alerts[0]["location"]) == ("FIRE", "Kandivali")
    assert alerts[0]["native_text"] == "बचाओ आग लगी है कांदिवली में"
    d.heard_in_browser(["आग लगी है"], "hi-IN", True, "a-1")
    assert len(alerts) == 1 and alerts[0]["report_count"] == 2
    d.heard_in_browser(["आज मौसम अच्छा है"], "hi-IN", False, "a-2")
    assert len(alerts) == 1


def test_recorder_keeps_whole_sentence():
    config.ELEVENLABS_API_KEY = "test"                    # clips are only recorded for ElevenLabs
    d = DistressVoiceDetector(lambda a: None, stt=object())
    n = int(config.SAMPLE_RATE * config.CHUNK_SECONDS)
    tone = np.sin(np.arange(n) * 0.2).astype(np.float32)
    # 2s quiet, 0.5s soft start, 3s shout, 0.6s pause, 2s softer place name, 2s quiet
    for level, seconds in [(1e-4, 2), (.02, .5), (.3, 3), (1e-4, .6), (.05, 2), (1e-4, 2)]:
        for _ in range(round(seconds / config.CHUNK_SECONDS)):
            d.feed(tone * level)
    clips = []
    while not d._clips.empty():
        clips.append(d._clips.get()[0])
    longest = config.PRE_ROLL_SECONDS + config.MAX_RECORD_SECONDS + 0.2
    assert all(len(c) <= config.SAMPLE_RATE * longest for c in clips)
    voiced = sum(np.sum(np.abs(c) > 0.01) for c in clips)
    config.ELEVENLABS_API_KEY = ""
    assert voiced > config.SAMPLE_RATE * 5.5 * 0.8


def test_noisy_room():
    config.ELEVENLABS_API_KEY = "test"
    d = DistressVoiceDetector(lambda a: None, stt=object())
    rng = np.random.default_rng(0)
    n = int(config.SAMPLE_RATE * config.CHUNK_SECONDS)

    def play(db, seconds):
        for _ in range(round(seconds / config.CHUNK_SECONDS)):
            level = 10 ** ((db + rng.uniform(-2.5, 2.5) - config.DB_CALIBRATION_OFFSET) / 20)
            d.feed((rng.standard_normal(n) * level).astype(np.float32))

    play(55, 40)                       # room noise around the trigger level
    while not d._clips.empty():        # it may record once while learning the room
        d._clips.get()
    play(55, 20)
    assert d._clips.empty(), "recorded plain room noise"
    play(70, 3)
    play(55, 3)
    assert d._clips.qsize() == 1
    clip, _ = d._clips.get()
    config.ELEVENLABS_API_KEY = ""
    assert 4 < len(clip) / config.SAMPLE_RATE < 7, len(clip) / config.SAMPLE_RATE


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
