# app.py
import streamlit as st
import yfinance as yf
import pandas as pd

# 캐싱을 사용해 매번 데이터를 새로 다운로드하지 않도록 함
@st.cache_data
def get_stock_data(ticker):
    """특정 종목의 1년치 주가 데이터를 가져옵니다."""
    try:
        data = yf.download(ticker, period="1y")['Adj Close']
        return data
    except Exception as e:
        return None

@st.cache_data
def get_nasdaq_data():
    """나스닥 100 지수의 1년치 주가 데이터를 가져옵니다."""
    return yf.download('^NDX', period="1y")['Adj Close']

def calculate_rs_score(stock_data, nasdaq_data):
    """RS 점수를 계산합니다."""
    if stock_data is None or len(stock_data) < 250:
        return None

    stock_return = (stock_data.iloc[-1] / stock_data.iloc[0]) - 1
    nasdaq_return = (nasdaq_data.iloc[-1] / nasdaq_data.iloc[0]) - 1

    if nasdaq_return == 0:
        return 0

    return (stock_return / nasdaq_return) * 100 # %로 표시하기 위해 100을 곱함

# Streamlit 앱 시작
st.title("나스닥 RS 리더 종목")
st.write("나스닥 지수 대비 상대강도(RS)가 높은 종목들을 보여줍니다.")

# 주도 섹터를 위한 옵션 선택 (예시 데이터)
# 실제로는 해당 섹터의 종목 리스트를 가져와야 합니다.
tickers_by_sector = {
    "전체": ['AAPL', 'MSFT', 'GOOGL', 'NVDA', 'AMZN', 'TSLA', 'META', 'GOOG'],
    "반도체": ['NVDA', 'AVGO', 'QCOM', 'AMD', 'INTC'],
    "AI": ['NVDA', 'GOOGL', 'MSFT', 'META']
}

sector = st.selectbox("섹터를 선택하세요:", list(tickers_by_sector.keys()))

if st.button("결과 확인"):
    with st.spinner("데이터를 불러오는 중... 잠시만 기다려주세요."):
        nasdaq_data = get_nasdaq_data()
        rs_leaders = []

        for ticker in tickers_by_sector[sector]:
            stock_data = get_stock_data(ticker)
            rs_score = calculate_rs_score(stock_data, nasdaq_data)

            if rs_score is not None:
                rs_leaders.append({
                    "종목 코드": ticker, 
                    "RS 점수": f"{rs_score:.2f}"
                })

        # DataFrame으로 변환 후 RS 점수 기준으로 정렬
        df = pd.DataFrame(rs_leaders).sort_values(by="RS 점수", ascending=False).reset_index(drop=True)
        st.success("데이터 로드 완료!")

        if not df.empty:
            st.header(f"{sector} 섹터 RS 리더 종목 TOP 10")
            st.table(df.head(10))
        else:
            st.warning("데이터를 불러오는 데 실패했습니다. 다시 시도해주세요.")