import { useEffect, useRef, useState } from 'react';
import type { FormEvent, ReactNode } from 'react';

const pages = ['Home', 'Dashboard', 'AI Creator', 'Play Quiz', 'Classrooms', 'Analytics', 'Pricing & Auth'] as const;
type Page = (typeof pages)[number];
const moods = ['Daydream', 'Neon Arcade', 'Paper Origami'] as const;
const stages = ['Read the notes', 'Find the key ideas', 'Shape the questions', 'Check the answers'] as const;

type Question = { prompt: string; choices: string[]; answer: number; explanation: string };
type Quiz = { title: string; questions: Question[] };
type Result = { title: string; score: number; total: number };

const sample: Quiz = {
  title: 'A little trip through space',
  questions: [
    { prompt: 'Which planet has the shortest day?', choices: ['Mars', 'Jupiter', 'Earth', 'Neptune'], answer: 1, explanation: 'Jupiter spins once in about 10 hours.' },
    { prompt: 'What causes the phases of the Moon?', choices: ['Earth’s shadow', 'Clouds', 'The Moon’s orbit around Earth', 'Changes in sunlight output'], answer: 2, explanation: 'As the Moon orbits Earth, we see different amounts of its sunlit half.' },
    { prompt: 'What gives Saturn its bright rings?', choices: ['Water ice and rock', 'Liquid oceans', 'Clouds of oxygen', 'A single solid disk'], answer: 0, explanation: 'The rings consist of countless pieces of ice and rock.' },
  ],
};

const rooms = [
  { name: 'Cosmic Club', subject: 'Astronomy', code: 'ORBIT', icon: '◉' },
  { name: 'Field Notes', subject: 'Biology', code: 'FERN', icon: '✿' },
  { name: 'Pattern Party', subject: 'Mathematics', code: 'PI', icon: '◇' },
];

const stars = [
  { x: 12, y: 71, xp: 10, name: 'First light' },
  { x: 33, y: 33, xp: 20, name: 'Moon walker' },
  { x: 55, y: 52, xp: 30, name: 'Star mapper' },
  { x: 74, y: 24, xp: 50, name: 'Orbit keeper' },
  { x: 89, y: 44, xp: 100, name: 'Galaxy guide' },
];

function Pet({ expression, className = '' }: { expression: 'happy' | 'thinking' | 'curious'; className?: string }) {
  return (
    <svg className={`bqa-pet ${className}`} viewBox="0 0 220 178" role="img" aria-label={`Pip the study pet, looking ${expression}`}>
      <path d="M110 58V31" stroke="var(--ink)" strokeWidth="3" strokeLinecap="round" />
      <path d="m110 9 5 11 11 5-11 5-5 11-5-11-11-5 11-5Z" fill="var(--sun)" stroke="var(--ink)" strokeWidth="2.5" />
      <path d="M53 112c-22-19-39-11-29 8 5 9 17 13 29 11m114-19c22-19 39-11 29 8-5 9-17 13-29 11" fill="var(--pet)" stroke="var(--ink)" strokeWidth="3" />
      <path d="M71 141c-12 15-2 23 10 20l21-10m47-10c12 15 2 23-10 20l-21-10" fill="var(--pet)" stroke="var(--ink)" strokeWidth="3" />
      <path d="M47 113c0-38 27-66 63-66s63 28 63 66c0 26-24 41-63 41s-63-15-63-41Z" fill="var(--pet)" stroke="var(--ink)" strokeWidth="3" />
      <path d="M67 107c0-19 16-33 43-33s43 14 43 33-17 32-43 32-43-13-43-32Z" fill="var(--screen)" />
      <ellipse cx="81" cy="115" rx="7" ry="3.5" fill="#ff92aa" />
      <ellipse cx="139" cy="115" rx="7" ry="3.5" fill="#ff92aa" />
      {expression === 'happy' ? <path d="M84 102q6-10 12 0m28 0q6-10 12 0" fill="none" stroke="var(--face)" strokeWidth="3" strokeLinecap="round" /> : <g fill="var(--face)"><ellipse cx="91" cy="101" rx="4" ry={expression === 'thinking' ? 3 : 6} /><ellipse cx="129" cy="101" rx="4" ry="6" /></g>}
      {expression === 'thinking' ? <circle cx="110" cy="117" r="3" fill="var(--face)" /> : <path d="M104 114q6 9 12 0" stroke="var(--face)" strokeWidth="2.5" strokeLinecap="round" fill="none" />}
    </svg>
  );
}

function makeQuiz(title: string, notes: string): Quiz {
  const facts = notes.split(/\n+|(?<=[.!?])\s+/).map((line) => line.trim()).filter(Boolean);
  const firstWordChoices = (answer: string) => [answer, ...['Gravity', 'Energy', 'Light', 'Matter'].filter((word) => word.toLowerCase() !== answer.toLowerCase()).slice(0, 3)];
  return {
    title,
    questions: facts.slice(0, 6).map((fact, index) => {
      const [word = '', ...rest] = fact.split(/\s+/);
      const choices = firstWordChoices(word);
      const offset = (index + 1) % choices.length;
      return {
        prompt: `Complete this line from your notes: ____ ${rest.join(' ')}`,
        choices: [...choices.slice(offset), ...choices.slice(0, offset)],
        answer: (choices.length - offset) % choices.length,
        explanation: fact,
      };
    }),
  };
}

const css = `
.bqa {
  --sky:#f2efff; --surface:#fffdfb; --ink:#252143; --muted:#605b77; --line:#dcd4ed;
  --accent:#5535ac; --wash:#e8dfff; --sun:#ffd973; --pet:#bb9dff; --screen:#fff6ee; --face:#292044;
  --mint:#caf1df; --peach:#ffe1d7; --shadow:#dfd5f5;
  color:var(--ink); background:var(--sky); min-height:100vh; font-family:"Trebuchet MS",system-ui,sans-serif;
}
.bqa[data-mood="Neon Arcade"] {
  --sky:#17112a; --surface:#231b38; --ink:#fff1fc; --muted:#c6b9db; --line:#564472;
  --accent:#f1b2ff; --wash:#372553; --sun:#fafa89; --pet:#9754ea; --screen:#292047; --face:#fff1fc;
  --mint:#214d45; --peach:#562f47; --shadow:#100b1e;
}
.bqa[data-mood="Paper Origami"] {
  --sky:#f5ecdb; --surface:#fffaf0; --ink:#392c22; --muted:#695548; --line:#dac4ac;
  --accent:#913e2c; --wash:#efdbc5; --sun:#f4c85b; --pet:#df9f83; --screen:#fff8dc; --face:#392c22;
  --mint:#dce6c9; --peach:#efd0be; --shadow:#e5d1b9;
}
.bqa[data-mood="Paper Origami"] :is(.bqa-card,.bqa-hero,.bqa-orbit,.bqa-button) { border-radius:8px 28px 8px 28px; }
.bqa * { box-sizing:border-box; }
.bqa :focus-visible { outline:3px solid var(--accent); outline-offset:4px; }
.bqa button:not(:disabled) { cursor:pointer; }
.bqa button:disabled { opacity:.55; }
.bqa-shell { width:min(1180px,calc(100% - 32px)); margin-inline:auto; }
.bqa-header { background:var(--surface); border-bottom:1px solid var(--line); }
.bqa-brand { font-weight:900; font-size:1.35rem; letter-spacing:-.07em; }
.bqa-logo { display:inline-grid; place-items:center; background:var(--sun); color:#2d2140; width:33px; height:33px; border-radius:11px; margin-right:8px; }
.bqa-nav button { white-space:nowrap; border-radius:999px; padding:.6rem .85rem; font-weight:700; font-size:.88rem; }
.bqa-nav button:hover,.bqa-nav [aria-current="page"] { background:var(--wash); color:var(--accent); }
.bqa-select,.bqa-field { border:1px solid var(--line); background:var(--surface); color:var(--ink); border-radius:14px; padding:.62rem .78rem; }
.bqa-field { width:100%; }
.bqa-settings { position:absolute; inset:auto 0 auto auto; margin-top:10px; width:max-content; max-width:85vw; z-index:4; }
.bqa-card,.bqa-hero { background:var(--surface); border:1px solid var(--line); border-radius:28px; box-shadow:0 5px 0 var(--shadow); padding:clamp(1rem,3vw,2rem); }
.bqa-hero { padding:clamp(1.4rem,5vw,4rem); overflow:hidden; }
.bqa-display { font-size:clamp(2.5rem,7vw,5.9rem); line-height:.97; letter-spacing:-.085em; font-weight:900; }
.bqa-title { font-size:clamp(2rem,5vw,3.65rem); line-height:1.03; letter-spacing:-.065em; font-weight:900; }
.bqa-muted { color:var(--muted); }
.bqa-kicker { color:var(--accent); font-size:.77rem; letter-spacing:.13em; font-weight:900; text-transform:uppercase; }
.bqa-button { border:1px solid var(--line); border-radius:999px; background:var(--wash); color:var(--ink); padding:.72rem 1.1rem; font-weight:800; transition:transform .17s ease; }
.bqa-primary { background:var(--ink); color:var(--surface); border-color:var(--ink); }
.bqa-button:not(:disabled):hover { transform:translateY(-2px); }
.bqa-button:not(:disabled):active,.bqa-pill:not(:disabled):active { transform:scale(.94,.88); }
.bqa-orbit { position:relative; isolation:isolate; border-radius:46% 54% 44% 56%; min-height:280px; display:grid; place-items:center; background:radial-gradient(ellipse at 55% 38%,var(--peach),var(--wash) 70%); }
.bqa-orbit::before,.bqa-orbit::after { content:""; position:absolute; z-index:-1; width:91%; height:49%; border:1px solid var(--accent); border-radius:50%; transform:rotate(-24deg); opacity:.4; }
.bqa-orbit::after { transform:rotate(21deg); border-style:dashed; }
.bqa-spark { position:absolute; color:var(--accent); font-size:2rem; }
.bqa-pet { width:min(64%,250px); overflow:visible; animation:bqa-float 3.6s ease-in-out infinite; }
.bqa-pet-small { width:54px; flex:none; }
.bqa-mint { background:var(--mint); }
.bqa-peach { background:var(--peach); }
.bqa-wash { background:var(--wash); }
.bqa-glyph { display:inline-grid; place-items:center; width:44px; height:44px; border-radius:15px; background:var(--surface); color:var(--accent); font-size:1.35rem; }
.bqa-meter { height:9px; background:var(--wash); border-radius:999px; overflow:hidden; }
.bqa-meter > span { background:var(--accent); height:100%; display:block; transition:width .25s ease; }
.bqa-stage { border-left:3px solid var(--line); padding:.55rem .8rem; color:var(--muted); }
.bqa-stage[data-active="true"] { background:var(--wash); border-color:var(--accent); color:var(--ink); font-weight:800; }
.bqa-core { display:grid; place-items:center; width:92px; height:92px; border-radius:38%; background:var(--sun); color:#292044; font-size:2.6rem; margin:1rem auto 1.4rem; }
.bqa-core[data-running="true"] { animation:bqa-shape 1.1s ease-in-out infinite alternate; }
.bqa-pill { text-align:left; min-height:62px; border:2px solid var(--line); border-radius:999px; padding:.5rem 1rem; background:var(--surface); font-weight:800; transition:transform .18s cubic-bezier(.2,.9,.3,1.5), background .18s; }
.bqa-pill:hover:not(:disabled) { background:var(--wash); transform:scale(1.025); }
.bqa-pill:disabled { opacity:1; }
.bqa-pill[data-mark="correct"] { background:var(--mint); border-color:var(--accent); }
.bqa-pill[data-mark="wrong"] { background:var(--peach); }
.bqa-chart { position:relative; min-height:245px; border-radius:20px; background:var(--wash); overflow:hidden; }
.bqa-star { position:absolute; transform:translate(-50%,-50%); width:36px; height:36px; border-radius:50%; border:1px solid var(--line); background:var(--surface); color:var(--muted); }
.bqa-star[data-unlocked="true"] { background:var(--sun); color:#292044; }
.bqa-star[aria-pressed="true"] { border:2px solid var(--accent); }
@keyframes bqa-float { 50% { transform:translateY(-8px) rotate(2deg); } }
@keyframes bqa-shape { to { transform:rotate(24deg) scale(.78); border-radius:50%; } }
.bqa[data-simple="true"] * { animation:none!important; transition:none!important; }
.bqa[data-simple="true"] :is(.bqa-button,.bqa-pill):is(:hover,:active) { transform:none!important; }
@media(prefers-reduced-motion:reduce) {
  .bqa * { animation:none!important; transition:none!important; }
  .bqa :is(.bqa-button,.bqa-pill):is(:hover,:active) { transform:none!important; }
}
`;

function Heading({ eyebrow, children, detail }: { eyebrow: string; children: ReactNode; detail: string }) {
  return <div className="mb-7"><p className="bqa-kicker mb-2">{eyebrow}</p><h1 className="bqa-title">{children}</h1><p className="bqa-muted mt-3">{detail}</p></div>;
}

export default function BKQuizAllPagesTemplate() {
  const [page, setPage] = useState<Page>('Home');
  const [mood, setMood] = useState<(typeof moods)[number]>('Daydream');
  const [simple, setSimple] = useState(false);
  const [sound, setSound] = useState(true);
  const [settings, setSettings] = useState(false);
  const [topic, setTopic] = useState('');
  const [notes, setNotes] = useState('');
  const [draft, setDraft] = useState<Quiz | null>(null);
  const [stage, setStage] = useState(-1);
  const [quiz, setQuiz] = useState(sample);
  const [questionIndex, setQuestionIndex] = useState(0);
  const [selected, setSelected] = useState<number | null>(null);
  const [score, setScore] = useState(0);
  const [finished, setFinished] = useState(false);
  const [history, setHistory] = useState<Result[]>([]);
  const [joined, setJoined] = useState<string[]>(['ORBIT']);
  const [roomCode, setRoomCode] = useState('');
  const [roomMessage, setRoomMessage] = useState('');
  const [selectedStar, setSelectedStar] = useState(stars[0]);
  const [plan, setPlan] = useState<'Free' | 'Plus'>('Free');
  const [authMode, setAuthMode] = useState<'Sign in' | 'Create account'>('Create account');
  const [profile, setProfile] = useState('');
  const audio = useRef<AudioContext | null>(null);
  const main = useRef<HTMLElement>(null);

  const running = stage >= 0 && stage < stages.length;
  const question = quiz.questions[questionIndex];
  const xp = history.reduce((total, result) => total + result.score * 10, 0);
  const petExpression = page === 'AI Creator' && running ? 'thinking'
    : page === 'Play Quiz' && selected !== null ? (question?.answer === selected ? 'happy' : 'thinking')
    : page === 'Home' || page === 'Dashboard' || page === 'Analytics' ? 'happy' : 'curious';

  useEffect(() => {
    if (!running || simple) return;
    const timer = window.setTimeout(() => setStage((current) => current + 1), 680);
    return () => window.clearTimeout(timer);
  }, [running, simple, stage]);

  useEffect(() => () => {
    const context = audio.current;
    if (context) void context.close().catch(() => {});
  }, []);

  function go(next: Page) {
    setPage(next);
    setSettings(false);
    main.current?.focus();
  }

  function play(nextQuiz: Quiz) {
    setQuiz(nextQuiz);
    setSelected(null);
    setQuestionIndex(0);
    setScore(0);
    setFinished(false);
    go('Play Quiz');
  }

  function create(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!topic.trim() || !notes.trim()) return;
    const next = makeQuiz(topic.trim(), notes);
    if (!next.questions.length) return;
    setDraft(next);
    setStage(simple ? stages.length : 0);
  }

  function chime(correct: boolean) {
    if (!sound || typeof window.AudioContext !== 'function') return;
    try {
      const context = audio.current ?? new window.AudioContext();
      audio.current = context;
      void context.resume().then(() => {
        const start = context.currentTime;
        const frequencies = correct ? [523.25, 659.25, 783.99] : [392, 329.63];
        frequencies.forEach((frequency, index) => {
          const oscillator = context.createOscillator();
          const gain = context.createGain();
          const time = start + index * .075;
          oscillator.frequency.value = frequency;
          gain.gain.setValueAtTime(.001, time);
          gain.gain.exponentialRampToValueAtTime(.08, time + .015);
          gain.gain.exponentialRampToValueAtTime(.001, time + .17);
          oscillator.connect(gain);
          gain.connect(context.destination);
          oscillator.start(time);
          oscillator.stop(time + .18);
          oscillator.onended = () => { oscillator.disconnect(); gain.disconnect(); };
        });
      }).catch(() => {});
    } catch {
      // Audio is optional when the browser cannot open an output device.
    }
  }

  function answer(index: number) {
    if (selected !== null || !question) return;
    const correct = question.answer === index;
    setSelected(index);
    if (correct) setScore((previous) => previous + 1);
    chime(correct);
  }

  function advance() {
    if (selected === null) return;
    if (questionIndex + 1 === quiz.questions.length) {
      setHistory((previous) => [{ title: quiz.title, score, total: quiz.questions.length }, ...previous]);
      setFinished(true);
    } else {
      setQuestionIndex((previous) => previous + 1);
      setSelected(null);
    }
  }

  function join(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const code = roomCode.trim().toUpperCase();
    const room = rooms.find((entry) => entry.code === code);
    if (!room) { setRoomMessage('Try a classroom code shown below.'); return; }
    if (joined.includes(code)) { setRoomMessage(`You already belong to ${room.name}.`); return; }
    setJoined((previous) => [...previous, code]);
    setRoomCode('');
    setRoomMessage(`You joined ${room.name}.`);
  }

  function authenticate(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const email = new FormData(event.currentTarget).get('email');
    if (typeof email === 'string') setProfile(email);
    go('Dashboard');
  }

  return (
    <div className="bqa" data-mood={mood} data-simple={simple}>
      <style>{css}</style>
      <header className="bqa-header">
        <div className="bqa-shell flex flex-wrap items-center justify-between gap-3 py-3">
          <button type="button" className="bqa-brand" onClick={() => go('Home')}><span className="bqa-logo" aria-hidden="true">✦</span>BKQuiz</button>
          <div className="flex items-center gap-2">
            <label className="flex items-center gap-2 text-sm font-bold"><span className="hidden sm:inline">Mood</span>
              <select aria-label="Reality mood" className="bqa-select" value={mood} onChange={(event) => {
                const next = moods.find((item) => item === event.target.value);
                if (next) setMood(next);
              }}>{moods.map((item) => <option key={item}>{item}</option>)}</select>
            </label>
            <div className="relative">
              <button type="button" className="bqa-button text-sm" aria-expanded={settings} onClick={() => setSettings(!settings)}>Settings</button>
              {settings && <div className="bqa-card bqa-settings grid gap-3 text-sm">
                <label className="flex items-center gap-2"><input type="checkbox" checked={simple} onChange={(event) => {
                  setSimple(event.target.checked);
                  if (event.target.checked && running) setStage(stages.length);
                }} /> Simple / Minimal mode</label>
                <label className="flex items-center gap-2"><input type="checkbox" checked={sound} onChange={(event) => setSound(event.target.checked)} /> Quiz chimes</label>
              </div>}
            </div>
          </div>
          <nav aria-label="Main navigation" className="bqa-nav order-last flex w-full flex-wrap gap-1">
            {pages.map((item) => <button type="button" key={item} aria-current={page === item ? 'page' : undefined} onClick={() => go(item)}>{item}</button>)}
          </nav>
        </div>
      </header>

      <main ref={main} tabIndex={-1} className="bqa-shell py-8 sm:py-12">
        {page === 'Home' && <>
          <section className="bqa-hero grid items-center gap-8 md:grid-cols-[1.25fr_1fr]">
            <div>
              <p className="bqa-kicker mb-5">A little more wonder in study time</p>
              <h1 className="bqa-display">Stay curious.<br /><span style={{ color: 'var(--accent)' }}>Play to learn.</span></h1>
              <p className="bqa-muted my-6 max-w-md text-lg">Turn your notes into quick quizzes, study with your classroom, and light up a constellation one correct answer at a time.</p>
              <div className="flex flex-wrap gap-3">
                <button type="button" className="bqa-button bqa-primary" onClick={() => go('AI Creator')}>Make a quiz ↗</button>
                <button type="button" className="bqa-button" onClick={() => play(sample)}>Play a sample</button>
              </div>
            </div>
            <div className="bqa-orbit"><span className="bqa-spark left-[12%] top-[18%]" aria-hidden="true">✧</span><Pet expression={petExpression} /><span className="bqa-spark bottom-[15%] right-[11%]" aria-hidden="true">✦</span></div>
          </section>
          <div className="mt-6 grid gap-4 sm:grid-cols-3">
            {([
              ['✺', 'Make it yours', 'Build a quiz from your own study notes.', 'AI Creator', 'bqa-wash'],
              ['✿', 'Find your class', 'Join a study room with a classroom code.', 'Classrooms', 'bqa-mint'],
              ['✧', 'See your progress', 'Find your milestones in the XP constellation.', 'Analytics', 'bqa-peach'],
            ] as const).map(([icon, title, detail, destination, color]) => <button type="button" className={`bqa-card ${color} text-left`} key={title} onClick={() => go(destination)}>
              <span aria-hidden="true" className="bqa-glyph">{icon}</span><span className="mt-3 block text-xl font-extrabold">{title} ↗</span><span className="bqa-muted mt-1 block text-sm">{detail}</span>
            </button>)}
          </div>
        </>}

        {page === 'Dashboard' && <>
          <Heading eyebrow="Your dashboard" detail="Pick up a quiz or make something new.">{profile ? `Welcome, ${profile.split('@')[0]}` : 'Welcome to your study space'}</Heading>
          <div className="grid gap-4 sm:grid-cols-3">
            {[['XP earned', xp], ['Quizzes completed', history.length], ['Classrooms joined', joined.length]].map(([label, value]) => <div className="bqa-card" key={label}><p className="bqa-muted">{label}</p><p className="bqa-title mt-2">{value}</p></div>)}
          </div>
          <div className="mt-6 grid gap-4 md:grid-cols-2">
            <section className="bqa-card bqa-wash"><p className="bqa-kicker mb-2">{draft && !running ? 'Your latest draft' : 'Sample quiz'}</p><h2 className="text-2xl font-extrabold">{draft && !running ? draft.title : sample.title}</h2><button type="button" className="bqa-button bqa-primary mt-5" onClick={() => play(draft && !running ? draft : sample)}>Start quiz</button></section>
            <section className="bqa-card">
              <h2 className="text-xl font-extrabold">Recent results</h2>
              {history.length ? <ul className="mt-3 grid gap-2">{history.slice(0, 4).map((result, index) => <li className="flex justify-between gap-3" key={index}><span>{result.title}</span><strong>{result.score}/{result.total}</strong></li>)}</ul> : <p className="bqa-muted mt-2">Your completed quizzes will appear here.</p>}
            </section>
          </div>
        </>}

        {page === 'AI Creator' && <>
          <Heading eyebrow="AI quiz creator" detail="Try the creator with a topic and a few short facts. This demo builds fill-in-the-blank questions locally.">From notes to quiz</Heading>
          <div className={`grid items-start gap-5 ${simple ? '' : 'md:grid-cols-2'}`}>
            <form onSubmit={create} className="bqa-card grid gap-4">
              <label className="grid gap-2 font-bold">Quiz topic<input required maxLength={80} className="bqa-field font-normal" value={topic} onChange={(event) => setTopic(event.target.value)} placeholder="e.g. Photosynthesis" /></label>
              <label className="grid gap-2 font-bold">Study notes<textarea required rows={5} maxLength={3000} className="bqa-field font-normal" value={notes} onChange={(event) => setNotes(event.target.value)} placeholder="Write one fact per line." /></label>
              <div className="flex flex-wrap gap-2">
                <button type="submit" className="bqa-button bqa-primary" disabled={running}>Generate quiz</button>
                <button type="button" className="bqa-button" disabled={running} onClick={() => {
                  setTopic('Photosynthesis');
                  setNotes('Chlorophyll absorbs light for photosynthesis.\nStomata allow gases to move in and out of leaves.\nGlucose stores energy that plants make from sunlight.');
                }}>Use an example</button>
              </div>
            </form>
            {!simple && <section className="bqa-card" aria-label="Quiz creation visualization">
              <p className="bqa-kicker">Creation stages</p>
              <div className="bqa-core" aria-hidden="true" data-running={running}>{['⌁', '✧', '✿', '✓'][stage] ?? '✦'}</div>
              <ol className="grid gap-2">{stages.map((label, index) => <li key={label} className="bqa-stage" data-active={index === stage} aria-current={index === stage ? 'step' : undefined}>{index < stage ? '✓' : index + 1} · {label}</li>)}</ol>
              <p className="bqa-muted mt-3 text-sm" role="status">{running ? stages[stage] : draft ? 'Quiz ready to play.' : 'Waiting for your notes.'}</p>
            </section>}
          </div>
          {draft && !running && <section className="bqa-card bqa-mint mt-5 flex flex-wrap items-center justify-between gap-4"><div><h2 className="text-xl font-extrabold">{draft.title}</h2><p className="bqa-muted">{draft.questions.length} {draft.questions.length === 1 ? 'question' : 'questions'} ready</p></div><button type="button" className="bqa-button bqa-primary" onClick={() => play(draft)}>Play your quiz</button></section>}
        </>}

        {page === 'Play Quiz' && <>
          <Heading eyebrow="Quiz taking" detail={finished ? 'Your answers earned 10 XP each time you got one right.' : `Question ${questionIndex + 1} of ${quiz.questions.length}`}>{quiz.title}</Heading>
          <section className="bqa-card mx-auto max-w-3xl">
            {finished ? <div className="py-6 text-center">
              <span className="bqa-glyph bqa-wash" aria-hidden="true">✦</span><h2 className="bqa-title mt-3">{score} / {quiz.questions.length} correct</h2><p className="bqa-muted my-4">+{score * 10} XP</p>
              <div className="flex flex-wrap justify-center gap-2"><button type="button" className="bqa-button bqa-primary" onClick={() => go('Analytics')}>See your progress</button><button type="button" className="bqa-button" onClick={() => play(quiz)}>Play again</button></div>
            </div> : question && <>
              <div className="bqa-meter" role="progressbar" aria-label="Quiz progress" aria-valuenow={questionIndex + 1} aria-valuemin={0} aria-valuemax={quiz.questions.length}><span style={{ width: `${100 * (questionIndex + 1) / quiz.questions.length}%` }} /></div>
              <h2 className="my-6 text-2xl font-extrabold">{question.prompt}</h2>
              <div className="grid gap-3 sm:grid-cols-2">
                {question.choices.map((choice, index) => <button type="button" key={index} className="bqa-pill" disabled={selected !== null} data-mark={selected === null ? undefined : index === question.answer ? 'correct' : selected === index ? 'wrong' : undefined} onClick={() => answer(index)}><span className="bqa-muted mr-3">{String.fromCharCode(65 + index)}</span>{choice}{selected !== null && index === question.answer && <span className="ml-2" aria-label="Correct answer">✓</span>}</button>)}
              </div>
              {selected !== null && <div className="bqa-wash mt-5 rounded-2xl p-4">
                <p role="status"><strong>{selected === question.answer ? 'You got it!' : 'Here’s the answer.'}</strong> {question.explanation}</p>
                <button type="button" className="bqa-button bqa-primary mt-3" onClick={advance}>{questionIndex + 1 === quiz.questions.length ? 'See results' : 'Next question'}</button>
              </div>}
            </>}
          </section>
        </>}

        {page === 'Classrooms' && <>
          <Heading eyebrow="Classrooms" detail="Use a classroom code to add a room to your study space.">Study together</Heading>
          <form className="bqa-card mb-6" onSubmit={join}>
            <label htmlFor="bqa-room-code" className="block font-extrabold">Classroom code</label>
            <div className="mt-2 flex flex-wrap gap-2"><input id="bqa-room-code" required className="bqa-field max-w-xs uppercase" value={roomCode} onChange={(event) => setRoomCode(event.target.value)} placeholder="e.g. FERN" /><button type="submit" className="bqa-button bqa-primary">Join classroom</button></div>
            {roomMessage && <p className="bqa-muted mt-3" role="status">{roomMessage}</p>}
          </form>
          <div className="grid gap-4 sm:grid-cols-3">{rooms.map((room, index) => <article className={`bqa-card ${['bqa-wash', 'bqa-mint', 'bqa-peach'][index]}`} key={room.code}><span className="bqa-glyph" aria-hidden="true">{room.icon}</span><h2 className="mt-3 text-xl font-extrabold">{room.name}</h2><p className="bqa-muted">{room.subject}</p><p className="mt-4 text-sm font-bold">{joined.includes(room.code) ? '✓ Joined' : `Code ${room.code}`}</p></article>)}</div>
        </>}

        {page === 'Analytics' && <>
          <Heading eyebrow="Analytics & XP" detail="Earn 10 XP for every correct answer. Select a star to see its milestone.">Your XP constellation</Heading>
          <div className="grid gap-5 md:grid-cols-[2fr_1fr]">
            <section className="bqa-card">
              <div className="bqa-chart" aria-label="XP constellation">
                <svg aria-hidden="true" className="absolute inset-0 h-full w-full" viewBox="0 0 100 100" preserveAspectRatio="none"><polyline points={stars.map(({ x, y }) => `${x},${y}`).join(' ')} fill="none" stroke="var(--accent)" strokeDasharray="3 5" strokeWidth="1.5" vectorEffect="non-scaling-stroke" /></svg>
                {stars.map((star) => <button type="button" className="bqa-star" key={star.name} style={{ left: `${star.x}%`, top: `${star.y}%` }} data-unlocked={xp >= star.xp} aria-pressed={selectedStar?.name === star.name} aria-label={`${star.name}, ${star.xp} XP`} onClick={() => setSelectedStar(star)}>{xp >= star.xp ? '✦' : '✧'}</button>)}
              </div>
              {selectedStar && <p className="mt-4" role="status"><strong>{selectedStar.name}</strong> · {xp >= selectedStar.xp ? 'Unlocked' : `${selectedStar.xp - xp} XP to unlock`}</p>}
            </section>
            <section className="bqa-card bqa-mint"><h2 className="bqa-title">{xp} XP</h2><p className="bqa-muted my-3">{stars.filter((star) => xp >= star.xp).length} of {stars.length} stars unlocked</p><p className="font-bold">{history.length} completed {history.length === 1 ? 'quiz' : 'quizzes'}</p>{history.length > 0 && <p className="bqa-muted mt-2">{Math.round(100 * history.reduce((sum, item) => sum + item.score, 0) / history.reduce((sum, item) => sum + item.total, 0))}% overall accuracy</p>}</section>
          </div>
        </>}

        {page === 'Pricing & Auth' && <>
          <Heading eyebrow="Pricing & account" detail="Explore the plans and try the account flow with a demo profile.">Pick your study plan</Heading>
          <div className="grid gap-5 md:grid-cols-3">
            {(['Free', 'Plus'] as const).map((option) => <section className={`bqa-card ${option === 'Plus' ? 'bqa-wash' : ''}`} key={option}>
              <h2 className="text-xl font-extrabold">{option}</h2><p className="bqa-title my-3">{option === 'Free' ? '$0' : '$8'}<span className="bqa-muted text-base tracking-normal"> / month</span></p>
              <ul className="bqa-muted mb-5 grid gap-2 text-sm">{(option === 'Free' ? ['Practice quizzes', 'Classroom access', 'XP milestones'] : ['Everything in Free', 'Extended quiz creation', 'Detailed progress reports']).map((feature) => <li key={feature}>✓ {feature}</li>)}</ul>
              <button type="button" aria-pressed={plan === option} className="bqa-button" onClick={() => setPlan(option)}>{plan === option ? '✓ Selected' : `Choose ${option}`}</button>
            </section>)}
            <section className="bqa-card">
              <h2 className="text-xl font-extrabold">{profile ? 'Your demo profile' : authMode}</h2>
              {profile ? <><p className="bqa-muted my-3 break-all">{profile} · {plan}</p><button type="button" className="bqa-button" onClick={() => setProfile('')}>Sign out</button></> : <>
                <p className="bqa-muted mt-2 text-sm">Demo only. No payment or password required.</p>
                <form className="mt-4 grid gap-3" onSubmit={authenticate}>
                  <label className="grid gap-1 text-sm font-bold">Email<input name="email" required type="email" autoComplete="email" className="bqa-field font-normal" placeholder="you@example.com" /></label>
                  <button type="submit" className="bqa-button bqa-primary">{authMode}</button>
                </form>
                <button type="button" className="mt-3 text-sm underline" onClick={() => setAuthMode(authMode === 'Sign in' ? 'Create account' : 'Sign in')}>{authMode === 'Sign in' ? 'Create an account' : 'I already have an account'}</button>
              </>}
            </section>
          </div>
        </>}

        <footer className="mt-8 flex items-center gap-3">
          <Pet className="bqa-pet-small" expression={petExpression} />
          <p className="bqa-muted text-sm"><strong>Pip, your study pet</strong><br />{page === 'AI Creator' && running ? 'I’m thinking through your notes.' : page === 'Play Quiz' && selected !== null && selected === question?.answer ? 'That answer made my antenna light up!' : page === 'Analytics' ? 'Every correct answer moves you closer to another star.' : 'Ready when you are.'}</p>
        </footer>
      </main>
    </div>
  );
}
