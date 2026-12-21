"""Known places. SUBURBS: name -> extra spellings. LOCALITIES: name -> (suburb, extra spellings).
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
