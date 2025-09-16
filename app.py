
# app.py (generated)
import io, json
import numpy as np, pandas as pd, plotly.express as px, plotly.graph_objects as go, streamlit as st

st.set_page_config(page_title="Fresh Juice Connection – SCM Dashboard", page_icon="🍹", layout="wide", initial_sidebar_state="expanded")
DEFAULT_CONFIG = json.load(open("schema_config.json","r")) if os.path.exists("schema_config.json") else {}

def _to_csv_download(df: pd.DataFrame, fname: str):
    buff = io.StringIO(); df.to_csv(buff, index=False)
    st.download_button("Download CSV", buff.getvalue(), file_name=fname, mime="text/csv")

def _kpi(label, val):
    st.metric(label, f"{val:,.2f}" if isinstance(val,(int,float,np.floating)) else val)

def load_data():
    src = st.sidebar.radio("Source", ["Upload CSV/XLSX"], index=0)
    if src=="Upload CSV/XLSX":
        f = st.sidebar.file_uploader("Upload CSV/XLSX", type=["csv","xlsx"])
        if not f: st.stop()
        if f.name.endswith(".csv"): df = pd.read_csv(f)
        else:
            xls = pd.ExcelFile(f)
            sh = st.sidebar.selectbox("Sheet", xls.sheet_names, index=xls.sheet_names.index(DEFAULT_CONFIG.get("sheet", xls.sheet_names[0])) if DEFAULT_CONFIG.get("sheet") in xls.sheet_names else 0)
            df = pd.read_excel(xls, sheet_name=sh)
        st.sidebar.caption(f"Loaded: {df.shape[0]:,} rows × {df.shape[1]} cols")
        with st.expander("Preview", False): st.dataframe(df.head(20))
        return df
    return pd.DataFrame()

def get(conf_key): 
    c = DEFAULT_CONFIG.get(conf_key)
    return c if c in df.columns else None

df = load_data()

tabs = st.tabs(["Finance & Revenue", "Sales KPIs", "Supply Chain KPIs", "Operations KPIs", "Purchasing KPIs", "Executive Summary"])

with tabs[0]:
    st.subheader("Finance & Revenue")
    rev, cogs, opex, rnd = get("revenue"), get("cogs"), get("opex"), get("round")
    if rev: df["Revenue_calc"]=df[rev]
    if cogs: df["COGS_calc"]=df[cogs]
    if rev and cogs:
        df["CM"]=df["Revenue_calc"]-df["COGS_calc"]
        df["CM_%"]=df["CM"]/df["Revenue_calc"]*100
    if opex and rev and cogs: df["NP"]=df["Revenue_calc"]-df["COGS_calc"]-df[opex]
    k1,k2,k3,k4=st.columns(4)
    with k1: _kpi("Revenue", df.get("Revenue_calc", pd.Series([np.nan])).sum())
    with k2: _kpi("Contribution Margin", df.get("CM", pd.Series([np.nan])).sum())
    with k3: _kpi("Net Profit", df.get("NP", pd.Series([np.nan])).sum() if "NP" in df.columns else "NA")
    with k4: _kpi("Avg CM %", df.get("CM_%", pd.Series([np.nan])).mean() if "CM_%" in df.columns else "NA")
    if rnd and "Revenue_calc" in df.columns:
        d= df.groupby(rnd, as_index=False)["Revenue_calc"].sum()
        st.plotly_chart(px.line(d, x=rnd, y="Revenue_calc", markers=True, title="Revenue by Round"), use_container_width=True)
        _to_csv_download(d,"revenue_by_round.csv")

with tabs[1]:
    st.subheader("Sales KPIs")
    rnd, sl, otif = get("round"), get("service_level"), get("otif")
    if sl:
        val = df[sl]; df["SL_%"]=val*100 if val.max()<=1.01 else val
        d = df.groupby(rnd, as_index=False)["SL_%"].mean() if rnd else df[["SL_%"]]
        st.plotly_chart(px.line(d, x=rnd if rnd else d.index, y="SL_%", markers=True, title="Service Level %"), use_container_width=True)
        _to_csv_download(d, "service_level.csv")
    if otif:
        val = df[otif]; df["OTIF_%"]=val*100 if val.max()<=1.01 else val
        d = df.groupby(rnd, as_index=False)["OTIF_%"].mean() if rnd else df[["OTIF_%"]]
        st.plotly_chart(px.line(d, x=rnd if rnd else d.index, y="OTIF_%", markers=True, title="OTIF %"), use_container_width=True)
        _to_csv_download(d, "otif.csv")

with tabs[2]:
    st.subheader("Supply Chain KPIs")
    rnd, dos = get("round"), (get("dos") or None)
    if not dos and get("inventory_qty_fg") and get("demand_actual"):
        den = df[get("demand_actual")]; den = den.replace(0, np.nan)
        df["DoS_calc"] = df[get("inventory_qty_fg")] / den * 7
        dos = "DoS_calc"
    if dos:
        d = df.groupby(rnd, as_index=False)[dos].mean() if rnd else df[[dos]]
        st.plotly_chart(px.line(d, x=rnd if rnd else d.index, y=dos, markers=True, title="Days of Supply"), use_container_width=True)
        _to_csv_download(d, "days_of_supply.csv")
    if get("lead_time") and get("freight_cost"):
        st.plotly_chart(px.scatter(df, x=get("lead_time"), y=get("freight_cost"), color=get("region"), title="Lead Time vs Logistics Cost"), use_container_width=True)

with tabs[3]:
    st.subheader("Operations KPIs")
    rnd, plan, act = get("round"), get("prod_plan"), get("prod_actual")
    if plan and act:
        df["PlanAdh_%"] = np.where(df[plan]>0, df[act]/df[plan]*100, np.nan)
        d = df.groupby(rnd, as_index=False)["PlanAdh_%"].mean() if rnd else df[["PlanAdh_%"]]
        st.plotly_chart(px.line(d, x=rnd if rnd else d.index, y="PlanAdh_%", markers=True, title="Production Plan Adherence %"), use_container_width=True)
        _to_csv_download(d, "plan_adherence.csv")

with tabs[4]:
    st.subheader("Purchasing KPIs")
    if get("price_actual") and get("price_standard") and get("supplier") and get("supplier") in df.columns:
        df["PPV"] = df[get("price_actual")] - df[get("price_standard")]
        d = df.groupby(get("supplier"), as_index=False)["PPV"].mean().sort_values("PPV", ascending=False)
        st.plotly_chart(px.bar(d, x=get("supplier"), y="PPV", title="Purchase Price Variance by Supplier"), use_container_width=True)
        _to_csv_download(d, "ppv_by_supplier.csv")
    if get("lead_time") and get("supplier"):
        st.plotly_chart(px.box(df, x=get("supplier"), y=get("lead_time"), title="Lead Time by Supplier"), use_container_width=True)

with tabs[5]:
    st.subheader("Executive Summary")
    rev_sum = df.get("Revenue_calc", pd.Series([np.nan])).sum()
    np_sum = df.get("NP", pd.Series([np.nan])).sum() if "NP" in df.columns else np.nan
    sl_mean = df.get("SL_%", pd.Series([np.nan])).mean() if "SL_%" in df.columns else np.nan
    oee_col = get("oee")
    oee_mean = (df[oee_col]*100 if oee_col and df[oee_col].max()<=1.01 else df[oee_col]).mean() if oee_col else np.nan
    k1,k2,k3,k4 = st.columns(4)
    with k1: _kpi("Revenue", rev_sum)
    with k2: _kpi("Net Profit", np_sum if not np.isnan(np_sum) else "NA")
    with k3: _kpi("Service Level %", sl_mean if not np.isnan(sl_mean) else "NA")
    with k4: _kpi("OEE %", oee_mean if not np.isnan(oee_mean) else "NA")
