import React from 'react';
import content from '../content.json';

export default function Hero() {
  const c = content.Hero;
  return (
    <section className="hero" id="hero">
      <div className="copy">
        <p className="eyebrow">
          {c.eyebrow}
        </p>
        <h1>
          {c.h1}
        </h1>
        <p className="lede">
          {c.lede}
        </p>
        <a className="cta" href={c.ctaHref}>
          {c.cta}
        </a>
      </div>
      <aside className="batch">
        <span className="ring" aria-hidden="true" />
        <p className="batch-label">
          {c.batchLabel}
        </p>
        <p className="batch-time">
          {c.batchTime}
        </p>
        <p className="batch-note">
          {c.batchNote}
        </p>
      </aside>
    </section>
  );
}
