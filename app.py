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
# CUSTOM STYLING
# =============================================================================
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        color: #1E3A5F;
        text-align: center;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        font-size: 1.1rem;
        color: #6B7280;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 10px;
        color: white;
        text-align: center;
    }
    .metric-value {
        font-size: 2rem;
        font-weight: 700;
    }
    .metric-label {
        font-size: 0.9rem;
        opacity: 0.9;
    }
    .section-header {
        font-size: 1.3rem;
        font-weight: 600;
        color: #1E3A5F;
        border-bottom: 2px solid #667eea;
        padding-bottom: 0.5rem;
        margin-bottom: 1rem;
    }
    .info-box {
        background-color: #EEF2FF;
        border-left: 4px solid #667eea;
        padding: 1rem;
        border-radius: 0 8px 8px 0;
        margin: 1rem 0;
    }
    .warning-box {
        background-color: #FEF3C7;
        border-left: 4px solid #F59E0B;
        padding: 1rem;
        border-radius: 0 8px 8px 0;
        margin: 1rem 0;
    }
    .success-box {
        background-color: #D1FAE5;
        border-left: 4px solid #10B981;
        padding: 1rem;
        border-radius: 0 8px 8px 0;
        margin: 1rem 0;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    .stTabs [data-baseweb="tab"] {
        padding: 10px 20px;
        background-color: #F3F4F6;
        border-radius: 8px 8px 0 0;
    }
    .stTabs [aria-selected="true"] {
        background-color: #667eea;
        color: white;
    }
    .driver-table {
        font-size: 0.9rem;
    }
    .assumption-card {
        background-color: #F9FAFB;
        border: 1px solid #E5E7EB;
        border-radius: 8px;
        padding: 1rem;
        margin: 0.5rem 0;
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
            'Social': {'volume': 5000, 'aht': 10.0, 'concurrency': 1.5}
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


# =============================================================================
# RATE CARD FUNCTIONS
# =============================================================================
def parse_rate_card(uploaded_file) -> Dict:
    """Parse uploaded rate card Excel file."""
    try:
        # Read all sheets
        xl = pd.ExcelFile(uploaded_file)
        rate_card_data = {}

        # Try to find location/rate data
        for sheet_name in xl.sheet_names:
            df = pd.read_excel(uploaded_file, sheet_name=sheet_name)

            # Look for common column patterns
            df.columns = df.columns.str.strip().str.lower()

            # Check for location rates
            if any(col in df.columns for col in ['location', 'geography', 'site', 'region']):
                location_col = next(col for col in df.columns
                                   if col in ['location', 'geography', 'site', 'region'])

                # Look for rate columns
                rate_cols = [col for col in df.columns
                            if any(term in col for term in ['rate', 'hourly', 'cost', 'price'])]

                if rate_cols:
                    rate_card_data['locations'] = df[[location_col] + rate_cols].dropna()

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
    """Apply rate card data to location configuration."""
    if 'locations' in rate_card_data:
        df = rate_card_data['locations']
        new_locations = []

        for _, row in df.iterrows():
            location_name = str(row.iloc[0])
            rate = float(row.iloc[1]) if len(row) > 1 else 10.0

            new_locations.append({
                'name': location_name,
                'rate': rate,
                'currency': 'USD',
                'shift_diff': 10,
                'cola': [3.0, 3.0, 3.0, 3.0, 3.0],
                'allocation': round(100 / len(df), 0)
            })

        if new_locations:
            st.session_state.locations = new_locations
            st.session_state.rate_card_loaded = True


# =============================================================================
# CALCULATION ENGINE
# =============================================================================
def calculate_base_fte(channels: Dict, operations: Dict) -> Dict:
    """Calculate base FTE requirements using Erlang C."""

    results = {}
    total_fte = 0

    for channel, data in channels.items():
        monthly_volume = data['volume']
        aht_minutes = data['aht']
        concurrency = data['concurrency']

        daily_volume = monthly_volume / 30
        op_hours = operations['operating_hours']

        peak_pct = st.session_state.peak_distribution['peak_percent'] / 100
        peak_hours = st.session_state.peak_distribution['peak_hours']
        off_peak_hours = op_hours - peak_hours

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
            agents_needed = math.ceil(workload_minutes / (available_minutes * concurrency))

        shrinkage = operations['shrinkage'] / 100
        absenteeism = operations['absenteeism'] / 100
        productive_factor = 1 - shrinkage - absenteeism
        scheduled_fte = agents_needed / productive_factor if productive_factor > 0 else agents_needed

        op_days = operations['operating_days']
        fte_per_week = scheduled_fte * (op_days / 5)

        results[channel] = {
            'monthly_volume': monthly_volume,
            'daily_volume': daily_volume,
            'peak_interval_volume': interval_volume,
            'agents_required': agents_needed,
            'scheduled_fte': round(scheduled_fte, 1),
            'weekly_fte': round(fte_per_week, 1)
        }

        total_fte += fte_per_week

    results['total_base_fte'] = round(total_fte, 1)
    return results


def calculate_pyramid_fte(base_fte: float, pyramid: Dict) -> Dict:
    """Calculate support staff based on pyramid ratios."""

    team_leads = math.ceil(base_fte / pyramid['tl_ratio'])
    managers = math.ceil(team_leads / pyramid['mgr_ratio'])
    qa_specialists = math.ceil(base_fte / pyramid['qa_ratio'])
    senior_mgmt = max(1, math.ceil(base_fte / 100))

    return {
        'agents': base_fte,
        'team_leads': team_leads,
        'managers': managers,
        'qa_specialists': qa_specialists,
        'senior_management': senior_mgmt,
        'total_fte': base_fte + team_leads + managers + qa_specialists + senior_mgmt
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

        total_volume = sum(ch['volume'] for ch in st.session_state.channels.values()) * 12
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
        # Sheet 1: Executive Summary
        years_data = []
        for year in range(1, st.session_state.contract['duration_years'] + 1):
            years_data.append(calculate_full_pricing(year))

        summary_data = {
            'Metric': [
                'Client Name',
                'Project Name',
                'Contract Duration (Years)',
                'Total Contract Value',
                'Average Annual Value',
                'Total FTE Required',
                'Blended Hourly Rate',
                'Target Service Level',
                'Target Margin %'
            ],
            'Value': [
                st.session_state.client_info['client_name'],
                st.session_state.client_info['project_name'],
                st.session_state.contract['duration_years'],
                f"${sum(y['annual_with_margin'] for y in years_data):,.0f}",
                f"${sum(y['annual_with_margin'] for y in years_data) / len(years_data):,.0f}",
                years_data[0]['pyramid']['total_fte'],
                f"${sum(loc['rate'] * loc['allocation'] / 100 for loc in st.session_state.locations):.2f}",
                f"{st.session_state.operations['target_sl']}% in {st.session_state.operations['target_time']}s",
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

        # Sheet 5: FTE Breakdown
        current = years_data[0]
        fte_data = {
            'Role': ['Agents', 'Team Leaders', 'Managers', 'QA Specialists', 'Senior Management',
                    'WFM', 'Quality Team', 'Training Team'],
            'Headcount': [
                current['pyramid']['agents'],
                current['pyramid']['team_leads'],
                current['pyramid']['managers'],
                current['pyramid']['qa_specialists'],
                current['pyramid']['senior_management'],
                current['support_staff']['wfm']['count'],
                current['support_staff']['quality']['count'],
                current['support_staff']['training']['count']
            ]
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

        # Sheet 9: Channel Analysis
        channel_data = []
        for channel, data in current['base_fte'].items():
            if channel != 'total_base_fte':
                channel_data.append({
                    'Channel': channel,
                    'Monthly Volume': data['monthly_volume'],
                    'Daily Volume': round(data['daily_volume'], 0),
                    'Peak Interval Volume': round(data['peak_interval_volume'], 1),
                    'Agents Required': data['agents_required'],
                    'Scheduled FTE': data['scheduled_fte']
                })
        pd.DataFrame(channel_data).to_excel(writer, sheet_name='Channel Analysis', index=False)

    output.seek(0)
    return output


def generate_rate_card_template() -> BytesIO:
    """Generate a rate card template for upload."""

    output = BytesIO()

    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        # Location rates template
        location_template = pd.DataFrame({
            'Location': ['Onshore US', 'Nearshore LATAM', 'Offshore India', 'Offshore Philippines'],
            'Hourly Rate (USD)': [25.00, 12.00, 8.00, 9.00],
            'Currency': ['USD', 'USD', 'USD', 'USD'],
            'Shift Differential %': [15, 10, 5, 5],
            'COLA Year 1 %': [3.0, 4.0, 5.0, 4.5],
            'COLA Year 2 %': [3.0, 4.0, 5.0, 4.5],
            'COLA Year 3 %': [3.0, 4.0, 5.0, 4.5]
        })
        location_template.to_excel(writer, sheet_name='Location Rates', index=False)

        # Role rates template
        role_template = pd.DataFrame({
            'Role': ['Agent', 'Team Leader', 'Manager', 'QA Specialist', 'Trainer', 'WFM Analyst'],
            'Multiplier': [1.0, 1.3, 1.8, 1.2, 1.15, 1.25],
            'Notes': ['Base rate', '30% premium', '80% premium', '20% premium', '15% premium', '25% premium']
        })
        role_template.to_excel(writer, sheet_name='Role Multipliers', index=False)

        # Instructions
        instructions = pd.DataFrame({
            'Instructions': [
                '1. Fill in the Location Rates sheet with your rate card data',
                '2. Location name should match your geography naming convention',
                '3. Hourly rates should be fully loaded costs in USD',
                '4. Role multipliers can be used to adjust rates by position',
                '5. Save the file and upload to the Rate Card tab in the app'
            ]
        })
        instructions.to_excel(writer, sheet_name='Instructions', index=False)

    output.seek(0)
    return output


# =============================================================================
# UI COMPONENTS
# =============================================================================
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

        total_volume = sum(ch['volume'] for ch in st.session_state.channels.values())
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
            marker_color='#10b981'
        ))

        fig.add_trace(go.Bar(
            name='Operating Cost',
            x=[f"Year {i}" for i in pnl_df['Year']],
            y=pnl_df['Total Operating Cost'],
            marker_color='#667eea'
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
            line=dict(color='#10b981', width=3),
            marker=dict(size=10)
        ))

        fig.update_layout(
            title="Gross Profit Trend",
            height=350
        )
        st.plotly_chart(fig, use_container_width=True)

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
    """Render Volume & Workload input tab."""

    st.markdown('<p class="section-header">📞 Channel Volumes & Handle Times</p>',
                unsafe_allow_html=True)

    cols = st.columns(4)

    for i, (channel, data) in enumerate(st.session_state.channels.items()):
        with cols[i % 4]:
            st.markdown(f"**{channel}**")

            st.session_state.channels[channel]['volume'] = st.number_input(
                "Monthly Volume",
                min_value=0,
                value=data['volume'],
                step=1000,
                key=f"vol_{channel}"
            )

            st.session_state.channels[channel]['aht'] = st.number_input(
                "AHT (minutes)",
                min_value=0.1,
                value=data['aht'],
                step=0.5,
                key=f"aht_{channel}"
            )

            if channel != 'Voice':
                st.session_state.channels[channel]['concurrency'] = st.number_input(
                    "Concurrency",
                    min_value=1.0,
                    max_value=5.0,
                    value=data['concurrency'],
                    step=0.5,
                    key=f"conc_{channel}"
                )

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


def render_staffing_operations_tab():
    """Render Staffing & Operations input tab."""

    st.markdown('<p class="section-header">🎯 Service Level Targets</p>',
                unsafe_allow_html=True)

    col1, col2 = st.columns(2)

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
    st.markdown('<p class="section-header">📊 Efficiency Factors</p>', unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)

    with col1:
        st.session_state.operations['shrinkage'] = st.slider(
            "Shrinkage %",
            min_value=15,
            max_value=45,
            value=st.session_state.operations['shrinkage'],
            help="Time lost to breaks, meetings, training, etc."
        )

    with col2:
        st.session_state.operations['absenteeism'] = st.slider(
            "Absenteeism %",
            min_value=3,
            max_value=15,
            value=st.session_state.operations['absenteeism'],
            help="Expected unplanned absence rate"
        )

    with col3:
        st.session_state.operations['occupancy_target'] = st.slider(
            "Occupancy Target %",
            min_value=70,
            max_value=95,
            value=st.session_state.operations['occupancy_target'],
            help="Target productive time percentage"
        )


def render_geographic_rates_tab():
    """Render Geographic & Rates input tab."""

    st.markdown('<p class="section-header">🌍 Location Configuration</p>',
                unsafe_allow_html=True)

    if st.session_state.rate_card_loaded:
        st.info("📋 Locations loaded from rate card. You can still modify values below.")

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
    """Render Pyramid & Structure input tab."""

    st.markdown('<p class="section-header">👥 Team Structure Ratios</p>',
                unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    with col1:
        st.session_state.pyramid['tl_ratio'] = st.number_input(
            "Agents per Team Leader",
            min_value=8,
            max_value=25,
            value=st.session_state.pyramid['tl_ratio'],
            help="Number of agents supervised by each Team Leader"
        )

        st.session_state.pyramid['mgr_ratio'] = st.number_input(
            "Team Leaders per Manager",
            min_value=3,
            max_value=10,
            value=st.session_state.pyramid['mgr_ratio'],
            help="Number of Team Leaders reporting to each Manager"
        )

    with col2:
        st.session_state.pyramid['qa_ratio'] = st.number_input(
            "Agents per QA Specialist",
            min_value=10,
            max_value=40,
            value=st.session_state.pyramid['qa_ratio'],
            help="Number of agents monitored by each QA Specialist"
        )

        st.session_state.pyramid['seat_util'] = st.slider(
            "Seat Utilization %",
            min_value=70,
            max_value=100,
            value=st.session_state.pyramid['seat_util'],
            help="Physical seat utilization factor"
        )

    st.markdown("---")
    st.markdown('<p class="section-header">📊 Pyramid Preview</p>', unsafe_allow_html=True)

    preview_agents = 100
    preview_tl = math.ceil(preview_agents / st.session_state.pyramid['tl_ratio'])
    preview_mgr = math.ceil(preview_tl / st.session_state.pyramid['mgr_ratio'])
    preview_qa = math.ceil(preview_agents / st.session_state.pyramid['qa_ratio'])

    fig = go.Figure(go.Funnel(
        y=['Agents', 'Team Leaders', 'Managers', 'QA Specialists'],
        x=[preview_agents, preview_tl, preview_mgr, preview_qa],
        textinfo="value+percent initial",
        marker={"color": ["#667eea", "#764ba2", "#f97316", "#10b981"]}
    ))

    fig.update_layout(
        title="Structure Preview (per 100 agents)",
        height=400
    )

    st.plotly_chart(fig, use_container_width=True)


def render_transition_ramp_tab():
    """Render Transition & Ramp input tab."""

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
        st.session_state.transition['training_weeks'] = st.number_input(
            "Training Duration (weeks)",
            min_value=2,
            max_value=12,
            value=st.session_state.transition['training_weeks'],
            help="Initial training period for new hires"
        )

    with col3:
        st.session_state.transition['dual_run_weeks'] = st.number_input(
            "Dual Running (weeks)",
            min_value=0,
            max_value=8,
            value=st.session_state.transition['dual_run_weeks'],
            help="Parallel operation period"
        )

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
            line=dict(color='#667eea', width=3),
            marker=dict(size=10)
        ))

        fig.add_hline(y=100, line_dash="dash", line_color="green",
                     annotation_text="Full Productivity")

        fig.update_layout(
            title="Productivity Ramp Curve",
            xaxis_title="Month",
            yaxis_title="Productivity %",
            yaxis_range=[0, 110],
            height=300
        )

        st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")
    st.markdown('<p class="section-header">💰 Transition Team Costs</p>', unsafe_allow_html=True)

    st.session_state.transition['transition_team_cost'] = st.number_input(
        "Monthly Transition Team Cost ($)",
        min_value=10000,
        max_value=200000,
        value=st.session_state.transition['transition_team_cost'],
        step=5000,
        help="Monthly cost of dedicated transition team (SMEs, PMs, etc.)"
    )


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


def render_dashboard():
    """Render the executive summary dashboard."""

    st.markdown('<p class="main-header">Executive Summary Dashboard</p>',
                unsafe_allow_html=True)

    years_data = []
    for year in range(1, st.session_state.contract['duration_years'] + 1):
        years_data.append(calculate_full_pricing(year))

    current = years_data[0]

    st.markdown("---")
    col1, col2, col3, col4, col5 = st.columns(5)

    with col1:
        st.metric(
            "Total FTE Required",
            f"{current['pyramid']['total_fte']:.0f}",
            help="Total headcount including support staff"
        )

    with col2:
        st.metric(
            "Monthly Operating Cost",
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
        total_volume = sum(ch['volume'] for ch in st.session_state.channels.values())
        cost_per_contact = current['monthly_operating'] / total_volume if total_volume > 0 else 0
        st.metric(
            "Cost per Contact",
            f"${cost_per_contact:.2f}",
            help="Monthly cost divided by total contacts"
        )

    with col5:
        total_contract = sum(y['annual_with_margin'] for y in years_data)
        st.metric(
            "Total Contract Value",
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
            marker_colors=['#667eea', '#764ba2', '#f97316', '#10b981', '#06b6d4', '#8b5cf6', '#ec4899']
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
            marker_color=['#667eea', '#764ba2', '#f97316', '#10b981'][:len(labels)]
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
               marker_color='#667eea'),
        secondary_y=False
    )

    fig.add_trace(
        go.Scatter(name='Revenue', x=year_labels, y=revenues,
                  mode='lines+markers', line=dict(color='#10b981', width=3),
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

    st.markdown('<p class="main-header">Contact Center Pricing Model</p>',
                unsafe_allow_html=True)
    st.markdown('<p class="sub-header">Comprehensive staffing and cost calculator using Erlang C methodology</p>',
                unsafe_allow_html=True)

    with st.sidebar:
        st.markdown("## Navigation")

        view_mode = st.radio(
            "Select View",
            ["📊 Dashboard", "💼 Financial Summary", "⚙️ Configuration"],
            label_visibility="collapsed"
        )

        st.markdown("---")

        if st.button("🔄 Reset to Defaults", use_container_width=True):
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.rerun()

        st.markdown("---")
        st.markdown("### Quick Stats")

        if 'channels' in st.session_state:
            total_vol = sum(ch['volume'] for ch in st.session_state.channels.values())
            st.metric("Total Monthly Volume", f"{total_vol:,}")

        if 'locations' in st.session_state:
            avg_rate = sum(loc['rate'] * loc['allocation'] / 100
                         for loc in st.session_state.locations)
            st.metric("Blended Hourly Rate", f"${avg_rate:.2f}")

        if 'rate_card_loaded' in st.session_state and st.session_state.rate_card_loaded:
            st.success("📋 Rate Card Loaded")

    if view_mode == "📊 Dashboard":
        render_dashboard()
    elif view_mode == "💼 Financial Summary":
        render_financial_summary_tab()
    else:
        tabs = st.tabs([
            "📋 Rate Card",
            "📞 Volume & Workload",
            "🎯 Staffing & Operations",
            "🌍 Geographic & Rates",
            "👥 Pyramid Structure",
            "🚀 Transition & Ramp",
            "🏢 Support Costs",
            "📝 Contract Terms"
        ])

        with tabs[0]:
            render_rate_card_tab()

        with tabs[1]:
            render_volume_workload_tab()

        with tabs[2]:
            render_staffing_operations_tab()

        with tabs[3]:
            render_geographic_rates_tab()

        with tabs[4]:
            render_pyramid_structure_tab()

        with tabs[5]:
            render_transition_ramp_tab()

        with tabs[6]:
            render_support_costs_tab()

        with tabs[7]:
            render_contract_terms_tab()


if __name__ == "__main__":
    main()
