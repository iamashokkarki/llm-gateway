import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import requests
import time
from datetime import datetime

API_URL = "http://localhost:8000"
ADMIN_KEY = "admin123"

st.set_page_config(
    page_title="LLM Gateway Dashboard",
    layout="wide"
)

st.markdown("""
    <style>
    .metric-card {
        background-color: #f0f2f6;
        padding: 20px;
        border-radius: 10px;
        margin: 10px 0;
    }
    .stMetric {
        background-color: white;
        padding: 15px;
        border-radius: 5px;
    }
    </style>
""", unsafe_allow_html=True)


def fetch_stats():
    try:
        response = requests.get(f"{API_URL}/stats")
        return response.json()
    except:
        return None


def fetch_health():
    try:
        response = requests.get(f"{API_URL}/health")
        return response.json()
    except:
        return None


def main():
    st.title("LLM Gateway Dashboard")
    st.markdown("Real-time monitoring and analytics")
    
    with st.sidebar:
        st.header("Settings")
        
        auto_refresh = st.checkbox("Auto-refresh", value=True)
        refresh_interval = st.slider("Refresh interval (seconds)", 5, 60, 10)
        
        st.divider()
        
        st.header("Quick Actions")
        
        if st.button("Refresh Now"):
            st.rerun()
        
        if st.button("Clear Cache"):
            try:
                requests.post(
                    f"{API_URL}/cache/clear",
                    headers={"X-Admin-Key": ADMIN_KEY}
                )
                st.success("Cache cleared!")
            except:
                st.error("Failed to clear cache")
        
        st.divider()
        st.caption(f"Last updated: {datetime.now().strftime('%H:%M:%S')}")
    
    stats = fetch_stats()
    health = fetch_health()
    
    if not stats:
        st.error("Cannot connect to API. Make sure it's running on http://localhost:8000")
        st.stop()
    
    st.header("Key Metrics")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        total_cost = stats.get("cost_tracking", {}).get("total_cost", 0)
        st.metric(
            "Total Cost",
            f"${total_cost:.4f}",
            delta=None
        )
    
    with col2:
        total_requests = stats.get("cost_tracking", {}).get("total_all_requests", 0)
        st.metric(
            "Total Requests",
            f"{total_requests:,}",
            delta=None
        )
    
    with col3:
        cache_hit_rate = stats.get("cost_tracking", {}).get("cache_hit_rate", 0)
        st.metric(
            "Cache Hit Rate",
            f"{cache_hit_rate:.1f}%",
            delta=None
        )
    
    with col4:
        cache_savings = stats.get("cost_tracking", {}).get("cache_savings", 0)
        st.metric(
            "Cache Savings",
            f"${cache_savings:.4f}",
            delta=None
        )
    
    st.divider()
    
    # Two column layout
    col_left, col_right = st.columns(2)
    
    with col_left:
        st.subheader("Provider Health")
        
        if health and "providers" in health:
            for provider, status in health["providers"].items():
                status_emoji = "✅" if status["status"] == "healthy" else "⚠️" if status["status"] == "degraded" else "❌"
                
                with st.expander(f"{status_emoji} {provider.upper()}", expanded=True):
                    st.write(f"**Status:** {status['status']}")
                    st.write(f"**Avg Latency:** {status.get('avg_latency_ms', 0):.0f}ms")
                    st.write(f"**Errors:** {status.get('error_count', 0)}")
        
        st.subheader("Cost by Provider")
        
        provider_stats = stats.get("cost_tracking", {}).get("providers", {})
        
        if provider_stats:
            provider_names = list(provider_stats.keys())
            provider_costs = [provider_stats[p]["total"] for p in provider_names]
            
            fig = px.pie(
                values=provider_costs,
                names=provider_names,
                title="Cost Distribution"
            )
            st.plotly_chart(fig, use_container_width=True)
    
    with col_right:
        st.subheader("Cache Performance")
        
        cache_stats = stats.get("cache", {})
        
        if cache_stats.get("enabled"):
            cached_responses = cache_stats.get("cached_responses", 0)
            
            st.write(f"**Cached Responses:** {cached_responses}")
            st.write(f"**Hit Rate:** {cache_hit_rate:.1f}%")
            st.write(f"**Savings:** ${cache_savings:.4f}")
            
            total_requests = stats.get("cost_tracking", {}).get("total_all_requests", 0)
            cached_count = int(total_requests * cache_hit_rate / 100)
            uncached_count = total_requests - cached_count
            
            fig = go.Figure(data=[
                go.Bar(name='Cached', x=['Requests'], y=[cached_count], marker_color='green'),
                go.Bar(name='Uncached', x=['Requests'], y=[uncached_count], marker_color='orange')
            ])
            fig.update_layout(barmode='stack', title="Cache Hit vs Miss")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.warning("Cache is disabled")
        
        st.subheader("Request Volume")
        
        st.metric("Total Requests", f"{total_requests:,}")
        st.metric("Avg Cost per Request", f"${stats.get('cost_tracking', {}).get('average_cost_per_request', 0):.6f}")
    
    st.divider()
    st.subheader("Recent Activity")
    
    try:
        logs_response = requests.get(
            f"{API_URL}/logs/recent?limit=10",
            headers={"X-Admin-Key": ADMIN_KEY}
        )
        
        if logs_response.status_code == 200:
            logs_data = logs_response.json()
            logs = logs_data.get("logs", [])
            
            if logs: 
                df = pd.DataFrame([
                    {
                        "Time": log["timestamp"][11:19],
                        "User": log["user_id"],
                        "Provider": log["provider"],
                        "Model": log["model"],
                        "Cost": f"${log['cost_usd']:.4f}",
                        "Cached": "✅" if log["cached"] else "❌"
                    }
                    for log in logs
                ])
                
                st.dataframe(df, use_container_width=True, hide_index=True)
            else:
                st.info("No recent requests")
        else:
            st.warning("Could not fetch logs")
            
    except Exception as e:
        st.error(f"Error fetching logs: {e}")
    
    st.divider()
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.caption(f"System Status: {health.get('overall_status', 'unknown')}")
    
    with col2:
        st.caption(f"Version: 3.0.0")
    
    with col3:
        st.caption(f"Uptime: {time.time():.0f}s")
    
    if auto_refresh:
        time.sleep(refresh_interval)
        st.rerun()


if __name__ == "__main__":
    main()