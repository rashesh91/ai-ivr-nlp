"""
Sample calls for testing the NLP detection pipeline.
Each entry includes the caller's text, expected language, and expected intent.
Run simulator/run_demo.py to test accuracy against the live NLP service.
"""

SAMPLE_CALLS = [
    # ── English ───────────────────────────────────────────────────────────────
    {
        "id": "en_complaint_01",
        "text": "Hello, I purchased a wash basin two months ago and it has been leaking from the base. Two technicians already came but the problem is still there.",
        "expected_language": "english",
        "expected_intent": "complaint",
    },
    {
        "id": "en_installation_01",
        "text": "Hi, I bought a new faucet set and I need someone to come and install it. I don't have a plumber right now.",
        "expected_language": "english",
        "expected_intent": "installation",
    },
    {
        "id": "en_delivery_01",
        "text": "I ordered a shower set two weeks ago and it still hasn't arrived. Can you check the delivery status?",
        "expected_language": "english",
        "expected_intent": "delivery",
    },
    {
        "id": "en_warranty_01",
        "text": "My toilet flush mechanism stopped working after just four months. It should still be under warranty. I need a free replacement.",
        "expected_language": "english",
        "expected_intent": "warranty",
    },
    {
        "id": "en_billing_01",
        "text": "I was quoted twelve thousand rupees but the invoice shows fifteen thousand. There seems to be a discrepancy and I need it resolved.",
        "expected_language": "english",
        "expected_intent": "billing",
    },
    {
        "id": "en_inquiry_01",
        "text": "Can you tell me the address of the nearest dealer in Ahmedabad? I want to see the products before buying.",
        "expected_language": "english",
        "expected_intent": "general_inquiry",
    },
    {
        "id": "en_emergency_01",
        "text": "This is urgent. The pipe connected to the cistern burst and water is flooding my entire bathroom. I need emergency help immediately.",
        "expected_language": "english",
        "expected_intent": "emergency",
    },

    # ── Hindi ─────────────────────────────────────────────────────────────────
    {
        "id": "hi_complaint_01",
        "text": "Namaste, maine teen mahine pehle ek wash basin kharida tha aur uske neeche se paani rista rehta hai. Koi solution nahi mila abhi tak.",
        "expected_language": "hindi",
        "expected_intent": "complaint",
    },
    {
        "id": "hi_installation_01",
        "text": "Mujhe apne naye bathroom mein tap lagwana hai. Kya aap ek technician bhej sakte hain installation ke liye?",
        "expected_language": "hindi",
        "expected_intent": "installation",
    },
    {
        "id": "hi_delivery_01",
        "text": "Maine ek hafta pehle order kiya tha lekin abhi tak delivery nahi aayi. Mera order kahan hai?",
        "expected_language": "hindi",
        "expected_intent": "delivery",
    },
    {
        "id": "hi_warranty_01",
        "text": "Mera geyser sirf chhe mahine mein kharab ho gaya. Yeh warranty mein hona chahiye. Mujhe free repair chahiye.",
        "expected_language": "hindi",
        "expected_intent": "warranty",
    },
    {
        "id": "hi_inquiry_01",
        "text": "Kya aap mujhe batayenge ki Surat mein aapka showroom kahan hai? Main products dekhna chahta hoon.",
        "expected_language": "hindi",
        "expected_intent": "general_inquiry",
    },

    # ── Gujarati ──────────────────────────────────────────────────────────────
    {
        "id": "gu_complaint_01",
        "text": "Namaste, mara bathroom no tap 3 mahina thi leek thai rayo 6e. Ek baar technician aavyo hato pan problem haji che.",
        "expected_language": "gujarati",
        "expected_intent": "complaint",
    },
    {
        "id": "gu_installation_01",
        "text": "Mara ghar ma navu bathroom banyu 6e. Ema faucet install karavo 6e. Koi avi ne karvu 6e shaku ke?",
        "expected_language": "gujarati",
        "expected_intent": "installation",
    },
    {
        "id": "gu_delivery_01",
        "text": "Mane order karela shower set ni delivery nathi avi. Ek aathvadiya thai gayu. Kyare aavse?",
        "expected_language": "gujarati",
        "expected_intent": "delivery",
    },
    {
        "id": "gu_inquiry_01",
        "text": "Tamaro Ahmedabad ma dealer chhe? Maru address aapi shako cho?",
        "expected_language": "gujarati",
        "expected_intent": "general_inquiry",
    },

    # ── Tamil ─────────────────────────────────────────────────────────────────
    {
        "id": "ta_complaint_01",
        "text": "Vanakkam, naan konna bathroom fitting leek aaguthu. Rendu thadavai technician vandhaanga aana sari aagala.",
        "expected_language": "tamil",
        "expected_intent": "complaint",
    },
    {
        "id": "ta_installation_01",
        "text": "Enakku pudhusa faucet vanginen, install pannikka oru aalu anuppuveengala?",
        "expected_language": "tamil",
        "expected_intent": "installation",
    },
    {
        "id": "ta_warranty_01",
        "text": "Enoda shower set oru varusham illama kedu pattuthu. Warranty irukku, free replace pannunga.",
        "expected_language": "tamil",
        "expected_intent": "warranty",
    },

    # ── Telugu ────────────────────────────────────────────────────────────────
    {
        "id": "te_complaint_01",
        "text": "Namaskaaram, naaku bathroom lo tap leek avutundi. Rendu sarlu technician vaccharu, saripovatle.",
        "expected_language": "telugu",
        "expected_intent": "complaint",
    },
    {
        "id": "te_installation_01",
        "text": "Naaku naa inti lo nee faucet install cheyyali. Technician ni pampinchagaraa?",
        "expected_language": "telugu",
        "expected_intent": "installation",
    },
]
