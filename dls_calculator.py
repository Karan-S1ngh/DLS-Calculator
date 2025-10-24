import math
from dls_tables import DLS_T20_TABLE, DLS_ODI_TABLE

def get_resource(overs_remaining, wickets_lost, match_format):
    """
    Fetches the resource percentage from the correct table.
    Includes linear interpolation for fractional overs.
    """
    if wickets_lost >= 10: return 0.0
    if overs_remaining <= 0: return 0.0
    
    table, max_o = (DLS_T20_TABLE, 20) if match_format == "T20 (20 Overs)" else (DLS_ODI_TABLE, 50)
    
    # Ensuring wickets is an integer
    wickets_lost = int(wickets_lost)
    
    # Getting the resource for the floored over
    overs_floor = int(math.floor(overs_remaining))
    res_floor = table.get((overs_floor, wickets_lost), 0.0)
    
    # Getting the resource for the next over (floor + 1)
    overs_ceil = overs_floor + 1
    if overs_ceil > max_o:
        return res_floor  # No next over to interpolate with
    
    res_ceil = table.get((overs_ceil, wickets_lost), res_floor)
    
    # Finding the resource difference for 1 full over (6 balls)
    res_diff_per_over = res_ceil - res_floor
    
    # Finding the fractional part of the over (e.g., 0.4 for 30.4 overs)
    fraction = overs_remaining - overs_floor
    
    # Calculate the interpolated resource
    interpolated_resource = res_floor + (res_diff_per_over * fraction)
    
    return round(interpolated_resource, 2)


def calculate_t1_resource(interruptions, max_overs, match_format):
    """
    Calculates Team 1's final resource (R1) based on a list of interruptions.
    Returns the final resource and an explanation string.
    """
    total_resource_lost = 0.0
    prev_total_overs = float(max_overs)  # Start with the match max
    r1_calc_str = ""
    
    if not interruptions:
        t1_resource = 100.0
        r1_calc_str = "R1 = 100% (No T1 Interruptions)\n"
    else:
        r1_calc_str = f"R1 starts at 100%\n"
        for i, interruption in enumerate(interruptions):
            overs_at_stop = interruption['overs_at_stop']
            wickets_at_stop = interruption['wickets_at_stop']
            new_total_overs = interruption['new_total_overs']
            
            # Resource available at the point of stoppage
            overs_rem_at_stop = prev_total_overs - overs_at_stop
            r_at_stop = get_resource(overs_rem_at_stop, wickets_at_stop, match_format)
            
            # Resource available when play resumes
            overs_rem_at_resume = new_total_overs - overs_at_stop
            r_at_resume = get_resource(overs_rem_at_resume, wickets_at_stop, match_format)
            
            # The resource lost *during this suspension*
            resource_lost_this_time = r_at_stop - r_at_resume
            total_resource_lost += resource_lost_this_time
            
            # Set the "new max" for the next loop
            prev_total_overs = new_total_overs

            # Build the explanation string
            r1_calc_str += f"""
Interruption {i+1} 
Stop at: {overs_at_stop} ov, {wickets_at_stop} wkts (from {prev_total_overs+resource_lost_this_time:.1f} ov total)
  Overs Rem at Stop: {overs_rem_at_stop:.1f} (Resource: {r_at_stop}%)
New Total Overs: {new_total_overs} ov
  Overs Rem at Resume: {overs_rem_at_resume:.1f} (Resource: {r_at_resume}%)
Resource Lost: {r_at_stop}% - {r_at_resume}% = {resource_lost_this_time:.1f}%
"""
        t1_resource = 100.0 - total_resource_lost
        r1_calc_str += f"""
Total Resource Lost: {total_resource_lost:.1f}%
Final T1 Resource (R1) = 100% - {total_resource_lost:.1f}% = {t1_resource:.1f}%
"""
    return t1_resource, r1_calc_str


def calculate_revised_target(t1_final_score, t1_resource, t2_resource, g50_input):
    """
    Calculates the revised target for Team 2.
    Returns target score, par score, and explanation string.
    """
    if t2_resource > t1_resource:
        # T2 has more resources. Target must be revised UP using G50.
        target_par = t1_final_score + (g50_input * (t2_resource - t1_resource) / 100.0)
        formula_used = f"Target = T1_Score + (G50 * (R2 - R1) / 100)\nTarget = {t1_final_score} + ({g50_input} * ({t2_resource:.1f}% - {t1_resource:.1f}%) / 100)"
    else:
        # T2 has fewer (or equal) resources. Target is scaled down.
        target_par = t1_final_score * (t2_resource / t1_resource)
        formula_used = f"Target = T1_Score * (R2 / R1)\nTarget = {t1_final_score} * ({t2_resource:.1f}% / {t1_resource:.1f}%)"
    
    target_score = math.floor(target_par) + 1
    return target_score, target_par, formula_used


def calculate_par_score(t1_final_score, t1_resource, t2_total_overs, t2_overs_faced, t2_wickets_lost, match_format):
    """
    Calculates the DLS Par Score for Team 2 at a stoppage.
    Returns par score (int) and explanation string.
    """
    # T2's resource at the *start* of their innings
    r2_at_start = get_resource(t2_total_overs, 0, match_format)
    
    # T2's resource remaining at the *stoppage*
    overs_rem_at_stop = t2_total_overs - t2_overs_faced
    r2_at_stop = get_resource(overs_rem_at_stop, t2_wickets_lost, match_format)
    
    # The resource T2 has *used*
    r2_used = r2_at_start - r2_at_stop
    
    # Par score is T1's score scaled by the ratio of resources *used*
    par_score_raw = t1_final_score * (r2_used / t1_resource)
    par_score_int = math.floor(par_score_raw)

    calc_str = f"""
Team 2 Resource (R2) 
T2 Overs Allocated: {t2_total_overs} (R2 at Start: {r2_at_start:.1f}%)
Stoppage at: {t2_overs_faced:.1f} overs, {t2_wickets_lost} wkts
 - Overs Remaining at Stop: {overs_rem_at_stop:.1f}
 - Resource at Stop (R_stop): {r2_at_stop:.1f}%
Resource Used by T2 (R2_used) = {r2_at_start:.1f}% - {r2_at_stop:.1f}% = {r2_used:.1f}%

Par Score Calculation 
T1 Score: {t1_final_score}
Formula Used: Par Score = T1_Score * (R2_used / R1)
Par Score = {t1_final_score} * ({r2_used:.1f}% / {t1_resource:.1f}%) = {par_score_raw:.2f}
"""
    return par_score_int, calc_str
