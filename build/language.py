"""Language or community tags for a congregation, each with its basis.
Two kinds of evidence, never mixed up:
  'directory'  the denomination's or a community directory's own language field
  'name'       a word in the congregation's own public name (e.g. "Iglesia", "Korean", "Eglise", "華人")
A name tag says which community the church names itself for; it is not proof of the language of every service.
English is recorded only when a directory states it."""
import re
DIRMAP=[(r'espa|spanish|hispan','Spanish'),(r'english|英語|英语','English'),(r'bilingual','Bilingual (as listed)'),(r'korean|한국','Korean'),
 (r'cantonese|廣東|广东|粵|yue','Chinese (Cantonese)'),(r'mandarin|普通話|普通话|華語|国语|國語|putonghua','Chinese (Mandarin)'),
 (r'fuzhou|福州|foochow','Chinese (Fuzhounese)'),(r'客語|客家|hakka','Chinese (Hakka)'),(r'溫州|温州|wenzhou','Chinese (Wenzhounese)'),(r'台山|toishan','Chinese (Toishanese)'),(r'潮州|teochew','Chinese (Teochew)'),(r'taiwanese|台語|閩南|闽南|hokkien','Chinese (Taiwanese/Hokkien)'),(r'chinese|中文','Chinese'),
 (r'french-creole|kreyòl|kreyol|haitian|creole','Haitian Creole'),(r'fran[cç]ais|french','French'),(r'ital','Italian'),(r'polsk|polish','Polish'),
 (r'vietnam|việt','Vietnamese'),(r'portugu','Portuguese'),(r'russian|русск','Russian'),(r'tagalog|filipino','Filipino'),(r'hindi','Hindi'),(r'urdu','Urdu'),
 (r'latin','Latin'),(r'slovak','Slovak'),(r'magyar|hungarian','Hungarian'),(r'hrvatski|croatian','Croatian'),(r'japanese|日語|日语','Japanese'),
 (r'arabic','Arabic'),(r'german|deutsch','German'),(r'greek','Greek'),(r'ukrain','Ukrainian'),(r'bengali|bangla','Bengali'),(r'indonesia','Indonesian'),
 (r'malayalam','Malayalam'),(r'tamil','Tamil'),(r'telugu','Telugu'),(r'punjabi','Punjabi'),(r'nepali','Nepali'),(r'amharic','Amharic'),(r'romanian','Romanian'),
 (r'albanian','Albanian'),(r'burmese','Burmese'),(r'thai','Thai'),(r'sign language|asl','American Sign Language')]
NAME=[(r'\b(IGLESIA|TEMPLO|ASAMBLEAS?|CRISTIAN[AO]S?|EVANGELICA|EVANG[EÉ]LICA|MISIONERA|HISPAN[AO]|HISPANIC|SPANISH|ESPA[NÑ]OLA?|MINISTERIO|CONCILIO|PRIMERA|SEGUNDA|TERCERA|CAPILLA|PARROQUIA|NUESTRA SE[NÑ]ORA|SAN JUAN BAUTISTA|DIOS|CRISTO|ADVENTISTA|BAUTISTA|METODISTA|LUTERANA|PENTECOSTES|LATIN[AO]|LATINOAMERICANA)\b','Spanish'),
 (r'\b(KOREAN|HANIN|HAN ?MAUM|SARANG|JEIL|SOONBOKEUM)\b|[가-힣]','Korean'),
 (r'\b(CHINESE|CHINATOWN|MANDARIN|CANTONESE|TAIWAN(ESE)?|FORMOSAN?|FUJIAN|FUKIEN|FOOCHOW|FUZHOU|TOISHAN|WENZHOU|LING LIANG|OVERSEAS? CHINESE)\b|[一-鿿]','Chinese'),
 (r'\b(EGLISE|ÉGLISE|HAITIAN|HAITIENNE|HAÏTIENNE|EVANGELIQUE|ÉVANGÉLIQUE|DE DIEU|FRANCOPHONE|FRENCH SPEAKING|FRENCH)\b','French or Haitian Creole'),
 (r'\b(RUSSIAN|SLAVIC|SLAVONIC)\b','Russian'),(r'\bUKRAINIAN\b','Ukrainian'),(r'\b(IGREJA|BRAZILIAN|BRASILEIRA|PORTUGUESE)\b','Portuguese'),
 (r'\bPOLISH\b','Polish'),(r'\b(GREEK|HELLENIC)\b','Greek'),(r'\bITALIAN[AO]?\b','Italian'),(r'\bARMENIAN\b','Armenian'),(r'\b(ARABIC|ARAB)\b','Arabic'),
 (r'\bCOPTIC\b','Coptic (Egyptian)'),(r'\b(ETHIOPIAN|ERITREAN|TEWAHEDO)\b','Ethiopian or Eritrean'),(r'\b(GHANA(IAN)?|NIGERIAN?|AFRICAN CHRISTIAN|LIBERIAN|SIERRA LEONE)\b','West African'),
 (r'\b(FILIPINO|PHILIPPINE|IGLESIA NI CRISTO)\b','Filipino'),(r'\b(INDIA|INDIAN|MALAYALAM|MALANKARA|MAR ?THOMA|KERALA|TAMIL|TELUGU|PUNJABI|HINDI|SOUTH ASIAN|SOUTHERN ASIAN)\b','South Asian'),
 (r'\b(BANGLA|BENGALI|BANGLADESH)\b','Bengali'),(r'\b(VIETNAMESE|VIETNAM)\b','Vietnamese'),(r'\bJAPANESE\b','Japanese'),(r'\b(INDONESIAN?)\b','Indonesian'),
 (r'\b(ROMANIAN|ROMANA)\b','Romanian'),(r'\bHUNGARIAN\b','Hungarian'),(r'\bGERMAN\b','German'),(r'\bALBANIAN\b','Albanian'),(r'\bGEORGIAN\b','Georgian'),
 (r'\bSERBIAN\b','Serbian'),(r'\bGARIFUNA\b','Garifuna'),(r'\b(PAKISTANI?|URDU)\b','Urdu'),(r'\bNEPALI?\b','Nepali'),(r'\b(BURMESE|MYANMAR|KAREN|CHIN)\b','Burmese'),
 (r'\bTHAI\b','Thai'),(r'\b(NORWEGIAN|SWEDISH|DANISH|FINNISH)\b','Nordic'),(r'\b(CZECH|SLOVAK)\b','Czech or Slovak'),(r'\bCROATIAN\b','Croatian'),(r'\bDEAF\b','American Sign Language')]
# words that look Spanish but are common in English names
NOTSP=r'\b(SAN FRANCISCO|CRISTO REY HIGH)\b'
def tags(name,languages):
    """return (list of tags, basis text)"""
    d=[];lang=(languages or '').lower()
    for part in re.split(r'[;,/]|\s{2,}',lang):
        part=part.strip()
        if not part:continue
        for pat,t in DIRMAP:
            if re.search(pat,part):
                if t not in d:d.append(t)
                break
    n=[];N=(name or '').upper()
    for pat,t in NAME:
        if re.search(pat,N) and not(t=='Spanish' and re.search(NOTSP,N)):
            if t=='Spanish' and re.fullmatch(r'.*\b(DIOS|CRISTO)\b.*',N) and not re.search(r'\b(IGLESIA|DE|DEL|LA|EL|Y|EN)\b',N):continue
            if t not in n:n.append(t)
        if any(x.startswith('Chinese (') for x in d) and 'Chinese' not in d:d.insert(0,'Chinese')   # one umbrella tag, so that a search for Chinese finds every Chinese-language church
    out=d+[x for x in n if x not in d]
    basis='; '.join(x for x in ('directory lists: '+', '.join(d) if d else '','named in the church\'s own name: '+', '.join(x for x in n if x not in d) if [x for x in n if x not in d] else '') if x)
    return out,basis
