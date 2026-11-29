import React from 'react';
import { useDesignScripts } from './designScripts';
import Nav from './sections/Nav';
import Main from './sections/Main';
import Visit from './sections/Visit';

export default function App() {
  useDesignScripts();
  return (
    <>
      <Nav />
      <Main />
      <Visit />
    </>
  );
}
