"""Original cue rules with file access, per-record exports and network calls removed.
Only review the methods or use independently authored inputs with appropriate rights.
"""
import re
import unicodedata
from collections import Counter

LANG = ('ko','ja','en','fr','zh')
NAMES = dict(zip(LANG, ('한국어','일본어','영어','프랑스어','중국어')))
# The language columns define precision-oriented text rules for comparable, explicit references.
RAW_RULES = {
    '무주식': [r'무\s*(?:트코인|주식|값|가격|매매|거래|팔기|팔아서|사서)|무를?\s*(?:팔아|팔았|샀)|무\s*파는\s*섬', r'カブ(?:価|取引|売|で稼|を買|で儲)|株価.*あつ森|カブを売', r'\b(?:stalk market|turnip(?:s)? (?:price|trading|sell)|turnip prices?|(?:buy|bought|sell|selling|sold|trade|trading)\s+(?:my |your |the |some )?turnips|turnip prophet)\b', r'\b(?:cours|prix|vente|marché)\s+(?:des|du|de)\s+navets?\b|\b(?:vend\w*|achet\w*)\s+(?:les|des|mes)\s+navets?', r'大頭菜(?:價格|價|股市|交易|投資)|(?:賣|買|炒)大頭菜|大头菜(?:价格|交易)|(?:卖|买|炒)大头菜'],
    '대출·상환': [r'대출(?:금|을|부터|먼저|\s*갚|\s*상환)|(?:빚|융자)(?:을|이|부터|\s*갚|\s*상환)|(?:대출|빚)\s*(?=[.!?。]|$)|(?:집|주택)\s*대출', r'(?:住宅|マイホーム|家の)ローン|ローン(?:を|の返済|返済|完済|から)|借金(?:を返|返済|完済)', r'\b(?:mortgages?|(?:home|house|final|first|my) loans?|loans? (?:repayment|paid off)|pay(?:ing|ed)? off (?:my|a|the|your) (?:loan|debt)|debt.free)\b', r'\b(?:pr[eê]t (?:immobilier|de (?:la |ma )?maison)|dette(?:s)? envers nook|rembours\w*\s+(?:le|mon|son|ma|un|mes)\s+(?:pr[eê]t|emprunt|dette))\b', r'(?:房貸|房贷|房屋貸款|房屋贷款|貸款|贷款)\s*(?:還|还|優先|優先|付|先)|(?:還清|還|还清|还|付清|償還|偿还)[房完]*[貸贷債债]|房[貸贷]|房屋[貸贷]款'],
    '대출 먼저': [r'(?:대출(?:금)?|빚)(?:을|은|이)?\s*(?:부터|먼저)\s*(?:갚|상환|청산)|(?:먼저|우선)\s*(?:대출(?:금)?|빚)(?:을)?\s*(?:갚|상환)', r'(?:先に|まず)ローンを?返|ローン(?:を)?先に返|ローン返済(?:を)?優先', r'\b(?:pay(?:ing)?\s+(?:off\s+)?(?:my|your|the) (?:loan|mortgage|debt) off first|pay(?:ing)?(?: off)? (?:my|your|the) (?:loan|mortgage|debt) first|first (?:i )?paid off (?:my |the )?(?:loan|mortgage))\b', r'\b(?:d[’\']abord|en premier)\s+rembours\w*\s+(?:mon|le|ma)\s+(?:pr[eê]t|dette)|rembours\w*.{0,20}(?:pr[eê]t|dette).{0,10}(?:d[’\']abord|en premier)', r'先(?:還|还|付清)(?:房[貸贷]|[貸贷]款)|(?:房[貸贷]|[貸贷]款)先(?:還|还|付清)'],
    '벨·경제': [r'벨\s*(?:을\s*)?(?:벌|획득|파밍|부자)|(?:돈|벨)\s*(?:벌이|벌기|복사|버는|파밍)|\d+(?:만|억)\s*벨', r'ベル(?:稼|を稼|金策)|金策|お金(?:を稼|稼ぎ)|[0-9]+万ベル', r'\b(?:(?:make|making|earn(?:ed|ing)?|farm(?:ing)?|million)\s+(?:\w+\s+){0,2}bells|\d+\s*(?:k|million)\s*bells|money.making|bell farming|money tree)\b', r'\b(?:gagn\w*|avoir)\s+(?:des |beaucoup de |\d+ )?clochettes|million\w*\s+de\s+clochettes', r'賺錢|赚钱|刷鈴錢|刷铃钱|[萬万]鈴錢|[萬万]铃钱|鈴錢攻略'],
    '효율·시간 단축': [r'타임\s*슬립|시간\s*(?:여행|조작|단축)|최단\s*시간|빠르게\s*(?:벌|버|얻|성장|갚|모으|완성)|하루\s*만에\s*(?:완성|엔딩|갚)|돈\s*복사|스피드런|효율적', r'時間操作|タイムトラベル|時短|最速|最短|効率的|RTA', r'\b(?:time.travell?(?:ing)?|speed\s*run(?:ning)?|fastest way|quickest way|(?:earn|make|farm)\s+bells\s+fast|in only \d+ days|in \d+ days flat)\b', r'voyage\s+dans\s+le\s+temps|\bspeedrun\b|(?:gagner|finir|construire)\s+rapidement|le plus rapidement', r'時間旅行|时间旅行|調時間|改時間|時間作弊|快速賺|快速赚|最速|快速完成|一[天日]就完成'],
    '목표·수집': [r'도감\s*(?:완성|채우|올클)|박물관\s*(?:완성|채우|올클)|전부\s*(?:다\s*)?(?:잡기|모으기|수집)|(?:별\s*5\s*개|5성\s*섬|5성\s*달성)|엔딩\s*(?:도전|보기)|전색상\s*모으기', r'(?:図鑑|博物館)[^。\n]{0,10}(?:コンプ|完成)|全(?:種類|色|種)\s*(?:コンプ|集め)|星5|５つ星|五つ星', r'\b(?:five.star island|5.star island|complet\w+\s+(?:the |my |a |acnh ){0,2}(?:museum|critterpedia|collection)|catch(?:ing)? (?:all|every) (?:fish|bug)|collect(?:ing)? (?:all|every) (?:item|fish|bug))\b', r'(?:termin\w*|compl[ée]t\w*)\s+(?:le |mon |ma |la )?(?:mus[ée]e|collection)|[îi]le\s+(?:à\s+)?5\s*[ée]toiles', r'(?:圖鑑|图鉴|博物館|博物馆).{0,6}(?:全收集|完成|集齊|集齐)|(?:集齊|集齐|完成).{0,7}(?:圖鑑|图鉴|博物館|博物馆)|五星級[島岛]|5星[島岛]'],
    '꾸미기·창작': [r'섬\s*(?:꾸미|꾸몄|꾸밀|디자인|테라포밍|개조|투어)|(?:집|방).{0,4}(?:꾸미|인테리어)|마이\s*디자인|해피\s*홈|섬크리에이터', r'島クリ|島づくり|島整備|お部屋作り|レイアウト|島紹介|マイデザイン|ハピパラ', r'\b(?:island (?:tour|design|build|decorat\w+|layout)|(?:decorat\w+|terraform\w+) (?:my |an |an entire |the )?island|terraforming|speed.build|interior design|happy home paradise|custom designs?)\b', r'\b(?:d[ée]cor\w+|am[ée]nag\w+|visit\w+) (?:mon |une |l[’\']|la )?[îi]le|d[ée]coration int[ée]rieure|happy home paradise', r'島嶼(?:設計|佈置|布置|改造|參觀)|岛屿(?:设计|布置|改造)|島建|島嶼規劃|(?:佈置|布置|裝飾|装饰)(?:房間|房间|我的島|島嶼)|快樂家樂園'],
    '주민·교류': [r'주민\s*(?:교류|영입|노가다|선물|한테|에게|생일)|(?:친구|남의|다른사람)\s*섬\s*(?:방문|놀러)|친구\s*초대|멀티\s*플레이', r'住民(?:厳選|交換|にプレゼント|の誕生日|とおしゃべり)|フレンドの島|通信プレイ|島訪問', r'\b(?:villager hunt(?:ing)?|villager trading|villager birthday|(?:gift|gifting) (?:my |a )?villager|friend[’\']s island|visit(?:ing)? (?:my |your )?friend|multiplayer)\b', r'chasse\s+aux\s+habitants|(?:cadeau|anniversaire).{0,15}habitants?|[îi]le\s+d[’\']un\s+ami|multijoueur', r'(?:居民|村民)(?:交易|禮物|礼物|生日|招募|刷)|(?:拜訪|拜访|去)朋友的[島岛]|[聯联]機遊玩'],
    '휴식·감상': [r'힐링|ASMR|편안한|백색소음|수면용|작업용\s*BGM|잔잔한\s*음악', r'癒し|作業用BGM|睡眠用|環境音|リラックス|ASMR', r'\b(?:asmr|relax(?:ing|ation)|ambience|study music|sleep music|lo.fi|white noise|cozy vibes)\b', r'\b(?:asmr|d[ée]tente|relaxant\w*|sons? d[’\']ambiance|musique (?:reposante|relaxante)|lo.fi)\b', r'療癒|治癒|治愈|放鬆|放松|白噪[音聲声]|助眠|ASMR'],
    '공략·방법': [r'공략|가이드|꿀팁|하는\s*법|하는\s*방법|팁\s*모음|초보\s*(?:팁|입문)', r'攻略|ガイド|方法|やり方|小技|コツ|初心者', r'\b(?:guide|tips|tricks|tutorial|how to|walkthrough|beginner[’\']?s)\b', r'\b(?:guide|astuces?|tutoriel|comment (?:avoir|faire|obtenir|gagner|trouver))\b', r'攻略|教學|教学|入門|入门|技巧|怎麼(?:玩|賺|做)|怎么(?:玩|赚|做)'],
    '업데이트·정보': [r'업데이트|패치\s*노트|닌텐도\s*다이렉트|버전\s*[23]\.0|(?:스위치|switch)\s*2\s*에디션', r'アップデート|アプデ|ニンテンドーダイレクト|バージョン\s*[23]\.0', r'\b(?:update|patch notes|nintendo direct|version\s*[23]\.0|switch 2 edition)\b', r'mise\s+[àa]\s+jour|nintendo direct|version\s*[23]\.0|[ée]dition\s+switch\s*2', r'更新|改版|任天堂直面[會会]|[23]\.0\s*(?:版|更新)'],
    '예능·2차 창작': [r'괴담|기괴현상|상황극|패러디|챌린지|뮤직비디오|밈\s*모음|모동숲\s*웃긴', r'茶番|寸劇|コント|パロディ|ドッキリ|チャレンジ|地獄を|不倫シャトルラン|替え歌', r'\b(?:parody|music video|skit|prank|challenge|funny moments|meme compilation)\b', r'\b(?:parodie|d[ée]fi|sketch|moments dr[ôo]les|clip musical)\b', r'惡搞|恶搞|戲仿|挑战|挑戰|短劇|短剧|搞笑|二創|二创'],
    '중단·복귀 표현': [r'(?:모동숲|동숲|게임)(?:을)?\s*접었|다시\s*플레이|복귀\s*(?:플레이|유저|합니다)|복귀했다|복귀했', r'あつ森(?:をやめ|やめた|復帰)|久しぶりのあつ森', r'\b(?:quit playing|stopped playing|return(?:ed|ing)? to (?:acnh|animal crossing)|back to (?:acnh|animal crossing)|stopped playing (?:acnh|animal crossing))\b', r'(?:retour|revenu\w*)\s+sur\s+animal crossing|arr[êe]t\w*\s+de\s+jouer', r'回鍋玩家|回锅玩家|重回動森|動森回歸|(?:退坑|不玩)動森'],
}
SUPPORT = {
    '상환 완료': [r'(?:대출(?:금)?|빚).{0,10}(?:다\s*갚|갚았|갚고|상환했|완납)|(?:다\s*갚은|상환한)\s*(?:대출|빚)', r'(?:ローン|借金).{0,10}(?:払い終|返し終|完済|返済した)', r'\b(?:paid|paying) (?:off )?(?:all |my |the |final |last |our ){0,3}(?:mortgage|(?:home |house )?loan|debt)(?: off)?\b', r'rembours[ée].{0,16}(?:pr[êe]t|emprunt|dette)|sold[ée].{0,12}(?:pr[êe]t|emprunt)', r'(?:還清|還完|还清|还完|繳清|繳完).{0,6}(?:房貸|房贷|貸款|贷款)|(?:房貸|房贷|貸款|贷款).{0,5}(?:還清|還完|还清|还完)'],
    '목표 달성 표현': [r'(?:섬|집|도감|박물관|목표|엔딩).{0,15}(?:다\s*완성|완성했|완성하고|달성했|끝냈|보고\s*나니|봤고)|(?:할\s*거|할\s*것|할\s*수\s*있는\s*거)(?:\s*는|\s*를)?\s*다\s*(?:했|하니까)', r'(?:島|家|図鑑|博物館).{0,10}(?:完成した|コンプした|完成して|コンプして)|全部やり終え', r'\b(?:finished|completed) (?:my |the |our |all the )?(?:island|museum|critterpedia|game|collection)|\b(?:did|done|completed) everything\b', r'(?:termin[ée]|compl[ée]t[ée]).{0,12}(?:[îi]le|mus[ée]e|collection)|tout termin[ée]', r'(?:完成|做完).{0,6}(?:博物館|博物馆|圖鑑|圖鉴|島嶼|島|房子)|都做完了'],
    '흥미 감소 표현': [r'흥미(?:가|를)?\s*(?:떨어|없|잃|줄)|지루해졌|재미(?:가|를)?\s*(?:떨어|없어|잃)|(?:더\s*)?할\s*(?:게|것이|일이)\s*(?:없|줄)|질려(?:서|서도|서인지)|질렸', r'やることがない|やる事がない|飽き(?:た|て)|つまらなくなった', r'\b(?:nothing (?:left )?to do|got bored|became boring|lost interest|ran out of (?:stuff|things|content) to do)\b', r'plus rien [àa] faire|perdu l[’\']int[ée]r[êe]t|je m[’\']ennuie|je me suis ennuy[ée]', r'沒(?:事|東西)可做|沒有(?:事|東西)可做|没(?:事|东西)可做|玩膩|玩腻|失去興趣|失去兴趣|玩到無聊'],
    '실제 중단 표현': [r'(?:(?:모동숲|동숲|게임)(?:을)?\s*)?접었(?:다|어요|습니다|음|는데)|(?:모동숲|동숲|게임|플레이)(?:를|을)?\s*(?:그만뒀|그만두었|안\s*하게\s*됐)', r'(?:あつ森|ゲーム)を?やめ(?:た|ました)|(?:あつ森|ゲーム).{0,7}やらなくなっ', r'\b(?:(?:i|we) (?:quit|stopped|gave up) (?:playing|acnh|animal crossing)|stopped playing (?:acnh|animal crossing))\b', r'j[’\']ai arr[êe]t[ée] de jouer|je n[’\']y joue plus', r'(?:我|就)(?:已經|已经)?(?:退坑|不玩了|不再玩)|(?:動森|动森|遊戲|游戏).{0,7}(?:退坑|不玩了)'],
    '복귀 표현': [r'(?:다시|재개)\s*(?:시작했|돌아왔|플레이했|하고 있)|복귀했', r'復帰した|また(?:あつ森を)?やり始め', r'\b(?:i (?:came back|returned) to (?:play|acnh|animal crossing)|i started playing again)\b', r'j[’\']ai repris|j[’\']ai recommenc[ée] [àa] jouer', r'我(?:又|重新)(?:回來|回来|開始玩|开始玩)|我回鍋|我回锅'],
}
PAT = {name: {lang: re.compile(pat, re.I) for lang, pat in zip(LANG, patterns)} for name, patterns in (RAW_RULES | SUPPORT).items()}
ADDITIONAL = {
    ('대출·상환','ko'): r'너굴\s*대출|대출(?:금)?\s*(?:상환|완납|청산)|(?:대출(?:금)?|빚)(?:을)?\s*(?:싹\s*다|전부|다)\s*갚',
    ('대출 먼저','ko'): r'(?:대출(?:금)?|빚)(?:을|은|이)?\s*(?:부터|먼저)\s*(?:싹\s*다|전부|다|빠르게)\s*(?:갚|상환)|(?:대출(?:금)?|빚)부터\s*(?:끝까지|우선).{0,10}갚',
    ('대출 먼저','zh'): r'(?:房[貸贷]|[貸贷]款)(?:要)?優先|(?:房[貸贷]|[貸贷]款)(?:要)?优先',
    ('상환 완료','ko'): r'(?:대출(?:금)?|빚)(?:을)?\s*(?:싹\s*다|전부|다)?\s*갚(?:고\s*나니|으니|은\s*후|고\s*나서|았|음)',
    ('흥미 감소 표현','ko'): r'흥미(?:가|를)?\s*(?:확|완전히|점점|조금씩)?\s*(?:떨어|없어|잃)|(?:(?:동숲|모동숲|게임).{0,9})?지쳐서\s*(?:방치|안\s*하|쳐다)',
    ('실제 중단 표현','ko'): r'(?:\d+\s*년|\d+\s*개월|\d+\s*달)(?:\s*이상|\s*째|\s*동안).{0,24}(?:쳐다(?:도)?\s*안\s*(?:봄|봤)|안\s*(?:했|함|하고)|게임.{0,5}안\s*켰)|(?:겜|게임)\s*(?:실행|접속)(?:을)?\s*안\s*(?:한다|함|했)|(?:지쳐|질려).{0,5}방치',
    ('실제 중단 표현','en'): r'\bi haven[’\']t played (?:in|for) (?:\d+|years|months)|\bi haven[’\']t touched (?:it|the game|acnh) in\b',
}
for (topic, lang), pattern in ADDITIONAL.items():
    PAT[topic][lang] = re.compile(PAT[topic][lang].pattern+'|'+pattern,re.I)
PRIMARY = list(RAW_RULES)
CHAIN = ['무주식·대출 근접','완료·흥미감소 근접','완료·중단 근접','상환 완료·중단 근접','대출 우선·중단 근접']
CHECK = {g: re.compile(p) for g, p in {'ko':'[가-힣]', 'ja':'[ぁ-ヿ]', 'zh':'[一-龯]', 'en':'[A-Za-z]', 'fr':'[A-Za-zÀ-ÿ]'}.items()}
MARKET = {'ko':{'KR'},'ja':{'JP'},'en':{'US','GB'},'fr':{'FR'},'zh':{'TW'}}


def normalized(text):
    return unicodedata.normalize('NFKC', text or '')


def match_all(patterns, text):
    return {topic: hit for topic, pattern in patterns if (hit := pattern.search(text)) is not None}


def close(a, b, distance=100):
    return bool(a and b and max(a.start(), b.start())-min(a.end(), b.end()) <= distance)


def topics_near(hits, text, lang):
    completed = ('상환 완료','목표 달성 표현')
    definitions = [
        (CHAIN[0],('무주식',),('대출·상환','상환 완료')),
        (CHAIN[1],completed,('흥미 감소 표현',)),
        (CHAIN[2],completed,('실제 중단 표현',)),
        (CHAIN[3],('상환 완료',),('실제 중단 표현',)),
        (CHAIN[4],('대출 먼저',),('실제 중단 표현',)),
    ]
    return [key for key,left,right in definitions if any(
        close(a,b) for lk in left if lk in hits for rk in right if rk in hits
        for a in PAT[lk][lang].finditer(text) for b in PAT[rk][lang].finditer(text))]

def base(value):
    if not value or value.lower().split('-')[0] in {'und','zxx'}:
        return ''
    return value.lower().split('-')[0]


def select_title(row, markets):
    patterns = {lang: [(topic, PAT[topic][lang]) for topic in PAT] for lang in LANG}
    codes = set(filter(None, (base(row['default_language']),base(row['audio_language']))))
    lang = next(iter(codes)) if len(codes)==1 else ''
    title = normalized(row['title'])
    # Keep meaningful title hashtags as one source of an explicit content topic.
    reason = '포함'
    if row['metadata_status']!='ok' or row['game_match']!='new_horizons_clue':
        reason = '게임 특정 단서·메타데이터 부족'
    elif lang not in LANG:
        reason = '언어 충돌·결측·범위 밖'
    elif not CHECK[lang].search(title) or lang=='zh' and CHECK['ja'].search(title) and not re.search('動物森友|动森|動森',title):
        reason = '제목 문자 확인 실패'
    elif not (markets & MARKET[lang]):
        reason = '해당 언어 검색시장에 미등장'

    hits = match_all(patterns[lang][:len(PRIMARY)], title) if reason=='포함' else {}
    return reason, lang, tuple(hits)


def comment_cues(text, lang):
    text = normalized(text).strip()
    if not CHECK[lang].search(text):
        return ()
    hits = match_all(list((topic, PAT[topic][lang]) for topic in PAT), text)
    return tuple(hits) + tuple(topics_near(hits, text, lang))


def count_cues(records):
    """Count each code once per eligible record, separated by language and level.
    Input tuples contain only a language, a level and precomputed topic labels.
    """
    totals = Counter()
    for language, level, codes in records:
        totals[language, level, '전체'] += 1
        for code in set(codes):
            totals[language, level, code] += 1
    return totals

def pr(a,b):
    return a/b if b else ''
