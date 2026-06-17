"""
DeeploveNotes 看板生成器 v2
支持单帖录入 + 数据可视化
"""

import json
from datetime import datetime
from pathlib import Path

OUTPUT_FILE = Path(__file__).parent / "dashboard.html"


def generate_html():
    html = '''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>DeeploveNotes 社媒数据看板</title>
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js"></script>
<style>
* { margin: 0; padding: 0; box-sizing: border-box; }

:root {
    --bg: #0a0a1a;
    --card: #12122a;
    --card2: #181838;
    --border: #1e1e3f;
    --text: #e8e8f0;
    --muted: #6b6b8a;
    --accent: #6366f1;
    --accent2: #8b5cf6;
    --green: #10b981;
    --orange: #f59e0b;
    --red: #ef4444;
    --reddit: #ff4500;
    --x-color: #1d9bf0;
    --tiktok: #00f2ea;
}

body {
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', 'Microsoft YaHei', sans-serif;
    background: var(--bg);
    color: var(--text);
    min-height: 100vh;
    padding: 20px;
    line-height: 1.6;
}

.container { max-width: 1280px; margin: 0 auto; }

/* Header */
.header {
    text-align: center;
    padding: 28px 24px;
    margin-bottom: 20px;
    background: linear-gradient(135deg, #12122a 0%, #1a1040 100%);
    border-radius: 16px;
    border: 1px solid var(--border);
    position: relative; overflow: hidden;
}
.header::before {
    content: '';
    position: absolute; top: -50%; left: -50%; width: 200%; height: 200%;
    background: radial-gradient(circle at 30% 50%, rgba(99,102,241,0.08) 0%, transparent 50%),
                radial-gradient(circle at 70% 50%, rgba(139,92,246,0.06) 0%, transparent 50%);
}
.header h1 {
    font-size: 30px; font-weight: 700;
    background: linear-gradient(135deg, var(--accent), var(--accent2));
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    position: relative;
}
.header .sub { color: var(--muted); font-size: 14px; margin-top: 4px; position: relative; }

/* Tabs */
.tabs {
    display: flex; gap: 4px; margin-bottom: 20px;
    background: var(--card); padding: 4px; border-radius: 10px; border: 1px solid var(--border);
}
.tab {
    flex: 1; padding: 10px 16px; text-align: center; border-radius: 8px;
    cursor: pointer; font-size: 13px; font-weight: 500; color: var(--muted); transition: all 0.2s;
}
.tab:hover { color: var(--text); }
.tab.active { background: var(--accent); color: white; box-shadow: 0 2px 8px rgba(99,102,241,0.3); }

/* Panels */
.panel { display: none; }
.panel.active { display: block; }

/* Cards */
.card {
    background: var(--card); border-radius: 12px; padding: 24px;
    border: 1px solid var(--border); margin-bottom: 20px;
}
.card h3 { margin-bottom: 14px; font-size: 16px; font-weight: 600; }
.card p.hint { color: var(--muted); font-size: 13px; margin-bottom: 16px; }

/* Overview metrics */
.overview-grid {
    display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; margin-bottom: 20px;
}
.platform-card {
    background: var(--card); border-radius: 12px; padding: 20px; border: 1px solid var(--border);
}
.platform-header { display: flex; align-items: center; gap: 10px; margin-bottom: 14px; }
.platform-logo {
    width: 34px; height: 34px; border-radius: 8px;
    display: flex; align-items: center; justify-content: center;
    font-weight: 700; font-size: 14px;
}
.logo-reddit { background: var(--reddit); color: white; }
.logo-x { background: #000; color: white; border: 1px solid #333; }
.logo-tiktok { background: var(--tiktok); color: #000; }
.platform-name { font-weight: 600; font-size: 14px; }
.metrics { display: grid; grid-template-columns: repeat(2, 1fr); gap: 8px; }
.metric { background: rgba(0,0,0,0.3); padding: 10px; border-radius: 8px; text-align: center; }
.metric-value { font-size: 20px; font-weight: 700; color: var(--accent); }
.metric-label { font-size: 10px; color: var(--muted); text-transform: uppercase; letter-spacing: 0.5px; margin-top: 2px; }

/* Form */
.form-section { margin-bottom: 20px; }
.form-section h4 { font-size: 13px; color: var(--accent); margin-bottom: 10px; }
.form-grid {
    display: grid; grid-template-columns: repeat(auto-fill, minmax(160px, 1fr)); gap: 10px;
}
.form-group label {
    display: block; font-size: 11px; color: var(--muted); margin-bottom: 4px;
    text-transform: uppercase; letter-spacing: 0.3px;
}
.form-group input, .form-group select {
    width: 100%; background: var(--bg); border: 1px solid var(--border);
    color: var(--text); padding: 9px 12px; border-radius: 6px; font-size: 13px;
}
.form-group input:focus, .form-group select:focus { outline: none; border-color: var(--accent); }
.form-group.wide { grid-column: 1 / -1; }
.form-group.wide input { width: 100%; }

.btn-row { display: flex; gap: 10px; margin-top: 16px; flex-wrap: wrap; }
.btn {
    padding: 10px 20px; border-radius: 8px; border: none; cursor: pointer;
    font-size: 13px; font-weight: 500; transition: all 0.2s;
}
.btn-primary { background: linear-gradient(135deg, var(--accent), var(--accent2)); color: white; }
.btn-primary:hover { opacity: 0.9; transform: translateY(-1px); }
.btn-danger { background: var(--red); color: white; }
.btn-secondary { background: transparent; border: 1px solid var(--border); color: var(--muted); }
.btn-secondary:hover { border-color: var(--accent); color: var(--text); }
.btn-sm { padding: 6px 12px; font-size: 12px; }

/* Post list */
.post-list { margin-top: 20px; }
.post-item {
    display: grid; grid-template-columns: auto 1fr auto;
    gap: 12px; align-items: center;
    padding: 12px 16px; border-radius: 8px;
    background: var(--card2); margin-bottom: 8px;
    border: 1px solid transparent; transition: border-color 0.2s;
}
.post-item:hover { border-color: var(--border); }
.post-platform {
    width: 28px; height: 28px; border-radius: 6px;
    display: flex; align-items: center; justify-content: center;
    font-size: 11px; font-weight: 700;
}
.post-info { min-width: 0; }
.post-title-text {
    font-size: 13px; font-weight: 500;
    white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
}
.post-title-text a { color: var(--text); text-decoration: none; }
.post-title-text a:hover { color: var(--accent); }
.post-meta { font-size: 11px; color: var(--muted); margin-top: 2px; }
.post-stats { display: flex; gap: 14px; font-size: 12px; color: var(--muted); white-space: nowrap; }
.post-stats span { display: flex; align-items: center; gap: 3px; }
.post-stats .val { color: var(--text); font-weight: 600; }
.post-actions { display: flex; gap: 6px; }

/* Charts */
.chart-grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 20px; }
.chart-box {
    background: var(--card); border-radius: 12px; padding: 20px;
    border: 1px solid var(--border);
}
.chart-box h4 { font-size: 14px; margin-bottom: 12px; color: var(--muted); }
.chart-box canvas { width: 100% !important; max-height: 280px; }

/* Filter bar */
.filter-bar {
    display: flex; gap: 8px; margin-bottom: 16px; flex-wrap: wrap; align-items: center;
}
.filter-chip {
    padding: 6px 14px; border-radius: 20px; font-size: 12px;
    border: 1px solid var(--border); color: var(--muted); cursor: pointer; transition: all 0.2s;
}
.filter-chip:hover, .filter-chip.active { border-color: var(--accent); color: var(--accent); background: rgba(99,102,241,0.1); }

/* Toast */
.toast {
    position: fixed; bottom: 24px; right: 24px;
    background: var(--card); border: 1px solid var(--green); color: var(--green);
    padding: 12px 20px; border-radius: 8px; font-size: 13px;
    opacity: 0; transform: translateY(10px); transition: all 0.3s; z-index: 100;
}
.toast.show { opacity: 1; transform: translateY(0); }

@media (max-width: 900px) {
    .overview-grid { grid-template-columns: 1fr; }
    .chart-grid { grid-template-columns: 1fr; }
    .form-grid { grid-template-columns: repeat(2, 1fr); }
}
@media (max-width: 600px) {
    body { padding: 12px; }
    .post-item { grid-template-columns: auto 1fr; }
    .post-stats { display: none; }
}
</style>
</head>
<body>

<div class="container">
    <div class="header">
        <h1>DeeploveNotes</h1>
        <div class="sub">X / TikTok / Reddit 内容运营看板</div>
    </div>

    <div class="tabs">
        <div class="tab active" data-tab="overview">总览</div>
        <div class="tab" data-tab="input">录入数据</div>
        <div class="tab" data-tab="posts">帖子管理</div>
        <div class="tab" data-tab="charts">数据可视化</div>
    </div>

    <!-- ===== 总览 ===== -->
    <div class="panel active" id="panel-overview">
        <div class="overview-grid">
            <div class="platform-card">
                <div class="platform-header">
                    <div class="platform-logo logo-x">X</div>
                    <div class="platform-name">X (Twitter)</div>
                </div>
                <div class="metrics">
                    <div class="metric"><div class="metric-value" id="ov-x-posts">0</div><div class="metric-label">帖子数</div></div>
                    <div class="metric"><div class="metric-value" id="ov-x-likes">0</div><div class="metric-label">总点赞</div></div>
                    <div class="metric"><div class="metric-value" id="ov-x-comments">0</div><div class="metric-label">总评论</div></div>
                    <div class="metric"><div class="metric-value" id="ov-x-views">0</div><div class="metric-label">总浏览</div></div>
                </div>
            </div>
            <div class="platform-card">
                <div class="platform-header">
                    <div class="platform-logo logo-tiktok">T</div>
                    <div class="platform-name">TikTok</div>
                </div>
                <div class="metrics">
                    <div class="metric"><div class="metric-value" id="ov-tt-posts">0</div><div class="metric-label">视频数</div></div>
                    <div class="metric"><div class="metric-value" id="ov-tt-likes">0</div><div class="metric-label">总点赞</div></div>
                    <div class="metric"><div class="metric-value" id="ov-tt-comments">0</div><div class="metric-label">总评论</div></div>
                    <div class="metric"><div class="metric-value" id="ov-tt-views">0</div><div class="metric-label">总播放</div></div>
                </div>
            </div>
            <div class="platform-card">
                <div class="platform-header">
                    <div class="platform-logo logo-reddit">R</div>
                    <div class="platform-name">Reddit</div>
                </div>
                <div class="metrics">
                    <div class="metric"><div class="metric-value" id="ov-r-posts">0</div><div class="metric-label">帖子数</div></div>
                    <div class="metric"><div class="metric-value" id="ov-r-likes">0</div><div class="metric-label">总点赞</div></div>
                    <div class="metric"><div class="metric-value" id="ov-r-comments">0</div><div class="metric-label">总评论</div></div>
                    <div class="metric"><div class="metric-value" id="ov-r-views">0</div><div class="metric-label">总浏览</div></div>
                </div>
            </div>
        </div>

        <!-- Recent posts -->
        <div class="card">
            <h3>最近录入</h3>
            <div id="recent-posts"><p class="hint">录入帖子数据后这里会显示最近的内容。</p></div>
        </div>
    </div>

    <!-- ===== 录入数据 ===== -->
    <div class="panel" id="panel-input">
        <div class="card">
            <h3>录入帖子数据</h3>
            <p class="hint">从平台后台复制帖子链接和数据，日期默认为今天，可手动修改。</p>

            <div class="form-section">
                <div class="form-grid">
                    <div class="form-group">
                        <label>日期</label>
                        <input type="date" id="in-date">
                    </div>
                    <div class="form-group">
                        <label>平台</label>
                        <select id="in-platform">
                            <option value="x">X (Twitter)</option>
                            <option value="tiktok">TikTok</option>
                            <option value="reddit">Reddit</option>
                        </select>
                    </div>
                    <div class="form-group wide">
                        <label>帖子链接</label>
                        <input type="url" id="in-url" placeholder="https://x.com/DeeploveNotes/status/...">
                    </div>
                    <div class="form-group wide">
                        <label>标题 / 内容摘要</label>
                        <input type="text" id="in-title" placeholder="帖子标题或前几个字...">
                    </div>
                    <div class="form-group">
                        <label>点赞数</label>
                        <input type="number" id="in-likes" placeholder="0" min="0">
                    </div>
                    <div class="form-group">
                        <label>评论数</label>
                        <input type="number" id="in-comments" placeholder="0" min="0">
                    </div>
                    <div class="form-group">
                        <label>转发 / 分享</label>
                        <input type="number" id="in-shares" placeholder="0" min="0">
                    </div>
                    <div class="form-group">
                        <label>浏览量 / 播放量</label>
                        <input type="number" id="in-views" placeholder="0" min="0">
                    </div>
                    <div class="form-group">
                        <label>收藏 / 书签</label>
                        <input type="number" id="in-bookmarks" placeholder="0" min="0">
                    </div>
                </div>
            </div>

            <div class="btn-row">
                <button class="btn btn-primary" onclick="addPost()">保存这条帖子</button>
                <button class="btn btn-secondary" onclick="clearForm()">清空表单</button>
            </div>
        </div>

        <!-- Batch input hint -->
        <div class="card">
            <h3>快捷操作</h3>
            <div class="btn-row">
                <button class="btn btn-secondary" onclick="exportAllData()">导出全部数据 (JSON)</button>
                <button class="btn btn-secondary" onclick="importAllData()">导入数据 (JSON)</button>
                <button class="btn btn-secondary" onclick="exportCSV()">导出 CSV</button>
            </div>
        </div>
    </div>

    <!-- ===== 帖子管理 ===== -->
    <div class="panel" id="panel-posts">
        <div class="card">
            <h3>全部帖子</h3>
            <div class="filter-bar">
                <div class="filter-chip active" data-filter="all">全部</div>
                <div class="filter-chip" data-filter="x">X</div>
                <div class="filter-chip" data-filter="tiktok">TikTok</div>
                <div class="filter-chip" data-filter="reddit">Reddit</div>
            </div>
            <div class="post-list" id="all-posts">
                <p class="hint">暂无帖子数据。</p>
            </div>
        </div>
    </div>

    <!-- ===== 数据可视化 ===== -->
    <div class="panel" id="panel-charts">
        <div class="filter-bar" style="margin-bottom:20px;">
            <div class="filter-chip active" data-chartfilter="all">全部平台</div>
            <div class="filter-chip" data-chartfilter="x">X</div>
            <div class="filter-chip" data-chartfilter="tiktok">TikTok</div>
            <div class="filter-chip" data-chartfilter="reddit">Reddit</div>
        </div>
        <div class="chart-grid">
            <div class="chart-box">
                <h4>点赞数对比 (Top 15)</h4>
                <canvas id="chart-likes"></canvas>
            </div>
            <div class="chart-box">
                <h4>评论数对比 (Top 15)</h4>
                <canvas id="chart-comments"></canvas>
            </div>
            <div class="chart-box">
                <h4>浏览量对比 (Top 15)</h4>
                <canvas id="chart-views"></canvas>
            </div>
            <div class="chart-box">
                <h4>互动率 (点赞+评论+转发) / 浏览量</h4>
                <canvas id="chart-engagement"></canvas>
            </div>
            <div class="chart-box" style="grid-column: 1 / -1;">
                <h4>按日期发布趋势</h4>
                <canvas id="chart-timeline"></canvas>
            </div>
            <div class="chart-box" style="grid-column: 1 / -1;">
                <h4>各平台累计数据对比</h4>
                <canvas id="chart-platform"></canvas>
            </div>
        </div>
    </div>
</div>

<div class="toast" id="toast"></div>

<script>
// ============ DATA LAYER ============
const STORE_KEY = 'deeplove_posts_v2';

function loadPosts() {
    const raw = localStorage.getItem(STORE_KEY);
    return raw ? JSON.parse(raw) : [];
}
function savePosts(posts) {
    localStorage.setItem(STORE_KEY, JSON.stringify(posts));
}

// ============ HELPERS ============
function fmt(n) {
    if (n === null || n === undefined || n === '') return '-';
    const num = Number(n);
    if (isNaN(num)) return '-';
    if (num >= 10000) return (num / 10000).toFixed(1) + 'w';
    return num.toLocaleString();
}

function showToast(msg) {
    const t = document.getElementById('toast');
    t.textContent = msg;
    t.classList.add('show');
    setTimeout(() => t.classList.remove('show'), 2500);
}

function platformColor(p) {
    if (p === 'x') return '#1d9bf0';
    if (p === 'tiktok') return '#00f2ea';
    if (p === 'reddit') return '#ff4500';
    return '#6366f1';
}

function platformLabel(p) {
    if (p === 'x') return 'X';
    if (p === 'tiktok') return 'TikTok';
    if (p === 'reddit') return 'Reddit';
    return p;
}

function genId() { return Date.now().toString(36) + Math.random().toString(36).slice(2, 6); }

// ============ POST CRUD ============
function addPost() {
    const post = {
        id: genId(),
        date: document.getElementById('in-date').value,
        platform: document.getElementById('in-platform').value,
        url: document.getElementById('in-url').value.trim(),
        title: document.getElementById('in-title').value.trim(),
        likes: intVal('in-likes'),
        comments: intVal('in-comments'),
        shares: intVal('in-shares'),
        views: intVal('in-views'),
        bookmarks: intVal('in-bookmarks'),
        createdAt: new Date().toISOString(),
    };

    if (!post.title && !post.url) {
        showToast('请至少填写标题或链接');
        return;
    }

    const posts = loadPosts();
    posts.unshift(post);
    savePosts(posts);
    clearForm();
    refreshAll();
    showToast('帖子已保存');
}

function deletePost(id) {
    if (!confirm('确认删除这条记录？')) return;
    const posts = loadPosts().filter(p => p.id !== id);
    savePosts(posts);
    refreshAll();
    showToast('已删除');
}

function intVal(id) {
    const v = document.getElementById(id).value;
    return v ? parseInt(v) : 0;
}

function clearForm() {
    ['in-url', 'in-title', 'in-likes', 'in-comments', 'in-shares', 'in-views', 'in-bookmarks'].forEach(id => {
        document.getElementById(id).value = '';
    });
}

// ============ RENDER ============
let currentFilter = 'all';
let currentChartFilter = 'all';

function refreshAll() {
    const posts = loadPosts();
    renderOverview(posts);
    renderRecentPosts(posts);
    renderAllPosts(posts);
    renderCharts(posts);
}

function renderOverview(posts) {
    ['x', 'tiktok', 'reddit'].forEach(p => {
        const pp = posts.filter(x => x.platform === p);
        const prefix = p === 'tiktok' ? 'tt' : (p === 'reddit' ? 'r' : 'x');
        document.getElementById(`ov-${prefix}-posts`).textContent = pp.length;
        document.getElementById(`ov-${prefix}-likes`).textContent = fmt(pp.reduce((s, x) => s + (x.likes || 0), 0));
        document.getElementById(`ov-${prefix}-comments`).textContent = fmt(pp.reduce((s, x) => s + (x.comments || 0), 0));
        document.getElementById(`ov-${prefix}-views`).textContent = fmt(pp.reduce((s, x) => s + (x.views || 0), 0));
    });
}

function renderRecentPosts(posts) {
    const container = document.getElementById('recent-posts');
    const recent = posts.slice(0, 8);
    if (!recent.length) {
        container.innerHTML = '<p class="hint">录入帖子数据后这里会显示最近的内容。</p>';
        return;
    }
    container.innerHTML = recent.map(postHTML).join('');
}

function renderAllPosts(posts) {
    const container = document.getElementById('all-posts');
    const filtered = currentFilter === 'all' ? posts : posts.filter(p => p.platform === currentFilter);
    if (!filtered.length) {
        container.innerHTML = '<p class="hint">暂无帖子数据。</p>';
        return;
    }
    container.innerHTML = filtered.map(postHTML).join('');
}

function postHTML(p) {
    const logoClass = p.platform === 'x' ? 'logo-x' : (p.platform === 'tiktok' ? 'logo-tiktok' : 'logo-reddit');
    const label = platformLabel(p.platform);
    const titleDisplay = p.url
        ? `<a href="${p.url}" target="_blank">${p.title || p.url}</a>`
        : (p.title || '(无标题)');

    return `<div class="post-item">
        <div class="post-platform ${logoClass}">${label[0]}</div>
        <div class="post-info">
            <div class="post-title-text">${titleDisplay}</div>
            <div class="post-meta">${p.date || '-'}</div>
        </div>
        <div class="post-stats">
            <span><span class="val">${fmt(p.likes)}</span> 赞</span>
            <span><span class="val">${fmt(p.comments)}</span> 评</span>
            <span><span class="val">${fmt(p.shares)}</span> 转</span>
            <span><span class="val">${fmt(p.views)}</span> 看</span>
            <button class="btn btn-sm btn-danger" onclick="deletePost('${p.id}')">删</button>
        </div>
    </div>`;
}

// ============ CHARTS ============
let charts = {};

function renderCharts(posts) {
    const filtered = currentChartFilter === 'all' ? posts : posts.filter(p => p.platform === currentChartFilter);

    // Destroy old charts
    Object.values(charts).forEach(c => c.destroy());
    charts = {};

    if (!filtered.length) return;

    const sorted = [...filtered].sort((a, b) => (b.likes || 0) - (a.likes || 0));

    // Top likes
    const topLikes = sorted.slice(0, 15);
    charts.likes = barChart('chart-likes', topLikes.map(p => shortLabel(p)), topLikes.map(p => p.likes || 0), topLikes.map(p => platformColor(p.platform)));

    // Top comments
    const topComments = [...filtered].sort((a, b) => (b.comments || 0) - (a.comments || 0)).slice(0, 15);
    charts.comments = barChart('chart-comments', topComments.map(p => shortLabel(p)), topComments.map(p => p.comments || 0), topComments.map(p => platformColor(p.platform)));

    // Top views
    const topViews = [...filtered].sort((a, b) => (b.views || 0) - (a.views || 0)).slice(0, 15);
    charts.views = barChart('chart-views', topViews.map(p => shortLabel(p)), topViews.map(p => p.views || 0), topViews.map(p => platformColor(p.platform)));

    // Engagement rate
    const withViews = filtered.filter(p => p.views > 0);
    const topEng = withViews.map(p => ({
        ...p,
        engagement: ((p.likes || 0) + (p.comments || 0) + (p.shares || 0)) / p.views * 100
    })).sort((a, b) => b.engagement - a.engagement).slice(0, 15);
    charts.engagement = barChart('chart-engagement',
        topEng.map(p => shortLabel(p)),
        topEng.map(p => p.engagement.toFixed(2)),
        topEng.map(p => platformColor(p.platform)),
        '%'
    );

    // Timeline
    const byDate = {};
    filtered.forEach(p => {
        if (!p.date) return;
        if (!byDate[p.date]) byDate[p.date] = { likes: 0, comments: 0, views: 0, count: 0 };
        byDate[p.date].likes += (p.likes || 0);
        byDate[p.date].comments += (p.comments || 0);
        byDate[p.date].views += (p.views || 0);
        byDate[p.date].count++;
    });
    const dates = Object.keys(byDate).sort();
    charts.timeline = lineChart('chart-timeline', dates, [
        { label: '点赞', data: dates.map(d => byDate[d].likes), color: '#6366f1' },
        { label: '评论', data: dates.map(d => byDate[d].comments), color: '#10b981' },
        { label: '发帖数', data: dates.map(d => byDate[d].count), color: '#f59e0b' },
    ]);

    // Platform comparison
    const platformData = ['x', 'tiktok', 'reddit'].map(plat => {
        const pp = posts.filter(x => x.platform === plat);
        return {
            label: platformLabel(plat),
            likes: pp.reduce((s, x) => s + (x.likes || 0), 0),
            comments: pp.reduce((s, x) => s + (x.comments || 0), 0),
            shares: pp.reduce((s, x) => s + (x.shares || 0), 0),
            views: pp.reduce((s, x) => s + (x.views || 0), 0),
        };
    });
    charts.platform = groupedBarChart('chart-platform',
        platformData.map(d => d.label),
        [
            { label: '点赞', data: platformData.map(d => d.likes), color: '#6366f1' },
            { label: '评论', data: platformData.map(d => d.comments), color: '#10b981' },
            { label: '转发', data: platformData.map(d => d.shares), color: '#f59e0b' },
        ]
    );
}

function shortLabel(p) {
    if (p.title) return p.title.slice(0, 12) + (p.title.length > 12 ? '..' : '');
    if (p.url) return p.url.slice(-15);
    return p.date || '?';
}

function barChart(canvasId, labels, data, colors, suffix = '') {
    const ctx = document.getElementById(canvasId).getContext('2d');
    return new Chart(ctx, {
        type: 'bar',
        data: {
            labels,
            datasets: [{ data, backgroundColor: colors, borderRadius: 4 }]
        },
        options: {
            indexAxis: 'y',
            responsive: true,
            plugins: { legend: { display: false }, tooltip: { callbacks: { label: (c) => c.raw + suffix } } },
            scales: {
                x: { grid: { color: 'rgba(255,255,255,0.05)' }, ticks: { color: '#6b6b8a', font: { size: 10 } } },
                y: { grid: { display: false }, ticks: { color: '#e8e8f0', font: { size: 10 } } }
            }
        }
    });
}

function lineChart(canvasId, labels, datasets) {
    const ctx = document.getElementById(canvasId).getContext('2d');
    return new Chart(ctx, {
        type: 'line',
        data: {
            labels,
            datasets: datasets.map(ds => ({
                label: ds.label,
                data: ds.data,
                borderColor: ds.color,
                backgroundColor: ds.color + '20',
                fill: true,
                tension: 0.3,
                pointRadius: 3,
            }))
        },
        options: {
            responsive: true,
            plugins: { legend: { labels: { color: '#e8e8f0', font: { size: 11 } } } },
            scales: {
                x: { grid: { color: 'rgba(255,255,255,0.05)' }, ticks: { color: '#6b6b8a', font: { size: 10 } } },
                y: { grid: { color: 'rgba(255,255,255,0.05)' }, ticks: { color: '#6b6b8a', font: { size: 10 } } }
            }
        }
    });
}

function groupedBarChart(canvasId, labels, datasets) {
    const ctx = document.getElementById(canvasId).getContext('2d');
    return new Chart(ctx, {
        type: 'bar',
        data: {
            labels,
            datasets: datasets.map(ds => ({
                label: ds.label,
                data: ds.data,
                backgroundColor: ds.color,
                borderRadius: 4,
            }))
        },
        options: {
            responsive: true,
            plugins: { legend: { labels: { color: '#e8e8f0', font: { size: 11 } } } },
            scales: {
                x: { grid: { display: false }, ticks: { color: '#e8e8f0', font: { size: 11 } } },
                y: { grid: { color: 'rgba(255,255,255,0.05)' }, ticks: { color: '#6b6b8a', font: { size: 10 } } }
            }
        }
    });
}

// ============ EXPORT / IMPORT ============
function exportAllData() {
    const posts = loadPosts();
    const blob = new Blob([JSON.stringify(posts, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url; a.download = `deeplove_posts_${new Date().toISOString().split('T')[0]}.json`;
    a.click(); URL.revokeObjectURL(url);
    showToast('数据已导出');
}

function importAllData() {
    const input = document.createElement('input');
    input.type = 'file'; input.accept = '.json';
    input.onchange = (e) => {
        const file = e.target.files[0];
        if (!file) return;
        const reader = new FileReader();
        reader.onload = (ev) => {
            try {
                const data = JSON.parse(ev.target.result);
                if (Array.isArray(data)) {
                    const existing = loadPosts();
                    const existingIds = new Set(existing.map(p => p.id));
                    const newPosts = data.filter(p => !existingIds.has(p.id));
                    savePosts([...newPosts, ...existing]);
                    refreshAll();
                    showToast(`导入 ${newPosts.length} 条新记录`);
                } else {
                    alert('数据格式错误，需要是 JSON 数组');
                }
            } catch (err) { alert('JSON 解析失败: ' + err.message); }
        };
        reader.readAsText(file);
    };
    input.click();
}

function exportCSV() {
    const posts = loadPosts();
    if (!posts.length) { showToast('暂无数据'); return; }
    const header = '日期,平台,标题,链接,点赞,评论,转发,浏览,收藏';
    const rows = posts.map(p =>
        `${p.date},${p.platform},"${(p.title||'').replace(/"/g,'""')}","${p.url||''}",${p.likes||0},${p.comments||0},${p.shares||0},${p.views||0},${p.bookmarks||0}`
    );
    const csv = [header, ...rows].join('\\n');
    const blob = new Blob([csv], { type: 'text/csv;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url; a.download = `deeplove_posts_${new Date().toISOString().split('T')[0]}.csv`;
    a.click(); URL.revokeObjectURL(url);
    showToast('CSV 已导出');
}

// ============ EVENT BINDINGS ============
// Tabs
document.querySelectorAll('.tab').forEach(tab => {
    tab.addEventListener('click', () => {
        document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
        document.querySelectorAll('.panel').forEach(p => p.classList.remove('active'));
        tab.classList.add('active');
        document.getElementById('panel-' + tab.dataset.tab).classList.add('active');
        if (tab.dataset.tab === 'charts') renderCharts(loadPosts());
    });
});

// Post filters
document.querySelectorAll('[data-filter]').forEach(chip => {
    chip.addEventListener('click', () => {
        document.querySelectorAll('[data-filter]').forEach(c => c.classList.remove('active'));
        chip.classList.add('active');
        currentFilter = chip.dataset.filter;
        renderAllPosts(loadPosts());
    });
});

// Chart filters
document.querySelectorAll('[data-chartfilter]').forEach(chip => {
    chip.addEventListener('click', () => {
        document.querySelectorAll('[data-chartfilter]').forEach(c => c.classList.remove('active'));
        chip.classList.add('active');
        currentChartFilter = chip.dataset.chartfilter;
        renderCharts(loadPosts());
    });
});

// ============ INIT ============
document.getElementById('in-date').value = new Date().toISOString().split('T')[0];
refreshAll();
</script>
</body>
</html>'''

    return html


def main():
    html = generate_html()
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"Dashboard generated: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
