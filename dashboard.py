import streamlit as st
import pandas as pd
import plotly.express as px

CATEGORY_MAP = {
    1: "Film & Animation",
    2: "Autos & Vehicles",
    10: "Music",
    15: "Pets & Animals",
    17: "Sports",
    18: "Short Movies",
    19: "Travel & Events",
    20: "Gaming",
    21: "Videoblogging",
    22: "People & Blogs",
    23: "Comedy",
    24: "Entertainment",
    25: "News & Politics",
    26: "Howto & Style",
    27: "Education",
    28: "Science & Technology",
    29: "Nonprofits & Activism",
    30: "Movies",
    31: "Anime/Animation",
    32: "Action/Adventure",
    33: "Classics",
    34: "Comedy",
    35: "Documentary",
    36: "Drama",
    37: "Family",
    38: "Foreign",
    39: "Horror",
    40: "Sci-Fi/Fantasy",
    41: "Thriller",
    42: "Shorts",
    43: "Shows",
    44: "Trailers",
}

REQUIRED_COLUMNS = [
    "title",
    "channel_title",
    "category_id",
    "views",
    "likes",
    "comment_total",
    "publish_date",
]

DATA_DICTIONARY = [
    ("video_id", "Unique video identifier.", "String"),
    ("title", "Video title.", "String"),
    ("channel_title", "Channel name.", "String"),
    ("category_id", "YouTube numeric category.", "Integer"),
    ("views", "Total views for the video.", "Integer"),
    ("likes", "Total likes for the video.", "Integer"),
    ("comment_total", "Total comments for the video.", "Integer"),
    ("publish_date", "Video publish timestamp/date.", "Datetime"),
    ("engagement_rate", "Interaction ratio metric from preprocessing.", "Float"),
    ("publish_day_name", "Weekday extracted from publish_date.", "String"),
]


@st.cache_data
def load_data():
    return pd.read_csv(
        "cleaned_data/final_youtube_analytics_dataset.csv",
        parse_dates=["date", "publish_date"],
        engine="python",
        encoding="utf-8",
        on_bad_lines="skip",
    )


def format_compact(value: float) -> str:
    if pd.isna(value):
        return "0"
    abs_val = abs(value)
    if abs_val >= 1_000_000_000:
        return f"{value/1_000_000_000:.1f}B"
    if abs_val >= 1_000_000:
        return f"{value/1_000_000:.1f}M"
    if abs_val >= 1_000:
        return f"{value/1_000:.1f}K"
    return f"{value:.0f}"


def validate_uploaded_df(df: pd.DataFrame):
    missing = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    return missing


def apply_theme():
    st.markdown(
        """
        <style>
        .app-navbar {
            background: linear-gradient(90deg, #f9fafb 0%, #eef2ff 100%);
            border: 1px solid #dbe3f0;
            border-radius: 12px;
            padding: 0.55rem 0.9rem;
            margin-bottom: 0.8rem;
        }
        .brand-wrap {
            display: flex;
            align-items: center;
            gap: 0.6rem;
        }
        .brand-logo {
            width: 28px;
            height: 28px;
            border-radius: 8px;
            background: #ef4444;
            color: #ffffff;
            font-weight: 700;
            font-size: 0.72rem;
            display: inline-flex;
            align-items: center;
            justify-content: center;
            letter-spacing: 0.02rem;
        }
        .brand-title {
            font-size: 1.02rem;
            font-weight: 700;
            color: #111827;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_navbar():
    st.markdown('<div class="app-navbar">', unsafe_allow_html=True)
    left, right = st.columns([3, 7])
    with left:
        st.markdown(
            """
            <div class="brand-wrap">
                <span class="brand-logo">YT</span>
                <span class="brand-title">YouTube Analytics Studio</span>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with right:
        b1, b2, b3, b4 = st.columns(4)
        if b1.button("Dashboard", use_container_width=True):
            st.session_state.page = "Dashboard"
        if b2.button("Get Data", use_container_width=True):
            st.session_state.page = "Get Data"
        if b3.button("Data Dictionary", use_container_width=True):
            st.session_state.page = "Data Dictionary"
        if b4.button("Troubleshooting", use_container_width=True):
            st.session_state.page = "Troubleshooting"
    st.markdown("</div>", unsafe_allow_html=True)


def get_active_df():
    if "uploaded_df" in st.session_state:
        return st.session_state.uploaded_df.copy(), "Custom uploaded CSV"
    return load_data().copy(), "Project default dataset"


def render_get_data_page():
    st.header("How To Get Data")
    st.write("Use one of the two methods below to provide data for visualization.")

    st.subheader("Method 1: Use project dataset")
    st.code(
        "cleaned_data/final_youtube_analytics_dataset.csv",
        language="text",
    )
    st.write("This file is already wired into the app.")

    st.subheader("Method 2: Upload your own CSV")
    st.write("Your file must contain the required columns.")
    st.code(", ".join(REQUIRED_COLUMNS), language="text")

    uploaded = st.file_uploader("Upload CSV file", type=["csv"])
    if uploaded is not None:
        up_df = pd.read_csv(uploaded, encoding="utf-8", engine="python", on_bad_lines="skip")
        missing_cols = validate_uploaded_df(up_df)
        if missing_cols:
            st.error(f"Missing required columns: {', '.join(missing_cols)}")
        else:
            up_df["publish_date"] = pd.to_datetime(up_df["publish_date"], errors="coerce")
            up_df = up_df.dropna(subset=["publish_date"])
            st.session_state.uploaded_df = up_df
            st.success("Uploaded dataset is valid and now active for Dashboard.")
            st.dataframe(up_df.head(10), use_container_width=True, hide_index=True)

    if st.button("Reset to project default dataset"):
        st.session_state.pop("uploaded_df", None)
        st.success("Reset complete. Dashboard will use the default dataset.")

    st.subheader("Reproducible run commands")
    st.code(
        "python -m pip install -r requirements.txt\npython -m streamlit run dashboard.py",
        language="bash",
    )


def render_data_dictionary_page():
    st.header("Data Dictionary")
    dd_df = pd.DataFrame(DATA_DICTIONARY, columns=["column", "definition", "type"])
    st.dataframe(dd_df, use_container_width=True, hide_index=True)

    st.subheader("Minimum schema for custom uploads")
    schema_df = pd.DataFrame({"required_column": REQUIRED_COLUMNS})
    st.dataframe(schema_df, use_container_width=True, hide_index=True)


def render_troubleshooting_page():
    st.header("Troubleshooting")
    with st.expander("streamlit command not found", expanded=True):
        st.code(
            "python -m pip install -r requirements.txt\npython -m streamlit run dashboard.py",
            language="bash",
        )
    with st.expander("No videos match selected filters"):
        st.write("Expand date range, choose more categories/channels, or lower minimum views.")
    with st.expander("CSV upload errors"):
        st.write("Ensure required columns exist and `publish_date` is parseable as a date.")
    with st.expander("Charts look empty"):
        st.write("Check if selected filters produce any rows and confirm numeric fields are valid.")


def render_dashboard_page(df: pd.DataFrame, source_label: str):
    st.header("Dashboard")
    st.caption(f"Data source: {source_label}")

    df["publish_date"] = pd.to_datetime(df["publish_date"], errors="coerce")
    df = df.dropna(subset=["publish_date"]).copy()
    if df.empty:
        st.warning("Dataset has no valid publish_date rows. Upload a valid dataset in Get Data page.")
        return

    df["category_label"] = df["category_id"].map(CATEGORY_MAP).fillna(df["category_id"].astype(str))

    st.sidebar.header("Filters")
    categories = sorted(df["category_id"].dropna().unique())
    selected_categories = st.sidebar.multiselect("Category ID", categories, default=categories)
    channels = sorted(df["channel_title"].dropna().unique())
    selected_channels = st.sidebar.multiselect("Channel", channels, default=channels)

    min_date = df["publish_date"].min().date()
    max_date = df["publish_date"].max().date()
    start_date, end_date = st.sidebar.date_input(
        "Publish date range",
        (min_date, max_date),
        min_value=min_date,
        max_value=max_date,
    )

    min_views = int(df["views"].min())
    max_views = int(df["views"].max())
    selected_min_views = st.sidebar.slider("Minimum Views", min_views, max_views, min_views)
    top_n = st.sidebar.slider("Top N Videos", min_value=5, max_value=50, value=10, step=5)
    sort_by = st.sidebar.selectbox("Top Videos Sort By", ["views", "likes", "comment_total"])

    mask = df["category_id"].isin(selected_categories)
    mask &= df["channel_title"].isin(selected_channels)
    mask &= df["publish_date"] >= pd.to_datetime(start_date)
    mask &= df["publish_date"] <= pd.to_datetime(end_date)
    mask &= df["views"] >= selected_min_views
    filtered = df[mask].copy()

    st.write(f"Showing **{len(filtered)}** videos")
    if filtered.empty:
        st.warning("No videos match the selected filters. Try broader selections.")
        return

    st.subheader("Data Quality Snapshot")
    dq1, dq2, dq3, dq4 = st.columns(4)
    dq1.metric("Rows (Filtered)", format_compact(len(filtered)))
    dq2.metric("Columns", format_compact(filtered.shape[1]))
    dq3.metric("Duplicate Rows", format_compact(int(filtered.duplicated().sum())))
    dq4.metric("Date Range", f"{filtered['publish_date'].min().date()} to {filtered['publish_date'].max().date()}")

    key_missing = (
        filtered[["title", "channel_title", "category_id", "views", "likes", "comment_total", "publish_date"]]
        .isna()
        .sum()
        .reset_index()
    )
    key_missing.columns = ["column", "missing_count"]
    with st.expander("Missing values in key columns"):
        st.dataframe(key_missing.sort_values("missing_count", ascending=False), use_container_width=True, hide_index=True)

    total_videos = len(filtered)
    total_views = filtered["views"].sum()
    avg_likes = filtered["likes"].mean()
    avg_comments = filtered["comment_total"].mean()

    kpi1, kpi2, kpi3, kpi4 = st.columns(4)
    kpi1.metric("Total Videos", format_compact(total_videos))
    kpi2.metric("Total Views", format_compact(total_views))
    kpi3.metric("Avg Likes", format_compact(avg_likes))
    kpi4.metric("Avg Comments", format_compact(avg_comments))

    st.subheader("Quick Insights")
    top_category = filtered.groupby("category_label")["views"].sum().idxmax()
    top_channel = filtered.groupby("channel_title")["views"].sum().idxmax()
    median_engagement = (
        filtered["engagement_rate"].median()
        if "engagement_rate" in filtered.columns and filtered["engagement_rate"].notna().any()
        else None
    )
    weekday_views = (
        filtered.assign(publish_day_name=filtered["publish_date"].dt.day_name())
        .groupby("publish_day_name")["views"]
        .sum()
        .sort_values(ascending=False)
    )
    best_weekday = weekday_views.index[0]

    i1, i2, i3, i4 = st.columns(4)
    i1.metric("Top Category", top_category)
    i2.metric("Top Channel", top_channel)
    i3.metric("Median Engagement", f"{median_engagement:.2f}%" if median_engagement is not None else "N/A")
    i4.metric("Best Publish Day", best_weekday)

    csv_data = filtered.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="Download Filtered Data (CSV)",
        data=csv_data,
        file_name="filtered_youtube_analytics.csv",
        mime="text/csv",
    )

    st.subheader("Top Videos")
    top_videos = (
        filtered.nlargest(top_n, sort_by)[
            ["title", "channel_title", "category_label", "views", "likes", "comment_total", "publish_date"]
        ]
        .copy()
    )
    top_videos["publish_date"] = top_videos["publish_date"].dt.date
    top_videos.rename(
        columns={"category_label": "category", "comment_total": "comments", "publish_date": "published_on"},
        inplace=True,
    )
    st.dataframe(
        top_videos.style.format({"views": "{:,.0f}", "likes": "{:,.0f}", "comments": "{:,.0f}"}),
        use_container_width=True,
        hide_index=True,
    )

    st.subheader("Views by Category")
    views_by_cat = filtered.groupby("category_label")["views"].sum().reset_index().sort_values("views", ascending=False)
    fig1 = px.bar(views_by_cat, x="category_label", y="views", labels={"category_label": "Category", "views": "Total views"})
    fig1.update_layout(xaxis_title="Category", yaxis_title="Total Views")
    fig1.update_yaxes(tickformat=",")
    st.plotly_chart(fig1, use_container_width=True)

    st.subheader("Views vs Likes")
    use_log_scale = st.checkbox("Use log scale for scatter axes", value=False)
    fig2 = px.scatter(
        filtered,
        x="views",
        y="likes",
        color="category_label",
        hover_data=["title", "channel_title"],
        labels={"category_label": "Category"},
        height=600,
        log_x=use_log_scale,
        log_y=use_log_scale,
    )
    fig2.update_layout(xaxis_title="Views", yaxis_title="Likes")
    fig2.update_xaxes(tickformat=",")
    fig2.update_yaxes(tickformat=",")
    st.plotly_chart(fig2, use_container_width=True)

    st.subheader("Time Series: Total Views")
    trend_grain = st.radio("Trend Granularity", options=["Daily", "Monthly"], horizontal=True)
    if trend_grain == "Monthly":
        ts = (
            filtered.assign(period=filtered["publish_date"].dt.to_period("M").dt.to_timestamp())
            .groupby("period")["views"]
            .sum()
            .reset_index()
            .sort_values("period")
        )
        fig3 = px.line(ts, x="period", y="views", labels={"period": "Month", "views": "Views"})
    else:
        ts = filtered.groupby("publish_date")["views"].sum().reset_index().sort_values("publish_date")
        fig3 = px.line(ts, x="publish_date", y="views", labels={"publish_date": "Date", "views": "Views"})
    fig3.update_layout(yaxis_title="Views")
    fig3.update_yaxes(tickformat=",")
    st.plotly_chart(fig3, use_container_width=True)


def main():
    st.set_page_config(page_title="YouTube Analytics Studio", layout="wide")
    apply_theme()

    if "page" not in st.session_state:
        st.session_state.page = "Dashboard"

    render_navbar()
    active_df, source_label = get_active_df()

    if st.session_state.page == "Dashboard":
        render_dashboard_page(active_df, source_label)
    elif st.session_state.page == "Get Data":
        render_get_data_page()
    elif st.session_state.page == "Data Dictionary":
        render_data_dictionary_page()
    elif st.session_state.page == "Troubleshooting":
        render_troubleshooting_page()


if __name__ == "__main__":
    main()
