# Cell 1: Settings
import pandas as pd
import plotly.express as px

BEEF_FILE = ("/Users/johnheadley/Desktop/Polytechnique/DEPP_Year_1/Lectures/introduction_python/Project/"
             "data/raw_data/data:beef-and-buffalo-meat-production-tonnes/"
             "beef-and-buffalo-meat-production-tonnes/beef-and-buffalo-meat-production-tonnes.csv")
# We creat a master path to be able to link it to the right documentation
COUNTRY_GROUPS = {
    "Mercosur": ["Brazil", "Argentina", "Uruguay", "Paraguay"],
    "South America, not Mercosur": ["Colombia", "Chile", "Peru", "Ecuador"],
    "Europe": ["France", "Germany", "Ireland", "Italy", "Spain", "United Kingdom", "Poland"],
}
#We define the country in witch we are intrested
VISIBLE_AT_START = ["Brazil", "Colombia", "France"]
GROUP_COLOURS = {
    "Mercosur": ["#00843D", "#4CAF50", "#8BC34A", "#2E7D32"],
    "South America, not Mercosur": ["#E65100", "#FB8C00", "#FFB74D", "#BF360C"],
    "Europe": ["#0D47A1", "#1E88E5", "#64B5F6", "#3949AB", "#00ACC1", "#5C6BC0", "#90CAF9"],
}
#We give the colors that we want to atribut3e to be able to divide the groups between the countries that where part of the mecoursur in 1991 and the one that where not and we also divide the countries in function of if they are also part of sounth america.
FIRST_YEAR = 1961
LAST_YEAR = 2024
MERCOSUR_YEAR = 1991
#We define the years we the intresting factors start, and the year of the data set

# Cell 2: Load and prepare the data
beef_df = pd.read_table(BEEF_FILE, delimiter=",")
beef_df = beef_df.rename(columns={"Entity": "Country",
                                  "Beef and buffalo meat - Production (tonnes)": "Tonnes"})

country_to_group = {}
country_order = []
country_colours = {}
for group, countries in COUNTRY_GROUPS.items():
    for position, country in enumerate(countries):
        country_to_group[country] = group
        country_order.append(country)
        country_colours[country] = GROUP_COLOURS[group][position]

selected = (beef_df["Country"].isin(country_order)
            & (beef_df["Year"] >= FIRST_YEAR) & (beef_df["Year"] <= LAST_YEAR))
beef_df = beef_df[selected].copy()
beef_df["Group"] = beef_df["Country"].map(country_to_group)
beef_df["Million tonnes"] = beef_df["Tonnes"] / 1e6

print(beef_df.groupby("Group")["Country"].nunique())

# Cell 3: The interactive chart
fig = px.line(beef_df, x="Year", y="Million tonnes", color="Country",
              category_orders={"Country": country_order},
              color_discrete_map=country_colours,
              hover_data={"Group": True, "Million tonnes": ":.2f"},
              title="Beef and buffalo meat production: Mercosur vs other South American and European countries",
              height=720)

for trace in fig.data:
    group = country_to_group[trace.name]
    trace.legendgroup = group
    trace.legendgrouptitle = {"text": group}
    if trace.name not in VISIBLE_AT_START:
        trace.visible = "legendonly"

fig.add_vrect(x0=MERCOSUR_YEAR, x1=LAST_YEAR, fillcolor="grey", opacity=0.08, line_width=0)
fig.add_vline(x=MERCOSUR_YEAR, line_dash="dash", line_color="black",
              annotation_text="Mercosur created (Treaty of Asunción, 1991)",
              annotation_position="top left")

fig.update_xaxes(rangeslider_visible=True, range=[FIRST_YEAR, LAST_YEAR])
fig.update_layout(
    legend={"groupclick": "toggleitem", "title": "Click to add / remove", "tracegroupgap": 6},
    hovermode="x unified",
    updatemenus=[
        {"type": "buttons", "direction": "right", "x": 0, "y": 1.10, "yanchor": "bottom", "xanchor": "left",
         "buttons": [
             {"label": "All years", "method": "relayout", "args": [{"xaxis.range": [FIRST_YEAR, LAST_YEAR]}]},
             {"label": "1980-2024", "method": "relayout", "args": [{"xaxis.range": [1980, LAST_YEAR]}]},
             {"label": "Since Mercosur", "method": "relayout", "args": [{"xaxis.range": [MERCOSUR_YEAR, LAST_YEAR]}]},
         ]},
        {"type": "buttons", "direction": "right", "x": 0.45, "y": 1.10, "yanchor": "bottom", "xanchor": "left",
         "buttons": [
             {"label": "Linear scale", "method": "relayout", "args": [{"yaxis.type": "linear"}]},
             {"label": "Log scale", "method": "relayout", "args": [{"yaxis.type": "log"}]},
         ]},
    ],
    margin={"t": 140, "b": 110},
    title={"y": 0.97},
)
fig.add_annotation(text="Source: FAO (2025), processed by Our World in Data", xref="paper", yref="paper",
                   x=0, y=-0.42, xanchor="left", showarrow=False, font={"size": 11, "color": "grey"})
fig.show()
