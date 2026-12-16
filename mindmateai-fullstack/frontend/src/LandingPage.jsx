import React, { useEffect, useRef, useState } from 'react';

const topics = [
  ['exam_stress', 'Exam stress', 'An upcoming test feels bigger than it needs to.'],
  ['homework_overload', 'Homework overload', 'Several assignments are competing for my attention.'],
  ['getting_started', 'Getting started', 'I know the task, but I’m stuck on the first step.'],
];
const features = [
  ['Pick what feels hard', 'Choose one school pressure. There’s no need to explain or share personal details.'],
  ['Get a short exercise', 'See a few practical steps matched to the topic you chose.'],
  ['Keep it manageable', 'Do the first step now, or reopen your result on this device.'],
];
const api = (import.meta.env.VITE_API_BASE || '/api').replace(/\/$/, '');
const storageKey = 'mindmate-school.last-check-in.v1';
function getLastId() {
  try {
    const value = Number(localStorage.getItem(storageKey));
    return Number.isSafeInteger(value) && value > 0 ? value : null;
  } catch { return null; }
}

export default function LandingPage() {
  const [topic, setTopic] = useState('');
  const [result, setResult] = useState(null);
  const [lastId, setLastId] = useState(getLastId);
  const [pending, setPending] = useState(false);
  const [error, setError] = useState('');
  const resultHeading = useRef(null);
  const firstOption = useRef(null);

  useEffect(() => { if (result) resultHeading.current?.focus(); }, [result]);

  async function checkIn(id = null) {
    if (pending || (!id && !topic)) return;
    setPending(true);
    setError('');
    try {
      const response = await fetch(id ? api + '/check-ins/' + id : api + '/check-ins',
        id ? { signal: AbortSignal.timeout(8000) } : {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ topic }),
          signal: AbortSignal.timeout(8000),
        });
      if (id && response.status === 404) {
        setLastId(null);
        try { localStorage.removeItem(storageKey); } catch { /* browser storage unavailable */ }
        setError('That check-in is no longer available. You can start a new one.');
        return;
      }
      if (!response.ok) throw new Error('Request failed');
      const payload = await response.json();
      if (!Number.isSafeInteger(payload.id) || !payload.exercise?.title || !Array.isArray(payload.exercise.steps)) throw new Error('Invalid response');
      setLastId(payload.id);
      try { localStorage.setItem(storageKey, String(payload.id)); } catch { /* in-memory result still works */ }
      setResult(payload);
    } catch {
      setError('Couldn’t load your exercise. Check that the backend is running, then try again.');
    } finally { setPending(false); }
  }

  return <>
    <a className="skip" href="#check-in">Skip to check-in</a>
    <header className="nav"><a href="#top" className="brand"><span aria-hidden="true">✦</span> MindMateAI</a><a href="#how">How it works</a><a className="nav-cta" href="#check-in">Check in <span aria-hidden="true">↗</span></a></header>
    <main id="top">
      <section className="hero" aria-labelledby="headline">
        <div className="hero-copy"><p className="eyebrow">Wellbeing for student life</p>
          <h1 id="headline">A little space<br /><em>to breathe.</em></h1>
          <p>When exams, assignments or getting started feel overwhelming, MindMateAI helps students find one manageable next step.</p>
          <a className="button" href="#check-in">Start a check-in <span aria-hidden="true">→</span></a>
          <p className="fine">No account. No personal details.</p>
        </div>
      </section>
      <section className="section" id="how" aria-labelledby="how-heading">
        <p className="eyebrow">How it works</p><h2 id="how-heading">One small step at a time</h2>
        <div className="features">{features.map(([heading, detail], i) => <article key={heading}><p className="step">0{i + 1}</p><h3>{heading}</h3><p>{detail}</p></article>)}</div>
      </section>
      <section className="section checkin" id="check-in" aria-labelledby="check-heading">
        <p className="eyebrow">Student check-in</p><h2 id="check-heading">What feels hardest right now?</h2>
        {result ? <div className="result">
          <p className="tag">{topics.find(([id]) => id === result.topic)?.[1]}</p>
          <h3 ref={resultHeading} tabIndex={-1}>{result.exercise.title}</h3>
          <ol>{result.exercise.steps.map((step, i) => <li key={i}>{step}</li>)}</ol>
          <p className="fine" role="status">Check-in saved. You can reopen it from this device.</p>
          <button type="button" className="button secondary" onClick={() => { setResult(null); setTopic(''); setTimeout(() => firstOption.current?.focus(), 0); }}>Start another check-in</button>
        </div> : <form onSubmit={e => { e.preventDefault(); void checkIn(); }}>
          <fieldset disabled={pending}>
            <legend>Choose a topic to get a short exercise.</legend>
            <div className="choices">{topics.map(([id, title, detail], i) =>
              <label className="choice" key={id}><input ref={i === 0 ? firstOption : null} type="radio" name="topic" value={id} checked={topic === id} onChange={() => setTopic(id)} /><span><strong>{title}</strong><small>{detail}</small></span></label>
            )}</div>
          </fieldset>
          <div className="actions">
            <button type="submit" className="button" disabled={!topic || pending}>{pending ? 'Loading…' : 'Get my exercise'}</button>
            {lastId && <button type="button" className="button secondary" disabled={pending} onClick={() => void checkIn(lastId)}>Reopen last check-in</button>}
          </div>
          {error && <p className="error" role="alert">{error}</p>}
          <p className="fine">The app stores only the topic and time, not your name or free text.</p>
        </form>}
      </section>
    </main>
    <footer><strong>MindMateAI</strong><p>A student wellbeing tool, not a substitute for professional support.</p><a href="#top">Back to top ↑</a></footer>
  </>;
}
