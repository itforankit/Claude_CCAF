/**
 * Main application logic.
 * Handles agent selection, form submission, and result rendering.
 */

import { streamAgent } from './streaming.js';

// State
let selectedAgent = null;
let isRunning = false;

// DOM elements
const agentCardsContainer = document.getElementById('agentCards');
const userInput = document.getElementById('userInput');
const runBtn = document.getElementById('runBtn');
const clearBtn = document.getElementById('clearBtn');
const toolLog = document.getElementById('toolLog');
const resultPanel = document.getElementById('resultPanel');
const statusEl = document.getElementById('status');
const tabButtons = document.querySelectorAll('.tab');
const tabContents = document.querySelectorAll('.tab-content');

// Initialize
document.addEventListener('DOMContentLoaded', async () => {
    await loadAgents();
    setupEventListeners();
});

async function loadAgents() {
    try {
        const response = await fetch('/api/agents');
        const data = await response.json();

        agentCardsContainer.innerHTML = data.agents.map(agent => `
            <div class="agent-card" data-type="${agent.type}">
                <strong>${agent.name}</strong>
                <small>${agent.description}</small>
                <div style="font-size: 0.75rem; margin-top: 0.5rem; color: #94a3b8;">
                    ${agent.tools.length} tools
                </div>
            </div>
        `).join('');

        // Add click handlers
        document.querySelectorAll('.agent-card').forEach(card => {
            card.addEventListener('click', () => selectAgent(card.dataset.type, card));
        });
    } catch (error) {
        console.error('Failed to load agents:', error);
        setStatus(`Error loading agents: ${error.message}`, 'error');
    }
}

function selectAgent(type, card) {
    selectedAgent = type;

    // Update UI
    document.querySelectorAll('.agent-card').forEach(c => c.classList.remove('active'));
    card.classList.add('active');
    runBtn.disabled = false;

    setStatus(`Selected: ${card.querySelector('strong').textContent}`);
}

function setupEventListeners() {
    runBtn.addEventListener('click', handleRun);
    clearBtn.addEventListener('click', handleClear);

    tabButtons.forEach(btn => {
        btn.addEventListener('click', () => switchTab(btn.dataset.tab));
    });
}

async function handleRun() {
    if (!selectedAgent || !userInput.value.trim()) {
        alert('Please select an agent and enter a message');
        return;
    }

    isRunning = true;
    runBtn.disabled = true;
    toolLog.innerHTML = '';
    resultPanel.innerHTML = '<p class="placeholder">Running agent...</p>';
    setStatus('Running...', 'loading');

    await streamAgent(selectedAgent, userInput.value, {
        onToolStart: (tool) => {
            addLogItem('tool_start', `🔧 ${tool.name}`, tool.input);
        },
        onToolResult: (result) => {
            addLogItem('tool_result', `✓ ${result.name}`, result.result);
        },
        onText: (content) => {
            resultPanel.innerHTML = marked.parse(content);
        },
        onDone: (result) => {
            setStatus('Complete ✓');
            isRunning = false;
            runBtn.disabled = false;
            addLogItem('info', 'Agent Completed', 'All tasks finished successfully');
        },
        onError: (message) => {
            setStatus('Error', 'error');
            isRunning = false;
            runBtn.disabled = false;
            addLogItem('error', 'Error', message);
            resultPanel.innerHTML = `<p class="placeholder" style="color: #ef4444;">Error: ${message}</p>`;
        },
    });
}

function handleClear() {
    userInput.value = '';
    toolLog.innerHTML = '';
    resultPanel.innerHTML = '<p class="placeholder">Results will appear here</p>';
    setStatus('Ready');
}

function addLogItem(type, title, content) {
    const item = document.createElement('div');
    item.className = `log-item ${type}`;

    const icons = {
        tool_start: '🔄',
        tool_result: '✅',
        info: 'ℹ️',
        error: '❌',
    };

    item.innerHTML = `
        <span class="log-icon">${icons[type] || '•'}</span>
        <div>
            <strong>${title}</strong>
            ${content ? `<p><code>${truncate(content, 200)}</code></p>` : ''}
        </div>
    `;

    toolLog.appendChild(item);
    toolLog.scrollTop = toolLog.scrollHeight;
}

function switchTab(tabName) {
    // Update active button
    tabButtons.forEach(btn => btn.classList.remove('active'));
    event.target.classList.add('active');

    // Update active content
    tabContents.forEach(content => content.classList.remove('active'));
    document.getElementById(tabName).classList.add('active');
}

function setStatus(message, type = 'ready') {
    const icons = {
        ready: '●',
        loading: '⟳',
        error: '✕',
    };
    statusEl.textContent = `${icons[type] || '●'} ${message}`;
    statusEl.style.color = type === 'error' ? '#ef4444' : type === 'loading' ? '#f59e0b' : '#4ade80';
}

function truncate(str, len) {
    return str.length > len ? str.substring(0, len) + '...' : str;
}
