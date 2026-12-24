"""Generate the synthetic raw CSVs (fixed seed)."""
from pathlib import Path
import numpy as np, pandas as pd
from datetime import date, timedelta as td
RAW=Path(__file__).resolve().parents[1]/'data'/'raw'
RAW.mkdir(parents=True,exist_ok=True)
rng=np.random.default_rng(42)
ch=lambda a,p=None: a[rng.choice(len(a),p=None if p is None else np.array(p)/sum(p))]
START,END,SNAP=date(2024,11,1),date(2026,10,31),date(2026,11,1)

# products
cats={'Electronics':(28,{'Headphones':(30,250),'Smartwatches':(60,400),'Phone Accessories':(8,60),'Speakers':(25,220)}),
 'Apparel':(26,{"Men's Clothing":(15,90),"Women's Clothing":(18,120),'Footwear':(35,160),'Outerwear':(50,240)}),
 'Home & Kitchen':(18,{'Cookware':(20,180),'Small Appliances':(30,220),'Home Decor':(10,90)}),
 'Beauty':(11,{'Skincare':(8,70),'Haircare':(7,50),'Fragrance':(30,130)}),
 'Sports & Outdoors':(10,{'Fitness':(12,150),'Camping':(20,260)}),
 'Toys & Games':(7,{'Board Games':(12,60),'Building Sets':(20,110)})}
words=['Nova','Apex','Luma','Terra','Orbit','Vale','Pulse','Cedar','Drift','Ember','Kite','Harbor','Zenith','Quill']
base={'Headphones':'Headphones','Smartwatches':'Smartwatch','Phone Accessories':'Charger','Speakers':'Speaker',"Men's Clothing":"Men's Shirt","Women's Clothing":"Women's Dress",'Footwear':'Sneaker','Outerwear':'Jacket','Cookware':'Pan Set','Small Appliances':'Blender','Home Decor':'Table Lamp','Skincare':'Face Serum','Haircare':'Shampoo','Fragrance':'Eau de Parfum','Fitness':'Yoga Kit','Camping':'Tent','Board Games':'Board Game','Building Sets':'Block Set'}
catlist=[c for c,(n,_) in cats.items() for _ in range(n)]
prods=[];names=set();seen={}
for i,c in enumerate(catlist):
    subs=list(cats[c][1]); sub=subs[seen.get(c,0)%len(subs)]; seen[c]=seen.get(c,0)+1
    lo,hi=cats[c][1][sub]
    lp=round(round(float(np.exp(rng.uniform(np.log(lo),np.log(hi))))) - 0.01,2)
    cost=round(lp*rng.uniform(.38,.68),2)
    while True:
        nm=f"{ch(words)} {base[sub]} {ch(['','Lite','Pro','Plus','Classic','Max'])}".strip()
        if nm not in names: names.add(nm);break
    launch=date(2022,1,1)+td(int(rng.integers(0,1000)))
    if rng.random()<.12: launch=date(2025,1,1)+td(int(rng.integers(0,540)))
    prods.append(dict(product_id=20001+i,product_name=nm,category=c,subcategory=sub,unit_cost=cost,list_price=lp,supplier_id=int(501+rng.integers(0,15)),launch_date=launch))
P=pd.DataFrame(prods)
orphan_p=sorted(int(x) for x in rng.choice(P.product_id,5,replace=False))
sold=P[~P.product_id.isin(orphan_p)].copy().reset_index(drop=True)
BAD=507
bad_ids=sold.sample(6,random_state=3).product_id
P.loc[P.product_id.isin(bad_ids),'supplier_id']=BAD
sold.loc[sold.product_id.isin(bad_ids),'supplier_id']=BAD
pop=rng.lognormal(0,.8,len(sold))*sold.category.map({'Electronics':1.5,'Apparel':1.4,'Home & Kitchen':.9,'Beauty':.9,'Sports & Outdoors':.7,'Toys & Games':.7}).values

# customers
ctry={'United States':(48,['California','Texas','New York','Florida','Illinois','Washington']),'United Kingdom':(15,['England','Scotland','Wales']),'Canada':(13,['Ontario','Quebec','British Columbia','Alberta']),'South Africa':(14,['Gauteng','Western Cape','KwaZulu-Natal','Free State']),'Australia':(10,['New South Wales','Victoria','Queensland'])}
C=[]
for i in range(300):
    co=ch(list(ctry),[v[0] for v in ctry.values()])
    sd=date(2022,1,1)+td(int(rng.integers(0,1033)))
    if rng.random()<.25: sd=START+td(int(rng.integers(0,600)))
    C.append(dict(customer_id=10001+i,signup_date=sd,customer_segment=ch(['Consumer','Small Business','Corporate','VIP'],[68,17,8,7]),country=co,state=ch(ctry[co][1]),age_group=ch(['18-24','25-34','35-44','45-54','55-64','65+'],[13,31,25,16,10,5])))
C=pd.DataFrame(C)
orphan_c=sorted(int(x) for x in rng.choice(C.customer_id,3,replace=False))
buyers=C[~C.customer_id.isin(orphan_c)].reset_index(drop=True)
act=rng.lognormal(0,.8,len(buyers))*buyers.customer_segment.map({'Consumer':1,'Small Business':1.5,'Corporate':1.4,'VIP':2.5}).values

# order dates with seasonality and growth
days=[START+td(i) for i in range((END-START).days+1)]
mw={1:.8,2:.75,3:.9,4:.9,5:1,6:.95,7:1.05,8:1,9:1,10:1.15,11:2.0,12:2.2}
w=np.array([mw[d.month]*(1+.25*(d-START).days/730)*(1.15 if d.weekday()>=5 else 1)*(2.2 if d.month==11 and 24<=d.day<=30 else 1) for d in days])
N=488
odates=sorted(days[j] for j in rng.choice(len(days),N,p=w/w.sum()))

# assignment: every non-orphan customer and product is used at least once, never before signup/launch
def assign(table,datecol,weights):
    out=[None]*N
    free=[int(x) for x in rng.permutation(N)]
    for k in table[datecol].sort_values(ascending=False).index:
        j=next(x for x in free if odates[x]>=table.loc[k,datecol]); free.remove(j); out[j]=k
    for j in free:
        el=np.where(np.array([d<=odates[j] for d in table[datecol]]))[0]
        p=weights[el]; out[j]=int(rng.choice(el,p=p/p.sum()))
    return out
ci=assign(buyers,'signup_date',act)
pi=assign(sold,'launch_date',pop)

wh={'United States':['US-East','US-West','US-Central'],'Canada':['US-East','US-Central'],'United Kingdom':['EU-West'],'South Africa':['ZA-Gauteng'],'Australia':['APAC-Sydney']}
O=[]
for n in range(N):
    d=odates[n];c=buyers.iloc[ci[n]];p=sold.iloc[pi[n]]
    holiday=d.month in(11,12)
    q=int(ch([1,2,3,4,5],[62,22,9,4,3]))
    if c.customer_segment in('Small Business','Corporate') and rng.random()<.09: q=int(rng.integers(15,61))
    disc=float(ch([0,.05,.1,.15,.2,.25,.3,.4],[15,8,20,18,20,9,7,3] if holiday else [44,11,17,10,9,4,3,2]))
    price=round(float(p.list_price)*float(ch([1,.97,1.03],[80,12,8])),2)
    method=ch(['Standard','Express','Economy'],[62,23,15])
    promised={'Express':3,'Standard':7,'Economy':10}[method]
    if c.country in('South Africa','Australia'): promised+=2
    region=ch(wh[c.country])
    dd=max(1,int(round(promised*rng.uniform(.45,.95))))
    late=rng.random()<.09+(.15 if holiday else 0)+(.16 if region=='ZA-Gauteng' else 0)+(.06 if method=='Economy' else 0)
    if late: dd=promised+int(rng.integers(1,8))
    ship=0.0 if price*q*(1-disc)>150 and method!='Express' else round({'Express':14,'Standard':6.5,'Economy':4}[method]*rng.uniform(.8,1.4)+.4*q,2)
    O.append(dict(customer_id=int(c.customer_id),product_id=int(p.product_id),order_date=d,quantity_ordered=q,unit_price=price,discount_applied=disc,shipping_cost=ship,payment_method=ch(['Credit Card','Debit Card','PayPal','Buy Now Pay Later','Gift Card','Bank Transfer'],[40,22,19,11,4,4]),sales_channel=ch(['Website','Mobile App','Marketplace'],[50,32,18]),warehouse_region=region,shipping_method=method,promised_days=promised,delivery_days=dd,_cat=p.category,_sup=int(p.supplier_id)))
O=pd.DataFrame(O)
for i in rng.choice(O.index[[d<date(2026,9,1) for d in O.order_date]],8,replace=False): O.loc[i,'delivery_days']=int(rng.integers(25,61))

cols_new={k:[] for k in ['order_status','ship_date','delivery_date','is_returned','return_date','return_reason','customer_rating','delivery_days']}
for i,r in O.iterrows():
    dd=int(r.delivery_days); deliv=r.order_date+td(dd); late=dd>r.promised_days
    handling=int(rng.integers(1,5)) if late else int(rng.integers(0,3))
    sd=r.order_date+td(min(handling,dd-1))
    st='Delivered'; isret=0; rd=None; rs=None
    if rng.random()<.035: st='Cancelled'; sd=deliv=None
    elif deliv>=SNAP:
        deliv=None
        if sd<SNAP: st='Shipped'
        else: st='Processing'; sd=None
    else:
        pr={'Apparel':.18,'Electronics':.10,'Home & Kitchen':.08,'Beauty':.04,'Sports & Outdoors':.06,'Toys & Games':.04}[r._cat]
        pr+=(.18 if late else 0)+(.22 if r._sup==BAD else 0)+(.04 if r.discount_applied>=.25 else 0)
        if rng.random()<pr:
            cand=deliv+td(int(rng.integers(2,29)))
            if cand<SNAP:
                st='Returned';isret=1;rd=cand
                if r._sup==BAD and rng.random()<.65: rs='Defective'
                elif late and rng.random()<.6: rs='Arrived Too Late'
                elif r._cat=='Apparel': rs=ch(['Wrong Size/Fit','Not as Described','Changed Mind','Defective'],[64,17,13,6])
                elif r._cat=='Home & Kitchen': rs=ch(['Damaged in Transit','Defective','Not as Described','Changed Mind'],[45,25,15,15])
                else: rs=ch(['Defective','Not as Described','Changed Mind','Damaged in Transit','Wrong Item Sent'],[34,24,22,12,8])
    rt=None
    if st in('Delivered','Returned'):
        rt=int(np.clip(round(4.4-(1.3 if late else 0)-(1.4 if isret else 0)+rng.normal(0,.7)),1,5))
        if rng.random()<.28: rt=None
    for k,v in zip(cols_new,[st,sd,deliv,isret,rd,rs,rt,dd if st in('Delivered','Returned') else None]): cols_new[k].append(v)
for k,v in cols_new.items():
    O[k]=pd.array(v,dtype='Int64') if k in('customer_rating','delivery_days') else pd.Series(v,dtype=object) if k!='is_returned' else v
O.insert(0,'order_id',range(100001,100001+N))

net=(O.quantity_ordered*O.unit_price*(1-O.discount_applied)).where(~O.order_status.isin(['Cancelled','Returned']),0)
ltv=net.groupby(O.customer_id).sum().reindex(C.customer_id,fill_value=0)
q50,q80,q95=ltv.quantile([.5,.8,.95])
C['lifetime_value_tier']=np.where(ltv.values>q95,'Platinum',np.where(ltv.values>q80,'Gold',np.where(ltv.values>q50,'Silver','Bronze')))

units=O[O.order_status!='Cancelled'].groupby('product_id').quantity_ordered.sum().reindex(P.product_id,fill_value=0)
P['stock_quantity']=pd.array([int(x) for x in rng.gamma(2,60,100)],dtype='Int64')
P['reorder_point']=(20+units.values*1.5).round().astype(int)
special=rng.choice(100,11,replace=False)
P.loc[special[:6],'stock_quantity']=0
P.loc[special[6:],'stock_quantity']=[1850,2400,3100,2750,1990]

# quality issues
def pick(mask,df,k): return rng.choice(df.index[mask],k,replace=False)
O['order_date']=O.order_date.map(str).astype(object)
fm=pick(O.index>=0,O,55)
for i in fm[:35]: O.loc[i,'order_date']=date.fromisoformat(O.order_date[i]).strftime('%d/%m/%Y')
for i in fm[35:]: O.loc[i,'order_date']=date.fromisoformat(O.order_date[i]).strftime('%b %d, %Y')
for i in pick(O.payment_method.notna(),O,30): O.loc[i,'payment_method']=ch([O.payment_method[i].lower(),O.payment_method[i].upper(),' '+O.payment_method[i]+' '])
for i in pick(O.order_status.notna(),O,18): O.loc[i,'order_status']=ch([O.order_status[i].lower(),O.order_status[i].upper(),O.order_status[i]+' '])
O.loc[pick(O.payment_method.notna(),O,9),'payment_method']=None
O.loc[pick(O.shipping_cost.notna(),O,8),'shipping_cost']=np.nan
O.loc[pick(O.delivery_days.notna(),O,7),'delivery_days']=pd.NA
O.loc[pick(O.return_reason.notna(),O,5),'return_reason']=None
for i in pick(O.index>=0,O,3): O.loc[i,'discount_applied']=float(ch([.5,.6,.7]))
for i in pick(O.shipping_cost.notna(),O,4): O.loc[i,'shipping_cost']=round(float(rng.uniform(90,220)),2)
for i in pick(P.index>=0,P,12):
    c=P.category[i]; P.loc[i,'category']=ch([c.lower(),c.upper(),' '+c,c+'  '])
P['supplier_id']=P.supplier_id.astype('Int64')
P.loc[pick(P.supplier_id!=BAD,P,3),'supplier_id']=pd.NA
P.loc[pick((P.stock_quantity>0)&(P.stock_quantity<1000),P,4),'stock_quantity']=pd.NA
for i in pick(C.index>=0,C,18):
    alt={'United States':['USA','U.S.','united states'],'United Kingdom':['UK','united kingdom'],'South Africa':['south africa','RSA'],'Canada':['CANADA','canada '],'Australia':['australia','AUS']}[C.country[i]]
    C.loc[i,'country']=ch(alt)
C.loc[pick(C.index>=0,C,11),'state']=None
C.loc[pick(C.index>=0,C,16),'age_group']=None

dups=O.loc[rng.choice(O.index,12,replace=False)]
O=pd.concat([O,dups]).sort_values('order_id',kind='stable').reset_index(drop=True)
O[['order_id','customer_id','product_id','order_date','quantity_ordered','unit_price','discount_applied','shipping_cost','order_status','payment_method','delivery_days','sales_channel','warehouse_region','shipping_method','promised_days','ship_date','delivery_date','is_returned','return_date','return_reason','customer_rating']].to_csv(RAW/'orders.csv',index=False)
P[['product_id','product_name','category','subcategory','unit_cost','list_price','supplier_id','launch_date','stock_quantity','reorder_point']].to_csv(RAW/'products.csv',index=False)
C.to_csv(RAW/'customers.csv',index=False)
print('orphans',orphan_p,orphan_c)
