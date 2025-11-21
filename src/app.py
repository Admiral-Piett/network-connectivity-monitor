#!/usr/bin/env python3
import subprocess
import time
import datetime
import pandas as pd
import plotly.graph_objs as go
import plotly.io as pio
import os

OUTPUT_DIRECTORY = os.getenv("OUTPUT_DIRECTORY")

class NetworkMonitor:
    def __init__(self, output_dir=OUTPUT_DIRECTORY):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)

        # Ensure unique daily log files
        self.current_date = datetime.date.today()
        self.current_log_file = self._get_log_file_path()
        self.html_graph_path = self._get_html_graph_path()

        # Ping results storage
        self.ping_results = {
            'timestamp': [],
            'latency': [],
            'status': []
        }

    def _get_log_file_path(self):
        """Create a unique log file for each day"""
        return os.path.join(
            self.output_dir,
            f'network_log_{self.current_date.strftime("%Y-%m-%d")}.csv'
        )

    def _get_html_graph_path(self):
        """Create a unique HTML graph file for each day"""
        return os.path.join(
            self.output_dir,
            f'network_graph_{self.current_date.strftime("%Y-%m-%d")}.html'
        )

    def ping_check(self):
        """Perform a ping check"""
        try:
            # Use Google DNS for reliable testing
            result = subprocess.run(
                ['ping', '-c', '1', '8.8.8.8'],
                capture_output=True,
                text=True,
                timeout=10
            )

            # Extract latency
            if result.returncode == 0:
                # Parse ping output to get latency
                latency_line = [line for line in result.stdout.split('\n') if 'time=' in line]
                if latency_line:
                    latency = float(latency_line[0].split('time=')[1].split()[0])
                    return True, latency
                return True, 0
            else:
                return False, None

        except subprocess.TimeoutExpired:
            return False, None
        except Exception as e:
            print(f"Unexpected error in ping: {e}")
            return False, None

    def log_ping_result(self, status, latency):
        """Log ping result with timestamp and immediately update files"""
        current_time = datetime.datetime.now()

        # Check if we've moved to a new day
        if current_time.date() != self.current_date:
            self.current_date = current_time.date()
            self.current_log_file = self._get_log_file_path()
            self.html_graph_path = self._get_html_graph_path()

        # Store results
        self.ping_results['timestamp'].append(current_time)
        self.ping_results['latency'].append(latency if latency is not None else 0)
        self.ping_results['status'].append(status)

        # Save results to CSV immediately
        self._save_results()

        # Generate and save HTML graph immediately
        self._generate_daily_graph()

    def _save_results(self):
        """Save ping results to CSV"""
        df = pd.DataFrame(self.ping_results)
        df.to_csv(self.current_log_file, index=False)

    def _generate_daily_graph(self):
        """Create interactive Plotly graph for daily results"""
        df = pd.DataFrame(self.ping_results)

        # Create interactive line graph with connectivity breaks
        fig = go.Figure()

        # Add latency trace
        fig.add_trace(go.Scatter(
            x=df['timestamp'],
            y=df['latency'],
            mode='lines+markers',
            name='Latency',
            line=dict(color='blue'),
            marker=dict(
                color=df['status'].map({True: 'green', False: 'red'}),
                size=8
            )
        ))

        # Customize layout for interactivity
        fig.update_layout(
            title='Network Connectivity Monitoring',
            xaxis_title='Time',
            yaxis_title='Latency (ms)',
            hovermode='x unified',
            template='plotly_white'
        )

        # Enable zoom and pan
        fig.update_xaxes(rangeslider_visible=True)

        # Save interactive HTML
        pio.write_html(fig, file=self.html_graph_path, auto_open=False)

    def start_monitoring(self):
        """Start continuous monitoring"""
        while True:
            status, latency = self.ping_check()
            self.log_ping_result(status, latency)
            time.sleep(10)  # 10-second intervals

def main():
    monitor = NetworkMonitor()
    monitor.start_monitoring()

if __name__ == '__main__':
    main()
