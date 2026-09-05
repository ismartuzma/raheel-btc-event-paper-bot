import requests, pandas as pd, time
from settings import BINANCE_SYMBOL

REST='https://api.binance.com'

def candles(symbol=BINANCE_SYMBOL, interval='1m', limit=250):
    r=requests.get(f'{REST}/api/v3/klines',params={'symbol':symbol,'interval':interval,'limit':limit},timeout=10)
    r.raise_for_status()
    rows=[]
    for x in r.json():
        rows.append({'timestamp':int(x[0]//1000),'open':float(x[1]),'high':float(x[2]),
                     'low':float(x[3]),'close':float(x[4]),'volume':float(x[5])})
    return pd.DataFrame(rows)

def ticker(symbol=BINANCE_SYMBOL):
    r=requests.get(f'{REST}/api/v3/ticker/price',params={'symbol':symbol},timeout=10)
    r.raise_for_status()
    return float(r.json()['price'])

def order_book_imbalance(symbol=BINANCE_SYMBOL,limit=20):
    r=requests.get(f'{REST}/api/v3/depth',params={'symbol':symbol,'limit':limit},timeout=10)
    r.raise_for_status(); d=r.json()
    bids=sum(float(x[1]) for x in d['bids'])
    asks=sum(float(x[1]) for x in d['asks'])
    return (bids-asks)/(bids+asks) if bids+asks else 0.0
