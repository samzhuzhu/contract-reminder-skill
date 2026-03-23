import React, { useState, useEffect } from 'react';
import './App.css';

function App() {
  const [activeTab, setActiveTab] = useState('dashboard');
  const [stats, setStats] = useState(null);
  const [contracts, setContracts] = useState([]);
  const [logs, setLogs] = useState([]);
  const [settings, setSettings] = useState({});
  const [loading, setLoading] = useState(false);

  // 加载统计数据
  useEffect(() => {
    fetchSummary();
  }, []);

  const fetchSummary = async () => {
    try {
      const res = await fetch('/api/summary');
      const data = await res.json();
      if (data.success) setStats(data.data);
    } catch (error) {
      console.error('加载统计数据失败', error);
    }
  };

  const fetchContracts = async () => {
    try {
      const res = await fetch('/api/contracts');
      const data = await res.json();
      if (data.success) setContracts(data.data);
    } catch (error) {
      console.error('加载合同列表失败', error);
    }
  };

  const fetchLogs = async () => {
    try {
      const res = await fetch('/api/logs?limit=50');
      const data = await res.json();
      if (data.success) setLogs(data.data);
    } catch (error) {
      console.error('加载日志失败', error);
    }
  };

  const fetchSettings = async () => {
    try {
      const res = await fetch('/api/settings');
      const data = await res.json();
      if (data.success) setSettings(data.data);
    } catch (error) {
      console.error('加载配置失败', error);
    }
  };

  // 上传Excel
  const handleUpload = async (e) => {
    const file = e.target.files[0];
    if (!file) return;

    const formData = new FormData();
    formData.append('file', file);

    setLoading(true);
    try {
      const res = await fetch('/api/upload', {
        method: 'POST',
        body: formData
      });
      const data = await res.json();
      if (data.success) {
        alert(data.message);
        fetchSummary();
        fetchContracts();
      } else {
        alert('上传失败: ' + data.message);
      }
    } catch (error) {
      alert('上传失败: ' + error.message);
    }
    setLoading(false);
    e.target.value = '';
  };

  // 手动检查提醒
  const handleCheck = async () => {
    if (!confirm('确定要手动发送提醒吗？')) return;
    
    setLoading(true);
    try {
      const res = await fetch('/api/check', { method: 'POST' });
      const data = await res.json();
      alert(data.message);
      fetchLogs();
    } catch (error) {
      alert('检查失败: ' + error.message);
    }
    setLoading(false);
  };

  // 保存配置
  const handleSaveSettings = async () => {
    setLoading(true);
    try {
      const res = await fetch('/api/settings', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(settings)
      });
      const data = await res.json();
      if (data.success) {
        alert('配置已保存');
      } else {
        alert('保存失败: ' + data.message);
      }
    } catch (error) {
      alert('保存失败: ' + error.message);
    }
    setLoading(false);
  };

  // 测试连接
  const testEmail = async () => {
    try {
      const res = await fetch('/api/test/email', { method: 'POST' });
      const data = await res.json();
      alert(data.success ? '连接成功!' : data.message);
    } catch (error) {
      alert('测试失败: ' + error.message);
    }
  };

  const testWechat = async () => {
    try {
      const res = await fetch('/api/test/wechat', { method: 'POST' });
      const data = await res.json();
      alert(data.success ? '连接成功!' : data.message);
    } catch (error) {
      alert('测试失败: ' + error.message);
    }
  };

  const downloadTemplate = () => {
    window.location.href = '/api/template';
  };

  return (
    <div className="App">
      <header className="header">
        <h1>📋 合同到期提醒系统</h1>
      </header>

      <nav className="tabs">
        <button className={activeTab === 'dashboard' ? 'active' : ''} onClick={() => setActiveTab('dashboard')}>
          📊 概览
        </button>
        <button className={activeTab === 'contracts' ? 'active' : ''} onClick={() => { setActiveTab('contracts'); fetchContracts(); }}>
          📄 合同管理
        </button>
        <button className={activeTab === 'settings' ? 'active' : ''} onClick={() => { setActiveTab('settings'); fetchSettings(); }}>
          ⚙️ 提醒配置
        </button>
        <button className={activeTab === 'logs' ? 'active' : ''} onClick={() => { setActiveTab('logs'); fetchLogs(); }}>
          📝 发送日志
        </button>
      </nav>

      <main className="content">
        {activeTab === 'dashboard' && (
          <Dashboard stats={stats} onCheck={handleCheck} loading={loading} />
        )}

        {activeTab === 'contracts' && (
          <Contracts contracts={contracts} onUpload={handleUpload} onRefresh={fetchContracts} loading={loading} />
        )}

        {activeTab === 'settings' && (
          <Settings settings={settings} onChange={setSettings} onSave={handleSaveSettings} 
                   testEmail={testEmail} testWechat={testWechat} downloadTemplate={downloadTemplate}
                   loading={loading} />
        )}

        {activeTab === 'logs' && (
          <Logs logs={logs} />
        )}
      </main>
    </div>
  );
}

function Dashboard({ stats, onCheck, loading }) {
  return (
    <div className="dashboard">
      <h2>概览</h2>
      
      {stats && (
        <div className="stats-grid">
          <div className="stat-card">
            <div className="stat-value">{stats.total}</div>
            <div className="stat-label">总合同数</div>
          </div>
          <div className="stat-card">
            <div className="stat-value">{stats.active}</div>
            <div className="stat-label">生效中</div>
          </div>
          <div className="stat-card warning">
            <div className="stat-value">{stats.expiring}</div>
            <div className="stat-label">即将到期</div>
          </div>
          <div className="stat-card">
            <div className="stat-value">{stats.expired}</div>
            <div className="stat-label">已过期</div>
          </div>
        </div>
      )}

      <div className="actions">
        <button className="btn primary" onClick={onCheck} disabled={loading}>
          {loading ? '检查中...' : '🔍 手动检查提醒'}
        </button>
      </div>

      <div className="info">
        <p>💡 提示：系统会每天自动检查合同到期情况并发送提醒</p>
      </div>
    </div>
  );
}

function Contracts({ contracts, onUpload, onRefresh, loading }) {
  return (
    <div className="contracts">
      <h2>合同管理</h2>

      <div className="upload-section">
        <input type="file" id="excel-upload" accept=".xlsx,.xls" onChange={onUpload} style={{ display: 'none' }} />
        <button className="btn" onClick={() => document.getElementById('excel-upload').click()}>
          📤 上传Excel
        </button>
        <button className="btn" onClick={onRefresh}>
          🔄 刷新
        </button>
      </div>

      <table className="table">
        <thead>
          <tr>
            <th>合同名称</th>
            <th>对方单位</th>
            <th>签约日期</th>
            <th>到期日期</th>
            <th>联系人</th>
            <th>联系方式</th>
          </tr>
        </thead>
        <tbody>
          {contracts.map(c => (
            <tr key={c.id}>
              <td>{c.contract_name}</td>
              <td>{c.party_name}</td>
              <td>{c.sign_date}</td>
              <td>{c.expire_date}</td>
              <td>{c.contact_person}</td>
              <td>{c.department_contact}</td>
            </tr>
          ))}
          {contracts.length === 0 && (
            <tr><td colSpan="6" style={{textAlign: 'center', color: '#999'}}>暂无数据</td></tr>
          )}
        </tbody>
      </table>
    </div>
  );
}

function Settings({ settings, onChange, onSave, testEmail, testWechat, downloadTemplate, loading }) {
  const updateSetting = (key, value) => {
    onChange({ ...settings, [key]: value });
  };

  return (
    <div className="settings">
      <h2>提醒配置</h2>

      <div className="config-section">
        <h3>基础设置</h3>
        <div className="form-group">
          <label>提前提醒天数：</label>
          <input type="number" value={settings.reminder_days || 30} 
                 onChange={(e) => updateSetting('reminder_days', e.target.value)} />
        </div>
      </div>

      <div className="config-section">
        <h3>📧 邮件配置</h3>
        <div className="form-group">
          <label>SMTP服务器：</label>
          <input type="text" value={settings.smtp_server || ''} 
                 onChange={(e) => updateSetting('smtp_server', e.target.value)} 
                 placeholder="smtp.qq.com" />
        </div>
        <div className="form-group">
          <label>端口：</label>
          <input type="number" value={settings.smtp_port || 587} 
                 onChange={(e) => updateSetting('smtp_port', e.target.value)} />
        </div>
        <div className="form-group">
          <label>发件人邮箱：</label>
          <input type="email" value={settings.email_sender || ''} 
                 onChange={(e) => updateSetting('email_sender', e.target.value)} />
        </div>
        <div className="form-group">
          <label>密码/授权码：</label>
          <input type="password" value={settings.email_password || ''} 
                 onChange={(e) => updateSetting('email_password', e.target.value)} />
        </div>
        <div className="form-group checkbox">
          <input type="checkbox" id="email-enabled" checked={settings.email_enabled === 'true'}
                 onChange={(e) => updateSetting('email_enabled', e.target.checked ? 'true' : 'false')} />
          <label htmlFor="email-enabled">启用邮件提醒</label>
        </div>
        <button className="btn small" onClick={testEmail}>测试连接</button>
      </div>

      <div className="config-section">
        <h3>💬 企业微信配置</h3>
        <div className="form-group">
          <label>企业ID (CorpID)：</label>
          <input type="text" value={settings.wechat_corpid || ''} 
                 onChange={(e) => updateSetting('wechat_corpid', e.target.value)} />
        </div>
        <div className="form-group">
          <label>应用Secret：</label>
          <input type="password" value={settings.wechat_corpsecret || ''} 
                 onChange={(e) => updateSetting('wechat_corpsecret', e.target.value)} />
        </div>
        <div className="form-group">
          <label>应用AgentID：</label>
          <input type="number" value={settings.wechat_agentid || ''} 
                 onChange={(e) => updateSetting('wechat_agentid', e.target.value)} />
        </div>
        <div className="form-group checkbox">
          <input type="checkbox" id="wechat-enabled" checked={settings.wechat_enabled === 'true'}
                 onChange={(e) => updateSetting('wechat_enabled', e.target.checked ? 'true' : 'false')} />
          <label htmlFor="wechat-enabled">启用企业微信提醒</label>
        </div>
        <button className="btn small" onClick={testWechat}>测试连接</button>
      </div>

      <div className="config-section">
        <h3>📊 Excel模板</h3>
        <p>请按照模板格式准备合同台账Excel文件</p>
        <button className="btn" onClick={downloadTemplate}>下载Excel模板</button>
      </div>

      <div className="actions">
        <button className="btn primary" onClick={onSave} disabled={loading}>
          {loading ? '保存中...' : '💾 保存配置'}
        </button>
      </div>
    </div>
  );
}

function Logs({ logs }) {
  return (
    <div className="logs">
      <h2>发送日志</h2>

      <table className="table">
        <thead>
          <tr>
            <th>时间</th>
            <th>类型</th>
            <th>合同</th>
            <th>接收人</th>
            <th>状态</th>
          </tr>
        </thead>
        <tbody>
          {logs.map((log, idx) => (
            <tr key={idx}>
              <td>{log.send_time.replace('T', ' ').substring(0, 19)}</td>
              <td>{log.reminder_type === 'email' ? '📧 邮件' : '💬 企业微信'}</td>
              <td>{log.contract_name || '-'}</td>
              <td>{log.recipient}</td>
              <td>
                <span className={`status ${log.status}`}>
                  {log.status === 'success' ? '✓ 成功' : '✗ 失败'}
                </span>
              </td>
            </tr>
          ))}
          {logs.length === 0 && (
            <tr><td colSpan="5" style={{textAlign: 'center', color: '#999'}}>暂无日志</td></tr>
          )}
        </tbody>
      </table>
    </div>
  );
}

export default App;
