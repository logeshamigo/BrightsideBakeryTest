import React from 'react';
import content from '../content.json';

export default function Menu() {
  const c = content.Menu;
  return (
    <section className="menu" id="menu">
      <h2>
        {c.h2}
      </h2>
      <ul className="cards">
        {c.cardItems.map((item, i) => (
            <li key={i} className="card">
              <img src={item.imgSrc} alt={item.imgAlt} width="240" height="160" />
              <h3>
                {item.h3}
              </h3>
              <p>
                {item.p}
              </p>
              <span className="price">
                {item.price}
              </span>
            </li>
        ))}
      </ul>
    </section>
  );
}
