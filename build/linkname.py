"""Name linkage between lists (tax roll, IRS, OpenStreetMap, DOB). The tax roll abbreviates heavily, so names are
reduced to distinctive word stems. key(name) -> frozenset of stems; same(a,b) -> True when two names in the same
small area (ZIP or lot) are judged the same body. Precision and recall are measured by hand in phase5/README.md."""
import re
AB={'BAPT':'BAPTIST','BPT':'BAPTIST','BPTST':'BAPTIST','BAPTST':'BAPTIST','BAUTISTA':'BAPTIST','BAPTISTE':'BAPTIST','PRESB':'PRESBYTERIAN','PRESBY':'PRESBYTERIAN','PRES':'PRESBYTERIAN','PRSB':'PRESBYTERIAN',
    'LUTH':'LUTHERAN','EV':'EVANGELICAL','EVANG':'EVANGELICAL','EPIS':'EPISCOPAL','METH':'METHODIST','PENT':'PENTECOSTAL','PENTE':'PENTECOSTAL','PENTECOSTES':'PENTECOSTAL',
    'MT':'MOUNT','MNT':'MOUNT','MONTE':'MOUNT','TABERN':'TABERNACLE','TAB':'TABERNACLE','TABERNACULO':'TABERNACLE','ORTH':'ORTHODOX','ORTHO':'ORTHODOX','GR':'GREEK','RUSSN':'RUSSIAN','UKR':'UKRAINIAN',
    '1ST':'FIRST','2ND':'SECOND','3RD':'THIRD','PRIMERA':'FIRST','SEGUNDA':'SECOND','CHRISTN':'CHRISTIAN','CHRSTN':'CHRISTIAN','CRISTIANA':'CHRISTIAN','CRISTIANO':'CHRISTIAN','MISSN':'MISSION','MISION':'MISSION',
    'CATH':'CATHOLIC','REF':'REFORMED','REFRMD':'REFORMED','UTD':'UNITED','UNTD':'UNITED','COMM':'COMMUNITY','MEM':'MEMORIAL','ASSEM':'ASSEMBLY','DELIV':'DELIVERANCE','DLVRNC':'DELIVERANCE','HGTS':'HEIGHTS'}
STOP=set('''THE OF AND IN AT DE LA EL LOS LAS DEL DU DES A AN FOR ON TO INC INCORPORATED CORP CORPORATION ETAL ETC NY NYC NEW YORK CITY BROOKLYN BRONX QUEENS MANHATTAN STATEN ISLAND
CHURCH CHURCHES CHUR CHURC CHU CH CHRCH CHRH IGLESIA EGLISE TEMPLO ST STS SS SAINT SAINTS SAN SANTA SANTO R C RC ROMAN CATHOLIC P E PROT PROTESTANT OUR SOCIETY CONGREGATION TRUSTEES RECTOR WARDENS VESTRYMEN
MINISTRY MINISTRIES MINISTERIO INTERNATIONAL INTL WORLDWIDE USA AMERICA AM LE ES'''.split())
WEAK=set('GOD DIOS CHRIST CRISTO JESUS JESUCRISTO LORD HOLY BAPTIST PENTECOSTAL CHRISTIAN EVANGELICAL METHODIST LUTHERAN PRESBYTERIAN EPISCOPAL UNITED FIRST COMMUNITY GOSPEL MISSION ASSEMBLY CENTER FAITH NEW ORTHODOX APOSTOLIC FELLOWSHIP BIBLE HOUSE PRAYER SEVENTH 7TH DAY ADVENTIST CENTRO TABERNACLE DELIVERANCE FULL TEMPLE CHAPEL MISSIONARY SPANISH KOREAN CHINESE HAITIAN ALL WORSHIP'.split())
def key(n):
    out=set()
    for w in re.sub(r"[^A-Z0-9 ]"," ",(n or '').upper().replace("'S","").replace("’S","")).split():
        w=AB.get(w,w)
        if w in STOP or len(w)<2:continue
        if len(w)>4 and w.endswith('S'):w=w[:-1]
        out.add(w[:8])
    return frozenset(out)
WK={w[:8] for w in WEAK}
FAM={w[:8] for w in 'BAPTIST METHODIST LUTHERAN PRESBYTERIAN EPISCOPAL PENTECOSTAL ADVENTIST ORTHODOX CATHOLIC REFORMED'.split()}
def same(a,b):
    """a, b: key() sets. Same body when the names do not name different families (Baptist against Methodist ...), and
    their distinctive stems are identical, or one set contains the other with at least two distinctive stems shared.
    Weak stems (GOD, HOLY, HOUSE, PRAYER ...) never decide a match."""
    if not a or not b:return False
    fa,fb=a&FAM,b&FAM
    if fa and fb and not fa&fb:return False
    sa,sb=a-WK,b-WK
    if not sa or not sb:return False
    return sa==sb or ((sa<=sb or sb<=sa) and len(sa&sb)>=2)
