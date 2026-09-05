import streamlit as st, pandas as pd
from datetime import datetime
from dateutil.parser import isoparse
from binance_data import candles,ticker,order_book_imbalance
from model import predict
from settings import BINANCE_SYMBOL, TRADING_MODE

st.set_page_config(page_title='BTC Event V5',page_icon='₿',layout='wide')
st.title('₿ BTC 5-Min Event Bot — V5')
st.caption('Binance BTCUSDT market data • Gate Event paper target • $50 bankroll • $5 fixed stake')

if 'trades' not in st.session_state: st.session_state.trades=[]
if 'bankroll' not in st.session_state: st.session_state.bankroll=50.
if 'pnl' not in st.session_state: st.session_state.pnl=0.
if 'losses' not in st.session_state: st.session_state.losses=0

with st.sidebar:
    st.header('Gate Event')
    ref=st.number_input('Gate reference / target',min_value=1.,value=77792.01,step=.01)
    expiry=st.text_input('Event expiry ISO',datetime.now().astimezone().replace(second=0,microsecond=0).isoformat())
    quote=st.number_input('Profit per $1 if WIN',min_value=.001,value=.98,step=.01)
    edge_req=st.slider('Minimum EV edge',0.,.30,.05,.01)
    st.divider()
    st.metric('Bankroll',f"${st.session_state.bankroll:.2f}")
    st.metric('P&L',f"${st.session_state.pnl:+.2f}")
    st.metric('Loss streak',str(st.session_state.losses))

try:
    d1=candles(interval='1m',limit=250)
    d5=candles(interval='5m',limit=120)
    px=ticker()
    imb=order_book_imbalance()
    end=isoparse(expiry); secs=(end-datetime.now(end.tzinfo)).total_seconds()
    sig=predict(d1,d5,ref,secs,imb)
except Exception as e:
    st.error(f'Binance data error: {e}'); st.stop()

p=sig.p_up if sig.side=='UP' else 1-sig.p_up
ev=p*quote-(1-p)
break_even=1/(1+quote)
edge=p-break_even
allowed=st.session_state.bankroll>=5 and st.session_state.pnl>-15 and st.session_state.losses<3
trade=allowed and sig.side!='SKIP' and edge>=edge_req

c=st.columns(7)
for x,l,v in zip(c,['Binance BTC','Gate Ref','Time','Model','P(UP)','Confidence','EV/$'],
 [f'${px:,.2f}',f'${ref:,.2f}',f'{max(0,secs):.0f}s',sig.side,f'{sig.p_up:.1%}',f'{sig.confidence:.0%}',f'${ev:+.3f}']):
    x.metric(l,v)

m=st.columns(5)
for x,l,v in zip(m,['RSI14','RSI7','ATR','ROC5','Book'],
 [f"{sig.metrics['rsi14']:.1f}",f"{sig.metrics['rsi7']:.1f}",f"{sig.metrics['atr_pct']:.3f}%",f"{sig.metrics['roc5_pct']:+.3f}%",f"{imb:+.2f}"]): x.metric(l,v)

st.subheader('Decision engine')
st.write(' • '.join(sig.reasons))
st.write(f'Chosen-side probability: **{p:.1%}** | Break-even: **{break_even:.1%}** | Edge: **{edge:+.1%}**')
if trade: st.success('TRADE — PAPER ONLY — fixed $5')
elif not allowed: st.error('RISK STOP — bankroll/daily loss/loss streak limit reached.')
else: st.warning('SKIP — payout-adjusted edge is below the required threshold.')

if st.button('Record PAPER $5',disabled=not trade):
    st.session_state.trades.append({'time':datetime.now().astimezone().isoformat(),'side':sig.side,'entry':px,'reference':ref,'p':p,'quote':quote,'stake':5.,'result':'OPEN','pnl':0.})
    st.rerun()

st.subheader('Daily projection')
n=st.number_input('Planned trades/day',1,50,10)
rows=[]
for wr in [50,55,60,65,70,75]:
    wins=n*wr/100; losses=n-wins
    pnl=wins*5*quote-losses*5
    rows.append({'Win rate':f'{wr}%','Wins':round(wins,1),'Losses':round(losses,1),'P&L':round(pnl,2),'End bankroll':round(50+pnl,2)})
st.dataframe(pd.DataFrame(rows),use_container_width=True,hide_index=True)

st.subheader('Binance BTCUSDT chart')
st.line_chart(d1.set_index(pd.to_datetime(d1.timestamp,unit='s'))[['close']].tail(150))

if st.session_state.trades:
    st.subheader('Paper journal')
    t=pd.DataFrame(st.session_state.trades)
    st.dataframe(t,use_container_width=True,hide_index=True)
    st.download_button('Export CSV',t.to_csv(index=False),'btc_event_v5.csv','text/csv')

st.warning('Paper mode only. Model probability is not calibrated and no strategy guarantees a win.')
