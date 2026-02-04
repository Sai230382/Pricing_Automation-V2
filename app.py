"""
Contact Center Pricing Model
A comprehensive Streamlit application for calculating contact center staffing and pricing.
"""

import streamlit as st
import pandas as pd
import numpy as np
from dataclasses import dataclass, field
from typing import Dict, List, Optional
import math
from scipy import special
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from io import BytesIO
from datetime import datetime

# =============================================================================
# PAGE CONFIGURATION
# =============================================================================
st.set_page_config(
    page_title="Contact Center Pricing Model",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =============================================================================
# CUSTOM STYLING - Firstsource Branding Theme
# =============================================================================
st.markdown("""
<style>
    /* Firstsource Color Palette */
    :root {
        --fs-navy: #1B2B4B;
        --fs-navy-light: #2A3F5F;
        --fs-orange: #E85D04;
        --fs-orange-hover: #D45403;
        --fs-blue: #0096D6;
        --fs-blue-light: #E6F4FA;
        --fs-gray-light: #F5F7FA;
        --fs-gray: #E5E9F0;
        --fs-text-dark: #1B2B4B;
        --fs-text-muted: #6B7C93;
        --fs-white: #FFFFFF;
        --fs-success: #28A745;
        --fs-warning: #FFC107;
    }

    /* Hide default Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}

    /* Main container styling */
    .main .block-container {
        padding-top: 1rem;
        max-width: 100%;
    }

    /* Sidebar - Dark Navy */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1B2B4B 0%, #2A3F5F 100%);
    }
    [data-testid="stSidebar"] * {
        color: white !important;
    }
    [data-testid="stSidebar"] .stRadio label {
        color: white !important;
    }
    [data-testid="stSidebar"] hr {
        border-color: rgba(255,255,255,0.2);
    }

    /* Logo and Header Styling */
    .fs-logo {
        display: flex;
        align-items: center;
        gap: 10px;
        padding: 1rem 0;
        border-bottom: 1px solid rgba(255,255,255,0.2);
        margin-bottom: 1rem;
    }
    .fs-logo img {
        height: 40px;
    }
    .fs-logo-text {
        font-size: 0.9rem;
        color: rgba(255,255,255,0.8);
    }

    .main-header {
        font-size: 1.8rem;
        font-weight: 600;
        color: #1B2B4B;
        margin-bottom: 0.25rem;
    }
    .sub-header {
        font-size: 1rem;
        color: #6B7C93;
        margin-bottom: 1.5rem;
    }
    .opportunity-id {
        font-size: 1.5rem;
        font-weight: 700;
        color: #1B2B4B;
    }
    .opportunity-label {
        font-size: 0.8rem;
        color: #6B7C93;
        text-transform: uppercase;
    }

    /* Section Headers */
    .section-header {
        font-size: 1.1rem;
        font-weight: 600;
        color: #1B2B4B;
        border-bottom: 2px solid #E85D04;
        padding-bottom: 0.5rem;
        margin-bottom: 1rem;
    }

    /* Card Styling */
    .pricing-card {
        background: #FFFFFF;
        border-radius: 12px;
        padding: 1.5rem;
        box-shadow: 0 2px 8px rgba(27, 43, 75, 0.08);
        border: 1px solid #E5E9F0;
    }
    .overview-card {
        background: linear-gradient(135deg, #F5F7FA 0%, #FFFFFF 100%);
        border-radius: 12px;
        padding: 1.5rem;
        border: 1px solid #E5E9F0;
    }

    /* Metric Cards */
    .metric-card {
        background: #FFFFFF;
        border-radius: 10px;
        padding: 1rem;
        text-align: center;
        border: 1px solid #E5E9F0;
    }
    .metric-value {
        font-size: 1.8rem;
        font-weight: 700;
        color: #1B2B4B;
    }
    .metric-value-large {
        font-size: 2.2rem;
        font-weight: 700;
        color: #1B2B4B;
    }
    .metric-label {
        font-size: 0.85rem;
        color: #6B7C93;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }

    /* Pills/Chips for Skill Type */
    .skill-pill {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        padding: 8px 16px;
        border-radius: 20px;
        border: 1px solid #E5E9F0;
        background: #FFFFFF;
        color: #1B2B4B;
        font-size: 0.9rem;
        cursor: pointer;
        transition: all 0.2s;
    }
    .skill-pill:hover {
        border-color: #0096D6;
    }
    .skill-pill.active {
        background: #0096D6;
        color: white;
        border-color: #0096D6;
    }

    /* Complexity Badges */
    .complexity-badge {
        display: inline-block;
        padding: 4px 12px;
        border-radius: 4px;
        font-size: 0.8rem;
        font-weight: 600;
    }
    .complexity-l1 { background: #D4EDDA; color: #155724; }
    .complexity-l2 { background: #CCE5FF; color: #004085; }
    .complexity-l3 { background: #FFF3CD; color: #856404; }
    .complexity-l4 { background: #F8D7DA; color: #721C24; }
    .complexity-l5 { background: #E2E3E5; color: #383D41; }

    /* Geography Icons */
    .geo-icon {
        width: 36px;
        height: 36px;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        border: 2px solid transparent;
        cursor: pointer;
        transition: all 0.2s;
    }
    .geo-icon:hover {
        border-color: #0096D6;
    }
    .geo-icon.active {
        border-color: #E85D04;
        box-shadow: 0 0 0 3px rgba(232, 93, 4, 0.2);
    }

    /* Tabs Styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 0;
        background-color: #F5F7FA;
        padding: 4px;
        border-radius: 8px;
    }
    .stTabs [data-baseweb="tab"] {
        padding: 10px 20px;
        background-color: transparent;
        border-radius: 6px;
        color: #6B7C93;
        font-weight: 500;
        border: none;
    }
    .stTabs [aria-selected="true"] {
        background-color: #FFFFFF !important;
        color: #1B2B4B !important;
        box-shadow: 0 1px 3px rgba(0,0,0,0.1);
    }

    /* Info/Warning Boxes */
    .info-box {
        background-color: #E6F4FA;
        border-left: 4px solid #0096D6;
        padding: 1rem;
        border-radius: 0 8px 8px 0;
        margin: 1rem 0;
        color: #1B2B4B;
    }
    .warning-box {
        background-color: #FFF8E6;
        border-left: 4px solid #E85D04;
        padding: 1rem;
        border-radius: 0 8px 8px 0;
        margin: 1rem 0;
        color: #1B2B4B;
    }
    .success-box {
        background-color: #E8F5E9;
        border-left: 4px solid #28A745;
        padding: 1rem;
        border-radius: 0 8px 8px 0;
        margin: 1rem 0;
        color: #1B2B4B;
    }

    /* Assumption Cards */
    .assumption-card {
        background-color: #F5F7FA;
        border: 1px solid #E5E9F0;
        border-radius: 10px;
        padding: 1rem;
        margin: 0.5rem 0;
        color: #1B2B4B;
    }

    /* Revenue Table */
    .revenue-table {
        width: 100%;
        border-collapse: collapse;
    }
    .revenue-table th {
        background: #F5F7FA;
        color: #6B7C93;
        font-weight: 500;
        font-size: 0.85rem;
        text-transform: uppercase;
        padding: 12px;
        text-align: right;
        border-bottom: 1px solid #E5E9F0;
    }
    .revenue-table th:first-child {
        text-align: left;
    }
    .revenue-table td {
        padding: 12px;
        text-align: right;
        border-bottom: 1px solid #E5E9F0;
        color: #1B2B4B;
    }
    .revenue-table td:first-child {
        text-align: left;
        font-weight: 500;
    }
    .revenue-table tr:hover {
        background: #F5F7FA;
    }

    /* Primary Button - Orange */
    .stButton > button[kind="primary"],
    .stButton > button {
        background: linear-gradient(135deg, #E85D04 0%, #D45403 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.6rem 1.5rem;
        font-weight: 600;
        font-size: 0.95rem;
        transition: all 0.2s;
        box-shadow: 0 2px 4px rgba(232, 93, 4, 0.3);
    }
    .stButton > button:hover {
        background: linear-gradient(135deg, #D45403 0%, #C44B03 100%);
        box-shadow: 0 4px 8px rgba(232, 93, 4, 0.4);
        transform: translateY(-1px);
    }

    /* Secondary Button */
    .secondary-btn {
        background: #FFFFFF;
        color: #1B2B4B;
        border: 1px solid #E5E9F0;
        border-radius: 8px;
        padding: 0.5rem 1rem;
        font-weight: 500;
        cursor: pointer;
    }
    .secondary-btn:hover {
        background: #F5F7FA;
        border-color: #0096D6;
    }

    /* Slider styling */
    .stSlider > div > div > div {
        background-color: #E85D04 !important;
    }

    /* Number input */
    .stNumberInput input {
        border-radius: 8px;
        border: 1px solid #E5E9F0;
    }
    .stNumberInput input:focus {
        border-color: #0096D6;
        box-shadow: 0 0 0 2px rgba(0, 150, 214, 0.2);
    }

    /* Select box */
    .stSelectbox > div > div {
        border-radius: 8px;
    }

    /* Expander */
    .streamlit-expanderHeader {
        background-color: #F5F7FA;
        border-radius: 8px;
    }

    /* Data tables */
    .stDataFrame {
        border-radius: 8px;
        overflow: hidden;
    }

    /* Download button */
    .stDownloadButton > button {
        background: linear-gradient(135deg, #E85D04 0%, #D45403 100%);
        color: white;
    }

    /* Pyramid role styling */
    .pyramid-role {
        background: linear-gradient(90deg, #F5F7FA 0%, #FFFFFF 100%);
        border-left: 4px solid #E85D04;
        padding: 0.5rem 1rem;
        margin: 0.25rem 0;
        border-radius: 0 8px 8px 0;
    }

    /* Deviation warning */
    .deviation-warning {
        background-color: #FFF8E6;
        border: 1px solid #E85D04;
        border-radius: 8px;
        padding: 0.5rem;
        font-size: 0.85rem;
        color: #D45403;
    }

    /* Welcome message styling */
    .welcome-text {
        color: rgba(255,255,255,0.9);
    }
    .welcome-name {
        color: #FFFFFF;
        font-weight: 600;
    }

    /* Action buttons in sidebar */
    .sidebar-action-btn {
        background: transparent;
        border: 1px solid rgba(255,255,255,0.3);
        border-radius: 6px;
        padding: 8px 12px;
        color: white;
        font-size: 0.85rem;
        cursor: pointer;
        transition: all 0.2s;
        margin: 4px;
    }
    .sidebar-action-btn:hover {
        background: rgba(255,255,255,0.1);
        border-color: rgba(255,255,255,0.5);
    }
</style>
""", unsafe_allow_html=True)


# =============================================================================
# ERLANG C CALCULATOR
# =============================================================================
class ErlangC:
    """Erlang C calculator for contact center staffing."""

    @staticmethod
    def factorial(n: int) -> float:
        """Calculate factorial using gamma function for large numbers."""
        return special.gamma(n + 1)

    @staticmethod
    def erlang_c_probability(agents: int, traffic_intensity: float) -> float:
        """
        Calculate Erlang C probability (probability of waiting).
        """
        if agents <= traffic_intensity:
            return 1.0

        sum_term = sum(
            (traffic_intensity ** k) / ErlangC.factorial(k)
            for k in range(agents)
        )

        last_term = (traffic_intensity ** agents) / ErlangC.factorial(agents)
        last_term *= agents / (agents - traffic_intensity)

        ec = last_term / (sum_term + last_term)
        return ec

    @staticmethod
    def service_level(agents: int, traffic_intensity: float,
                      aht_seconds: float, target_time: float) -> float:
        """Calculate service level (% of calls answered within target time)."""
        if agents <= traffic_intensity:
            return 0.0

        ec = ErlangC.erlang_c_probability(agents, traffic_intensity)
        exponent = -((agents - traffic_intensity) * target_time) / aht_seconds
        sl = 1 - (ec * math.exp(exponent))

        return max(0.0, min(1.0, sl))

    @staticmethod
    def agents_required(call_volume: float, aht_seconds: float,
                       interval_minutes: float, target_sl: float,
                       target_time: float) -> int:
        """Calculate agents required to meet service level target."""
        interval_seconds = interval_minutes * 60
        call_rate = call_volume / interval_seconds
        traffic_intensity = call_rate * aht_seconds

        agents = max(1, int(traffic_intensity) + 1)
        low, high = agents, agents * 3

        while low < high:
            mid = (low + high) // 2
            sl = ErlangC.service_level(mid, traffic_intensity, aht_seconds, target_time)

            if sl >= target_sl:
                high = mid
            else:
                low = mid + 1

        return low


# =============================================================================
# DATA CLASSES
# =============================================================================
@dataclass
class ChannelVolume:
    """Volume data for a single channel."""
    name: str
    monthly_volume: int
    aht_minutes: float
    concurrency: float = 1.0

    @property
    def aht_seconds(self) -> float:
        return self.aht_minutes * 60


@dataclass
class Location:
    """Geographic location with rate information."""
    name: str
    base_hourly_rate: float
    currency: str
    shift_differential_percent: float = 0.0
    cola_year1: float = 0.0
    cola_year2: float = 0.0
    cola_year3: float = 0.0


# =============================================================================
# SESSION STATE INITIALIZATION
# =============================================================================
def init_session_state():
    """Initialize all session state variables."""

    # Rate Card
    if 'rate_card' not in st.session_state:
        st.session_state.rate_card = None
        st.session_state.rate_card_loaded = False

    # Volume & Workload
    if 'channels' not in st.session_state:
        st.session_state.channels = {
            'Voice': {'volume': 50000, 'aht': 6.0, 'concurrency': 1.0},
            'Email': {'volume': 20000, 'aht': 8.0, 'concurrency': 1.0},
            'Chat': {'volume': 30000, 'aht': 12.0, 'concurrency': 2.0},
            'Social': {'volume': 5000, 'aht': 10.0, 'concurrency': 1.5},
            'Back Office': {'volume': 10000, 'aht': 15.0, 'concurrency': 1.0}
        }

    # Complexity Multipliers (affects AHT)
    if 'complexity_multipliers' not in st.session_state:
        st.session_state.complexity_multipliers = {
            'L1': 0.8,   # Simple inquiries, scripted
            'L2': 1.0,   # Standard handling (baseline)
            'L3': 1.25,  # Moderate complexity
            'L4': 1.5,   # Complex, multi-step
            'L5': 2.0    # Expert level, exceptions
        }

    # Channel Mapping (which channels to include for each type)
    if 'channel_mapping' not in st.session_state:
        st.session_state.channel_mapping = {
            'Voice': ['Voice'],
            'Non-Voice': ['Email', 'Chat', 'Social'],
            'Email': ['Email'],
            'Chat': ['Chat'],
            'Back Office': ['Back Office']
        }

    if 'peak_distribution' not in st.session_state:
        st.session_state.peak_distribution = {
            'peak_percent': 70,
            'peak_hours': 10,
            'off_peak_hours': 6
        }

    if 'seasonality' not in st.session_state:
        st.session_state.seasonality = {
            'Q1': 0.9, 'Q2': 1.0, 'Q3': 1.1, 'Q4': 1.2
        }

    # Staffing & Operations
    if 'operations' not in st.session_state:
        st.session_state.operations = {
            'target_sl': 80,
            'target_time': 20,
            'operating_hours': 16,
            'operating_days': 7,
            'shrinkage': 30,
            'absenteeism': 8,
            'occupancy_target': 85
        }

    # Locations
    if 'locations' not in st.session_state:
        st.session_state.locations = [
            {'name': 'Onshore US', 'rate': 25.0, 'currency': 'USD',
             'shift_diff': 15, 'cola': [3.0, 3.0, 3.0, 3.0, 3.0], 'allocation': 20},
            {'name': 'Nearshore LATAM', 'rate': 12.0, 'currency': 'USD',
             'shift_diff': 10, 'cola': [4.0, 4.0, 4.0, 4.0, 4.0], 'allocation': 30},
            {'name': 'Offshore India', 'rate': 8.0, 'currency': 'USD',
             'shift_diff': 5, 'cola': [5.0, 5.0, 5.0, 5.0, 5.0], 'allocation': 50}
        ]

    # Pyramid Structure
    if 'pyramid' not in st.session_state:
        st.session_state.pyramid = {
            'tl_ratio': 15,
            'mgr_ratio': 5,
            'qa_ratio': 20,
            'seat_util': 85
        }

    # Transition
    if 'transition' not in st.session_state:
        st.session_state.transition = {
            'kt_months': 2,
            'training_weeks': 4,
            'ramp_months': 3,
            'ramp_curve': [50, 75, 90, 100],
            'dual_run_weeks': 2,
            'transition_team_cost': 50000
        }

    # Support Costs
    if 'support' not in st.session_state:
        st.session_state.support = {
            'it_overhead': 5.0,
            'hr_overhead': 3.0,
            'finance_overhead': 2.0,
            'wfm_ratio': 50,
            'wfm_salary': 4000,
            'quality_ratio': 25,
            'quality_salary': 3500,
            'training_ratio': 40,
            'training_salary': 3500
        }

    # Contract Terms
    if 'contract' not in st.session_state:
        st.session_state.contract = {
            'duration_years': 3,
            'volume_commitment': 90,
            'rate_escalation': 3.0,
            'payment_terms': 30,
            'margin_percent': 15
        }

    # Client Info
    if 'client_info' not in st.session_state:
        st.session_state.client_info = {
            'client_name': 'Client Name',
            'project_name': 'Contact Center Outsourcing',
            'prepared_by': '',
            'version': '1.0'
        }

    # Project Details (Salesforce reference fields)
    if 'project_details' not in st.session_state:
        st.session_state.project_details = {
            'salesforce_id': '',
            'pricing_request_id': '',
            'opportunity_id': '',
            'opportunity_name': '',
            'opportunity_owner': '',
            'stage': 'Prospecting',
            'business_line': 'BPO',
            'industry': 'Banking & Financial Services',
            'sub_industry': '',
            'capability_unit': '',
            'line_item': '',
            'delivery_location': 'Offshore India',
            'delivery_city': '',
            'channel_type': 'Voice',
            'complexity': 'L1'
        }

    # Enhanced Staffing Fields
    if 'enhanced_staffing' not in st.session_state:
        st.session_state.enhanced_staffing = {
            'paid_absence': 13.0,
            'unplanned_absence': 2.0,
            'attrition_percent': 4.3,
            'service_credit': 0.0,
            'contingency': 0.0,
            'cola_enabled': True
        }

    # Enhanced Pyramid (13 roles)
    if 'enhanced_pyramid' not in st.session_state:
        st.session_state.enhanced_pyramid = {
            'tl_span': 18,
            'am_span': 10000000,
            'ops_manager_span': 120,
            'sr_manager_span': 10000000,
            'dgm_ad_span': 480,
            'gm_director_span': 960,
            'avp_vp_span': 10000000,
            'sme_span': 10000000,
            'qa_span': 40,
            'trainer_span': 75,
            'rta_wfm_span': 100,
            'transition_resource_span': 100,
            'pex_resource_span': 400
        }

    # Billing Configuration
    if 'billing_config' not in st.session_state:
        st.session_state.billing_config = {
            'pricing_model': 'FTE',
            'billable_units': 'Productive Hours',
            'support_billable': False,
            'tl_billable': False,
            'qa_billable': False,
            'trainer_billable': False,
            'billing_currency': 'USD',
            'training_billable': False,
            'training_rate_percent': 100,
            'yoy_indexation': True
        }

    # Enhanced Transition
    if 'enhanced_transition' not in st.session_state:
        st.session_state.enhanced_transition = {
            'preprocess_weeks': 2,
            'process_weeks': 4,
            'preprocess_yield': 100,
            'process_yield': 85
        }

    # Line Items - Multiple Channel + Complexity combinations per deal
    if 'line_items' not in st.session_state:
        st.session_state.line_items = [
            {
                'id': 1,
                'name': 'Voice L1 - Simple Inquiries',
                'channel': 'Voice',
                'complexity': 'L1',
                'volume': 50000,
                'base_aht': 5.0,
                'concurrency': 1.0
            }
        ]

    # Line Items View Mode ('list' or 'matrix')
    if 'line_items_view_mode' not in st.session_state:
        st.session_state.line_items_view_mode = 'list'

    # Matrix View Data Structures
    if 'matrix_volumes' not in st.session_state:
        # Default all combinations to 0
        st.session_state.matrix_volumes = {}
        for channel in ['Voice', 'Chat', 'Email', 'Back Office', 'Social']:
            for complexity in ['L1', 'L2', 'L3', 'L4', 'L5']:
                st.session_state.matrix_volumes[(channel, complexity)] = 0
        # Set initial values from default line item
        st.session_state.matrix_volumes[('Voice', 'L1')] = 50000

    if 'matrix_base_aht' not in st.session_state:
        st.session_state.matrix_base_aht = {
            'Voice': 5.0,
            'Chat': 8.0,
            'Email': 10.0,
            'Back Office': 15.0,
            'Social': 8.0
        }

    if 'matrix_concurrency' not in st.session_state:
        st.session_state.matrix_concurrency = {
            'Voice': 1.0,
            'Chat': 2.0,
            'Email': 1.0,
            'Back Office': 1.0,
            'Social': 1.5
        }

    # Scenarios for comparison
    if 'scenarios' not in st.session_state:
        st.session_state.scenarios = {
            'saved': [],
            'comparison': []
        }


# =============================================================================
# RATE CARD FUNCTIONS
# =============================================================================
def parse_rate_card(uploaded_file) -> Dict:
    """Parse uploaded rate card Excel file with enhanced column extraction."""
    try:
        # Read all sheets
        xl = pd.ExcelFile(uploaded_file)
        rate_card_data = {}

        # Helper function to find column by multiple possible names
        def find_column(df_cols, possible_names):
            for name in possible_names:
                for col in df_cols:
                    if name in col.lower():
                        return col
            return None

        # Try to find location/rate data
        for sheet_name in xl.sheet_names:
            df = pd.read_excel(uploaded_file, sheet_name=sheet_name)

            # Look for common column patterns
            df.columns = df.columns.str.strip().str.lower()
            all_cols = list(df.columns)

            # Check for location rates
            if any(col in df.columns for col in ['location', 'geography', 'site', 'region']):
                location_col = next(col for col in df.columns
                                   if col in ['location', 'geography', 'site', 'region'])

                # Look for rate columns
                rate_col = find_column(all_cols, ['rate', 'hourly', 'cost', 'price'])

                # Look for optional columns
                currency_col = find_column(all_cols, ['currency', 'curr', 'ccy'])
                shift_diff_col = find_column(all_cols, ['shift', 'differential', 'shift_diff', 'shift differential'])
                allocation_col = find_column(all_cols, ['allocation', 'alloc', 'percent', '%'])

                # Look for COLA columns (year 1-5)
                cola_cols = []
                for i in range(1, 6):
                    cola_col = find_column(all_cols, [f'cola{i}', f'cola {i}', f'cola_y{i}', f'cola year {i}', f'y{i} cola'])
                    if cola_col:
                        cola_cols.append(cola_col)

                if rate_col:
                    # Build list of columns to extract
                    cols_to_extract = [location_col, rate_col]
                    if currency_col:
                        cols_to_extract.append(currency_col)
                    if shift_diff_col:
                        cols_to_extract.append(shift_diff_col)
                    if allocation_col:
                        cols_to_extract.append(allocation_col)
                    cols_to_extract.extend(cola_cols)

                    rate_card_data['locations'] = df[cols_to_extract].dropna(subset=[location_col, rate_col])
                    rate_card_data['column_mapping'] = {
                        'location': location_col,
                        'rate': rate_col,
                        'currency': currency_col,
                        'shift_diff': shift_diff_col,
                        'allocation': allocation_col,
                        'cola_cols': cola_cols
                    }

            # Check for role-based rates
            if any(col in df.columns for col in ['role', 'position', 'title', 'designation']):
                role_col = next(col for col in df.columns
                               if col in ['role', 'position', 'title', 'designation'])

                rate_cols = [col for col in df.columns
                            if any(term in col for term in ['rate', 'hourly', 'cost', 'salary'])]

                if rate_cols:
                    rate_card_data['roles'] = df[[role_col] + rate_cols].dropna()

        return rate_card_data

    except Exception as e:
        st.error(f"Error parsing rate card: {str(e)}")
        return {}


def apply_rate_card_to_locations(rate_card_data: Dict):
    """Apply rate card data to location configuration with enhanced field extraction."""
    if 'locations' in rate_card_data:
        df = rate_card_data['locations']
        col_mapping = rate_card_data.get('column_mapping', {})
        new_locations = []

        # Get column names from mapping
        location_col = col_mapping.get('location')
        rate_col = col_mapping.get('rate')
        currency_col = col_mapping.get('currency')
        shift_diff_col = col_mapping.get('shift_diff')
        allocation_col = col_mapping.get('allocation')
        cola_cols = col_mapping.get('cola_cols', [])

        for _, row in df.iterrows():
            # Required fields
            location_name = str(row[location_col]) if location_col else str(row.iloc[0])
            rate = float(row[rate_col]) if rate_col and pd.notna(row.get(rate_col)) else (float(row.iloc[1]) if len(row) > 1 else 10.0)

            # Optional fields with defaults
            currency = str(row[currency_col]).upper() if currency_col and pd.notna(row.get(currency_col)) else 'USD'
            if currency not in ['USD', 'EUR', 'GBP', 'INR', 'PHP', 'MXN']:
                currency = 'USD'

            shift_diff = float(row[shift_diff_col]) if shift_diff_col and pd.notna(row.get(shift_diff_col)) else 10.0

            allocation = float(row[allocation_col]) if allocation_col and pd.notna(row.get(allocation_col)) else round(100 / len(df), 0)

            # Extract COLA values (default 3% for each year)
            cola_values = []
            for i, cola_col in enumerate(cola_cols):
                if cola_col and pd.notna(row.get(cola_col)):
                    cola_values.append(float(row[cola_col]))
                else:
                    cola_values.append(3.0)

            # Fill remaining years with default 3%
            while len(cola_values) < 5:
                cola_values.append(3.0)

            new_locations.append({
                'name': location_name,
                'rate': rate,
                'currency': currency,
                'shift_diff': shift_diff,
                'cola': cola_values[:5],  # Ensure only 5 years
                'allocation': allocation
            })

        if new_locations:
            st.session_state.locations = new_locations
            st.session_state.rate_card_loaded = True

            # Store which fields came from rate card vs defaults
            st.session_state.rate_card_fields = {
                'currency': currency_col is not None,
                'shift_diff': shift_diff_col is not None,
                'allocation': allocation_col is not None,
                'cola': len(cola_cols) > 0
            }


# =============================================================================
# CALCULATION ENGINE
# =============================================================================
def calculate_base_fte(channels: Dict, operations: Dict) -> Dict:
    """Calculate base FTE requirements using Line Items approach.

    Now uses line_items from session state instead of the old channel-based approach.
    Each line item has its own channel, complexity, volume, and AHT.
    """

    results = {}
    total_fte = 0
    line_item_results = []

    # Get complexity multipliers
    complexity_multipliers = st.session_state.get('complexity_multipliers', {
        'L1': 0.8, 'L2': 1.0, 'L3': 1.25, 'L4': 1.5, 'L5': 2.0
    })

    # Get line items from session state
    line_items = st.session_state.get('line_items', [])

    # Calculate FTE for each line item
    for item in line_items:
        if item['volume'] == 0:
            continue

        channel = item['channel']
        complexity = item['complexity']
        monthly_volume = item['volume']
        base_aht_minutes = item['base_aht']
        concurrency = item.get('concurrency', 1.0)

        # Apply complexity multiplier to AHT
        complexity_multiplier = complexity_multipliers.get(complexity, 1.0)
        aht_minutes = base_aht_minutes * complexity_multiplier

        daily_volume = monthly_volume / 30
        op_hours = operations['operating_hours']

        peak_pct = st.session_state.peak_distribution['peak_percent'] / 100
        peak_hours = st.session_state.peak_distribution['peak_hours']

        peak_volume_per_hour = (daily_volume * peak_pct) / peak_hours if peak_hours > 0 else 0
        interval_volume = peak_volume_per_hour / 2

        if channel == 'Voice':
            agents_needed = ErlangC.agents_required(
                call_volume=interval_volume,
                aht_seconds=aht_minutes * 60,
                interval_minutes=30,
                target_sl=operations['target_sl'] / 100,
                target_time=operations['target_time']
            )
        else:
            workload_minutes = interval_volume * aht_minutes
            available_minutes = 30 * (operations['occupancy_target'] / 100)
            agents_needed = math.ceil(workload_minutes / (available_minutes * concurrency)) if available_minutes * concurrency > 0 else 0

        shrinkage = operations['shrinkage'] / 100

        # Use enhanced absence fields if available
        enhanced = st.session_state.get('enhanced_staffing', {})
        paid_absence = enhanced.get('paid_absence', operations['absenteeism']) / 100
        unplanned_absence = enhanced.get('unplanned_absence', 0) / 100
        total_absence = paid_absence + unplanned_absence

        # Add contingency if configured
        contingency = enhanced.get('contingency', 0) / 100

        productive_factor = 1 - shrinkage - total_absence - contingency
        scheduled_fte = agents_needed / productive_factor if productive_factor > 0 else agents_needed

        op_days = operations['operating_days']
        fte_per_week = scheduled_fte * (op_days / 5)

        line_item_result = {
            'id': item['id'],
            'name': item['name'],
            'channel': channel,
            'complexity': complexity,
            'monthly_volume': monthly_volume,
            'daily_volume': daily_volume,
            'peak_interval_volume': interval_volume,
            'base_aht': base_aht_minutes,
            'effective_aht': aht_minutes,
            'complexity_multiplier': complexity_multiplier,
            'concurrency': concurrency,
            'agents_required': agents_needed,
            'scheduled_fte': round(scheduled_fte, 1),
            'weekly_fte': round(fte_per_week, 1),
            'active': True
        }

        line_item_results.append(line_item_result)
        total_fte += fte_per_week

        # Also add to results by channel for backward compatibility
        if channel not in results:
            results[channel] = {
                'monthly_volume': 0,
                'daily_volume': 0,
                'peak_interval_volume': 0,
                'base_aht': base_aht_minutes,
                'effective_aht': aht_minutes,
                'complexity_multiplier': complexity_multiplier,
                'agents_required': 0,
                'scheduled_fte': 0,
                'weekly_fte': 0,
                'active': True
            }

        # Aggregate by channel
        results[channel]['monthly_volume'] += monthly_volume
        results[channel]['daily_volume'] += daily_volume
        results[channel]['peak_interval_volume'] += interval_volume
        results[channel]['agents_required'] += agents_needed
        results[channel]['scheduled_fte'] += round(scheduled_fte, 1)
        results[channel]['weekly_fte'] += round(fte_per_week, 1)

    # Add inactive channels for backward compatibility
    for ch in ['Voice', 'Email', 'Chat', 'Social', 'Back Office']:
        if ch not in results:
            results[ch] = {
                'monthly_volume': 0,
                'daily_volume': 0,
                'peak_interval_volume': 0,
                'agents_required': 0,
                'scheduled_fte': 0,
                'weekly_fte': 0,
                'active': False
            }

    results['total_base_fte'] = round(total_fte, 1)
    results['line_items'] = line_item_results
    results['line_item_count'] = len(line_item_results)
    return results


def calculate_pyramid_fte(base_fte: float, pyramid: Dict) -> Dict:
    """Calculate support staff based on enhanced pyramid ratios (13 roles)."""

    # Get enhanced pyramid settings if available
    enhanced = st.session_state.get('enhanced_pyramid', {})

    # Operations Leadership
    team_leads = math.ceil(base_fte / enhanced.get('tl_span', pyramid['tl_ratio']))
    ops_managers = math.ceil(base_fte / enhanced.get('ops_manager_span', 120))
    dgm_ad = math.ceil(base_fte / enhanced.get('dgm_ad_span', 480))
    gm_director = math.ceil(base_fte / enhanced.get('gm_director_span', 960))

    # Quality & Training (from support ratios)
    qa_specialists = math.ceil(base_fte / enhanced.get('qa_span', pyramid['qa_ratio']))
    trainers = math.ceil(base_fte / enhanced.get('trainer_span', 75))
    wfm_rta = math.ceil(base_fte / enhanced.get('rta_wfm_span', 100))

    # Specialized Resources
    transition_resources = math.ceil(base_fte / enhanced.get('transition_resource_span', 100))
    pex_resources = math.ceil(base_fte / enhanced.get('pex_resource_span', 400))

    # Legacy fields for backward compatibility
    managers = ops_managers
    senior_mgmt = dgm_ad + gm_director

    total_ops = team_leads + ops_managers + dgm_ad + gm_director
    total_support = qa_specialists + trainers + wfm_rta + transition_resources + pex_resources
    total_fte = base_fte + total_ops + total_support

    return {
        'agents': base_fte,
        'team_leads': team_leads,
        'ops_managers': ops_managers,
        'dgm_ad': dgm_ad,
        'gm_director': gm_director,
        'qa_specialists': qa_specialists,
        'trainers': trainers,
        'wfm_rta': wfm_rta,
        'transition_resources': transition_resources,
        'pex_resources': pex_resources,
        # Legacy fields
        'managers': managers,
        'senior_management': senior_mgmt,
        'total_ops_leadership': total_ops,
        'total_support': total_support,
        'total_fte': total_fte
    }


def calculate_support_staff(base_fte: float, support: Dict) -> Dict:
    """Calculate support function staff."""

    wfm_staff = math.ceil(base_fte / support['wfm_ratio'])
    quality_staff = math.ceil(base_fte / support['quality_ratio'])
    training_staff = math.ceil(base_fte / support['training_ratio'])

    return {
        'wfm': {'count': wfm_staff, 'cost': wfm_staff * support['wfm_salary']},
        'quality': {'count': quality_staff, 'cost': quality_staff * support['quality_salary']},
        'training': {'count': training_staff, 'cost': training_staff * support['training_salary']},
        'total_support_staff': wfm_staff + quality_staff + training_staff
    }


def calculate_location_costs(pyramid_result: Dict, locations: List[Dict],
                            support: Dict, year: int = 1) -> Dict:
    """Calculate costs by location with COLA adjustments."""

    results = {}
    total_monthly_cost = 0

    for loc in locations:
        allocation = loc['allocation'] / 100
        fte_at_location = pyramid_result['total_fte'] * allocation

        cola_index = min(year - 1, len(loc['cola']) - 1)
        cola_factor = 1.0
        for i in range(year):
            if i < len(loc['cola']):
                cola_factor *= (1 + loc['cola'][i] / 100)

        adjusted_rate = loc['rate'] * cola_factor
        monthly_hours = 173.33

        base_labor = fte_at_location * adjusted_rate * monthly_hours
        shift_diff_cost = base_labor * (loc['shift_diff'] / 100) * 0.3

        overhead_cost = base_labor * (
            support['it_overhead'] +
            support['hr_overhead'] +
            support['finance_overhead']
        ) / 100

        total_location_cost = base_labor + shift_diff_cost + overhead_cost

        results[loc['name']] = {
            'fte': round(fte_at_location, 1),
            'hourly_rate': round(adjusted_rate, 2),
            'base_labor': round(base_labor, 2),
            'shift_differential': round(shift_diff_cost, 2),
            'overhead': round(overhead_cost, 2),
            'total_monthly': round(total_location_cost, 2)
        }

        total_monthly_cost += total_location_cost

    results['total_monthly_cost'] = round(total_monthly_cost, 2)
    return results


def calculate_transition_costs(pyramid_result: Dict, transition: Dict,
                               locations: List[Dict]) -> Dict:
    """Calculate one-time transition and ramp costs."""

    base_fte = pyramid_result['agents']
    kt_cost = transition['transition_team_cost'] * transition['kt_months']

    avg_rate = sum(loc['rate'] * loc['allocation'] / 100 for loc in locations)
    training_weeks = transition['training_weeks']
    training_fte_cost = base_fte * avg_rate * 40 * training_weeks

    ramp_months = transition['ramp_months']
    ramp_curve = [p / 100 for p in transition['ramp_curve']]

    monthly_labor = base_fte * avg_rate * 173.33
    ramp_cost = 0
    for i in range(ramp_months):
        if i < len(ramp_curve):
            productivity = ramp_curve[i]
            ramp_cost += monthly_labor * (1 - productivity)

    dual_run_cost = transition['transition_team_cost'] * (transition['dual_run_weeks'] / 4)

    return {
        'kt_cost': round(kt_cost, 2),
        'training_cost': round(training_fte_cost, 2),
        'ramp_cost': round(ramp_cost, 2),
        'dual_run_cost': round(dual_run_cost, 2),
        'total_transition': round(kt_cost + training_fte_cost + ramp_cost + dual_run_cost, 2)
    }


def calculate_full_pricing(year: int = 1) -> Dict:
    """Calculate complete pricing breakdown."""

    base_results = calculate_base_fte(
        st.session_state.channels,
        st.session_state.operations
    )

    pyramid_results = calculate_pyramid_fte(
        base_results['total_base_fte'],
        st.session_state.pyramid
    )

    support_results = calculate_support_staff(
        base_results['total_base_fte'],
        st.session_state.support
    )

    location_costs = calculate_location_costs(
        pyramid_results,
        st.session_state.locations,
        st.session_state.support,
        year
    )

    transition_costs = calculate_transition_costs(
        pyramid_results,
        st.session_state.transition,
        st.session_state.locations
    ) if year == 1 else {'total_transition': 0, 'kt_cost': 0, 'training_cost': 0,
                         'ramp_cost': 0, 'dual_run_cost': 0}

    support_monthly = (
        support_results['wfm']['cost'] +
        support_results['quality']['cost'] +
        support_results['training']['cost']
    )

    monthly_operating = location_costs['total_monthly_cost'] + support_monthly
    annual_operating = monthly_operating * 12

    margin = st.session_state.contract['margin_percent'] / 100
    annual_with_margin = annual_operating * (1 + margin)

    if year == 1:
        annual_with_margin += transition_costs['total_transition']

    # Calculate gross profit
    gross_profit = annual_with_margin - annual_operating
    if year == 1:
        gross_profit -= transition_costs['total_transition']

    return {
        'base_fte': base_results,
        'pyramid': pyramid_results,
        'support_staff': support_results,
        'location_costs': location_costs,
        'transition_costs': transition_costs,
        'support_monthly': round(support_monthly, 2),
        'monthly_operating': round(monthly_operating, 2),
        'annual_operating': round(annual_operating, 2),
        'annual_with_margin': round(annual_with_margin, 2),
        'gross_profit': round(gross_profit, 2),
        'year': year
    }


def generate_multi_year_financials() -> pd.DataFrame:
    """Generate multi-year P&L / Cash flow statement."""

    years = st.session_state.contract['duration_years']
    data = []

    for year in range(1, years + 1):
        pricing = calculate_full_pricing(year)

        # Use line items for volume calculation
        line_items = st.session_state.get('line_items', [])
        total_volume = sum(item['volume'] for item in line_items if item['volume'] > 0) * 12
        cost_per_contact = pricing['annual_operating'] / total_volume if total_volume > 0 else 0
        price_per_contact = pricing['annual_with_margin'] / total_volume if total_volume > 0 else 0

        data.append({
            'Year': year,
            'Total FTE': pricing['pyramid']['total_fte'],
            'Annual Contacts': total_volume,
            'Revenue': pricing['annual_with_margin'],
            'Direct Labor Cost': pricing['location_costs']['total_monthly_cost'] * 12,
            'Support Costs': pricing['support_monthly'] * 12,
            'Transition Costs': pricing['transition_costs']['total_transition'],
            'Total Operating Cost': pricing['annual_operating'] + pricing['transition_costs']['total_transition'],
            'Gross Profit': pricing['gross_profit'],
            'Gross Margin %': (pricing['gross_profit'] / pricing['annual_with_margin'] * 100) if pricing['annual_with_margin'] > 0 else 0,
            'Cost per Contact': cost_per_contact,
            'Price per Contact': price_per_contact
        })

    return pd.DataFrame(data)


# =============================================================================
# EXCEL EXPORT FUNCTIONS
# =============================================================================
def generate_excel_report() -> BytesIO:
    """Generate comprehensive Excel report for client."""

    output = BytesIO()

    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        # Sheet 1: Executive Summary (Enhanced)
        years_data = []
        for year in range(1, st.session_state.contract['duration_years'] + 1):
            years_data.append(calculate_full_pricing(year))

        # Get project details
        project = st.session_state.get('project_details', {})

        summary_data = {
            'Metric': [
                'Client Name',
                'Project Name',
                'Opportunity ID',
                'Salesforce ID',
                'Business Line',
                'Industry',
                'Delivery Location',
                'Channel Type',
                'Complexity Level',
                'Contract Duration (Years)',
                'Total Contract Value',
                'Average Annual Value',
                'Total FTE Required',
                'Blended Hourly Rate',
                'Target Service Level',
                'Pricing Model',
                'Target Margin %'
            ],
            'Value': [
                st.session_state.client_info['client_name'],
                st.session_state.client_info['project_name'],
                project.get('opportunity_id', ''),
                project.get('salesforce_id', ''),
                project.get('business_line', 'BPO'),
                project.get('industry', ''),
                project.get('delivery_location', ''),
                project.get('channel_type', 'Voice'),
                project.get('complexity', 'L1'),
                st.session_state.contract['duration_years'],
                f"${sum(y['annual_with_margin'] for y in years_data):,.0f}",
                f"${sum(y['annual_with_margin'] for y in years_data) / len(years_data):,.0f}",
                years_data[0]['pyramid']['total_fte'],
                f"${sum(loc['rate'] * loc['allocation'] / 100 for loc in st.session_state.locations):.2f}",
                f"{st.session_state.operations['target_sl']}% in {st.session_state.operations['target_time']}s",
                st.session_state.get('billing_config', {}).get('pricing_model', 'FTE'),
                f"{st.session_state.contract['margin_percent']}%"
            ]
        }
        pd.DataFrame(summary_data).to_excel(writer, sheet_name='Executive Summary', index=False)

        # Sheet 2: Key Drivers
        drivers_data = {
            'Driver Category': [],
            'Driver': [],
            'Value': [],
            'Unit': []
        }

        # Volume drivers
        for channel, data in st.session_state.channels.items():
            drivers_data['Driver Category'].append('Volume')
            drivers_data['Driver'].append(f'{channel} Monthly Volume')
            drivers_data['Value'].append(data['volume'])
            drivers_data['Unit'].append('contacts/month')

            drivers_data['Driver Category'].append('Volume')
            drivers_data['Driver'].append(f'{channel} AHT')
            drivers_data['Value'].append(data['aht'])
            drivers_data['Unit'].append('minutes')

        # Operational drivers
        ops = st.session_state.operations
        drivers_data['Driver Category'].extend(['Operations'] * 5)
        drivers_data['Driver'].extend(['Service Level Target', 'Target Answer Time', 'Shrinkage', 'Absenteeism', 'Operating Hours'])
        drivers_data['Value'].extend([ops['target_sl'], ops['target_time'], ops['shrinkage'], ops['absenteeism'], ops['operating_hours']])
        drivers_data['Unit'].extend(['%', 'seconds', '%', '%', 'hours/day'])

        # Pyramid drivers
        pyr = st.session_state.pyramid
        drivers_data['Driver Category'].extend(['Pyramid'] * 3)
        drivers_data['Driver'].extend(['Agents per Team Lead', 'TLs per Manager', 'Agents per QA'])
        drivers_data['Value'].extend([pyr['tl_ratio'], pyr['mgr_ratio'], pyr['qa_ratio']])
        drivers_data['Unit'].extend(['ratio', 'ratio', 'ratio'])

        pd.DataFrame(drivers_data).to_excel(writer, sheet_name='Key Drivers', index=False)

        # Sheet 3: Assumptions
        assumptions = {
            'Category': [],
            'Assumption': [],
            'Value': [],
            'Notes': []
        }

        # Add assumptions
        assumptions['Category'].extend(['Staffing'] * 4)
        assumptions['Assumption'].extend([
            'Monthly working hours per FTE',
            'Peak volume distribution',
            'Shift differential application',
            'Days per month'
        ])
        assumptions['Value'].extend(['173.33', f"{st.session_state.peak_distribution['peak_percent']}%", '30% of staff', '30'])
        assumptions['Notes'].extend([
            'Standard 40-hour week average',
            'Volume during peak hours',
            'Percentage on shift differential',
            'For volume calculations'
        ])

        assumptions['Category'].extend(['Financial'] * 3)
        assumptions['Assumption'].extend([
            'COLA increases',
            'Rate escalation',
            'Payment terms'
        ])
        assumptions['Value'].extend([
            'Per location config',
            f"{st.session_state.contract['rate_escalation']}% annually",
            f"Net {st.session_state.contract['payment_terms']} days"
        ])
        assumptions['Notes'].extend([
            'Cost of living adjustments by year',
            'Annual price increase',
            'Invoice payment terms'
        ])

        pd.DataFrame(assumptions).to_excel(writer, sheet_name='Assumptions', index=False)

        # Sheet 4: Multi-Year P&L
        pnl_df = generate_multi_year_financials()
        pnl_df.to_excel(writer, sheet_name='Multi-Year P&L', index=False)

        # Sheet 5: FTE Breakdown (Enhanced with all 13 roles)
        current = years_data[0]
        fte_data = {
            'Role': ['Agents', 'Team Leaders', 'Ops Managers', 'DGM/AD', 'GM/Director',
                    'QA Specialists', 'Trainers', 'WFM/RTA', 'Transition Resources', 'PEx Resources'],
            'Headcount': [
                current['pyramid']['agents'],
                current['pyramid']['team_leads'],
                current['pyramid'].get('ops_managers', current['pyramid']['managers']),
                current['pyramid'].get('dgm_ad', 0),
                current['pyramid'].get('gm_director', 0),
                current['pyramid']['qa_specialists'],
                current['pyramid'].get('trainers', current['support_staff']['training']['count']),
                current['pyramid'].get('wfm_rta', current['support_staff']['wfm']['count']),
                current['pyramid'].get('transition_resources', 0),
                current['pyramid'].get('pex_resources', 0)
            ],
            'Category': ['Production', 'Operations', 'Operations', 'Leadership', 'Leadership',
                        'Quality', 'Training', 'WFM', 'Transition', 'Process Excellence']
        }
        pd.DataFrame(fte_data).to_excel(writer, sheet_name='FTE Breakdown', index=False)

        # Sheet 6: Location Costs
        loc_data = []
        for loc_name, loc_info in current['location_costs'].items():
            if loc_name != 'total_monthly_cost':
                loc_data.append({
                    'Location': loc_name,
                    'FTE': loc_info['fte'],
                    'Hourly Rate': loc_info['hourly_rate'],
                    'Monthly Base Labor': loc_info['base_labor'],
                    'Shift Differential': loc_info['shift_differential'],
                    'Overhead': loc_info['overhead'],
                    'Total Monthly': loc_info['total_monthly']
                })
        pd.DataFrame(loc_data).to_excel(writer, sheet_name='Location Costs', index=False)

        # Sheet 7: Transition Costs
        trans = current['transition_costs']
        trans_data = {
            'Cost Component': ['Knowledge Transfer', 'Training', 'Ramp Period', 'Dual Running', 'Total'],
            'Amount': [trans['kt_cost'], trans['training_cost'], trans['ramp_cost'],
                      trans['dual_run_cost'], trans['total_transition']]
        }
        pd.DataFrame(trans_data).to_excel(writer, sheet_name='Transition Costs', index=False)

        # Sheet 8: Pricing by Year
        pricing_detail = []
        for year_data in years_data:
            year = year_data['year']
            pricing_detail.append({
                'Year': year,
                'Monthly Operating Cost': year_data['monthly_operating'],
                'Annual Operating Cost': year_data['annual_operating'],
                'Transition Cost': year_data['transition_costs']['total_transition'],
                'Margin Amount': year_data['annual_with_margin'] - year_data['annual_operating'] - year_data['transition_costs']['total_transition'],
                'Annual Revenue': year_data['annual_with_margin']
            })
        pd.DataFrame(pricing_detail).to_excel(writer, sheet_name='Pricing by Year', index=False)

        # Sheet 9: Line Items Detail
        line_items = st.session_state.get('line_items', [])
        complexity_multipliers = st.session_state.get('complexity_multipliers', {})

        line_items_data = []
        for item in line_items:
            if item['volume'] > 0:
                multiplier = complexity_multipliers.get(item['complexity'], 1.0)
                effective_aht = item['base_aht'] * multiplier
                line_items_data.append({
                    'Line Item': item['name'],
                    'Channel': item['channel'],
                    'Complexity': item['complexity'],
                    'Complexity Multiplier': multiplier,
                    'Monthly Volume': item['volume'],
                    'Base AHT (min)': item['base_aht'],
                    'Effective AHT (min)': effective_aht,
                    'Concurrency': item.get('concurrency', 1.0)
                })

        if line_items_data:
            pd.DataFrame(line_items_data).to_excel(writer, sheet_name='Line Items', index=False)
        else:
            pd.DataFrame({'Message': ['No line items configured']}).to_excel(writer, sheet_name='Line Items', index=False)

        # Sheet 10: Channel Summary (aggregated from line items)
        channel_data = []
        for channel, data in current['base_fte'].items():
            if channel not in ['total_base_fte', 'line_items', 'line_item_count'] and isinstance(data, dict):
                if data.get('active', False) or data.get('monthly_volume', 0) > 0:
                    channel_data.append({
                        'Channel': channel,
                        'Monthly Volume': data.get('monthly_volume', 0),
                        'Daily Volume': round(data.get('daily_volume', 0), 0),
                        'Agents Required': data.get('agents_required', 0),
                        'Scheduled FTE': data.get('scheduled_fte', 0)
                    })
        pd.DataFrame(channel_data).to_excel(writer, sheet_name='Channel Summary', index=False)

        # Sheet 10: Enhanced Staffing Parameters
        enhanced_staffing = st.session_state.get('enhanced_staffing', {})
        staffing_params = {
            'Parameter': [
                'Shrinkage %',
                'Paid Absence %',
                'Unplanned Absence %',
                'Total Absence %',
                'Attrition % (Monthly)',
                'Service Credit %',
                'Contingency %',
                'Occupancy Target %',
                'Seat Utilization %',
                'COLA Enabled'
            ],
            'Value': [
                st.session_state.operations['shrinkage'],
                enhanced_staffing.get('paid_absence', 13),
                enhanced_staffing.get('unplanned_absence', 2),
                enhanced_staffing.get('paid_absence', 13) + enhanced_staffing.get('unplanned_absence', 2),
                enhanced_staffing.get('attrition_percent', 4.3),
                enhanced_staffing.get('service_credit', 0),
                enhanced_staffing.get('contingency', 0),
                st.session_state.operations['occupancy_target'],
                st.session_state.pyramid['seat_util'],
                'Yes' if enhanced_staffing.get('cola_enabled', True) else 'No'
            ],
            'Standard': [
                '15-30%',
                '13%',
                '2%',
                '15%',
                '4.3%',
                '0%',
                '0%',
                '85%',
                '85%',
                'Yes'
            ]
        }
        pd.DataFrame(staffing_params).to_excel(writer, sheet_name='Staffing Parameters', index=False)

        # Sheet 11: Pyramid Configuration
        enhanced_pyramid = st.session_state.get('enhanced_pyramid', {})
        pyramid_config = {
            'Role': ['Team Leader', 'Ops Manager', 'DGM/AD', 'GM/Director',
                    'QA', 'Trainer', 'RTA/WFM', 'Transition Resource', 'PEx Resource'],
            'Configured Span': [
                enhanced_pyramid.get('tl_span', 18),
                enhanced_pyramid.get('ops_manager_span', 120),
                enhanced_pyramid.get('dgm_ad_span', 480),
                enhanced_pyramid.get('gm_director_span', 960),
                enhanced_pyramid.get('qa_span', 40),
                enhanced_pyramid.get('trainer_span', 75),
                enhanced_pyramid.get('rta_wfm_span', 100),
                enhanced_pyramid.get('transition_resource_span', 100),
                enhanced_pyramid.get('pex_resource_span', 400)
            ],
            'Standard Span': [18, 120, 480, 960, 40, 75, 100, 100, 400]
        }
        pd.DataFrame(pyramid_config).to_excel(writer, sheet_name='Pyramid Configuration', index=False)

        # Sheet 12: Billing Configuration
        billing = st.session_state.get('billing_config', {})
        billing_config = {
            'Parameter': [
                'Pricing Model',
                'Billable Units',
                'Billing Currency',
                'Support Staff Billable',
                'Team Leaders Billable',
                'QA Staff Billable',
                'Trainers Billable',
                'Training Billable',
                'Training Rate %',
                'Y-O-Y Price Indexation'
            ],
            'Value': [
                billing.get('pricing_model', 'FTE'),
                billing.get('billable_units', 'Productive Hours'),
                billing.get('billing_currency', 'USD'),
                'Yes' if billing.get('support_billable', False) else 'No',
                'Yes' if billing.get('tl_billable', False) else 'No',
                'Yes' if billing.get('qa_billable', False) else 'No',
                'Yes' if billing.get('trainer_billable', False) else 'No',
                'Yes' if billing.get('training_billable', False) else 'No',
                billing.get('training_rate_percent', 100),
                'Yes' if billing.get('yoy_indexation', True) else 'No'
            ]
        }
        pd.DataFrame(billing_config).to_excel(writer, sheet_name='Billing Configuration', index=False)

        # Sheet 13: Training & Transition
        enhanced_transition = st.session_state.get('enhanced_transition', {})
        transition_config = {
            'Phase': [
                'Knowledge Transfer',
                'Preprocess Training',
                'Process Training',
                'Total Training',
                'Dual Running',
                'Ramp Period',
                'Total Transition Timeline'
            ],
            'Duration': [
                f"{st.session_state.transition['kt_months']} months",
                f"{enhanced_transition.get('preprocess_weeks', 2)} weeks",
                f"{enhanced_transition.get('process_weeks', 4)} weeks",
                f"{enhanced_transition.get('preprocess_weeks', 2) + enhanced_transition.get('process_weeks', 4)} weeks",
                f"{st.session_state.transition['dual_run_weeks']} weeks",
                f"{st.session_state.transition['ramp_months']} months",
                f"{st.session_state.transition['kt_months'] * 4 + enhanced_transition.get('preprocess_weeks', 2) + enhanced_transition.get('process_weeks', 4) + st.session_state.transition['dual_run_weeks'] + st.session_state.transition['ramp_months'] * 4} weeks"
            ],
            'Yield/Notes': [
                'N/A',
                f"{enhanced_transition.get('preprocess_yield', 100)}%",
                f"{enhanced_transition.get('process_yield', 85)}%",
                f"Combined: {(enhanced_transition.get('preprocess_yield', 100) / 100) * (enhanced_transition.get('process_yield', 85) / 100) * 100:.1f}%",
                'N/A',
                f"Curve: {st.session_state.transition['ramp_curve']}",
                'N/A'
            ]
        }
        pd.DataFrame(transition_config).to_excel(writer, sheet_name='Training & Transition', index=False)

    output.seek(0)
    return output


def generate_rate_card_template() -> BytesIO:
    """Generate a rate card template for upload with all supported columns."""

    output = BytesIO()

    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        # Location rates template - Enhanced with all supported columns
        location_template = pd.DataFrame({
            'Location': ['Onshore US', 'Nearshore LATAM', 'Offshore India', 'Offshore Philippines'],
            'Hourly Rate': [25.00, 12.00, 8.00, 9.00],
            'Currency': ['USD', 'USD', 'USD', 'USD'],
            'Shift Differential %': [15, 10, 5, 5],
            'Allocation %': [20, 20, 40, 20],
            'COLA Year 1 %': [3.0, 4.0, 5.0, 4.5],
            'COLA Year 2 %': [3.0, 4.0, 5.0, 4.5],
            'COLA Year 3 %': [3.0, 4.0, 5.0, 4.5],
            'COLA Year 4 %': [3.0, 4.0, 5.0, 4.5],
            'COLA Year 5 %': [3.0, 4.0, 5.0, 4.5]
        })
        location_template.to_excel(writer, sheet_name='Location Rates', index=False)

        # Role rates template
        role_template = pd.DataFrame({
            'Role': ['Agent', 'Team Leader', 'Manager', 'QA Specialist', 'Trainer', 'WFM Analyst'],
            'Multiplier': [1.0, 1.3, 1.8, 1.2, 1.15, 1.25],
            'Notes': ['Base rate', '30% premium', '80% premium', '20% premium', '15% premium', '25% premium']
        })
        role_template.to_excel(writer, sheet_name='Role Multipliers', index=False)

        # Instructions - Updated with new columns
        instructions = pd.DataFrame({
            'Instructions': [
                '1. Fill in the Location Rates sheet with your rate card data',
                '2. REQUIRED: Location name and Hourly Rate columns',
                '3. OPTIONAL: Currency (default: USD), Shift Differential % (default: 10%)',
                '4. OPTIONAL: Allocation % - FTE distribution (default: equal split)',
                '5. OPTIONAL: COLA Year 1-5 % - Cost of Living Adjustments (default: 3%)',
                '6. Supported currencies: USD, EUR, GBP, INR, PHP, MXN',
                '7. Allocation % should sum to 100% across all locations',
                '8. Save the file and upload to the Rate Card tab in the app',
                '',
                'Column Recognition Tips:',
                '- Location: "location", "geography", "site", "region"',
                '- Rate: "rate", "hourly", "cost", "price"',
                '- Currency: "currency", "curr", "ccy"',
                '- Shift Diff: "shift", "differential", "shift_diff"',
                '- Allocation: "allocation", "alloc", "percent", "%"',
                '- COLA: "cola1", "cola year 1", "y1 cola", etc.'
            ]
        })
        instructions.to_excel(writer, sheet_name='Instructions', index=False)

    output.seek(0)
    return output


# =============================================================================
# UI COMPONENTS
# =============================================================================
def render_project_details_tab():
    """Render Project Details tab with Salesforce reference fields and Billing Config."""

    st.markdown('<p class="section-header">📋 Project Details</p>', unsafe_allow_html=True)

    # User Manual Section (Collapsible)
    with st.expander("📖 User Manual - Guidelines & Instructions", expanded=False):
        st.markdown("""
        <div style="background:#F5F7FA; padding:15px; border-radius:8px;">
        <strong>User Manual:</strong>
        <ol style="margin-top:10px; padding-left:20px;">
            <li>User should fill all the relevant information post approval received from respective stake holders</li>
            <li>User should have salary edit option only above L5 but manually entered salary should be higher than L5
                (This has to be formulated in a way so that user doesn't have the option to put a lower salary)</li>
            <li>All line items which are mention as non editable - User should have edit option but any change in
                this line items should be a deviation and needs to be sent for exceptional approval</li>
            <li>Post the user complete the pricing in the tool he should have an option to <strong>Save</strong> and a separate
                option for <strong>Save and Submit</strong></li>
            <li>Post submission of the pricing in the tool, Final approval request mail to be send to Execs.
                with all deviation and final commercials</li>
            <li>Pricing team should be in loop in the final mail along with CEO, CFO, COO, BU Head, Sales lead,
                Solutions lead</li>
            <li>Solution spoc needs to close the pricing request in SF post approval received from Execs.
                with the final numbers</li>
        </ol>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("""
    <div class="info-box">
    Reference fields for tracking and integration. These fields are for documentation purposes.
    </div>
    """, unsafe_allow_html=True)

    # Salesforce / CRM Section
    st.markdown("### 🔗 Salesforce Reference")
    col1, col2, col3 = st.columns(3)

    with col1:
        st.session_state.project_details['salesforce_id'] = st.text_input(
            "Salesforce ID",
            value=st.session_state.project_details['salesforce_id'],
            placeholder="SF-XXXXXX"
        )
        st.session_state.project_details['opportunity_id'] = st.text_input(
            "Opportunity ID",
            value=st.session_state.project_details['opportunity_id'],
            placeholder="#2401"
        )

    with col2:
        st.session_state.project_details['pricing_request_id'] = st.text_input(
            "Pricing Request ID",
            value=st.session_state.project_details['pricing_request_id'],
            placeholder="PR-XXXXX"
        )
        st.session_state.project_details['opportunity_name'] = st.text_input(
            "Opportunity Name",
            value=st.session_state.project_details['opportunity_name'],
            placeholder="GlobalTech - Chat Support"
        )

    with col3:
        st.session_state.project_details['opportunity_owner'] = st.text_input(
            "Opportunity Owner",
            value=st.session_state.project_details['opportunity_owner'],
            placeholder="Sales Rep Name"
        )
        st.session_state.project_details['stage'] = st.selectbox(
            "Stage",
            options=['Prospecting', 'Qualification', 'Needs Analysis', 'Value Proposition',
                    'Proposal', 'Negotiation', 'Closed Won', 'Closed Lost'],
            index=['Prospecting', 'Qualification', 'Needs Analysis', 'Value Proposition',
                  'Proposal', 'Negotiation', 'Closed Won', 'Closed Lost'].index(
                      st.session_state.project_details['stage'])
        )

    st.markdown("---")

    # Client & Business Section
    st.markdown("### 🏢 Client & Business Information")
    col1, col2 = st.columns(2)

    with col1:
        st.session_state.client_info['client_name'] = st.text_input(
            "Client Name",
            value=st.session_state.client_info['client_name']
        )
        st.session_state.project_details['business_line'] = st.selectbox(
            "Business Line",
            options=['BPO', 'Technology', 'Healthcare', 'Collections', 'Other'],
            index=['BPO', 'Technology', 'Healthcare', 'Collections', 'Other'].index(
                st.session_state.project_details['business_line'])
        )
        st.session_state.project_details['industry'] = st.selectbox(
            "Industry",
            options=['Banking & Financial Services', 'Insurance', 'Healthcare', 'Retail',
                    'Technology', 'Telecom', 'Utilities', 'Travel & Hospitality', 'Other'],
            index=['Banking & Financial Services', 'Insurance', 'Healthcare', 'Retail',
                  'Technology', 'Telecom', 'Utilities', 'Travel & Hospitality', 'Other'].index(
                      st.session_state.project_details['industry'])
        )

    with col2:
        st.session_state.client_info['project_name'] = st.text_input(
            "Project Name",
            value=st.session_state.client_info['project_name']
        )
        st.session_state.project_details['capability_unit'] = st.text_input(
            "Capability Unit",
            value=st.session_state.project_details['capability_unit'],
            placeholder="Customer Service"
        )
        st.session_state.project_details['sub_industry'] = st.text_input(
            "Sub-Industry",
            value=st.session_state.project_details['sub_industry'],
            placeholder="Retail Banking"
        )

    st.markdown("---")

    # Delivery Configuration Section
    st.markdown("### 🌍 Delivery Configuration")
    col1, col2, col3 = st.columns(3)

    with col1:
        st.session_state.project_details['delivery_location'] = st.selectbox(
            "Primary Delivery Location",
            options=['Offshore India', 'Offshore Philippines', 'Nearshore LATAM',
                    'Nearshore Mexico', 'Onshore US', 'Onshore UK', 'Other'],
            index=['Offshore India', 'Offshore Philippines', 'Nearshore LATAM',
                  'Nearshore Mexico', 'Onshore US', 'Onshore UK', 'Other'].index(
                      st.session_state.project_details['delivery_location'])
        )

    with col2:
        st.session_state.project_details['delivery_city'] = st.text_input(
            "Delivery City",
            value=st.session_state.project_details['delivery_city'],
            placeholder="Mumbai, Chennai, etc."
        )

    with col3:
        st.session_state.project_details['line_item'] = st.text_input(
            "Line Item",
            value=st.session_state.project_details['line_item'],
            placeholder="Customer Support L1"
        )

    st.markdown("---")

    # Channel & Complexity Section
    st.markdown("### 📞 Channel & Complexity")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("**Select Channel Type**")
        channel_options = ['Voice', 'Non-Voice', 'Email', 'Chat', 'Back Office']
        current_channel = st.session_state.project_details['channel_type']

        # Create pill-style buttons for channel selection
        channel_cols = st.columns(len(channel_options))
        for i, channel in enumerate(channel_options):
            with channel_cols[i]:
                if st.button(
                    f"{'📞' if channel=='Voice' else '💬' if channel=='Chat' else '📧' if channel=='Email' else '📝' if channel=='Non-Voice' else '🗂️'} {channel}",
                    key=f"channel_{channel}",
                    type="primary" if current_channel == channel else "secondary",
                    use_container_width=True
                ):
                    st.session_state.project_details['channel_type'] = channel
                    st.rerun()

    with col2:
        st.markdown("**Select Complexity Level**")
        complexity_options = ['L1', 'L2', 'L3', 'L4', 'L5']
        current_complexity = st.session_state.project_details['complexity']

        complexity_cols = st.columns(len(complexity_options))
        for i, level in enumerate(complexity_options):
            with complexity_cols[i]:
                if st.button(
                    level,
                    key=f"complexity_{level}",
                    type="primary" if current_complexity == level else "secondary",
                    use_container_width=True
                ):
                    st.session_state.project_details['complexity'] = level
                    st.rerun()

        st.markdown("""
        <div style="font-size: 0.8rem; color: #6B7C93; margin-top: 0.5rem;">
        L1: Basic inquiries | L2: Moderate complexity | L3: Complex issues | L4: Specialized | L5: Expert level
        </div>
        """, unsafe_allow_html=True)

    # Billing Configuration Section (moved from separate tab)
    st.markdown("---")
    st.markdown("### 💳 Billing Configuration")

    # Pricing Model Row
    col1, col2, col3 = st.columns(3)

    with col1:
        pricing_model_options = ['FTE', 'Paid Hour']
        current_model = st.session_state.billing_config.get('pricing_model', 'FTE')
        model_idx = pricing_model_options.index(current_model) if current_model in pricing_model_options else 0
        st.session_state.billing_config['pricing_model'] = st.selectbox(
            "Pricing Model",
            options=pricing_model_options,
            index=model_idx,
            key="pd_pricing_model",
            help="FTE: Full-Time Equivalent | Paid Hour: Per hour billing"
        )

    with col2:
        billable_options = ['Productive Hours', 'Paid Hours', 'Per Transaction', 'Per Minute', 'FTE']
        current_units = st.session_state.billing_config.get('billable_units', 'Productive Hours')
        units_idx = billable_options.index(current_units) if current_units in billable_options else 0
        st.session_state.billing_config['billable_units'] = st.selectbox(
            "Billable Units",
            options=billable_options,
            index=units_idx,
            key="pd_billable_units"
        )

    with col3:
        currency_options = ['USD', 'GBP', 'EUR', 'INR', 'AUD']
        current_currency = st.session_state.billing_config.get('billing_currency', 'USD')
        curr_idx = currency_options.index(current_currency) if current_currency in currency_options else 0
        st.session_state.billing_config['billing_currency'] = st.selectbox(
            "Billing Currency",
            options=currency_options,
            index=curr_idx,
            key="pd_billing_currency"
        )

    # Billable Roles Row
    st.markdown("**Billable Roles**")
    role_cols = st.columns(4)

    with role_cols[0]:
        st.session_state.billing_config['support_billable'] = st.checkbox(
            "Support Staff Billable",
            value=st.session_state.billing_config.get('support_billable', False),
            key="pd_support_billable"
        )

    with role_cols[1]:
        st.session_state.billing_config['tl_billable'] = st.checkbox(
            "Team Leaders Billable",
            value=st.session_state.billing_config.get('tl_billable', False),
            key="pd_tl_billable"
        )

    with role_cols[2]:
        st.session_state.billing_config['qa_billable'] = st.checkbox(
            "QA Staff Billable",
            value=st.session_state.billing_config.get('qa_billable', False),
            key="pd_qa_billable"
        )

    with role_cols[3]:
        st.session_state.billing_config['trainer_billable'] = st.checkbox(
            "Trainers Billable",
            value=st.session_state.billing_config.get('trainer_billable', False),
            key="pd_trainer_billable"
        )

    # Training & Adjustments Row
    adj_col1, adj_col2, adj_col3 = st.columns(3)

    with adj_col1:
        st.session_state.billing_config['training_billable'] = st.checkbox(
            "Training Period Billable",
            value=st.session_state.billing_config.get('training_billable', False),
            key="pd_training_billable"
        )
        if st.session_state.billing_config['training_billable']:
            st.session_state.billing_config['training_rate_percent'] = st.slider(
                "Training Rate %",
                min_value=0,
                max_value=100,
                value=st.session_state.billing_config.get('training_rate_percent', 100),
                key="pd_training_rate"
            )

    with adj_col2:
        st.session_state.billing_config['yoy_indexation'] = st.checkbox(
            "Y-O-Y Price Indexation",
            value=st.session_state.billing_config.get('yoy_indexation', True),
            key="pd_yoy_indexation",
            help="Apply annual price escalation"
        )

    with adj_col3:
        st.session_state.enhanced_staffing['cola_enabled'] = st.checkbox(
            "COLA Enabled",
            value=st.session_state.enhanced_staffing.get('cola_enabled', True),
            key="pd_cola_enabled",
            help="Cost of Living Adjustment"
        )

    # Summary Card
    st.markdown("---")
    st.markdown("### 📊 Project Summary")

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Channel</div>
            <div class="metric-value" style="font-size: 1.2rem;">{st.session_state.project_details['channel_type']}</div>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Complexity</div>
            <div class="metric-value" style="font-size: 1.2rem;">{st.session_state.project_details['complexity']}</div>
        </div>
        """, unsafe_allow_html=True)
    with col3:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Location</div>
            <div class="metric-value" style="font-size: 1rem;">{st.session_state.project_details['delivery_location']}</div>
        </div>
        """, unsafe_allow_html=True)
    with col4:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Business Line</div>
            <div class="metric-value" style="font-size: 1rem;">{st.session_state.project_details['business_line']}</div>
        </div>
        """, unsafe_allow_html=True)


def render_rate_card_tab():
    """Render Rate Card upload and configuration tab."""

    st.markdown('<p class="section-header">📋 Rate Card Configuration</p>',
                unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### Upload Rate Card")
        st.markdown("""
        <div class="info-box">
        Upload your organization's rate card to automatically populate location rates.
        The system will parse location names and hourly rates from your Excel file.
        </div>
        """, unsafe_allow_html=True)

        # Download template
        template_file = generate_rate_card_template()
        st.download_button(
            label="📥 Download Rate Card Template",
            data=template_file,
            file_name="rate_card_template.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

        st.markdown("---")

        # Upload rate card
        uploaded_file = st.file_uploader(
            "Upload Rate Card Excel",
            type=['xlsx', 'xls'],
            help="Upload your rate card Excel file"
        )

        if uploaded_file is not None:
            rate_card_data = parse_rate_card(uploaded_file)

            if rate_card_data:
                st.success("✅ Rate card parsed successfully!")

                if 'locations' in rate_card_data:
                    st.markdown("**Locations found:**")
                    st.dataframe(rate_card_data['locations'], use_container_width=True)

                if st.button("🔄 Apply Rate Card to Configuration", type="primary"):
                    apply_rate_card_to_locations(rate_card_data)
                    st.success("✅ Rate card applied! Check Geographic & Rates tab.")
                    st.rerun()

    with col2:
        st.markdown("### Current Rate Configuration")

        if st.session_state.rate_card_loaded:
            st.markdown("""
            <div class="success-box">
            ✅ Rate card has been loaded and applied to location configuration.
            </div>
            """, unsafe_allow_html=True)

        # Display current locations
        for loc in st.session_state.locations:
            st.markdown(f"""
            <div class="assumption-card">
                <strong>{loc['name']}</strong><br>
                Rate: ${loc['rate']:.2f}/hour | Allocation: {loc['allocation']}%
            </div>
            """, unsafe_allow_html=True)

        # Blended rate calculation
        blended_rate = sum(loc['rate'] * loc['allocation'] / 100
                          for loc in st.session_state.locations)
        st.metric("Blended Hourly Rate", f"${blended_rate:.2f}")


def render_financial_summary_tab():
    """Render Financial Summary with drivers, assumptions, and P&L."""

    st.markdown('<p class="section-header">💼 Financial Summary for Client</p>',
                unsafe_allow_html=True)

    # Client Info Section
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.session_state.client_info['client_name'] = st.text_input(
            "Client Name",
            value=st.session_state.client_info['client_name']
        )
    with col2:
        st.session_state.client_info['project_name'] = st.text_input(
            "Project Name",
            value=st.session_state.client_info['project_name']
        )
    with col3:
        st.session_state.client_info['prepared_by'] = st.text_input(
            "Prepared By",
            value=st.session_state.client_info['prepared_by']
        )
    with col4:
        st.session_state.client_info['version'] = st.text_input(
            "Version",
            value=st.session_state.client_info['version']
        )

    st.markdown("---")

    # Download Excel Report
    col1, col2, col3 = st.columns([2, 1, 1])
    with col1:
        excel_file = generate_excel_report()
        timestamp = datetime.now().strftime("%Y%m%d_%H%M")
        filename = f"Pricing_Proposal_{st.session_state.client_info['client_name'].replace(' ', '_')}_{timestamp}.xlsx"

        st.download_button(
            label="📥 Download Full Excel Report",
            data=excel_file,
            file_name=filename,
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            type="primary"
        )

    st.markdown("---")

    # Key Drivers Section
    st.markdown("### 📊 Key Drivers")

    driver_tabs = st.tabs(["Volume Drivers", "Operational Drivers", "Cost Drivers"])

    with driver_tabs[0]:
        cols = st.columns(4)
        for i, (channel, data) in enumerate(st.session_state.channels.items()):
            with cols[i % 4]:
                st.metric(f"{channel} Volume", f"{data['volume']:,}/mo")
                st.caption(f"AHT: {data['aht']} min")

        # Use line items for volume calculation
        line_items = st.session_state.get('line_items', [])
        total_volume = sum(item['volume'] for item in line_items if item['volume'] > 0)
        st.metric("Total Monthly Volume", f"{total_volume:,}")

    with driver_tabs[1]:
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Service Level", f"{st.session_state.operations['target_sl']}%")
            st.caption(f"in {st.session_state.operations['target_time']}s")
        with col2:
            st.metric("Shrinkage", f"{st.session_state.operations['shrinkage']}%")
        with col3:
            st.metric("Absenteeism", f"{st.session_state.operations['absenteeism']}%")
        with col4:
            st.metric("Operating Hours", f"{st.session_state.operations['operating_hours']}h x {st.session_state.operations['operating_days']}d")

    with driver_tabs[2]:
        col1, col2, col3 = st.columns(3)
        with col1:
            blended = sum(loc['rate'] * loc['allocation'] / 100 for loc in st.session_state.locations)
            st.metric("Blended Rate", f"${blended:.2f}/hr")
        with col2:
            overhead = st.session_state.support['it_overhead'] + st.session_state.support['hr_overhead'] + st.session_state.support['finance_overhead']
            st.metric("Total Overhead", f"{overhead:.1f}%")
        with col3:
            st.metric("Target Margin", f"{st.session_state.contract['margin_percent']}%")

    st.markdown("---")

    # Assumptions Section
    st.markdown("### 📋 Key Assumptions")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("""
        <div class="assumption-card">
            <strong>Staffing Assumptions</strong>
            <ul>
                <li>Monthly working hours: 173.33 per FTE</li>
                <li>Peak distribution: {peak}% during {peak_hrs} peak hours</li>
                <li>Shift differential: Applied to 30% of staff</li>
                <li>Days per month: 30 (for volume calculations)</li>
            </ul>
        </div>
        """.format(
            peak=st.session_state.peak_distribution['peak_percent'],
            peak_hrs=st.session_state.peak_distribution['peak_hours']
        ), unsafe_allow_html=True)

        st.markdown("""
        <div class="assumption-card">
            <strong>Pyramid Assumptions</strong>
            <ul>
                <li>Team Leader ratio: 1:{tl}</li>
                <li>Manager ratio: 1:{mgr} (of TLs)</li>
                <li>QA Specialist ratio: 1:{qa}</li>
                <li>Senior Management: 1 per 100 agents</li>
            </ul>
        </div>
        """.format(
            tl=st.session_state.pyramid['tl_ratio'],
            mgr=st.session_state.pyramid['mgr_ratio'],
            qa=st.session_state.pyramid['qa_ratio']
        ), unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div class="assumption-card">
            <strong>Financial Assumptions</strong>
            <ul>
                <li>Contract duration: {years} years</li>
                <li>Annual rate escalation: {esc}%</li>
                <li>Payment terms: Net {terms} days</li>
                <li>Volume commitment: {vol}%</li>
            </ul>
        </div>
        """.format(
            years=st.session_state.contract['duration_years'],
            esc=st.session_state.contract['rate_escalation'],
            terms=st.session_state.contract['payment_terms'],
            vol=st.session_state.contract['volume_commitment']
        ), unsafe_allow_html=True)

        st.markdown("""
        <div class="assumption-card">
            <strong>Transition Assumptions</strong>
            <ul>
                <li>Knowledge Transfer: {kt} months</li>
                <li>Training duration: {training} weeks</li>
                <li>Ramp period: {ramp} months</li>
                <li>Dual running: {dual} weeks</li>
            </ul>
        </div>
        """.format(
            kt=st.session_state.transition['kt_months'],
            training=st.session_state.transition['training_weeks'],
            ramp=st.session_state.transition['ramp_months'],
            dual=st.session_state.transition['dual_run_weeks']
        ), unsafe_allow_html=True)

    st.markdown("---")

    # Multi-Year P&L
    st.markdown("### 📈 Multi-Year P&L / Cash Flow")

    pnl_df = generate_multi_year_financials()

    # Format for display
    display_df = pnl_df.copy()
    display_df['Revenue'] = display_df['Revenue'].apply(lambda x: f"${x:,.0f}")
    display_df['Direct Labor Cost'] = display_df['Direct Labor Cost'].apply(lambda x: f"${x:,.0f}")
    display_df['Support Costs'] = display_df['Support Costs'].apply(lambda x: f"${x:,.0f}")
    display_df['Transition Costs'] = display_df['Transition Costs'].apply(lambda x: f"${x:,.0f}")
    display_df['Total Operating Cost'] = display_df['Total Operating Cost'].apply(lambda x: f"${x:,.0f}")
    display_df['Gross Profit'] = display_df['Gross Profit'].apply(lambda x: f"${x:,.0f}")
    display_df['Gross Margin %'] = display_df['Gross Margin %'].apply(lambda x: f"{x:.1f}%")
    display_df['Cost per Contact'] = display_df['Cost per Contact'].apply(lambda x: f"${x:.2f}")
    display_df['Price per Contact'] = display_df['Price per Contact'].apply(lambda x: f"${x:.2f}")
    display_df['Annual Contacts'] = display_df['Annual Contacts'].apply(lambda x: f"{x:,.0f}")
    display_df['Total FTE'] = display_df['Total FTE'].apply(lambda x: f"{x:.0f}")

    st.dataframe(display_df, use_container_width=True, hide_index=True)

    # P&L Chart
    col1, col2 = st.columns(2)

    with col1:
        fig = go.Figure()

        fig.add_trace(go.Bar(
            name='Revenue',
            x=[f"Year {i}" for i in pnl_df['Year']],
            y=pnl_df['Revenue'],
            marker_color='#E85D04'
        ))

        fig.add_trace(go.Bar(
            name='Operating Cost',
            x=[f"Year {i}" for i in pnl_df['Year']],
            y=pnl_df['Total Operating Cost'],
            marker_color='#1B2B4B'
        ))

        fig.update_layout(
            title="Revenue vs Operating Cost",
            barmode='group',
            height=350
        )
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        fig = go.Figure()

        fig.add_trace(go.Scatter(
            x=[f"Year {i}" for i in pnl_df['Year']],
            y=pnl_df['Gross Profit'],
            mode='lines+markers',
            name='Gross Profit',
            line=dict(color='#0096D6', width=3),
            marker=dict(size=10)
        ))

        fig.update_layout(
            title="Gross Profit Trend",
            height=350
        )
        st.plotly_chart(fig, use_container_width=True)

    # Commercial Summary Table
    st.markdown("---")

    # Get years data for commercial summary
    years_data_for_summary = []
    for year in range(1, st.session_state.contract['duration_years'] + 1):
        years_data_for_summary.append(calculate_full_pricing(year))

    render_commercial_summary_table(years_data_for_summary)

    # Summary Metrics
    st.markdown("---")
    st.markdown("### 📊 Contract Summary")

    total_revenue = pnl_df['Revenue'].sum()
    total_cost = pnl_df['Total Operating Cost'].sum()
    total_profit = pnl_df['Gross Profit'].sum()
    avg_margin = (total_profit / total_revenue * 100) if total_revenue > 0 else 0

    col1, col2, col3, col4, col5 = st.columns(5)

    with col1:
        st.metric("Total Contract Value", f"${total_revenue:,.0f}")
    with col2:
        st.metric("Total Operating Cost", f"${total_cost:,.0f}")
    with col3:
        st.metric("Total Gross Profit", f"${total_profit:,.0f}")
    with col4:
        st.metric("Average Margin", f"{avg_margin:.1f}%")
    with col5:
        st.metric("Contract Duration", f"{st.session_state.contract['duration_years']} Years")


def render_volume_workload_tab():
    """Render Volume & Workload input tab with channel filtering."""

    # Get selected channel type and complexity from Project Details
    selected_channel_type = st.session_state.project_details.get('channel_type', 'Voice')
    selected_complexity = st.session_state.project_details.get('complexity', 'L2')
    complexity_multiplier = st.session_state.complexity_multipliers.get(selected_complexity, 1.0)
    active_channels = st.session_state.channel_mapping.get(selected_channel_type, ['Voice'])

    # Info banner showing active configuration
    st.markdown(f"""
    <div class="info-box">
        <strong>Active Configuration:</strong> Channel = <strong>{selected_channel_type}</strong> |
        Complexity = <strong>{selected_complexity}</strong> (AHT × {complexity_multiplier})
        <br><small>Change these in the Project Details tab. Only highlighted channels below are used in calculations.</small>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<p class="section-header">📞 Channel Volumes & Handle Times</p>',
                unsafe_allow_html=True)

    # Show channels in a grid, highlighting active ones
    cols = st.columns(5)

    for i, (channel, data) in enumerate(st.session_state.channels.items()):
        is_active = channel in active_channels

        with cols[i % 5]:
            # Visual indicator for active/inactive
            if is_active:
                st.markdown(f'<div style="background:#E8F5E9; padding:10px; border-radius:8px; border:2px solid #28A745;">', unsafe_allow_html=True)
                st.markdown(f"**✓ {channel}** *(Active)*")
            else:
                st.markdown(f'<div style="background:#F5F5F5; padding:10px; border-radius:8px; opacity:0.6;">', unsafe_allow_html=True)
                st.markdown(f"**{channel}** *(Inactive)*")

            st.session_state.channels[channel]['volume'] = st.number_input(
                "Monthly Volume",
                min_value=0,
                value=data['volume'],
                step=1000,
                key=f"vol_{channel}",
                disabled=not is_active
            )

            base_aht = st.number_input(
                "Base AHT (min)",
                min_value=0.1,
                value=data['aht'],
                step=0.5,
                key=f"aht_{channel}",
                disabled=not is_active
            )
            st.session_state.channels[channel]['aht'] = base_aht

            # Show effective AHT with complexity multiplier
            if is_active:
                effective_aht = base_aht * complexity_multiplier
                st.caption(f"Effective AHT: **{effective_aht:.1f} min**")

            if channel not in ['Voice', 'Back Office']:
                st.session_state.channels[channel]['concurrency'] = st.number_input(
                    "Concurrency",
                    min_value=1.0,
                    max_value=5.0,
                    value=data['concurrency'],
                    step=0.5,
                    key=f"conc_{channel}",
                    disabled=not is_active
                )

            st.markdown('</div>', unsafe_allow_html=True)

    # Summary of active volumes
    st.markdown("---")
    st.markdown("### 📊 Active Channel Summary")

    total_active_volume = 0
    weighted_aht = 0

    summary_cols = st.columns(len(active_channels) + 2)
    for i, channel in enumerate(active_channels):
        if channel in st.session_state.channels:
            data = st.session_state.channels[channel]
            vol = data['volume']
            effective_aht = data['aht'] * complexity_multiplier
            total_active_volume += vol
            weighted_aht += vol * effective_aht

            with summary_cols[i]:
                st.metric(channel, f"{vol:,}", f"AHT: {effective_aht:.1f}m")

    # Show totals
    avg_aht = weighted_aht / total_active_volume if total_active_volume > 0 else 0
    with summary_cols[-2]:
        st.metric("Total Volume", f"{total_active_volume:,}")
    with summary_cols[-1]:
        st.metric("Wtd Avg AHT", f"{avg_aht:.1f} min")

    st.markdown("---")
    st.markdown('<p class="section-header">⏰ Peak Distribution</p>', unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)

    with col1:
        st.session_state.peak_distribution['peak_percent'] = st.slider(
            "Peak Hours Volume %",
            min_value=50,
            max_value=90,
            value=st.session_state.peak_distribution['peak_percent'],
            help="Percentage of daily volume during peak hours"
        )

    with col2:
        st.session_state.peak_distribution['peak_hours'] = st.number_input(
            "Peak Hours per Day",
            min_value=4,
            max_value=12,
            value=st.session_state.peak_distribution['peak_hours']
        )

    with col3:
        st.session_state.peak_distribution['off_peak_hours'] = st.number_input(
            "Off-Peak Hours per Day",
            min_value=0,
            max_value=12,
            value=st.session_state.peak_distribution['off_peak_hours']
        )

    st.markdown("---")
    st.markdown('<p class="section-header">📅 Seasonality Factors</p>', unsafe_allow_html=True)

    cols = st.columns(4)
    quarters = ['Q1', 'Q2', 'Q3', 'Q4']

    for i, q in enumerate(quarters):
        with cols[i]:
            st.session_state.seasonality[q] = st.number_input(
                f"{q} Factor",
                min_value=0.5,
                max_value=2.0,
                value=st.session_state.seasonality[q],
                step=0.05,
                key=f"season_{q}",
                help="1.0 = baseline, >1 = higher volume"
            )


def render_line_items_tab():
    """Render Line Items tab with List View and Matrix View toggle."""

    # Get complexity multipliers
    complexity_multipliers = st.session_state.complexity_multipliers
    available_channels = ['Voice', 'Chat', 'Email', 'Back Office', 'Social']
    available_complexities = ['L1', 'L2', 'L3', 'L4', 'L5']

    # View mode toggle
    col_header, col_toggle = st.columns([3, 1])
    with col_header:
        st.markdown('<p class="section-header">📦 Line Items Configuration</p>',
                    unsafe_allow_html=True)

    with col_toggle:
        view_mode = st.radio(
            "View Mode",
            options=['list', 'matrix'],
            format_func=lambda x: '📋 Line Items' if x == 'list' else '📊 Matrix View',
            horizontal=True,
            key='line_items_view_toggle',
            label_visibility='collapsed'
        )
        st.session_state.line_items_view_mode = view_mode

    # Info box with complexity multipliers
    st.markdown(f"""
    <div class="info-box">
        <strong>Complexity AHT Multipliers:</strong>
        L1 = ×{complexity_multipliers['L1']} (Simple) |
        L2 = ×{complexity_multipliers['L2']} (Standard) |
        L3 = ×{complexity_multipliers['L3']} (Moderate) |
        L4 = ×{complexity_multipliers['L4']} (Complex) |
        L5 = ×{complexity_multipliers['L5']} (Expert)
    </div>
    """, unsafe_allow_html=True)

    if st.session_state.line_items_view_mode == 'list':
        render_line_items_list_view(available_channels, available_complexities, complexity_multipliers)
    else:
        render_line_items_matrix_view(available_channels, available_complexities, complexity_multipliers)

    # Summary Section (shown in both views)
    render_line_items_summary(complexity_multipliers)


def render_line_items_list_view(available_channels, available_complexities, complexity_multipliers):
    """Render the Line Items in list/card view."""

    # Add Item button
    col1, col2, col3 = st.columns([2, 1, 1])
    with col3:
        if st.button("➕ Add Line Item", key="add_line_item", use_container_width=True):
            new_id = max([item['id'] for item in st.session_state.line_items], default=0) + 1
            st.session_state.line_items.append({
                'id': new_id,
                'name': f'New Line Item {new_id}',
                'channel': 'Voice',
                'complexity': 'L2',
                'volume': 10000,
                'base_aht': 5.0,
                'concurrency': 1.0
            })
            st.rerun()

    st.markdown("---")

    # Render each line item as a card
    items_to_delete = []

    for idx, item in enumerate(st.session_state.line_items):
        # Calculate effective AHT
        multiplier = complexity_multipliers.get(item['complexity'], 1.0)
        effective_aht = item['base_aht'] * multiplier

        # Calculate FTE preview for this item
        fte_preview = calculate_line_item_fte(item, st.session_state.operations, multiplier)

        # Card container
        with st.container():
            st.markdown(f"""
            <div style="background:#F5F7FA; padding:15px; border-radius:10px; border-left:4px solid #E85D04; margin-bottom:15px;">
            """, unsafe_allow_html=True)

            # Header row with name and delete button
            header_col1, header_col2, header_col3 = st.columns([3, 1, 0.5])

            with header_col1:
                item['name'] = st.text_input(
                    "Line Item Name",
                    value=item['name'],
                    key=f"name_{item['id']}",
                    label_visibility='collapsed',
                    placeholder="Enter line item name..."
                )

            with header_col2:
                # Show FTE preview
                st.markdown(f"<div style='text-align:center; padding:5px;'><strong>FTE: {fte_preview}</strong></div>",
                           unsafe_allow_html=True)

            with header_col3:
                if st.button("🗑️", key=f"delete_{item['id']}", help="Delete this line item"):
                    items_to_delete.append(idx)

            # Input row
            col1, col2, col3, col4, col5 = st.columns([1.2, 1.2, 1.2, 1.2, 1.2])

            with col1:
                item['channel'] = st.selectbox(
                    "Channel",
                    options=available_channels,
                    index=available_channels.index(item['channel']) if item['channel'] in available_channels else 0,
                    key=f"channel_{item['id']}"
                )

            with col2:
                item['complexity'] = st.selectbox(
                    "Complexity",
                    options=available_complexities,
                    index=available_complexities.index(item['complexity']) if item['complexity'] in available_complexities else 1,
                    key=f"complexity_{item['id']}"
                )

            with col3:
                item['volume'] = st.number_input(
                    "Monthly Volume",
                    min_value=0,
                    value=item['volume'],
                    step=1000,
                    key=f"volume_{item['id']}"
                )

            with col4:
                item['base_aht'] = st.number_input(
                    "Base AHT (min)",
                    min_value=0.1,
                    value=item['base_aht'],
                    step=0.5,
                    key=f"aht_{item['id']}"
                )

            with col5:
                # Show concurrency only for non-Voice channels
                if item['channel'] not in ['Voice', 'Back Office']:
                    item['concurrency'] = st.number_input(
                        "Concurrency",
                        min_value=1.0,
                        max_value=5.0,
                        value=item['concurrency'],
                        step=0.5,
                        key=f"conc_{item['id']}"
                    )
                else:
                    item['concurrency'] = 1.0
                    st.markdown(f"<div style='margin-top:28px; color:#6B7C93;'>Concurrency: 1.0</div>",
                               unsafe_allow_html=True)

            # Effective AHT display
            new_multiplier = complexity_multipliers.get(item['complexity'], 1.0)
            new_effective_aht = item['base_aht'] * new_multiplier
            st.markdown(f"""
            <div style='background:#E6F4FA; padding:8px 12px; border-radius:6px; margin-top:10px; display:flex; justify-content:space-between;'>
                <span>Effective AHT: <strong>{new_effective_aht:.1f} min</strong> (×{new_multiplier})</span>
                <span>Complexity: <span class="complexity-badge complexity-{item['complexity'].lower()}">{item['complexity']}</span></span>
            </div>
            """, unsafe_allow_html=True)

            st.markdown("</div>", unsafe_allow_html=True)

    # Process deletions
    if items_to_delete:
        for idx in sorted(items_to_delete, reverse=True):
            if len(st.session_state.line_items) > 1:  # Keep at least one item
                st.session_state.line_items.pop(idx)
        st.rerun()


def render_line_items_matrix_view(available_channels, available_complexities, complexity_multipliers):
    """Render the Line Items in matrix grid view."""

    st.markdown("""
    <div style="background:#FFF8E6; padding:10px; border-radius:8px; margin-bottom:15px;">
        <strong>Matrix View:</strong> Enter monthly volume for each Channel × Complexity combination.
        Empty cells (0) are excluded from calculations.
    </div>
    """, unsafe_allow_html=True)

    # Create matrix header
    header_cols = st.columns([1.5] + [1] * 5)
    with header_cols[0]:
        st.markdown("**Channel**")
    for i, complexity in enumerate(available_complexities):
        with header_cols[i + 1]:
            multiplier = complexity_multipliers[complexity]
            st.markdown(f"**{complexity}** (×{multiplier})")

    # Create matrix rows
    for channel in available_channels:
        row_cols = st.columns([1.5] + [1] * 5)

        with row_cols[0]:
            st.markdown(f"**{channel}**")

        for i, complexity in enumerate(available_complexities):
            with row_cols[i + 1]:
                key = (channel, complexity)
                current_val = st.session_state.matrix_volumes.get(key, 0)
                new_val = st.number_input(
                    f"{channel} {complexity}",
                    min_value=0,
                    value=current_val,
                    step=1000,
                    key=f"matrix_{channel}_{complexity}",
                    label_visibility='collapsed'
                )
                st.session_state.matrix_volumes[key] = new_val

    st.markdown("---")

    # Base AHT per channel
    st.markdown("**Base AHT per Channel (minutes):**")
    aht_cols = st.columns(5)
    for i, channel in enumerate(available_channels):
        with aht_cols[i]:
            st.session_state.matrix_base_aht[channel] = st.number_input(
                f"{channel} AHT",
                min_value=0.1,
                value=st.session_state.matrix_base_aht.get(channel, 5.0),
                step=0.5,
                key=f"matrix_aht_{channel}"
            )

    # Concurrency per channel (for applicable channels)
    st.markdown("**Concurrency per Channel:**")
    conc_cols = st.columns(5)
    for i, channel in enumerate(available_channels):
        with conc_cols[i]:
            if channel not in ['Voice', 'Back Office']:
                st.session_state.matrix_concurrency[channel] = st.number_input(
                    f"{channel} Conc",
                    min_value=1.0,
                    max_value=5.0,
                    value=st.session_state.matrix_concurrency.get(channel, 1.0),
                    step=0.5,
                    key=f"matrix_conc_{channel}"
                )
            else:
                st.session_state.matrix_concurrency[channel] = 1.0
                st.markdown(f"<div style='margin-top:28px;'>1.0 (fixed)</div>", unsafe_allow_html=True)

    # Sync matrix to line_items for calculation consistency
    sync_matrix_to_line_items(available_channels, available_complexities)


def sync_matrix_to_line_items(available_channels, available_complexities):
    """Sync matrix view data to line_items list."""
    new_line_items = []
    item_id = 1

    for channel in available_channels:
        for complexity in available_complexities:
            volume = st.session_state.matrix_volumes.get((channel, complexity), 0)
            if volume > 0:
                new_line_items.append({
                    'id': item_id,
                    'name': f'{channel} {complexity}',
                    'channel': channel,
                    'complexity': complexity,
                    'volume': volume,
                    'base_aht': st.session_state.matrix_base_aht.get(channel, 5.0),
                    'concurrency': st.session_state.matrix_concurrency.get(channel, 1.0)
                })
                item_id += 1

    if new_line_items:
        st.session_state.line_items = new_line_items


def calculate_line_item_fte(item, operations, multiplier):
    """Calculate FTE for a single line item."""
    monthly_volume = item['volume']
    if monthly_volume == 0:
        return 0

    aht_minutes = item['base_aht'] * multiplier
    concurrency = item.get('concurrency', 1.0)
    channel = item['channel']

    daily_volume = monthly_volume / 30
    op_hours = operations['operating_hours']
    op_days = operations['operating_days']

    # Peak distribution
    peak_pct = st.session_state.peak_distribution['peak_percent'] / 100
    peak_hours = st.session_state.peak_distribution['peak_hours']

    peak_volume_per_hour = (daily_volume * peak_pct) / peak_hours if peak_hours > 0 else 0
    interval_volume = peak_volume_per_hour / 2

    if channel == 'Voice':
        agents_needed = ErlangC.agents_required(
            call_volume=interval_volume,
            aht_seconds=aht_minutes * 60,
            interval_minutes=30,
            target_sl=operations['target_sl'] / 100,
            target_time=operations['target_time']
        )
    else:
        workload_minutes = interval_volume * aht_minutes
        available_minutes = 30 * (operations['occupancy_target'] / 100)
        agents_needed = math.ceil(workload_minutes / (available_minutes * concurrency)) if available_minutes * concurrency > 0 else 0

    # Apply shrinkage
    shrinkage_factor = 1 + (operations['shrinkage'] / 100)
    scheduled_fte = math.ceil(agents_needed * shrinkage_factor)

    # Weekly FTE
    weekly_fte = math.ceil(scheduled_fte * op_days / 5)

    return weekly_fte


def render_line_items_summary(complexity_multipliers):
    """Render summary section for line items."""
    st.markdown("---")
    st.markdown("### 📊 Line Items Summary")

    total_volume = 0
    total_fte = 0
    weighted_aht = 0
    active_items = []

    for item in st.session_state.line_items:
        if item['volume'] > 0:
            multiplier = complexity_multipliers.get(item['complexity'], 1.0)
            effective_aht = item['base_aht'] * multiplier
            fte = calculate_line_item_fte(item, st.session_state.operations, multiplier)

            total_volume += item['volume']
            total_fte += fte
            weighted_aht += item['volume'] * effective_aht

            active_items.append({
                'name': item['name'],
                'channel': item['channel'],
                'complexity': item['complexity'],
                'volume': item['volume'],
                'effective_aht': effective_aht,
                'fte': fte
            })

    avg_aht = weighted_aht / total_volume if total_volume > 0 else 0

    # Summary metrics
    metric_cols = st.columns(4)
    with metric_cols[0]:
        st.metric("Active Line Items", len(active_items))
    with metric_cols[1]:
        st.metric("Total Monthly Volume", f"{total_volume:,}")
    with metric_cols[2]:
        st.metric("Weighted Avg AHT", f"{avg_aht:.1f} min")
    with metric_cols[3]:
        st.metric("Total FTE Required", total_fte)

    # Detailed breakdown table
    if active_items:
        st.markdown("#### Line Item Breakdown")
        df = pd.DataFrame(active_items)
        df.columns = ['Name', 'Channel', 'Complexity', 'Volume', 'Effective AHT', 'FTE']
        df['Volume'] = df['Volume'].apply(lambda x: f"{x:,}")
        df['Effective AHT'] = df['Effective AHT'].apply(lambda x: f"{x:.1f} min")
        st.dataframe(df, use_container_width=True, hide_index=True)

        # Pie chart of FTE distribution
        if len(active_items) > 1:
            fig = px.pie(
                values=[item['fte'] for item in active_items],
                names=[item['name'] for item in active_items],
                title="FTE Distribution by Line Item"
            )
            fig.update_traces(textposition='inside', textinfo='percent+label')
            st.plotly_chart(fig, use_container_width=True)


def render_staffing_operations_tab():
    """Render Staffing & Operations input tab with enhanced fields."""

    st.markdown('<p class="section-header">🎯 Service Level Targets</p>',
                unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)

    with col1:
        st.session_state.operations['target_sl'] = st.slider(
            "Target Service Level (%)",
            min_value=70,
            max_value=95,
            value=st.session_state.operations['target_sl'],
            help="Percentage of calls to be answered within target time"
        )

    with col2:
        st.session_state.operations['target_time'] = st.number_input(
            "Target Answer Time (seconds)",
            min_value=10,
            max_value=120,
            value=st.session_state.operations['target_time'],
            help="Target time to answer calls"
        )

    with col3:
        st.session_state.enhanced_staffing['service_credit'] = st.number_input(
            "Service Credit %",
            min_value=0.0,
            max_value=10.0,
            value=st.session_state.enhanced_staffing['service_credit'],
            step=0.5,
            help="Default 0%. Deviation requires approval."
        )
        if st.session_state.enhanced_staffing['service_credit'] > 0:
            st.markdown('<div class="deviation-warning">⚠️ Service credit deviation requires approval</div>', unsafe_allow_html=True)

    st.markdown("---")
    st.markdown('<p class="section-header">🕐 Operating Schedule</p>', unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    with col1:
        st.session_state.operations['operating_hours'] = st.number_input(
            "Operating Hours per Day",
            min_value=8,
            max_value=24,
            value=st.session_state.operations['operating_hours']
        )

    with col2:
        st.session_state.operations['operating_days'] = st.selectbox(
            "Operating Days per Week",
            options=[5, 6, 7],
            index=[5, 6, 7].index(st.session_state.operations['operating_days'])
        )

    st.markdown("---")
    st.markdown('<p class="section-header">📊 Efficiency & Absence Factors</p>', unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("**Shrinkage & Occupancy**")
        st.session_state.operations['shrinkage'] = st.slider(
            "Shrinkage %",
            min_value=15,
            max_value=45,
            value=st.session_state.operations['shrinkage'],
            help="Time lost to breaks, meetings, training, etc."
        )

        st.session_state.operations['occupancy_target'] = st.slider(
            "Occupancy Target %",
            min_value=70,
            max_value=95,
            value=st.session_state.operations['occupancy_target'],
            help="Target productive time percentage"
        )

    with col2:
        st.markdown("**Absence Breakdown**")
        st.session_state.enhanced_staffing['paid_absence'] = st.number_input(
            "Paid Absence % (Planned)",
            min_value=0.0,
            max_value=20.0,
            value=st.session_state.enhanced_staffing['paid_absence'],
            step=0.5,
            help="Planned paid time off (vacation, holidays, etc.) - Standard: 13%"
        )

        st.session_state.enhanced_staffing['unplanned_absence'] = st.number_input(
            "Unplanned Absence %",
            min_value=0.0,
            max_value=10.0,
            value=st.session_state.enhanced_staffing['unplanned_absence'],
            step=0.5,
            help="Sick days, emergency leave, etc. - Standard: 2%"
        )

        # Calculate and display total absence
        total_absence = st.session_state.enhanced_staffing['paid_absence'] + st.session_state.enhanced_staffing['unplanned_absence']
        st.metric("Total Absence", f"{total_absence:.1f}%")

        # Update the old absenteeism field for backward compatibility
        st.session_state.operations['absenteeism'] = int(total_absence)

    st.markdown("---")
    st.markdown('<p class="section-header">📉 Attrition & Contingency</p>', unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)

    with col1:
        st.session_state.enhanced_staffing['attrition_percent'] = st.number_input(
            "Attrition % (Monthly)",
            min_value=0.0,
            max_value=15.0,
            value=st.session_state.enhanced_staffing['attrition_percent'],
            step=0.1,
            help="Monthly attrition rate - varies by geography. Standard: 4.3%"
        )

        # Show geography-specific guidance
        geo = st.session_state.project_details.get('delivery_location', 'Offshore India')
        if 'India' in geo:
            st.caption("India typical: 3-5%")
        elif 'Philippines' in geo:
            st.caption("Philippines typical: 4-6%")
        elif 'LATAM' in geo or 'Mexico' in geo:
            st.caption("LATAM typical: 3-4%")
        elif 'US' in geo or 'UK' in geo:
            st.caption("Onshore typical: 2-3%")

    with col2:
        st.session_state.enhanced_staffing['contingency'] = st.number_input(
            "Contingency %",
            min_value=0.0,
            max_value=10.0,
            value=st.session_state.enhanced_staffing['contingency'],
            step=0.5,
            help="Additional buffer for unforeseen circumstances. Default: 0%"
        )
        if st.session_state.enhanced_staffing['contingency'] > 0:
            st.markdown('<div class="deviation-warning">⚠️ Contingency > 0% may need justification</div>', unsafe_allow_html=True)

    with col3:
        st.session_state.pyramid['seat_util'] = st.slider(
            "Seat Utilization %",
            min_value=70,
            max_value=100,
            value=st.session_state.pyramid['seat_util'],
            help="Physical seat utilization based on operating window"
        )

    # Summary Card
    st.markdown("---")
    st.markdown("### 📊 Staffing Parameters Summary")

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Shrinkage", f"{st.session_state.operations['shrinkage']}%")
    with col2:
        st.metric("Total Absence", f"{total_absence:.1f}%")
    with col3:
        st.metric("Attrition", f"{st.session_state.enhanced_staffing['attrition_percent']:.1f}%")
    with col4:
        productive_factor = 100 - st.session_state.operations['shrinkage'] - total_absence
        st.metric("Productive Factor", f"{productive_factor:.1f}%")


def render_geographic_rates_tab():
    """Render Geographic & Rates input tab."""

    st.markdown('<p class="section-header">🌍 Location Configuration</p>',
                unsafe_allow_html=True)

    if st.session_state.rate_card_loaded:
        # Show detailed info about what was loaded from rate card
        rate_card_fields = st.session_state.get('rate_card_fields', {})
        loaded_fields = ['Location', 'Rate']

        if rate_card_fields.get('currency'):
            loaded_fields.append('Currency')
        if rate_card_fields.get('shift_diff'):
            loaded_fields.append('Shift Differential')
        if rate_card_fields.get('allocation'):
            loaded_fields.append('Allocation')
        if rate_card_fields.get('cola'):
            loaded_fields.append('COLA')

        fields_str = ', '.join(loaded_fields)
        st.markdown(f"""
        <div class="success-box">
            <strong>📋 Loaded from Rate Card:</strong> {fields_str}<br>
            <small>Fields not in rate card use default values. You can modify any value below.</small>
        </div>
        """, unsafe_allow_html=True)

    col1, col2 = st.columns([3, 1])
    with col2:
        if st.button("➕ Add Location"):
            st.session_state.locations.append({
                'name': f'Location {len(st.session_state.locations) + 1}',
                'rate': 10.0,
                'currency': 'USD',
                'shift_diff': 10,
                'cola': [3.0, 3.0, 3.0, 3.0, 3.0],
                'allocation': 0
            })
            st.rerun()

    for idx, loc in enumerate(st.session_state.locations):
        with st.expander(f"📍 {loc['name']}", expanded=True):
            col1, col2, col3, col4 = st.columns([2, 1, 1, 1])

            with col1:
                st.session_state.locations[idx]['name'] = st.text_input(
                    "Location Name",
                    value=loc['name'],
                    key=f"loc_name_{idx}"
                )

            with col2:
                st.session_state.locations[idx]['rate'] = st.number_input(
                    "Hourly Rate ($)",
                    min_value=1.0,
                    value=float(loc['rate']),
                    step=0.5,
                    key=f"loc_rate_{idx}"
                )

            with col3:
                currencies = ['USD', 'EUR', 'GBP', 'INR', 'PHP', 'MXN']
                curr_idx = currencies.index(loc['currency']) if loc['currency'] in currencies else 0
                st.session_state.locations[idx]['currency'] = st.selectbox(
                    "Currency",
                    options=currencies,
                    index=curr_idx,
                    key=f"loc_curr_{idx}"
                )

            with col4:
                st.session_state.locations[idx]['shift_diff'] = st.number_input(
                    "Shift Diff %",
                    min_value=0,
                    max_value=50,
                    value=int(loc['shift_diff']),
                    key=f"loc_shift_{idx}"
                )

            st.markdown("**COLA Adjustments by Year:**")
            cola_cols = st.columns(5)
            for y in range(5):
                with cola_cols[y]:
                    if y < len(loc['cola']):
                        st.session_state.locations[idx]['cola'][y] = st.number_input(
                            f"Year {y+1} %",
                            min_value=0.0,
                            max_value=15.0,
                            value=float(loc['cola'][y]),
                            step=0.5,
                            key=f"loc_cola_{idx}_{y}"
                        )

            st.session_state.locations[idx]['allocation'] = st.slider(
                "Volume Allocation %",
                min_value=0,
                max_value=100,
                value=int(loc['allocation']),
                key=f"loc_alloc_{idx}"
            )

            if len(st.session_state.locations) > 1:
                if st.button("🗑️ Remove", key=f"remove_loc_{idx}"):
                    st.session_state.locations.pop(idx)
                    st.rerun()

    total_alloc = sum(loc['allocation'] for loc in st.session_state.locations)
    if total_alloc != 100:
        st.warning(f"⚠️ Total allocation is {total_alloc}%. Should equal 100%.")
    else:
        st.success("✅ Allocation totals 100%")


def render_pyramid_structure_tab():
    """Render Pyramid & Structure input tab with all 13 roles."""

    st.markdown('<p class="section-header">👥 Full Organizational Pyramid</p>',
                unsafe_allow_html=True)

    st.markdown("""
    <div class="info-box">
    Configure span of control for all roles. Standard spans are pre-set. Changes from standard require justification.
    </div>
    """, unsafe_allow_html=True)

    # Operations Leadership Section
    st.markdown("### 📊 Operations Leadership")

    col1, col2, col3 = st.columns(3)

    with col1:
        standard_tl = 18
        current_tl = st.session_state.enhanced_pyramid.get('tl_span', standard_tl)
        st.session_state.enhanced_pyramid['tl_span'] = st.number_input(
            "Team Leader Span",
            min_value=10,
            max_value=25,
            value=current_tl,
            help=f"Standard: {standard_tl} agents per TL"
        )
        if current_tl != standard_tl:
            st.markdown(f'<div class="deviation-warning">⚠️ Deviation from standard ({standard_tl})</div>', unsafe_allow_html=True)
        st.session_state.pyramid['tl_ratio'] = st.session_state.enhanced_pyramid['tl_span']

    with col2:
        standard_ops = 120
        current_ops = st.session_state.enhanced_pyramid.get('ops_manager_span', standard_ops)
        st.session_state.enhanced_pyramid['ops_manager_span'] = st.number_input(
            "Ops Manager Span",
            min_value=60,
            max_value=200,
            value=current_ops,
            help=f"Standard: {standard_ops} agents per Ops Manager"
        )
        if current_ops != standard_ops:
            st.markdown(f'<div class="deviation-warning">⚠️ Deviation from standard ({standard_ops})</div>', unsafe_allow_html=True)

    with col3:
        standard_dgm = 480
        current_dgm = st.session_state.enhanced_pyramid.get('dgm_ad_span', standard_dgm)
        st.session_state.enhanced_pyramid['dgm_ad_span'] = st.number_input(
            "DGM / AD Span",
            min_value=200,
            max_value=1000,
            value=current_dgm,
            help=f"Standard: {standard_dgm} agents per DGM/AD"
        )
        if current_dgm != standard_dgm:
            st.markdown(f'<div class="deviation-warning">⚠️ Deviation from standard ({standard_dgm})</div>', unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)

    with col1:
        standard_gm = 960
        current_gm = st.session_state.enhanced_pyramid.get('gm_director_span', standard_gm)
        st.session_state.enhanced_pyramid['gm_director_span'] = st.number_input(
            "GM / Director Span",
            min_value=400,
            max_value=2000,
            value=current_gm,
            help=f"Standard: {standard_gm} agents per GM/Director"
        )
        if current_gm != standard_gm:
            st.markdown(f'<div class="deviation-warning">⚠️ Deviation from standard ({standard_gm})</div>', unsafe_allow_html=True)

    with col2:
        st.markdown("**AM Span**")
        st.markdown("*Not applicable (10M+)*")
        st.session_state.enhanced_pyramid['am_span'] = 10000000

    with col3:
        st.markdown("**Sr Manager / AVP / VP Span**")
        st.markdown("*Not applicable (10M+)*")
        st.session_state.enhanced_pyramid['sr_manager_span'] = 10000000
        st.session_state.enhanced_pyramid['avp_vp_span'] = 10000000

    st.markdown("---")

    # Quality & Training Section
    st.markdown("### 🎯 Quality & Training")

    col1, col2, col3 = st.columns(3)

    with col1:
        standard_qa = 40
        current_qa = st.session_state.enhanced_pyramid.get('qa_span', standard_qa)
        st.session_state.enhanced_pyramid['qa_span'] = st.number_input(
            "QA Span",
            min_value=20,
            max_value=60,
            value=current_qa,
            help=f"Standard: {standard_qa} agents per QA"
        )
        if current_qa != standard_qa:
            st.markdown(f'<div class="deviation-warning">⚠️ Deviation from standard ({standard_qa})</div>', unsafe_allow_html=True)
        st.session_state.pyramid['qa_ratio'] = st.session_state.enhanced_pyramid['qa_span']

    with col2:
        standard_trainer = 75
        current_trainer = st.session_state.enhanced_pyramid.get('trainer_span', standard_trainer)
        st.session_state.enhanced_pyramid['trainer_span'] = st.number_input(
            "Trainer Span",
            min_value=40,
            max_value=100,
            value=current_trainer,
            help=f"Standard: {standard_trainer} agents per Trainer"
        )
        if current_trainer != standard_trainer:
            st.markdown(f'<div class="deviation-warning">⚠️ Deviation from standard ({standard_trainer})</div>', unsafe_allow_html=True)
        st.session_state.support['training_ratio'] = st.session_state.enhanced_pyramid['trainer_span']

    with col3:
        standard_wfm = 100
        current_wfm = st.session_state.enhanced_pyramid.get('rta_wfm_span', standard_wfm)
        st.session_state.enhanced_pyramid['rta_wfm_span'] = st.number_input(
            "RTA/WFM Span",
            min_value=50,
            max_value=150,
            value=current_wfm,
            help=f"Standard: {standard_wfm} agents per RTA/WFM"
        )
        if current_wfm != standard_wfm:
            st.markdown(f'<div class="deviation-warning">⚠️ Deviation from standard ({standard_wfm})</div>', unsafe_allow_html=True)
        st.session_state.support['wfm_ratio'] = st.session_state.enhanced_pyramid['rta_wfm_span']

    st.markdown("---")

    # Specialized Resources Section
    st.markdown("### 🔧 Specialized Resources")

    col1, col2, col3 = st.columns(3)

    with col1:
        standard_sme = 10000000
        st.markdown("**SME Span**")
        st.markdown("*As needed (10M+)*")
        st.session_state.enhanced_pyramid['sme_span'] = 10000000

    with col2:
        standard_transition = 100
        current_transition = st.session_state.enhanced_pyramid.get('transition_resource_span', standard_transition)
        st.session_state.enhanced_pyramid['transition_resource_span'] = st.number_input(
            "Transition Resource Span",
            min_value=50,
            max_value=200,
            value=current_transition,
            help=f"Standard: {standard_transition} agents per Transition Resource"
        )
        if current_transition != standard_transition:
            st.markdown(f'<div class="deviation-warning">⚠️ Deviation from standard ({standard_transition})</div>', unsafe_allow_html=True)

    with col3:
        standard_pex = 400
        current_pex = st.session_state.enhanced_pyramid.get('pex_resource_span', standard_pex)
        st.session_state.enhanced_pyramid['pex_resource_span'] = st.number_input(
            "PEx Resource Span",
            min_value=200,
            max_value=800,
            value=current_pex,
            help=f"Standard: {standard_pex} agents per PEx Resource"
        )
        if current_pex != standard_pex:
            st.markdown(f'<div class="deviation-warning">⚠️ Deviation from standard ({standard_pex})</div>', unsafe_allow_html=True)

    st.markdown("---")

    # Pyramid Preview
    st.markdown('<p class="section-header">📊 Pyramid Preview (per 100 agents)</p>', unsafe_allow_html=True)

    preview_agents = 100

    # Calculate all roles
    tl_count = math.ceil(preview_agents / st.session_state.enhanced_pyramid['tl_span'])
    ops_mgr_count = math.ceil(preview_agents / st.session_state.enhanced_pyramid['ops_manager_span'])
    dgm_count = math.ceil(preview_agents / st.session_state.enhanced_pyramid['dgm_ad_span'])
    gm_count = math.ceil(preview_agents / st.session_state.enhanced_pyramid['gm_director_span'])
    qa_count = math.ceil(preview_agents / st.session_state.enhanced_pyramid['qa_span'])
    trainer_count = math.ceil(preview_agents / st.session_state.enhanced_pyramid['trainer_span'])
    wfm_count = math.ceil(preview_agents / st.session_state.enhanced_pyramid['rta_wfm_span'])
    transition_count = math.ceil(preview_agents / st.session_state.enhanced_pyramid['transition_resource_span'])
    pex_count = math.ceil(preview_agents / st.session_state.enhanced_pyramid['pex_resource_span'])

    col1, col2 = st.columns(2)

    with col1:
        # Operations pyramid
        fig = go.Figure(go.Funnel(
            y=['Agents', 'Team Leaders', 'Ops Managers', 'DGM/AD', 'GM/Director'],
            x=[preview_agents, tl_count, ops_mgr_count, dgm_count, gm_count],
            textinfo="value+percent initial",
            marker={"color": ["#1B2B4B", "#2A3F5F", "#E85D04", "#0096D6", "#28A745"]}
        ))
        fig.update_layout(title="Operations Pyramid", height=350)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        # Support functions
        fig = go.Figure(data=[go.Bar(
            x=['QA', 'Trainer', 'WFM/RTA', 'Transition', 'PEx'],
            y=[qa_count, trainer_count, wfm_count, transition_count, pex_count],
            marker_color=['#0096D6', '#E85D04', '#28A745', '#6B7C93', '#1B2B4B'],
            text=[qa_count, trainer_count, wfm_count, transition_count, pex_count],
            textposition='auto'
        )])
        fig.update_layout(title="Support Functions", height=350, yaxis_title="Headcount")
        st.plotly_chart(fig, use_container_width=True)

    # Summary Table
    st.markdown("### 📋 Full Pyramid Summary")

    pyramid_data = {
        'Role': ['Agents', 'Team Leaders', 'Ops Managers', 'DGM/AD', 'GM/Director',
                'QA', 'Trainers', 'WFM/RTA', 'Transition Resources', 'PEx Resources'],
        'Span': ['-', st.session_state.enhanced_pyramid['tl_span'],
                st.session_state.enhanced_pyramid['ops_manager_span'],
                st.session_state.enhanced_pyramid['dgm_ad_span'],
                st.session_state.enhanced_pyramid['gm_director_span'],
                st.session_state.enhanced_pyramid['qa_span'],
                st.session_state.enhanced_pyramid['trainer_span'],
                st.session_state.enhanced_pyramid['rta_wfm_span'],
                st.session_state.enhanced_pyramid['transition_resource_span'],
                st.session_state.enhanced_pyramid['pex_resource_span']],
        'Standard': ['-', 18, 120, 480, 960, 40, 75, 100, 100, 400],
        'Per 100 Agents': [100, tl_count, ops_mgr_count, dgm_count, gm_count,
                         qa_count, trainer_count, wfm_count, transition_count, pex_count]
    }

    pyramid_df = pd.DataFrame(pyramid_data)
    st.dataframe(pyramid_df, use_container_width=True, hide_index=True)


def render_transition_ramp_tab():
    """Render Transition & Ramp input tab with enhanced training phases."""

    st.markdown('<p class="section-header">🚀 Knowledge Transfer & Training</p>',
                unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)

    with col1:
        st.session_state.transition['kt_months'] = st.number_input(
            "Knowledge Transfer (months)",
            min_value=1,
            max_value=6,
            value=st.session_state.transition['kt_months'],
            help="Duration of knowledge transfer phase"
        )

    with col2:
        st.session_state.transition['dual_run_weeks'] = st.number_input(
            "Dual Running (weeks)",
            min_value=0,
            max_value=8,
            value=st.session_state.transition['dual_run_weeks'],
            help="Parallel operation period"
        )

    with col3:
        st.session_state.transition['transition_team_cost'] = st.number_input(
            "Transition Team Cost ($/month)",
            min_value=10000,
            max_value=200000,
            value=st.session_state.transition['transition_team_cost'],
            step=5000,
            help="Monthly cost of dedicated transition team"
        )

    st.markdown("---")

    # Training Phases Section
    st.markdown('<p class="section-header">📚 Training Phases</p>', unsafe_allow_html=True)

    st.markdown("""
    <div class="info-box">
    Training is split into Preprocess (classroom/e-learning) and Process (OJT/nesting) phases with different yield rates.
    </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### Preprocess Training")
        st.session_state.enhanced_transition['preprocess_weeks'] = st.number_input(
            "Preprocess Duration (weeks)",
            min_value=1,
            max_value=8,
            value=st.session_state.enhanced_transition['preprocess_weeks'],
            help="Classroom/e-learning training duration"
        )

        st.session_state.enhanced_transition['preprocess_yield'] = st.slider(
            "Preprocess Training Yield %",
            min_value=80,
            max_value=100,
            value=st.session_state.enhanced_transition['preprocess_yield'],
            help="Expected pass rate for preprocess training. Standard: 100%"
        )

        if st.session_state.enhanced_transition['preprocess_yield'] < 100:
            st.markdown('<div class="deviation-warning">⚠️ Yield below 100% will increase hiring needs</div>', unsafe_allow_html=True)

    with col2:
        st.markdown("### Process Training")
        st.session_state.enhanced_transition['process_weeks'] = st.number_input(
            "Process Duration (weeks)",
            min_value=1,
            max_value=12,
            value=st.session_state.enhanced_transition['process_weeks'],
            help="OJT/nesting training duration"
        )

        st.session_state.enhanced_transition['process_yield'] = st.slider(
            "Process Training Yield %",
            min_value=60,
            max_value=100,
            value=st.session_state.enhanced_transition['process_yield'],
            help="Expected pass rate for process training. Standard: 85%"
        )

        if st.session_state.enhanced_transition['process_yield'] < 85:
            st.markdown('<div class="deviation-warning">⚠️ Yield below standard (85%)</div>', unsafe_allow_html=True)

    # Update the combined training weeks for backward compatibility
    total_training_weeks = st.session_state.enhanced_transition['preprocess_weeks'] + st.session_state.enhanced_transition['process_weeks']
    st.session_state.transition['training_weeks'] = total_training_weeks

    # Training Summary
    st.markdown("---")
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Total Training", f"{total_training_weeks} weeks")
    with col2:
        combined_yield = (st.session_state.enhanced_transition['preprocess_yield'] / 100) * (st.session_state.enhanced_transition['process_yield'] / 100) * 100
        st.metric("Combined Yield", f"{combined_yield:.1f}%")
    with col3:
        # Calculate hire-to-productive ratio
        if combined_yield > 0:
            hire_ratio = 100 / combined_yield
            st.metric("Hire:Productive Ratio", f"{hire_ratio:.2f}:1")
    with col4:
        attrition_during_training = st.session_state.enhanced_staffing.get('attrition_percent', 4.3) * (total_training_weeks / 4)
        st.metric("Training Attrition Est.", f"{attrition_during_training:.1f}%")

    st.markdown("---")
    st.markdown('<p class="section-header">📈 Ramp Timeline</p>', unsafe_allow_html=True)

    col1, col2 = st.columns([1, 2])

    with col1:
        st.session_state.transition['ramp_months'] = st.number_input(
            "Ramp Duration (months)",
            min_value=1,
            max_value=6,
            value=st.session_state.transition['ramp_months']
        )

        st.markdown("**Productivity Curve:**")
        for i in range(4):
            st.session_state.transition['ramp_curve'][i] = st.number_input(
                f"Month {i+1} %",
                min_value=30,
                max_value=100,
                value=st.session_state.transition['ramp_curve'][i],
                key=f"ramp_{i}"
            )

    with col2:
        months = list(range(1, 5))
        productivity = st.session_state.transition['ramp_curve']

        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=months,
            y=productivity,
            mode='lines+markers',
            name='Productivity',
            line=dict(color='#E85D04', width=3),
            marker=dict(size=10)
        ))

        fig.add_hline(y=100, line_dash="dash", line_color="#28A745",
                     annotation_text="Full Productivity")

        fig.update_layout(
            title="Productivity Ramp Curve",
            xaxis_title="Month",
            yaxis_title="Productivity %",
            yaxis_range=[0, 110],
            height=300
        )

        st.plotly_chart(fig, use_container_width=True)

    # Transition Timeline Visualization
    st.markdown("---")
    st.markdown('<p class="section-header">📅 Transition Timeline Overview</p>', unsafe_allow_html=True)

    # Create timeline data
    timeline_fig = go.Figure()

    # Knowledge Transfer
    kt_weeks = st.session_state.transition['kt_months'] * 4
    timeline_fig.add_trace(go.Bar(
        name='Knowledge Transfer',
        x=[kt_weeks],
        y=['Timeline'],
        orientation='h',
        marker_color='#1B2B4B',
        text=[f"KT: {kt_weeks}w"],
        textposition='inside'
    ))

    # Preprocess Training
    preprocess_weeks = st.session_state.enhanced_transition['preprocess_weeks']
    timeline_fig.add_trace(go.Bar(
        name='Preprocess Training',
        x=[preprocess_weeks],
        y=['Timeline'],
        orientation='h',
        marker_color='#0096D6',
        text=[f"Preprocess: {preprocess_weeks}w"],
        textposition='inside'
    ))

    # Process Training
    process_weeks = st.session_state.enhanced_transition['process_weeks']
    timeline_fig.add_trace(go.Bar(
        name='Process Training',
        x=[process_weeks],
        y=['Timeline'],
        orientation='h',
        marker_color='#E85D04',
        text=[f"Process: {process_weeks}w"],
        textposition='inside'
    ))

    # Dual Running
    dual_weeks = st.session_state.transition['dual_run_weeks']
    if dual_weeks > 0:
        timeline_fig.add_trace(go.Bar(
            name='Dual Running',
            x=[dual_weeks],
            y=['Timeline'],
            orientation='h',
            marker_color='#28A745',
            text=[f"Dual: {dual_weeks}w"],
            textposition='inside'
        ))

    # Ramp
    ramp_weeks = st.session_state.transition['ramp_months'] * 4
    timeline_fig.add_trace(go.Bar(
        name='Ramp Period',
        x=[ramp_weeks],
        y=['Timeline'],
        orientation='h',
        marker_color='#6B7C93',
        text=[f"Ramp: {ramp_weeks}w"],
        textposition='inside'
    ))

    timeline_fig.update_layout(
        barmode='stack',
        height=150,
        showlegend=True,
        legend=dict(orientation='h', yanchor='bottom', y=1.02),
        xaxis_title="Weeks",
        margin=dict(l=20, r=20, t=40, b=40)
    )

    st.plotly_chart(timeline_fig, use_container_width=True)

    total_weeks = kt_weeks + preprocess_weeks + process_weeks + dual_weeks + ramp_weeks
    st.markdown(f"**Total Transition Timeline: {total_weeks} weeks ({total_weeks/4:.1f} months)**")


def render_support_costs_tab():
    """Render Support Costs input tab."""

    st.markdown('<p class="section-header">🏢 Overhead Percentages</p>',
                unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)

    with col1:
        st.session_state.support['it_overhead'] = st.number_input(
            "IT Overhead %",
            min_value=0.0,
            max_value=15.0,
            value=st.session_state.support['it_overhead'],
            step=0.5,
            help="IT infrastructure and support costs"
        )

    with col2:
        st.session_state.support['hr_overhead'] = st.number_input(
            "HR Overhead %",
            min_value=0.0,
            max_value=10.0,
            value=st.session_state.support['hr_overhead'],
            step=0.5,
            help="HR and recruitment costs"
        )

    with col3:
        st.session_state.support['finance_overhead'] = st.number_input(
            "Finance Overhead %",
            min_value=0.0,
            max_value=10.0,
            value=st.session_state.support['finance_overhead'],
            step=0.5,
            help="Finance and admin costs"
        )

    st.markdown("---")
    st.markdown('<p class="section-header">👨‍💼 Support Teams</p>', unsafe_allow_html=True)

    st.markdown("**Workforce Management**")
    col1, col2 = st.columns(2)
    with col1:
        st.session_state.support['wfm_ratio'] = st.number_input(
            "Agents per WFM",
            min_value=30,
            max_value=100,
            value=st.session_state.support['wfm_ratio']
        )
    with col2:
        st.session_state.support['wfm_salary'] = st.number_input(
            "WFM Monthly Salary ($)",
            min_value=2000,
            max_value=10000,
            value=st.session_state.support['wfm_salary'],
            step=500
        )

    st.markdown("**Quality Team**")
    col1, col2 = st.columns(2)
    with col1:
        st.session_state.support['quality_ratio'] = st.number_input(
            "Agents per Quality Analyst",
            min_value=15,
            max_value=50,
            value=st.session_state.support['quality_ratio']
        )
    with col2:
        st.session_state.support['quality_salary'] = st.number_input(
            "Quality Monthly Salary ($)",
            min_value=2000,
            max_value=8000,
            value=st.session_state.support['quality_salary'],
            step=500
        )

    st.markdown("**Training Team**")
    col1, col2 = st.columns(2)
    with col1:
        st.session_state.support['training_ratio'] = st.number_input(
            "Agents per Trainer",
            min_value=25,
            max_value=75,
            value=st.session_state.support['training_ratio']
        )
    with col2:
        st.session_state.support['training_salary'] = st.number_input(
            "Trainer Monthly Salary ($)",
            min_value=2000,
            max_value=8000,
            value=st.session_state.support['training_salary'],
            step=500
        )


def render_billing_config_tab():
    """Render Billing Configuration tab."""

    st.markdown('<p class="section-header">💳 Billing Configuration</p>',
                unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### Pricing Model")

        # Pricing Model Toggle
        pricing_model_options = ['FTE', 'Paid Hour']
        current_model = st.session_state.billing_config['pricing_model']

        model_cols = st.columns(2)
        for i, model in enumerate(pricing_model_options):
            with model_cols[i]:
                if st.button(
                    model,
                    key=f"pricing_model_{model}",
                    type="primary" if current_model == model else "secondary",
                    use_container_width=True
                ):
                    st.session_state.billing_config['pricing_model'] = model
                    st.rerun()

        st.markdown("---")

        st.session_state.billing_config['billable_units'] = st.selectbox(
            "Billable Units",
            options=['Productive Hours', 'Paid Hours', 'Per Transaction', 'Per Minute', 'FTE'],
            index=['Productive Hours', 'Paid Hours', 'Per Transaction', 'Per Minute', 'FTE'].index(
                st.session_state.billing_config['billable_units'])
        )

        st.session_state.billing_config['billing_currency'] = st.selectbox(
            "Billing Currency",
            options=['USD', 'GBP', 'EUR', 'INR', 'AUD'],
            index=['USD', 'GBP', 'EUR', 'INR', 'AUD'].index(
                st.session_state.billing_config['billing_currency'])
        )

    with col2:
        st.markdown("### Billable Roles")

        st.session_state.billing_config['support_billable'] = st.checkbox(
            "Support Staff Billable",
            value=st.session_state.billing_config['support_billable'],
            help="Include support functions in billing"
        )

        st.session_state.billing_config['tl_billable'] = st.checkbox(
            "Team Leaders Billable",
            value=st.session_state.billing_config['tl_billable'],
            help="Include Team Leaders in billing calculation"
        )

        st.session_state.billing_config['qa_billable'] = st.checkbox(
            "QA Staff Billable",
            value=st.session_state.billing_config['qa_billable'],
            help="Include QA staff in billing calculation"
        )

        st.session_state.billing_config['trainer_billable'] = st.checkbox(
            "Trainers Billable",
            value=st.session_state.billing_config['trainer_billable'],
            help="Include Trainers in billing calculation"
        )

    st.markdown("---")

    # Training Billing Section
    st.markdown("### 📚 Training Billing")
    col1, col2, col3 = st.columns(3)

    with col1:
        st.session_state.billing_config['training_billable'] = st.checkbox(
            "Training Period Billable",
            value=st.session_state.billing_config['training_billable'],
            help="Bill client for training period"
        )

    with col2:
        st.session_state.billing_config['training_rate_percent'] = st.slider(
            "Training Rate (%)",
            min_value=0,
            max_value=100,
            value=st.session_state.billing_config['training_rate_percent'],
            disabled=not st.session_state.billing_config['training_billable'],
            help="Percentage of standard rate charged during training"
        )

    with col3:
        st.metric(
            "Training Rate Applied",
            f"{st.session_state.billing_config['training_rate_percent']}%" if st.session_state.billing_config['training_billable'] else "N/A"
        )

    st.markdown("---")

    # Annual Adjustments Section
    st.markdown("### 📈 Annual Adjustments")
    col1, col2 = st.columns(2)

    with col1:
        st.session_state.billing_config['yoy_indexation'] = st.checkbox(
            "Y-O-Y Price Indexation",
            value=st.session_state.billing_config['yoy_indexation'],
            help="Apply year-over-year price increases"
        )

        if st.session_state.billing_config['yoy_indexation']:
            st.markdown("""
            <div class="info-box">
            Price will be adjusted annually based on the rate escalation % set in Contract Terms.
            </div>
            """, unsafe_allow_html=True)

    with col2:
        cola_enabled = st.checkbox(
            "COLA Enabled",
            value=st.session_state.enhanced_staffing.get('cola_enabled', True),
            help="Apply Cost of Living Adjustments"
        )
        st.session_state.enhanced_staffing['cola_enabled'] = cola_enabled

        if not cola_enabled:
            st.markdown("""
            <div class="warning-box">
            ⚠️ COLA deviation requires approval
            </div>
            """, unsafe_allow_html=True)

    # Summary Card
    st.markdown("---")
    st.markdown("### 📊 Billing Summary")

    summary_text = f"""
    **Model:** {st.session_state.billing_config['pricing_model']} |
    **Units:** {st.session_state.billing_config['billable_units']} |
    **Currency:** {st.session_state.billing_config['billing_currency']}
    """
    st.markdown(summary_text)

    billable_roles = []
    if st.session_state.billing_config['tl_billable']:
        billable_roles.append("Team Leaders")
    if st.session_state.billing_config['qa_billable']:
        billable_roles.append("QA")
    if st.session_state.billing_config['trainer_billable']:
        billable_roles.append("Trainers")
    if st.session_state.billing_config['support_billable']:
        billable_roles.append("Support Staff")

    if billable_roles:
        st.markdown(f"**Billable Roles:** {', '.join(billable_roles)}")
    else:
        st.markdown("**Billable Roles:** Agents only")


def render_contract_terms_tab():
    """Render Contract Terms input tab."""

    st.markdown('<p class="section-header">📝 Contract Configuration</p>',
                unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    with col1:
        st.session_state.contract['duration_years'] = st.selectbox(
            "Contract Duration",
            options=[1, 2, 3, 4, 5],
            index=[1, 2, 3, 4, 5].index(st.session_state.contract['duration_years']),
            format_func=lambda x: f"{x} Year{'s' if x > 1 else ''}"
        )

        st.session_state.contract['volume_commitment'] = st.slider(
            "Volume Commitment %",
            min_value=70,
            max_value=100,
            value=st.session_state.contract['volume_commitment'],
            help="Minimum volume guarantee"
        )

    with col2:
        st.session_state.contract['rate_escalation'] = st.number_input(
            "Annual Rate Escalation %",
            min_value=0.0,
            max_value=10.0,
            value=st.session_state.contract['rate_escalation'],
            step=0.5,
            help="Annual price increase"
        )

        st.session_state.contract['payment_terms'] = st.selectbox(
            "Payment Terms (days)",
            options=[15, 30, 45, 60],
            index=[15, 30, 45, 60].index(st.session_state.contract['payment_terms'])
        )

    st.markdown("---")
    st.markdown('<p class="section-header">💰 Margin Configuration</p>', unsafe_allow_html=True)

    st.session_state.contract['margin_percent'] = st.slider(
        "Target Margin %",
        min_value=5,
        max_value=30,
        value=st.session_state.contract['margin_percent'],
        help="Target profit margin on operating costs"
    )

    st.markdown("---")
    st.markdown("**Margin Impact Preview:**")

    sample_cost = 100000
    margin = st.session_state.contract['margin_percent'] / 100
    sample_price = sample_cost * (1 + margin)
    sample_profit = sample_price - sample_cost

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Sample Cost", f"${sample_cost:,.0f}")
    with col2:
        st.metric("Sell Price", f"${sample_price:,.0f}")
    with col3:
        st.metric("Gross Profit", f"${sample_profit:,.0f}")


def render_commercial_summary_table(years_data: list):
    """Render Commercial Summary table with pricing roles and P&L Summary."""

    current = years_data[0]
    duration = len(years_data)

    # Get pyramid data for billable counts
    pyramid = current['pyramid']

    # Get billing config
    billing = st.session_state.get('billing_config', {})

    # Calculate billable counts based on settings
    fte_count = pyramid['agents']
    tl_count = pyramid['team_leads'] if billing.get('tl_billable', False) else 0
    qa_count = pyramid['qa_specialists'] if billing.get('qa_billable', False) else 0
    trainer_count = pyramid.get('trainers', 0) if billing.get('trainer_billable', False) else 0

    # Calculate hours (assuming standard 173.33 hours/month per FTE)
    monthly_hours = 173.33
    fte_hours = fte_count * monthly_hours
    tl_hours = tl_count * monthly_hours
    qa_hours = qa_count * monthly_hours
    trainer_hours = trainer_count * monthly_hours

    # Get blended rate
    blended_rate = sum(loc['rate'] * loc['allocation'] / 100 for loc in st.session_state.locations)

    # Calculate Y1 margin
    y1_revenue = years_data[0]['annual_with_margin']
    y1_cost = years_data[0]['annual_operating']
    y1_margin_pct = ((y1_revenue - y1_cost) / y1_revenue * 100) if y1_revenue > 0 else 0

    # Calculate deal term margin (average across all years)
    total_revenue = sum(y['annual_with_margin'] for y in years_data)
    total_cost = sum(y['annual_operating'] for y in years_data)
    deal_margin_pct = ((total_revenue - total_cost) / total_revenue * 100) if total_revenue > 0 else 0

    # Commercial Summary Table
    st.markdown("### 📊 Commercial Summary")

    commercial_data = {
        'Pricing Roles': ['FTE (Agents)', 'Team Leaders', 'QA', 'Trainer'],
        'Billable Count': [fte_count, tl_count, qa_count, trainer_count],
        'Paid Hours/Month': [f"{fte_hours:,.0f}", f"{tl_hours:,.0f}", f"{qa_hours:,.0f}", f"{trainer_hours:,.0f}"],
        'Consol Margin% - Y1': [f"{y1_margin_pct:.1f}%", f"{y1_margin_pct:.1f}%", f"{y1_margin_pct:.1f}%", f"{y1_margin_pct:.1f}%"],
        'Deal Term Margin%': [f"{deal_margin_pct:.1f}%", f"{deal_margin_pct:.1f}%", f"{deal_margin_pct:.1f}%", f"{deal_margin_pct:.1f}%"]
    }

    df_commercial = pd.DataFrame(commercial_data)
    st.dataframe(df_commercial, use_container_width=True, hide_index=True)

    # P&L Summary Table
    st.markdown("### 💰 P&L Summary")

    # Build year columns
    pnl_data = {
        'P&L Summary': ['Revenues', 'Account Margin', 'Account Margin %']
    }

    # Add year columns
    for i, year_data in enumerate(years_data):
        year_num = i + 1
        revenue = year_data['annual_with_margin']
        cost = year_data['annual_operating']
        margin = revenue - cost
        margin_pct = (margin / revenue * 100) if revenue > 0 else 0

        pnl_data[f'Year{year_num}'] = [
            f"${revenue:,.0f}",
            f"${margin:,.0f}",
            f"{margin_pct:.1f}%"
        ]

    # Add consolidated column
    total_revenue = sum(y['annual_with_margin'] for y in years_data)
    total_margin = total_revenue - total_cost
    avg_margin_pct = (total_margin / total_revenue * 100) if total_revenue > 0 else 0

    pnl_data[f'{duration}yr_Consol'] = [
        f"${total_revenue:,.0f}",
        f"${total_margin:,.0f}",
        f"{avg_margin_pct:.1f}%"
    ]

    df_pnl = pd.DataFrame(pnl_data)
    st.dataframe(df_pnl, use_container_width=True, hide_index=True)


def render_live_pricing_summary():
    """Render live pricing dashboard showing current configuration metrics."""

    # Calculate current pricing
    current_pricing = calculate_full_pricing(1)

    # Get line items for volume calculation
    line_items = st.session_state.get('line_items', [])
    total_volume = sum(item['volume'] for item in line_items if item['volume'] > 0)

    # Calculate key metrics
    total_fte = current_pricing['pyramid']['total_fte']
    monthly_cost = current_pricing['monthly_operating']
    annual_revenue = current_pricing['annual_with_margin']
    margin_percent = st.session_state.contract['margin_percent']
    cost_per_contact = monthly_cost / total_volume if total_volume > 0 else 0
    blended_rate = sum(loc['rate'] * loc['allocation'] / 100 for loc in st.session_state.locations)

    # Calculate gross profit
    annual_cost = current_pricing['annual_operating']
    gross_profit = annual_revenue - annual_cost

    st.markdown("""
    <div style="background: linear-gradient(135deg, #1B2B4B 0%, #2A3F5F 100%);
                padding: 20px; border-radius: 12px; margin-bottom: 20px;">
        <div style="color: white; font-size: 1.1rem; font-weight: 600; margin-bottom: 15px;">
            💰 LIVE PRICING - Current Configuration
        </div>
    """, unsafe_allow_html=True)

    # Metrics row
    metric_cols = st.columns(6)

    with metric_cols[0]:
        st.metric("Total FTE", f"{total_fte:.0f}")

    with metric_cols[1]:
        st.metric("Monthly Cost", f"${monthly_cost:,.0f}")

    with metric_cols[2]:
        st.metric("Annual Revenue", f"${annual_revenue:,.0f}")

    with metric_cols[3]:
        st.metric("Margin", f"{margin_percent}%")

    with metric_cols[4]:
        st.metric("Cost/Contact", f"${cost_per_contact:.2f}")

    with metric_cols[5]:
        st.metric("Blended Rate", f"${blended_rate:.2f}/hr")

    st.markdown("</div>", unsafe_allow_html=True)

    # Charts row
    chart_col1, chart_col2 = st.columns(2)

    with chart_col1:
        # Cost Breakdown Pie Chart
        loc_costs = current_pricing['location_costs']
        labels = []
        values = []

        for loc_name, loc_data in loc_costs.items():
            if loc_name != 'total_monthly_cost' and isinstance(loc_data, dict):
                labels.append(loc_name)
                values.append(loc_data.get('total_monthly', 0))

        # Add support costs
        labels.append('Support Functions')
        values.append(current_pricing.get('support_monthly', 0))

        if values and sum(values) > 0:
            fig_cost = go.Figure(data=[go.Pie(
                labels=labels,
                values=values,
                hole=0.4,
                marker_colors=['#1B2B4B', '#2A3F5F', '#E85D04', '#0096D6', '#28A745'][:len(labels)]
            )])
            fig_cost.update_layout(
                title="Cost Distribution",
                height=250,
                margin=dict(t=40, b=20, l=20, r=20),
                showlegend=True,
                legend=dict(orientation="h", yanchor="bottom", y=-0.2)
            )
            st.plotly_chart(fig_cost, use_container_width=True)

    with chart_col2:
        # Location FTE Bar Chart
        locations = st.session_state.locations
        loc_names = [loc['name'] for loc in locations]
        loc_fte = [total_fte * loc['allocation'] / 100 for loc in locations]

        if loc_fte and sum(loc_fte) > 0:
            fig_fte = go.Figure(data=[go.Bar(
                x=loc_names,
                y=loc_fte,
                marker_color=['#1B2B4B', '#E85D04', '#0096D6'][:len(loc_names)]
            )])
            fig_fte.update_layout(
                title="FTE by Location",
                height=250,
                margin=dict(t=40, b=20, l=20, r=20),
                xaxis_title="",
                yaxis_title="FTE"
            )
            st.plotly_chart(fig_fte, use_container_width=True)

    # Return pricing data for use in scenario save
    return {
        'total_fte': total_fte,
        'monthly_cost': monthly_cost,
        'annual_revenue': annual_revenue,
        'margin_percent': margin_percent,
        'cost_per_contact': cost_per_contact,
        'blended_rate': blended_rate,
        'total_volume': total_volume,
        'gross_profit': gross_profit
    }


def render_scenario_tab():
    """Render Scenario Analysis tab for comparing different configurations."""

    st.markdown('<p class="section-header">📊 Scenario Analysis</p>',
                unsafe_allow_html=True)

    # Live Pricing Dashboard at the top
    live_metrics = render_live_pricing_summary()

    st.markdown("---")

    # Scenario Management Section
    col1, col2, col3 = st.columns([2, 1, 1])

    with col1:
        scenario_name = st.text_input(
            "Scenario Name",
            placeholder="e.g., Option 1 - Cost Optimized",
            key="new_scenario_name"
        )

    with col2:
        st.markdown("<div style='margin-top:28px;'></div>", unsafe_allow_html=True)
        if st.button("💾 Save Current as Scenario", use_container_width=True):
            if scenario_name:
                save_scenario(scenario_name)
                st.success(f"Scenario '{scenario_name}' saved!")
                st.rerun()
            else:
                st.warning("Please enter a scenario name")

    with col3:
        st.markdown("<div style='margin-top:28px;'></div>", unsafe_allow_html=True)
        if st.button("🗑️ Clear All Scenarios", use_container_width=True):
            st.session_state.scenarios = {'saved': [], 'comparison': []}
            st.success("All scenarios cleared")
            st.rerun()

    st.markdown("---")

    # Quick Scenario Buttons
    st.markdown("### ⚡ Quick Scenarios")
    st.markdown("Apply quick modifications to current configuration:")

    quick_cols = st.columns(4)

    with quick_cols[0]:
        if st.button("📈 +20% Volume", use_container_width=True, key="quick_plus20"):
            apply_volume_scenario(1.2)
            st.success("Applied +20% volume to all line items")
            st.rerun()

    with quick_cols[1]:
        if st.button("📉 -10% Volume", use_container_width=True, key="quick_minus10"):
            apply_volume_scenario(0.9)
            st.success("Applied -10% volume to all line items")
            st.rerun()

    with quick_cols[2]:
        if st.button("🌏 Max Offshore", use_container_width=True, key="quick_offshore"):
            apply_location_scenario('offshore')
            st.success("Applied 100% offshore allocation")
            st.rerun()

    with quick_cols[3]:
        if st.button("⚖️ Balanced Mix", use_container_width=True, key="quick_balanced"):
            apply_location_scenario('balanced')
            st.success("Applied balanced location mix")
            st.rerun()

    st.markdown("---")

    # Saved Scenarios Section
    st.markdown("### 📁 Saved Scenarios")

    saved_scenarios = st.session_state.scenarios.get('saved', [])

    if not saved_scenarios:
        st.info("No scenarios saved yet. Save your current configuration to start comparing.")
    else:
        # Scenario selection for comparison
        scenario_names = [s['name'] for s in saved_scenarios]

        selected_scenarios = st.multiselect(
            "Select scenarios to compare (max 3)",
            options=scenario_names,
            max_selections=3,
            key="scenario_comparison_select"
        )

        # Display saved scenarios
        st.markdown("#### Saved Scenarios List")

        for i, scenario in enumerate(saved_scenarios):
            with st.expander(f"📋 {scenario['name']} - {scenario['timestamp']}"):
                col1, col2, col3 = st.columns([2, 1, 1])

                with col1:
                    st.markdown(f"**Line Items:** {scenario['summary'].get('line_item_count', 'N/A')}")
                    st.markdown(f"**Total Volume:** {scenario['summary'].get('total_volume', 0):,}")
                    st.markdown(f"**Total FTE:** {scenario['summary'].get('total_fte', 0)}")

                with col2:
                    if st.button("📥 Load", key=f"load_{i}", use_container_width=True):
                        load_scenario(scenario['name'])
                        st.success(f"Loaded scenario: {scenario['name']}")
                        st.rerun()

                with col3:
                    if st.button("🗑️ Delete", key=f"delete_{i}", use_container_width=True):
                        delete_scenario(scenario['name'])
                        st.success(f"Deleted scenario: {scenario['name']}")
                        st.rerun()

        # Comparison Section
        if selected_scenarios and len(selected_scenarios) >= 2:
            st.markdown("---")
            render_scenario_comparison(selected_scenarios)


def save_scenario(name: str):
    """Save current configuration as a named scenario."""
    from datetime import datetime

    # Calculate current pricing
    current_pricing = calculate_full_pricing(1)

    # Create summary
    line_items = st.session_state.get('line_items', [])
    total_volume = sum(item['volume'] for item in line_items if item['volume'] > 0)
    total_fte = current_pricing['pyramid']['total_fte']

    scenario = {
        'name': name,
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M'),
        'summary': {
            'line_item_count': len([i for i in line_items if i['volume'] > 0]),
            'total_volume': total_volume,
            'total_fte': total_fte,
            'monthly_cost': current_pricing['monthly_operating'],
            'annual_revenue': current_pricing['annual_with_margin'],
            'margin_percent': st.session_state.contract['margin_percent']
        },
        'config': {
            'line_items': [item.copy() for item in line_items],
            'locations': [loc.copy() for loc in st.session_state.locations],
            'operations': st.session_state.operations.copy(),
            'contract': st.session_state.contract.copy(),
            'enhanced_staffing': st.session_state.enhanced_staffing.copy()
        }
    }

    # Remove existing scenario with same name
    st.session_state.scenarios['saved'] = [
        s for s in st.session_state.scenarios['saved']
        if s['name'] != name
    ]

    st.session_state.scenarios['saved'].append(scenario)


def load_scenario(name: str):
    """Load a saved scenario configuration."""
    scenarios = st.session_state.scenarios.get('saved', [])
    scenario = next((s for s in scenarios if s['name'] == name), None)

    if scenario:
        config = scenario['config']
        st.session_state.line_items = config['line_items']
        st.session_state.locations = config['locations']
        st.session_state.operations = config['operations']
        st.session_state.contract = config['contract']
        st.session_state.enhanced_staffing = config['enhanced_staffing']


def delete_scenario(name: str):
    """Delete a saved scenario."""
    st.session_state.scenarios['saved'] = [
        s for s in st.session_state.scenarios['saved']
        if s['name'] != name
    ]


def apply_volume_scenario(multiplier: float):
    """Apply a volume multiplier to all line items."""
    for item in st.session_state.line_items:
        item['volume'] = int(item['volume'] * multiplier)

    # Also update matrix volumes if in matrix mode
    for key in st.session_state.matrix_volumes:
        st.session_state.matrix_volumes[key] = int(
            st.session_state.matrix_volumes[key] * multiplier
        )


def apply_location_scenario(scenario_type: str):
    """Apply a location allocation scenario."""
    if scenario_type == 'offshore':
        # Find offshore location and set to 100%
        for loc in st.session_state.locations:
            if 'offshore' in loc['name'].lower() or 'india' in loc['name'].lower():
                loc['allocation'] = 100
            else:
                loc['allocation'] = 0

    elif scenario_type == 'balanced':
        # Equal distribution across all locations
        num_locations = len(st.session_state.locations)
        if num_locations > 0:
            allocation_each = round(100 / num_locations)
            remainder = 100 - (allocation_each * num_locations)

            for i, loc in enumerate(st.session_state.locations):
                loc['allocation'] = allocation_each + (1 if i < remainder else 0)


def render_scenario_comparison(selected_scenarios: list):
    """Render comparison table and charts for selected scenarios."""

    st.markdown("### 📊 Scenario Comparison")

    saved = st.session_state.scenarios.get('saved', [])
    scenarios_data = [s for s in saved if s['name'] in selected_scenarios]

    if len(scenarios_data) < 2:
        st.warning("Select at least 2 scenarios to compare")
        return

    # Build comparison data
    comparison_data = []
    for scenario in scenarios_data:
        summary = scenario['summary']
        comparison_data.append({
            'Scenario': scenario['name'],
            'Line Items': summary.get('line_item_count', 'N/A'),
            'Total Volume': f"{summary.get('total_volume', 0):,}",
            'Total FTE': summary.get('total_fte', 0),
            'Monthly Cost': f"${summary.get('monthly_cost', 0):,.0f}",
            'Annual Revenue': f"${summary.get('annual_revenue', 0):,.0f}",
            'Margin %': f"{summary.get('margin_percent', 0)}%"
        })

    # Display comparison table
    df = pd.DataFrame(comparison_data)
    st.dataframe(df, use_container_width=True, hide_index=True)

    # Comparison charts
    col1, col2 = st.columns(2)

    with col1:
        # FTE Comparison Bar Chart
        fig_fte = go.Figure(data=[
            go.Bar(
                x=[s['name'] for s in scenarios_data],
                y=[s['summary'].get('total_fte', 0) for s in scenarios_data],
                marker_color=['#1B2B4B', '#E85D04', '#0096D6'][:len(scenarios_data)]
            )
        ])
        fig_fte.update_layout(
            title="Total FTE Comparison",
            xaxis_title="Scenario",
            yaxis_title="FTE",
            height=300
        )
        st.plotly_chart(fig_fte, use_container_width=True)

    with col2:
        # Cost Comparison Bar Chart
        fig_cost = go.Figure(data=[
            go.Bar(
                x=[s['name'] for s in scenarios_data],
                y=[s['summary'].get('monthly_cost', 0) for s in scenarios_data],
                marker_color=['#1B2B4B', '#E85D04', '#0096D6'][:len(scenarios_data)]
            )
        ])
        fig_cost.update_layout(
            title="Monthly Cost Comparison",
            xaxis_title="Scenario",
            yaxis_title="Cost ($)",
            height=300
        )
        st.plotly_chart(fig_cost, use_container_width=True)

    # Recommendation
    st.markdown("---")
    st.markdown("### 💡 Analysis")

    # Find lowest cost scenario
    lowest_cost = min(scenarios_data, key=lambda x: x['summary'].get('monthly_cost', float('inf')))
    highest_margin = max(scenarios_data, key=lambda x: x['summary'].get('margin_percent', 0))

    st.markdown(f"""
    - **Lowest Cost Option:** {lowest_cost['name']} (${lowest_cost['summary'].get('monthly_cost', 0):,.0f}/month)
    - **Highest Margin Option:** {highest_margin['name']} ({highest_margin['summary'].get('margin_percent', 0)}% margin)
    """)


def render_dashboard():
    """Render the executive summary dashboard - Firstsource style."""

    years_data = []
    for year in range(1, st.session_state.contract['duration_years'] + 1):
        years_data.append(calculate_full_pricing(year))

    current = years_data[0]
    total_contract = sum(y['annual_with_margin'] for y in years_data)

    # Two-column layout like Firstsource mockup
    col_left, col_right = st.columns([1.2, 1])

    with col_left:
        # Pricing Overview Header
        st.markdown("""
        <div class="pricing-card">
            <div style="font-size: 1.4rem; font-weight: 600; color: #1B2B4B; margin-bottom: 1rem;">Pricing Overview</div>
        """, unsafe_allow_html=True)

        # Client Info Row - with dynamic channel and complexity
        client_name = st.session_state.client_info.get('client_name', 'Client Name')
        project_name = st.session_state.client_info.get('project_name', 'Project')

        # Get channel and complexity from project details
        channel_type = st.session_state.project_details.get('channel_type', 'Voice')
        complexity = st.session_state.project_details.get('complexity', 'L1')
        opportunity_id = st.session_state.project_details.get('opportunity_id', '#2401')

        # Get complexity badge class
        complexity_class = f"complexity-{complexity.lower()}"

        st.markdown(f"""
            <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 1.5rem;">
                <div>
                    <div style="font-size: 1.2rem; font-weight: 600; color: #1B2B4B;">{client_name} - {project_name}</div>
                    <div style="display: flex; gap: 12px; margin-top: 6px; align-items: center;">
                        <span style="color: #6B7C93;">{opportunity_id if opportunity_id else '#2401'}</span>
                        <span class="complexity-badge {complexity_class}">{channel_type}</span>
                        <span class="complexity-badge complexity-l2">{complexity}</span>
                    </div>
                </div>
                <div style="text-align: right;">
                    <div style="font-size: 0.75rem; color: #6B7C93; text-transform: uppercase;">
                        {st.session_state.contract['duration_years']} Year Consol.
                    </div>
                    <div style="font-size: 1.8rem; font-weight: 700; color: #1B2B4B;">${total_contract:,.0f}</div>
                </div>
            </div>
        """, unsafe_allow_html=True)

        # Quick Stats Row - with channel and complexity info
        total_fte = current['pyramid']['total_fte']
        primary_geo = st.session_state.locations[0]['name'] if st.session_state.locations else 'N/A'

        # Get effective AHT info from base_fte results
        complexity_mult = current['base_fte'].get('complexity_multiplier', 1.0)

        st.markdown(f"""
            <div style="display: flex; gap: 2rem; padding: 1rem; background: #F5F7FA; border-radius: 8px; margin-bottom: 1.5rem;">
                <div>
                    <div style="font-size: 0.75rem; color: #6B7C93; text-transform: uppercase;">Geo</div>
                    <div style="font-size: 1rem; font-weight: 600; color: #1B2B4B;">{primary_geo}</div>
                </div>
                <div>
                    <div style="font-size: 0.75rem; color: #6B7C93; text-transform: uppercase;">FTE</div>
                    <div style="font-size: 1rem; font-weight: 600; color: #1B2B4B;">{total_fte:.0f}</div>
                </div>
                <div>
                    <div style="font-size: 0.75rem; color: #6B7C93; text-transform: uppercase;">Channel</div>
                    <div style="font-size: 1rem; font-weight: 600; color: #1B2B4B;">{channel_type}</div>
                </div>
                <div>
                    <div style="font-size: 0.75rem; color: #6B7C93; text-transform: uppercase;">Complexity</div>
                    <div style="font-size: 1rem; font-weight: 600; color: #1B2B4B;">{complexity} (×{complexity_mult})</div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    with col_right:
        # Revenue Forecast Card
        st.markdown("""
        <div class="overview-card">
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 1rem;">
                <div>
                    <div style="font-size: 1.1rem; font-weight: 600; color: #1B2B4B;">Revenue Forecast</div>
                    <div style="font-size: 0.85rem; color: #0096D6;">{} Years</div>
                </div>
            </div>
        """.format(st.session_state.contract['duration_years']), unsafe_allow_html=True)

        # Build revenue table HTML
        table_html = '<table class="revenue-table"><thead><tr><th>FSL Revenues</th>'
        for i in range(len(years_data)):
            table_html += f'<th>Year {i+1}</th>'
        table_html += f'<th>{len(years_data)} Year Consol.</th></tr></thead><tbody>'

        # Total Cost row
        table_html += '<tr><td>Total Cost</td>'
        total_cost_sum = 0
        for y in years_data:
            cost = y['annual_operating'] + y['transition_costs']['total_transition']
            total_cost_sum += cost
            table_html += f'<td>${cost:,.0f}</td>'
        table_html += f'<td>${total_cost_sum:,.0f}</td></tr>'

        # Account Margin row
        table_html += '<tr><td>Account Margin</td>'
        total_margin_sum = 0
        for y in years_data:
            margin = y['gross_profit']
            total_margin_sum += margin
            table_html += f'<td>${margin:,.0f}</td>'
        table_html += f'<td>${total_margin_sum:,.0f}</td></tr>'

        # Account Margin % row
        table_html += '<tr><td>Account Margin %</td>'
        for y in years_data:
            margin_pct = (y['gross_profit'] / y['annual_with_margin'] * 100) if y['annual_with_margin'] > 0 else 0
            table_html += f'<td>{margin_pct:.1f}%</td>'
        avg_margin = (total_margin_sum / total_contract * 100) if total_contract > 0 else 0
        table_html += f'<td>{avg_margin:.1f}%</td></tr>'

        table_html += '</tbody></table></div>'
        st.markdown(table_html, unsafe_allow_html=True)

    st.markdown("---")

    # Commercial Summary Table (NEW)
    render_commercial_summary_table(years_data)

    st.markdown("---")

    # Key Metrics Row
    col1, col2, col3, col4, col5 = st.columns(5)

    with col1:
        st.metric(
            "Total FTE",
            f"{current['pyramid']['total_fte']:.0f}",
            help="Total headcount including support staff"
        )

    with col2:
        st.metric(
            "Monthly Cost",
            f"${current['monthly_operating']:,.0f}",
            help="Total monthly cost before margin"
        )

    with col3:
        st.metric(
            "Year 1 Revenue",
            f"${current['annual_with_margin']:,.0f}",
            help="Annual revenue including margin and transition"
        )

    with col4:
        # Use line items for volume calculation
        line_items = st.session_state.get('line_items', [])
        total_volume = sum(item['volume'] for item in line_items if item['volume'] > 0)
        cost_per_contact = current['monthly_operating'] / total_volume if total_volume > 0 else 0
        st.metric(
            "Cost per Contact",
            f"${cost_per_contact:.2f}",
            help="Monthly cost divided by total contacts"
        )

    with col5:
        st.metric(
            "Contract Value",
            f"${total_contract:,.0f}",
            help=f"Total value over {st.session_state.contract['duration_years']} years"
        )

    st.markdown("---")
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### FTE Breakdown by Role")

        pyramid = current['pyramid']
        support = current['support_staff']

        fig = go.Figure(data=[go.Pie(
            labels=['Agents', 'Team Leaders', 'Managers', 'QA', 'WFM', 'Quality', 'Training'],
            values=[
                pyramid['agents'],
                pyramid['team_leads'],
                pyramid['managers'],
                pyramid['qa_specialists'],
                support['wfm']['count'],
                support['quality']['count'],
                support['training']['count']
            ],
            hole=0.4,
            marker_colors=['#1B2B4B', '#2A3F5F', '#E85D04', '#0096D6', '#28A745', '#6B7C93', '#D45403']
        )])

        fig.update_layout(height=350)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown("### Monthly Cost Distribution")

        loc_costs = current['location_costs']

        labels = []
        values = []
        for loc_name, loc_data in loc_costs.items():
            if loc_name != 'total_monthly_cost':
                labels.append(loc_name)
                values.append(loc_data['total_monthly'])

        labels.append('Support Functions')
        values.append(current['support_monthly'])

        fig = go.Figure(data=[go.Bar(
            x=labels,
            y=values,
            marker_color=['#1B2B4B', '#2A3F5F', '#E85D04', '#0096D6'][:len(labels)]
        )])

        fig.update_layout(
            height=350,
            yaxis_title="Monthly Cost ($)"
        )
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")
    st.markdown("### Multi-Year Pricing Summary")

    year_labels = [f"Year {i+1}" for i in range(len(years_data))]
    operating_costs = [y['annual_operating'] for y in years_data]
    revenues = [y['annual_with_margin'] for y in years_data]

    fig = make_subplots(specs=[[{"secondary_y": True}]])

    fig.add_trace(
        go.Bar(name='Operating Cost', x=year_labels, y=operating_costs,
               marker_color='#1B2B4B'),
        secondary_y=False
    )

    fig.add_trace(
        go.Scatter(name='Revenue', x=year_labels, y=revenues,
                  mode='lines+markers', line=dict(color='#E85D04', width=3),
                  marker=dict(size=10)),
        secondary_y=False
    )

    fig.update_layout(
        height=400,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )
    fig.update_yaxes(title_text="Amount ($)", secondary_y=False)

    st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")
    st.markdown("### Detailed Pricing Breakdown")

    pricing_df = pd.DataFrame({
        'Year': year_labels,
        'Base FTE': [y['base_fte']['total_base_fte'] for y in years_data],
        'Total FTE': [y['pyramid']['total_fte'] for y in years_data],
        'Monthly Cost': [f"${y['monthly_operating']:,.0f}" for y in years_data],
        'Annual Operating': [f"${y['annual_operating']:,.0f}" for y in years_data],
        'Transition Cost': [f"${y['transition_costs']['total_transition']:,.0f}" for y in years_data],
        'Annual Revenue': [f"${y['annual_with_margin']:,.0f}" for y in years_data]
    })

    st.dataframe(pricing_df, use_container_width=True, hide_index=True)

    st.markdown("---")
    st.markdown("### Channel Analysis")

    channel_data = []
    for channel, data in current['base_fte'].items():
        if channel != 'total_base_fte':
            channel_data.append({
                'Channel': channel,
                'Monthly Volume': f"{data['monthly_volume']:,}",
                'Peak Interval Volume': f"{data['peak_interval_volume']:.1f}",
                'Agents Required': data['agents_required'],
                'Scheduled FTE': data['scheduled_fte']
            })

    channel_df = pd.DataFrame(channel_data)
    st.dataframe(channel_df, use_container_width=True, hide_index=True)

    st.markdown("---")
    st.markdown("### Location Cost Analysis")

    location_data = []
    for loc_name, loc_data in current['location_costs'].items():
        if loc_name != 'total_monthly_cost':
            location_data.append({
                'Location': loc_name,
                'FTE': loc_data['fte'],
                'Hourly Rate': f"${loc_data['hourly_rate']:.2f}",
                'Base Labor': f"${loc_data['base_labor']:,.0f}",
                'Shift Diff': f"${loc_data['shift_differential']:,.0f}",
                'Overhead': f"${loc_data['overhead']:,.0f}",
                'Total Monthly': f"${loc_data['total_monthly']:,.0f}"
            })

    location_df = pd.DataFrame(location_data)
    st.dataframe(location_df, use_container_width=True, hide_index=True)

    if current['transition_costs']['total_transition'] > 0:
        st.markdown("---")
        st.markdown("### Transition Investment Breakdown")

        trans = current['transition_costs']

        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Knowledge Transfer", f"${trans['kt_cost']:,.0f}")
        with col2:
            st.metric("Training", f"${trans['training_cost']:,.0f}")
        with col3:
            st.metric("Ramp Period", f"${trans['ramp_cost']:,.0f}")
        with col4:
            st.metric("Dual Running", f"${trans['dual_run_cost']:,.0f}")


# =============================================================================
# MAIN APPLICATION
# =============================================================================
def main():
    """Main application entry point."""

    init_session_state()

    # Sidebar with Firstsource branding
    with st.sidebar:
        # Logo and branding
        st.markdown("""
        <div style="padding: 1rem 0; border-bottom: 1px solid rgba(255,255,255,0.2); margin-bottom: 1rem;">
            <div style="display: flex; align-items: center; gap: 8px;">
                <span style="font-size: 1.5rem;">🌐</span>
                <div>
                    <div style="font-size: 1.2rem; font-weight: 600; color: white;">firstsource</div>
                    <div style="font-size: 0.75rem; color: rgba(255,255,255,0.7);">Pricing Automation</div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        # Welcome message
        st.markdown("""
        <div style="margin-bottom: 1.5rem;">
            <div style="font-size: 1.3rem; color: white;"><strong>Good Day!</strong> User</div>
            <div style="font-size: 0.85rem; color: rgba(255,255,255,0.7); margin-top: 4px;">
                Welcome to the FSL Pricing Automation Tool, build and calculate pricing for your deal with ease.
            </div>
        </div>
        """, unsafe_allow_html=True)

        # Navigation
        view_mode = st.radio(
            "Navigation",
            ["📊 Dashboard", "💼 Financial Summary", "⚙️ Configuration"],
            label_visibility="collapsed"
        )

        st.markdown("---")

        # Action buttons
        col1, col2 = st.columns(2)
        with col1:
            if st.button("🔄 Reset", use_container_width=True, help="Reset to defaults"):
                for key in list(st.session_state.keys()):
                    del st.session_state[key]
                st.rerun()
        with col2:
            if st.button("📋 Compare", use_container_width=True, help="Compare pricing"):
                pass

        st.markdown("---")

        # Quick Stats
        st.markdown('<div style="font-size: 0.9rem; color: rgba(255,255,255,0.7); margin-bottom: 0.5rem;">QUICK STATS</div>', unsafe_allow_html=True)

        if 'channels' in st.session_state:
            total_vol = sum(ch['volume'] for ch in st.session_state.channels.values())
            st.metric("Monthly Volume", f"{total_vol:,}")

        if 'locations' in st.session_state:
            avg_rate = sum(loc['rate'] * loc['allocation'] / 100
                         for loc in st.session_state.locations)
            st.metric("Blended Rate", f"${avg_rate:.2f}/hr")

        if 'rate_card_loaded' in st.session_state and st.session_state.rate_card_loaded:
            st.success("📋 Rate Card Loaded")

    # Main content header
    st.markdown('<p class="main-header">Create Pricing</p>', unsafe_allow_html=True)

    if view_mode == "📊 Dashboard":
        render_dashboard()
    elif view_mode == "💼 Financial Summary":
        render_financial_summary_tab()
    else:
        tabs = st.tabs([
            "📋 Project Details",
            "💰 Rate Card",
            "📦 Line Items",
            "🎯 Staffing & Operations",
            "🌍 Geographic & Rates",
            "👥 Pyramid Structure",
            "🚀 Transition & Ramp",
            "🏢 Support Costs",
            "📝 Contract Terms",
            "📊 Scenario Analysis"
        ])

        with tabs[0]:
            render_project_details_tab()

        with tabs[1]:
            render_rate_card_tab()

        with tabs[2]:
            render_line_items_tab()

        with tabs[3]:
            render_staffing_operations_tab()

        with tabs[4]:
            render_geographic_rates_tab()

        with tabs[5]:
            render_pyramid_structure_tab()

        with tabs[6]:
            render_transition_ramp_tab()

        with tabs[7]:
            render_support_costs_tab()

        with tabs[8]:
            render_contract_terms_tab()

        with tabs[9]:
            render_scenario_tab()


if __name__ == "__main__":
    main()
