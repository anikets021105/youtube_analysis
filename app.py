import pandas as pd
import streamlit as st
import plotly.express as px

st.set_page_config(page_title="E-commerce Analytics Dashboard", layout="wide")

# Demo-only credentials (replace in production)
VALID_USERNAME = "admin"
VALID_PASSWORD = "admin123"

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if not st.session_state.authenticated:
    st.title("Login")
    st.caption("Enter credentials to access the dashboard.")
    with st.form("login_form"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        login_clicked = st.form_submit_button("Login")
    if login_clicked:
        if username == VALID_USERNAME and password == VALID_PASSWORD:
            st.session_state.authenticated = True
            st.rerun()
        else:
            st.error("Invalid username or password.")
    st.stop()

st.title("E-commerce Analytics Dashboard")
st.caption("Source: S3 -> Glue -> Athena -> Streamlit")


def load_csv(uploaded_file, default_path):
    if uploaded_file is not None:
        return pd.read_csv(uploaded_file)
    return pd.read_csv(default_path)


with st.sidebar:
    if st.button("Logout"):
        st.session_state.authenticated = False
        st.rerun()
    st.markdown("---")
    st.header("Inputs")
    st.write("Upload CSVs (optional). If not uploaded, local files are used.")
    top_file = st.file_uploader("Top Selling CSV", type="csv")
    view_file = st.file_uploader("Most Viewed CSV", type="csv")
    evt_file = st.file_uploader("Event Counts CSV", type="csv")
    trend_file = st.file_uploader("Trend CSV", type="csv")
    top_n = st.slider("Top N Products", min_value=3, max_value=20, value=10)

top = load_csv(top_file, r"C:\Users\PANDURANG\Downloads\top.csv")
view = load_csv(view_file, r"C:\Users\PANDURANG\Downloads\most_viewed.csv")
evt = load_csv(evt_file, r"C:\Users\PANDURANG\Downloads\event_counts.csv")
trend = load_csv(trend_file, r"C:\Users\PANDURANG\Downloads\daily_trend.csv")

top = top.sort_values("purchases", ascending=False).head(top_n).copy()
view = view.sort_values("views", ascending=False).head(top_n).copy()

trend_date_col = trend.columns[0]
trend[trend_date_col] = pd.to_datetime(trend[trend_date_col], errors="coerce")
trend = trend.dropna(subset=[trend_date_col]).copy()

min_date = trend[trend_date_col].dt.date.min()
max_date = trend[trend_date_col].dt.date.max()
if pd.notna(min_date) and pd.notna(max_date):
    start_date, end_date = st.sidebar.date_input(
        "Trend Date Range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
    )
    if isinstance(start_date, tuple):
        start_date, end_date = start_date
    trend = trend[
        (trend[trend_date_col].dt.date >= start_date)
        & (trend[trend_date_col].dt.date <= end_date)
    ]

total_events = int(evt["total_events"].sum())
total_purchases = int(top["purchases"].sum())
total_views = int(view["views"].sum())
overall_conversion = (total_purchases / total_views * 100) if total_views > 0 else 0

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Events", total_events)
c2.metric("Total Purchases", total_purchases)
c3.metric("Total Views", total_views)
c4.metric("Overall Conversion", f"{overall_conversion:.2f}%")

col_a, col_b = st.columns(2)
with col_a:
    st.plotly_chart(
        px.bar(top, x="product_id", y="purchases", title="Top Selling Products"),
        use_container_width=True,
    )
with col_b:
    st.plotly_chart(
        px.bar(view, x="product_id", y="views", title="Most Viewed Products"),
        use_container_width=True,
    )

col_c, col_d = st.columns(2)
with col_c:
    st.plotly_chart(
        px.pie(evt, names="event_type", values="total_events", title="Event Distribution"),
        use_container_width=True,
    )
with col_d:
    st.plotly_chart(
        px.line(trend, x=trend_date_col, y="total_events", title="Trend"),
        use_container_width=True,
    )

event_map = {row["event_type"]: int(row["total_events"]) for _, row in evt.iterrows()}
funnel_data = pd.DataFrame(
    {
        "stage": ["product_search", "product_click", "add_to_cart", "purchase"],
        "count": [
            event_map.get("product_search", 0),
            event_map.get("product_click", 0),
            event_map.get("add_to_cart", 0),
            event_map.get("purchase", 0),
        ],
    }
)

conv = pd.merge(view, top, on="product_id", how="left").fillna(0)
conv["conversion_rate_pct"] = conv.apply(
    lambda x: (x["purchases"] / x["views"] * 100) if x["views"] > 0 else 0,
    axis=1,
)
conv = conv.sort_values("conversion_rate_pct", ascending=False)

col_e, col_f = st.columns(2)
with col_e:
    st.plotly_chart(
        px.funnel(funnel_data, x="count", y="stage", title="Conversion Funnel"),
        use_container_width=True,
    )
with col_f:
    st.plotly_chart(
        px.bar(
            conv,
            x="product_id",
            y="conversion_rate_pct",
            title="Product Conversion Rate (%)",
        ),
        use_container_width=True,
    )
