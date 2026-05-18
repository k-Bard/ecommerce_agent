"""电商选品助手 - 入口"""
import os, sys, time as _time
from datetime import datetime

# --- Robust .env loading ---
def _find_and_load_env():
    candidates = [
        os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"),
        os.path.join(os.getcwd(), ".env"),
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".env"),
    ]
    for env_path in candidates:
        if os.path.isfile(env_path):
            with open(env_path, encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith("#") and "=" in line:
                        k, v = line.split("=", 1)
                        os.environ[k.strip()] = v.strip()
            return True
    return False

_find_and_load_env()

import streamlit as st
from graph.orchestrator import recognize_intent, classify_user_type, detect_category
from graph.graph_builder import apply_feedback_loop
from agents.discovery_agent import run_discovery, select_category
from agents.market_agent import run_market_agent
from agents.competitor_agent import run_competitor_agent
from agents.evaluation_agent import run_evaluation_agent
from agents.followup_agent import handle_followup, get_cache_hit_rate, store_followup_cache
from agents.synthesis_agent import synthesize_report
from ui.report_renderer import render_discovery_cards, render_layered_report
from memory.episodic import EpisodicMemory
from memory.semantic import SemanticMemory

HAS_TAVILY = bool(os.getenv("TAVILY_API_KEY"))
HAS_LLM = bool(os.getenv("DEEPSEEK_API_KEY"))
DEMO_MODE = not HAS_TAVILY

st.set_page_config(page_title="电商选品助手", page_icon=":shopping_trolley:", layout="wide")

# ============================================================
# Custom CSS — Light, airy e-commerce aesthetic
# ============================================================
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Noto+Sans+SC:wght@300;400;500;600;700&display=swap');
    * { font-family: 'Noto Sans SC', -apple-system, sans-serif; }

    /* Warm paper base with soft radial glows */
    .stApp {
        background-color: #fdfaf5;
        background-image:
            radial-gradient(ellipse at 20% 15%, rgba(255,178,127,0.08) 0%, transparent 55%),
            radial-gradient(ellipse at 80% 80%, rgba(255,150,110,0.06) 0%, transparent 55%),
            radial-gradient(ellipse at 50% 50%, rgba(180,195,215,0.05) 0%, transparent 70%);
    }
    .main .block-container { padding-top: 1.5rem !important; padding-bottom: 0.5rem !important; }

    /* Sidebar — warm cream */
    [data-testid="stSidebar"] {
        background: #fffaf4; border-right: 1px solid #f2e8d8;
    }
    [data-testid="stSidebar"] h2 { color: #e07a4a !important; font-weight: 700 !important; }
    [data-testid="stSidebar"] h3 { color: #5c4a36 !important; }
    [data-testid="stSidebar"] button {
        border-radius: 10px !important; border: 1.5px solid #f2e8d8 !important;
        background: #fffcf8 !important; color: #5c4a36 !important;
        transition: all 0.2s ease !important;
    }
    [data-testid="stSidebar"] button:hover {
        background: #fff3e7 !important; border-color: #e07a4a !important; color: #e07a4a !important;
    }
    [data-testid="stSidebar"] .stSelectbox > div > div {
        background: #fffcf8 !important; border: 1px solid #f2e8d8 !important; border-radius: 10px !important;
    }

    /* Chat messages */
    .stChatMessage { background: transparent !important; box-shadow: none !important; padding: 0.4rem 0 !important; }
    .stChatMessage p { font-size: 0.93rem; line-height: 1.7; }

    [data-testid="stChatMessage--user"] {
        background: linear-gradient(135deg, #e07a4a, #ef8d62) !important;
        border-radius: 14px 14px 4px 14px !important;
        padding: 0.6rem 1.1rem !important; box-shadow: 0 2px 8px rgba(224,122,74,0.15) !important;
    }
    [data-testid="stChatMessage--user"] * { color: #ffffff !important; }

    [data-testid="stChatMessage--assistant"] {
        background: #ffffff !important; border-radius: 14px 14px 14px 4px !important;
        padding: 0.8rem 1.3rem !important;
        border: 1px solid #f2e8d8 !important; box-shadow: 0 1px 3px rgba(0,0,0,0.03) !important;
    }

    /* Buttons */
    .stButton > button {
        border-radius: 10px !important; font-weight: 500 !important; font-size: 0.88rem !important;
        transition: all 0.2s ease !important; border: none !important;
    }
    .stButton > button:hover { transform: translateY(-1px); box-shadow: 0 3px 14px rgba(0,0,0,0.08) !important; }

    /* Primary buttons (example prompts on welcome page) */
    .stButton > button[kind="primary"] { background: #e07a4a !important; color: #fff !important; }
    .stButton > button[kind="secondary"] { background: #fffcf8 !important; color: #5c4a36 !important; border: 1.5px solid #f2e8d8 !important; }

    /* Expander */
    [data-testid="stExpander"] {
        border: 1px solid #f2e8d8 !important; border-radius: 14px !important; background: #fffcf8 !important;
    }

    /* Metric */
    .stMetric label { color: #a09080 !important; font-size: 0.75rem !important; letter-spacing: 0.04em !important; }
    .stMetric [data-testid="stMetricValue"] { color: #4a3828 !important; font-weight: 700 !important; }

    /* Progress bar */
    .stProgress > div > div { background: linear-gradient(90deg, #e07a4a, #ef8d62) !important; }

    /* Dividers */
    hr { border-color: #f2e8d8 !important; }

    /* Chat input — compact inline layout */
    [data-testid="stChatInput"] {
        padding: 0.25rem 0 0.5rem 0 !important; margin: 0 !important;
    }
    /* Inner border container — reduce padding */
    [data-testid="stChatInput"] [class*="e1vtqrcf1"] {
        padding: 0.4rem 0.8rem !important;
    }
    /* Textarea styling */
    [data-testid="stChatInputTextArea"] {
        border: 2px solid #f2e8d8 !important; border-radius: 14px !important;
        background: #fffcf8 !important; min-height: 44px !important; max-height: 44px !important;
        padding: 0.55rem 0.9rem !important; font-size: 0.93rem !important;
        resize: none !important;
    }
    [data-testid="stChatInputTextArea"]:focus {
        border-color: #e07a4a !important; box-shadow: 0 0 0 3px rgba(224,122,74,0.1) !important;
    }
    /* Send button */
    [data-testid="stChatInputSubmitButton"] {
        border-radius: 14px !important; padding: 0.5rem 1rem !important;
        min-height: 44px !important; min-width: 44px !important;
        background: #e07a4a !important; color: #fff !important; border: none !important;
    }
    [data-testid="stChatInputSubmitButton"]:hover {
        background: #d06a3a !important;
    }
    /* Remove extra whitespace from hidden elements */
    [data-testid="stChatInput"] [class*="e1vtqrcf10"] { display: none !important; }
</style>
""", unsafe_allow_html=True)


# ============================================================
# Session Management
# ============================================================
def _new_session_id():
    return f"session_{int(_time.time() * 1000)}"

def _init_session_state():
    st.session_state.messages = []
    st.session_state.last_analysis = None
    st.session_state.cache_counter = {"hits": 0, "misses": 0}
    st.session_state.episodic = EpisodicMemory()
    st.session_state.semantic = SemanticMemory()

def _session_display_name(sid, data):
    name = data.get("name")
    if name:
        return name
    try:
        ts = int(sid.replace("session_", "")) / 1000
        return datetime.fromtimestamp(ts).strftime("%m-%d %H:%M")
    except Exception:
        return sid

def _save_current_session():
    sid = st.session_state.get("current_session_id")
    if not sid:
        return
    sessions = st.session_state.get("sessions", {})
    msgs = st.session_state.get("messages", [])
    name = None
    for m in msgs:
        if m.get("role") == "user":
            raw = m.get("content", "").strip()
            if raw:
                name = raw[:25] + ("..." if len(raw) > 25 else "")
            break
    sessions[sid] = {
        "name": name, "messages": msgs,
        "last_analysis": st.session_state.get("last_analysis"),
        "cache_counter": st.session_state.get("cache_counter", {}),
        "created_at": sid.replace("session_", ""),
        "episodic_summary": st.session_state.get("episodic", EpisodicMemory()).summary,
        "episodic_count": st.session_state.get("episodic", EpisodicMemory()).compress_count,
    }
    st.session_state.sessions = sessions

def _load_session(sid):
    sessions = st.session_state.get("sessions", {})
    data = sessions.get(sid, {})
    st.session_state.messages = data.get("messages", [])
    st.session_state.last_analysis = data.get("last_analysis")
    st.session_state.cache_counter = data.get("cache_counter", {"hits": 0, "misses": 0})
    ep = EpisodicMemory()
    ep.summary = data.get("episodic_summary", "")
    ep.compress_count = data.get("episodic_count", 0)
    st.session_state.episodic = ep
    st.session_state.semantic = SemanticMemory()

if "current_session_id" not in st.session_state:
    st.session_state.current_session_id = _new_session_id()
    st.session_state.sessions = {}
    _init_session_state()


# ============================================================
# Sidebar
# ============================================================
with st.sidebar:
    # Logo
    st.markdown("""
    <div style="display:flex;align-items:center;gap:10px;margin-bottom:0.5rem;">
      <div style="width:38px;height:38px;background:linear-gradient(135deg,#e07a4a,#f5a87a);
                  border-radius:12px;display:flex;align-items:center;justify-content:center;
                  box-shadow:0 4px 12px rgba(224,122,74,0.25);">
        <span style="font-size:1.2rem;">&#x1F6CD;</span>
      </div>
      <div>
        <p style="font-weight:700;font-size:1.05rem;margin:0;color:#4a3828;">选品助手</p>
        <p style="font-size:0.7rem;color:#a09080;margin:0;">Multi-Agent Research</p>
      </div>
    </div>
    """, unsafe_allow_html=True)

    if DEMO_MODE:
        st.warning("Demo模式 · 配置 API Key 启用真实数据")
    else:
        badge = "LIVE" if HAS_LLM else "LIVE (搜索)"
        st.success(f"{badge} · 真实数据模式")

    st.divider()
    st.markdown("##### 会话管理")

    if st.button("+ 新建会话", use_container_width=True):
        _save_current_session()
        new_sid = _new_session_id()
        st.session_state.current_session_id = new_sid
        _init_session_state()
        st.session_state.sessions[new_sid] = {
            "name": None, "messages": [],
            "last_analysis": None, "cache_counter": {"hits": 0, "misses": 0},
            "created_at": new_sid.replace("session_", ""),
        }
        st.rerun()

    sessions = st.session_state.get("sessions", {})
    session_ids = list(sessions.keys())
    if session_ids:
        session_ids.sort(key=lambda sid: sessions[sid].get("created_at", ""), reverse=True)

        current = st.session_state.get("current_session_id", "")
        current_idx = session_ids.index(current) if current in session_ids else 0

        selected = st.selectbox(
            "历史会话",
            session_ids,
            index=current_idx,
            format_func=lambda sid: _session_display_name(sid, sessions.get(sid, {})),
        )

        if selected and selected != current:
            _save_current_session()
            st.session_state.current_session_id = selected
            _load_session(selected)
            st.rerun()

        col1, col2 = st.columns(2)
        with col1:
            if st.button("删除", use_container_width=True):
                sid = st.session_state.get("current_session_id", "")
                if sid in sessions and len(sessions) > 1:
                    del sessions[sid]; st.session_state.sessions = sessions
                    new_current = max(sessions.keys(), key=lambda k: sessions[k].get("created_at", ""))
                    st.session_state.current_session_id = new_current
                    _load_session(new_current)
                elif sid in sessions:
                    del sessions[sid]; st.session_state.sessions = {}
                    st.session_state.current_session_id = _new_session_id()
                    _init_session_state()
                st.rerun()
        with col2:
            st.caption(f"{len(sessions)} 个会话")

    st.divider()
    if st.button("清空当前对话", use_container_width=True):
        _init_session_state()
        st.rerun()


# ============================================================
# Resolve input
# ============================================================
pending = st.session_state.pop("pending_analysis", None)
raw_input = st.chat_input("试试: 推荐热门品类 / 分析蓝牙耳机能不能做")
user_input = pending or raw_input

if user_input:
    intent = recognize_intent(user_input)
    user_type = classify_user_type(user_input)
    has_report = st.session_state.get("last_analysis") is not None
    is_new_category = bool(detect_category(user_input))
    is_new_query = (
        intent["intent_mode"] == "discovery" or
        (intent["intent_mode"] == "analysis" and (
            is_new_category or
            any(phrase in user_input for phrase in ["分析", "看看", "研究", "调研", "做吗", "能做"])
        ))
    )

    # FLOW 1: Follow-up
    if has_report and not is_new_query:
        with st.spinner("分析中..."):
            result = handle_followup(user_input, st.session_state.last_analysis, st.session_state.cache_counter)
        if result["method"] == "cache_hit":
            response = result["answer"]
        else:
            response = f"追问已路由至 {result['source']}\n\n{result['answer']}"
            store_followup_cache(st.session_state.last_analysis, user_input, response)
        st.session_state.messages += [
            {"role": "user", "content": user_input, "type": "text"},
            {"role": "assistant", "content": response, "type": "followup"},
        ]

    # FLOW 2: Discovery
    elif intent["intent_mode"] == "discovery":
        with st.spinner("正在分析热门品类趋势..."):
            cards_data = run_discovery(user_type)
        summary = f"**发现模式** · 用户类型: {user_type}\n\n已生成 {len(cards_data['cards'])} 个热门品类推荐："
        st.session_state.messages += [
            {"role": "user", "content": user_input, "type": "text"},
            {"role": "assistant", "content": summary, "type": "discovery",
             "data": {"cards": cards_data["cards"], "user_type": user_type}},
        ]

    # FLOW 3: Analysis
    elif intent["intent_mode"] == "analysis":
        category = intent.get("target_category") or user_input

        # Semantic memory: search similar categories for historical context
        sem = st.session_state.get("semantic", SemanticMemory())
        similar = sem.search(category, k=2)
        if similar:
            ref_names = ", ".join(r.get("category", "?") for r in similar)
            st.info(f"已检索到相似品类历史分析: {ref_names}")

        with st.spinner(f"分析中 1/3 · 正在调研 {category} 市场数据..."):
            if not DEMO_MODE:
                market_result = run_market_agent(category)
            else:
                from tools.demo_data import get_demo_market, DEMO_MARKET_DATA
                market_result = get_demo_market(category)
                if category not in DEMO_MARKET_DATA:
                    market_result["market_data"]["category"] = category
                    market_result["market_data"]["market_size_estimate"] = f"{category}市场规模数据（Demo模式）"

        with st.spinner(f"分析中 2/3 · 正在调研 {category} 竞争格局..."):
            if not DEMO_MODE:
                competitor_result = run_competitor_agent(category)
            else:
                from tools.demo_data import get_demo_competitor, DEMO_COMPETITOR_DATA
                competitor_result = get_demo_competitor(category)
                if category not in DEMO_COMPETITOR_DATA:
                    competitor_result["competitor_data"]["category"] = category

        with st.spinner(f"分析中 3/3 · 正在生成 {category} 综合评估..."):
            eval_result = run_evaluation_agent(
                category=category,
                market_data=market_result.get("market_data", {}),
                competitor_data=competitor_result.get("competitor_data", {}),
                user_type=user_type,
            )

        state = {"competitor_data": competitor_result.get("competitor_data", {}), "evaluation_result": eval_result}
        state = apply_feedback_loop(state)
        eval_result = state.get("evaluation_result", eval_result)

        with st.spinner("正在生成报告摘要..."):
            synthesis = synthesize_report(
                category=category,
                market_data=market_result.get("market_data", {}),
                competitor_data=competitor_result.get("competitor_data", {}),
                recommend_score=eval_result.get("recommend_score", 3),
                risk_level=eval_result.get("risk_level", "中"),
                user_type=user_type,
            )

        report = {
            **eval_result,
            "market_data": market_result.get("market_data", {}),
            "competitor_data": competitor_result.get("competitor_data", {}),
            "category": category, "synthesis": synthesis, "followups": {},
        }
        st.session_state.last_analysis = report

        # Semantic memory: save key findings for cross-session retrieval
        sem = st.session_state.get("semantic", SemanticMemory())
        mkt = market_result.get("market_data", {})
        comp = competitor_result.get("competitor_data", {})
        sem.add(
            category=category,
            key_findings=eval_result.get("key_findings", []),
            recommend_score=eval_result.get("recommend_score", 0),
            risk_level=eval_result.get("risk_level", ""),
            market_trend=mkt.get("growth_trend", ""),
            cr5=comp.get("cr5_estimate"),
        )

        summary = f"**分析完成** · {category} · {user_type}"
        st.session_state.messages += [
            {"role": "user", "content": user_input, "type": "text"},
            {"role": "assistant", "content": summary, "type": "analysis", "data": report},
        ]

    # FLOW 4: Unknown
    else:
        response = "不确定你的意图。试试:\n- 「推荐几个热门品类」→ 发现模式\n- 「分析蓝牙耳机」→ 深度分析模式"
        st.session_state.messages += [
            {"role": "user", "content": user_input, "type": "text"},
            {"role": "assistant", "content": response, "type": "text"},
        ]

    # Episodic memory: compress old messages when token threshold exceeded
    ep = st.session_state.get("episodic", EpisodicMemory())
    if ep.should_compress(st.session_state.messages):
        ep.compress(st.session_state.messages)
        st.session_state.episodic = ep

    _save_current_session()


# ============================================================
# Welcome Screen (no messages yet)
# ============================================================
if not st.session_state.messages:

    # Decorative top spacing
    st.markdown("<div style='height:1rem;'></div>", unsafe_allow_html=True)

    # Hero
    col_hero, col_logo = st.columns([2.2, 1])
    with col_hero:
        st.markdown("""
        <div style="padding:2rem 0 0.5rem 0;">
          <p style="font-size:0.8rem;letter-spacing:0.14em;color:#e07a4a;font-weight:600;
                    margin:0 0 0.5rem 0;text-transform:uppercase;">
            Product Selection Intelligence
          </p>
          <h1 style="font-size:2.6rem;font-weight:800;color:#3a2a1a;margin:0;line-height:1.2;">
            找到你的<br><span style="color:#e07a4a;">下一个爆款</span>
          </h1>
          <p style="font-size:1.05rem;color:#8a7a6a;margin:1rem 0 0 0;line-height:1.6;max-width:460px;">
            5 个 AI Agent 协同工作，实时搜索全网电商数据，<br>几分钟内完成深度选品调研。
          </p>
        </div>
        """, unsafe_allow_html=True)

    with col_logo:
        st.markdown("""
        <div style="text-align:center;padding:2rem 0 0.5rem 0;">
          <div style="width:130px;height:130px;margin:0 auto;
                      background:linear-gradient(145deg,#fff8f2,#ffefe2);
                      border-radius:36px;display:flex;align-items:center;justify-content:center;
                      box-shadow:0 20px 60px rgba(224,122,74,0.12), inset 0 1px 0 rgba(255,255,255,0.8);
                      border:2px solid #f8e4d4;">
            <span style="font-size:3.8rem;">&#x1F6CD;</span>
          </div>
          <p style="margin-top:0.6rem;font-size:0.75rem;color:#c0b0a0;">Smart Selection</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<div style='height:1.5rem;'></div>", unsafe_allow_html=True)

    # Feature cards
    c1, c2, c3 = st.columns(3)
    cards_data = [
        ("&#x1F50E;", "品类发现", "不知道卖什么", "输入\"推荐热门品类\"，系统实时搜索当前高潜力品类，生成推荐卡片。"),
        ("&#x1F4CA;", "深度调研", "已有目标品类", "输入\"分析蓝牙耳机\"，获得市场规模、竞争格局、价格区间、选品建议和风险提示。"),
        ("&#x1F4AC;", "追问深挖", "想了解更多", "分析完成后继续追问，如\"利润怎么样\"、\"竞争激烈吗\"，Agent 智能路由响应。"),
    ]
    for col, (icon, title, subtitle, desc) in zip([c1, c2, c3], cards_data):
        with col:
            st.markdown(f"""
            <div style="background:#ffffff;border-radius:20px;padding:1.5rem;
                        border:1px solid #f2e8d8;box-shadow:0 2px 12px rgba(0,0,0,0.03);">
              <div style="width:44px;height:44px;background:#fff8f2;border-radius:14px;
                          display:flex;align-items:center;justify-content:center;margin-bottom:0.75rem;">
                <span style="font-size:1.3rem;">{icon}</span>
              </div>
              <p style="font-weight:700;color:#3a2a1a;margin:0 0 0.15rem 0;font-size:1rem;">{title}</p>
              <p style="color:#b0a090;font-size:0.75rem;margin:0 0 0.5rem 0;">{subtitle}</p>
              <p style="color:#6a5a4a;font-size:0.82rem;line-height:1.6;margin:0;">{desc}</p>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<div style='height:2rem;'></div>", unsafe_allow_html=True)

    # Agent pipeline
    st.markdown("""
    <p style="text-align:center;font-size:0.75rem;letter-spacing:0.1em;
              color:#b0a090;text-transform:uppercase;margin:0 0 0.75rem 0;">
        Agent 协同工作流
    </p>
    """, unsafe_allow_html=True)
    agents = [
        ("&#x1F9E0;", "意图识别"), ("&#x2192;", ""),
        ("&#x1F310;", "市场分析"), ("&#x2192;", ""),
        ("&#x2694;", "竞争分析"), ("&#x2192;", ""),
        ("&#x1F4DD;", "选品评估"), ("&#x2192;", ""),
        ("&#x2728;", "报告合成"),
    ]
    agent_cols = st.columns(len(agents))
    for col, (icon, label) in zip(agent_cols, agents):
        with col:
            if label:
                st.markdown(f"""
                <div style="text-align:center;padding:0.4rem 0;">
                  <div style="width:44px;height:44px;margin:0 auto;background:#fffcf8;
                              border-radius:14px;display:flex;align-items:center;justify-content:center;
                              border:1px solid #f2e8d8;">
                    <span style="font-size:1.1rem;">{icon}</span>
                  </div>
                  <p style="font-weight:600;margin:0.35rem 0 0 0;font-size:0.7rem;color:#5c4a36;">{label}</p>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div style="text-align:center;padding:1rem 0 0.4rem 0;">
                  <span style="color:#d8ccc0;font-size:0.7rem;">{icon}</span>
                </div>
                """, unsafe_allow_html=True)

    st.markdown("<div style='height:2rem;'></div>", unsafe_allow_html=True)

    # Quick start prompts
    st.markdown("""
    <p style="text-align:center;font-size:0.75rem;letter-spacing:0.1em;
              color:#b0a090;text-transform:uppercase;margin:0 0 1rem 0;">
        快速开始
    </p>
    """, unsafe_allow_html=True)
    examples = [
        ("推荐热门品类", "发现高潜力品类"),
        ("分析蓝牙耳机", "深度调研"),
        ("分析智能手表", "竞争格局"),
        ("分析宠物玩具", "新兴市场"),
        ("分析充电宝", "利润评估"),
    ]
    cols = st.columns(len(examples))
    for i, (col, (label, hint)) in enumerate(zip(cols, examples)):
        with col:
            st.caption(hint)
            if st.button(label, key=f"ex_{i}", use_container_width=True, type="primary" if i == 0 else "secondary"):
                st.session_state.pending_analysis = label
                st.rerun()

else:
    # ============================================================
    # Chat History
    # ============================================================
    for i, msg in enumerate(st.session_state.messages):
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

            msg_type = msg.get("type", "text")
            msg_data = msg.get("data")

            if msg_type == "discovery" and msg_data:
                selected = render_discovery_cards(msg_data["cards"])
                if selected is not None:
                    category = select_category(selected, msg_data["cards"])
                    st.session_state.messages.append({
                        "role": "user", "content": f"我想详细分析 {category}", "type": "text",
                    })
                    st.session_state.pending_analysis = f"分析{category}"
                    _save_current_session()
                    st.rerun()

            if msg_type == "analysis" and msg_data:
                render_layered_report(msg_data, classify_user_type(
                    st.session_state.messages[0]["content"] if st.session_state.messages else ""
                ))
