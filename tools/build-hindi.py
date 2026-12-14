# Builds hi/index.html and hi/checkout.html from the English pages, and adds the EN/हिंदी switch,
# hreflang links and the Cloudflare snippet. Run from the repo root on CLEAN English pages: python3 tools/build-hindi.py
import re, os, json
from html.parser import HTMLParser

CF = """<!-- Cloudflare Web Analytics --><script type='module' src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{"token": "4a38aa0cdfb54f1db217774099394284"}'></script><!-- End Cloudflare Web Analytics -->"""
NOTE = 'यह हिंदी संस्करण AI टूल की मदद से, पूरी सावधानी के साथ अनुवाद किया गया है। अनुवाद किसी मूल हिंदी भाषी ने नहीं किया है, इसलिए कहीं-कहीं शब्द अटपटे लग सकते हैं। कोई गलती दिखे तो कृपया हमें <a href="mailto:support@plutoscan.com">support@plutoscan.com</a> पर बताएँ।'
FONT = '    <link href="https://fonts.googleapis.com/css2?family=Noto+Sans+Devanagari:wght@400;500;600;700;800&display=swap" rel="stylesheet" />\n'
SW_CSS = ('.lsw{display:inline-flex;flex:none;border:1px solid rgba(255,255,255,.22);border-radius:999px;overflow:hidden;'
          'font:600 .78rem "Noto Sans Devanagari",Inter,sans-serif;margin-right:6px}'
          '.lsw a{padding:5px 9px;color:#cfcbe8;text-decoration:none;line-height:1.2}'
          '.lsw a.on{background:rgba(126,224,168,.18);color:#7ee0a8}'
          '@media(max-width:480px){.lsw{margin-right:0}.lsw a{padding:4px 7px;font-size:.74rem}.lsw a.on{display:none}'
          '.nav-inner{gap:6px!important}.nav-actions{gap:2px!important}.nav-actions .link-btn{padding:8px 5px!important}'
          '.nav-actions .btn-sm,#navCta{padding:8px 10px!important;font-size:.8rem!important}.brand{font-size:1.12rem!important}}'
          '@media(max-width:360px){.brand{font-size:0!important;gap:0!important}}')
HI_CSS = ('body,h1,h2,h3,h4,p,li,button,input,label,summary,small,b,em,span,a,div{font-family:"Noto Sans Devanagari","Inter",sans-serif}'
          '.kc{letter-spacing:.02em!important;text-transform:none!important}'
          '*{letter-spacing:0!important}h1{line-height:1.22!important}h2{line-height:1.3!important}'
          '.hq2,.hq2 *{font-family:"Noto Sans Devanagari","JetBrains Mono",monospace!important}'
          '.fa,.fas,.far,.fab,.fa-brands,.fa-solid{font-family:"Font Awesome 6 Free","Font Awesome 6 Brands"!important}'
          '.fa-brands,.fab{font-family:"Font Awesome 6 Brands"!important}'
          '.trn{max-width:760px;margin:18px auto 0;padding:12px 16px;border:1px solid rgba(255,255,255,.14);border-radius:12px;'
          'font-size:.84rem;line-height:1.7;color:#b9b5d6;text-align:left}.trn b{color:#e8e9f3}.trn a{color:#7ee0a8}')

def R(s, a, b, n=1):
    c = s.count(a)
    assert c == n, (c, n, a[:80])
    return s.replace(a, b)

class Nodes(HTMLParser):
    """Collects (start, end) offsets of text nodes outside script/style."""
    def __init__(s, src):
        super().__init__(convert_charrefs=False); s.src = src; s.skip = 0; s.spans = []
        s.lines = [0]
        for m in re.finditer('\n', src): s.lines.append(m.end())
    def off(s):
        l, c = s.getpos(); return s.lines[l - 1] + c
    def handle_starttag(s, t, a):
        if t in ('script', 'style'): s.skip += 1
    def handle_endtag(s, t):
        if t in ('script', 'style'): s.skip -= 1
    def handle_data(s, d):
        if not s.skip and d.strip(): o = s.off(); s.spans.append((o, o + len(d)))
    def handle_entityref(s, n):
        pass

def translate_nodes(src, T, used):
    # Merge adjacent data/entity chunks: re-scan the raw text between tags instead.
    out = []; last = 0; skip = 0
    for m in re.finditer(r'<(/?)(script|style)\b[^>]*>|<[^>]+>', src, re.I):
        text = src[last:m.start()]
        if not skip and text.strip():
            key = text.strip()
            if key in T:
                lead = text[:len(text) - len(text.lstrip())]; trail = text[len(text.rstrip()):]
                text = lead + T[key] + trail; used.add(key)
        out.append(text); out.append(m.group(0)); last = m.end()
        if m.group(2): skip += -1 if m.group(1) else 1
    out.append(src[last:])
    return ''.join(out)

def leftovers(src):
    res = []; last = 0; skip = 0
    for m in re.finditer(r'<(/?)(script|style)\b[^>]*>|<[^>]+>', src, re.I):
        text = src[last:m.start()]
        if not skip and re.search('[A-Za-z]{2}', text): res.append(text.strip())
        last = m.end()
        if m.group(2): skip += -1 if m.group(1) else 1
    return res

def fix_paths(s):
    def f(m):
        attr, q, url = m.group(1), m.group(2), m.group(3)
        if re.match(r'(#|https?:|mailto:|/|data:|\.\./|javascript:)', url) or url in ('index.html', 'checkout.html') or url.startswith(('index.html', 'checkout.html')):
            return m.group(0)
        return f'{attr}={q}../{url}{q}'
    s = re.sub(r'\b(href|src|poster|data-src)=(["\'])([^"\']*)\2', f, s)
    s = re.sub(r'url\((icons/)', r'url(../\1', s)
    return s

COMMON_T = {
    'Log In': 'लॉग इन', 'Log Out': 'लॉग आउट', 'Create Account': 'अकाउंट बनाएँ',
    'Email': 'ईमेल', 'Password': 'पासवर्ड', 'Continue With Google': 'Google से जारी रखें', 'or with email': 'या ईमेल से',
    'Terms': 'शर्तें', 'and': 'और', 'Privacy Policy': 'प्राइवेसी पॉलिसी', 'PlutoScan Full Access': 'PlutoScan फ़ुल एक्सेस',
    'PlutoScan Research Scanner': 'PlutoScan रिसर्च स्कैनर', 'Get Full Access': 'पूरा एक्सेस पाएँ',
}

INDEX_RAW = [
    ('<h1>Everything You Need to Learn Crypto. <span>All in One Place.</span></h1>', '<h1>क्रिप्टो सीखने के लिए सब कुछ। <span>एक ही जगह।</span></h1>'),
    ('The Full Course That Takes You from Total Beginner to <span class="u3">Confident in Crypto</span>. No Experience Needed.',
     'एक पूरा कोर्स, जो आपको बिल्कुल शुरुआत से <span class="u3">क्रिप्टो में आत्मविश्वास</span> तक ले जाता है। किसी अनुभव की ज़रूरत नहीं।'),
    ('<h2>The PlutoScan <span>Research Scanner.</span></h2>', '<h2>PlutoScan <span>रिसर्च स्कैनर।</span></h2>'),
    ('<h2>The Only Place You Need to <span class="gold">Learn Crypto.</span></h2>', '<h2>क्रिप्टो सीखने के लिए <span class="gold">बस यही एक जगह काफ़ी है।</span></h2>'),
    ('<p>Everything You Need to Know, All in One Place, for <b class="gprice">$6.99</b>.</p>', '<p>जो कुछ आपको जानना है, सब एक ही जगह, सिर्फ़ <b class="gprice">$6.99</b> में।</p>'),
    ('<div class="a">Email <a href="mailto:support@plutoscan.com">support@plutoscan.com</a> and Justin will help you.</div>',
     '<div class="a"><a href="mailto:support@plutoscan.com">support@plutoscan.com</a> पर ईमेल करें, Justin आपकी मदद करेंगे।</div>'),
    ('<span>Security &amp; Stability</span>', '<span>सुरक्षा और स्थिरता</span>'),
    ('<span>Community &amp; Momentum</span>', '<span>कम्युनिटी और रफ़्तार</span>'),
    ('<strong id="previewTitle">Free Lesson: Common Scams to Avoid</strong>', '<strong id="previewTitle">मुफ़्त पाठ: आम स्कैम जिनसे बचना है</strong>'),
    ('<span>Lesson 10 of 18 · Education only, not financial advice.</span>', '<span>18 में से पाठ 10 · सिर्फ़ शिक्षा, वित्तीय सलाह नहीं।</span>'),
    ('id="previewBuy">Get Full Access · $6.99</button>', 'id="previewBuy">पूरा एक्सेस पाएँ · $6.99</button>'),
    ('Well-Researched <small>· Strong Across the Board</small>', 'वेल-रिसर्च्ड <small>· हर पहलू में मज़बूत</small>'),
]

INDEX_T = dict(COMMON_T, **{
    'PlutoScan: Learn Crypto From Zero, All in One Place': 'PlutoScan: क्रिप्टो शून्य से सीखें, सब कुछ एक ही जगह',
    'Loading…': 'लोड हो रहा है…',
    'The All-in-One': 'सब कुछ एक ही जगह', 'Crypto Course for Beginners': 'शुरुआती लोगों के लिए क्रिप्टो कोर्स',
    'Want to Learn Crypto but Don’t Know Where to Start?': 'क्रिप्टो सीखना चाहते हैं, पर समझ नहीं आ रहा कि शुरुआत कहाँ से करें?',
    'Full Course': 'पूरा कोर्स', '18 Lessons, Step by Step': '18 पाठ, कदम-दर-कदम',
    'Research Any Coin, Fast': 'किसी भी कॉइन की जल्दी रिसर्च करें',
    'Watch a Free Lesson: Common Scams to Avoid': 'मुफ़्त पाठ देखें: आम स्कैम जिनसे बचना है',
    'Full Access': 'पूरा एक्सेस', 'No Subscription · Pay Once': 'कोई सब्सक्रिप्शन नहीं · सिर्फ़ एक बार भुगतान',
    'One-Time Payment · Lifetime Access · Secure Checkout by Stripe': 'एक बार भुगतान · हमेशा के लिए एक्सेस · Stripe से सुरक्षित चेकआउट',
    '14-Day Refund Policy': '14 दिन की रिफ़ंड पॉलिसी',
    'Changed your mind early? Get your $6.99 back. See terms.': 'जल्दी मन बदल गया? अपने $6.99 वापस पाएँ। शर्तें देखें।',
    '18 Lessons': '18 पाठ', '18 Videos': '18 वीडियो',
    '“I built PlutoScan to give regular people a quick, honest look at crypto. No hype, no buy signals.”':
        '“मैंने PlutoScan इसलिए बनाया ताकि आम लोग क्रिप्टो को जल्दी और ईमानदारी से समझ सकें। कोई हाइप नहीं, कोई ख़रीदने के सिग्नल नहीं।”',
    'Justin, Founder ·': 'Justin, संस्थापक ·',
    'Your Course': 'आपका कोर्स', 'Lesson 4 of 18': '18 में से पाठ 4', 'PART 2 · LESSON 4': 'भाग 2 · पाठ 4',
    'Wallets and Self-Custody': 'वॉलेट और सेल्फ़-कस्टडी', 'Video': 'वीडियो', 'Guide': 'गाइड', 'Quiz': 'क्विज़',
    'The Launchpad': 'लॉन्चपैड', 'Navigating the Nebula': 'नेबुला की सैर', 'Gravity Wells': 'ग्रैविटी वेल्स',
    'The Atlas': 'एटलस', 'Mission Control': 'मिशन कंट्रोल',
    '3 lessons': '3 पाठ', '5 lessons': '5 पाठ', '4 lessons': '4 पाठ', '3 Lessons': '3 पाठ', '5 Lessons': '5 पाठ', '4 Lessons': '4 पाठ',
    'Lessons': 'पाठ', 'Scanner': 'स्कैनर', 'Glossary': 'शब्दकोश', 'Watchlist': 'वॉचलिस्ट', 'Example Screen': 'उदाहरण स्क्रीन',
    'Is This for You?': 'क्या यह आपके लिए है?', 'Made for Beginners.': 'शुरुआती लोगों के लिए बना।',
    'A Great Fit If You…': 'आपके लिए सही है, अगर आप…', 'Are brand new to crypto': 'क्रिप्टो में बिल्कुल नए हैं',
    'Want to learn in the right order, step by step': 'सही क्रम में, कदम-दर-कदम सीखना चाहते हैं',
    'Want to research a coin before you buy it': 'कोई कॉइन ख़रीदने से पहले उसकी रिसर्च करना चाहते हैं',
    'Prefer short videos in plain English': 'आसान हिंदी में छोटे वीडियो पसंद करते हैं',
    'Not for You If You Want…': 'आपके लिए नहीं है, अगर आप चाहते हैं…',
    'Buy or sell signals': 'ख़रीदने या बेचने के सिग्नल', 'Get-rich-quick promises': 'जल्दी अमीर बनने के वादे',
    'Advanced trading strategies': 'एडवांस्ड ट्रेडिंग रणनीतियाँ',
    "What's Inside": 'अंदर क्या है', 'One Course. Everything Included.': 'एक कोर्स। सब कुछ शामिल।',
    "No more jumping between videos, forums and blogs. It's all right here.": 'अब वीडियो, फ़ोरम और ब्लॉग के बीच भटकने की ज़रूरत नहीं। सब कुछ यहीं है।',
    '18 Video Lessons': '18 वीडियो पाठ', 'Short, Plain-English Videos': 'छोटे वीडियो, आसान हिंदी में',
    'Written Guides': 'लिखित गाइड', 'Read Along at Your Own Pace': 'अपनी रफ़्तार से साथ-साथ पढ़ें',
    'Quick Checks': 'छोटे क्विज़', 'An Explanation for Every Answer': 'हर जवाब की व्याख्या',
    '120+ Term Glossary': '120+ शब्दों का शब्दकोश', 'Every Crypto Word, Explained': 'क्रिप्टो का हर शब्द, समझाया हुआ',
    'Research Scanner': 'रिसर्च स्कैनर', 'Check Any Coin, from Day One': 'पहले दिन से किसी भी कॉइन की जाँच करें',
    'Lifetime Access': 'हमेशा के लिए एक्सेस', 'Plus All Future Updates': 'साथ में आगे के सभी अपडेट',
    'Your Results': 'आपके नतीजे', "What You'll Be Able to Do.": 'आप क्या कर पाएँगे।',
    'After Step 1': 'चरण 1 के बाद', 'Explain How Crypto Actually Works': 'समझा पाएँगे कि क्रिप्टो असल में कैसे काम करता है',
    'After Step 2': 'चरण 2 के बाद', 'Set Up and Protect Your Own Wallet': 'अपना वॉलेट सेट अप करके उसे सुरक्षित रख पाएँगे',
    'After Step 3': 'चरण 3 के बाद', 'Spot Common Scams and Hidden Fees': 'आम स्कैम और छिपी फ़ीस पहचान पाएँगे',
    'After Steps 4–5': 'चरण 4–5 के बाद', 'Read Market Data and Research Any Coin': 'मार्केट डेटा पढ़ पाएँगे और किसी भी कॉइन की रिसर्च कर पाएँगे',
    'Included With Every Membership': 'हर मेंबरशिप में शामिल',
    'Research Any Coin, Fast.': 'किसी भी कॉइन की जल्दी रिसर्च करें।',
    '12 Research Checks': '12 रिसर्च जाँचें', 'Live Market Data': 'लाइव मार्केट डेटा', 'One Clear Score': 'एक साफ़ स्कोर',
    'Example scan with example data. A research aid, never a buy or sell signal. Market data from CoinGecko can be delayed.':
        'उदाहरण डेटा के साथ उदाहरण स्कैन। यह रिसर्च में मदद है, कभी भी ख़रीदने या बेचने का सिग्नल नहीं। CoinGecko का मार्केट डेटा देर से आ सकता है।',
    'Live Data Loaded': 'लाइव डेटा लोड हुआ', '12 of 12 Checked': '12 में से 12 जाँचें पूरी',
    'Live': 'लाइव', 'Name or Ticker': 'नाम या टिकर', 'E': 'उ', 'Example Coin': 'उदाहरण कॉइन', 'EXC · Example Data': 'EXC · उदाहरण डेटा',
    'Waiting for a coin…': 'कॉइन का इंतज़ार…', 'Security': 'सुरक्षा', 'Stability': 'स्थिरता', 'Fundamentals': 'बुनियादी बातें',
    'Community': 'कम्युनिटी', 'Momentum': 'रफ़्तार', 'Missed': 'छूटा',
    'All 12 Checks Unlock With Full Access': 'पूरे एक्सेस के साथ सभी 12 जाँचें खुलती हैं',
    'Visible to Members Only': 'सिर्फ़ मेंबर्स को दिखता है', '0 of 12 checked': '12 में से 0 जाँचें',
    'Data: CoinGecko': 'डेटा: CoinGecko', 'From the Founder': 'संस्थापक की ओर से',
    "Hi, I'm Justin. Crypto felt confusing and full of hype, so I built PlutoScan to give regular people a quick, honest look at any coin. I put everything I wish I'd had when I started into one place: clear lessons in the right order, and a Scanner that does the busy work for you. No hype, no buy signals, just the knowledge to make your own decisions.":
        'नमस्ते, मैं Justin हूँ। क्रिप्टो मुझे उलझा हुआ और हाइप से भरा लगा, इसलिए मैंने PlutoScan बनाया, ताकि आम लोग किसी भी कॉइन को जल्दी और ईमानदारी से समझ सकें। जब मैंने शुरुआत की थी, तब जो कुछ मैं चाहता था कि मेरे पास होता, वह सब मैंने एक जगह रख दिया है: सही क्रम में साफ़ पाठ, और एक स्कैनर जो मेहनत वाला काम आपके लिए कर देता है। कोई हाइप नहीं, कोई ख़रीदने के सिग्नल नहीं, बस वह जानकारी जिससे आप अपने फ़ैसले ख़ुद ले सकें।',
    'Justin, Founder of PlutoScan ·': 'Justin, PlutoScan के संस्थापक ·',
    'What You Get': 'आपको क्या मिलता है', 'A Complete Crypto Education.': 'क्रिप्टो की पूरी शिक्षा।',
    'Full Course and PlutoScan Research Scanner.': 'पूरा कोर्स और PlutoScan रिसर्च स्कैनर।',
    '18 Video Lessons, from Zero to Confident': '18 वीडियो पाठ, शून्य से आत्मविश्वास तक',
    'Written Guides for Every Lesson': 'हर पाठ के लिए लिखित गाइड',
    'Quizzes with an Explanation for Every Answer': 'क्विज़, हर जवाब की व्याख्या के साथ',
    'Glossary of 120+ Crypto Terms': '120+ क्रिप्टो शब्दों का शब्दकोश',
    'PlutoScan Research Scanner and Watchlist': 'PlutoScan रिसर्च स्कैनर और वॉचलिस्ट',
    'Lifetime Access, Including All Future Updates': 'हमेशा के लिए एक्सेस, आगे के सभी अपडेट के साथ',
    'Full Access · One-Time Payment': 'पूरा एक्सेस · एक बार भुगतान',
    'One Low Price. Everything Included.': 'एक कम कीमत। सब कुछ शामिल।',
    'No Subscription. Nothing Else to Buy.': 'कोई सब्सक्रिप्शन नहीं। और कुछ ख़रीदना नहीं।',
    'Secure Checkout by Stripe': 'Stripe से सुरक्षित चेकआउट',
    'Your Path': 'आपका रास्ता', 'From Zero to Confident in 5 Steps.': '5 चरणों में शून्य से आत्मविश्वास तक।',
    'Each lesson unlocks after the one before it, so nothing gets skipped.': 'हर पाठ पिछले पाठ के बाद खुलता है, ताकि कुछ भी छूटे नहीं।',
    'YOU': 'आप', 'Total Beginner': 'बिल्कुल शुरुआती', 'No Experience Needed': 'किसी अनुभव की ज़रूरत नहीं',
    'How Crypto Actually Works': 'क्रिप्टो असल में कैसे काम करता है', 'Scams, Emotions and Fees': 'स्कैम, भावनाएँ और फ़ीस',
    'Reading Market Data': 'मार्केट डेटा पढ़ना', 'Your Research System': 'आपका रिसर्च सिस्टम',
    'Ready': 'तैयार', 'Research Coins on Your Own': 'ख़ुद कॉइन की रिसर्च करें',
    'Before You Start': 'शुरू करने से पहले', 'Quick Answers': 'छोटे जवाब',
    'How Long Does the Course Take?': 'कोर्स में कितना समय लगता है?',
    'There are 18 short lessons, each with its own video, a written guide and a quick check. Go at your own pace, on your phone or computer.':
        'इसमें 18 छोटे पाठ हैं, हर पाठ के साथ उसका अपना वीडियो, एक लिखित गाइड और एक छोटा क्विज़। अपनी रफ़्तार से सीखें, फ़ोन पर या कंप्यूटर पर।',
    'What If I Get Stuck?': 'अगर मैं कहीं अटक जाऊँ तो?',
    'When can I use the Research Scanner?': 'मैं रिसर्च स्कैनर कब इस्तेमाल कर सकता हूँ?',
    'Right away. The Scanner is open from day one, and every check names the lesson that explains it. It is a research aid, never a buy or sell signal.':
        'तुरंत। स्कैनर पहले दिन से खुला है, और हर जाँच उस पाठ का नाम बताती है जो उसे समझाता है। यह रिसर्च में मदद है, कभी भी ख़रीदने या बेचने का सिग्नल नहीं।',
    'Do I need any crypto experience?': 'क्या मुझे क्रिप्टो का कोई अनुभव चाहिए?',
    'None. Lesson 1 starts from zero and each lesson unlocks only after the one before it, so you learn everything in the right order.':
        'बिल्कुल नहीं। पाठ 1 शून्य से शुरू होता है और हर पाठ पिछले पाठ के बाद ही खुलता है, ताकि आप सब कुछ सही क्रम में सीखें।',
    'Is this financial advice? Will you tell me what to buy?': 'क्या यह वित्तीय सलाह है? क्या आप बताएँगे कि क्या ख़रीदना है?',
    'No. PlutoScan is education and a research aid. We never recommend coins or give buy or sell signals.':
        'नहीं। PlutoScan एक शिक्षा और रिसर्च में मदद का साधन है। हम कभी किसी कॉइन की सिफ़ारिश नहीं करते और न ही ख़रीदने या बेचने के सिग्नल देते हैं।',
    'Do I need to buy crypto to use it?': 'क्या इसे इस्तेमाल करने के लिए मुझे क्रिप्टो ख़रीदना होगा?',
    'No. You can finish every lesson and scan any coin without owning crypto.': 'नहीं। आप बिना कोई क्रिप्टो रखे हर पाठ पूरा कर सकते हैं और किसी भी कॉइन को स्कैन कर सकते हैं।',
    'Is checkout secure?': 'क्या चेकआउट सुरक्षित है?',
    "Yes. Payments are handled by Stripe's secure checkout. PlutoScan never sees or stores your card details.":
        'हाँ। भुगतान Stripe के सुरक्षित चेकआउट से होता है। PlutoScan आपके कार्ड की जानकारी कभी नहीं देखता और न ही सेव करता है।',
    'PlutoScan is an educational platform. Course content and the Research Scanner are provided for informational purposes only and do not constitute financial, investment, tax or legal advice. Cryptocurrency is highly volatile and you can lose some or all of your money. Always do your own research. Market data is provided by':
        'PlutoScan एक शैक्षिक प्लेटफ़ॉर्म है। कोर्स की सामग्री और रिसर्च स्कैनर सिर्फ़ जानकारी के लिए हैं, और ये वित्तीय, निवेश, टैक्स या कानूनी सलाह नहीं हैं। क्रिप्टोकरेंसी में बहुत उतार-चढ़ाव होता है और आप अपना कुछ या सारा पैसा खो सकते हैं। हमेशा अपनी रिसर्च ख़ुद करें। मार्केट डेटा',
    'and may be delayed or inaccurate.': 'से आता है, और यह देर से आ सकता है या गलत हो सकता है।',
    "What You'll Learn": 'आप क्या सीखेंगे', 'FAQ': 'सवाल-जवाब', 'Support': 'सहायता',
    'Refund Policy': 'रिफ़ंड पॉलिसी', 'Terms of Use': 'इस्तेमाल की शर्तें',
    '$6.99 · One-Time Payment': '$6.99 · एक बार भुगतान',
    'Log in': 'लॉग इन', 'Welcome back.': 'फिर से स्वागत है।', 'Forgot Password?': 'पासवर्ड भूल गए?',
    'Your account keeps your purchase and progress safe across devices. By continuing you agree to our':
        'आपका अकाउंट आपकी ख़रीद और प्रगति को हर डिवाइस पर सुरक्षित रखता है। आगे बढ़कर आप हमारी',
    'Free Lesson: Common Scams to Avoid': 'मुफ़्त पाठ: आम स्कैम जिनसे बचना है',
    'Lesson 10 of 18 · Education only, not financial advice.': '18 में से पाठ 10 · सिर्फ़ शिक्षा, वित्तीय सलाह नहीं।',
    'Get Full Access · $6.99': 'पूरा एक्सेस पाएँ · $6.99',
})

INDEX_ATTR = {
    'PlutoScan home': 'PlutoScan होम', 'Justin, Founder of PlutoScan': 'Justin, PlutoScan के संस्थापक',
    'Drawing of the PlutoScan course on a phone': 'फ़ोन पर PlutoScan कोर्स का चित्र',
    'Animated example of the PlutoScan Research Scanner checking an example coin and scoring 95 percent, Well-Researched':
        'PlutoScan रिसर्च स्कैनर का एनिमेटेड उदाहरण, जो एक उदाहरण कॉइन की जाँच करके 95 प्रतिशत, वेल-रिसर्च्ड स्कोर देता है',
    'Product': 'प्रोडक्ट', 'Support and policies': 'सहायता और पॉलिसी', 'Close': 'बंद करें', 'Dismiss': 'हटाएँ',
}

AUTH_JS = [
    ("'Enter your account email and we\\'ll send you a reset link.'", "'अपने अकाउंट का ईमेल डालें, हम आपको पासवर्ड रीसेट लिंक भेजेंगे।'"),
    ("'That email address doesn\\'t look right.'", "'यह ईमेल पता सही नहीं लग रहा।'"),
    ("'Create your account'", "'अपना अकाउंट बनाएँ'"), ("'Reset your password'", "'अपना पासवर्ड रीसेट करें'"),
    ("'Create Account & Continue'", "'अकाउंट बनाएँ और आगे बढ़ें'"), ("'Log In & Continue'", "'लॉग इन करें और आगे बढ़ें'"),
    ("'Send Reset Link'", "'रीसेट लिंक भेजें'"), ("'<button type=\"button\" data-mode=\"login\">Back to Log In</button>'", "'<button type=\"button\" data-mode=\"login\">वापस लॉग इन पर</button>'"),
    ("'That email already has an account. Try logging in instead.'", "'इस ईमेल का अकाउंट पहले से है। इसके बजाय लॉग इन करें।'"),
    ("'That email already has an account. Log in instead.'", "'इस ईमेल का अकाउंट पहले से है। इसके बजाय लॉग इन करें।'"),
    ("'Incorrect email or password.'", "'ईमेल या पासवर्ड गलत है।'"), ("'No account found with that email.'", "'इस ईमेल से कोई अकाउंट नहीं मिला।'"),
    ("'Use a password with at least 6 characters.'", "'कम से कम 6 अक्षरों वाला पासवर्ड रखें।'"),
    ("'Too many attempts. Please wait a moment and try again.'", "'बहुत ज़्यादा कोशिशें हो गईं। थोड़ी देर रुककर फिर कोशिश करें।'"),
    ("'Network error. Check your connection and try again.'", "'नेटवर्क में दिक्कत है। अपना कनेक्शन जाँचें और फिर कोशिश करें।'"),
    ("'That email is registered with a password. Log in with your password instead.'", "'यह ईमेल पासवर्ड के साथ रजिस्टर है। इसके बजाय अपने पासवर्ड से लॉग इन करें।'"),
    ("'Your browser blocked the Google sign-in popup. Allow popups and try again.'", "'आपके ब्राउज़र ने Google साइन-इन पॉपअप रोक दिया। पॉपअप की अनुमति दें और फिर कोशिश करें।'"),
    ("'Something went wrong. Please try again.'", "'कुछ गड़बड़ हो गई। कृपया फिर कोशिश करें।'"),
    ("'Enter your email address.'", "'अपना ईमेल पता डालें।'"), ("'Enter your password.'", "'अपना पासवर्ड डालें।'"), ("'Enter a password.'", "'पासवर्ड डालें।'"),
    ("'Sending…'", "'भेज रहे हैं…'"), ("'Logging in…'", "'लॉग इन हो रहा है…'"), ("'Creating account…'", "'अकाउंट बन रहा है…'"),
    ("'If an account exists for that email, a reset link is on its way. Check your inbox (and spam).'", "'अगर इस ईमेल का अकाउंट है, तो रीसेट लिंक भेजा जा रहा है। अपना इनबॉक्स (और स्पैम) देखें।'"),
    ("'Opening your course…'", "'आपका कोर्स खुल रहा है…'"),
]

INDEX_JS = AUTH_JS + [
    ("'Loading…'", "'लोड हो रहा है…'"),
    ("$('authTitle').textContent = 'Log in';", "$('authTitle').textContent = 'लॉग इन';"),
    ("'Log in to continue to secure checkout.'", "'सुरक्षित चेकआउट पर जाने के लिए लॉग इन करें।'"),
    ("'Welcome back. Pick up where you left off.'", "'फिर से स्वागत है। जहाँ छोड़ा था, वहीं से शुरू करें।'"),
    ("checkout ? 'लॉग इन करें और आगे बढ़ें' : 'Log In'", "checkout ? 'लॉग इन करें और आगे बढ़ें' : 'लॉग इन'"),
    ("'New to PlutoScan? <button type=\"button\" data-mode=\"signup\">Create an Account</button>'", "'PlutoScan पर नए हैं? <button type=\"button\" data-mode=\"signup\">अकाउंट बनाएँ</button>'"),
    ("'One quick step, then straight to secure checkout.'", "'बस एक छोटा कदम, फिर सीधे सुरक्षित चेकआउट।'"),
    ("'Create a free account to get started.'", "'शुरू करने के लिए मुफ़्त अकाउंट बनाएँ।'"),
    ("checkout ? 'अकाउंट बनाएँ और आगे बढ़ें' : 'Create Account'", "checkout ? 'अकाउंट बनाएँ और आगे बढ़ें' : 'अकाउंट बनाएँ'"),
    ("'Already have an account? <button type=\"button\" data-mode=\"login\">Log In</button>'", "'पहले से अकाउंट है? <button type=\"button\" data-mode=\"login\">लॉग इन</button>'"),
    ("'Opening checkout…'", "'चेकआउट खुल रहा है…'"),
    ("'You\\'re logged in. Get lifetime access to unlock all 18 lessons and the Research Scanner.'", "'आप लॉग इन हैं। सभी 18 पाठ और रिसर्च स्कैनर खोलने के लिए हमेशा का एक्सेस पाएँ।'"),
    ("navCta.textContent = 'Get Full Access'", "navCta.textContent = 'पूरा एक्सेस पाएँ'"),
    ("navCta.textContent = 'Create Account'", "navCta.textContent = 'अकाउंट बनाएँ'"),
    ("'<i class=\"fas fa-play\"></i> My Course'", "'<i class=\"fas fa-play\"></i> मेरा कोर्स'"),
    ("el.textContent = 'Continue Learning'", "el.textContent = 'सीखना जारी रखें'"),
    ("'Checkout was cancelled and you haven\\'t been charged. You can start again whenever you\\'re ready.'", "'चेकआउट रद्द हो गया और आपसे कोई पैसा नहीं लिया गया। जब तैयार हों, फिर से शुरू कर सकते हैं।'"),
    ("'Your account doesn\\'t have course access yet. Unlock full access below to get every lesson.'", "'आपके अकाउंट में अभी कोर्स का एक्सेस नहीं है। हर पाठ पाने के लिए नीचे पूरा एक्सेस लें।'"),
    ("'We\\'re still confirming your payment with Stripe. This usually takes a few seconds. <a href=\"plutoscan-modules.html?purchase=success\">Try opening your course again</a>.'",
     "'हम अभी Stripe से आपके भुगतान की पुष्टि कर रहे हैं। इसमें आम तौर पर कुछ सेकंड लगते हैं। <a href=\"../plutoscan-modules.html?purchase=success\">अपना कोर्स फिर से खोलकर देखें</a>।'"),
    ("'We couldn\\'t load your course just now. Please refresh, or try again in a minute.'", "'अभी आपका कोर्स लोड नहीं हो सका। कृपया पेज रिफ़्रेश करें, या एक मिनट बाद फिर कोशिश करें।'"),
    ("window.location.href = 'plutoscan-modules.html'", "window.location.href = '../plutoscan-modules.html'"),
    ("ptxt.textContent='Waiting for a coin…'", "ptxt.textContent='कॉइन का इंतज़ार…'"),
    ("cnt.textContent='0 of 12 checked'", "cnt.textContent='12 में से 0 जाँचें'"),
    ("q.textContent='Example Coin'", "q.textContent='उदाहरण कॉइन'"),
    ("ptxt.textContent='Live data loaded'", "ptxt.textContent='लाइव डेटा लोड हुआ'"),
    ("cnt.textContent='12 of 12 checked'", "cnt.textContent='12 में से 12 जाँचें'"),
    ("for(const ch of 'Example Coin')", "for(const ch of 'उदाहरण कॉइन')"),
    ("'Fetching live market data…'", "'लाइव मार्केट डेटा ला रहे हैं…'"),
    ("'Running 12 research checks…'", "'12 रिसर्च जाँचें चल रही हैं…'"),
    ("cnt.textContent=(i+1)+' of 12 checked'", "cnt.textContent='12 में से '+(i+1)+' जाँचें'"),
    ("ptxt.textContent='Scan complete'", "ptxt.textContent='स्कैन पूरा'"),
    ("window.location.href = 'videos/free-preview-lesson-10.mp4'", "window.location.href = '../videos/free-preview-lesson-10-hi.mp4'"),
]

CHECKOUT_RAW = [
    ('<h1>Your Complete Crypto Course, <span class="text-gradient">All in One Place.</span></h1>', '<h1>आपका पूरा क्रिप्टो कोर्स, <span class="text-gradient">एक ही जगह।</span></h1>'),
    ('Payments processed securely by Stripe. We never see your card details. By continuing you agree to the <a href="terms.html">Terms</a> and <a href="privacy.html">Privacy Policy</a>.',
     'भुगतान Stripe से सुरक्षित तरीके से होता है। हम आपके कार्ड की जानकारी कभी नहीं देखते। आगे बढ़कर आप <a href="terms.html">शर्तों</a> और <a href="privacy.html">प्राइवेसी पॉलिसी</a> से सहमत होते हैं।'),
    ('<span>&nbsp; Back</span>', '<span>&nbsp; वापस</span>'),
    ('id="claimSubmitBtn">Save Password &amp; Start Learning</button>', 'id="claimSubmitBtn">पासवर्ड सेव करें और सीखना शुरू करें</button>'),
    ('id="authSubmitBtn">Create Account &amp; Continue</button>', 'id="authSubmitBtn">अकाउंट बनाएँ और आगे बढ़ें</button>'),
]

CHECKOUT_T = dict(COMMON_T, **{
    'Get Full Access — PlutoScan': 'पूरा एक्सेस पाएँ — PlutoScan',
    'Redirecting to secure checkout…': 'सुरक्षित चेकआउट पर ले जा रहे हैं…',
    'Secure checkout': 'सुरक्षित चेकआउट', 'Review': 'समीक्षा', 'Payment': 'भुगतान', 'Set Password': 'पासवर्ड सेट करें', 'Start Learning': 'सीखना शुरू करें',
    '18 Lessons, Including the PlutoScan Research Scanner. One Payment, Yours for Life.': '18 पाठ, साथ में PlutoScan रिसर्च स्कैनर। एक बार भुगतान, हमेशा के लिए आपका।',
    'Your Order': 'आपका ऑर्डर', 'Included': 'शामिल', 'Data Widget and Watchlist': 'डेटा विजेट और वॉचलिस्ट',
    '18 Video Lessons and Written Guides': '18 वीडियो पाठ और लिखित गाइड', 'Knowledge Checks with Explanations': 'व्याख्या के साथ क्विज़',
    '120+ Term Glossary': '120+ शब्दों का शब्दकोश', 'All Future Updates': 'आगे के सभी अपडेट',
    'Total today': 'आज का कुल', 'Charged once. Taxes, if any, are shown by Stripe.': 'एक ही बार लिया जाएगा। कोई टैक्स हो, तो Stripe दिखाएगा।',
    'Price': 'कीमत', 'USD, one-time': 'USD, एक बार', 'One-time payment.': 'एक बार भुगतान।',
    'No subscription, no upsells, no recurring charges.': 'कोई सब्सक्रिप्शन नहीं, कोई अतिरिक्त बिक्री नहीं, कोई बार-बार का चार्ज नहीं।',
    'Switch': 'बदलें',
    'No account needed yet. Pay first, then set your password on the next screen.': 'अभी अकाउंट की ज़रूरत नहीं। पहले भुगतान करें, फिर अगली स्क्रीन पर अपना पासवर्ड सेट करें।',
    'Continue to Checkout · $6.99': 'चेकआउट पर जाएँ · $6.99',
    'Already have an account?': 'पहले से अकाउंट है?', 'Log In First': 'पहले लॉग इन करें',
    'Finishing your purchase…': 'आपकी ख़रीद पूरी हो रही है…', 'This takes a few seconds.': 'इसमें कुछ सेकंड लगते हैं।',
    'Choose a password': 'पासवर्ड चुनें', 'Save Password': 'पासवर्ड सेव करें',
    'Create your account': 'अपना अकाउंट बनाएँ', 'One quick step, then straight to secure payment.': 'बस एक छोटा कदम, फिर सीधे सुरक्षित भुगतान।',
    'Continue': 'आगे बढ़ें',
    'What happens next': 'आगे क्या होगा', 'About Two Minutes to Your First Lesson': 'आपके पहले पाठ तक लगभग दो मिनट',
    "Pay once on Stripe's secure page": 'Stripe के सुरक्षित पेज पर एक बार भुगतान करें',
    'Stripe handles your card and asks for your email. PlutoScan never sees or stores your card details.':
        'Stripe आपका कार्ड संभालता है और आपका ईमेल पूछता है। PlutoScan आपके कार्ड की जानकारी कभी नहीं देखता और न ही सेव करता है।',
    'You come back here and pick a password for that email. It keeps your purchase and progress safe on every device.':
        'आप यहाँ वापस आते हैं और उस ईमेल के लिए पासवर्ड चुनते हैं। इससे आपकी ख़रीद और प्रगति हर डिवाइस पर सुरक्षित रहती है।',
    'Land straight in your course': 'सीधे अपने कोर्स में पहुँचें', 'Lesson 1 is ready to start.': 'पाठ 1 शुरू होने के लिए तैयार है।',
    'Before you buy': 'ख़रीदने से पहले', 'Quick Answers': 'छोटे जवाब',
    "I'm a complete beginner. Is this too advanced?": 'मैं बिल्कुल शुरुआती हूँ। क्या यह बहुत मुश्किल है?',
    "No. Lesson 1 starts from zero, and each lesson only unlocks after the one before it, so you're never thrown in the deep end.":
        'नहीं। पाठ 1 शून्य से शुरू होता है, और हर पाठ पिछले पाठ के बाद ही खुलता है, इसलिए आपको कभी अचानक मुश्किल चीज़ों में नहीं धकेला जाता।',
    'Do I need to own any crypto?': 'क्या मेरे पास कोई क्रिप्टो होना ज़रूरी है?',
    'No. You can finish every lesson and use the Scanner without owning any crypto. The course is designed so you learn the safety habits before you put money in.':
        'नहीं। आप बिना कोई क्रिप्टो रखे हर पाठ पूरा कर सकते हैं और स्कैनर इस्तेमाल कर सकते हैं। कोर्स इस तरह बना है कि पैसा लगाने से पहले आप सुरक्षा की आदतें सीख लें।',
    'Is this financial advice?': 'क्या यह वित्तीय सलाह है?',
    "No. PlutoScan is education. The Scanner produces a research-readiness score from public data. It's a structured starting point for your own research, not a buy or sell signal.":
        'नहीं। PlutoScan शिक्षा है। स्कैनर सार्वजनिक डेटा से एक रिसर्च-तैयारी स्कोर बनाता है। यह आपकी अपनी रिसर्च के लिए एक व्यवस्थित शुरुआत है, ख़रीदने या बेचने का सिग्नल नहीं।',
    'Can I use it on my phone?': 'क्या मैं इसे अपने फ़ोन पर इस्तेमाल कर सकता हूँ?',
    'Yes. It works in any modern browser on desktop, tablet and phone. Log in on any device to pick up your lessons where you left off.':
        'हाँ। यह डेस्कटॉप, टैबलेट और फ़ोन के किसी भी नए ब्राउज़र में चलता है। किसी भी डिवाइस पर लॉग इन करें और अपने पाठ वहीं से शुरू करें जहाँ छोड़े थे।',
    'Back to My Order': 'वापस मेरे ऑर्डर पर', 'One-Time Payment · Lifetime Access': 'एक बार भुगतान · हमेशा के लिए एक्सेस',
    'PlutoScan · Education only, not financial advice.': 'PlutoScan · सिर्फ़ शिक्षा, वित्तीय सलाह नहीं।',
    'Refunds': 'रिफ़ंड', 'Privacy': 'प्राइवेसी', 'Contact': 'संपर्क',
})

CHECKOUT_ATTR = {
    'PlutoScan home': 'PlutoScan होम', 'Checkout progress': 'चेकआउट की प्रगति', 'Policies': 'पॉलिसी', 'Close': 'बंद करें',
    'Accepted payment methods: Visa, Mastercard, American Express, Apple Pay, Google Pay': 'स्वीकार किए जाने वाले भुगतान के तरीके: Visa, Mastercard, American Express, Apple Pay, Google Pay',
}

CHECKOUT_JS = AUTH_JS + [
    ("'Log in to continue'", "'आगे बढ़ने के लिए लॉग इन करें'"),
    ("'Welcome back. Log in and we\\'ll take you to secure payment.'", "'फिर से स्वागत है। लॉग इन करें, हम आपको सुरक्षित भुगतान पर ले चलेंगे।'"),
    ("'New to PlutoScan? <button type=\"button\" data-mode=\"signup\">Create an Account</button> · <button type=\"button\" data-mode=\"reset\">Forgot Password?</button>'",
     "'PlutoScan पर नए हैं? <button type=\"button\" data-mode=\"signup\">अकाउंट बनाएँ</button> · <button type=\"button\" data-mode=\"reset\">पासवर्ड भूल गए?</button>'"),
    ("'Already have an account? <button type=\"button\" data-mode=\"login\">Log In</button>'", "'पहले से अकाउंट है? <button type=\"button\" data-mode=\"login\">लॉग इन</button>'"),
    ("'One quick step, then straight to secure payment.'", "'बस एक छोटा कदम, फिर सीधे सुरक्षित भुगतान।'"),
    ("'Redirecting to secure checkout…'", "'सुरक्षित चेकआउट पर ले जा रहे हैं…'"),
    ("'Try Again: Continue to Checkout · $6.99'", "'फिर कोशिश करें: चेकआउट पर जाएँ · $6.99'"),
    ("'We couldn\\'t start checkout (' + code + '). Please try again in a moment.'", "'चेकआउट शुरू नहीं हो सका (' + code + ')। कृपया थोड़ी देर में फिर कोशिश करें।'"),
    ("'You already own PlutoScan. Opening your course…'", "'PlutoScan पहले से आपका है। आपका कोर्स खुल रहा है…'"),
    ("'Payment received. Confirming with Stripe…'", "'भुगतान मिल गया। Stripe से पुष्टि हो रही है…'"),
    ("'This can take a few seconds.'", "'इसमें कुछ सेकंड लग सकते हैं।'"),
    ("'Payment received! Choose your password.'", "'भुगतान मिल गया! अपना पासवर्ड चुनें।'"),
    ("'Use it with this email to log in on any device.'", "'किसी भी डिवाइस पर लॉग इन करने के लिए इसे इसी ईमेल के साथ इस्तेमाल करें।'"),
    ("'Payment received! Log in to start.'", "'भुगतान मिल गया! शुरू करने के लिए लॉग इन करें।'"),
    ("'This email already has a PlutoScan account. Log in and your course opens.'", "'इस ईमेल का PlutoScan अकाउंट पहले से है। लॉग इन करें, आपका कोर्स खुल जाएगा।'"),
    ("'Your payment is still processing.'", "'आपका भुगतान अभी प्रोसेस हो रहा है।'"),
    ("'Some payment methods take a little longer. Refresh this page in a few minutes, or email support@plutoscan.com and we\\'ll sort it out.'",
     "'कुछ भुगतान तरीकों में थोड़ा ज़्यादा समय लगता है। कुछ मिनट बाद यह पेज रिफ़्रेश करें, या support@plutoscan.com पर ईमेल करें, हम इसे ठीक कर देंगे।'"),
    ("'We couldn\\'t finish setting up your account.'", "'हम आपका अकाउंट सेट अप पूरा नहीं कर सके।'"),
    ("'Your payment is safe. Email support@plutoscan.com with the email you used at checkout and we\\'ll get you in.'",
     "'आपका भुगतान सुरक्षित है। चेकआउट में इस्तेमाल किए गए ईमेल के साथ support@plutoscan.com पर ईमेल करें, हम आपको अंदर पहुँचा देंगे।'"),
    ("'Signed in as ' + (user.email || 'your account')", "'साइन इन: ' + (user.email || 'आपका अकाउंट')"),
    ("'You Already Own This: Open Your Course'", "'यह पहले से आपका है: अपना कोर्स खोलें'"),
    ("'Checkout was cancelled and you haven\\'t been charged. You can continue whenever you\\'re ready.'", "'चेकआउट रद्द हो गया और आपसे कोई पैसा नहीं लिया गया। जब तैयार हों, आगे बढ़ सकते हैं।'"),
    ("'Checkout couldn\\'t load. Please refresh the page.'", "'चेकआउट लोड नहीं हो सका। कृपया पेज रिफ़्रेश करें।'"),
    ("'Continue to Checkout · $6.99'", "'चेकआउट पर जाएँ · $6.99'"),
    ("'error ' + err.status : 'no answer from the server'", "'एरर ' + err.status : 'सर्वर से जवाब नहीं मिला'"),
]

def apply_js(s, pairs, required=True):
    # replace only inside <script> blocks
    parts = re.split(r'(<script\b[^>]*>.*?</script>)', s, flags=re.S)
    for a, b in pairs:
        n = sum(p.count(a) for p in parts if p.startswith('<script'))
        assert n >= 1 or not required, ('JS missing', a[:70])
        parts = [p.replace(a, b) if p.startswith('<script') else p for p in parts]
    return ''.join(parts)

def apply_attr(s, A):
    def f(m):
        v = m.group(3)
        return f'{m.group(1)}={m.group(2)}{A.get(v, v)}{m.group(2)}'
    return re.sub(r'\b(alt|aria-label|title|placeholder)=(["\'])([^"\']*)\2', f, s)

def switch(on, en_href, hi_href):
    return (f'<span class="lsw" role="group" aria-label="Language / भाषा">'
            f'<a href="{en_href}" lang="en" hreflang="en" data-lang="en"{" class=\"on\" aria-current=\"true\"" if on=="en" else ""}>EN</a>'
            f'<a href="{hi_href}" lang="hi" hreflang="hi" data-lang="hi"{" class=\"on\" aria-current=\"true\"" if on=="hi" else ""}>हिंदी</a></span>')

# Remembers the reader's language so Stripe's return (always to the English checkout.html) can send Hindi buyers back to /hi/.
LANG_JS_HI = "<script>try{localStorage.setItem('ps-lang','hi')}catch(e){}</script>"
LANG_JS = ("<script>(function(){document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('.lsw a');"
           "if(a)try{localStorage.setItem('ps-lang',a.getAttribute('data-lang'))}catch(_){}});})();</script>")

def hreflang(en_url, hi_url):
    return (f'    <link rel="alternate" hreflang="en" href="{en_url}" />\n'
            f'    <link rel="alternate" hreflang="hi" href="{hi_url}" />\n'
            f'    <link rel="alternate" hreflang="x-default" href="{en_url}" />\n')

def build_index(en):
    s = en
    for a, b in INDEX_RAW: s = R(s, a, b)
    used = set(); s = translate_nodes(s, INDEX_T, used)
    s = apply_attr(s, INDEX_ATTR)
    s = apply_js(s, AUTH_JS, False); s = apply_js(s, INDEX_JS[len(AUTH_JS):])
    # head / meta
    s = R(s, '<html lang="en">', '<html lang="hi">')
    # Bigger question line (same rule as English PR #26); no-op once #26 is on main
    s = s.replace('.hq2{margin:22px 0 -4px;font:700 1rem/1.4 "JetBrains Mono",monospace;color:#7ee0a8}',
                  '.hq2{margin:22px 0 -2px;font:700 clamp(1.2rem,4.4vw,1.6rem)/1.35 "JetBrains Mono",monospace;color:#7ee0a8}')
    desc_en = 'PlutoScan is the beginner crypto course with everything in one place: 18 short video lessons, written guides, quizzes and the Research Scanner. $6.99 once. Not financial advice.'
    desc_hi = 'PlutoScan शुरुआती लोगों के लिए क्रिप्टो कोर्स है, सब कुछ एक ही जगह: 18 छोटे वीडियो पाठ, लिखित गाइड, क्विज़ और रिसर्च स्कैनर। सिर्फ़ एक बार $6.99। वित्तीय सलाह नहीं।'
    s = R(s, desc_en, desc_hi, 3)
    s = R(s, 'content="PlutoScan: Learn Crypto From Zero, All in One Place"', 'content="PlutoScan: क्रिप्टो शून्य से सीखें, सब कुछ एक ही जगह"', 2)
    s = R(s, '<link rel="canonical" href="https://plutoscan.com/" />', '<link rel="canonical" href="https://plutoscan.com/hi/" />\n' + hreflang('https://plutoscan.com/', 'https://plutoscan.com/hi/').rstrip('\n'))
    s = R(s, '<meta property="og:url" content="https://plutoscan.com/" />', '<meta property="og:url" content="https://plutoscan.com/hi/" />\n    <meta property="og:locale" content="hi_IN" />')
    s = R(s, '"name": "PlutoScan: Learn Crypto Fast",', '"name": "PlutoScan: क्रिप्टो जल्दी सीखें",\n        "inLanguage": "hi",')
    s = R(s, '"A complete beginner crypto course in one place: 18 short video lessons on blockchain basics, wallets and self-custody, scam prevention and reading market data, plus the PlutoScan Research Scanner."',
          '"शुरुआती लोगों के लिए एक ही जगह पूरा क्रिप्टो कोर्स: ब्लॉकचेन की बुनियादी बातें, वॉलेट और सेल्फ़-कस्टडी, स्कैम से बचाव और मार्केट डेटा पढ़ने पर 18 छोटे वीडियो पाठ, साथ में PlutoScan रिसर्च स्कैनर।"')
    s = R(s, '"url": "https://plutoscan.com/checkout.html" }', '"url": "https://plutoscan.com/hi/checkout.html" }')
    s = R(s, '    <link rel="preconnect" href="https://fonts.googleapis.com" />', FONT + '    <link rel="preconnect" href="https://fonts.googleapis.com" />')
    # free preview: Hindi Lesson 10
    s = R(s, 'poster="videos/free-preview-lesson-10.jpg"><source data-src="videos/free-preview-lesson-10.mp4"', 'poster="videos/free-preview-lesson-10-hi.jpg"><source data-src="videos/free-preview-lesson-10-hi.mp4"')
    s = fix_paths(s)
    s = R(s, '</style>', SW_CSS + HI_CSS + '</style>', 1) if s.count('</style>') == 1 else s.replace('</style>', SW_CSS + HI_CSS + '</style>', 1)
    s = R(s, '<div class="nav-actions">', '<div class="nav-actions">' + switch('hi', '../index.html', 'index.html'))
    # translation note above the footer disclaimer
    s = R(s, '<p style="margin-top:14px;">PlutoScan एक शैक्षिक', f'<p class="trn"><b>अनुवाद के बारे में:</b> {NOTE}</p>\n                <p style="margin-top:14px;">PlutoScan एक शैक्षिक')
    s = R(s, '</body>', LANG_JS_HI + LANG_JS + '\n' + ('' if 'cloudflareinsights' in s else CF + '\n') + '</body>')
    return s, used

def build_checkout(en):
    s = en
    for a, b in CHECKOUT_RAW: s = R(s, a, b)
    used = set(); s = translate_nodes(s, CHECKOUT_T, used)
    s = apply_attr(s, CHECKOUT_ATTR)
    s = apply_js(s, AUTH_JS, False); s = apply_js(s, CHECKOUT_JS[len(AUTH_JS):])
    s = R(s, '<html lang="en">', '<html lang="hi">')
    s = R(s, 'Everything included in PlutoScan Full Access: the live Research Scanner, 18 video lessons and lifetime updates for a one-time $6.99.',
          'PlutoScan फ़ुल एक्सेस में सब कुछ शामिल: लाइव रिसर्च स्कैनर, 18 वीडियो पाठ और हमेशा के अपडेट, सिर्फ़ एक बार $6.99 में।')
    s = R(s, '<link rel="canonical" href="https://plutoscan.com/checkout.html" />', '<link rel="canonical" href="https://plutoscan.com/hi/checkout.html" />')
    if 'fonts.googleapis.com" />' in s and '<link rel="preconnect" href="https://fonts.googleapis.com" />' in s:
        s = s.replace('<link rel="preconnect" href="https://fonts.googleapis.com" />', FONT.strip() + '\n    <link rel="preconnect" href="https://fonts.googleapis.com" />', 1)
    else:
        s = R(s, '</head>', FONT + '</head>')
    s = fix_paths(s)
    s = s.replace('</style>', SW_CSS + HI_CSS + '</style>', 1)
    s = R(s, '<a href="index.html" class="nav-back">', switch('hi', '../checkout.html', 'checkout.html') + '<a href="index.html" class="nav-back">')
    s = R(s, '</footer>', f'<p class="trn" style="margin:14px auto 0"><b>अनुवाद के बारे में:</b> {NOTE}</p>\n    </footer>')
    s = R(s, '</body>', LANG_JS_HI + LANG_JS + '\n' + ('' if 'cloudflareinsights' in s else CF + '\n') + '</body>')
    return s, used

def english_switch(path, kind):
    s = open(path).read()
    if 'class="lsw"' in s: return
    s = s.replace('</style>', SW_CSS + '</style>', 1)
    if kind == 'index':
        s = R(s, '<div class="nav-actions">', '<div class="nav-actions">' + switch('en', 'index.html', 'hi/index.html'))
        s = R(s, '<link rel="canonical" href="https://plutoscan.com/" />', '<link rel="canonical" href="https://plutoscan.com/" />\n' + hreflang('https://plutoscan.com/', 'https://plutoscan.com/hi/').rstrip('\n'))
        s = R(s, '</body>', LANG_JS + '\n</body>')
    else:
        s = R(s, '<a href="index.html" class="nav-back">', switch('en', 'checkout.html', 'hi/checkout.html') + '<a href="index.html" class="nav-back">')
        # Stripe always returns to the English checkout.html; send Hindi readers to the Hindi page with the same query.
        back = ("<script>(function(){try{if(localStorage.getItem('ps-lang')==='hi'&&location.search)"
                "location.replace('hi/checkout.html'+location.search+location.hash);}catch(e){}})();</script>\n")
        s = R(s, '</head>', back + '</head>')
        s = R(s, '</body>', LANG_JS + '\n</body>')
    open(path, 'w').write(s)

if __name__ == '__main__':
    os.makedirs('hi', exist_ok=True)
    en_i = open('index.html').read(); en_c = open('checkout.html').read()
    if 'class="lsw"' in en_i: raise SystemExit('run on clean English pages (git checkout index.html checkout.html)')
    hi_i, ui = build_index(en_i); hi_c, uc = build_checkout(en_c)
    open('hi/index.html', 'w').write(hi_i); open('hi/checkout.html', 'w').write(hi_c)
    print('unused index keys:', sorted(set(INDEX_T) - ui)); print('unused checkout keys:', sorted(set(CHECKOUT_T) - uc))
    for name, s in (('index', hi_i), ('checkout', hi_c)):
        left = [x for x in leftovers(s) if not re.search('[\u0900-\u097F]', x) and x not in ('PlutoScan', 'support@plutoscan.com', 'CoinGecko', 'PlutoScan · plutoscan.com', 'J', '$6.99', '$6.99 USD')
                and not re.fullmatch(r'[Xx ,\-]+', x)]
        print(name, 'leftover text:', left)
    english_switch('index.html', 'index'); english_switch('checkout.html', 'checkout')
