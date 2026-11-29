"""ROAM UK OSM snapshot builder. Data are leads, not legal verification."""
import datetime, json, math, os, sys

KEYS = """name name:en tourism amenity leisure motorhome motorcaravan overnight camping camping:overnight access motor_vehicle vehicle fee charge fee:amount fee:conditional access:conditional overnight:conditional motorhome:conditional opening_hours toilets shower showers drinking_water sanitary_dump_station waste_disposal maxheight maxwidth maxlength maxstay capacity capacity:motorhome website contact:website operator seasonal barbecue bbq""".split()
DENIED = {'no','private','prohibited'}
RESTRICTED = {'customers','customers_only','members','members_only','permit','destination'}
YES = {'yes','designated'}
def classify(t):
    if any(t.get(k) in DENIED for k in ('access','motor_vehicle','vehicle','motorhome','motorcaravan','overnight','camping:overnight','camping')):
        return None
    camp = t.get('tourism') in ('camp_site','caravan_site','camp_pitch')
    explicit = any(t.get(k) in YES for k in ('overnight','camping:overnight'))
    if camp: return 'camp'
    if explicit and t.get('amenity') in ('parking','pub','restaurant','social_club','sanitary_dump_station'): return 'overnight'
    if explicit and (t.get('motorhome') in YES or t.get('motorcaravan') in YES): return 'overnight'
    if t.get('amenity') in ('toilets','drinking_water','sanitary_dump_station') and t.get('access') not in RESTRICTED: return 'facility'
    return None
def record(typ, ident, t, lat, lon):
    kind = classify(t)
    if not kind or not all(math.isfinite(v) for v in (lat,lon)) or not (49<=lat<=61 and -9<=lon<=3): return None
    return kind, {'type':typ,'id':ident,'lat':round(lat,6),'lon':round(lon,6),'tags':{k:t[k] for k in KEYS if k in t}}
def write_snapshot(path, data, minimum=500):
    assert len(data['elements'])>=minimum, 'Unexpectedly small UK extract; retain previous file'
    if os.path.exists(path):
        with open(path) as f: old=json.load(f)
        assert len(data['elements'])>=len(old.get('elements',[]))*.8, 'Large snapshot regression; retain previous file'
    tmp=path+'.tmp'
    with open(tmp,'w') as f: json.dump(data,f,separators=(',',':'))
    os.replace(tmp,path)
def main():
    import osmium, shapely.wkb
    class Extract(osmium.SimpleHandler):
        def __init__(self):
            super().__init__(); self.rows={}; self.facilities={}
        def add(self,typ,ident,tags,lat,lon):
            rec=record(typ,ident,dict(tags),lat,lon)
            if rec:
                kind,row=rec
                (self.facilities if kind=='facility' else self.rows)[(typ,ident)]=row
        def node(self,n):
            if n.location.valid(): self.add('node',n.id,n.tags,n.location.lat,n.location.lon)
        def area(self,a):
            try:
                p=shapely.wkb.loads(osmium.geom.WKBFactory().create_multipolygon(a),hex=True).representative_point()
                self.add('way' if a.from_way() else 'relation',a.orig_id(),a.tags,p.y,p.x)
            except (RuntimeError,ValueError): pass
    h=Extract(); h.apply_file(sys.argv[1],locations=True,idx='flex_mem')
    updated=datetime.datetime.now(datetime.timezone.utc).isoformat()
    meta={'updated':updated,'source':'OpenStreetMap contributors, ODbL','schema':2}
    write_snapshot(sys.argv[2],{**meta,'elements':list(h.rows.values())})
    if len(sys.argv)>3: write_snapshot(sys.argv[3],{**meta,'elements':list(h.facilities.values())},minimum=100)
    print('Overnight leads:',len(h.rows),'facilities:',len(h.facilities))
if __name__=='__main__': main()
