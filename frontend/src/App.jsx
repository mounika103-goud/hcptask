import React, { useState, useEffect, useRef } from 'react';
import { useSelector, useDispatch } from 'react-redux';
import {
  User,
  Building,
  Calendar,
  Package,
  Heart,
  FileText,
  FileTextIcon,
  Sparkles,
  AlertTriangle,
  Send,
  Lock,
  RefreshCw,
  Save,
  CheckCircle,
  Database,
  ArrowRight,
  TrendingUp
} from 'lucide-react';
import {
  setCRMState,
  updateCRMFields,
  addChatMessage,
  setLoading,
  setTyping,
  setActiveTool,
  setInteractionsList,
  setActiveInteractionId,
  clearFormAndHistory
} from './store/crmSlice';

const BACKEND_URL = 'http://localhost:8000';

function App() {
  const dispatch = useDispatch();
  const { crmState, chatHistory, loading, typing, activeTool, interactionsList, activeInteractionId } = useSelector(
    (state) => state.crm
  );

  const [inputMessage, setInputMessage] = useState('');
  const [showToast, setShowToast] = useState(false);
  const [toastMessage, setToastMessage] = useState('');
  const [activeEngine, setActiveEngine] = useState('llama-3.3-70b-versatile @ Groq');
  const chatEndRef = useRef(null);
  const leftPanelRef = useRef(null);

  // Auto-scroll chat to the bottom
  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [chatHistory, typing]);

  // Auto-scroll left panel to bottom when AI finishes updating the form
  useEffect(() => {
    if (!loading) {
      leftPanelRef.current?.scrollTo({
        top: leftPanelRef.current.scrollHeight,
        behavior: 'smooth'
      });
    }
  }, [loading]);

  // Load interactions list on startup
  useEffect(() => {
    fetchInteractions();
    fetchEngineStatus();
  }, []);

  const fetchEngineStatus = async () => {
    try {
      const response = await fetch(BACKEND_URL);
      if (response.ok) {
        const data = await response.json();
        if (data.engine) {
          setActiveEngine(data.engine);
        }
      }
    } catch (error) {
      console.error('Error fetching engine status:', error);
    }
  };

  const fetchInteractions = async () => {
    try {
      const response = await fetch(`${BACKEND_URL}/api/interactions`);
      if (response.ok) {
        const data = await response.json();
        dispatch(setInteractionsList(data));
      }
    } catch (error) {
      console.error('Error fetching interactions list:', error);
    }
  };

  // Chat message sending logic
  const handleSendMessage = async (textToSend) => {
    const text = textToSend || inputMessage;
    if (!text.trim()) return;

    if (!textToSend) {
      setInputMessage('');
    }

    // 1. Dispatch user message to Redux
    dispatch(addChatMessage({ sender: 'user', content: text }));
    dispatch(setLoading(true));
    dispatch(setTyping(true));

    // 2. Prep chat history in required format
    const formattedHistory = chatHistory.map((msg) => ({
      sender: msg.sender,
      content: msg.content,
      tool_called: msg.tool_called || undefined
    }));

    try {
      // 3. POST request to FastAPI backend
      const response = await fetch(`${BACKEND_URL}/api/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          message: text,
          crm_state: crmState,
          chat_history: formattedHistory
        })
      });

      if (!response.ok) {
        throw new Error('API server returned an error.');
      }

      const data = await response.json();

      // 4. Update state from successful response
      if (data.tool_called) {
        dispatch(setActiveTool(data.tool_called));
        // Reset active tool display after 3 seconds
        setTimeout(() => dispatch(setActiveTool(null)), 3000);
      }

      dispatch(updateCRMFields(data.crm_state));
      dispatch(
        addChatMessage({
          sender: 'assistant',
          content: data.message,
          tool_called: data.tool_called
        })
      );
    } catch (error) {
      console.error('Error in agent conversation:', error);
      dispatch(
        addChatMessage({
          sender: 'assistant',
          content: '⚠️ Failed to connect to the CRM Copilot Agent. Please make sure the FastAPI server is running on port 8000 and the Groq API key is valid.'
        })
      );
    } finally {
      dispatch(setLoading(false));
      dispatch(setTyping(false));
    }
  };

  // Submit on enter key
  const handleKeyDown = (e) => {
    if (e.key === 'Enter') {
      e.preventDefault();
      handleSendMessage();
    }
  };

  // Saved Interaction persistence trigger
  const handleSaveInteraction = async () => {
    if (!crmState.hcp_name || !crmState.product_discussed) {
      alert('HCP Name and Product Discussed are minimum required fields to save.');
      return;
    }

    try {
      const response = await fetch(`${BACKEND_URL}/api/interactions`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(crmState)
      });

      if (response.ok) {
        const savedData = await response.json();
        setToastMessage(`✓ Logged interaction with ${crmState.hcp_name} successfully!`);
        setShowToast(true);
        setTimeout(() => setShowToast(false), 3500);
        
        // Refresh Saved list and set as active
        fetchInteractions();
        dispatch(setActiveInteractionId(savedData.id));
      } else {
        alert('Failed to save interaction. Check backend logs.');
      }
    } catch (error) {
      console.error('Error saving interaction:', error);
      alert('Server offline. Unable to persist interaction.');
    }
  };

  // Click on a history card to load into form
  const handleLoadPastInteraction = (pastObj) => {
    dispatch(setCRMState({
      hcp_name: pastObj.hcp_name || '',
      hospital_clinic: pastObj.hospital_clinic || '',
      interaction_date: pastObj.interaction_date || '',
      product_discussed: pastObj.product_discussed || '',
      sentiment: pastObj.sentiment || 'Neutral',
      brochure_shared: pastObj.brochure_shared || false,
      follow_up_needed: pastObj.follow_up_needed || false,
      notes: pastObj.notes || '',
      ai_summary: pastObj.ai_summary || '',
      follow_up_recommendation: pastObj.follow_up_recommendation || '',
      compliance_alerts: pastObj.compliance_alerts || []
    }));
    dispatch(setActiveInteractionId(pastObj.id));
    dispatch(addChatMessage({
      sender: 'assistant',
      content: `Loaded past interaction record ID #${pastObj.id} for ${pastObj.hcp_name} into the form view.`
    }));
  };

  // Resets form state
  const handleResetApp = () => {
    if (window.confirm('Are you sure you want to clear current form inputs and reset chat logs?')) {
      dispatch(clearFormAndHistory());
    }
  };

  // Required Demo Scenarios definitions
  const demoScenarios = [
    {
      label: '1. Log Interaction',
      text: 'Today I met Dr Smith and discussed Product X. Sentiment was positive and brochures were shared.',
      icon: '📝'
    },
    {
      label: '2. Edit Doctor & Sentiment',
      text: 'Actually the doctor was Dr John and sentiment negative.',
      icon: '✏️'
    },
    {
      label: '3. Summarize Notes',
      text: 'Summarize this interaction.',
      icon: '🧠'
    },
    {
      label: '4. Follow-Up Action',
      text: 'What follow-up action do you recommend?',
      icon: '📅'
    },
    {
      label: '5. Compliance Check',
      text: 'Check this interaction for compliance issues.',
      icon: '🛡️'
    }
  ];

  return (
    <div style={{ display: 'flex', flexDirection: 'column', height: '100vh', overflow: 'hidden' }}>
      
      {/* Top Professional CRM Header Bar */}
      <header className="crm-header">
        <div className="crm-brand">
          <div className="crm-logo">V</div>
          <div className="crm-title-text">
            <h1>Veeva-AI Health CRM</h1>
            <p>Smart HCP Interactions Management Suite • Enterprise Edition</p>
          </div>
        </div>
        <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
          {activeTool && (
            <div className="active-tool-indicator-badge">
              <Sparkles size={12} /> Running LangGraph tool: {activeTool}
            </div>
          )}
          <div className="header-status-badge">
            <div className="pulse-dot"></div>
            {activeEngine}
          </div>
        </div>
      </header>

      {/* Main Column Layout */}
      <div className="crm-layout">
        
        {/* Left Side: Locked AI-Controlled CRM Form */}
        <section className="left-panel" ref={leftPanelRef}>
          <div className="panel-header-section">
            <div className="panel-title">
              <Database size={18} className="icon-primary" style={{ color: 'var(--primary-color)' }} />
              Structured HCP Log View
            </div>
            <div className="ai-lock-banner">
              <Lock size={12} /> Controlled via Copilot Only
            </div>
          </div>

          <div className="crm-form">
            {/* Show a beautiful spinning overlay if a tool is executing */}
            {loading && (
              <div className="tool-execution-overlay">
                <div className="tool-loader-icon"></div>
                <div className="tool-loader-text">AI Agent Updating CRM Fields...</div>
              </div>
            )}

            {/* HCP Name */}
            <div className="form-group">
              <label>
                <User size={12} /> HCP Name
              </label>
              <div className="input-container">
                <User className="input-icon" size={14} />
                <input
                  type="text"
                  className="ai-controlled-input"
                  placeholder="Not logged"
                  value={crmState.hcp_name}
                  readOnly
                />
              </div>
            </div>

            {/* Hospital / Clinic */}
            <div className="form-group">
              <label>
                <Building size={12} /> Hospital / Clinic
              </label>
              <div className="input-container">
                <Building className="input-icon" size={14} />
                <input
                  type="text"
                  className="ai-controlled-input"
                  placeholder="Not logged"
                  value={crmState.hospital_clinic}
                  readOnly
                />
              </div>
            </div>

            {/* Date */}
            <div className="form-group">
              <label>
                <Calendar size={12} /> Interaction Date
              </label>
              <div className="input-container">
                <Calendar className="input-icon" size={14} />
                <input
                  type="text"
                  className="ai-controlled-input"
                  placeholder="Not logged"
                  value={crmState.interaction_date}
                  readOnly
                />
              </div>
            </div>

            {/* Product Discussed */}
            <div className="form-group">
              <label>
                <Package size={12} /> Product Discussed
              </label>
              <div className="input-container">
                <Package className="input-icon" size={14} />
                <input
                  type="text"
                  className="ai-controlled-input"
                  placeholder="Not logged"
                  value={crmState.product_discussed}
                  readOnly
                />
              </div>
            </div>

            {/* Sentiment Badges */}
            <div className="form-group form-full-width">
              <label>
                <Heart size={12} /> Sentiment
              </label>
              <div className="sentiment-badge-field">
                {['Positive', 'Neutral', 'Negative'].map((s) => (
                  <div
                    key={s}
                    className={`sentiment-pill ${s} ${crmState.sentiment === s ? 'active' : ''}`}
                  >
                    {s === 'Positive' ? '🟢 ' : s === 'Neutral' ? '🟡 ' : '🔴 '}
                    {s}
                  </div>
                ))}
              </div>
            </div>

            {/* Brochure Switch */}
            <div className="form-group">
              <label>Brochure Shared</label>
              <div className="custom-toggle-container">
                <span className="custom-toggle-label">{crmState.brochure_shared ? 'Shared' : 'No'}</span>
                <div className={`toggle-switch-ui ${crmState.brochure_shared ? 'active' : ''}`}>
                  <div className="toggle-handle"></div>
                </div>
              </div>
            </div>

            {/* Follow-up Switch */}
            <div className="form-group">
              <label>Follow-Up Needed</label>
              <div className="custom-toggle-container">
                <span className="custom-toggle-label">{crmState.follow_up_needed ? 'Required' : 'No'}</span>
                <div className={`toggle-switch-ui ${crmState.follow_up_needed ? 'active' : ''}`}>
                  <div className="toggle-handle"></div>
                </div>
              </div>
            </div>

            {/* Notes */}
            <div className="form-group form-full-width">
              <label>
                <FileText size={12} /> Meeting Notes
              </label>
              <textarea
                className="ai-controlled-textarea"
                rows={3}
                placeholder="No detailed notes parsed yet. Type a query in the assistant chat to generate interaction fields."
                value={crmState.notes}
                readOnly
              />
            </div>

            {/* Compliance Alerts banner if items are detected */}
            {crmState.compliance_alerts && crmState.compliance_alerts.length > 0 && (
              <div className="compliance-warning-card">
                <div className="compliance-header">
                  <AlertTriangle size={14} /> Medical Regulatory Compliance Advisory
                </div>
                <ul className="compliance-list">
                  {crmState.compliance_alerts.map((alertItem, idx) => (
                    <li key={idx} className="compliance-item">
                      {alertItem}
                    </li>
                  ))}
                </ul>
              </div>
            )}

            {/* Dynamic AI Summary View */}
            {crmState.ai_summary && (
              <div className="form-full-width ai-summary-card">
                <div className="ai-summary-card-header">
                  <Sparkles size={13} /> Concise Medical Summary (AI-Generated)
                </div>
                <div className="ai-summary-card-body">{crmState.ai_summary}</div>
              </div>
            )}

            {/* Dynamic Follow up Rec View */}
            {crmState.follow_up_recommendation && (
              <div className="form-full-width ai-summary-card" style={{ backgroundColor: '#f0fdfa', borderColor: 'rgba(16,185,129,0.1)' }}>
                <div className="ai-summary-card-header" style={{ color: 'var(--color-success)' }}>
                  <TrendingUp size={13} style={{ color: 'var(--color-success)' }} /> Actionable Next Sales Touchpoint
                </div>
                <div className="ai-summary-card-body" style={{ color: '#0f766e' }}>{crmState.follow_up_recommendation}</div>
              </div>
            )}
          </div>

          {/* Form manual action buttons (Database saving) */}
          <div className="form-actions">
            <button
              className="btn-primary"
              onClick={handleSaveInteraction}
              disabled={!crmState.hcp_name || !crmState.product_discussed}
            >
              <Save size={16} /> Save Interaction to Database
            </button>
            <button className="btn-secondary" title="Reset Form and Conversation" onClick={handleResetApp}>
              <RefreshCw size={16} />
            </button>
          </div>
        </section>

        {/* Right Side: AI Assistant Conversational Interface */}
        <section className="right-panel">
          <div className="chat-header-bar">
            <div className="chat-assistant-info">
              <div className="assistant-avatar">A</div>
              <div className="assistant-title-text">
                <h3>CRM Interaction Assistant</h3>
                <span>
                  <div style={{ width: 6, height: 6, backgroundColor: 'var(--color-success)', borderRadius: '50%' }}></div>
                  Copilot online
                </span>
              </div>
            </div>
            <div style={{ fontSize: '0.75rem', fontWeight: 600, color: 'var(--text-secondary)' }}>
              Orchestrator: LangGraph Workflow
            </div>
          </div>

          {/* Chat scrolling feed */}
          <div className="chat-messages-container">
            {chatHistory.map((msg, index) => (
              <div key={index} className={`message-bubble-wrapper ${msg.sender}`}>
                <span className="message-sender-name">
                  {msg.sender === 'user' ? 'REPRESENTATIVE' : 'AI COPILOT'}
                </span>
                <div className="message-bubble">
                  {msg.content}
                  {msg.tool_called && (
                    <div className="tool-used-visual-badge">
                      🔧 Used tool: <code>{msg.tool_called}</code>
                    </div>
                  )}
                </div>
              </div>
            ))}

            {/* Live Typing bubble */}
            {typing && (
              <div className="typing-indicator-container">
                <div className="typing-dot"></div>
                <div className="typing-dot"></div>
                <div className="typing-dot"></div>
              </div>
            )}
            
            <div ref={chatEndRef} />
          </div>

          {/* Quick-Prompt Scenario Pills panel */}
          <div className="quick-prompts-section">
            <div className="quick-prompts-title">Demo Prompt Scenarios (1-Click Test)</div>
            <div className="quick-prompts-scroll">
              {demoScenarios.map((scen, idx) => (
                <button
                  key={idx}
                  className="quick-prompt-pill"
                  onClick={() => handleSendMessage(scen.text)}
                  disabled={loading}
                >
                  <span>{scen.icon}</span>
                  {scen.label}
                </button>
              ))}
            </div>
          </div>

          {/* User Prompt Input Form */}
          <div className="chat-input-wrapper">
            <div className="chat-input-form">
              <input
                type="text"
                className="chat-text-input"
                placeholder="Ask AI Copilot to log, update, summarize, or check compliance..."
                value={inputMessage}
                onChange={(e) => setInputMessage(e.target.value)}
                onKeyDown={handleKeyDown}
                disabled={loading}
              />
              <button
                className="chat-send-btn"
                onClick={() => handleSendMessage()}
                disabled={loading || !inputMessage.trim()}
              >
                <Send size={16} />
              </button>
            </div>
          </div>
        </section>
      </div>

      {/* Database saved interactions history drawer */}
      {interactionsList && interactionsList.length > 0 && (
        <section className="interactions-drawer">
          <div className="drawer-header">
            <CheckCircle size={15} style={{ color: 'var(--color-success)' }} />
            Saved Interaction Logs Registry ({interactionsList.length} total)
          </div>
          <div className="interactions-grid-list">
            {interactionsList.map((item) => (
              <div
                key={item.id}
                className={`interaction-summary-card ${activeInteractionId === item.id ? 'active' : ''}`}
                onClick={() => handleLoadPastInteraction(item)}
              >
                <div className="card-hcp-title">
                  {item.hcp_name || 'Dr. Unknown'}
                  <span className="card-meta-date">ID #{item.id}</span>
                </div>
                {item.hospital_clinic && (
                  <div style={{ fontSize: '0.72rem', color: 'var(--text-secondary)' }}>
                    📍 {item.hospital_clinic}
                  </div>
                )}
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginTop: '0.2rem' }}>
                  <span className="card-meta-product">💊 {item.product_discussed || 'No Product'}</span>
                  <span style={{ fontSize: '0.7rem', padding: '0.1rem 0.4rem', borderRadius: 4, backgroundColor: 'white', border: '1px solid var(--border-color)' }}>
                    {item.sentiment}
                  </span>
                </div>
              </div>
            ))}
          </div>
        </section>
      )}

      {/* Toast Notification */}
      {showToast && (
        <div className="toast-success">
          <CheckCircle size={16} /> {toastMessage}
        </div>
      )}
    </div>
  );
}

export default App;
