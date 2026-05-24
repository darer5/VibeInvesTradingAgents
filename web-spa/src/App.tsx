import { useState, useEffect, useRef } from "react";
import { 
  TrendingUp, 
  History, 
  Settings, 
  Play, 
  Pause, 
  RotateCcw, 
  FileText, 
  ChevronRight, 
  Activity, 
  Layers, 
  Calendar,
  Cpu,
  BookOpen,
  ArrowLeft,
  Trash2,
  Plus,
  RefreshCw,
  Clock,
  Search,
  Download,
  AlertTriangle,
  Terminal,
  BarChart3,
  Shield,
  Crosshair,
  Gem
} from "lucide-react";
import { api } from "./api";
import type { TaskStatusResponse, LLMProvider, HistoryEntry, StageStatus } from "./api";

// ═══════════════════════════════════════════════════════════════════════════
// STAGE METADATA — Multi-Agent Pipeline Roles
// ═══════════════════════════════════════════════════════════════════════════

const STOCK_STAGES = [
  { id: "market", name: "技术分析", icon: "◈", role: "技术面分析师" },
  { id: "social", name: "情绪分析", icon: "◈", role: "市场情绪专家" },
  { id: "news", name: "新闻舆情", icon: "◈", role: "新闻舆情监控官" },
  { id: "fundamentals", name: "基本面", icon: "◈", role: "基本面研究员" },
  { id: "policy", name: "政策分析", icon: "◈", role: "国家政策拆解官" },
  { id: "macro_financial", name: "宏观流动性", icon: "◈", role: "宏观流动性专家" },
  { id: "hot_money", name: "游资追踪", icon: "◈", role: "主力龙虎榜侦盘手" },
  { id: "lockup", name: "解禁监控", icon: "◈", role: "解禁大单监控官" },
  { id: "quality_gate", name: "质量门控", icon: "◈", role: "数据质量评估师" },
  { id: "debate", name: "多空辩论", icon: "⚔", role: "多空辩论竞技场" },
  { id: "trader", name: "交易决策", icon: "◈", role: "首席交易执行官" },
  { id: "risk", name: "风控评估", icon: "◈", role: "首席风控审计官" },
  { id: "pm", name: "最终决策", icon: "◈", role: "投资委员会主理人" },
];

const FUND_STAGES = [
  { id: "fund_manager", name: "基金经理", icon: "◈", role: "基金经理诊断官" },
  { id: "fund_performance", name: "业绩表现", icon: "◈", role: "业绩表现审计官" },
  { id: "fund_portfolio", name: "持仓穿透", icon: "◈", role: "持仓穿透透视镜" },
  { id: "quality_gate", name: "质量门控", icon: "◈", role: "数据质量门神" },
  { id: "debate", name: "多空辩论", icon: "⚔", role: "多空博弈辩论会" },
  { id: "pm", name: "最终决策", icon: "◈", role: "投资委员会主理人" },
];

// ═══════════════════════════════════════════════════════════════════════════
// DEBATE PARSER — Bull/Bear/Judge Message Extraction
// ═══════════════════════════════════════════════════════════════════════════

interface ChatMessage {
  sender: string;
  avatar: string;
  side: "left" | "right" | "center";
  text: string;
}

function parseDebateToBubbles(rawDebate: any): ChatMessage[] {
  const messages: ChatMessage[] = [];
  if (!rawDebate) return [];

  let textContent = "";
  if (typeof rawDebate === "string") {
    textContent = rawDebate;
  } else if (typeof rawDebate === "object") {
    textContent = rawDebate.history || rawDebate.judge_decision || JSON.stringify(rawDebate);
  }

  const lines = textContent.split(/\n+/);
  let currentSender = "System";
  
  lines.forEach((line) => {
    const cleaned = line.trim();
    if (!cleaned) return;

    let side: "left" | "right" | "center" = "left";
    let avatar = "▲";
    let sender = currentSender;

    if (cleaned.includes("多头") || cleaned.includes("Bull") || cleaned.includes("买入")) {
      sender = "Bull Analyst";
      avatar = "▲";
      side = "left";
      currentSender = sender;
    } else if (cleaned.includes("空头") || cleaned.includes("Bear") || cleaned.includes("卖出")) {
      sender = "Bear Analyst";
      avatar = "▼";
      side = "right";
      currentSender = sender;
    } else if (cleaned.includes("裁决") || cleaned.includes("裁判") || cleaned.includes("PM") || cleaned.includes("最终")) {
      sender = "Committee PM";
      avatar = "◆";
      side = "center";
      currentSender = sender;
    } else {
      sender = currentSender;
      if (sender.includes("Bull")) { side = "left"; avatar = "▲"; }
      else if (sender.includes("Bear")) { side = "right"; avatar = "▼"; }
      else if (sender.includes("Committee")) { side = "center"; avatar = "◆"; }
    }

    messages.push({
      sender,
      avatar,
      side,
      text: cleaned.replace(/^(多头分析师|空头分析师|裁判员|主理人|Bull Analyst|Bear Analyst|Judge|PM)\s*[:：]?\s*/i, "")
    });
  });

  if (messages.length === 0 && textContent) {
    messages.push({
      sender: "System Log",
      avatar: "◇",
      side: "left",
      text: textContent
    });
  }

  return messages;
}

// ═══════════════════════════════════════════════════════════════════════════
// SKELETON LOADER — Dark Cinematic Edition
// ═══════════════════════════════════════════════════════════════════════════

function SkeletonLoader() {
  return (
    <div className="space-y-6 py-4">
      <div className="space-y-2">
        <div className="h-4 w-1/3 skeleton-pulse" />
        <div className="h-3 w-1/4 skeleton-pulse" />
      </div>
      <div className="space-y-3 pt-4" style={{ borderTop: '1px solid var(--border-dim)' }}>
        <div className="h-3 w-full skeleton-pulse" />
        <div className="h-3 w-5/6 skeleton-pulse" />
        <div className="h-3 w-4/5 skeleton-pulse" />
        <div className="h-3 w-11/12 skeleton-pulse" />
      </div>
      <div className="h-20 w-full skeleton-pulse mt-6" style={{ border: '1px solid var(--border-dim)' }} />
    </div>
  );
}

// ═══════════════════════════════════════════════════════════════════════════
// MAIN APP — Cinematic Command Terminal
// ═══════════════════════════════════════════════════════════════════════════

export default function App() {
  const [currentView, setCurrentView] = useState<"dashboard" | "archive" | "config">("dashboard");
  
  // API Config state
  const [providers, setProviders] = useState<LLMProvider[]>([]);
  const [selectedLlm, setSelectedLlm] = useState<string>("");
  
  // Running state
  const [activeTaskId, setActiveTaskId] = useState<string | null>(null);
  const [taskStatus, setTaskStatus] = useState<TaskStatusResponse | null>(null);
  const [selectedStageId, setSelectedStageId] = useState<string | null>(null);
  const [reportLoading, setReportLoading] = useState(false);
  
  // History state
  const [historyList, setHistoryList] = useState<HistoryEntry[]>([]);
  const [viewingHistoryReport, setViewingHistoryReport] = useState<Record<string, any> | null>(null);
  const [viewingHistoryMeta, setViewingHistoryMeta] = useState<HistoryEntry | null>(null);

  // Form states
  const [ticker, setTicker] = useState("600519");
  const [tradeDate, setTradeDate] = useState(() => new Date().toISOString().split("T")[0]);
  const [analysisType, setAnalysisType] = useState<"stock" | "fund">("stock");

  // LLM Provider Form Modal states
  const [editingProvider, setEditingProvider] = useState<LLMProvider | null>(null);
  const [isCreatingProvider, setIsCreatingProvider] = useState(false);
  const [formName, setFormName] = useState("");
  const [formType, setFormType] = useState("openai");
  const [formApiKey, setFormApiKey] = useState("");
  const [formBaseUrl, setFormBaseUrl] = useState("");
  const [formDeepThink, setFormDeepThink] = useState("");
  const [formQuickThink, setFormQuickThink] = useState("");

  // Toast
  const [toast, setToast] = useState<{ visible: boolean; message: string; action?: () => void } | null>(null);
  const toastTimeoutRef = useRef<any>(null);
  const pollerRef = useRef<any>(null);

  useEffect(() => {
    loadLLMProviders();
    loadHistory();

    // 方案 4: 从 localStorage 载入活动中的任务 ID 以维持路由持久化
    const savedTaskId = localStorage.getItem("activeTaskId");
    if (savedTaskId) {
      setActiveTaskId(savedTaskId);
    }
  }, []);

  useEffect(() => {
    if (activeTaskId) {
      fetchTaskStatus(activeTaskId);
      pollerRef.current = setInterval(() => {
        fetchTaskStatus(activeTaskId);
      }, 2000);
    } else {
      if (pollerRef.current) {
        clearInterval(pollerRef.current);
        pollerRef.current = null;
      }
    }
    return () => {
      if (pollerRef.current) {
        clearInterval(pollerRef.current);
      }
    };
  }, [activeTaskId]);

  const loadLLMProviders = async () => {
    try {
      const data = await api.getProviders();
      setProviders(data);
      if (data.length > 0 && !selectedLlm) {
        const defaultProv = data.find(p => p.name.includes("MiniMax") || p.name.includes("GPT-Agent")) || data[0];
        setSelectedLlm(defaultProv.name);
      }
    } catch (err) {
      console.error("Failed to load providers", err);
    }
  };

  const loadHistory = async () => {
    try {
      const list = await api.getHistory();
      setHistoryList(list);
    } catch (err) {
      console.error("Failed to load history list", err);
    }
  };

  const fetchTaskStatus = async (taskId: string) => {
    try {
      const status = await api.getAnalysisStatus(taskId);
      setTaskStatus(status);
      
      if (status.current_stage) {
        setSelectedStageId(status.current_stage);
      } else if (status.completed_stages.length > 0 && !selectedStageId) {
        setSelectedStageId(status.completed_stages[status.completed_stages.length - 1]);
      }

      if (!status.is_running) {
        if (pollerRef.current) {
          clearInterval(pollerRef.current);
          pollerRef.current = null;
        }
        // 演算结束，从持久化存储中清除正在进行的任务标识
        localStorage.removeItem("activeTaskId");
        loadHistory();
      }
    } catch (err) {
      console.error("Failed to fetch task status", err);
      // 容错逻辑：如遇网络异常或服务器重启导致无法定位任务，清理持久化以便恢复界面
      localStorage.removeItem("activeTaskId");
      setActiveTaskId(null);
    }
  };

  const handleStartAnalysis = async () => {
    try {
      setTaskStatus(null);
      setSelectedStageId(null);
      setReportLoading(true);
      
      const response = await api.startAnalysis({
        ticker,
        trade_date: tradeDate,
        analysis_type: analysisType,
        llm_name: selectedLlm || undefined
      });

      if (response.status === "success") {
        setActiveTaskId(response.task_id);
        // 方案 4: 启动任务时将其写入持久化存储，防止刷新丢失
        localStorage.setItem("activeTaskId", response.task_id);
      }
      setTimeout(() => setReportLoading(false), 600);
    } catch (err: any) {
      showToast(`启动分析失败: ${err.message}`);
      setReportLoading(false);
    }
  };

  const handlePause = async () => {
    if (!activeTaskId) return;
    try {
      await api.pauseAnalysis(activeTaskId);
      fetchTaskStatus(activeTaskId);
      showToast("策略演算已挂起");
    } catch (err: any) {
      showToast(`挂起失败: ${err.message}`);
    }
  };

  const handleResume = async () => {
    if (!activeTaskId) return;
    try {
      await api.resumeAnalysis(activeTaskId);
      fetchTaskStatus(activeTaskId);
      showToast("策略演算已恢复");
    } catch (err: any) {
      showToast(`恢复失败: ${err.message}`);
    }
  };

  const handleViewHistoryReport = async (entry: HistoryEntry) => {
    try {
      setReportLoading(true);
      setViewingHistoryMeta(entry);
      const report = await api.getHistoryReport(entry.path);
      setViewingHistoryReport(report);
      setCurrentView("archive");
      
      const isFund = report.analysis_type === "fund" || !report.policy_report;
      const firstStageId = isFund ? "fund_manager" : "market";
      setSelectedStageId(firstStageId);
      
      setTimeout(() => setReportLoading(false), 500);
    } catch (err: any) {
      showToast(`加载历史报告失败: ${err.message}`);
      setReportLoading(false);
    }
  };

  const showToast = (message: string, action?: () => void) => {
    if (toastTimeoutRef.current) clearTimeout(toastTimeoutRef.current);
    setToast({ visible: true, message, action });
    toastTimeoutRef.current = setTimeout(() => {
      setToast(null);
    }, 5000);
  };

  const handleDeleteProvider = async (pName: string) => {
    const deletedObj: LLMProvider | undefined = providers.find(p => p.name === pName);
    if (!deletedObj) return;

    try {
      const updatedProviders = providers.filter(p => p.name !== pName);
      setProviders(updatedProviders);

      showToast(`已下线模型服务 [${pName}]`, async () => {
        try {
          if (deletedObj) {
            await api.createProvider(deletedObj);
            loadLLMProviders();
            showToast("已撤销删除");
          }
        } catch (e: any) {
          showToast(`撤销失败: ${e.message}`);
        }
      });

      await api.deleteProvider(pName);
    } catch (err: any) {
      showToast(`删除失败: ${err.message}`);
      loadLLMProviders();
    }
  };

  // ─── LLM Provider Config Handlers ───────────────────────────────────────────
  const handleStartEditProvider = (p: LLMProvider) => {
    setEditingProvider(p);
    setIsCreatingProvider(false);
    setFormName(p.name);
    setFormType(p.provider_type);
    setFormApiKey(p.api_key);
    setFormBaseUrl(p.base_url || "");
    setFormDeepThink(p.deep_think_llm);
    setFormQuickThink(p.quick_think_llm);
  };

  const handleStartCreateProvider = () => {
    setEditingProvider(null);
    setIsCreatingProvider(true);
    setFormName("");
    setFormType("openai");
    setFormApiKey("");
    setFormBaseUrl("");
    setFormDeepThink("");
    setFormQuickThink("");
  };

  const handleSaveProvider = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!formName.trim()) {
      showToast("提供商名称不能为空");
      return;
    }
    
    const providerData: LLMProvider = {
      name: formName.trim(),
      provider_type: formType,
      api_key: formApiKey.trim(),
      base_url: formBaseUrl.trim() || undefined,
      deep_think_llm: formDeepThink.trim(),
      quick_think_llm: formQuickThink.trim(),
    };

    try {
      if (editingProvider) {
        await api.updateProvider(editingProvider.name, providerData);
        showToast(`已更新提供商 [${providerData.name}]`);
      } else {
        await api.createProvider(providerData);
        showToast(`已成功集成提供商 [${providerData.name}]`);
      }
      setEditingProvider(null);
      setIsCreatingProvider(false);
      loadLLMProviders();
    } catch (err: any) {
      showToast(`保存失败: ${err.message}`);
    }
  };

  const getHistoricalStages = () => {
    if (!viewingHistoryReport) return {};
    const stages: Record<string, StageStatus> = {};
    const isFund = viewingHistoryReport.analysis_type === "fund" || !viewingHistoryReport.policy_report;
    const stagesMeta = isFund ? FUND_STAGES : STOCK_STAGES;

    stagesMeta.forEach(meta => {
      let reportContent = "";
      if (meta.id === "market") reportContent = viewingHistoryReport.market_report;
      else if (meta.id === "social") reportContent = viewingHistoryReport.sentiment_report;
      else if (meta.id === "news") reportContent = viewingHistoryReport.news_report;
      else if (meta.id === "fundamentals") reportContent = viewingHistoryReport.fundamentals_report;
      else if (meta.id === "policy") reportContent = viewingHistoryReport.policy_report;
      else if (meta.id === "macro_financial") reportContent = viewingHistoryReport.macro_financial_report;
      else if (meta.id === "hot_money") reportContent = viewingHistoryReport.hot_money_report;
      else if (meta.id === "lockup") reportContent = viewingHistoryReport.lockup_report;
      else if (meta.id === "fund_manager") reportContent = viewingHistoryReport.fund_manager_report;
      else if (meta.id === "fund_performance") reportContent = viewingHistoryReport.fund_performance_report;
      else if (meta.id === "fund_portfolio") reportContent = viewingHistoryReport.fund_portfolio_report;
      else if (meta.id === "quality_gate") reportContent = viewingHistoryReport.data_quality_summary;
      else if (meta.id === "debate") {
        const d = viewingHistoryReport.investment_debate_state;
        reportContent = typeof d === "string" ? d : (d?.history || d?.judge_decision || "");
      } else if (meta.id === "trader") reportContent = viewingHistoryReport.trader_investment_plan;
      else if (meta.id === "risk") reportContent = viewingHistoryReport.risk_debate_state?.judge_decision || "";
      else if (meta.id === "pm") reportContent = viewingHistoryReport.final_trade_decision;

      stages[meta.id] = {
        name: meta.name,
        icon: meta.icon,
        status: reportContent ? "done" : "pending",
        report: reportContent
      };
    });

    return stages;
  };

  // 方案 4: 修改导航点击逻辑，只更新 currentView 且清空历史报告状态，绝对不要清空 activeTaskId！
  const handleNavClick = (view: "dashboard" | "archive" | "config") => {
    setCurrentView(view);
    setViewingHistoryReport(null);
    setViewingHistoryMeta(null);
  };

  // ── Duel Column Debate Renderer ─────────────────────────────────
  const renderDuelDebate = (rawReport: string) => {
    const messages = parseDebateToBubbles(rawReport);
    const bullMessages = messages.filter(m => m.side === "left");
    const bearMessages = messages.filter(m => m.side === "right");
    const judgeMessages = messages.filter(m => m.side === "center");

    return (
      <div className="space-y-6">
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6 items-start">
          {/* Bull Column */}
          <div className="space-y-3">
            <div className="flex items-center gap-2 pb-2" style={{ borderBottom: '1px solid var(--border-dim)' }}>
              <span className="text-xs" style={{ color: 'var(--signal-bull)' }}>▲</span>
              <span className="font-display text-xs font-bold tracking-wider" style={{ color: 'var(--signal-bull)' }}>
                多方阵营 BULL
              </span>
            </div>
            {bullMessages.length === 0 ? (
              <p className="text-xs italic text-faint">暂无多方研判输入</p>
            ) : (
              bullMessages.map((msg, idx) => (
                <div key={idx} className="debate-line-bull py-3 animate-slide-up">
                  <span className="text-3xs font-mono block uppercase mb-1" style={{ color: 'var(--text-tertiary)' }}>
                    {msg.sender}
                  </span>
                  <p className="text-xs leading-relaxed break-words" style={{ color: 'var(--text-primary)' }}>{msg.text}</p>
                </div>
              ))
            )}
          </div>

          {/* Bear Column */}
          <div className="space-y-3">
            <div className="flex items-center gap-2 pb-2" style={{ borderBottom: '1px solid var(--border-dim)' }}>
              <span className="text-xs" style={{ color: 'var(--signal-bear)' }}>▼</span>
              <span className="font-display text-xs font-bold tracking-wider" style={{ color: 'var(--signal-bear)' }}>
                空方阵营 BEAR
              </span>
            </div>
            {bearMessages.length === 0 ? (
              <p className="text-xs italic text-faint">暂无空方研判输入</p>
            ) : (
              bearMessages.map((msg, idx) => (
                <div key={idx} className="debate-line-bear py-3 animate-slide-up">
                  <span className="text-3xs font-mono block uppercase mb-1" style={{ color: 'var(--text-tertiary)' }}>
                    {msg.sender}
                  </span>
                  <p className="text-xs leading-relaxed break-words" style={{ color: 'var(--text-primary)' }}>{msg.text}</p>
                </div>
              ))
            )}
          </div>
        </div>

        {/* Judge Verdict */}
        {judgeMessages.length > 0 && (
          <div style={{ borderTop: '1px solid var(--border-dim)' }} className="pt-6">
            <div className="debate-line-judge">
              <h4 className="font-display text-xs font-bold mb-3 flex items-center gap-2" style={{ color: 'var(--accent-gold)' }}>
                <span style={{ width: 6, height: 6, background: 'var(--accent-gold)', display: 'inline-block', transform: 'rotate(45deg)' }} />
                投资委员会终审裁决 VERDICT
              </h4>
              {judgeMessages.map((msg, idx) => (
                <p key={idx} className="text-xs leading-relaxed break-words mb-2" style={{ color: 'var(--text-primary)' }}>
                  {msg.text}
                </p>
              ))}
            </div>
          </div>
        )}
      </div>
    );
  };

  const isTerminalRunning = activeTaskId || viewingHistoryReport;

  // ═══════════════════════════════════════════════════════════════════
  //  R E N D E R
  // ═══════════════════════════════════════════════════════════════════

  return (
    <div className="min-h-screen relative flex flex-col pb-20" style={{ background: 'var(--void-black)', color: 'var(--text-primary)' }}>
      
      {/* ── Atmospheric Background Layers ─────────────────────────── */}
      <div className="noise-overlay" />
      <div className="ambient-glow" />
      <div className="grid-pattern" />

      {/* ── Main Content ──────────────────────────────────────────── */}
      <div className="relative z-10 flex-1 flex flex-col">
        
        {/* ══════════════════════════════════════════════════════════
            TOP BAR — Cinematic Masthead 
           ══════════════════════════════════════════════════════════ */}
        <header className="px-6 md:px-10 pt-6 pb-4 flex items-center justify-between animate-entrance delay-1">
          <div className="flex items-center gap-4">
            <div className="flex items-center gap-2">
              <Gem className="w-5 h-5" style={{ color: 'var(--accent-gold)' }} />
              <span className="font-display text-base md:text-lg font-bold tracking-tight" style={{ color: 'var(--text-primary)' }}>
                Vibe<span style={{ color: 'var(--accent-gold)' }}>Invest</span>
              </span>
            </div>
            <div className="gold-line w-8 hidden md:block" />
            <span className="font-mono text-3xs tracking-widest uppercase hidden md:block" style={{ color: 'var(--text-tertiary)' }}>
              Command Terminal v2.0
            </span>
          </div>

          <div className="flex items-center gap-3">
            <div className="flex items-center gap-2 px-3 py-1.5" style={{ border: '1px solid var(--border-dim)', borderRadius: 2 }}>
              <span className="w-1.5 h-1.5 rounded-full animate-status-pulse" style={{ background: 'var(--signal-bull)' }} />
              <span className="font-mono text-3xs" style={{ color: 'var(--text-secondary)' }}>ONLINE · PORT:8000</span>
            </div>
          </div>
        </header>

        {/* ══════════════════════════════════════════════════════════
            VIEW 1: DASHBOARD — Asymmetric Industrial Launchpad
           ══════════════════════════════════════════════════════════ */}
        {currentView === "dashboard" && !isTerminalRunning && (
          <div className="flex-1 max-w-7xl w-full mx-auto px-6 md:px-10 py-12 flex flex-col lg:flex-row items-center lg:items-stretch justify-center gap-10 lg:gap-16">
            
            {/* LEFT HALF (50%): Elegant empty air & Art-Deco branding masthead */}
            <div className="flex-1 flex flex-col justify-center text-left space-y-6 py-6 animate-entrance delay-2 lg:border-r lg:border-dashed lg:border-[var(--border-dim)] lg:pr-12">
              <div className="inline-flex items-center gap-3 px-3.5 py-1.5 self-start" style={{ border: '1px solid var(--border-dim)', borderRadius: 2 }}>
                <Terminal className="w-3.5 h-3.5" style={{ color: 'var(--accent-gold)' }} />
                <span className="font-mono text-2xs tracking-[0.25em] uppercase" style={{ color: 'var(--accent-gold)' }}>
                  COOPERATIVE AUDIT v2.0
                </span>
              </div>
              
              <div className="space-y-4">
                <h1 className="font-display text-5xl md:text-6xl lg:text-7.5xl font-bold tracking-tight leading-none" style={{ color: 'var(--text-primary)' }}>
                  Vibe<span style={{ color: 'var(--accent-gold)' }}>Invest</span>
                </h1>
                <div className="gold-line w-32" />
                <h2 className="font-sans text-base md:text-lg font-bold tracking-wide uppercase" style={{ color: 'var(--text-secondary)' }}>
                  极致个股与公募基金 · 策略演算控制台
                </h2>
                <p className="text-xs md:text-sm leading-relaxed text-left max-w-[44ch]" style={{ color: 'var(--text-secondary)' }}>
                  偏执型多智能体协同终端。以极致多空辩论竞技场与最终风控审计，破译深度基本面与宏观流动性，为您交付穿透定性研报。
                </p>
              </div>

              {/* Deco terminal output log */}
              <div className="font-mono text-2xs p-4 rounded bg-black/40 border border-[var(--border-dim)] space-y-1 max-w-[44ch]" style={{ color: 'var(--text-tertiary)' }}>
                <p className="text-[var(--accent-gold)]">STATUS: TERMINAL STAGE INITIATED // OK</p>
                <p>&gt; AGENTS LOADED: 12 CORE ROLES ACTIVE</p>
                <p>&gt; MEMORY POOL: LOCAL DECRYPTED ENGINE ON</p>
                <p>&gt; THEME PATH: STONE-WARM EXTREME (WCAG 4.5:1)</p>
              </div>

              {/* Author & Repository Metadata links (Jobs aesthetic integration) */}
              <div className="flex items-center gap-4 pt-4" style={{ borderTop: '1px solid var(--border-dim)', maxWidth: '44ch' }}>
                <span className="font-mono text-2xs tracking-wider" style={{ color: 'var(--text-tertiary)' }}>
                  AUTHOR · <a href="https://github.com/darer5" target="_blank" rel="noopener noreferrer" className="hover:text-[var(--accent-gold)] transition-colors" style={{ color: 'var(--text-secondary)', textDecoration: 'underline', textUnderlineOffset: '3px' }}>darer5</a>
                </span>
                <span className="text-[var(--text-tertiary)] opacity-30">|</span>
                <span className="font-mono text-2xs tracking-wider" style={{ color: 'var(--text-tertiary)' }}>
                  SOURCE · <a href="https://github.com/darer5/VibeInvesTradingAgents" target="_blank" rel="noopener noreferrer" className="hover:text-[var(--accent-gold)] transition-colors" style={{ color: 'var(--text-secondary)', textDecoration: 'underline', textUnderlineOffset: '3px' }}>VibeInvest</a>
                </span>
              </div>
            </div>

            {/* RIGHT HALF (50%): Pure industrial form controls */}
            <div className="flex-1 w-full max-w-lg flex flex-col justify-center py-6 animate-entrance delay-3">
              <div className="space-y-7">
                
                {/* Form Group without excessive card styling, floating beautifully on grids */}
                <div className="space-y-6">
                  {/* Asset Type Toggle */}
                  <div>
                    <label className="font-mono text-2xs tracking-[0.2em] uppercase block mb-3" style={{ color: 'var(--text-secondary)' }}>
                      聚焦资产类型
                    </label>
                    <div className="grid grid-cols-2 gap-4">
                      <button
                        onClick={() => { setAnalysisType("stock"); setTicker("600519"); }}
                        className="py-3.5 px-4 flex items-center justify-center gap-3 font-sans font-semibold text-2xs tracking-[0.15em] uppercase transition-all"
                        style={{
                          background: analysisType === "stock" ? 'var(--accent-gold)' : 'var(--panel-elevated)',
                          color: analysisType === "stock" ? 'var(--void-black)' : 'var(--text-secondary)',
                          border: `1px solid ${analysisType === "stock" ? 'var(--accent-gold)' : 'var(--border-dim)'}`,
                          borderRadius: 2,
                        }}
                      >
                        <TrendingUp className="w-4 h-4 shrink-0" />
                        A股个股策略
                      </button>
                      <button
                        onClick={() => { setAnalysisType("fund"); setTicker("110011"); }}
                        className="py-3.5 px-4 flex items-center justify-center gap-3 font-sans font-semibold text-2xs tracking-[0.15em] uppercase transition-all"
                        style={{
                          background: analysisType === "fund" ? 'var(--accent-gold)' : 'var(--panel-elevated)',
                          color: analysisType === "fund" ? 'var(--void-black)' : 'var(--text-secondary)',
                          border: `1px solid ${analysisType === "fund" ? 'var(--accent-gold)' : 'var(--border-dim)'}`,
                          borderRadius: 2,
                        }}
                      >
                        <Layers className="w-4 h-4 shrink-0" />
                        公募基金穿透
                      </button>
                    </div>
                  </div>

                  {/* Ticker Input */}
                  <div>
                    <label className="font-mono text-2xs tracking-[0.2em] uppercase block mb-3" style={{ color: 'var(--text-secondary)' }}>
                      {analysisType === "stock" ? "A股证券代码" : "公募基金代码"}
                    </label>
                    <div className="relative">
                      <Search className="w-4.5 h-4.5 absolute left-4 top-1/2 -translate-y-1/2" style={{ color: 'var(--text-tertiary)' }} />
                      <input
                        type="text"
                        value={ticker}
                        onChange={(e) => setTicker(e.target.value.trim())}
                        placeholder={analysisType === "stock" ? "例如 600519 (贵州茅台)" : "例如 110011 (易方达)"}
                        className="input-field pl-11"
                        style={{ paddingLeft: '2.75rem' }} // 强制加内联 padding-left，彻底阻断与放大镜的重叠
                      />
                    </div>
                  </div>

                  {/* Date */}
                  <div>
                    <label className="font-mono text-2xs tracking-[0.2em] uppercase block mb-3" style={{ color: 'var(--text-secondary)' }}>
                      回测分析日期
                    </label>
                    <input
                      type="date"
                      value={tradeDate}
                      onChange={(e) => setTradeDate(e.target.value)}
                      className="input-field"
                    />
                  </div>

                  {/* LLM Selector */}
                  <div>
                    <label className="font-mono text-2xs tracking-[0.2em] uppercase block mb-3" style={{ color: 'var(--text-secondary)' }}>
                      决策大语言模型引擎
                    </label>
                    <select
                      value={selectedLlm}
                      onChange={(e) => setSelectedLlm(e.target.value)}
                      className="input-field"
                    >
                      <option value="">— 系统级默认引擎 —</option>
                      {providers.map((p) => (
                        <option key={p.name} value={p.name}>
                          {p.name} ({p.provider_type.toUpperCase()})
                        </option>
                      ))}
                    </select>
                  </div>
                </div>

                {/* Launch Button */}
                <button
                  onClick={handleStartAnalysis}
                  className="btn-primary w-full flex items-center justify-center gap-3 !py-4"
                >
                  <Crosshair className="w-4.5 h-4.5" />
                  启动多智能体策略演算
                </button>

              </div>
            </div>
            
          </div>
        )}

        {/* ══════════════════════════════════════════════════════════
            VIEW 2: WORKBENCH — Three-Column Analysis Terminal
           ══════════════════════════════════════════════════════════ */}
        {isTerminalRunning && currentView !== "config" && (
          <div className="flex-1 flex flex-col px-4 md:px-8 py-4 space-y-5">
            
            {/* Workbench Header Bar */}
            <div className="glass-card deco-corners p-4 md:p-5 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 animate-entrance delay-2">
              <div className="flex items-center gap-4">
                <div className="w-10 h-10 flex items-center justify-center shrink-0" style={{ background: 'var(--accent-gold-glow)', border: '1px solid var(--border-active)', borderRadius: 2 }}>
                  <Activity className={`w-4.5 h-4.5 ${taskStatus?.is_running ? 'animate-status-pulse' : ''}`} style={{ color: 'var(--accent-gold)' }} />
                </div>
                <div>
                  <h3 className="font-display text-sm md:text-base font-bold flex items-center gap-3">
                    <span style={{ color: 'var(--text-primary)' }}>
                      {viewingHistoryReport ? "档案回顾" : "演算诊断中"}
                    </span>
                    <span className="font-mono text-xs" style={{ color: 'var(--accent-gold)' }}>
                      {viewingHistoryMeta?.ticker || ticker}
                    </span>
                    {taskStatus?.is_paused && (
                      <span className="font-mono text-2xs px-2 py-0.5 tracking-[0.15em]" style={{ background: 'rgba(245,197,66,0.08)', color: 'var(--accent-amber)', border: '1px solid rgba(245,197,66,0.2)', borderRadius: 2 }}>
                        PAUSED
                      </span>
                    )}
                    {taskStatus?.is_running && !taskStatus.is_paused && (
                      <span className="font-mono text-2xs px-2 py-0.5 tracking-[0.15em] animate-status-pulse" style={{ background: 'var(--signal-bull-bg)', color: 'var(--signal-bull)', border: '1px solid rgba(0,214,143,0.2)', borderRadius: 2 }}>
                        RUNNING
                      </span>
                    )}
                  </h3>
                  <div className="flex items-center gap-4 text-2xs font-mono mt-1" style={{ color: 'var(--text-tertiary)' }}>
                    <span className="flex items-center gap-1.5"><Calendar className="w-3.5 h-3.5" /> {viewingHistoryMeta?.date || tradeDate}</span>
                    {!viewingHistoryReport && taskStatus && (
                      <span className="flex items-center gap-1.5"><Clock className="w-3.5 h-3.5" /> {taskStatus.elapsed}s</span>
                    )}
                  </div>
                </div>
              </div>

              {/* Action Buttons */}
              <div className="flex items-center gap-2">
                {!viewingHistoryReport && taskStatus?.is_running && (
                  <>
                    {taskStatus.is_paused ? (
                      <button onClick={handleResume} className="btn-primary flex items-center gap-2 !py-2 !px-4 !text-2xs">
                        <Play className="w-3 h-3" />
                        恢复
                      </button>
                    ) : (
                      <button onClick={handlePause} className="btn-secondary flex items-center gap-2">
                        <Pause className="w-3 h-3" />
                        挂起
                      </button>
                    )}
                  </>
                )}
                
                {viewingHistoryReport ? (
                  <button
                    onClick={() => { setViewingHistoryReport(null); setViewingHistoryMeta(null); setSelectedStageId(null); }}
                    className="btn-primary flex items-center gap-2 !py-2 !px-4 !text-2xs"
                  >
                    <ArrowLeft className="w-3 h-3" />
                    返回档案馆
                  </button>
                ) : (
                  <button
                    onClick={() => { setActiveTaskId(null); setTaskStatus(null); setSelectedStageId(null); localStorage.removeItem("activeTaskId"); }}
                    className="btn-secondary flex items-center gap-2"
                  >
                    <RotateCcw className="w-3 h-3" />
                    重置
                  </button>
                )}
              </div>
            </div>

            {/* ── THREE-COLUMN GRID ─── */}
            <div className="grid grid-cols-1 lg:grid-cols-12 gap-5 items-start flex-1">
              
              {/* COLUMN 1: Pipeline Timeline (2/12) */}
              <div className="lg:col-span-2 glass-card p-4 space-y-3 animate-entrance delay-3">
                <div className="flex items-center gap-2 pb-3" style={{ borderBottom: '1px solid var(--border-dim)' }}>
                  <BarChart3 className="w-3.5 h-3.5" style={{ color: 'var(--accent-gold)' }} />
                  <span className="font-sans text-3xs font-semibold tracking-[0.15em] uppercase" style={{ color: 'var(--text-secondary)' }}>
                    流水线
                  </span>
                </div>

                <div className="relative pl-4 space-y-1 pt-1">
                  {/* Vertical Line */}
                  <div className="pipeline-line" />

                  {(viewingHistoryReport ? Object.entries(getHistoricalStages()) : 
                    (analysisType === "stock" ? STOCK_STAGES : FUND_STAGES).map(s => {
                      const isCompleted = taskStatus?.completed_stages.includes(s.id);
                      const isActive = taskStatus?.current_stage === s.id;
                      const reportContent = taskStatus?.stages[s.id]?.report || "";
                      return [s.id, {
                        name: s.name,
                        icon: s.icon,
                        status: isActive ? "active" : isCompleted ? "done" : reportContent ? "done" : "pending",
                        report: reportContent
                      }] as [string, StageStatus];
                    })
                  ).map(([id, stage]) => {
                    const isActive = stage.status === "active";
                    const isCompleted = stage.status === "done";
                    const isSelected = selectedStageId === id;

                    return (
                      <button
                        key={id}
                        onClick={() => setSelectedStageId(id)}
                        className="w-full flex items-center gap-3 text-left py-2 px-2 transition-all relative z-10 group"
                        style={{
                          background: isSelected ? 'rgba(212,168,83,0.06)' : 'transparent',
                          borderRadius: 2,
                          borderLeft: isSelected ? '2px solid var(--accent-gold)' : '2px solid transparent',
                        }}
                      >
                        <div className={`pipeline-node ${isActive ? 'pipeline-node-active animate-breathing' : isCompleted ? 'pipeline-node-done' : ''}`} />
                        <div className="flex-1 min-w-0">
                          <p className="font-sans text-2xs truncate transition-colors" style={{
                            color: isActive ? 'var(--accent-gold)' : isCompleted ? 'var(--text-primary)' : 'var(--text-tertiary)',
                            fontWeight: isActive || isCompleted || isSelected ? 600 : 400,
                          }}>
                            {stage.name}
                          </p>
                        </div>
                        <span className="font-mono text-3xs shrink-0" style={{ color: 'var(--text-tertiary)', fontSize: '7px' }}>
                          {isActive ? "●" : isCompleted ? "✓" : "○"}
                        </span>
                      </button>
                    );
                  })}
                </div>
              </div>

              {/* COLUMN 2: Report Arena (7/12) */}
              <div className="lg:col-span-7 flex flex-col space-y-4 animate-entrance delay-4">
                <div className="glass-card deco-corners p-6 flex-1 min-h-[520px] flex flex-col">
                  
                  <div className="flex items-center justify-between pb-4 mb-5" style={{ borderBottom: '1px solid var(--border-dim)' }}>
                    <div className="flex items-center gap-3">
                      <FileText className="w-4 h-4" style={{ color: 'var(--accent-gold)' }} />
                      <span className="deco-diamond font-sans text-2xs font-semibold tracking-[0.15em] uppercase" style={{ color: 'var(--text-secondary)' }}>
                        {selectedStageId 
                          ? `${(viewingHistoryReport ? FUND_STAGES.concat(STOCK_STAGES) : (analysisType === "stock" ? STOCK_STAGES : FUND_STAGES)).find(s => s.id === selectedStageId)?.name || ""} 模块研报`
                          : "诊断阶段详情"}
                      </span>
                    </div>
                    {selectedStageId && (
                      <span className="font-mono text-3xs px-2.5 py-1 tracking-[0.1em]" style={{ background: 'var(--panel-elevated)', border: '1px solid var(--border-dim)', color: 'var(--text-tertiary)', borderRadius: 2 }}>
                        {selectedStageId.toUpperCase()}
                      </span>
                    )}
                  </div>

                  <div className="flex-1 overflow-y-auto max-h-[560px] pr-1">
                    {reportLoading ? (
                      <SkeletonLoader />
                    ) : selectedStageId ? (
                      selectedStageId === "debate" ? (
                        renderDuelDebate(
                          viewingHistoryReport 
                            ? getHistoricalStages()[selectedStageId]?.report || ""
                            : taskStatus?.stages[selectedStageId]?.report || ""
                        )
                      ) : (
                        <div className="space-y-3 text-xs leading-relaxed break-words" style={{ color: 'var(--text-primary)' }}>
                          {(viewingHistoryReport 
                            ? getHistoricalStages()[selectedStageId]?.report 
                            : taskStatus?.stages[selectedStageId]?.report
                          )?.split("\n").map((line, idx) => {
                            const trimmed = line.trim();
                            if (!trimmed) return null;
                            if (trimmed.startsWith("###")) {
                              return <h3 key={idx} className="font-display text-sm font-bold pt-3 mb-2" style={{ color: 'var(--text-primary)' }}>{trimmed.replace("###", "")}</h3>;
                            }
                            if (trimmed.startsWith("##")) {
                              return <h2 key={idx} className="font-display text-base font-bold pt-4 mb-2 pb-1" style={{ color: 'var(--text-primary)', borderBottom: '1px solid var(--border-dim)' }}>{trimmed.replace("##", "")}</h2>;
                            }
                            return <p key={idx} className="mb-2 leading-relaxed">{trimmed}</p>;
                          })}
                        </div>
                      )
                    ) : (
                      <div className="h-full flex flex-col items-center justify-center text-center p-12">
                        <FileText className="w-10 h-10 opacity-15 mb-4" style={{ color: 'var(--text-tertiary)' }} />
                        <h4 className="font-display text-sm font-bold mb-2" style={{ color: 'var(--text-primary)' }}>未选中阶段</h4>
                        <p className="text-xs max-w-xs" style={{ color: 'var(--text-tertiary)' }}>
                          在左侧流水线中点选节点，查看智能体角色的策略分析。
                        </p>
                      </div>
                    )}
                  </div>
                </div>
              </div>

              {/* COLUMN 3: Verdict + KPIs (3/12) */}
              <div className="lg:col-span-3 space-y-5 animate-entrance delay-5">
                
                {/* Verdict Card */}
                <div className="glass-card deco-corners p-5 space-y-4">
                  <div className="flex items-center gap-2 pb-3" style={{ borderBottom: '1px solid var(--border-dim)' }}>
                    <Shield className="w-4 h-4" style={{ color: 'var(--accent-gold)' }} />
                    <span className="font-sans text-2xs font-semibold tracking-[0.15em] uppercase" style={{ color: 'var(--text-secondary)' }}>
                      定性终审 DECISION AUDIT
                    </span>
                  </div>

                  {!(viewingHistoryReport || taskStatus?.is_complete) ? (
                    <div className="p-5 text-center" style={{ border: '1px dashed var(--border-dim)', borderRadius: 2 }}>
                      <AlertTriangle className="w-6 h-6 mx-auto mb-2 opacity-20" style={{ color: 'var(--text-tertiary)' }} />
                      <p className="text-xs font-semibold" style={{ color: 'var(--text-tertiary)' }}>策略演算未完成</p>
                      <p className="text-2xs mt-1 opacity-60" style={{ color: 'var(--text-tertiary)' }}>终审裁决在分析结束后自动生成</p>
                    </div>
                  ) : (
                    <div className="space-y-4 animate-slide-up">
                      <div className="p-4" style={{ background: 'var(--panel-elevated)', border: '1px solid var(--border-dim)', borderRadius: 2 }}>
                        <span className="font-mono text-2xs block mb-2 tracking-[0.15em] uppercase" style={{ color: 'var(--text-secondary)' }}>终审建议信号</span>
                        <div className="flex items-center justify-between">
                          <span className="font-display text-lg font-bold" style={{ color: 'var(--text-primary)' }}>
                            {viewingHistoryReport ? viewingHistoryReport.ticker : taskStatus?.ticker}
                          </span>
                          {(() => {
                            const signal = viewingHistoryReport ? viewingHistoryReport.signal : taskStatus?.signal;
                            const isBuy = signal?.toUpperCase().includes("BUY") || signal?.includes("买");
                            const isSell = signal?.toUpperCase().includes("SELL") || signal?.includes("卖");
                            return (
                              <span className={`font-mono font-bold text-xs px-3 py-1 tracking-[0.1em] ${isBuy ? 'badge-bear' : isSell ? 'badge-bull' : 'badge-hold'}`} style={{ borderRadius: 2 }}>
                                {signal}
                              </span>
                            );
                          })()}
                        </div>
                      </div>
                      
                      <div className="space-y-2">
                        <span className="font-mono text-2xs block tracking-[0.15em] uppercase" style={{ color: 'var(--accent-gold)' }}>核心陈述 VERDICT</span>
                        <p className="text-xs leading-relaxed p-4 break-words font-sans" style={{ color: 'var(--text-primary)', background: 'rgba(212,168,83,0.03)', border: '1px solid rgba(212,168,83,0.18)', borderRadius: 2 }}>
                          {viewingHistoryReport 
                            ? viewingHistoryReport.final_trade_decision
                            : taskStatus?.final_state.final_trade_decision}
                        </p>
                      </div>

                      <button
                        onClick={() => alert("PDF 研报已归档到 results/ 目录")}
                        className="btn-primary w-full flex items-center justify-center gap-2 !text-2xs !py-2.5"
                      >
                        <Download className="w-3.5 h-3.5" />
                        导出 PDF 研报
                      </button>
                    </div>
                  )}
                </div>

                {/* KPIs Bento Grid */}
                {taskStatus && (
                  <div className="space-y-3 animate-entrance delay-6">
                    <div className="flex items-center gap-2 px-1">
                      <Cpu className="w-3.5 h-3.5" style={{ color: 'var(--accent-gold)' }} />
                      <span className="font-sans text-2xs font-semibold tracking-[0.15em] uppercase" style={{ color: 'var(--text-tertiary)' }}>推理指标</span>
                    </div>

                    <div className="grid grid-cols-2 gap-3">
                      <div className="glass-panel p-4">
                        <span className="font-mono text-2xs block" style={{ color: 'var(--text-tertiary)' }}>LLM 推理</span>
                        <span className="font-mono text-sm font-bold block mt-1.5" style={{ color: 'var(--accent-gold)' }}>{taskStatus.stats.llm_calls}</span>
                      </div>
                      <div className="glass-panel p-4">
                        <span className="font-mono text-2xs block" style={{ color: 'var(--text-tertiary)' }}>工具调用</span>
                        <span className="font-mono text-sm font-bold block mt-1.5" style={{ color: 'var(--accent-gold)' }}>{taskStatus.stats.tool_calls}</span>
                      </div>
                      <div className="glass-panel p-4 col-span-2">
                        <span className="font-mono text-2xs block" style={{ color: 'var(--text-tertiary)' }}>INPUT TOKENS</span>
                        <span className="font-mono text-xs font-bold block mt-1.5" style={{ color: 'var(--text-primary)' }}>{taskStatus.stats.tokens_in.toLocaleString()}</span>
                      </div>
                      <div className="glass-panel p-4 col-span-2">
                        <span className="font-mono text-2xs block" style={{ color: 'var(--text-tertiary)' }}>OUTPUT TOKENS</span>
                        <span className="font-mono text-xs font-bold block mt-1.5" style={{ color: 'var(--text-primary)' }}>{taskStatus.stats.tokens_out.toLocaleString()}</span>
                      </div>
                    </div>
                  </div>
                )}

              </div>
            </div>
          </div>
        )}

        {/* ══════════════════════════════════════════════════════════
            VIEW 3: ARCHIVE — Reports Library
           ══════════════════════════════════════════════════════════ */}
        {currentView === "archive" && !isTerminalRunning && (
          <div className="flex-1 px-6 md:px-10 py-8 max-w-5xl mx-auto w-full space-y-8">
            <div className="flex items-center justify-between pb-5 animate-entrance delay-2" style={{ borderBottom: '1px solid var(--border-dim)' }}>
              <div>
                <h2 className="font-display text-lg md:text-xl font-bold flex items-center gap-3">
                  <History className="w-5 h-5" style={{ color: 'var(--accent-gold)' }} />
                  <span style={{ color: 'var(--text-primary)' }}>投研档案馆</span>
                </h2>
                <p className="text-xs font-mono mt-1.5" style={{ color: 'var(--text-tertiary)' }}>历史智能体决策归档 · 本地加密存储</p>
              </div>
              <button onClick={loadHistory} className="btn-secondary flex items-center gap-2">
                <RefreshCw className="w-3.5 h-3.5" />
                同步
              </button>
            </div>

            {historyList.length === 0 ? (
              <div className="glass-card deco-corners p-16 text-center animate-entrance delay-3">
                <History className="w-12 h-12 mx-auto mb-4 opacity-15" style={{ color: 'var(--text-tertiary)' }} />
                <h3 className="font-display text-sm font-bold mb-2" style={{ color: 'var(--text-primary)' }}>暂无归档报告</h3>
                <p className="text-xs" style={{ color: 'var(--text-tertiary)' }}>启动演算后，决策诊断将自动归入档案。</p>
              </div>
            ) : (
              <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
                {historyList.map((entry, idx) => (
                  <div
                    key={entry.path}
                    onClick={() => handleViewHistoryReport(entry)}
                    className={`glass-panel deco-corners p-6 cursor-pointer hover-lift group animate-entrance delay-${Math.min(idx + 3, 8)}`}
                  >
                    <div className="flex items-center justify-between mb-4">
                      <div className="flex items-center gap-3">
                        <div className="w-8 h-8 flex items-center justify-center" style={{ background: 'var(--accent-gold-glow)', border: '1px solid var(--border-active)', borderRadius: 2 }}>
                          <FileText className="w-4 h-4" style={{ color: 'var(--accent-gold)' }} />
                        </div>
                        <div>
                          <h4 className="font-display text-xs font-bold transition-colors" style={{ color: 'var(--text-primary)' }}>
                            {entry.ticker}
                          </h4>
                          <p className="text-2xs font-mono mt-0.5" style={{ color: 'var(--text-tertiary)' }}>估值日期: {entry.date}</p>
                        </div>
                      </div>
                      <ChevronRight className="w-4 h-4 transition-transform group-hover:translate-x-1" style={{ color: 'var(--text-tertiary)' }} />
                    </div>
                    <p className="text-2xs font-mono truncate pt-3" style={{ color: 'var(--text-tertiary)', borderTop: '1px solid var(--border-dim)' }}>
                      {entry.path}
                    </p>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        {/* ══════════════════════════════════════════════════════════
            VIEW 4: CONFIG — LLM Strategy Center
           ══════════════════════════════════════════════════════════ */}
        {currentView === "config" && (
          <div className="flex-1 px-6 md:px-10 py-8 max-w-5xl mx-auto w-full space-y-8">
            <div className="pb-5 animate-entrance delay-2" style={{ borderBottom: '1px solid var(--border-dim)' }}>
              <h2 className="font-display text-lg font-bold flex items-center gap-3">
                <Settings className="w-5 h-5" style={{ color: 'var(--accent-gold)' }} />
                <span style={{ color: 'var(--text-primary)' }}>推理模型中心</span>
              </h2>
              <p className="text-xs font-mono mt-1.5" style={{ color: 'var(--text-tertiary)' }}>配置智能体分析、辩论与裁决调用的认知模型</p>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              {providers.map((p, idx) => (
                <div key={p.name} className={`glass-panel deco-corners p-6 flex flex-col justify-between space-y-4 animate-entrance delay-${Math.min(idx + 3, 8)}`}>
                  <div>
                    <div className="flex items-center justify-between pb-3" style={{ borderBottom: '1px solid var(--border-dim)' }}>
                      <div className="flex items-center gap-2">
                        <Cpu className="w-4 h-4" style={{ color: 'var(--accent-gold)' }} />
                        <h4 className="font-display text-xs font-bold" style={{ color: 'var(--text-primary)' }}>{p.name}</h4>
                      </div>
                      <span className="font-mono text-2xs px-2 py-0.5 tracking-[0.1em]" style={{ background: 'var(--panel-elevated)', border: '1px solid var(--border-dim)', color: 'var(--text-tertiary)', borderRadius: 2 }}>
                        {p.provider_type.toUpperCase()}
                      </span>
                    </div>

                    <div className="mt-4 space-y-2.5 text-2xs font-mono" style={{ color: 'var(--text-secondary)' }}>
                      <p><span style={{ color: 'var(--text-primary)' }} className="font-bold">ENDPOINT:</span> {p.base_url || "Native API"}</p>
                      <p><span style={{ color: 'var(--text-primary)' }} className="font-bold">DEEP THINK:</span> {p.deep_think_llm}</p>
                      <p><span style={{ color: 'var(--text-primary)' }} className="font-bold">QUICK THINK:</span> {p.quick_think_llm}</p>
                    </div>
                  </div>

                  <div className="flex items-center justify-end gap-2 pt-4" style={{ borderTop: '1px solid var(--border-dim)' }}>
                    <button
                      onClick={() => handleStartEditProvider(p)}
                      className="flex items-center gap-1.5 px-3 py-1.5 font-sans font-semibold text-2xs tracking-[0.1em] uppercase transition-all"
                      style={{ background: 'var(--panel-hover)', border: '1px solid var(--border-dim)', color: 'var(--text-secondary)', borderRadius: 2 }}
                    >
                      编辑
                    </button>
                    <button
                      onClick={() => handleDeleteProvider(p.name)}
                      className="flex items-center gap-1.5 px-3 py-1.5 font-sans font-semibold text-2xs tracking-[0.1em] uppercase transition-all"
                      style={{ background: 'var(--signal-bear-bg)', border: '1px solid rgba(255,107,107,0.2)', color: 'var(--signal-bear)', borderRadius: 2 }}
                    >
                      <Trash2 className="w-3.5 h-3.5" />
                      移除
                    </button>
                  </div>
                </div>
              ))}

              <div
                onClick={() => handleStartCreateProvider()}
                className="glass-panel deco-corners p-6 flex flex-col items-center justify-center text-center space-y-3 cursor-pointer hover-lift animate-entrance delay-5" 
                style={{ borderStyle: 'dashed' }}
              >
                <Plus className="w-7 h-7 animate-status-pulse" style={{ color: 'var(--accent-gold)' }} />
                <h4 className="font-display text-xs font-bold" style={{ color: 'var(--text-primary)' }}>集成新提供商</h4>
                <p className="text-2xs max-w-xs leading-relaxed" style={{ color: 'var(--text-tertiary)' }}>
                  终端交互式新增，或直接修改本地 ~/.tradingagents/llm_config.json 配置。
                </p>
              </div>
            </div>
          </div>
        )}

      </div>

      {/* ══════════════════════════════════════════════════════════════
          BOTTOM DOCK — Cinematic Navigation Bar
         ══════════════════════════════════════════════════════════════ */}
      <nav className="dock-bar animate-dock-glow">
        <div className="flex items-center gap-1">
          <button
            onClick={() => handleNavClick("dashboard")}
            className={`dock-item ${currentView === "dashboard" && !viewingHistoryReport ? "dock-item-active" : ""}`}
          >
            <Crosshair className="w-3.5 h-3.5" />
            <span className="flex items-center gap-1.5">
              工作台
              {activeTaskId && taskStatus?.is_running && (
                <span className="w-1.5 h-1.5 rounded-full bg-[var(--signal-bull)] animate-status-pulse" title="策略演算运行中" />
              )}
            </span>
          </button>
          
          {/* Gold separator diamond */}
          <span className="text-2xs mx-1" style={{ color: 'var(--accent-gold)', opacity: 0.3 }}>◆</span>
          
          <button
            onClick={() => handleNavClick("archive")}
            className={`dock-item ${currentView === "archive" || viewingHistoryReport ? "dock-item-active" : ""}`}
          >
            <BookOpen className="w-3.5 h-3.5" />
            <span>档案馆</span>
          </button>
          
          <span className="text-2xs mx-1" style={{ color: 'var(--accent-gold)', opacity: 0.3 }}>◆</span>
          
          <button
            onClick={() => handleNavClick("config")}
            className={`dock-item ${currentView === "config" ? "dock-item-active" : ""}`}
          >
            <Settings className="w-3.5 h-3.5" />
            <span>策略中心</span>
          </button>
        </div>
      </nav>

      {/* ══════════════════════════════════════════════════════════════
          TOAST NOTIFICATION
         ══════════════════════════════════════════════════════════════ */}
      {toast && toast.visible && (
        <div className="fixed bottom-20 right-6 z-50 flex items-center justify-between gap-4 px-5 py-3 font-sans font-semibold text-2xs animate-slide-up" style={{
          background: 'var(--panel-dark)',
          border: '1px solid var(--border-dim)',
          borderRadius: 2,
          color: 'var(--text-primary)',
          boxShadow: '0 8px 32px rgba(0,0,0,0.4)',
        }}>
          <div className="flex items-center gap-2">
            <span className="w-1.5 h-1.5 rounded-full animate-status-pulse" style={{ background: 'var(--accent-gold)' }} />
            <span>{toast.message}</span>
          </div>
          {toast.action && (
            <button
              onClick={() => {
                if (toast.action) toast.action();
                setToast(null);
              }}
              className="uppercase tracking-[0.15em] text-2xs pl-3 transition-colors"
              style={{ color: 'var(--accent-gold)', borderLeft: '1px solid var(--border-dim)' }}
            >
              撤销
            </button>
          )}
        </div>
      )}

      {/* 方案 1: 精致的推理模型提供商可视化配置模态框 */}
      {(editingProvider || isCreatingProvider) && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/70 backdrop-blur-md animate-slide-up">
          <div className="glass-card deco-corners w-full max-w-lg p-6 md:p-8 space-y-6 shadow-2xl relative" style={{ background: 'var(--panel-dark)', border: '1px solid var(--border-glow)' }}>
            
            <div className="absolute top-3 right-4 text-3xs font-mono tracking-widest" style={{ color: 'var(--text-tertiary)' }}>
              SECURE CONNECT
            </div>

            <div className="flex items-center gap-3 pb-4" style={{ borderBottom: '1px solid var(--border-dim)' }}>
              <Cpu className="w-5 h-5" style={{ color: 'var(--accent-gold)' }} />
              <span className="font-display text-sm font-bold" style={{ color: 'var(--text-primary)' }}>
                {editingProvider ? `编辑服务 [ ${editingProvider.name} ]` : "集成新推理提供商"}
              </span>
            </div>

            <form onSubmit={handleSaveProvider} className="space-y-5">
              {/* Provider Name */}
              <div>
                <label className="font-mono text-2xs tracking-[0.15em] uppercase block mb-1.5" style={{ color: 'var(--text-secondary)' }}>
                  推理服务唯一标识 (ID Name)
                </label>
                <input
                  type="text"
                  value={formName}
                  onChange={(e) => setFormName(e.target.value)}
                  disabled={!!editingProvider} // 编辑模式下不允许修改标识符
                  placeholder="例如 DeepSeek-Platform"
                  className="input-field"
                  required
                  style={{ opacity: editingProvider ? 0.5 : 1, cursor: editingProvider ? 'not-allowed' : 'text' }}
                />
              </div>

              {/* Provider Type */}
              <div>
                <label className="font-mono text-2xs tracking-[0.15em] uppercase block mb-1.5" style={{ color: 'var(--text-secondary)' }}>
                  渠道提供商协议 (Provider Type)
                </label>
                <select
                  value={formType}
                  onChange={(e) => setFormType(e.target.value)}
                  className="input-field"
                  style={{ background: 'var(--panel-elevated)' }}
                >
                  <option value="openai">OpenAI (API Compatible)</option>
                  <option value="deepseek">DeepSeek (Official Platform)</option>
                  <option value="anthropic">Anthropic (Claude API)</option>
                  <option value="gemini">Google Gemini (Vertex / Studio)</option>
                  <option value="ollama">Ollama (Local Host)</option>
                </select>
              </div>

              {/* API Key */}
              <div>
                <label className="font-mono text-2xs tracking-[0.15em] uppercase block mb-1.5" style={{ color: 'var(--text-secondary)' }}>
                  凭证授权密钥 (API Token Key)
                </label>
                <input
                  type="password"
                  value={formApiKey}
                  onChange={(e) => setFormApiKey(e.target.value)}
                  placeholder={editingProvider ? "•••••••••••••••••••••••• (留空保持原样)" : "sk-........................"}
                  className="input-field"
                  required={!editingProvider}
                />
              </div>

              {/* Base URL */}
              <div>
                <label className="font-mono text-2xs tracking-[0.15em] uppercase block mb-1.5" style={{ color: 'var(--text-secondary)' }}>
                  接口端点地址 (Base URL, 选填)
                </label>
                <input
                  type="text"
                  value={formBaseUrl}
                  onChange={(e) => setFormBaseUrl(e.target.value)}
                  placeholder="https://api.deepseek.com/v1 (留空使用官方默认)"
                  className="input-field"
                />
              </div>

              {/* Models Double Column */}
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="font-mono text-2xs tracking-[0.15em] uppercase block mb-1.5" style={{ color: 'var(--text-secondary)' }}>
                    深度推理模型 (Deep Think)
                  </label>
                  <input
                    type="text"
                    value={formDeepThink}
                    onChange={(e) => setFormDeepThink(e.target.value)}
                    placeholder="deepseek-reasoner"
                    className="input-field"
                    required
                  />
                </div>
                <div>
                  <label className="font-mono text-2xs tracking-[0.15em] uppercase block mb-1.5" style={{ color: 'var(--text-secondary)' }}>
                    快速分析模型 (Quick Think)
                  </label>
                  <input
                    type="text"
                    value={formQuickThink}
                    onChange={(e) => setFormQuickThink(e.target.value)}
                    placeholder="deepseek-chat"
                    className="input-field"
                    required
                  />
                </div>
              </div>

              {/* Actions Footer */}
              <div className="flex items-center justify-end gap-3 pt-4" style={{ borderTop: '1px solid var(--border-dim)' }}>
                <button
                  type="button"
                  onClick={() => { setEditingProvider(null); setIsCreatingProvider(false); }}
                  className="btn-secondary"
                  style={{ padding: '8px 16px', letterSpacing: '0.1em' }}
                >
                  取消
                </button>
                <button
                  type="submit"
                  className="btn-primary"
                  style={{ padding: '8px 20px', letterSpacing: '0.1em' }}
                >
                  确认保存
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

    </div>
  );
}
