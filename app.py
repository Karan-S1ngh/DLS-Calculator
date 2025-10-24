import streamlit as st
import pandas as pd

# Import tables and constants
from dls_tables import (
    DLS_T20_TABLE, DLS_ODI_TABLE, 
    G50_ODI_DEFAULT, G50_T20_DEFAULT
)
# Import calculation functions
from dls_calculator import (
    get_resource, calculate_t1_resource,
    calculate_revised_target, calculate_par_score
)

st.set_page_config(layout="wide")
st.title("⚾ Unified DLS Calculator (ODI & T20)")
st.warning("""
**This calculator uses the public DLS *Standard Edition* tables.** Scores from professional matches 
(which use secret *Professional Edition* tables and a secret `G50` value) will not match exactly.
""", icon="⚠️")

# Initialize Session State
if 'interruptions' not in st.session_state:
    st.session_state.interruptions = []

# Sidebar Inputs
st.sidebar.header("Match Setup (Inputs)")
match_format = st.sidebar.selectbox(
    "Select Match Format",
    ("ODI (50 Overs)", "T20 (20 Overs)"),
    key="match_format",
    on_change=lambda: st.session_state.interruptions.clear()  # Reset interruptions on format change
)

# Setting dynamic max and min overs based on format
if match_format == "T20 (20 Overs)":
    max_overs = 20
    min_overs = 5
    default_g50 = G50_T20_DEFAULT
    default_t1_score = 180
else:
    max_overs = 50
    min_overs = 20  # ODI minimum for a result
    default_g50 = G50_ODI_DEFAULT
    default_t1_score = 280

g50_input = st.sidebar.number_input(
    "G50 (Avg Score)",
    min_value=100,
    max_value=500,
    value=default_g50,
    step=1,
    help=f"The average score for the match. Standard is {default_g50}. **This is the key variable for professional matches.**"
)

st.sidebar.divider()

# Team 1 Inputs
st.sidebar.subheader("Team 1's Innings")
t1_final_score = st.sidebar.number_input(
    "T1: Final Score (at end of innings)", min_value=0, value=default_t1_score, step=1
)

st.sidebar.markdown("Log T1 Interruptions (if any)")
cols = st.sidebar.columns([2, 2])
if cols[0].button("Add T1 Interruption", use_container_width=True):
    st.session_state.interruptions.append({
        'overs_at_stop': 0.1,
        'wickets_at_stop': 0,
        'new_total_overs': max_overs
    })
if cols[1].button("Reset T1 Interruptions", use_container_width=True):
    st.session_state.interruptions = []

last_overs_faced = 0.0
last_wickets_lost = 0

# Loop to display the input boxes for each interruption
for i, interruption in enumerate(st.session_state.interruptions):
    st.sidebar.markdown(f"**Interruption {i+1}**")
    
    min_overs_stop = last_overs_faced + 0.1
    overs_at_stop = st.sidebar.number_input(
        f"T1: Overs Faced at Stop {i+1}",
        min_value=min_overs_stop, max_value=float(max_overs - 0.1),
        value=max(min_overs_stop, interruption.get('overs_at_stop', min_overs_stop)),
        step=0.1, format="%.1f", key=f"t1_stop_{i}"
    )
    
    min_wickets_stop = last_wickets_lost
    wickets_at_stop = st.sidebar.number_input(
        f"T1: Wickets Lost at Stop {i+1}",
        min_value=min_wickets_stop, max_value=10,
        value=max(min_wickets_stop, interruption.get('wickets_at_stop', min_wickets_stop)),
        step=1, key=f"t1_wkts_{i}"
    )

    min_new_total = overs_at_stop
    default_new_total = max(min_new_total, float(max_overs - (i + 1) * 5))
    default_new_total = min(default_new_total, float(max_overs))
    
    new_total_overs = st.sidebar.number_input(
        f"T1: New Total Overs (after Stop {i+1})",
        min_value=min_new_total,
        max_value=float(max_overs),
        value=default_new_total,
        step=0.1,
        format="%.1f",
        help=f"The new total overs for T1. If innings terminated, enter {overs_at_stop}.",
        key=f"t1_resume_{i}"
    )
    
    last_overs_faced = overs_at_stop
    last_wickets_lost = wickets_at_stop
    st.session_state.interruptions[i] = {
        'overs_at_stop': overs_at_stop,
        'wickets_at_stop': wickets_at_stop,
        'new_total_overs': new_total_overs
    }

st.sidebar.divider()

# Team 2 Inputs
st.sidebar.subheader("Team 2's Situation")
t2_total_overs = st.sidebar.number_input(
    "T2: Total Overs Allocated",
    min_value=float(min_overs), max_value=float(max_overs),
    value=float(max_overs),
    step=0.1,
    format="%.1f",
    help="The total number of overs Team 2 will face."
)
t2_calc_type = st.sidebar.radio(
    "Calculate for Team 2:",
    ["Revised Target (Rain *before* or *during* T2 innings)", "Par Score (Stoppage *during* T2 innings)"]
)

# Conditional inputs for Par Score
if t2_calc_type == "Par Score (Stoppage *during* T2 innings)":
    t2_overs_faced = st.sidebar.number_input(
        "T2: Overs Faced at Stoppage",
        min_value=float(min_overs), max_value=t2_total_overs,
        value=float(min_overs), step=0.1, format="%.1f",
        help=f"Minimum {min_overs} overs must be faced for a result."
    )
    t2_wickets_lost = st.sidebar.number_input(
        "T2: Wickets Lost at Stoppage",
        min_value=0, max_value=10, value=2, step=1
    )
    t2_current_score = st.sidebar.number_input(
        "T2's Current Score", min_value=0, value=default_t1_score // 2, step=1
    )

st.divider()

try:
    # Calculate T1 Resource (R1)
    t1_resource, r1_calc_str = calculate_t1_resource(
        st.session_state.interruptions, max_overs, match_format
    )
    
    # Calculate for T2
    if t2_calc_type == "Revised Target (Rain *before* or *during* T2 innings)":
        st.header("Revised Target Calculation")
        
        t2_resource = get_resource(t2_total_overs, 0, match_format)
        
        target_score, target_par, formula_used = calculate_revised_target(
            t1_final_score, t1_resource, t2_resource, g50_input
        )

        st.code(f"""
Team 1 Resource (R1)
{r1_calc_str}
Team 2 Resource (R2)
T2 Total Overs Allocated: {t2_total_overs}
Total T2 Resource (R2): {t2_resource:.1f}% (for {t2_total_overs} overs, 0 wkts)

Target Calculation
T1 Score: {t1_final_score}
G50 (Avg Score): {g50_input}
Formula Used (R2 {'<=' if t2_resource <= t1_resource else '>'} R1):
{formula_used}

Par Score = {target_par:.2f}
Final Target = Floor(Par Score) + 1
        """, language="text")
        
        st.header(f"Revised Target: {int(target_score)}")
        st.metric(
            label=f"Team 2's Target to Win in {t2_total_overs} Overs",
            value=f"{int(target_score)} Runs"
        )

    else:  # "Par Score"
        st.header("Par Score Calculation")

        par_score_int, par_calc_str = calculate_par_score(
            t1_final_score, t1_resource,
            t2_total_overs, t2_overs_faced, t2_wickets_lost,
            match_format
        )
        
        st.code(f"""
Team 1 Resource (R1)
{r1_calc_str}
{par_calc_str}
        """, language="text")

        st.header(f"DLS Par Score: {par_score_int}")
        if t2_current_score > par_score_int:
            st.success(f"**Team 2 WINS.** (Score {t2_current_score} > Par {par_score_int})")
        elif t2_current_score < par_score_int:
            st.error(f"**Team 2 LOSES.** (Score {t2_current_score} < Par {par_score_int})")
        else:
            st.warning(f"**Match is a TIE.** (Score {t2_current_score} == Par {par_score_int})")

except ZeroDivisionError:
    st.error("Calculation Error: Team 1 Resource (R1) is zero. This can happen with extreme interruptions. Please check inputs.")
except Exception as e:
    st.error(f"An error occurred in the calculation. Please check your inputs. Error: {e}")

# Show the relevant DLS table in an expander
with st.expander(f"Show {match_format} DLS Resource Table"):
    table_data = DLS_T20_TABLE if match_format == "T20 (20 Overs)" else DLS_ODI_TABLE
    max_o_table = 20 if match_format == "T20 (20 Overs)" else 50
    
    # Create a DataFrame from the table dictionary
    df_data = []
    for (overs, wickets), resource in table_data.items():
        if overs <= max_o_table:
            df_data.append({"overs_rem": overs, "wkts_lost": wickets, "resource_pct": resource})
    
    df = pd.DataFrame(df_data)
    
    # Pivot the DataFrame
    try:
        df_pivot = df.pivot(index="overs_rem", columns="wkts_lost", values="resource_pct").sort_index(ascending=False)
        st.dataframe(df_pivot)
    except Exception as e:
        st.error(f"Error displaying DLS table: {e}")
        st.dataframe(df)  # Show raw data if pivot fails
