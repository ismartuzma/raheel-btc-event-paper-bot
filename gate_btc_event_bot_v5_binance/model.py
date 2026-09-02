import numpy as np, pandas as pd
from dataclasses import dataclass

@dataclass
class Signal:
    side:str
    p_up:float
    confidence:float
    score:float
    regime:str
    reasons:list
    metrics:dict

def ema(s,n): return s.ewm(span=n,adjust=False).mean()
def rsi(s,n):
    d=s.diff(); up=d.clip(lower=0); dn=-d.clip(upper=0)
    au=up.ewm(alpha=1/n,adjust=False).mean(); ad=dn.ewm(alpha=1/n,adjust=False).mean()
    return (100-100/(1+au/ad.replace(0,np.nan))).fillna(50)
def atr(d,n=14):
    p=d.close.shift(1)
    tr=pd.concat([d.high-d.low,(d.high-p).abs(),(d.low-p).abs()],axis=1).max(axis=1)
    return tr.ewm(alpha=1/n,adjust=False).mean()
def prep(d):
    x=d.copy()
    x['e8']=ema(x.close,8); x['e21']=ema(x.close,21); x['e50']=ema(x.close,50)
    x['r7']=rsi(x.close,7); x['r14']=rsi(x.close,14); x['atr']=atr(x)
    x['atrp']=x.atr/x.close*100; x['roc5']=x.close.pct_change(5)
    x['vma']=x.volume.rolling(20).mean(); x['vr']=x.volume/x.vma.replace(0,np.nan)
    macd=ema(x.close,12)-ema(x.close,26); x['macd']=macd; x['ms']=ema(macd,9)
    x['pressure']=((x.close-x.open)/(x.high-x.low).replace(0,np.nan)).fillna(0)
    return x.dropna().reset_index(drop=True)

def predict(d1,d5,reference,seconds,imbalance):
    a=prep(d1); b=prep(d5)
    if len(a)<60 or len(b)<40: raise ValueError('Not enough Binance candle history')
    q=a.iloc[-1]; q5=b.iloc[-1]
    s=0.; why=[]
    if q.e8>q.e21>q.e50: s+=1; why.append('1m EMA stack ↑')
    elif q.e8<q.e21<q.e50: s-=1; why.append('1m EMA stack ↓')
    elif q.e8>q.e21: s+=.35; why.append('1m trend ↑')
    elif q.e8<q.e21: s-=.35; why.append('1m trend ↓')
    if q5.e8>q5.e21: s+=.7; why.append('5m trend ↑')
    else: s-=.7; why.append('5m trend ↓')
    if 55<q.r14<72: s+=.45; why.append('RSI supportive ↑')
    elif 28<q.r14<45: s-=.45; why.append('RSI supportive ↓')
    elif q.r14>=72: s-=.2; why.append('RSI overheated')
    elif q.r14<=28: s+=.2; why.append('RSI oversold')
    if q.macd>q.ms and q.roc5>0: s+=.65; why.append('momentum ↑')
    elif q.macd<q.ms and q.roc5<0: s-=.65; why.append('momentum ↓')
    s+=max(-.35,min(.35,float(q.pressure)))
    if q.vr>1.25:
        s += .25 if q.pressure>0 else -.25; why.append('volume confirmation')
    s += max(-.45,min(.45,imbalance*1.2))
    if imbalance>.2: why.append('bid pressure')
    elif imbalance<-.2: why.append('ask pressure')
    price=float(q.close); dist=(price/reference-1)*100
    if dist>.03: s+=.3; why.append('above reference')
    elif dist<-.03: s-=.3; why.append('below reference')
    vol=float(q.atrp); regime='LOW' if vol<.02 else ('HIGH' if vol>.18 else 'NORMAL')
    if regime=='LOW': s*=.8
    if regime=='HIGH': s*=.88
    if seconds<20: s*=.55; why.append('late-event haircut')
    elif seconds<40: s*=.8; why.append('time haircut')
    p=float(1/(1+np.exp(-s/2.2))); conf=abs(p-.5)*2
    side='SKIP' if seconds<15 or conf<.34 else ('UP' if p>.5 else 'DOWN')
    return Signal(side,p,conf,s,regime,why,{'price':price,'distance_pct':dist,'rsi14':float(q.r14),'rsi7':float(q.r7),'atr_pct':vol,'roc5_pct':float(q.roc5*100),'volume_ratio':float(q.vr),'book_imbalance':imbalance})
