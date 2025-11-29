"""
Explanation Generator for Low-Literacy Users
Generates simple, context-aware explanations in multiple languages
"""

class ExplanationGenerator:
    def __init__(self):
        self.templates = {
            'en': {
                'verified': "✓ This information is TRUE. We checked it with official government websites like {sources}. You can trust this.",
                'fake': "✗ This is FAKE/SCAM. Do NOT believe it. Government never asks for money for scholarships. Do NOT click any links or share personal details.",
                'misleading': "⚠ Be CAREFUL. We could not verify this information. It might be partially true or false. Check with your school/college before taking action."
            },
            'hi': {
                'verified': "✓ यह जानकारी सही है। हमने इसे सरकारी वेबसाइट {sources} से जांचा है। आप इस पर भरोसा कर सकते हैं।",
                'fake': "✗ यह झूठ/घोटाला है। इस पर विश्वास न करें। सरकार कभी भी छात्रवृत्ति के लिए पैसे नहीं मांगती। किसी भी लिंक पर क्लिक न करें या व्यक्तिगत जानकारी साझा न करें।",
                'misleading': "⚠ सावधान रहें। हम इस जानकारी की पुष्टि नहीं कर सके। यह आंशिक रूप से सच या झूठ हो सकता है। कोई भी कार्रवाई करने से पहले अपने स्कूल/कॉलेज से जांच लें।"
            },
            'mr': {
                'verified': "✓ ही माहिती खरी आहे. आम्ही याची {sources} या सरकारी संकेतस्थळावर तपासणी केली आहे. तुम्ही यावर विश्वास ठेवू शकता.",
                'fake': "✗ हे खोटे/फसवणूक आहे. यावर विश्वास ठेवू नका. शासन शिष्यवृत्तीसाठी कधीही पैसे मागत नाही. कोणत्याही लिंकवर क्लिक करू नका किंवा वैयक्तिक माहिती शेअर करू नका.",
                'misleading': "⚠ सावध रहा. आम्ही या माहितीची पुष्टी करू शकलो नाही. ही अंशतः खरी किंवा खोटी असू शकते. कोणतीही कारवाई करण्यापूर्वी तुमच्या शाळा/महाविद्यालयाशी तपासा."
            },
            'ta': {
                'verified': "✓ இந்த தகவல் உண்மை. நாங்கள் இதை {sources} போன்ற அதிகாரப்பூர்வ அரசு இணையதளங்களில் சரிபார்த்துள்ளோம். நீங்கள் இதை நம்பலாம்.",
                'fake': "✗ இது பொய்/மோசடி. இதை நம்பாதீர்கள். அரசாங்கம் உதவித்தொகைக்கு பணம் கேட்காது. எந்த இணைப்பையும் கிளிக் செய்யாதீர்கள் அல்லது தனிப்பட்ட விவரங்களை பகிராதீர்கள்.",
                'misleading': "⚠ கவனமாக இருங்கள். இந்த தகவலை எங்களால் சரிபார்க்க முடியவில்லை. இது ஓரளவு உண்மையாகவோ அல்லது பொய்யாகவோ இருக்கலாம். எந்த நடவடிக்கையும் எடுப்பதற்கு முன் உங்கள் பள்ளி/கல்லூரியுடன் சரிபார்க்கவும்."
            },
            'te': {
                'verified': "✓ ఈ సమాచారం నిజం. మేము దీనిని {sources} వంటి అధికారిక ప్రభుత్వ వెబ్‌సైట్‌లతో తనిఖీ చేసాము. మీరు దీన్ని విశ్వసించవచ్చు.",
                'fake': "✗ ఇది అబద్ధం/స్కామ్. దీన్ని నమ్మవద్దు. ప్రభుత్వం స్కాలర్‌షిప్‌ల కోసం డబ్బు అడగదు. ఏ లింక్‌లను క్లిక్ చేయవద్దు లేదా వ్యక్తిగత వివరాలను పంచుకోవద్దు.",
                'misleading': "⚠ జాగ్రత్తగా ఉండండి. మేము ఈ సమాచారాన్ని ధృవీకరించలేకపోయాము. ఇది పాక్షికంగా నిజం లేదా అబద్ధం కావచ్చు. ఏదైనా చర్య తీసుకునే ముందు మీ పాఠశాల/కళాశాలతో తనిఖీ చేయండి."
            },
            'bn': {
                'verified': "✓ এই তথ্য সত্য। আমরা {sources} এর মতো সরকারি ওয়েবসাইটে এটি যাচাই করেছি। আপনি এটি বিশ্বাস করতে পারেন।",
                'fake': "✗ এটি মিথ্যা/প্রতারণা। এটি বিশ্বাস করবেন না। সরকার বৃত্তির জন্য কখনও টাকা চায় না। কোনো লিঙ্কে ক্লিক করবেন না বা ব্যক্তিগত তথ্য শেয়ার করবেন না।",
                'misleading': "⚠ সতর্ক থাকুন। আমরা এই তথ্য যাচাই করতে পারিনি। এটি আংশিকভাবে সত্য বা মিথ্যা হতে পারে। কোনো পদক্ষেপ নেওয়ার আগে আপনার স্কুল/কলেজের সাথে যাচাই করুন।"
            }
        }

    def generate(self, status, language='en', sources=None):
        """
        Generate simple explanation based on verification status
        
        Args:
            status: 'Verified', 'Fake', 'Misleading'
            language: Language code (en, hi, mr, ta, te, bn)
            sources: List of source names
        
        Returns:
            Simple explanation string
        """
        lang = language if language in self.templates else 'en'
        status_key = status.lower()
        
        if status_key not in self.templates[lang]:
            status_key = 'misleading'
        
        template = self.templates[lang][status_key]
        
        # Format sources
        source_names = ', '.join([s.get('name', 'Official Source') for s in (sources or [])])
        if not source_names:
            source_names = "government websites"
        
        explanation = template.format(sources=source_names)
        
        return explanation

    def add_safety_tips(self, language='en'):
        """Generate safety tips for users"""
        tips = {
            'en': [
                "Never pay money for government scholarships",
                "Always verify from official .gov.in websites",
                "Don't share Aadhar or bank details on unknown websites",
                "Check with your school/college before applying"
            ],
            'hi': [
                "सरकारी छात्रवृत्ति के लिए कभी पैसे न दें",
                "हमेशा आधिकारिक .gov.in वेबसाइटों से सत्यापित करें",
                "अज्ञात वेबसाइटों पर आधार या बैंक विवरण साझा न करें",
                "आवेदन करने से पहले अपने स्कूल/कॉलेज से जांच लें"
            ],
            'mr': [
                "शासकीय शिष्यवृत्तीसाठी कधीही पैसे देऊ नका",
                "नेहमी अधिकृत .gov.in वेबसाइटवरून सत्यापित करा",
                "अज्ञात वेबसाइटवर आधार किंवा बँक तपशील शेअर करू नका",
                "अर्ज करण्यापूर्वी तुमच्या शाळा/महाविद्यालयाशी तपासा"
            ],
            'ta': [
                "அரசு உதவித்தொகைக்கு பணம் செலுத்த வேண்டாம்",
                "எப்போதும் அதிகாரப்பூர்வ .gov.in இணையதளங்களில் சரிபார்க்கவும்",
                "தெரியாத இணையதளங்களில் ஆதார் அல்லது வங்கி விவரங்களை பகிர வேண்டாம்",
                "விண்ணப்பிக்கும் முன் உங்கள் பள்ளி/கல்லூரியுடன் சரிபார்க்கவும்"
            ],
            'te': [
                "ప్రభుత్వ స్కాలర్‌షిప్‌ల కోసం డబ్బు చెల్లించవద్దు",
                "ఎల్లప్పుడూ అధికారిక .gov.in వెబ్‌సైట్‌ల నుండి ధృవీకరించండి",
                "తెలియని వెబ్‌సైట్‌లలో ఆధార్ లేదా బ్యాంక్ వివరాలను పంచుకోవద్దు",
                "దరఖాస్తు చేసుకునే ముందు మీ పాఠశాల/కళాశాలతో తనిఖీ చేయండి"
            ],
            'bn': [
                "সরকারি বৃত্তির জন্য কখনও টাকা দেবেন না",
                "সবসময় সরকারি .gov.in ওয়েবসাইট থেকে যাচাই করুন",
                "অজানা ওয়েবসাইটে আধার বা ব্যাংক বিবরণ শেয়ার করবেন না",
                "আবেদন করার আগে আপনার স্কুল/কলেজের সাথে যাচাই করুন"
            ]
        }
        return tips.get(language, tips['en'])

explanation_generator = ExplanationGenerator()
