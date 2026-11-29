import React from 'react';
import content from '../content.json';

export default function Visit() {
  const c = content.Visit;
  return (
    <footer className="foot" id="visit">
      <p>
        <strong>
          {c.strong}
        </strong>
        {c.p}
      </p>
    </footer>
  );
}
