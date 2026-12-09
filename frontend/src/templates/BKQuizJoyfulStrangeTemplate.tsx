import { useEffect, useId, useRef, useState } from 'react';

const moods = [
  { id: 'daydream', label: 'Daydream', icon: '☁' },
  { id: 'arcade', label: 'Neon Arcade', icon: 'ϟ' },
  { id: 'paper', label: 'Paper Origami', icon: '◇' },
] as const;

type Question = {
  topic: string;
  prompt: string;
  choices: readonly string[];
  correct: number;
  note: string;
};

const questions: readonly Question[] = [
  {
    topic: 'Space',
    prompt: 'Which planet would float in a big enough bathtub?',
    choices: ['Mars', 'Saturn', 'Venus', 'Neptune'],
    correct: 1,
    note: 'Saturn is less dense than water on average. The bathtub would need to be rather large.',
  },
  {
    topic: 'Ocean',
    prompt: 'How many hearts does an octopus have?',
    choices: ['One', 'Two', 'Three', 'Eight'],
    correct: 2,
    note: 'Two hearts send blood to the gills. The third sends it around the body.',
  },
  {
    topic: 'Wildlife',
    prompt: 'What gives a flamingo its pink feathers?',
    choices: ['Pigments in its food', 'Sunlight', 'Warm water', 'Salt crystals'],
    correct: 0,
    note: 'Carotenoids from foods such as algae and brine shrimp give flamingos their pink color.',
  },
] as const;

const creationSteps = ['Reading topic', 'Shaping questions', 'Tuning difficulty', 'Ready!'] as const;

function buildQuiz(topic: string) {
  const orderedQuestions = [
    ...questions.filter((question) => question.topic === topic),
    ...questions.filter((question) => question.topic !== topic),
  ];
  return orderedQuestions.map((question) => {
    const shift = 1 + Math.floor(Math.random() * (question.choices.length - 1));
    return {
      ...question,
      choices: [...question.choices.slice(shift), ...question.choices.slice(0, shift)],
      correct: (question.correct - shift + question.choices.length) % question.choices.length,
    };
  });
}

const badges = [
  { name: 'First Spark', xp: 10, symbol: '✦' },
  { name: 'Twin Orbit', xp: 20, symbol: '☾' },
  { name: 'Pocket Galaxy', xp: 30, symbol: '✺' },
] as const;

const styles = `
.bkj {
  --ink:#271f43; --bg:#eee6ff; --sheet:#fffaf2; --spot:#ffc8df; --sun:#ffdb79;
  --fur:#b6a5ff; --pop:#6c47d4; --on-pop:#fff; --rule:#a58bba; --title:Georgia,serif;
  --body:system-ui,sans-serif; --edge:36px; --spring:cubic-bezier(.2,1.55,.4,1);
  color:var(--ink); background:var(--bg);
  background-image:radial-gradient(var(--rule) .8px,transparent .8px);
  background-size:22px 22px; font-family:var(--body); line-height:1.5;
}
.bkj[data-mood=arcade] {
  --ink:#f4f0ff; --bg:#19142d; --sheet:#292044; --spot:#3d2853; --sun:#d0ff74;
  --fur:#67f5dc; --pop:#ff9cd5; --on-pop:#231632; --rule:#665185; --title:ui-monospace,monospace;
  --body:ui-monospace,monospace; --edge:12px;
}
.bkj[data-mood=paper] {
  --ink:#34261e; --bg:#f1e4cc; --sheet:#fff9e9; --spot:#f4ccaa; --sun:#dce9ae;
  --fur:#ecad83; --pop:#a63b28; --on-pop:#fff9e9; --rule:#9c775e; --title:Georgia,serif;
  --body:Georgia,serif; --edge:3px;
  background-image:repeating-linear-gradient(135deg,transparent 0 28px,#9c775e22 28px 29px);
}
.bkj button { cursor:pointer; }
.bkj button:focus-visible { outline:3px solid var(--pop); outline-offset:4px; }
.bkj .bkj-title { font-family:var(--title); letter-spacing:-.055em; }
.bkj .bkj-panel {
  background:var(--sheet); border:2px solid var(--ink); border-radius:var(--edge);
  box-shadow:6px 7px 0 var(--ink);
}
.bkj .bkj-pill {
  border:1.5px solid var(--ink); border-radius:999px; background:var(--sheet);
  transition:transform .32s var(--spring);
}
.bkj .bkj-pill:hover { transform:translateY(-3px) rotate(-1deg); }
.bkj .bkj-pill:active { transform:translateY(2px) scale(.96,.92); }
.bkj .bkj-pill[aria-pressed=true], .bkj .bkj-primary { background:var(--pop); color:var(--on-pop); }
.bkj .bkj-ticket { animation:bkj-arrive .42s var(--spring) both; }
.bkj .bkj-choice { box-shadow:2px 3px 0 var(--ink); }
.bkj .bkj-choice[data-result=correct] { background:var(--sun); color:#241b2a; }
.bkj .bkj-choice[data-result=incorrect] { background:var(--spot); }
.bkj .bkj-choice[aria-disabled=true] { cursor:default; }
.bkj .bkj-pet { transform-origin:50% 76%; transition:transform .4s var(--spring); }
.bkj .bkj-pet:hover, .bkj .bkj-pet[data-react=curious] { transform:rotate(-7deg) scale(1.06); }
.bkj .bkj-pet[data-react=cheer] { animation:bkj-cheer .55s var(--spring) both; }
.bkj .bkj-eyes { transform-box:fill-box; transform-origin:center; animation:bkj-blink 5s infinite; }
.bkj .bkj-star { animation:bkj-float 4s ease-in-out infinite alternate; }
.bkj .bkj-star:nth-child(2) { animation-delay:-2s; }
.bkj .bkj-star:nth-child(3) { animation-delay:-3s; }
.bkj .bkj-star:hover, .bkj .bkj-star:focus-within { animation-play-state:paused; }
.bkj .bkj-create :is(select, input):focus-visible { outline:3px solid var(--pop); outline-offset:3px; }
.bkj .bkj-create button:disabled { cursor:default; opacity:.65; transform:none; }
.bkj .bkj-create select { background:var(--sheet); color:var(--ink); }
.bkj .bkj-node { color:var(--rule); }
.bkj .bkj-step[data-reached=true] .bkj-node { color:var(--pop); }
.bkj .bkj-step[aria-current=step] { font-weight:800; }
.bkj .bkj-node-ring { opacity:0; transform-origin:center; }
.bkj .bkj-step[data-pulse=true] .bkj-node-ring { animation:bkj-pulse 1s ease-out infinite; }
.bkj .bkj-preview { animation:bkj-arrive .32s ease-out both; }
.bkj .bkj-create-progress { accent-color:var(--pop); }
@keyframes bkj-pulse { from { opacity:.75; transform:scale(.55); } to { opacity:0; transform:scale(1.15); } }
@keyframes bkj-arrive { from { opacity:0; transform:translateY(12px) scale(.97,.94) rotate(-1deg); } }
@keyframes bkj-cheer { 35% { transform:translateY(-12px) rotate(8deg) scale(.93,1.08); } 70% { transform:scale(1.11,.91); } }
@keyframes bkj-blink { 0%,45%,49%,100% { transform:scaleY(1); } 47% { transform:scaleY(.08); } }
@keyframes bkj-float { to { transform:translateY(-6px); } }
@media (prefers-reduced-motion:reduce) {
  .bkj *, .bkj *::before, .bkj *::after { animation:none!important; transition:none!important; }
}
`;

export default function BKQuizJoyfulStrangeTemplate() {
  const [mood, setMood] = useState<(typeof moods)[number]['id']>('daydream');
  const [muted, setMuted] = useState(true);
  const [index, setIndex] = useState(0);
  const [answer, setAnswer] = useState<number | null>(null);
  const [xp, setXp] = useState(0);
  const [badgeIndex, setBadgeIndex] = useState(0);
  const [petHover, setPetHover] = useState(false);
  const [minimal, setMinimal] = useState(false);
  const [topic, setTopic] = useState(questions[0]?.topic ?? '');
  const [quiz, setQuiz] = useState(questions);
  const [creation, setCreation] = useState<{ topic: string; step: number; draft: Question[] } | null>(null);
  const audio = useRef<AudioContext | null>(null);
  const heading = useRef<HTMLHeadingElement>(null);
  const moved = useRef(false);
  const badgeDetails = useId();
  const question = quiz[index];
  const readyStep = creationSteps.length - 1;
  const creating = creation !== null && creation.step < readyStep;
  const preview = creation?.draft[0];
  const badge = badges[badgeIndex] ?? badges[0];
  const correct = question !== undefined && answer === question.correct;
  const reaction = correct ? 'cheer' : answer !== null || petHover ? 'curious' : 'idle';

  useEffect(() => () => {
    const context = audio.current;
    audio.current = null;
    if (context) void context.close().catch(() => {});
  }, []);

  useEffect(() => {
    if (moved.current) heading.current?.focus();
  }, [index, quiz]);

  useEffect(() => {
    if (!creation || creation.step >= readyStep) return;
    const timer = window.setTimeout(() => {
      setCreation({ ...creation, step: creation.step + 1 });
    }, 800);
    return () => window.clearTimeout(timer);
  }, [creation, readyStep]);

  function createQuiz() {
    if (creating) return;
    setCreation({ topic, step: 0, draft: buildQuiz(topic) });
  }

  function startCreatedQuiz() {
    if (!creation || creating) return;
    moved.current = true;
    setQuiz(creation.draft);
    setCreation(null);
    setIndex(0);
    setAnswer(null);
    setXp(0);
    setBadgeIndex(0);
    setPetHover(false);
  }

  function playSound(cheer = false, enabled = !muted) {
    if (!enabled || typeof AudioContext === 'undefined') return;
    try {
      const context = audio.current ?? (audio.current = new AudioContext());
      void context.resume().catch(() => {});
      const frequencies = cheer ? [523.25, 659.25, 783.99] : [392];
      frequencies.forEach((frequency, step) => {
        const start = context.currentTime + step * 0.075;
        const tone = context.createOscillator();
        const envelope = context.createGain();
        tone.type = 'sine';
        tone.frequency.value = frequency;
        envelope.gain.setValueAtTime(0.001, start);
        envelope.gain.exponentialRampToValueAtTime(0.06, start + 0.015);
        envelope.gain.exponentialRampToValueAtTime(0.001, start + 0.19);
        tone.connect(envelope);
        envelope.connect(context.destination);
        tone.start(start);
        tone.stop(start + 0.2);
      });
    } catch {
      // Audio is optional when the browser cannot provide a context.
    }
  }

  function choose(choice: number) {
    if (answer !== null || !question) return;
    const earned = choice === question.correct;
    setAnswer(choice);
    if (earned) setXp((value) => value + 10);
    playSound(earned);
  }

  function advance() {
    moved.current = true;
    setAnswer(null);
    setIndex(question ? index + 1 : 0);
    if (!question) {
      setXp(0);
      setBadgeIndex(0);
    }
    playSound();
  }

  return (
    <main className="bkj min-h-screen px-5 py-7 sm:px-9 sm:py-10" data-mood={mood}>
      <style>{styles}</style>
      <div className="mx-auto max-w-6xl">
        <header className="mb-10 flex flex-wrap items-center justify-between gap-5 border-b-2 border-dashed border-[var(--rule)] pb-5">
          <span className="bkj-title text-3xl font-black">✳ BKQuiz</span>
          <div className="flex flex-wrap items-center gap-2" role="group" aria-label="Reality / Mood Switcher">
            <span className="mr-1 text-xs font-bold uppercase tracking-widest">Reality</span>
            {moods.map((world) => (
              <button key={world.id} type="button" className="bkj-pill px-3 py-1.5 text-sm font-bold"
                aria-pressed={world.id === mood} onClick={() => { setMood(world.id); playSound(); }}>
                <span aria-hidden="true">{world.icon} </span>{world.label}
              </button>
            ))}
          </div>
          <button type="button" className="bkj-pill px-3 py-1.5 text-sm font-bold" aria-label="Mute sound"
            aria-pressed={muted} onClick={() => {
              setMuted(!muted);
              if (muted) playSound(false, true);
              else void audio.current?.suspend().catch(() => {});
            }}>
            Sound {muted ? 'off' : 'on'}
          </button>
        </header>

        <div className="mb-8 flex flex-wrap items-end justify-between gap-4">
          <h1 className="bkj-title max-w-3xl text-5xl leading-[.92] font-black sm:text-7xl">A little quiz<br />for curious minds<span className="text-[var(--pop)]">.</span></h1>
          <span className="bkj-pill -rotate-6 px-5 py-2 text-lg font-black" aria-label={xp + ' experience points'}>✦ {xp} XP</span>
        </div>

        <section className="bkj-panel bkj-create mb-8 p-5 sm:p-6" aria-labelledby={badgeDetails + '-create'}>
          <div className="flex flex-wrap items-end justify-between gap-4">
            <div>
              <h2 id={badgeDetails + '-create'} className="bkj-title mb-3 text-2xl font-bold">Quiz creator</h2>
              <div className="flex flex-wrap items-end gap-3">
                <label className="grid gap-1 text-sm font-bold">
                  Focus topic
                  <select className="rounded-lg border border-[var(--ink)] px-3 py-2" value={topic}
                    disabled={creating} onChange={(event) => setTopic(event.target.value)}>
                    {questions.map((item) => <option key={item.topic}>{item.topic}</option>)}
                  </select>
                </label>
                <button type="button" className="bkj-pill bkj-primary px-5 py-2 font-bold"
                  disabled={creating} onClick={createQuiz}>AI Create Quiz</button>
              </div>
              <p className="mt-2 text-sm">Demo uses built-in questions.</p>
            </div>
            <fieldset className="rounded-lg border border-[var(--rule)] px-3 pb-2">
              <legend className="px-1 text-sm font-bold">Settings</legend>
              <label className="flex cursor-pointer items-center gap-2 text-sm">
                <input type="checkbox" className="accent-[var(--pop)]" checked={minimal}
                  onChange={(event) => setMinimal(event.target.checked)} />
                Simple / Minimal mode
              </label>
            </fieldset>
          </div>

          <p role="status" className={minimal ? 'mt-4 flex flex-wrap items-center gap-3 border-t border-[var(--rule)] pt-3 text-sm font-bold' : 'sr-only'}>
            {creation ? creationSteps[creation.step] : minimal ? 'Ready to create a quiz' : ''}
            {minimal && creation && (
              <progress className="bkj-create-progress h-2 max-w-full" aria-label="Quiz creation progress"
                value={creation.step + 1} max={creationSteps.length} />
            )}
          </p>
          {creation && !minimal && (
            <div className="mt-4 grid gap-4 border-t border-dashed border-[var(--rule)] pt-4 sm:grid-cols-2">
              <ol className="m-0 grid list-none gap-1 p-0" aria-label="Quiz creation steps">
                {creationSteps.map((label, step) => (
                  <li key={label} className="bkj-step flex items-center gap-2 text-sm"
                    aria-current={step === creation.step ? 'step' : undefined}
                    data-reached={step <= creation.step} data-pulse={creating && step === creation.step}>
                    <svg className="bkj-node h-6 w-6 shrink-0" viewBox="0 0 24 24" aria-hidden="true">
                      <circle className="bkj-node-ring" cx="12" cy="12" r="9" fill="none" stroke="currentColor" strokeWidth="2" />
                      <circle cx="12" cy="12" r="5" fill="currentColor" />
                    </svg>
                    {label}
                  </li>
                ))}
              </ol>
              <div key={creation.step} className="bkj-preview rounded-xl bg-[var(--spot)] p-3 text-sm">
                <h3 className="font-bold">Live preview</h3>
                <p>{creation.topic} · {creation.draft.length} questions</p>
                {creation.step >= 1 && preview && <p className="mt-2 font-bold">{preview.prompt}</p>}
                {creation.step >= 2 && preview && (
                  <ul className="mt-1 grid list-none grid-cols-2 gap-1 p-0">
                    {preview.choices.map((choice) => <li key={choice}>{choice}</li>)}
                  </ul>
                )}
              </div>
            </div>
          )}
          {creation && !creating && (
            <button type="button" className="bkj-pill bkj-primary mt-4 px-5 py-2 font-bold"
              onClick={startCreatedQuiz}>Play created quiz</button>
          )}
        </section>

        <div className="grid items-start gap-8 lg:grid-cols-[minmax(0,1.7fr)_minmax(0,1fr)]">
          <section key={index} className="bkj-panel bkj-ticket relative overflow-hidden p-5 sm:p-8" aria-labelledby={badgeDetails + '-question'}>
            <div className="mb-5 flex flex-wrap items-center justify-between gap-3 border-b border-dashed border-[var(--rule)] pb-4">
              <span className="rounded-full bg-[var(--spot)] px-3 py-1 text-xs font-bold uppercase tracking-widest">{question?.topic ?? 'Results'}</span>
              <span className="text-sm font-bold tabular-nums">{Math.min(index + 1, quiz.length)} / {quiz.length}</span>
            </div>
            <h2 ref={heading} id={badgeDetails + '-question'} tabIndex={-1} className="bkj-title mb-6 max-w-xl text-3xl leading-tight font-bold sm:text-5xl">
              {question?.prompt ?? 'You made it around the galaxy!'}
            </h2>
            {question && (
              <div className="grid gap-3 sm:grid-cols-2">
                {question.choices.map((choice, choiceIndex) => {
                  const result = answer === null ? undefined : choiceIndex === question.correct
                    ? 'correct' : choiceIndex === answer ? 'incorrect' : undefined;
                  return (
                    <button key={choice} type="button" className="bkj-pill bkj-choice min-h-13 px-4 py-2 text-left font-bold"
                      aria-disabled={answer !== null} data-result={result} onClick={() => choose(choiceIndex)}
                      onMouseEnter={() => setPetHover(true)} onMouseLeave={() => setPetHover(false)}
                      onFocus={() => setPetHover(true)} onBlur={() => setPetHover(false)}>
                      <span aria-hidden="true" className="mr-2 inline-block min-w-5">{result === 'correct' ? '✓' : result === 'incorrect' ? '×' : String.fromCharCode(65 + choiceIndex)}</span>
                      {choice}
                    </button>
                  );
                })}
              </div>
            )}
            <div role="status" className="mt-5">
              {question && answer !== null && <p><strong>{correct ? 'Correct! +10 XP. ' : 'Good guess! '}</strong>{question.note}</p>}
              {!question && <p>You earned <strong>{xp} XP</strong> and unlocked <strong>{badges.filter((item) => xp >= item.xp).length} of {badges.length}</strong> badges.</p>}
            </div>
            {(answer !== null || !question) && (
              <button type="button" className="bkj-pill bkj-primary mt-5 px-5 py-2 font-bold" onClick={advance}>
                {!question ? 'Play again' : index === quiz.length - 1 ? 'See results' : 'Next question'} <span aria-hidden="true">→</span>
              </button>
            )}
          </section>

          <aside className="grid gap-7">
            <section className="bkj-panel relative bg-[var(--spot)]! px-5 pt-4 pb-5 text-center">
              <h2 className="text-xs font-black uppercase tracking-widest">Pip · AI Study Pet</h2>
              <svg className="bkj-pet mx-auto my-1 h-40 w-48 max-w-full" data-react={reaction} viewBox="0 0 220 166" aria-hidden="true"
                onMouseEnter={() => setPetHover(true)} onMouseLeave={() => setPetHover(false)}>
                <path d="M22 59h18m-9-9v18m151 34h14m-7-7v14M164 21h14m-7-7v14" fill="none" stroke="var(--pop)" strokeWidth="3" strokeLinecap="round"/>
                <ellipse cx="110" cy="149" rx="59" ry="8" fill="var(--ink)" opacity=".15"/>
                <g stroke="#28213c" strokeWidth="3" strokeLinejoin="round">
                  <path d="M80 57 62 29Q55 18 73 21l27 24m31 0 23-25q10-7 12 7l-7 36" fill="var(--sun)"/>
                  <path d="M50 104Q42 74 72 53q26-21 57-13 38 6 49 43 17 53-38 57-21 16-37 2-29 12-42-8-8-7-11-30Z" fill="var(--fur)"/>
                  <path d="m65 116 15-7m79 7-13-7" fill="none" strokeLinecap="round"/>
                </g>
                <g className="bkj-eyes" fill="#28213c">
                  <ellipse cx="88" cy="83" rx="4.5" ry="7"/><ellipse cx="137" cy="83" rx="4.5" ry="7"/>
                </g>
                <g fill="#ff91bd"><ellipse cx="76" cy="98" rx="8" ry="4"/><ellipse cx="149" cy="98" rx="8" ry="4"/></g>
                <path d={reaction === 'cheer' ? 'M102 92h21q-10 23-21 0Z' : 'M105 94q7 9 15 0'} fill={reaction === 'cheer' ? '#28213c' : 'none'} stroke="#28213c" strokeWidth="3" strokeLinecap="round"/>
              </svg>
              <p className="inline-block rounded-full bg-[var(--sheet)] px-4 py-2 text-sm font-bold">
                {correct ? 'Look at you, stardust!' : answer !== null ? 'Curiosity counts, too.' : petHover ? 'Ooh, thinking it over?' : 'Pick whatever feels right.'}
              </p>
            </section>

            <section className="bkj-panel p-5">
              <h2 className="bkj-title text-2xl font-bold">XP constellation</h2>
              <div className="relative my-2">
                <svg className="pointer-events-none absolute inset-0 h-full w-full text-[var(--rule)]" viewBox="0 0 300 80" preserveAspectRatio="none" aria-hidden="true">
                  <path d="m50 40 100 17 100-17" fill="none" stroke="currentColor" strokeWidth="2" strokeDasharray="3 6"/>
                </svg>
                <ul className="relative grid list-none grid-cols-3 text-center">
                  {badges.map((item, itemIndex) => (
                    <li key={item.name} className={'bkj-star ' + (itemIndex === 1 ? 'pt-6' : 'pt-2')}>
                      <button type="button" className="bkj-pill h-12 w-12 text-2xl font-bold"
                        aria-label={item.name + (xp >= item.xp ? ', earned' : ', locked')} aria-controls={badgeDetails}
                        aria-pressed={itemIndex === badgeIndex} onClick={() => { setBadgeIndex(itemIndex); playSound(); }}>
                        <span aria-hidden="true" className={xp >= item.xp ? '' : 'opacity-60'}>{item.symbol}</span>
                      </button>
                    </li>
                  ))}
                </ul>
              </div>
              <p id={badgeDetails} aria-live="polite" className="text-sm"><strong>{badge.name}</strong> · {xp >= badge.xp ? 'Earned!' : 'Unlocks at ' + badge.xp + ' XP'}</p>
            </section>
          </aside>
        </div>
      </div>
    </main>
  );
}
