"""The columns the page reads, and what each is called on it.

Data only, so that whatever makes a file for the page can ask what to put in it
without loading Streamlit.  tests/test_columns.py holds the page to these lists.
"""

# What a file has to have before anything can be ranked.
NEEDED = ("designation", "total_cost_usd", "gross_value_usd")

# Which release of the model wrote a row, and on what day.
PROVENANCE = ("catalog_date", "pipeline_version")

# The ranked table's own columns.  `cost_revenue_ratio` is computed as the file
# is read: Stage 4 does not write it.
TABLE = (
    "designation", "name", "spectral_type", "cost_revenue_ratio",
    "concentration_ratio", "beneficiation", "vehicle", "propellant",
    "delivery_arch", "aerocapture_return", "isru_return", "rendezvous_apsis",
    "max_payload_kg", "gross_value_usd", "total_cost_usd", "profit_usd",
    "mission_duration_yr", "dv_out_m_s", "dv_ret_m_s", "diameter_km",
    "semi_major_axis_au", "is_neo", "viable",
)

# How well a body's orbit is known, from the catalog.  In the table and not only
# in the drilldown because it is a property of the ranking: the top of the table
# is enriched threefold in bodies whose orbits are provisional.
ORBIT_QUALITY = ("orbit_condition_code", "observation_arc_days", "n_observations")

# The elements a picture of an orbit needs.  Stage 4 carries only the semi-major
# axis through to its result, so the rest come from the catalog.
ORBIT_ELEMENTS = ("designation", "semi_major_axis_au", "eccentricity",
                  "inclination_deg", "longitude_asc_node_deg", "arg_perihelion_deg")

# Whether a body's class was measured or guessed, from the catalog.
CLASS_SOURCE = "spectral_type_source"

# What the page reads from the catalog, and a small copy carries itself.
FROM_CATALOG = tuple(c for c in ORBIT_ELEMENTS if c not in TABLE) + ORBIT_QUALITY + (
    CLASS_SOURCE,)

# The cost, line by line, each once.  These add up to `total_cost_usd`.
# `hardware_cost_usd` is not one of them: it is the sum of the rig, the capsule,
# the power system, the propulsion stage and the tanks.  Nor is
# `rig_terminal_value_usd`, already taken off the rig's cost, nor
# `tanker_cost_usd`, already in the launch cost.
COST_LEDGER = (
    ("launch_cost_usd", "Launch"),
    ("outbound_prop_cost_usd", "Outbound propellant"),
    ("return_prop_cost_usd", "Return propellant"),
    ("mining_rig_cost_usd", "Mining rig (amortised, less its resale)"),
    ("capsule_cost_usd", "Return capsule"),
    ("power_system_cost_usd", "Power system"),
    ("ep_system_cost_usd", "Electric propulsion stage"),
    ("tank_cost_usd", "Propellant tanks"),
    ("heat_shield_cost_usd", "Heat shield"),
    ("recovery_cost_usd", "Recovery"),
    ("ops_cost_usd", "Operations"),
    ("liability_cost_usd", "Liability"),
    ("licensing_cost_usd", "Licensing"),
    ("launch_insurance_cost_usd", "Launch insurance"),
    ("nre_cost_usd", "NRE"),
    ("autonomy_nre_cost_usd", "Autonomy NRE"),
    ("contingency_cost_usd", "Contingency"),
)

MASS_CASCADE = (
    ("m_launch_kg", "Launch mass"),
    ("m_outbound_prop_kg", "Outbound propellant"),
    ("m_at_asteroid_kg", "Mass at asteroid"),
    ("hardware_total_kg", "Hardware total"),
    ("mining_rig_kg", "Mining rig"),
    ("power_system_kg", "Power system"),
    ("ep_system_kg", "Electric propulsion system"),
    ("m_return_prop_kg", "Return propellant"),
    ("m_dry_return_kg", "Return vehicle dry"),
    ("tps_mass_kg", "Thermal protection"),
    ("landing_stage_kg", "Landing stage, part of the vehicle above"),
    ("max_payload_kg", "Payload delivered"),
)

# The first three are kept apart on purpose: a PRICE multiplier, which moves only
# under `market_model = "elasticity"`; the share of the load that cleared a
# quantity ceiling under `capacity_cap`; and the payload that earned nothing.
# One column meaning two things by mode is the ambiguity the model warns about.
MODEL_TERMS = (
    ("saturation_multiplier", "Market saturation multiplier (price)"),
    ("market_clearing_fraction", "Market clearing fraction (quantity)"),
    ("unsold_payload_kg", "Payload that earned nothing (kg)"),
    ("surplus_payload_kg", "Payload sold past a ceiling, at a discount (kg)"),
    ("p_success", "Overall mission reliability"),
    ("p_mining", "Mining reliability (programme mean)"),
    ("learning_curve_factor", "Learning curve factor"),
    ("boiloff_factor", "Cryogenic boil-off factor"),
    ("wacc_multiplier", "WACC multiplier (weighted)"),
    ("missions_sharing_rig", "Missions sharing the rig"),
    ("synodic_period_yr", "Synodic period (yr)"),
    ("launch_window_wait_yr", "Launch-window wait (yr)"),
    ("water_liberated_kg", "Water liberated (kg)"),
    ("ep_power_w", "EP power (W)"),
    ("ep_burn_limit_yr", "Longest the electric engine may burn (yr)"),
    ("processing_power_w", "Processing power (W)"),
)

COMPOSITION = (
    ("comp_metal_fraction", "metal fraction"),
    ("comp_silicate_fraction", "silicate fraction"),
    ("comp_carbon_fraction", "carbon fraction"),
    ("comp_ice_fraction", "ice fraction"),
    ("comp_pgm_enrichment", "pgm enrichment"),
)

# Read one at a time when a single body is opened.
ONE_BODY = ("delivery_destination", "isp_s", "is_electric", "payload_mix",
            "payload_dominant_phase", "payload_dominant_frac", "power_source",
            "load_limit_kg", "comp_class", "programme_missions", "launches_per_ship",
            "hold_pieces", "rigs_in_a_row", "ships_built", "reflown_share", "full_makeup")

# What only a body that is opened shows: a small copy fills these for its best
# bodies and leaves them blank for the rest.
DETAIL = tuple(dict.fromkeys(
    [c for group in (COST_LEDGER, MASS_CASCADE, MODEL_TERMS, COMPOSITION) for c, _ in group
     if c not in TABLE] + list(ONE_BODY)))
