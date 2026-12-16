"""Phase 3, step 3: denominational family and tradition from a name (codebook: phase3/tradition_codebook.md).
classify(name) -> (denom_group, tradition, body, rule_id). The first matching rule wins, so order matters.
A name is weak evidence: every result from this module carries basis 'name'; a directory listing overrides it.
scope(name) -> reason a place is left out under phase1/scope_rules.md sections 3 and 4, or ''."""
import re
CANNOT='Cannot tell from name'
# (rule id, pattern, denom_group, tradition, body)
R=[
 # --- bodies whose name settles both family and tradition
 ('B01',r'C\.? ?O\.? ?G\.? ?I\.? ?C\b|CHURCH OF GOD IN CHRIST|EGLISE DE DIEU EN CHRIST|IGLESIA DE DIOS EN CRISTO','Pentecostal','Historically Black Protestant','Church of God in Christ'),
 ('B02',r'\bA\.? ?M\.? ?E\.? ?Z|AFRICAN METHODIST EPISCOPAL ZION|AFR ZION|\bA M E ZION','Methodist','Historically Black Protestant','African Methodist Episcopal Zion Church'),
 ('B03',r'\bA\.? ?M\.? ?E\b|AFRICAN METHODIST EPISCOPAL|AFRICAN METH','Methodist','Historically Black Protestant','African Methodist Episcopal Church'),
 ('B04',r'\bC\.? ?M\.? ?E\b|CHRISTIAN METHODIST EPISCOPAL','Methodist','Historically Black Protestant','Christian Methodist Episcopal Church'),
 ('B05',r'REDEEMED CHRISTIAN CHURCH OF GOD|\bRCCG\b','Pentecostal','Pentecostal & Charismatic','Redeemed Christian Church of God'),
 ('B06',r'CELESTIAL CH|CHERUBIM|SERAPHIM|ALADURA|CHRIST APOSTOLIC CHURCH|CHURCH OF THE LORD \(?ALADURA','African Initiated (Aladura)','African Initiated','' ),
 ('B07',r'CHURCH OF PENTECOST|DEEPER LIFE|MOUNTAIN OF FIRE|WINNERS.? CHAPEL|LIVING FAITH CHURCH WORLDWIDE|CHRIST EMBASSY|LIGHTHOUSE CHAPEL','Pentecostal','Pentecostal & Charismatic','West African Pentecostal body (named)'),
 ('B08',r'SPIRITUAL BAPTIST|SHOUTER','Other Trinitarian','Caribbean Spiritual Baptist',''),
 ('B09',r'SALVATION ARMY|EJERCITO DE SALVACION','Salvation Army','Evangelical Protestant','The Salvation Army'),
 ('B10',r'SEVENTH.?DAY ADV|SEVENTH- ?DAY|7.?DAY A|\b7 ?DA\b|GREATER N(EW)? ?Y(ORK)? CORP|\bGTR NYC CP|NORTH.?EAST(ERN)?.? ?(CONF|ETC)|\bS\.? ?D\.? ?A\b|ADVENTIST|ADVENTISTA|7TH DAY ADV|ADVENTISTE','Adventist','Evangelical Protestant','Seventh-day Adventist Church'),
 # --- Catholic and Orthodox
 ('B11',r'UNITED HOLY|\bUN HOLY CH|HOLY CHURCH\b|MT\.? ?SINAI HOLY|FIRE BAPTI[SZ]ED','Pentecostal','Historically Black Protestant','United Holy Church of America and kindred (by name)'),
 ('B12',r'IGLESIA UNIVERSAL|UNIVERSAL CHURCH|REINO DE DIOS','Pentecostal','Pentecostal & Charismatic','Universal Church of the Kingdom of God'),
 ('B13',r'AFR(ICAN)? ORTH','Other Trinitarian','Historically Black Protestant','African Orthodox Church'),
 ('C01',r'POLISH NATIONAL CATHOLIC|OLD CATHOLIC|LIBERAL CATHOLIC|AMERICAN CATHOLIC','Other Trinitarian','Independent Catholic',''),
 ('C02',r'COPTIC|ARMENIAN (APOSTOLIC|CHURCH|CATHEDRAL)|ETHIOPIAN ORTHODOX|ERITREAN ORTHODOX|TEWAHEDO|MALANKARA|SYRIAC ORTHODOX|ORTHODOX SYRIAN|SYRIAN ORTHODOX|JACOBITE|\bMAR THOMA\b','Orthodox','Oriental Orthodox',''),
 ('C03',r'UKRAINIAN CATHOLIC|MARONITE|LADY OF LEBANON|MELKITE|BYZANTINE CATHOLIC|RUTHENIAN|SYRO.?MALABAR|SYRO.?MALANKARA|CHALDEAN|ARMENIAN CATHOLIC|GREEK CATHOLIC','Catholic','Catholic (Eastern rite)',''),
 ('C04',r'ORTHODOX|ORTODOX|\bORTH\b|RUSSN|RUSSIAN|UKRA|\bGR ORTH|SERBIAN|ROMANIAN|BULGARIAN|GEORGIAN|THEOTOKO|HIERARCH|KIMISIS|ZOODOCHOS|HELLENIC|\bGREEK\b|ANTIOCHIAN|ALBANIAN|PATRIARCH|ICON OF THE MOTHER OF GOD','Orthodox','Eastern Orthodox',''),
 ('C05',r'ROMAN CATHOLIC|ROMAN CATH|\bR\.? ?C\.? ?C?(CH|CHURCH|CHUR)|\bCATH\b|\bR C\b|ARCHDIOCESE OF N|ARCHBISHOPRIC|DIOCESE OF BROOKLYN|\bCONVENT\b|NOVITIATE|CAPUCHIN|REDEMPTORIST|PASSIONIST|JESUIT|FRANCISCAN|DOMINICAN|VINCENTIAN|SISTERS OF|CATHOLIC|CATOLICA|\bOUR LADY\b|NUESTRA SENORA|NOTRE DAME|IMMACULATE|SACRED HEART|BLESSED SACRAMENT|HOLY ROSARY|PRECIOUS BLOOD|\bASSUMPTION\b|MOST HOLY|OUR SAVIOUR R|SAINT FRANCES CABRINI|HOLY FAMILY|HOLY NAME|CORPUS CHRISTI|QUEEN OF|REGINA|\bGUADALUPE','Catholic','Catholic',''),
 # --- historic Protestant families
 ('E00',r'METHODIST EPISCOPAL|METH\.? ?EPIS|\bM\.? ?E\.? CH','Methodist','Mainline Protestant','Methodist Episcopal (historic name; most are now United Methodist)'),
 ('E0R',r'REFORMED EPISCOPAL|REF\.? EPIS','Episcopal & Anglican','Evangelical Protestant','Reformed Episcopal Church'),
 ('E01',r'ANGLICAN(?! ?EPIS)','Episcopal & Anglican','Evangelical Protestant','Anglican (not Episcopal Church)'),
 ('E02',r'EPISCOPAL|PROTESTANT EPIS|\bP\.? ?E\.? CH|EPISCOPL|EPISCPL|PROT EPIS|\bP EPIS|\bEPIS\b|WARDENS|VESTRY|DIOCESAN MI|DIOCESE OF L(ONG)? ?I','Episcopal & Anglican','Mainline Protestant','Episcopal Church'),
 ('L01',r'MISSOURI SYNOD|\bLCMS\b|WISCONSIN SYNOD','Lutheran','Evangelical Protestant',''),
 ('L02',r'LUTH|LUTERANA|SEAMENS CHURCH|SØMANDSKIRKE|SJOMANNSKIRKE','Lutheran',CANNOT+': Lutheran (ELCA is mainline; Missouri Synod is evangelical)',''),
 ('P01',r'KOREAN.*PRESBY|PRESBY.*KOREAN|장로교','Presbyterian & Reformed',CANNOT+': Korean Presbyterian (several bodies)',''),
 ('P02',r'ORTHODOX PRESBY|PRESBYTERIAN CHURCH IN AMERICA|\bP\.?C\.?A\b|REFORMED PRESBY|CHRISTIAN REFORMED|\bCRC\b','Presbyterian & Reformed','Evangelical Protestant',''),
 ('P03',r'\bPRES\b|PRESB|PRSB|PRESBITERIAN','Presbyterian & Reformed',CANNOT+': Presbyterian (PCUSA is mainline; PCA and Korean bodies are evangelical)',''),
 ('P04',r'REFORMED CHURCH|REF DUTCH|\bREF CHU?\b|REFORM CHURCH|\bREFORM$|REFRMD|REFORMED DUTCH|DUTCH REFORMED|COLLEGIATE|\bREFORMED\b|REFORMADA','Presbyterian & Reformed','Mainline Protestant','Reformed Church in America (by name)'),
 ('M01',r'FREE METHODIST|WESLE|NAZARENE|NAZAREEN|NAZAREN[OA]|ALLIANCE|ALIANZA|MISSIONARY CHURCH|CHURCH OF GOD \(ANDERSON','Holiness & Alliance','Evangelical Protestant',''),
 ('M02',r'UNITED METHODIST|\bM E\b|MTDST|\bU\.? ?M\.? ?C\b|METHODIST|METODISTA|METH\b','Methodist','Mainline Protestant','United Methodist Church (by name)'),
 ('G01',r'UNITED CHURCH OF CHRIST|\bU\.? ?C\.? ?C\b|CONGREGATIONAL|\bCONGL\b','Congregational','Mainline Protestant','United Church of Christ (by name)'),
 ('D01',r'DISCIPLES OF CHRIST|CHRISTIAN CHURCH \(DISCIPLES','Churches of Christ & Disciples','Mainline Protestant','Christian Church (Disciples of Christ)'),
 ('D02',r'(?<!BAPTIST )\bCHURCH OF CHRIST\b|IGLESIA DE CRISTO\b|EGLISE DU CHRIST','Churches of Christ & Disciples','Evangelical Protestant','Churches of Christ (by name)'),
 ('F01',r'MORAVIAN|UNITED BRETHREN','Other Trinitarian','Mainline Protestant','Moravian Church'),
 ('F02',r'MENNONITE|BRETHREN|HERMANOS','Other Trinitarian','Evangelical Protestant',''),
 # --- Pentecostal by name
 ('T01',r'ASSEMBL(Y|IES) OF GOD|ASAMBLEAS? DE DIOS|ASSEMBLEE DE DIEU','Pentecostal','Pentecostal & Charismatic','Assemblies of God'),
 ('T02',r'CHURCH OF GOD OF PROPHECY|IGLESIA DE DIOS DE LA PROFECIA|FOURSQUARE|CUADRANGULAR|OPEN BIBLE|VICTORY OUTREACH|CALVARY CHAPEL|VINEYARD|ELIM\b|ASSEMBLY OF CHRISTIAN CH|ASAMBLEA DE IGLESIAS CRISTIANAS|CONCILIO|DEFENDERS? (OF THE )?CHR|ROYALHOUSE CHAPEL|CHARISMATIC','Pentecostal','Pentecostal & Charismatic',''),
 ('T03',r'HOLINESS|SANTIDAD|PENTECO|PENTACOST|PENTCOST|\bPENT\b|PENTECOTE|FULL GOSPEL|EVANGELIO COMPLETO|DELIVERANCE|LIBERACION|MIRACLE|MILAGRO|ANOINT|ANNOINT|HOLY GHOST|ESPIRITU SANTO|FIRE\b|FUEGO|REVIVAL|AVIVAMIENTO|TABERNAC|PRAISE|ALABANZA|FAITH TEMPLE|PROPHE|APOSTOLIC|CH(URCH|UR)? ?OF ?GOD\b|IGLESIA DE DIOS\b|EGLISE DE DIEU\b|WORD OF LIFE|PALABRA DE VIDA|DOMINION|GLORY|GLORIA|OUTREACH|WORSHIP CENT|HOUSE OF PRAYER|CASA DE ORACION|ROCA\b|MONTE|SINAI|JEHOVA[H]? (SHALOM|NISSI|JIREH)|EL SHADDAI|SHEKINAH|RESTAURACION|RESTORATION','Pentecostal','Pentecostal & Charismatic',''),
 # --- Baptist: the name does not tell the convention
 ('A01',r'BAP[IT]*IS|BAUTISTA|BUATISTA|BAPTISTE|BAPTISH|BAPTST|BPTST|\bBAPT?\b|\bBPT\b|\b2BPT|침례','Baptist',CANNOT+': Baptist (National conventions are historically Black; American Baptist is mainline; Southern and independent are evangelical)',''),
 # --- generic evangelical words
 ('K01',r'KOREAN|한인','',CANNOT+': Korean church, body not in the name (most are Presbyterian or Methodist)',''),
 ('V01',r'TEMPLO|CRISTIAN[OA]|CHRISTIAN[OA]|CHRISTN|CHRSTN|BIBLE|BIBLICA|GOSPEL|EVANGEL|CHRISTIAN (CENTER|CENTRE|FELLOWSHIP|CHURCH|MISSION|COMMUNITY)|CENTRO CRISTIANO|IGLESIA CRISTIANA|COMMUNITY CHURCH|FELLOWSHIP|MINISTR|MINISTERIO|MISSION|MISION|COVENANT|CALVARY|GRACE|NEW LIFE|VIDA NUEVA|NUEVA VIDA|HOPE|ESPERANZA|교회','Independent evangelical','Evangelical Protestant',''),
]
RC=[(i,re.compile(p),g,t,b) for i,p,g,t,b in R]
def classify(name):
    n=re.sub(r'\s+',' ',(name or '').upper().replace('’',"'").replace('.',' ')).strip()
    if not n:return ('','Cannot tell: no name','','Z00')
    for i,p,g,t,b in RC:
        if p.search(n):return (g,t,b,i)
    if re.search(r"\bS(AIN)?TS?\b|\bSAN(TA|TO)?\b|TRINITY|ASCENSION|RESURRECTION|GOOD SHEPHERD|HOLY (CROSS|CHILD|SPIRIT|APOSTLES|COMMUNION)|TRANSFIGURATION|NATIVITY|ANNUNCIATION|EPIPHANY|INCARNATION|REDEEMER|ALL (SAINTS|ANGELS|SOULS)|CHRIST CHURCH",n):
        return ('',CANNOT+": dedication only (Catholic, Episcopal, Orthodox and Lutheran churches all use such names)",'','Z98')
    return ('Independent – affiliation not stated',CANNOT,'','Z99')
# ---- scope (phase1/scope_rules.md)
OUT3=r"JEHOVAH'?S? WITNESS|TESTIGOS DE JEHOV|JHVAH|CHRIST SC[IE]+NTIST|KINGDOM HALL|WATCH ?TOWER|LATTER.?DAY|CHRIST,? SCIENTIST|CHRISTIAN SCIENCE|UNITARIAN|UNIVERSALIST|SOCIETY OF FRIENDS|FRIENDS MEETING|MEETINGHOUSE|SPIRITUALIST|SPIRITIST|KARDEC|UNIFICATION|SUNG ?MOON|IGLESIA NI CRISTO|TRUE JESUS|NEW APOS?[TL]O[LS]?[TL]?IC|TENRIKYO|UNITED CHURCH OF GOD|COMMUNITY OF CHRIST|CHRISTADELPH|\bUNITY (CENT|CHURCH)|RELIGIOUS SCIENCE|ETHICAL CULTURE|SCIENTOLOGY|SABBATH CHURCH|ORISHA|SWEDENBORG|CHURCH OF THE NEW JERUSALEM"
ONE=r"ONENESS|UTD PENTE|UNITED PENTECOSTAL|PENTECOSTAL UNIDA|\bIPUL\b|\bUPCI?\b|JESUS'? NAME|NOMBRE DE JESUS|PENTECOSTAL ASSEMBLIES OF THE WORLD|APOSTOLIC FAITH|OF THE APOSTOLIC FAITH|CHURCH OF (OUR|THE) LORD JESUS CHRIST|BIBLE ?WAY|WAY OF THE CROSS|WHOLE TRUTH"
OUT4=r"\bRECTORY\b|\bCONVENT\b|CEMETERY|\bHOSPITAL\b|\bCOLLEGE\b|UNIVERSITY (CHAPEL|CHURCH)|SEMINARY|MONASTERY|\(HISTORICAL\)|\bFORMER\b|MEMORIAL CHAPEL|FORT [A-Z]+ CHAPEL|MISSION CENTER|\bOFFICE\b|\bSCHOOL\b"
def scope(name):
    n=(name or '').upper().replace('’',"'")
    if re.search(OUT3,n):return 'left out (scope rule 3): body outside the Nicene-Trinitarian test'
    if re.search(ONE,n):return 'left out pending check (scope rule 3, D4): name pattern used by Oneness churches'
    if re.search(OUT4,n):return 'left out (scope rule 4): chapel inside an institution, residence, office or former church'
    return ''
