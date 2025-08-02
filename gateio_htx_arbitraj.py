
import streamlit as st
import requests

st.set_page_config(page_title="Gate.io & Huobi Kripto Arbitraj", layout="centered")

st.title("📈 Gate.io & Huobi Fiyat Farkı Takibi")
st.markdown("Anlık fiyat farklarını karşılaştırır (%15 üzeri farkları listeler).")

def get_gateio_data():
    url = "https://api.gate.io/api2/1/tickers"
    try:
        response = requests.get(url, timeout=10)
        data = response.json()
        return {k.upper(): float(v["last"]) for k, v in data.items()}
    except Exception as e:
        st.error(f"Gate.io verisi alınamadı: {e}")
        return {}

def get_huobi_data():
    url = "https://api.huobi.pro/v1/tickers"
    try:
        response = requests.get(url, timeout=10)
        data = response.json()["data"]
        return {item["symbol"].upper(): float(item["close"]) for item in data}
    except Exception as e:
        st.error(f"Huobi verisi alınamadı: {e}")
        return {}

def normalize_symbol(symbol):
    symbol = symbol.upper()
    return symbol.replace("_", "").replace("-", "").replace("/", "")

gate_data = get_gateio_data()
huobi_data = get_huobi_data()

common_symbols = set(normalize_symbol(k) for k in gate_data.keys()) & set(huobi_data.keys())

arbitraj_list = []

for gate_symbol in gate_data:
    norm_symbol = normalize_symbol(gate_symbol)
    if norm_symbol in huobi_data:
        price_gate = gate_data[gate_symbol]
        price_huobi = huobi_data[norm_symbol]
        if price_gate == 0 or price_huobi == 0:
            continue
        fark_yuzde = abs(price_gate - price_huobi) / min(price_gate, price_huobi) * 100
        if fark_yuzde >= 15:
            arbitraj_list.append((norm_symbol, price_gate, price_huobi, round(fark_yuzde, 2)))

if arbitraj_list:
    st.success(f"{len(arbitraj_list)} adet %15 üzeri fark bulundu:")
    st.table([
        {"Coin": x[0], "Gate.io": x[1], "Huobi": x[2], "Fark (%)": x[3]}
        for x in sorted(arbitraj_list, key=lambda x: x[3], reverse=True)
    ])
else:
    st.warning("Şu anda %15'in üzerinde fark yok.")
