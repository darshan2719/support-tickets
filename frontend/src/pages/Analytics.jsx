import { useEffect, useRef, useState } from 'react';
import { embedDashboard } from '@superset-ui/embedded-sdk';
import api from '../api/client';

export default function Analytics() {
    const containerRef = useRef(null);
    const [status, setStatus] = useState('loading');
    const [error, setError] = useState('');

    const SUPERSET_URL = 'http://localhost:8088';
    const DASHBOARD_ID = '1fc42189-8526-4341-9f28-bc2adf9f234f';

    useEffect(function () {
        async function loadDashboard() {
            try {
                setStatus('loading');

                const res = await api.get('/auth/superset-token');
                const guestToken = res.data.token;

                if (!containerRef.current) return;

                await embedDashboard({
                    id: DASHBOARD_ID,
                    supersetDomain: SUPERSET_URL,
                    mountPoint: containerRef.current,
                    fetchGuestToken: function () {
                        return Promise.resolve(guestToken);
                    },
                    dashboardUiConfig: {
                        hideTitle: false,
                        hideChartControls: false,
                        hideTab: false,
                    },
                });

                setStatus('loaded');

                // Force iframe to fill container after SDK mounts it
                setTimeout(function () {
                    if (containerRef.current) {
                        const iframe = containerRef.current.querySelector('iframe');
                        if (iframe) {
                            iframe.style.width = '100%';
                            iframe.style.height = '80vh';
                            iframe.style.minHeight = '80vh';
                            iframe.style.border = 'none';
                            iframe.style.display = 'block';
                        }
                    }
                }, 500);

            } catch (err) {
                console.error('Dashboard load error:', err);
                setError(err.response ? err.response.data.detail : err.message);
                setStatus('error');
            }
        }

        loadDashboard();
    }, []);

    return (
        <div>
            <div className="mb-6 flex items-center justify-between">
                <div>
                    <h1 className="text-xl font-semibold text-gray-800">Analytics</h1>
                    <p className="text-sm text-gray-500 mt-0.5">
                        Ticket metrics and performance overview
                    </p>
                </div>

                <a
                    href={SUPERSET_URL + '/superset/dashboard/1/'}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="text-sm text-blue-600 hover:text-blue-700 font-medium"
                >
                    Open in Superset ↗
                </a>
            </div>

            <div className="bg-white rounded-xl border border-gray-200 overflow-hidden" style={{ minHeight: '80vh' }}>
                {status === 'loading' && (
                    <div className="flex items-center justify-center h-96">
                        <div className="text-center">
                            <div className="w-8 h-8 border-4 border-blue-200 border-t-blue-600 rounded-full animate-spin mx-auto mb-3" />
                            <p className="text-sm text-gray-500">Loading dashboard...</p>
                        </div>
                    </div>
                )}

                {status === 'error' && (
                    <div className="flex items-center justify-center h-96">
                        <div className="text-center max-w-md px-6">
                            <p className="text-gray-700 font-medium mb-2">Could not load dashboard</p>
                            <p className="text-sm text-red-500 mb-4">{error}</p>

                            <a
                                href={SUPERSET_URL}
                                target="_blank"
                                rel="noopener noreferrer"
                                className="inline-block bg-blue-600 hover:bg-blue-700 text-white text-sm font-medium px-4 py-2 rounded-lg"
                            >
                                Open Superset directly
                            </a>
                        </div>
                    </div>
                )}

                <div
                    ref={containerRef}
                    style={{
                        width: '100%',
                        height: status === 'loaded' ? '80vh' : '0px',
                        overflow: 'hidden',
                    }}
                />
            </div>
        </div>
    );
}