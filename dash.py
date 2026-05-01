
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(
    page_title="Gaming & Academic Performance",
    page_icon="🎮",
    layout="wide",
)

@st.cache_data
def load_data():
    df = pd.read_csv("Gaming_Academic_Performance.csv")

    # Capitalise column names for display consistency
    df.columns = df.columns.str.strip()

    # Round floating columns to 2 decimal places for cleaner display
    float_cols = df.select_dtypes(include="float").columns
    df[float_cols] = df[float_cols].round(2)

    # Encode stress level as ordered category (useful for sorting)
    stress_order = ["Low", "Medium", "High"]
    df["stress_level"] = pd.Categorical(
        df["stress_level"], categories=stress_order, ordered=True
    )
    return df

df_full = load_data()


st.sidebar.header("🔧 Filters")

# gaming hour range
min_gh, max_gh = float(df_full["gaming_hours"].min()), float(df_full["gaming_hours"].max())
gaming_range = st.sidebar.slider(
    "Gaming Hours per Day",
    min_value=min_gh,
    max_value=max_gh,
    value=(min_gh, max_gh),
    step=0.5,
)

#Gender filter
gender_options = ["All"] + sorted(df_full["gender"].unique().tolist())
selected_gender = st.sidebar.selectbox("Gender", gender_options)

#genre filter
genre_options = ["All"] + sorted(df_full["gaming_genre"].unique().tolist())
selected_genre = st.sidebar.selectbox("Gaming Genre", genre_options)

#stress filter
stress_options = ["All", "Low", "Medium", "High"]
selected_stress = st.sidebar.selectbox("Stress Level", stress_options)

#applying filter
df = df_full.copy()
df = df[df["gaming_hours"].between(*gaming_range)]
if selected_gender != "All":
    df = df[df["gender"] == selected_gender]
if selected_genre != "All":
    df = df[df["gaming_genre"] == selected_genre]
if selected_stress != "All":
    df = df[df["stress_level"] == selected_stress]

st.title("🎮 Gaming & Academic Performance Dashboard")
st.markdown(
    "Explore how **gaming habits**, **stress**, and **lifestyle factors** "
    "relate to **student grades** across 8 000 participants."
)
st.markdown("---")

st.subheader("📊 Key Metrics")

k1, k2, k3, k4, k5 = st.columns(5)

k1.metric("👨‍🎓 Total Students",     f"{len(df):,}")
k2.metric("📈 Avg Grade",           f"{df['grades'].mean():.1f}")
k3.metric("🎮 Avg Gaming Hrs/Day",  f"{df['gaming_hours'].mean():.1f} h")
k4.metric("📚 Avg Study Hrs/Day",   f"{df['study_hours'].mean():.1f} h")
k5.metric("🧠 Avg Addiction Score", f"{df['addiction_score'].mean():.1f}")

st.markdown("---")

#graphs
# Distribution + Scatter 
st.subheader("📉 Distributions & Relationships")
col1, col2 = st.columns(2)

# Grade distribution (histogram)
with col1:
    fig_hist = px.histogram(
        df,
        x="grades",
        nbins=40,
        title="Distribution of Student Grades",
        labels={"grades": "Grade", "count": "Number of Students"},
    )
    fig_hist.update_layout(bargap=0.05, plot_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig_hist, use_container_width=True)

# Gaming hours vs Grades (scatter)
with col2:
    fig_scatter = px.scatter(
        df,
        x="gaming_hours",
        y="grades",
        color="stress_level",
        category_orders={"stress_level": ["Low", "Medium", "High"]},
        color_discrete_sequence=["#22C55E", "#F59E0B", "#EF4444"],
        opacity=0.55,
        trendline="ols",
        title="Gaming Hours vs Academic Grades",
        labels={
            "gaming_hours": "Gaming Hours / Day",
            "grades": "Grade",
            "stress_level": "Stress Level",
        },
    )
    fig_scatter.update_layout(plot_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig_scatter, use_container_width=True)

# Categorical bar + Boxplot 
st.subheader("🎯 Categorical Comparisons")
col3, col4 = st.columns(2)

# Average grade by gaming genre (bar chart)
with col3:
    genre_avg = (
        df.groupby("gaming_genre", as_index=False)["grades"]
        .mean()
        .sort_values("grades", ascending=False)
    )
    fig_bar = px.bar(
        genre_avg,
        x="gaming_genre",
        y="grades",
        color="gaming_genre",
        color_discrete_sequence=px.colors.qualitative.Pastel,
        title="Average Grade by Gaming Genre",
        labels={"gaming_genre": "Genre", "grades": "Avg Grade"},
        text_auto=".1f",
    )
    fig_bar.update_traces(textposition="outside")
    fig_bar.update_layout(showlegend=False, plot_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig_bar, use_container_width=True)

# Grade distribution by stress level (boxplot)
with col4:
    fig_box = px.box(
        df,
        x="stress_level",
        y="grades",
        color="stress_level",
        category_orders={"stress_level": ["Low", "Medium", "High"]},
        color_discrete_sequence=["#22C55E", "#F59E0B", "#EF4444"],
        title="Grade Distribution by Stress Level",
        labels={"stress_level": "Stress Level", "grades": "Grade"},
    )
    fig_box.update_layout(showlegend=False, plot_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig_box, use_container_width=True)

# Grouped bar + Addiction vs Grades
st.subheader("🔍 Deeper Analysis")
col5, col6 = st.columns(2)

# Average gaming & study hours by gender (grouped bar)
with col5:
    gender_avg = df.groupby("gender", as_index=False).agg(
        Avg_Gaming=("gaming_hours", "mean"),
        Avg_Study=("study_hours", "mean"),
    )
    fig_grouped = go.Figure()
    fig_grouped.add_trace(go.Bar(
        x=gender_avg["gender"],
        y=gender_avg["Avg_Gaming"],
        name="Avg Gaming Hrs",
        marker_color="#6366F1",
    ))
    fig_grouped.add_trace(go.Bar(
        x=gender_avg["gender"],
        y=gender_avg["Avg_Study"],
        name="Avg Study Hrs",
        marker_color="#22C55E",
    ))
    fig_grouped.update_layout(
        title="Gaming vs Study Hours by Gender",
        barmode="group",
        xaxis_title="Gender",
        yaxis_title="Hours / Day",
        plot_bgcolor="rgba(0,0,0,0)",
        legend_title_text="",
    )
    st.plotly_chart(fig_grouped, use_container_width=True)

# Chart 6 · Addiction score vs Grades (scatter + colour by genre)
with col6:
    fig_add = px.scatter(
        df,
        x="addiction_score",
        y="grades",
        color="gaming_genre",
        trendline='ols',
        color_discrete_sequence=px.colors.qualitative.Set2,
        opacity=0.55,
        title="Addiction Score vs Academic Grades",
        labels={
            "addiction_score": "Addiction Score",
            "grades": "Grade",
            "gaming_genre": "Genre",
        },
    )
    fig_add.update_layout(plot_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig_add, use_container_width=True)

# Correlation Heatmap
st.subheader("🧩 Correlation Heatmap")

num_cols = [
    "gaming_hours", "study_hours", "sleep_hours", "attendance",
    "social_activity", "device_usage", "reaction_time_ms",
    "addiction_score", "grades",
]
corr = df[num_cols].corr().round(2)

fig_heatmap = px.imshow(
    corr,
    text_auto=True,
    color_continuous_scale="RdBu_r",
    zmin=-1, zmax=1,
    aspect="auto",
    title="Pearson Correlation — Numeric Variables",
)
fig_heatmap.update_layout(margin=dict(l=20, r=20, t=50, b=20))
st.plotly_chart(fig_heatmap, use_container_width=True)

st.markdown("---")

#Raw data preview, Download
st.subheader("📋 Filtered Data Preview")
st.dataframe(df.head(50), use_container_width=True)

# Download button for filtered dataset
csv_bytes = df.to_csv(index=False).encode("utf-8")
st.download_button(
    label="⬇️ Download Filtered Data as CSV",
    data=csv_bytes,
    file_name="filtered_gaming_performance.csv",
    mime="text/csv",
)

# Footer
st.markdown(
    "<br><center style='color:grey;font-size:12px;'>"
    "Gaming & Academic Performance Dashboard · Built with Streamlit & Plotly"
    "</center>",
    unsafe_allow_html=True,
)