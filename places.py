"""Known places. CITIES: state -> cities, for the whole country.
Mumbai has more detail: SUBURBS: name -> extra spellings. LOCALITIES: name -> (suburb, extra spellings).
Spelling variants (kandivli / kandivali / कांदिवली) are handled automatically;
only list aliases that SOUND different. Add your own areas freely."""

SUBURBS = {
    # Mumbai - Western line
    "Kandivali": [], "Borivali": [], "Dahisar": [], "Malad": [], "Goregaon": [],
    "Jogeshwari": [], "Andheri": [], "Vile Parle": ["vile parla"], "Santacruz": ["santa cruz"],
    "Khar Road": [], "Bandra": ["vandre"], "Mahim": [], "Dadar": [], "Prabhadevi": [],
    "Worli": ["varli"], "Lower Parel": ["parel", "paral"], "Mahalaxmi": [],
    "Mumbai Central": [], "Grant Road": [], "Charni Road": [], "Marine Lines": [],
    "Churchgate": [], "Colaba": ["kulaba"], "Fort Mumbai": [], "Mira Road": [],
    "Bhayandar": ["bhayender"], "Vasai": [], "Virar": [], "Nalasopara": ["nala sopara"],
    # Mumbai - Central / Harbour
    "Byculla": ["bhaykhala", "baikala"], "Sion": ["sayan", "shiv sion"], "Dharavi": [],
    "Matunga": [], "Wadala": [], "Sewri": ["shivdi"], "Kurla": [], "Chembur": [],
    "Govandi": [], "Mankhurd": [], "Ghatkopar": [], "Vidyavihar": [], "Vikhroli": [],
    "Kanjurmarg": [], "Powai": ["pavai"], "Bhandup": [], "Mulund": ["mulun"],
    "Thane": [], "Kalwa": [], "Mumbra": [], "Diva": [], "Dombivli": [], "Kalyan": [],
    "Ulhasnagar": [], "Ambernath": ["ambarnath"], "Badlapur": [], "Bhiwandi": [],
    # Navi Mumbai
    "Airoli": [], "Ghansoli": [], "Kopar Khairane": [], "Turbhe": [], "Vashi": [],
    "Sanpada": [], "Juinagar": [], "Nerul": [], "Seawoods": ["sivuds"], "Belapur": [],
    "Kharghar": [], "Kamothe": [], "Kalamboli": [], "Taloja": [], "Panvel": [], "Ulwe": [],
}

LOCALITIES = {
    "Samta Nagar": ("Kandivali East", []),
    "Thakur Village": ("Kandivali East", []),
    "Thakur Complex": ("Kandivali East", []),
    "Lokhandwala Township": ("Kandivali East", []),
    "Damu Nagar": ("Kandivali East", []),
    "Akurli Road": ("Kandivali East", []),
    "Charkop": ("Kandivali West", []),
    "Mahavir Nagar": ("Kandivali West", []),
    "Poisar": ("Kandivali", ["poinsur"]),
    "Magathane": ("Borivali East", []),
    "Gorai": ("Borivali West", []),
    "IC Colony": ("Borivali West", ["aisi colony"]),
    "Malvani": ("Malad West", []),
    "Marve": ("Malad West", []),
    "Kurar Village": ("Malad East", ["kurar"]),
    "Aarey Colony": ("Goregaon East", ["aarey"]),
    "Oshiwara": ("Andheri West", []),
    "Versova": ("Andheri West", ["varsova"]),
    "Juhu": ("Mumbai", []),
    "Saki Naka": ("Andheri East", []),
    "Marol": ("Andheri East", []),
    "Asalfa": ("Ghatkopar West", []),
    "Hiranandani Gardens": ("Powai", ["hiranandani"]),
    "Ghodbunder Road": ("Thane West", []),
    "Wagle Estate": ("Thane West", []),
}

# "Bengaluru/bangalore" = name / other spellings that SOUND different.
# Any city or village not listed still works when said as "<name> mein ...".
CITIES = {
    "Andhra Pradesh": "Visakhapatnam/vizag/vishakhapatnam, Vijayawada, Guntur, Nellore, Kurnool, Tirupati, Kakinada, Rajahmundry/rajamahendravaram, Kadapa/cuddapah, Anantapur, Eluru, Ongole, Srikakulam, Vizianagaram, Machilipatnam, Chittoor, Amaravati",
    "Arunachal Pradesh": "Itanagar, Tawang, Pasighat, Ziro, Bomdila",
    "Assam": "Guwahati/gauhati, Dibrugarh, Silchar, Jorhat, Tezpur, Nagaon, Tinsukia, Dhubri, Kaziranga, Majuli",
    "Bihar": "Patna, Gaya, Muzaffarpur, Bhagalpur, Darbhanga, Purnia, Begusarai, Katihar, Munger, Chhapra, Saharsa, Sitamarhi, Madhubani, Motihari, Hajipur, Nalanda, Bettiah, Samastipur",
    "Chhattisgarh": "Raipur, Bilaspur, Bhilai, Korba, Durg, Raigarh, Jagdalpur, Ambikapur, Rajnandgaon, Dantewada, Bastar",
    "Goa": "Panaji/panjim, Margao/madgaon, Vasco da Gama, Mapusa, Ponda, Calangute",
    "Gujarat": "Ahmedabad/amdavad, Surat, Vadodara/baroda, Rajkot, Bhavnagar, Jamnagar, Junagadh, Gandhinagar, Bhuj, Anand Gujarat, Morbi, Bharuch, Navsari, Vapi, Valsad, Porbandar, Dwarka, Kutch, Mehsana, Gandhidham, Godhra",
    "Haryana": "Gurugram/gurgaon, Faridabad, Panipat, Ambala, Karnal, Hisar, Rohtak, Sonipat, Panchkula, Kurukshetra, Rewari, Bhiwani, Sirsa, Yamunanagar",
    "Himachal Pradesh": "Shimla, Manali, Dharamshala, Kullu, Mandi Himachal, Solan, Kangra, Chamba, Kinnaur, Lahaul Spiti, Hamirpur, Dalhousie",
    "Jharkhand": "Ranchi, Jamshedpur/tatanagar, Dhanbad, Bokaro, Deoghar, Hazaribagh, Giridih, Dumka, Palamu",
    "Karnataka": "Bengaluru/bangalore, Mysuru/mysore, Mangaluru/mangalore, Hubballi/hubli, Belagavi/belgaum, Dharwad, Kalaburagi/gulbarga, Ballari/bellary, Davanagere, Shivamogga/shimoga, Tumakuru/tumkur, Udupi, Vijayapura/bijapur, Raichur, Bidar, Hassan, Chikkamagaluru/chikmagalur, Kodagu/coorg, Madikeri",
    "Kerala": "Thiruvananthapuram/trivandrum, Kochi/cochin/ernakulam, Kozhikode/calicut, Thrissur/trichur, Kollam, Kannur, Alappuzha/alleppey, Kottayam, Palakkad, Malappuram, Wayanad/wayanat, Idukki, Pathanamthitta, Kasaragod, Munnar, Chooralmala, Mundakkai",
    "Madhya Pradesh": "Bhopal, Indore, Gwalior, Jabalpur, Ujjain, Rewa, Satna, Ratlam, Dewas, Chhindwara, Khandwa, Vidisha, Shivpuri, Singrauli, Burhanpur",
    "Maharashtra": "Mumbai/bombay, Navi Mumbai, Pune/poona/punya/punyat, Nagpur, Nashik/nasik, Chhatrapati Sambhajinagar/aurangabad/sambhajinagar, Solapur/sholapur, Kolhapur, Amravati, Sangli, Satara, Nanded, Latur, Jalgaon, Akola, Ahilyanagar/ahmednagar, Dhule, Chandrapur, Parbhani, Jalna, Beed, Yavatmal, Wardha, Gondia, Gadchiroli, Ratnagiri, Sindhudurg, Raigad, Palghar, Alibag, Lonavala, Mahabaleshwar, Malegaon, Pimpri Chinchwad, Chiplun, Mahad, Dapoli, Khopoli, Irshalwadi, Dharashiv/osmanabad",
    "Manipur": "Imphal, Churachandpur, Ukhrul, Moreh", "Meghalaya": "Shillong, Tura, Cherrapunji/sohra, Jowai",
    "Mizoram": "Aizawl, Lunglei, Champhai", "Nagaland": "Kohima, Dimapur, Mokokchung",
    "Odisha": "Bhubaneswar, Cuttack, Puri, Rourkela, Berhampur/brahmapur, Sambalpur, Balasore/baleshwar, Paradip/paradeep, Kendrapara, Jagatsinghpur, Koraput, Bhadrak, Gopalpur, Angul",
    "Punjab": "Amritsar, Ludhiana, Jalandhar, Patiala, Bathinda/bhatinda, Mohali, Pathankot, Hoshiarpur, Firozpur/ferozepur, Gurdaspur, Moga, Sangrur, Kapurthala",
    "Rajasthan": "Jaipur, Jodhpur, Udaipur, Kota, Ajmer, Bikaner, Alwar, Bharatpur, Jaisalmer, Barmer, Sikar, Chittorgarh, Bhilwara, Mount Abu, Pushkar, Sri Ganganagar/ganganagar, Sawai Madhopur, Jhunjhunu",
    "Sikkim": "Gangtok, Namchi, Mangan, Lachung, Pelling",
    "Tamil Nadu": "Chennai/madras, Coimbatore/kovai/koyambuttur, Madurai, Tiruchirappalli/trichy/tiruchi, Salem, Tirunelveli/nellai, Vellore, Erode, Thoothukudi/tuticorin/tuttukkudi, Thanjavur/tanjore, Cuddalore, Nagapattinam, Kanyakumari/kanniyakumari, Dindigul, Tiruppur, Kanchipuram, Rameswaram, Ooty/udagamandalam, Nilgiris, Hosur, Karur",
    "Telangana": "Hyderabad/haidarabad, Secunderabad/sikandarabad, Warangal, Nizamabad, Karimnagar, Khammam, Nalgonda, Mahbubnagar, Adilabad, Siddipet, Bhadrachalam, Mancherial",
    "Tripura": "Agartala, Udaipur Tripura, Dharmanagar, Kailashahar",
    "Uttar Pradesh": "Lucknow/lakhnau, Kanpur, Varanasi/banaras/benares/kashi, Agra, Prayagraj/allahabad/ilahabad, Noida, Greater Noida, Ghaziabad, Meerut, Gorakhpur, Bareilly, Aligarh, Moradabad, Saharanpur, Ayodhya/faizabad, Jhansi, Mathura, Vrindavan, Firozabad, Muzaffarnagar, Azamgarh, Ballia, Bahraich, Lakhimpur Kheri, Hathras, Sultanpur, Mirzapur, Sitapur, Etawah",
    "Uttarakhand": "Dehradun, Haridwar/hardwar, Rishikesh, Nainital, Haldwani, Kedarnath, Badrinath, Joshimath, Chamoli, Uttarkashi, Pithoragarh, Rudraprayag, Almora, Mussoorie, Roorkee, Rudrapur, Tehri, Dharali, Champawat, Bageshwar",
    "West Bengal": "Kolkata/calcutta/kalkata, Howrah/haora, Darjeeling, Siliguri, Asansol, Durgapur, Digha, Kharagpur, Malda, Jalpaiguri, Kalimpong, Haldia, Sundarban, Murshidabad, Bardhaman/burdwan, Cooch Behar, Midnapore/medinipur",
    "Delhi": "New Delhi, Rohini, Dwarka Delhi, Chandni Chowk, Karol Bagh, Connaught Place, Lajpat Nagar, Shahdara, Laxmi Nagar",
    "Jammu and Kashmir": "Srinagar, Jammu, Pahalgam, Gulmarg, Anantnag, Baramulla, Kupwara, Kishtwar, Doda, Udhampur, Poonch, Rajouri, Katra, Pulwama, Vaishno Devi, Amarnath, Ramban",
    "Ladakh": "Leh, Kargil, Drass, Nubra", "Puducherry": "Pondicherry/puduchcheri, Karaikal",
    "Andaman and Nicobar": "Port Blair/sri vijaya puram, Havelock", "Lakshadweep": "Kavaratti",
    "Chandigarh": "", "Dadra, Nagar Haveli and Daman, Diu": "Daman, Silvassa",
}
# Names that sound like everyday words (gaya = went, agar = if...). They count only
# when followed by "mein / city / shahar / station / district".
SOUNDS_LIKE_A_WORD = {
    "Gaya", "Agra", "Puri", "Salem", "Bhuj", "Leh", "Goa", "Kota", "Durg", "Beed", "Hassan", "Rewa", "Tura", "Erode", "Moga",
    "Doda", "Katra", "Karur", "Satna", "Mahad", "Ziro", "Diva", "Sirsa", "Digha", "Ponda", "Korba", "Raigad", "Kalwa", "Mangan",
    "Anand", "Malda", "Daman", "Sikar", "Dhule", "Jalna", "Udupi", "Chamba", "Rohini", "Bhilai", "Ladakh", "Munger", "Satara", "Ooty", "Ballia",
}
