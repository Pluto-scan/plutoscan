#!/usr/bin/env python3
# Builds hi/plutoscan-modules.html (Hindi course page) from the English plutoscan-modules.html.
# Lesson text, quizzes, titles and videos come from the server (getModuleContent?lang=hi);
# this file translates the page itself: menus, buttons, phases, glossary and the Research Scanner.
# Run from the repo root after any change to plutoscan-modules.html: python3 tools/build-hindi-course.py
import importlib.util, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sp = importlib.util.spec_from_file_location('bh', os.path.join(HERE, 'build-hindi.py')); bh = importlib.util.module_from_spec(sp); sp.loader.exec_module(bh)
sys.path.insert(0, HERE); from glossary_hi import G
R = bh.R

SS, FU, CM = 'सुरक्षा और स्थिरता', 'बुनियादी बातें', 'कम्युनिटी और रफ़्तार'

T = {
    'Loading your course…': 'आपका कोर्स खुल रहा है…', 'Glossary': 'शब्दकोश', 'Scanner': 'स्कैनर',
    'PlutoScan home page': 'PlutoScan होम पेज', 'Contact support': 'सपोर्ट से संपर्क करें', 'Refund Policy': 'रिफ़ंड पॉलिसी',
    'Terms of Use': 'इस्तेमाल की शर्तें', 'Privacy Policy': 'प्राइवेसी पॉलिसी', 'Log out': 'लॉग आउट',
    'Welcome aboard': 'स्वागत है',
    'Your mission: learn crypto without getting wrecked.': 'आपका मिशन: बिना नुकसान उठाए क्रिप्टो सीखना।',
    'Work through each lesson in order. Watch the video, then read the guide and pass the quick checks to complete it.':
        'हर पाठ क्रम से पूरा करें। वीडियो देखें, फिर गाइड पढ़ें और छोटी जाँचें पास करके पाठ पूरा करें।',
    'Start Lesson 1': 'पाठ 1 शुरू करें', 'complete': 'पूरा', 'lessons completed': 'पाठ पूरे हुए', 'current phase': 'मौजूदा चरण',
    'knowledge checks passed': 'ज्ञान जाँचें पास', 'coins on watchlist': 'वॉचलिस्ट में कॉइन',
    'PlutoScan Research Scanner': 'PlutoScan रिसर्च स्कैनर',
    'Unlocked. Score any coin against the 12-point framework using live data.': 'खुला है। लाइव डेटा से किसी भी कॉइन को 12 जाँचों वाले फ़्रेमवर्क पर परखें।',
    'Locked': 'लॉक', 'Lesson 1': 'पाठ 1', 'Tap for sound': 'आवाज़ के लिए टैप करें', 'By the end:': 'पाठ के अंत तक:',
    'Previous': 'पिछला', 'Next lesson': 'अगला पाठ', 'To complete this lesson': 'यह पाठ पूरा करने के लिए', 'Key terms': 'मुख्य शब्द',
    '&nbsp;Find a coin': '&nbsp;कॉइन ढूँढें', 'Coin to analyse': 'जाँचने के लिए कॉइन',
    'Research Scanner': 'रिसर्च स्कैनर', 'Live': 'लाइव', '12 Research Checks': '12 रिसर्च जाँचें',
    'Install PlutoScan': 'PlutoScan इंस्टॉल करें', 'Get the Course and the Scanner as an app on your home screen.': 'कोर्स और स्कैनर को अपनी होम स्क्रीन पर ऐप की तरह पाएँ।',
    'Not Now': 'अभी नहीं', 'Install App': 'ऐप इंस्टॉल करें', 'Add PlutoScan to your home screen in three taps.': 'तीन टैप में PlutoScan को अपनी होम स्क्रीन पर जोड़ें।',
    'Tap the Share button in your browser.': 'अपने ब्राउज़र में शेयर बटन पर टैप करें।', 'Choose Add to Home Screen.': '"होम स्क्रीन में जोड़ें" (Add to Home Screen) चुनें।',
    'Tap Add.': '"जोड़ें" (Add) पर टैप करें।', 'Got It': 'समझ गया', 'Course': 'कोर्स',
    'No live data? Add a project by name and score it manually': 'लाइव डेटा नहीं है? प्रोजेक्ट का नाम जोड़ें और ख़ुद स्कोर करें',
    'Add': 'जोड़ें', 'readiness': 'तैयारी', 'Select a coin': 'एक कॉइन चुनें', '0 of 14 weighted points': '14 में से 0 वज़न वाले अंक',
    'Copy summary': 'सारांश कॉपी करें', 'Reset': 'रीसेट', 'Your answers save automatically on this device.': 'आपके जवाब इस डिवाइस पर अपने-आप सेव होते हैं।',
    '📚 Educational research-readiness score only. Not financial advice and never a buy or sell signal. Data from CoinGecko may be delayed or incomplete. Always do your own research.':
        '📚 यह सिर्फ़ शिक्षा के लिए रिसर्च-रेडीनेस स्कोर है। वित्तीय सलाह नहीं, और कभी भी ख़रीदने या बेचने का संकेत नहीं। CoinGecko का डेटा देर से आ सकता है या अधूरा हो सकता है। हमेशा अपनी रिसर्च ख़ुद करें।',
    'Powered by CoinGecko API': 'CoinGecko API द्वारा संचालित', 'Live Coin Data': 'लाइव कॉइन डेटा',
    '🔭 Search for a coin to see live price, market cap, supply and research flags. Data from CoinGecko.':
        '🔭 लाइव कीमत, मार्केट कैप, सप्लाई और रिसर्च संकेत देखने के लिए कोई कॉइन सर्च करें। डेटा CoinGecko से।',
    'Your watchlist': 'आपकी वॉचलिस्ट', 'Live coin data': 'लाइव कॉइन डेटा', 'Lesson complete!': 'पाठ पूरा हुआ!',
    'Back to dashboard': 'डैशबोर्ड पर वापस', 'You finished the course!': 'आपने कोर्स पूरा कर लिया!',
    'All 18 lessons complete. How was your experience?': 'सभी 18 पाठ पूरे। आपका अनुभव कैसा रहा?',
    'Tap a star to rate': 'रेटिंग देने के लिए किसी स्टार पर टैप करें',
    'PlutoScan may feature my review on its website with my first name.': 'PlutoScan मेरा रिव्यू मेरे पहले नाम के साथ अपनी वेबसाइट पर दिखा सकता है।',
    'Submit review': 'रिव्यू भेजें', 'Maybe later': 'शायद बाद में', 'Thank you!': 'धन्यवाद!',
    'Your feedback helps make PlutoScan better for the next beginner.': 'आपकी राय अगले शुरुआती के लिए PlutoScan को बेहतर बनाने में मदद करती है।',
    'Open the Research Scanner': 'रिसर्च स्कैनर खोलें', 'Cancel': 'रद्द करें',
}
A = {
    'Back to dashboard': 'डैशबोर्ड पर वापस', 'Course progress': 'कोर्स की प्रगति', 'Glossary': 'शब्दकोश', 'Research Scanner': 'रिसर्च स्कैनर',
    'Account menu': 'अकाउंट मेन्यू', 'Your stats': 'आपके आँकड़े', 'Close Scanner': 'स्कैनर बंद करें', 'Project name': 'प्रोजेक्ट का नाम',
    'Live coin data': 'लाइव कॉइन डेटा', 'Close': 'बंद करें', 'Search any coin by name or ticker': 'नाम या टिकर से कोई भी कॉइन सर्च करें',
    'Search coins': 'कॉइन सर्च करें', 'Clear search': 'सर्च साफ़ करें', 'Search terms': 'शब्द सर्च करें', 'Search glossary': 'शब्दकोश में सर्च करें',
    'Open live coin data': 'लाइव कॉइन डेटा खोलें', 'Rating': 'रेटिंग', '1 star': '1 स्टार', '2 stars': '2 स्टार', '3 stars': '3 स्टार',
    '4 stars': '4 स्टार', '5 stars': '5 स्टार',
    'What helped most? Would you recommend PlutoScan to a beginner?': 'सबसे ज़्यादा किस चीज़ से मदद मिली? क्या आप किसी शुरुआती को PlutoScan की सलाह देंगे?',
    'First name (optional)': 'पहला नाम (वैकल्पिक)', 'Find a coin': 'कॉइन ढूँढें', 'PlutoScan app': 'PlutoScan ऐप',
}

PHASES_HI = [
    ("{ id: 1, name: 'The Launchpad', desc: 'How crypto actually works' }", "{ id: 1, name: 'लॉन्चपैड', desc: 'क्रिप्टो असल में कैसे काम करता है' }"),
    ("{ id: 2, name: 'Navigating the Nebula', desc: 'Wallets & self-custody' }", "{ id: 2, name: 'नेबुला में रास्ता', desc: 'वॉलेट और सेल्फ़-कस्टडी' }"),
    ("{ id: 3, name: 'Gravity Wells', desc: 'The forces that wreck beginners' }", "{ id: 3, name: 'ग्रैविटी वेल्स', desc: 'वे ताक़तें जो शुरुआती लोगों को डुबो देती हैं' }"),
    ("{ id: 4, name: 'The Atlas', desc: 'Reading market data' }", "{ id: 4, name: 'एटलस', desc: 'मार्केट डेटा पढ़ना' }"),
    ("{ id: 5, name: 'Mission Control', desc: 'Your research system' }", "{ id: 5, name: 'मिशन कंट्रोल', desc: 'आपका रिसर्च सिस्टम' }"),
]

def q(s):  # JS single-quoted literal
    return "'" + s.replace('\\', '\\\\').replace("'", "\\'") + "'"

JS = PHASES_HI + [
    # dashboard
    ("textContent = 'Course complete';", "textContent = 'कोर्स पूरा';"),
    ("'Mission accomplished' + (name ? ', ' + name : '') + '. 🪐'", "'मिशन पूरा' + (name ? ', ' + name : '') + '। 🪐'"),
    ("'You\\'ve finished all 18 lessons. Use the Research Scanner on every coin before you buy, and revisit any lesson whenever you need a refresher.'",
     "'आपने सभी 18 पाठ पूरे कर लिए। ख़रीदने से पहले हर कॉइन पर रिसर्च स्कैनर इस्तेमाल करें, और जब भी दोहराना हो, कोई भी पाठ फिर से देखें।'"),
    ("$('continueLabel').textContent = 'Open the Research Scanner';", "$('continueLabel').textContent = 'रिसर्च स्कैनर खोलें';"),
    ("started ? 'Welcome back' + (name ? ', ' + name : '') : 'Welcome aboard' + (name ? ', ' + name : '')",
     "started ? 'फिर से स्वागत है' + (name ? ', ' + name : '') : 'स्वागत है' + (name ? ', ' + name : '')"),
    ("started ? 'Pick up where you left off.' : 'Your mission: learn crypto without getting wrecked.'",
     "started ? 'जहाँ छोड़ा था, वहीं से शुरू करें।' : 'आपका मिशन: बिना नुकसान उठाए क्रिप्टो सीखना।'"),
    ("? 'Every lesson you finish is one fewer way to lose money in crypto. Keep going.'",
     "? 'आप जो भी पाठ पूरा करते हैं, उससे क्रिप्टो में पैसा गँवाने का एक रास्ता कम हो जाता है। चलते रहिए।'"),
    (": 'Work through each lesson in order: watch the video, then read the guide and pass the quick checks to complete it.'",
     ": 'हर पाठ क्रम से पूरा करें: वीडियो देखें, फिर गाइड पढ़ें और छोटी जाँचें पास करके पाठ पूरा करें।'"),
    ("(inProgress ? 'Continue' : 'Start') + ' Lesson ' + nxt.id", "'पाठ ' + nxt.id + (inProgress ? ' जारी रखें' : ' शुरू करें')"),
    ("`<span>Up next</span><strong>", "`<span>आगे है</span><strong>"),
    ("<i class=\"fas fa-lock\"></i> Locked</span>'", "<i class=\"fas fa-lock\"></i> लॉक</span>'"),
    ("<i class=\"fas fa-check\"></i> Completed</span>'", "<i class=\"fas fa-check\"></i> पूरा</span>'"),
    ("${prog}% done</span>`", "${prog}% हुआ</span>`"),
    ("'<span class=\"chip go\">Start</span>'", "'<span class=\"chip go\">शुरू करें</span>'"),
    ("title=\"Finish the previous lesson to unlock\"", "title=\"खोलने के लिए पिछला पाठ पूरा करें\""),
    ("<span class=\"mod-num\">Lesson ${m.id}</span>", "<span class=\"mod-num\">पाठ ${m.id}</span>"),
    ("${readMinutes(m.id)} min read</span>", "${readMinutes(m.id)} मिनट पढ़ना</span>"),
    ("<i class=\"fas fa-film\"></i>Video</span>", "<i class=\"fas fa-film\"></i>वीडियो</span>"),
    ("${checkCount(m.id)} ${checkCount(m.id) === 1 ? 'check' : 'checks'}</span>", "${checkCount(m.id)} जाँच</span>"),
    ("<h2>Phase ${ph.id}: ${esc(ph.name)}</h2>", "<h2>चरण ${ph.id}: ${esc(ph.name)}</h2>"),
    ("${pd}/${mods.length} complete</span>", "${pd}/${mods.length} पूरे</span>"),
    ("textContent = 'Unlocked. Score any coin against the 12-point framework using live data.';", "textContent = 'खुला है। लाइव डेटा से किसी भी कॉइन को 12 जाँचों वाले फ़्रेमवर्क पर परखें।';"),
    ("<i class=\"fas fa-satellite-dish\"></i> Open Scanner'", "<i class=\"fas fa-satellite-dish\"></i> स्कैनर खोलें'"),
    ("`Complete all ${MODULES.length} lessons to unlock the 12-point Scanner. ${left} to go.`", "`12 जाँचों वाला स्कैनर खोलने के लिए सभी ${MODULES.length} पाठ पूरे करें। ${left} बाकी हैं।`"),
    ("scBtn.innerHTML = '<i class=\"fas fa-lock\"></i> Locked';", "scBtn.innerHTML = '<i class=\"fas fa-lock\"></i> लॉक';"),
    ("scannerUnlocked() ? 'Research Scanner' : 'Research Scanner (unlocks after Lesson 18)'", "'रिसर्च स्कैनर'"),
    # lesson view
    ("toast('🔒 Finish the previous lesson to unlock this one.')", "toast('🔒 यह पाठ खोलने के लिए पिछला पाठ पूरा करें।')"),
    ("`Lesson ${id} of ${MODULES.length}`", "`पाठ ${id} / ${MODULES.length}`"),
    ("`Phase ${mod.phase} · ${phase ? phase.name : ''} · ${readMinutes(id)} min read`", "`चरण ${mod.phase} · ${phase ? phase.name : ''} · ${readMinutes(id)} मिनट पढ़ना`"),
    ("data-term=\"${esc(t)}\">${esc(t)}</button>", "data-term=\"${esc(t)}\">${esc(glossName(t))}</button>"),
    ("'<div class=\"prose\"><p>Content coming soon.</p></div>'", "'<div class=\"prose\"><p>सामग्री जल्द आ रही है।</p></div>'"),
    ("Section ${i + 1} of ${parts.length} unlocks when you pass the check above.</div>", "ऊपर की जाँच पास करने पर ${parts.length} में से भाग ${i + 1} खुलेगा।</div>"),
    ("<div class=\"part-label\">Section ${i + 1} of ${parts.length}</div>", "<div class=\"part-label\">${parts.length} में से भाग ${i + 1}</div>"),
    ("Knowledge check ${i + 1} passed</div>", "ज्ञान जाँच ${i + 1} पास</div>"),
    ("Knowledge check · ${qi + 1} of ${part.quiz.length}</span>", "ज्ञान जाँच · ${part.quiz.length} में से ${qi + 1}</span>"),
    ("aria-label=\"Answer options\"", "aria-label=\"जवाब के विकल्प\""),
    ("<strong>✓ Correct.</strong>", "<strong>✓ सही।</strong>"),
    ("'Finish reading <i class=\"fas fa-check\"></i>'", "'पढ़ना पूरा करें <i class=\"fas fa-check\"></i>'"),
    ("'Continue to section ' + (partIndex + 2) + ' <i class=\"fas fa-arrow-down\"></i>'", "'भाग ' + (partIndex + 2) + ' पर जाएँ <i class=\"fas fa-arrow-down\"></i>'"),
    ("'Next question <", "'अगला सवाल <"),
    ("<strong>Not quite.</strong> ${o.why ? esc(o.why) + ' Try another answer.' : 'Re-read the section above and try another answer.'}",
     "<strong>पूरी तरह सही नहीं।</strong> ${o.why ? esc(o.why) + ' कोई दूसरा जवाब आज़माएँ।' : 'ऊपर का भाग फिर से पढ़ें और कोई दूसरा जवाब आज़माएँ।'}"),
    ("toast('🎬 Reading complete. Watch the lesson video to finish.')", "toast('🎬 पढ़ना पूरा हुआ। पाठ पूरा करने के लिए वीडियो देखें।')"),
    ("<i class=\"fas fa-circle-check\"></i> Video watched'", "<i class=\"fas fa-circle-check\"></i> वीडियो देख लिया'"),
    ("aria-label=\"Play lesson video\"", "aria-label=\"पाठ का वीडियो चलाएँ\""),
    ("<p>Watch to complete this lesson</p>'", "<p>यह पाठ पूरा करने के लिए देखें</p>'"),
    ("</i> Watch the video to finish this lesson'", "</i> यह पाठ पूरा करने के लिए वीडियो देखें'"),
    ("</i> Watch the video, then read the guide below'", "</i> वीडियो देखें, फिर नीचे गाइड पढ़ें'"),
    ("The video couldn\\'t load. Check your connection, or continue without it.'", "वीडियो लोड नहीं हो सका। अपना कनेक्शन जाँचें, या इसके बिना आगे बढ़ें।'"),
    ("addVideoAction('Mark as watched',", "addVideoAction('देखा हुआ मानें',"),
    ("`Lesson ${state.currentId}${len}`", "`पाठ ${state.currentId}${len}`"),
    ("toast('🎬 Video done. Now read the guide and pass the checks to finish.')", "toast('🎬 वीडियो पूरा हुआ। अब गाइड पढ़ें और जाँचें पास करके पाठ पूरा करें।')"),
    ("Watch the lesson video</li>`", "पाठ का वीडियो देखें</li>`"),
    ("Section ${i + 1} + knowledge check</li>`", "भाग ${i + 1} + ज्ञान जाँच</li>`"),
    ("'Complete this lesson to unlock the next one'", "'अगला पाठ खोलने के लिए यह पाठ पूरा करें'"),
    ("finished ? 'Final lesson complete!' : `Lesson ${id} complete!`", "finished ? 'आख़िरी पाठ पूरा हुआ!' : `पाठ ${id} पूरा हुआ!`"),
    ("? 'You\\'ve completed the entire PlutoScan course.'", "? 'आपने पूरा PlutoScan कोर्स पूरा कर लिया है।'"),
    (": `${completedCount()} of ${MODULES.length} lessons done. Nice work, Navigator.`", ": `${MODULES.length} में से ${completedCount()} पाठ पूरे। बढ़िया काम, नेविगेटर।`"),
    ("`<small>Up next · Lesson ${next.id}</small>", "`<small>आगे है · पाठ ${next.id}</small>"),
    ("`Start Lesson ${next.id} <i class=\"fas fa-arrow-right\"></i>`", "`पाठ ${next.id} शुरू करें <i class=\"fas fa-arrow-right\"></i>`"),
    ("nextBtn.innerHTML = '<i class=\"fas fa-satellite-dish\"></i> Open the Research Scanner';", "nextBtn.innerHTML = '<i class=\"fas fa-satellite-dish\"></i> रिसर्च स्कैनर खोलें';"),
    ("'Continue <i class=\"fas fa-arrow-right\"></i>'", "'आगे बढ़ें <i class=\"fas fa-arrow-right\"></i>'"),
    ("const RATE_LABELS = ['Tap a star to rate', 'Not great', 'It was okay', 'Pretty good', 'Great!', 'Loved it!'];",
     "const RATE_LABELS = ['रेटिंग देने के लिए किसी स्टार पर टैप करें', 'अच्छा नहीं', 'ठीक-ठाक था', 'काफ़ी अच्छा', 'बहुत बढ़िया!', 'बेहद पसंद आया!'];"),
    ("toast('Please choose a star rating first.')", "toast('कृपया पहले स्टार रेटिंग चुनें।')"),
    # glossary
    ("'Definition not available.'", "'परिभाषा उपलब्ध नहीं है।'"),
    ("pop.querySelector('.t').textContent = term;", "pop.querySelector('.t').textContent = glossName(term);"),
    ("const terms = Object.keys(GLOSSARY).sort((a, b) => a.localeCompare(b, undefined, { sensitivity: 'base' }));",
     "const terms = Object.keys(GLOSSARY).sort((a, b) => glossName(a).localeCompare(glossName(b), 'hi', { sensitivity: 'base' }));"),
    ("const items = terms.filter((t) => !f || t.toLowerCase().includes(f) || GLOSSARY[t].toLowerCase().includes(f));",
     "const items = terms.filter((t) => !f || t.toLowerCase().includes(f) || glossName(t).toLowerCase().includes(f) || GLOSSARY[t].toLowerCase().includes(f));"),
    ("`<div class=\"gloss-item\"><dt>${hl(t)}</dt>", "`<div class=\"gloss-item\"><dt>${hl(glossName(t))}${!glossName(t).toLowerCase().includes(t.toLowerCase()) ? ' <span class=\"gl-en\" lang=\"en\">' + hl(t) + '</span>' : ''}</dt>"),
    ("'<p class=\"hint\">No matching terms.</p>'", "'<p class=\"hint\">कोई मिलता-जुलता शब्द नहीं मिला।</p>'"),
    # data widget
    ("<i class=\"fas fa-spinner fa-spin\"></i> Searching…</p>'", "<i class=\"fas fa-spinner fa-spin\"></i> सर्च हो रहा है…</p>'"),
    ("'#' + c.market_cap_rank : 'unranked'}", "'#' + c.market_cap_rank : 'रैंक नहीं'}"),
    ("'<p class=\"hint\">No coins found. Check the spelling or try the ticker.</p>'", "'<p class=\"hint\">कोई कॉइन नहीं मिला। स्पेलिंग जाँचें या टिकर से सर्च करें।</p>'"),
    ("'⏳ The free data service is busy. Wait a minute and try again.'", "'⏳ मुफ़्त डेटा सेवा अभी व्यस्त है। एक मिनट रुककर फिर कोशिश करें।'"),
    ("'❌ Search failed. Check your connection and try again.'", "'❌ सर्च नहीं हो सका। अपना कनेक्शन जाँचें और फिर कोशिश करें।'"),
    ("<i class=\"fas fa-spinner fa-spin\"></i> Loading live data…</p>'", "<i class=\"fas fa-spinner fa-spin\"></i> लाइव डेटा आ रहा है…</p>'"),
    ("'❌ Couldn\\'t load data for this coin. Try again shortly.'", "'❌ इस कॉइन का डेटा नहीं आ सका। थोड़ी देर में फिर कोशिश करें।'"),
    ("m.rank ? 'Rank #' + m.rank : 'Unranked'}", "m.rank ? 'रैंक #' + m.rank : 'रैंक नहीं'}"),
    ("${fmtPct(ch)} 24h</span>", "${fmtPct(ch)} 24 घंटे</span>"),
    ("<span>Market cap</span>", "<span>मार्केट कैप</span>"), ("<span>24h volume</span>", "<span>24 घंटे का वॉल्यूम</span>"),
    ("<span>Circulating</span>", "<span>सर्कुलेटिंग</span>"), ("<span>Max supply</span>", "<span>मैक्स सप्लाई</span>"),
    ("<span>From all-time high</span>", "<span>ऑल-टाइम हाई से</span>"),
    ("'No cap / unknown'", "'कोई सीमा नहीं / पता नहीं'"),
    ("flagRow('Market cap over $1B',", "flagRow('मार्केट कैप 1 अरब डॉलर से ऊपर',"),
    ("flagRow('24h volume over $50M',", "flagRow('24 घंटे का वॉल्यूम 5 करोड़ डॉलर से ऊपर',"),
    ("flagRow('FDV within 3× market cap',", "flagRow('FDV मार्केट कैप के 3× के भीतर',"),
    ("flagRow('Max supply known',", "flagRow('मैक्स सप्लाई पता है',"),
    ("flagRow('Exchanges listing it',", "flagRow('इसे लिस्ट करने वाले एक्सचेंज',"),
    ("flagRow('30-day price change',", "flagRow('30 दिन में कीमत का बदलाव',"),
    ("'✓ Yes' : '✗ No')", "'✓ हाँ' : '✗ नहीं')"),
    ("'✓ Yes' : '⚠ No cap')", "'✓ हाँ' : '⚠ कोई सीमा नहीं')"),
    ("${saved ? 'On watchlist' : 'Add to watchlist'}", "${saved ? 'वॉचलिस्ट में है' : 'वॉचलिस्ट में जोड़ें'}"),
    ("<i class=\"fas fa-satellite-dish\"></i> Scan it</button>'", "<i class=\"fas fa-satellite-dish\"></i> इसे स्कैन करें</button>'"),
    ("toast('Removed from watchlist')", "toast('वॉचलिस्ट से हटाया गया')"),
    ("toast('⭐ Added ' + name + ' to your watchlist')", "toast('⭐ ' + name + ' आपकी वॉचलिस्ट में जोड़ा गया')"),
    ("'<p class=\"hint\">No coins yet. Search above and tap “Add to watchlist”.</p>'", "'<p class=\"hint\">अभी कोई कॉइन नहीं। ऊपर सर्च करें और “वॉचलिस्ट में जोड़ें” पर टैप करें।</p>'"),
    ("aria-label=\"Remove ${esc(c.name)}\"", "aria-label=\"${esc(c.name)} हटाएँ\""),
    # scanner pillars
    ("aria-hidden=\"true\"></i> Security & Stability', short: 'Security & Stability',", f"aria-hidden=\"true\"></i> {SS}', short: '{SS}',"),
    ("aria-hidden=\"true\"></i> Fundamentals', short: 'Fundamentals',", f"aria-hidden=\"true\"></i> {FU}', short: '{FU}',"),
    ("aria-hidden=\"true\"></i> Community & Momentum', short: 'Community & Momentum',", f"aria-hidden=\"true\"></i> {CM}', short: '{CM}',"),
    # verdicts
    ("'Early-Stage Research: significant unknowns remain'", "'शुरुआती रिसर्च: कई बड़ी अनजानी बातें बाकी हैं'"),
    ("'Well-Researched: strong across the board'", "'वेल-रिसर्च्ड: हर तरफ़ से मज़बूत'"),
    ("'Partially Researched: a few gaps to investigate'", "'आंशिक रूप से रिसर्च्ड: कुछ कमियाँ जिनकी जाँच करनी है'"),
    ("'<option value=\"\">Select a coin from your watchlist…</option>'", "'<option value=\"\">अपनी वॉचलिस्ट से एक कॉइन चुनें…</option>'"),
    ("label=\"Watchlist (live data)\"", "label=\"वॉचलिस्ट (लाइव डेटा)\""),
    ("label=\"Manual (no live data)\"", "label=\"मैन्युअल (लाइव डेटा नहीं)\""),
    ("toast('🔒 Complete all ' + MODULES.length + ' lessons to unlock the Research Scanner.')", "toast('🔒 रिसर्च स्कैनर खोलने के लिए सभी ' + MODULES.length + ' पाठ पूरे करें।')"),
    ("'Pick one from your watchlist above.' : 'Your watchlist is empty. Find a coin first, then come back.'", "'ऊपर अपनी वॉचलिस्ट से एक चुनें।' : 'आपकी वॉचलिस्ट ख़ाली है। पहले कोई कॉइन ढूँढें, फिर वापस आएँ।'"),
    ("<i class=\"fas fa-magnifying-glass\"></i> Find a coin</button></div>`", "<i class=\"fas fa-magnifying-glass\"></i> कॉइन ढूँढें</button></div>`"),
    ("isCustom ? 'Manual projects have no live data' : ''", "isCustom ? 'मैन्युअल प्रोजेक्ट का कोई लाइव डेटा नहीं होता' : ''"),
    ("aria-label=\"Why this matters\"", "aria-label=\"यह क्यों मायने रखता है\""),
    ("<b>Why it matters:</b> ${esc(c.help)} <span class=\"muted\">(Lesson ${c.lesson})</span>", "<b>यह क्यों मायने रखता है:</b> ${esc(c.help)} <span class=\"muted\">(पाठ ${c.lesson})</span>"),
    ("toast('✅ PlutoScan is on your home screen.')", "toast('✅ PlutoScan आपकी होम स्क्रीन पर है।')"),
    ("<i class=\"fas fa-globe\"></i> Website</a>`", "<i class=\"fas fa-globe\"></i> वेबसाइट</a>`"),
    ("<i class=\"fas fa-cube\"></i> Explorer</a>`", "<i class=\"fas fa-cube\"></i> एक्सप्लोरर</a>`"),
    ("<i class=\"fab fa-github\"></i> Code</a>`", "<i class=\"fab fa-github\"></i> कोड</a>`"),
    ("<i class=\"fas fa-file-lines\"></i> About ${esc(d.name)} (for the use-case check)</div>", "<i class=\"fas fa-file-lines\"></i> ${esc(d.name)} के बारे में (इस्तेमाल वाली जाँच के लिए; CoinGecko का विवरण, अंग्रेज़ी में)</div>"),
    ("'<span class=\"muted\">No description available from the data source. Check the official website.</span>'", "'<span class=\"muted\">डेटा स्रोत से कोई विवरण उपलब्ध नहीं। ऑफ़िशियल वेबसाइट देखें।</span>'"),
    ("style=\"margin-top:8px\">Read more</button>'", "style=\"margin-top:8px\">और पढ़ें</button>'"),
    ("Verify links against the project's official channels before connecting a wallet anywhere.</p>`", "कहीं भी वॉलेट कनेक्ट करने से पहले लिंक को प्रोजेक्ट के ऑफ़िशियल चैनलों से मिलाएँ।</p>`"),
    ("'expanded') ? 'Show less' : 'Read more';", "'expanded') ? 'कम दिखाएँ' : 'और पढ़ें';"),
    ("Manual project: no live data. Research each check yourself using the project\\'s official site, a blockchain explorer and its data page, then tick what you can verify.</p>'",
     "मैन्युअल प्रोजेक्ट: कोई लाइव डेटा नहीं। प्रोजेक्ट की ऑफ़िशियल साइट, ब्लॉकचेन एक्सप्लोरर और उसके डेटा पेज से हर जाँच की रिसर्च ख़ुद करें, फिर जो पक्का कर सकें उसे टिक करें।</p>'"),
    ("v.textContent = any ? r.verdict : 'Select a coin';", "v.textContent = any ? r.verdict : 'एक कॉइन चुनें';"),
    ("`${+r.pts.toFixed(2)} of ${MAX_POINTS} weighted points`", "`${MAX_POINTS} में से ${+r.pts.toFixed(2)} वज़न वाले अंक`"),
    ("<h5>🟢 Strong pillars</h5>", "<h5>🟢 मज़बूत स्तंभ</h5>"),
    ("'<span class=\"muted\">None confirmed yet.</span>'", "'<span class=\"muted\">अभी कोई पक्का नहीं।</span>'"),
    ("<h5>🟡 Watch zones: research these</h5>", "<h5>🟡 वॉच ज़ोन: इनकी रिसर्च करें</h5>"),
    ("'<span class=\"muted\">No major gaps in Security or Fundamentals.</span>'", "'<span class=\"muted\">सुरक्षा या बुनियादी बातों में कोई बड़ी कमी नहीं।</span>'"),
    ("<h5>🔵 Community &amp; momentum</h5>", "<h5>🔵 कम्युनिटी और रफ़्तार</h5>"),
    ("toast('Select a coin from your watchlist first.')", "toast('पहले अपनी वॉचलिस्ट से एक कॉइन चुनें।')"),
    ("toast('Manual projects have no live data. Tick the checks you can verify.')", "toast('मैन्युअल प्रोजेक्ट का कोई लाइव डेटा नहीं होता। जो जाँचें आप पक्की कर सकें, उन्हें टिक करें।')"),
    ("'⏳ The data service is busy. Wait a minute and try again.'", "'⏳ डेटा सेवा अभी व्यस्त है। एक मिनट रुककर फिर कोशिश करें।'"),
    ("'❌ Couldn\\'t load live data for this coin.'", "'❌ इस कॉइन का लाइव डेटा नहीं आ सका।'"),
    ("`⚡ ${auto.length}/${autoTotal} data checks passed. Now judge the 3 manual checks.`", "`⚡ ${autoTotal} में से ${auto.length} डेटा जाँचें पास। अब 3 मैन्युअल जाँचें ख़ुद परखें।`"),
    ("toast('Enter a project name.')", "toast('प्रोजेक्ट का नाम लिखें।')"),
    ("toast('Select a coin first.')", "toast('पहले एक कॉइन चुनें।')"),
    ("askConfirm('Reset this coin?', 'This clears every check you\\'ve ticked for this coin. Your watchlist stays as it is.', 'Reset checks')",
     "askConfirm('इस कॉइन को रीसेट करें?', 'इससे इस कॉइन के लिए आपकी टिक की हुई हर जाँच हट जाएगी। आपकी वॉचलिस्ट वैसी ही रहेगी।', 'जाँचें रीसेट करें')"),
    ("toast('Checks reset.')", "toast('जाँचें रीसेट हो गईं।')"),
    ("`PlutoScan Research Scanner: ${name}`", "`PlutoScan रिसर्च स्कैनर: ${name}`"),
    ("`Score: ${r.pct}% (${r.verdict})`", "`स्कोर: ${r.pct}% (${r.verdict})`"),
    ("'Passed:', ...", "'पास:', ..."), ("'To research:', ...", "'रिसर्च करनी है:', ..."),
    ("'Educational research score only. Not financial advice.'", "'सिर्फ़ शिक्षा के लिए रिसर्च स्कोर। वित्तीय सलाह नहीं।'"),
    ("toast('📋 Summary copied to clipboard')", "toast('📋 सारांश क्लिपबोर्ड पर कॉपी हो गया')"),
    ("toast('🔒 Finish the previous lesson to unlock Lesson ' + id + '.')", "toast('🔒 पाठ ' + id + ' खोलने के लिए पिछला पाठ पूरा करें।')"),
    ("showLoader('Logging out…')", "showLoader('लॉग आउट हो रहा है…')"),
    ("showLoader('Confirming your payment… this usually takes a few seconds.')", "showLoader('आपके भुगतान की पुष्टि हो रही है… इसमें आम तौर पर कुछ सेकंड लगते हैं।')"),
    ("toast('🎉 Payment confirmed. Welcome to PlutoScan!', 4500)", "toast('🎉 भुगतान की पुष्टि हो गई। PlutoScan में आपका स्वागत है!', 4500)"),
    ("'Loading…'", "'लोड हो रहा है…'"),
    ("cover.innerHTML = '<p>Video coming soon.</p>';", "cover.innerHTML = '<p>वीडियो जल्द आ रहा है।</p>';"),
    ("color:var(--text)\">Choose a coin to analyse.</strong>", "color:var(--text)\">जाँचने के लिए एक कॉइन चुनें।</strong>"),
]

CHECKS_HI = {
 'q1': ('मार्केट कैप 1 अरब डॉलर से ऊपर', 'बड़े प्रोजेक्ट में छेड़छाड़ करना मुश्किल होता है और आम तौर पर उनमें ज़्यादा लिक्विडिटी होती है। छोटा होना अपने-आप बुरा नहीं है, लेकिन इसका मतलब ज़्यादा जोखिम और ज़्यादा होमवर्क है।', 'अगर यह छोटा है, तो किस ख़ास बात से आपको भरोसा है कि इसमें छेड़छाड़ नहीं होगी या इसे छोड़ा नहीं जाएगा?'),
 'q2': ('24 घंटे का ट्रेडिंग वॉल्यूम 5 करोड़ डॉलर से ऊपर', 'अच्छे वॉल्यूम का मतलब है कि आप शायद कीमत ज़्यादा हिलाए बिना ख़रीद और बेच सकते हैं। कॉइन के मार्केट्स टैब पर देखें कि वॉल्यूम कहाँ से आता है।', 'क्या आप कीमत गिराए बिना अपना हिस्सा बेच सकेंगे? वॉल्यूम कहाँ से आता है?'),
 'q3': ('मैक्स सप्लाई पता है और सीमित है', 'पता सीमा भविष्य के डाइल्यूशन को सीमित करती है। सीमा न होना अपने-आप बुरा नहीं है (जैसे ETH), लेकिन आपको एमिशन रेट समझना होगा।', 'सालाना एमिशन रेट क्या है, और क्या वह समय के साथ घट रहा है?'),
 'q8': ('5 से ज़्यादा एक्सचेंजों पर लिस्टेड', 'कई भरोसेमंद जगहें ट्रेड करना आसान और छेड़छाड़ मुश्किल बनाती हैं। CoinGecko की मार्केट लिस्टिंग से गिना गया।', 'आप इसे असल में कहाँ ट्रेड करेंगे, और क्या वे एक्सचेंज भरोसेमंद हैं?'),
 'q11': ('FDV मार्केट कैप के 3× के भीतर', 'बड़े फ़ासले का मतलब है कि सप्लाई का बड़ा हिस्सा अभी चलन में नहीं है। भविष्य के अनलॉक बिकवाली का दबाव बढ़ा सकते हैं।', 'लॉक किए गए टोकन कब अनलॉक होंगे, और वे किसके पास हैं?'),
 'q4': ('साफ़, असली इस्तेमाल', 'इसे तभी टिक करें जब आप एक वाक्य में समझा सकें कि यह क्या करता है और इसे अपने टोकन की ज़रूरत क्यों है। नीचे का विवरण और प्रोजेक्ट के अपने दस्तावेज़ पढ़ें।', 'यह क्या करता है, और इसे टोकन की ज़रूरत क्यों है?'),
 'q5': ('सक्रिय ओपन-सोर्स डेवलपमेंट', 'हाल की कोड गतिविधि (CoinGecko के डेवलपर डेटा से) बताती है कि प्रोजेक्ट सँभाला जा रहा है। डेटा न हो तो प्रोजेक्ट का GitHub ख़ुद देखें।', 'क्या कोड पब्लिक है और सक्रिय रूप से सँभाला जा रहा है?'),
 'q9': ('पूरे किए गए पड़ावों वाला प्रकाशित रोडमैप', 'ऑफ़िशियल साइट पर एक पब्लिक योजना देखें और जाँचें कि पिछले पड़ाव सच में पूरे हुए। Bitcoin जैसे पुराने, कम्युनिटी से चलने वाले नेटवर्क का शायद कोई औपचारिक रोडमैप न हो, लेकिन सुधार की एक खुली प्रक्रिया हो। वह भी गिना जा सकता है।', 'टीम ने क्या वादा किया है, और असल में क्या पूरा किया है?'),
 'q10': ('पहचानी जा सकने वाली, भरोसेमंद टीम', 'क्या आप पक्का कर सकते हैं कि इसे कौन बनाता है और उनका पिछला काम क्या है? या यह लंबे समय से जमा, खुले तौर पर चलने वाला नेटवर्क है? नए प्रोजेक्ट में गुमनाम टीमें बड़ा जोखिम हैं।', 'इसे कौन बनाता है, और उन्होंने पहले क्या बनाया है?'),
 'q12': ('मार्केट कैप के हिसाब से टॉप 250 में', 'इस बात का मोटा संकेत कि प्रोजेक्ट अनजान नहीं, बल्कि जमा हुआ है।', 'अगर यह टॉप 250 से बाहर है, तो किस वजह से यह ज़्यादा जोखिम के लायक है?'),
 'q6': ('सक्रिय कम्युनिटी', 'असली लोग जो प्रोजेक्ट पर चर्चा करते हैं और उसे इस्तेमाल करते हैं। इसका वज़न कम है क्योंकि फ़ॉलोअर नकली बनाना आसान है। डेटा न हो तो ऑफ़िशियल चैनल ख़ुद देखें।', 'क्या जुड़ाव असली चर्चा है, या बॉट और शोर?'),
 'q7': ('30 दिन में कीमत का बदलाव 40% से कम', 'हाल में किसी भी दिशा में बहुत तेज़ उछाल या गिरावट का मतलब अक्सर शोर या घबराहट होता है, बुनियादी बातें नहीं।', 'हाल की कीमत की चाल की वजह क्या थी, और क्या इससे कुछ बुनियादी बदला है?'),
}

SX_HI = {
    'runScan': 'स्कैन चलाएँ', 'scanAgain': 'फिर से स्कैन करें', 'loading': 'लाइव डेटा आ रहा है…', 'scanning': 'स्कैन हो रहा है…',
    'pickCoin': 'स्कैन के लिए कॉइन चुनें', 'manualProject': 'मैन्युअल प्रोजेक्ट · लाइव डेटा नहीं', 'example': 'लाइव',
    'liveData': 'लाइव डेटा', 'yourJudgment': 'आपकी समझ', 'checkIt': 'ख़ुद जाँचें, फिर गोले पर टिक करें',
    'confirmed': 'आपने पक्का किया', 'researchWhy': 'वजह की रिसर्च करें', 'checking': 'जाँच हो रही है…', 'reading': 'लाइव डेटा पढ़ा जा रहा है…',
    'tagAuto': 'ऑटो', 'tagManual': 'मैन्युअल', 'tagNeed': 'आपकी ज़रूरत', 'tagWatch': 'ध्यान दें',
    'ready': 'स्कैन के लिए तैयार', 'readySub': '12 जाँचें · CoinGecko से लाइव डेटा', 'noData': 'डेटा नहीं',
}

def translate_sx(s):
    # Swap the Scanner's English wording block (const SX = {...}) for Hindi; every key must be covered.
    m = re.search(r"const SX = \{\n(.*?)\n            \};", s, re.S)
    assert m, 'SX block missing'
    keys = re.findall(r"(\w+): '", m.group(1))
    assert set(keys) == set(SX_HI), (set(keys) ^ set(SX_HI))
    body = ',\n'.join(f'                {k}: {json.dumps(v, ensure_ascii=False)}' for k, v in SX_HI.items())
    return s[:m.start()] + 'const SX = {\n' + body + ',\n            };' + s[m.end():]

def translate_checks(s):
    a = s.index('const CHECKS = ['); b = s.index('const MAX_POINTS')
    blk = s[a:b]
    for cid, (text, help_, ask) in CHECKS_HI.items():
        m = re.search(r"\{ id: '" + cid + r"', pillar: '\w+', text: ('(?:[^'\\]|\\.)*'),.*?help: ('(?:[^'\\]|\\.)*'),\s*ask: ('(?:[^'\\]|\\.)*')", blk, re.S)
        assert m, cid
        seg = m.group(0)
        seg2 = seg.replace('text: ' + m.group(1), 'text: ' + q(text), 1).replace('help: ' + m.group(2), 'help: ' + q(help_), 1).replace('ask: ' + m.group(3), 'ask: ' + q(ask), 1)
        blk = blk.replace(seg, seg2, 1)
    for a_, b_ in [("m.commits + ' commits / 4 wks'", "m.commits + ' कमिट / 4 हफ़्ते'"),
                   ("'#' + m.rank : 'Unranked'", "'#' + m.rank : 'रैंक नहीं'"), ("' largest channel'", "' सबसे बड़ा चैनल'")]:
        assert a_ in blk, a_; blk = blk.replace(a_, b_)
    return s[:a] + blk + s[b:]

def glossary_block():
    defs = ',\n'.join(f'                {json.dumps(k, ensure_ascii=False)}: {json.dumps(v[1], ensure_ascii=False)}' for k, v in G.items())
    names = ', '.join(f'{json.dumps(k, ensure_ascii=False)}: {json.dumps(v[0], ensure_ascii=False)}' for k, v in G.items())
    return ('const GLOSSARY = {\n' + defs + ',\n            };\n'
            '            // Hindi display names; keys stay English so lesson links (data-term) still match.\n'
            '            const GLOSS_NAMES = {' + names + '};\n'
            '            const glossName = (t) => { const k = Object.keys(GLOSS_NAMES).find((x) => x.toLowerCase() === String(t).toLowerCase()); return k ? GLOSS_NAMES[k] : t; };')

COURSE_CSS = (':root{--font:"Noto Sans Devanagari","Inter",system-ui,sans-serif}'
              'body,button,input,select,textarea{font-family:"Noto Sans Devanagari","Inter",system-ui,sans-serif}'
              '*{letter-spacing:0!important}h1,h2{line-height:1.3!important}'
              '.fa,.fas,.far{font-family:"Font Awesome 6 Free"!important}.fab,.fa-brands{font-family:"Font Awesome 6 Brands"!important}'
              '.gl-en{font-weight:400;font-size:.8em;color:var(--text-3);margin-left:6px}'
              '.lsw{margin-right:2px}'
              '.trn{margin:22px 0 8px;padding:12px 16px;border:1px solid rgba(255,255,255,.14);border-radius:12px;font-size:.84rem;line-height:1.7;color:#b9b5d6}'
              '.trn b{color:#e8e9f3}.trn a{color:#7ee0a8}')
SW_COURSE = ('.lsw{display:inline-flex;flex:none;border:1px solid rgba(255,255,255,.22);border-radius:999px;overflow:hidden;'
             'font:600 .78rem "Noto Sans Devanagari",Inter,sans-serif;align-self:center}'
             '.lsw a{padding:5px 9px;color:#cfcbe8;text-decoration:none;line-height:1.2}'
             '.lsw a.on{background:rgba(126,224,168,.18);color:#7ee0a8}'
             '@media(max-width:640px){.lsw a{padding:4px 7px;font-size:.74rem}.lsw a.on{display:none}}')

def build(en):
    s = en
    used = set(); s = bh.translate_nodes(s, T, used)
    missing = set(T) - used; assert not missing, missing
    s = bh.apply_attr(s, A)
    # glossary block
    a = s.index('const GLOSSARY = {'); b = s.index('};', a) + 2
    s = s[:a] + glossary_block() + s[b:]
    s = bh.apply_js(s, JS)
    s = translate_checks(s)
    s = translate_sx(s)
    s = R(s, '<html lang="en">', '<html lang="hi">')
    s = R(s, '<title>My Course — PlutoScan</title>', '<title>मेरा कोर्स — PlutoScan</title>')
    s = R(s, '    <link rel="preconnect" href="https://fonts.googleapis.com" />', bh.FONT + '    <link rel="preconnect" href="https://fonts.googleapis.com" />')
    s = bh.fix_paths(s)
    s = s.replace('</style>', SW_COURSE + COURSE_CSS + '</style>', 1)
    s = R(s, '<div class="top-actions">', '<div class="top-actions">' + bh.switch('hi', '../plutoscan-modules.html', 'plutoscan-modules.html'))
    s = R(s, '            </section>\n        </div>\n    </main>', f'            </section>\n            <p class="trn"><b>अनुवाद के बारे में:</b> {bh.NOTE}</p>\n        </div>\n    </main>')
    s = R(s, '</body>', bh.LANG_JS_HI + bh.LANG_JS + '\n' + ('' if 'cloudflareinsights' in s else bh.CF + '\n') + '</body>')
    return s

def english_switch(path):
    s = open(path).read()
    if 'class="lsw"' in s: return
    s = s.replace('</style>', SW_COURSE + '</style>', 1)
    s = R(s, '<div class="top-actions">', '<div class="top-actions">' + bh.switch('en', 'plutoscan-modules.html', 'hi/plutoscan-modules.html'))
    # Stripe's success_url and the English pages open /plutoscan-modules.html; send Hindi readers to the Hindi course.
    back = ("<script>(function(){try{if(localStorage.getItem('ps-lang')==='hi')"
            "location.replace('hi/plutoscan-modules.html'+location.search+location.hash);}catch(e){}})();</script>\n")
    s = R(s, '    <meta charset="UTF-8" />\n', '    <meta charset="UTF-8" />\n    ' + back)
    s = R(s, '</body>', bh.LANG_JS + '\n</body>')
    open(path, 'w').write(s)

def unswitch(s):
    # Undo english_switch() so the build can start from the committed English page.
    s = R(s, SW_COURSE + '</style>', '</style>')
    s = R(s, '<div class="top-actions">' + bh.switch('en', 'plutoscan-modules.html', 'hi/plutoscan-modules.html'), '<div class="top-actions">')
    back = ("    <script>(function(){try{if(localStorage.getItem('ps-lang')==='hi')"
            "location.replace('hi/plutoscan-modules.html'+location.search+location.hash);}catch(e){}})();</script>\n")
    s = R(s, back, '')
    s = R(s, bh.LANG_JS + '\n</body>', '</body>')
    return s

def js_leftovers(s):
    out = []
    for blk in re.findall(r'<script>(.*?)</script>', s, re.S):
        blk = re.sub(r'const GLOSSARY = \{.*?\n\s*\};', '', blk, flags=re.S)
        for m in re.finditer(r"'((?:[^'\\\n]|\\.)*)'|`((?:[^`\\]|\\.)*)`", blk):
            v = m.group(1) if m.group(1) is not None else m.group(2)
            txt = re.sub(r'<[^>]+>|\$\{[^}]*\}', ' ', v)
            if re.search(r'[A-Z][a-z]+ [a-z]{2,}|[a-z]{3,} [a-z]{3,}', txt) and not re.search('[ऀ-ॿ]', txt): out.append(txt.strip()[:90])
    return out

if __name__ == '__main__':
    en = open('plutoscan-modules.html').read()
    if 'class="lsw"' in en:
        en = unswitch(en)
        open('plutoscan-modules.html', 'w').write(en)
    hi = build(en)
    open('hi/plutoscan-modules.html', 'w').write(hi)
    left = [x for x in bh.leftovers(hi[hi.index('<body'):]) if not re.search('[ऀ-ॿ]', x) and x not in ('PlutoScan', 'EN')]
    print('leftover text:', left)
    print('JS strings still English:'); [print('  ', x) for x in dict.fromkeys(js_leftovers(hi))]
    english_switch('plutoscan-modules.html')
