import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="YouTube Growth Intelligence", layout="wide", page_icon="📊")

st.markdown("""
    <style>
    [data-testid="stMetricValue"] {
        font-size: 30px;
        color: #1565C0;
        font-weight: 700;
    }
    [data-testid="stMetricLabel"] {
        font-size: 15px;
        color: #1A1A1A;
        font-weight: 600;
    }
    [data-testid="stSidebar"] {
        background-color: #1A1A2E;
    }
    [data-testid="stSidebar"] * {
        color: #FFFFFF !important;
    }
    div[data-baseweb="radio"] label {
        color: #FFFFFF !important;
    }
    </style>
""", unsafe_allow_html=True)

df_channels = pd.read_csv("data/processed/channels_processed.csv")
df_videos = pd.read_csv("data/processed/videos_processed.csv")

# ---- Sidebar ----
st.sidebar.markdown("## 🎛️ Controls")
channel_options = ["All Channels"] + sorted(df_channels["channel_name"].unique().tolist())
selected_channel = st.sidebar.radio("Select Channel", channel_options)

st.sidebar.markdown("---")
st.sidebar.markdown("**About**")
st.sidebar.markdown("Automated growth intelligence pipeline built with the YouTube Data API, Pandas, and Streamlit.")

# ---- Filter data ----
if selected_channel == "All Channels":
    filtered_channels = df_channels
    filtered_videos = df_videos
else:
    filtered_channels = df_channels[df_channels["channel_name"] == selected_channel]
    filtered_videos = df_videos[df_videos["channel_name"] == selected_channel]

# ---- Header ----
st.title("📊 YouTube Growth Intelligence Dashboard")
st.markdown(f"<p style='color:#1A1A1A; font-size:18px; font-weight:500;'>Showing data for: <b>{selected_channel}</b></p>", unsafe_allow_html=True)

# ---- KPI Cards ----
total_subs = filtered_channels["subscriber_count"].sum()
total_views = filtered_channels["view_count"].sum()
total_videos = filtered_channels["video_count"].sum()
pct_overperformed = (filtered_videos["performance_flag"] == "Overperformed").mean() * 100

col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Subscribers", f"{total_subs:,}")
col2.metric("Total Views", f"{total_views:,}")
col3.metric("Total Videos", f"{total_videos:,}")
col4.metric("% Overperformed Videos", f"{pct_overperformed:.1f}%")

st.markdown("<br>", unsafe_allow_html=True)

# ---- Charts side by side ----
AXIS_FONT = dict(size=12, color="#2C2C2C")
TITLE_FONT = dict(size=15, color="#1A1A1A")

chart_col1, chart_col2 = st.columns(2)

with chart_col1:
    st.subheader("📈 Growth Trend")
    monthly_views = filtered_videos.groupby("upload_month")["view_count"].sum().reset_index()
    monthly_views["upload_month"] = monthly_views["upload_month"].astype(str)

    fig_trend = px.line(monthly_views, x="upload_month", y="view_count", markers=True)
    fig_trend.update_traces(line_color="#1565C0", marker=dict(color="#1565C0", size=5))
    fig_trend.update_layout(
    xaxis_title="Month", yaxis_title="Total Views",
    plot_bgcolor="#FFFFFF", paper_bgcolor="#FFFFFF",
    font=dict(color="#2C2C2C"),
    xaxis=dict(title_font=AXIS_FONT, tickfont=AXIS_FONT),
    yaxis=dict(title_font=AXIS_FONT, tickfont=AXIS_FONT),
    height=380, margin=dict(t=20, b=20)
    )
    st.plotly_chart(fig_trend, use_container_width=True)

with chart_col2:
    st.subheader("🎬 Performance by Length")
    length_perf = filtered_videos.groupby("length_bucket")["performance_ratio"].mean().reset_index()
    length_perf = length_perf.sort_values("performance_ratio", ascending=False)

    fig_length = px.bar(
        length_perf, x="length_bucket", y="performance_ratio",
        color="performance_ratio", color_continuous_scale=["#BBDEFB", "#1565C0"]
    )
    fig_length.update_layout(
    xaxis_title="Length Bucket", yaxis_title="Avg Performance Ratio",
    plot_bgcolor="#FFFFFF", paper_bgcolor="#FFFFFF",
    font=dict(color="#2C2C2C"),
    xaxis=dict(title_font=AXIS_FONT, tickfont=AXIS_FONT),
    yaxis=dict(title_font=AXIS_FONT, tickfont=AXIS_FONT),
    coloraxis_colorbar=dict(
        title=dict(text="Ratio", font=dict(size=12, color="#2C2C2C")),
        tickfont=dict(size=11, color="#2C2C2C")
    ),
    height=380, margin=dict(t=20, b=20)
)
    st.plotly_chart(fig_length, use_container_width=True)

st.markdown("<br>", unsafe_allow_html=True)

# ---- Compact tables ----
table_col1, table_col2 = st.columns([1, 1])

with table_col1:
    st.subheader("Channel Summary")
    st.dataframe(filtered_channels, use_container_width=True, height=200)

with table_col2:
    st.subheader("🏆 Top 5 Performing Videos")
    top5 = filtered_videos.sort_values("performance_ratio", ascending=False)[
        ["title", "channel_name", "view_count", "performance_ratio"]
    ].head(5)
    st.dataframe(top5, use_container_width=True, height=200)

# ---- Full video data, collapsed ----
with st.expander("📋 View All Video Data"):
    st.dataframe(filtered_videos, use_container_width=True)