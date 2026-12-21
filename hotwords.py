"""Emergency words for all of India. Edit freely, then restart the app.

How to write an entry (separate entries with commas):
  bhukamp      any spelling that SOUNDS the same matches (bhookamp, भूकंप ...)
  pul gir*     two words in a row; * = any ending (gira, gir gaya, girne ...)
  =तीर         exact spelling only; use for short words that sound like ordinary ones

"any"  = Hindi, Hinglish, Marathi, Urdu words and English (Latin or Devanagari letters).
Others = native script: gu Gujarati, pa Punjabi, bn Bengali, as Assamese, or Odia,
         ta Tamil, te Telugu, kn Kannada, ml Malayalam.
Categories are in priority order: the first one that matches is the main incident."""

LABELS = {
    "FIRE": "Fire", "EXPLOSION": "Explosion / blast", "GAS_LEAK": "Gas / chemical / radiation leak",
    "EARTHQUAKE": "Earthquake", "TSUNAMI": "Tsunami", "LANDSLIDE": "Landslide", "AVALANCHE": "Avalanche",
    "CLOUDBURST": "Cloudburst", "DAM_BREAK": "Dam break", "FLOOD": "Flood", "CYCLONE": "Cyclone / storm",
    "LIGHTNING": "Lightning strike", "VOLCANO": "Volcano", "BUILDING_COLLAPSE": "Building / bridge collapse",
    "STAMPEDE": "Stampede", "DROWNING": "Drowning", "VIOLENCE": "Violence / attack",
    "ACCIDENT": "Accident", "ANIMAL_ATTACK": "Animal attack / snake bite", "MEDICAL": "Medical emergency",
    "TRAPPED": "Person trapped", "MISSING_PERSON": "Missing person",
    "EXTREME_WEATHER": "Extreme heat / cold / hail / drought", "GENERAL_HELP": "Call for help",
}

HOTWORDS = {
    "FIRE": {
        "any": "aag, fire, fayar, wildfire, burning, smoke, =dhuan, =dhuaan, =धुआं, =धुआँ, =धुंआ, =धूर, dhuan nikal*, "
               "dhuan uth*, dhuan bhar*, jal raha, jal rahe, jal rahi, jal gaya, aagun, neruppu, benki, mantalu, theepidi*, agnikand",
        "gu": "આગ, ધુમાડો, ફાયર, સળગ*", "pa": "ਅੱਗ, ਧੂੰਆਂ, ਫਾਇਰ", "bn": "আগুন*, দাবানল, ধোঁয়া, ফায়ার", "as": "=জুই, জুই লাগ*",
        "or": "ନିଆଁ, ଅଗ୍ନିକାଣ୍ଡ", "ta": "=தீ, தீப்பிடி*, நெருப்பு, தீவிபத்து, காட்டுத்தீ, ஃபயர், =புகை",
        "te": "మంటలు, మంటల్లో, నిప్పు*, అగ్నిప్రమాదం, ఫైర్, =పొగ", "kn": "ಬೆಂಕಿ*, ಕಾಡ್ಗಿಚ್ಚು, ಫೈರ್, =ಹೊಗೆ",
        "ml": "=തീ, തീപിടി*, തീപിടുത്തം, കാട്ടുതീ, ഫയർ, =പുക"},
    "EXPLOSION": {
        "any": "explosion, blast, bomb, cylinder phat*, cylinder blast, dhamaka, visfot, sfot, स्फोट",
        "gu": "વિસ્ફોટ, ધડાકો, બ્લાસ્ટ, બોમ્બ", "pa": "ਧਮਾਕਾ, ਬਲਾਸਟ, ਬੰਬ", "bn": "বিস্ফোরণ, ব্লাস্ট, বোমা", "as": "বিস্ফোৰণ",
        "or": "ବିସ୍ଫୋରଣ, ବୋମା", "ta": "வெடிகுண்டு, வெடித்த*, வெடிவிபத்து", "te": "పేలుడు, పేలింది, బాంబు",
        "kn": "ಸ್ಫೋಟ, ಬಾಂಬ್, ಬ್ಲಾಸ್ಟ್", "ml": "സ്ഫോടനം, പൊട്ടിത്തെറി, ബോംബ്"},
    "GAS_LEAK": {
        "any": "gas leak*, gas lick*, gas risav, gas nikal*, gas phail*, gas gal*, zehrili gas, jahrili gas, chemical leak*, "
               "nuclear leak*, radiation",
        "gu": "ગેસ લીક*, ગેસ ગળતર", "pa": "ਗੈਸ ਲੀਕ*", "bn": "গ্যাস লিক*", "or": "ଗ୍ୟାସ ଲିକ*, ଗ୍ୟାସ୍ ଲିକ*",
        "ta": "கேஸ் லீக்*, வாயு கசிவு, எரிவாயு கசிவு", "te": "గ్యాస్ లీక్*", "kn": "ಗ್ಯಾಸ್ ಲೀಕ್*, ಅನಿಲ ಸೋರಿಕೆ",
        "ml": "ഗ്യാസ് ലീക്ക്*, വാതക ചോർച്ച"},
    "EARTHQUAKE": {
        "any": "earthquake, earth quake, tremors, bhukamp, bhukampam, zalzala, dharti hil*, zameen hil*, building hil*, "
               "ground shaking, building shaking, जमीन हादर*",
        "gu": "ભૂકંપ, ધરતીકંપ, ધરતી ધ્રુજ*", "pa": "ਭੂਚਾਲ, ਭੁਚਾਲ, ਭੂਕੰਪ", "bn": "ভূমিকম্প", "as": "ভূমিকম্প, ভূঁইকঁপ",
        "or": "ଭୂମିକମ୍ପ", "ta": "நிலநடுக்கம், பூகம்பம்", "te": "భూకంపం", "kn": "ಭೂಕಂಪ", "ml": "ഭൂകമ്പം, ഭൂചലനം"},
    "TSUNAMI": {
        "any": "tsunami, sunami, tidal wave", "gu": "સુનામી", "pa": "ਸੁਨਾਮੀ", "bn": "সুনামি", "or": "ସୁନାମି",
        "ta": "சுனாமி, ஆழிப்பேரலை", "te": "సునామీ", "kn": "ಸುನಾಮಿ", "ml": "സുനാമി"},
    "LANDSLIDE": {
        "any": "landslide, land slide, mudslide, rockslide, bhuskhalan, pahad gir*, pahad toot*, pahad khisak*, "
               "chattan gir*, darad kosal*",
        "gu": "ભૂસ્ખલન, ભેખડ ધસ*", "pa": "ਢਿੱਗਾਂ ਡਿੱਗ*, ਪਹਾੜ ਡਿੱਗ*", "bn": "ভূমিধস, ধস নেমে*, পাহাড় ধস*", "as": "ভূমিস্খলন",
        "or": "ଭୂସ୍ଖଳନ", "ta": "நிலச்சரிவு, மண்சரிவு", "te": "కొండచరియలు", "kn": "ಭೂಕುಸಿತ, ಗುಡ್ಡ ಕುಸಿ*",
        "ml": "ഉരുൾപൊട്ടൽ, ഉരുള്‍പൊട്ടല്‍, മണ്ണിടിച്ചിൽ"},
    "AVALANCHE": {
        "any": "avalanche, himskhalan, barf khisak*, barfila pahad", "gu": "હિમપ્રપાત", "bn": "তুষারধস", "ta": "பனிச்சரிவு",
        "te": "హిమపాతం", "kn": "ಹಿಮಕುಸಿತ", "ml": "ഹിമപാതം"},
    "CLOUDBURST": {
        "any": "cloudburst, cloud burst, badal phat*, dhagfuti", "gu": "વાદળ ફાટ*, આભ ફાટ*", "pa": "ਬੱਦਲ ਫਟ*",
        "bn": "মেঘভাঙা, মেঘ ভাঙ*", "or": "ବାଦଲ ଫଟ*", "ta": "மேகவெடிப்பு", "te": "మేఘ విస్ఫోటనం, మేఘవిస్ఫోటనం",
        "kn": "ಮೇಘಸ್ಫೋಟ", "ml": "മേഘവിസ്ഫോടനം"},
    "DAM_BREAK": {
        "any": "dam toot*, dam break*, dam broke*, dam burst*, dam fut*, bandh toot*, dharan fut*", "gu": "ડેમ તૂટ*, બંધ તૂટ*",
        "pa": "ਬੰਨ੍ਹ ਟੁੱਟ*, ਡੈਮ ਟੁੱਟ*", "bn": "বাঁধ ভেঙ*, বাঁধ ভাঙ*", "or": "ବନ୍ଧ ଭାଙ୍ଗ*", "ta": "அணை உடை*",
        "te": "డ్యామ్ తెగ*, ఆనకట్ట తెగ*", "kn": "ಅಣೆಕಟ್ಟು ಒಡೆ*, ಡ್ಯಾಮ್ ಒಡೆ*", "ml": "ഡാം പൊട്ടി*, അണക്കെട്ട് പൊട്ടി*"},
    "FLOOD": {
        "any": "flood, flooding, flooded, water rising, water entering, =baadh, =badh, =बाढ़, =बाढ, sailab, jal pralay, "
               "pani bhar*, pani ghus*, pani badh raha, pani shir*, mahapur, =पूर, pur ala, vellam",
        "gu": "=પૂર, પૂર આવ*, પાણી ભરા*, પાણી ઘૂસ*", "pa": "=ਹੜ੍ਹ, ਪਾਣੀ ਭਰ*, ਪਾਣੀ ਵੜ*", "bn": "বন্যা, বন্যায়, বন্যার, জল ঢুক*, জল জমে*",
        "as": "বানপানী, বান আহ*", "or": "ବନ୍ୟା, ପାଣି ପଶ*", "ta": "வெள்ளம், வெள்ளத்தில்", "te": "వరద, వరదలు, వరదల్లో",
        "kn": "ಪ್ರವಾಹ, =ನೆರೆ, ನೀರು ನುಗ್ಗ*", "ml": "വെള്ളപ്പൊക്കം, പ്രളയം, വെള്ളം കയറി*"},
    "CYCLONE": {
        "any": "cyclone, hurricane, tornado, storm, toofan, =aandhi, =आंधी, =आँधी, chakravat, chakrawat, bavandar, vadal, vaadal, chakrivadal, puyal",
        "gu": "વાવાઝોડું, વાવાઝોડુ, ચક્રવાત", "pa": "ਤੂਫ਼ਾਨ, ਤੂਫਾਨ, ਹਨੇਰੀ", "bn": "ঘূর্ণিঝড়, =ঝড়, তুফান, সাইক্লোন", "as": "ধুমুহা, ঘূৰ্ণীবতাহ",
        "or": "ବାତ୍ୟା, =ଝଡ଼, ମହାବାତ୍ୟା", "ta": "புயல், சூறாவளி", "te": "తుఫాను, తుఫాన్, తుపాను", "kn": "ಚಂಡಮಾರುತ, ಬಿರುಗಾಳಿ",
        "ml": "ചുഴലിക്കാറ്റ്, കൊടുങ്കാറ്റ്"},
    "LIGHTNING": {
        "any": "lightning, bijli gir*, akashiya bijli, vajrapat, veej pad*, vij pad*, veej kosal*", "gu": "વીજળી પડ*",
        "pa": "ਬਿਜਲੀ ਡਿੱਗ*", "bn": "বজ্রপাত, বাজ পড়*", "as": "বজ্ৰপাত", "or": "ବଜ୍ରପାତ, ବଜ୍ର ପଡ*", "ta": "மின்னல் தாக்*, இடி விழு*",
        "te": "పిడుగు", "kn": "ಸಿಡಿಲು", "ml": "ഇടിമിന്നൽ, മിന്നലേറ്റ*"},
    "VOLCANO": {
        "any": "volcano, jwalamukhi", "gu": "જ્વાળામુખી", "pa": "ਜਵਾਲਾਮੁਖੀ", "bn": "আগ্নেয়গিরি", "or": "ଆଗ୍ନେୟଗିରି", "ta": "எரிமலை",
        "te": "అగ్నిపర్వతం", "kn": "ಜ್ವಾಲಾಮುಖಿ", "ml": "അഗ്നിപർവ്വതം"},
    "BUILDING_COLLAPSE": {
        "any": "building gir*, building collaps*, wall collaps*, bridge collaps*, roof collaps*, collapsed, imarat gir*, deewar gir*, "
               "makan gir*, chhat gir*, pul gir*, pul toot*, malba, malbe, building kosal*, imarat kosal*, bhint kosal*, pul kosal*, chhat kosal*",
        "gu": "મકાન પડ*, ઇમારત પડ*, ઈમારત પડ*, ધરાશાયી, કાટમાળ", "pa": "ਇਮਾਰਤ ਡਿੱਗ*, ਮਕਾਨ ਡਿੱਗ*, ਮਲਬੇ", "bn": "বাড়ি ভেঙে, বিল্ডিং ভেঙে, ভবন ধস*, ব্রিজ ভেঙে, ধ্বংসস্তূপ",
        "or": "କୋଠା ଭାଙ୍ଗ*, ଘର ଭାଙ୍ଗ*, ପୋଲ ଭାଙ୍ଗ*", "ta": "கட்டிடம் இடி*, பாலம் இடி*, சுவர் இடி*, இடிபாடு*", "te": "భవనం కూలి*, బిల్డింగ్ కూలి*, వంతెన కూలి*, శిథిలాల*",
        "kn": "ಕಟ್ಟಡ ಕುಸಿ*, ಸೇತುವೆ ಕುಸಿ*, ಗೋಡೆ ಕುಸಿ*", "ml": "കെട്ടിടം തകർ*, കെട്ടിടം ഇടി*, പാലം തകർ*"},
    "STAMPEDE": {
        "any": "stampede, bhagdad, chengrachengri", "gu": "નાસભાગ, ભાગદોડ", "pa": "ਭਗਦੜ", "bn": "পদদলিত, পদপিষ্ট", "or": "ଦଳାଚକଟା",
        "ta": "கூட்ட நெரிசல்", "te": "తొక్కిసలాట", "kn": "ಕಾಲ್ತುಳಿತ", "ml": "തിക്കിലും തിരക്കിലും"},
    "DROWNING": {
        "any": "drowning, drowned, doob, doob rah*, doob gay*, budat, budtoy, budala, budali, boat capsiz*, naav palat*, nav palat*",
        "gu": "ડૂબી, ડૂબે, ડૂબ*", "pa": "ਡੁੱਬ*", "bn": "ডুবে, ডুবছে, ডুব*", "or": "ବୁଡ଼ି*, ବୁଡି*", "ta": "மூழ்கி*, மூழ்கு*",
        "te": "మునిగి*, మునుగు*", "kn": "ಮುಳುಗ*, ಮುಳುಗಿ*", "ml": "മുങ്ങി*, മുങ്ങു*"},
    "VIOLENCE": {
        "any": "attack, hamla, chaku, knife, goli maar*, goli chal*, goliyan, firing, gunshot, gun hai, pistol, maar raha, maar rahe, "
               "maar dega, maar denge, maar dala, chhodo mujhe, mujhe chhodo, let me go, leave me, =chor, =चोर, daku, robbery, =loot, =लूट, "
               "kidnap*, maramari, aatankwadi, aatankvadi, terrorist, dange, danga ho*, =riot, riots, rape, chhed rah*, apaharan",
        "gu": "ચોર, હુમલો, મારી નાખ*, લૂંટ, ચાકુ, આતંકવાદી", "pa": "ਚੋਰ, ਹਮਲਾ, ਮਾਰ ਦੇ*, ਮਾਰ ਰਹ*, ਗੋਲੀ ਚੱਲ*, ਅੱਤਵਾਦੀ",
        "bn": "চোর, ডাকাত, হামলা, মেরে ফেল*, গুলি চল*, ছিনতাই, জঙ্গি", "as": "আক্ৰমণ, ডকাইত", "or": "ଚୋର, ଆକ୍ରମଣ, ଡକାୟତ, ଗୁଳି ଚଳ*",
        "ta": "திருடன், தாக்குதல், கத்தியால், =கொலை, துப்பாக்கி, =கொன்னுடுவான்", "te": "దొంగ, దొంగలు, =దాడి, చంపేస్త*, కత్తితో, తుపాకీ",
        "kn": "=ಕಳ್ಳ, ಕಳ್ಳರು, =ದಾಳಿ, =ಕೊಲೆ, ಚಾಕು, ಬಂದೂಕು", "ml": "കള്ളൻ, ആക്രമണം, =കൊല്ലും, കൊല്ലാൻ, കത്തി കാട്ടി*, തോക്ക്"},
    "ACCIDENT": {
        "any": "accident, एक्सीडेंट, apghat, durghatna, haadsa, takkar, gadi thok*, derail*, train patri, plane crash, crash, bus palat*, "
               "gadi palat*, truck palat*, khai mein gir*",
        "gu": "અકસ્માત, એક્સિડન્ટ", "pa": "ਹਾਦਸਾ, ਐਕਸੀਡੈਂਟ, ਟੱਕਰ", "bn": "দুর্ঘটনা, অ্যাক্সিডেন্ট, এক্সিডেন্ট", "as": "দুৰ্ঘটনা", "or": "ଦୁର୍ଘଟଣା",
        "ta": "விபத்து, ஆக்சிடென்ட்", "te": "ప్రమాదం, యాక్సిడెంట్", "kn": "ಅಪಘಾತ, ಆಕ್ಸಿಡೆಂಟ್", "ml": "അപകടം, ആക്സിഡന്റ്"},
    "ANIMAL_ATTACK": {
        "any": "snake bite, snakebite, saanp ne kaat*, saanp ne das*, saap chav*, leopard, tendua, bibtya, bagh aa gaya, sher aa gaya, "
               "hathi ne maar*, bhalu ne, kutte ne kaat*, kutta kaat*, madhumakkhi",
        "gu": "સાપ કરડ*, દીપડો, કૂતરું કરડ*", "pa": "ਸੱਪ ਨੇ, ਕੁੱਤੇ ਨੇ", "bn": "সাপে কামড়*, সাপে কেটে*, কুকুরে কামড়*, বাঘ এসে*", "or": "ସାପ କାମୁଡ*, ସାପ କାମୁଡ଼*",
        "ta": "பாம்பு கடி*, நாய் கடி*, சிறுத்தை", "te": "పాము కాటు, పాము కరిచి*, కుక్క కరిచి*, చిరుత", "kn": "ಹಾವು ಕಚ್ಚಿ*, ನಾಯಿ ಕಚ್ಚಿ*, ಚಿರತೆ",
        "ml": "പാമ്പ് കടി*, പട്ടി കടി*, പുലി ഇറങ്ങി*"},
    "MEDICAL": {
        "any": "ambulance, एम्बुलेंस, एंबुलेंस, heart attack, dil ka daura, bleeding, injured, behosh, beshudh, unconscious, khoon beh*, khoon nikal*, "
               "saans nahi, saans ruk*, not breathing, can t breathe, cannot breathe, chot lag*, jakhmi, ghayal, current lag*, "
               "bijli ka jhatka, electric shock, zeher kha*, food poisoning, doctor bulao, =stroke, choking",
        "gu": "એમ્બ્યુલન્સ, હાર્ટ એટેક, બેભાન, લોહી નીકળ*, ઘાયલ, કરંટ લાગ*", "pa": "ਐਂਬੂਲੈਂਸ, ਹਾਰਟ ਅਟੈਕ, ਬੇਹੋਸ਼, ਖੂਨ ਵਗ*, ਜ਼ਖਮੀ, ਕਰੰਟ ਲੱਗ*",
        "bn": "অ্যাম্বুলেন্স, এম্বুলেন্স, হার্ট অ্যাটাক, অজ্ঞান, রক্ত পড়*, রক্ত বের*, আহত, শ্বাস নিতে", "as": "এম্বুলেন্স, অচেতন, আহত",
        "or": "ଆମ୍ବୁଲାନ୍ସ, ହାର୍ଟ ଆଟାକ, ଅଚେତ, ଆହତ, ରକ୍ତ ବାହ*", "ta": "ஆம்புலன்ஸ், மாரடைப்பு, மயங்கி*, ரத்தம், இரத்தம், மூச்சு விட*, =காயம்",
        "te": "అంబులెన్స్, గుండెపోటు, హార్ట్ ఎటాక్, స్పృహ, రక్తం, గాయాలు, ఊపిరి ఆడ*", "kn": "ಆಂಬ್ಯುಲೆನ್ಸ್, ಹೃದಯಾಘಾತ, ಹಾರ್ಟ್ ಅಟ್ಯಾಕ್, ಪ್ರಜ್ಞೆ, ರಕ್ತ, ಗಾಯಗೊಂಡ*, =ಗಾಯ",
        "ml": "ആംബുലൻസ്, ഹൃദയാഘാതം, ഹാർട്ട് അറ്റാക്ക്, ബോധം പോയി*, രക്തം, പരിക്ക്"},
    "TRAPPED": {
        "any": "trapped, =stuck, =स्टक, phas gay*, phase hue, phasa hua, phas gele, phasle, adkla, adakle, dab gay*, lift band ho*, borewell",
        "gu": "ફસાઈ*, ફસાય*, દટાઈ*", "pa": "ਫਸ ਗ*, ਫਸੇ", "bn": "আটকে, আটকা, ফেঁসে", "as": "আবদ্ধ", "or": "ଫସି*", "ta": "சிக்கி*, மாட்டிக்*",
        "te": "చిక్కుకు*, ఇరుక్కు*", "kn": "ಸಿಲುಕಿ*, ಸಿಕ್ಕಿಹಾಕಿ*", "ml": "കുടുങ്ങി*, കുടുങ്ങിക്കിട*"},
    "MISSING_PERSON": {
        "any": "missing child, child missing, missing person, lapata, bachcha kho gay*, bachchi kho gay*, mulga harav*, mulgi harav*",
        "gu": "ગુમ થઈ*, ખોવાઈ*", "pa": "ਲਾਪਤਾ, ਗੁਆਚ*", "bn": "নিখোঁজ, হারিয়ে গে*", "or": "ନିଖୋଜ", "ta": "காணவில்லை, காணோம்",
        "te": "తప్పిపోయ*, కనిపించడం లేదు", "kn": "ಕಾಣೆಯಾಗಿ*", "ml": "കാണാനില്ല, കാണാതായി*"},
    "EXTREME_WEATHER": {
        "any": "heatwave, heat wave, heatstroke, heat stroke, sunstroke, =loo lag*, =लू लग*, ushmaghat, cold wave, sheetlahar, hailstorm, "
               "ole gir*, ole pad*, garpit, snowstorm, blizzard, drought, sukha pad*, dushkal",
        "gu": "=લૂ લાગ*, કરા પડ*, દુષ્કાળ", "pa": "=ਲੂ ਲੱਗ*, ਗੜੇ ਪੈ*, ਸੋਕਾ", "bn": "হিট স্ট্রোক, শিলাবৃষ্টি, =খরা, তাপপ্রবাহ, শৈত্যপ্রবাহ", "as": "শিলাবৃষ্টি, খৰাং",
        "or": "ଅଂଶୁଘାତ, କୁଆପଥର, ମରୁଡି", "ta": "வெப்ப அலை, வறட்சி, ஆலங்கட்டி மழை", "te": "వడదెబ్బ, వడగాలు*, వడగళ్ల*, కరువు", "kn": "ಬಿಸಿಗಾಳಿ, ಆಲಿಕಲ್ಲು, ಬರಗಾಲ",
        "ml": "സൂര്യാഘാതം, ഉഷ്ണതരംഗം, ആലിപ്പഴം, വരൾച്ച"},
}

# A cry for help. Alone it raises "Call for help"; with an incident it makes it HIGH severity.
HELP = {
    "any": "bachao, bachav, bachavo, banchao, vachva, vachav, help, madad, madat, save me, save us, emergency, sos, danger, khatra, "
           "khatre, dhoka aahe, dhoka ahe, police bulao, police ko bulao, call police, police la bolva, fire brigade, raksha karo, rakshikku*, rakshinchandi, "
           "kapathunga, kaapaathunga, kaapatru*, udhavi, udavi, sahayam, sahaya madi, kapadandi, kaapadandi, =kaapadi, sahajjo, sahajya karo",
    "gu": "બચાવો, બચાવ, મદદ, હેલ્પ, ખતરો", "pa": "ਬਚਾਓ, ਬਚਾਉ, ਮਦਦ, ਹੈਲਪ, ਖ਼ਤਰਾ, ਖਤਰਾ", "bn": "বাঁচাও, বাঁচান, সাহায্য, হেল্প, বিপদ",
    "as": "বচাওক, বচাওঁক, সহায়, বিপদ", "or": "ବଞ୍ଚାଅ, ବଞ୍ଚାଓ, ସାହାଯ୍ୟ, ହେଲ୍ପ, ବିପଦ",
    "ta": "காப்பாத்த*, காப்பாத்து*, காப்பாற்று*, உதவி, உதவுங்க*, ஹெல்ப், ஆபத்து", "te": "కాపాడండి, కాపాడు*, రక్షించండి, రక్షించు*, సహాయం, సాయం చేయ*, హెల్ప్, ఆపద",
    "kn": "ಕಾಪಾಡಿ, ಕಾಪಾಡು*, ರಕ್ಷಿಸಿ, ಸಹಾಯ, ಹೆಲ್ಪ್, ಅಪಾಯ", "ml": "രക്ഷിക്കൂ, രക്ഷിക്കണേ, രക്ഷിക്കു*, സഹായം, സഹായിക്ക*, ഹെൽപ്പ്",
}

# "aag nahi hai" is not an alert...
NOT = "nahi, nahin, nhi, nay, nahiye, naahi, નથી, ਨਹੀਂ, নেই, নাই, ନାହିଁ, இல்லை, இல்ல, లేదు, ಇಲ್ಲ, ഇല്ല"
NOT_BEFORE = "no, not, koi nahi, without"
# ...but "aag nahi bujh rahi" (the fire is not going out) is.
STILL_ON = "bujh*, ruk*, control, kabu, kaabu, tham*, thamb*, band, vijh*, kam"
OVER = "aag bujh gay*, aag bujh chuk*, aag vijhli, fire is out, false alarm, mock drill"
