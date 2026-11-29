import { useEffect } from 'react';

// The design's own scripts, run once in order after the page has rendered (FP-095). Handlers a
// script adds for DOMContentLoaded or load run as soon as the script has finished (a microtask,
// not a timer): those events have already happened, and a timer would wait on the page's clock.
const SCRIPTS: string[] = ["/design-scripts/01.js"];
let started = false;

function attachInlineHandlers() {
  for (const el of Array.from(document.querySelectorAll('*'))) {
    for (const attr of Array.from(el.attributes)) {
      if (attr.name.startsWith('data-fp-on')) el.setAttribute(attr.name.slice(8), attr.value);
    }
  }
}

async function runScripts() {
  const add = document.addEventListener.bind(document);
  const addWindow = window.addEventListener.bind(window);
  const now = (type: string, listener: unknown) =>
    (type === 'DOMContentLoaded' || type === 'load') && typeof listener === 'function';
  document.addEventListener = ((type: string, listener: any, options?: any) =>
    now(type, listener) ? queueMicrotask(() => listener(new Event(type)))
      : add(type, listener, options)) as typeof document.addEventListener;
  window.addEventListener = ((type: string, listener: any, options?: any) =>
    now(type, listener) ? queueMicrotask(() => listener(new Event(type)))
      : addWindow(type, listener, options)) as typeof window.addEventListener;
  try {
    for (const src of SCRIPTS) {
      await new Promise<void>((done) => {
        const tag = document.createElement('script');
        tag.src = src;
        tag.async = false;
        tag.onload = () => done();
        tag.onerror = () => done();
        document.body.appendChild(tag);
      });
    }
  } finally {
    document.addEventListener = add as typeof document.addEventListener;
    window.addEventListener = addWindow as typeof window.addEventListener;
  }
}

export function useDesignScripts() {
  useEffect(() => {
    if (started) return;
    started = true;
    attachInlineHandlers();
    void runScripts();
  }, []);
}
