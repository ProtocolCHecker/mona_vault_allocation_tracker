# import streamlit as st
# import pandas as pd
# import requests
# from datetime import datetime, timedelta
# import plotly.express as px
# import plotly.graph_objects as go

# # Morpho GraphQL API endpoint
# MORPHO_API = "https://api.morpho.org/graphql"
# # USDC address on mainnet
# USDC_ADDRESS = "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48"

# st.set_page_config(page_title="Morpho USDC Vaults Analytics", layout="wide")
# st.title("📊 Morpho USDC Vaults - Analytics Dashboard")

# @st.cache_data(ttl=3600)
# def fetch_usdc_vaults():
#     """Fetch all USDC vaults on mainnet"""
#     query = """
#     query {
#       vaults(first: 1000, where: { chainId_in: [1] }) {
#         items {
#           address
#           symbol
#           name
#           whitelisted
#           asset {
#             address
#             symbol
#           }
#           state {
#             totalAssetsUsd
#             apy
#             netApy
#           }
#         }
#       }
#     }
#     """
#     response = requests.post(MORPHO_API, json={"query": query})
#     data = response.json()

#     # Filter for USDC vaults
#     all_vaults = data['data']['vaults']['items']
#     usdc_vaults = [v for v in all_vaults if v['asset']['address'].lower() == USDC_ADDRESS.lower()]

#     return usdc_vaults

# @st.cache_data(ttl=3600)
# def fetch_vault_allocations(vault_address):
#     """Fetch current market allocations for a vault"""
#     query = """
#     query {
#       vaultByAddress(address: "%s", chainId: 1) {
#         address
#         name
#         state {
#           allocation {
#             market {
#               uniqueKey
#               loanAsset {
#                 name
#               }
#               collateralAsset {
#                 name
#               }
#             }
#             supplyAssets
#             supplyAssetsUsd
#           }
#         }
#       }
#     }
#     """ % vault_address

#     response = requests.post(MORPHO_API, json={"query": query})
#     data = response.json()

#     return data['data']['vaultByAddress']

# @st.cache_data(ttl=3600)
# def fetch_historical_apy(vault_address, start_timestamp, end_timestamp):
#     """Fetch historical APY data for a vault"""
#     query = """
#     query VaultApys($options: TimeseriesOptions) {
#       vaultByAddress(address: "%s", chainId: 1) {
#         address
#         name
#         historicalState {
#           apy(options: $options) {
#             x
#             y
#           }
#           netApy(options: $options) {
#             x
#             y
#           }
#         }
#       }
#     }
#     """ % vault_address

#     variables = {
#         "options": {
#             "startTimestamp": start_timestamp,
#             "endTimestamp": end_timestamp,
#             "interval": "DAY"
#         }
#     }

#     response = requests.post(MORPHO_API, json={"query": query, "variables": variables})
#     data = response.json()

#     return data['data']['vaultByAddress']

# # Sidebar for configuration
# st.sidebar.header("⚙️ Configuration")
# # Date range selector
# days_back = st.sidebar.slider("Historical Data (days)", 7, 365, 90)
# end_date = datetime.now()
# start_date = end_date - timedelta(days=days_back)
# start_timestamp = int(start_date.timestamp())
# end_timestamp = int(end_date.timestamp())

# # Fetch USDC vaults
# with st.spinner("Loading USDC vaults..."):
#     usdc_vaults = fetch_usdc_vaults()

# if not usdc_vaults:
#     st.error("No USDC vaults found on Ethereum mainnet")
#     st.stop()

# # Sort by TVL
# usdc_vaults_sorted = sorted(usdc_vaults, key=lambda x: x['state']['totalAssetsUsd'] or 0, reverse=True)

# # Display summary metrics
# col1, col2, col3 = st.columns(3)
# with col1:
#     st.metric("Total USDC Vaults", len(usdc_vaults))
# with col2:
#     total_tvl = sum(v['state']['totalAssetsUsd'] or 0 for v in usdc_vaults)
#     st.metric("Total TVL", f"${total_tvl:,.0f}")
# with col3:
#     avg_apy = sum(v['state']['netApy'] or 0 for v in usdc_vaults if v['state']['netApy']) / len([v for v in usdc_vaults if v['state']['netApy']])
#     st.metric("Avg Net APY", f"{avg_apy:.2%}")

# st.divider()

# # Vault selector
# vault_names = [f"{v['name']} ({v['symbol']}) - ${v['state']['totalAssetsUsd']:,.0f}" for v in usdc_vaults_sorted]
# vault_addresses = [v['address'] for v in usdc_vaults_sorted]

# # Multi-select for comparing vaults
# selected_indices = st.multiselect(
#     "Select Vaults to Analyze",
#     range(len(vault_names)),
#     format_func=lambda i: vault_names[i],
#     default=[0] if vault_names else []
# )

# if not selected_indices:
#     st.info("👆 Please select at least one vault to analyze")
#     st.stop()

# # Create tabs
# tab1, tab2, tab3 = st.tabs(["📈 Historical APY", "🎯 Current Allocations", "📊 Vault Comparison"])

# # Tab 1: Historical APY
# with tab1:
#     st.header("Historical APY Data")

#     apy_data_all = {}

#     for idx in selected_indices:
#         vault_address = vault_addresses[idx]
#         vault_name = usdc_vaults_sorted[idx]['name']

#         with st.spinner(f"Loading historical data for {vault_name}..."):
#             hist_data = fetch_historical_apy(vault_address, start_timestamp, end_timestamp)

#             if hist_data and hist_data['historicalState']:
#                 apy_series = hist_data['historicalState']['apy']
#                 net_apy_series = hist_data['historicalState']['netApy']

#                 df_apy = pd.DataFrame(apy_series)
#                 df_apy['date'] = pd.to_datetime(df_apy['x'], unit='s')
#                 df_apy['apy'] = df_apy['y']
#                 df_apy['vault'] = vault_name
#                 df_apy['type'] = 'APY'

#                 df_net_apy = pd.DataFrame(net_apy_series)
#                 df_net_apy['date'] = pd.to_datetime(df_net_apy['x'], unit='s')
#                 df_net_apy['apy'] = df_net_apy['y']
#                 df_net_apy['vault'] = vault_name
#                 df_net_apy['type'] = 'Net APY'

#                 apy_data_all[vault_name] = pd.concat([df_apy, df_net_apy])

#     if apy_data_all:
#         # Combine all data
#         combined_df = pd.concat(apy_data_all.values())

#         # Create interactive plot
#         fig = px.line(combined_df, x='date', y='apy', color='vault',
#                      line_dash='type',
#                      title='Historical APY Comparison',
#                      labels={'apy': 'APY (%)', 'date': 'Date'})
#         fig.update_yaxes(tickformat='.2%')
#         fig.update_layout(height=500, hovermode='x unified')
#         st.plotly_chart(fig, use_container_width=True)

#         # Show statistics
#         st.subheader("APY Statistics")
#         stats_data = []
#         for vault_name, df in apy_data_all.items():
#             net_apy_df = df[df['type'] == 'Net APY']
#             if not net_apy_df.empty:
#                 stats_data.append({
#                     'Vault': vault_name,
#                     'Current Net APY': f"{net_apy_df['apy'].iloc[-1]:.2%}",
#                     'Average Net APY': f"{net_apy_df['apy'].mean():.2%}",
#                     'Min Net APY': f"{net_apy_df['apy'].min():.2%}",
#                     'Max Net APY': f"{net_apy_df['apy'].max():.2%}",
#                 })
#         st.dataframe(pd.DataFrame(stats_data), use_container_width=True, hide_index=True)

#         # Download option
#         st.download_button(
#             "📥 Download APY Data (CSV)",
#             combined_df.to_csv(index=False).encode('utf-8'),
#             "morpho_usdc_vaults_apy.csv",
#             "text/csv"
#         )

# # Tab 2: Current Allocations
# with tab2:
#     st.header("Current Market Allocations")

#     for idx in selected_indices:
#         vault_address = vault_addresses[idx]
#         vault_info = usdc_vaults_sorted[idx]

#         st.subheader(f"{vault_info['name']} ({vault_info['symbol']})")

#         with st.spinner(f"Loading allocations..."):
#             allocation_data = fetch_vault_allocations(vault_address)

#             if allocation_data and allocation_data['state']['allocation']:
#                 allocations = allocation_data['state']['allocation']

#                 # Create DataFrame
#                 alloc_df = pd.DataFrame([
#                     {
#                         'Market ID': a['market']['uniqueKey'][:10] + '...',
#                         'Collateral': a['market']['collateralAsset']['name'],
#                         'Loan Asset': a['market']['loanAsset']['name'],
#                         'Supply (USD)': a['supplyAssetsUsd'],
#                         'Supply (Assets)': a['supplyAssets']
#                     }
#                     for a in allocations if a['supplyAssetsUsd'] > 0
#                 ])

#                 if not alloc_df.empty:
#                     # Sort by USD value
#                     alloc_df = alloc_df.sort_values('Supply (USD)', ascending=False)

#                     col1, col2 = st.columns([1, 1])

#                     with col1:
#                         # Pie chart
#                         fig_pie = px.pie(alloc_df, values='Supply (USD)', names='Collateral',
#                                         title='Allocation by Collateral Type')
#                         st.plotly_chart(fig_pie, use_container_width=True)

#                     with col2:
#                         # Bar chart
#                         fig_bar = px.bar(alloc_df, x='Collateral', y='Supply (USD)',
#                                         title='USD Allocation by Market')
#                         fig_bar.update_layout(xaxis_tickangle=-45)
#                         st.plotly_chart(fig_bar, use_container_width=True)

#                     # Display table
#                     st.dataframe(
#                         alloc_df.style.format({
#                             'Supply (USD)': '${:,.2f}',
#                             'Supply (Assets)': '{:,.2f}'
#                         }),
#                         use_container_width=True,
#                         hide_index=True
#                     )

#                     # Download option
#                     st.download_button(
#                         f"📥 Download {vault_info['symbol']} Allocations (CSV)",
#                         alloc_df.to_csv(index=False).encode('utf-8'),
#                         f"morpho_{vault_info['symbol']}_allocations.csv",
#                         "text/csv",
#                         key=f"download_{idx}"
#                     )
#                 else:
#                     st.info("No active allocations found")
#             else:
#                 st.warning("Could not load allocation data")

#         st.divider()

# # Tab 3: Vault Comparison
# with tab3:
#     st.header("Vault Comparison")

#     if len(selected_indices) > 1:
#         comparison_data = []

#         for idx in selected_indices:
#             vault = usdc_vaults_sorted[idx]
#             comparison_data.append({
#                 'Vault': vault['name'],
#                 'Symbol': vault['symbol'],
#                 'Whitelisted': '✅' if vault['whitelisted'] else '❌',
#                 'TVL (USD)': vault['state']['totalAssetsUsd'],
#                 'Current APY': vault['state']['apy'],
#                 'Current Net APY': vault['state']['netApy'],
#                 'Address': vault['address']
#             })

#         comp_df = pd.DataFrame(comparison_data)

#         # Display comparison table
#         st.dataframe(
#             comp_df.style.format({
#                 'TVL (USD)': '${:,.2f}',
#                 'Current APY': '{:.2%}',
#                 'Current Net APY': '{:.2%}'
#             }),
#             use_container_width=True,
#             hide_index=True
#         )

#         # Bar chart comparison
#         col1, col2 = st.columns(2)

#         with col1:
#             fig_tvl = px.bar(comp_df, x='Symbol', y='TVL (USD)',
#                             title='TVL Comparison',
#                             color='Symbol')
#             st.plotly_chart(fig_tvl, use_container_width=True)

#         with col2:
#             fig_apy = px.bar(comp_df, x='Symbol', y='Current Net APY',
#                             title='Current Net APY Comparison',
#                             color='Symbol')
#             fig_apy.update_yaxes(tickformat='.2%')
#             st.plotly_chart(fig_apy, use_container_width=True)
#     else:
#         st.info("Select at least 2 vaults to compare")

# # Footer
# st.divider()
# st.caption("""
# **Note:** Historical allocation data per market per day is not available through the Morpho GraphQL API.
# The API provides:
# - Current allocations (snapshot)
# - Historical APY data (daily intervals)
# For historical allocation data, consider using Dune Analytics or querying blockchain events directly.
# """)



import streamlit as st
import pandas as pd
import requests
from datetime import datetime, timedelta
import plotly.express as px
import plotly.graph_objects as go

# Morpho GraphQL API endpoint
MORPHO_API = "https://api.morpho.org/graphql"
# USDC address on mainnet
USDC_ADDRESS = "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48"

st.set_page_config(page_title="Morpho USDC Vaults Analytics", layout="wide")
st.title("📊 Morpho USDC Vaults - Analytics Dashboard")

@st.cache_data(ttl=3600)
def fetch_usdc_vaults():
    """Fetch all USDC vaults on mainnet"""
    query = """
    query {
      vaults(first: 1000, where: { chainId_in: [1] }) {
        items {
          address
          symbol
          name
          whitelisted
          asset {
            address
            symbol
          }
          state {
            totalAssetsUsd
            apy
            netApy
          }
        }
      }
    }
    """
    response = requests.post(MORPHO_API, json={"query": query})
    data = response.json()

    # Filter for USDC vaults
    all_vaults = data['data']['vaults']['items']
    usdc_vaults = [v for v in all_vaults if v['asset']['address'].lower() == USDC_ADDRESS.lower()]

    return usdc_vaults

@st.cache_data(ttl=3600)
def fetch_vault_allocations(vault_address):
    """Fetch current market allocations for a vault"""
    query = """
    query {
      vaultByAddress(address: "%s", chainId: 1) {
        address
        name
        state {
          allocation {
            market {
              uniqueKey
              loanAsset {
                name
              }
              collateralAsset {
                name
              }
            }
            supplyAssets
            supplyAssetsUsd
          }
        }
      }
    }
    """ % vault_address

    response = requests.post(MORPHO_API, json={"query": query})
    data = response.json()

    return data['data']['vaultByAddress']

@st.cache_data(ttl=3600)
def fetch_historical_apy(vault_address, start_timestamp, end_timestamp):
    """Fetch historical APY data for a vault"""
    query = """
    query VaultApys($options: TimeseriesOptions) {
      vaultByAddress(address: "%s", chainId: 1) {
        address
        name
        historicalState {
          apy(options: $options) {
            x
            y
          }
          netApy(options: $options) {
            x
            y
          }
        }
      }
    }
    """ % vault_address

    variables = {
        "options": {
            "startTimestamp": start_timestamp,
            "endTimestamp": end_timestamp,
            "interval": "DAY"
        }
    }

    response = requests.post(MORPHO_API, json={"query": query, "variables": variables})
    data = response.json()

    return data['data']['vaultByAddress']

@st.cache_data(ttl=3600)
def fetch_historical_allocations(vault_address, start_timestamp):
    """Fetch historical market allocations for a vault"""
    query = """
    {
      vaultByAddress(address: "%s", chainId: 1) {
        address
        name
        historicalState {
          allocation {
            market {
              uniqueKey
              collateralAsset {
                name
                symbol
              }
              loanAsset {
                name
                symbol
              }
            }
            supplyAssetsUsd(options: {interval: DAY, startTimestamp: %d}) {
              x
              y
            }
          }
        }
      }
    }
    """ % (vault_address, start_timestamp)

    response = requests.post(MORPHO_API, json={"query": query})
    data = response.json()

    return data['data']['vaultByAddress']

# Sidebar for configuration
st.sidebar.header("⚙️ Configuration")
# Date range selector
days_back = st.sidebar.slider("Historical Data (days)", 7, 365, 90)
end_date = datetime.now()
start_date = end_date - timedelta(days=days_back)
start_timestamp = int(start_date.timestamp())
end_timestamp = int(end_date.timestamp())

# Fetch USDC vaults
with st.spinner("Loading USDC vaults..."):
    usdc_vaults = fetch_usdc_vaults()

if not usdc_vaults:
    st.error("No USDC vaults found on Ethereum mainnet")
    st.stop()

# Sort by TVL
usdc_vaults_sorted = sorted(usdc_vaults, key=lambda x: x['state']['totalAssetsUsd'] or 0, reverse=True)

# Display summary metrics
col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Total USDC Vaults", len(usdc_vaults))
with col2:
    total_tvl = sum(v['state']['totalAssetsUsd'] or 0 for v in usdc_vaults)
    st.metric("Total TVL", f"${total_tvl:,.0f}")
with col3:
    avg_apy = sum(v['state']['netApy'] or 0 for v in usdc_vaults if v['state']['netApy']) / len([v for v in usdc_vaults if v['state']['netApy']])
    st.metric("Avg Net APY", f"{avg_apy:.2%}")

st.divider()

# Vault selector
vault_names = [f"{v['name']} ({v['symbol']}) - ${v['state']['totalAssetsUsd']:,.0f}" for v in usdc_vaults_sorted]
vault_addresses = [v['address'] for v in usdc_vaults_sorted]

# Multi-select for comparing vaults
selected_indices = st.multiselect(
    "Select Vaults to Analyze",
    range(len(vault_names)),
    format_func=lambda i: vault_names[i],
    default=[0] if vault_names else []
)

if not selected_indices:
    st.info("👆 Please select at least one vault to analyze")
    st.stop()

# Create tabs
tab1, tab2, tab3, tab4 = st.tabs(["📈 Historical APY", "🎯 Current Allocations", "📊 Vault Comparison", "📅 Historical Allocations"])

# Tab 1: Historical APY
with tab1:
    st.header("Historical APY Data")

    apy_data_all = {}

    for idx in selected_indices:
        vault_address = vault_addresses[idx]
        vault_name = usdc_vaults_sorted[idx]['name']

        with st.spinner(f"Loading historical data for {vault_name}..."):
            hist_data = fetch_historical_apy(vault_address, start_timestamp, end_timestamp)

            if hist_data and hist_data['historicalState']:
                apy_series = hist_data['historicalState']['apy']
                net_apy_series = hist_data['historicalState']['netApy']

                df_apy = pd.DataFrame(apy_series)
                df_apy['date'] = pd.to_datetime(df_apy['x'], unit='s')
                df_apy['apy'] = df_apy['y']
                df_apy['vault'] = vault_name
                df_apy['type'] = 'APY'

                df_net_apy = pd.DataFrame(net_apy_series)
                df_net_apy['date'] = pd.to_datetime(df_net_apy['x'], unit='s')
                df_net_apy['apy'] = df_net_apy['y']
                df_net_apy['vault'] = vault_name
                df_net_apy['type'] = 'Net APY'

                apy_data_all[vault_name] = pd.concat([df_apy, df_net_apy])

    if apy_data_all:
        # Combine all data
        combined_df = pd.concat(apy_data_all.values())

        # Create interactive plot
        fig = px.line(combined_df, x='date', y='apy', color='vault',
                     line_dash='type',
                     title='Historical APY Comparison',
                     labels={'apy': 'APY (%)', 'date': 'Date'})
        fig.update_yaxes(tickformat='.2%')
        fig.update_layout(height=500, hovermode='x unified')
        st.plotly_chart(fig, use_container_width=True)

        # Show statistics
        st.subheader("APY Statistics")
        stats_data = []
        for vault_name, df in apy_data_all.items():
            net_apy_df = df[df['type'] == 'Net APY']
            if not net_apy_df.empty:
                stats_data.append({
                    'Vault': vault_name,
                    'Current Net APY': f"{net_apy_df['apy'].iloc[-1]:.2%}",
                    'Average Net APY': f"{net_apy_df['apy'].mean():.2%}",
                    'Min Net APY': f"{net_apy_df['apy'].min():.2%}",
                    'Max Net APY': f"{net_apy_df['apy'].max():.2%}",
                })
        st.dataframe(pd.DataFrame(stats_data), use_container_width=True, hide_index=True)

        # Download option
        st.download_button(
            "📥 Download APY Data (CSV)",
            combined_df.to_csv(index=False).encode('utf-8'),
            "morpho_usdc_vaults_apy.csv",
            "text/csv"
        )

# Tab 2: Current Allocations
with tab2:
    st.header("Current Market Allocations")

    for idx in selected_indices:
        vault_address = vault_addresses[idx]
        vault_info = usdc_vaults_sorted[idx]

        st.subheader(f"{vault_info['name']} ({vault_info['symbol']})")

        with st.spinner(f"Loading allocations..."):
            allocation_data = fetch_vault_allocations(vault_address)

            if allocation_data and allocation_data['state']['allocation']:
                allocations = allocation_data['state']['allocation']

                # Create DataFrame
                alloc_df = pd.DataFrame([
                    {
                        'Market ID': a['market']['uniqueKey'][:10] + '...',
                        'Collateral': a['market']['collateralAsset']['name'],
                        'Loan Asset': a['market']['loanAsset']['name'],
                        'Supply (USD)': a['supplyAssetsUsd'],
                        'Supply (Assets)': a['supplyAssets']
                    }
                    for a in allocations if a['supplyAssetsUsd'] > 0
                ])

                if not alloc_df.empty:
                    # Sort by USD value
                    alloc_df = alloc_df.sort_values('Supply (USD)', ascending=False)

                    col1, col2 = st.columns([1, 1])

                    with col1:
                        # Pie chart
                        fig_pie = px.pie(alloc_df, values='Supply (USD)', names='Collateral',
                                        title='Allocation by Collateral Type')
                        st.plotly_chart(fig_pie, use_container_width=True)

                    with col2:
                        # Bar chart
                        fig_bar = px.bar(alloc_df, x='Collateral', y='Supply (USD)',
                                        title='USD Allocation by Market')
                        fig_bar.update_layout(xaxis_tickangle=-45)
                        st.plotly_chart(fig_bar, use_container_width=True)

                    # Display table
                    st.dataframe(
                        alloc_df.style.format({
                            'Supply (USD)': '${:,.2f}',
                            'Supply (Assets)': '{:,.2f}'
                        }),
                        use_container_width=True,
                        hide_index=True
                    )

                    # Download option
                    st.download_button(
                        f"📥 Download {vault_info['symbol']} Allocations (CSV)",
                        alloc_df.to_csv(index=False).encode('utf-8'),
                        f"morpho_{vault_info['symbol']}_allocations.csv",
                        "text/csv",
                        key=f"download_{idx}"
                    )
                else:
                    st.info("No active allocations found")
            else:
                st.warning("Could not load allocation data")

        st.divider()

# Tab 3: Vault Comparison
with tab3:
    st.header("Vault Comparison")

    if len(selected_indices) > 1:
        comparison_data = []

        for idx in selected_indices:
            vault = usdc_vaults_sorted[idx]
            comparison_data.append({
                'Vault': vault['name'],
                'Symbol': vault['symbol'],
                'Whitelisted': '✅' if vault['whitelisted'] else '❌',
                'TVL (USD)': vault['state']['totalAssetsUsd'],
                'Current APY': vault['state']['apy'],
                'Current Net APY': vault['state']['netApy'],
                'Address': vault['address']
            })

        comp_df = pd.DataFrame(comparison_data)

        # Display comparison table
        st.dataframe(
            comp_df.style.format({
                'TVL (USD)': '${:,.2f}',
                'Current APY': '{:.2%}',
                'Current Net APY': '{:.2%}'
            }),
            use_container_width=True,
            hide_index=True
        )

        # Bar chart comparison
        col1, col2 = st.columns(2)

        with col1:
            fig_tvl = px.bar(comp_df, x='Symbol', y='TVL (USD)',
                            title='TVL Comparison',
                            color='Symbol')
            st.plotly_chart(fig_tvl, use_container_width=True)

        with col2:
            fig_apy = px.bar(comp_df, x='Symbol', y='Current Net APY',
                            title='Current Net APY Comparison',
                            color='Symbol')
            fig_apy.update_yaxes(tickformat='.2%')
            st.plotly_chart(fig_apy, use_container_width=True)
    else:
        st.info("Select at least 2 vaults to compare")

# Tab 4: Historical Allocations
with tab4:
    st.header("Historical Market Allocations")
    
    for idx in selected_indices:
        vault_address = vault_addresses[idx]
        vault_info = usdc_vaults_sorted[idx]

        st.subheader(f"{vault_info['name']} ({vault_info['symbol']})")

        with st.spinner(f"Loading historical allocations for {vault_info['name']}..."):
            hist_alloc_data = fetch_historical_allocations(vault_address, start_timestamp)

            if hist_alloc_data and hist_alloc_data['historicalState']:
                allocations = hist_alloc_data['historicalState']['allocation']

                # Process data for each market
                all_market_data = []
                
                for alloc in allocations:
                    market = alloc['market']
                    collateral_asset = market.get('collateralAsset') or {}
                    loan_asset = market.get('loanAsset') or {}
                    collateral = collateral_asset.get('symbol') or collateral_asset.get('name', 'Unknown')
                    loan = loan_asset.get('symbol') or loan_asset.get('name', 'Unknown')
                    market_name = f"{loan}/{collateral}"
                    
                    supply_data = alloc['supplyAssetsUsd']
                    
                    for point in supply_data:
                        all_market_data.append({
                            'date': datetime.fromtimestamp(point['x']),
                            'market': market_name,
                            'supply_usd': point['y'],
                            'market_key': market['uniqueKey']
                        })

                if all_market_data:
                    df_hist = pd.DataFrame(all_market_data)
                    
                    # Area chart showing allocation over time
                    fig_area = px.area(df_hist, x='date', y='supply_usd', color='market',
                                      title=f'Historical Allocations Over Time - {vault_info["symbol"]}',
                                      labels={'supply_usd': 'Supply (USD)', 'date': 'Date', 'market': 'Market'})
                    fig_area.update_layout(height=500, hovermode='x unified')
                    st.plotly_chart(fig_area, use_container_width=True)

                    # Line chart for individual markets
                    fig_line = px.line(df_hist, x='date', y='supply_usd', color='market',
                                      title=f'Individual Market Allocations - {vault_info["symbol"]}',
                                      labels={'supply_usd': 'Supply (USD)', 'date': 'Date', 'market': 'Market'})
                    fig_line.update_layout(height=500, hovermode='x unified')
                    st.plotly_chart(fig_line, use_container_width=True)

                    # Summary statistics table
                    st.subheader("Market Statistics")
                    summary_stats = df_hist.groupby('market').agg({
                        'supply_usd': ['mean', 'min', 'max', 'last']
                    }).reset_index()
                    summary_stats.columns = ['Market', 'Avg Supply (USD)', 'Min Supply (USD)', 'Max Supply (USD)', 'Current Supply (USD)']
                    summary_stats = summary_stats.sort_values('Current Supply (USD)', ascending=False)
                    
                    st.dataframe(
                        summary_stats.style.format({
                            'Avg Supply (USD)': '${:,.2f}',
                            'Min Supply (USD)': '${:,.2f}',
                            'Max Supply (USD)': '${:,.2f}',
                            'Current Supply (USD)': '${:,.2f}'
                        }),
                        use_container_width=True,
                        hide_index=True
                    )

                    # Download option
                    st.download_button(
                        f"📥 Download {vault_info['symbol']} Historical Allocations (CSV)",
                        df_hist.to_csv(index=False).encode('utf-8'),
                        f"morpho_{vault_info['symbol']}_historical_allocations.csv",
                        "text/csv",
                        key=f"download_hist_{idx}"
                    )
                else:
                    st.info("No historical allocation data available")
            else:
                st.warning("Could not load historical allocation data")

        st.divider()

# Footer
st.divider()
st.caption("""
**Data Source:** Morpho GraphQL API  
**Note:** Historical allocation data shows daily snapshots of vault allocations across different markets.
For more granular data, consider using Dune Analytics or querying blockchain events directly.
""")