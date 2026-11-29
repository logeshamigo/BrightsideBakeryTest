import React from 'react';
import content from '../content.json';

export default function Nav() {
  const c = content.Nav;
  return (
    <header className="nav">
      <a className="brand" href={c.brandHref}>
        <svg className="mark" viewBox="0 0 32 32" width="32" height="32" aria-hidden="true">
          <circle cx="16" cy="16" r="15" fill="#ff7a1a" />
          <path d="M9 19c2-6 12-6 14 0" stroke="#fff" strokeWidth="2.5" fill="none" strokeLinecap="round" />
          <path d="M12 22h8" stroke="#fff" strokeWidth="2.5" strokeLinecap="round" />
        </svg>
        {c.brand}
        <span className="sub">
          {c.sub}
        </span>
      </a>
      <nav>
        {c.aItems.map((item, i) => (
            <React.Fragment key={i}>
              {i > 0 && " "}
              <a href={item.aHref}>
                {item.a}
              </a>
            </React.Fragment>
        ))}
      </nav>
      <button id="theme" className="toggle" type="button">
        {c.toggle}
      </button>
    </header>
  );
}
