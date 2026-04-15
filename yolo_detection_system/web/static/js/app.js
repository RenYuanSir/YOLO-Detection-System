const { createApp } = Vue;

createApp({
    data() {
        return {
            status: { running: false, source: null, fps: 0, device_name: null, usb_speed: null },
            stats: { current_counts: {}, current_total: 0, total_counts: {}, total_total: 0 },
            logs: [],
            sourceType: 'depthai',
            videoUrl: '',
            pollInterval: null,
        };
    },
    computed: {
        streamUrl() {
            return this.status.running ? '/api/v1/stream/video_feed' : '';
        },
    },
    mounted() {
        this.fetchStatus();
        this.pollInterval = setInterval(() => {
            this.fetchStatus();
            this.fetchStats();
        }, 1000);
    },
    beforeUnmount() {
        clearInterval(this.pollInterval);
    },
    methods: {
        async fetchStatus() {
            try {
                const res = await fetch('/api/v1/detection/status');
                this.status = await res.json();
            } catch (e) {
                this.addLog('error', 'Failed to fetch status');
            }
        },
        async fetchStats() {
            if (!this.status.running) return;
            try {
                const res = await fetch('/api/v1/stats/current');
                this.stats = await res.json();
            } catch (e) {
                this.addLog('error', 'Failed to fetch stats');
            }
        },
        async start() {
            const source = this.sourceType === 'depthai' ? 'depthai' : this.videoUrl;
            if (!source) { alert('Please select a source'); return; }
            try {
                const res = await fetch('/api/v1/detection/start', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ source }),
                });
                const data = await res.json();
                if (res.ok) this.addLog('info', `Started: ${source}`);
                else this.addLog('error', data.detail || 'Start failed');
            } catch (e) {
                this.addLog('error', 'Network error on start');
            }
        },
        async stop() {
            try {
                await fetch('/api/v1/detection/stop', { method: 'POST' });
                this.addLog('info', 'Stopped detection');
            } catch (e) {
                this.addLog('error', 'Network error on stop');
            }
        },
        async reset() {
            try {
                await fetch('/api/v1/detection/reset', { method: 'POST' });
                this.addLog('info', 'Counter reset');
            } catch (e) {
                this.addLog('error', 'Network error on reset');
            }
        },
        addLog(level, message) {
            const time = new Date().toLocaleTimeString();
            this.logs.unshift(`[${time}] [${level.toUpperCase()}] ${message}`);
            if (this.logs.length > 50) this.logs.pop();
        },
    },
}).mount('#app');
