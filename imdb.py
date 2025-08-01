import streamlit as st                    # For UI components
import requests                           # To make HTTP calls to OMDb API

API_KEY = "1e140ecd"          # 🔑 Replace this with your actual OMDb API key

@st.cache_data(show_spinner=False)
def fetch_season_data(title, season,api_key):
    url = f"http://www.omdbapi.com/?t={title}&Season={season}&apikey={api_key}"
    response = requests.get(url)
    return response.json()


# Set Streamlit page configuration
st.set_page_config(page_title="Bip's - IMDb Ratings Viewer", layout="centered")
st.title("🎬 Bip's - IMDb Ratings Viewer")        # Display the app title

# Input for series name
series_name = st.text_input("Enter TV Series/Movie Name")

# Run when user clicks search
if st.button("Search") and series_name:
    # Call OMDb API for basic info
    search_url = f"http://www.omdbapi.com/?t={series_name}&apikey={API_KEY}"
    response = requests.get(search_url)
    data = response.json()


    # Proceed only if it's a valid series
    if data["Response"] == "True" and data["Type"] == "series":
        st.image(data["Poster"], width=200)                      # Show series poster
        st.subheader(f"{data['Title']} ({data['Year']})")        # Show title and year
        total_seasons = int(data["totalSeasons"])                # Extract total seasons
        st.write(f"📆 Total Seasons: {total_seasons}")

        season_averages = []   # Stores only seasons with valid ratings for summary
        season_details = []    # Stores all seasons (including those without ratings)

        # Loop through all seasons
        for season_num in range(1, total_seasons + 1):
            season_data = fetch_season_data(series_name, season_num, API_KEY)

            episode_ratings = []      # To compute average
            episode_lines = []        # To display episodes

            if "Episodes" in season_data:
                for ep in season_data["Episodes"]:
                    title = ep["Title"]
                    ep_num = ep["Episode"]
                    rating = ep["imdbRating"]

                    if rating != "N/A":
                        rating = float(rating)
                        episode_ratings.append(rating)
                        episode_lines.append(f"{ep_num}. {title} — ⭐ {rating}")
                    else:
                        episode_lines.append(f"{ep_num}. {title} — ❓ Rating Not Available")

            # Calculate season average or mark as N/A
            if episode_ratings:
                season_avg = sum(episode_ratings) / len(episode_ratings)
                season_averages.append((season_num, season_avg))
            else:
                season_avg = "N/A"

            season_details.append((season_num, season_avg, episode_lines))  # Save for UI

        # Show summary block (only using valid seasons)
        if season_averages:
            all_avg = sum([x[1] for x in season_averages]) / len(season_averages)
            highest = max(season_averages, key=lambda x: x[1])
            lowest = min(season_averages, key=lambda x: x[1])

            st.markdown("## 🔢 Summary")
            st.write(f"✅ **Overall Avg Rating**: {all_avg:.2f}")
            st.write(f"⭐ **Highest Rated Season**: Season {highest[0]} ({highest[1]:.2f})")
            st.write(f"❌ **Lowest Rated Season**: Season {lowest[0]} ({lowest[1]:.2f})")
            st.markdown("---")

        # Expandable blocks for all seasons (even with N/A)
        for season_num, season_avg, episode_lines in season_details:
            label = (
                f"📅 Season {season_num} — Avg: ⭐ {season_avg:.2f}"
                if isinstance(season_avg, float)
                else f"📅 Season {season_num} — Avg: ❓ N/A"
            )
            with st.expander(label):
                for ep in episode_lines:
                    st.write(ep)
    else:
        st.error("Series not found or not a TV series.")
