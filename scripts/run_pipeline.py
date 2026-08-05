"""This script is the production version of notebooks 01–03. It performs the
full pipeline: fetch channel + video data from the YouTube API, run the
analysis (performance ratios, length buckets, upload patterns), and save
results to CSV — with no manual notebook steps. This is what GitHub Actions
will run automatically every month. """


"""
YouTube Growth Intelligence - Scheduled Pipeline
Fetches channel + video data via YouTube Data API, runs growth/performance
analysis, and saves results to data/processed/ for the dashboard to read.
Designed to be run manually or on a schedule via GitHub Actions.
"""

import os
import pandas as pd
import isodate
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from dotenv import load_dotenv
from googleapiclient.discovery import build

# ---- Setup ----
load_dotenv()
API_KEY = os.getenv("YOUTUBE_API_KEY")
youtube = build("youtube", "v3", developerKey=API_KEY)

channel_ids = {
    "Luke Barousse": "UCLLw7jmFsvfIVaUFsLs8mlQ",
    "Ken Jee": "UCiT9RITQ9PW6BhXK0y2jaeg",
    "Alex The Analyst": "UC7cs8q-gJRlGwj4A8OmCmXg",
    "StatQuest": "UCtYLUTtgS3k1Fg4y5tAhLbw"
}


def fetch_channel_data():
    rows = []
    for name, cid in channel_ids.items():
        response = youtube.channels().list(part="snippet,statistics", id=cid).execute()
        info = response["items"][0]
        rows.append({
            "channel_name": name,
            "channel_id": cid,
            "created_date": info["snippet"]["publishedAt"],
            "subscriber_count": int(info["statistics"]["subscriberCount"]),
            "view_count": int(info["statistics"]["viewCount"]),
            "video_count": int(info["statistics"]["videoCount"])
        })
    return pd.DataFrame(rows)


def get_uploads_playlist_ids():
    playlist_ids = {}
    for name, cid in channel_ids.items():
        response = youtube.channels().list(part="contentDetails", id=cid).execute()
        playlist_ids[name] = response["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
    return playlist_ids


def get_all_video_ids(playlist_id):
    video_ids = []
    next_page_token = None
    while True:
        response = youtube.playlistItems().list(
            part="contentDetails", playlistId=playlist_id,
            maxResults=50, pageToken=next_page_token
        ).execute()
        video_ids.extend(item["contentDetails"]["videoId"] for item in response["items"])
        next_page_token = response.get("nextPageToken")
        if next_page_token is None:
            break
    return video_ids


def get_video_stats(video_ids):
    all_stats = []
    for i in range(0, len(video_ids), 50):
        batch = video_ids[i:i + 50]
        response = youtube.videos().list(
            part="snippet,statistics,contentDetails", id=",".join(batch)
        ).execute()
        for item in response["items"]:
            stats = item.get("statistics", {})
            all_stats.append({
                "video_id": item["id"],
                "title": item["snippet"]["title"],
                "published_at": item["snippet"]["publishedAt"],
                "view_count": int(stats.get("viewCount", 0)),
                "like_count": int(stats.get("likeCount", 0)),
                "comment_count": int(stats.get("commentCount", 0)),
                "duration": item["contentDetails"]["duration"]
            })
    return all_stats


def fetch_video_data():
    playlist_ids = get_uploads_playlist_ids()
    all_videos = []
    for name, playlist_id in playlist_ids.items():
        ids = get_all_video_ids(playlist_id)
        stats = get_video_stats(ids)
        for row in stats:
            row["channel_name"] = name
        all_videos.extend(stats)
    return pd.DataFrame(all_videos)


def parse_duration_to_minutes(duration_str):
    seconds = isodate.parse_duration(duration_str).total_seconds()
    return round(seconds / 60, 2)


def bucket_duration(minutes):
    if minutes < 5:
        return "Short (<5 min)"
    elif minutes < 20:
        return "Medium (5-20 min)"
    elif minutes < 45:
        return "Long (20-45 min)"
    else:
        return "Very Long (45+ min)"


def flag_performance(ratio):
    if ratio >= 1.5:
        return "Overperformed"
    elif ratio <= 0.5:
        return "Underperformed"
    else:
        return "Average"


def run_analysis(df_videos):
    df_videos["duration_minutes"] = df_videos["duration"].apply(parse_duration_to_minutes)
    df_videos["published_at"] = pd.to_datetime(df_videos["published_at"])
    df_videos["upload_year"] = df_videos["published_at"].dt.year
    df_videos["upload_month"] = df_videos["published_at"].dt.to_period("M")
    df_videos["upload_day_of_week"] = df_videos["published_at"].dt.day_name()

    df_videos["channel_avg_views"] = df_videos.groupby("channel_name")["view_count"].transform("mean").round(0)
    df_videos["performance_ratio"] = (df_videos["view_count"] / df_videos["channel_avg_views"]).round(2)
    df_videos["performance_flag"] = df_videos["performance_ratio"].apply(flag_performance)

    df_videos["length_bucket"] = df_videos["duration_minutes"].apply(bucket_duration)
    df_videos["title_length"] = df_videos["title"].str.len()

    return df_videos

def build_email_summary(df_channels, df_videos):
    top5 = df_videos.sort_values("performance_ratio", ascending=False).head(5)

    rows_html = ""
    for _, row in top5.iterrows():
        rows_html += f"""
        <tr>
            <td style="padding:8px; border:1px solid #ddd;">{row['title']}</td>
            <td style="padding:8px; border:1px solid #ddd;">{row['channel_name']}</td>
            <td style="padding:8px; border:1px solid #ddd;">{row['view_count']:,}</td>
            <td style="padding:8px; border:1px solid #ddd;">{row['performance_ratio']}</td>
        </tr>
        """

    channel_rows_html = ""
    for _, row in df_channels.iterrows():
        channel_rows_html += f"""
        <tr>
            <td style="padding:8px; border:1px solid #ddd;">{row['channel_name']}</td>
            <td style="padding:8px; border:1px solid #ddd;">{row['subscriber_count']:,}</td>
            <td style="padding:8px; border:1px solid #ddd;">{row['view_count']:,}</td>
            <td style="padding:8px; border:1px solid #ddd;">{row['video_count']}</td>
        </tr>
        """

    html = f"""
    <html>
    <body style="font-family: Arial, sans-serif; color:#1A1A1A;">
        <h2 style="color:#1565C0;">📊 YouTube Growth Intelligence — Monthly Report</h2>
        <p>Here's your automated summary across all tracked channels.</p>

        <h3>Channel Summary</h3>
        <table style="border-collapse: collapse; width:100%;">
            <tr style="background-color:#1565C0; color:white;">
                <th style="padding:8px; border:1px solid #ddd;">Channel</th>
                <th style="padding:8px; border:1px solid #ddd;">Subscribers</th>
                <th style="padding:8px; border:1px solid #ddd;">Total Views</th>
                <th style="padding:8px; border:1px solid #ddd;">Videos</th>
            </tr>
            {channel_rows_html}
        </table>

        <h3>🏆 Top 5 Performing Videos</h3>
        <table style="border-collapse: collapse; width:100%;">
            <tr style="background-color:#1565C0; color:white;">
                <th style="padding:8px; border:1px solid #ddd;">Title</th>
                <th style="padding:8px; border:1px solid #ddd;">Channel</th>
                <th style="padding:8px; border:1px solid #ddd;">Views</th>
                <th style="padding:8px; border:1px solid #ddd;">Performance Ratio</th>
            </tr>
            {rows_html}
        </table>

        <p style="margin-top:20px; color:#555;">Generated automatically by the YouTube Growth Intelligence pipeline.</p>
    </body>
    </html>
    """
    return html


def send_email(html_content):
    gmail_address = os.getenv("GMAIL_ADDRESS")
    gmail_password = os.getenv("GMAIL_APP_PASSWORD")

    msg = MIMEMultipart("alternative")
    msg["Subject"] = "YouTube Growth Intelligence — Monthly Report"
    msg["From"] = gmail_address
    msg["To"] = gmail_address  # sending to yourself; change if needed

    msg.attach(MIMEText(html_content, "html"))

    with smtplib.SMTP("smtp.gmail.com", 587) as server:
        server.starttls()
        server.login(gmail_address, gmail_password)
        server.sendmail(gmail_address, gmail_address, msg.as_string())

    print("Email sent successfully.")


def main():
    print("Fetching channel data...")
    df_channels = fetch_channel_data()

    print("Fetching video data...")
    df_videos = fetch_video_data()

    print("Running analysis...")
    df_videos = run_analysis(df_videos)

    print("Saving processed data...")
    df_channels.to_csv("data/processed/channels_processed.csv", index=False)
    df_videos.to_csv("data/processed/videos_processed.csv", index=False)

    print("Building and sending email summary...")
    html_content = build_email_summary(df_channels, df_videos)
    send_email(html_content)

    print("Pipeline complete.")
    return df_channels, df_videos


if __name__ == "__main__":
    main()