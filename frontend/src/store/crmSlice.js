import { createSlice } from '@reduxjs/toolkit';

const initialState = {
  crmState: {
    hcp_name: '',
    hospital_clinic: '',
    interaction_date: '',
    product_discussed: '',
    sentiment: 'Neutral',
    brochure_shared: false,
    follow_up_needed: false,
    notes: '',
    ai_summary: '',
    follow_up_recommendation: '',
    compliance_alerts: []
  },
  chatHistory: [
    {
      sender: 'assistant',
      content: 'Hello! I am your AI CRM Copilot. I can help you log and manage HCP interactions. Since the CRM form on the left is locked for manual editing, you control it exclusively by talking to me.\n\nTry typing: *"Today I met Dr Smith at clinic, discussed Product X, sentiment positive, shared brochures..."*',
      tool_called: null
    }
  ],
  loading: false,
  typing: false,
  activeTool: null,
  interactionsList: [],
  activeInteractionId: null
};

const crmSlice = createSlice({
  name: 'crm',
  initialState,
  reducers: {
    setCRMState: (state, action) => {
      state.crmState = { ...state.crmState, ...action.payload };
    },
    updateCRMFields: (state, action) => {
      state.crmState = { ...state.crmState, ...action.payload };
    },
    addChatMessage: (state, action) => {
      state.chatHistory.push(action.payload);
    },
    setLoading: (state, action) => {
      state.loading = action.payload;
    },
    setTyping: (state, action) => {
      state.typing = action.payload;
    },
    setActiveTool: (state, action) => {
      state.activeTool = action.payload;
    },
    setInteractionsList: (state, action) => {
      state.interactionsList = action.payload;
    },
    setActiveInteractionId: (state, action) => {
      state.activeInteractionId = action.payload;
    },
    clearFormAndHistory: (state) => {
      state.crmState = {
        hcp_name: '',
        hospital_clinic: '',
        interaction_date: '',
        product_discussed: '',
        sentiment: 'Neutral',
        brochure_shared: false,
        follow_up_needed: false,
        notes: '',
        ai_summary: '',
        follow_up_recommendation: '',
        compliance_alerts: []
      };
      state.chatHistory = [
        {
          sender: 'assistant',
          content: 'I have reset the interaction form and chat history. How can I help you log your next doctor meeting today?',
          tool_called: null
        }
      ];
      state.activeInteractionId = null;
      state.activeTool = null;
    }
  }
});

export const {
  setCRMState,
  updateCRMFields,
  addChatMessage,
  setLoading,
  setTyping,
  setActiveTool,
  setInteractionsList,
  setActiveInteractionId,
  clearFormAndHistory
} = crmSlice.actions;

export default crmSlice.reducer;
