import { FormEvent, RefObject, useEffect, useRef, useState } from "react";
import {
  askQuestion,
  ChatEntrySource,
  createInterpretationMap,
  InterpretationMapItem,
  InterpretationMapResponse,
  MainReadingResponse,
  SavedChartResponse
} from "./api";
import { PUBLIC_VERSION } from "./version";

const planetSymbolPattern = /[♃♄⛢⊕☊☉☽☿♀♂♆♇]/g;
const bannedMetaPhrases = [
  "chart facts",
  "chart_facts",
  "reading context",
  "Professional information must",
  "The professional basis must",
  "return to the chart facts",
  "to make it easier later",
  "Knowledge atoms",
  "gate and line interpretation",
  "product value",
  "Did the system make anything up",
  "Current interpretation map",
  "Current chart facts",
  "Citable interpretation context",
  "History for this turn",
  "Current task",
  "Chart facts for this session",
  "Item the user is currently expanding",
  "Outside the allowlist",
  "prompt",
  "fallback",
  "validator"
];
const internalInstructionPattern = /^(?:(?:系统提示|系统要求|输出要求|格式要求|回答要求|任务要求|规则|约束)[：:]|(?:请|必须|禁止|输出).{0,24}(?:JSON|Markdown|字数|字以内|系统提示|提示词|Chart facts|Internal fields|上下文|不得编造|仅使用))/i;
const englishRunPattern = /^\s*(?:[A-Za-z]{2,}[\s,;/|·—-]+){3,}[A-Za-z]{2,}\s*$/;

export function guardText(text: string): string {
  const cleaned = (text ?? "")
    .replace(planetSymbolPattern, "")
    .replace(/荐骨权威/g, "Sacral Authority (Sacral decision-making)")
    .replace(/情绪权威/g, "Emotional Authority (decide after gaining emotional clarity)")
    .replace(/脾权威/g, "Splenic Authority (intuition in the moment)")
    .replace(/意志力权威/g, "Ego Authority (will and commitment)")
    .replace(/自我投射权威/g, "Self-Projected Authority (hear your own voice)")
    .replace(/环境权威/g, "Environmental Authority (environment and conversation)")
    .replace(/月亮权威/g, "Lunar Authority (lunar cycle)")
    .replace(/Strategy[：:]/g, "Way of taking action:")
    .replace(/盘面机制[：:]\s*/g, "")
    .replace(/[；;]\s*现实场景[：:]\s*/g, "。")
    .replace(/^现实场景[：:]\s*/gm, "");
  return cleaned
    .split("\n")
    .filter((line) => {
      const compact = line.trim();
      const lower = compact.toLowerCase();
      return compact.length > 0
        && !bannedMetaPhrases.some((phrase) => lower.includes(phrase))
        && !internalInstructionPattern.test(compact)
        && !englishRunPattern.test(compact);
    })
    .join("\n")
    .trim();
}

export function splitParagraphs(text: string): string[] {
  return guardText(text)
    .split(/\n{2,}|\n/)
    .map((paragraph) => paragraph.trim())
    .filter(Boolean);
}

function simplifyMainParagraph(text: string): string {
  return (text.match(/[^。！？!?]+[。！？!?]?/g) ?? [text])
    .map((sentence) => sentence.trim())
    .filter((sentence) => !/(已定义.{0,8}Center|开放.{0,8}Center|闸门)/.test(sentence))
    .join("")
    .trim();
}

function useExactAuthorityName(text: string, chart: SavedChartResponse): string {
  const labelByCode: Record<string, string> = {
    sacral: "Sacral Authority",
    "solar-plexus": "Emotional Authority",
    emotional: "Emotional Authority",
    splenic: "Splenic Authority",
    ego: "Ego Authority",
    "ego-manifested": "Ego Authority",
    "ego-projected": "Ego Authority",
    "self-projected": "Self-Projected Authority",
    mental: "Environmental Authority",
    "outer-authority": "Environmental Authority",
    lunar: "Lunar Authority"
  };
  const source = labelByCode[chart.chart.summary.authority.code];
  const exact = chart.display_summary.authority_professional;
  const normalized = source ? text.replaceAll(source, exact) : text;
  return normalized
    .replaceAll("Your Authority", exact)
    .replaceAll("Inner Authority", exact)
    .replace(/[ \t]{2,}/g, " ")
    .trim();
}

export function buildLocalMainReading(chart: SavedChartResponse): MainReadingResponse {
  const summary = chart.display_summary;
  return {
    l1: `You are ${summary.type}. First enter into things according to “${summary.strategy}”, then use ${summary.authority_professional} to confirm whether to continue.`,
    l2: [
      `You are ${summary.type}, and your Profile is ${summary.profile}. What is really worth observing is not the labels themselves, but which things give you more strength as you do them and which things make you feel increasingly at odds with yourself.`,
      `When an opportunity arises, first enter the situation according to “${summary.strategy}”, then use ${summary.authority_professional}  to confirm whether to continue. Entering into an opportunity and making a decision are two different things.`,
      `Your life theme is “${summary.incarnation_cross}”. It does not prescribe a career; it is a central thread that recurs throughout your experiences, relationships, and long-term contributions.`
    ].join("\n\n"),
    signature: guardText(summary.signature),
    not_self: guardText(summary.not_self_theme),
    detail_sections: [],
    explore: defaultReports(),
    generation_mode: "fallback"
  };
}

type ChatLine = { role: "user" | "assistant"; content: string };
type ChatContext = {
  mapType?: string;
  itemKey?: string;
  title: string;
  suggestedQuestion?: string;
};

type ReadingFlowProps = {
  chart: SavedChartResponse;
  reading: MainReadingResponse;
  onReset: () => void;
};

export function ReadingFlow({ chart, reading, onReset }: ReadingFlowProps) {
  const [reportKey, setReportKey] = useState<string | null>(null);
  const [report, setReport] = useState<InterpretationMapResponse | null>(null);
  const [reportLoading, setReportLoading] = useState(false);
  const [reportError, setReportError] = useState<string | null>(null);
  const [chatOpen, setChatOpen] = useState(false);
  const [chatContext, setChatContext] = useState<ChatContext | null>(null);
  const [question, setQuestion] = useState("");
  const [chatSessionId, setChatSessionId] = useState<string | undefined>();
  const [chatLines, setChatLines] = useState<ChatLine[]>([]);
  const [chatBusy, setChatBusy] = useState(false);
  const [chatError, setChatError] = useState<string | null>(null);
  const [aiConsent, setAiConsent] = useState(false);
  const chatEndRef = useRef<HTMLDivElement | null>(null);
  const reportCache = useRef<Record<string, InterpretationMapResponse>>({});
  const reportRequestId = useRef(0);
  const returnScroll = useRef(0);

  const reportEntries = normalizeReports(reading.explore);
  const mainParagraphs = splitParagraphs(useExactAuthorityName(reading.l2, chart))
    .map(simplifyMainParagraph)
    .filter(Boolean)
    .slice(0, 3);

  useEffect(() => {
    if (chatLines.length > 0) chatEndRef.current?.scrollIntoView({ behavior: "smooth", block: "end" });
  }, [chatLines]);

  useEffect(() => {
    let cancelled = false;
    const timer = window.setTimeout(() => {
      reportEntries.forEach((entry) => {
        if (reportCache.current[entry.key]) return;
        void createInterpretationMap(chart.chart_id, entry.key)
          .then((payload) => {
            if (!cancelled) reportCache.current[entry.key] = payload;
          })
          .catch(() => undefined);
      });
    }, 500);
    return () => {
      cancelled = true;
      window.clearTimeout(timer);
    };
  }, [chart.chart_id]);

  async function openReport(key: string) {
    const requestId = ++reportRequestId.current;
    setReportKey(key);
    setReportError(null);
    window.scrollTo({ top: 0, behavior: "smooth" });
    const cached = reportCache.current[key];
    if (cached) {
      setReport(cached);
      setReportLoading(false);
      return;
    }
    setReport(null);
    setReportLoading(true);
    try {
      const payload = await createInterpretationMap(chart.chart_id, key);
      reportCache.current[key] = payload;
      if (requestId === reportRequestId.current) setReport(payload);
    } catch (error) {
      if (requestId === reportRequestId.current) {
        setReportError(error instanceof Error ? error.message : "This report cannot be opened right now. Please try again later.");
      }
    } finally {
      if (requestId === reportRequestId.current) setReportLoading(false);
    }
  }

  function closeReport() {
    reportRequestId.current += 1;
    setReportKey(null);
    setReport(null);
    setReportLoading(false);
    setReportError(null);
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  function openConsultation(context?: ChatContext, nextQuestion?: string) {
    if (!chatOpen) returnScroll.current = window.scrollY;
    if (context) setChatContext(context);
    if (nextQuestion) setQuestion(nextQuestion);
    setChatOpen(true);
  }

  function closeConsultation() {
    setChatOpen(false);
    window.setTimeout(() => window.scrollTo({ top: returnScroll.current, behavior: "auto" }), 0);
  }

  function returnToChart() {
    setChatOpen(false);
    closeReport();
  }

  async function sendQuestion(
    text: string,
    itemKey?: string | null,
    source: ChatEntrySource = "chat_input",
    mapType?: string | null
  ) {
    const nextQuestion = text.trim();
    if (!nextQuestion || chatBusy) return;
    if (!aiConsent) {
      setQuestion(nextQuestion);
      openConsultation();
      return;
    }
    setQuestion("");
    setChatBusy(true);
    setChatError(null);
    setChatOpen(true);
    setChatLines((current) => [...current, { role: "user", content: nextQuestion }]);
    try {
      const response = await askQuestion(
        chart.chart_id,
        nextQuestion,
        chatSessionId,
        mapType === null ? reportKey ?? undefined : mapType ?? chatContext?.mapType ?? reportKey ?? undefined,
        itemKey === null ? undefined : itemKey ?? chatContext?.itemKey,
        source,
        aiConsent
      );
      setChatSessionId(response.session_id);
      setChatLines(response.session.messages);
    } catch (error) {
      setChatLines((current) => {
        const last = current.at(-1);
        return last?.role === "user" && last.content === nextQuestion ? current.slice(0, -1) : current;
      });
      setChatError(error instanceof Error ? error.message : "This message was not sent. Please try again.");
      setQuestion(nextQuestion);
    } finally {
      setChatBusy(false);
    }
  }

  function startFollowup(next: string, itemKey: string | undefined, title: string, mapType = reportKey ?? undefined) {
    const context = { mapType, itemKey, title, suggestedQuestion: next };
    openConsultation(context, next);
    if (aiConsent) void sendQuestion(next, itemKey, "followup_button", mapType);
  }

  async function handleAsk(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const nextQuestion = question;
    await sendQuestion(
      nextQuestion,
      chatContext?.itemKey,
      chatContext?.suggestedQuestion === nextQuestion ? "followup_button" : "chat_input",
      chatContext?.mapType
    );
  }

  return (
    <div className={chatOpen ? "reading-shell chat-open" : "reading-shell"}>
      <header className="reading-topbar">
        <button type="button" className="brand-button" onClick={returnToChart}>Human Design <span>{PUBLIC_VERSION}</span></button>
        <div className="topbar-actions">
          <button type="button" className="chat-nav-button" onClick={() => openConsultation()}>Talk to a consultant</button>
          <button type="button" className="text-button" onClick={onReset}>Recalculate chart</button>
        </div>
      </header>

      <div className={chatOpen ? "reading-workspace with-chat" : "reading-workspace"}>
        <div className="reading-content">
          {reportKey === null ? (
            <main className="reading-flow page-enter">
              <BodyGraph chart={chart} />
              <CoreFacts chart={chart} />
              <WholeChartSummary paragraphs={mainParagraphs} />
              <ChannelsSection chart={chart} onOpenReport={() => void openReport("channels")} />
              <ReportDirectory entries={reportEntries} onOpen={(key) => void openReport(key)} />
              <ConversationInvitation onOpen={() => openConsultation()} />
            </main>
          ) : (
            <main className="reading-flow report-view page-enter">
              <button type="button" className="back-button" onClick={closeReport}>Return to my Human Design chart</button>
              {reportLoading && <ReportLoading />}
              {reportError && <p className="error-text">{reportError}</p>}
              {report && (
                <ReportReader
                  report={report}
                  onFollowup={(next, itemKey, title) => startFollowup(next, itemKey, title)}
                />
              )}
            </main>
          )}
        </div>

        <Consultation
          open={chatOpen}
          context={chatContext}
          lines={chatLines}
          question={question}
          busy={chatBusy}
          error={chatError}
          aiConsent={aiConsent}
          endRef={chatEndRef}
          onQuestionChange={setQuestion}
          onConsentChange={setAiConsent}
          onSubmit={handleAsk}
          onClose={closeConsultation}
          onClearContext={() => setChatContext(null)}
          onPrompt={(next) => {
            const context = { title: next, suggestedQuestion: next };
            openConsultation(context, next);
            if (aiConsent) void sendQuestion(next, null, "chat_input", reportKey ?? null);
          }}
        />
      </div>
    </div>
  );
}

function BodyGraph({ chart }: { chart: SavedChartResponse }) {
  return (
    <section className="bodygraph-section" aria-labelledby="bodygraph-title">
      <header className="section-heading compact">
        <h1 id="bodygraph-title">{chart.user_name ? `${chart.user_name}’s Human Design chart` : "我’s Human Design chart"}</h1>
      </header>
      <div className="bodygraph-canvas" dangerouslySetInnerHTML={{ __html: chart.bodygraph_svg }} />
    </section>
  );
}

function CoreFacts({ chart }: { chart: SavedChartResponse }) {
  const summary = chart.display_summary;
  const facts = [
    { label: "Type", value: summary.type, explanation: typeExplanation(chart.chart.summary.type.code) },
    { label: "Way of taking action", value: summary.strategy, explanation: strategyExplanation(chart.chart.summary.strategy.code) },
    { label: "Authority", value: summary.authority_professional, explanation: authorityExplanation(chart.chart.summary.authority.code) },
    { label: "Profile", value: summary.profile, explanation: profileExplanation(chart.chart.summary.profile.code) },
    { label: "Definition", value: summary.definition, explanation: definitionExplanation(chart.chart.summary.definition.code) },
    {
      label: "Life theme",
      value: summary.incarnation_cross,
      explanation: "This is the name of your Incarnation Cross. It does not prescribe a career; it is a central thread of life that recurs in your choices, relationships, and long-term contributions."
    }
  ];

  return (
    <section className="facts-section" aria-labelledby="facts-title">
      <header className="section-heading"><h2 id="facts-title">Your basic information</h2></header>
      <dl className="facts-list">
        {facts.map((fact) => (
          <div key={fact.label} className="fact-row">
            <dt>{fact.label}</dt>
            <dd><strong>{guardText(fact.value)}</strong><p>{fact.explanation}</p></dd>
          </div>
        ))}
      </dl>
    </section>
  );
}

function WholeChartSummary({ paragraphs }: { paragraphs: string[] }) {
  if (paragraphs.length === 0) return null;
  return (
    <section className="summary-section" aria-labelledby="summary-title">
      <header className="section-heading"><h2 id="summary-title">Get to know these three things first</h2></header>
      <div className="summary-list">
        {paragraphs.map((paragraph, index) => (
          <article key={`${index}-${paragraph.slice(0, 16)}`}><span>{index + 1}</span><p>{paragraph}</p></article>
        ))}
      </div>
    </section>
  );
}

function ChannelsSection({ chart, onOpenReport }: { chart: SavedChartResponse; onOpenReport: () => void }) {
  const channels = chart.guidance.channel_notes;
  return (
    <section className="channels-section" aria-labelledby="channels-title">
      <header className="section-heading split-heading">
        <div><h2 id="channels-title">Your Channels</h2><p>Channels describe how two parts of your energy remain connected over time, forming an ability you can use repeatedly.</p></div>
        {channels.length > 0 && <b>{channels.length}  Channels</b>}
      </header>
      {channels.length > 0 ? (
        <div className="channel-list">
          {channels.map((channel, index) => (
            <details key={channel.code} className="channel-row" open={index === 0}>
              <summary><span>{channel.code}</span><strong>{guardText(channel.label)}</strong><small>{channel.centers.join(" → ")}</small></summary>
              <div>
                <p>{guardText(channel.expression)}</p>
                <p>{guardText(channel.body_flow)}</p>
                <p className="channel-practice"><span>Try observing</span>{guardText(channel.practice)}</p>
              </div>
            </details>
          ))}
          <button type="button" className="inline-report-link" onClick={onOpenReport}>Read the full Channel report <span aria-hidden="true">→</span></button>
        </div>
      ) : (
        <p className="empty-channel-copy">Your chart has no permanently connected complete Channels. Your abilities are more noticeably influenced by people and environments. Choosing the right setting matters more than forcing yourself to maintain the same kind of output all the time.</p>
      )}
    </section>
  );
}

function ReportDirectory({ entries, onOpen }: { entries: MainReadingResponse["explore"]; onOpen: (key: string) => void }) {
  return (
    <section className="report-directory" aria-labelledby="reports-title">
      <header className="section-heading"><h2 id="reports-title">Continue getting to know yourself</h2><p>Choose the topic that matters most to you right now.</p></header>
      <div className="report-links">
        {entries.map((entry) => (
          <button key={entry.key} type="button" onClick={() => onOpen(entry.key)}>
            <strong>{entry.title}</strong><small>{entry.hint}</small><span aria-hidden="true">→</span>
          </button>
        ))}
      </div>
    </section>
  );
}

function ConversationInvitation({ onOpen }: { onOpen: () => void }) {
  return (
    <section className="conversation-invitation" aria-labelledby="conversation-title">
      <div><h2 id="conversation-title">Is there something specific you want to talk about?</h2><p>Describe the work situation, relationship, or choice you are facing, and the consultation will explore it further using your entire chart.</p></div>
      <button type="button" onClick={onOpen}>Start chatting</button>
    </section>
  );
}

function ReportReader({ report, onFollowup }: { report: InterpretationMapResponse; onFollowup: (question: string, itemKey: string | undefined, title: string) => void }) {
  const sections = report.sections.filter((section) => section.items.length > 0);
  function jumpToSection(key: string) {
    document.getElementById(`report-${key}`)?.scrollIntoView({ behavior: "smooth", block: "start" });
  }
  return (
    <article className="report-reader">
      <header className="report-cover"><h1>{guardText(report.title)}</h1><p>{guardText(report.description)}</p></header>
      {guardText(report.overview) && (
        <section className="report-lead">{splitParagraphs(report.overview).map((paragraph) => <p key={paragraph}>{paragraph}</p>)}</section>
      )}
      {sections.length > 1 && (
        <nav className="report-toc" aria-label="Report contents">
          {sections.map((section) => <button key={section.key} type="button" onClick={() => jumpToSection(section.key)}>{guardText(section.title)}</button>)}
        </nav>
      )}
      <div className="report-body">
        {sections.map((section) => (
          <section key={section.key} id={`report-${section.key}`} className="report-section">
            <header><h2>{guardText(section.title)}</h2>{guardText(section.intro) && <p>{guardText(section.intro)}</p>}</header>
            {section.items.map((item) => (
              <ReportArticle key={item.key} item={item} onFollowup={(next) => onFollowup(next, item.key, guardText(item.title))} />
            ))}
          </section>
        ))}
      </div>
      {report.suggested_questions.length > 0 && (
        <section className="report-questions">
          <h2>What else would you like to explore?</h2>
          <div>{report.suggested_questions.slice(0, 3).map((item) => (
            <button key={item} type="button" onClick={() => onFollowup(item, undefined, guardText(report.title))}>{guardText(item)}<span aria-hidden="true">→</span></button>
          ))}</div>
        </section>
      )}
    </article>
  );
}

function ReportArticle({ item, onFollowup }: { item: InterpretationMapItem; onFollowup: (question: string) => void }) {
  const lead = guardText(item.user_language);
  if (!lead) return null;
  const lived = cleanLines([...item.embodied_expression, ...item.life_scenes]);
  const friction = cleanLines([...item.blind_spots, ...item.stuck_patterns]);
  const causes = cleanLines(item.stuck_causes);
  const practices = cleanLines(item.practices);
  const followup = item.followup_questions[0];
  return (
    <article className="report-article">
      <header><h3>{guardText(item.title)}</h3>{guardText(item.subtitle) && <p>{guardText(item.subtitle)}</p>}</header>
      <div className="report-prose">{splitParagraphs(lead).map((paragraph) => <p key={paragraph}>{paragraph}</p>)}</div>
      {item.diagnosis_depth !== "trace" && (
        <div className="insight-groups">
          <InsightGroup title="When things flow smoothly" lines={lived} />
          <InsightGroup title="Where you may get stuck" lines={friction} />
          <InsightGroup title="Why this happens" lines={causes} />
          <InsightGroup title="What you can do" lines={practices} />
        </div>
      )}
      {item.chart_basis.length > 0 && (
        <details className="evidence-disclosure"><summary>What this passage is based on</summary><ul>{item.chart_basis.map((line) => <li key={line}>{guardText(line)}</li>)}</ul></details>
      )}
      {followup && <button type="button" className="article-followup" onClick={() => onFollowup(followup)}>Continue discussing this point <span aria-hidden="true">→</span></button>}
    </article>
  );
}

function InsightGroup({ title, lines }: { title: string; lines: string[] }) {
  if (lines.length === 0) return null;
  return <section className="insight-group"><h4>{title}</h4>{lines.map((line, index) => <p key={`${index}-${line.slice(0, 12)}`}>{line}</p>)}</section>;
}

type ConsultationProps = {
  open: boolean;
  context: ChatContext | null;
  lines: ChatLine[];
  question: string;
  busy: boolean;
  error: string | null;
  aiConsent: boolean;
  endRef: RefObject<HTMLDivElement | null>;
  onQuestionChange: (value: string) => void;
  onConsentChange: (value: boolean) => void;
  onSubmit: (event: FormEvent<HTMLFormElement>) => void;
  onClose: () => void;
  onClearContext: () => void;
  onPrompt: (question: string) => void;
};

function Consultation({ open, context, lines, question, busy, error, aiConsent, endRef, onQuestionChange, onConsentChange, onSubmit, onClose, onClearContext, onPrompt }: ConsultationProps) {
  const prompts = ["In what situations do I tend to make the wrong decisions?", "How can I tell whether an opportunity is worth investing in?", "How can I develop my talents into dependable abilities?"];
  return (
    <aside className={open ? "consultation open" : "consultation"} aria-label="Human Design consultation" aria-hidden={!open}>
      <header className="consultation-header">
        <div><h2>Talk to a consultant</h2><p>Start with something that actually happened.</p></div>
        <button type="button" onClick={onClose}>Back</button>
      </header>
      {context && (
        <div className="conversation-context"><div><span>Chatting</span><strong>{context.title}</strong></div><button type="button" onClick={onClearContext} aria-label="Clear current topic">×</button></div>
      )}
      <div className="chat-history" aria-live="polite">
        {lines.length === 0 ? (
          <div className="chat-start">
            <p>You do not need to formulate your question completely. Start by describing a choice, relationship, or bodily sensation that has been recurring recently.</p>
            <div>{prompts.map((prompt) => <button key={prompt} type="button" onClick={() => onPrompt(prompt)}>{prompt}</button>)}</div>
          </div>
        ) : (
          lines.map((line, index) => (
            <article key={`${line.role}-${index}`} className={`chat-message ${line.role}`}><span>{line.role === "user" ? "You" : "Consultant"}</span><MarkdownView text={line.content} /></article>
          ))
        )}
        {busy && <p className="chat-thinking">Reviewing your question and chart…</p>}
        {error && <p className="error-text">{error}</p>}
        <div ref={endRef} />
      </div>
      <form className="consultation-form" onSubmit={onSubmit}>
        <textarea disabled={busy} rows={2} value={question} placeholder="Tell me what is happening…" onChange={(event) => onQuestionChange(event.target.value)} />
        {!aiConsent ? (
          <label className="ai-consent"><input type="checkbox" checked={aiConsent} onChange={(event) => onConsentChange(event.currentTarget.checked)} /><span>Use AI for an in-depth conversation. Only your question, current conversation, and de-identified chart will be sent, not your nickname or birth information.</span></label>
        ) : <p className="privacy-state">A de-identified chart was used. Your nickname and birth information are not sent.</p>}
        <button type="submit" disabled={busy || !question.trim() || !aiConsent}>{busy ? "Responding" : "Send"}</button>
      </form>
    </aside>
  );
}

function ReportLoading() {
  return <div className="report-loading" role="status"><span /><p>Opening report</p></div>;
}

export function MarkdownView({ text }: { text: string }) {
  const nodes = chatParagraphs(text);
  return (
    <div className="markdown">
      {nodes.slice(0, 40).map((line, index) => {
        const lastQuestion = index === nodes.length - 1 && /[？?]$/.test(line.text);
        return <p key={`${index}-${line.text.slice(0, 10)}`} className={[line.kind === "bullet" ? "bullet" : "", lastQuestion ? "dialogue-question" : ""].filter(Boolean).join(" ") || undefined}>{renderInlineMarkdown(line.text)}</p>;
      })}
    </div>
  );
}

function chatParagraphs(text: string): Array<{ text: string; kind?: "bullet" }> {
  const raw = guardText(text).split("\n").map(normalizeChatLine).filter((line) => line.text.length > 0);
  const paragraphs: Array<{ text: string; kind?: "bullet" }> = [];
  raw.forEach((line) => {
    if (line.kind || line.text.length <= 120) {
      paragraphs.push(line);
      return;
    }
    const sentences = line.text.match(/[^。！？!?]+[。！？!?]?/g)?.map((item) => item.trim()).filter(Boolean) ?? [line.text];
    for (let index = 0; index < sentences.length; index += 2) paragraphs.push({ text: sentences.slice(index, index + 2).join("") });
  });
  return paragraphs;
}

function normalizeChatLine(line: string): { text: string; kind?: "bullet" } {
  let clean = line.trim();
  let kind: "bullet" | undefined;
  if (!clean || /^```/.test(clean)) return { text: "" };
  clean = clean.replace(/^#{1,6}\s+/, "").replace(/^>\s+/, "");
  if (/^([-*•·]|[0-9]+[.)、])\s+/.test(clean)) {
    kind = "bullet";
    clean = clean.replace(/^([-*•·]|[0-9]+[.)、])\s+/, "");
  }
  return { text: clean.replace(/`([^`]+)`/g, "$1").replace(/```/g, "").trim(), kind };
}

function renderInlineMarkdown(text: string) {
  return text.split(/(\*\*[^*]+\*\*)/g).map((part, index) => part.startsWith("**") && part.endsWith("**") ? <strong key={index}>{part.slice(2, -2)}</strong> : <span key={index}>{part}</span>);
}

function cleanLines(lines: string[]): string[] {
  return Array.from(new Set(lines.map((line) => guardText(line).trim()).filter(Boolean)));
}

function defaultReports(): MainReadingResponse["explore"] {
  return [
    { key: "body", title: "Body", hint: "How to make decisions, use your energy, and recover from stress" },
    { key: "talent", title: "gifts", hint: "Which ability is most worth developing into your signature work" },
    { key: "wealth", title: "Wealth", hint: "How to create value, set prices, and maintain the boundaries of your commitments" },
    { key: "relationship", title: "relationships", hint: "How to get close to someone without losing yourself" },
    { key: "mission", title: "Life direction", hint: "How your central life theme translates into everyday choices" }
  ];
}

function normalizeReports(entries: MainReadingResponse["explore"]): MainReadingResponse["explore"] {
  const defaults = defaultReports();
  const available = new Set(entries.map((entry) => entry.key));
  return defaults.filter((entry) => available.size === 0 || available.has(entry.key));
}

function typeExplanation(code: string): string {
  return {
    manifestor: "Your role is to initiate and open up situations. Inform the people who will be affected before acting, and you will usually encounter much less resistance.",
    generator: "Your life force continues to unfold once you respond to the right people and things. You do not need to use your mind to manufacture every opportunity.",
    "pure-generator": "Your life force continues to unfold once you respond to the right people and things. You do not need to use your mind to manufacture every opportunity.",
    "manifesting-generator": "You respond first, then quickly try things out and make adjustments. Speed is an advantage, but do not skip bodily confirmation.",
    "pure-manifesting-generator": "You respond first, then quickly try things out and make adjustments. Speed is an advantage, but do not skip bodily confirmation.",
    projector: "You are skilled at seeing how people and systems operate. When you are genuinely recognized and invited, your insights are more likely to be received.",
    "energy-projector": "You are skilled at seeing how people and systems operate. When you are genuinely recognized and invited, your insights are more likely to be received.",
    "classic-projector": "You are skilled at seeing how people and systems operate. When you are genuinely recognized and invited, your insights are more likely to be received.",
    "mental-projector": "You hear your direction clearly through suitable environments and high-quality conversations. Forcing an answer out of your mind alone is not suited to you.",
    reflector: "You are highly sensitive to the state of your environment and groups. Major decisions require enough time for observation rather than being settled by the state of a single day."
  }[code] ?? "Type describes how you enter into things and exchange energy with the outside world.";
}

function strategyExplanation(code: string): string {
  return {
    respond: "This is not passive waiting. Let specific people, situations, or options appear in reality first, then observe whether your body wants to move toward them.",
    "to-respond": "This is not passive waiting. Let specific people, situations, or options appear in reality first, then observe whether your body wants to move toward them.",
    invitation: "For important relationships, collaborations, and positions, wait for genuine recognition and invitation first; not every invitation needs to be accepted.",
    "wait-invite": "For important relationships, collaborations, and positions, wait for genuine recognition and invitation first; not every invitation needs to be accepted.",
    "wait-for-the-invitation": "For important relationships, collaborations, and positions, wait for genuine recognition and invitation first; not every invitation needs to be accepted.",
    inform: "Once you decide to initiate, tell the people who will be affected what you intend to do. Informing is not asking for approval.",
    "respond-inform": "First confirm that your body has responded, then inform the people involved, and then act.",
    "lunar-cycle": "Give major decisions a full lunar cycle, allowing yourself on different days to participate in the judgment.",
    "wait-lunar-cycle": "Give major decisions a full observation cycle, allowing yourself on different days to participate in the judgment."
  }[code] ?? "Your way of taking action describes how to enter into something with a little less resistance.";
}

function authorityExplanation(code: string): string {
  return {
    sacral: "Confirm a choice through the body’s immediate sense of energy or lack of it, wanting to approach or withdraw, rather than persuading yourself through repeated analysis.",
    "solar-plexus": "Do not finalize major decisions at an emotional high or low. Wait for the emotional wave to pass through a cycle and see what remains clear.",
    emotional: "Do not finalize major decisions at an emotional high or low. Wait for the emotional wave to pass through a cycle and see what remains clear.",
    splenic: "Notice the quiet, brief intuitive signal in the first second. It usually will not remind you repeatedly.",
    ego: "First confirm whether you truly want it and are willing to commit, rather than trying to prove your worth.",
    "ego-manifested": "First confirm whether you truly want it and are willing to commit, rather than trying to prove your worth.",
    "ego-projected": "Express your wishes in relationships where you are correctly recognized, and hear what you actually want to commit to.",
    "self-projected": "Say the question aloud and listen for the direction in which your voice sounds most like your authentic self.",
    mental: "Go to a suitable environment and have several rounds of conversation with people you trust. Use the resonance of the environment and voices to hear yourself clearly.",
    "outer-authority": "Go to a suitable environment and have several rounds of conversation with people you trust. Use the resonance of the environment and voices to hear yourself clearly.",
    lunar: "Major choices require observation over a sufficiently long cycle. You do not need to match the pace of others demanding an immediate answer."
  }[code] ?? "Authority explains how you confirm whether an opportunity is truly right for you after entering into it.";
}

function profileExplanation(code: string): string {
  if (code === "2-4") return "Allow your talents to mature in solitude first, then let them be recognized through trusting relationships. Abilities that others repeatedly tell you come naturally to you are especially worth refining carefully.";
  return "Profile explains how your talents mature, how you connect with people, and the position from which others usually recognize you.";
}

function definitionExplanation(code: string): string {
  return {
    single: "With Single Definition, internal circuitry is connected into one whole. You can usually process and move forward independently, but also need to allow people with different rhythms time to catch up.",
    "simple-split": "With Split Definition, stable energy is divided into two parts. Certain people and environments can bring a sense of connection, but feeling connected does not mean you must depend on them.",
    split: "With Split Definition, stable energy is divided into two parts. Certain people and environments can bring a sense of connection, but feeling connected does not mean you must depend on them.",
    "wide-split": "With a wide Split Definition, the two parts of stable energy are farther apart. Relationships and environments noticeably influence the sense of connection; do not mistake feeling completed for destiny.",
    "triple-split": "With Triple Split Definition, different people and changing environments help internal information circulate. Staying confined to a single environment for a long time can easily leave you stuck.",
    "quadruple-split": "With Quadruple Split Definition, the internal structure needs varied environments to connect gradually. Give yourself more time and space; there is no need to rush integration.",
    no: "No Definition does not mean having no self; it means being extremely sensitive to the environment. Your choice of places and people profoundly influences your state."
  }[code] ?? "Definition explains how you process information and develop a sense of wholeness in solitude and relationships.";
}
