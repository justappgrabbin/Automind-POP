import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import pandas as pd

class UIComponents:
    def __init__(self):
        self.colors = {
            'primary': '#9d4edd',
            'secondary': '#764ba2',
            'success': '#40c9a2',
            'warning': '#f39c12',
            'danger': '#e74c3c',
            'dark': '#0d1117',
            'light': '#f0f3f7'
        }
    
    def display_consciousness_chart(self, chart_data):
        """Display consciousness tracking chart"""
        if chart_data is None or chart_data.empty:
            st.info("No consciousness data available yet.")
            return
        
        # Create multiple chart types
        chart_type = st.selectbox("Chart Type", 
            ["Line Chart", "Radar Chart", "Heatmap", "Distribution"])
        
        if chart_type == "Line Chart":
            self.display_line_chart(chart_data)
        elif chart_type == "Radar Chart":
            self.display_radar_chart(chart_data)
        elif chart_type == "Heatmap":
            self.display_heatmap(chart_data)
        elif chart_type == "Distribution":
            self.display_distribution_chart(chart_data)
    
    def display_line_chart(self, chart_data):
        """Display line chart of consciousness metrics over time"""
        fig = go.Figure()
        
        metrics = ['resonance', 'integration', 'distortion', 'inversion']
        colors = [self.colors['primary'], self.colors['success'], 
                 self.colors['warning'], self.colors['danger']]
        
        for metric, color in zip(metrics, colors):
            if metric in chart_data.columns:
                fig.add_trace(go.Scatter(
                    x=chart_data['timestamp'],
                    y=chart_data[metric],
                    mode='lines+markers',
                    name=metric.title(),
                    line=dict(color=color, width=2),
                    marker=dict(size=6)
                ))
        
        fig.update_layout(
            title="Consciousness Evolution Over Time",
            xaxis_title="Date",
            yaxis_title="Metric Value",
            hovermode='x unified',
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(color=self.colors['light']),
            yaxis=dict(range=[0, 10])
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    def display_radar_chart(self, chart_data):
        """Display radar chart of latest consciousness metrics"""
        if chart_data.empty:
            st.info("No data available for radar chart.")
            return
        
        # Get latest values
        latest = chart_data.iloc[-1]
        
        metrics = ['resonance', 'integration', 'distortion', 'inversion']
        values = [latest.get(metric, 0) for metric in metrics]
        
        # Create radar chart
        fig = go.Figure()
        
        fig.add_trace(go.Scatterpolar(
            r=values,
            theta=[metric.title() for metric in metrics],
            fill='toself',
            name='Current State',
            line=dict(color=self.colors['primary'])
        ))
        
        # Add average line for comparison if we have enough data
        if len(chart_data) > 5:
            avg_values = [chart_data[metric].mean() for metric in metrics if metric in chart_data.columns]
            if len(avg_values) == len(metrics):
                fig.add_trace(go.Scatterpolar(
                    r=avg_values,
                    theta=[metric.title() for metric in metrics],
                    fill='toself',
                    name='Average',
                    line=dict(color=self.colors['secondary'], dash='dash'),
                    opacity=0.6
                ))
        
        fig.update_layout(
            polar=dict(
                radialaxis=dict(
                    visible=True,
                    range=[0, 10]
                )
            ),
            showlegend=True,
            title="Current Consciousness State",
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(color=self.colors['light'])
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    def display_heatmap(self, chart_data):
        """Display heatmap of consciousness metrics"""
        if chart_data.empty:
            st.info("No data available for heatmap.")
            return
        
        # Prepare data for heatmap
        chart_data['date'] = chart_data['timestamp'].dt.date
        chart_data['hour'] = chart_data['timestamp'].dt.hour
        
        # Group by metric and create pivot table
        metric = st.selectbox("Select Metric for Heatmap", 
            ['resonance', 'integration', 'distortion', 'inversion'])
        
        if metric not in chart_data.columns:
            st.error(f"Metric '{metric}' not found in data.")
            return
        
        # Create weekly heatmap
        recent_data = chart_data.tail(49)  # Last 7 weeks
        recent_data['week'] = recent_data['timestamp'].dt.isocalendar().week
        recent_data['day_of_week'] = recent_data['timestamp'].dt.dayofweek
        
        pivot_data = recent_data.groupby(['week', 'day_of_week'])[metric].mean().reset_index()
        pivot_table = pivot_data.pivot(index='week', columns='day_of_week', values=metric)
        
        # Create heatmap
        fig = px.imshow(
            pivot_table,
            labels=dict(x="Day of Week", y="Week", color=metric.title()),
            title=f"{metric.title()} Heatmap by Week and Day",
            color_continuous_scale="Viridis"
        )
        
        fig.update_layout(
            xaxis=dict(
                tickmode='array',
                tickvals=list(range(7)),
                ticktext=['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
            ),
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(color=self.colors['light'])
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    def display_distribution_chart(self, chart_data):
        """Display distribution of consciousness metrics"""
        if chart_data.empty:
            st.info("No data available for distribution chart.")
            return
        
        metrics = ['resonance', 'integration', 'distortion', 'inversion']
        
        # Create subplots for distributions
        fig = go.Figure()
        
        for i, metric in enumerate(metrics):
            if metric in chart_data.columns:
                fig.add_trace(go.Histogram(
                    x=chart_data[metric],
                    name=metric.title(),
                    opacity=0.7,
                    nbinsx=20
                ))
        
        fig.update_layout(
            title="Distribution of Consciousness Metrics",
            xaxis_title="Metric Value",
            yaxis_title="Frequency",
            barmode='overlay',
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(color=self.colors['light'])
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    def display_consciousness_card(self, title, content, metric_value=None, change=None):
        """Display consciousness information card"""
        with st.container():
            st.markdown(f"""
            <div class="consciousness-card">
                <h3>{title}</h3>
                <p>{content}</p>
            """, unsafe_allow_html=True)
            
            if metric_value is not None:
                col1, col2 = st.columns([3, 1])
                with col1:
                    st.write(f"**Current Value:** {metric_value}")
                with col2:
                    if change is not None:
                        if change > 0:
                            st.write(f"📈 +{change:.1f}")
                        elif change < 0:
                            st.write(f"📉 {change:.1f}")
                        else:
                            st.write("➡️ 0.0")
            
            st.markdown("</div>", unsafe_allow_html=True)
    
    def display_progress_ring(self, value, max_value=10, label="Progress"):
        """Display circular progress indicator"""
        percentage = (value / max_value) * 100
        
        fig = go.Figure(go.Indicator(
            mode = "gauge+number+delta",
            value = value,
            domain = {'x': [0, 1], 'y': [0, 1]},
            title = {'text': label},
            delta = {'reference': max_value/2},
            gauge = {
                'axis': {'range': [None, max_value]},
                'bar': {'color': self.colors['primary']},
                'steps': [
                    {'range': [0, max_value/3], 'color': "lightgray"},
                    {'range': [max_value/3, 2*max_value/3], 'color': "gray"}
                ],
                'threshold': {
                    'line': {'color': "red", 'width': 4},
                    'thickness': 0.75,
                    'value': max_value * 0.9
                }
            }
        ))
        
        fig.update_layout(
            height=300,
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(color=self.colors['light'])
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    def display_timeline(self, events):
        """Display timeline of consciousness events"""
        if not events:
            st.info("No timeline events available.")
            return
        
        st.subheader("Consciousness Journey Timeline")
        
        for event in reversed(events[-10:]):  # Show last 10 events, most recent first
            timestamp = event.get('timestamp', '')
            event_type = event.get('type', 'Unknown')
            description = event.get('description', '')
            
            # Format timestamp
            try:
                dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
                formatted_time = dt.strftime("%Y-%m-%d %H:%M")
            except:
                formatted_time = timestamp
            
            # Create timeline entry
            with st.container():
                col1, col2 = st.columns([1, 4])
                
                with col1:
                    st.write(f"**{formatted_time}**")
                
                with col2:
                    st.write(f"**{event_type}**")
                    st.write(description)
                
                st.markdown("---")
    
    def display_metrics_comparison(self, current_metrics, previous_metrics):
        """Display comparison between current and previous metrics"""
        metrics = ['resonance', 'integration', 'distortion', 'inversion']
        
        col1, col2, col3, col4 = st.columns(4)
        columns = [col1, col2, col3, col4]
        
        for i, metric in enumerate(metrics):
            current = current_metrics.get(metric, 0)
            previous = previous_metrics.get(metric, 0) if previous_metrics else current
            change = current - previous
            
            with columns[i]:
                st.metric(
                    label=metric.title(),
                    value=f"{current:.1f}",
                    delta=f"{change:+.1f}" if change != 0 else None
                )
    
    def display_consciousness_summary(self, summary_data):
        """Display consciousness development summary"""
        if not summary_data:
            st.info("No summary data available.")
            return
        
        st.subheader("Consciousness Development Summary")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**Current State:**")
            for key, value in summary_data.get('current_state', {}).items():
                st.write(f"• {key.title()}: {value}")
        
        with col2:
            st.write("**Growth Areas:**")
            growth_areas = summary_data.get('growth_areas', [])
            for area in growth_areas:
                st.write(f"• {area}")
        
        # Recommendations
        recommendations = summary_data.get('recommendations', [])
        if recommendations:
            st.subheader("Personalized Recommendations")
            for i, rec in enumerate(recommendations, 1):
                st.write(f"{i}. {rec}")
    
    def create_custom_chart(self, data, chart_config):
        """Create custom chart based on configuration"""
        chart_type = chart_config.get('type', 'line')
        
        if chart_type == 'line':
            fig = px.line(data, **chart_config.get('params', {}))
        elif chart_type == 'bar':
            fig = px.bar(data, **chart_config.get('params', {}))
        elif chart_type == 'scatter':
            fig = px.scatter(data, **chart_config.get('params', {}))
        else:
            st.error(f"Unsupported chart type: {chart_type}")
            return
        
        fig.update_layout(
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(color=self.colors['light'])
        )
        
        st.plotly_chart(fig, use_container_width=True)
