"""
HTML templates for the single-page UI.
"""

INDEX_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Live Transcription</title>
    <style>
        :root {
            --primary-color: #0066cc;
            --primary-hover: #0052a3;
            --danger-color: #dc3545;
            --success-color: #28a745;
            --warning-color: #ffc107;
            --light-bg: #f0f2f5;
            --card-bg: #ffffff;
            --border-color: #e4e6eb;
            --text-primary: #1c1e21;
            --text-secondary: #65676b;
            --text-muted: #8a8d91;
            --local-bubble: #0084ff;
            --remote-bubble: #e4e6eb;
            --sidebar-width: 320px;
        }

        * {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
        }

        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
            background-color: var(--light-bg);
            color: var(--text-primary);
            line-height: 1.4;
            height: 100vh;
            overflow: hidden;
        }

        /* Layout */
        .app-container {
            display: flex;
            height: 100vh;
        }

        /* Sidebar */
        .sidebar {
            width: var(--sidebar-width);
            background: var(--card-bg);
            border-right: 1px solid var(--border-color);
            display: flex;
            flex-direction: column;
            flex-shrink: 0;
        }

        .sidebar-header {
            padding: 16px;
            border-bottom: 1px solid var(--border-color);
        }

        .sidebar-header h1 {
            font-size: 20px;
            font-weight: 700;
            margin-bottom: 4px;
        }

        .sidebar-header p {
            font-size: 13px;
            color: var(--text-muted);
        }

        .sidebar-section {
            padding: 16px;
            border-bottom: 1px solid var(--border-color);
        }

        .sidebar-section h3 {
            font-size: 12px;
            font-weight: 600;
            text-transform: uppercase;
            color: var(--text-muted);
            margin-bottom: 12px;
            letter-spacing: 0.5px;
        }

        .form-group {
            margin-bottom: 12px;
        }

        .form-group label {
            display: block;
            font-size: 13px;
            font-weight: 500;
            margin-bottom: 4px;
            color: var(--text-secondary);
        }

        .form-group input,
        .form-group select {
            width: 100%;
            padding: 8px 12px;
            font-size: 14px;
            border: 1px solid var(--border-color);
            border-radius: 6px;
            background: var(--card-bg);
        }

        .form-group input:focus,
        .form-group select:focus {
            outline: none;
            border-color: var(--primary-color);
        }

        /* Advanced Settings Toggle */
        .settings-toggle {
            display: flex;
            align-items: center;
            justify-content: space-between;
            cursor: pointer;
            padding: 12px 16px;
            border-bottom: 1px solid var(--border-color);
            user-select: none;
        }

        .settings-toggle:hover {
            background: var(--light-bg);
        }

        .settings-toggle h3 {
            font-size: 12px;
            font-weight: 600;
            text-transform: uppercase;
            color: var(--text-muted);
            letter-spacing: 0.5px;
            margin: 0;
        }

        .settings-toggle .arrow {
            font-size: 10px;
            color: var(--text-muted);
            transition: transform 0.2s;
        }

        .settings-toggle.open .arrow {
            transform: rotate(180deg);
        }

        .advanced-settings {
            display: none;
            padding: 12px 16px;
            border-bottom: 1px solid var(--border-color);
            max-height: 300px;
            overflow-y: auto;
        }

        .advanced-settings.open {
            display: block;
        }

        .setting-row {
            margin-bottom: 12px;
        }

        .setting-row:last-child {
            margin-bottom: 0;
        }

        .setting-row label {
            display: flex;
            justify-content: space-between;
            align-items: center;
            font-size: 12px;
            font-weight: 500;
            color: var(--text-secondary);
            margin-bottom: 4px;
        }

        .setting-row label .value-display {
            font-weight: 600;
            color: var(--text-primary);
            min-width: 40px;
            text-align: right;
        }

        .setting-row input[type="range"] {
            width: 100%;
            height: 4px;
            -webkit-appearance: none;
            appearance: none;
            background: var(--border-color);
            border-radius: 2px;
            outline: none;
        }

        .setting-row input[type="range"]::-webkit-slider-thumb {
            -webkit-appearance: none;
            appearance: none;
            width: 14px;
            height: 14px;
            border-radius: 50%;
            background: var(--primary-color);
            cursor: pointer;
        }

        .setting-row input[type="number"] {
            width: 100%;
            padding: 6px 10px;
            font-size: 13px;
            border: 1px solid var(--border-color);
            border-radius: 6px;
            background: var(--card-bg);
        }

        .setting-row input[type="number"]:focus {
            outline: none;
            border-color: var(--primary-color);
        }

        .setting-group-title {
            font-size: 11px;
            font-weight: 600;
            text-transform: uppercase;
            color: var(--primary-color);
            margin: 12px 0 8px 0;
            padding-top: 8px;
            border-top: 1px solid var(--border-color);
        }

        .setting-group-title:first-child {
            margin-top: 0;
            padding-top: 0;
            border-top: none;
        }

        .checkbox-row {
            display: flex;
            align-items: center;
            gap: 8px;
            margin-bottom: 8px;
        }

        .checkbox-row input[type="checkbox"] {
            width: 16px;
            height: 16px;
            accent-color: var(--primary-color);
        }

        .checkbox-row label {
            font-size: 13px;
            color: var(--text-secondary);
            cursor: pointer;
        }

        /* Status */
        .status-section {
            padding: 12px 16px;
            background: var(--light-bg);
            border-bottom: 1px solid var(--border-color);
        }

        .status-row {
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin-bottom: 8px;
        }

        .status-row:last-child {
            margin-bottom: 0;
        }

        .status-label {
            font-size: 13px;
            color: var(--text-secondary);
        }

        .status-value {
            font-size: 13px;
            font-weight: 500;
        }

        .status-badge {
            display: inline-flex;
            align-items: center;
            gap: 6px;
            padding: 4px 10px;
            border-radius: 12px;
            font-size: 12px;
            font-weight: 500;
        }

        .status-badge.ready { background: #e8f5e9; color: #2e7d32; }
        .status-badge.connecting { background: #fff3e0; color: #ef6c00; }
        .status-badge.recording { background: #e3f2fd; color: #1565c0; }
        .status-badge.error { background: #ffebee; color: #c62828; }

        .status-dot {
            width: 8px;
            height: 8px;
            border-radius: 50%;
            background: currentColor;
        }

        .status-badge.recording .status-dot {
            animation: pulse 1.5s infinite;
        }

        @keyframes pulse {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.4; }
        }

        /* Controls */
        .controls-section {
            padding: 16px;
            border-bottom: 1px solid var(--border-color);
        }

        .btn-group {
            display: flex;
            gap: 8px;
        }

        .btn {
            flex: 1;
            padding: 10px 16px;
            font-size: 14px;
            font-weight: 500;
            border: none;
            border-radius: 6px;
            cursor: pointer;
            transition: all 0.2s;
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 6px;
        }

        .btn:disabled {
            opacity: 0.5;
            cursor: not-allowed;
        }

        .btn-primary {
            background: var(--primary-color);
            color: white;
        }

        .btn-primary:hover:not(:disabled) {
            background: var(--primary-hover);
        }

        .btn-danger {
            background: var(--danger-color);
            color: white;
        }

        .btn-danger:hover:not(:disabled) {
            background: #c82333;
        }

        .btn-secondary {
            background: var(--border-color);
            color: var(--text-primary);
        }

        .btn-secondary:hover:not(:disabled) {
            background: #d8dadf;
        }

        /* Speaker Toggle */
        .speaker-toggle {
            display: flex;
            background: var(--light-bg);
            border-radius: 8px;
            padding: 4px;
            margin-top: 12px;
        }

        .speaker-btn {
            flex: 1;
            padding: 8px 12px;
            font-size: 13px;
            font-weight: 500;
            border: none;
            border-radius: 6px;
            background: transparent;
            color: var(--text-secondary);
            cursor: pointer;
            transition: all 0.2s;
        }

        .speaker-btn.active {
            background: var(--card-bg);
            color: var(--text-primary);
            box-shadow: 0 1px 3px rgba(0,0,0,0.1);
        }

        /* Stats */
        .stats-section {
            padding: 16px;
            flex-grow: 1;
            overflow-y: auto;
        }

        .stat-item {
            display: flex;
            justify-content: space-between;
            padding: 8px 0;
            border-bottom: 1px solid var(--border-color);
            font-size: 13px;
        }

        .stat-item:last-child {
            border-bottom: none;
        }

        .stat-label {
            color: var(--text-secondary);
        }

        .stat-value {
            font-weight: 500;
            color: var(--text-primary);
        }

        /* Main Content */
        .main-content {
            flex: 1;
            display: flex;
            flex-direction: column;
            min-width: 0;
        }

        /* Conversation Header */
        .conversation-header {
            padding: 16px 24px;
            background: var(--card-bg);
            border-bottom: 1px solid var(--border-color);
            display: flex;
            justify-content: space-between;
            align-items: center;
        }

        .conversation-title {
            font-size: 18px;
            font-weight: 600;
        }

        .conversation-actions {
            display: flex;
            gap: 8px;
        }

        .icon-btn {
            width: 36px;
            height: 36px;
            border: none;
            border-radius: 50%;
            background: var(--light-bg);
            color: var(--text-secondary);
            cursor: pointer;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 16px;
            transition: all 0.2s;
        }

        .icon-btn:hover {
            background: var(--border-color);
            color: var(--text-primary);
        }

        /* Chat Container */
        .chat-container {
            flex: 1;
            overflow-y: auto;
            padding: 24px;
            display: flex;
            flex-direction: column;
            gap: 16px;
        }

        .chat-empty {
            flex: 1;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            color: var(--text-muted);
            text-align: center;
            padding: 40px;
        }

        .chat-empty-icon {
            font-size: 48px;
            margin-bottom: 16px;
            opacity: 0.5;
        }

        .chat-empty h3 {
            font-size: 18px;
            font-weight: 600;
            margin-bottom: 8px;
            color: var(--text-secondary);
        }

        .chat-empty p {
            font-size: 14px;
            max-width: 300px;
        }

        /* Chat Messages */
        .message {
            display: flex;
            flex-direction: column;
            max-width: 70%;
        }

        .message.local {
            align-self: flex-end;
        }

        .message.remote {
            align-self: flex-start;
        }

        .message-header {
            display: flex;
            align-items: center;
            gap: 8px;
            margin-bottom: 4px;
            padding: 0 12px;
        }

        .message.local .message-header {
            flex-direction: row-reverse;
        }

        .speaker-label {
            font-size: 12px;
            font-weight: 600;
            color: var(--text-secondary);
        }

        .message-time {
            font-size: 11px;
            color: var(--text-muted);
        }

        .message-bubble {
            padding: 12px 16px;
            border-radius: 18px;
            font-size: 15px;
            line-height: 1.4;
            word-wrap: break-word;
        }

        .message.local .message-bubble {
            background: var(--local-bubble);
            color: white;
            border-bottom-right-radius: 4px;
        }

        .message.remote .message-bubble {
            background: var(--remote-bubble);
            color: var(--text-primary);
            border-bottom-left-radius: 4px;
        }

        .message-bubble.partial {
            opacity: 0.7;
        }

        .message-bubble.typing::after {
            content: '...';
            animation: typing 1s infinite;
        }

        @keyframes typing {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.3; }
        }

        /* Current Turn Indicator */
        .current-turn {
            padding: 12px 16px;
            background: var(--card-bg);
            border-top: 1px solid var(--border-color);
            display: flex;
            align-items: center;
            gap: 12px;
        }

        .current-turn-indicator {
            width: 12px;
            height: 12px;
            border-radius: 50%;
            background: var(--primary-color);
            animation: pulse 1.5s infinite;
        }

        .current-turn-text {
            font-size: 14px;
            color: var(--text-secondary);
        }

        .current-turn-text strong {
            color: var(--text-primary);
        }

        /* Logs Panel */
        .logs-panel {
            background: #1e1e1e;
            border-top: 1px solid var(--border-color);
            max-height: 150px;
            overflow-y: auto;
            font-family: 'Monaco', 'Menlo', 'Ubuntu Mono', monospace;
            font-size: 12px;
        }

        .logs-header {
            padding: 8px 16px;
            background: #2d2d2d;
            color: #888;
            font-size: 11px;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            position: sticky;
            top: 0;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }

        .logs-content {
            padding: 8px 16px;
        }

        .log-entry {
            padding: 2px 0;
            color: #d4d4d4;
        }

        .log-entry.info { color: #4ec9b0; }
        .log-entry.error { color: #f14c4c; }
        .log-entry.warn { color: #cca700; }

        /* Model Manager Tab */
        .tab-nav {
            display: flex;
            background: var(--card-bg);
            border-bottom: 1px solid var(--border-color);
        }

        .tab-btn {
            padding: 12px 20px;
            font-size: 14px;
            font-weight: 500;
            border: none;
            background: none;
            color: var(--text-secondary);
            cursor: pointer;
            position: relative;
        }

        .tab-btn:hover {
            color: var(--text-primary);
        }

        .tab-btn.active {
            color: var(--primary-color);
        }

        .tab-btn.active::after {
            content: '';
            position: absolute;
            bottom: 0;
            left: 0;
            right: 0;
            height: 2px;
            background: var(--primary-color);
        }

        .tab-content {
            display: none;
            flex: 1;
            overflow: hidden;
        }

        .tab-content.active {
            display: flex;
            flex-direction: column;
        }

        /* Model Manager Content */
        .manager-content {
            padding: 24px;
            overflow-y: auto;
        }

        .manager-card {
            background: var(--card-bg);
            border-radius: 8px;
            padding: 20px;
            margin-bottom: 20px;
            box-shadow: 0 1px 2px rgba(0,0,0,0.05);
        }

        .manager-card h3 {
            font-size: 16px;
            font-weight: 600;
            margin-bottom: 16px;
        }

        .lock-row {
            display: flex;
            gap: 12px;
            align-items: center;
        }

        .lock-row input {
            flex: 1;
            padding: 8px 12px;
            border: 1px solid var(--border-color);
            border-radius: 6px;
        }

        .models-table {
            width: 100%;
            border-collapse: collapse;
        }

        .models-table th,
        .models-table td {
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid var(--border-color);
        }

        .models-table th {
            font-size: 12px;
            font-weight: 600;
            text-transform: uppercase;
            color: var(--text-muted);
        }

        .model-status-badge {
            display: inline-flex;
            align-items: center;
            gap: 4px;
            padding: 4px 8px;
            border-radius: 4px;
            font-size: 12px;
            font-weight: 500;
        }

        .model-status-badge.ready { background: #e8f5e9; color: #2e7d32; }
        .model-status-badge.downloading { background: #e3f2fd; color: #1565c0; }
        .model-status-badge.not-downloaded { background: var(--light-bg); color: var(--text-muted); }
        .model-status-badge.error { background: #ffebee; color: #c62828; }

        /* Responsive */
        @media (max-width: 768px) {
            .sidebar {
                position: fixed;
                left: -100%;
                top: 0;
                height: 100%;
                z-index: 1000;
                transition: left 0.3s;
            }

            .sidebar.open {
                left: 0;
            }

            .message {
                max-width: 85%;
            }
        }
    </style>
</head>
<body>
    <div class="app-container">
        <!-- Sidebar -->
        <aside class="sidebar">
            <div class="sidebar-header">
                <h1>Live Transcription</h1>
                <p>Real-time speech-to-text</p>
            </div>

            <div class="sidebar-section">
                <h3>Connection</h3>
                <div class="form-group">
                    <label>Session ID</label>
                    <input type="text" id="sessionId" value="session-1" placeholder="Enter session ID">
                </div>
                <div class="form-group">
                    <label>Secret Key</label>
                    <input type="password" id="secretKey" placeholder="Enter secret key">
                </div>
                <div class="form-group">
                    <label>Model</label>
                    <select id="modelSelect">
                        <option value="tiny">Tiny (28 MB)</option>
                        <option value="base">Base (142 MB)</option>
                        <option value="small" selected>Small (476 MB)</option>
                        <option value="medium">Medium (1.5 GB)</option>
                        <option value="large-v3">Large-v3 (3 GB)</option>
                    </select>
                </div>
                <div class="form-group">
                    <label>Language</label>
                    <select id="languageSelect">
                        <option value="">Auto-detect</option>
                        <option value="en">English</option>
                        <option value="es">Spanish</option>
                        <option value="fr">French</option>
                        <option value="de">German</option>
                        <option value="zh">Chinese</option>
                        <option value="ja">Japanese</option>
                        <option value="ko">Korean</option>
                        <option value="ar">Arabic</option>
                    </select>
                </div>
            </div>

            <!-- Advanced Settings -->
            <div class="settings-toggle" id="settingsToggle">
                <h3>Advanced Settings</h3>
                <span class="arrow">▼</span>
            </div>
            <div class="advanced-settings" id="advancedSettings">
                <div class="setting-group-title">Chunking</div>
                <div class="setting-row">
                    <label>
                        <span>Min Chunk Duration</span>
                        <span class="value-display" id="minChunkVal">3.0s</span>
                    </label>
                    <input type="range" id="minChunkDuration" min="1" max="10" step="0.5" value="3">
                </div>
                <div class="setting-row">
                    <label>
                        <span>Max Buffer Duration</span>
                        <span class="value-display" id="maxBufferVal">30s</span>
                    </label>
                    <input type="range" id="maxBufferDuration" min="5" max="60" step="5" value="30">
                </div>

                <div class="setting-group-title">Turn Detection</div>
                <div class="setting-row">
                    <label>
                        <span>Silence Threshold</span>
                        <span class="value-display" id="silenceThreshVal">0.01</span>
                    </label>
                    <input type="range" id="silenceThreshold" min="0.001" max="0.1" step="0.001" value="0.01">
                </div>
                <div class="setting-row">
                    <label>
                        <span>Min Silence to End Turn</span>
                        <span class="value-display" id="minSilenceVal">1.5s</span>
                    </label>
                    <input type="range" id="minSilenceDuration" min="0.5" max="5" step="0.5" value="1.5">
                </div>
                <div class="setting-row">
                    <label>
                        <span>Min Speech Duration</span>
                        <span class="value-display" id="minSpeechVal">0.3s</span>
                    </label>
                    <input type="range" id="minSpeechDuration" min="0.1" max="2" step="0.1" value="0.3">
                </div>
                <div class="checkbox-row">
                    <input type="checkbox" id="conversationDetection" checked>
                    <label for="conversationDetection">Enable Turn Detection</label>
                </div>

                <div class="setting-group-title">VAD (Voice Activity)</div>
                <div class="setting-row">
                    <label>
                        <span>VAD Sensitivity</span>
                        <span class="value-display" id="vadThreshVal">0.3</span>
                    </label>
                    <input type="range" id="vadThreshold" min="0.1" max="0.9" step="0.05" value="0.3">
                </div>
                <div class="setting-row">
                    <label>
                        <span>VAD Silence (ms)</span>
                        <span class="value-display" id="vadSilenceVal">500</span>
                    </label>
                    <input type="range" id="vadMinSilenceMs" min="100" max="2000" step="50" value="500">
                </div>
                <div class="setting-row">
                    <label>
                        <span>Speech Padding (ms)</span>
                        <span class="value-display" id="vadPadVal">300</span>
                    </label>
                    <input type="range" id="vadSpeechPadMs" min="50" max="1000" step="50" value="300">
                </div>
                <div class="setting-row">
                    <label>
                        <span>Min Speech (ms)</span>
                        <span class="value-display" id="vadMinSpeechVal">100</span>
                    </label>
                    <input type="range" id="vadMinSpeechMs" min="50" max="500" step="25" value="100">
                </div>

                <div class="setting-group-title">Audio Capture</div>
                <div class="checkbox-row">
                    <input type="checkbox" id="echoCancellation" checked>
                    <label for="echoCancellation">Echo Cancellation</label>
                </div>
                <div class="checkbox-row">
                    <input type="checkbox" id="noiseSuppression" checked>
                    <label for="noiseSuppression">Noise Suppression</label>
                </div>
            </div>

            <div class="status-section">
                <div class="status-row">
                    <span class="status-label">Status</span>
                    <span id="connectionStatus" class="status-badge ready">
                        <span class="status-dot"></span>
                        Ready
                    </span>
                </div>
                <div class="status-row">
                    <span class="status-label">Duration</span>
                    <span id="durationValue" class="status-value">00:00</span>
                </div>
            </div>

            <div class="controls-section">
                <div class="btn-group">
                    <button id="startBtn" class="btn btn-primary">
                        <span>▶</span> Start
                    </button>
                    <button id="stopBtn" class="btn btn-danger" disabled>
                        <span>◼</span> Stop
                    </button>
                </div>

                <div class="speaker-toggle">
                    <button class="speaker-btn active" data-speaker="local">You (Mic)</button>
                    <button class="speaker-btn" data-speaker="remote">Other (System)</button>
                </div>
            </div>

            <div class="stats-section">
                <h3 style="font-size: 12px; font-weight: 600; text-transform: uppercase; color: var(--text-muted); margin-bottom: 12px;">Session Stats</h3>
                <div class="stat-item">
                    <span class="stat-label">Turns</span>
                    <span id="turnsCount" class="stat-value">0</span>
                </div>
                <div class="stat-item">
                    <span class="stat-label">Segments</span>
                    <span id="segmentsCount" class="stat-value">0</span>
                </div>
                <div class="stat-item">
                    <span class="stat-label">Language</span>
                    <span id="detectedLanguage" class="stat-value">--</span>
                </div>
            </div>
        </aside>

        <!-- Main Content -->
        <main class="main-content">
            <nav class="tab-nav">
                <button class="tab-btn active" data-tab="conversation">Conversation</button>
                <button class="tab-btn" data-tab="models">Model Manager</button>
            </nav>

            <!-- Conversation Tab -->
            <div id="conversation" class="tab-content active">
                <div class="conversation-header">
                    <span class="conversation-title">Live Transcript</span>
                    <div class="conversation-actions">
                        <button class="icon-btn" id="clearBtn" title="Clear conversation">🗑</button>
                        <button class="icon-btn" id="exportBtn" title="Export transcript">📥</button>
                        <button class="icon-btn" id="toggleLogsBtn" title="Toggle logs">📋</button>
                    </div>
                </div>

                <div id="chatContainer" class="chat-container">
                    <div class="chat-empty">
                        <div class="chat-empty-icon">🎙️</div>
                        <h3>Ready to Transcribe</h3>
                        <p>Click Start to begin recording and see the conversation appear here in real-time.</p>
                    </div>
                </div>

                <div id="currentTurn" class="current-turn" style="display: none;">
                    <div class="current-turn-indicator"></div>
                    <div class="current-turn-text">
                        <strong id="currentSpeaker">You</strong> is speaking...
                    </div>
                </div>

                <div id="logsPanel" class="logs-panel" style="display: none;">
                    <div class="logs-header">
                        <span>System Logs</span>
                        <button class="icon-btn" style="width: 24px; height: 24px; font-size: 12px;" onclick="clearLogs()">✕</button>
                    </div>
                    <div id="logsContent" class="logs-content"></div>
                </div>
            </div>

            <!-- Models Tab -->
            <div id="models" class="tab-content">
                <div class="manager-content">
                    <div class="manager-card">
                        <h3>🔐 Manager Access</h3>
                        <div class="lock-row">
                            <span id="lockIcon">🔒</span>
                            <input type="password" id="managerKey" placeholder="Enter manager secret key">
                            <button id="unlockBtn" class="btn btn-secondary">Unlock</button>
                        </div>
                    </div>

                    <div class="manager-card">
                        <h3>📦 Available Models</h3>
                        <div style="display: flex; gap: 12px; margin-bottom: 16px;">
                            <select id="downloadModelSelect" style="flex: 1; padding: 8px 12px; border: 1px solid var(--border-color); border-radius: 6px;">
                                <option value="">Select model to download...</option>
                                <option value="tiny">Tiny (28 MB)</option>
                                <option value="base">Base (142 MB)</option>
                                <option value="small">Small (476 MB)</option>
                                <option value="medium">Medium (1.5 GB)</option>
                                <option value="large-v3">Large-v3 (3 GB)</option>
                            </select>
                            <button id="addModelBtn" class="btn btn-primary" disabled>Download</button>
                        </div>

                        <table class="models-table">
                            <thead>
                                <tr>
                                    <th>Model</th>
                                    <th>Status</th>
                                    <th>Size</th>
                                    <th>Actions</th>
                                </tr>
                            </thead>
                            <tbody id="modelsTableBody">
                            </tbody>
                        </table>

                        <div style="margin-top: 16px; padding-top: 16px; border-top: 1px solid var(--border-color); font-size: 13px; color: var(--text-muted);">
                            <span id="diskInfo">Loading disk info...</span>
                        </div>
                    </div>

                    <div class="manager-card">
                        <h3>⚙️ Default Model</h3>
                        <p style="font-size: 14px; color: var(--text-secondary); margin-bottom: 12px;">
                            Current default: <strong id="defaultModelName">Loading...</strong>
                        </p>
                        <div style="display: flex; gap: 12px;">
                            <select id="defaultModelSelect" style="flex: 1; padding: 8px 12px; border: 1px solid var(--border-color); border-radius: 6px;">
                            </select>
                            <button id="setDefaultBtn" class="btn btn-secondary" disabled>Set Default</button>
                        </div>
                    </div>
                </div>
            </div>
        </main>
    </div>

    <script>
        // =====================
        // State
        // =====================
        const state = {
            websocket: null,
            audioContext: null,
            workletNode: null,
            stream: null,
            isRecording: false,
            isManagerUnlocked: false,
            managerKey: '',
            models: {},
            defaultModel: 'small',
            currentSpeaker: 'local',
            conversation: [],
            currentTurnText: '',
            sessionStart: null,
            durationInterval: null,
            stats: {
                turns: 0,
                segments: 0,
                language: null,
            },
        };

        // =====================
        // DOM Elements
        // =====================
        const el = {
            sessionId: document.getElementById('sessionId'),
            secretKey: document.getElementById('secretKey'),
            modelSelect: document.getElementById('modelSelect'),
            languageSelect: document.getElementById('languageSelect'),
            connectionStatus: document.getElementById('connectionStatus'),
            durationValue: document.getElementById('durationValue'),
            startBtn: document.getElementById('startBtn'),
            stopBtn: document.getElementById('stopBtn'),
            speakerBtns: document.querySelectorAll('.speaker-btn'),
            chatContainer: document.getElementById('chatContainer'),
            currentTurn: document.getElementById('currentTurn'),
            currentSpeaker: document.getElementById('currentSpeaker'),
            logsPanel: document.getElementById('logsPanel'),
            logsContent: document.getElementById('logsContent'),
            toggleLogsBtn: document.getElementById('toggleLogsBtn'),
            clearBtn: document.getElementById('clearBtn'),
            exportBtn: document.getElementById('exportBtn'),
            turnsCount: document.getElementById('turnsCount'),
            segmentsCount: document.getElementById('segmentsCount'),
            detectedLanguage: document.getElementById('detectedLanguage'),
            tabBtns: document.querySelectorAll('.tab-btn'),
            tabContents: document.querySelectorAll('.tab-content'),
            lockIcon: document.getElementById('lockIcon'),
            managerKey: document.getElementById('managerKey'),
            unlockBtn: document.getElementById('unlockBtn'),
            modelsTableBody: document.getElementById('modelsTableBody'),
            downloadModelSelect: document.getElementById('downloadModelSelect'),
            addModelBtn: document.getElementById('addModelBtn'),
            diskInfo: document.getElementById('diskInfo'),
            defaultModelName: document.getElementById('defaultModelName'),
            defaultModelSelect: document.getElementById('defaultModelSelect'),
            setDefaultBtn: document.getElementById('setDefaultBtn'),
            // Advanced Settings
            settingsToggle: document.getElementById('settingsToggle'),
            advancedSettings: document.getElementById('advancedSettings'),
            minChunkDuration: document.getElementById('minChunkDuration'),
            maxBufferDuration: document.getElementById('maxBufferDuration'),
            silenceThreshold: document.getElementById('silenceThreshold'),
            minSilenceDuration: document.getElementById('minSilenceDuration'),
            minSpeechDuration: document.getElementById('minSpeechDuration'),
            conversationDetection: document.getElementById('conversationDetection'),
            vadThreshold: document.getElementById('vadThreshold'),
            vadMinSilenceMs: document.getElementById('vadMinSilenceMs'),
            vadSpeechPadMs: document.getElementById('vadSpeechPadMs'),
            vadMinSpeechMs: document.getElementById('vadMinSpeechMs'),
            echoCancellation: document.getElementById('echoCancellation'),
            noiseSuppression: document.getElementById('noiseSuppression'),
        };

        // =====================
        // Utilities
        // =====================
        function log(message, type = 'info') {
            const entry = document.createElement('div');
            entry.className = `log-entry ${type}`;
            entry.textContent = `[${new Date().toLocaleTimeString()}] ${message}`;
            el.logsContent.appendChild(entry);
            el.logsContent.scrollTop = el.logsContent.scrollHeight;
        }

        function clearLogs() {
            el.logsContent.innerHTML = '';
        }

        function setStatus(status, text) {
            el.connectionStatus.className = `status-badge ${status}`;
            el.connectionStatus.innerHTML = `<span class="status-dot"></span>${text}`;
        }

        function formatDuration(seconds) {
            const mins = Math.floor(seconds / 60);
            const secs = Math.floor(seconds % 60);
            return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
        }

        function formatTime(date) {
            return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
        }

        function updateStats() {
            el.turnsCount.textContent = state.stats.turns;
            el.segmentsCount.textContent = state.stats.segments;
            el.detectedLanguage.textContent = state.stats.language || '--';
        }

        // =====================
        // Advanced Settings Toggle & Sliders
        // =====================
        el.settingsToggle.addEventListener('click', () => {
            el.settingsToggle.classList.toggle('open');
            el.advancedSettings.classList.toggle('open');
        });

        // Slider value display bindings
        const sliderBindings = [
            { slider: 'minChunkDuration',  display: 'minChunkVal',    suffix: 's',  decimals: 1 },
            { slider: 'maxBufferDuration', display: 'maxBufferVal',   suffix: 's',  decimals: 0 },
            { slider: 'silenceThreshold',  display: 'silenceThreshVal', suffix: '', decimals: 3 },
            { slider: 'minSilenceDuration', display: 'minSilenceVal', suffix: 's',  decimals: 1 },
            { slider: 'minSpeechDuration', display: 'minSpeechVal',   suffix: 's',  decimals: 1 },
            { slider: 'vadThreshold',      display: 'vadThreshVal',   suffix: '',   decimals: 2 },
            { slider: 'vadMinSilenceMs',   display: 'vadSilenceVal',  suffix: '',   decimals: 0 },
            { slider: 'vadSpeechPadMs',    display: 'vadPadVal',      suffix: '',   decimals: 0 },
            { slider: 'vadMinSpeechMs',    display: 'vadMinSpeechVal', suffix: '',  decimals: 0 },
        ];

        sliderBindings.forEach(({ slider, display, suffix, decimals }) => {
            const sliderEl = el[slider];
            const displayEl = document.getElementById(display);
            sliderEl.addEventListener('input', () => {
                displayEl.textContent = parseFloat(sliderEl.value).toFixed(decimals) + suffix;
            });
        });

        // Helper to read all advanced settings
        function getAdvancedSettings() {
            return {
                min_chunk_duration: parseFloat(el.minChunkDuration.value),
                max_buffer_duration: parseFloat(el.maxBufferDuration.value),
                silence_threshold: parseFloat(el.silenceThreshold.value),
                min_silence_duration: parseFloat(el.minSilenceDuration.value),
                min_speech_duration: parseFloat(el.minSpeechDuration.value),
                enable_conversation_detection: el.conversationDetection.checked,
                vad_threshold: parseFloat(el.vadThreshold.value),
                vad_min_silence_ms: parseInt(el.vadMinSilenceMs.value),
                vad_speech_pad_ms: parseInt(el.vadSpeechPadMs.value),
                vad_min_speech_ms: parseInt(el.vadMinSpeechMs.value),
                echo_cancellation: el.echoCancellation.checked,
                noise_suppression: el.noiseSuppression.checked,
            };
        }

        // =====================
        // Tab Navigation
        // =====================
        el.tabBtns.forEach(btn => {
            btn.addEventListener('click', () => {
                const tabId = btn.dataset.tab;
                el.tabBtns.forEach(b => b.classList.remove('active'));
                el.tabContents.forEach(c => c.classList.remove('active'));
                btn.classList.add('active');
                document.getElementById(tabId).classList.add('active');
                if (tabId === 'models') loadModels();
            });
        });

        // =====================
        // Speaker Toggle
        // =====================
        el.speakerBtns.forEach(btn => {
            btn.addEventListener('click', () => {
                const speaker = btn.dataset.speaker;
                if (speaker === state.currentSpeaker) return;

                el.speakerBtns.forEach(b => b.classList.remove('active'));
                btn.classList.add('active');
                state.currentSpeaker = speaker;

                if (state.websocket && state.websocket.readyState === WebSocket.OPEN) {
                    state.websocket.send(JSON.stringify({
                        type: 'set_speaker',
                        speaker: speaker,
                    }));
                }

                el.currentSpeaker.textContent = speaker === 'local' ? 'You' : 'Other';
            });
        });

        // =====================
        // Conversation Display
        // =====================
        function clearConversation() {
            state.conversation = [];
            state.currentTurnText = '';
            state.stats = { turns: 0, segments: 0, language: null };
            updateStats();
            renderConversation();
        }

        function renderConversation() {
            if (state.conversation.length === 0 && !state.currentTurnText) {
                el.chatContainer.innerHTML = `
                    <div class="chat-empty">
                        <div class="chat-empty-icon">🎙️</div>
                        <h3>Ready to Transcribe</h3>
                        <p>Click Start to begin recording and see the conversation appear here in real-time.</p>
                    </div>
                `;
                return;
            }

            let html = '';
            state.conversation.forEach(turn => {
                const isLocal = turn.speaker === 'local';
                html += `
                    <div class="message ${isLocal ? 'local' : 'remote'}">
                        <div class="message-header">
                            <span class="speaker-label">${isLocal ? 'You' : 'Other'}</span>
                            <span class="message-time">${turn.time}</span>
                        </div>
                        <div class="message-bubble ${turn.isComplete ? '' : 'partial'}">
                            ${turn.text}
                        </div>
                    </div>
                `;
            });

            el.chatContainer.innerHTML = html;
            el.chatContainer.scrollTop = el.chatContainer.scrollHeight;
        }

        function addOrUpdateTurn(speaker, text, isComplete = false) {
            const time = formatTime(new Date());

            // Find existing incomplete turn for this speaker
            const existingIndex = state.conversation.findIndex(
                t => t.speaker === speaker && !t.isComplete
            );

            if (existingIndex >= 0) {
                // Update existing turn
                state.conversation[existingIndex].text = text;
                state.conversation[existingIndex].isComplete = isComplete;
            } else {
                // Add new turn
                state.conversation.push({
                    speaker,
                    text,
                    time,
                    isComplete,
                });
            }

            renderConversation();
        }

        function exportTranscript() {
            let text = 'LIVE TRANSCRIPTION\\n';
            text += `Date: ${new Date().toLocaleDateString()}\\n`;
            text += `Duration: ${el.durationValue.textContent}\\n`;
            text += '='.repeat(40) + '\\n\\n';

            state.conversation.forEach(turn => {
                const speaker = turn.speaker === 'local' ? 'You' : 'Other';
                text += `[${turn.time}] ${speaker}:\\n${turn.text}\\n\\n`;
            });

            const blob = new Blob([text], { type: 'text/plain' });
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `transcript_${new Date().toISOString().slice(0,10)}.txt`;
            a.click();
            URL.revokeObjectURL(url);
        }

        // =====================
        // WebSocket
        // =====================
        async function startTranscription() {
            const sessionId = el.sessionId.value.trim();
            const secretKey = el.secretKey.value.trim();
            const model = el.modelSelect.value;
            const language = el.languageSelect.value;

            if (!sessionId || !secretKey) {
                log('Please enter Session ID and Secret Key', 'error');
                alert('Please enter Session ID and Secret Key');
                return;
            }

            setStatus('connecting', 'Connecting...');
            log('Connecting to WebSocket...');

            try {
                const wsProtocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
                const wsUrl = `${wsProtocol}//${window.location.host}/ws/transcribe`;
                state.websocket = new WebSocket(wsUrl);

                state.websocket.onopen = () => {
                    log('WebSocket connected');
                    const advSettings = getAdvancedSettings();
                    const initMsg = {
                        type: 'init',
                        session_id: sessionId,
                        secret_key: secretKey,
                        model: model,
                        language: language || undefined,
                        ...advSettings,
                    };
                    state.websocket.send(JSON.stringify(initMsg));
                };

                state.websocket.onmessage = (event) => {
                    const data = JSON.parse(event.data);
                    handleMessage(data);
                };

                state.websocket.onerror = (error) => {
                    log('WebSocket error', 'error');
                    setStatus('error', 'Error');
                };

                state.websocket.onclose = () => {
                    log('WebSocket disconnected');
                    stopRecording();
                    setStatus('ready', 'Disconnected');
                };

            } catch (error) {
                log(`Connection error: ${error.message}`, 'error');
                setStatus('error', 'Error');
            }
        }

        function handleMessage(data) {
            switch (data.type) {
                case 'init_success':
                    log(`Session initialized: model=${data.model}`);
                    clearConversation();
                    startRecording();
                    break;

                case 'status':
                    log(`Status: ${data.message}`);
                    if (data.status === 'ready') {
                        setStatus('recording', 'Recording');
                    }
                    break;

                case 'transcript':
                    if (data.text) {
                        state.stats.segments++;
                        if (data.language) state.stats.language = data.language;
                        updateStats();

                        addOrUpdateTurn(data.speaker || state.currentSpeaker, data.text, data.is_final);

                        if (!data.is_final) {
                            el.currentTurn.style.display = 'flex';
                            el.currentSpeaker.textContent = data.speaker === 'local' ? 'You' : 'Other';
                        } else {
                            el.currentTurn.style.display = 'none';
                        }
                    }
                    break;

                case 'turn_completed':
                    if (data.turn) {
                        state.stats.turns++;
                        updateStats();
                        log(`Turn completed: ${data.turn.speaker}`);

                        // Mark the incomplete turn for this speaker as complete
                        const turnIdx = state.conversation.findIndex(
                            t => t.speaker === data.turn.speaker && !t.isComplete
                        );
                        if (turnIdx >= 0) {
                            state.conversation[turnIdx].isComplete = true;
                            // Update with the full turn text from the server
                            if (data.turn.text) {
                                state.conversation[turnIdx].text = data.turn.text;
                            }
                            renderConversation();
                        }
                    }
                    el.currentTurn.style.display = 'none';
                    break;

                case 'conversation':
                    if (data.turns) {
                        state.conversation = data.turns.map(turn => ({
                            speaker: turn.speaker,
                            text: turn.text,
                            time: formatTime(new Date(turn.start_time * 1000 || Date.now())),
                            isComplete: turn.is_complete,
                        }));
                        renderConversation();
                    }
                    break;

                case 'error':
                    log(`Error: ${data.error}`, 'error');
                    setStatus('error', 'Error');
                    break;

                case 'pong':
                    break;
            }
        }

        async function startRecording() {
            try {
                const stream = await navigator.mediaDevices.getUserMedia({
                    audio: {
                        sampleRate: 16000,
                        channelCount: 1,
                        echoCancellation: el.echoCancellation.checked,
                        noiseSuppression: el.noiseSuppression.checked,
                    }
                });

                state.audioContext = new AudioContext({ sampleRate: 16000 });

                // Register AudioWorklet processor
                const workletCode = `
                    class PCMProcessor extends AudioWorkletProcessor {
                        constructor() {
                            super();
                            this.buffer = [];
                            this.bufferSize = 4096;
                        }

                        process(inputs, outputs, parameters) {
                            const input = inputs[0];
                            if (input.length > 0) {
                                const channelData = input[0];
                                for (let i = 0; i < channelData.length; i++) {
                                    this.buffer.push(channelData[i]);
                                }

                                while (this.buffer.length >= this.bufferSize) {
                                    const chunk = this.buffer.splice(0, this.bufferSize);
                                    const pcm16 = new Int16Array(chunk.length);
                                    for (let i = 0; i < chunk.length; i++) {
                                        const s = Math.max(-1, Math.min(1, chunk[i]));
                                        pcm16[i] = s < 0 ? s * 0x8000 : s * 0x7FFF;
                                    }
                                    this.port.postMessage(pcm16.buffer, [pcm16.buffer]);
                                }
                            }
                            return true;
                        }
                    }
                    registerProcessor('pcm-processor', PCMProcessor);
                `;

                const blob = new Blob([workletCode], { type: 'application/javascript' });
                const workletUrl = URL.createObjectURL(blob);

                await state.audioContext.audioWorklet.addModule(workletUrl);
                URL.revokeObjectURL(workletUrl);

                const source = state.audioContext.createMediaStreamSource(stream);
                state.workletNode = new AudioWorkletNode(state.audioContext, 'pcm-processor');

                state.workletNode.port.onmessage = (event) => {
                    if (!state.isRecording || !state.websocket) return;
                    if (state.websocket.readyState === WebSocket.OPEN) {
                        state.websocket.send(event.data);
                    }
                };

                source.connect(state.workletNode);
                state.workletNode.connect(state.audioContext.destination);

                state.stream = stream;
                state.isRecording = true;
                state.sessionStart = Date.now();

                el.startBtn.disabled = true;
                el.stopBtn.disabled = false;

                setStatus('recording', 'Recording');
                log('Recording started');

                // Start duration timer
                state.durationInterval = setInterval(() => {
                    const elapsed = (Date.now() - state.sessionStart) / 1000;
                    el.durationValue.textContent = formatDuration(elapsed);
                }, 1000);

            } catch (error) {
                log(`Microphone error: ${error.message}`, 'error');
                setStatus('error', 'Mic Error');
                console.error('Recording error:', error);
            }
        }

        function stopRecording() {
            state.isRecording = false;

            if (state.workletNode) {
                state.workletNode.disconnect();
                state.workletNode = null;
            }

            if (state.stream) {
                state.stream.getTracks().forEach(track => track.stop());
                state.stream = null;
            }

            if (state.audioContext) {
                state.audioContext.close();
                state.audioContext = null;
            }

            if (state.durationInterval) {
                clearInterval(state.durationInterval);
                state.durationInterval = null;
            }

            el.startBtn.disabled = false;
            el.stopBtn.disabled = true;
            el.currentTurn.style.display = 'none';
        }

        function stopTranscription() {
            if (state.websocket) {
                state.websocket.send(JSON.stringify({ type: 'stop' }));
                setTimeout(() => {
                    if (state.websocket) {
                        state.websocket.close();
                        state.websocket = null;
                    }
                }, 500);
            }
            stopRecording();
            setStatus('ready', 'Stopped');
            log('Transcription stopped');
        }

        // =====================
        // Model Manager
        // =====================
        async function loadModels() {
            try {
                const response = await fetch('/models');
                const data = await response.json();
                state.models = data.models;
                state.defaultModel = data.default_model;

                renderModelsTable();
                updateModelSelects();
                el.defaultModelName.textContent = state.defaultModel;
                el.diskInfo.textContent = `Total: ${data.disk_usage.total_size_gb} GB | Free: ${data.disk_usage.free_space_gb} GB`;
            } catch (error) {
                console.error('Failed to load models:', error);
            }
        }

        function renderModelsTable() {
            const modelOrder = ['tiny', 'base', 'small', 'medium', 'large-v3'];
            let html = '';

            modelOrder.forEach(name => {
                const model = state.models[name];
                if (!model) return;

                const statusClass = model.status.replace('_', '-');
                const statusText = model.status === 'ready' ? '✓ Ready' :
                                   model.status === 'downloading' ? '↓ Downloading' :
                                   model.status === 'not_downloaded' ? 'Not Downloaded' : '✕ Error';

                const size = model.size_mb >= 1000 ? `${(model.size_mb/1000).toFixed(1)} GB` : `${model.size_mb} MB`;

                html += `
                    <tr>
                        <td><strong>${name}</strong></td>
                        <td><span class="model-status-badge ${statusClass}">${statusText}</span></td>
                        <td>${size}</td>
                        <td>
                            <button class="btn btn-secondary" style="padding: 4px 8px; font-size: 12px;"
                                onclick="deleteModel('${name}')"
                                ${!state.isManagerUnlocked || !model.is_downloaded || name === state.defaultModel ? 'disabled' : ''}>
                                Delete
                            </button>
                        </td>
                    </tr>
                `;
            });

            el.modelsTableBody.innerHTML = html;
        }

        function updateModelSelects() {
            // Update main model select
            el.modelSelect.innerHTML = '';
            el.defaultModelSelect.innerHTML = '';

            const modelOrder = ['tiny', 'base', 'small', 'medium', 'large-v3'];
            modelOrder.forEach(name => {
                const model = state.models[name];
                if (!model) return;

                const size = model.size_mb >= 1000 ? `${(model.size_mb/1000).toFixed(1)} GB` : `${model.size_mb} MB`;

                const opt1 = document.createElement('option');
                opt1.value = name;
                opt1.textContent = `${name} (${size})${!model.is_downloaded ? ' - Not downloaded' : ''}`;
                opt1.disabled = !model.is_downloaded;
                if (name === state.defaultModel) opt1.selected = true;
                el.modelSelect.appendChild(opt1);

                if (model.is_downloaded) {
                    const opt2 = document.createElement('option');
                    opt2.value = name;
                    opt2.textContent = name;
                    if (name === state.defaultModel) opt2.selected = true;
                    el.defaultModelSelect.appendChild(opt2);
                }
            });
        }

        async function unlockManager() {
            state.managerKey = el.managerKey.value;
            try {
                const response = await fetch('/models/cache/status', {
                    headers: { 'X-Manager-Secret': state.managerKey }
                });
                if (response.ok) {
                    state.isManagerUnlocked = true;
                    el.lockIcon.textContent = '🔓';
                    el.unlockBtn.textContent = 'Lock';
                    el.addModelBtn.disabled = false;
                    el.setDefaultBtn.disabled = false;
                    renderModelsTable();
                } else {
                    alert('Invalid manager key');
                }
            } catch (error) {
                alert('Failed to verify key');
            }
        }

        function lockManager() {
            state.isManagerUnlocked = false;
            state.managerKey = '';
            el.lockIcon.textContent = '🔒';
            el.unlockBtn.textContent = 'Unlock';
            el.managerKey.value = '';
            el.addModelBtn.disabled = true;
            el.setDefaultBtn.disabled = true;
            renderModelsTable();
        }

        async function downloadModel() {
            const modelName = el.downloadModelSelect.value;
            if (!modelName || !state.isManagerUnlocked) return;

            try {
                const response = await fetch('/models/download', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'X-Manager-Secret': state.managerKey
                    },
                    body: JSON.stringify({ model: modelName })
                });
                const data = await response.json();
                if (response.ok) {
                    alert(`Download started for ${modelName}`);
                    pollModelStatus(modelName);
                } else {
                    alert(`Error: ${data.detail}`);
                }
            } catch (error) {
                alert(`Error: ${error.message}`);
            }
        }

        function pollModelStatus(modelName) {
            const interval = setInterval(async () => {
                try {
                    const response = await fetch(`/models/${modelName}`);
                    const data = await response.json();
                    state.models[modelName] = data;
                    renderModelsTable();
                    if (data.status === 'ready' || data.status === 'error') {
                        clearInterval(interval);
                        loadModels();
                    }
                } catch (error) {
                    clearInterval(interval);
                }
            }, 2000);
        }

        async function deleteModel(modelName) {
            if (!state.isManagerUnlocked) return;
            if (!confirm(`Delete model ${modelName}?`)) return;

            try {
                const response = await fetch(`/models/${modelName}`, {
                    method: 'DELETE',
                    headers: { 'X-Manager-Secret': state.managerKey }
                });
                if (response.ok) {
                    alert(`Model ${modelName} deleted`);
                    loadModels();
                } else {
                    const data = await response.json();
                    alert(`Error: ${data.detail}`);
                }
            } catch (error) {
                alert(`Error: ${error.message}`);
            }
        }

        async function setDefaultModel() {
            if (!state.isManagerUnlocked) return;
            const modelName = el.defaultModelSelect.value;

            try {
                const response = await fetch('/models/default', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'X-Manager-Secret': state.managerKey
                    },
                    body: JSON.stringify({ model: modelName })
                });
                if (response.ok) {
                    state.defaultModel = modelName;
                    el.defaultModelName.textContent = modelName;
                    renderModelsTable();
                    alert(`Default model set to ${modelName}`);
                } else {
                    const data = await response.json();
                    alert(`Error: ${data.detail}`);
                }
            } catch (error) {
                alert(`Error: ${error.message}`);
            }
        }

        // =====================
        // Event Listeners
        // =====================
        el.startBtn.addEventListener('click', startTranscription);
        el.stopBtn.addEventListener('click', stopTranscription);
        el.clearBtn.addEventListener('click', clearConversation);
        el.exportBtn.addEventListener('click', exportTranscript);
        el.toggleLogsBtn.addEventListener('click', () => {
            el.logsPanel.style.display = el.logsPanel.style.display === 'none' ? 'block' : 'none';
        });
        el.unlockBtn.addEventListener('click', () => {
            state.isManagerUnlocked ? lockManager() : unlockManager();
        });
        el.addModelBtn.addEventListener('click', downloadModel);
        el.setDefaultBtn.addEventListener('click', setDefaultModel);

        // =====================
        // Initialize
        // =====================
        loadModels();
    </script>
</body>
</html>
"""
